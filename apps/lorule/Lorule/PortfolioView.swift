import SwiftUI

struct PortfolioView: View {
    @Environment(AppModel.self) private var app
    private let ids = Contract.ids

    var body: some View {
        Screen {
            VStack(alignment: .leading, spacing: 8) {
                SectionLabel(text: "Total balance")
                Text(verbatim: Money.usd(app.totalCents))
                    .scaledFont(34, weight: .bold)
                    .moneyFits()
                    .foregroundStyle(Theme.text)
                    .accessibilityIdentifier(ids.portfolioTotalText)
                Text(verbatim: "Cash \(Money.usd(app.cashCents))")
                    .scaledFont(15)
                    .foregroundStyle(Theme.muted)
                    .accessibilityIdentifier(ids.portfolioCashText)
            }
            .card()

            SectionLabel(text: "Assets")

            ForEach(Contract.fixtures.assets) { asset in
                AssetRow(asset: asset, micros: app.holdings[asset.symbol, default: 0]) {
                    app.path.append(.buy(symbol: asset.symbol))
                }
            }

            Button("Sign out") { app.signOut() }
                .buttonStyle(GuardianButtonStyle(secondary: true))
                .accessibilityIdentifier(ids.signOutButton)
        }
        .navigationTitle("Portfolio")
        .navigationBarTitleDisplayMode(.inline)
        .navigationBarBackButtonHidden(true)
    }
}

private struct AssetRow: View {
    let asset: Asset
    let micros: Int
    let onBuy: () -> Void
    private let ids = Contract.ids
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        // At accessibility text sizes there's no room for one line: stack instead of breaking words (B-14).
        let stacked = typeSize.isAccessibilitySize
        let layout = stacked ? AnyLayout(VStackLayout(alignment: .leading, spacing: 8))
                             : AnyLayout(HStackLayout(spacing: 12))
        layout {
            VStack(alignment: .leading, spacing: 2) {
                Text(verbatim: asset.name)
                    .scaledFont(16, weight: .semibold)
                    .foregroundStyle(Theme.text)
                Text(verbatim: "\(Money.qty(micros)) \(asset.symbol)")
                    .scaledFont(15)
                    .foregroundStyle(Theme.muted)
                    .accessibilityIdentifier(ids.assetQtyPrefix + asset.symbol)
            }
            if !stacked { Spacer() }
            Text(verbatim: Money.usd(Money.holdingValue(micros, priceCents: asset.priceCents)))
                .scaledFont(16)
                .moneyFits()
                .foregroundStyle(Theme.text)
                .accessibilityIdentifier(ids.assetValuePrefix + asset.symbol)
            Button("Buy", action: onBuy)
                .buttonStyle(GuardianButtonStyle(compact: true))
                .accessibilityLabel("Buy \(asset.name)") // visible text stays "Buy" (SPEC.md accessibility rules)
                .accessibilityIdentifier(ids.assetBuyButtonPrefix + asset.symbol)
        }
        .card()
        // A container, not one combined element: children stay individually queryable (SPEC.md).
        .accessibilityElement(children: .contain)
        .accessibilityIdentifier(ids.assetRowPrefix + asset.symbol)
    }
}
