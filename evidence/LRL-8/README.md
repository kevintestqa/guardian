# LRL-8: Prove the Mirror of Twilight catches bugs

A suite that has never failed hasn't proven it can. Three bugs were planted on a throwaway branch (`experiment/lrl-8-planted-bugs`, deleted, never merged), and the expected findings were written down **before** the run.

| # | Planted bug | Expected classification |
|---|---|---|
| 1 | Lorule charges a 2% fee instead of 1% | `SPEC_VIOLATION` (Lorule) + `PARITY_DIFF` on fee, totals and cash |
| 2 | "Minimum buy is" → "Minimum purchase is" in **both** apps | `SPEC_VIOLATION` in both, **no** `PARITY_DIFF` |
| 3 | Hyrule-only login error "Invalid credentials." | `SPEC_VIOLATION` (Hyrule) + `PARITY_DIFF` |

## Result: PASS

- **14/14 expected findings caught, 0 unexpected** (8 `SPEC_VIOLATION`, 6 `PARITY_DIFF`). See [RESULTS.md](RESULTS.md).
- **Experiment 2 is the key one:** both apps showed the same wrong text, so a mirror-only check would have passed. Only the spec check caught it, which is why D6 uses spec + mirror.
- The three bugs touch different checkpoints, so they ran in a single suite run and each finding is attributed by checkpoint.

## How it was checked
- [`expected-findings.json`](expected-findings.json): written before the run
- [`scripts/check-findings.py`](../../scripts/check-findings.py): passes only on an exact match (nothing missing, nothing extra). It was first run against the clean LRL-epic2 report, where it correctly **failed** (all 14 missed), proving the checker itself can fail.
- [`mirror-report.json`](mirror-report.json) + [`screenshots/`](screenshots/): raw evidence from the planted run (iPhone 17 Pro, iOS 26.5)

## Rollback
The planted changes were discarded, the branch deleted, Hyrule rebuilt from `main`, and the suite re-run.

- **First rollback run: 23 failures, all at one checkpoint.** Hyrule's `portfolio_fresh` snapshot was **empty (0 IDs)**, while every later Hyrule checkpoint passed. iOS's "Save Password?" prompt had appeared at the exact moment of that snapshot. The driver dismissed prompts before *taps* but not while *waiting at a checkpoint*, and it silently treated a failed snapshot as "nothing on screen."
- **Classification: flaky harness, not an app bug.** Fixed in `mirror/AppDriver.swift`: dismiss prompts while settling, and log failed snapshots instead of hiding them.
- **After the fix: green on 2 consecutive runs** (11/11, 0 findings): [rollback-green-report.json](rollback-green-report.json).
- The fix doesn't touch the comparison logic, so the planted-bug results above still stand. Re-running them after future harness changes is the safe habit.

## Incident during the experiment: stale native project after a repo rename
- **Symptom:** the planted Hyrule Release build compiled, then crashed on every launch: `RCTFatalException … Failed to call into JavaScript module method RCTEventEmitter.receiveEvent(). Module has not been registered as callable.`
- **Isolation:**
  1. Yesterday's build reinstalled on the same simulator worked, so the simulator state wasn't the cause.
  2. The two builds' JS bundles differed by 16 bytes, only the planted strings, so the planted code wasn't the cause.
- **Cause:** `apps/hyrule/ios/` had been generated when the repo lived at `~/lorule`. After the rename to `~/guardian`, the rebuild reused that stale generated native project.
- **Fix:** `npx expo prebuild --clean --platform ios`, then build with plain `xcodebuild`. The app launched cleanly with the planted bugs still in place.
- **Lessons for CI (Epic 3):**
  - Always regenerate `ios/` (`prebuild --clean`); never trust a checked-out or cached one.
  - Build with `xcodebuild` + `simctl install`, not `expo run:ios`. That command streams logs forever and launches the app with a dev-server deep link, which a Release test should never do.
