# Guardian

A release pipeline that proves a rewritten native iOS app behaves exactly like the React Native app it replaces, and blocks any release that doesn't.

> Two worlds, one truth. **Hyrule** is the legacy React Native app. **Lorule** is its native SwiftUI mirror, like the parallel world in *A Link Between Worlds*. The **Guardian** stands between them and decides what ships.

**Start here:** [Recruiter (1 min)](docs/README-recruiter.md) · [Hiring manager (5 min)](docs/README-hiring-manager.md) · [Leadership (2 min)](docs/README-leadership.md)

**Core rule:** Nothing ships unless parity and quality gates pass. AI may explain failures, but it can never change a gate result.

Jira: [LRL-1](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-1) · **Bugs found so far: [BUGS.md](BUGS.md)** · **How to run everything: [RUNBOOK.md](RUNBOOK.md)**

## Components

| Name | What it is |
|---|---|
| **Hyrule** | Legacy app: React Native (Expo), bundle `com.lorule.hyrule` |
| **Lorule** | Native rewrite: SwiftUI, bundle `com.lorule.native` |
| **Mirror of Twilight** | One XCUITest suite that drives both apps and reports every difference |
| **Guardian gate** | Release gate as code: fail-closed thresholds and a decision log |
| **Lens of Truth** | AI failure triage (flaky / real / infrastructure); a human approves, and it can't touch the gate |
| **Sheikah Slate** | Metrics dashboard that drives staged-rollout go/no-go |

## Layout

```
contract/            Shared source of truth for both apps
  SPEC.md            Screens, flow, rules, math and reference values
  accessibility-ids.json
  fixtures.json      Fake user, cash, assets and fee rules
  checkpoints.json   Expected values at each journey checkpoint
  boundaries.json    Boundary-value rows for the Buy screen (LRL-31)
apps/
  hyrule/            React Native (Expo)
  lorule/            SwiftUI (XcodeGen project.yml + LoruleUITests)
evidence/            Gate evidence per Jira story
```

## Run Hyrule (needs full Xcode + an iOS simulator)

```bash
cd apps/hyrule
npm install
npx expo prebuild --clean --platform ios   # always regenerate ios/ (a stale one crashed after a repo move; see evidence/LRL-8)
xcodebuild -workspace ios/Hyrule.xcworkspace -scheme Hyrule -configuration Release \
  -destination "platform=iOS Simulator,name=iPhone 17 Pro" -derivedDataPath ios/build build
xcrun simctl install booted ios/build/Build/Products/Release-iphonesimulator/Hyrule.app
xcrun simctl launch booted com.lorule.hyrule
```

Don't use Expo Go, and prefer `xcodebuild` over `npx expo run:ios` for test builds: the latter keeps streaming logs and opens the app with a dev-server link.

Demo login: `link@hyrule.test` / `triforce`

## Run Lorule + the smoke tests

```bash
brew install xcodegen
cd apps/lorule
xcodegen generate                      # creates Lorule.xcodeproj from project.yml
xcodebuild test -project Lorule.xcodeproj -scheme Lorule \
  -destination "platform=iOS Simulator,name=iPhone 17 Pro"
```

The smoke tests launch **both** apps by bundle ID, so install Hyrule on the same simulator first.

## Run the Mirror of Twilight (parity suite)

One journey (login errors → login → portfolio → buy validation → purchase → updated portfolio) runs through **both** apps, twice: at the standard text size and at the largest accessibility text size. Both runs are release gates (see [Release gate](#release-gate)). Each of the 11 checkpoints is checked two ways (decision D6):

- **SPEC_VIOLATION:** an app doesn't match the expected values in `contract/checkpoints.json`
- **PARITY_DIFF:** Hyrule and Lorule show different things (only `app_title` may differ)

```bash
cd apps/lorule && xcodegen generate
xcodebuild test -project Lorule.xcodeproj -scheme MirrorOfTwilight \
  -destination "platform=iOS Simulator,name=iPhone 17 Pro" -resultBundlePath build/Mirror.xcresult
cd ../.. && scripts/mirror-export.sh apps/lorule/build/Mirror.xcresult evidence/<story>
```

The export writes `mirror-report.json` and `mirror-report-largest-text.json`, a readable **`mirror-report.md`** (verdict first, then only the findings, then every checkpoint folded away), and checkpoint screenshots. Example: [a passing run](evidence/LRL-7/mirror-report.md) and [the planted-bug run](evidence/LRL-8/mirror-report.md). Any saved JSON can be re-rendered with `scripts/mirror-report.py`.

The suite lives in `mirror/` so it belongs to neither app. System prompts such as Password AutoFill's "Save Password?" are dismissed automatically and listed in the report under `interruptions`.

## Release gate

A release ships only if **every** blocking check passes. Fail-closed: a check that can't run counts as failed.

| Check | Blocks a release? | Since |
|---|---|---|
| Mirror of Twilight, **standard text size**: 11 checkpoints, 0 spec violations, 0 parity diffs, every element reachable | **Yes** | D6 (Epic 2) |
| Mirror of Twilight, **largest accessibility text size** (AX-XXXL): the same checks | **Yes** | **D8**, 2026-12-05 ([LRL-29](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-29)) |
| Mirror of Twilight, **boundary values**: the 23 Buy-screen rows in `contract/boundaries.json` plus a purchase that spends all cash (27 checkpoints), 0 spec violations, 0 parity diffs | **Yes** | **D11**, 2026-12-06 ([LRL-31](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-31)) |
| Accessibility capture (Apple's `performAccessibilityAudit`), the Sages (Saria, Rauru) | No: advisory, human triage | D7 |

**D8: the largest-text journey is a release gate.** Approved by the project owner on 2026-12-05.
- **Why:** users who set the largest text size must be able to sign in, see their holdings and buy. The run had never passed, so until B-05 ([LRL-14](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-14)) and B-14 ([LRL-25](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-25)) were fixed it was advisory only. It now passes with 0 findings in both apps.
- **Proof it blocks:** with Hyrule's B-14 fix planted back out, the gate failed with 6 spec violations and 6 parity diffs ([planted run](evidence/LRL-29/planted/mirror-report-largest-text.md)). With the real apps it passes ([green run](evidence/LRL-29/green/mirror-report-largest-text.md)).
- **Limits:** the gate checks values and that every element can be reached, **not how the screen looks**. Words broken mid-word, or text that doesn't scale at all (B-04), would still pass. Screenshot review and Saria cover those.

**D11: boundary values are a release gate on every run.** Approved by the project owner on 2026-12-06.
- **Why:** fees and cash limits are money. An off-by-one at the fee flip ($99.50), at half-up rounding ($100.50) or at the exact-cash edge ($2,475.25) is a release blocker, not a warning.
- **Two layers:** `scripts/boundaries-check.py` recomputes every row from SPEC.md, so the table itself can't be wrong; `testBoundaries` then runs it through both apps.
- **Proof it blocks:** with Lorule's fee planted to round half-down, exactly the two rows at those edges failed ([planted run](evidence/LRL-31/planted/mirror-report-boundaries.md)). With the real apps it passes ([green run](evidence/LRL-31/green/mirror-report-boundaries.md)).
- **Cost:** about 5.5 extra minutes, so the full gate takes about 8.5. Revisit when CI (Epic 3) can run tests in parallel.

### Decision log
| ID | Decision |
|---|---|
| D1 | iOS first |
| D2 | XCUITest, not Appium: one Swift suite launches both apps by bundle ID |
| D3 | Hyrule is an Expo app, tested only as a real native build, never in Expo Go |
| D4 | iOS matrix: 18 through 27 |
| D5 | Project renamed Lorule → Guardian (the name clashed with the SwiftUI app); parity suite named Mirror of Twilight |
| D6 | Two oracles per checkpoint: the spec (`SPEC_VIOLATION`) and the other app (`PARITY_DIFF`); only `app_title` may differ |
| D7 | Sages read a captured evidence bundle and never drive the apps; they're advisory and can't affect the gate |
| D8 | The largest-text journey is a release gate (above) |
| D9 | Rauru (performance) judges physical-device evidence only; simulator evidence is refused ([LRL-30](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-30)) |
| D10 | Signing out clears everything about the user from the app; signing back in restores only that user's own data, as brokerage apps do. Decided 2026-12-05; implemented in [LRL-35](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-35) (epic [LRL-34](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-34)) |
| D11 | Boundary values are a release gate on every run (above) |

## The Sages (specialist AI test agents)

Advisory agents for accessibility, localization and security that read a Mirror of Twilight evidence bundle and file findings for **human triage**. They can never affect the gate; a run that touches protected repo paths or its own evidence is voided. See [`sages/README.md`](sages/README.md).

## Temple of Time (performance evidence for Rauru)

Measures both apps as **Release** builds: cold launch (XCTest, 5 runs each), memory from login to portfolio, and launch CPU work (Instruments Time Profiler, 3 runs each). Install Hyrule's Release build first (see above).

**Physical devices only (D9, [LRL-30](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-30)).** A simulator runs on the Mac's CPU and memory, so its numbers say nothing about a phone. The tests skip on a simulator, and the Sage runner refuses simulator evidence before Rauru reads it. Device runs come with the device farm; until then the commands below need a connected, signed iPhone, and `temple-profile.py` still has to be ported from the simulator to devices.

```bash
cd apps/lorule && xcodegen generate
xcodebuild test -project Lorule.xcodeproj -scheme TempleOfTime \
  -destination "id=<physical iPhone UDID>" -resultBundlePath build/Temple.xcresult
cd ../.. && scripts/temple-export.py apps/lorule/build/Temple.xcresult evidence/<story>
scripts/temple-profile.py evidence/<story>
```

The first Rauru evidence ([`evidence/LRL-26`](evidence/LRL-26/README.md)) was measured on a simulator before D9. Its launch result was inconclusive, which is why D9 exists; Rauru now refuses it.

## Checks

```bash
cd apps/hyrule
npm run typecheck
```
