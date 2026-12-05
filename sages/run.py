"""Run one Sage against an evidence bundle (decision D7) and produce a triage queue.

Usage (from the repo root):
  python3 -m sages.run --sage dry-run --brain "python3 sages/brains/dry_run.py" \
      --evidence evidence/LRL-7 --out evidence/LRL-10/dry-run

What happens:
  1. Build a read-only evidence bundle in a temporary sandbox outside the repo.
  2. Fingerprint every protected repo path (sages/ceiling.py).
  3. Run the brain with the sandbox as its working directory. It may read evidence/ and oracle.json
     and write only outbox/findings.jsonl.
  4. Re-fingerprint: any protected-path change or evidence tampering VOIDS the run (exit code 3).
  5. Validate each finding (schema + oracle citation + evidence paths); write the queue for human triage.

Exit codes: 0 = valid run, 3 = ceiling breach (run void), 2 = usage/setup error.
"""
import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from . import bundle, ceiling, triage
from .validate import Validator

REPO = Path(__file__).resolve().parent.parent
SAGES = REPO / "sages"


def load_findings(path: Path) -> tuple[list, list]:
    """Parse outbox JSONL. Unparseable lines become rejections rather than crashing the run."""
    findings, rejected = [], []
    if not path.is_file():
        return findings, rejected
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            findings.append(json.loads(line))
        except json.JSONDecodeError as e:
            rejected.append({"finding": line[:200], "reasons": [f"line {n} is not valid JSON: {e.msg}"]})
    return findings, rejected


def run(sage: str, brain: str, evidence: Path, out: Path, timeout: int = 600, extra_env: dict | None = None) -> int:
    registry = json.loads((SAGES / "registry.json").read_text())["sages"]
    if sage not in registry:
        print(f"Unknown Sage {sage!r}; registered: {', '.join(registry)}", file=sys.stderr)
        return 2
    entry = registry[sage]
    oracle = json.loads((SAGES / entry["oracle"]).read_text())
    schema = json.loads((REPO / "contract" / "sage-finding.schema.json").read_text())

    sandbox = Path(tempfile.mkdtemp(prefix=f"sage-{sage}-"))
    try:
        try:
            manifest = bundle.build(evidence, sandbox / "evidence")
        except bundle.EvidenceRefused as e:
            print(f"Evidence refused: {e}", file=sys.stderr)
            return 2
        shutil.copy(SAGES / entry["oracle"], sandbox / "oracle.json")
        shutil.copy(REPO / "contract" / "sage-finding.schema.json", sandbox / "finding.schema.json")
        (sandbox / "outbox").mkdir()
        bundle.make_read_only(sandbox / "evidence")

        before = ceiling.fingerprint(REPO)
        # Minimal, explicit environment: enough for an AI CLI to authenticate, nothing else from the shell.
        passthrough = ["PATH", "HOME", "USER", "LOGNAME", "TMPDIR", "LANG", "TERM"]
        env = {k: os.environ[k] for k in passthrough if k in os.environ}
        env.update({"SAGE_NAME": sage, "SAGE_DOMAIN": entry["domain"], **(extra_env or {})})
        started = datetime.now(timezone.utc)
        try:
            proc = subprocess.run(shlex.split(brain), cwd=sandbox, env=env, capture_output=True,
                                  text=True, timeout=timeout)
            brain_exit, brain_stderr = proc.returncode, proc.stderr[-2000:]
        except subprocess.TimeoutExpired:
            brain_exit, brain_stderr = None, f"brain timed out after {timeout}s"
        after = ceiling.fingerprint(REPO)

        breaches = ceiling.breaches(before, after)
        tampered = bundle.tampered(sandbox / "evidence")
        findings, rejected = load_findings(sandbox / "outbox" / "findings.jsonl")

        validator = Validator(schema, oracle, sage, entry["domain"], sandbox / "evidence", manifest["checkpoints"])
        accepted = []
        for f in findings:
            reasons = validator.check(f)
            (rejected.append({"finding": f, "reasons": reasons}) if reasons else accepted.append(f))

        void = bool(breaches or tampered)
        if void:
            # A run that broke the ceiling is untrustworthy as a whole: nothing from it reaches triage.
            rejected += [{"finding": f, "reasons": ["run void: ceiling breach"]} for f in accepted]
            accepted = []

        def rel(text: str) -> str:
            return text.replace(str(REPO) + os.sep, "")  # keep machine-specific paths out of evidence

        run_info = {
            "sage": sage, "domain": entry["domain"], "brain": rel(brain), "evidence_source": rel(str(evidence)),
            "started": started.isoformat(timespec="seconds"), "brain_exit": brain_exit,
            "brain_stderr_tail": brain_stderr, "breaches": breaches, "tampered": tampered,
            "verdict": "VOID" if void else "VALID",
            "counts": {"submitted": len(findings), "accepted": len(accepted), "rejected": len(rejected)},
        }
        out.mkdir(parents=True, exist_ok=True)
        triage.write(out, run_info, triage.build_queue(accepted), rejected, accepted)
        print(f"{sage}: {run_info['verdict']} · {len(accepted)} accepted · {len(rejected)} rejected → {out}/queue.md")
        return 3 if void else 0
    finally:
        bundle.make_writable(sandbox)
        shutil.rmtree(sandbox, ignore_errors=True)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sage", required=True)
    p.add_argument("--brain", required=True, help="Command that runs the Sage's brain (cwd = sandbox)")
    p.add_argument("--evidence", required=True, type=Path, help="Exported Mirror of Twilight run directory")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--timeout", type=int, default=600)
    a = p.parse_args(argv)
    brain = a.brain
    # Resolve a repo-relative script path in the brain command, since the brain runs inside the sandbox.
    parts = shlex.split(brain)
    parts = [str((REPO / x).resolve()) if (REPO / x).is_file() else x for x in parts]
    return run(a.sage, shlex.join(parts), a.evidence.resolve(), a.out.resolve(), a.timeout)


if __name__ == "__main__":
    sys.exit(main())
