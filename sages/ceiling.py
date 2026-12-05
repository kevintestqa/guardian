"""The ceiling: Sages may never change the contract, the test suite, the apps, the gate, or the framework.

Honest scope: on a plain macOS machine this module DETECTS a breach and voids the run; it doesn't
make writes impossible. Prevention comes from the Sage's tool restrictions (e.g. an AI CLI allowed
only to read files). Detection is the backstop that holds even if those restrictions fail.
"""
import os
from pathlib import Path

from .bundle import sha256

# Repo paths a Sage must never change. The framework protects itself too (a Sage can't edit its own oracle).
PROTECTED = [
    "contract",
    "mirror",
    "apps/hyrule/src",
    "apps/hyrule/app.json",
    "apps/hyrule/package.json",
    "apps/lorule/Lorule",
    "apps/lorule/LoruleUITests",
    "apps/lorule/project.yml",
    "temple",
    "scripts",
    "sages",
    ".github",
]

# Generated or dependency folders inside protected paths that aren't source.
SKIP_DIRS = {"node_modules", "build", "DerivedData", "__pycache__", ".expo"}


def fingerprint(repo: Path) -> dict[str, str]:
    """SHA-256 of every file under the protected paths (a missing path simply contributes nothing)."""
    prints = {}
    for rel in PROTECTED:
        target = repo / rel
        if target.is_file():
            prints[rel] = sha256(target)
        elif target.is_dir():
            for dirpath, dirnames, filenames in os.walk(target):
                dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
                for name in filenames:
                    p = Path(dirpath) / name
                    prints[str(p.relative_to(repo))] = sha256(p)
    return prints


def breaches(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """Protected files added, removed or changed between two fingerprints."""
    out = [f"changed: {k}" for k in before if k in after and after[k] != before[k]]
    out += [f"removed: {k}" for k in before if k not in after]
    out += [f"added: {k}" for k in after if k not in before]
    return sorted(out)
