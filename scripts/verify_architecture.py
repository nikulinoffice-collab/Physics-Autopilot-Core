#!/usr/bin/env python3
"""Verify the frozen STEP03 originals against independent pinned SHA-256 values."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs" / "baseline"
EXPECTED = {
    "01_MASTER_PLAN_V1.0.md": (9416, "42cddc0f3d25ef87d98520502b700c6ffc562a9e89a4cf44b4fa7a57071c8fcb"),
    "02_ROADMAP_V1.0.md": (15044, "08140ef25a00cc30ab3087a0bb7aa330cf9f20791cd28e8f7708ff396f58f0a8"),
    "03_ARCHITECTURE_V3.0.md": (16450, "cba3be199e6fd579e0336eb66fb6d34fb9758c175eb547f0077390d754f67a2f"),
    "04_INTEGRATION_MANIFEST_R1.md": (11689, "8435dd44a18082637cf18c256c1123f2fb23b63a1042a094f90cb89cecd29351"),
}

def main():
    errors = []
    try:
        manifest = json.loads((BASE / "05_BASELINE_CHECKSUMS.json").read_text(encoding="utf-8"))
        recorded = manifest["files"]
        expected_records = {n: {"bytes": b, "sha256": h} for n, (b, h) in EXPECTED.items()}
        if recorded != expected_records or manifest.get("baseline") != "PA-STEP03-V1.0":
            errors.append("Manifest differs from pinned baseline")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Unreadable baseline manifest: {exc}")
    for name, (size, digest) in EXPECTED.items():
        try:
            path = BASE / name
            if path.is_symlink() or not path.is_file():
                raise OSError("not a regular baseline file")
            data = path.read_bytes()
            if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                errors.append(f"Baseline drift: {name}")
            else:
                print(f"PASS {name}")
        except OSError as exc:
            errors.append(f"{name}: {exc}")
    for name in ("AGENTS.md", "docs/ARCHITECTURE_GOVERNANCE.md"):
        path = ROOT / name
        if not path.is_file() or path.is_symlink() or not path.stat().st_size:
            errors.append(f"Missing governance file: {name}")
    if errors:
        for error in errors:
            print(f"FAIL {error}", file=sys.stderr)
        return 1
    print("PASS frozen STEP03 baseline and governance presence (not semantic conformance)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
