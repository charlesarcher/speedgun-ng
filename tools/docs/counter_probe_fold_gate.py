#!/usr/bin/env python3
"""Refuse a counter-probe shape entry beside the example drift gate.

Reads <root>/test/CMakeLists.txt. The counter probe is a docs example with
its own expected report, so its shape entry folds into the example drift
gate: the folded entry must be absent and the drift entry must stand there.
Exit 0 clean, 1 with a finding, 2 on a usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path

FOLDED = "report_shape_counter_probe"
DRIFT = "example_drift"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: counter_probe_fold_gate.py <root>", file=sys.stderr)
        return 2
    lists = Path(args[0]) / "test" / "CMakeLists.txt"
    if not lists.is_file():
        print(f"counter_probe_fold_gate: {lists} is missing", file=sys.stderr)
        return 2
    text = lists.read_text(encoding="utf-8", errors="ignore")
    if FOLDED in text:
        print(f"the folded entry {FOLDED} still stands in test/CMakeLists.txt")
        return 1
    if DRIFT not in text:
        print(f"test/CMakeLists.txt does not run {DRIFT}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
