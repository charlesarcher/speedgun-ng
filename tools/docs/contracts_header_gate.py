#!/usr/bin/env python3
"""Refuse a contract header that includes a non-standard header.

Reads <root>/include/speedgun-ng/dbc.hpp. The contract header stands on the
standard library alone, so every include names a standard header: no
speedgun-ng prefix, no directory separator, and no dot. Exit 0 clean, 1 with
a finding, 2 on a usage error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

INCLUDE = re.compile(r"^#\s*include\s+[<\"]([^>\"]+)", re.M)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: contracts_header_gate.py <root>", file=sys.stderr)
        return 2
    header = Path(args[0]) / "include" / "speedgun-ng" / "dbc.hpp"
    if not header.is_file():
        print(f"contracts_header_gate: {header} is missing", file=sys.stderr)
        return 2
    includes = INCLUDE.findall(header.read_text(encoding="utf-8", errors="ignore"))
    if not includes:
        print("the contract header names no includes")
        return 1
    foreign = [value for value in includes
               if value.startswith("speedgun-ng/")
               or "/" in value or "\\" in value or "." in value]
    if foreign:
        print("the contract header includes a non-standard header: "
              + ", ".join(sorted(set(foreign))))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
