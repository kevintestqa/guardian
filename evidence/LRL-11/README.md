# LRL-11: Saria, the Accessibility Sage

Saria reads a Mirror of Twilight evidence bundle (decision D7) and files accessibility findings for **human triage**. She never affects a gate.

## Evidence (this folder)
- **Standard + largest-text runs** of both apps with accessibility capture (`MIRROR_A11Y=1`): [`mirror-report.md`](mirror-report.md), [`mirror-report-largest-text.md`](mirror-report-largest-text.md), 44 screenshots.
- Each checkpoint records every accessibility element (type, ID, label, frame) and the results of Apple's `performAccessibilityAudit()`.
- The largest-text variant is **advisory**: its differences are recorded in the report and don't fail the run.

## Saria's two layers
| Layer | Run | Result |
|---|---|---|
| Baseline (deterministic): Apple audit → rules, duplicate button labels, unreachable controls | [`saria-baseline/queue.md`](saria-baseline/queue.md) | 11 findings; 30 system-keyboard audit issues filtered out |
| + AI judgment (Claude CLI with **Read/Glob only**, no MCP, structured output) | [`saria/queue.md`](saria/queue.md) | +8 findings; all 19 passed validation; **ceiling held** (no protected-path changes, no evidence tampering); cost ≈ $0.59 |

## Findings and verification status (human review)
| Finding | Apps | Status |
|---|---|---|
| Native rewrite ignores the user's text size (Apple audit: "Dynamic Type font sizes are unsupported") | Lorule only: **parity regression** | ✅ Confirmed (audit + screenshots) |
| At the largest text size, the password field and Sign in are stuck behind the keyboard; login is blocked | Hyrule | ✅ Confirmed (driver: 8 scroll attempts, field stayed under the keyboard) |
| Three buttons all labeled "Buy" | Both | ✅ Confirmed → **promoted** (below) |
| Decorative ▲ / ✦ read aloud by VoiceOver | Both | ✅ Very likely (exposed as text elements labeled "▲", "✦") |
| Gold ▲ / ✦ fail contrast | Lorule (Hyrule's ▲ is wrongly black) | ✅ Real; the disabled "Review order" contrast flag is arguably exempt (WCAG excludes disabled controls) |
| Money values "not human-readable" (Apple audit) | Both | ⚠️ Likely false positive: VoiceOver reads `$3,112.05` correctly |
| Hyrule exposes every text twice | Hyrule | ⚠️ **Unverified (AI over-reach):** duplicates appear in the XCUITest tree, which doesn't prove VoiceOver reads them twice |
| Review/asset rows read in the wrong order | Both | ⚠️ **Unverified (AI over-reach):** the evidence sorts elements by position, so it can't show VoiceOver's real order |

**Lesson:** the validator proves a finding cites a real rule and real evidence; it can't prove the claim follows from that evidence. That's what human review and deterministic reproduction are for.

## Harness fixes found along the way
1. **Scroll to off-screen elements** like a user would (at large text, content moves below the fold).
2. **Keyboard-aware visibility:** the top of the keyboard is the bottom of the visible area.
3. **Unreachable elements are recorded in the report**, and the advisory variant doesn't fail the run (`strict` driver mode).
4. Saria reports the **root cause** (password field covered), not 8 knock-on "not found" entries.
5. Keyboard UI (the QuickType prediction bar) is filtered out of audit findings.
6. The triage queue groups one problem into one item, and a group affecting both apps isn't labeled a parity difference.

## Promotion: duplicate "Buy" labels (gate 5)
**Approved by the project owner** (2026-12-05) from Saria's triage queue.

1. **Contract:** [`SPEC.md`](../../contract/SPEC.md) gets an accessibility rule (unique button labels, WCAG 2.2 SC 2.4.6) and the Buy buttons' labels ("Buy Rupee", …; visible text stays "Buy"). [`checkpoints.json`](../../contract/checkpoints.json) gets `rules.uniqueButtonLabels` and the expected labels.
2. **Deterministic test:** the Mirror of Twilight checks both on every run (`Mirror.duplicateButtonLabels`).
3. **Red first:** before the fix, the test failed in **both** apps, with 24 `SPEC_VIOLATION`s and no `PARITY_DIFF` (both apps were equally wrong): [`promotion-red/mirror-report.md`](promotion-red/mirror-report.md).
4. **Fix:** `accessibilityLabel` on the Buy buttons in Hyrule (`balance.tsx`, `ui.tsx`) and Lorule (`PortfolioView.swift`).
5. **Green after the fix:** see [`promotion-green/mirror-report.md`](promotion-green/mirror-report.md).

## Not done yet (candidates for the next promotions)
- ~~Lorule text-size support~~: **done in [LRL-15](../LRL-15/README.md)**. Lorule did *not* inherit Hyrule's keyboard problem; the fix surfaced a driver bug (H-08) and a layout bug (B-14) instead.
- Hyrule keyboard-aware scrolling at large text.
- Hiding decorative ▲ / ✦ from VoiceOver in both apps.
- Verifying the two AI over-reach claims with Accessibility Inspector or a VoiceOver-order capture.
