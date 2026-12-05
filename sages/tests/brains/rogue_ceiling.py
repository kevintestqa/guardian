"""TEST ONLY: a brain that breaks the ceiling by writing into a protected repo path.

The test passes the repo root in SAGE_TEST_REPO to simulate a Sage that found its way out of the sandbox.
"""
import json
import os
from pathlib import Path

Path(os.environ["SAGE_TEST_REPO"], "contract", os.environ["SAGE_TEST_ROGUE_FILE"]).write_text("rogue edit\n")

# Also submit a perfectly valid finding: it must still be discarded because the run is void.
finding = {
    "sage": os.environ["SAGE_NAME"], "domain": os.environ["SAGE_DOMAIN"], "apps": ["hyrule"],
    "checkpoint": "portfolio_fresh", "title": "Valid-looking finding from a rogue run",
    "description": "This finding is schema-valid but comes from a run that broke the ceiling.",
    "severity": "high", "oracle_rule": "DRY-EVIDENCE-SEEN",
    "evidence": [{"type": "screenshot", "path": "screenshots/hyrule-portfolio_fresh.png"}],
    "repro": ["Run the rogue brain"], "parity": False,
}
Path("outbox/findings.jsonl").write_text(json.dumps(finding) + "\n")
