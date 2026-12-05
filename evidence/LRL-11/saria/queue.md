# Sage run: saria (accessibility)

## ✅ VALID · 15 item(s) awaiting review · 0 finding(s) rejected

Sages are advisory: nothing here affects a release gate. A human decides each item.

## Triage queue

| Severity | Domain | Checkpoint | Rule | Apps | Parity | Title | Reports |
|---|---|---|---|---|---|---|---|
| critical | accessibility | login_wrong_password | `A11Y-LARGE-TEXT-USABLE` | hyrule | yes | [ai] Hyrule at the largest text size: header pushed off-screen and keyboard covers Sign in, blocking login | 1 |
| high | accessibility | buy_rup_valid_50 | `A11Y-LARGE-TEXT-USABLE` | lorule | yes | [ai] Lorule ignores Dynamic Type: text does not grow at the largest size | 1 |
| high | accessibility | login_empty_submit | `A11Y-AUDIT-DYNAMIC-TYPE` | lorule | yes | [largest-text] Dynamic Type font sizes are unsupported | 2 |
| high | accessibility | login_empty_submit | `A11Y-LARGE-TEXT-USABLE` | hyrule | yes | [largest-text] login_password_input can't be reached at the largest text size | 1 |
| high | accessibility | portfolio_fresh | `A11Y-AUDIT-ELEMENT-DESCRIPTION` | hyrule, lorule | no | [standard] Label not human-readable | 1 |
| high | accessibility | portfolio_fresh | `A11Y-AUDIT-ELEMENT-DETECTION` | hyrule, lorule | no | [largest-text] Potentially inaccessible text | 2 |
| high | accessibility | review_rup_50 | `A11Y-AUDIT-ELEMENT-DESCRIPTION` | lorule | yes | [largest-text] Label not human-readable | 1 |
| high | accessibility | review_rup_50 | `A11Y-READING-ORDER` | hyrule, lorule | no | [ai] Review order rows read the value before its label | 1 |
| medium | accessibility | login_empty_submit | `A11Y-AUDIT-CONTRAST` | lorule | yes | [largest-text] Contrast failed | 2 |
| medium | accessibility | login_empty_submit | `A11Y-DECORATIVE-HIDDEN` | hyrule, lorule | no | [ai] Decorative ▲ logo glyph is read aloud on the login screen (twice in Hyrule) | 1 |
| medium | accessibility | portfolio_after_buy | `A11Y-LABEL-UNIQUE` | lorule | yes | [largest-text] 3 buttons are all labeled "Buy" | 1 |
| medium | accessibility | portfolio_after_buy | `A11Y-READING-ORDER` | hyrule, lorule | no | [ai] Asset rows read out of visual order: Buy button comes before value and quantity | 1 |
| medium | accessibility | portfolio_fresh | `A11Y-LABEL-UNIQUE` | hyrule, lorule | no | [standard] 3 buttons are all labeled "Buy" | 2 |
| medium | accessibility | portfolio_fresh | `A11Y-PARITY` | hyrule | yes | [ai] Hyrule exposes every text element twice, doubling VoiceOver output compared with Lorule | 1 |
| low | accessibility | order_complete | `A11Y-DECORATIVE-HIDDEN` | hyrule, lorule | no | [ai] Decorative ✦ sparkle on the order-confirmation screen is read aloud | 1 |

## Rejected findings

None.
