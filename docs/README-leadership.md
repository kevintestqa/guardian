# Guardian, for leadership

*About a 2-minute read.*

## The business risk

Rewriting a mobile app (here, React Native → native iOS) is a large investment, and its biggest risk is invisible. The new app can look the same and still behave differently: a fee rounds the other way, or a customer who uses large text can't log in. In a money app those are financial, legal and trust problems, and today they are usually found by customers.

## What Guardian does about it

**It turns "is the rewrite safe to ship?" into a yes/no answer backed by evidence.**

- Old and new apps are run side by side against one written rulebook. Any difference **blocks the release** automatically.
- It fails closed: if a check can't run, the answer is "no".
- Every release decision comes with a report, screenshots and a recorded rationale.

## Outcomes so far

| Outcome | Evidence |
|---|---|
| A **critical** bug caught before release: users at the largest text size could not log in | Fixed and verified ([B-05](../BUGS.md)) |
| A **regression introduced by the rewrite** caught: the new app ignored the phone's text-size setting | Fixed and verified ([B-04](../BUGS.md)) |
| Money edge cases (fees, rounding, the exact balance) are now blocking checks | Both apps pass all 27 checks ([LRL-31](../evidence/LRL-31)) |
| A **whole market blocked**: users in Germany could only buy whole-dollar amounts, in both apps | Fixed, verified and now a blocking check ([B-19](../BUGS.md), [LRL-12](../evidence/LRL-12)) |
| The gates are **proven to block**: bugs planted on purpose were caught every time | [LRL-8](../evidence/LRL-8/README.md), [LRL-29](../evidence/LRL-29), [LRL-31](../evidence/LRL-31), [LRL-12](../evidence/LRL-12) |
| 19 issues logged, each with an owner, a status and evidence | [Bug ledger](../BUGS.md) |

## How AI is governed

AI speeds up finding problems. It never makes the release decision.

- AI "specialist" agents (accessibility and performance today) read a **read-only copy** of the evidence and suggest findings.
- A suggestion counts only after it is reproduced and **approved by a person**. Unverified AI suggestions are tracked separately, never counted as bugs.
- An AI run that tampers with protected files is voided automatically.
- Cost is small: an AI accessibility review costs about **$0.60 per run**.

## Accessibility exposure

Largest-text accessibility is a **release-blocking** check, not a nice-to-have (decision D8). It is the area where the most serious bugs were found.

## Cost and effort

- Built in **4 days** by one engineer with an AI coding assistant.
- Every decision is in a log (D1–D13), so the policy can be reviewed and changed deliberately.
- The full release check takes about **15 minutes** per release candidate today.

## Roadmap

1. **Automatic checks on every code change** (CI), with parallel runs to cut the 15 minutes
2. **Real devices:** physical iPhones first, then cloud device farms
3. **Staged rollout dashboard** (Sheikah Slate): metrics that decide when to widen a release
4. **More specialist agents:** localization, security (user data cleared on sign-out), network failures

More detail: [hiring manager version](README-hiring-manager.md) · [recruiter version](README-recruiter.md)
