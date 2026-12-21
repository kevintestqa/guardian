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

# What was tested (release-decision.py refuses evidence whose fingerprint differs from the release tree).
# Export right after the gate run, before editing anything.
fingerprint="$(python3 "$root/scripts/fingerprint.py" --json)"
# Which build of each app was tested (D17): an Xcode Debug build ships a <name>.debug.dylib next to the binary.
build() {
  local app; app="$(xcrun simctl get_app_container booted "$1" app 2>/dev/null)" || { echo "not installed"; return; }
  if compgen -G "$app/*.debug.dylib" > /dev/null; then echo Debug; else echo Release; fi
}
python3 - "$out/gate-run.json" "$fingerprint" "$commit" "$(build com.lorule.hyrule)" "$(build com.lorule.native)" <<'PY'
import json, sys, datetime
fp = json.loads(sys.argv[2])
json.dump({"fingerprint": fp["fingerprint"], "files": fp["files"], "inputs": fp["inputs"], "commitAtExport": sys.argv[3],
           "builds": {"hyrule": sys.argv[4], "lorule": sys.argv[5]},
           "exportedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
          open(sys.argv[1], "w"), indent=2)
PY

for report in "$out"/mirror-report*.json; do
  # The pseudo run's expected values are the generated en-XA ones; passed last so they win by checkpoint name.
  extra=()
  [[ "$(basename "$report")" == "mirror-report-pseudo.json" ]] && extra=(--checkpoints "$root/contract/checkpoints-pseudo.json")
  python3 "$root/scripts/mirror-report.py" "$report" \
    --checkpoints "$root/contract/checkpoints.json" \
    --checkpoints "$root/contract/boundaries.json" \
    --checkpoints "$root/contract/locales.json" \
    --meta "Hyrule (RN) version=$(version com.lorule.hyrule || true)" \
    --meta "Lorule (SwiftUI) version=$(version com.lorule.native || true)" \
    --meta "Repo commit at export=$commit" \
    --meta "Tested-tree fingerprint=$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["fingerprint"][:16])' "$fingerprint")" \
    ${extra[@]+"${extra[@]}"} \
    > "${report%.json}.md"
  echo "Wrote ${report%.json}.md"
done
