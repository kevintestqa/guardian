# B-20 fixed: a white privacy cover hides the app-switcher snapshot

Jira: [LRL-43](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-43). Found by Impa (LRL-13). Severity medium (owner). Simulator: iPhone 17 Pro / iOS 26.5, Xcode 27.3.

## The fix (owner's design, 2026-12-20)

A plain white screen covers each app whenever it isn't active: the app switcher is open (iOS marks the app *inactive*) or it's in the background (when iOS saves the snapshot). Now a rule in `contract/SPEC.md` ("Security rules").

| App | Change |
|---|---|
| Lorule | `LoruleApp.swift`: `.overlay { if scenePhase != .active { Color.white.ignoresSafeArea() } }` on the root view |
| Hyrule | `app/_layout.tsx`: `useAppActive()` listens to `AppState`; while not `active`, a full-screen white `View` sits over the navigation stack |

## Proof

[Prediction](prediction.md) written before the run. Hyrule's half was uncertain, because its cover is drawn by JavaScript after the `AppState` event, and iOS might take the snapshot first.

| | Before ([LRL-13 baseline](../LRL-13/baseline/security/snapshots/)) | After ([fixed/](fixed/security/snapshots/)) |
|---|---|---|
| Hyrule snapshot | cash and holdings readable | white: 0 non-white pixels, no text |
| Lorule snapshot | total, cash and holdings readable | white: 0 non-white pixels, no text |
| Impa's findings | SEC-APP-SWITCHER (both) + AR-01 | AR-01 only ([queue](fixed/impa-run/queue.md)) |

Repeated 3 times: all 6 snapshots fully white. **Limit:** on this fast simulator Hyrule's JavaScript cover always lands before the snapshot. A slower physical phone could lose that race; check on the device farm, or move Hyrule's cover to native code (an Expo config plugin) to remove the race.

## Gate: [gate/](gate/)

| Test | Checkpoints | Spec violations | Parity diffs |
|---|---|---|---|
| Standard journey | 11 | 0 | 0 |
| Largest-text journey | 11 | 0 | 0 |
| Boundary values | 27 | 0 | 0 |
| Locales | 27 | 0 | 0 |
| Pseudo-language | 11 | 0 | 0 |

5 of 5 blocking tests passed (ImpaCapture skipped by design), `xcodebuild` exit 0, 16 min.

**The first gate run failed**, and not because of the cover (H-15). Lorule's whole portfolio read `<absent>` at `portfolio_fresh`. The screenshot showed the portfolio intact and not covered, with the "Save Password?" sheet just sliding in. `settle()` re-read the screen after the layout stopped moving without re-checking that read, so a prompt arriving in that gap emptied it. `settle()` now re-checks and goes back to waiting. It struck once in many runs, so one green run shows the fix doesn't break anything, not that the race is gone; later gate runs keep testing it.
