# Mirror of Twilight: parity report

## ❌ FAIL: 27 checkpoints · 2 spec violations · 2 parity diffs

| | |
|---|---|
| Device | iPhone 17 Pro / iOS 26.5 |
| Variant | boundaries |
| Generated | 2026-12-06T22:22:39Z |
| Hyrule (RN) version | 1.0.0 |
| Lorule (SwiftUI) version | 1.0.0 |
| Repo commit at export | 9f9b63c (uncommitted changes) |

**How to read this:** `SPEC_VIOLATION` = an app doesn't match `contract/checkpoints.json`. `PARITY_DIFF` = Hyrule (RN) and Lorule (SwiftUI) show different things. Both are checked at every checkpoint (decision D6).

## Findings

| Kind | Checkpoint | ID | App | Expected | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| SPEC_VIOLATION | fee_flip | `buy_fee_text` | Lorule | Fee $1.00 | Fee $1.00 | Fee $0.99 |
| PARITY_DIFF | fee_flip | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $1.00 | Fee $0.99 |
| SPEC_VIOLATION | half_up_at | `buy_fee_text` | Lorule | Fee $1.01 | Fee $1.01 | Fee $1.00 |
| PARITY_DIFF | half_up_at | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $1.01 | Fee $1.00 |

## System prompts dismissed during the run

These are iOS prompts, not app behavior. They're listed so nothing is hidden.

- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"

## Checkpoints

<details><summary>✅ <b>cleared</b> · 4 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>zero</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Minimum buy is $1.00. | Minimum buy is $1.00. | Minimum buy is $1.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>zero_cents</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Minimum buy is $1.00. | Minimum buy is $1.00. | Minimum buy is $1.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>min_minus_one_cent</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Minimum buy is $1.00. | Minimum buy is $1.00. | Minimum buy is $1.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>min_exact</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 0.8 RUP | You get 0.8 RUP | You get 0.8 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>min_one_decimal</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 0.8 RUP | You get 0.8 RUP | You get 0.8 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>min_two_decimals</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 0.8 RUP | You get 0.8 RUP | You get 0.8 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>leading_zeros</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 0.8 RUP | You get 0.8 RUP | You get 0.8 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>trailing_dot</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>leading_dot</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>three_decimals</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>double_dot</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>fee_min_last</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 79.592 RUP | You get 79.592 RUP | You get 79.592 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>❌ <b>fee_flip</b> · 6 IDs · 2 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 79.6 RUP | You get 79.6 RUP | You get 79.6 RUP | ✅ |
| `buy_fee_text` | Fee $1.00 | Fee $1.00 | Fee $0.99 | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>half_up_below</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 80.392 RUP | You get 80.392 RUP | You get 80.392 RUP | ✅ |
| `buy_fee_text` | Fee $1.00 | Fee $1.00 | Fee $1.00 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>❌ <b>half_up_at</b> · 6 IDs · 2 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 80.4 RUP | You get 80.4 RUP | You get 80.4 RUP | ✅ |
| `buy_fee_text` | Fee $1.01 | Fee $1.01 | Fee $1.00 | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>cash_exact</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 1980.2 RUP | You get 1980.2 RUP | You get 1980.2 RUP | ✅ |
| `buy_fee_text` | Fee $24.75 | Fee $24.75 | Fee $24.75 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>cash_over_by_one_cent</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>int64_max</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>twenty_digits</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>kor_qty_truncates</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 0.294117 KOR | You get 0.294117 KOR | You get 0.294117 KOR | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 KOR = $3.40 | 1 KOR = $3.40 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>tri_min_qty</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 0.001186 TRI | You get 0.001186 TRI | You get 0.001186 TRI | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 TRI = $842.50 | 1 TRI = $842.50 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>tri_100</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 0.118694 TRI | You get 0.118694 TRI | You get 0.118694 TRI | ✅ |
| `buy_fee_text` | Fee $1.00 | Fee $1.00 | Fee $1.00 | ✅ |
| `buy_price_text` | – | 1 TRI = $842.50 | 1 TRI = $842.50 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>edge_review</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `review_amount_text` | $2,475.25 | $2,475.25 | $2,475.25 | ✅ |
| `review_asset_text` | Rupee (RUP) | Rupee (RUP) | Rupee (RUP) | ✅ |
| `review_confirm_button` | Confirm purchase | Confirm purchase | Confirm purchase | ✅ |
| `review_fee_text` | $24.75 | $24.75 | $24.75 | ✅ |
| `review_qty_text` | 1980.2 RUP | 1980.2 RUP | 1980.2 RUP | ✅ |
| `review_total_text` | $2,500.00 | $2,500.00 | $2,500.00 | ✅ |

</details>

<details><summary>✅ <b>edge_order_complete</b> · 3 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `order_done_button` | Done | Done | Done | ✅ |
| `order_id_text` | ORD-0001 | ORD-0001 | ORD-0001 | ✅ |
| `order_success_text` | Purchase complete | Purchase complete | Purchase complete | ✅ |

</details>

<details><summary>✅ <b>edge_portfolio_zero_cash</b> · 15 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `asset_buy_KOR` | – | Buy Korok Seed | Buy Korok Seed | ✅ |
| `asset_buy_RUP` | – | Buy Rupee | Buy Rupee | ✅ |
| `asset_buy_TRI` | – | Buy Triforce Shard | Buy Triforce Shard | ✅ |
| `asset_qty_KOR` | 12 KOR | 12 KOR | 12 KOR | ✅ |
| `asset_qty_RUP` | 2100.2 RUP | 2100.2 RUP | 2100.2 RUP | ✅ |
| `asset_qty_TRI` | 0.5 TRI | 0.5 TRI | 0.5 TRI | ✅ |
| `asset_row_KOR` | – | `<present>` | `<present>` | ✅ |
| `asset_row_RUP` | – | `<present>` | `<present>` | ✅ |
| `asset_row_TRI` | – | `<present>` | `<present>` | ✅ |
| `asset_value_KOR` | $40.80 | $40.80 | $40.80 | ✅ |
| `asset_value_RUP` | $2,625.25 | $2,625.25 | $2,625.25 | ✅ |
| `asset_value_TRI` | $421.25 | $421.25 | $421.25 | ✅ |
| `portfolio_cash_text` | Cash $0.00 | Cash $0.00 | Cash $0.00 | ✅ |
| `portfolio_total_text` | $3,087.30 | $3,087.30 | $3,087.30 | ✅ |
| `sign_out_button` | – | Sign out | Sign out | ✅ |

</details>

<details><summary>✅ <b>edge_buy_with_zero_cash</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | Available $0.00 | Available $0.00 | Available $0.00 | ✅ |
| `buy_error_text` | Not enough cash. Available $0.00. | Not enough cash. Available $0.00. | Not enough cash. Available $0.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

