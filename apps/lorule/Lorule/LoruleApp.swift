import SwiftUI

@main
struct LoruleApp: App {
    @State private var app = AppModel()
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(app)
                .preferredColorScheme(.light)
                // Plain white whenever the app isn't active (app switcher open, or in the background), so the
                // snapshot iOS saves for the app switcher shows no balance (B-20, SEC-APP-SWITCHER).
                .overlay {
                    if scenePhase != .active {
                        Color.white.ignoresSafeArea()
                    }
                }
        }
    }
}

/// Login replaces itself with the Portfolio stack (no back button to Login), as in SPEC.md.
struct RootView: View {
    @Environment(AppModel.self) private var app

    var body: some View {
        @Bindable var app = app
        Group {
            if app.signedIn {
                NavigationStack(path: $app.path) {
                    PortfolioView()
                        .navigationDestination(for: Route.self) { route in
                            destination(for: route)
                        }
                }
            } else {
                LoginView()
            }
        }
        .tint(Theme.primary)
    }

    @ViewBuilder
    private func destination(for route: Route) -> some View {
        switch route {
        case .buy(let symbol):
            if let asset = Contract.fixtures.asset(symbol) {
                BuyView(asset: asset)
            } else {
                Screen { Text(verbatim: L("error.unknownAsset")) }
            }
        case .review(let symbol, let amountCents):
            if let asset = Contract.fixtures.asset(symbol), amountCents > 0 {
                ReviewView(asset: asset, amountCents: amountCents)
            } else {
                Screen { Text(verbatim: L("error.invalidOrder")) }
            }
        }
    }
}
