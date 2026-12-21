#!/usr/bin/env python3
"""Mutation check for scripts/release-decision.py: each broken evidence set must give NO-GO for the right
reason, and the untouched set must give GO.

Usage: scripts/release-decision-mutations.py <green-evidence-dir> <scratch-dir>   (from the repo root)

Builds synthetic evidence from a green gate run's reports plus a gate-run.json stamped with the current
fingerprint. These are fixtures for testing the decision script only, never evidence of a release. Needs the
tested paths (apps, contract, mirror) committed; plants that edit them are reverted with git. Each case reads a
copy of BUGS.md with the real open bugs removed, so the control case is GO whatever the ledger says today.
Every case also runs in each language in scripts/i18n/ (--lang): same verdict, same failing rows, and no
untranslated sentence.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fingerprint  # noqa: E402

LANGS = sorted(p.name.split(".")[1] for p in (ROOT / "scripts/i18n").glob("release-decision.*.json"))


def edit_json(path, fn):
    data = json.loads(path.read_text()); fn(data); path.write_text(json.dumps(data))


def plant_bug(d):
    p = d / "BUGS.md"
    p.write_text(p.read_text().replace("| B-19 |", "| B-99 | Planted | Both | high | test | — | 🔴 open | — | — |\n| B-19 |", 1))


def plant_annotated_bug(d):
    p = d / "BUGS.md"
    p.write_text(p.read_text().replace("| B-19 |", "| B-99 | Planted | Both | high (confirmed by owner) | test | — | 🔴 open | — | — |\n| B-19 |", 1))


def clean_security(d, digest):
    """A security capture with nothing found, stamped with the current fingerprint and Release builds (D18)."""
    sec = d / "security"
    sec.mkdir(exist_ok=True)
    apps = ("hyrule", "lorule")
    (sec / "security-report.json").write_text(json.dumps({
        "fingerprint": digest, "builds": {a: "Release" for a in apps},
        "data_at_rest": {a: {"files_scanned": 3, "files": [], "matches": []} for a in apps},
        "ats": {a: {"declared": {}, "exceptions": {}, "insecure_domains": {}} for a in apps},
        "pasteboard": {"chars": 0, "matches": []}}))
    (sec / "accepted-risks.json").write_text(json.dumps({"risks": []}))


def security(fn):
    return lambda d: edit_json(d / "security/security-report.json", fn)


def plant_accepted_ats(d):
    security(lambda r: r["ats"]["hyrule"].update(exceptions={"NSAllowsLocalNetworking": True}))(d)
    (d / "security/accepted-risks.json").write_text(json.dumps({"risks": [{
        "id": "AR-99", "rule": "SEC-ATS", "match": ["NSAllowsLocalNetworking"], "review_by": "2099-01-01"}]}))


def plant_uncommitted(_):
    p = ROOT / "contract/SPEC.md"; p.write_text(p.read_text() + "\n")


def plant_uncommitted_tested(d):
    plant_uncommitted(d)  # ...and stamp the edited tree, as if the gate ran on uncommitted code
    edit_json(d / "gate-run.json", lambda g: g.update(fingerprint=fingerprint.fingerprint()[0]))


CASES = {  # name: (plant, expected verdict, text the failing row must contain)
    "untouched (control)": (None, "GO", None),
    "pseudo report missing": (lambda d: (d / "mirror-report-pseudo.json").unlink(), "NO-GO", "Report missing"),
    "spec violation in largest text": (lambda d: edit_json(d / "mirror-report-largest-text.json",
                                       lambda r: r["summary"].update(specViolations=1)), "NO-GO", "1 spec violation"),
    "run cut short (10 of 11)": (lambda d: edit_json(d / "mirror-report.json",
                                 lambda r: r["summary"].update(checkpoints=10)), "NO-GO", "the contract has 11"),
    "element unreachable": (lambda d: edit_json(d / "mirror-report-boundaries.json",
                            lambda r: r["interruptions"]["hyrule"].append("Unreachable: buy_review_button")), "NO-GO", "unreachable"),
    "wrong variant in file": (lambda d: edit_json(d / "mirror-report-locales.json",
                              lambda r: r.update(variant="standard")), "NO-GO", "expected 'locales'"),
    "two devices": (lambda d: edit_json(d / "mirror-report-pseudo.json",
                    lambda r: r.update(device="iPhone 16 Pro / iOS 18.5")), "NO-GO", "Reports come from"),
    "tested a different tree": (lambda d: edit_json(d / "gate-run.json", lambda g: g.update(fingerprint="0" * 64)),
                                "NO-GO", "≠ release tree"),
    "Debug Lorule tested (D17)": (lambda d: edit_json(d / "gate-run.json",
                                  lambda g: g["builds"].update(lorule="Debug")), "NO-GO", "must be tested as Release"),
    "builds not recorded (D17)": (lambda d: edit_json(d / "gate-run.json", lambda g: g.pop("builds")),
                                  "NO-GO", "doesn't say which builds"),
    "no security capture (D18)": (lambda d: shutil.rmtree(d / "security"), "NO-GO", "No security capture"),
    "security capture from another tree (D18)": (security(lambda r: r.update(fingerprint="0" * 64)), "NO-GO", "another tree"),
    "security capture on a Debug build (D18)": (security(lambda r: r["builds"].update(lorule="Debug")), "NO-GO", "must be Release"),
    "email stored in clear text (D18)": (security(lambda r: r["data_at_rest"]["lorule"]["matches"].append(
        {"file": "Library/Preferences/x.plist", "kind": "email", "value": "link@hyrule.test"})), "NO-GO", "Lorule stores email"),
    "balance on the pasteboard (D18)": (security(lambda r: r["pasteboard"]["matches"].append(
        {"kind": "balance", "value": "$2,500.00"})), "NO-GO", "pasteboard holds balance"),
    "ATS exception (D18)": (security(lambda r: r["ats"]["hyrule"].update(exceptions={"NSAllowsLocalNetworking": True})),
                            "NO-GO", "Hyrule weakens App Transport Security"),
    "ATS exception, accepted risk (D18)": (plant_accepted_ats, "GO", None),
    "no gate-run.json": (lambda d: (d / "gate-run.json").unlink(), "NO-GO", "No gate-run.json"),
    "release tree changed after the run": (plant_uncommitted, "NO-GO", "≠ release tree"),
    "tested tree not committed": (plant_uncommitted_tested, "NO-GO", "isn't committed"),
    "open high bug (D15)": (plant_bug, "NO-GO", "B-99 (high)"),
    "open high bug, annotated severity": (plant_annotated_bug, "NO-GO", "B-99 (high)"),
}


def main(green, scratch):
    if subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", *fingerprint.INPUTS],
                      capture_output=True, text=True).stdout.strip():
        sys.exit("Commit apps/, contract/ and mirror/ first: plants are reverted with git checkout")
    ok = True
    print(f"Each case also in: {', '.join(LANGS)}")
    for name, (plant, want, reason) in CASES.items():
        d = Path(scratch) / name.replace(" ", "_").replace("(", "").replace(")", "")
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(green, d, ignore=shutil.ignore_patterns("screenshots", "*.md"))
        digest, files = fingerprint.fingerprint()
        (d / "gate-run.json").write_text(json.dumps({"fingerprint": digest, "files": files, "inputs": fingerprint.INPUTS,
                                                     "builds": {"hyrule": "Release", "lorule": "Release"}}))
        clean_security(d, digest)
        ledger = [l for l in (ROOT / "BUGS.md").read_text().splitlines() if not (l.startswith("| B-") and "🔴" in l)]
        (d / "BUGS.md").write_text("\n".join(ledger) + "\n")
        try:
            if plant:
                plant(d)
            cmd = [str(ROOT / "scripts/release-decision.py"), str(d), "--bugs", str(d / "BUGS.md")]
            result = subprocess.run(cmd, capture_output=True, text=True)
            translated = {lang: subprocess.run(cmd + ["--lang", lang], capture_output=True, text=True) for lang in LANGS}
        finally:
            subprocess.run(["git", "-C", str(ROOT), "checkout", "--", "contract/SPEC.md"], check=True)
        got = "GO" if result.returncode == 0 else "NO-GO"
        doc = (d / "RELEASE-DECISION.md").read_text()
        failing = [line for line in doc.splitlines() if line.startswith("| ❌")]
        right = got == want and (reason is None and not failing or reason and any(reason in line for line in failing))
        # Each translation must reach the same verdict, fully translated (exit 2 = a sentence had no translation).
        for lang, run in translated.items():
            rows = [l for l in (d / f"RELEASE-DECISION.{lang}.md").read_text().splitlines() if l.startswith("| ❌")] \
                if run.returncode != 2 else None
            right &= run.returncode == result.returncode and rows is not None and len(rows) == len(failing)
        ok &= right
        print(f"{'✅' if right else '❌'} {name:36} {got:6} {'' if right else failing}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
