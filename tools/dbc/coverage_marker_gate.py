#!/usr/bin/env python3
"""Fail when the coverage-exclusion marker total under source and include rises.

Counts each line that carries LCOV_EXCL under <root>/source and <root>/include,
compares the total with the recorded marker count, and names the count on a
refusal. Exit 0 within the recorded count, 1 above it, 2 on a usage fault or
missing roots.
"""
from __future__ import annotations

import sys
from pathlib import Path

RECORDED_MARKERS = 84
MARKER = "LCOV_EXCL"


def marker_total(root: Path) -> int:
    total = 0
    for base in ("source", "include"):
        directory = root / base
        for path in sorted(directory.rglob("*")):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            total += sum(1 for line in text.splitlines() if MARKER in line)
    return total


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: coverage_marker_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    for base in ("source", "include"):
        if not (root / base).is_dir():
            print(f"coverage_marker_gate: {root / base} is missing", file=sys.stderr)
            return 2
    total = marker_total(root)
    if total > RECORDED_MARKERS:
        print(f"coverage-exclusion marker count {total} exceeds the recorded {RECORDED_MARKERS}")
        return 1
    print(f"coverage-exclusion marker count {total} is within the recorded {RECORDED_MARKERS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
