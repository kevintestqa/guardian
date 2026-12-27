import SwiftUI
import UIKit

/// A UIKit text field whose `description` never contains what the user typed (B-21, LRL-44).
///
/// While an accessibility client is active (VoiceOver, Switch Control, XCUITest), iOS logs the focused field as
/// `com.apple.Accessibility:AXCommon` "Validated first responder: <UITextField …; text = 'w...a' (length = 8) …>",
/// using the field's `description`, and the log line is public. SwiftUI's TextField and SecureField are backed by a
/// plain UITextField, so every keystroke put the first and last character and the length of the password in the
/// device log. Hyrule's fields are logged as `<private>`. Overriding the description is the one thing the app
/// controls: the system's log call stays the same, it just has nothing to print.
final class RedactedUITextField: UITextField {
    override var description: String { redacted }
    override var debugDescription: String { redacted }

    /// `description` isn't main-actor isolated and can be called from any thread, so the secure flag is read only on
    /// the main thread (where the accessibility runtime calls it).
    private nonisolated var redacted: String {
        let secure = Thread.isMainThread ? String(MainActor.assumeIsolated { isSecureTextEntry }) : "?"
        return "<\(type(of: self)): \(Unmanaged.passUnretained(self).toOpaque()); text = <redacted>; secure = \(secure)>"
    }
}

/// Lorule's credential field: a `RedactedUITextField` with the look of `inputField()` (fonts follow Dynamic Type
/// the way `scaledFont` does, relative to `.body`). Use it for any field that can hold a credential.
struct GuardedTextField: UIViewRepresentable {
    let placeholder: String
    @Binding var text: String
    var isSecure = false
    var keyboardType: UIKeyboardType = .default
    var contentType: UITextContentType?
    var accessibilityID: String
    var onSubmit: () -> Void = {}

    @ScaledMetric(relativeTo: .body) private var fontSize: CGFloat = 17

    func makeUIView(context: Context) -> RedactedUITextField {
        let field = RedactedUITextField()
        field.delegate = context.coordinator
        field.addTarget(context.coordinator, action: #selector(Coordinator.changed(_:)), for: .editingChanged)
        field.isSecureTextEntry = isSecure
        field.keyboardType = keyboardType
        field.textContentType = contentType
        field.autocapitalizationType = .none
        field.autocorrectionType = .no
        field.spellCheckingType = .no
        field.returnKeyType = .default
        field.textColor = UIColor(Theme.text)
        field.accessibilityIdentifier = accessibilityID
        field.borderStyle = .none
        field.backgroundColor = .clear
        // Fill the width SwiftUI offers; never grow past it as the text gets longer.
        field.setContentCompressionResistancePriority(.defaultLow, for: .horizontal)
        field.setContentHuggingPriority(.required, for: .vertical)
        return field
    }

    func updateUIView(_ field: RedactedUITextField, context: Context) {
        context.coordinator.parent = self
        if field.text != text { field.text = text }
        let font = UIFont.systemFont(ofSize: fontSize)
        if field.font != font { field.font = font }
        // Placeholder in `muted`, like Hyrule's placeholderTextColor (B-02).
        field.attributedPlaceholder = NSAttributedString(
            string: placeholder, attributes: [.foregroundColor: UIColor(Theme.muted), .font: font])
    }

    func sizeThatFits(_ proposal: ProposedViewSize, uiView: RedactedUITextField, context: Context) -> CGSize? {
        let height = uiView.intrinsicContentSize.height
        return CGSize(width: proposal.width ?? uiView.intrinsicContentSize.width, height: height)
    }

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    final class Coordinator: NSObject, UITextFieldDelegate {
        var parent: GuardedTextField
        init(_ parent: GuardedTextField) { self.parent = parent }

        @objc func changed(_ field: UITextField) { parent.text = field.text ?? "" }

        /// Return ends editing, as SwiftUI's TextField and Hyrule's single-line TextInput do, then submits.
        func textFieldShouldReturn(_ field: UITextField) -> Bool {
            field.resignFirstResponder()
            parent.onSubmit()
            return true
        }
    }
}
