# LRL-15: Lorule ignores the user's text size (B-04) — fixed

**Bug:** Lorule used fixed font sizes (`.font(.system(size: 16))`), so it ignored the user's text-size setting (Dynamic Type). Hyrule (React Native) scales text by default, so this was a **parity regression** in the native rewrite. Found in [LRL-11](../LRL-11/README.md).

## Fix
- `Theme.swift`: a `scaledFont(_:weight:)` modifier built on `@ScaledMetric(relativeTo: .body)`. It keeps each design size at the default text size and scales it with the user's setting. `.body` is the curve React Native applies on iOS, so both apps grow by the same factor.
- Every `.font(.system(size:))` in Lorule now uses `scaledFont` (login, portfolio, buy, review, buttons, inputs, section labels).

## Verification
| Check | Before (LRL-11) | After (this folder) |
|---|---|---|
| Standard run | ✅ 11/11, 0 findings | ✅ 11/11, 0 findings: [`mirror-report.md`](mirror-report.md) |
| Largest text: Lorule text scales | ❌ stayed at default size ([screenshot](../LRL-11/screenshots/largest-text-lorule-login_empty_submit.png)) | ✅ scales ([screenshot](screenshots/largest-text-lorule-review_rup_50.png)) |
| Largest text: Lorule journey | (passed only because text never grew) | ✅ **all 11 checkpoints, 0 Lorule spec violations**: [`mirror-report-largest-text.md`](mirror-report-largest-text.md) |
| Apple audit: Dynamic Type mentions for Lorule | 196 | 1 (a "Text clipped" warning on the password field; at the standard size, so it's B-16, not B-14) |
| Saria baseline: `A11Y-AUDIT-DYNAMIC-TYPE` | 1 finding | **gone**: [`saria-baseline/queue.md`](saria-baseline/queue.md) |

The largest-text report still shows 44 spec violations and many parity diffs. **All of them are Hyrule's**: Hyrule is still stuck at login behind the keyboard (B-05, LRL-14). The parity gap has flipped. The legacy app is now the one that fails at large text, and B-05 should be fixed in Hyrule rather than copied into Lorule.

## What the fix uncovered
Making the text bigger exposed problems the old fixed-size layout had hidden:

1. **H-08 (harness):** at the largest size, Lorule's login failed in the suite. A diagnostic test reproduced it. After the accessibility audit scrolled the page, the driver's center tap didn't leave the cursor at the end of the password field (14 bullets are wider than the field at this size). The backspaces deleted nothing, so "triforce" was **added to** "wrong-password" instead of replacing it: the field held 22 characters (14 + 8). **Fix:** the driver taps the field's trailing edge, then **verifies** the field holds exactly what was typed (secure fields are checked by length only) and retries up to 3 times, recording each retry in the report.
   - My first theory (a tap landing at the keyboard's edge) was wrong. The fix for it was reverted, not kept.
2. **H-09 (harness):** one run typed `0.50` into Hyrule as `050` (a dropped keystroke) and failed the standard suite. The new verify-and-retry covers this. It didn't recur in the final run, so the retry path hasn't been exercised by a real drop yet.
3. **B-14 (app, new):** Lorule's layout doesn't adapt to accessibility sizes. Asset rows stay horizontal and break mid-word ("Rup / ee", "Bu / y", "$3,112. / 05"; [screenshot](screenshots/largest-text-lorule-portfolio_fresh.png)). (Apple's "Text clipped" warning on the password field was also filed here, but it occurs at the standard size; it's now B-16.) It's still usable, so it's medium, not blocking.
