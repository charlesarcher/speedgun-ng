#!/usr/bin/env python3
"""Counters gate cases.

Facts that a scan or a compile-fail run decides get one focused named case
each. The gate runs the real scripts and checks the focused clause of each
requirement, printing one case line per case.
"""
from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "build"

CASES = []


def case(name, fn):
    CASES.append((name, fn))
    return fn


_COMPILE_FAIL_CACHE = {}
_HEADER_PURITY_ROOT_CACHE = {}


def run(command, *, env=None):
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True, env=env)


def combined(result):
    return result.stdout + result.stderr


def header_purity(root):
    if Path(root).resolve() == ROOT.resolve():
        if "root" not in _HEADER_PURITY_ROOT_CACHE:
            _HEADER_PURITY_ROOT_CACHE["root"] = run(
                ["bash", str(ROOT / "test/counters_header_purity.sh"), str(root)])
        return _HEADER_PURITY_ROOT_CACHE["root"]
    return run(["bash", str(ROOT / "test/counters_header_purity.sh"), str(root)])


def compile_fail():
    if "result" not in _COMPILE_FAIL_CACHE:
        _COMPILE_FAIL_CACHE["result"] = run(
            ["bash", str(ROOT / "test/compile-fail/run.sh"), "-B", str(BUILD)])
    return _COMPILE_FAIL_CACHE["result"]


def pmu_check(root):
    return run([sys.executable, str(ROOT / "tools/pmu_events/update_pmu_events.py"),
                "--check", "--root", str(root)])


def tsc_shape():
    return run(["bash", str(ROOT / "test/counters_tsc_read_shape.sh"), str(ROOT), str(BUILD)])


def push_atomic(root):
    return run(["bash", str(ROOT / "test/counters_push_atomic_scan.sh"), str(root)])


def copy_headers(destination):
    target = destination / "include" / "speedgun-ng"
    shutil.copytree(ROOT / "include" / "speedgun-ng", target)
    return target


def plant_term(headers, term):
    path = headers / "counters_core.hpp"
    original = (ROOT / "include" / "speedgun-ng" / "counters_core.hpp").read_text(encoding="utf-8")
    if term == "PMU":
        planted = "inline constexpr int PMU = 0;\n"
    else:
        planted = f'const char* plantedTerm = "{term}";\n'
    path.write_text(original + "\n" + planted, encoding="utf-8")


def pmu_root(destination, ref="linux-7.2.4"):
    tree = destination / "external" / "pmu-events"
    files = {
        "arch/x86/fakecpu/core.json": b'[{"EventName": "cycles", "EventCode": "0x3c"}]\n',
        "arch/x86/mapfile.csv": b"GenuineIntel,6,10,\nAuthenticAMD,21,*,\n",
    }
    for relative, data in files.items():
        target = tree / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    lines = [
        f"ref: {ref}",
        "url: https://example.invalid/snapshot.tar.gz",
        "date: 2026-01-01",
        "tarball-sha256: " + "0" * 64,
        "license: dual MIT / GPL-2.0-or-later",
        "scope: tools/perf/pmu-events/arch/x86 byte-exact, paths relative to tools/perf/pmu-events",
        "exclusions: build scripts and generators (Build, *.py)",
        "----",
    ]
    lines += [f"{hashlib.sha256(data).hexdigest()}  {relative}"
              for relative, data in sorted(files.items())]
    (tree / "RECORD").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (destination / "CMakeLists.txt").write_text(
        f"set(_pmu_events_expected_ref {ref})\n", encoding="utf-8")
    return files


def case_counters_gate_header_purity_forbidden_terms():
    real = header_purity(ROOT)
    text = combined(real)
    if real.returncode != 0 or "counters_header_purity: clean" not in text:
        print(f"  clean header scan failed: {text[-300:]}")
        return False
    with tempfile.TemporaryDirectory(dir=BUILD, prefix="counters-gate-headers-") as tmp:
        root = Path(tmp)
        headers = copy_headers(root)
        for term in ("perf_event", "clock_gettime", "rdpmc", "rdtsc", "PMU"):
            plant_term(headers, term)
            result = header_purity(root)
            output = combined(result)
            if result.returncode != 1 or term not in output or "counters_core.hpp" not in output:
                print(f"  planted {term} not reported: {output[-300:]}")
                return False
    return True


def case_counters_gate_header_purity_widened_scope():
    real = header_purity(ROOT)
    text = combined(real)
    if real.returncode != 0 or "planted 'perf_event' in the scratch copy" not in text:
        print(f"  real widened-set probe missing: {text[-300:]}")
        return False
    with tempfile.TemporaryDirectory(dir=BUILD, prefix="counters-gate-headers-") as tmp:
        root = Path(tmp)
        headers = copy_headers(root)
        clean = header_purity(root)
        if clean.returncode != 0 or "counters_header_purity: clean" not in combined(clean):
            print(f"  clean scratch copy failed: {combined(clean)[-300:]}")
            return False
        simulation = headers / "simulation.hpp"
        original = simulation.read_text(encoding="utf-8")
        for term in ("clock_gettime", "perf_event"):
            simulation.write_text(original + f'\nconst char* plantedTerm = "{term}";\n',
                                  encoding="utf-8")
            result = header_purity(root)
            output = combined(result)
            if result.returncode != 1 or term not in output or "simulation.hpp" not in output:
                print(f"  planted {term} in simulation.hpp not reported: {output[-300:]}")
                return False
    return True


def case_counters_gate_header_purity_offending_location():
    real = header_purity(ROOT)
    if real.returncode != 0:
        print(f"  clean header scan failed: {combined(real)[-300:]}")
        return False
    with tempfile.TemporaryDirectory(dir=BUILD, prefix="counters-gate-headers-") as tmp:
        root = Path(tmp)
        headers = copy_headers(root)
        for term in ("perf_event", "clock_gettime", "rdpmc", "rdtsc", "PMU"):
            plant_term(headers, term)
            result = header_purity(root)
            output = combined(result)
            if (result.returncode != 1 or term not in output
                    or not re.search(r"counters_core\.hpp:\d+", output)):
                print(f"  planted {term} location not reported: {output[-300:]}")
                return False
    return True


def _compile_output_ok(result, expected):
    output = combined(result)
    if result.returncode != 0:
        print(f"  compile-fail runner exited {result.returncode}: {output[-300:]}")
        return False
    missing = [line for line in expected if line not in output]
    if missing:
        print(f"  compile-fail output missing {missing[:3]}")
        return False
    return True


def case_counters_gate_compile_fail_dimension_tags():
    expected = [
        "PASS counters_negative_add_time_events.cpp (matched 'expression addition requires identical dimension tags')",
        "PASS counters_negative_sub_mismatched_tags.cpp (matched 'counter subtraction requires identical dimension tags')",
        "PASS counters_negative_add_unit_monotonic.cpp (matched 'counter addition requires identical dimension tags')",
        "compile-fail: all verdicts PASS",
    ]
    return _compile_output_ok(compile_fail(), expected)


def case_counters_gate_compile_fail_compile_time_tiers():
    expected = [
        "PASS counters_negative_add_time_events.cpp (matched 'expression addition requires identical dimension tags')",
        "PASS counters_negative_add_unit_monotonic.cpp (matched 'counter addition requires identical dimension tags')",
        "PASS counters_negative_sub_mismatched_tags.cpp (matched 'counter subtraction requires identical dimension tags')",
        "PASS negative_nonliteral_message.cpp (matched 'const char')",
        "PASS negative_runtime_only_constraint.cpp (matched 'compile-time-evaluable constraint must use static_assert')",
        "PASS selftest_illformed.cpp (matched 'declared')",
        "PASS positive/static_assert_constraint.cpp (clean)",
        "compile-fail: all verdicts PASS",
    ]
    return _compile_output_ok(compile_fail(), expected)


def case_counters_gate_compile_fail_static_assert_contract():
    expected = [
        "PASS negative_runtime_only_constraint.cpp (matched 'compile-time-evaluable constraint must use static_assert')",
        "PASS positive/static_assert_constraint.cpp (clean)",
    ]
    return _compile_output_ok(compile_fail(), expected)


def case_counters_gate_compile_fail_immediate_tag():
    result = compile_fail()
    output = combined(result)
    if result.returncode != 0 or "PASS positive/simulation_start_tag.cpp (clean)" not in output:
        print(f"  positive tag fixture missing: {output[-300:]}")
        return False
    header = (ROOT / "include" / "speedgun-ng" / "simulation.hpp").read_text(encoding="utf-8")
    if not re.search(r"kSimulationStartTag\s*=\s*0xFACEU", header):
        print("  named public tag constant is absent from simulation.hpp")
        return False
    return True


def case_counters_gate_pmu_fixture_tree_integrity():
    real = pmu_check(ROOT)
    if real.returncode != 0:
        print(f"  real pmu-events check failed: {combined(real)[-300:]}")
        return False
    with tempfile.TemporaryDirectory(dir=BUILD, prefix="counters-gate-pmu-") as tmp:
        root = Path(tmp)
        files = pmu_root(root)
        clean = pmu_check(root)
        if clean.returncode != 0:
            print(f"  scratch pmu-events check failed: {combined(clean)[-300:]}")
            return False
        changed = root / "external" / "pmu-events" / "arch/x86/fakecpu/core.json"
        changed.write_bytes(b'[{"EventName": "tampered"}]\n')
        result = pmu_check(root)
        output = combined(result)
        if (result.returncode != 1
                or "arch/x86/fakecpu/core.json" not in output
                or "bytes differ from the RECORD sha256" not in output):
            print(f"  changed tree file not named on stderr: {output[-300:]}")
            return False
    return True


def case_counters_gate_pmu_fixture_version_gate():
    with tempfile.TemporaryDirectory(dir=BUILD, prefix="counters-gate-pmu-") as tmp:
        root = Path(tmp)
        pmu_root(root)
        clean = pmu_check(root)
        if clean.returncode != 0:
            print(f"  scratch gate-constant check failed: {combined(clean)[-300:]}")
            return False
        (root / "CMakeLists.txt").write_text(
            "set(_pmu_events_expected_ref linux-1.2.3)\n", encoding="utf-8")
        result = pmu_check(root)
        output = combined(result)
        if (result.returncode != 1 or "CMakeLists.txt" not in output
                or "disagrees" not in output or "linux-1.2.3" not in output
                or "linux-7.2.4" not in output):
            print(f"  gate constant disagreement not named: {output[-300:]}")
            return False
    return True


def case_counters_gate_tsc_shape_inline_read():
    result = tsc_shape()
    output = combined(result)
    if (result.returncode != 0 or "read arm is" not in output
            or "0 calls" not in output or "negative probe: detector found" not in output):
        print(f"  tsc read shape check failed: {output[-300:]}")
        return False
    return True


def case_counters_gate_push_atomic_plain_access():
    real = push_atomic(ROOT)
    if real.returncode != 0 or "counters_push_atomic_scan: clean" not in combined(real):
        print(f"  real push atomic scan failed: {combined(real)[-300:]}")
        return False
    files = (
        "include/speedgun-ng/counters_measurement.hpp",
        "include/speedgun-ng/counters_push.hpp",
        "source/counters/push_provider.cpp",
        "source/counters/fold.cpp",
    )
    targets = (
        "include/speedgun-ng/counters_measurement.hpp",
        "source/counters/push_provider.cpp",
        "source/counters/fold.cpp",
    )
    with tempfile.TemporaryDirectory(dir=BUILD, prefix="counters-gate-push-") as tmp:
        root = Path(tmp)
        for relative in files:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, target)
        for relative in targets:
            original = (ROOT / relative).read_text(encoding="utf-8")
            (root / relative).write_text(original + "\nstd::atomic<int> plantedAtomic;\n",
                                         encoding="utf-8")
            result = push_atomic(root)
            output = combined(result)
            (root / relative).write_text(original, encoding="utf-8")
            if result.returncode != 1 or "std::atomic" not in output or relative not in output:
                print(f"  planted atomic in {relative} not reported: {output[-300:]}")
                return False
    return True


case("counters.gate.header_purity.forbidden_terms",
     case_counters_gate_header_purity_forbidden_terms)
case("counters.gate.header_purity.widened_scope",
     case_counters_gate_header_purity_widened_scope)
case("counters.gate.header_purity.offending_location",
     case_counters_gate_header_purity_offending_location)
case("counters.gate.compile_fail.dimension_tags",
     case_counters_gate_compile_fail_dimension_tags)
case("counters.gate.compile_fail.compile_time_tiers",
     case_counters_gate_compile_fail_compile_time_tiers)
case("counters.gate.compile_fail.static_assert_contract",
     case_counters_gate_compile_fail_static_assert_contract)
case("counters.gate.compile_fail.immediate_tag",
     case_counters_gate_compile_fail_immediate_tag)
case("counters.gate.pmu_fixture.tree_integrity",
     case_counters_gate_pmu_fixture_tree_integrity)
case("counters.gate.pmu_fixture.version_gate",
     case_counters_gate_pmu_fixture_version_gate)
case("counters.gate.tsc_shape.inline_read",
     case_counters_gate_tsc_shape_inline_read)
case("counters.gate.push_atomic.plain_access",
     case_counters_gate_push_atomic_plain_access)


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
