# Impa, the Security Sage: slice 1 (deterministic baseline)

Jira: [LRL-13](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-13). Bug found: B-20 = [LRL-43](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-43). Simulator: iPhone 17 Pro / iOS 26.5, Xcode 27.3. The owner chose this scope (2026-12-20): checklist oracle, accepted risks, three deterministic checks and a baseline brain; the AI judgment layer is slice 2.

## How it works (D7: Impa reads evidence, never drives the apps)

1. **Capture:** `ImpaCapture` (in `mirror/`, skipped unless `MIRROR_SECURITY=1`, so the release gate never runs it) types a wrong password, signs in, settles on the portfolio and presses Home in each app, so iOS saves an app-switcher snapshot.
2. **Collect:** `scripts/impa-capture.py` reads, from outside the apps:
   - each app's snapshot (`Library/SplashBoard/…/*.ktx`), decoded with ImageIO and read with Vision (`scripts/tools/snapshot-text.swift`);
   - the device log since the test started, searched for the password, the typed wrong password, the email and every portfolio money value (all from the contract);
   - every file in each installed bundle, searched for the credentials (UTF-8 and UTF-16) and high-confidence secret shapes (AWS keys, private keys).
3. **Judge:** `sages/brains/impa.py` turns that into findings citing `sages/oracles/impa.json`. Its rules come from OWASP MASVS v2 controls and MASWE weaknesses: SEC-SECRETS-IN-PACKAGE (STORAGE-1, MASWE-0004), SEC-LOGS-SENSITIVE (STORAGE-2, MASWE-0005), SEC-APP-SWITCHER (PLATFORM-3, MASWE-0038), SEC-PARITY.
4. **Accepted risks:** `contract/accepted-risks.json`. A finding fully covered by a risk still within its review date is reported at `info` with the risk's ID; an expired risk stops covering it.

## Baseline: [baseline/](baseline/)

| Check | Hyrule | Lorule | Finding |
|---|---|---|---|
| App-switcher snapshot | ❌ cash and holdings visible (total half under the glass header) | ❌ total, cash and holdings visible | **B-20**, SEC-APP-SWITCHER, medium (owner, 2026-12-20) |
| Bundle | demo email + password in `main.jsbundle` | demo email + password in `fixtures.json` | AR-01, accepted, info |
| Device log (app's own lines) | ✅ nothing sensitive in 3,814 lines | ✅ nothing sensitive in 3,630 lines | none |

Snapshots: [Hyrule](baseline/security/snapshots/hyrule.png) · [Lorule](baseline/security/snapshots/lorule.png). Impa's queue: [baseline/impa-run/queue.md](baseline/impa-run/queue.md) (VALID, 2 findings, 0 rejected, no ceiling breaches).

## The log check was wrong at first (H-14)

The first scan reported 356 password lines in Hyrule and 164 in Lorule. All came from `com.apple.dt.xctest`: the UI-test agent runs inside each app during automation and logs every accessibility label it reads, and the "password" was the demo-hint label. Those lines don't exist in production, so the capture now excludes that subsystem and reports the count (87,878 and 35,757 lines). The typed wrong password never appeared anywhere.

## Proof the log check catches a real leak: [planted/](planted/)

[Prediction](planted/prediction.md) written before the run: Lorule `NSLog` and Hyrule `console.log` of the email and password at sign-in, expected high SEC-LOGS-SENSITIVE in both. Hyrule's half was marked uncertain.

| App | Predicted | Found |
|---|---|---|
| Lorule | high (password, email) | ✅ high: `(Foundation) PLANT sign-in link@hyrule.test triforce` |
| Hyrule | high, uncertain | ✅ high: `[com.facebook.react.log:javascript] 'PLANT sign-in', …` |

React Native Release builds do send `console.log` to the unified log, so a stray `console.log` in RN production code is a real leak path.

## Tests

`python3 -m unittest discover -s sages/tests -t .`: 16 of 16 (5 new for Impa: clean evidence gives nothing; one-app snapshot is a parity difference; accepted risk at info; an **expired** risk no longer covers the finding; logged password high, logged balance medium).

## Not done (slice 2+)

The AI judgment layer (gate 3), pasteboard and password-field settings, a promotion to a deterministic gate check (gate 6), fixing B-20, and LRL-35 (shared-phone isolation).
