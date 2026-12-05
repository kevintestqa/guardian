import XCTest

/// Mirror of Twilight: runs the same journey through Hyrule (RN) and Lorule (SwiftUI),
/// snapshots each checkpoint, then applies the spec + mirror checks (D6).
/// Hyrule must already be installed on the simulator (`npx expo run:ios`).
@MainActor
final class MirrorOfTwilightTests: XCTestCase {
    private var contract: MirrorContract!

    override func setUpWithError() throws {
        continueAfterFailure = true // keep going so the report shows every difference, not just the first
        contract = try MirrorContract.load()
    }

    func testFullJourney() throws {
        let hyruleDriver = AppDriver(name: "Hyrule", bundleID: "com.lorule.hyrule", contract: contract)
        let loruleDriver = AppDriver(name: "Lorule", bundleID: "com.lorule.native", contract: contract)
        let hyrule = run(hyruleDriver)
        let lorule = run(loruleDriver)

        var results: [CheckpointResult] = []
        for name in contract.checkpointOrder {
            let cp = contract.checkpoints[name]!
            let h = hyrule[name] ?? [:]
            let l = lorule[name] ?? [:]
            let findings = Mirror.compare(cp, hyrule: h, lorule: l, allowedParityDiffs: contract.allowedParityDiffs)
            results.append(CheckpointResult(name: name, hyrule: h, lorule: l, findings: findings))
        }

        attachReport(results, interruptions: [
            "hyrule": hyruleDriver.interruptions.events,
            "lorule": loruleDriver.interruptions.events,
        ])

        let all = results.flatMap(\.findings)
        for f in all {
            let who = f.app.map { " (\($0))" } ?? ""
            let expected = f.expected.map { " expected=\"\($0)\"" } ?? ""
            XCTFail("\(f.kind.rawValue)\(who) @ \(f.checkpoint) · \(f.id):\(expected) hyrule=\"\(f.hyrule ?? "")\" lorule=\"\(f.lorule ?? "")\"")
        }
    }

    /// The journey, written once against contract IDs. Returns checkpoint name → snapshot.
    private func run(_ d: AppDriver) -> [String: Snapshot] {
        var snaps: [String: Snapshot] = [:]
        let c = contract!

        func checkpoint(_ name: String) {
            guard let cp = c.checkpoints[name] else { return XCTFail("Checkpoint \(name) missing from checkpoints.json") }
            snaps[name] = d.settle(cp)
            let shot = XCTAttachment(screenshot: d.app.screenshot())
            shot.name = "\(d.name.lowercased())-\(name)"
            shot.lifetime = .keepAlways
            add(shot)
        }

        d.launch()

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
        return snaps
    }

    private func attachReport(_ results: [CheckpointResult], interruptions: [String: [String]]) {
        struct Report: Codable {
            let suite: String
            let generatedAt: String
            let device: String
            let summary: [String: Int]
            let interruptions: [String: [String]]
            let checkpoints: [CheckpointResult]
        }
        let findings = results.flatMap(\.findings)
        let report = Report(
            suite: "Mirror of Twilight",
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
        attachment.name = "mirror-report.json"
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
