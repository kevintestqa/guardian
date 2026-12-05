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
found = False
for test in json.load(open(tmp / "manifest.json")):
    for a in test["attachments"]:
        name, src = a["suggestedHumanReadableName"], tmp / a["exportedFileName"]
        if name.startswith("mirror-report"):
            shutil.copy(src, out / "mirror-report.json"); found = True
        elif name.startswith(("hyrule-", "lorule-")) and src.suffix == ".png":
            shutil.copy(src, out / "screenshots" / (name.rsplit("_0_", 1)[0] + ".png"))
if not found:
    sys.exit("mirror-report.json not found in the result bundle")
r = json.load(open(out / "mirror-report.json"))
print(f'{r["device"]}: {r["summary"]}')
PY

# App versions as installed on the booted simulator, and the repo state at export time.
version() {
  xcrun simctl appinfo booted "$1" 2>/dev/null | awk -F'"' '/CFBundleShortVersionString/ {print $2; exit}'
}
root="$(cd "$(dirname "$0")/.." && pwd)"
commit="$(git -C "$root" rev-parse --short HEAD)$(git -C "$root" diff --quiet || echo ' (uncommitted changes)')"

python3 "$root/scripts/mirror-report.py" "$out/mirror-report.json" \
  --checkpoints "$root/contract/checkpoints.json" \
  --meta "Hyrule (RN) version=$(version com.lorule.hyrule || true)" \
  --meta "Lorule (SwiftUI) version=$(version com.lorule.native || true)" \
  --meta "Repo commit at export=$commit" \
  > "$out/mirror-report.md"
echo "Wrote $out/mirror-report.md"
