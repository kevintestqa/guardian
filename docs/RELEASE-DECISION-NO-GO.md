# Release decision

## 🔴 NO-GO

| | |
|---|---|
| Decided | 2026-12-21 00:43 UTC, by `scripts/release-decision.py` (generated; don't edit) |
| Commit | `3d37699` |
| Hyrule (RN) / Lorule (SwiftUI) | 1.0.0 / 1.0.0 |
| Device | iPhone 17 Pro / iOS 26.5 |
| Evidence | `evidence/release-2026-12-20-d17` |

## Blocking checks

Every row must pass. A missing or unreadable result fails (fail-closed).

| | Check | Decision | Result |
|---|---|---|---|
| ✅ | [Evidence is from the tree being released](../evidence/release-2026-12-20-d17/gate-run.json) | Epic 4 | Fingerprint `52e6fdac0494` (55 files) matches the gate run, and the tree is committed |
| ✅ | [Both apps tested as Release builds](../evidence/release-2026-12-20-d17/gate-run.json) | D17 | Hyrule and Lorule were both tested as Release builds |
| ✅ | [Mirror of Twilight: Standard journey](../evidence/release-2026-12-20-d17/mirror-report.md) | D6 | 11 checkpoints · 0 spec violations · 0 parity diffs |
| ✅ | [Mirror of Twilight: Largest accessibility text size](../evidence/release-2026-12-20-d17/mirror-report-largest-text.md) | D8 | 11 checkpoints · 0 spec violations · 0 parity diffs |
| ✅ | [Mirror of Twilight: Boundary values](../evidence/release-2026-12-20-d17/mirror-report-boundaries.md) | D11 | 27 checkpoints · 0 spec violations · 0 parity diffs |
| ✅ | [Mirror of Twilight: Locale rows](../evidence/release-2026-12-20-d17/mirror-report-locales.md) | D13 | 27 checkpoints · 0 spec violations · 0 parity diffs |
| ✅ | [Mirror of Twilight: Pseudo-language (en-XA)](../evidence/release-2026-12-20-d17/mirror-report-pseudo.md) | D16 | 11 checkpoints · 0 spec violations · 0 parity diffs |
| ❌ | [Security: data at rest, pasteboard, App Transport Security](../evidence/release-2026-12-20-d17/security/security-report.json) | D18 | Hyrule weakens App Transport Security (NSAllowsLocalNetworking) |
| ✅ | String drift between the apps | D14 | `OK: 2 language(s) en, en-XA · 35 keys · 0 problem(s)` |
| ✅ | Boundary and locale tables match the spec | D11, D13 | `54/54 rows match the spec` |
| ❌ | No open critical or high bug | D15 | B-21 (high): While an accessibility client is active, iOS logs Lorule's … |

## Advisory (doesn't decide)

Open medium/low bugs and bugs still being verified (D15 blocks only open critical and high):

| Bug | Severity | Status | Summary |
|---|---|---|---|
| B-09 | low | 🔍 investigate | iOS shows "Save Password?" twice for Hyrule, once for Lorule |
| B-10 | medium | 🔍 unverified | Hyrule may expose every text element twice to VoiceOver |
| B-11 | medium | 🔍 unverified | Review and asset rows may be read in the wrong order |
| B-22 | low | 🔴 open | Hyrule's App Transport Security allows unencrypted connections to local addresses (NSAllo… |

The Sages' judgment (Saria, Rauru, and Impa's AI layer) and the accessibility capture are advisory by design (D7) and are not read here.

## Why it's blocked

- **Security: data at rest, pasteboard, App Transport Security** (D18): Hyrule weakens App Transport Security (NSAllowsLocalNetworking)
- **No open critical or high bug** (D15): B-21 (high): While an accessibility client is active, iOS logs Lorule's …

There is no override. Fix the cause, run the full gate, export, and generate this again.
