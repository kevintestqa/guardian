import XCTest

/// LRL-3 smoke test: both apps launch and expose the shared `app_title` element from the contract.
/// Hyrule must already be installed on the same simulator (`npx expo run:ios`).
@MainActor
final class SmokeTests: XCTestCase {
    /// IDs come from the bundled contract, never hard-coded, so tests and apps can't disagree.
    private static let ids: [String: String] = {
        let url = Bundle(for: SmokeTests.self).url(forResource: "accessibility-ids", withExtension: "json")!
        let json = try! JSONSerialization.jsonObject(with: Data(contentsOf: url)) as! [String: Any]
        return json["ids"] as! [String: String]
    }()

    override func setUp() {
        continueAfterFailure = false
    }

    func testLoruleShowsAppTitle() {
        assertAppTitle(XCUIApplication(), expected: "Lorule Wallet")
    }

    func testHyruleShowsAppTitle() {
        assertAppTitle(XCUIApplication(bundleIdentifier: "com.lorule.hyrule"), expected: "Hyrule Wallet")
    }

    private func assertAppTitle(_ app: XCUIApplication, expected: String) {
        app.launch()
        let title = app.descendants(matching: .any)[Self.ids["appTitle"]!]
        XCTAssertTrue(title.waitForExistence(timeout: 15), "app_title not found")
        XCTAssertEqual(title.label, expected)

        let shot = XCTAttachment(screenshot: app.screenshot())
        shot.name = "\(expected) login"
        shot.lifetime = .keepAlways
        add(shot)
        app.terminate()
    }
}
