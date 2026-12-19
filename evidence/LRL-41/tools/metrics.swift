import UIKit
let m = UIFontMetrics(forTextStyle: .body)
for c: UIContentSizeCategory in [.large, .extraExtraExtraLarge, .accessibilityMedium, .accessibilityLarge, .accessibilityExtraLarge, .accessibilityExtraExtraLarge, .accessibilityExtraExtraExtraLarge] {
    let t = UITraitCollection(preferredContentSizeCategory: c)
    let body = UIFont.preferredFont(forTextStyle: .body, compatibleWith: t).pointSize
    let s17 = m.scaledValue(for: 17, compatibleWith: t)
    print(c.rawValue, "body font", body, "scaledValue(17)", String(format: "%.2f", s17), "ratio", String(format: "%.3f", s17 / 17))
}
