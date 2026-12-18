#!/usr/bin/env python3
"""Refuse a tree whose real-PMU test is not skipped and whose value tests do not use the fake host."""
from __future__ import annotations

import re
import sys
from pathlib import Path


def check(root: Path) -> list[str]:
    out: list[str] = []
    cmake = root / "test" / "CMakeLists.txt"
    text = cmake.read_text(encoding="utf-8") if cmake.is_file() else ""
    if re.search(r"add_test\(NAME counters_pmu_test", text) is None:
        out.append("the real-PMU unit is not registered")
    if re.search(r"set_tests_properties\(counters_pmu_test PROPERTIES SKIP_RETURN_CODE 2\)",
                 text) is None:
        out.append("the real-PMU unit does not carry SKIP_RETURN_CODE 2")
    tests = sorted((root / "test" / "source").glob("counters_metric_*_test.cpp"))
    if not tests:
        out.append("the value test sources are missing")
    for path in tests:
        if "detail/metric_fixture.hpp" not in path.read_text(encoding="utf-8", errors="ignore"):
            out.append(f"{path.name} does not drive the fixture host")
    fixture = root / "test" / "source" / "detail" / "metric_fixture.hpp"
    if not fixture.is_file() or "FakeProvider" not in fixture.read_text(encoding="utf-8", errors="ignore"):
        out.append("the fixture host is not the fake provider")
    return out


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: fake_provider_gate.py <root>", file=sys.stderr)
        return 2
    findings = check(Path(args[0]))
    for finding in findings:
        print(finding)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
