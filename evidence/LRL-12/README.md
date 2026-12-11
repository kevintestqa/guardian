# Nabooru, slice 1: the region's decimal separator (D12, D13)

Regions: de_DE, en_DE (2026-12-07); es_ES, es_MX, ja_JP added 2026-12-10 at the owner's request (Japanese as the stretch goal).

Jira: [LRL-12](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-12) (epic: Nabooru, the localization Sage). Bug: B-19 in [BUGS.md](../../BUGS.md). Simulator: iPhone 17 Pro / iOS 26.5.

## The bug (B-19)

A diagnostic test launched both apps with `-AppleLanguages (de) -AppleLocale de_DE`, opened Buy and listed the decimal keypad's keys:

```
keys = 1 2 3 4 5 6 7 8 9 , 0 Delete      (both apps; there is no "." key)
typed 1,50 → "Enter a valid amount.", Review order disabled   (both apps)
```

A German user could only buy whole dollars. Both apps agreed, so the parity check alone could never catch it; the spec was silent.

## Decisions (project owner, 2026-12-07)

- **D12:** the Buy amount accepts the decimal separator of the user's region, which is what the keypad types: `,` in de_DE and en_DE, `.` in en_US. The other separator is invalid (in de_DE `.` groups thousands, so "1.500" is ambiguous). Money is still displayed in the US format everywhere.
- **D13:** the locale rows are a release gate on every run.

## What changed

| Where | Change |
|---|---|
| `contract/SPEC.md` | Validation rule 1 uses the region's separator |
| `contract/locales.json` | New: 12 de_DE rows and 3 en_DE rows (English language, German region: the region decides, not the language) |
| `scripts/boundaries-check.py` | Also recomputes `locales.json` from the spec and rejects rows the region's keypad can't type: 42/42 rows match. Mutation check: 3 planted table errors (a wrong fee, a `.` on the German keypad, a mismatched `-AppleLocale`) were all caught, exit 1 |
| Lorule `Money.check` | Reads `Locale.current.decimalSeparator` |
| Hyrule `checkAmount` | Reads the separator from `Intl.NumberFormat().format(1.5)` |
| `mirror/` | `testLocales`, run per locale with its launch arguments |

## Proof

| Run | Result |
|---|---|
| [Red](red/mirror-report-locales.md): Hyrule built **before** the fix, Lorule fixed | Predicted before running: 9 Hyrule rows fail (every row where the comma decides the result), the 6 invalid-or-whole rows pass, Lorule clean. Actual: exactly those 9 rows; 30 spec violations, all Hyrule; 30 parity diffs; Lorule 0 |
| [Green](green/): both apps fixed, full gate | 4 of 4 tests passed: standard 11, largest text 11, boundaries 27, locales 27 checkpoints (5 regions), 0 spec violations, 0 parity diffs. About 15 minutes |

## Spanish and Japanese (2026-12-10)

Keypads, listed on the simulator before writing rows: es_ES `,`; es_MX `.`; ja_JP `.` (iOS `Locale`: the same). Same language, different separator: that is why Spanish has two regions.

| Rows | Why |
|---|---|
| es_ES ×6 | Comma path: valid, fee flip, half-up, exact cash, two invalid shapes |
| es_MX ×3 | A Spanish speaker whose region uses `.` |
| ja_JP ×3 | `.` under a Japanese system: valid, half-up, one cent over the cash |

`scripts/boundaries-check.py`: 54/54 rows match the spec.

**Planted: separator from the language instead of the region (Lorule only, reverted).**

1. First attempt, `Locale.current.language`: predicted 4 failures (en_DE, es_MX); **got 13** (every de_DE and es_ES comma row) ([run](planted-app-language/mirror-report-locales.md)). My prediction was wrong: `Locale.current`'s language is the language the *app* resolved to, and both apps only ship English, so it is "en" for every user. Finding: until the apps are localized (LRL-12 gate 1), code keyed on `Locale.current`'s language sees English for everyone.
2. Second attempt, `Locale.preferredLanguages` (the user's language): predicted en_DE ×2 and es_MX ×2; **got exactly those 4** ([run](planted-preferred-language/mirror-report-locales.md)). en_DE and es_MX are the only rows that catch this bug.

## What went wrong on the way

- **H-13:** the first fixed Hyrule build passed `tsc` but crashed on opening Buy in every locale: Hermes's `Intl` on iOS has no `formatToParts`. The full gate failed closed (all 4 tests red within seconds), the simulator log named the error, and the crash loop left SpringBoard refusing launches until a reboot. Fixed by using `format()`; the RUNBOOK now says to smoke-launch Hyrule before a gate run.
- The throwaway diagnostic test first used a wrong element ID and raw `typeText` (which dropped keystrokes); rebuilt on `AppDriver`, it worked. Not committed.

## Not covered yet

- Japanese beyond the separator: the apps aren't translated, so the Japanese run shows English text. Full-width digits (`１.５０`) can't come from the decimal keypad, only from a paste or another keyboard.

- Pasting text the keypad can't type (e.g. "1.50" in de_DE). The spec rule covers it; the UI rows don't.
- Localized display of money (`1.234,56 $`), translated strings, pseudo-language and right-to-left layouts, and Nabooru's AI review layer: the remaining LRL-12 gates.
