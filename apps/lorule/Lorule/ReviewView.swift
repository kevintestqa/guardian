import SwiftUI

/// Review + confirm. After confirming it shows the completed order.
struct ReviewView: View {
    let asset: Asset
    let amountCents: Int
    @Environment(AppModel.self) private var app
    @State private var orderId: String?
    @State private var submitting = false // blocks a fast double tap from buying twice
    private let ids = Contract.ids

    var body: some View {
        let fee = Money.fee(amountCents)
        Screen {
            if let orderId {
                VStack(spacing: 8) {
                    Text(verbatim: "✦")
                        .scaledFont(44)
                        .foregroundStyle(Theme.gold)
                        .accessibilityHidden(true) // decorative (B-07)
                    Text(verbatim: "Purchase complete")
                        .scaledFont(26, weight: .bold)
                        .foregroundStyle(Theme.text)
                        .accessibilityAddTraits(.isHeader)
                        .accessibilityIdentifier(ids.orderSuccessText)
                    Text(verbatim: orderId)
                        .scaledFont(15)
                        .foregroundStyle(Theme.muted)
                        .accessibilityIdentifier(ids.orderIdText)
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 16)
                .card()

                Button("Done") { app.path.removeAll() }
                    .buttonStyle(GuardianButtonStyle())
                    .accessibilityIdentifier(ids.orderDoneButton)
            } else {
                Line(label: "Asset", value: "\(asset.name) (\(asset.symbol))", id: ids.reviewAssetText)
                Line(label: "Amount", value: Money.usd(amountCents), id: ids.reviewAmountText)
                Line(label: "Fee", value: Money.usd(fee), id: ids.reviewFeeText)
                Line(label: "Total", value: Money.usd(amountCents + fee), id: ids.reviewTotalText)
                Line(
                    label: "You get",
                    value: "\(Money.qty(Money.qtyMicros(amountCents, priceCents: asset.priceCents))) \(asset.symbol)",
                    id: ids.reviewQtyText
                )

                Button("Confirm purchase", action: confirm)
                    .buttonStyle(GuardianButtonStyle())
                    .accessibilityIdentifier(ids.reviewConfirmButton)
            }
        }
        .navigationTitle("Review order")
        .navigationBarTitleDisplayMode(.inline)
        // Hiding the back button also disables swipe-back, as SPEC.md requires after confirming.
        .navigationBarBackButtonHidden(orderId != nil)
    }

    private func confirm() {
        guard !submitting else { return }
        submitting = true
        orderId = app.buy(symbol: asset.symbol, amountCents: amountCents)
        if orderId == nil { submitting = false }
    }
}

private struct Line: View {
    let label: String
    let value: String
    let id: String

    var body: some View {
        HStack {
            Text(verbatim: label)
                .scaledFont(15)
                .foregroundStyle(Theme.muted)
            Spacer()
            Text(verbatim: value)
                .scaledFont(16, weight: .semibold)
                .foregroundStyle(Theme.text)
                .accessibilityIdentifier(id)
        }
        .card()
    }
}
