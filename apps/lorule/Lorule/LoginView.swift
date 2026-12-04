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
                    .font(.system(size: 44))
                    .foregroundStyle(Theme.gold)
                Text(verbatim: "Lorule Wallet")
                    .font(.system(size: 34, weight: .bold))
                    .foregroundStyle(Theme.primary)
                    .accessibilityAddTraits(.isHeader)
                    .accessibilityIdentifier(ids.appTitle)
                Text(verbatim: "Demo: \(user.email) / \(user.password)")
                    .font(.system(size: 15))
                    .foregroundStyle(Theme.muted)
                    .accessibilityIdentifier(ids.loginDemoHint)
            }
            .frame(maxWidth: .infinity)
            .padding(.top, 48)
            .padding(.bottom, 24)

            TextField("Email", text: $email)
                .keyboardType(.emailAddress)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .textContentType(.username)
                .inputField()
                .accessibilityIdentifier(ids.loginEmailInput)

            SecureField("Password", text: $password)
                .textContentType(.password)
                .onSubmit(submit)
                .inputField()
                .accessibilityIdentifier(ids.loginPasswordInput)

            if let error {
                Text(verbatim: error)
                    .font(.system(size: 15))
                    .foregroundStyle(Theme.error)
                    .accessibilityIdentifier(ids.loginErrorText)
            }

            Button("Sign in", action: submit)
                .buttonStyle(GuardianButtonStyle())
                .accessibilityIdentifier(ids.loginSubmitButton)
        }
    }

    private func submit() {
        let trimmed = email.trimmingCharacters(in: .whitespacesAndNewlines)
        if trimmed.isEmpty || password.isEmpty {
            error = "Enter your email and password."
            return
        }
        if trimmed.lowercased() != user.email || password != user.password {
            error = "Incorrect email or password."
            return
        }
        error = nil
        app.signIn()
    }
}
