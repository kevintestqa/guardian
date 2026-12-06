# Bug ledger

Every defect Guardian has found: **which agent found it**, where the evidence is, its Jira issue, and where it stands. Update this file in the same commit that finds, fixes or re-classifies a bug.

**Status:** 🔴 open · ✅ fixed · 🔍 needs verification · ⚪ not a bug / accepted

## Agents

| Agent | What it is |
|---|---|
| **Mirror of Twilight** | The deterministic parity suite. It drives both apps, checks the spec, and records what it couldn't reach |
| **Saria · baseline** | The accessibility Sage's deterministic layer: Apple's `performAccessibilityAudit()` plus rule checks |
| **Saria · AI** | The accessibility Sage's judgment layer: Claude with read-only tools. Its findings need verification before promotion |
| **Claude Code** | The development assistant building Guardian, reviewing screenshots and evidence by hand during sessions. Not part of Guardian's pipeline |
| **Owner** | The project owner (human): approves promotions and makes triage calls |

**First found by** = the agent that surfaced it first. **Confirmed by** = agents that independently found or verified it.

### Scoreboard (app bugs, by first finder)
| Agent | Found | Of which real bugs (✅/🔴) |
|---|---|---|
| Saria · baseline | 5 | 2 (B-03, B-08). 2 false positives, triaged ⚪. 1 under investigation 🔍 (B-16) |
| Saria · AI | 3 | 1 (B-07). 2 unverified 🔍 |
| Mirror of Twilight | 2 | 1 (B-05). 1 under investigation 🔍 |
| Claude Code | 7 | 5 (B-01, B-02, B-04, B-06, B-14). 2 under investigation 🔍 (B-15, B-17) |

## App bugs (Hyrule = React Native, Lorule = SwiftUI)

| ID | Bug | App(s) | Severity | First found by | Confirmed by | Status | Jira | Evidence / fix |
|---|---|---|---|---|---|---|---|---|
| B-01 | ▲ logo renders **black**; design is gold | Hyrule | low | Claude Code (screenshot review, LRL-3) | — | 🔴 open | [LRL-19](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-19) | [screenshot](evidence/LRL-story-1/hyrule-login-ios26.5.png) |
| B-02 | Input placeholder gray differs between apps | Both (parity) | low | Claude Code (screenshot review, LRL-3) | — | 🔴 open | [LRL-20](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-20) | [Hyrule](evidence/LRL-story-1/hyrule-login-ios26.5.png) vs [Lorule](evidence/LRL-story-1/lorule-login-ios26.5.png) |
| B-03 | Three buttons all labeled "Buy"; VoiceOver users can't tell which asset they're buying | Both | medium | Saria · baseline (LRL-11) | Saria · AI; promotion approved by Owner | ✅ fixed `549ec01` | [LRL-24](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-24) | Contract rule `uniqueButtonLabels`; [red](evidence/LRL-11/promotion-red/mirror-report.md) → [green](evidence/LRL-11/promotion-green/mirror-report.md) |
| B-04 | **Ignores the user's text-size setting** (Dynamic Type): SwiftUI fixed font sizes | Lorule only (**parity regression**) | high | Claude Code (largest-text screenshot, LRL-11) | Saria · baseline (Apple audit: "Dynamic Type font sizes are unsupported"); Saria · AI | ✅ fixed (LRL-15) | [LRL-15](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-15) | `scaledFont` (`@ScaledMetric`, relative to `.body` like RN); Lorule now completes the largest-text journey with 0 spec violations; Saria's Dynamic Type finding gone. [LRL-15 write-up](evidence/LRL-15/README.md) |
| B-05 | At the largest text size, the password field and Sign in are stuck **behind the keyboard**; login is blocked. Lorule never had it (SwiftUI makes room for the keyboard) | Hyrule | critical | Mirror of Twilight (driver: 8 scroll attempts, LRL-11) | Saria · baseline (filed it); Saria · AI (rated critical) | ✅ fixed (LRL-14) | [LRL-14](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-14) | `automaticallyAdjustKeyboardInsets` on the shared `Screen` scroll view; Hyrule now completes the largest-text journey (44 → 6 spec violations, the rest are B-14). [before](evidence/LRL-11/screenshots/largest-text-hyrule-login_wrong_password.png), [LRL-14 write-up](evidence/LRL-14/README.md) |
| B-06 | At the largest text size, the title breaks mid-word ("Hyrul / e") and pushes the form down | Hyrule | medium | Claude Code (largest-text screenshot, LRL-11) | Saria · AI (in its B-05 finding) | ✅ fixed (LRL-16) | [LRL-16](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-16) | Title wraps to at most 2 lines and shrinks to keep whole words (both apps). Cause: RN scales text up to 3.57× at accessibility sizes, iOS body text about 3.1×. [LRL-16 write-up](evidence/LRL-16/README.md) |
| B-07 | Decorative ▲ / ✦ are read aloud by VoiceOver ("up-pointing triangle") | Both | medium | Saria · AI (LRL-11) | Claude Code (checked the element list) | 🔴 open | [LRL-17](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-17) | [Saria queue](evidence/LRL-11/saria/queue.md) |
| B-08 | Gold ▲ / ✦ fail color contrast | Lorule (Hyrule's will too once B-01 is fixed) | medium | Saria · baseline (Apple audit, LRL-11) | — | 🔴 open | [LRL-18](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-18) | [Saria baseline queue](evidence/LRL-11/saria-baseline/queue.md) |
| B-09 | iOS shows "Save Password?" **twice** for Hyrule, once for Lorule | Parity (environment-level) | low | Mirror of Twilight (interruptions log, LRL-5) | — | 🔍 investigate | [LRL-21](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-21) | `interruptions` in [mirror report](evidence/LRL-epic2/mirror-report.md) |
| B-10 | Hyrule may expose every text element twice to VoiceOver | Hyrule | medium | Saria · AI (LRL-11) | — (XCUITest tree ≠ what VoiceOver reads) | 🔍 unverified | [LRL-22](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-22) | [LRL-11 write-up](evidence/LRL-11/README.md) |
| B-11 | Review and asset rows may be read in the wrong order | Both | medium | Saria · AI (LRL-11) | — (evidence is position-sorted; can't show real VoiceOver order) | 🔍 unverified | [LRL-23](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-23) | [LRL-11 write-up](evidence/LRL-11/README.md) |
| B-12 | Apple audit: money values "label not human-readable" | Both | — | Saria · baseline (Apple audit, LRL-11) | Triaged by Claude Code: VoiceOver reads `$3,112.05` correctly | ⚪ likely false positive | — | [Saria baseline queue](evidence/LRL-11/saria-baseline/queue.md) |
| B-13 | Apple audit: disabled "Review order" button fails contrast | Lorule | — | Saria · baseline (Apple audit, LRL-11) | Triaged by Claude Code: WCAG exempts disabled controls | ⚪ not a bug | — | [Saria baseline queue](evidence/LRL-11/saria-baseline/queue.md) |
| B-14 | At the largest text size, layouts don't adapt: asset rows stay horizontal. Lorule breaks words mid-word ("Rup / ee", "Bu / y", "$3,112. / 05"); **Hyrule squeezes the asset name and quantity to zero width (hidden) and the Buy button overflows the card** (found once B-05 was fixed, LRL-14) | Both | medium | Claude Code (largest-text screenshot, LRL-15) | Mirror of Twilight (Hyrule's `asset_qty_*` absent, LRL-14) | ✅ fixed (LRL-25) | [LRL-25](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-25) | Rows stack at accessibility sizes (SwiftUI `isAccessibilitySize`; RN `fontScale > 1.5`, the same cutoff); money values stay on one line and shrink to fit. **Largest-text run 0 · 0 for the first time.** [LRL-25 write-up](evidence/LRL-25/README.md) |
| B-15 | At the largest text size, Lorule's grey page background stops about 530 pt down the portfolio; the rest is white | Lorule | low | Claude Code (screenshot review, LRL-25) | — | 🔍 likely not a bug | [LRL-27](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-27) | [screenshot](evidence/LRL-25/screenshots/largest-text-lorule-portfolio_fresh.png); also in [LRL-15's](evidence/LRL-15/screenshots/largest-text-lorule-portfolio_fresh.png). Leading explanation (LRL-16): the white area starts at the keyboard's top edge (≈540 pt); `app.screenshot()` omits the keyboard window and Lorule shrinks for the keyboard. Confirm with a full-screen screenshot |
| B-16 | Apple audit: "Text clipped" on the password field at the **standard** text size (was misfiled under B-14 in LRL-15) | Lorule | medium | Saria · baseline (Apple audit, LRL-11) | — | 🔍 investigate | [LRL-28](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-28) | [Saria baseline queue](evidence/LRL-25/saria-baseline/queue.md) |
| B-17 | At the largest text size, right after the first login error appears, the Sign in button is drawn over the error's last line (2 of 2 runs); fine once the error is already shown | Lorule | medium | Claude Code (screenshot review, LRL-16) | — | 🔍 investigate | [LRL-39](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-39) | [overlap](evidence/LRL-16/screenshots/largest-text-lorule-login_empty_submit.png) vs [fine](evidence/LRL-16/screenshots/largest-text-lorule-login_wrong_password.png) |

## Test-harness and build bugs

Defects in Guardian itself. They matter because a broken harness gives false passes or false failures. Each was **surfaced** by a failing or suspicious run and **diagnosed** by Claude Code.

| ID | Bug | Surfaced by | Diagnosed by | Status | Fix |
|---|---|---|---|---|---|
| H-01 | Field clearing deleted a fixed 12 characters; "wrong-password" (14) left `wrtriforce`, so login failed | Mirror of Twilight (first run, LRL-5) | Claude Code | ✅ fixed `7f8125b` | Clear by the field's actual length |
| H-02 | iOS "Save Password?" sheet covered the app; taps failed | Mirror of Twilight (LRL-5) | Claude Code (UI hierarchy dump) | ✅ fixed `7f8125b` | Dismiss known system prompts and log them in the report |
| H-03 | Prompt appeared mid-snapshot, and a failed snapshot was silently read as an empty screen (flaky failure) | Mirror of Twilight (LRL-8 rollback run) | Claude Code | ✅ fixed `d06889a` | Dismiss prompts while settling; log failed snapshots |
| H-04 | Hyrule crashed on launch after the repo rename (stale generated `ios/` project) | App launch (LRL-8) | Claude Code (old vs new build, bundle diff) | ✅ fixed `d06889a` | Always `expo prebuild --clean` + `xcodebuild`; documented in README |
| H-05 | `expo run:ios` never exits (streams logs) and opens Release builds with a dev-server link | Build (LRL-8) | Claude Code | ✅ worked around `d06889a` | Use `xcodebuild` + `simctl install` for test builds |
| H-06 | Driver waited for off-screen elements instead of scrolling; ignored the keyboard covering the screen | Mirror of Twilight (largest-text run, LRL-11) | Claude Code | ✅ fixed `549ec01` | Scroll toward elements; keyboard top = visible edge; record unreachable elements |
| H-07 | Saria noise: keyboard QuickType bar flagged as an app element; 8 knock-on "not found" entries filed separately; a group affecting both apps labeled as a parity difference | Saria · baseline output (LRL-11) | Claude Code | ✅ fixed `549ec01` | Filter keyboard UI by class; report root cause only; fix group parity |
| H-08 | Field clearing assumed the cursor was at the end of the text. At the largest size, after the accessibility audit scrolled the page, a center tap didn't leave it there; the deletes missed and "triforce" was appended to "wrong-password" (22 characters), so Lorule's login failed | Mirror of Twilight (largest-text run, LRL-15) | Claude Code (diagnostic test reproducing it; a first theory was wrong and reverted) | ✅ fixed (LRL-15) | Tap the field's trailing edge; verify the field holds exactly the typed text (secure fields by length only); retry up to 3 times and log each retry |
| H-09 | XCUITest dropped a keystroke: `0.50` typed into Hyrule as `050`, failing the standard suite | Mirror of Twilight (standard run, LRL-15) | Claude Code (screenshot) | ✅ mitigated (LRL-15) | Same verify-and-retry as H-08. Didn't recur in the final run, so the retry path hasn't caught a real drop yet |
| H-10 | Two driver faults hid the B-05 fix: (1) XCUITest's Keyboard element leaves out the suggestion bar above the keys, and `isHittable` said yes for a field whose center was under that bar, so the tap hit the bar ("Neither element nor any descendant has keyboard focus"); (2) `swipeUp()` starts at the screen's center, on the form: the page moved the wrong way and snapped back, and the focused email field picked up a stray "i" | Mirror of Twilight (largest-text run after the B-05 fix, LRL-14) | Claude Code (UI hierarchy frames, then a diagnostic test measuring the scroll) | ✅ fixed (LRL-14) | Keyboard top includes the suggestion bar; an element is reachable only when hittable and entirely above it; scroll by dragging in the 20 pt left margin |
| H-11 | Race in `tap()`: it checked reachability twice, in the wait loop and again afterwards. Hyrule's "Save Password?" prompt slid in between the two checks, so the loop was skipped and the guard gave up after 0.4 s instead of waiting 8 s. Buy never opened, and all 20 RUP rows were typed into nothing (48 spec violations + 408 parity diffs, all from this one fault) | Mirror of Twilight (first boundary run, LRL-31) | Claude Code (xcresult screen recording frames + action timeline) | ✅ fixed (LRL-31) | Evaluate reachability once per pass; `tap(_:expecting:)` checks the next screen appeared and dismisses prompts and retries up to 3 times if not |

## Not in this ledger
- **LRL-8 planted bugs** were deliberate, on a throwaway branch, to prove the suite catches bugs. See [evidence/LRL-8](evidence/LRL-8/README.md).
