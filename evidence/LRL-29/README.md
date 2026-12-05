# LRL-29: The largest-text journey becomes a release gate (D8)

**Decision (project owner, 2026-12-05):** the Mirror of Twilight journey at the largest accessibility text size (AX-XXXL) blocks a release, just like the standard-size journey. Recorded in the [README](../../README.md#release-gate).

## Change
`mirror/MirrorOfTwilightTests.swift`:
- `testFullJourneyLargestText` always runs. Before, it was skipped unless `MIRROR_A11Y=1`.
- Both journeys use strict drivers, so an unreachable element fails the test.
- Largest-text findings fail the suite. Before, they only went in the report.

**Stays advisory:** the accessibility capture (`MIRROR_A11Y=1`, Apple's audit) and every Sage finding (D7).

## Proof
| Run | Hyrule | Result |
|---|---|---|
| [Planted](planted/mirror-report-largest-text.md) | B-14 fix removed (`useAccessibilityTextSize` never true): asset quantities hidden | ❌ **gate failed**: 6 spec violations, 6 parity diffs, `xcodebuild` exit 65 |
| [Green](green/mirror-report-largest-text.md) | real app | ✅ 11/11 checkpoints, 0 findings (standard run also 11/11: [report](green/mirror-report.md)) |

The plant was a one-line change on the working tree. It was removed and Hyrule rebuilt before the green run, and it never reached a commit.

## Limits
The gate checks values and that every element can be reached, not how the screen looks. Before their fixes, Lorule's mid-word breaks (B-14) and its unscaled text (B-04) both passed this check. Screenshot review and Saria cover visual problems.
