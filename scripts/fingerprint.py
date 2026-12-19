#!/usr/bin/env python3
"""Fingerprint what the release gate tests: one SHA-256 over every file that can change a gate result.

Usage: scripts/fingerprint.py           print the fingerprint and file count
       scripts/fingerprint.py --json    the same as JSON

Covers the apps' sources, the contract and the Mirror, as they are on disk (committed or not), minus
anything git ignores (build output, generated Xcode projects, node_modules). mirror-export.sh records it
with every gate run; release-decision.py recomputes it and refuses evidence from a different tree. Unlike
a commit hash it is the same before and after the evidence itself is committed, and it can't vouch for
uncommitted edits that weren't tested.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ["apps/hyrule", "apps/lorule", "contract", "mirror"]


def tested_files():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard", "-z", "--", *INPUTS],
                         capture_output=True, text=True, check=True).stdout
    return sorted(p for p in out.split("\0") if p and (ROOT / p).is_file())


def fingerprint():
    h = hashlib.sha256()
    files = tested_files()
    for rel in files:
        h.update(rel.encode() + b"\0" + hashlib.sha256((ROOT / rel).read_bytes()).digest())
    return h.hexdigest(), len(files)


if __name__ == "__main__":
    digest, count = fingerprint()
    if "--json" in sys.argv:
        print(json.dumps({"fingerprint": digest, "files": count, "inputs": INPUTS}))
    else:
        print(f"{digest}  ({count} files: {', '.join(INPUTS)})")
