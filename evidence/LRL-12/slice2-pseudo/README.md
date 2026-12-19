# Nabooru, slice 2 step 2: the pseudo-language en-XA

Jira: [LRL-12](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-12). Simulator: iPhone 17 Pro / iOS 26.5, Xcode 27.3. Follows [step 1](../slice2-strings/README.md) (per-app string files, D14).

## What it is

`scripts/pseudo.py` generates `en-XA` from each app's own English: letters accented, wrapped in `[ ]`, padded about 40% with `~` ("Sign in" → `[Šíğñ íñ ~~~]`). Placeholders and the values filled into them are untouched. From the same transform it writes `contract/checkpoints-pseudo.json`, the Mirror's expected values. `scripts/strings-check.py` (D14) now also fails if any generated file is stale.

Both apps pick `en-XA` from the user's preferred languages (`-AppleLanguages (en-XA)` at launch). Lorule gets this from iOS; Hyrule reads the same list through React Native's `Settings` (iOS only; Android will need another source). Both apps now **fall back to English for a missing key**. Before, iOS showed the key itself ("login.title"), found by the first `en-XA` experiment.

`testFullJourneyPseudo` runs the standard journey in `en-XA`.

## Green run: [green/](green/)

| Test | Checkpoints | Spec violations | Parity diffs |
|---|---|---|---|
| Standard journey | 11 | 0 | 0 |
| Largest-text journey | 11 | 0 | 0 |
| Boundary values | 27 | 0 | 0 |
| Locales | 27 | 0 | 0 |
| **Pseudo (en-XA)** | **11** | **0** | **0** |

5 of 5, `xcodebuild` exit 0, **21.7 min** (was 14.5 with 4 tests).

**Screenshot review** ([green/screenshots](green/screenshots/)): no hard-coded text in either app; every UI string is bracketed. Unbracketed by design: asset names (fixture data), amounts, order IDs. No clipping; Lorule's login title wraps to 2 lines and fits (B-06's rule). Two formats are built in code rather than string files, `120 RUP` and `Rupee (RUP)`. They have no words, so pseudo can't flag them, but word order differs by language. That's a candidate for Nabooru's AI layer.

## Proof it blocks: [planted/](planted/)

Two plants in one run, predicted in writing before it ([expected-findings.json](planted/expected-findings.json)):

| Plant | D14 checker (before any app runs) | Pseudo journey |
|---|---|---|
| A: Lorule hard-codes the fee line | ✅ "key buy.fee is never used" | ✅ spec violation + parity diff at `buy_rup_valid_50` |
| B: Hyrule's `en-XA` lacks `buy.available` | ✅ "missing in hyrule" + "en-XA.json is stale" | ✅ spec violation at `buy_rup_opened`; Hyrule showed English ("Available $2,500.00"), **not the key**: the fallback works |

`xcodebuild` exit 65. **My prediction was incomplete:** 4 predicted, 8 found. The extra 4 are parity diffs on `buy_cash_text` at the other four Buy checkpoints. Spec checks cover each checkpoint's expected IDs, but the parity check compares every element on screen, and the cash line is on every Buy screen. Exact match against the [corrected list](planted/expected-findings-corrected.json): PASS.

Lorule's fallback, checked by hand: with `login.signIn` removed from its `en-XA`, the button reads "Sign in", not `login.signIn` ([screenshot](lorule-missing-key-falls-back.png)).

## Also found

- **Harness:** my first smoke launch passed `-AppleLanguages (en-XA)` as one argument (zsh doesn't split variables), so Hyrule looked broken. An on-screen debug value showed Hyrule did read `["en-XA"]`.
- **Repo hygiene:** adding any npm package fails on a pre-existing peer conflict (`react-dom@19.3.1` wants `react@19.3.1`; Hyrule pins `19.3.0`). `--legacy-peer-deps` with `npm install` stripped about 600 lockfile lines; reverted, and `node_modules` restored with `npm ci --legacy-peer-deps`. That is why Hyrule uses `Settings` rather than `expo-localization`. Fixing it means a React bump, its own decision.

## Not done

Pseudo at the largest text size (the worst case for clipping), right-to-left layout, a real language (Spanish), and Nabooru's AI layer.
