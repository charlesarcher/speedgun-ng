#!/usr/bin/env python3
"""Check the building page bootstrap instructions.

Reads <root>/docs/pages/building.md. The bootstrap section gives
Debian-family and RPM-family instructions and no macOS package-manager
instruction. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path

DEBIAN = ("Debian-family", "apt-get install")
RPM = ("RPM-family", "dnf install")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: building_bootstrap_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / "docs" / "pages" / "building.md"
    if not path.is_file():
        print(f"building_bootstrap_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = []
    if "Debian-family" not in text or "apt-get install" not in text:
        hits.append("Debian-family apt-get install")
    if "RPM-family" not in text or "dnf install" not in text:
        hits.append("RPM-family dnf install")
    if "brew install" in text:
        hits.append("brew install")
    if hits:
        print("the building bootstrap page is incomplete: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
