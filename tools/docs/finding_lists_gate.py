#!/usr/bin/env python3
"""Check the analyzer record carries both finding lists and the throwaway branch.

Reads <root>/specs/030-ci-speedup/results/ph5/finding-diff.md. The record
carries the Scope, Baseline lines, and Branch lines table and names the
throwaway branch. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path

RECORD = "specs/030-ci-speedup/results/ph5/finding-diff.md"
REQUIRED = ("Scope", "Baseline lines", "Branch lines")


def _table_rows(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith("|") and all(cell in line for cell in REQUIRED):
            headers = [cell.strip() for cell in line.strip("|").split("|")]
            index += 2
            while index < len(lines) and lines[index].startswith("|"):
                cells = [cell.strip() for cell in lines[index].strip("|").split("|")]
                if len(cells) >= len(headers):
                    rows.append({headers[i]: cells[i] for i in range(len(headers))})
                index += 1
            continue
        index += 1
    return rows


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: finding_lists_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / RECORD
    if not path.is_file():
        print(f"finding_lists_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    findings = []
    if not _table_rows(text):
        findings.append("the analyzer record omits master_findings or branch_findings")
    if "030-baseline-f507b8f" not in text:
        findings.append("the analyzer record omits throwaway_branch")
    if findings:
        print("; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
