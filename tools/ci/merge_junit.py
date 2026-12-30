#!/usr/bin/env python3
"""Merge JUnit XML files produced by CTest shards or paired lanes."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def _read_cases(path: Path) -> list[ET.Element]:
    tree = ET.parse(path)
    return list(tree.getroot().iter("testcase"))


def main(argv: list[str]) -> int:
    args = list(argv[1:])
    expect: int | None = None
    overlay: Path | None = None
    while args and args[0].startswith("--"):
        flag = args[0]
        if flag == "--expect":
            if len(args) < 2:
                print("merge_junit.py: --expect takes a shard count",
                      file=sys.stderr)
                return 2
            expect = int(args[1])
            args = args[2:]
        elif flag == "--overlay":
            if len(args) < 2:
                print("merge_junit.py: --overlay takes a JUnit file path",
                      file=sys.stderr)
                return 2
            overlay = Path(args[1])
            args = args[2:]
        else:
            print(f"merge_junit.py: unknown option {flag}", file=sys.stderr)
            return 2
    if len(args) < 2:
        print(
            "usage: merge_junit.py [--expect <count>] [--overlay <lane-junit>] "
            "<output> <input>...",
            file=sys.stderr,
        )
        return 2
    output = Path(args[0])
    inputs = [Path(item) for item in args[1:]]
    for path in inputs:
        if not path.is_file():
            print(f"merge_junit.py: missing shard file {path}", file=sys.stderr)
            return 1
    if expect is not None and len(inputs) != expect:
        print(
            f"merge_junit.py: expected {expect} shard files, got {len(inputs)}",
            file=sys.stderr,
        )
        return 1
    if overlay is not None and not overlay.is_file():
        print(f"merge_junit.py: missing overlay file {overlay}", file=sys.stderr)
        return 1

    by_name: dict[str, ET.Element] = {}
    order: list[str] = []
    for path in inputs:
        for case in _read_cases(path):
            name = str(case.get("name", ""))
            if name in by_name:
                print(
                    f"merge_junit.py: duplicate test name {name} in {path}",
                    file=sys.stderr,
                )
                return 1
            by_name[name] = case
            order.append(name)

    if overlay is not None:
        overlay_seen: set[str] = set()
        for case in _read_cases(overlay):
            name = str(case.get("name", ""))
            if name in overlay_seen:
                print(
                    f"merge_junit.py: duplicate test name {name} in {overlay}",
                    file=sys.stderr,
                )
                return 1
            overlay_seen.add(name)
            if name not in by_name:
                order.append(name)
            # Keep the overlay lane's own testcase result for overlapping
            # toolchain entries, while preserving any failure from the base
            # shard set so a failing shard is never masked.
            existing = by_name.get(name)
            if existing is not None and (
                existing.find("failure") is not None
                or existing.find("error") is not None
            ):
                continue
            by_name[name] = case

    cases = [by_name[name] for name in order]
    tests = failures = errors = skipped = 0
    for case in cases:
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
