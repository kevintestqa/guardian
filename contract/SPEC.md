# Hyrule / Lorule app spec (contract v1)

Both apps implement this spec exactly. Hyrule is the React Native "legacy" app and Lorule is the SwiftUI "native rewrite." Any behavior difference between them is a **parity defect**.

- Element IDs: [`accessibility-ids.json`](accessibility-ids.json)
- Fake data and rules: [`fixtures.json`](fixtures.json)

## Bundle IDs

| App | Stack | Bundle ID |
|---|---|---|
| Hyrule | React Native (Expo) | `com.lorule.hyrule` |
| Lorule | SwiftUI | `com.lorule.native` |

## Flow

```
Login ──sign in──▶ Portfolio ──Buy (asset)──▶ Buy ──Review order──▶ Review ──Confirm──▶ Order complete ──Done──▶ Portfolio
  ▲                    │
  └──── Sign out ──────┘
```

Navigation is a native stack. Login replaces itself with Portfolio, so there's no back button to Login. Sign out replaces the stack with Login. Done returns to Portfolio.

## Screens

### 1. Login (no navigation header)
- `app_title`: "Hyrule Wallet" (Lorule shows "Lorule Wallet". This is the **only** allowed text difference.)
- `login_demo_hint`: "Demo: link@hyrule.test / triforce"
- `login_email_input`: email keyboard, no autocapitalize or autocorrect
- `login_password_input`: secure entry
- `login_submit_button`: "Sign in"
- `login_error_text`: shown only after a failed attempt:
  - Either field empty after trimming the email: **"Enter your email and password."**
  - Credentials don't match the fixture (email compared case-insensitively after trimming, password exact): **"Incorrect email or password."**

### 2. Portfolio (header title "Portfolio", no back button)
- `portfolio_total_text`: total value = cash + sum of holding values, formatted as USD
- `portfolio_cash_text`: "Cash " + cash formatted, e.g. "Cash $2,500.00"
- One row per asset, in fixture order:
  - `asset_row_<SYM>`: container (not a single combined accessibility element; its children stay individually queryable)
  - `asset_qty_<SYM>`: quantity + symbol, e.g. "120 RUP"
  - `asset_value_<SYM>`: holding value, e.g. "$150.00"
  - `asset_buy_<SYM>`: "Buy" button that opens Buy for that asset. Its **accessibility label** is "Buy <name>" (e.g. "Buy Rupee") so VoiceOver users can tell the three buttons apart; the visible text stays "Buy".
- `sign_out_button`: "Sign out". Returns to Login. Cash, holdings and the order counter are kept until the app relaunches. **Replaced by D10 (LRL-34): signing out will clear all user data. Both apps change with LRL-35; until then this line describes current behavior.**

### 3. Buy (header title "Buy <name>", back button allowed)
- `buy_price_text`: "1 <SYM> = <price>", e.g. "1 RUP = $1.25"
- `buy_cash_text`: "Available <cash>", e.g. "Available $2,500.00"
- `buy_amount_input`: USD amount, decimal keypad, placeholder "0.00"
- `buy_estimate_text`: "You get <qty> <SYM>", shown only when the amount is valid
- `buy_fee_text`: "Fee <fee>", shown only when the amount is valid
- `buy_error_text`: shown only when the input is non-empty and invalid
- `buy_review_button`: "Review order", **disabled** unless the amount is valid

Amount validation, checked in this order:
1. Must match `^\d+(<sep>\d{1,2})?$` → otherwise **"Enter a valid amount."** `<sep>` is the decimal separator of the user's region, which is what the decimal keypad types: `.` in en_US, `,` in de_DE, en_DE and es_ES; `.` in es_MX and ja_JP (D12, LRL-12). The other separator is invalid: in de_DE `.` groups thousands, so "1.500" is ambiguous. Money is still displayed in the US format below in every region; localized display is later LRL-12 work. Per-locale cases: `contract/locales.json`.
2. amount ≥ `minBuyCents` → otherwise **"Minimum buy is $1.00."**
3. amount + fee ≤ cash → otherwise **"Not enough cash. Available $X."** (X = current cash formatted)

### 4. Review (header title "Review order", back button allowed until confirmed)
- `review_asset_text`: "<name> (<SYM>)"
- `review_amount_text`: amount formatted
- `review_fee_text`: fee formatted
- `review_total_text`: amount + fee formatted
- `review_qty_text`: "<qty> <SYM>"
- `review_confirm_button`: "Confirm purchase"

After confirming, the same screen shows the completed state. The back button and swipe-back are disabled.
- `order_success_text`: "Purchase complete"
- `order_id_text`: order ID, e.g. "ORD-0001"
- `order_done_button`: "Done", which returns to Portfolio with updated cash and holdings

## Accessibility rules
- **Unique button labels:** at every screen, no two enabled buttons share the same accessibility label (WCAG 2.2 SC 2.4.6). Checked by the Mirror of Twilight as a `SPEC_VIOLATION`. Promoted from Saria's finding A11Y-LABEL-UNIQUE (LRL-11).

## Security rules
- **Privacy cover:** whenever the app isn't active (the app switcher is open, or the app is in the background), a plain white screen covers everything, so the snapshot iOS saves for the app switcher shows no balance, holdings or email. Owner's decision (2026-12-20), fixing B-20 (LRL-43). Checked by Impa (SEC-APP-SWITCHER).

## Math (integers only, no floating point)

| Value | Formula |
|---|---|
| fee (cents) | `max(minFeeCents, floor((amountCents + 50) / 100))` (1%, half-up) |
| quantity (micros) | `floor(amountCents × 1,000,000 / priceCents)` |
| holding value (cents) | `floor(holdingMicros × priceCents / 1,000,000)` |
| cash after buy | `cash − (amountCents + fee)` |
| order ID | `ORD-` + counter zero-padded to 4 digits; starts at 1 on every app launch |

## Formatting
- **USD:** `$` + whole dollars with `,` thousands separators + `.` + exactly 2 decimals. Example: `$3,112.05`.
- **Quantity:** micros ÷ 1,000,000 with up to 6 decimals, trailing zeros removed, and no trailing `.`. Examples: `120`, `0.5`, `0.118694`.

## Reference values (fresh launch)

| Check | Expected |
|---|---|
| Portfolio total | `$3,112.05` |
| Cash | `Cash $2,500.00` |
| RUP row | `120 RUP`, `$150.00` |
| KOR row | `12 KOR`, `$40.80` |
| TRI row | `0.5 TRI`, `$421.25` |
| Buy $50 of RUP | fee `$0.99`, you get `40 RUP`, total `$50.99` |
| Then Portfolio | total `$3,111.06`, `Cash $2,449.01`, `160 RUP`, `$200.00`; order ID `ORD-0001` |
| Buy $100 of TRI | fee `$1.00`, you get `0.118694 TRI` |
| Buy $0.50 | "Minimum buy is $1.00." |
| Buy $3000 | "Not enough cash. Available $2,500.00." |
| Buy `abc` or `1.234` | "Enter a valid amount." |
