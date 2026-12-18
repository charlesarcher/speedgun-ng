#!/usr/bin/env python3
"""Refuse a macro name that also stands as an enum constant.

Walks <root>/include for C++ headers, collects every #define name and every
all-caps enum constant, and exits 1 when the two sets intersect: one spelling
would then name two things. Exit 0 clean, 2 on a usage error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: macro_collision_gate.py <root>", file=sys.stderr)
        return 2
    include = Path(args[0]) / "include"
    macros: set[str] = set()
    enum_names: set[str] = set()
    for path in sorted(include.rglob("*.hpp")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        macros.update(re.findall(r"^\s*#\s*define\s+([A-Za-z_]\w*)", text, re.M))
        for body in re.findall(r"enum\s+(?:class\s+)?\w+\s*[:{]?[^}]*\}", text, re.S):
            enum_names.update(re.findall(r"\b([A-Z][A-Z0-9_]{2,})\b", body))
    hits = sorted(macros & enum_names)
    if hits:
        print("macro names that also stand as enum constants: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
