#!/usr/bin/env python3
"""Render a Mirror of Twilight mirror-report.json as a readable Markdown report.

Usage: scripts/mirror-report.py <mirror-report.json> [--checkpoints contract/checkpoints.json ...]
                                [--meta key=value ...] > mirror-report.md

Layout (readable in ~30 seconds): verdict and counts first, then only the findings,
then every checkpoint's full values folded into <details> blocks.
"""
import json
import sys

ABSENT = "<absent>"


def cell(value):
    """Escape a value for a Markdown table cell."""
    if value is None:
        return "–"
    text = str(value).replace("|", "\\|")
    return f"`{text}`" if text.startswith("<") else text


def render(report, meta):
    summary = report["summary"]
    allowed = set(report.get("allowedParityDiffs", ["app_title"]))
    findings = [f for cp in report["checkpoints"] for f in cp["findings"]]
    spec = summary["specViolations"]
    parity = summary["parityDiffs"]
    verdict = "✅ PASS" if not findings else "❌ FAIL"

    out = [
        "# Mirror of Twilight: parity report",
        "",
        f"## {verdict}: {summary['checkpoints']} checkpoints · {spec} spec violation{'s' * (spec != 1)} · "
        f"{parity} parity diff{'s' * (parity != 1)}",
        "",
        "| | |",
        "|---|---|",
        f"| Device | {report['device']} |",
        f"| Variant | {report.get('variant', 'standard')}"
        f"{' (' + ' '.join(report['launchArguments']) + ')' if report.get('launchArguments') else ''} |",
        f"| Generated | {report['generatedAt']} |",
    ]
    for key, value in meta.items():
        out.append(f"| {key} | {value} |")

    out += ["", "**How to read this:** `SPEC_VIOLATION` = an app doesn't match `contract/checkpoints.json`. "
            "`PARITY_DIFF` = Hyrule (RN) and Lorule (SwiftUI) show different things. Both are checked at every "
            "checkpoint (decision D6)."]

    out += ["", "## Findings", ""]
    if findings:
        out += ["| Kind | Checkpoint | ID | App | Expected | Hyrule | Lorule |",
                "|---|---|---|---|---|---|---|"]
        for f in findings:
            out.append(f"| {f['kind']} | {f['checkpoint']} | `{f['id']}` | {f['app'].capitalize() if f.get('app') else 'Hyrule ≠ Lorule'} "
                       f"| {cell(f.get('expected'))} | {cell(f.get('hyrule'))} | {cell(f.get('lorule'))} |")
    else:
        out.append("None: every checkpoint matched the spec in both apps, and the apps matched each other.")

    interruptions = report.get("interruptions", {})
    out += ["", "## System prompts dismissed during the run", ""]
    if any(interruptions.values()):
        out.append("These are iOS prompts, not app behavior. They're listed so nothing is hidden.")
        out.append("")
        for app, events in sorted(interruptions.items()):
            for event in events:
                out.append(f"- **{app}:** {event}")
    else:
        out.append("None.")

    out += ["", "## Checkpoints", ""]
    for cp in report["checkpoints"]:
        # Expected values come from the contract file passed with --checkpoints.
        expected = report.get("_expect", {}).get(cp["name"], {})
        bad = {f["id"] for f in cp["findings"]}
        icon = "❌" if cp["findings"] else "✅"
        ids = sorted(set(cp["hyrule"]) | set(cp["lorule"]) | set(expected))
        out.append(f"<details><summary>{icon} <b>{cp['name']}</b> · {len(ids)} IDs · "
                   f"{len(cp['findings'])} finding{'s' * (len(cp['findings']) != 1)}</summary>")
        out += ["", "| ID | Expected | Hyrule | Lorule | Result |", "|---|---|---|---|---|"]
        for id_ in ids:
            h, l = cp["hyrule"].get(id_, ABSENT), cp["lorule"].get(id_, ABSENT)
            exp = expected.get(id_)
            if id_ in bad:
                result = "❌"
            elif id_ in allowed and h != l:
                result = "ℹ️ allowed diff"
            else:
                result = "✅"
            out.append(f"| `{id_}` | {cell(exp)} | {cell(h)} | {cell(l)} | {result} |")
        out += ["", "</details>", ""]

    return "\n".join(out) + "\n"


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    report = json.load(open(argv[0]))
    meta = {}
    args = argv[1:]
    while args:
        flag = args.pop(0)
        if flag == "--meta" and args:
            key, _, value = args.pop(0).partition("=")
            meta[key] = value
        elif flag == "--checkpoints" and args:
            # checkpoints.json, boundaries.json (rows + cashEdgePurchase) or locales.json (rows per locale);
            # repeat the flag to merge several.
            contract = json.load(open(args.pop(0)))
            cps = contract.get("checkpoints", []) + contract.get("rows", []) \
                + contract.get("cashEdgePurchase", {}).get("checkpoints", []) \
                + [row for loc in contract.get("locales", []) for row in loc["rows"]]
            report.setdefault("_expect", {}).update({c["name"]: c["expect"] for c in cps})
            if "allowedParityDiffs" in contract:
                report["allowedParityDiffs"] = contract["allowedParityDiffs"]
        else:
            sys.exit(f"Unknown argument: {flag}")
    sys.stdout.write(render(report, meta))


if __name__ == "__main__":
    main(sys.argv[1:])
