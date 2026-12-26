#!/usr/bin/env python3
"""Merge CTest JUnit files from parallel shards into one JUnit file."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: merge_junit.py <output> <input>...", file=sys.stderr)
        return 2
    output = Path(argv[1])
    inputs = [Path(item) for item in argv[2:] if Path(item).is_file()]
    if not inputs:
        print("merge_junit.py: no input files", file=sys.stderr)
        return 1
    cases: list[ET.Element] = []
    tests = failures = errors = skipped = 0
    for path in inputs:
        tree = ET.parse(path)
        for case in tree.getroot().iter("testcase"):
            cases.append(case)
            tests += 1
            if case.find("failure") is not None:
                failures += 1
            if case.find("error") is not None:
                errors += 1
            if case.find("skipped") is not None:
                skipped += 1
    suite = ET.Element("testsuite", {
        "name": "ctest",
        "tests": str(tests),
        "failures": str(failures),
        "errors": str(errors),
        "skipped": str(skipped),
    })
    for case in cases:
        suite.append(case)
    tree = ET.ElementTree(suite)
    output.parent.mkdir(parents=True, exist_ok=True)
    tree.write(output, encoding="utf-8", xml_declaration=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
