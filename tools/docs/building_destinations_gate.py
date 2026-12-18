#!/usr/bin/env python3
"""Check the building page carries the two destination sections.

Reads <root>/docs/pages/building.md. The page carries the Dependency
re-pinning and Quality gates sections. Exit 0 clean, 1 with a finding,
2 on a usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: building_destinations_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / "docs" / "pages" / "building.md"
    if not path.is_file():
        print(f"building_destinations_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = []
    if "## Dependency re-pinning" not in text:
        hits.append("Dependency re-pinning section")
    if "## Quality gates" not in text:
        hits.append("Quality gates section")
    if hits:
        print("the building page omits the destination sections: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
