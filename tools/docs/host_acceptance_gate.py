#!/usr/bin/env python3
"""Check the host acceptance record carries the three host fields.

Reads <root>/specs/043-fwq-ftq/results/acceptance-2026-11-02.md. The record
states the kernel line, the L3 group ids line, and the calibration count
line. Exit 0 clean, 1 with a finding, 2 on a usage error.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RECORD = "specs/043-fwq-ftq/results/acceptance-2026-11-02.md"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: host_acceptance_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / RECORD
    if not path.is_file():
        print(f"host_acceptance_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    findings = []
    if not re.search(r"(?m)^- Kernel: Linux ", text):
        findings.append("the host acceptance record omits kernel")
    if not re.search(r"(?m)^- L3 group ids: ", text):
        findings.append("the host acceptance record omits l3_group")
    if not re.search(r"calibration count \(`workCount`\): \d+", text):
        findings.append("the host acceptance record omits calibration_count")
    if findings:
        print("; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
