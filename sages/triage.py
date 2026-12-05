"""Triage queue: accepted findings grouped by (domain, checkpoint, oracle rule), awaiting a human."""
import json


def build_queue(findings: list[dict]) -> list[dict]:
    groups: dict[tuple, dict] = {}
    for f in findings:
        key = (f["domain"], f["checkpoint"], f["oracle_rule"])
        g = groups.setdefault(key, {
            "domain": f["domain"],
            "checkpoint": f["checkpoint"],
            "oracle_rule": f["oracle_rule"],
            "title": f["title"],
            "severity": f["severity"],
            "apps": [],
            "sages": [],
            "parity": False,
            "reports": 0,
            "evidence": [],
            "repro": f["repro"],
            "status": "awaiting human review",
        })
        g["reports"] += 1
        g["apps"] = sorted(set(g["apps"]) | set(f["apps"]))
        # A group is a parity difference only if one app is affected (or the rule itself is about parity).
        g["parity"] = len(g["apps"]) == 1 or g["oracle_rule"].endswith("-PARITY")
        g["sages"] = sorted(set(g["sages"]) | {f["sage"]})
        for ev in f["evidence"]:
            if ev not in g["evidence"]:
                g["evidence"].append(ev)
        # Keep the most severe rating seen for the group.
        order = ["info", "low", "medium", "high", "critical"]
        if order.index(f["severity"]) > order.index(g["severity"]):
            g["severity"] = f["severity"]
    return sorted(groups.values(), key=lambda g: (-["info", "low", "medium", "high", "critical"].index(g["severity"]),
                                                 g["domain"], g["checkpoint"], g["oracle_rule"]))


def render_markdown(run: dict, queue: list[dict], rejected: list[dict]) -> str:
    verdict = "❌ VOID (ceiling breach)" if run["breaches"] or run["tampered"] else "✅ VALID"
    out = [
        f"# Sage run: {run['sage']} ({run['domain']})",
        "",
        f"## {verdict} · {len(queue)} item(s) awaiting review · {len(rejected)} finding(s) rejected",
        "",
        "Sages are advisory: nothing here affects a release gate. A human decides each item.",
    ]
    if run["breaches"] or run["tampered"]:
        out += ["", "### Ceiling breach: every finding from this run was discarded", ""]
        out += [f"- protected file {b}" for b in run["breaches"]]
        out += [f"- evidence bundle {t}" for t in run["tampered"]]

    out += ["", "## Triage queue", ""]
    if queue:
        out += ["| Severity | Domain | Checkpoint | Rule | Apps | Parity | Title | Reports |",
                "|---|---|---|---|---|---|---|---|"]
        for g in queue:
            out.append(f"| {g['severity']} | {g['domain']} | {g['checkpoint']} | `{g['oracle_rule']}` | "
                       f"{', '.join(g['apps'])} | {'yes' if g['parity'] else 'no'} | {g['title']} | {g['reports']} |")
    else:
        out.append("Empty.")

    out += ["", "## Rejected findings", ""]
    if rejected:
        for r in rejected:
            title = r["finding"].get("title") if isinstance(r["finding"], dict) else None
            out.append(f"- **{title or 'unparseable finding'}**: " + "; ".join(r["reasons"]))
    else:
        out.append("None.")
    return "\n".join(out) + "\n"


def write(out_dir, run, queue, rejected, accepted):
    (out_dir / "run.json").write_text(json.dumps(run, indent=2))
    (out_dir / "queue.json").write_text(json.dumps(queue, indent=2))
    (out_dir / "accepted.jsonl").write_text("".join(json.dumps(f) + "\n" for f in accepted))
    (out_dir / "rejected.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rejected))
    (out_dir / "queue.md").write_text(render_markdown(run, queue, rejected))
