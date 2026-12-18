#!/usr/bin/env python3
"""Refuse a test source that sleeps or reads a clock.

Reads <root>/test/source/*.cpp and prints each file that carries a sleep or
clock token. The clock and overhead tests are exempt because they validate
those clocks. Exit 0 clean, 1 with a hit, 2 on a usage error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERN = re.compile(r"sleep_for|sleep_until|usleep|nanosleep|this_thread::sleep|"
                     r"std::chrono|clock_gettime|timespec_get|gettimeofday|rdtsc|"
                     r"std::clock|std::time\(")
SKIP = {"counters_clock_raw_test.cpp", "counters_overhead.cpp"}


def hits(root: Path, needle: str | None = None) -> list[str]:
    sources = sorted((root / "test" / "source").glob("*.cpp"))
    if needle:
        sources = [path for path in sources if needle in path.name]
    return [path.name for path in sources
            if path.name not in SKIP
            and PATTERN.search(path.read_text(encoding="utf-8", errors="ignore"))]


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) not in (1, 2):
        print("usage: sleep_scan.py <root> [name-filter]", file=sys.stderr)
        return 2
    root = Path(args[0])
    needle = args[1] if len(args) == 2 else None
    if not (root / "test" / "source").is_dir():
        print(f"sleep_scan: {root / 'test' / 'source'} is missing", file=sys.stderr)
        return 2
    found = hits(root, needle)
    for name in found:
        print(name)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
