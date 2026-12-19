# B-18 fixed: Hyrule's email field truncated at the largest text size

Jira: [LRL-41](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-41). Ledger: [BUGS.md](../../BUGS.md). Simulator: iPhone 17 Pro / iOS 26.5, Xcode 27.3.

## Gate

| Test | Checkpoints | Spec violations | Parity diffs |
|---|---|---|---|
| Standard journey | 11 | 0 | 0 |
| Largest-text journey | 11 | 0 | 0 |
| Boundary values | 27 | 0 | 0 |
| Locales | 27 | 0 | 0 |

4 of 4 tests passed, `xcodebuild` exit 0, 14.5 min. The gate checks values, not pixels, so it passed before the fix too; the screenshots below are the proof.

## Cause

At the largest accessibility size, the two apps scale a 17 pt field differently:

| | Multiplier | 17 pt becomes | Source |
|---|---|---|---|
| Hyrule (React Native) | 3.571× | 60.7 pt | `RCTAccessibilityManager.mm` multiplier table |
| Lorule (`@ScaledMetric(relativeTo: .body)`) | 2.824× | 48.0 pt | `UIFontMetrics.scaledValue(for: 17)`, run in the simulator ([tools/metrics.swift](tools/metrics.swift)) |
| iOS body font, for reference | 3.118× | 53.0 pt | `UIFont.preferredFont(forTextStyle: .body)` |

At 60.7 pt, "link@hyrule.test" is wider than the field, so iOS truncates it.

## Fix

`inputFits = { maxFontSizeMultiplier: 48 / 17 }` on all three Hyrule text inputs (email, password, amount), so they stop growing where Lorule's do.

A first attempt capped at 53/17 (the body font) and still truncated ("link@hyrule.t…"). Measuring showed Lorule renders 48 pt, not 53: `@ScaledMetric` follows `UIFontMetrics`, not the body font size.

## Proof (pixel measurement, [tools/measure.swift](tools/measure.swift))

Ink extent of the filled email text, largest-text journey, `login_wrong_password` checkpoint:

| Build | Width | Ink height | Shows |
|---|---|---|---|
| Hyrule, cap 53/17 | 934 px | 138 px | "link@hyrule.t…" |
| **Hyrule, cap 48/17** | **951 px** | **124 px** | "link@hyrule.test" |
| Lorule | 952 px | 124 px | "link@hyrule.test" |

[Hyrule after](screenshots/largest-text-hyrule-login_wrong_password.png) · [Lorule](screenshots/largest-text-lorule-login_wrong_password.png) · [Hyrule before](../LRL-17/screenshots/largest-text-hyrule-login_wrong_password.png). The "before" screenshot can't be measured by this tool: its text starts above the row-140 status-bar cutoff.

## Corrections

The B-06 write-up (LRL-16) said Lorule's text grows "about 3.1×". That is the body font; `@ScaledMetric` text grows 2.824×. Corrected in [LRL-16](../LRL-16/README.md) and BUGS.md.

## Not done

Only the text inputs are capped. Other Hyrule text still scales to 3.571×, so it is larger than Lorule's at accessibility sizes. Values and reachability match, which is what the gate checks.
