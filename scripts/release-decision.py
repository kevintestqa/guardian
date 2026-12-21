#!/usr/bin/env python3
"""Decide GO or NO-GO for a release from a gate run's evidence, and write RELEASE-DECISION.md (Epic 4).

Usage: scripts/release-decision.py <evidence-dir> [--out PATH] [--bugs PATH]

<evidence-dir> is what scripts/mirror-export.sh wrote right after a full gate run (mirror-report*.json and
gate-run.json). Exit 0 = GO, 1 = NO-GO. The document goes to <evidence-dir>/RELEASE-DECISION.md.
--bugs reads another bug ledger instead of BUGS.md; only the mutation check uses it.

Fail-closed: a check that is missing, can't be read, or ran on a different tree counts as failed. Every
blocking check names the decision that made it blocking. There is no override flag; to change a verdict,
fix the cause and run the gate again. AI may explain a failure (Lens of Truth) but never edits this file's
verdict.
"""
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fingerprint  # noqa: E402

# (report file, variant, decision, what it is, contract file whose checkpoints it must cover)
MIRROR_RUNS = [
    ("mirror-report.json", "standard", "D6", "Standard journey", "checkpoints"),
    ("mirror-report-largest-text.json", "largest-text", "D8", "Largest accessibility text size", "checkpoints"),
    ("mirror-report-boundaries.json", "boundaries", "D11", "Boundary values", "boundaries"),
    ("mirror-report-locales.json", "locales", "D13", "Locale rows", "locales"),
    ("mirror-report-pseudo.json", "pseudo", "D16", "Pseudo-language (en-XA)", "checkpoints"),
]
BLOCKING_SEVERITIES = {"critical", "high"}  # D15


def expected_checkpoints(kind):
    contract = json.loads((ROOT / f"contract/{kind}.json").read_text())
    if kind == "checkpoints":
        return len(contract["checkpoints"])
    if kind == "boundaries":
        return len(contract["rows"]) + len(contract["cashEdgePurchase"]["checkpoints"])
    return sum(len(loc["rows"]) for loc in contract["locales"])


def check_tree(evidence):
    """The evidence must come from exactly the tree being released, and that tree must be committed."""
    run_file = evidence / "gate-run.json"
    if not run_file.exists():
        return False, "No gate-run.json: this evidence predates fingerprinting or wasn't exported by mirror-export.sh, so what it tested can't be proven"
    run = json.loads(run_file.read_text())
    now, files = fingerprint.fingerprint()
    if run["fingerprint"] != now:
        return False, f"Tested tree `{run['fingerprint'][:12]}` ≠ release tree `{now[:12]}`: something in {', '.join(fingerprint.INPUTS)} changed after the gate ran"
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", *fingerprint.INPUTS],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        return False, f"Tested tree matches, but it isn't committed ({len(dirty.splitlines())} changed path(s)): a release ships from a commit"
    return True, f"Fingerprint `{now[:12]}` ({files} files) matches the gate run, and the tree is committed"


def check_builds(evidence):
    """Both apps must have been tested as Release builds, as they ship (D17, H-16)."""
    run_file = evidence / "gate-run.json"
    builds = json.loads(run_file.read_text()).get("builds") if run_file.exists() else None
    if not builds:
        return False, "gate-run.json doesn't say which builds were tested (exported before D17), so it can't show they were Release builds"
    wrong = {app: kind for app, kind in sorted(builds.items()) if kind != "Release"}
    if wrong or set(builds) != {"hyrule", "lorule"}:
        return False, f"Tested builds {builds}: both apps must be tested as Release builds"
    return True, "Hyrule and Lorule were both tested as Release builds"


def check_mirror(evidence, filename, variant, kind):
    path = evidence / filename
    if not path.exists():
        return False, "Report missing: the test didn't run or wasn't exported", None
    try:
        report = json.loads(path.read_text())
        summary = report["summary"]
    except (ValueError, KeyError) as e:
        return False, f"Report unreadable ({e})", None
    problems = []
    if report.get("variant", "standard") != variant:
        problems.append(f"variant is {report.get('variant')!r}, expected {variant!r}")
    want = expected_checkpoints(kind)
    if summary["checkpoints"] != want:
        problems.append(f"{summary['checkpoints']} checkpoints, the contract has {want}")
    if summary["specViolations"] or summary["parityDiffs"]:
        problems.append(f"{summary['specViolations']} spec violation(s), {summary['parityDiffs']} parity diff(s)")
    unreachable = [i for notes in report.get("interruptions", {}).values() for i in notes if i.startswith("Unreachable")]
    if unreachable:
        problems.append(f"{len(unreachable)} element(s) unreachable")
    detail = f"{summary['checkpoints']} checkpoints · {summary['specViolations']} spec violations · {summary['parityDiffs']} parity diffs"
    return not problems, ("; ".join(problems) if problems else detail), report


def check_script(*cmd):
    result = subprocess.run([str(ROOT / cmd[0]), *cmd[1:]], capture_output=True, text=True)
    last = (result.stdout.strip().splitlines() or [result.stderr.strip() or "no output"])[-1]
    return result.returncode == 0, last


def app_bugs(ledger):
    """Rows of the app-bug table in the ledger (BUGS.md): (id, title, severity, status)."""
    rows = []
    for line in ledger.read_text().splitlines():
        if line.startswith("| B-"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            severity = (cells[3].lower().split() or ["unknown"])[0]  # "high (confirmed)" is high
            rows.append((cells[0], cells[1], severity, cells[6]))
    return rows


def short(text, n=90):
    text = re.sub(r"\*\*|`", "", text)
    return text if len(text) <= n else text[: n - 1] + "…"


def meta_from_md(evidence, name):
    md = evidence / "mirror-report.md"
    if md.exists():
        m = re.search(rf"^\| {re.escape(name)} \| (.*) \|$", md.read_text(), re.M)
        if m:
            return m.group(1)
    return "unknown"


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    evidence = Path(argv[0]).resolve()
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else evidence / "RELEASE-DECISION.md"
    rel = lambda p: os.path.relpath(p, out.parent.resolve())  # links work wherever the document is written

    blocking = []  # (ok, decision, check, detail, link)
    ok, detail = check_tree(evidence)
    blocking.append((ok, "Epic 4", "Evidence is from the tree being released", detail, rel(evidence / "gate-run.json")))
    ok, detail = check_builds(evidence)
    blocking.append((ok, "D17", "Both apps tested as Release builds", detail, rel(evidence / "gate-run.json")))
    devices = set()
    for filename, variant, decision, label, kind in MIRROR_RUNS:
        ok, detail, report = check_mirror(evidence, filename, variant, kind)
        if report:
            devices.add(report.get("device", "?"))
        blocking.append((ok, decision, f"Mirror of Twilight: {label}", detail, rel(evidence / filename.replace(".json", ".md"))))
    ok, detail = check_script("scripts/strings-check.py")
    blocking.append((ok, "D14", "String drift between the apps", detail, None))
    ok, detail = check_script("scripts/boundaries-check.py")
    blocking.append((ok, "D11, D13", "Boundary and locale tables match the spec", detail, None))
    bugs = app_bugs(Path(argv[argv.index("--bugs") + 1]) if "--bugs" in argv else ROOT / "BUGS.md")
    severe = [b for b in bugs if "🔴" in b[3] and b[2] in BLOCKING_SEVERITIES]
    blocking.append((not severe, "D15", "No open critical or high bug",
                     "; ".join(f"{b[0]} ({b[2]}): {short(b[1], 60)}" for b in severe) or
                     f"{sum('🔴' in b[3] for b in bugs)} open bug(s), none critical or high", None))
    if len(devices) > 1:
        blocking.append((False, "Epic 4", "One device for the whole run", f"Reports come from {sorted(devices)}", None))

    go = all(b[0] for b in blocking)
    advisory = [b for b in bugs if ("🔴" in b[3] and b not in severe) or "🔍" in b[3]]
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

    lines = [
        "# Release decision", "",
        f"## {'🟢 GO' if go else '🔴 NO-GO'}", "",
        "| | |", "|---|---|",
        f"| Decided | {now}, by `scripts/release-decision.py` (generated; don't edit) |",
        f"| Commit | `{head}` |",
        f"| Hyrule (RN) / Lorule (SwiftUI) | {meta_from_md(evidence, 'Hyrule (RN) version')} / {meta_from_md(evidence, 'Lorule (SwiftUI) version')} |",
        f"| Device | {', '.join(sorted(devices)) or 'unknown'} |",
        f"| Evidence | `{evidence.relative_to(ROOT) if evidence.is_relative_to(ROOT) else evidence}` |", "",
        "## Blocking checks", "",
        "Every row must pass. A missing or unreadable result fails (fail-closed).", "",
        "| | Check | Decision | Result |", "|---|---|---|---|",
    ]
    for ok, decision, check, detail, link in blocking:
        name = f"[{check}]({link})" if link else check
        lines.append(f"| {'✅' if ok else '❌'} | {name} | {decision} | {detail} |")
    lines += ["", "## Advisory (doesn't decide)", ""]
    if advisory:
        lines += ["Open medium/low bugs and bugs still being verified (D15 blocks only open critical and high):", "",
                  "| Bug | Severity | Status | Summary |", "|---|---|---|---|"]
        lines += [f"| {b[0]} | {b[2]} | {short(b[3], 30)} | {short(b[1])} |" for b in advisory]
    else:
        lines.append("No open medium/low bugs and none awaiting verification.")
    lines += ["", "The Sages (Saria, Rauru) and the accessibility capture are advisory by design (D7) and are not read here.", ""]
    if go:
        lines += ["## Owner sign-off", "",
                  "Every blocking check passed. The release still needs the owner's approval:", "",
                  "- [ ] Approved by: ____________  Date: ____________", ""]
    else:
        failed = [b for b in blocking if not b[0]]
        lines += ["## Why it's blocked", ""] + [f"- **{b[2]}** ({b[1]}): {b[3]}" for b in failed] + [
            "", "There is no override. Fix the cause, run the full gate, export, and generate this again.", ""]
    out.write_text("\n".join(lines))
    print(f"{'GO' if go else 'NO-GO'}: {sum(b[0] for b in blocking)}/{len(blocking)} blocking checks passed → {out}")
    sys.exit(0 if go else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
