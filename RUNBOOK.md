# Guardian runbook

Step-by-step operations: build the apps, run the release gate, run the Sages, record results, and recover from known failures. For *what* Guardian is and *why* it works this way, see the [README](README.md) and its decision log (D1–D18).

Every command runs from the repo root unless a step says otherwise.

---

## 0. Pick the simulator by ID, not by name

This Mac has **five** simulators named "iPhone 17 Pro" (one per installed iOS version), so `-destination "name=iPhone 17 Pro"` is ambiguous and fails. Use the ID:

```bash
xcrun simctl list devices booted          # the booted one; or `available` to choose
export SIM=CE1C4A4C-DD81-4B32-A93F-DD01550E1E85   # iPhone 17 Pro, iOS 26.5 (the reference simulator)
xcrun simctl boot $SIM 2>/dev/null; open -a Simulator
```

The reference is iOS 26.5 build **23F77** with Xcode 27.3 (D19); CI uses the same build. Check yours with `xcrun simctl list runtimes | grep 26.5`. If it shows another build, evidence from it doesn't match CI.

---

## 1. One-time setup

| Need | Command / check |
|---|---|
| Full Xcode (not just Command Line Tools) | `xcodebuild -version` |
| XcodeGen | `brew install xcodegen` |
| Hyrule's dependencies | `cd apps/hyrule && npm install` |
| Python 3 (stdlib only) for scripts and Sages | `python3 --version` |
| Jira access (Atlassian connector) | Project **LRL**; the Done transition is id **31** |

---

## 2. Build and install the apps

**Hyrule (React Native, Release).** Always regenerate `ios/` first; a stale one crashed after a repo move (H-04).

```bash
cd apps/hyrule
npx expo prebuild --clean --platform ios
xcodebuild -workspace ios/Hyrule.xcworkspace -scheme Hyrule -configuration Release \
  -destination "id=$SIM" -derivedDataPath ios/build build
xcrun simctl install $SIM ios/build/Build/Products/Release-iphonesimulator/Hyrule.app
cd ../..
```

- After a **JS-only change**, you can skip `prebuild` and just rerun `xcodebuild`; the Release build re-bundles the JavaScript.
- **Smoke-launch before a gate run** after any Hyrule change: `xcrun simctl launch $SIM com.lorule.hyrule`, open Buy once, and check `xcrun simctl spawn $SIM log show --last 2m --predicate 'process == "Hyrule"' | grep "Unhandled JS"` is empty. `tsc` passing proves nothing about Hermes: its `Intl` on iOS lacks `formatToParts` though the types declare it (H-13). After a crash loop, SpringBoard may refuse to launch the app ("denied by service delegate"); reboot the simulator.
- Don't use `npx expo run:ios` for test builds (it never exits, H-05) or Expo Go (D3).
- Typecheck: `cd apps/hyrule && npx tsc --noEmit`.

**Lorule (SwiftUI)** needs no separate step: the test schemes build and install it. Always pass `-configuration Release` to `xcodebuild test` (D17): without it, Xcode builds the app under test as Debug, so the gate tests a build that never ships (H-16). `mirror-export.sh` records which build was installed, and `release-decision.py` refuses a Debug one.

```bash
cd apps/lorule && xcodegen generate && cd ../..   # after any project.yml change, or a fresh clone
```

---

## 3. Run the release gate

The gate is the Mirror of Twilight journey at **two text sizes**, standard (D6) and largest accessibility size (D8), plus the **boundary-value** (D11), **locale** (D13) and **pseudo-language** (D16) tests, plus the **string-drift** check (D14). All six block a release. Run the two quick checks first; they take a second:

```bash
scripts/boundaries-check.py   # must print 54/54 rows match the spec (boundaries + locales)
scripts/strings-check.py      # must print OK (D14, blocking): the apps' string files agree, every call passes the right placeholders,
                              # and the generated pseudo-language files are current (else run scripts/pseudo.py)
```

After changing `scripts/strings-check.py` itself, run `scripts/strings-check-mutations.py <scratch-dir>`: each planted drift must be caught (9 of 9).

```bash
cd apps/lorule && xcodegen generate
rm -rf build/Mirror.xcresult
xcodebuild test -project Lorule.xcodeproj -scheme MirrorOfTwilight -configuration Release \
  -destination "id=$SIM" -resultBundlePath build/Mirror.xcresult
echo "gate exit: $?"
cd ../..
scripts/mirror-export.sh apps/lorule/build/Mirror.xcresult evidence/<JIRA-KEY>
```

Takes **16 to 22 minutes**, varying run to run (boundaries about 5.5, locales about 6, pseudo about 1.5). Hyrule must be installed first (step 2), built from the tree you're testing: the fingerprint covers source files, not the installed app. Export **right after** the run, before editing anything; the export records what was tested (`gate-run.json`).

### Reading the verdict
| Signal | Pass | Fail |
|---|---|---|
| `xcodebuild` exit code | `0` | `65` (test failures); anything else is a build or setup problem |
| Test cases | `testFullJourney`, `testFullJourneyLargestText`, `testBoundaries`, `testLocales` **and** `testFullJourneyPseudo` passed. The log says "6 tests, 1 skipped": the skip is `ImpaCapture`, which runs only for security evidence (section 4) | any failed |
| Export summary lines | `{'checkpoints': 11, …: 0, …: 0}` for the three journeys, `{'checkpoints': 27, …: 0, …: 0}` for boundaries and `{'checkpoints': 27, …: 0, …: 0}` for locales | any non-zero count |

Then open `evidence/<JIRA-KEY>/mirror-report.md`, `mirror-report-largest-text.md`, `mirror-report-boundaries.md`, `mirror-report-locales.md` and `mirror-report-pseudo.md`: the verdict is first, then only the findings.

### The release decision (GO / NO-GO)

**Release checklist** (a GO is only valid for the exact tree it tested):

1. `git status` shows no changes in `apps/`, `contract/` or `mirror/`. Commit first.
2. Rebuild and install Hyrule from that tree (step 2): the fingerprint covers source files, not the installed app.
3. Run the quick checks, then the full gate (above). Don't edit anything until the export is done.
4. Export to a release folder: `scripts/mirror-export.sh apps/lorule/build/Mirror.xcresult evidence/release-<YYYY-MM-DD>`.
5. Capture Impa's security evidence into the same folder (section 4: `ImpaCapture` with `-configuration Release`, then `scripts/impa-capture.py evidence/release-<YYYY-MM-DD> --since "$SINCE"`). Its data-at-rest, pasteboard and App Transport Security results block a release (D18); the AI layer isn't needed for the decision.
6. Generate the decision (below). On NO-GO, read "Why it's blocked", fix, and start again at 1.
7. On GO, the owner signs off in `RELEASE-DECISION.md` (regenerating the file clears the sign-off, so sign last); commit the folder. Drop the boundary and locale screenshots first (their values are in the reports; they add about 19 MB).

Any later change to `apps/`, `contract/` or `mirror/` makes the decision stale: the next release needs a new run.

```bash
scripts/release-decision.py evidence/<release-dir>             # exit 0 = GO, 1 = NO-GO; writes RELEASE-DECISION.md there
scripts/release-decision.py evidence/<release-dir> --lang es   # the same decision in Spanish (also fr, ja): RELEASE-DECISION.es.md
```

It reruns the quick checks (D14, D11/D13 tables), reads the five reports, checks that both apps were Release builds (D17), Impa's deterministic security results (D18) and that no critical or high bug is open (D15), and refuses evidence from any other tree. A GO still needs the owner's sign-off in the document. There is no override: fix the cause and run again. After changing the script, run `scripts/release-decision-mutations.py <green-evidence-dir> <scratch-dir>` (22 of 22, each also in every language in `scripts/i18n/`). To add a language, copy `scripts/i18n/release-decision.es.json`; a sentence missing from it stops the script (exit 2) instead of writing a half-translated document. The owner signs each language's copy separately.

| Finding | Means |
|---|---|
| `SPEC_VIOLATION` | an app doesn't match `contract/checkpoints.json` |
| `PARITY_DIFF` | Hyrule and Lorule show different things (only `app_title` may differ) |
| `interruptions` (report section) | what the driver had to do: dismissed system prompts, scrolls, retypes, **`Unreachable: …`** |

**Always look at the screenshots too.** The gate checks values and reachability, not appearance. Mid-word breaks and unscaled text pass it (README, D8 limits).

---

## 4. Run the Sages (advisory; never affect the gate)

### Saria (accessibility)
Needs a Mirror run **with accessibility capture**:

```bash
cd apps/lorule && rm -rf build/Mirror.xcresult
MIRROR_A11Y=1 TEST_RUNNER_MIRROR_A11Y=1 xcodebuild test -project Lorule.xcodeproj -scheme MirrorOfTwilight -configuration Release \
  -destination "id=$SIM" -resultBundlePath build/Mirror.xcresult
cd ../.. && scripts/mirror-export.sh apps/lorule/build/Mirror.xcresult evidence/<JIRA-KEY>

# deterministic baseline (Apple's audit + rules)
python3 -m sages.run --sage saria --brain "python3 sages/brains/saria.py" \
  --evidence evidence/<JIRA-KEY> --out evidence/<JIRA-KEY>/saria-baseline
# add the AI layer (Claude CLI, read-only tools)
python3 -m sages.run --sage saria --brain "python3 sages/brains/saria.py --ai" \
  --evidence evidence/<JIRA-KEY> --out evidence/<JIRA-KEY>/saria
```

The capture makes the run several minutes longer.

### Rauru (performance): physical devices only (D9)
Not runnable until the device farm (section 8) is set up. On a simulator the Temple of Time tests **skip**, and the runner **refuses** simulator evidence. `scripts/temple-profile.py` still targets the simulator and refuses to run until it's ported.

### Impa (security)
Needs its own capture (about 1 minute): `ImpaCapture` signs each app in and presses Home so iOS saves the app-switcher snapshot, then a script reads the snapshots, the device log, the installed bundles, each app's data container, the keyboard cache, the pasteboard and App Transport Security. `--ai` adds the read-only AI layer (about $1.40 a run); drop it for the deterministic checks only.

```bash
SINCE=$(date "+%Y-%m-%d %H:%M:%S")
cd apps/lorule && TEST_RUNNER_MIRROR_SECURITY=1 xcodebuild test -project Lorule.xcodeproj -scheme MirrorOfTwilight -configuration Release \
  -destination "id=$SIM" -only-testing:MirrorOfTwilight/ImpaCapture
cd ../.. && scripts/impa-capture.py evidence/<JIRA-KEY> --since "$SINCE"
python3 -m sages.run --sage impa --brain "python3 sages/brains/impa.py --ai" \
  --evidence evidence/<JIRA-KEY> --out evidence/<JIRA-KEY>/impa-run
```

- Rules: `sages/oracles/impa.json` (OWASP MASVS v2 / MASWE). Accepted risks: `contract/accepted-risks.json`; an accepted finding is reported at `info` with its risk ID until its `review_by` date.
- Expected today: one finding, AR-01 (demo credentials, accepted). The app-switcher snapshots must be plain white (B-20 fix, SPEC "Security rules").
- Install both apps first; Hyrule's capture uses the installed build.

### Sage exit codes
| Exit | Meaning | Do |
|---|---|---|
| `0` | VALID: findings went to `<out>/queue.md` | triage the queue (section 5) |
| `2` | setup error, e.g. evidence missing or refused (D9) | fix the input; nothing was judged |
| `3` | VOID: the Sage touched protected paths or the evidence | treat every finding as untrusted; investigate the brain |

Framework tests: `python3 -m unittest discover -s sages/tests -t .` (16 tests: framework, Rauru, Impa).

---

## 5. Record results

The same commit records the evidence, the ledger and Jira.

1. **Evidence:** `evidence/<JIRA-KEY>/` holds the exported reports, screenshots, Sage queues and a `README.md`: what changed, a before/after verification table, and anything the work uncovered.
2. **Bug ledger:** update [`BUGS.md`](BUGS.md) for every bug found, fixed or reclassified.
   - **App bugs** are `B-nn`; **harness bugs** are `H-nn`.
   - Credit the agent that **first found** it, plus every agent that **confirmed** it.
   - Update the scoreboard.
   - New bugs start 🔴 open or 🔍 investigate.
3. **Jira:** a new bug gets an LRL issue. On completion, add a comment with the results table, then move the issue to Done (transition **31**).
4. **Audience docs:** if a headline number changed, update `docs/README-*.md` (LRL-40). They quote these facts:
   - app bug counts by status, and the critical/high examples (from `BUGS.md`)
   - harness bug count (`H-nn`)
   - planted-bug proofs (LRL-8, LRL-29, LRL-31, LRL-12) and the boundary and locale check counts (27, 27)
   - the decision range (D1–D18) and the blocking gate runs (5)
   - gate duration (16–22 min) and the roadmap order
5. **Commit and push** to `main`. Name the Jira key in the subject.

**Sage triage:** a human decides each queue item:
- confirm it, and file it as a bug;
- mark it ⚪ (false positive, or not a bug);
- or mark it 🔍 (needs verification).

Sages never file Jira issues themselves.

---

## 6. Troubleshooting (failures we've actually hit)

| Symptom | Cause | Fix |
|---|---|---|
| `Unable to find a device matching the provided destination specifier` | Five simulators share the name "iPhone 17 Pro" | Use `-destination "id=$SIM"` (section 0) |
| `simctl install … No such file or directory` | The build before it failed | Read the build log; the install is a symptom |
| Hyrule crashes on launch after moving or renaming the repo | Stale generated `ios/` (H-04) | `npx expo prebuild --clean --platform ios`, then rebuild |
| `npx expo lint` installs ESLint and edits `package.json` | The project has no ESLint config | Don't run it. `git checkout apps/hyrule/package.json` if it already ran. Use `npx tsc --noEmit`. |
| Taps fail behind "Save Password?" | Password AutoFill prompt (H-02, H-03) | Handled automatically; listed under `interruptions` |
| A field holds the wrong text (e.g. `wrtriforce`, 22 characters instead of 8) | Caret not at the end before clearing (H-01, H-08) | Handled: the driver taps the trailing edge, verifies, and retries 3×. A `Retyped …` interruption shows it happened |
| `050` typed instead of `0.50` | XCUITest dropped a keystroke (H-09) | Handled by the same verify-and-retry |
| `Neither element nor any descendant has keyboard focus` | Tap landed on the keyboard's suggestion bar, which XCUITest's Keyboard element leaves out (H-10) | Handled: the driver measures the keyboard top including the bar |
| Page snaps back instead of scrolling with the keyboard up | Swipe started on a form control (H-10) | Handled: the driver drags in the 20 pt left margin |
| `Unreachable: <id> stayed covered after 8 scroll attempt(s)` | A real app bug (like B-05) **or** a driver limitation | Prove which: write a temporary diagnostic test in `mirror/` (focus, drag, log frames), run it with `-only-testing:MirrorOfTwilight/<Class>`, then **delete it** |
| Sage run exits `2` with "Evidence refused: D9" | Simulator performance evidence | Expected; Rauru needs device evidence |
| A whole checkpoint reads `<absent>` in one app while its screenshot looks fine, with "Save Password?" sliding in at the bottom | A prompt arrived after the values matched and emptied the final read (H-15) | Fixed in `settle()`, which re-checks its final read. If it comes back, compare the screenshot with the snapshot before suspecting the app |
| Impa's log scan reports hundreds of leaks of the password or balance | Lines from `com.apple.dt.xctest`, the UI-test agent inside the app, which logs every label it reads (H-14) | `impa-capture.py` excludes and counts them; a real leak comes from the app's own subsystem (e.g. `com.facebook.react.log`, `(Foundation)`) |
| `simctl launch … $ARGS` seems to ignore launch arguments (e.g. the app stays in English under `-AppleLanguages (en-XA)`) | zsh doesn't split an unquoted variable, so iOS got one argument | Write the arguments out: `xcrun simctl launch $SIM com.lorule.hyrule -AppleLanguages "(en-XA)"` |
| `npm install <pkg>` fails with `ERESOLVE` (`react-dom@19.3.1` wants `react@19.3.1`) | A peer conflict already in the repo; Hyrule pins `react@19.3.0` | **Don't** add `--legacy-peer-deps` to `npm install`: it stripped about 600 lockfile lines. To restore `node_modules` exactly: `git checkout apps/hyrule/package*.json && npm ci --legacy-peer-deps`. Fixing it needs a React bump (its own decision) |

**Debugging tips:**
- **Full UI tree:** the xcodebuild log prints the whole UI hierarchy with frames on each failure. Search it for the element ID.
- **Per-step timings:** `xcrun xcresulttool get test-results activities --path <xcresult> --test-id <id>`.
- **Proving an app fix:** separate "the app is fixed" from "the driver can reach it". A diagnostic test that measures frames settles it; LRL-14 is the example.

---

## 7. Prove a gate catches bugs (planted bug)

Do this when adding or changing a gate (examples: LRL-8, LRL-29).

1. **Plant the bug.** Revert one fix on the working tree and mark it `// PLANTED`. **Never commit it.**
2. **Rebuild the affected app**, then run only the gate test:
   ```bash
   xcodebuild test … -only-testing:MirrorOfTwilight/MirrorOfTwilightTests/testFullJourneyLargestText \
     -resultBundlePath build/Planted.xcresult
   ```
   Expect exit `65`, with exactly the findings the real bug produced.
3. **Export** to `evidence/<KEY>/planted`.
4. **Restore the file** (`git diff` must show no plant). Rebuild and rerun the full gate. Export to `evidence/<KEY>/green`.

---

## 8. Device farm setup (planned, not yet verified)

> These steps haven't been run yet. Update this section as they're verified, and record every surprise in `BUGS.md` as a harness bug.

**Devices:** iPhone 13, iPhone 15 Pro, iPhone 17 Pro Max (iOS 27.3). **Signing:** a free Apple ID (Personal Team).

**On each phone (one time):**
1. Connect by USB, unlock, and tap **Trust This Computer**.
2. Settings → Privacy & Security → **Developer Mode** on, then restart.
3. After the first install: Settings → General → VPN & Device Management → **trust the developer profile**.

**On the Mac:**
1. Xcode → Settings → Accounts: the Apple ID shows a **Personal Team**. Note its team ID.
2. Confirm the phones are visible: `xcrun devicectl list devices` should list each one as `available (paired)`, `physical`.
3. Build for a device with automatic signing:
   `-destination "id=<device UDID>" -allowProvisioningUpdates DEVELOPMENT_TEAM=<team ID>`.

**Free Apple ID limits** to watch for:

| Limit | What to do |
|---|---|
| Profiles expire after 7 days | Rebuild before each run |
| Apps per device appear to be capped (believed to be 3) | Hyrule + Lorule + one test runner just fits. Verify on the first install. If so, Rauru's tests may need to share the Mirror's runner. |
| Bundle IDs might be taken | If `com.lorule.*` won't register, add a suffix |

**Device tiering (target):**
- **Simulator:** the release gate on every change.
- **Devices:** the same gate nightly and on release candidates, plus Rauru.
- **Cloud farms** (Firebase `--additional-ipas`, BrowserStack `otherApps`, AWS `auxiliaryApps`): deferred, since they realistically need a paid developer account.
