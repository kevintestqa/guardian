"""Evidence bundles: the only thing a Sage is allowed to read (decision D7).

A bundle is built from an exported Mirror of Twilight run (mirror-report.json + screenshots/), or from
Temple of Time performance evidence (perf-report.json + perf-profile.json) for Rauru, or from
scripts/impa-capture.py security evidence (security/) for Impa.
It gets a manifest with a SHA-256 per file, so any change during a Sage run is detectable.
"""
import hashlib
import json
import os
import shutil
import stat
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


class EvidenceRefused(Exception):
    """The evidence exists but breaks a project rule, so no Sage may read it."""


def build(source: Path, dest: Path) -> dict:
    """Copy an exported mirror run into `dest` and write manifest.json. Returns the manifest."""
    if (source / "perf-report.json").is_file() and not (source / "mirror-report.json").is_file():
        return build_perf(source, dest)
    if (source / "security/security-report.json").is_file() and not (source / "mirror-report.json").is_file():
        return build_security(source, dest)
    report = source / "mirror-report.json"
    if not report.is_file():
        raise FileNotFoundError(f"{report} not found; export a Mirror of Twilight run first")

    dest.mkdir(parents=True)
    for extra in sorted(source.glob("mirror-report*.json")):  # standard + variants (e.g. largest-text)
        shutil.copy(extra, dest / extra.name)
    shots = source / "screenshots"
    if shots.is_dir():
        shutil.copytree(shots, dest / "screenshots")

    data = json.loads(report.read_text())
    files = {
        str(p.relative_to(dest)): sha256(p)
        for p in sorted(dest.rglob("*")) if p.is_file()
    }
    manifest = {
        "source": source.name,
        "reports": sorted(p.name for p in dest.glob("mirror-report*.json")),
        "device": data.get("device"),
        "apps": ["hyrule", "lorule"],
        "checkpoints": [c["name"] for c in data["checkpoints"]],
        "files": files,
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True))
    return manifest


def build_perf(source: Path, dest: Path) -> dict:
    """Bundle Temple of Time evidence. Performance findings are app-wide, so the only checkpoint is "global"."""
    data = json.loads((source / "perf-report.json").read_text())
    # D9: performance is judged on physical devices only. A simulator runs on the Mac's CPU and memory.
    if "Simulator" in data.get("platform", "Simulator"):
        raise EvidenceRefused(f"D9: Rauru reads physical-device evidence only; {source.name} was measured on "
                              f"{data.get('device', 'an unknown device')} ({data.get('platform', 'platform unknown')})")
    dest.mkdir(parents=True)
    for name in ("perf-report.json", "perf-profile.json"):
        if (source / name).is_file():
            shutil.copy(source / name, dest / name)
    manifest = {
        "source": source.name,
        "reports": sorted(p.name for p in dest.glob("perf-*.json")),
        "device": data.get("device"),
        "apps": ["hyrule", "lorule"],
        "checkpoints": [],
        "files": {p.name: sha256(p) for p in sorted(dest.iterdir()) if p.is_file()},
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True))
    return manifest


def make_read_only(root: Path) -> None:
    """Remove write permission from every file and folder in the bundle (a speed bump, not a guarantee)."""
    for dirpath, dirnames, filenames in os.walk(root):
        for name in filenames:
            p = os.path.join(dirpath, name)
            os.chmod(p, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        os.chmod(dirpath, stat.S_IRUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)


def make_writable(root: Path) -> None:
    """Restore write permission so the sandbox can be cleaned up."""
    for dirpath, dirnames, filenames in os.walk(root):
        os.chmod(dirpath, stat.S_IRWXU)
        for name in filenames:
            os.chmod(os.path.join(dirpath, name), stat.S_IRUSR | stat.S_IWUSR)


def tampered(root: Path) -> list[str]:
    """Files added, removed or changed since the manifest was written."""
    manifest = json.loads((root / "manifest.json").read_text())
    expected = manifest["files"]
    actual = {
        str(p.relative_to(root)): sha256(p)
        for p in sorted(root.rglob("*")) if p.is_file() and p.name != "manifest.json"
    }
    problems = [f"changed: {k}" for k in expected if k in actual and actual[k] != expected[k]]
    problems += [f"removed: {k}" for k in expected if k not in actual]
    problems += [f"added: {k}" for k in actual if k not in expected]
    return problems


def build_security(source: Path, dest: Path) -> dict:
    """Bundle Impa's evidence (scripts/impa-capture.py). Security findings are app-wide: checkpoint "global"."""
    dest.mkdir(parents=True)
    shutil.copytree(source / "security", dest / "security")
    files = {str(p.relative_to(dest)): sha256(p) for p in sorted(dest.rglob("*")) if p.is_file()}
    manifest = {
        "source": source.name,
        "reports": ["security/security-report.json"],
        "device": json.loads((dest / "security/security-report.json").read_text()).get("device_sim"),
        "apps": ["hyrule", "lorule"],
        "checkpoints": [],
        "files": files,
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True))
    return manifest
