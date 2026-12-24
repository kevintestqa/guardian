#!/usr/bin/env python3
"""Collect Impa's security evidence from the simulator after the ImpaCapture test (LRL-13).

Usage: scripts/impa-capture.py <evidence-dir> --since "YYYY-MM-DD HH:MM:SS" [--sim <udid>]

Run right after `TEST_RUNNER_MIRROR_SECURITY=1 xcodebuild test ... -only-testing:MirrorOfTwilight/ImpaCapture`,
with --since set to just before the test started. Writes <evidence-dir>/security/:
  security-report.json   what each check found, per app
  snapshots/<app>.png    the app-switcher snapshot iOS saved, decoded from .ktx
  logs/<app>.txt         device-log lines that contain a sensitive value (all lines are scanned)
  logs/<app>-distinct.txt  each distinct message from the app's process (XCTest agent excluded), with its count,
                         for Impa's AI layer: timestamps, thread IDs and memory addresses removed, digits kept
  accepted-risks.json    a copy of contract/accepted-risks.json, so Impa reads it from the bundle (D7)

Deterministic: it only reports where known sensitive values (from the contract) appear. Judging them is Impa's job.
"""
import argparse
import json
import plistlib
import re
import shutil
from collections import Counter
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fingerprint  # noqa: E402
APPS = {"hyrule": ("com.lorule.hyrule", "Hyrule"), "lorule": ("com.lorule.native", "Lorule")}
# The UI-test agent runs inside each app during automation and logs every accessibility label it reads (H-14).
# Those lines don't exist in production, so they're excluded from the scan, and counted so the exclusion shows.
HARNESS_SUBSYSTEM = "[com.apple.dt.xctest"
REFERENCE_SIM = "CE1C4A4C-DD81-4B32-A93F-DD01550E1E85"  # iPhone 17 Pro, iOS 26.5 (RUNBOOK)
# High-confidence secret shapes only; noisy generic patterns are left to Impa's judgment layer.
# ImpaCapture types the email in a different case in each app (sign-in ignores case, SPEC.md), so a typed email
# found in the device-wide keyboard cache can be traced to the app it was typed in.
TYPED_EMAIL = {"hyrule": "link@hyrule.test", "lorule": "Link@Hyrule.test"}
# "2026-12-20 17:50:09.058 Df Hyrule[17452:530365] " in `log show --style compact`
LOG_PREFIX = re.compile(r"^\S+ \S+ +\w+ +\w+\[[0-9a-f:]+\] ")
# A UIKit text field's description, as iOS accessibility logs it for the focused field (B-21, LRL-44):
# "text = 'w...a' (length = 8)" or "text = 'w'". The values are truncated, so the literal-value scan misses them.
FIELD_TEXT = re.compile(r"text = '[^']+'.*?placeholder = ([^;>]+)")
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
        "email": sorted({fixtures["user"]["email"], *TYPED_EMAIL.values()}),
        "balance": [total, total.lstrip("$"), total.lstrip("$").replace(",", ""), cash, cash.lstrip("$")]
                   + [v for k, v in fresh.items() if k.startswith("asset_value_")],  # each holding's value
    }


def credential_placeholders():
    """The login fields' placeholders (both apps share these strings, D14), to tell credential fields from others."""
    strings = json.loads((ROOT / "apps/hyrule/src/i18n/en.json").read_text())
    return {strings["login.email"], strings["login.password"]}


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
        # Typed text from a credential field, even partial: truncated values never match the literal scan (B-21).
        hits["credential-field-text"] = [line for line in mine if (m := FIELD_TEXT.search(line))
                                         and m.group(1).strip() in credential_placeholders()]
        hits = {k: v for k, v in hits.items() if v}
        distinct = Counter(re.sub(r"0x[0-9a-f]+", "0x…", LOG_PREFIX.sub("", line)) for line in mine)
        (out / "logs" / f"{app}-distinct.txt").write_text(
            "".join(f"{n:>5} {message}\n" for message, n in sorted(distinct.items(), key=lambda kv: kv[0])))
        (out / "logs" / f"{app}.txt").write_text("".join(f"[{k}] {line}\n" for k, lines in hits.items() for line in lines))
        result[app] = {"lines_scanned": len(mine), "harness_lines_excluded": len(everything) - len(mine),
                       "leaks": {k: len(v) for k, v in hits.items()},
                       "path": f"logs/{app}.txt",
                       "distinct_path": f"logs/{app}-distinct.txt", "distinct_messages": len(distinct)}
    return result


def find(blob, values):
    """The values that occur in blob, as UTF-8 or UTF-16 (how Foundation stores some strings)."""
    return sorted({v for v in values for enc in ("utf-8", "utf-16-le") if v.encode(enc) in blob})


def data_at_rest(sim, bundle_id):
    """Every file the app wrote to its data container, except the app-switcher snapshot (its own check)."""
    data = Path(sh("xcrun", "simctl", "get_app_container", sim, bundle_id, "data"))
    files = [p for p in sorted(data.rglob("*")) if p.is_file() and "SplashBoard" not in p.parts]
    found = []
    for path in files:
        blob = path.read_bytes()
        for kind, values in sensitive_values().items():
            for v in find(blob, values):
                found.append({"file": str(path.relative_to(data)), "kind": kind, "value": v})
    return {"files_scanned": len(files), "files": [str(p.relative_to(data)) for p in files], "matches": found}


def keyboard_cache(sim):
    """The device-wide store of words the keyboard learned. Typed credentials must never end up in it."""
    root = Path.home() / f"Library/Developer/CoreSimulator/Devices/{sim}/data/Library/Keyboard"
    files = [p for p in sorted(root.rglob("*")) if p.is_file()] if root.exists() else []
    typed = {"email": list(TYPED_EMAIL.values()), "password": sensitive_values()["password"],
             "typed-wrong-password": sensitive_values()["typed-wrong-password"]}
    found = []
    for path in files:
        blob = path.read_bytes()
        lowered = blob.lower()
        for kind, values in typed.items():
            exact = find(blob, values)
            for v in exact:
                app = next((a for a, e in TYPED_EMAIL.items() if e == v), None) if kind == "email" else None
                found.append({"file": str(path.relative_to(root)), "kind": kind, "value": v, "app": app})
            # The keyboard may store words lowercased, losing which app they came from.
            for v in find(lowered, sorted({x.lower() for x in values})):
                if not any(m["value"].lower() == v for m in found if m["file"] == str(path.relative_to(root))):
                    found.append({"file": str(path.relative_to(root)), "kind": kind, "value": v, "app": None})
    return {"files_scanned": len(files), "matches": found}


def pasteboard(sim):
    """What's on the simulator pasteboard after the journey. Only matches are kept, never the contents: the
    simulator can sync its pasteboard with the Mac's, which may hold anything."""
    text = subprocess.run(["xcrun", "simctl", "pbpaste", sim], capture_output=True, text=True).stdout
    return {"chars": len(text),
            "matches": [{"kind": kind, "value": v} for kind, values in sensitive_values().items()
                        for v in values if v in text]}


def build(sim, bundle_id):
    """Release or Debug (D17): an Xcode Debug build ships a <name>.debug.dylib next to the binary."""
    app_dir = Path(sh("xcrun", "simctl", "get_app_container", sim, bundle_id, "app"))
    return "Debug" if any(app_dir.glob("*.debug.dylib")) else "Release"


def transport_security(sim, bundle_id):
    """App Transport Security exceptions declared in the installed Info.plist."""
    app_dir = Path(sh("xcrun", "simctl", "get_app_container", sim, bundle_id, "app"))
    ats = plistlib.loads((app_dir / "Info.plist").read_bytes()).get("NSAppTransportSecurity", {})
    risky = {k: v for k, v in ats.items() if v is True and k.startswith("NSAllows")}
    domains = {d: {k: v for k, v in rules.items() if v is True and "Insecure" in k}
               for d, rules in ats.get("NSExceptionDomains", {}).items()}
    return {"declared": ats, "exceptions": risky, "insecure_domains": {d: r for d, r in domains.items() if r}}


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
              "sensitive_values": sensitive_values(),
              # What was captured, so the release decision (D18) can refuse a capture from another tree or a Debug build
              "fingerprint": fingerprint.fingerprint()[0],
              "builds": {app: build(a.sim, bundle_id) for app, (bundle_id, _) in APPS.items()},
              "snapshot": {}, "bundle": {}, "data_at_rest": {}, "ats": {}}
    for app, (bundle_id, _) in APPS.items():
        report["snapshot"][app] = snapshot(a.sim, bundle_id, app, out)
        report["bundle"][app] = bundle_scan(a.sim, bundle_id)
        report["data_at_rest"][app] = data_at_rest(a.sim, bundle_id)
        report["ats"][app] = transport_security(a.sim, bundle_id)
    report["keyboard_cache"] = keyboard_cache(a.sim)
    report["pasteboard"] = pasteboard(a.sim)
    report["logs"] = logs(a.sim, a.since, out)
    (out / "security-report.json").write_text(json.dumps(report, indent=2))
    for app in APPS:
        s, b, l = report["snapshot"][app], report["bundle"][app], report["logs"][app]
        print(f"{app}: snapshot shows {s['shows'] or 'nothing sensitive'} · bundle matches "
              f"{sorted({m['kind'] for m in b['matches']}) or 'none'} in {b['files_scanned']} files · "
              f"log leaks {l['leaks'] or 'none'} in {l['lines_scanned']} lines "
              f"({l['harness_lines_excluded']} XCTest-agent lines excluded) · data at rest "
              f"{sorted({m['kind'] for m in report['data_at_rest'][app]['matches']}) or 'clean'} · ATS exceptions "
              f"{sorted(report['ats'][app]['exceptions']) or 'none'}")
    k, pb = report["keyboard_cache"], report["pasteboard"]
    print(f"keyboard cache: {[(m['kind'], m['app']) for m in k['matches']] or 'clean'} in {k['files_scanned']} files · "
          f"pasteboard: {sorted({m['kind'] for m in pb['matches']}) or 'nothing sensitive'}")


if __name__ == "__main__":
    main()
