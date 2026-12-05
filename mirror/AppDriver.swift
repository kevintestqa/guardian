import XCTest

/// What one app showed at one checkpoint: contract ID → text.
typealias Snapshot = [String: String]

/// System prompts the driver dismissed. They're environment, not app behavior, but they go in the report.
@MainActor
final class InterruptionLog {
    private(set) var events: [String] = []
    func record(_ event: String) { events.append(event) }
}

/// Drives one app purely through contract IDs, so the same journey code runs on Hyrule and Lorule.
@MainActor
struct AppDriver {
    let name: String
    let app: XCUIApplication
    let contract: MirrorContract
    let interruptions = InterruptionLog()
    /// Strict drivers fail the test when an element can't be reached; advisory ones only record it.
    let strict: Bool

    /// Buttons on iOS system prompts that can cover the app, e.g. Password AutoFill's "Save Password?" sheet.
    private static let dismissLabels = ["Not Now", "Don’t Allow", "Don't Allow"]

    init(name: String, bundleID: String, contract: MirrorContract, strict: Bool = true) {
        self.strict = strict
        self.name = name
        self.app = XCUIApplication(bundleIdentifier: bundleID)
        self.contract = contract
    }

    /// Dismisses any known system prompt covering the app. Returns true if one was dismissed.
    @discardableResult
    func dismissSystemPrompts() -> Bool {
        for label in Self.dismissLabels {
            let button = app.buttons[label].firstMatch
            if button.exists && button.isHittable {
                let title = app.sheets.firstMatch.exists ? app.sheets.firstMatch.label : "system prompt"
                button.tap()
                interruptions.record("Dismissed \"\(title)\" via \"\(label)\"")
                return true
            }
        }
        return false
    }

    func launch(arguments: [String] = []) {
        app.terminate()
        app.launchArguments = arguments
        app.launch()
    }

    func element(_ id: String) -> XCUIElement {
        app.descendants(matching: .any).matching(identifier: id).firstMatch
    }

    @discardableResult
    func tap(_ id: String, at point: CGVector? = nil, file: StaticString = #filePath, line: UInt = #line) -> Bool {
        let el = element(id)
        guard el.waitForExistence(timeout: 10) else {
            interruptions.record("Unreachable: \(id) not found")
            if strict { XCTFail("[\(name)] \(id) not found to tap", file: file, line: line) }
            return false
        }
        // Not tappable yet: a system prompt may cover it, or (e.g. at large text sizes) it may be scrolled
        // off-screen. Dismiss prompts first, then scroll toward the element like a user would.
        let deadline = Date().addingTimeInterval(8)
        var swipes = 0
        while !el.isHittable && Date() < deadline {
            if dismissSystemPrompts() { continue }
            if swipes < 8, scrollToward(el) {
                swipes += 1
            } else {
                Thread.sleep(forTimeInterval: 0.3)
            }
        }
        guard el.isHittable else {
            interruptions.record("Unreachable: \(id) stayed covered after \(swipes) scroll attempt(s)"
                                 + (app.keyboards.firstMatch.exists ? " with the keyboard open" : ""))
            if strict { XCTFail("[\(name)] \(id) exists but stays covered", file: file, line: line) }
            return false
        }
        if let point { el.coordinate(withNormalizedOffset: point).tap() } else { el.tap() }
        return true
    }

    /// Swipes the screen toward an off-screen element. Returns false if the element is already on screen.
    private func scrollToward(_ el: XCUIElement) -> Bool {
        let screen = app.windows.firstMatch.frame
        let frame = el.frame
        let surface = app.scrollViews.firstMatch.exists ? app.scrollViews.firstMatch : app.windows.firstMatch
        // With the keyboard up, the visible area ends at the keyboard's top edge, not the screen's bottom.
        let keyboard = app.keyboards.firstMatch
        let visibleBottom = keyboard.exists ? min(screen.maxY, keyboard.frame.minY) : screen.maxY
        if frame.maxY > visibleBottom - 8 {
            surface.swipeUp(velocity: .slow)
            interruptions.record("Scrolled down to reach \(el.identifier)")
            return true
        }
        if frame.maxY <= screen.minY + 100 {
            surface.swipeDown(velocity: .slow)
            interruptions.record("Scrolled up to reach \(el.identifier)")
            return true
        }
        return false
    }

    /// Replaces a field's contents, then checks the field holds exactly `text`, retrying up to 3 times.
    /// Deletes as many characters as the field holds (secure fields report one bullet per character; empty
    /// fields report their placeholder, which is harmless to over-delete). Taps the trailing edge so the
    /// caret lands after the text: a center tap can land mid-text when it overflows the field, and the
    /// deletes then miss (H-08). Retries also cover keystrokes XCUITest occasionally drops (H-09).
    func type(_ id: String, _ text: String, file: StaticString = #filePath, line: UInt = #line) {
        let el = element(id)
        for attempt in 1...3 {
            guard tap(id, at: CGVector(dx: 0.92, dy: 0.5), file: file, line: line) else { return }
            let current = (el.value as? String) ?? ""
            let delete = String(repeating: XCUIKeyboardKey.delete.rawValue, count: current.count + 2)
            el.typeText(delete + text)
            let secure = el.elementType == .secureTextField
            let held = (el.value as? String) ?? ""
            if secure ? held == String(repeating: "•", count: text.count) : held == text { return }
            // Secure fields are logged by length only.
            interruptions.record("Retyped \(id) (attempt \(attempt)): field held "
                                 + (secure ? "\(held.count) characters, expected \(text.count)" : "\"\(held)\""))
        }
        interruptions.record("Unreachable: \(id) never held the typed text after 3 attempts")
        if strict { XCTFail("[\(name)] \(id) never held the typed text", file: file, line: line) }
    }

    /// One accessibility-tree fetch, then a walk: much faster than querying each ID separately.
    func snapshot() -> Snapshot {
        let root: XCUIElementSnapshot
        do {
            root = try app.snapshot()
        } catch {
            // Never silently read a failed snapshot as "nothing on screen": log it so it shows in the report.
            interruptions.record("Snapshot failed: \(error.localizedDescription)")
            return [:]
        }
        let wanted = Set(contract.allScreenIDs)
        var result: Snapshot = [:]

        func walk(_ node: XCUIElementSnapshot) {
            let id = node.identifier
            if wanted.contains(id), result[id] == nil {
                result[id] = describe(node)
            }
            node.children.forEach(walk)
        }
        walk(root)
        return result
    }

    private func describe(_ node: XCUIElementSnapshot) -> String {
        switch node.elementType {
        case .textField, .secureTextField:
            return "<input>"
        case .button:
            return node.isEnabled ? node.label : "\(node.label) [disabled]"
        default:
            return node.label.isEmpty ? "<present>" : node.label
        }
    }

    /// Waits until the checkpoint's expected IDs are on screen and its absent IDs are gone (or times out),
    /// then returns the snapshot. Timing out isn't a failure here; the spec check reports what's wrong.
    func settle(_ checkpoint: MirrorContract.Checkpoint, timeout: TimeInterval = 8) -> Snapshot {
        let deadline = Date().addingTimeInterval(timeout)
        var snap = snapshot()
        while Date() < deadline {
            let expectedPresent = checkpoint.expect.keys.allSatisfy { snap[$0] != nil }
            let expectedValues = checkpoint.expect.allSatisfy { snap[$0.key] == $0.value }
            let absentGone = (checkpoint.absent ?? []).allSatisfy { snap[$0] == nil }
            if expectedPresent && expectedValues && absentGone { break }
            // A system prompt (e.g. "Save Password?") can appear at any moment and hide the app's elements.
            if !dismissSystemPrompts() { Thread.sleep(forTimeInterval: 0.3) }
            snap = snapshot()
        }
        return snap
    }
}
