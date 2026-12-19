# LRL-16: Hyrule's title breaks mid-word at large text (B-06) — fixed

**Bug:** at the largest text size, Hyrule's title broke inside a word ("Hyrul / e Wallet"), and the extra height pushed the form down ([before](../LRL-29/green/screenshots/largest-text-hyrule-login_empty_submit.png)). Lorule's title wrapped cleanly ("Lorule / Wallet").

**Why only Hyrule:** at accessibility sizes the two frameworks scale text by different amounts.
- React Native's largest multiplier is 3.57× (`RCTUtils.mm`).
- The iOS body text style that Lorule's `@ScaledMetric` follows grows about 3.1×. **Correction (LRL-41):** that is the body *font* (17 → 53 pt). `@ScaledMetric` uses `UIFontMetrics.scaledValue`, which gives 17 → 48 pt (2.824×) at the largest size, measured in the simulator.

So Hyrule's 34 pt title becomes about 121 pt, and "Hyrule" no longer fits on one line. (LRL-15 said the curves match. That's true only up to XXXL, the largest standard size.)

## Fix (same rule in both apps)
| | Hyrule | Lorule |
|---|---|---|
| Title | `titleFits`: `numberOfLines={2}` + `adjustsFontSizeToFit` + `minimumFontScale={0.5}`, centered | `titleFits()`: `lineLimit(2)` + `minimumScaleFactor(0.5)`, centered |

The title may use at most 2 lines and shrinks only as much as it needs to keep whole words. At standard sizes nothing changes.

## Verification
| Check | Result |
|---|---|
| Standard gate | ✅ 11/11, 0 findings: [`mirror-report.md`](mirror-report.md) |
| Largest-text gate | ✅ 11/11, 0 findings: [`mirror-report-largest-text.md`](mirror-report-largest-text.md) |
| Hyrule title | ✅ "Hyrule / Wallet", whole words ([screenshot](screenshots/largest-text-hyrule-login_empty_submit.png)) |
| Lorule title | ✅ unchanged ([screenshot](screenshots/largest-text-lorule-login_empty_submit.png)) |

## Found while reviewing screenshots
- **B-17 (LRL-39, new, investigate):** right after the first login error appears, Lorule's Sign in button is drawn over the error's last line (2 of 2 runs). When the error is already shown and only its text changes, the spacing is correct ([screenshot](screenshots/largest-text-lorule-login_wrong_password.png)). It's not yet known whether a user sees a lasting overlap or a brief glitch.
- **B-15 (LRL-27), likely not an app bug:** Lorule's white area starts at about 540 pt, which matches the keyboard's top edge (539 pt). `app.screenshot()` doesn't capture the keyboard window, and Lorule shrinks its scroll view for the keyboard, so the screenshot shows blank space where the keyboard is. This explanation still needs a full-screen screenshot to confirm.
