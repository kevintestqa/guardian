#!/usr/bin/env python3
"""Collect Impa's security evidence from the simulator after the ImpaCapture test (LRL-13).

Usage: scripts/impa-capture.py <evidence-dir> --since "YYYY-MM-DD HH:MM:SS" [--sim <udid>]

Run right after `TEST_RUNNER_MIRROR_SECURITY=1 xcodebuild test ... -only-testing:MirrorOfTwilight/ImpaCapture`,
with --since set to just before the test started. Writes <evidence-dir>/security/:
  security-report.json   what each check found, per app
  snapshots/<app>.png    the app-switcher snapshot iOS saved, decoded from .ktx
  logs/<app>.txt         device-log lines that contain a sensitive value (all lines are scanned)
  accepted-risks.json    a copy of contract/accepted-risks.json, so Impa reads it from the bundle (D7)

Deterministic: it only reports where known sensitive values (from the contract) appear. Judging them is Impa's job.
"""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS = {"hyrule": ("com.lorule.hyrule", "Hyrule"), "lorule": ("com.lorule.native", "Lorule")}
# The UI-test agent runs inside each app during automation and logs every accessibility label it reads (H-14).
# Those lines don't exist in production, so they're excluded from the scan, and counted so the exclusion shows.
HARNESS_SUBSYSTEM = "[com.apple.dt.xctest"
REFERENCE_SIM = "CE1C4A4C-DD81-4B32-A93F-DD01550E1E85"  # iPhone 17 Pro, iOS 26.5 (RUNBOOK)
# High-confidence secret shapes only; noisy generic patterns are left to Impa's judgment layer.
SECRET_PATTERNS = {"aws-access-key": rb"AKIA[0-9A-Z]{16}", "private-key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----"}


def sensitive_values():
    """What must never leak, from the contract: credentials and the demo portfolio's money."""
    fixtures = json.loads((ROOT / "contract/fixtures.json").read_text())
    fresh = next(c for c in json.loads((ROOT / "contract/checkpoints.json").read_text())["checkpoints"]
                 if c["name"] == "portfolio_fresh")["expect"]
    total = fresh["portfolio_total_text"]                      # "$3,112.05"
    cash = fresh["portfolio_cash_text"].split()[-1]            # "$2,500.00"
    return {
        "password": [fixtures["user"]["password"]],
        "typed-wrong-password": ["wrong-password"],
        "email": [fixtures["user"]["email"]],
        "balance": [total, total.lstrip("$"), total.lstrip("$").replace(",", ""), cash, cash.lstrip("$")]
                   + [v for k, v in fresh.items() if k.startswith("asset_value_")],  # each holding's value
    }


def sh(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()


def snapshot(sim, bundle_id, app, out):
    data = Path(sh("xcrun", "simctl", "get_app_container", sim, bundle_id, "data"))
    ktx = [p for p in (data / "Library/SplashBoard/Snapshots").rglob("*.ktx") if "downscaled" not in p.parts]
    if not ktx:
        return {"found": False, "lines": [], "shows": []}
    latest = max(ktx, key=lambda p: p.stat().st_mtime)
    png = out / "snapshots" / f"{app}.png"
    lines = json.loads(sh("swift", str(ROOT / "scripts/tools/snapshot-text.swift"), str(latest), str(png)))
    shows = sorted({kind for kind, values in sensitive_values().items()
                    for v in values for line in lines if v in line})
    return {"found": True, "path": f"snapshots/{app}.png", "lines": lines, "shows": shows}


def logs(sim, since, out):
    log = sh("xcrun", "simctl", "spawn", sim, "log", "show", "--start", since, "--info", "--debug", "--style", "compact",
             "--predicate", " OR ".join(f'process == "{p}"' for _, p in APPS.values()))
    result = {}
    for app, (_, process) in APPS.items():
        everything = [line for line in log.splitlines() if f" {process}[" in line or f" {process}:" in line]
        mine = [line for line in everything if HARNESS_SUBSYSTEM not in line]
        hits = {kind: [line for line in mine if any(v in line for v in values)]
                for kind, values in sensitive_values().items()}
        hits = {k: v for k, v in hits.items() if v}
        (out / "logs" / f"{app}.txt").write_text("".join(f"[{k}] {line}\n" for k, lines in hits.items() for line in lines))
        result[app] = {"lines_scanned": len(mine), "harness_lines_excluded": len(everything) - len(mine),
                       "leaks": {k: len(v) for k, v in hits.items()},
                       "path": f"logs/{app}.txt"}
    return result


def bundle_scan(sim, bundle_id):
    app_dir = Path(sh("xcrun", "simctl", "get_app_container", sim, bundle_id, "app"))
    found, scanned = [], 0
    needles = {kind: values for kind, values in sensitive_values().items() if kind in ("password", "email")}
    for path in sorted(p for p in app_dir.rglob("*") if p.is_file()):
        blob, rel = path.read_bytes(), str(path.relative_to(app_dir))
        scanned += 1
        for kind, values in needles.items():
            for v in values:
                for enc in ("utf-8", "utf-16-le"):
                    if v.encode(enc) in blob:
                        found.append({"file": rel, "kind": kind, "value": v, "encoding": enc})
        for kind, pattern in SECRET_PATTERNS.items():
            for m in re.finditer(pattern, blob):
                found.append({"file": rel, "kind": kind, "value": m.group().decode(errors="replace")[:24] + "…"})
    return {"bundle": app_dir.name, "files_scanned": scanned, "matches": found}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("evidence", type=Path)
    p.add_argument("--since", required=True)
    p.add_argument("--sim", default=REFERENCE_SIM)
    a = p.parse_args()
    out = a.evidence / "security"
    shutil.rmtree(out, ignore_errors=True)
    (out / "snapshots").mkdir(parents=True)
    (out / "logs").mkdir()
    shutil.copy(ROOT / "contract/accepted-risks.json", out / "accepted-risks.json")
    report = {"device_sim": a.sim, "since": a.since, "sensitive_kinds": sorted(sensitive_values()),
              "snapshot": {}, "bundle": {}}
    for app, (bundle_id, _) in APPS.items():
        report["snapshot"][app] = snapshot(a.sim, bundle_id, app, out)
        report["bundle"][app] = bundle_scan(a.sim, bundle_id)
    report["logs"] = logs(a.sim, a.since, out)
    (out / "security-report.json").write_text(json.dumps(report, indent=2))
    for app in APPS:
        s, b, l = report["snapshot"][app], report["bundle"][app], report["logs"][app]
        print(f"{app}: snapshot shows {s['shows'] or 'nothing sensitive'} · bundle matches "
              f"{sorted({m['kind'] for m in b['matches']}) or 'none'} in {b['files_scanned']} files · "
              f"log leaks {l['leaks'] or 'none'} in {l['lines_scanned']} lines "
              f"({l['harness_lines_excluded']} XCTest-agent lines excluded)")


if __name__ == "__main__":
    main()
