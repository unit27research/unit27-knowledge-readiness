#!/usr/bin/env python3
"""Verify a built wheel contains the expected Knowledge Readiness files."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path


EXPECTED = {
    "knowledge_readiness/__init__.py",
    "knowledge_readiness/cli.py",
    "knowledge_readiness/core.py",
}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: verify_wheel.py PATH_TO_WHEEL", file=sys.stderr)
        return 2
    wheel = Path(argv[1])
    if not wheel.exists():
        print(f"wheel not found: {wheel}", file=sys.stderr)
        return 2
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
    missing = [path for path in EXPECTED if path not in names]
    if missing:
        print(f"missing wheel files: {', '.join(missing)}", file=sys.stderr)
        return 1
    print("wheel verification passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
