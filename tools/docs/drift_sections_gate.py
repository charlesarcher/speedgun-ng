#!/usr/bin/env python3
"""Check the drift gate carries both noise titles and its measured caps.

Reads <root>/tools/docs/example_drift.py. The titles Host noise pre-check and
Noise tracer stand in it, and SECTION_LINE_CAP is 25 and PAGE_LINE_CAP is
1004. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path

REQUIRED = ("Host noise pre-check", "Noise tracer",
            "SECTION_LINE_CAP = 25", "PAGE_LINE_CAP = 1004")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: drift_sections_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / "tools" / "docs" / "example_drift.py"
    if not path.is_file():
        print(f"drift_sections_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    missing = [token for token in REQUIRED if token not in text]
    if missing:
        print("the drift gate sections and caps are incomplete: " + ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
