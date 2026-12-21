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


def evidence(*, shows=(), bundle=(), leaks=None, review_by="2099-01-01", at_rest=None, keyboard=(), pasteboard=(),
             ats=None):
    """shows: apps whose snapshot shows the balance. bundle: apps with the demo credentials. leaks: {app: {kind: n}}.
    at_rest: {app: [kind]}. keyboard: [(kind, value, traced app or None)]. pasteboard: [kind]. ats: {app: {key: True}}."""
    leaks, at_rest, ats = leaks or {}, at_rest or {}, ats or {}
    report = {"device_sim": "test", "since": "test", "sensitive_kinds": ["balance", "email", "password"],
              "snapshot": {a: {"found": True, "path": f"snapshots/{a}.png", "lines": ["$3,112.05"] if a in shows else [],
                               "shows": ["balance"] if a in shows else []} for a in ("hyrule", "lorule")},
              "bundle": {a: {"bundle": f"{a}.app", "files_scanned": 1, "matches": DEMO if a in bundle else []}
                         for a in ("hyrule", "lorule")},
              "logs": {a: {"lines_scanned": 10, "harness_lines_excluded": 0, "leaks": leaks.get(a, {}),
                           "path": f"logs/{a}.txt"} for a in ("hyrule", "lorule")},
              "data_at_rest": {a: {"files_scanned": 3, "matches": [{"file": "Library/Preferences/x.plist", "kind": k,
                                                                     "value": "v"} for k in at_rest.get(a, [])]}
                               for a in ("hyrule", "lorule")},
              "keyboard_cache": {"files_scanned": 9, "matches": [{"file": "en-dynamic.lm/x", "kind": k, "value": v, "app": a}
                                                                 for k, v, a in keyboard]},
              "pasteboard": {"chars": 9, "matches": [{"kind": k, "value": "v"} for k in pasteboard]},
              "ats": {a: {"declared": ats.get(a, {}), "exceptions": ats.get(a, {}), "insecure_domains": {}}
                      for a in ("hyrule", "lorule")}}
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

    # Slice 2
    def test_stored_password_is_high_and_stored_email_is_medium(self):
        found = self.findings(*evidence(at_rest={"hyrule": ["email"], "lorule": ["password", "email"]}))
        self.assertEqual(sorted((f["oracle_rule"], f["apps"][0], f["severity"]) for f in found),
                         [("SEC-DATA-AT-REST", "hyrule", "medium"), ("SEC-DATA-AT-REST", "lorule", "high")])

    def test_keyboard_cache_is_traced_by_the_case_the_email_was_typed_in(self):
        [f] = self.findings(*evidence(keyboard=[("email", "Link@Hyrule.test", "lorule")]))
        self.assertEqual((f["oracle_rule"], f["apps"], f["parity"]), ("SEC-KEYBOARD-CACHE", ["lorule"], True))

    def test_untraceable_keyboard_cache_lists_both_apps_without_claiming_parity(self):
        [f] = self.findings(*evidence(keyboard=[("email", "link@hyrule.test", None)]))
        self.assertEqual((f["apps"], f["parity"]), (["hyrule", "lorule"], False))

    def test_pasteboard_balance_is_medium(self):
        [f] = self.findings(*evidence(pasteboard=["balance"]))
        self.assertEqual((f["oracle_rule"], f["severity"]), ("SEC-PASTEBOARD", "medium"))

    def test_local_networking_is_low_and_arbitrary_loads_is_medium(self):
        found = self.findings(*evidence(ats={"hyrule": {"NSAllowsLocalNetworking": True},
                                             "lorule": {"NSAllowsArbitraryLoads": True}}))
        self.assertEqual(sorted((f["apps"][0], f["severity"]) for f in found), [("hyrule", "low"), ("lorule", "medium")])

    def test_accepted_risk_covers_slice2_rules_too(self):
        report, risks = evidence(ats={"hyrule": {"NSAllowsLocalNetworking": True}})
        risks["risks"].append({"id": "AR-99", "rule": "SEC-ATS", "match": ["NSAllowsLocalNetworking"], "title": "t",
                               "reason": "r", "owner": "o", "accepted": "2026-12-20", "review_by": "2099-01-01"})
        [f] = self.findings(report, risks)
        self.assertEqual(f["severity"], "info")
        self.assertIn("AR-99", f["title"])


if __name__ == "__main__":
    unittest.main()
