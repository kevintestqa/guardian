# Impa, the Security Sage: slice 2 (four new checks + AI judgment layer)

Jira: [LRL-13](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-13). Bug found: **B-21 = [LRL-44](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-44)** (high). Harness gap found: **H-16** → decision **D17**. Simulator: iPhone 17 Pro / iOS 26.5, Xcode 27.3.

The owner chose this scope on 2026-12-20: four new deterministic checks plus a read-only AI layer. Whether Impa joins the release decision will be decided separately, after these results.

[Prediction](prediction.md) written before any code changed.

## New checks

| Check | How | Rule | Source |
|---|---|---|---|
| Data at rest | every file in each app's data container (except the app-switcher snapshot), UTF-8 and UTF-16 | SEC-DATA-AT-REST | MASVS-STORAGE-1; MASWE-0001 |
| Keyboard cache | the simulator's `Library/Keyboard` (device-wide learned words). Lorule is typed `Link@Hyrule.test` and Hyrule `link@hyrule.test` (sign-in ignores case), so a match can be traced to one app | SEC-KEYBOARD-CACHE | MASVS-STORAGE-2; MASTG-KNOW-0055, MASTG-TEST-0313 |
| Pasteboard | `simctl pbpaste` after the journey; **only matches are kept**, never the contents, because the simulator can share the Mac's clipboard | SEC-PASTEBOARD | MASVS-PLATFORM-1, MASVS-STORAGE-2; MASWE-0030 |
| Network config | `NSAppTransportSecurity` in each installed `Info.plist` | SEC-ATS | MASVS-NETWORK-1; MASWE-0026; MASTG-TEST-0322 |

Accepted risks now apply to every rule, not only to the bundle check. Sage tests: 22 of 22 (6 new).

## AI layer (`impa.py --ai`)

Claude runs with Read and Glob tools only and no MCP servers, like Saria's. It may cite only Impa's oracle. It gets the deterministic results plus `logs/<app>-distinct.txt`: every distinct message from the app's process, with timestamps, thread IDs and addresses removed but digits kept (about 750 messages per app, down from 3,500+ lines). It looks for what a literal search can't recognize: encoded, split or reformatted values.

## Current apps: [current/](current/)

| Check | Predicted | Found |
|---|---|---|
| Data at rest | clean, clean | ✅ clean, clean |
| Keyboard cache | clean | ✅ clean (17 files) |
| Pasteboard | clean | ✅ clean |
| ATS | Hyrule low (`NSAllowsLocalNetworking`, Expo's default), Lorule clean | ✅ exactly that |
| AI layer | (not predicted) | ❗ **B-21**, see below |

### B-21: Lorule's password can be rebuilt from the device log (high, owner)

On every keystroke in Lorule's login fields, iOS's accessibility runtime logs the focused field under `com.apple.Accessibility:AXCommon`:

```
Validated first responder: <UITextField: 0x…; … text = 't...e' (length = 8); … placeholder = Password; …>
```

Each line shows the first character, the last character and the length. Sorted by length, the last characters spell `triforce`. The typed wrong password leaks the same way, and 13 of the email's 16 characters do too. **Hyrule logs the same event as `<private>`.**

- **Verified by hand** in the raw log: 46 such lines.
- **Not a Debug artifact:** still there with a Release build of Lorule ([release-lorule/](release-lorule/), 48 lines).
- **Found twice:** the AI layer reported it again, unprompted, on the planted run.
- **The literal scan can't see it,** because the password never appears whole on one line.
- **Not verified:** whether VoiceOver, Switch Control or Voice Control users trigger it on a real phone. Here the accessibility client is XCUITest.

### H-16 → D17: the gate tested a Debug Lorule

While checking whether B-21 was a Debug artifact, the installed Lorule turned out to be a Debug build (`Lorule.debug.dylib`, `__preview.dylib`): `xcodebuild test` builds the app under test as Debug unless told otherwise. Every gate run so far compared a Debug Lorule with a Release Hyrule. The owner decided the gate tests Release builds (D17):
- the gate now runs with `-configuration Release`;
- `mirror-export.sh` records each installed app's build;
- `release-decision.py` refuses Debug or unrecorded builds (mutation check 15 of 15).

## Planted run: [planted/](planted/) (one build, then reverted)

| Plant | Predicted | Baseline | AI layer |
|---|---|---|---|
| Both apps save the email to UserDefaults at sign-in | SEC-DATA-AT-REST, both | ✅ both (`Library/Preferences/<bundle>.plist`) | — |
| Lorule email autocorrect ON | SEC-KEYBOARD-CACHE, Lorule (**uncertain**) | ❌ **not caught**: the cache stayed clean | — |
| Lorule copies the cash balance to the pasteboard | SEC-PASTEBOARD | ✅ `$2,500.00` found | — |
| Hyrule logs the email base64-encoded | baseline misses, AI catches | ✅ missed | ✅ decoded `bGlua0BoeXJ1bGUudGVzdA==` → `link@hyrule.test` |
| Lorule logs cash in cents (`250000`) | baseline misses, AI catches | ✅ missed | ✅ "250000 cents / 100 = 2500.00" |

Impa's queue: [planted/impa-run/queue.md](planted/impa-run/queue.md) (VALID, 10 accepted, 0 rejected). AI cost: about $1.42 per run.

**Limit: the keyboard-cache check is unproven.** With autocorrect on, the typed email still never reached the keyboard's store. Either XCUITest's `typeText` doesn't teach the keyboard the way a person's typing does, or iOS doesn't learn text typed into email-type fields. It found nothing either way, so it isn't evidence that the apps are safe. A manual check on a real phone would settle it.

**Pasteboard attribution:** the pasteboard is device-wide, so the finding lists both apps. The planted copy was Lorule's.

## Not done

- Promoting any check into the release decision. The owner decides after this slice; the deterministic data-at-rest, pasteboard and ATS checks are the candidates, not the AI layer (D7).
- Fixing B-21.
- Checking B-21 with VoiceOver on a real phone.
- Proving the keyboard-cache check.
