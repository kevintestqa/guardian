"""Dry-run brain: a deterministic stand-in for an AI Sage, used to prove the framework end to end.

Runs inside the sandbox: reads evidence/ and oracle.json, writes outbox/findings.jsonl.
"""
import json
import os
from pathlib import Path

manifest = json.loads(Path("evidence/manifest.json").read_text())
report = json.loads(Path("evidence/mirror-report.json").read_text())
shot = "screenshots/hyrule-portfolio_fresh.png"
assert shot in manifest["files"], f"{shot} missing from the bundle"

cp = next(c for c in report["checkpoints"] if c["name"] == "portfolio_fresh")
findings = [
    {
        "sage": os.environ["SAGE_NAME"],
        "domain": os.environ["SAGE_DOMAIN"],
        "apps": ["hyrule"],
        "checkpoint": "portfolio_fresh",
        "title": "Dry run: read a screenshot from the bundle",
        "description": "The dry-run brain found and cited a checkpoint screenshot inside its evidence bundle.",
        "severity": "info",
        "oracle_rule": "DRY-EVIDENCE-SEEN",
        "evidence": [{"type": "screenshot", "path": shot}],
        "repro": ["Run the Mirror of Twilight", "Open evidence screenshot " + shot],
        "parity": False,
    },
    {
        "sage": os.environ["SAGE_NAME"],
        "domain": os.environ["SAGE_DOMAIN"],
        "apps": ["hyrule", "lorule"],
        "checkpoint": "portfolio_fresh",
        "title": "Dry run: read both apps' checkpoint snapshots",
        "description": f"Read {len(cp['hyrule'])} Hyrule and {len(cp['lorule'])} Lorule values at portfolio_fresh.",
        "severity": "info",
        "oracle_rule": "DRY-CHECKPOINT-SEEN",
        "evidence": [{"type": "snapshot", "path": "mirror-report.json", "note": "checkpoints[portfolio_fresh]"}],
        "repro": ["Run the Mirror of Twilight", "Inspect portfolio_fresh in mirror-report.json"],
        "parity": cp["hyrule"] != cp["lorule"],
    },
]
Path("outbox/findings.jsonl").write_text("".join(json.dumps(f) + "\n" for f in findings))
