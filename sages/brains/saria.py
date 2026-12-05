"""Saria (Forest Sage): accessibility. Runs inside the Sage sandbox (cwd), reads evidence/ + oracle.json,
writes outbox/findings.jsonl.

Layer 1 (always): deterministic baseline from Apple's accessibility audit + duplicate-label check.
Layer 2 (--ai):   judgment by Claude with read-only tools (Read/Glob only, no MCP), for things rules can't judge.
"""
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

SAGE, DOMAIN = os.environ["SAGE_NAME"], os.environ["SAGE_DOMAIN"]
EVIDENCE = Path("evidence")
ORACLE = json.loads(Path("oracle.json").read_text())
RULES = {r["id"]: r for r in ORACLE["rules"]}

AUDIT_RULE = {
    "contrast": "A11Y-AUDIT-CONTRAST",
    "dynamicType": "A11Y-AUDIT-DYNAMIC-TYPE",
    "textClipped": "A11Y-AUDIT-TEXT-CLIPPED",
    "hitRegion": "A11Y-AUDIT-HIT-REGION",
    "sufficientElementDescription": "A11Y-AUDIT-ELEMENT-DESCRIPTION",
    "elementDetection": "A11Y-AUDIT-ELEMENT-DETECTION",
    "trait": "A11Y-AUDIT-TRAIT",
}
SEVERITY = {"A11Y-AUDIT-CONTRAST": "medium", "A11Y-AUDIT-DYNAMIC-TYPE": "high", "A11Y-AUDIT-TEXT-CLIPPED": "high",
            "A11Y-AUDIT-HIT-REGION": "medium", "A11Y-AUDIT-ELEMENT-DESCRIPTION": "high",
            "A11Y-AUDIT-ELEMENT-DETECTION": "high", "A11Y-AUDIT-TRAIT": "medium", "A11Y-AUDIT-OTHER": "low",
            "A11Y-LARGE-TEXT-USABLE": "high", "A11Y-LABEL-UNIQUE": "medium"}
SYSTEM_TYPES = {"key", "keyboard"}
# iOS keyboard UI (e.g. the QuickType prediction bar) shows up as ordinary cells; recognize it by class name.
SYSTEM_CLASSES = ("TUIPrediction", "UIKeyboard", "UIRemoteKeyboard", "UIInputSet")


def load_reports():
    manifest = json.loads((EVIDENCE / "manifest.json").read_text())
    reports = {}
    for name in manifest.get("reports", ["mirror-report.json"]):
        data = json.loads((EVIDENCE / name).read_text())
        reports[name] = data
    return manifest, reports


def screenshot(variant_prefix, app, checkpoint, manifest):
    path = f"screenshots/{variant_prefix}{app}-{checkpoint}.png"
    return path if path in manifest["files"] else None


def prefix_for(report):
    return "largest-text-" if report.get("variant") == "largest-text" else ""


def baseline(manifest, reports):
    """Deterministic findings. Groups repeats of the same issue across checkpoints into one finding."""
    groups = defaultdict(lambda: {"apps": set(), "checkpoints": [], "evidence": [], "detail": "", "targets": []})
    skipped_system = 0

    for report_name, report in reports.items():
        variant = report.get("variant", "standard")
        prefix = prefix_for(report)
        for cp in report["checkpoints"]:
            for app, cap in (cp.get("a11y") or {}).items():
                # 1. Apple audit issues
                for issue in cap["audit"]:
                    if issue.get("elementType") in SYSTEM_TYPES or any(c in issue["detail"] for c in SYSTEM_CLASSES):
                        skipped_system += 1
                        continue
                    first_type = issue["auditType"].split("+")[0]
                    rule = AUDIT_RULE.get(first_type, "A11Y-AUDIT-OTHER")
                    target = issue.get("elementIdentifier") or issue.get("elementLabel") or "(unidentified element)"
                    # One finding per (rule, variant, problem): repeats across screens and elements are listed inside it.
                    key = (rule, variant, issue["summary"])
                    g = groups[key]
                    g.update(rule=rule, variant=variant, summary=issue["summary"], detail=issue["detail"])
                    if target not in g["targets"]:
                        g["targets"].append(target)
                    g["apps"].add(app)
                    if cp["name"] not in g["checkpoints"]:
                        g["checkpoints"].append(cp["name"])
                    shot = screenshot(prefix, app, cp["name"], manifest)
                    if shot and len(g["evidence"]) < 4 and not any(e["path"] == shot for e in g["evidence"]):
                        g["evidence"].append({"type": "screenshot", "path": shot})
                    g.setdefault("report", report_name)

                # 2. Duplicate labels on interactive controls with different purposes (different IDs)
                buttons = [e for e in cap["elements"] if e["type"] == "button" and e["label"]]
                by_label = defaultdict(set)
                for b in buttons:
                    by_label[b["label"]].add(b["identifier"])
                for label, ids in by_label.items():
                    if len(ids) > 1:
                        key = ("A11Y-LABEL-UNIQUE", variant, label)
                        g = groups[key]
                        if label not in g["targets"]:
                            g["targets"].append(label)
                        g.update(rule="A11Y-LABEL-UNIQUE", variant=variant,
                                 summary=f'{len(ids)} buttons are all labeled "{label}"',
                                 detail=f'VoiceOver announces "{label}" for {", ".join(sorted(ids))}; '
                                        f"users can't tell which asset each one buys.")
                        g["apps"].add(app)
                        if cp["name"] not in g["checkpoints"]:
                            g["checkpoints"].append(cp["name"])
                        shot = screenshot(prefix, app, cp["name"], manifest)
                        if shot and len(g["evidence"]) < 4 and not any(e["path"] == shot for e in g["evidence"]):
                            g["evidence"].append({"type": "screenshot", "path": shot})
                        g.setdefault("report", report_name)

    # 3. Controls the driver couldn't reach at the largest text size (recorded in the report's interruptions).
    for report_name, report in reports.items():
        if report.get("variant") != "largest-text":
            continue
        prefix = prefix_for(report)
        for app, events in report.get("interruptions", {}).items():
            unreachable = [e for e in events if e.startswith("Unreachable: ")]
            # The first covered control is the root cause; later "not found" entries are knock-on effects
            # (the journey couldn't continue), so they're listed inside the root finding, not filed separately.
            roots = [e for e in unreachable if "stayed covered" in e]
            knock_on = sorted({e.split()[1] for e in unreachable if e.endswith("not found")})
            for event in dict.fromkeys(roots):
                element = event.split()[1]
                where = next((cp["name"] for cp in report["checkpoints"] if element in cp.get(app, {})), "global")
                key = ("A11Y-LARGE-TEXT-USABLE", "largest-text", element)
                g = groups[key]
                g.update(rule="A11Y-LARGE-TEXT-USABLE", variant="largest-text",
                         summary=f"{element} can't be reached at the largest text size",
                         detail=f"The test driver couldn't bring {element} into a tappable position "
                                f"({event.removeprefix('Unreachable: ')}); a user at this text size can't either."
                                + (f" Knock-on: the journey stopped, so {', '.join(knock_on)} were never reached."
                                   if knock_on else ""))
                g["apps"].add(app)
                if element not in g["targets"]:
                    g["targets"].append(element)
                if where not in g["checkpoints"]:
                    g["checkpoints"].append(where)
                shot = screenshot(prefix, app, where, manifest)
                if shot and not any(e["path"] == shot for e in g["evidence"]):
                    g["evidence"].append({"type": "screenshot", "path": shot})
                g.setdefault("report", report_name)

    findings = []
    for g in groups.values():
        apps = sorted(g["apps"])
        evidence = g["evidence"] + [{"type": "audit" if g["rule"].startswith("A11Y-AUDIT") else "snapshot",
                                     "path": g["report"],
                                     "note": "interruptions (driver couldn't reach the element)"
                                     if g["rule"] == "A11Y-LARGE-TEXT-USABLE"
                                     else f"checkpoints[{', '.join(g['checkpoints'])}].a11y"}]
        findings.append({
            "sage": SAGE, "domain": DOMAIN, "apps": apps, "checkpoint": g["checkpoints"][0],
            "title": f"[{g['variant']}] {g['summary']}"[:120],
            "description": f"{g['detail']} Affected element(s) ({len(g['targets'])}): {', '.join(map(repr, g['targets'][:12]))}"
                           f"{' …' if len(g['targets']) > 12 else ''}. Seen at {len(g['checkpoints'])} checkpoint(s): "
                           f"{', '.join(g['checkpoints'])}."
                           + (f" Only in {apps[0]}: the other app doesn't have this issue here." if len(apps) == 1 else ""),
            "severity": SEVERITY.get(g["rule"], "medium"),
            "oracle_rule": g["rule"],
            "evidence": evidence,
            "repro": [f"Run the Mirror of Twilight with MIRROR_A11Y=1 ({g['variant']} variant)",
                      f"Open {apps[0].capitalize()} at checkpoint {g['checkpoints'][0]}",
                      "Inspect with VoiceOver or Accessibility Inspector"],
            "parity": len(apps) == 1,
        })
    print(f"baseline: {len(findings)} finding(s); skipped {skipped_system} system-keyboard audit issue(s)", file=sys.stderr)
    return findings


def digest(manifest, reports):
    """Compact view of the accessibility evidence for the AI layer."""
    out = {"screenshots": sorted(k for k in manifest["files"] if k.startswith("screenshots/")), "variants": {}}
    for name, report in reports.items():
        v = out["variants"].setdefault(report.get("variant", "standard"), {"report": name, "checkpoints": {}})
        for cp in report["checkpoints"]:
            v["checkpoints"][cp["name"]] = {
                app: [{k: e[k] for k in ("type", "identifier", "label", "frame") if e.get(k) not in ("", None)}
                      for e in cap["elements"]]
                for app, cap in (cp.get("a11y") or {}).items()
            }
    return out


AI_PROMPT = """You are Saria, an accessibility reviewer for two iOS apps that must behave identically:
Hyrule (React Native, the legacy app) and Lorule (SwiftUI, its native rewrite).

You may ONLY report findings that violate one of these rules (cite the rule id exactly):
{rules}

Evidence (read-only, relative to the current directory):
- The JSON digest below: for each variant (standard, largest-text) and checkpoint, every accessibility element
  per app in approximate VoiceOver reading order (type, identifier, label, frame [x,y,w,h] in points).
- Screenshots listed in the digest, under evidence/. Use the Read tool to view the ones you need.
Apple's automated audit has ALREADY been handled; don't repeat what an automated audit would report.
Focus on judgment: decorative glyphs read aloud (e.g. "▲", "✦"), errors not tied to their field or not announced,
reading order that doesn't match the visual order, content unreadable or unreachable at the largest text size,
and accessibility differences between Hyrule and Lorule.

Rules for your answer:
- At most 8 findings, each backed by specific evidence you actually looked at. No speculation.
- "checkpoint" must be one of the checkpoint names in the digest.
- Every evidence "path" must be an existing path relative to evidence/ (e.g. "screenshots/hyrule-portfolio_fresh.png"
  or "mirror-report.json").
- "apps": which app(s) have the problem. "parity": true only if exactly one app has it.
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
            "apps": {"type": "array", "items": {"type": "string", "enum": ["hyrule", "lorule"]}},
            "checkpoint": {"type": "string"}, "title": {"type": "string"}, "description": {"type": "string"},
            "severity": {"type": "string", "enum": ["critical", "high", "medium", "low", "info"]},
            "oracle_rule": {"type": "string"},
            "evidence": {"type": "array", "items": {"type": "object", "required": ["type", "path"], "properties": {
                "type": {"type": "string", "enum": ["screenshot", "snapshot", "audit", "log", "bundle"]},
                "path": {"type": "string"}, "note": {"type": "string"}}}},
            "repro": {"type": "array", "items": {"type": "string"}},
            "parity": {"type": "boolean"},
        }}}},
}

JUDGMENT_RULES = ["A11Y-LABEL-UNIQUE", "A11Y-DECORATIVE-HIDDEN", "A11Y-ERROR-IDENTIFIED", "A11Y-READING-ORDER",
                  "A11Y-LARGE-TEXT-USABLE", "A11Y-PARITY"]


def ai_layer(manifest, reports):
    rules = "\n".join(f"- {rid}: {RULES[rid]['title']} ({RULES[rid]['source']})" for rid in JUDGMENT_RULES)
    prompt = AI_PROMPT.format(rules=rules, digest=json.dumps(digest(manifest, reports), separators=(",", ":")))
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
    manifest, reports = load_reports()
    findings = baseline(manifest, reports)
    if "--ai" in sys.argv:
        findings += ai_layer(manifest, reports)
    Path("outbox/findings.jsonl").write_text("".join(json.dumps(f) + "\n" for f in findings))


if __name__ == "__main__":
    main()
