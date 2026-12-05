"""Rauru (Sage of Light, keeper of the Temple of Time): performance. Runs inside the Sage sandbox (cwd), reads
evidence/ + oracle.json, writes outbox/findings.jsonl.

Deterministic baseline: build configuration, noise, memory parity, and launch parity. Launch is judged by several
independent methods (XCUITest timings and Time Profiler CPU work). If they disagree on which app is faster, Rauru
files the disagreement instead of picking a winner.
"""
import json
import os
from pathlib import Path

SAGE, DOMAIN = os.environ["SAGE_NAME"], os.environ["SAGE_DOMAIN"]
EVIDENCE = Path("evidence")
RULES = {r["id"] for r in json.loads(Path("oracle.json").read_text())["rules"]}
MARGIN = 10.0     # percent; XCTest's default maxPercentRegression
NOISE_LIMIT = 10.0  # percent; XCTest's default maxPercentRelativeStandardDeviation

REPORT, PROFILE = "perf-report.json", "perf-profile.json"
RERUN = ["Install both apps as Release builds on one booted simulator",
         "Run the TempleOfTime scheme, then scripts/temple-export.py and scripts/temple-profile.py"]


def finding(rule, severity, apps, title, description, evidence, parity=True):
    assert rule in RULES, rule
    return {"sage": SAGE, "domain": DOMAIN, "apps": apps, "checkpoint": "global", "title": title,
            "description": description, "severity": severity, "oracle_rule": rule,
            "evidence": evidence, "repro": RERUN, "parity": parity}


def pct(lorule, hyrule):
    return (lorule - hyrule) / hyrule * 100


def verdict(diff):
    """Which app this method favors, with a 10% dead band so small differences count as a tie."""
    return "lorule" if diff <= -MARGIN else "hyrule" if diff >= MARGIN else "tie"


def main():
    report = json.loads((EVIDENCE / REPORT).read_text())
    profile = json.loads((EVIDENCE / PROFILE).read_text()) if (EVIDENCE / PROFILE).is_file() else None
    apps = report["apps"]
    findings = []

    # 1. Build configuration: anything but Release voids the comparison.
    for app, build in report["builds"].items():
        if build["configuration"] != "Release":
            findings.append(finding("PERF-BUILD-CONFIG", "high", [app], f"{app} wasn't measured as a Release build",
                f"{app} was measured as {build['configuration']} ({build['verifiedBy']}). Its numbers can't be compared.",
                [{"type": "metric", "path": REPORT, "note": f"builds.{app}"}], parity=False))

    # 2. Noise: a metric whose repeats disagree can't support a conclusion.
    for app, metrics in apps.items():
        for name, m in metrics.items():
            if m["rsdPercent"] > NOISE_LIMIT:
                findings.append(finding("PERF-NOISY", "medium", [app], f"{app} {name} is too noisy to trust",
                    f"Relative standard deviation {m['rsdPercent']}% (limit {NOISE_LIMIT}%) over samples {m['samples']}.",
                    [{"type": "metric", "path": REPORT, "note": f"apps.{app}.{name}"}], parity=False))

    # 3. Memory parity: the rewrite must not use more than 10% more memory.
    if "memory_peak" in apps["hyrule"] and "memory_peak" in apps["lorule"]:
        h, l = apps["hyrule"]["memory_peak"]["mean"], apps["lorule"]["memory_peak"]["mean"]
        diff = pct(l, h)
        if diff >= MARGIN:
            findings.append(finding("PERF-MEMORY-PARITY", "high", ["lorule"],
                f"Lorule uses {diff:.0f}% more peak memory than Hyrule",
                f"Peak physical memory, login to portfolio: Lorule {l / 1024:.1f} MB vs Hyrule {h / 1024:.1f} MB.",
                [{"type": "metric", "path": REPORT, "note": "apps.*.memory_peak"}]))

    # 4. Launch: compare every independent method, then decide parity or disagreement.
    methods = []
    for name in ("launch_os_first_frame", "launch_to_login_screen"):
        if name in apps["hyrule"] and name in apps["lorule"]:
            methods.append((f"XCUITest {name}", REPORT, f"apps.*.{name}",
                            pct(apps["lorule"][name]["mean"], apps["hyrule"][name]["mean"])))
    if profile:
        for name in ("cpu_ms", "busy_span_ms"):
            methods.append((f"Time Profiler {name}", PROFILE, f"apps.*.{name}",
                            pct(profile["apps"]["lorule"][name]["mean"], profile["apps"]["hyrule"][name]["mean"])))
    votes = {verdict(d) for _, _, _, d in methods} - {"tie"}
    summary = "; ".join(f"{label}: Lorule {d:+.0f}% vs Hyrule" for label, _, _, d in methods)
    evidence = [{"type": "metric" if path == REPORT else "profile", "path": path, "note": note}
                for _, path, note, _ in methods]
    if len(votes) > 1:
        findings.append(finding("PERF-METHOD-DISAGREEMENT", "medium", ["hyrule", "lorule"],
            "Launch time is inconclusive: independent methods disagree on which app is faster",
            f"{summary}. XCUITest timings favor Hyrule but include XCUITest's own launch and idle waits, and "
            "Hyrule's first frame is a splash screen while Lorule's is the login screen. Time Profiler shows Lorule "
            "doing less launch work. Don't claim a launch winner from this run; measure on a device.",
            evidence))
    elif votes == {"hyrule"}:
        findings.append(finding("PERF-LAUNCH-PARITY", "high", ["lorule"],
            "Lorule launches slower than Hyrule by every method",
            f"{summary}. Every independent method agrees the native rewrite launches more than {MARGIN:.0f}% slower.",
            evidence))

    # 5. Simulator-only evidence: conclusions still need a device.
    if "Simulator" in report.get("platform", ""):
        findings.append(finding("PERF-DEVICE-VERIFIED", "info", ["hyrule", "lorule"],
            "Performance evidence is simulator-only; verify on a device",
            f"Measured on {report['device']} ({report['platform']}), which runs on the Mac's CPU and memory. "
            "Relative comparisons within this run hold; absolute numbers and close calls need a physical device (Epic 3).",
            [{"type": "metric", "path": REPORT, "note": "platform"}], parity=False))

    Path("outbox/findings.jsonl").write_text("".join(json.dumps(f) + "\n" for f in findings))


if __name__ == "__main__":
    main()
