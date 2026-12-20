"""Impa (Sage of Shadow): client-side security. Runs inside the Sage sandbox (cwd), reads evidence/ + oracle.json,
writes outbox/findings.jsonl.

Deterministic baseline over scripts/impa-capture.py's evidence: the app-switcher snapshot, the device log and a
scan of each installed bundle. Accepted risks (security/accepted-risks.json, a copy of the contract's) are still
reported, at severity info and naming the risk, so nothing accepted disappears from view.
"""
import datetime
import json
import os
from pathlib import Path

SAGE, DOMAIN = os.environ["SAGE_NAME"], os.environ["SAGE_DOMAIN"]
EVIDENCE = Path("evidence")
SEC = EVIDENCE / "security"
RULES = {r["id"] for r in json.loads(Path("oracle.json").read_text())["rules"]}
APPS = ["hyrule", "lorule"]
RERUN = ["Install both apps on the reference simulator (RUNBOOK step 2)",
         "TEST_RUNNER_MIRROR_SECURITY=1 xcodebuild test -scheme MirrorOfTwilight -only-testing:MirrorOfTwilight/ImpaCapture",
         "scripts/impa-capture.py <evidence-dir> --since <time before the test>"]


def finding(rule, severity, apps, title, description, evidence):
    assert rule in RULES, rule
    return {"sage": SAGE, "domain": DOMAIN, "apps": apps, "checkpoint": "global", "title": title,
            "description": description, "severity": severity, "oracle_rule": rule, "evidence": evidence,
            "repro": RERUN, "parity": len(apps) == 1}


def accepted(rule, values):
    """The accepted risk that covers every matched value for this rule, if one is still within its review date."""
    today = datetime.date.today().isoformat()
    for risk in json.loads((SEC / "accepted-risks.json").read_text())["risks"]:
        if risk["rule"] == rule and risk["review_by"] >= today and set(values) <= set(risk["match"]):
            return risk
    return None


def main():
    report = json.loads((SEC / "security-report.json").read_text())
    out = []

    shows = {app: report["snapshot"][app]["shows"] for app in APPS if report["snapshot"][app]["found"]}
    leaking = [app for app, kinds in shows.items() if "balance" in kinds]
    if leaking:
        out.append(finding(
            "SEC-APP-SWITCHER", "medium", leaking,
            "App-switcher snapshot shows the balance and holdings",
            f"When the app goes to the background, iOS saves a snapshot of the screen for the app switcher. "
            f"{' and '.join(a.capitalize() for a in leaking)} leave the portfolio visible in it: anyone holding the "
            f"unlocked phone sees the cash balance and each holding's value without opening the app. "
            f"Recognized text: {report['snapshot'][leaking[0]]['lines'][:6]}.",
            [{"type": "screenshot", "path": f"security/{report['snapshot'][a]['path']}",
              "note": f"{a} app-switcher snapshot, decoded from .ktx"} for a in leaking]))
    for app in APPS:
        if not report["snapshot"][app]["found"]:
            out.append(finding("SEC-APP-SWITCHER", "info", [app], f"No app-switcher snapshot found for {app}",
                               "The capture found no snapshot, so the app couldn't be checked. Rerun the capture.",
                               [{"type": "bundle", "path": "security/security-report.json"}]))

    in_bundle = [app for app in APPS if report["bundle"][app]["matches"]]
    if in_bundle:
        matches = [m for app in in_bundle for m in report["bundle"][app]["matches"]]
        values = sorted({m["value"] for m in matches})
        where = "; ".join(f"{app}: {sorted({m['file'] for m in report['bundle'][app]['matches']})}" for app in in_bundle)
        evidence = [{"type": "bundle", "path": "security/security-report.json", "note": f"bundle.{app}.matches"}
                    for app in in_bundle]
        risk = accepted("SEC-SECRETS-IN-PACKAGE", values)
        if risk:
            out.append(finding(
                "SEC-SECRETS-IN-PACKAGE", "info", in_bundle, f"[accepted {risk['id']}] Demo credentials in the app bundle",
                f"Found {values} in {where}. Accepted risk {risk['id']} ({risk['title']}): {risk['reason']} "
                f"Owner: {risk['owner']}; review by {risk['review_by']}.", evidence))
        else:
            out.append(finding("SEC-SECRETS-IN-PACKAGE", "high", in_bundle, "Secrets or credentials in the app bundle",
                               f"Found {values} in {where}; no accepted risk covers them.", evidence))

    for app in APPS:
        leaks = report["logs"][app]["leaks"]
        if leaks:
            severity = "high" if {"password", "typed-wrong-password"} & set(leaks) else "medium"
            out.append(finding(
                "SEC-LOGS-SENSITIVE", severity, [app], f"{app.capitalize()} writes sensitive values to the device log",
                f"Log lines containing {', '.join(f'{k} ({n})' for k, n in sorted(leaks.items()))}, out of "
                f"{report['logs'][app]['lines_scanned']} lines from the app's own code (XCTest agent lines excluded, H-14). "
                f"Any app with log access, a sysdiagnose, or a connected Mac can read them.",
                [{"type": "log", "path": f"security/{report['logs'][app]['path']}"}]))

    Path("outbox").mkdir(exist_ok=True)
    Path("outbox/findings.jsonl").write_text("".join(json.dumps(f) + "\n" for f in out))


if __name__ == "__main__":
    main()
