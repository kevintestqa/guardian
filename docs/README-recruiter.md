# Guardian, for recruiters

*About a 1-minute read. Want more depth? Read the [hiring manager version](README-hiring-manager.md).*

## What it is, in plain words

Companies often rebuild an existing mobile app with newer technology. The risk is that the new version quietly behaves differently: a fee is calculated wrong, or a button stops working for people who use large text. Customers notice before the company does.

**Guardian is an automated safety check for that kind of rebuild.** It runs the old app and the new app side by side, compares them screen by screen against a written rulebook, and **blocks the release** if anything doesn't match.

The project uses names from the *Zelda* games: the old app is **Hyrule**, the new one is **Lorule**, and the side-by-side checker is the **Mirror of Twilight**.

## What it shows I can do

| Skill | Where it shows up |
|---|---|
| **Mobile QA at a senior level** (13 years) | A release gate for iPhone apps that tests money math, accessibility and edge cases |
| **iOS and React Native** | Two working apps: one in React Native, one in Apple's SwiftUI |
| **Test automation** | One Apple XCUITest suite that drives both apps through the same steps |
| **Release engineering / CI-CD** | The gate fails closed: if a check can't run, the release is blocked |
| **Accessibility** | Tests at the largest text size iPhone offers; an accessibility checker that found real bugs |
| **AI with guardrails** | AI "specialist" agents that suggest bugs, but can never approve or block a release on their own |

## Results so far

- **See it decide:** Guardian writes its own release decision from its test results.
  - [🟢 GO, signed off](RELEASE-DECISION.md) (2026-12-20): 9 of 9 checks passed, 87 screens checked across both apps, 0 problems.
  - [🔴 NO-GO](RELEASE-DECISION-NO-GO.md) (later the same day): every test passed again, but Guardian's security agent had since found a high-severity bug (a password leaking into the device log) and a weakened network setting. Either one blocks the release, and there is no override. Also in [Spanish](RELEASE-DECISION-NO-GO.es.md), [French](RELEASE-DECISION-NO-GO.fr.md) and [Japanese](RELEASE-DECISION-NO-GO.ja.md), generated from the same checks.
- **22 app issues logged**, including one **critical** bug: at the largest text size, users couldn't log in. Fixed and verified. [Bug list](../BUGS.md)
- **Proven to catch bugs:** bugs were deliberately planted, and the checks caught every one of them.
- Built and documented **in under three weeks**, with every decision written down (18 so far).

## Roles this fits

Staff / Senior **Mobile QA**, **SDET**, **Mobile Release / CI** engineer, and **Quality Engineering** roles that use AI.

## What's next

Coming next: run the checks automatically on every code change, and on real iPhones. Want the full picture? The [hiring manager version](README-hiring-manager.md) has the details, and the [leadership version](README-leadership.md) covers the business case.

**Contact:** [github.com/kevintestqa](https://github.com/kevintestqa)
