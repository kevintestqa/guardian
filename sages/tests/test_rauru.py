"""LRL-26: Rauru's rules fire on the evidence they should, and stay quiet on evidence that's fine.

Run from the repo root:  python3 -m unittest discover -s sages/tests -t . -v
Synthetic Temple of Time evidence plants each problem, like LRL-8 planted bugs for the Mirror.
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from sages.run import REPO, run

BRAIN = f"python3 {REPO / 'sages/brains/rauru.py'}"


def metric(mean, rsd=1.0):
    return {"unit": "s", "meaning": "test", "samples": [mean] * 5, "mean": mean, "min": mean, "max": mean,
            "rsdPercent": rsd}


def evidence(hyrule, lorule, *, profile=None, builds=("Release", "Release"), platform="iOS"):
    """hyrule/lorule: (first_frame_s, to_login_s, memory_peak_kB, noise_rsd). profile: ((cpu, span), (cpu, span))."""
    apps = {}
    for app, (first, login, mem, rsd) in (("hyrule", hyrule), ("lorule", lorule)):
        apps[app] = {"launch_os_first_frame": metric(first, rsd), "launch_to_login_screen": metric(login),
                     "memory_peak": metric(mem)}
    report = {"kind": "temple-of-time", "device": "Test Phone / iOS 26.5", "platform": platform, "commit": "test",
              "builds": {"hyrule": {"configuration": builds[0], "verifiedBy": "test"},
                         "lorule": {"configuration": builds[1], "verifiedBy": "test"}},
              "apps": apps}
    files = {"perf-report.json": report}
    if profile:
        files["perf-profile.json"] = {"apps": {
            app: {"cpu_ms": {"mean": cpu}, "busy_span_ms": {"mean": span}}
            for app, (cpu, span) in zip(("hyrule", "lorule"), profile)}}
    return files


class RauruTests(unittest.TestCase):
    def setUp(self):
        self.src = Path(tempfile.mkdtemp(prefix="rauru-evidence-"))
        self.out = Path(tempfile.mkdtemp(prefix="rauru-out-"))

    def tearDown(self):
        shutil.rmtree(self.src, ignore_errors=True)
        shutil.rmtree(self.out, ignore_errors=True)

    def write(self, files):
        for name, data in files.items():
            (self.src / name).write_text(json.dumps(data))

    def rules(self, files):
        self.write(files)
        code = run("rauru", BRAIN, self.src, self.out)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.out / "run.json").read_text())["verdict"], "VALID")
        self.assertEqual((self.out / "rejected.jsonl").read_text(), "")
        return sorted(json.loads(l)["oracle_rule"] for l in (self.out / "accepted.jsonl").read_text().splitlines())

    def test_slower_and_heavier_rewrite_fails_launch_and_memory_parity(self):
        files = evidence((0.8, 3.9, 40000, 1), (1.2, 4.5, 50000, 1), profile=((300, 900), (600, 2000)))
        self.assertEqual(self.rules(files), ["PERF-LAUNCH-PARITY", "PERF-MEMORY-PARITY"])

    def test_debug_build_and_noisy_samples_are_flagged(self):
        files = evidence((1.0, 4.0, 40000, 25), (1.0, 4.0, 40000, 1), builds=("Debug", "Release"))
        self.assertEqual(self.rules(files), ["PERF-BUILD-CONFIG", "PERF-NOISY"])

    def test_faster_lighter_rewrite_on_a_device_produces_no_findings(self):
        files = evidence((1.2, 4.5, 50000, 1), (0.8, 3.9, 40000, 1), profile=((600, 2000), (300, 900)))
        self.assertEqual(self.rules(files), [])

    def test_disagreeing_launch_methods_are_inconclusive(self):
        files = evidence((0.84, 3.95, 49600, 1), (1.24, 4.38, 39100, 1), profile=((669, 2140), (314, 1210)))
        self.assertEqual(self.rules(files), ["PERF-METHOD-DISAGREEMENT"])

    def test_simulator_evidence_is_refused(self):
        """D9: the real LRL-26 evidence was measured on a simulator, so Rauru never gets to read it."""
        self.assertEqual(run("rauru", BRAIN, REPO / "evidence" / "LRL-26", self.out), 2)
        self.write(evidence((1.0, 4.0, 40000, 1), (1.0, 4.0, 40000, 1), platform="iOS Simulator"))
        self.assertEqual(run("rauru", BRAIN, self.src, self.out), 2)
        self.assertFalse((self.out / "accepted.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
