import XCTest

/// Temple of Time: performance evidence for Rauru, the Performance Sage (LRL-26).
/// Measures both apps the same way, as Release builds, on physical devices only (D9): a simulator runs on the
/// Mac's CPU and memory, so its numbers say nothing about a phone.
@MainActor
final class TempleOfTimeTests: XCTestCase {
    private static let apps = ["hyrule": "com.lorule.hyrule", "lorule": "com.lorule.native"]

    override func setUpWithError() throws {
        #if targetEnvironment(simulator)
        throw XCTSkip("D9: performance is measured on physical devices only")
        #endif
    }

    private var options: XCTMeasureOptions {
        let o = XCTMeasureOptions()
        o.iterationCount = 5
        return o
    }

    // MARK: Launch

    func testLaunchHyrule() throws { try measureLaunch("hyrule") }
    func testLaunchLorule() throws { try measureLaunch("lorule") }

    /// Two numbers per launch. The OS launch metric stops at the first frame, which for React Native may be
    /// the native launch screen before the JavaScript has loaded. The clock metric runs until the login
    /// screen is usable (Sign in exists), which is what a user waits for. Polling overhead is the same for both apps.
    private func measureLaunch(_ name: String) throws {
        let contract = try MirrorContract.load()
        let app = XCUIApplication(bundleIdentifier: Self.apps[name]!)
        let signIn = app.descendants(matching: .any).matching(identifier: contract.id("loginSubmitButton")).firstMatch
        measure(metrics: [XCTApplicationLaunchMetric(waitUntilResponsive: true), XCTClockMetric()], options: options) {
            app.launch()
            XCTAssertTrue(signIn.waitForExistence(timeout: 20), "\(name): login screen never appeared")
        }
        app.terminate()
    }

    // MARK: Memory

    func testMemoryHyrule() throws { try measureMemory("hyrule") }
    func testMemoryLorule() throws { try measureMemory("lorule") }

    /// Memory while logging in and loading the portfolio. Measured from the login screen (after launch)
    /// to the settled portfolio, so launch itself isn't counted twice.
    private func measureMemory(_ name: String) throws {
        let contract = try MirrorContract.load()
        let driver = AppDriver(name: name, bundleID: Self.apps[name]!, contract: contract)
        let o = options
        o.invocationOptions = [.manuallyStart, .manuallyStop]
        measure(metrics: [XCTMemoryMetric(application: driver.app)], options: o) {
            driver.launch()
            XCTAssertTrue(driver.element(contract.id("loginSubmitButton")).waitForExistence(timeout: 20))
            startMeasuring()
            driver.type(contract.id("loginEmailInput"), contract.user.email)
            driver.type(contract.id("loginPasswordInput"), contract.user.password)
            driver.tap(contract.id("loginSubmitButton"))
            XCTAssertTrue(driver.element(contract.id("portfolioTotalText")).waitForExistence(timeout: 10))
            stopMeasuring()
            driver.dismissSystemPrompts()
        }
        driver.app.terminate()
    }
}
