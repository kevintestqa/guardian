import Observation

enum Route: Hashable {
    case buy(symbol: String)
    case review(symbol: String, amountCents: Int)
}

/// In-memory wallet + navigation. Resets on every launch so tests always start from the fixtures.
@MainActor
@Observable
final class AppModel {
    private(set) var signedIn = false
    private(set) var cashCents = Contract.fixtures.cashCents
    private(set) var holdings: [String: Int] = Dictionary(
        uniqueKeysWithValues: Contract.fixtures.assets.map { ($0.symbol, $0.holdingMicros) }
    )
    private var orderCount = 0
    var path: [Route] = []

    var totalCents: Int {
        cashCents + Contract.fixtures.assets.reduce(0) { sum, asset in
            sum + Money.holdingValue(holdings[asset.symbol, default: 0], priceCents: asset.priceCents)
        }
    }

    func signIn() { signedIn = true }

    func signOut() {
        path = []
        signedIn = false
    }

    /// Executes a buy and returns the new order ID, or nil if the asset is unknown or cash is short.
    func buy(symbol: String, amountCents: Int) -> String? {
        guard let asset = Contract.fixtures.asset(symbol) else { return nil }
        let total = amountCents + Money.fee(amountCents)
        guard total <= cashCents else { return nil }
        cashCents -= total
        holdings[symbol, default: 0] += Money.qtyMicros(amountCents, priceCents: asset.priceCents)
        orderCount += 1
        return Money.orderId(orderCount)
    }
}
