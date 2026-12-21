# The Sages: specialist AI test agents

Advisory agents that look for problems scripted tests don't (accessibility, localization, security). **Their judgment never affects a release gate:** every finding goes to a human triage queue. The one exception is deterministic, not AI: Impa's data-at-rest, pasteboard and App Transport Security checks are read by the release decision (D18).

| Sage | Domain | Story |
|---|---|---|
| Saria (Forest) | Accessibility | LRL-11: **built** (baseline + read-only AI layer); see [`evidence/LRL-11`](../evidence/LRL-11) |
| Nabooru (Spirit) | Localization | LRL-12: **slice 1 built as a deterministic gate** (the region's decimal separator in German, Spanish (Spain and Mexico) and Japanese, D12/D13; see [`evidence/LRL-12`](../evidence/LRL-12)). The Sage itself (AI review of localized screenshots) is not built yet |
| Impa (Shadow) | Security | LRL-13: **built** (baseline: app-switcher snapshot, device log, bundle, data at rest, keyboard cache, pasteboard, ATS; plus a read-only AI layer); see [`evidence/LRL-13`](../evidence/LRL-13) and [`slice2`](../evidence/LRL-13/slice2) |
| Rauru (Light) | Performance | LRL-26: **built** (deterministic baseline) on Temple of Time evidence. **Physical devices only** (D9, LRL-30): the runner refuses simulator evidence, including the original [`evidence/LRL-26`](../evidence/LRL-26) |
| Ruto (Water) | Network resilience | LRL-33 (epic): needs a fault-injecting mock backend first; neither app uses the network yet |
| `dry-run` | Framework test only | LRL-10 |

## How a run works (decision D7: evidence bundle first)

```
Mirror of Twilight run (deterministic, drives both apps)
  └─ exported evidence: mirror-report.json + screenshots/
        │  copied into a temp sandbox OUTSIDE the repo, read-only, SHA-256 manifest
        ▼
  Sage brain  (cwd = sandbox; reads evidence/ + oracle.json; writes outbox/findings.jsonl)
        │
        ▼
  Checks:  protected repo paths unchanged?   evidence unchanged?      → if not: run VOID, all findings discarded
           schema valid? rule in this Sage's oracle? evidence paths inside the bundle? known checkpoint?
        ▼
  queue.md / queue.json  → grouped by (domain, checkpoint, rule), "awaiting human review"
```

A Sage never drives the apps itself (yet). Live exploration may come later as *requests* the deterministic harness executes from an allowlist.

## The ceiling, honestly
- **What's enforced:** every finding must match [`contract/sage-finding.schema.json`](../contract/sage-finding.schema.json), cite a rule from **its own** oracle, and point only at evidence inside its bundle. A run that changes any protected path (`contract/`, `mirror/`, app source, `scripts/`, `sages/`, `.github/`) or alters its evidence is **void**.
- **What's not claimed:** on a plain Mac this is **detection, not prevention**. A misbehaving program could still write a file; the run is then thrown out. Prevention comes from the brain's own tool restrictions (e.g. an AI CLI allowed only to read). Detection is the backstop if those fail.
- **Proven by tests**, including rogue brains that write into `contract/`, forge evidence, or submit 9 kinds of invalid finding, plus a mutation check (unprotecting `contract/` makes the ceiling test fail). See [`evidence/LRL-10`](../evidence/LRL-10).

## Usage

```bash
# 1. Produce evidence (see the main README), e.g. scripts/mirror-export.sh ... evidence/<story>
# 2. Run a Sage on it
python3 -m sages.run --sage dry-run --brain "python3 sages/brains/dry_run.py" \
  --evidence evidence/LRL-7 --out evidence/LRL-10/dry-run
# 3. Tests
python3 -m unittest discover -s sages/tests -t . -v
```

Exit codes: `0` valid run · `3` ceiling breach (run void) · `2` setup error.

Saria (accessibility) on an evidence run captured with `TEST_RUNNER_MIRROR_A11Y=1`:
```bash
python3 -m sages.run --sage saria --brain "python3 sages/brains/saria.py --ai" \
  --evidence evidence/LRL-11 --out evidence/LRL-11/saria
```
Drop `--ai` for the deterministic baseline only. Impa takes `--ai` the same way (RUNBOOK section 4).

Rauru (performance) on Temple of Time evidence from a **physical device** (D9; see the main README for producing it). Simulator evidence, such as `evidence/LRL-26`, is refused with exit code 2:
```bash
python3 -m sages.run --sage rauru --brain "python3 sages/brains/rauru.py" \
  --evidence evidence/<story> --out evidence/<story>/rauru
``` The AI layer runs the Claude CLI with **Read/Glob tools only** and no MCP servers.

## Adding a Sage
1. Write its oracle: `sages/oracles/<name>.json` (rules with IDs like `A11Y-LABEL-UNIQUE`, each with a source).
2. Register it in `sages/registry.json` with its domain and oracle.
3. Write its brain: any command that reads `evidence/` + `oracle.json` and writes `outbox/findings.jsonl`. It can be a script, or an AI agent restricted to read-only tools.
