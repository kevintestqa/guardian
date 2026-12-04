import SwiftUI

/// Same palette and shapes as Hyrule's components/ui.tsx.
enum Theme {
    static let bg = Color(hex: 0xF4F6F2)
    static let card = Color.white
    static let text = Color(hex: 0x1A1F1C)
    static let muted = Color(hex: 0x5D6B63)
    static let primary = Color(hex: 0x1E6B45) // Hyrule green
    static let gold = Color(hex: 0xC9A227)
    static let error = Color(hex: 0xB3261E)
    static let border = Color(hex: 0xE1E6E0)
}

extension Color {
    init(hex: UInt32) {
        self.init(
            red: Double((hex >> 16) & 0xFF) / 255,
            green: Double((hex >> 8) & 0xFF) / 255,
            blue: Double(hex & 0xFF) / 255
        )
    }
}

struct GuardianButtonStyle: ButtonStyle {
    var secondary = false
    var compact = false
    @Environment(\.isEnabled) private var isEnabled

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.system(size: 16, weight: .semibold))
            .foregroundStyle(secondary ? Theme.primary : .white)
            .frame(maxWidth: compact ? nil : .infinity)
            .padding(.vertical, compact ? 8 : 14)
            .padding(.horizontal, compact ? 14 : 18)
            .background(secondary ? Color.clear : Theme.primary, in: RoundedRectangle(cornerRadius: 12))
            .overlay {
                if secondary { RoundedRectangle(cornerRadius: 12).stroke(Theme.primary, lineWidth: 1) }
            }
            .opacity(!isEnabled ? 0.4 : configuration.isPressed ? 0.8 : 1)
    }
}

extension View {
    func card() -> some View {
        padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Theme.card, in: RoundedRectangle(cornerRadius: 16))
            .overlay(RoundedRectangle(cornerRadius: 16).stroke(Theme.border, lineWidth: 0.5))
    }

    func inputField(fontSize: CGFloat = 17, weight: Font.Weight = .regular) -> some View {
        font(.system(size: fontSize, weight: weight))
            .foregroundStyle(Theme.text)
            .padding(.horizontal, 14)
            .padding(.vertical, 12)
            .background(Theme.card, in: RoundedRectangle(cornerRadius: 12))
            .overlay(RoundedRectangle(cornerRadius: 12).stroke(Theme.border, lineWidth: 1))
    }

}

/// Scrollable screen body, like Hyrule's <Screen>.
struct Screen<Content: View>: View {
    @ViewBuilder let content: Content

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) { content }
                .padding(20)
        }
        .scrollDismissesKeyboard(.interactively)
        .background(Theme.bg)
    }
}

struct SectionLabel: View {
    let text: String
    var body: some View {
        Text(verbatim: text)
            .textCase(.uppercase)
            .font(.system(size: 13, weight: .semibold))
            .foregroundStyle(Theme.muted)
    }
}
