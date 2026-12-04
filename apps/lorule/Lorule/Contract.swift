import Foundation

/// Shared contract, bundled from the repo-root /contract folder (same files Hyrule imports).
/// Decoding is strict: a missing key crashes at launch, so the app can't silently drift from the contract.
struct AccessibilityIDs: Decodable, Sendable {
    let appTitle: String

    let loginEmailInput: String
    let loginPasswordInput: String
    let loginSubmitButton: String
    let loginErrorText: String
    let loginDemoHint: String

    let portfolioTotalText: String
    let portfolioCashText: String
    let assetRowPrefix: String
    let assetQtyPrefix: String
    let assetValuePrefix: String
    let assetBuyButtonPrefix: String
    let signOutButton: String

    let buyPriceText: String
    let buyCashText: String
    let buyAmountInput: String
    let buyEstimateText: String
    let buyFeeText: String
    let buyErrorText: String
    let buyReviewButton: String

    let reviewAssetText: String
    let reviewAmountText: String
    let reviewFeeText: String
    let reviewTotalText: String
    let reviewQtyText: String
    let reviewConfirmButton: String

    let orderSuccessText: String
    let orderIdText: String
    let orderDoneButton: String
}

struct Asset: Decodable, Sendable, Hashable, Identifiable {
    let symbol: String
    let name: String
    let priceCents: Int
    let holdingMicros: Int
    var id: String { symbol }
}

struct Rules: Decodable, Sendable {
    let minBuyCents: Int
    let feePercent: Int
    let minFeeCents: Int
    let orderIdPrefix: String
    let orderIdDigits: Int
}

struct DemoUser: Decodable, Sendable {
    let email: String
    let password: String
    let displayName: String
}

struct Fixtures: Decodable, Sendable {
    let user: DemoUser
    let cashCents: Int
    let assets: [Asset]
    let rules: Rules

    func asset(_ symbol: String) -> Asset? {
        assets.first { $0.symbol == symbol }
    }
}

enum Contract {
    private struct IDsFile: Decodable { let ids: AccessibilityIDs }

    static let ids: AccessibilityIDs = load("accessibility-ids", as: IDsFile.self).ids
    static let fixtures: Fixtures = load("fixtures", as: Fixtures.self)

    private static func load<T: Decodable>(_ name: String, as type: T.Type) -> T {
        guard let url = Bundle.main.url(forResource: name, withExtension: "json") else {
            fatalError("Contract file \(name).json is missing from the app bundle")
        }
        do {
            return try JSONDecoder().decode(T.self, from: Data(contentsOf: url))
        } catch {
            fatalError("Contract file \(name).json doesn't match the app: \(error)")
        }
    }
}
