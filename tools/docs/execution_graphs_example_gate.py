#!/usr/bin/env python3
"""Check the execution graphs example and its report-shape registration.

Reads <root>/example/docs/execution_graphs.cpp and its expected file,
<root>/example/CMakeLists.txt, and <root>/test/CMakeLists.txt. Exit 0 clean,
1 with a finding, 2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path

NAME = "execution_graphs"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: execution_graphs_example_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    findings: list[str] = []
    for rel in (f"example/docs/{NAME}.cpp", f"example/docs/{NAME}.expected"):
        if not (root / rel).is_file():
            findings.append(f"{rel} is missing")
    example_list = root / "example" / "CMakeLists.txt"
    if not example_list.is_file():
        findings.append("example/CMakeLists.txt is missing")
    elif f"add_docs_example({NAME})" not in example_list.read_text(encoding="utf-8", errors="ignore"):
        findings.append(f"example/CMakeLists.txt lacks add_docs_example({NAME})")
    test_list = root / "test" / "CMakeLists.txt"
    if not test_list.is_file():
        findings.append("test/CMakeLists.txt is missing")
    elif f"report_shape_{NAME}" not in test_list.read_text(encoding="utf-8", errors="ignore"):
        findings.append(f"test/CMakeLists.txt lacks report_shape_{NAME}")
    if findings:
        print("the execution graphs example is incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
