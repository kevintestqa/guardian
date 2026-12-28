# CI 1: what the hosted `xcode-27` runner really has, and how long Guardian's builds take on it

Jira: [LRL-47](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-47) (Epic 3, [LRL-46](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-46)). Workflow: [`.github/workflows/runner-check.yml`](../../.github/workflows/runner-check.yml), manual trigger only; it runs no tests and gates nothing. Local reference: iPhone 17 Pro / iOS 26.5 (23F77), Xcode 27.3.

## The image (`xcode-27-arm64`, release 20261216.0451)

| | Found | Matters because |
|---|---|---|
| Default Xcode | **27.1**; 27.0–27.3 installed side by side | Local evidence is built with 27.3. The workflow selects it (`xcode-select`) |
| Simulator runtimes | iOS 27.0, 27.1, 27.2 only | **iOS 26.5, the reference all evidence uses, isn't there** |
| `xcodegen` | missing | Installed with Homebrew (5–87 s) |
| Node, npm, CocoaPods, Python | present | — |

## iOS 26.5 on CI

**"26.5" isn't one build.** `xcodebuild -downloadPlatform iOS -buildVersion 26.5` gave **23F73** on Dec 24 (Xcode 27.1) and on run 3, and **23F77** on run 1 (both Xcode 27.3). Local is 23F77. Unpinned, CI would sometimes test a different OS build than the evidence it's compared with. The workflow now downloads by build number (`REF_BUILD: 23F77`), and fails if any other build is downloaded or installed.

**The cache.** The runtime is exported as an `.exportedBundle` (7.85 GiB) and kept in the Actions cache under `ios-runtime-26.5-<build>-arm64`.

| Way in | Runs | Time to a booted iPhone 17 Pro on 26.5 |
|---|---|---|
| Download from Apple | Dec 24, run 1, run 6 | 665 s, 196 s, 138 s, plus 52–98 s to boot. Varies a lot |
| Download and save to the cache (first run only) | run 6 | 138 + 155 save + 55 = about 6 min |
| **Restore from the cache** | run 7 | 143 restore + 19 import + 10 boot = **about 3 min** |

The cache isn't much faster than Apple on a good day. Its value is that it's **predictable** (no 11-minute days), **doesn't depend on Apple's servers**, and **can only hold the pinned build**.

## Build times

| Step | Dec 24 (27.1) | Run 1 | Run 6 | Run 7 |
|---|---|---|---|---|
| Hyrule `npm ci` | 187 | 40 | 9 | 50 |
| Hyrule prebuild (incl. `pod install`) | 140 | 145 | 124 | 220 |
| **Hyrule Release build** | **612** | **782** | **400** | **523** |
| Lorule + Mirror build-for-testing | 33 | 26 | 19 | 28 |

Seconds. **Hyrule's build is the biggest cost (7–13 min)**, more than getting iOS 26.5. Caching CocoaPods and the build output is what CI 2 should tackle first.

## Found along the way

| | What | Fix |
|---|---|---|
| Lorule build log "failed with exit code 0" | Xcode prints this under `-quiet` for a file with warnings. Two Swift concurrency warnings: `RedactedUITextField.redacted` (B-21 fix) and `MirrorOfTwilightTests.setUpWithError` | Both fixed (5907a7b). Gate 5/5 and security clean afterwards, GO 11/11 ([release-2026-12-27](../release-2026-12-27/RELEASE-DECISION.md)) |
| Export format | `-exportPath` writes an `.exportedBundle`, not a `.dmg` | `xcodebuild -importPlatform` |
| Import permissions | "Copying a directory source requires sudo" | `sudo` (passwordless on hosted runners) |
| My own check | `simctl list \| tee \| grep -q` under `pipefail` fails when `grep` exits early | Read the list into a variable first |
| Run 2 | "The job was not acquired by Runner of type hosted": GitHub didn't assign a runner | none (GitHub's side). Worth a retry policy in CI 2 |
| Artifact upload (Dec 24) | 4 timeouts before it worked | none yet. Watch in CI 2 |

## Runs

| Run | Result | Evidence |
|---|---|---|
| [Dec 24](https://github.com/kevintestqa/guardian/actions/runs/51633459086), Xcode 27.1 | ✅ (unpinned 23F73) | [run-2026-12-24-xcode27.1/](run-2026-12-24-xcode27.1/) |
| [1](https://github.com/kevintestqa/guardian/actions/runs/52129581420), Xcode 27.3 | ✅, but the cache-hit path was untested and broken | [run-1-xcode27.3/](run-1-xcode27.3/) |
| [2](https://github.com/kevintestqa/guardian/actions/runs/52133107920) | ❌ no runner assigned | — |
| [3](https://github.com/kevintestqa/guardian/actions/runs/52135032160) | ❌ my `pipefail` check; cached 23F73 under the 23F77 key | — |
| [4](https://github.com/kevintestqa/guardian/actions/runs/52137444111) | ❌ import needs `sudo` | — |
| [5](https://github.com/kevintestqa/guardian/actions/runs/52138649848) | ❌ **correctly refused**: cached build was 23F73. Led to pinning | — |
| [6](https://github.com/kevintestqa/guardian/actions/runs/52140573678) | ✅ cache miss, pinned download, saved | [run-6-cache-miss/](run-6-cache-miss/) |
| [7](https://github.com/kevintestqa/guardian/actions/runs/52142772093) | ✅ **cache hit**, imported 23F77, booted | [run-7-cache-hit/](run-7-cache-hit/) |

## D19 (approved by the project owner on 2026-12-27)

> **D19: CI tests on the same simulator as the local evidence: iPhone 17 Pro, iOS 26.5 build 23F77, Xcode 27.3, pinned by build number and served from the Actions cache. Newer iOS versions run in the nightly matrix (CI 4) and don't block a release.**

- **Why:** a release decision compares against evidence. If CI and local differ in OS build or Xcode, a difference could be the environment and not the app.
- **Cost:** about 3 min per run to get the simulator, and 7.85 GiB of the repo's 10 GB cache allowance. No other large cache entry fits beside it.
- **Changing the reference** (e.g. to iOS 27) is a new decision: update `REF_BUILD`, record a new local baseline, and supersede D19.
- **Rejected alternative:** use iOS 27.2 from the image (no download). Faster, but CI would no longer match any local evidence.

## Not done
- The gate itself on CI (LRL-48, CI 2): build once, run the 5 tests in parallel, upload the evidence.
- Caching Hyrule's Pods and build output.
