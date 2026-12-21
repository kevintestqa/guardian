# Impa slice 2: prediction (written 2026-12-20, before any code changed)

Scope (owner's choice, 2026-12-20): four new deterministic checks plus a read-only AI judgment layer. Promoting Impa into the release decision is a separate decision after the results.

## New checks and the rules they cite

| Check | How | Rule | Source (checked on mas.owasp.org today) |
|---|---|---|---|
| Data at rest | scan every file in each app's data container (except the app-switcher snapshot, already its own check) for the sensitive values, UTF-8 and UTF-16 | SEC-DATA-AT-REST | MASVS-STORAGE-1; MASWE-0001 |
| Keyboard cache | scan the simulator's `Library/Keyboard` (the device-wide learned-words store) for the typed email and passwords | SEC-KEYBOARD-CACHE | MASVS-STORAGE-2; MASTG-KNOW-0055, MASTG-TEST-0313 (no MASWE entry exists for it) |
| Pasteboard | read the simulator pasteboard after the journey | SEC-PASTEBOARD | MASVS-PLATFORM-1, MASVS-STORAGE-2; MASWE-0030 |
| Network config | read `NSAppTransportSecurity` from each installed `Info.plist` | SEC-ATS | MASVS-NETWORK-1; MASWE-0026; MASTG-TEST-0322 |

## Prediction on the current apps (d69d19d + later docs)

| Check | Hyrule | Lorule | Why |
|---|---|---|---|
| Data at rest | clean | clean | neither app persists anything; Hyrule's plist holds only an RN RTL flag (looked 2026-12-20) |
| Keyboard cache | clean | clean | password fields are secure, email autocorrect is off; the cache was already clean after weeks of gate runs |
| Pasteboard | clean | clean | neither app copies anything |
| Network config | **finding, low**: `NSAllowsLocalNetworking: true` (Expo's default) | clean (no ATS exceptions) | read from the installed Info.plists 2026-12-20; so also a parity difference |

## Planted run (one build with all plants, then reverted)

| Plant | Expected baseline | Expected AI layer |
|---|---|---|
| Both apps save the email to UserDefaults at sign-in (Lorule `UserDefaults`, Hyrule RN `Settings.set`) | SEC-DATA-AT-REST, medium, both apps | — |
| Lorule email field autocorrect ON | SEC-KEYBOARD-CACHE, Lorule. **Uncertain:** XCUITest's typeText may not teach the keyboard the way a person does | — |
| Lorule copies the cash balance to the pasteboard on the portfolio | SEC-PASTEBOARD, medium, Lorule | — |
| Hyrule logs the email base64-encoded (`bGlua0BoeXJ1bGUudGVzdA==`); Lorule logs cash in cents (`250000`) | **missed** (the pattern scan only knows the literal values) | **caught**, both. Uncertain: depends on the AI reading the app's own log lines |

The AI layer needs the app's own log lines to judge, not only the lines the pattern scan matched, so the capture will also keep each app's non-harness log lines.
