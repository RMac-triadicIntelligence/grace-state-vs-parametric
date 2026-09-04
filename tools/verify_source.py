#!/usr/bin/env python3
"""Verify the normalized source file against the exact supplied upload."""

import hashlib
import json
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    record = json.loads((root / "provenance/source_manifest.json").read_text(encoding="utf-8"))
    path = root / record["repository_path"]
    if not path.is_file():
        print("Reference source is missing.")
        return 1
    data = path.read_bytes()
    matches = len(data) == record["bytes"] and hashlib.sha256(data).hexdigest() == record["sha256"]
    print("Source matches the original upload." if matches else "Source differs from the original upload.")
    return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
