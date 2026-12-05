#!/usr/bin/env python3
"""Compare a Mirror of Twilight report's findings with an expected-findings file.

Usage: scripts/check-findings.py <mirror-report.json> <expected-findings.json>

Passes (exit 0) only if the findings match exactly: every expected finding is present
and nothing unexpected was reported. Prints a per-experiment table either way.
"""
import json
import sys


def key(kind, checkpoint, id_, app):
    return (kind, checkpoint, id_, app)


def main(report_path, expected_path):
    report = json.load(open(report_path))
    expected = json.load(open(expected_path))["experiments"]

    actual = {
        key(f["kind"], f["checkpoint"], f["id"], f.get("app"))
        for cp in report["checkpoints"]
        for f in cp["findings"]
    }
    details = {
        key(f["kind"], f["checkpoint"], f["id"], f.get("app")): f
        for cp in report["checkpoints"]
        for f in cp["findings"]
    }

    ok = True
    accounted = set()
    for name, items in expected.items():
        print(f"\n## {name}")
        print("| Result | Kind | Checkpoint | ID | App | Hyrule | Lorule |")
        print("|---|---|---|---|---|---|---|")
        for item in items:
            k = key(*item)
            accounted.add(k)
            found = k in actual
            ok &= found
            f = details.get(k, {})
            print(f"| {'✅ caught' if found else '❌ MISSED'} | {k[0]} | {k[1]} | `{k[2]}` | {k[3] or '-'} "
                  f"| {f.get('hyrule', '')} | {f.get('lorule', '')} |")

    unexpected = sorted(actual - accounted, key=lambda k: (k[1], k[2], k[0], k[3] or ""))
    print("\n## Unexpected findings")
    if unexpected:
        ok = False
        for k in unexpected:
            print(f"- ❌ {k[0]} @ {k[1]} · `{k[2]}` ({k[3] or 'both'})")
    else:
        print("- none ✅")

    print(f"\n**Overall: {'PASS: every planted bug caught and classified correctly' if ok else 'FAIL'}**")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
