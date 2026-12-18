#!/usr/bin/env python3
"""Refuse a source path or line number in the main-page reference tables.

Reads <root>/README.md and inspects the rows of the tables whose first column
header is Name or Option. A cell that names a source path or a line number is
a finding. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PATH_OR_LINE = re.compile(r"(?:include|source|test|tools)/\S+|\b\d+:\d+\b")


def headers_and_rows(text: str) -> list[tuple[list[str], list[list[str]]]]:
    tables: list[tuple[list[str], list[list[str]]]] = []
    header: list[str] | None = None
    rows: list[list[str]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            if header is not None:
                tables.append((header, rows))
                header, rows = None, []
            continue
        cells = [part.strip() for part in stripped.strip("|").split("|")]
        if all(set(cell) <= set("-: ") for cell in cells if cell):
            continue
        if header is None:
            header = cells
        else:
            rows.append(cells)
    if header is not None:
        tables.append((header, rows))
    return tables


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: mainpage_reference_gate.py <root>", file=sys.stderr)
        return 2
    page = Path(args[0]) / "README.md"
    if not page.is_file():
        print(f"mainpage_reference_gate: {page} is missing", file=sys.stderr)
        return 2
    hits: list[str] = []
    for header, rows in headers_and_rows(page.read_text(encoding="utf-8", errors="ignore")):
        if not header or header[0] not in {"Name", "Option"}:
            continue
        for row in rows:
            for cell in row:
                if PATH_OR_LINE.search(cell):
                    hits.append(cell)
    if hits:
        print("the reference names a path or a line number: " + "; ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
