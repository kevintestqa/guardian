#!/usr/bin/env python3
"""Decide GO or NO-GO for a release from a gate run's evidence, and write RELEASE-DECISION.md (Epic 4).

Usage: scripts/release-decision.py <evidence-dir> [--out PATH] [--bugs PATH] [--lang es]

<evidence-dir> is what scripts/mirror-export.sh wrote right after a full gate run (mirror-report*.json and
gate-run.json). Exit 0 = GO, 1 = NO-GO. The document goes to <evidence-dir>/RELEASE-DECISION.md
(RELEASE-DECISION.<lang>.md with --lang).
--bugs reads another bug ledger instead of BUGS.md; only the mutation check uses it.
--lang writes the document in another language from scripts/i18n/release-decision.<lang>.json. The checks and
the verdict are the same code path in every language. A sentence with no translation stops the script (exit 2)
and writes nothing, so a document is never half translated.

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

# The document's sentences are English templates; tr() swaps in the --lang translation, keyed by the English.
CATALOG, MISSING = {}, set()


def tr(template, **params):
    if CATALOG and template not in CATALOG:
        MISSING.add(template)
    return CATALOG.get(template, template).format(**params)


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
        return False, tr("No gate-run.json: this evidence predates fingerprinting or wasn't exported by mirror-export.sh, so what it tested can't be proven")
    run = json.loads(run_file.read_text())
    now, files = fingerprint.fingerprint()
    if run["fingerprint"] != now:
        return False, tr("Tested tree `{tested}` ≠ release tree `{now}`: something in {inputs} changed after the gate ran",
                         tested=run["fingerprint"][:12], now=now[:12], inputs=", ".join(fingerprint.INPUTS))
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", *fingerprint.INPUTS],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        return False, tr("Tested tree matches, but it isn't committed ({n} changed path(s)): a release ships from a commit",
                         n=len(dirty.splitlines()))
    return True, tr("Fingerprint `{now}` ({files} files) matches the gate run, and the tree is committed", now=now[:12], files=files)


def check_builds(evidence):
    """Both apps must have been tested as Release builds, as they ship (D17, H-16)."""
    run_file = evidence / "gate-run.json"
    builds = json.loads(run_file.read_text()).get("builds") if run_file.exists() else None
    if not builds:
        return False, tr("gate-run.json doesn't say which builds were tested (exported before D17), so it can't show they were Release builds")
    wrong = {app: kind for app, kind in sorted(builds.items()) if kind != "Release"}
    if wrong or set(builds) != {"hyrule", "lorule"}:
        return False, tr("Tested builds {builds}: both apps must be tested as Release builds", builds=builds)
    return True, tr("Hyrule and Lorule were both tested as Release builds")


def check_security(evidence):
    """Impa's deterministic checks (D18): nothing sensitive in the apps' files or on the pasteboard, and no App
    Transport Security exceptions, unless a current accepted risk covers it. The AI layer never decides (D7)."""
    path = evidence / "security/security-report.json"
    if not path.exists():
        return False, tr("No security capture: run ImpaCapture and scripts/impa-capture.py into this evidence folder")
    report = json.loads(path.read_text())
    if report.get("fingerprint") != fingerprint.fingerprint()[0]:
        return False, tr("The security capture is from another tree: capture again after the gate run")
    if report.get("builds") != {"hyrule": "Release", "lorule": "Release"}:
        return False, tr("Security capture builds {builds}: both apps must be Release builds", builds=report.get("builds"))
    today = datetime.date.today().isoformat()
    risks_file = evidence / "security/accepted-risks.json"
    risks = json.loads(risks_file.read_text())["risks"] if risks_file.exists() else []

    def accepted(rule, values):
        return any(r["rule"] == rule and r["review_by"] >= today and set(values) <= set(r["match"]) for r in risks)

    problems = []
    for app in ("hyrule", "lorule"):
        stored = report["data_at_rest"][app]["matches"]
        if stored and not accepted("SEC-DATA-AT-REST", {m["value"] for m in stored}):
            problems.append(tr("{app} stores {kinds} in clear text", app=app.capitalize(),
                               kinds=", ".join(sorted({tr(m["kind"]) for m in stored}))))
        ats = report["ats"][app]
        exceptions = sorted(ats["exceptions"]) + sorted(ats["insecure_domains"])
        if exceptions and not accepted("SEC-ATS", exceptions):
            problems.append(tr("{app} weakens App Transport Security ({exceptions})", app=app.capitalize(),
                               exceptions=", ".join(exceptions)))
    copied = report["pasteboard"]["matches"]
    if copied and not accepted("SEC-PASTEBOARD", {m["value"] for m in copied}):
        problems.append(tr("the pasteboard holds {kinds}", kinds=", ".join(sorted({tr(m["kind"]) for m in copied}))))
    if problems:
        return False, "; ".join(problems)
    return True, tr("Both apps: nothing sensitive in their files or on the pasteboard, no App Transport Security exceptions")


def check_mirror(evidence, filename, variant, kind):
    path = evidence / filename
    if not path.exists():
        return False, tr("Report missing: the test didn't run or wasn't exported"), None
    try:
        report = json.loads(path.read_text())
        summary = report["summary"]
    except (ValueError, KeyError) as e:
        return False, tr("Report unreadable ({error})", error=e), None
    problems = []
    if report.get("variant", "standard") != variant:
        problems.append(tr("variant is {got}, expected {want}", got=repr(report.get("variant")), want=repr(variant)))
    want = expected_checkpoints(kind)
    if summary["checkpoints"] != want:
        problems.append(tr("{got} checkpoints, the contract has {want}", got=summary["checkpoints"], want=want))
    if summary["specViolations"] or summary["parityDiffs"]:
        problems.append(tr("{sv} spec violation(s), {pd} parity diff(s)", sv=summary["specViolations"], pd=summary["parityDiffs"]))
    unreachable = [i for notes in report.get("interruptions", {}).values() for i in notes if i.startswith("Unreachable")]
    if unreachable:
        problems.append(tr("{n} element(s) unreachable", n=len(unreachable)))
    detail = tr("{n} checkpoints · {sv} spec violations · {pd} parity diffs",
                n=summary["checkpoints"], sv=summary["specViolations"], pd=summary["parityDiffs"])
    return not problems, ("; ".join(problems) if problems else detail), report


def check_script(*cmd):
    """Passes the tool's own last line through untranslated: it's the tool's output, quoted."""
    result = subprocess.run([str(ROOT / cmd[0]), *cmd[1:]], capture_output=True, text=True)
    last = (result.stdout.strip().splitlines() or [result.stderr.strip() or "no output"])[-1]
    return result.returncode == 0, f"`{last}`"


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
    return tr("unknown")


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    lang = argv[argv.index("--lang") + 1] if "--lang" in argv else "en"
    if lang != "en":
        CATALOG.update(json.loads((ROOT / f"scripts/i18n/release-decision.{lang}.json").read_text())["strings"])
    evidence = Path(argv[0]).resolve()
    name = "RELEASE-DECISION.md" if lang == "en" else f"RELEASE-DECISION.{lang}.md"
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else evidence / name
    rel = lambda p: os.path.relpath(p, out.parent.resolve())  # links work wherever the document is written

    blocking = []  # (ok, decision, check, detail, link)
    ok, detail = check_tree(evidence)
    blocking.append((ok, "Epic 4", tr("Evidence is from the tree being released"), detail, rel(evidence / "gate-run.json")))
    ok, detail = check_builds(evidence)
    blocking.append((ok, "D17", tr("Both apps tested as Release builds"), detail, rel(evidence / "gate-run.json")))
    devices = set()
    for filename, variant, decision, label, kind in MIRROR_RUNS:
        ok, detail, report = check_mirror(evidence, filename, variant, kind)
        if report:
            devices.add(report.get("device", "?"))
        report_md = filename.replace(".json", ".md")
        blocking.append((ok, decision, tr("Mirror of Twilight: {label}", label=tr(label)), detail, rel(evidence / report_md)))
    ok, detail = check_security(evidence)
    blocking.append((ok, "D18", tr("Security: data at rest, pasteboard, App Transport Security"), detail,
                     rel(evidence / "security/security-report.json")))
    ok, detail = check_script("scripts/strings-check.py")
    blocking.append((ok, "D14", tr("String drift between the apps"), detail, None))
    ok, detail = check_script("scripts/boundaries-check.py")
    blocking.append((ok, "D11, D13", tr("Boundary and locale tables match the spec"), detail, None))
    bugs = app_bugs(Path(argv[argv.index("--bugs") + 1]) if "--bugs" in argv else ROOT / "BUGS.md")
    severe = [b for b in bugs if "🔴" in b[3] and b[2] in BLOCKING_SEVERITIES]
    blocking.append((not severe, "D15", tr("No open critical or high bug"),
                     "; ".join(f"{b[0]} ({tr(b[2])}): {short(b[1], 60)}" for b in severe) or
                     tr("{n} open bug(s), none critical or high", n=sum('🔴' in b[3] for b in bugs)), None))
    if len(devices) > 1:
        blocking.append((False, "Epic 4", tr("One device for the whole run"), tr("Reports come from {devices}", devices=sorted(devices)), None))

    go = all(b[0] for b in blocking)
    advisory = [b for b in bugs if ("🔴" in b[3] and b not in severe) or "🔍" in b[3]]
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

    lines = [
        tr("# Release decision"), "",
        f"## {tr('🟢 GO') if go else tr('🔴 NO-GO')}", "",
    ]
    if lang != "en":
        lines += [tr("Translated from the same checks as the English document, which is the reference. Bug titles and tool output are quoted in English, as they appear in their sources."), ""]
    lines += [
        "| | |", "|---|---|",
        tr("| Decided | {now}, by `scripts/release-decision.py` (generated; don't edit) |", now=now),
        tr("| Commit | `{head}` |", head=head),
        f"| Hyrule (RN) / Lorule (SwiftUI) | {meta_from_md(evidence, 'Hyrule (RN) version')} / {meta_from_md(evidence, 'Lorule (SwiftUI) version')} |",
        tr("| Device | {device} |", device=", ".join(sorted(devices)) or tr("unknown")),
        tr("| Evidence | `{path}` |", path=evidence.relative_to(ROOT) if evidence.is_relative_to(ROOT) else evidence), "",
        tr("## Blocking checks"), "",
        tr("Every row must pass. A missing or unreadable result fails (fail-closed)."), "",
        tr("| | Check | Decision | Result |"), "|---|---|---|---|",
    ]
    for ok, decision, check, detail, link in blocking:
        label = f"[{check}]({link})" if link else check
        lines.append(f"| {'✅' if ok else '❌'} | {label} | {decision} | {detail} |")
    lines += ["", tr("## Advisory (doesn't decide)"), ""]
    if advisory:
        lines += [tr("Open medium/low bugs and bugs still being verified (D15 blocks only open critical and high):"), "",
                  tr("| Bug | Severity | Status | Summary |"), "|---|---|---|---|"]
        lines += [f"| {b[0]} | {tr(b[2])} | {short(b[3], 30)} | {short(b[1])} |" for b in advisory]
    else:
        lines.append(tr("No open medium/low bugs and none awaiting verification."))
    lines += ["", tr("The Sages' judgment (Saria, Rauru, and Impa's AI layer) and the accessibility capture are advisory by design (D7) and are not read here."), ""]
    if go:
        lines += [tr("## Owner sign-off"), "",
                  tr("Every blocking check passed. The release still needs the owner's approval:"), "",
                  tr("- [ ] Approved by: ____________  Date: ____________"), ""]
    else:
        failed = [b for b in blocking if not b[0]]
        lines += [tr("## Why it's blocked"), ""] + [f"- **{b[2]}** ({b[1]}): {b[3]}" for b in failed] + [
            "", tr("There is no override. Fix the cause, run the full gate, export, and generate this again."), ""]
    if MISSING:
        sys.stderr.write(f"No {lang} translation for {len(MISSING)} sentence(s); nothing written:\n"
                         + "".join(f"  {m}\n" for m in sorted(MISSING)))
        sys.exit(2)
    out.write_text("\n".join(lines))
    print(f"{'GO' if go else 'NO-GO'}: {sum(b[0] for b in blocking)}/{len(blocking)} blocking checks passed → {out}")
    sys.exit(0 if go else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
