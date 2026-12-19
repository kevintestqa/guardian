import Foundation

/// The shared contract as the parity suite sees it. Loaded from the JSON files bundled into the test target.
struct MirrorContract {
    struct Checkpoint: Decodable {
        let name: String
        let expect: [String: String]
        let absent: [String]?
    }

    private struct IDsFile: Decodable { let ids: [String: String] }
    private struct FixturesFile: Decodable {
        struct Asset: Decodable { let symbol: String }
        struct User: Decodable { let email: String; let password: String }
        let assets: [Asset]
        let user: User
    }
    private struct CheckpointsFile: Decodable {
        struct Rule: Decodable { let enabled: Bool }
        let allowedParityDiffs: [String]
        let rules: [String: Rule]?
        let checkpoints: [Checkpoint]
    }

    let ids: [String: String]
    let symbols: [String]
    let user: (email: String, password: String)
    let checkpoints: [String: Checkpoint]
    let checkpointOrder: [String]
    let allowedParityDiffs: Set<String>
    /// Contract IDs of buttons (keys ending in "Button", prefix IDs expanded).
    let buttonIDs: Set<String>
    let uniqueButtonLabels: Bool

    /// Every concrete ID that can appear on screen (prefix IDs expanded with each asset symbol).
    let allScreenIDs: [String]

    /// Decodes a contract JSON file bundled into the test target.
    static func decode<T: Decodable>(_ name: String, as: T.Type) throws -> T {
        guard let url = Bundle(for: MirrorBundleToken.self).url(forResource: name, withExtension: "json") else {
            throw NSError(domain: "Mirror", code: 1, userInfo: [NSLocalizedDescriptionKey: "\(name).json not bundled"])
        }
        return try JSONDecoder().decode(T.self, from: Data(contentsOf: url))
    }

    /// `checkpoints` names the expected-values file: "checkpoints", or "checkpoints-pseudo" (generated, en-XA).
    static func load(checkpoints: String = "checkpoints") throws -> MirrorContract {
        let ids = try decode("accessibility-ids", as: IDsFile.self).ids
        let fixtures = try decode("fixtures", as: FixturesFile.self)
        let cps = try decode(checkpoints, as: CheckpointsFile.self)
        return MirrorContract(ids: ids, fixtures: fixtures, checkpointsFile: cps)
    }

    private init(ids: [String: String], fixtures: FixturesFile, checkpointsFile: CheckpointsFile) {
        self.ids = ids
        symbols = fixtures.assets.map(\.symbol)
        user = (fixtures.user.email, fixtures.user.password)
        checkpoints = Dictionary(uniqueKeysWithValues: checkpointsFile.checkpoints.map { ($0.name, $0) })
        checkpointOrder = checkpointsFile.checkpoints.map(\.name)
        allowedParityDiffs = Set(checkpointsFile.allowedParityDiffs)
        uniqueButtonLabels = checkpointsFile.rules?["uniqueButtonLabels"]?.enabled ?? false
        var buttons: Set<String> = []
        for (key, value) in ids where key.contains("Button") {
            if key.hasSuffix("Prefix") {
                fixtures.assets.forEach { buttons.insert(value + $0.symbol) }
            } else {
                buttons.insert(value)
            }
        }
        buttonIDs = buttons

        var all: [String] = []
        for (key, value) in ids.sorted(by: { $0.key < $1.key }) {
            if key.hasSuffix("Prefix") {
                all += fixtures.assets.map { value + $0.symbol }
            } else {
                all.append(value)
            }
        }
        allScreenIDs = all
    }

    /// Contract ID by its key name, e.g. `id("buyAmountInput")`. Crashes on unknown keys so typos fail fast.
    func id(_ key: String, _ symbol: String? = nil) -> String {
        guard let value = ids[key] else { fatalError("Unknown contract key \(key)") }
        return value + (symbol ?? "")
    }
}

/// contract/boundaries.json (LRL-31): amounts typed on the Buy screen, plus one purchase that spends all cash.
/// Checked against the spec by scripts/boundaries-check.py before the Mirror ever runs it.
struct BoundaryTable: Decodable {
    struct Row: Decodable {
        let name: String
        let asset: String
        let input: String
        let expect: [String: String]
        let absent: [String]?
        var checkpoint: MirrorContract.Checkpoint { .init(name: name, expect: expect, absent: absent) }
    }
    struct CashEdgePurchase: Decodable {
        let asset: String
        let input: String
        let followUpInput: String
        let checkpoints: [MirrorContract.Checkpoint]
        /// Expected checkpoint by name. Crashes on unknown names so a typo fails fast.
        func checkpoint(_ name: String) -> MirrorContract.Checkpoint {
            guard let cp = checkpoints.first(where: { $0.name == name }) else { fatalError("No edge checkpoint \(name)") }
            return cp
        }
    }
    let rows: [Row]
    let cashEdgePurchase: CashEdgePurchase

    /// Every checkpoint in run order: the rows, then the purchase.
    var checkpoints: [MirrorContract.Checkpoint] { rows.map(\.checkpoint) + cashEdgePurchase.checkpoints }

    static func load() throws -> BoundaryTable { try MirrorContract.decode("boundaries", as: BoundaryTable.self) }
}

/// contract/locales.json (D12): per-locale Buy-amount rows, each locale launched with its own arguments.
struct LocaleTable: Decodable {
    struct Locale: Decodable {
        let name: String
        let launchArguments: [String]
        let rows: [BoundaryTable.Row]
    }
    let locales: [Locale]

    var checkpoints: [MirrorContract.Checkpoint] { locales.flatMap { $0.rows.map(\.checkpoint) } }

    static func load() throws -> LocaleTable { try MirrorContract.decode("locales", as: LocaleTable.self) }
}

/// Anchor class for locating the test bundle.
final class MirrorBundleToken {}
