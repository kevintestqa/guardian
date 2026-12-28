# Guardian

A release pipeline that proves a rewritten native iOS app behaves exactly like the React Native app it replaces, and blocks any release that doesn't.

> Two worlds, one truth. **Hyrule** is the legacy React Native app. **Lorule** is its native SwiftUI mirror, like the parallel world in *A Link Between Worlds*. The **Guardian** stands between them and decides what ships.

**Start here:** [Recruiter (1 min)](docs/README-recruiter.md) · [Hiring manager (5 min)](docs/README-hiring-manager.md) · [Leadership (2 min)](docs/README-leadership.md) · [Architecture diagram](docs/ARCHITECTURE.md)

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
  locales.json       Per-region Buy rows: the region's decimal separator (D12, LRL-12): de, en_DE, es_ES, es_MX, ja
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

**The decision is a generated document.** `scripts/release-decision.py` reads a gate run's evidence and writes `RELEASE-DECISION.md`: 🟢 GO or 🔴 NO-GO, each blocking check with its decision number and evidence link, open bugs that don't block, and a line for the owner's sign-off. It refuses evidence from any tree but the one being released (a fingerprint of the apps, contract and Mirror, recorded at export), and it has no override flag. Every rule is proven by a mutation check (22 of 22). Decisions: [GO, signed](docs/RELEASE-DECISION.md) (2026-12-20); then [**NO-GO**](docs/RELEASE-DECISION-NO-GO.md) on the first D17 run the same day: 9 of 11 checks passed, blocked by B-21 (D15) and B-22 (D18). After the B-22 fix, [2026-12-21](evidence/release-2026-12-21/RELEASE-DECISION.md): 10 of 11, blocked only by B-21. After the B-21 fix, [2026-12-24](evidence/release-2026-12-24/RELEASE-DECISION.md): 🟢 GO, 11 of 11; again on [2026-12-27](evidence/release-2026-12-27/RELEASE-DECISION.md) after the concurrency-warning fixes (both awaiting the owner's sign-off). `--lang es|fr|ja` writes the same decision in Spanish, French or Japanese ([es](docs/RELEASE-DECISION-NO-GO.es.md) · [fr](docs/RELEASE-DECISION-NO-GO.fr.md) · [ja](docs/RELEASE-DECISION-NO-GO.ja.md)); the mutation check runs every case in every language and a missing translation stops the script.

| Check | Blocks a release? | Since |
|---|---|---|
| Mirror of Twilight, **standard text size**: 11 checkpoints, 0 spec violations, 0 parity diffs, every element reachable | **Yes** | D6 (Epic 2) |
| Mirror of Twilight, **largest accessibility text size** (AX-XXXL): the same checks | **Yes** | **D8**, 2026-12-05 ([LRL-29](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-29)) |
| Mirror of Twilight, **boundary values**: the 23 Buy-screen rows in `contract/boundaries.json` plus a purchase that spends all cash (27 checkpoints), 0 spec violations, 0 parity diffs | **Yes** | **D11**, 2026-12-06 ([LRL-31](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-31)) |
| Mirror of Twilight, **locales**: the 27 Buy-screen rows in `contract/locales.json`, typed with each region's decimal separator (de_DE, en_DE, es_ES, es_MX, ja_JP), 0 spec violations, 0 parity diffs | **Yes** | **D13**, 2026-12-07 ([LRL-12](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-12)) |
| Mirror of Twilight, **pseudo-language** (en-XA): the standard journey with every UI string accented, bracketed and about 40% longer; expected values generated from the English by `scripts/pseudo.py`. 0 spec violations, 0 parity diffs | **Yes** | **D16**, 2026-12-18 ([LRL-12](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-12)) |
| **String drift** (`scripts/strings-check.py`): Hyrule's and Lorule's string files have the same keys and text, and every call in the code uses a real key with the right placeholders. Runs in under a second, before the Mirror | **Yes** | **D14**, 2026-12-18 ([LRL-12](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-12)) |
| **Release builds**: both apps were tested as Release builds, as they ship (recorded at export from the installed apps) | **Yes** | **D17**, 2026-12-20 |
| **Security** (Impa's deterministic checks, captured after the gate): nothing sensitive in either app's files or on the pasteboard, and no App Transport Security exceptions, unless a current accepted risk covers it | **Yes** | **D18**, 2026-12-20 |
| Accessibility capture (Apple's `performAccessibilityAudit`), the Sages' judgment (Saria, Rauru, Impa's AI layer), Impa's snapshot, log and bundle checks | No: advisory, human triage | D7 |

**D8: the largest-text journey is a release gate.** Approved by the project owner on 2026-12-05.
- **Why:** users who set the largest text size must be able to sign in, see their holdings and buy. The run had never passed, so until B-05 ([LRL-14](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-14)) and B-14 ([LRL-25](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-25)) were fixed it was advisory only. It now passes with 0 findings in both apps.
- **Proof it blocks:** with Hyrule's B-14 fix planted back out, the gate failed with 6 spec violations and 6 parity diffs ([planted run](evidence/LRL-29/planted/mirror-report-largest-text.md)). With the real apps it passes ([green run](evidence/LRL-29/green/mirror-report-largest-text.md)).
- **Limits:** the gate checks values and that every element can be reached, **not how the screen looks**. Words broken mid-word, or text that doesn't scale at all (B-04), would still pass. Screenshot review and Saria cover those.

**D11: boundary values are a release gate on every run.** Approved by the project owner on 2026-12-06.
- **Why:** fees and cash limits are money. An off-by-one at the fee flip ($99.50), at half-up rounding ($100.50) or at the exact-cash edge ($2,475.25) is a release blocker, not a warning.
- **Two layers:** `scripts/boundaries-check.py` recomputes every row from SPEC.md, so the table itself can't be wrong; `testBoundaries` then runs it through both apps.
- **Proof it blocks:** with Lorule's fee planted to round half-down, exactly the two rows at those edges failed ([planted run](evidence/LRL-31/planted/mirror-report-boundaries.md)). With the real apps it passes ([green run](evidence/LRL-31/green/mirror-report-boundaries.md)).
- **Cost:** about 5.5 extra minutes, so the full gate took about 8.5. Revisit when CI (Epic 3) can run tests in parallel.

**D19: CI tests on the same simulator as the local evidence.** Approved by the project owner on 2026-12-27.
- **What:** iPhone 17 Pro, iOS 26.5 build **23F77**, Xcode 27.3: the same as the local reference simulator. CI downloads the runtime by build number (`REF_BUILD`) and serves it from the Actions cache; any other build fails the run. Newer iOS versions run in the nightly matrix (CI 4) and don't block a release.
- **Why:** a release decision compares against evidence, so a difference must come from the app, not the environment. Asking Apple for "iOS 26.5" returned 23F73 on some runs and 23F77 on others; unpinned, CI would sometimes have tested a different OS build without anyone noticing ([LRL-47](evidence/LRL-47/README.md)).
- **Cost:** about 3 minutes per run to restore, import and boot the simulator, and 7.85 GiB of the repo's 10 GB cache allowance.
- **Rejected:** the iOS 27.2 simulator already on the runner. Faster, but CI would no longer match any local evidence.
- **Changing the reference** (e.g. to iOS 27) is a new decision: update `REF_BUILD`, record a new local baseline, and supersede D19.

**D18: Impa's deterministic security checks block a release.** Approved by the project owner on 2026-12-20.
- **What blocks:** a credential, email or balance stored in clear text in either app's files (SEC-DATA-AT-REST), on the pasteboard after the journey (SEC-PASTEBOARD), or any App Transport Security exception (SEC-ATS). A finding covered by a current accepted risk in `contract/accepted-risks.json` passes, as AR-01 does for the demo credentials.
- **Severity doesn't matter here:** any uncovered finding of these rules blocks, even a low one. B-22 (low) blocks today until it's fixed or accepted. D15 sets the bar for the bug ledger; D18 is a rule about the shipped build.
- **What stays advisory:** the AI layer (D7), the snapshot, log and bundle checks, and the keyboard-cache check, which is unproven ([slice 2](evidence/LRL-13/slice2/README.md)).
- **Fail-closed:** no capture, a capture from another tree or a Debug build all fail. Proof: 7 mutation cases (22 of 22 in all), including an accepted ATS risk that correctly passes.

**D17: the gate tests both apps as Release builds.** Approved by the project owner on 2026-12-20.
- **Why:** until then the gate compared a **Debug** Lorule with a Release Hyrule (H-16): `xcodebuild test` builds the app under test as Debug unless told otherwise. Debug builds differ in optimization, logging and what they bundle, so a bug that exists only in the shipped build could pass. Found while checking whether B-21 was a Debug artifact (it isn't).
- **How it's enforced:** the gate runs with `-configuration Release`; `scripts/mirror-export.sh` records which build of each app was installed (an Xcode Debug build carries a `.debug.dylib`), and `scripts/release-decision.py` fails a run that tested a Debug build or didn't record it.
- **Proof it blocks:** two mutation cases, a Debug Lorule and evidence exported before D17, both give NO-GO.

**D16: the pseudo-language journey is a release gate.** Approved by the project owner on 2026-12-18.
- **Why:** it is the only check that sees text a user would get untranslated: a string hard-coded in a view never went through the string files, so D14 can't see it either, but in `en-XA` it shows up without brackets. It also shows what clips when a language runs about 40% longer than English.
- **Proof it blocks:** a hard-coded fee line in Lorule and a missing translation in Hyrule each failed the journey; both apps fell back to English rather than showing the key ([evidence](evidence/LRL-12/slice2-pseudo/README.md)).
- **Cost:** about 1.5 minutes; the full gate now takes 16 to 22 minutes (5 tests; it varies run to run). CI parallelism (Epic 3) is the fix.

**D14: string drift is a release gate.** Approved by the project owner on 2026-12-18.
- **Why:** each app keeps its own string files, as a real rewrite does (the owner chose this over one shared file, so the problem stays visible). Files that drift apart show users different words in the two apps; a call with the wrong key or placeholder shows them `buy.fee` or `Available {cash}`. The Mirror sees only the screens it visits, in the languages it runs.
- **Proof it blocks:** 8 planted drifts each caught, and the allowed difference (the app titles) not flagged ([evidence](evidence/LRL-12/slice2-strings/README.md)).
- **Cost:** under a second.

**D13: locale rows are a release gate on every run.** Approved by the project owner on 2026-12-07.
- **Why:** before D12, a German user could only buy whole dollars (B-19): the de_DE decimal keypad types `,` and has no `.` key, and both apps rejected `,`. Both apps agreed, so the parity check could never see it; only a spec rule plus per-region rows can.
- **Two layers, as D11:** `scripts/boundaries-check.py` also recomputes `contract/locales.json` from SPEC.md (and refuses rows the region's keypad can't type); `testLocales` launches both apps in each region and types the rows.
- **Proof it blocks:** on the Hyrule build from before the fix, exactly the 9 predicted rows failed (30 spec violations, 30 parity diffs); the 6 rows that are invalid or whole either way passed ([red run](evidence/LRL-12/red/mirror-report-locales.md)). With both apps fixed it passes ([green run](evidence/LRL-12/green/mirror-report-locales.md)). A second plant in Lorule, the separator guessed from the user's preferred language instead of the region, failed exactly the 4 predicted en_DE and es_MX rows ([planted run](evidence/LRL-12/planted-preferred-language/mirror-report-locales.md)): those two regions exist to catch it.
- **Cost:** about 6 extra minutes with 5 regions; the full gate now takes about 15 (4 tests). CI parallelism (Epic 3) is the fix.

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
| D12 | The Buy amount accepts the decimal separator of the user's region, which is what the decimal keypad types: `,` in de_DE and en_DE, `.` in en_US; the other separator is invalid. Money is still displayed in the US format everywhere. Decided 2026-12-07 ([LRL-12](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-12)): before it, a German user could only buy whole dollars, in both apps (B-19) |
| D13 | Locale rows are a release gate on every run (above) |
| D14 | String drift between the apps is a release gate (above) |
| D15 | An open critical or high bug in BUGS.md blocks a release even when every test passes; medium and low are listed as advisory. Decided 2026-12-18, enforced by the release decision document (Epic 4) |
| D16 | The pseudo-language journey is a release gate (above) |
| D17 | The gate tests both apps as Release builds, and the release decision checks it (above) |
| D18 | Impa's deterministic security checks (data at rest, pasteboard, App Transport Security) block a release (above) |
| D19 | CI tests on the same simulator as the local evidence: iPhone 17 Pro, iOS 26.5 build 23F77, Xcode 27.3, pinned by build number and cached (above) |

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
