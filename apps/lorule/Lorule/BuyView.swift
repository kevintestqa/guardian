import SwiftUI

struct BuyView: View {
    let asset: Asset
    @Environment(AppModel.self) private var app
    @State private var input = ""
    @FocusState private var amountFocused: Bool
    private let ids = Contract.ids

    private var check: Money.AmountCheck {
        Money.check(input, priceCents: asset.priceCents, cashCents: app.cashCents)
    }

    var body: some View {
        Screen {
            VStack(alignment: .leading, spacing: 8) {
                Text(verbatim: L("buy.price", asset.symbol, Money.usd(asset.priceCents)))
                    .scaledFont(16)
                    .foregroundStyle(Theme.text)
                    .accessibilityIdentifier(ids.buyPriceText)
                Text(verbatim: L("buy.available", Money.usd(app.cashCents)))
                    .scaledFont(15)
                    .foregroundStyle(Theme.muted)
                    .accessibilityIdentifier(ids.buyCashText)
            }
            .card()

            SectionLabel(text: L("buy.amountLabel"))
            TextField("0.00", text: $input, prompt: Theme.placeholder("0.00"))
                .keyboardType(.decimalPad)
                .focused($amountFocused)
                .inputField(fontSize: 28, weight: .semibold)
                .accessibilityIdentifier(ids.buyAmountInput)

            switch check {
            case .valid(_, let feeCents, let qtyMicros):
                VStack(alignment: .leading, spacing: 8) {
                    Text(verbatim: L("buy.estimate", Money.qty(qtyMicros), asset.symbol))
                        .scaledFont(16)
                        .foregroundStyle(Theme.text)
                        .accessibilityIdentifier(ids.buyEstimateText)
                    Text(verbatim: L("buy.fee", Money.usd(feeCents)))
                        .scaledFont(15)
                        .foregroundStyle(Theme.muted)
                        .accessibilityIdentifier(ids.buyFeeText)
                }
                .card()
            case .invalid(let message):
                Text(verbatim: message)
                    .scaledFont(15)
                    .foregroundStyle(Theme.error)
                    .accessibilityIdentifier(ids.buyErrorText)
            case .empty:
                EmptyView()
            }

            Button(L("buy.review"), action: review)
                .buttonStyle(GuardianButtonStyle())
                .disabled(!isValid)
                .accessibilityIdentifier(ids.buyReviewButton)
        }
        .navigationTitle(L("buy.title", asset.name))
        .navigationBarTitleDisplayMode(.inline)
        .task {
            // Match Hyrule's autoFocus once the push animation settles.
            try? await Task.sleep(for: .milliseconds(400))
            amountFocused = true
        }
    }

    private var isValid: Bool {
        if case .valid = check { return true }
        return false
    }

    private func review() {
        guard case .valid(let amountCents, _, _) = check else { return }
        app.path.append(.review(symbol: asset.symbol, amountCents: amountCents))
    }
}
