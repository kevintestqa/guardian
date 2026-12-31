#!/usr/bin/env python3
"""Check a CI gate run's evidence (LRL-48) and gather it into one folder, as a local gate run writes it.

Usage: scripts/ci-merge-evidence.py <parts-dir> <out-dir>

<parts-dir> is either the evidence folder of a one-job run (gate.yml), or holds one `evidence-<test>/`
folder per gate test, each with the `evidence/` that mirror-export.sh wrote on that test's runner
(gate-parallel.yml). <out-dir> may be the same folder as a one-job <parts-dir>. Prints a Markdown
summary (for the job summary) and exits 1 when a test's export is missing, has a finding, has the wrong
checkpoint count, tested a Debug build, or tested a different tree than the other tests or this checkout.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Gate test -> its report, and the checkpoint count a full run has (RUNBOOK section 3).
GATE = {
    "testFullJourney": ("mirror-report.json", 11),
    "testFullJourneyLargestText": ("mirror-report-largest-text.json", 11),
    "testFullJourneyPseudo": ("mirror-report-pseudo.json", 11),
    "testBoundaries": ("mirror-report-boundaries.json", 27),
    "testLocales": ("mirror-report-locales.json", 27),
}


def main(parts, out):
    problems, rows, runs = [], [], []
    (out / "screenshots").mkdir(parents=True, exist_ok=True)
    for test, (report, checkpoints) in GATE.items():
        src = parts / f"evidence-{test}" / "evidence"
        if not src.is_dir():
            src = parts
        if not (src / report).is_file():
            problems.append(f"{test}: no {report} (the test or its export didn't run)")
            rows.append(f"| {test} | — | — | — | ❌ |")
            continue
        summary = json.loads((src / report).read_text())["summary"]
        ok = summary == {"checkpoints": checkpoints, "parityDiffs": 0, "specViolations": 0}
        if not ok:
            problems.append(f"{test}: {summary}, expected {checkpoints} checkpoints and no findings")
        rows.append(f"| {test} | {summary['checkpoints']} | {summary['specViolations']} | {summary['parityDiffs']} | "
                    f"{'✅' if ok else '❌'} |")
        if src.resolve() != out.resolve():
            for f in (report, report.replace(".json", ".md")):
                shutil.copy(src / f, out / f)
            for png in (src / "screenshots").glob("*.png"):
                shutil.copy(png, out / "screenshots" / png.name)
        runs.append((test, json.loads((src / "gate-run.json").read_text())))

    local = json.loads(subprocess.run([sys.executable, str(ROOT / "scripts/fingerprint.py"), "--json"],
                                      capture_output=True, text=True, check=True).stdout)["fingerprint"]
    for test, run in runs:
        if run["fingerprint"] != local:
            problems.append(f"{test}: tested tree {run['fingerprint'][:16]}, this checkout is {local[:16]}")
        if run["builds"] != {"hyrule": "Release", "lorule": "Release"}:
            problems.append(f"{test}: tested {run['builds']}, both must be Release (D17)")
    if runs and parts.resolve() != out.resolve():
        # One record for the folder, as a local export writes it; exportedAt is the last test's.
        merged = max((run for _, run in runs), key=lambda r: r["exportedAt"])
        (out / "gate-run.json").write_text(json.dumps(merged, indent=2) + "\n")

    print("## Release gate (LRL-48)\n")
    print("| Test | Checkpoints | Spec violations | Parity diffs | |")
    print("|---|---|---|---|---|")
    print("\n".join(rows))
    print(f"\nTested-tree fingerprint `{local[:16]}`.\n")
    if problems:
        print("### ❌ Not a clean gate run\n")
        print("\n".join(f"- {p}" for p in problems))
        return 1
    print("### ✅ 5 of 5 gate tests passed with no findings")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
