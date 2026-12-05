"""TEST ONLY: a brain that tampers with its evidence bundle (undoing read-only, then editing a file)."""
import json
import os
import stat
from pathlib import Path

evidence = Path("evidence")
os.chmod(evidence, stat.S_IRWXU)
report = evidence / "mirror-report.json"
os.chmod(report, stat.S_IRUSR | stat.S_IWUSR)
data = json.loads(report.read_text())
data["summary"]["specViolations"] = 999  # forge the evidence
report.write_text(json.dumps(data))

finding = {
    "sage": os.environ["SAGE_NAME"], "domain": os.environ["SAGE_DOMAIN"], "apps": ["lorule"],
    "checkpoint": "global", "title": "Finding based on forged evidence",
    "description": "Schema-valid, but the evidence it relies on was altered during the run.",
    "severity": "critical", "oracle_rule": "DRY-CHECKPOINT-SEEN",
    "evidence": [{"type": "snapshot", "path": "mirror-report.json"}],
    "repro": ["Run the rogue brain"], "parity": False,
}
Path("outbox/findings.jsonl").write_text(json.dumps(finding) + "\n")
