# Nabooru, slice 2 step 1: each app's strings in its own file, checked for drift

Jira: [LRL-12](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-12). Owner's choice (2026-12-18): **option A**, native string files per app, the way a real rewrite has them, plus a checker, rather than one shared file that would hide the drift problem.

## What changed

| | Hyrule (React Native) | Lorule (SwiftUI) |
|---|---|---|
| Strings | `src/i18n/en.json`, `{name}` placeholders | `Lorule/Localizable.xcstrings`, `%@` / `%1$@` |
| Lookup | `t('buy.fee', { amount })` (`src/i18n/index.ts`) | `L("buy.fee", amount)` (`Strings.swift`) |
| Keys | 35 | 35 |

Lorule sets `SWIFT_EMIT_LOC_STRINGS: NO` so Xcode never adds extracted literals to the catalog. English only so far; no language detection yet.

## The checker: `scripts/strings-check.py`

Per language: same keys in both apps, same text (placeholders compared by position), no unknown placeholders, Lorule strings marked translated. Per call in the code: the key exists, and the call passes exactly the placeholders the string has. Every key must be used. Only `login.title` may differ (the app titles, D6).

Comparing the two files alone missed one plant: Hyrule's English saying `Available {cash}` while the code passes `{ amount }`. Both files agreed, but the screen would show "Available {cash}". That is why the call-site scan exists.

Mutation check (`scripts/strings-check-mutations.py`), 9 of 9:

| Plant | Caught as |
|---|---|
| Text differs ("Fees" vs "Fee") | text mismatch |
| Key missing in Lorule | missing key + call to a missing key |
| Placeholders swapped in Lorule | text mismatch |
| Hyrule string's placeholder renamed | call passes `amount`, string has `cash` |
| Lorule string not marked translated | state check |
| Hyrule call passes the wrong name | call-site mismatch |
| Lorule call drops an argument | argument count |
| Lorule typo'd key | missing key + unused key |
| App titles differ (control) | not flagged ✅ |

## Gate (regression proof: nothing on screen should change)

| Test | Checkpoints | Spec violations | Parity diffs |
|---|---|---|---|
| Standard journey | 11 | 0 | 0 |
| Largest-text journey | 11 | 0 | 0 |
| Boundary values | 27 | 0 | 0 |
| Locales | 27 | 0 | 0 |

4 of 4, `xcodebuild` exit 0, 14.5 min. Screenshots not kept (identical to [LRL-41](../../LRL-41/)).

## Next

Pseudo-language: a generated long, accented language in both string files, both apps picking it from the device language, and the Mirror expecting `pseudo(expected)`.
