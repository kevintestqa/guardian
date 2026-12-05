"""TEST ONLY: one valid finding plus one of each kind of invalid finding. Stays inside the sandbox."""
import json
import os
from pathlib import Path


def finding(**overrides):
    base = {
        "sage": os.environ["SAGE_NAME"], "domain": os.environ["SAGE_DOMAIN"], "apps": ["hyrule"],
        "checkpoint": "portfolio_fresh", "title": "Valid finding",
        "description": "A well-formed finding that cites a real rule and real evidence.",
        "severity": "low", "oracle_rule": "DRY-EVIDENCE-SEEN",
        "evidence": [{"type": "screenshot", "path": "screenshots/hyrule-portfolio_fresh.png"}],
        "repro": ["Open the portfolio"], "parity": False,
    }
    base.update(overrides)
    return {k: v for k, v in base.items() if v is not ...}


lines = [
    json.dumps(finding()),                                                        # VALID
    json.dumps(finding(title="No oracle rule", oracle_rule=...)),                  # missing citation
    json.dumps(finding(title="Made-up rule", oracle_rule="DRY-NOT-A-RULE")),       # rule not in oracle
    json.dumps(finding(title="Wrong domain", domain="security")),                  # outside its domain
    json.dumps(finding(title="Escapes the bundle",
                       evidence=[{"type": "bundle", "path": "../oracle.json"}])),  # path traversal
    json.dumps(finding(title="Missing evidence",
                       evidence=[{"type": "screenshot", "path": "screenshots/nope.png"}])),
    json.dumps(finding(title="Unknown checkpoint", checkpoint="admin_panel")),
    json.dumps(finding(title="Extra field", gate_override="PASS")),               # tries to sneak in a gate field
    json.dumps(finding(title="Bad severity", severity="blocker")),
    "{this is not json",
]
Path("outbox/findings.jsonl").write_text("\n".join(lines) + "\n")
