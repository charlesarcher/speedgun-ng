#!/usr/bin/env python3
"""Merge CTest JUnit files from parallel shards into one JUnit file."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main(argv: list[str]) -> int:
    args = list(argv[1:])
    expect = 4
    if "--expect" in args:
        index = args.index("--expect")
        if index + 1 >= len(args):
            print("merge_junit.py: --expect needs a count", file=sys.stderr)
            return 2
        try:
            expect = int(args[index + 1])
        except ValueError:
            print("merge_junit.py: --expect needs a number", file=sys.stderr)
            return 2
        del args[index:index + 2]
    if len(args) < 2:
        print("usage: merge_junit.py [--expect <count>] <output> <input>...",
              file=sys.stderr)
        return 2
    output = Path(args[0])
    inputs = [Path(item) for item in args[1:]]
    for path in inputs:
        if not path.is_file():
            print(f"merge_junit.py: missing shard file {path}", file=sys.stderr)
            return 1
    if len(inputs) != expect:
        print(f"merge_junit.py: expected {expect} shard files, got {len(inputs)}",
              file=sys.stderr)
        return 1
    cases: list[ET.Element] = []
    seen: set[str] = set()
    tests = failures = errors = skipped = 0
    for path in inputs:
        tree = ET.parse(path)
        for case in tree.getroot().iter("testcase"):
            name = str(case.get("name", ""))
            if name in seen:
                print(f"merge_junit.py: duplicate test name {name} in {path}",
                      file=sys.stderr)
                return 1
            seen.add(name)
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
