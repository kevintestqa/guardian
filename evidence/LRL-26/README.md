# LRL-26: Rauru, the Performance Sage

> **Superseded by D9 ([LRL-30](https://kevindevops0920-1794359562414.atlassian.net/browse/LRL-30), 2026-12-05):** Rauru now judges physical-device evidence only. This folder's evidence was measured on a simulator, so the runner refuses it; it's kept as the record of why D9 was made. `PERF-DEVICE-VERIFIED`, listed below, has been retired.

**Question:** the usual reason to rewrite an RN app natively is performance. Is Lorule actually faster and lighter than Hyrule?

Rauru (Sage of Light, keeper of the Temple of Time) answers from evidence. As with every Sage (decision D7), **the harness measures and Rauru interprets**. Rauru never drives the apps and never affects the gate.

## Evidence (this folder)
| File | Made by | What it holds |
|---|---|---|
| [`perf-report.md`](perf-report.md) / `.json` | `TempleOfTime` XCTest scheme → `scripts/temple-export.py` | Launch (2 metrics) and memory, **5 raw samples per app**, build configuration and how it was verified |
| `perf-profile.json` | `scripts/temple-profile.py` | Instruments Time Profiler, **3 launches per app**: CPU work, main thread, library loading, JS thread |
| [`rauru/queue.md`](rauru/queue.md) | `sages.run --sage rauru` | Rauru's triage queue (run VALID; ceiling held) |

Both apps were measured as **Release** builds on the same simulator in the same session.

## Results
| Measurement | Hyrule (RN) | Lorule (SwiftUI) | Says |
|---|---|---|---|
| Peak memory, login → portfolio | 48.4 MB | **38.2 MB (−21%)** | **Lorule lighter** (noise < 1%) |
| XCUITest: OS launch to first frame | **0.84 s** | 1.24 s | Hyrule faster |
| XCUITest: launch until Sign in exists | **3.95 s** | 4.38 s | Hyrule faster |
| Time Profiler: CPU work during launch | 669 ms | **314 ms** | Lorule does half the work |
| Time Profiler: main thread loading libraries | 386 ms | **109 ms** | Lorule |
| Time Profiler: until launch work stops | 2.14 s | **1.21 s** | Lorule faster |

## Rauru's verdict (deterministic baseline)
| Rule | Result |
|---|---|
| `PERF-BUILD-CONFIG` | ✅ both Release |
| `PERF-NOISY` | ✅ every metric under 2% RSD |
| `PERF-MEMORY-PARITY` | ✅ Lorule uses 21% less |
| `PERF-METHOD-DISAGREEMENT` | ⚠️ **filed**: launch is **inconclusive**. XCUITest favors Hyrule; Time Profiler favors Lorule |
| `PERF-LAUNCH-PARITY` | not judged (the methods disagree) |
| `PERF-DEVICE-VERIFIED` | ℹ️ filed: simulator-only; verify on a device (Epic 3) |

## Why launch is inconclusive (what was checked)
1. **Lorule was really Release** (676 KB app, no debug dylib), so the build configuration isn't the cause.
2. **The "first frames" differ.** Hyrule's first frame is a static splash storyboard (React Native loads behind it); Lorule's is the fully rendered login screen. The OS metric compares different things.
3. **XCUITest's own phases account for the gap.** Per-iteration breakdowns of `launch()` from the result bundle show XCUITest spending about 100 ms longer spawning Lorule before its automation session starts, and about 200–300 ms longer waiting for Lorule to be ready. That time isn't in Lorule's code: the profiler shows Lorule's main thread busy for only about 250 ms.
4. Instruments' App Launch template (OS launch phases) recorded no lifecycle data on the simulator, so it couldn't break the tie.

**What this does and doesn't prove:** memory is a real, low-noise relative result. Launch has no winner on this setup. The likely explanation is XCUITest overhead plus different first frames, but that's a hypothesis, not a measurement. The fairest next step is a device run, or in-app "process start → login visible" timing in both apps.

## Proof that Rauru's rules work
[`sages/tests/test_rauru.py`](../../sages/tests/test_rauru.py) plants each problem in synthetic evidence:
| Planted | Rauru filed |
|---|---|
| Lorule slower by every method and 25% heavier | `PERF-LAUNCH-PARITY`, `PERF-MEMORY-PARITY` |
| Hyrule measured as Debug, one metric at 25% RSD | `PERF-BUILD-CONFIG`, `PERF-NOISY` |
| Lorule faster and lighter, measured on a device | **nothing** (no false positives) |
| This folder's real evidence | `PERF-METHOD-DISAGREEMENT`, `PERF-DEVICE-VERIFIED` |

All 10 framework and Rauru tests pass.

## Framework changes
- Finding schema: `performance` domain; `metric` and `profile` evidence types.
- Bundler: accepts Temple of Time evidence (performance findings are app-wide, so the only checkpoint is `global`).
- Ceiling: `temple/` is protected.
- No AI layer yet: the rules cover what's here. An AI layer could later read traces for causes (e.g. which libraries dominate Hyrule's 386 ms of library loading).
