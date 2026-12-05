# LRL-25: Layouts don't adapt to accessibility text sizes (B-14) — fixed

**Bug:** at the largest text size, both apps kept the asset row on one horizontal line: name and quantity, value, Buy.
- **Lorule** broke words mid-word ("Rup / ee", "Bu / y", "$150. / 00"; [before](../LRL-15/screenshots/largest-text-lorule-portfolio_fresh.png)).
- **Hyrule** squeezed the name and quantity column to zero width, so they disappeared, and pushed Buy past the card edge ([before](../LRL-14/screenshots/largest-text-hyrule-portfolio_fresh.png)).
- In both apps, the total balance broke mid-number ("$3,112. / 05", "$3,11 / 2.05").

Found by Claude Code (LRL-15, Lorule) and by the Mirror of Twilight once B-05 was fixed (LRL-14, Hyrule: `asset_qty_*` absent).

## Fix (same design in both apps)
| | Lorule (SwiftUI) | Hyrule (React Native) |
|---|---|---|
| When to stack | `dynamicTypeSize.isAccessibilitySize` | `useAccessibilityTextSize()`: `fontScale > 1.5`. React Native maps XXXL to 1.353 and the first accessibility size to 1.786 (`RCTUtils.mm`), so the cutoff matches SwiftUI's exactly |
| Asset row | `AnyLayout` switches `HStackLayout` → `VStackLayout(alignment: .leading)`; the `Spacer` only in the row layout | the card's `row` style → `stack`; the name column's `flex: 1` only in the row layout |
| Money values (total, asset value) | `moneyFits()`: `lineLimit(1)` + `minimumScaleFactor(0.5)` | `moneyFits`: `numberOfLines={1}` + `adjustsFontSizeToFit` + `minimumFontScale={0.5}` |

At standard sizes nothing changes: the standard run is identical.

## Verification
| Check | Before | After (this folder) |
|---|---|---|
| Standard run | ✅ 11/11, 0 findings | ✅ 11/11, 0 findings: [`mirror-report.md`](mirror-report.md) |
| Largest text: Mirror | 6 spec violations · 6 parity diffs (Hyrule's hidden quantities) | ✅ **0 · 0, for the first time**: [`mirror-report-largest-text.md`](mirror-report-largest-text.md) |
| Largest text: screenshots | words and numbers broken; Hyrule hides names | stacked, whole words, totals on one line: [Hyrule](screenshots/largest-text-hyrule-portfolio_fresh.png), [Lorule](screenshots/largest-text-lorule-portfolio_fresh.png) |
| Saria baseline | B-05's "can't be reached" finding (LRL-15 run) | gone: [`saria-baseline/queue.md`](saria-baseline/queue.md). The 4 remaining items are already tracked or triaged (below) |

## Corrections and new items
- **Moved out of B-14:** Apple's audit flags "Text clipped" on Lorule's password field at the **standard** size, not the largest. I had filed it under B-14 (a large-text bug) in LRL-15. It's now its own item, **B-16**, to investigate.
- **New, B-15:** in Lorule at the largest size, the grey page background stops about 530 pt down the portfolio screen and the rest is white. It was already there before this fix ([LRL-15 screenshot](../LRL-15/screenshots/largest-text-lorule-portfolio_fresh.png)). It's not yet known whether users see it or it's a screenshot artifact.
- Other Saria items: "Label not human-readable" on money values (B-12, triaged false positive) and contrast (B-08) are tracked. "Potentially inaccessible text" on the portfolio (standard size, both apps) was also in the LRL-15 queue but **was never triaged into the ledger**; it's still untriaged.

## Still visible, by design
At this size Hyrule wraps "Cash / $2,500.00" and "Total / Balance", while Lorule fits them on one line. React Native and SwiftUI scale text by slightly different amounts at accessibility sizes. Whole words wrap; nothing breaks mid-word.
