# Architecture

How a change becomes a release decision. Solid lines are built; dashed lines are planned.

```mermaid
flowchart TD
    subgraph C["contract/ (single source of truth)"]
        SPEC["SPEC.md<br/>screens, rules, math"]
        DATA["accessibility-ids.json · fixtures.json"]
        TABLES["checkpoints.json · boundaries.json · locales.json<br/>expected values"]
    end

    CHECK["scripts/boundaries-check.py<br/>recomputes every table row from SPEC"]

    subgraph APPS["Two apps, one spec (iOS simulator)"]
        HY["Hyrule<br/>React Native (Expo), legacy"]
        LO["Lorule<br/>SwiftUI, the rewrite"]
    end

    subgraph M["Mirror of Twilight (XCUITest, mirror/)"]
        DRV["AppDriver<br/>drives each app by bundle ID"]
        ORA{"Two oracles per checkpoint (D6)<br/>SPEC_VIOLATION · PARITY_DIFF"}
    end

    subgraph G["Guardian gate: fail-closed, all must pass"]
        T1["Standard journey (D6)"]
        T2["Largest text (D8)"]
        T3["Boundary values (D11)"]
        T4["Locales (D13)"]
        T5["Pseudo-language (D16)"]
    end

    EV[("evidence/&lt;JIRA-KEY&gt;/<br/>reports + screenshots")]

    subgraph S["The Sages: advisory, read-only (D7)"]
        BOX["Sandbox: read-only copy, SHA-256 manifest<br/>tampering voids the run"]
        SAR["Saria · accessibility<br/>Apple audit + Claude"]
        RAU["Rauru · performance<br/>physical devices only (D9)"]
        NAB["Nabooru · localization<br/>AI layer planned"]
        IMP["Impa · security / Ruto · network<br/>planned"]
    end

    TT["Temple of Time<br/>perf tests on your iPhones"]
    Q["Triage queue (queue.md)"]
    OWN(["Owner (human)<br/>decides every finding"])
    OUT["BUGS.md · Jira LRL"]

    C --> HY & LO
    TABLES --> CHECK
    SPEC --> CHECK
    TABLES --> ORA
    DRV --> HY & LO
    HY & LO --> ORA
    ORA --> G
    G -->|"pass or block release"| OWN
    G --> EV
    EV --> BOX
    TT --> RAU
    BOX --> SAR & NAB
    BOX -.-> IMP
    SAR & RAU & NAB --> Q
    Q --> OWN
    OWN --> OUT
```

## Reading it

- **One contract, two apps.** Both apps are built to `contract/SPEC.md`. The expected values in the tables are recomputed from the spec by `boundaries-check.py`, so a wrong table row fails before any app runs.
- **One test suite drives both apps.** The Mirror of Twilight types and taps through each app by bundle ID, then checks every checkpoint twice: against the spec, and against the other app. Agreeing apps can still both be wrong; the spec check catches that (B-19 is an example).
- **The gate decides, the Sages advise.** Five blocking test runs and the string-drift check decide whether a release ships. The Sages only read a sealed copy of the evidence and suggest findings; a human approves each one before it counts.
- **Rauru is the exception on inputs:** it judges performance evidence from physical iPhones (Temple of Time), never the simulator (D9).

Decisions D1–D18 are explained in the [README](../README.md#decision-log). Planned: CI on GitHub Actions (Epic 3) runs the five gate tests in parallel, with the Sages as non-blocking jobs after them.
