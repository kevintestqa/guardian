# Bug-fix pass: B-01, B-02, B-07, B-08 fixed or triaged; B-15, B-16, B-17 investigated

Jira: [LRL-17](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-17) (B-07), with LRL-18 (B-08), LRL-19 (B-01), LRL-20 (B-02), LRL-27 (B-15), LRL-28 (B-16), LRL-39 (B-17). Ledger: [BUGS.md](../../BUGS.md).

Evidence in this folder is from the final run: full gate with accessibility capture, iPhone 17 Pro / iOS 26.5 simulator.

## Gate

| Test | Checkpoints | Spec violations | Parity diffs |
|---|---|---|---|
| Standard journey | 11 | 0 | 0 |
| Largest-text journey | 11 | 0 | 0 |
| Boundary values | 27 | 0 | 0 |

3 of 3 tests passed, `xcodebuild` exit 0. No checkpoint logged "Layout still moving" (H-12).

## Fixes

| Bug | Change | Verified by |
|---|---|---|
| B-01 Hyrule ▲ black | `color: colors.gold` | [screenshot](screenshots/hyrule-login_empty_submit.png) |
| B-02 placeholder gray differs | Lorule placeholders use `Theme.muted` | Darkest pixel of the Email placeholder: Lorule `#CFCFD1` → `#6F7D76`; Hyrule `#6F7D76` (before and after) |
| B-07 ▲ / ✦ read by VoiceOver | Hidden from accessibility in both apps | Neither glyph appears in any accessibility capture (both apps, both text sizes) |
| B-08 gold glyphs fail contrast (2.22:1) | None: Owner accepted them as decorative (WCAG 1.4.11 exemption) | The 4 gold-glyph contrast flags are gone from the Apple audit |
| B-17 Sign in over the error | Harness fix H-12: `settle()` waits for a still layout | [after](screenshots/largest-text-lorule-login_empty_submit.png): error fully visible, button 16 pt below |

## Investigations

- **B-17:** a diagnostic test logged the error and button frames after the first tap ([timeline](b17-timeline.txt)). Lorule overlaps by 7.6 pt at t = 0 while the button is still moving, then holds a 16 pt gap from 0.2 s on, the same as Hyrule. The app was fine; the screenshot was early.
- **B-15:** the leading theory (the keyboard missing from the screenshot) was wrong: no keyboard is up on the portfolio. Full-screen screenshots from 0.3 s to 6 s ([timeline](b15/full-screen-timeline.png)) show the grey background reaching the bottom. The white area appears only in `app.screenshot()`, which captures the app window. Not a bug.
- **B-16:** the audit predicts clipping at larger sizes; the largest-text run shows the field growing to 82 pt and the same-styled email field unclipped. Likely false positive. iOS blanks secure-field contents in screenshots (both apps), so the dots can't be checked visually.

## Found along the way

- **B-18 (new):** at the largest text size, Hyrule's filled email field is truncated ("link@hyrul…"); Lorule shows the full address. [screenshot](screenshots/largest-text-hyrule-login_wrong_password.png)
- **Apple audit contrast flags vary between runs.** Compared with LRL-25, five Lorule flags are new (portfolio text, "Sign out") on code this pass didn't touch, and a "Demo:" flag disappeared without a change. Treat single contrast flags as noise until they repeat.

Diagnostic tests were throwaway and are not committed.
