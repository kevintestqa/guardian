
## 1_lorule_fee_2_percent
| Result | Kind | Checkpoint | ID | App | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| ✅ caught | SPEC_VIOLATION | buy_rup_valid_50 | `buy_fee_text` | lorule | Fee $0.99 | Fee $1.00 |
| ✅ caught | PARITY_DIFF | buy_rup_valid_50 | `buy_fee_text` | - | Fee $0.99 | Fee $1.00 |
| ✅ caught | SPEC_VIOLATION | review_rup_50 | `review_fee_text` | lorule | $0.99 | $1.00 |
| ✅ caught | PARITY_DIFF | review_rup_50 | `review_fee_text` | - | $0.99 | $1.00 |
| ✅ caught | SPEC_VIOLATION | review_rup_50 | `review_total_text` | lorule | $50.99 | $51.00 |
| ✅ caught | PARITY_DIFF | review_rup_50 | `review_total_text` | - | $50.99 | $51.00 |
| ✅ caught | SPEC_VIOLATION | portfolio_after_buy | `portfolio_total_text` | lorule | $3,111.06 | $3,111.05 |
| ✅ caught | PARITY_DIFF | portfolio_after_buy | `portfolio_total_text` | - | $3,111.06 | $3,111.05 |
| ✅ caught | SPEC_VIOLATION | portfolio_after_buy | `portfolio_cash_text` | lorule | Cash $2,449.01 | Cash $2,449.00 |
| ✅ caught | PARITY_DIFF | portfolio_after_buy | `portfolio_cash_text` | - | Cash $2,449.01 | Cash $2,449.00 |

## 2_same_text_both_apps
| Result | Kind | Checkpoint | ID | App | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| ✅ caught | SPEC_VIOLATION | buy_rup_below_minimum | `buy_error_text` | hyrule | Minimum purchase is $1.00. | Minimum purchase is $1.00. |
| ✅ caught | SPEC_VIOLATION | buy_rup_below_minimum | `buy_error_text` | lorule | Minimum purchase is $1.00. | Minimum purchase is $1.00. |

## 3_hyrule_only_login_text
| Result | Kind | Checkpoint | ID | App | Hyrule | Lorule |
|---|---|---|---|---|---|---|
| ✅ caught | SPEC_VIOLATION | login_wrong_password | `login_error_text` | hyrule | Invalid credentials. | Incorrect email or password. |
| ✅ caught | PARITY_DIFF | login_wrong_password | `login_error_text` | - | Invalid credentials. | Incorrect email or password. |

## Unexpected findings
- none ✅

**Overall: PASS: every planted bug caught and classified correctly**
