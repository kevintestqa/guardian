# LRL-14: Hyrule's login is stuck behind the keyboard (B-05) — fixed

**Bug:** at the largest text size, Hyrule's login form is taller than the space above the keyboard. Once the keyboard was up, the password field and Sign in sat under it and the page couldn't be scrolled to them, so login was blocked ([before](../LRL-11/screenshots/largest-text-hyrule-login_wrong_password.png)). Found by the Mirror of Twilight in [LRL-11](../LRL-11/README.md). Lorule never had it: SwiftUI's `ScrollView` makes room for the keyboard on its own.

## Fix
- `apps/hyrule/src/components/ui.tsx`: the shared `Screen` scroll view sets `automaticallyAdjustKeyboardInsets`. React Native then adds the keyboard's height to the scroll view's bottom inset, as UIKit and SwiftUI do, so everything under the keyboard can be scrolled into view. One prop on the shared component, so every Hyrule screen gets it (login, portfolio, buy, review).

## Proof the app fix works on its own
A temporary diagnostic test (deleted after use) focused the email field at the largest size and dragged the page by hand:

| Keyboard open | Password field top | Sign in bottom | Visible area ends at |
|---|---|---|---|
| Email field focused | 523 pt | 733 pt | 539 pt |
| After two drags | 275 pt | **485 pt: fully visible** | 539 pt |

## Two test-driver bugs found while verifying (H-10)
The first rerun still failed at login, though the app was fixed. Both causes were in the Mirror's driver, not the app:

1. **The keyboard's suggestion bar wasn't counted as keyboard.** XCUITest's `Keyboard` element starts below the suggestion bar (583 pt here; the bar starts at 539 pt). The password field's center was under the bar, yet `isHittable` said yes, so the driver tapped the bar and typing failed with "Neither element nor any descendant has keyboard focus". **Fix:** find the keyboard's real top edge, bar included, and only call an element reachable when it's hittable **and** entirely above that edge.
2. **The scroll gesture started on the form.** `swipeUp()` starts at the scroll view's center, which at this size is on a field or button. The diagnostic showed the page moving the **wrong way** (523 → 567 pt) and snapping back, and the focused email field picked up a stray character ("link@hyrule.testi"). **Fix:** drag vertically in the screen's left margin. Both apps pad screens by 20 pt, so the finger never touches a control.

## Verification
| Check | Before (LRL-15 run) | After (this folder) |
|---|---|---|
| Standard run | ✅ 11/11, 0 findings | ✅ 11/11, 0 findings: [`mirror-report.md`](mirror-report.md) |
| Largest text: Hyrule logs in | ❌ password and Sign in unreachable (8 scroll attempts each) | ✅ logs in, buys, and completes the journey; no retries, nothing unreachable |
| Largest text: findings | 44 spec violations · 110 parity diffs | **6 · 6**: [`mirror-report-largest-text.md`](mirror-report-largest-text.md) |
| Largest text: Lorule | 0 spec violations | 0 spec violations (the driver changes didn't break it) |

## What the fix uncovered
The 6 remaining findings are new information that B-05 used to hide. At the largest size, **Hyrule's asset rows squeeze the name and quantity column to zero width**, so both disappear, and the Buy button overflows the card edge ([screenshot](screenshots/largest-text-hyrule-portfolio_fresh.png)). This is the Hyrule side of **B-14** (LRL-25), which had been recorded as "Hyrule unknown: blocked by B-05". Hyrule's version is worse than Lorule's: Lorule's rows break mid-word, while Hyrule's hide the asset name entirely.
