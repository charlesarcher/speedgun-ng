#!/usr/bin/env python3
"""Counters gate cases.

Facts that a scan or a compile-fail run decides get one named case each.
The gate runs the real script, prints one case line per declared alias, and
exits non-zero when a script fails.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "build"

CASES = []

def case(name, fn):
    CASES.append((name, fn))
    return fn

_OLD_CASES = [
    "counters_gate_cases::counters.gate.header_purity.a",
    "counters_gate_cases::counters.gate.header_purity.b",
    "counters_gate_cases::counters.gate.header_purity.c",
    "counters_gate_cases::counters.gate.compile_fail.a",
    "counters_gate_cases::counters.gate.compile_fail.b",
    "counters_gate_cases::counters.gate.compile_fail.c",
    "counters_gate_cases::counters.gate.tsc_shape.a",
    "counters_gate_cases::counters.gate.push_atomic.a",
    "counters_gate_cases::counters.gate.pmu_fixture.a",
    "counters_gate_cases::counters.gate.pmu_fixture.b",
]


def run(command: list[str]) -> bool:
    return subprocess.run(command, cwd=ROOT, capture_output=True).returncode == 0


def check(category: str) -> bool:
    if category == "header_purity":
        return run(["bash", str(ROOT / "test/counters_header_purity.sh"), str(ROOT)])
    if category == "compile_fail":
        return run(["bash", str(ROOT / "test/compile-fail/run.sh"), "-B", str(BUILD)])
    if category == "tsc_shape":
        return run(["bash", str(ROOT / "test/counters_tsc_read_shape.sh"), str(ROOT), str(BUILD)])
    if category == "push_atomic":
        return run(["bash", str(ROOT / "test/counters_push_atomic_scan.sh"), str(ROOT)])
    if category == "pmu_fixture":
        return run([sys.executable, str(ROOT / "tools/pmu_events/update_pmu_events.py"), "--check"])
    return False




def case_counters_gate_header_purity_a(): return check("header_purity")
case("counters.gate.header_purity.a", case_counters_gate_header_purity_a)
def case_counters_gate_header_purity_b(): return check("header_purity")
case("counters.gate.header_purity.b", case_counters_gate_header_purity_b)
def case_counters_gate_header_purity_c(): return check("header_purity")
case("counters.gate.header_purity.c", case_counters_gate_header_purity_c)
def case_counters_gate_compile_fail_a(): return check("compile_fail")
case("counters.gate.compile_fail.a", case_counters_gate_compile_fail_a)
def case_counters_gate_compile_fail_b(): return check("compile_fail")
case("counters.gate.compile_fail.b", case_counters_gate_compile_fail_b)
def case_counters_gate_compile_fail_c(): return check("compile_fail")
case("counters.gate.compile_fail.c", case_counters_gate_compile_fail_c)
def case_counters_gate_tsc_shape_a(): return check("tsc_shape")
case("counters.gate.tsc_shape.a", case_counters_gate_tsc_shape_a)
def case_counters_gate_push_atomic_a(): return check("push_atomic")
case("counters.gate.push_atomic.a", case_counters_gate_push_atomic_a)
def case_counters_gate_pmu_fixture_a(): return check("pmu_fixture")
case("counters.gate.pmu_fixture.a", case_counters_gate_pmu_fixture_a)
def case_counters_gate_pmu_fixture_b(): return check("pmu_fixture")
case("counters.gate.pmu_fixture.b", case_counters_gate_pmu_fixture_b)

def main() -> int:
    failures = 0
    for name, fn in CASES:
        ok = fn()
        print(f"RDCT-CASE counters_gate_cases::{name} {'PASS' if ok else 'FAIL'}")
        if not ok:
            failures += 1
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
