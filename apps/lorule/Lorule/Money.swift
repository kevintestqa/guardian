import Foundation

/// Integer-only money math, matching contract/SPEC.md ("Math" and "Formatting") and Hyrule's money.ts.
enum Money {
    static let microsPerUnit = 1_000_000
    private static var rules: Rules { Contract.fixtures.rules }

    static func usd(_ cents: Int) -> String {
        let dollars = String(cents / 100)
        var grouped = ""
        for (i, ch) in dollars.reversed().enumerated() {
            if i > 0 && i % 3 == 0 { grouped.append(",") }
            grouped.append(ch)
        }
        let rem = cents % 100
        return "$" + String(grouped.reversed()) + "." + (rem < 10 ? "0\(rem)" : "\(rem)")
    }

    static func qty(_ micros: Int) -> String {
        let whole = micros / microsPerUnit
        var frac = String(micros % microsPerUnit)
        frac = String(repeating: "0", count: 6 - frac.count) + frac
        while frac.hasSuffix("0") { frac.removeLast() }
        return frac.isEmpty ? "\(whole)" : "\(whole).\(frac)"
    }

    static func fee(_ amountCents: Int) -> Int {
        max(rules.minFeeCents, (amountCents + 50) / 100)
    }

    static func qtyMicros(_ amountCents: Int, priceCents: Int) -> Int {
        amountCents * microsPerUnit / priceCents
    }

    static func holdingValue(_ holdingMicros: Int, priceCents: Int) -> Int {
        holdingMicros * priceCents / microsPerUnit
    }

    static func orderId(_ n: Int) -> String {
        let digits = String(n)
        return rules.orderIdPrefix + String(repeating: "0", count: max(0, rules.orderIdDigits - digits.count)) + digits
    }

    enum AmountCheck: Equatable {
        case empty
        case invalid(String)
        case valid(amountCents: Int, feeCents: Int, qtyMicros: Int)
    }

    /// Validates a typed USD amount against the spec's ordered rules.
    /// `decimalSeparator` is the region's, which is what the decimal keypad types (D12): "," in de_DE.
    static func check(_ typed: String, priceCents: Int, cashCents: Int,
                      decimalSeparator: String = Locale.current.decimalSeparator ?? ".") -> AmountCheck {
        if typed.isEmpty { return .empty }
        // Only the region's separator is accepted: in de_DE "." groups thousands, so "1.500" is ambiguous.
        if decimalSeparator != ".", typed.contains(".") { return .invalid("Enter a valid amount.") }
        let input = typed.replacingOccurrences(of: decimalSeparator, with: ".")
        // ASCII digits only, like JavaScript's \d (Swift's \d would also accept e.g. Arabic-Indic digits).
        guard input.wholeMatch(of: /\d+(\.\d{1,2})?/.asciiOnlyDigits()) != nil else {
            return .invalid("Enter a valid amount.")
        }

        let parts = input.split(separator: ".", omittingEmptySubsequences: false)
        let fracDigits = parts.count > 1 ? String(parts[1]) : ""
        let frac = Int(fracDigits.padding(toLength: 2, withPad: "0", startingAt: 0)) ?? 0
        let notEnough = AmountCheck.invalid("Not enough cash. Available \(usd(cashCents)).")
        // A whole part too big for Int is certainly more than the available cash.
        guard let whole = Int(parts[0]), whole <= Int.max / 1000 else { return notEnough }

        let amountCents = whole * 100 + frac
        if amountCents < rules.minBuyCents {
            return .invalid("Minimum buy is \(usd(rules.minBuyCents)).")
        }
        let feeCents = fee(amountCents)
        if amountCents + feeCents > cashCents { return notEnough }
        return .valid(amountCents: amountCents, feeCents: feeCents, qtyMicros: qtyMicros(amountCents, priceCents: priceCents))
    }
}
