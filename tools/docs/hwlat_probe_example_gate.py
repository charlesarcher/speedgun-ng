#!/usr/bin/env python3
"""Check the hwlat probe example and its tracer placement.

Reads <root>/example/docs/hwlat_probe.cpp and its expected file,
<root>/example/CMakeLists.txt, and <root>/test/CMakeLists.txt. The expected
report places a tracer line after the last precheck line. Exit 0 clean, 1 with
a finding, 2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path

NAME = "hwlat_probe"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: hwlat_probe_example_gate.py <root>", file=sys.stderr)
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
    expected = root / "example" / "docs" / f"{NAME}.expected"
    if expected.is_file():
        lines = expected.read_text(encoding="utf-8", errors="ignore").splitlines()
        pre = max((i for i, line in enumerate(lines) if line.startswith("precheck ")), default=-1)
        tracer = max((i for i, line in enumerate(lines) if line.startswith("tracer: ")), default=-1)
        if pre < 0:
            findings.append(f"example/docs/{NAME}.expected lacks a precheck line")
        elif tracer <= pre:
            findings.append(f"example/docs/{NAME}.expected lacks a tracer: line after the last precheck line")
    if findings:
        print("the hwlat probe example is incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
