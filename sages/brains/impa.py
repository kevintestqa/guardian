"""Impa (Sage of Shadow): client-side security. Runs inside the Sage sandbox (cwd), reads evidence/ + oracle.json,
writes outbox/findings.jsonl.

Layer 1 (always): deterministic baseline over scripts/impa-capture.py's evidence: the app-switcher snapshot, the device log, a scan
of each installed bundle and data container, the keyboard cache, the pasteboard and App Transport Security. Accepted risks (security/accepted-risks.json, a copy of the contract's) are still
reported, at severity info and naming the risk, so nothing accepted disappears from view.
Layer 2 (--ai): judgment by Claude with read-only tools (Read/Glob only, no MCP), for leaks the literal pattern
scan can't recognize, such as encoded or reformatted values.
"""
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

SAGE, DOMAIN = os.environ["SAGE_NAME"], os.environ["SAGE_DOMAIN"]
EVIDENCE = Path("evidence")
SEC = EVIDENCE / "security"
ORACLE = json.loads(Path("oracle.json").read_text())
RULES = {r["id"] for r in ORACLE["rules"]}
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


def leak_severity(kinds):
    return "high" if {"password", "typed-wrong-password", "credential-field-text"} & set(kinds) else "medium"


def with_risk(rule, severity, apps, title, description, evidence, values):
    """A finding, downgraded to info and naming the risk when a current accepted risk covers all its values."""
    risk = accepted(rule, values)
    if risk:
        return finding(rule, "info", apps, f"[accepted {risk['id']}] {title}"[:120],
                       f"{description} Accepted risk {risk['id']} ({risk['title']}): {risk['reason']} "
                       f"Owner: {risk['owner']}; review by {risk['review_by']}.", evidence)
    return finding(rule, severity, apps, title, description, evidence)


def slice2(report):
    """SEC-DATA-AT-REST, SEC-KEYBOARD-CACHE, SEC-PASTEBOARD, SEC-ATS (LRL-13 slice 2)."""
    out = []
    for app in APPS:
        matches = report["data_at_rest"][app]["matches"]
        if matches:
            kinds = sorted({m["kind"] for m in matches})
            files = sorted({m["file"] for m in matches})
            out.append(with_risk(
                "SEC-DATA-AT-REST", leak_severity(kinds), [app], f"{app.capitalize()} stores {', '.join(kinds)} in clear text",
                f"Found {', '.join(kinds)} in {files} inside the app's data container. These files are readable from an "
                f"unencrypted backup, a jailbroken phone or a connected Mac.",
                [{"type": "bundle", "path": "security/security-report.json", "note": f"data_at_rest.{app}.matches"}],
                sorted({m["value"] for m in matches})))

    kb = report["keyboard_cache"]["matches"]
    if kb:
        traced = sorted({m["app"] for m in kb if m["app"]})
        apps = traced or APPS
        kinds = sorted({m["kind"] for m in kb})
        out.append(with_risk(
            "SEC-KEYBOARD-CACHE", leak_severity(kinds), apps, "Typed credentials were learned by the keyboard",
            f"The keyboard's learned-words store holds {', '.join(kinds)} ({sorted({m['file'] for m in kb})}), so they can "
            f"be offered as suggestions in any app. "
            + (f"Traced to {', '.join(traced)} by the case the email was typed in."
               if traced else "Stored lowercased, so it can't be traced to one app: both are listed."),
            [{"type": "bundle", "path": "security/security-report.json", "note": "keyboard_cache.matches"}],
            sorted({m["value"] for m in kb})))

    pb = report["pasteboard"]["matches"]
    if pb:
        kinds = sorted({m["kind"] for m in pb})
        out.append(with_risk(
            "SEC-PASTEBOARD", leak_severity(kinds), APPS, f"The pasteboard holds {', '.join(kinds)} after the journey",
            f"After both apps ran, the pasteboard held {', '.join(kinds)}. Any app can read it, and Universal "
            f"Clipboard can copy it to the user's other devices. The pasteboard is device-wide, so the capture can't "
            f"tell which app put it there: check each app's code.",
            [{"type": "bundle", "path": "security/security-report.json", "note": "pasteboard.matches"}],
            sorted({m["value"] for m in pb})))

    for app in APPS:
        ats = report["ats"][app]
        exceptions = sorted(ats["exceptions"]) + [f"{d}: {', '.join(sorted(r))}" for d, r in ats["insecure_domains"].items()]
        if exceptions:
            only_local = set(ats["exceptions"]) == {"NSAllowsLocalNetworking"} and not ats["insecure_domains"]
            out.append(with_risk(
                "SEC-ATS", "low" if only_local else "medium", [app],
                f"{app.capitalize()} weakens App Transport Security: {', '.join(exceptions)}"[:120],
                f"The installed Info.plist declares {ats['declared']}. "
                + ("NSAllowsLocalNetworking allows unencrypted connections to local addresses (e.g. a dev server). "
                   "The app makes no such connections in production, so the exception only widens what's allowed."
                   if only_local else "These exceptions allow unencrypted connections."),
                [{"type": "bundle", "path": "security/security-report.json", "note": f"ats.{app}"}],
                exceptions))
    return out


AI_PROMPT = """You are Impa, a mobile security reviewer for two iOS apps that must behave identically:
Hyrule (React Native, the legacy app) and Lorule (SwiftUI, its native rewrite). Both are demo wallet apps.

You may ONLY report findings that violate one of these rules (cite the rule id exactly):
{rules}

These values must never leak (from the test contract):
{values}

A deterministic scan has ALREADY searched the snapshots, logs, bundles, data containers, keyboard cache and
pasteboard for those values written literally; its results are in the digest. Don't repeat them. Your job is what
a literal search can't recognize, mainly in each app's log:
- a sensitive value in another form: encoded (base64, hex, URL-encoding), hashed, split up, reversed, or a money
  value written differently (in cents, without separators, rounded);
- other personal or account data, or tokens, that the app itself logs;
- anything in the app-switcher snapshot images the OCR may have missed (view them with the Read tool).

Evidence (read-only, relative to the current directory, under evidence/):
- security/security-report.json: the full deterministic results.
- security/logs/<app>-distinct.txt: every distinct message from that app's process (count, then message; timestamps,
  thread IDs and memory addresses removed, digits kept). Most lines come from Apple frameworks; "<private>" is
  iOS redacting a value, which is correct behavior. Read both files completely.
- security/snapshots/<app>.png: the app-switcher snapshots.

Rules for your answer:
- At most 8 findings, each quoting the exact evidence line or describing what you saw in an image. No speculation:
  if you can't show where a value is, don't report it. When you decode a value, show the decoded result.
- "checkpoint" is always "global".
- Every evidence "path" must be a path listed above (e.g. "security/logs/hyrule-distinct.txt").
- "apps": which app(s) have the problem. "parity": true only if exactly one app has it.
- Severity: password high; email, balances and other account data medium; framework noise is not a finding.
- If you find nothing that clears this bar, return an empty list.

DIGEST:
{digest}
"""

AI_SCHEMA = {
    "type": "object",
    "required": ["findings"],
    "properties": {"findings": {"type": "array", "items": {
        "type": "object",
        "required": ["apps", "checkpoint", "title", "description", "severity", "oracle_rule", "evidence", "repro", "parity"],
        "properties": {
            "apps": {"type": "array", "items": {"type": "string", "enum": APPS}},
            "checkpoint": {"type": "string"}, "title": {"type": "string"}, "description": {"type": "string"},
            "severity": {"type": "string", "enum": ["critical", "high", "medium", "low", "info"]},
            "oracle_rule": {"type": "string"},
            "evidence": {"type": "array", "items": {"type": "object", "required": ["type", "path"], "properties": {
                "type": {"type": "string", "enum": ["screenshot", "log", "bundle"]},
                "path": {"type": "string"}, "note": {"type": "string"}}}},
            "repro": {"type": "array", "items": {"type": "string"}},
            "parity": {"type": "boolean"},
        }}}},
}


def digest(report):
    """The deterministic results without the bulky parts the AI reads from files itself."""
    return {
        "snapshot_ocr": {a: report["snapshot"][a]["lines"] for a in APPS},
        "log_literal_hits": {a: report["logs"][a]["leaks"] for a in APPS},
        "bundle_literal_hits": {a: sorted({(m["kind"], m["file"]) for m in report["bundle"][a]["matches"]}) for a in APPS},
        "data_container_files": {a: report.get("data_at_rest", {}).get(a, {}).get("files", []) for a in APPS},
        "data_at_rest_hits": {a: report.get("data_at_rest", {}).get(a, {}).get("matches", []) for a in APPS},
        "keyboard_cache_hits": report.get("keyboard_cache", {}).get("matches", []),
        "pasteboard_hits": report.get("pasteboard", {}).get("matches", []),
        "ats": {a: report.get("ats", {}).get(a, {}).get("declared", {}) for a in APPS},
    }


def ai_layer(report):
    rules = "\n".join(f"- {r['id']}: {r['title']} ({r['source']})" for r in ORACLE["rules"])
    values = "\n".join(f"- {kind}: {vals}" for kind, vals in report.get("sensitive_values", {}).items())
    prompt = AI_PROMPT.format(rules=rules, values=values,
                              digest=json.dumps(digest(report), separators=(",", ":"), default=list))
    cmd = [
        "claude", "-p",
        "--tools", "Read", "Glob",          # read-only: no Write/Edit/Bash tools exist in this session
        "--allowedTools", "Read", "Glob",
        "--strict-mcp-config",              # no MCP servers / connectors
        "--no-session-persistence",
        "--output-format", "json",
        "--json-schema", json.dumps(AI_SCHEMA),
    ]
    proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=540)
    if proc.returncode != 0:
        print(f"ai layer failed (exit {proc.returncode}): {proc.stderr[-800:]}", file=sys.stderr)
        return []
    envelope = json.loads(proc.stdout)
    payload = envelope.get("structured_output") or envelope.get("result")
    if isinstance(payload, str):
        payload = json.loads(payload)
    findings = []
    for f in (payload or {}).get("findings", []):
        f.update(sage=SAGE, domain=DOMAIN)
        f["title"] = ("[ai] " + f.get("title", ""))[:120]
        findings.append(f)
    print(f"ai layer: {len(findings)} finding(s); cost ${envelope.get('total_cost_usd', '?')}", file=sys.stderr)
    return findings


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
            severity = leak_severity(leaks)
            out.append(finding(
                "SEC-LOGS-SENSITIVE", severity, [app], f"{app.capitalize()} writes sensitive values to the device log",
                f"Log lines containing {', '.join(f'{k} ({n})' for k, n in sorted(leaks.items()))}, out of "
                f"{report['logs'][app]['lines_scanned']} lines from the app's own code (XCTest agent lines excluded, H-14). "
                f"Any app with log access, a sysdiagnose, or a connected Mac can read them.",
                [{"type": "log", "path": f"security/{report['logs'][app]['path']}"}]))

    if "data_at_rest" in report:  # slice 1 evidence has none of these sections
        out += slice2(report)
    if "--ai" in sys.argv:
        out += ai_layer(report)

    Path("outbox").mkdir(exist_ok=True)
    Path("outbox/findings.jsonl").write_text("".join(json.dumps(f) + "\n" for f in out))


if __name__ == "__main__":
    main()
