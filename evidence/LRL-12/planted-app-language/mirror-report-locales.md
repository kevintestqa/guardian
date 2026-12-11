# Mirror of Twilight: parity report

## ❌ FAIL: 27 checkpoints · 46 spec violations · 46 parity diffs

| | |
|---|---|
| Device | iPhone 17 Pro / iOS 26.5 |
| Variant | locales |
| Generated | 2026-12-11T01:41:23Z |
| Hyrule (RN) version | 1.0.0 |
| Lorule (SwiftUI) version | 1.0.0 |
| Repo commit at export | 4c1af9d (uncommitted changes) |

**How to read this:** `SPEC_VIOLATION` = an app doesn't match `contract/checkpoints.json`. `PARITY_DIFF` = Hyrule (RN) and Lorule (SwiftUI) show different things. Both are checked at every checkpoint (decision D6).

## Findings

| Kind | Checkpoint | ID | App | Expected | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| SPEC_VIOLATION | de_DE_comma_two_decimals | `buy_estimate_text` | Lorule | You get 1.2 RUP | You get 1.2 RUP | `<absent>` |
| SPEC_VIOLATION | de_DE_comma_two_decimals | `buy_fee_text` | Lorule | Fee $0.99 | Fee $0.99 | `<absent>` |
| SPEC_VIOLATION | de_DE_comma_two_decimals | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_comma_two_decimals | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_comma_two_decimals | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_comma_two_decimals | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 1.2 RUP | `<absent>` |
| PARITY_DIFF | de_DE_comma_two_decimals | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $0.99 | `<absent>` |
| PARITY_DIFF | de_DE_comma_two_decimals | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_comma_one_decimal | `buy_estimate_text` | Lorule | You get 1.2 RUP | You get 1.2 RUP | `<absent>` |
| SPEC_VIOLATION | de_DE_comma_one_decimal | `buy_fee_text` | Lorule | Fee $0.99 | Fee $0.99 | `<absent>` |
| SPEC_VIOLATION | de_DE_comma_one_decimal | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_comma_one_decimal | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_comma_one_decimal | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_comma_one_decimal | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 1.2 RUP | `<absent>` |
| PARITY_DIFF | de_DE_comma_one_decimal | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $0.99 | `<absent>` |
| PARITY_DIFF | de_DE_comma_one_decimal | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_fee_flip | `buy_estimate_text` | Lorule | You get 79.6 RUP | You get 79.6 RUP | `<absent>` |
| SPEC_VIOLATION | de_DE_fee_flip | `buy_fee_text` | Lorule | Fee $1.00 | Fee $1.00 | `<absent>` |
| SPEC_VIOLATION | de_DE_fee_flip | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_fee_flip | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_fee_flip | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_fee_flip | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 79.6 RUP | `<absent>` |
| PARITY_DIFF | de_DE_fee_flip | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $1.00 | `<absent>` |
| PARITY_DIFF | de_DE_fee_flip | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_half_up_at | `buy_estimate_text` | Lorule | You get 80.4 RUP | You get 80.4 RUP | `<absent>` |
| SPEC_VIOLATION | de_DE_half_up_at | `buy_fee_text` | Lorule | Fee $1.01 | Fee $1.01 | `<absent>` |
| SPEC_VIOLATION | de_DE_half_up_at | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_half_up_at | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_half_up_at | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_half_up_at | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 80.4 RUP | `<absent>` |
| PARITY_DIFF | de_DE_half_up_at | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $1.01 | `<absent>` |
| PARITY_DIFF | de_DE_half_up_at | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_below_minimum | `buy_error_text` | Lorule | Minimum buy is $1.00. | Minimum buy is $1.00. | Enter a valid amount. |
| PARITY_DIFF | de_DE_below_minimum | `buy_error_text` | Hyrule ≠ Lorule | – | Minimum buy is $1.00. | Enter a valid amount. |
| SPEC_VIOLATION | de_DE_cash_exact | `buy_estimate_text` | Lorule | You get 1980.2 RUP | You get 1980.2 RUP | `<absent>` |
| SPEC_VIOLATION | de_DE_cash_exact | `buy_fee_text` | Lorule | Fee $24.75 | Fee $24.75 | `<absent>` |
| SPEC_VIOLATION | de_DE_cash_exact | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_cash_exact | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_cash_exact | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | de_DE_cash_exact | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 1980.2 RUP | `<absent>` |
| PARITY_DIFF | de_DE_cash_exact | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $24.75 | `<absent>` |
| PARITY_DIFF | de_DE_cash_exact | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | de_DE_cash_over_by_one_cent | `buy_error_text` | Lorule | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | Enter a valid amount. |
| PARITY_DIFF | de_DE_cash_over_by_one_cent | `buy_error_text` | Hyrule ≠ Lorule | – | Not enough cash. Available $2,500.00. | Enter a valid amount. |
| SPEC_VIOLATION | en_DE_comma_two_decimals | `buy_estimate_text` | Lorule | You get 1.2 RUP | You get 1.2 RUP | `<absent>` |
| SPEC_VIOLATION | en_DE_comma_two_decimals | `buy_fee_text` | Lorule | Fee $0.99 | Fee $0.99 | `<absent>` |
| SPEC_VIOLATION | en_DE_comma_two_decimals | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | en_DE_comma_two_decimals | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | en_DE_comma_two_decimals | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | en_DE_comma_two_decimals | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 1.2 RUP | `<absent>` |
| PARITY_DIFF | en_DE_comma_two_decimals | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $0.99 | `<absent>` |
| PARITY_DIFF | en_DE_comma_two_decimals | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | en_DE_fee_flip | `buy_estimate_text` | Lorule | You get 79.6 RUP | You get 79.6 RUP | `<absent>` |
| SPEC_VIOLATION | en_DE_fee_flip | `buy_fee_text` | Lorule | Fee $1.00 | Fee $1.00 | `<absent>` |
| SPEC_VIOLATION | en_DE_fee_flip | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | en_DE_fee_flip | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | en_DE_fee_flip | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | en_DE_fee_flip | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 79.6 RUP | `<absent>` |
| PARITY_DIFF | en_DE_fee_flip | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $1.00 | `<absent>` |
| PARITY_DIFF | en_DE_fee_flip | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_comma_two_decimals | `buy_estimate_text` | Lorule | You get 1.2 RUP | You get 1.2 RUP | `<absent>` |
| SPEC_VIOLATION | es_ES_comma_two_decimals | `buy_fee_text` | Lorule | Fee $0.99 | Fee $0.99 | `<absent>` |
| SPEC_VIOLATION | es_ES_comma_two_decimals | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_comma_two_decimals | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_comma_two_decimals | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_comma_two_decimals | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 1.2 RUP | `<absent>` |
| PARITY_DIFF | es_ES_comma_two_decimals | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $0.99 | `<absent>` |
| PARITY_DIFF | es_ES_comma_two_decimals | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_fee_flip | `buy_estimate_text` | Lorule | You get 79.6 RUP | You get 79.6 RUP | `<absent>` |
| SPEC_VIOLATION | es_ES_fee_flip | `buy_fee_text` | Lorule | Fee $1.00 | Fee $1.00 | `<absent>` |
| SPEC_VIOLATION | es_ES_fee_flip | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_fee_flip | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_fee_flip | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_fee_flip | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 79.6 RUP | `<absent>` |
| PARITY_DIFF | es_ES_fee_flip | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $1.00 | `<absent>` |
| PARITY_DIFF | es_ES_fee_flip | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_half_up_at | `buy_estimate_text` | Lorule | You get 80.4 RUP | You get 80.4 RUP | `<absent>` |
| SPEC_VIOLATION | es_ES_half_up_at | `buy_fee_text` | Lorule | Fee $1.01 | Fee $1.01 | `<absent>` |
| SPEC_VIOLATION | es_ES_half_up_at | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_half_up_at | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_half_up_at | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_half_up_at | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 80.4 RUP | `<absent>` |
| PARITY_DIFF | es_ES_half_up_at | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $1.01 | `<absent>` |
| PARITY_DIFF | es_ES_half_up_at | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_cash_exact | `buy_estimate_text` | Lorule | You get 1980.2 RUP | You get 1980.2 RUP | `<absent>` |
| SPEC_VIOLATION | es_ES_cash_exact | `buy_fee_text` | Lorule | Fee $24.75 | Fee $24.75 | `<absent>` |
| SPEC_VIOLATION | es_ES_cash_exact | `buy_review_button` | Lorule | Review order | Review order | Review order [disabled] |
| SPEC_VIOLATION | es_ES_cash_exact | `buy_error_text` | Lorule | `<absent>` | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_cash_exact | `buy_error_text` | Hyrule ≠ Lorule | – | `<absent>` | Enter a valid amount. |
| PARITY_DIFF | es_ES_cash_exact | `buy_estimate_text` | Hyrule ≠ Lorule | – | You get 1980.2 RUP | `<absent>` |
| PARITY_DIFF | es_ES_cash_exact | `buy_fee_text` | Hyrule ≠ Lorule | – | Fee $24.75 | `<absent>` |
| PARITY_DIFF | es_ES_cash_exact | `buy_review_button` | Hyrule ≠ Lorule | – | Review order | Review order [disabled] |

## System prompts dismissed during the run

These are iOS prompts, not app behavior. They're listed so nothing is hidden.

- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **hyrule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"
- **lorule:** Dismissed "Save Password?" via "Not Now"

## Checkpoints

<details><summary>❌ <b>de_DE_comma_two_decimals</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 1.2 RUP | You get 1.2 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>de_DE_comma_one_decimal</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 1.2 RUP | You get 1.2 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>✅ <b>de_DE_whole</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 40 RUP | You get 40 RUP | You get 40 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>❌ <b>de_DE_fee_flip</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 79.6 RUP | You get 79.6 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $1.00 | Fee $1.00 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>de_DE_half_up_at</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 80.4 RUP | You get 80.4 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $1.01 | Fee $1.01 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>de_DE_below_minimum</b> · 5 IDs · 2 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Minimum buy is $1.00. | Minimum buy is $1.00. | Enter a valid amount. | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>de_DE_three_decimals</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>de_DE_trailing_comma</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>de_DE_leading_comma</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>de_DE_double_comma</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>❌ <b>de_DE_cash_exact</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 1980.2 RUP | You get 1980.2 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $24.75 | Fee $24.75 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>de_DE_cash_over_by_one_cent</b> · 5 IDs · 2 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | Enter a valid amount. | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>❌ <b>en_DE_comma_two_decimals</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 1.2 RUP | You get 1.2 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>en_DE_fee_flip</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 79.6 RUP | You get 79.6 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $1.00 | Fee $1.00 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>✅ <b>en_DE_three_decimals</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>❌ <b>es_ES_comma_two_decimals</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 1.2 RUP | You get 1.2 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>es_ES_fee_flip</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 79.6 RUP | You get 79.6 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $1.00 | Fee $1.00 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>es_ES_half_up_at</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 80.4 RUP | You get 80.4 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $1.01 | Fee $1.01 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>❌ <b>es_ES_cash_exact</b> · 7 IDs · 8 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | – | `<absent>` | Enter a valid amount. | ❌ |
| `buy_estimate_text` | You get 1980.2 RUP | You get 1980.2 RUP | `<absent>` | ❌ |
| `buy_fee_text` | Fee $24.75 | Fee $24.75 | `<absent>` | ❌ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order [disabled] | ❌ |

</details>

<details><summary>✅ <b>es_ES_three_decimals</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>es_ES_trailing_comma</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>es_MX_dot_two_decimals</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 1.2 RUP | You get 1.2 RUP | You get 1.2 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>es_MX_fee_flip</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 79.6 RUP | You get 79.6 RUP | You get 79.6 RUP | ✅ |
| `buy_fee_text` | Fee $1.00 | Fee $1.00 | Fee $1.00 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>es_MX_three_decimals</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Enter a valid amount. | Enter a valid amount. | Enter a valid amount. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

<details><summary>✅ <b>ja_JP_dot_two_decimals</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 1.2 RUP | You get 1.2 RUP | You get 1.2 RUP | ✅ |
| `buy_fee_text` | Fee $0.99 | Fee $0.99 | Fee $0.99 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>ja_JP_half_up_at</b> · 6 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_estimate_text` | You get 80.4 RUP | You get 80.4 RUP | You get 80.4 RUP | ✅ |
| `buy_fee_text` | Fee $1.01 | Fee $1.01 | Fee $1.01 | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order | Review order | Review order | ✅ |

</details>

<details><summary>✅ <b>ja_JP_cash_over_by_one_cent</b> · 5 IDs · 0 findings</summary>

| ID | Expected | Hyrule | Lorule | Result |
|---|---|---|---|---|
| `buy_amount_input` | – | `<input>` | `<input>` | ✅ |
| `buy_cash_text` | – | Available $2,500.00 | Available $2,500.00 | ✅ |
| `buy_error_text` | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | Not enough cash. Available $2,500.00. | ✅ |
| `buy_price_text` | – | 1 RUP = $1.25 | 1 RUP = $1.25 | ✅ |
| `buy_review_button` | Review order [disabled] | Review order [disabled] | Review order [disabled] | ✅ |

</details>

