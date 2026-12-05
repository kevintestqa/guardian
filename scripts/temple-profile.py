#!/usr/bin/env python3
"""Profile each app's launch with Instruments' Time Profiler and summarize the CPU work (LRL-26).

A second, independent view of launch: XCUITest timings include XCUITest's own overhead, while this counts
the work the app process itself does. Writes perf-profile.json next to perf-report.json.
Usage: scripts/temple-profile.py <evidence/dir> [runs per app, default 3]

Simulator-only so far (simctl), and D9 allows physical devices only, so this refuses to run until it's ported
to devices (devicectl + xctrace --device), planned with the device farm (Epic 3).
"""
import collections
import json
import statistics
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

SIM = "booted"
APPS = {"hyrule": ("com.lorule.hyrule", "Hyrule"), "lorule": ("com.lorule.native", "Lorule")}
WINDOW_S = 5  # record this long after launch; both apps are idle well before


def run(*cmd: str) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def profile_once(bundle: str, process: str, workdir: Path) -> dict:
    """One launch under Time Profiler. Samples are ~1 ms each, so a sample count ≈ CPU milliseconds."""
    container = run("xcrun", "simctl", "get_app_container", SIM, bundle).strip()
    subprocess.run(["xcrun", "simctl", "terminate", SIM, bundle], capture_output=True)
    trace = workdir / f"{process}.trace"
    subprocess.run(["rm", "-rf", str(trace)], check=True)
    run("xcrun", "xctrace", "record", "--template", "Time Profiler", "--device", device_id(),
        "--time-limit", f"{WINDOW_S}s", "--output", str(trace), "--launch", "--", container)
    xml = run("xcrun", "xctrace", "export", "--input", str(trace), "--xpath",
              '/trace-toc/run[@number="1"]/data/table[@schema="time-profile"]')
    subprocess.run(["xcrun", "simctl", "terminate", SIM, bundle], capture_output=True)

    root = ET.fromstring(xml)
    ids = {e.get("id"): e for e in root.iter() if e.get("id")}
    res = lambda e: ids.get(e.get("ref"), e) if e.get("ref") is not None else e
    times, threads, main, dyld = [], collections.Counter(), 0, 0
    for row in root.iter("row"):
        cells = {c.tag: res(c) for c in row}
        proc = cells.get("process")
        if proc is None or process not in proc.get("fmt", ""):
            continue
        times.append(int(cells["sample-time"].text) / 1e6)
        thread = cells.get("thread").get("fmt", "") if cells.get("thread") is not None else ""
        kind = ("main" if "Main Thread" in thread else
                "javascript" if "JavaScript" in thread else "other")
        threads[kind] += 1
        if kind == "main":
            main += 1
            stack = cells.get("tagged-backtrace")
            if stack is not None and any("dyld4::prepare" in res(f).get("name", "") for f in stack.iter("frame")):
                dyld += 1
    return {"cpu_ms": len(times), "main_thread_ms": main, "library_loading_ms": dyld,
            "javascript_thread_ms": threads["javascript"], "busy_span_ms": round(max(times) - min(times))}


def device_id() -> str:
    for runtime in json.loads(run("xcrun", "simctl", "list", "devices", "booted", "-j"))["devices"].values():
        for d in runtime:
            if d["state"] == "Booted":
                return d["udid"]
    sys.exit("no booted simulator")


def main(out: str, runs: int = 3) -> None:
    sys.exit("D9: Rauru reads physical-device evidence only; this profiler still targets the simulator (port pending)")
    result = {"kind": "temple-of-time-profile", "runsPerApp": runs, "tool": "Instruments Time Profiler (xctrace)",
              "meaning": {
                  "cpu_ms": "CPU samples in the app process during launch (~1 ms each): how much work launch costs",
                  "main_thread_ms": "of which on the main thread (blocks the UI)",
                  "library_loading_ms": "of which loading libraries (dyld) on the main thread",
                  "javascript_thread_ms": "React Native's JavaScript thread (Hyrule only)",
                  "busy_span_ms": "first to last CPU sample: roughly when launch work stops, not when the screen is usable"},
              "apps": {}}
    with tempfile.TemporaryDirectory() as tmp:
        for app, (bundle, process) in APPS.items():
            samples = [profile_once(bundle, process, Path(tmp)) for _ in range(runs)]
            result["apps"][app] = {key: {"samples": [s[key] for s in samples],
                                         "mean": round(statistics.fmean(s[key] for s in samples))}
                                   for key in samples[0]}
            print(app, {k: v["mean"] for k, v in result["apps"][app].items()})
    Path(out, "perf-profile.json").write_text(json.dumps(result, indent=2))
    print(f"Wrote {out}/perf-profile.json")


if __name__ == "__main__":
    main(sys.argv[1], *(int(a) for a in sys.argv[2:3]))
