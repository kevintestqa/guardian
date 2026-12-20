"""LRL-13: Impa's rules fire on the evidence they should, accepted risks are honored only while current, and clean
evidence gives no findings.

Run from the repo root:  python3 -m unittest discover -s sages/tests -t . -v
Synthetic scripts/impa-capture.py evidence plants each problem, like LRL-8 planted bugs for the Mirror.
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from sages.run import REPO, run

BRAIN = f"python3 {REPO / 'sages/brains/impa.py'}"
DEMO = [{"file": "fixtures.json", "kind": "password", "value": "triforce", "encoding": "utf-8"}]


def evidence(*, shows=(), bundle=(), leaks=None, review_by="2099-01-01"):
    """shows: apps whose snapshot shows the balance. bundle: apps with the demo credentials. leaks: {app: {kind: n}}."""
    leaks = leaks or {}
    report = {"device_sim": "test", "since": "test", "sensitive_kinds": ["balance", "email", "password"],
              "snapshot": {a: {"found": True, "path": f"snapshots/{a}.png", "lines": ["$3,112.05"] if a in shows else [],
                               "shows": ["balance"] if a in shows else []} for a in ("hyrule", "lorule")},
              "bundle": {a: {"bundle": f"{a}.app", "files_scanned": 1, "matches": DEMO if a in bundle else []}
                         for a in ("hyrule", "lorule")},
              "logs": {a: {"lines_scanned": 10, "harness_lines_excluded": 0, "leaks": leaks.get(a, {}),
                           "path": f"logs/{a}.txt"} for a in ("hyrule", "lorule")}}
    risks = {"risks": [{"id": "AR-01", "rule": "SEC-SECRETS-IN-PACKAGE", "match": ["link@hyrule.test", "triforce"],
                        "title": "Demo credentials", "reason": "test", "owner": "test", "accepted": "2026-12-05",
                        "review_by": review_by}]}
    return report, risks


class ImpaTests(unittest.TestCase):
    def setUp(self):
        self.src = Path(tempfile.mkdtemp(prefix="impa-evidence-"))
        self.out = Path(tempfile.mkdtemp(prefix="impa-out-"))

    def tearDown(self):
        shutil.rmtree(self.src, ignore_errors=True)
        shutil.rmtree(self.out, ignore_errors=True)

    def findings(self, report, risks):
        sec = self.src / "security"
        (sec / "snapshots").mkdir(parents=True)
        (sec / "logs").mkdir()
        for app in ("hyrule", "lorule"):
            (sec / "snapshots" / f"{app}.png").write_bytes(b"png")
            (sec / "logs" / f"{app}.txt").write_text("")
        (sec / "security-report.json").write_text(json.dumps(report))
        (sec / "accepted-risks.json").write_text(json.dumps(risks))
        self.assertEqual(run("impa", BRAIN, self.src, self.out), 0)
        self.assertEqual(json.loads((self.out / "run.json").read_text())["verdict"], "VALID")
        self.assertEqual((self.out / "rejected.jsonl").read_text(), "")
        return [json.loads(l) for l in (self.out / "accepted.jsonl").read_text().splitlines()]

    def test_clean_evidence_gives_no_findings(self):
        self.assertEqual(self.findings(*evidence()), [])

    def test_snapshot_in_one_app_is_also_a_parity_difference(self):
        [f] = self.findings(*evidence(shows=["hyrule"]))
        self.assertEqual((f["oracle_rule"], f["apps"], f["parity"]), ("SEC-APP-SWITCHER", ["hyrule"], True))

    def test_accepted_risk_is_reported_at_info(self):
        [f] = self.findings(*evidence(bundle=["hyrule", "lorule"]))
        self.assertEqual((f["severity"], f["parity"]), ("info", False))
        self.assertIn("AR-01", f["title"])

    def test_expired_accepted_risk_no_longer_covers_the_finding(self):
        [f] = self.findings(*evidence(bundle=["lorule"], review_by="2020-01-01"))
        self.assertEqual((f["oracle_rule"], f["severity"]), ("SEC-SECRETS-IN-PACKAGE", "high"))

    def test_logged_password_is_high_and_logged_balance_is_medium(self):
        found = self.findings(*evidence(leaks={"hyrule": {"password": 1}, "lorule": {"balance": 2}}))
        self.assertEqual(sorted((f["apps"][0], f["severity"]) for f in found), [("hyrule", "high"), ("lorule", "medium")])


if __name__ == "__main__":
    unittest.main()
