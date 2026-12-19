import SwiftUI

struct LoginView: View {
    @Environment(AppModel.self) private var app
    @State private var email = ""
    @State private var password = ""
    @State private var error: String?

    private let ids = Contract.ids
    private let user = Contract.fixtures.user

    var body: some View {
        Screen {
            VStack(spacing: 6) {
                Text(verbatim: "▲")
                    .scaledFont(44)
                    .foregroundStyle(Theme.gold)
                    .accessibilityHidden(true) // decorative (B-07)
                Text(verbatim: L("login.title"))
                    .scaledFont(34, weight: .bold)
                    .titleFits()
                    .foregroundStyle(Theme.primary)
                    .accessibilityAddTraits(.isHeader)
                    .accessibilityIdentifier(ids.appTitle)
                Text(verbatim: L("login.demoHint", user.email, user.password))
                    .scaledFont(15)
                    .foregroundStyle(Theme.muted)
                    .accessibilityIdentifier(ids.loginDemoHint)
            }
            .frame(maxWidth: .infinity)
            .padding(.top, 48)
            .padding(.bottom, 24)

            TextField(L("login.email"), text: $email, prompt: Theme.placeholder(L("login.email")))
                .keyboardType(.emailAddress)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .textContentType(.username)
                .inputField()
                .accessibilityIdentifier(ids.loginEmailInput)

            SecureField(L("login.password"), text: $password, prompt: Theme.placeholder(L("login.password")))
                .textContentType(.password)
                .onSubmit(submit)
                .inputField()
                .accessibilityIdentifier(ids.loginPasswordInput)

            if let error {
                Text(verbatim: error)
                    .scaledFont(15)
                    .foregroundStyle(Theme.error)
                    .accessibilityIdentifier(ids.loginErrorText)
            }

            Button(L("login.signIn"), action: submit)
                .buttonStyle(GuardianButtonStyle())
                .accessibilityIdentifier(ids.loginSubmitButton)
        }
    }

    private func submit() {
        let trimmed = email.trimmingCharacters(in: .whitespacesAndNewlines)
        if trimmed.isEmpty || password.isEmpty {
            error = L("login.error.missing")
            return
        }
        if trimmed.lowercased() != user.email || password != user.password {
            error = L("login.error.wrong")
            return
        }
        error = nil
        app.signIn()
    }
}
