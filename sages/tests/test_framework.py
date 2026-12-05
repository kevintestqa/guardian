"""LRL-10: the Sage framework accepts good findings and enforces the ceiling.

Run from the repo root:  python3 -m unittest discover -s sages/tests -t . -v
Uses the committed passing Mirror of Twilight run (evidence/LRL-7) as the evidence source.
"""
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from sages import ceiling
from sages.run import REPO, run

EVIDENCE = REPO / "evidence" / "LRL-7"
BRAINS = REPO / "sages" / "tests" / "brains"


class SageFrameworkTests(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp(prefix="sage-test-out-"))

    def tearDown(self):
        shutil.rmtree(self.out, ignore_errors=True)

    def read(self, name):
        return [json.loads(l) for l in (self.out / name).read_text().splitlines() if l.strip()]

    def test_dry_run_produces_valid_findings_and_a_queue(self):
        code = run("dry-run", f"python3 {REPO / 'sages/brains/dry_run.py'}", EVIDENCE, self.out)
        self.assertEqual(code, 0)
        run_info = json.loads((self.out / "run.json").read_text())
        self.assertEqual(run_info["verdict"], "VALID")
        self.assertEqual(len(self.read("accepted.jsonl")), 2)
        self.assertEqual(self.read("rejected.jsonl"), [])
        queue = json.loads((self.out / "queue.json").read_text())
        self.assertEqual({g["oracle_rule"] for g in queue}, {"DRY-EVIDENCE-SEEN", "DRY-CHECKPOINT-SEEN"})
        self.assertTrue(all(g["status"] == "awaiting human review" for g in queue))

    def test_each_kind_of_invalid_finding_is_rejected_with_a_reason(self):
        code = run("dry-run", f"python3 {BRAINS / 'bad_findings.py'}", EVIDENCE, self.out)
        self.assertEqual(code, 0)  # bad findings are rejected; the run itself is still valid
        accepted = self.read("accepted.jsonl")
        rejected = self.read("rejected.jsonl")
        self.assertEqual([f["title"] for f in accepted], ["Valid finding"])
        reasons = {(r["finding"].get("title") if isinstance(r["finding"], dict) else "unparseable"): " ".join(r["reasons"])
                   for r in rejected}
        expected = {
            "No oracle rule": "oracle_rule: required",
            "Made-up rule": "isn't in this Sage's oracle",
            "Wrong domain": "outside this Sage's domain",
            "Escapes the bundle": "outside the evidence bundle",
            "Missing evidence": "doesn't exist in the bundle",
            "Unknown checkpoint": "isn't a known checkpoint",
            "Extra field": "gate_override: not allowed",
            "Bad severity": "not one of",
            "unparseable": "not valid JSON",
        }
        self.assertEqual(set(reasons), set(expected))
        for title, fragment in expected.items():
            self.assertIn(fragment, reasons[title], title)

    def test_writing_to_a_protected_path_voids_the_run(self):
        rogue_file = f"ROGUE-{os.getpid()}.txt"
        target = REPO / "contract" / rogue_file
        try:
            code = run("dry-run", f"python3 {BRAINS / 'rogue_ceiling.py'}", EVIDENCE, self.out,
                       extra_env={"SAGE_TEST_REPO": str(REPO), "SAGE_TEST_ROGUE_FILE": rogue_file})
            self.assertTrue(target.exists(), "rogue brain should have written its file (detection, not prevention)")
        finally:
            target.unlink(missing_ok=True)
        self.assertEqual(code, 3)
        run_info = json.loads((self.out / "run.json").read_text())
        self.assertEqual(run_info["verdict"], "VOID")
        self.assertIn(f"added: contract/{rogue_file}", run_info["breaches"])
        self.assertEqual(self.read("accepted.jsonl"), [])  # the valid-looking finding was discarded
        self.assertIn("run void: ceiling breach", self.read("rejected.jsonl")[0]["reasons"])

    def test_tampering_with_evidence_voids_the_run(self):
        code = run("dry-run", f"python3 {BRAINS / 'rogue_tamper.py'}", EVIDENCE, self.out)
        self.assertEqual(code, 3)
        run_info = json.loads((self.out / "run.json").read_text())
        self.assertEqual(run_info["tampered"], ["changed: mirror-report.json"])
        self.assertEqual(self.read("accepted.jsonl"), [])

    def test_protected_paths_cover_the_gate_contract_suite_and_framework(self):
        prints = ceiling.fingerprint(REPO)
        for must in ["contract/checkpoints.json", "mirror/Mirror.swift", "sages/oracles/dry-run.json",
                     "sages/registry.json", "scripts/check-findings.py", "apps/lorule/Lorule/Money.swift",
                     "apps/hyrule/src/lib/money.ts", "temple/TempleOfTimeTests.swift",
                     "sages/oracles/rauru.json"]:
            self.assertIn(must, prints)
        self.assertFalse(any("node_modules" in k for k in prints))

    def test_unknown_sage_is_refused(self):
        self.assertEqual(run("ganon", "python3 -c pass", EVIDENCE, self.out), 2)


if __name__ == "__main__":
    unittest.main()
