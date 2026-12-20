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
        // Evaluate reachability once per pass: checking it again after the loop can disagree with the loop's own
        // check when a prompt slides in between the two, and the tap then gives up without ever waiting (H-11).
        let deadline = Date().addingTimeInterval(8)
        var swipes = 0
        var reachable = isReachable(el)
        while !reachable && Date() < deadline {
            if !dismissSystemPrompts() {
                if swipes < 8, scrollToward(el) {
                    swipes += 1
                } else {
                    Thread.sleep(forTimeInterval: 0.3)
                }
            }
            reachable = isReachable(el)
        }
        guard reachable else {
            interruptions.record("Unreachable: \(id) stayed covered after \(swipes) scroll attempt(s)"
                                 + (app.keyboards.firstMatch.exists ? " with the keyboard open" : ""))
            if strict { XCTFail("[\(name)] \(id) exists but stays covered", file: file, line: line) }
            return false
        }
        if let point { el.coordinate(withNormalizedOffset: point).tap() } else { el.tap() }
        return true
    }

    /// Taps `id`, then waits for `next` to appear, retrying up to 3 times. A system prompt that arrives just as
    /// the tap lands (e.g. "Save Password?" right after sign-in) swallows the tap, and the screen never opens (H-11).
    func tap(_ id: String, expecting next: String, file: StaticString = #filePath, line: UInt = #line) {
        for attempt in 1...3 {
            guard tap(id, file: file, line: line) else { return }
            if element(next).waitForExistence(timeout: 4) { return }
            dismissSystemPrompts()
            interruptions.record("Retapped \(id) (attempt \(attempt)): \(next) did not appear")
        }
        interruptions.record("Unreachable: \(next) never appeared after tapping \(id)")
        if strict { XCTFail("[\(name)] tapping \(id) never showed \(next)", file: file, line: line) }
    }

    /// Hittable and entirely above the keyboard. `isHittable` alone says yes for an element whose center is
    /// under the keyboard's suggestion bar, and the tap then lands on the bar (H-10).
    private func isReachable(_ el: XCUIElement) -> Bool {
        guard el.isHittable else { return false }
        guard let top = keyboardTop() else { return true }
        return el.frame.maxY <= top
    }

    /// Top edge of the keyboard, including the suggestion (QuickType) bar above the keys. XCUITest's Keyboard
    /// element leaves that bar out, so look for a full-width strip sitting directly on top of it.
    private func keyboardTop() -> CGFloat? {
        let keyboard = app.keyboards.firstMatch
        guard keyboard.exists, let root = try? app.snapshot() else { return nil }
        let keys = keyboard.frame
        var top = keys.minY
        func walk(_ node: XCUIElementSnapshot) {
            let f = node.frame
            if abs(f.maxY - keys.minY) < 1, abs(f.width - keys.width) < 1, f.height > 0, f.height <= 60 {
                top = min(top, f.minY)
            }
            node.children.forEach(walk)
        }
        walk(root)
        return top
    }

    /// Swipes the screen toward an off-screen element. Returns false if the element is already on screen.
    private func scrollToward(_ el: XCUIElement) -> Bool {
        let screen = app.windows.firstMatch.frame
        let frame = el.frame
        // With the keyboard up, the visible area ends at the keyboard's top edge, not the screen's bottom.
        let visibleBottom = min(screen.maxY, keyboardTop() ?? screen.maxY)
        let low = visibleBottom - 40, high = screen.minY + 120
        if frame.maxY > visibleBottom - 8 {
            drag(from: low, to: high)
            interruptions.record("Scrolled down to reach \(el.identifier)")
            return true
        }
        if frame.maxY <= screen.minY + 100 {
            drag(from: high, to: low)
            interruptions.record("Scrolled up to reach \(el.identifier)")
            return true
        }
        return false
    }

    /// Drags vertically in the screen's left margin (both apps pad screens by 20 pt), so the finger never lands
    /// on a field or button. A swipe from the screen's center can start on a focused field, and the page then
    /// snaps back to it instead of scrolling (B-05 diagnostic, LRL-14).
    private func drag(from startY: CGFloat, to endY: CGFloat) {
        let origin = app.coordinate(withNormalizedOffset: .zero)
        origin.withOffset(CGVector(dx: 8, dy: startY))
            .press(forDuration: 0.05, thenDragTo: origin.withOffset(CGVector(dx: 8, dy: endY)))
    }

    /// Replaces a field's contents (an empty `text` clears it), then checks the field holds exactly `text`, retrying up to 3 times.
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
            // A cleared field reports its placeholder as its value.
            let cleared = text.isEmpty && (held.isEmpty || held == el.placeholderValue)
            if cleared || (secure ? held == String(repeating: "•", count: text.count) : held == text) { return }
            // Secure fields are logged by length only.
            interruptions.record("Retyped \(id) (attempt \(attempt)): field held "
                                 + (secure ? "\(held.count) characters, expected \(text.count)" : "\"\(held)\""))
        }
        interruptions.record("Unreachable: \(id) never held the typed text after 3 attempts")
        if strict { XCTFail("[\(name)] \(id) never held the typed text", file: file, line: line) }
    }

    /// One accessibility-tree fetch, then a walk: much faster than querying each ID separately.
    func snapshot() -> Snapshot {
        contractNodes().mapValues(describe)
    }

    /// The first on-screen node for each contract ID, from a single tree fetch.
    private func contractNodes() -> [String: XCUIElementSnapshot] {
        let root: XCUIElementSnapshot
        do {
            root = try app.snapshot()
        } catch {
            // Never silently read a failed snapshot as "nothing on screen": log it so it shows in the report.
            interruptions.record("Snapshot failed: \(error.localizedDescription)")
            return [:]
        }
        let wanted = Set(contract.allScreenIDs)
        var result: [String: XCUIElementSnapshot] = [:]

        func walk(_ node: XCUIElementSnapshot) {
            let id = node.identifier
            if wanted.contains(id), result[id] == nil {
                result[id] = node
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
        func matches(_ snap: Snapshot) -> Bool {
            checkpoint.expect.allSatisfy { snap[$0.key] == $0.value }
                && (checkpoint.absent ?? []).allSatisfy { snap[$0] == nil }
        }
        var snap = snapshot()
        while true {
            while Date() < deadline && !matches(snap) {
                // A system prompt (e.g. "Save Password?") can appear at any moment and hide the app's elements.
                if !dismissSystemPrompts() { Thread.sleep(forTimeInterval: 0.3) }
                snap = snapshot()
            }
            // Values can match while the layout is still animating; a screenshot then shows elements mid-move,
            // e.g. Sign in drawn over a just-inserted error (B-17, H-12). Wait for it to stop, then re-read.
            guard waitForStillLayout() else { return snap }
            let final = snapshot()
            // A prompt can also slide in after the values matched and empty the re-read (H-15): wait again.
            if matches(final) || Date() >= deadline { return final }
            snap = final
        }
    }

    /// Polls contract element frames until two reads 0.1 s apart match. Returns false if nothing was read.
    private func waitForStillLayout(timeout: TimeInterval = 2) -> Bool {
        let deadline = Date().addingTimeInterval(timeout)
        var previous = contractNodes().mapValues(\.frame)
        guard !previous.isEmpty else { return false }
        while Date() < deadline {
            Thread.sleep(forTimeInterval: 0.1)
            let current = contractNodes().mapValues(\.frame)
            if current == previous { return true }
            previous = current
        }
        interruptions.record("Layout still moving after \(timeout)s")
        return true
    }
}
