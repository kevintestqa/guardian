# Bug ledger

Every defect Guardian has found: what caught it, where the evidence is, and where it stands. Update this file in the same commit that finds, fixes or re-classifies a bug.

**Status:** 🔴 open · ✅ fixed · 🔍 needs verification · ⚪ not a bug / accepted
**Found by:** *Mirror* = Mirror of Twilight parity suite · *Saria* = accessibility Sage · *Audit* = Apple `performAccessibilityAudit()` · *Manual* = human review

## App bugs (Hyrule = React Native, Lorule = SwiftUI)

| ID | Bug | App(s) | Severity | Found by | Status | Evidence / fix |
|---|---|---|---|---|---|---|
| B-01 | ▲ logo renders **black**; design is gold | Hyrule | low | Manual (LRL-3) | 🔴 open | [screenshot](evidence/LRL-story-1/hyrule-login-ios26.5.png) |
| B-02 | Input placeholder gray differs between apps | Both (parity) | low | Manual (LRL-3) | 🔴 open | [Hyrule](evidence/LRL-story-1/hyrule-login-ios26.5.png) vs [Lorule](evidence/LRL-story-1/lorule-login-ios26.5.png) |
| B-03 | Three buttons all labeled "Buy"; VoiceOver users can't tell which asset they're buying | Both | medium | Saria (LRL-11) | ✅ fixed `549ec01` | Promoted to contract rule `uniqueButtonLabels`; [red](evidence/LRL-11/promotion-red/mirror-report.md) → [green](evidence/LRL-11/promotion-green/mirror-report.md) |
| B-04 | **Ignores the user's text-size setting** (Dynamic Type): SwiftUI fixed font sizes | Lorule only (**parity regression**) | high | Saria + Audit (LRL-11) | 🔴 open | [LRL-11 write-up](evidence/LRL-11/README.md), [largest-text report](evidence/LRL-11/mirror-report-largest-text.md) |
| B-05 | At the largest text size, the password field and Sign in are stuck **behind the keyboard**; login is blocked | Hyrule | critical | Mirror driver + Saria (LRL-11) | 🔴 open | [screenshot](evidence/LRL-11/screenshots/largest-text-hyrule-login_wrong_password.png); scroll view doesn't make room for the keyboard |
| B-06 | At the largest text size, the title breaks mid-word ("Hyrul / e") and pushes the form off-screen | Hyrule | medium | Manual review of Saria evidence (LRL-11) | 🔴 open | [screenshot](evidence/LRL-11/screenshots/largest-text-hyrule-login_empty_submit.png) |
| B-07 | Decorative ▲ / ✦ are read aloud by VoiceOver ("up-pointing triangle") | Both | medium | Saria AI (LRL-11) | 🔴 open | [Saria queue](evidence/LRL-11/saria/queue.md) |
| B-08 | Gold ▲ / ✦ fail color contrast | Lorule (Hyrule's will too once B-01 is fixed) | medium | Audit (LRL-11) | 🔴 open | [Saria baseline queue](evidence/LRL-11/saria-baseline/queue.md) |
| B-09 | iOS shows "Save Password?" **twice** for Hyrule, once for Lorule | Parity (environment-level) | low | Mirror (LRL-5) | 🔍 investigate | `interruptions` in [mirror report](evidence/LRL-epic2/mirror-report.md) |
| B-10 | Hyrule may expose every text element twice to VoiceOver | Hyrule | medium | Saria AI (LRL-11) | 🔍 unverified (AI claim; XCUITest tree ≠ what VoiceOver reads) | [LRL-11 write-up](evidence/LRL-11/README.md) |
| B-11 | Review and asset rows may be read in the wrong order | Both | medium | Saria AI (LRL-11) | 🔍 unverified (evidence is position-sorted, can't show real VoiceOver order) | [LRL-11 write-up](evidence/LRL-11/README.md) |
| B-12 | Apple audit: money values "label not human-readable" | Both | — | Audit (LRL-11) | ⚪ likely false positive: VoiceOver reads `$3,112.05` correctly | [Saria baseline queue](evidence/LRL-11/saria-baseline/queue.md) |
| B-13 | Apple audit: disabled "Review order" button fails contrast | Lorule | — | Audit (LRL-11) | ⚪ not a bug: WCAG exempts disabled controls | [Saria baseline queue](evidence/LRL-11/saria-baseline/queue.md) |

## Test-harness and build bugs

Defects in Guardian itself. They matter because a broken harness gives false passes or false failures.

| ID | Bug | Found | Status | Fix |
|---|---|---|---|---|
| H-01 | Field clearing deleted a fixed 12 characters; "wrong-password" (14) left `wrtriforce`, so login failed | LRL-5 first run | ✅ fixed `7f8125b` | Clear by the field's actual length |
| H-02 | iOS "Save Password?" sheet covered the app; taps failed | LRL-5 | ✅ fixed `7f8125b` | Dismiss known system prompts and log them in the report |
| H-03 | Prompt appeared mid-snapshot, and a failed snapshot was silently read as an empty screen (flaky failure) | LRL-8 rollback run | ✅ fixed `d06889a` | Dismiss prompts while settling; log failed snapshots |
| H-04 | Hyrule crashed on launch after the repo rename (stale generated `ios/` project) | LRL-8 | ✅ fixed `d06889a` | Always `expo prebuild --clean` + `xcodebuild`; documented in README |
| H-05 | `expo run:ios` never exits (streams logs) and opens Release builds with a dev-server link | LRL-8 | ✅ worked around `d06889a` | Use `xcodebuild` + `simctl install` for test builds |
| H-06 | Driver waited for off-screen elements instead of scrolling; ignored the keyboard covering the screen | LRL-11 | ✅ fixed `549ec01` | Scroll toward elements; keyboard top = visible edge; record unreachable elements |
| H-07 | Saria noise: keyboard QuickType bar flagged as an app element; 8 knock-on "not found" entries filed separately; a group affecting both apps labeled as a parity difference | LRL-11 | ✅ fixed `549ec01` | Filter keyboard UI by class; report root cause only; fix group parity |

## Not in this ledger
- **LRL-8 planted bugs** were deliberate, on a throwaway branch, to prove the suite catches bugs. See [evidence/LRL-8](evidence/LRL-8/README.md).
