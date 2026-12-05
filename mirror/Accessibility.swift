import XCTest

/// Accessibility evidence for the Sages (LRL-11): what VoiceOver users would encounter at a checkpoint,
/// plus Apple's built-in accessibility audit. Captured only when MIRROR_A11Y=1; it never fails the suite.
struct A11yElement: Codable {
    let type: String
    let identifier: String
    let label: String
    let value: String
    let enabled: Bool
    let frame: [Int] // x, y, width, height in points
}

struct A11yIssue: Codable {
    let auditType: String
    let summary: String
    let detail: String
    let elementType: String?
    let elementIdentifier: String?
    let elementLabel: String?
}

struct A11yCapture: Codable {
    /// Elements in approximate reading order (top-to-bottom, then left-to-right).
    let elements: [A11yElement]
    let audit: [A11yIssue]
    let auditError: String?
}

extension AppDriver {
    func captureAccessibility() -> A11yCapture {
        let (issues, error) = runAudit()
        return A11yCapture(elements: accessibilityElements(), audit: issues, auditError: error)
    }

    private func accessibilityElements() -> [A11yElement] {
        guard let root = try? app.snapshot() else { return [] }
        let meaningful: Set<XCUIElement.ElementType> = [
            .button, .staticText, .textField, .secureTextField, .image, .link, .switch, .slider, .cell,
        ]
        var out: [A11yElement] = []

        func walk(_ node: XCUIElementSnapshot) {
            if node.elementType == .keyboard { return } // the system keyboard isn't app content
            let isContainerWithID = node.elementType == .other && !node.identifier.isEmpty
            if meaningful.contains(node.elementType) || isContainerWithID {
                let f = node.frame
                out.append(A11yElement(
                    type: Self.typeName(node.elementType), identifier: node.identifier, label: node.label,
                    value: (node.value as? String) ?? "", enabled: node.isEnabled,
                    frame: [Int(f.minX), Int(f.minY), Int(f.width), Int(f.height)]))
            }
            node.children.forEach(walk)
        }
        walk(root)
        // RN and SwiftUI build different view trees; sort by position so reading order is comparable.
        return out.sorted { ($0.frame[1], $0.frame[0]) < ($1.frame[1], $1.frame[0]) }
    }

    private func runAudit() -> ([A11yIssue], String?) {
        var issues: [A11yIssue] = []
        do {
            try app.performAccessibilityAudit { issue in
                let el = issue.element
                let exists = el?.exists ?? false
                issues.append(A11yIssue(
                    auditType: Self.auditName(issue.auditType),
                    summary: issue.compactDescription,
                    detail: issue.detailedDescription,
                    elementType: exists ? Self.typeName(el!.elementType) : nil,
                    elementIdentifier: exists ? el!.identifier : nil,
                    elementLabel: exists ? el!.label : nil))
                return true // record, don't fail: Sages are advisory
            }
            return (issues, nil)
        } catch {
            return (issues, String(describing: error))
        }
    }

    static func auditName(_ t: XCUIAccessibilityAuditType) -> String {
        let names: [(XCUIAccessibilityAuditType, String)] = [
            (.contrast, "contrast"), (.elementDetection, "elementDetection"), (.hitRegion, "hitRegion"),
            (.sufficientElementDescription, "sufficientElementDescription"), (.dynamicType, "dynamicType"),
            (.textClipped, "textClipped"), (.trait, "trait"),
        ]
        let matched = names.filter { t.contains($0.0) }.map(\.1)
        return matched.isEmpty ? "other(\(t.rawValue))" : matched.joined(separator: "+")
    }

    static func typeName(_ t: XCUIElement.ElementType) -> String {
        switch t {
        case .button: "button"
        case .staticText: "staticText"
        case .textField: "textField"
        case .secureTextField: "secureTextField"
        case .image: "image"
        case .link: "link"
        case .switch: "switch"
        case .slider: "slider"
        case .cell: "cell"
        case .other: "other"
        case .navigationBar: "navigationBar"
        case .key: "key"
        case .keyboard: "keyboard"
        default: "type\(t.rawValue)"
        }
    }
}
