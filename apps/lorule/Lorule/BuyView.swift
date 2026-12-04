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
                Text(verbatim: "1 \(asset.symbol) = \(Money.usd(asset.priceCents))")
                    .font(.system(size: 16))
                    .foregroundStyle(Theme.text)
                    .accessibilityIdentifier(ids.buyPriceText)
                Text(verbatim: "Available \(Money.usd(app.cashCents))")
                    .font(.system(size: 15))
                    .foregroundStyle(Theme.muted)
                    .accessibilityIdentifier(ids.buyCashText)
            }
            .card()

            SectionLabel(text: "Amount (USD)")
            TextField("0.00", text: $input)
                .keyboardType(.decimalPad)
                .focused($amountFocused)
                .inputField(fontSize: 28, weight: .semibold)
                .accessibilityIdentifier(ids.buyAmountInput)

            switch check {
            case .valid(_, let feeCents, let qtyMicros):
                VStack(alignment: .leading, spacing: 8) {
                    Text(verbatim: "You get \(Money.qty(qtyMicros)) \(asset.symbol)")
                        .font(.system(size: 16))
                        .foregroundStyle(Theme.text)
                        .accessibilityIdentifier(ids.buyEstimateText)
                    Text(verbatim: "Fee \(Money.usd(feeCents))")
                        .font(.system(size: 15))
                        .foregroundStyle(Theme.muted)
                        .accessibilityIdentifier(ids.buyFeeText)
                }
                .card()
            case .invalid(let message):
                Text(verbatim: message)
                    .font(.system(size: 15))
                    .foregroundStyle(Theme.error)
                    .accessibilityIdentifier(ids.buyErrorText)
            case .empty:
                EmptyView()
            }

            Button("Review order", action: review)
                .buttonStyle(GuardianButtonStyle())
                .disabled(!isValid)
                .accessibilityIdentifier(ids.buyReviewButton)
        }
        .navigationTitle("Buy \(asset.name)")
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
