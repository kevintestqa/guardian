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

    /// Buttons on iOS system prompts that can cover the app, e.g. Password AutoFill's "Save Password?" sheet.
    private static let dismissLabels = ["Not Now", "Don’t Allow", "Don't Allow"]

    init(name: String, bundleID: String, contract: MirrorContract) {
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

    func launch() {
        app.terminate()
        app.launch()
    }

    func element(_ id: String) -> XCUIElement {
        app.descendants(matching: .any).matching(identifier: id).firstMatch
    }

    @discardableResult
    func tap(_ id: String, file: StaticString = #filePath, line: UInt = #line) -> Bool {
        let el = element(id)
        guard el.waitForExistence(timeout: 10) else {
            XCTFail("[\(name)] \(id) not found to tap", file: file, line: line)
            return false
        }
        // Something covering the element (usually a system prompt): clear it and wait for it to be tappable.
        let deadline = Date().addingTimeInterval(5)
        while !el.isHittable && Date() < deadline {
            if !dismissSystemPrompts() { Thread.sleep(forTimeInterval: 0.3) }
        }
        guard el.isHittable else {
            XCTFail("[\(name)] \(id) exists but stays covered", file: file, line: line)
            return false
        }
        el.tap()
        return true
    }

    /// Replaces a field's contents. Deletes as many characters as the field holds (secure fields report
    /// one bullet per character; empty fields report their placeholder, which is harmless to over-delete).
    func type(_ id: String, _ text: String, file: StaticString = #filePath, line: UInt = #line) {
        guard tap(id, file: file, line: line) else { return }
        let el = element(id)
        let current = (el.value as? String) ?? ""
        let delete = String(repeating: XCUIKeyboardKey.delete.rawValue, count: current.count + 2)
        el.typeText(delete + text)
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
