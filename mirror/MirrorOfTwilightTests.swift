import XCTest

/// Mirror of Twilight: runs the same journey through Hyrule (RN) and Lorule (SwiftUI),
/// snapshots each checkpoint, then applies the spec + mirror checks (D6).
/// Hyrule must already be installed on the simulator.
///
/// Set MIRROR_A11Y=1 (pass TEST_RUNNER_MIRROR_A11Y=1 to xcodebuild) to also capture accessibility
/// evidence for the Sages and run the largest-text variant. That capture is advisory and never fails the suite.
@MainActor
final class MirrorOfTwilightTests: XCTestCase {
    private struct Variant {
        let name: String
        let launchArguments: [String]
        let reportName: String
        let screenshotPrefix: String
    }

    private static let standard = Variant(name: "standard", launchArguments: [],
                                          reportName: "mirror-report.json", screenshotPrefix: "")
    private static let largestText = Variant(
        name: "largest-text",
        launchArguments: ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityXXXL"],
        reportName: "mirror-report-largest-text.json", screenshotPrefix: "largest-text-")

    private var contract: MirrorContract!
    private var captureA11y: Bool { ProcessInfo.processInfo.environment["MIRROR_A11Y"] == "1" }

    override func setUpWithError() throws {
        continueAfterFailure = true // keep going so the report shows every difference, not just the first
        contract = try MirrorContract.load()
    }

    func testFullJourney() throws {
        journey(Self.standard)
    }

    /// Same journey at the largest accessibility text size (Dynamic Type). Only runs for the Sages.
    func testFullJourneyLargestText() throws {
        try XCTSkipUnless(captureA11y, "Largest-text variant runs only with MIRROR_A11Y=1")
        journey(Self.largestText)
    }

    private func journey(_ variant: Variant) {
        let strict = variant.name == Self.standard.name
        let hyruleDriver = AppDriver(name: "Hyrule", bundleID: "com.lorule.hyrule", contract: contract, strict: strict)
        let loruleDriver = AppDriver(name: "Lorule", bundleID: "com.lorule.native", contract: contract, strict: strict)
        let hyrule = run(hyruleDriver, variant)
        let lorule = run(loruleDriver, variant)

        var results: [CheckpointResult] = []
        for name in contract.checkpointOrder {
            let cp = contract.checkpoints[name]!
            let h = hyrule.snaps[name] ?? [:]
            let l = lorule.snaps[name] ?? [:]
            var findings = Mirror.compare(cp, hyrule: h, lorule: l, allowedParityDiffs: contract.allowedParityDiffs)
            if contract.uniqueButtonLabels {
                findings += Mirror.duplicateButtonLabels(checkpoint: name, app: "hyrule", snapshot: h,
                                                         buttonIDs: contract.buttonIDs, other: l)
                findings += Mirror.duplicateButtonLabels(checkpoint: name, app: "lorule", snapshot: l,
                                                         buttonIDs: contract.buttonIDs, other: h)
            }
            var result = CheckpointResult(name: name, hyrule: h, lorule: l, findings: findings)
            if captureA11y {
                result.a11y = ["hyrule": hyrule.a11y[name], "lorule": lorule.a11y[name]].compactMapValues { $0 }
            }
            results.append(result)
        }

        attachReport(results, variant: variant, interruptions: [
            "hyrule": hyruleDriver.interruptions.events,
            "lorule": loruleDriver.interruptions.events,
        ])

        // The largest-text variant is advisory evidence for the Sages: its differences go in the report only.
        guard variant.name == Self.standard.name else { return }
        for f in results.flatMap(\.findings) {
            let who = f.app.map { " (\($0))" } ?? ""
            let expected = f.expected.map { " expected=\"\($0)\"" } ?? ""
            XCTFail("[\(variant.name)] \(f.kind.rawValue)\(who) @ \(f.checkpoint) · \(f.id):\(expected) hyrule=\"\(f.hyrule ?? "")\" lorule=\"\(f.lorule ?? "")\"")
        }
    }

    /// The journey, written once against contract IDs. Returns checkpoint snapshots (+ accessibility evidence).
    private func run(_ d: AppDriver, _ variant: Variant) -> (snaps: [String: Snapshot], a11y: [String: A11yCapture]) {
        var snaps: [String: Snapshot] = [:]
        var a11y: [String: A11yCapture] = [:]
        let c = contract!

        func checkpoint(_ name: String) {
            guard let cp = c.checkpoints[name] else { return XCTFail("Checkpoint \(name) missing from checkpoints.json") }
            snaps[name] = d.settle(cp)
            let shot = XCTAttachment(screenshot: d.app.screenshot())
            shot.name = "\(variant.screenshotPrefix)\(d.name.lowercased())-\(name)"
            shot.lifetime = .keepAlways
            add(shot)
            if captureA11y { a11y[name] = d.captureAccessibility() }
        }

        d.launch(arguments: variant.launchArguments)

        // Login
        d.tap(c.id("loginSubmitButton"))
        checkpoint("login_empty_submit")
        d.type(c.id("loginEmailInput"), c.user.email)
        d.type(c.id("loginPasswordInput"), "wrong-password")
        d.tap(c.id("loginSubmitButton"))
        checkpoint("login_wrong_password")
        d.type(c.id("loginPasswordInput"), c.user.password)
        d.tap(c.id("loginSubmitButton"))
        checkpoint("portfolio_fresh")

        // Buy validation (RUP)
        d.tap(c.id("assetBuyButtonPrefix", "RUP"))
        checkpoint("buy_rup_opened")
        d.type(c.id("buyAmountInput"), "0.50")
        checkpoint("buy_rup_below_minimum")
        d.type(c.id("buyAmountInput"), "3000")
        checkpoint("buy_rup_over_cash")
        d.type(c.id("buyAmountInput"), "1.234")
        checkpoint("buy_rup_bad_format")
        d.type(c.id("buyAmountInput"), "50")
        checkpoint("buy_rup_valid_50")

        // Purchase
        d.tap(c.id("buyReviewButton"))
        checkpoint("review_rup_50")
        d.tap(c.id("reviewConfirmButton"))
        checkpoint("order_complete")
        d.tap(c.id("orderDoneButton"))
        checkpoint("portfolio_after_buy")

        d.app.terminate()
        return (snaps, a11y)
    }

    private func attachReport(_ results: [CheckpointResult], variant: Variant, interruptions: [String: [String]]) {
        struct Report: Codable {
            let suite: String
            let variant: String
            let launchArguments: [String]
            let generatedAt: String
            let device: String
            let summary: [String: Int]
            let interruptions: [String: [String]]
            let checkpoints: [CheckpointResult]
        }
        let findings = results.flatMap(\.findings)
        let report = Report(
            suite: "Mirror of Twilight",
            variant: variant.name,
            launchArguments: variant.launchArguments,
            generatedAt: ISO8601DateFormatter().string(from: Date()),
            device: ProcessInfo.processInfo.environment["SIMULATOR_DEVICE_NAME"].map {
                "\($0) / iOS \(ProcessInfo.processInfo.environment["SIMULATOR_RUNTIME_VERSION"] ?? "?")"
            } ?? "unknown",
            summary: [
                "checkpoints": results.count,
                "specViolations": findings.filter { $0.kind == .SPEC_VIOLATION }.count,
                "parityDiffs": findings.filter { $0.kind == .PARITY_DIFF }.count,
            ],
            interruptions: interruptions,
            checkpoints: results
        )
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        let attachment = XCTAttachment(data: (try? encoder.encode(report)) ?? Data(), uniformTypeIdentifier: "public.json")
        attachment.name = variant.reportName
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
