#!/usr/bin/env python3
"""Export Temple of Time performance metrics from an .xcresult into evidence/ (LRL-26).

Writes perf-report.json (every raw sample, per app and metric, plus metadata) and a readable perf-report.md.
Usage: scripts/temple-export.py <path/to/Temple.xcresult> <evidence/dir>
"""
import json
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SIM = "booted"
BUNDLES = {"hyrule": "com.lorule.hyrule", "lorule": "com.lorule.native"}
# XCTest metric identifier (suffix) -> our name. Memory identifiers embed the bundle ID, so match on the ending.
METRICS = {
    "ApplicationFirstFramePresentationResponsive.duration": ("launch_os_first_frame", "s",
        "OS launch metric: process start to first frame. Hyrule's first frame is its splash screen; Lorule's is the login screen."),
    "XCTMetric_Clock.time.monotonic": ("launch_to_login_screen", "s",
        "launch() until Sign in exists, as XCUITest sees it. Includes XCUITest's own launch and idle waits."),
    ".physical_peak": ("memory_peak", "kB", "Peak physical memory from the login screen to the settled portfolio."),
    ".physical": ("memory_end", "kB", "Physical memory at the end of the same interval."),
}


def run(*cmd: str) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def build_config(app: str) -> dict:
    """How we know each app was measured as a Release build (a Debug build would void the comparison)."""
    container = Path(run("xcrun", "simctl", "get_app_container", SIM, BUNDLES[app]).strip())
    if app == "hyrule":
        ok = (container / "main.jsbundle").is_file()
        return {"configuration": "Release" if ok else "unknown",
                "verifiedBy": "main.jsbundle embedded (Debug builds load JS from the dev server instead)"}
    debug_dylib = any(container.glob("*.debug.dylib"))
    return {"configuration": "Release" if not debug_dylib else "Debug",
            "verifiedBy": "TempleOfTime scheme tests in Release; no *.debug.dylib in the installed app"}


def summarize(values: list[float]) -> dict:
    mean = statistics.fmean(values)
    rsd = statistics.stdev(values) / mean * 100 if len(values) > 1 and mean else 0.0
    return {"samples": values, "mean": round(mean, 4), "min": min(values), "max": max(values), "rsdPercent": round(rsd, 2)}


def main(result: str, out: str) -> None:
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    tests = json.loads(run("xcrun", "xcresulttool", "get", "test-results", "metrics", "--path", result))
    summary = json.loads(run("xcrun", "xcresulttool", "get", "test-results", "summary", "--path", result))
    device = summary["devicesAndConfigurations"][0]["device"]

    apps: dict[str, dict] = {"hyrule": {}, "lorule": {}}
    for test in tests:
        app = "hyrule" if test["testIdentifier"].endswith("Hyrule()") else "lorule"
        for metric in test["testRuns"][0]["metrics"]:
            for suffix, (name, unit, meaning) in METRICS.items():
                if metric["identifier"].endswith(suffix):
                    apps[app][name] = {"unit": unit, "meaning": meaning, **summarize(metric["measurements"])}
                    break

    commit = run("git", "rev-parse", "--short", "HEAD").strip()
    dirty = bool(run("git", "status", "--porcelain").strip())
    report = {
        "kind": "temple-of-time",
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "device": f"{device['deviceName']} / iOS {device['osVersion']}",
        "platform": device["platform"],
        "commit": commit + (" (uncommitted changes)" if dirty else ""),
        "builds": {app: build_config(app) for app in apps},
        "caveat": "Simulator on the Mac's CPU: compare apps within this run only; absolute numbers don't match a phone.",
        "apps": apps,
    }
    (out_dir / "perf-report.json").write_text(json.dumps(report, indent=2))

    lines = ["# Temple of Time: performance evidence", "",
             f"| | |\n|---|---|\n| Device | {report['device']} ({report['platform']}) |\n| Commit | {report['commit']} |"
             f"\n| Builds | Hyrule {report['builds']['hyrule']['configuration']}, Lorule {report['builds']['lorule']['configuration']} |",
             "", f"**Caveat:** {report['caveat']}", "",
             "| Metric | Hyrule (RN) | Lorule (SwiftUI) | Lorule vs Hyrule | Noise (RSD) |", "|---|---|---|---|---|"]
    for name, unit, _ in [v for v in METRICS.values()]:
        h, l = apps["hyrule"].get(name), apps["lorule"].get(name)
        if not h or not l:
            continue
        diff = (l["mean"] - h["mean"]) / h["mean"] * 100
        fmt = (lambda m: f"{m:.3f} {unit}") if unit == "s" else (lambda m: f"{m / 1024:.1f} MB")
        lines.append(f"| `{name}` | {fmt(h['mean'])} | {fmt(l['mean'])} | {diff:+.1f}% | {h['rsdPercent']}% / {l['rsdPercent']}% |")
    lines += ["", "What each metric means:", ""]
    lines += [f"- `{name}`: {meaning}" for name, _, meaning in METRICS.values()]
    (out_dir / "perf-report.md").write_text("\n".join(lines) + "\n")
    print(f"Wrote {out_dir}/perf-report.json and perf-report.md")


if __name__ == "__main__":
    main(*sys.argv[1:3])
