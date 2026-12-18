#!/usr/bin/env python3
"""Check the example run entry and its recorded output.

Reads <root>/test/CMakeLists.txt and the expected execution-graph output.
Exit 0 clean, 1 with a finding, 2 on a usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path

ENTRY = "NAME example_run"
SCRIPT = "example_run.sh"
EXPECTED = "example/docs/execution_graphs.expected"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: example_ci_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    cmake = root / "test" / "CMakeLists.txt"
    if not cmake.is_file():
        print(f"example_ci_gate: {cmake} is missing", file=sys.stderr)
        return 2
    text = cmake.read_text(encoding="utf-8", errors="ignore")
    findings: list[str] = []
    if ENTRY not in text:
        findings.append("the suite holds no example_run entry")
    if SCRIPT not in text:
        findings.append("the example run entry names no example_run.sh")
    if not (root / EXPECTED).is_file():
        findings.append(f"the recorded output {EXPECTED} is missing")
    for line in findings:
        print(line)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
