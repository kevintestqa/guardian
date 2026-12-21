import XCTest

/// Security evidence for Impa (LRL-13). Advisory, never a gate (D7): skipped unless MIRROR_SECURITY=1
/// (pass TEST_RUNNER_MIRROR_SECURITY=1 to xcodebuild), so the release gate's runs never execute it.
///
/// Each app: a failed sign-in (so a wrong password is typed), a real sign-in, the portfolio on screen, then the
/// Home button, so iOS saves the app-switcher snapshot of the portfolio. scripts/impa-capture.py then reads the
/// snapshots, the device log and the installed bundles from outside the apps.
@MainActor
final class ImpaCapture: XCTestCase {
    func testCaptureSecurityEvidence() throws {
        try XCTSkipUnless(ProcessInfo.processInfo.environment["MIRROR_SECURITY"] == "1",
                          "Set MIRROR_SECURITY=1 to capture Impa's evidence")
        let c = try MirrorContract.load()
        // Lorule gets the email in a different case (sign-in ignores case), so if the keyboard learns it,
        // scripts/impa-capture.py can tell which app it was typed in. Keep in step with TYPED_EMAIL there.
        for (name, bundleID, email) in [("Hyrule", "com.lorule.hyrule", c.user.email),
                                        ("Lorule", "com.lorule.native", "Link@Hyrule.test")] {
            let d = AppDriver(name: name, bundleID: bundleID, contract: c)
            d.launch()
            d.type(c.id("loginEmailInput"), email)
            d.type(c.id("loginPasswordInput"), "wrong-password")
            d.tap(c.id("loginSubmitButton"), expecting: c.id("loginErrorText"))
            d.type(c.id("loginPasswordInput"), c.user.password)
            d.tap(c.id("loginSubmitButton"), expecting: c.id("portfolioTotalText"))
            _ = d.settle(c.checkpoints["portfolio_fresh"]!)
            XCUIDevice.shared.press(.home)
            sleep(2) // let iOS write the snapshot before the next app launches
        }
    }
}
