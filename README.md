# Guardian

A release pipeline that proves a rewritten native iOS app behaves exactly like the React Native app it replaces, and blocks any release that doesn't.

> Two worlds, one truth. **Hyrule** is the legacy React Native app. **Lorule** is its native SwiftUI mirror, like the parallel world in *A Link Between Worlds*. The **Guardian** stands between them and decides what ships.

**Core rule:** Nothing ships unless parity and quality gates pass. AI may explain failures, but it can never change a gate result.

Jira: [LRL-1](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-1) · **Bugs found so far: [BUGS.md](BUGS.md)**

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

One journey (login errors → login → portfolio → buy validation → purchase → updated portfolio) runs through **both** apps. Each of the 11 checkpoints is checked two ways (decision D6):

- **SPEC_VIOLATION:** an app doesn't match the expected values in `contract/checkpoints.json`
- **PARITY_DIFF:** Hyrule and Lorule show different things (only `app_title` may differ)

```bash
cd apps/lorule && xcodegen generate
xcodebuild test -project Lorule.xcodeproj -scheme MirrorOfTwilight \
  -destination "platform=iOS Simulator,name=iPhone 17 Pro" -resultBundlePath build/Mirror.xcresult
cd ../.. && scripts/mirror-export.sh apps/lorule/build/Mirror.xcresult evidence/<story>
```

The export writes `mirror-report.json`, a readable **`mirror-report.md`** (verdict first, then only the findings, then every checkpoint folded away), and checkpoint screenshots. Example: [a passing run](evidence/LRL-7/mirror-report.md) and [the planted-bug run](evidence/LRL-8/mirror-report.md). Any saved JSON can be re-rendered with `scripts/mirror-report.py`.

The suite lives in `mirror/` so it belongs to neither app. System prompts such as Password AutoFill's "Save Password?" are dismissed automatically and listed in the report under `interruptions`.

## The Sages (specialist AI test agents)

Advisory agents for accessibility, localization and security that read a Mirror of Twilight evidence bundle and file findings for **human triage**. They can never affect the gate; a run that touches protected repo paths or its own evidence is voided. See [`sages/README.md`](sages/README.md).

## Temple of Time (performance evidence for Rauru)

Measures both apps as **Release** builds: cold launch (XCTest, 5 runs each), memory from login to portfolio, and launch CPU work (Instruments Time Profiler, 3 runs each). Install Hyrule's Release build first (see above).

```bash
cd apps/lorule && xcodegen generate
xcodebuild test -project Lorule.xcodeproj -scheme TempleOfTime \
  -destination "platform=iOS Simulator,name=iPhone 17 Pro" -resultBundlePath build/Temple.xcresult
cd ../.. && scripts/temple-export.py apps/lorule/build/Temple.xcresult evidence/<story>
scripts/temple-profile.py evidence/<story>
```

Simulator numbers are only meaningful **relative** to each other within one run. See [`evidence/LRL-26`](evidence/LRL-26/README.md).

## Checks

```bash
cd apps/hyrule
npm run typecheck
```
