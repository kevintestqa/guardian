# Mirror of Twilight: parity report

## ❌ FAIL: 11 checkpoints · 2 spec violations · 6 parity diffs

| | |
|---|---|
| Device | iPhone 17 Pro / iOS 26.5 |
| Variant | pseudo (-AppleLanguages (en-XA)) |
| Generated | 2026-12-19T02:21:24Z |
| Hyrule (RN) version | 1.0.0 |
| Lorule (SwiftUI) version | 1.0.0 |
| Repo commit at export | 064ca31 (uncommitted changes) |

**How to read this:** `SPEC_VIOLATION` = an app doesn't match `contract/checkpoints.json`. `PARITY_DIFF` = Hyrule (RN) and Lorule (SwiftUI) show different things. Both are checked at every checkpoint (decision D6).

## Findings

| Kind | Checkpoint | ID | App | Expected | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| SPEC_VIOLATION | buy_rup_opened | `buy_cash_text` | Hyrule | [Áváíláblé $2,500.00 ~~~~] | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] |
| PARITY_DIFF | buy_rup_opened | `buy_cash_text` | Hyrule ≠ Lorule | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] |
| PARITY_DIFF | buy_rup_below_minimum | `buy_cash_text` | Hyrule ≠ Lorule | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] |
| PARITY_DIFF | buy_rup_over_cash | `buy_cash_text` | Hyrule ≠ Lorule | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] |
| PARITY_DIFF | buy_rup_bad_format | `buy_cash_text` | Hyrule ≠ Lorule | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] |
| SPEC_VIOLATION | buy_rup_valid_50 | `buy_fee_text` | Lorule | [Féé $0.99 ~~] | [Féé $0.99 ~~] | Fee $0.99 |
| PARITY_DIFF | buy_rup_valid_50 | `buy_cash_text` | Hyrule ≠ Lorule | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] |
| PARITY_DIFF | buy_rup_valid_50 | `buy_fee_text` | Hyrule ≠ Lorule | – | [Féé $0.99 ~~] | Fee $0.99 |

## System prompts dismissed during the run

These are iOS prompts, not app behavior. They're listed so nothing is hidden.

- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Scrolled down to reach login_submit_button
- **lorule:** Dismissed "Save Password?" via "Not Now"

## Checkpoints

<details><summary>✅ <b>login_empty_submit</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | [Hýrúlé Wállét ~~~~~~] | [Lórúlé Wállét ~~~~~~] | ℹ️ allowed diff |
| `login_demo_hint` | – | [Démó: link@hyrule.test / triforce ~~~~] | [Démó: link@hyrule.test / triforce ~~~~] | ✅ |
| `login_email_input` | – | `<input>` | `<input>` | ✅ |
| `login_error_text` | [Éñtér ýóúr émáíl áñd páššwórd. ~~~~~~~~~~~~] | [Éñtér ýóúr émáíl áñd páššwórd. ~~~~~~~~~~~~] | [Éñtér ýóúr émáíl áñd páššwórd. ~~~~~~~~~~~~] | ✅ |
| `login_password_input` | – | `<input>` | `<input>` | ✅ |
| `login_submit_button` | – | [Šíğñ íñ ~~~] | [Šíğñ íñ ~~~] | ✅ |

</details>

<details><summary>✅ <b>login_wrong_password</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `app_title` | – | [Hýrúlé Wállét ~~~~~~] | [Lórúlé Wállét ~~~~~~] | ℹ️ allowed diff |
| `login_demo_hint` | – | [Démó: link@hyrule.test / triforce ~~~~] | [Démó: link@hyrule.test / triforce ~~~~] | ✅ |
| `login_email_input` | – | `<input>` | `<input>` | ✅ |
| `login_error_text` | [Íñçórréçt émáíl ór páššwórd. ~~~~~~~~~~~~] | [Íñçórréçt émáíl ór páššwórd. ~~~~~~~~~~~~] | [Íñçórréçt émáíl ór páššwórd. ~~~~~~~~~~~~] | ✅ |
| `login_password_input` | – | `<input>` | `<input>` | ✅ |
| `login_submit_button` | – | [Šíğñ íñ ~~~] | [Šíğñ íñ ~~~] | ✅ |

</details>

<details><summary>✅ <b>portfolio_fresh</b> · 15 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `asset_buy_KOR` | [Búý Korok Seed ~~] | [Búý Korok Seed ~~] | [Búý Korok Seed ~~] | ✅ |
| `asset_buy_RUP` | [Búý Rupee ~~] | [Búý Rupee ~~] | [Búý Rupee ~~] | ✅ |
| `asset_buy_TRI` | [Búý Triforce Shard ~~] | [Búý Triforce Shard ~~] | [Búý Triforce Shard ~~] | ✅ |
| `asset_qty_KOR` | 12 KOR | 12 KOR | 12 KOR | ✅ |
| `asset_qty_RUP` | 120 RUP | 120 RUP | 120 RUP | ✅ |
| `asset_qty_TRI` | 0.5 TRI | 0.5 TRI | 0.5 TRI | ✅ |
| `asset_row_KOR` | – | `<present>` | `<present>` | ✅ |
| `asset_row_RUP` | – | `<present>` | `<present>` | ✅ |
| `asset_row_TRI` | – | `<present>` | `<present>` | ✅ |
| `asset_value_KOR` | $40.80 | $40.80 | $40.80 | ✅ |
| `asset_value_RUP` | $150.00 | $150.00 | $150.00 | ✅ |
| `asset_value_TRI` | $421.25 | $421.25 | $421.25 | ✅ |
| `portfolio_cash_text` | [Çášh $2,500.00 ~~] | [Çášh $2,500.00 ~~] | [Çášh $2,500.00 ~~] | ✅ |
| `portfolio_total_text` | $3,112.05 | $3,112.05 | $3,112.05 | ✅ |
| `sign_out_button` | – | [Šíğñ óút ~~~~] | [Šíğñ óút ~~~~] | ✅ |

</details>

<details><summary>❌ <b>buy_rup_opened</b> · 4 IDs · 2 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | [Áváíláblé $2,500.00 ~~~~] | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] | ❌ |
| `buy_price_text` | [1 RUP = $1.25 ~~] | [1 RUP = $1.25 ~~] | [1 RUP = $1.25 ~~] | ✅ |
| `buy_review_button` | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | ✅ |

</details>

<details><summary>❌ <b>buy_rup_below_minimum</b> · 5 IDs · 1 finding</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] | ❌ |
| `buy_error_text` | [Míñímúm búý íš $1.00. ~~~~~~~] | [Míñímúm búý íš $1.00. ~~~~~~~] | [Míñímúm búý íš $1.00. ~~~~~~~] | ✅ |
| `buy_price_text` | – | [1 RUP = $1.25 ~~] | [1 RUP = $1.25 ~~] | ✅ |
| `buy_review_button` | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | ✅ |

</details>

<details><summary>❌ <b>buy_rup_over_cash</b> · 5 IDs · 1 finding</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] | ❌ |
| `buy_error_text` | [Ñót éñóúğh çášh. Áváíláblé $2,500.00. ~~~~~~~~~~~~] | [Ñót éñóúğh çášh. Áváíláblé $2,500.00. ~~~~~~~~~~~~] | [Ñót éñóúğh çášh. Áváíláblé $2,500.00. ~~~~~~~~~~~~] | ✅ |
| `buy_price_text` | – | [1 RUP = $1.25 ~~] | [1 RUP = $1.25 ~~] | ✅ |
| `buy_review_button` | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | ✅ |

</details>

<details><summary>❌ <b>buy_rup_bad_format</b> · 5 IDs · 1 finding</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] | ❌ |
| `buy_error_text` | [Éñtér á válíd ámóúñt. ~~~~~~~~~] | [Éñtér á válíd ámóúñt. ~~~~~~~~~] | [Éñtér á válíd ámóúñt. ~~~~~~~~~] | ✅ |
| `buy_price_text` | – | [1 RUP = $1.25 ~~] | [1 RUP = $1.25 ~~] | ✅ |
| `buy_review_button` | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | [Révíéw órdér ~~~~~] [disabled] | ✅ |

</details>

<details><summary>❌ <b>buy_rup_valid_50</b> · 6 IDs · 3 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | [Áváíláblé $2,500.00 ~~~~] | ❌ |
| `buy_estimate_text` | [Ýóú ğét 40 RUP ~~~~] | [Ýóú ğét 40 RUP ~~~~] | [Ýóú ğét 40 RUP ~~~~] | ✅ |
| `buy_fee_text` | [Féé $0.99 ~~] | [Féé $0.99 ~~] | Fee $0.99 | ❌ |
| `buy_price_text` | – | [1 RUP = $1.25 ~~] | [1 RUP = $1.25 ~~] | ✅ |
| `buy_review_button` | [Révíéw órdér ~~~~~] | [Révíéw órdér ~~~~~] | [Révíéw órdér ~~~~~] | ✅ |

</details>

<details><summary>✅ <b>review_rup_50</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `review_amount_text` | $50.00 | $50.00 | $50.00 | ✅ |
| `review_asset_text` | Rupee (RUP) | Rupee (RUP) | Rupee (RUP) | ✅ |
| `review_confirm_button` | [Çóñfírm púrçhášé ~~~~~~~] | [Çóñfírm púrçhášé ~~~~~~~] | [Çóñfírm púrçhášé ~~~~~~~] | ✅ |
| `review_fee_text` | $0.99 | $0.99 | $0.99 | ✅ |
| `review_qty_text` | 40 RUP | 40 RUP | 40 RUP | ✅ |
| `review_total_text` | $50.99 | $50.99 | $50.99 | ✅ |

</details>

<details><summary>✅ <b>order_complete</b> · 3 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `order_done_button` | [Dóñé ~~] | [Dóñé ~~] | [Dóñé ~~] | ✅ |
| `order_id_text` | ORD-0001 | ORD-0001 | ORD-0001 | ✅ |
| `order_success_text` | [Púrçhášé çómplété ~~~~~~~] | [Púrçhášé çómplété ~~~~~~~] | [Púrçhášé çómplété ~~~~~~~] | ✅ |

</details>

<details><summary>✅ <b>portfolio_after_buy</b> · 15 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `asset_buy_KOR` | [Búý Korok Seed ~~] | [Búý Korok Seed ~~] | [Búý Korok Seed ~~] | ✅ |
| `asset_buy_RUP` | [Búý Rupee ~~] | [Búý Rupee ~~] | [Búý Rupee ~~] | ✅ |
| `asset_buy_TRI` | [Búý Triforce Shard ~~] | [Búý Triforce Shard ~~] | [Búý Triforce Shard ~~] | ✅ |
| `asset_qty_KOR` | 12 KOR | 12 KOR | 12 KOR | ✅ |
| `asset_qty_RUP` | 160 RUP | 160 RUP | 160 RUP | ✅ |
| `asset_qty_TRI` | 0.5 TRI | 0.5 TRI | 0.5 TRI | ✅ |
| `asset_row_KOR` | – | `<present>` | `<present>` | ✅ |
| `asset_row_RUP` | – | `<present>` | `<present>` | ✅ |
| `asset_row_TRI` | – | `<present>` | `<present>` | ✅ |
| `asset_value_KOR` | – | $40.80 | $40.80 | ✅ |
| `asset_value_RUP` | $200.00 | $200.00 | $200.00 | ✅ |
| `asset_value_TRI` | – | $421.25 | $421.25 | ✅ |
| `portfolio_cash_text` | [Çášh $2,449.01 ~~] | [Çášh $2,449.01 ~~] | [Çášh $2,449.01 ~~] | ✅ |
| `portfolio_total_text` | $3,111.06 | $3,111.06 | $3,111.06 | ✅ |
| `sign_out_button` | – | [Šíğñ óút ~~~~] | [Šíğñ óút ~~~~] | ✅ |

</details>

