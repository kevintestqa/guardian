import XCTest

/// Mirror of Twilight: runs the same journey through Hyrule (RN) and Lorule (SwiftUI),
/// snapshots each checkpoint, then applies the spec + mirror checks (D6).
/// Hyrule must already be installed on the simulator.
///
/// The journey runs twice, at the standard text size and at the largest accessibility size. Both are release
/// gates (D6, D8): any spec violation, parity diff or unreachable element fails the suite.
/// Set MIRROR_A11Y=1 (pass TEST_RUNNER_MIRROR_A11Y=1 to xcodebuild) to also capture accessibility evidence for
/// the Sages. That capture is advisory and never fails the suite.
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
    private static let boundaries = Variant(name: "boundaries", launchArguments: [],
                                            reportName: "mirror-report-boundaries.json", screenshotPrefix: "boundaries-")
    private static let locales = Variant(name: "locales", launchArguments: [],
                                         reportName: "mirror-report-locales.json", screenshotPrefix: "locales-")

    private var contract: MirrorContract!
    private var captureA11y: Bool { ProcessInfo.processInfo.environment["MIRROR_A11Y"] == "1" }

    override func setUpWithError() throws {
        continueAfterFailure = true // keep going so the report shows every difference, not just the first
        contract = try MirrorContract.load()
    }

    func testFullJourney() throws {
        journey(Self.standard)
    }

    /// Same journey at the largest accessibility text size (Dynamic Type). A release gate since LRL-29 (D8).
    func testFullJourneyLargestText() throws {
        journey(Self.largestText)
    }

    private func journey(_ variant: Variant) {
        let hyruleDriver = AppDriver(name: "Hyrule", bundleID: "com.lorule.hyrule", contract: contract)
        let loruleDriver = AppDriver(name: "Lorule", bundleID: "com.lorule.native", contract: contract)
        let hyrule = run(hyruleDriver, variant)
        let lorule = run(loruleDriver, variant)
        evaluate(contract.checkpointOrder.map { contract.checkpoints[$0]! }, hyrule: hyrule, lorule: lorule,
                 variant: variant, drivers: (hyruleDriver, loruleDriver))
    }

    /// Boundary values (LRL-31): every row of contract/boundaries.json typed into both apps' Buy screens, then one
    /// purchase that spends exactly all the cash. Findings fail the suite, like the journeys.
    func testBoundaries() throws {
        let table = try BoundaryTable.load()
        let hyruleDriver = AppDriver(name: "Hyrule", bundleID: "com.lorule.hyrule", contract: contract)
        let loruleDriver = AppDriver(name: "Lorule", bundleID: "com.lorule.native", contract: contract)
        let hyrule = runBoundaries(hyruleDriver, table)
        let lorule = runBoundaries(loruleDriver, table)
        evaluate(table.checkpoints, hyrule: (hyrule, [:]), lorule: (lorule, [:]),
                 variant: Self.boundaries, drivers: (hyruleDriver, loruleDriver))
    }

    /// Locale rows (D12, LRL-12): each locale in contract/locales.json launches both apps in that region and types
    /// its rows into the Buy screen. Findings fail the suite, like the boundary rows.
    func testLocales() throws {
        let table = try LocaleTable.load()
        let hyruleDriver = AppDriver(name: "Hyrule", bundleID: "com.lorule.hyrule", contract: contract)
        let loruleDriver = AppDriver(name: "Lorule", bundleID: "com.lorule.native", contract: contract)
        let hyrule = runLocales(hyruleDriver, table)
        let lorule = runLocales(loruleDriver, table)
        evaluate(table.checkpoints, hyrule: (hyrule, [:]), lorule: (lorule, [:]),
                 variant: Self.locales, drivers: (hyruleDriver, loruleDriver))
    }

    /// Applies the D6 oracle to each checkpoint, attaches the report, and fails on any finding.
    private func evaluate(_ checkpoints: [MirrorContract.Checkpoint],
                          hyrule: (snaps: [String: Snapshot], a11y: [String: A11yCapture]),
                          lorule: (snaps: [String: Snapshot], a11y: [String: A11yCapture]),
                          variant: Variant, drivers: (hyrule: AppDriver, lorule: AppDriver)) {
        var results: [CheckpointResult] = []
        for cp in checkpoints {
            let name = cp.name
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
            "hyrule": drivers.hyrule.interruptions.events,
            "lorule": drivers.lorule.interruptions.events,
        ])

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

    /// Types each boundary row on a fresh Buy screen per asset, then makes the cash-edge purchase. Each asset
    /// starts from a fresh launch: that returns to Portfolio without a contract ID for the back button, and the
    /// purchase needs launch state (full cash, order counter at 1).
    private func runBoundaries(_ d: AppDriver, _ table: BoundaryTable) -> [String: Snapshot] {
        var snaps: [String: Snapshot] = [:]
        let c = contract!
        let amount = c.id("buyAmountInput")

        func checkpoint(_ cp: MirrorContract.Checkpoint) {
            snaps[cp.name] = settleAndShoot(d, cp, Self.boundaries)
        }
        func signInAndBuy(_ symbol: String) { self.signInAndBuy(d, symbol) }

        var assets: [String] = []
        for row in table.rows where !assets.contains(row.asset) { assets.append(row.asset) }
        for symbol in assets {
            signInAndBuy(symbol)
            for row in table.rows where row.asset == symbol {
                d.type(amount, row.input)
                checkpoint(row.checkpoint)
            }
        }

        let edge = table.cashEdgePurchase
        signInAndBuy(edge.asset)
        d.type(amount, edge.input)
        // Wait for Review to enable: tapping it while still disabled would silently do nothing.
        _ = d.settle(.init(name: "edge_ready", expect: ["buy_review_button": "Review order"], absent: nil))
        d.tap(c.id("buyReviewButton"), expecting: c.id("reviewConfirmButton"))
        checkpoint(edge.checkpoint("edge_review"))
        d.tap(c.id("reviewConfirmButton"), expecting: c.id("orderSuccessText"))
        checkpoint(edge.checkpoint("edge_order_complete"))
        d.tap(c.id("orderDoneButton"), expecting: c.id("portfolioCashText"))
        checkpoint(edge.checkpoint("edge_portfolio_zero_cash"))
        d.tap(c.id("assetBuyButtonPrefix", edge.asset), expecting: amount)
        d.type(amount, edge.followUpInput)
        checkpoint(edge.checkpoint("edge_buy_with_zero_cash"))

        d.app.terminate()
        return snaps
    }

    /// Types each locale's rows on a fresh Buy screen, launching both apps in that locale.
    private func runLocales(_ d: AppDriver, _ table: LocaleTable) -> [String: Snapshot] {
        var snaps: [String: Snapshot] = [:]
        let amount = contract.id("buyAmountInput")
        for locale in table.locales {
            var assets: [String] = []
            for row in locale.rows where !assets.contains(row.asset) { assets.append(row.asset) }
            for symbol in assets {
                signInAndBuy(d, symbol, launchArguments: locale.launchArguments)
                for row in locale.rows where row.asset == symbol {
                    d.type(amount, row.input)
                    snaps[row.name] = settleAndShoot(d, row.checkpoint, Self.locales)
                }
            }
        }
        d.app.terminate()
        return snaps
    }

    /// Fresh launch, sign in, open Buy for one asset. Relaunching is how a run returns to Portfolio: the back
    /// button has no contract ID.
    private func signInAndBuy(_ d: AppDriver, _ symbol: String, launchArguments: [String] = []) {
        let c = contract!
        d.launch(arguments: launchArguments)
        d.type(c.id("loginEmailInput"), c.user.email)
        d.type(c.id("loginPasswordInput"), c.user.password)
        d.tap(c.id("loginSubmitButton"), expecting: c.id("portfolioCashText"))
        d.tap(c.id("assetBuyButtonPrefix", symbol), expecting: c.id("buyAmountInput"))
    }

    private func settleAndShoot(_ d: AppDriver, _ cp: MirrorContract.Checkpoint, _ variant: Variant) -> Snapshot {
        let snap = d.settle(cp)
        let shot = XCTAttachment(screenshot: d.app.screenshot())
        shot.name = "\(variant.screenshotPrefix)\(d.name.lowercased())-\(cp.name)"
        shot.lifetime = .keepAlways
        add(shot)
        return snap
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
