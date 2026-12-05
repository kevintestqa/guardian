# Mirror of Twilight: parity report

## ❌ FAIL: 11 checkpoints · 24 spec violations · 0 parity diffs

| | |
|---|---|
| Device | iPhone 17 Pro / iOS 26.5 |
| Variant | standard |
| Generated | 2026-12-05T15:42:49Z |
| Hyrule (RN) version | 1.0.0 |
| Lorule (SwiftUI) version | 1.0.0 |
| Repo commit at export | e93e66d (uncommitted changes) |

**How to read this:** `SPEC_VIOLATION` = an app doesn't match `contract/checkpoints.json`. `PARITY_DIFF` = Hyrule (RN) and Lorule (SwiftUI) show different things. Both are checked at every checkpoint (decision D6).

## Findings

| Kind | Checkpoint | ID | App | Expected | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_KOR` | Hyrule | Buy Korok Seed | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_RUP` | Hyrule | Buy Rupee | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_TRI` | Hyrule | Buy Triforce Shard | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_KOR` | Lorule | Buy Korok Seed | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_RUP` | Lorule | Buy Rupee | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_TRI` | Lorule | Buy Triforce Shard | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_KOR` | Hyrule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_RUP` | Hyrule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_TRI` | Hyrule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_KOR` | Lorule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_RUP` | Lorule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_TRI` | Lorule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_KOR` | Hyrule | Buy Korok Seed | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_RUP` | Hyrule | Buy Rupee | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_TRI` | Hyrule | Buy Triforce Shard | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_KOR` | Lorule | Buy Korok Seed | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_RUP` | Lorule | Buy Rupee | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_TRI` | Lorule | Buy Triforce Shard | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_KOR` | Hyrule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_RUP` | Hyrule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_TRI` | Hyrule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_KOR` | Lorule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_RUP` | Lorule | unique button label (3 buttons labeled "Buy") | Buy | Buy |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_TRI` | Lorule | unique button label (3 buttons labeled "Buy") | Buy | Buy |

## System prompts dismissed during the run

These are iOS prompts, not app behavior. They're listed so nothing is hidden.

- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"

## Checkpoints

<details><summary>✅ <b>login_empty_submit</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | Lorule Wallet | ℹ️ allowed diff |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | Demo: link@hyrule.test / triforce | ✅ |
| `login_email_input` | – | `<input>` | `<input>` | ✅ |
| `login_error_text` | Enter your email and password. | Enter your email and password. | Enter your email and password. | ✅ |
| `login_password_input` | – | `<input>` | `<input>` | ✅ |
| `login_submit_button` | – | Sign in | Sign in | ✅ |

</details>

<details><summary>✅ <b>login_wrong_password</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | Lorule Wallet | ℹ️ allowed diff |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | Demo: link@hyrule.test / triforce | ✅ |
| `login_email_input` | – | `<input>` | `<input>` | ✅ |
| `login_error_text` | Incorrect email or password. | Incorrect email or password. | Incorrect email or password. | ✅ |
| `login_password_input` | – | `<input>` | `<input>` | ✅ |
| `login_submit_button` | – | Sign in | Sign in | ✅ |

</details>

<details><summary>❌ <b>portfolio_fresh</b> · 15 IDs · 12 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `asset_buy_KOR` | Buy Korok Seed | Buy | Buy | ❌ |
| `asset_buy_RUP` | Buy Rupee | Buy | Buy | ❌ |
| `asset_buy_TRI` | Buy Triforce Shard | Buy | Buy | ❌ |
| `asset_qty_KOR` | 12 KOR | 12 KOR | 12 KOR | ✅ |
| `asset_qty_RUP` | 120 RUP | 120 RUP | 120 RUP | ✅ |
| `asset_qty_TRI` | 0.5 TRI | 0.5 TRI | 0.5 TRI | ✅ |
| `asset_row_KOR` | – | `<present>` | `<present>` | ✅ |
| `asset_row_RUP` | – | `<present>` | `<present>` | ✅ |
| `asset_row_TRI` | – | `<present>` | `<present>` | ✅ |
| `asset_value_KOR` | $40.80 | $40.80 | $40.80 | ✅ |
| `asset_value_RUP` | $150.00 | $150.00 | $150.00 | ✅ |
| `asset_value_TRI` | $421.25 | $421.25 | $421.25 | ✅ |
| `portfolio_cash_text` | Cash $2,500.00 | Cash $2,500.00 | Cash $2,500.00 | ✅ |
| `portfolio_total_text` | $3,112.05 | $3,112.05 | $3,112.05 | ✅ |
| `sign_out_button` | – | Sign out | Sign out | ✅ |

</details>

<details><summary>✅ <b>buy_rup_opened</b> · 4 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | Available $2,500.00 | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_price_text` | 1 RUP = $1.25 | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>buy_rup_below_minimum</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Minimum buy is $1.00. | Minimum buy is $1.00. | Minimum buy is $1.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>buy_rup_over_cash</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>buy_rup_bad_format</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>buy_rup_valid_50</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 40 RUP | You get 40 RUP | You get 40 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>review_rup_50</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `review_amount_text` | $50.00 | $50.00 | $50.00 | ✅ |
| `review_asset_text` | Rupee (RUP) | Rupee (RUP) | Rupee (RUP) | ✅ |
| `review_confirm_button` | Confirm purchase | Confirm purchase | Confirm purchase | ✅ |
| `review_fee_text` | $0.99 | $0.99 | $0.99 | ✅ |
| `review_qty_text` | 40 RUP | 40 RUP | 40 RUP | ✅ |
| `review_total_text` | $50.99 | $50.99 | $50.99 | ✅ |

</details>

<details><summary>✅ <b>order_complete</b> · 3 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `order_done_button` | Done | Done | Done | ✅ |
| `order_id_text` | ORD-0001 | ORD-0001 | ORD-0001 | ✅ |
| `order_success_text` | Purchase complete | Purchase complete | Purchase complete | ✅ |

</details>

<details><summary>❌ <b>portfolio_after_buy</b> · 15 IDs · 12 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `asset_buy_KOR` | Buy Korok Seed | Buy | Buy | ❌ |
| `asset_buy_RUP` | Buy Rupee | Buy | Buy | ❌ |
| `asset_buy_TRI` | Buy Triforce Shard | Buy | Buy | ❌ |
| `asset_qty_KOR` | 12 KOR | 12 KOR | 12 KOR | ✅ |
| `asset_qty_RUP` | 160 RUP | 160 RUP | 160 RUP | ✅ |
| `asset_qty_TRI` | 0.5 TRI | 0.5 TRI | 0.5 TRI | ✅ |
| `asset_row_KOR` | – | `<present>` | `<present>` | ✅ |
| `asset_row_RUP` | – | `<present>` | `<present>` | ✅ |
| `asset_row_TRI` | – | `<present>` | `<present>` | ✅ |
| `asset_value_KOR` | – | $40.80 | $40.80 | ✅ |
| `asset_value_RUP` | $200.00 | $200.00 | $200.00 | ✅ |
| `asset_value_TRI` | – | $421.25 | $421.25 | ✅ |
| `portfolio_cash_text` | Cash $2,449.01 | Cash $2,449.01 | Cash $2,449.01 | ✅ |
| `portfolio_total_text` | $3,111.06 | $3,111.06 | $3,111.06 | ✅ |
| `sign_out_button` | – | Sign out | Sign out | ✅ |

</details>

