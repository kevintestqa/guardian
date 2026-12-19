#!/usr/bin/env bash
# Export the Mirror of Twilight report (JSON + readable Markdown + checkpoint screenshots) from an
# .xcresult into evidence/.
# Usage: scripts/mirror-export.sh <path/to/Mirror.xcresult> <evidence/dir>
set -euo pipefail

result="${1:?path to .xcresult}"
out="${2:?evidence output dir}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

xcrun xcresulttool export attachments --path "$result" --output-path "$tmp" >/dev/null
mkdir -p "$out/screenshots"

python3 - "$tmp" "$out" <<'PY'
import json, shutil, sys, pathlib
tmp, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
reports = []
for test in json.load(open(tmp / "manifest.json")):
    for a in test["attachments"]:
        name, src = a["suggestedHumanReadableName"], tmp / a["exportedFileName"]
        base = name.rsplit("_0_", 1)[0]
        if base.startswith("mirror-report"):
            dest = out / (base if base.endswith(".json") else base + ".json")
            shutil.copy(src, dest); reports.append(dest)
        elif base.startswith(("hyrule-", "lorule-", "largest-text-", "boundaries-", "locales-", "pseudo-")) and src.suffix == ".png":
            shutil.copy(src, out / "screenshots" / (base + ".png"))
if not reports:
    sys.exit("no mirror-report*.json found in the result bundle")
for r in sorted(reports):
    d = json.load(open(r))
    print(f'{r.name} [{d.get("variant", "standard")}] {d["device"]}: {d["summary"]}')
PY

# App versions as installed on the booted simulator, and the repo state at export time.
version() {
  xcrun simctl appinfo booted "$1" 2>/dev/null | awk -F'"' '/CFBundleShortVersionString/ {print $2; exit}'
}
root="$(cd "$(dirname "$0")/.." && pwd)"
commit="$(git -C "$root" rev-parse --short HEAD)$(git -C "$root" diff --quiet || echo ' (uncommitted changes)')"

for report in "$out"/mirror-report*.json; do
  python3 "$root/scripts/mirror-report.py" "$report" \
    --checkpoints "$root/contract/checkpoints.json" \
    --checkpoints "$root/contract/boundaries.json" \
    --checkpoints "$root/contract/locales.json" \
    --meta "Hyrule (RN) version=$(version com.lorule.hyrule || true)" \
    --meta "Lorule (SwiftUI) version=$(version com.lorule.native || true)" \
    --meta "Repo commit at export=$commit" \
    > "${report%.json}.md"
  echo "Wrote ${report%.json}.md"
done
