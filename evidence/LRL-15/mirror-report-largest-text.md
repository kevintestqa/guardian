# Mirror of Twilight: parity report

## ❌ FAIL: 11 checkpoints · 44 spec violations · 110 parity diffs

| | |
|---|---|
| Device | iPhone 17 Pro / iOS 26.5 |
| Variant | largest-text (-UIPreferredContentSizeCategoryName UICTContentSizeCategoryAccessibilityXXXL) |
| Generated | 2026-12-05T17:22:38Z |
| Hyrule (RN) version | 1.0.0 |
| Lorule (SwiftUI) version | 1.0.0 |
| Repo commit at export | e315d88 (uncommitted changes) |

**How to read this:** `SPEC_VIOLATION` = an app doesn't match `contract/checkpoints.json`. `PARITY_DIFF` = Hyrule (RN) and Lorule (SwiftUI) show different things. Both are checked at every checkpoint (decision D6).

## Findings

| Kind | Checkpoint | ID | App | Expected | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| SPEC_VIOLATION | login_wrong_password | `login_error_text` | Hyrule | Incorrect email or password. | Enter your email and password. | Incorrect email or password. |
| PARITY_DIFF | login_wrong_password | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | Incorrect email or password. |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_KOR` | Hyrule | Buy Korok Seed | `<absent>` | Buy Korok Seed |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_RUP` | Hyrule | Buy Rupee | `<absent>` | Buy Rupee |
| SPEC_VIOLATION | portfolio_fresh | `asset_buy_TRI` | Hyrule | Buy Triforce Shard | `<absent>` | Buy Triforce Shard |
| SPEC_VIOLATION | portfolio_fresh | `asset_qty_KOR` | Hyrule | 12 KOR | `<absent>` | 12 KOR |
| SPEC_VIOLATION | portfolio_fresh | `asset_qty_RUP` | Hyrule | 120 RUP | `<absent>` | 120 RUP |
| SPEC_VIOLATION | portfolio_fresh | `asset_qty_TRI` | Hyrule | 0.5 TRI | `<absent>` | 0.5 TRI |
| SPEC_VIOLATION | portfolio_fresh | `asset_value_KOR` | Hyrule | $40.80 | `<absent>` | $40.80 |
| SPEC_VIOLATION | portfolio_fresh | `asset_value_RUP` | Hyrule | $150.00 | `<absent>` | $150.00 |
| SPEC_VIOLATION | portfolio_fresh | `asset_value_TRI` | Hyrule | $421.25 | `<absent>` | $421.25 |
| SPEC_VIOLATION | portfolio_fresh | `portfolio_cash_text` | Hyrule | Cash $2,500.00 | `<absent>` | Cash $2,500.00 |
| SPEC_VIOLATION | portfolio_fresh | `portfolio_total_text` | Hyrule | $3,112.05 | `<absent>` | $3,112.05 |
| SPEC_VIOLATION | portfolio_fresh | `login_error_text` | Hyrule | `<absent>` | Enter your email and password. | `<absent>` |
| SPEC_VIOLATION | portfolio_fresh | `login_submit_button` | Hyrule | `<absent>` | Sign in | `<absent>` |
| PARITY_DIFF | portfolio_fresh | `asset_buy_KOR` | Hyrule ≠ Lorule | – | `<absent>` | Buy Korok Seed |
| PARITY_DIFF | portfolio_fresh | `asset_buy_RUP` | Hyrule ≠ Lorule | – | `<absent>` | Buy Rupee |
| PARITY_DIFF | portfolio_fresh | `asset_buy_TRI` | Hyrule ≠ Lorule | – | `<absent>` | Buy Triforce Shard |
| PARITY_DIFF | portfolio_fresh | `asset_qty_KOR` | Hyrule ≠ Lorule | – | `<absent>` | 12 KOR |
| PARITY_DIFF | portfolio_fresh | `asset_qty_RUP` | Hyrule ≠ Lorule | – | `<absent>` | 120 RUP |
| PARITY_DIFF | portfolio_fresh | `asset_qty_TRI` | Hyrule ≠ Lorule | – | `<absent>` | 0.5 TRI |
| PARITY_DIFF | portfolio_fresh | `asset_row_KOR` | Hyrule ≠ Lorule | – | `<absent>` | `<present>` |
| PARITY_DIFF | portfolio_fresh | `asset_row_RUP` | Hyrule ≠ Lorule | – | `<absent>` | `<present>` |
| PARITY_DIFF | portfolio_fresh | `asset_row_TRI` | Hyrule ≠ Lorule | – | `<absent>` | `<present>` |
| PARITY_DIFF | portfolio_fresh | `asset_value_KOR` | Hyrule ≠ Lorule | – | `<absent>` | $40.80 |
| PARITY_DIFF | portfolio_fresh | `asset_value_RUP` | Hyrule ≠ Lorule | – | `<absent>` | $150.00 |
| PARITY_DIFF | portfolio_fresh | `asset_value_TRI` | Hyrule ≠ Lorule | – | `<absent>` | $421.25 |
| PARITY_DIFF | portfolio_fresh | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | portfolio_fresh | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | portfolio_fresh | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | portfolio_fresh | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | portfolio_fresh | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| PARITY_DIFF | portfolio_fresh | `portfolio_cash_text` | Hyrule ≠ Lorule | – | `<absent>` | Cash $2,500.00 |
| PARITY_DIFF | portfolio_fresh | `portfolio_total_text` | Hyrule ≠ Lorule | – | `<absent>` | $3,112.05 |
| PARITY_DIFF | portfolio_fresh | `sign_out_button` | Hyrule ≠ Lorule | – | `<absent>` | Sign out |
| SPEC_VIOLATION | buy_rup_opened | `buy_cash_text` | Hyrule | Available $2,500.00 | `<absent>` | Available $2,500.00 |
| SPEC_VIOLATION | buy_rup_opened | `buy_price_text` | Hyrule | 1 RUP = $1.25 | `<absent>` | 1 RUP = $1.25 |
| SPEC_VIOLATION | buy_rup_opened | `buy_review_button` | Hyrule | Review order [disabled] | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_opened | `buy_amount_input` | Hyrule ≠ Lorule | – | `<absent>` | `<input>` |
| PARITY_DIFF | buy_rup_opened | `buy_cash_text` | Hyrule ≠ Lorule | – | `<absent>` | Available $2,500.00 |
| PARITY_DIFF | buy_rup_opened | `buy_price_text` | Hyrule ≠ Lorule | – | `<absent>` | 1 RUP = $1.25 |
| PARITY_DIFF | buy_rup_opened | `buy_review_button` | Hyrule ≠ Lorule | – | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_opened | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | buy_rup_opened | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_opened | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | buy_rup_opened | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_opened | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| SPEC_VIOLATION | buy_rup_below_minimum | `buy_error_text` | Hyrule | Minimum buy is $1.00. | `<absent>` | Minimum buy is $1.00. |
| SPEC_VIOLATION | buy_rup_below_minimum | `buy_review_button` | Hyrule | Review order [disabled] | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_below_minimum | `buy_amount_input` | Hyrule ≠ Lorule | – | `<absent>` | `<input>` |
| PARITY_DIFF | buy_rup_below_minimum | `buy_cash_text` | Hyrule ≠ Lorule | – | `<absent>` | Available $2,500.00 |
| PARITY_DIFF | buy_rup_below_minimum | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Minimum buy is $1.00. |
| PARITY_DIFF | buy_rup_below_minimum | `buy_price_text` | Hyrule ≠ Lorule | – | `<absent>` | 1 RUP = $1.25 |
| PARITY_DIFF | buy_rup_below_minimum | `buy_review_button` | Hyrule ≠ Lorule | – | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_below_minimum | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | buy_rup_below_minimum | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_below_minimum | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | buy_rup_below_minimum | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_below_minimum | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| SPEC_VIOLATION | buy_rup_over_cash | `buy_error_text` | Hyrule | Not enough cash. Available $2,500.00. | `<absent>` | Not enough cash. Available $2,500.00. |
| SPEC_VIOLATION | buy_rup_over_cash | `buy_review_button` | Hyrule | Review order [disabled] | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_over_cash | `buy_amount_input` | Hyrule ≠ Lorule | – | `<absent>` | `<input>` |
| PARITY_DIFF | buy_rup_over_cash | `buy_cash_text` | Hyrule ≠ Lorule | – | `<absent>` | Available $2,500.00 |
| PARITY_DIFF | buy_rup_over_cash | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Not enough cash. Available $2,500.00. |
| PARITY_DIFF | buy_rup_over_cash | `buy_price_text` | Hyrule ≠ Lorule | – | `<absent>` | 1 RUP = $1.25 |
| PARITY_DIFF | buy_rup_over_cash | `buy_review_button` | Hyrule ≠ Lorule | – | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_over_cash | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | buy_rup_over_cash | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_over_cash | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | buy_rup_over_cash | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_over_cash | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| SPEC_VIOLATION | buy_rup_bad_format | `buy_error_text` | Hyrule | Enter a valid amount. | `<absent>` | Enter a valid amount. |
| SPEC_VIOLATION | buy_rup_bad_format | `buy_review_button` | Hyrule | Review order [disabled] | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_bad_format | `buy_amount_input` | Hyrule ≠ Lorule | – | `<absent>` | `<input>` |
| PARITY_DIFF | buy_rup_bad_format | `buy_cash_text` | Hyrule ≠ Lorule | – | `<absent>` | Available $2,500.00 |
| PARITY_DIFF | buy_rup_bad_format | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | buy_rup_bad_format | `buy_price_text` | Hyrule ≠ Lorule | – | `<absent>` | 1 RUP = $1.25 |
| PARITY_DIFF | buy_rup_bad_format | `buy_review_button` | Hyrule ≠ Lorule | – | `<absent>` | Review order [disabled] |
| PARITY_DIFF | buy_rup_bad_format | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | buy_rup_bad_format | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_bad_format | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | buy_rup_bad_format | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_bad_format | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| SPEC_VIOLATION | buy_rup_valid_50 | `buy_estimate_text` | Hyrule | You get 40 RUP | `<absent>` | You get 40 RUP |
| SPEC_VIOLATION | buy_rup_valid_50 | `buy_fee_text` | Hyrule | Fee $0.99 | `<absent>` | Fee $0.99 |
| SPEC_VIOLATION | buy_rup_valid_50 | `buy_review_button` | Hyrule | Review order | `<absent>` | Review order |
| PARITY_DIFF | buy_rup_valid_50 | `buy_amount_input` | Hyrule ≠ Lorule | – | `<absent>` | `<input>` |
| PARITY_DIFF | buy_rup_valid_50 | `buy_cash_text` | Hyrule ≠ Lorule | – | `<absent>` | Available $2,500.00 |
| PARITY_DIFF | buy_rup_valid_50 | `buy_estimate_text` | Hyrule ≠ Lorule | – | `<absent>` | You get 40 RUP |
| PARITY_DIFF | buy_rup_valid_50 | `buy_fee_text` | Hyrule ≠ Lorule | – | `<absent>` | Fee $0.99 |
| PARITY_DIFF | buy_rup_valid_50 | `buy_price_text` | Hyrule ≠ Lorule | – | `<absent>` | 1 RUP = $1.25 |
| PARITY_DIFF | buy_rup_valid_50 | `buy_review_button` | Hyrule ≠ Lorule | – | `<absent>` | Review order |
| PARITY_DIFF | buy_rup_valid_50 | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | buy_rup_valid_50 | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_valid_50 | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | buy_rup_valid_50 | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | buy_rup_valid_50 | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| SPEC_VIOLATION | review_rup_50 | `review_amount_text` | Hyrule | $50.00 | `<absent>` | $50.00 |
| SPEC_VIOLATION | review_rup_50 | `review_asset_text` | Hyrule | Rupee (RUP) | `<absent>` | Rupee (RUP) |
| SPEC_VIOLATION | review_rup_50 | `review_confirm_button` | Hyrule | Confirm purchase | `<absent>` | Confirm purchase |
| SPEC_VIOLATION | review_rup_50 | `review_fee_text` | Hyrule | $0.99 | `<absent>` | $0.99 |
| SPEC_VIOLATION | review_rup_50 | `review_qty_text` | Hyrule | 40 RUP | `<absent>` | 40 RUP |
| SPEC_VIOLATION | review_rup_50 | `review_total_text` | Hyrule | $50.99 | `<absent>` | $50.99 |
| PARITY_DIFF | review_rup_50 | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | review_rup_50 | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | review_rup_50 | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | review_rup_50 | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | review_rup_50 | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| PARITY_DIFF | review_rup_50 | `review_amount_text` | Hyrule ≠ Lorule | – | `<absent>` | $50.00 |
| PARITY_DIFF | review_rup_50 | `review_asset_text` | Hyrule ≠ Lorule | – | `<absent>` | Rupee (RUP) |
| PARITY_DIFF | review_rup_50 | `review_confirm_button` | Hyrule ≠ Lorule | – | `<absent>` | Confirm purchase |
| PARITY_DIFF | review_rup_50 | `review_fee_text` | Hyrule ≠ Lorule | – | `<absent>` | $0.99 |
| PARITY_DIFF | review_rup_50 | `review_qty_text` | Hyrule ≠ Lorule | – | `<absent>` | 40 RUP |
| PARITY_DIFF | review_rup_50 | `review_total_text` | Hyrule ≠ Lorule | – | `<absent>` | $50.99 |
| SPEC_VIOLATION | order_complete | `order_done_button` | Hyrule | Done | `<absent>` | Done |
| SPEC_VIOLATION | order_complete | `order_id_text` | Hyrule | ORD-0001 | `<absent>` | ORD-0001 |
| SPEC_VIOLATION | order_complete | `order_success_text` | Hyrule | Purchase complete | `<absent>` | Purchase complete |
| PARITY_DIFF | order_complete | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | order_complete | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | order_complete | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | order_complete | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | order_complete | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| PARITY_DIFF | order_complete | `order_done_button` | Hyrule ≠ Lorule | – | `<absent>` | Done |
| PARITY_DIFF | order_complete | `order_id_text` | Hyrule ≠ Lorule | – | `<absent>` | ORD-0001 |
| PARITY_DIFF | order_complete | `order_success_text` | Hyrule ≠ Lorule | – | `<absent>` | Purchase complete |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_KOR` | Hyrule | Buy Korok Seed | `<absent>` | Buy Korok Seed |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_RUP` | Hyrule | Buy Rupee | `<absent>` | Buy Rupee |
| SPEC_VIOLATION | portfolio_after_buy | `asset_buy_TRI` | Hyrule | Buy Triforce Shard | `<absent>` | Buy Triforce Shard |
| SPEC_VIOLATION | portfolio_after_buy | `asset_qty_KOR` | Hyrule | 12 KOR | `<absent>` | 12 KOR |
| SPEC_VIOLATION | portfolio_after_buy | `asset_qty_RUP` | Hyrule | 160 RUP | `<absent>` | 160 RUP |
| SPEC_VIOLATION | portfolio_after_buy | `asset_qty_TRI` | Hyrule | 0.5 TRI | `<absent>` | 0.5 TRI |
| SPEC_VIOLATION | portfolio_after_buy | `asset_value_RUP` | Hyrule | $200.00 | `<absent>` | $200.00 |
| SPEC_VIOLATION | portfolio_after_buy | `portfolio_cash_text` | Hyrule | Cash $2,449.01 | `<absent>` | Cash $2,449.01 |
| SPEC_VIOLATION | portfolio_after_buy | `portfolio_total_text` | Hyrule | $3,111.06 | `<absent>` | $3,111.06 |
| PARITY_DIFF | portfolio_after_buy | `asset_buy_KOR` | Hyrule ≠ Lorule | – | `<absent>` | Buy Korok Seed |
| PARITY_DIFF | portfolio_after_buy | `asset_buy_RUP` | Hyrule ≠ Lorule | – | `<absent>` | Buy Rupee |
| PARITY_DIFF | portfolio_after_buy | `asset_buy_TRI` | Hyrule ≠ Lorule | – | `<absent>` | Buy Triforce Shard |
| PARITY_DIFF | portfolio_after_buy | `asset_qty_KOR` | Hyrule ≠ Lorule | – | `<absent>` | 12 KOR |
| PARITY_DIFF | portfolio_after_buy | `asset_qty_RUP` | Hyrule ≠ Lorule | – | `<absent>` | 160 RUP |
| PARITY_DIFF | portfolio_after_buy | `asset_qty_TRI` | Hyrule ≠ Lorule | – | `<absent>` | 0.5 TRI |
| PARITY_DIFF | portfolio_after_buy | `asset_row_KOR` | Hyrule ≠ Lorule | – | `<absent>` | `<present>` |
| PARITY_DIFF | portfolio_after_buy | `asset_row_RUP` | Hyrule ≠ Lorule | – | `<absent>` | `<present>` |
| PARITY_DIFF | portfolio_after_buy | `asset_row_TRI` | Hyrule ≠ Lorule | – | `<absent>` | `<present>` |
| PARITY_DIFF | portfolio_after_buy | `asset_value_KOR` | Hyrule ≠ Lorule | – | `<absent>` | $40.80 |
| PARITY_DIFF | portfolio_after_buy | `asset_value_RUP` | Hyrule ≠ Lorule | – | `<absent>` | $200.00 |
| PARITY_DIFF | portfolio_after_buy | `asset_value_TRI` | Hyrule ≠ Lorule | – | `<absent>` | $421.25 |
| PARITY_DIFF | portfolio_after_buy | `login_demo_hint` | Hyrule ≠ Lorule | – | Demo: link@hyrule.test / triforce | `<absent>` |
| PARITY_DIFF | portfolio_after_buy | `login_email_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | portfolio_after_buy | `login_error_text` | Hyrule ≠ Lorule | – | Enter your email and password. | `<absent>` |
| PARITY_DIFF | portfolio_after_buy | `login_password_input` | Hyrule ≠ Lorule | – | `<input>` | `<absent>` |
| PARITY_DIFF | portfolio_after_buy | `login_submit_button` | Hyrule ≠ Lorule | – | Sign in | `<absent>` |
| PARITY_DIFF | portfolio_after_buy | `portfolio_cash_text` | Hyrule ≠ Lorule | – | `<absent>` | Cash $2,449.01 |
| PARITY_DIFF | portfolio_after_buy | `portfolio_total_text` | Hyrule ≠ Lorule | – | `<absent>` | $3,111.06 |
| PARITY_DIFF | portfolio_after_buy | `sign_out_button` | Hyrule ≠ Lorule | – | `<absent>` | Sign out |

## System prompts dismissed during the run

These are iOS prompts, not app behavior. They're listed so nothing is hidden.

- **hyrule:** Scrolled down to reach login_submit_button
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Unreachable: login_password_input stayed covered after 8 scroll attempt(s) with the keyboard open
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Scrolled down to reach login_password_input
- **hyrule:** Unreachable: login_password_input stayed covered after 8 scroll attempt(s) with the keyboard open
- **hyrule:** Unreachable: asset_buy_RUP not found
- **hyrule:** Unreachable: buy_amount_input not found
- **hyrule:** Unreachable: buy_amount_input not found
- **hyrule:** Unreachable: buy_amount_input not found
- **hyrule:** Unreachable: buy_amount_input not found
- **hyrule:** Unreachable: buy_review_button not found
- **hyrule:** Unreachable: review_confirm_button not found
- **hyrule:** Unreachable: order_done_button not found
- **lorule:** Scrolled down to reach login_submit_button
- **lorule:** Scrolled down to reach login_password_input
- **lorule:** Scrolled down to reach login_password_input
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Scrolled down to reach buy_review_button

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

<details><summary>❌ <b>login_wrong_password</b> · 6 IDs · 2 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | Lorule Wallet | ℹ️ allowed diff |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | Demo: link@hyrule.test / triforce | ✅ |
| `login_email_input` | – | `<input>` | `<input>` | ✅ |
| `login_error_text` | Incorrect email or password. | Enter your email and password. | Incorrect email or password. | ❌ |
| `login_password_input` | – | `<input>` | `<input>` | ✅ |
| `login_submit_button` | – | Sign in | Sign in | ✅ |

</details>

<details><summary>❌ <b>portfolio_fresh</b> · 21 IDs · 33 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `asset_buy_KOR` | Buy Korok Seed | `<absent>` | Buy Korok Seed | ❌ |
| `asset_buy_RUP` | Buy Rupee | `<absent>` | Buy Rupee | ❌ |
| `asset_buy_TRI` | Buy Triforce Shard | `<absent>` | Buy Triforce Shard | ❌ |
| `asset_qty_KOR` | 12 KOR | `<absent>` | 12 KOR | ❌ |
| `asset_qty_RUP` | 120 RUP | `<absent>` | 120 RUP | ❌ |
| `asset_qty_TRI` | 0.5 TRI | `<absent>` | 0.5 TRI | ❌ |
| `asset_row_KOR` | – | `<absent>` | `<present>` | ❌ |
| `asset_row_RUP` | – | `<absent>` | `<present>` | ❌ |
| `asset_row_TRI` | – | `<absent>` | `<present>` | ❌ |
| `asset_value_KOR` | $40.80 | `<absent>` | $40.80 | ❌ |
| `asset_value_RUP` | $150.00 | `<absent>` | $150.00 | ❌ |
| `asset_value_TRI` | $421.25 | `<absent>` | $421.25 | ❌ |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |
| `portfolio_cash_text` | Cash $2,500.00 | `<absent>` | Cash $2,500.00 | ❌ |
| `portfolio_total_text` | $3,112.05 | `<absent>` | $3,112.05 | ❌ |
| `sign_out_button` | – | `<absent>` | Sign out | ❌ |

</details>

<details><summary>❌ <b>buy_rup_opened</b> · 10 IDs · 12 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `buy_amount_input` | – | `<absent>` | `<input>` | ❌ |
| `buy_cash_text` | Available $2,500.00 | `<absent>` | Available $2,500.00 | ❌ |
| `buy_price_text` | 1 RUP = $1.25 | `<absent>` | 1 RUP = $1.25 | ❌ |
| `buy_review_button` | Review order [disabled] | `<absent>` | Review order [disabled] | ❌ |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |

</details>

<details><summary>❌ <b>buy_rup_below_minimum</b> · 11 IDs · 12 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `buy_amount_input` | – | `<absent>` | `<input>` | ❌ |
| `buy_cash_text` | – | `<absent>` | Available $2,500.00 | ❌ |
| `buy_error_text` | Minimum buy is $1.00. | `<absent>` | Minimum buy is $1.00. | ❌ |
| `buy_price_text` | – | `<absent>` | 1 RUP = $1.25 | ❌ |
| `buy_review_button` | Review order [disabled] | `<absent>` | Review order [disabled] | ❌ |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |

</details>

<details><summary>❌ <b>buy_rup_over_cash</b> · 11 IDs · 12 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `buy_amount_input` | – | `<absent>` | `<input>` | ❌ |
| `buy_cash_text` | – | `<absent>` | Available $2,500.00 | ❌ |
| `buy_error_text` | Not enough cash. Available $2,500.00. | `<absent>` | Not enough cash. Available $2,500.00. | ❌ |
| `buy_price_text` | – | `<absent>` | 1 RUP = $1.25 | ❌ |
| `buy_review_button` | Review order [disabled] | `<absent>` | Review order [disabled] | ❌ |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |

</details>

<details><summary>❌ <b>buy_rup_bad_format</b> · 11 IDs · 12 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `buy_amount_input` | – | `<absent>` | `<input>` | ❌ |
| `buy_cash_text` | – | `<absent>` | Available $2,500.00 | ❌ |
| `buy_error_text` | Enter a valid amount. | `<absent>` | Enter a valid amount. | ❌ |
| `buy_price_text` | – | `<absent>` | 1 RUP = $1.25 | ❌ |
| `buy_review_button` | Review order [disabled] | `<absent>` | Review order [disabled] | ❌ |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |

</details>

<details><summary>❌ <b>buy_rup_valid_50</b> · 12 IDs · 14 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `buy_amount_input` | – | `<absent>` | `<input>` | ❌ |
| `buy_cash_text` | – | `<absent>` | Available $2,500.00 | ❌ |
| `buy_estimate_text` | You get 40 RUP | `<absent>` | You get 40 RUP | ❌ |
| `buy_fee_text` | Fee $0.99 | `<absent>` | Fee $0.99 | ❌ |
| `buy_price_text` | – | `<absent>` | 1 RUP = $1.25 | ❌ |
| `buy_review_button` | Review order | `<absent>` | Review order | ❌ |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |

</details>

<details><summary>❌ <b>review_rup_50</b> · 12 IDs · 17 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |
| `review_amount_text` | $50.00 | `<absent>` | $50.00 | ❌ |
| `review_asset_text` | Rupee (RUP) | `<absent>` | Rupee (RUP) | ❌ |
| `review_confirm_button` | Confirm purchase | `<absent>` | Confirm purchase | ❌ |
| `review_fee_text` | $0.99 | `<absent>` | $0.99 | ❌ |
| `review_qty_text` | 40 RUP | `<absent>` | 40 RUP | ❌ |
| `review_total_text` | $50.99 | `<absent>` | $50.99 | ❌ |

</details>

<details><summary>❌ <b>order_complete</b> · 9 IDs · 11 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |
| `order_done_button` | Done | `<absent>` | Done | ❌ |
| `order_id_text` | ORD-0001 | `<absent>` | ORD-0001 | ❌ |
| `order_success_text` | Purchase complete | `<absent>` | Purchase complete | ❌ |

</details>

<details><summary>❌ <b>portfolio_after_buy</b> · 21 IDs · 29 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | Hyrule Wallet | `<absent>` | ℹ️ allowed diff |
| `asset_buy_KOR` | Buy Korok Seed | `<absent>` | Buy Korok Seed | ❌ |
| `asset_buy_RUP` | Buy Rupee | `<absent>` | Buy Rupee | ❌ |
| `asset_buy_TRI` | Buy Triforce Shard | `<absent>` | Buy Triforce Shard | ❌ |
| `asset_qty_KOR` | 12 KOR | `<absent>` | 12 KOR | ❌ |
| `asset_qty_RUP` | 160 RUP | `<absent>` | 160 RUP | ❌ |
| `asset_qty_TRI` | 0.5 TRI | `<absent>` | 0.5 TRI | ❌ |
| `asset_row_KOR` | – | `<absent>` | `<present>` | ❌ |
| `asset_row_RUP` | – | `<absent>` | `<present>` | ❌ |
| `asset_row_TRI` | – | `<absent>` | `<present>` | ❌ |
| `asset_value_KOR` | – | `<absent>` | $40.80 | ❌ |
| `asset_value_RUP` | $200.00 | `<absent>` | $200.00 | ❌ |
| `asset_value_TRI` | – | `<absent>` | $421.25 | ❌ |
| `login_demo_hint` | – | Demo: link@hyrule.test / triforce | `<absent>` | ❌ |
| `login_email_input` | – | `<input>` | `<absent>` | ❌ |
| `login_error_text` | – | Enter your email and password. | `<absent>` | ❌ |
| `login_password_input` | – | `<input>` | `<absent>` | ❌ |
| `login_submit_button` | – | Sign in | `<absent>` | ❌ |
| `portfolio_cash_text` | Cash $2,449.01 | `<absent>` | Cash $2,449.01 | ❌ |
| `portfolio_total_text` | $3,111.06 | `<absent>` | $3,111.06 | ❌ |
| `sign_out_button` | – | `<absent>` | Sign out | ❌ |

</details>

