# Guardian, for hiring managers

*About a 5-minute read. Engineering detail lives in the [README](../README.md) and [RUNBOOK](../RUNBOOK.md).*

## The problem

A team is rewriting a React Native app in native SwiftUI. Unit tests prove each app is right on its own terms. Nothing proves **the rewrite behaves exactly like the app it replaces**, so regressions ship and customers find them: a fee that rounds differently, a screen that stops working at large text sizes.

Guardian is a release gate for that migration. **Nothing ships unless parity and quality gates pass. AI may explain failures, but it can never change a gate result.**

## Architecture

```
contract/  (spec, element IDs, fixtures, expected values, boundary and locale tables)
     │ both apps are built from it
     ├──▶ Hyrule   React Native (Expo), the legacy app
     └──▶ Lorule   SwiftUI, the native rewrite
                 │ both driven by one XCUITest suite, by bundle ID
                 ▼
        Mirror of Twilight   checks each app against the spec AND against each other
                 │
                 ▼
        Guardian gate        fail-closed: any finding, or any unreachable element, blocks
                 ┊ (read-only evidence bundle; can't touch the gate)
                 ▼
        The Sages            AI specialist agents: accessibility, performance; human-triaged
```

| Name | What it is |
|---|---|
| **Mirror of Twilight** | The parity suite: one Swift XCUITest journey that drives both apps through contract IDs |
| **Guardian gate** | The release decision: five blocking test runs plus a string-drift check, recorded as code plus a decision log |
| **The Sages** | AI test agents, each with one specialty. Saria (accessibility) and Rauru (performance) are built; localization, security and network are planned |

## Decisions that shaped it

The full log (D1–D18) is in the [README](../README.md#decision-log). The ones a reviewer should push on:

| Decision | Why |
|---|---|
| **D2: XCUITest, not Appium** | One Swift suite can launch both apps by bundle ID. No second runtime or extra driver flakiness |
| **D6: two oracles per checkpoint** | Spec check (`SPEC_VIOLATION`) plus app-vs-app check (`PARITY_DIFF`). A bug planted in *both* apps passed the mirror check and was caught only by the spec check ([LRL-8](../evidence/LRL-8/README.md)) |
| **D7: AI reads evidence, never drives apps** | Sages get a hashed, read-only evidence bundle. A run that touches protected paths is voided. Findings need an oracle citation and human approval |
| **D8: the largest text size is a release gate** | Users with the largest text setting must be able to sign in and buy. This was promoted only after the run passed, with proof it blocks ([LRL-29](../evidence/LRL-29)) |
| **D9: performance on physical devices only** | Simulator launch timings contradicted each other, so the performance Sage now refuses simulator evidence |
| **D11: boundary values gate every run** | Money edges (fee flip at $99.50, half-up at $100.50, exact-cash $2,475.25, 20-digit input) run through both apps ([LRL-31](../evidence/LRL-31)) |
| **D12/D13: the region's decimal separator, gated** | A German keypad types `,` and has no `.`; both apps rejected `,`, so German users could only buy whole dollars. The apps agreed, so only a spec rule could catch it ([LRL-12](../evidence/LRL-12)) |

## What it found

From the [bug ledger](../BUGS.md), which credits whichever agent found each bug:

| | Count | Examples |
|---|---|---|
| App bugs logged | 22 | |
| Fixed and verified | 11 | **B-05 (critical):** login hidden behind the keyboard at the largest text size, Hyrule. **B-04 (high):** Lorule ignored Dynamic Type, a regression in the rewrite |
| Open | 2 | **B-22 (low):** Hyrule's network security allows unencrypted local connections (Expo's default); low, but it fails the security gate (D18). **B-21 (high):** Lorule's password can be rebuilt from Apple accessibility log lines, one character per keystroke. Found by the security agent Impa's AI layer: the password never appears whole, so a text search can't see it. It blocks the release ([NO-GO](RELEASE-DECISION-NO-GO.md)) |
| Under investigation / unverified | 3 | Mostly AI suggestions not yet reproduced. They are **not** counted as bugs until they are |
| Triaged as not a bug | 6 | Apple audit false positives, a screenshot artifact, decorative glyphs exempt from contrast rules, and an "overlap" that was the harness screenshotting mid-animation (H-12). Reasoning recorded for each |
| Test-harness bugs | 16 | Each diagnosed and fixed, e.g. a `tap()` race with the iOS "Save Password?" prompt (H-11), and the gate testing a Debug build of the rewrite instead of the shipped Release build (H-16) |

## How I know the gates work

A gate that has never failed proves nothing. Each gate was shown to go red on a bug planted on purpose, with the expected findings written down **before** the run:

- [LRL-8](../evidence/LRL-8/README.md): 3 planted bugs, **14/14** expected findings caught, 0 unexpected
- [LRL-29](../evidence/LRL-29): a fix planted back out; the largest-text gate failed (6 + 6), then passed with the real fix
- [LRL-31](../evidence/LRL-31): fee rounding planted as half-down; exactly the 2 predicted boundary rows failed
- [LRL-12](../evidence/LRL-12): the pre-fix Hyrule build failed exactly the 9 predicted locale rows; a separator guessed from the language instead of the region failed exactly the 4 predicted en_DE and es_MX rows

## Trade-offs and limits (stated honestly)

- **Simulator only today.** iOS 26.5 is the reference simulator. Physical devices (the device farm) and the iOS 18–27 matrix are planned, not built.
- **Gates check values and reachability, not visuals.** Mid-word line breaks pass the gate. Screenshot review and the accessibility Sage cover those.
- **The full gate takes 16 to 22 minutes.** CI with parallel runs is the next epic.
- **The apps are deliberately small:** 4 screens, fake data, no network yet. The point is the method, which scales to more screens through the contract.
- **AI-assisted build.** I built this with an AI coding assistant (Claude Code). The ledger credits it where it found bugs, and every decision in the log is mine.

## What's next

1. CI (Epic 3): run the gate on every change, with parallel tests
2. Device farm: physical iPhones first, cloud device farms later
3. More Sages: localization (comma decimal separators), security (user data cleared on sign-out, D10), network faults

Shorter versions: [recruiter](README-recruiter.md) · [leadership](README-leadership.md)
