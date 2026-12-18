#!/usr/bin/env python3
"""Check the constitution carries the supersession report and lineage rows.

Reads <root>/.specify/memory/constitution.md. The report states that it
supersedes the two earlier reports, names both amendments, and keeps both
rows in the lineage table. Exit 0 clean, 1 with a finding, 2 on a usage
error.
"""

from __future__ import annotations

import sys
from pathlib import Path

SENTENCE = "This report supersedes the effect of two earlier reports"
AMENDMENTS = ("Amendment 2.7.0", "amendment 2.8.0")
LINEAGE = ("| 2.7.0 |", "| 2.8.0 |")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: supersession_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / ".specify" / "memory" / "constitution.md"
    if not path.is_file():
        print(f"supersession_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = [] if SENTENCE in text else [SENTENCE]
    hits += [item for item in AMENDMENTS if item not in text]
    hits += [row for row in LINEAGE if row not in text]
    if hits:
        print("the supersession report is incomplete: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
