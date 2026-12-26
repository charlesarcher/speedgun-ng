#!/usr/bin/env python3
"""Select one dependency-safe shard of the CTest entries.

The coverage lane runs one CTest process per runner job.  CTest ignores a
DEPENDS entry that is not in the selected set, so connected components of
the dependency graph stay in one shard.  The component holding the TSan
scratch prerequisite is pinned to shard 0, which restores that cache.
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

WEIGHTS = {
    "vendored_cases": 180.0,
    "rdct_migrated_cases": 180.0,
    "rdct_tsan_scratch": 113.0,
    "rdct_product_cases": 105.0,
    "harness_graph_report_test": 86.0,
    "rdct_cpu_affinity_suite": 75.0,
    "rdct_store_gate": 65.0,
    "harness_precheck_test": 42.0,
    "rdct_program_gate": 40.0,
    "harness_spectrum_test": 37.0,
    "snippet_compile": 37.0,
    "rdct_deciding_static": 33.0,
    "foundation_docs": 32.0,
    "example_run": 27.0,
    "counters_gate_cases": 26.0,
    "harness_cli_test": 24.0,
    "harness_jitter_cli_test": 20.0,
    "harness_cli_sources_test": 17.0,
    "foundation_gate": 12.5,
    "harness_cli_placement_test": 11.0,
    "harness_threads_test": 10.5,
    "report_shape_guide_sample": 10.0,
    "base_cli_matrix": 9.0,
    "harness_hunt_cli_test": 8.0,
    "ignore_contracts_shape": 2.5,
}


def show_json(binary_dir: Path) -> dict:
    result = subprocess.run(
        ["ctest", "--test-dir", str(binary_dir), "--show-only=json-v1"],
        capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def weight(name: str) -> float:
    if name in WEIGHTS:
        return WEIGHTS[name]
    if name.startswith("rdct_") or name.startswith("migrated_"):
        return 1.5
    if name.startswith("harness_"):
        return 2.0
    if name.startswith("counters_"):
        return 1.2
    return 1.0


def select_shards_from_data(data: dict, count: int) -> list[list[dict]]:
    tests = data.get("tests", [])
    names = [str(test.get("name", "")) for test in tests]
    by_name = {str(test.get("name", "")): test for test in tests}
    deps: dict[str, set[str]] = {name: set() for name in names}
    for test in tests:
        name = str(test.get("name", ""))
        for prop in test.get("properties", []):
            if prop.get("name") != "DEPENDS":
                continue
            value = prop.get("value") or []
            if isinstance(value, str):
                value = [value]
            deps[name].update(str(item) for item in value if str(item) in deps)
    parent = {name: name for name in names}

    def find(name: str) -> str:
        while parent[name] != name:
            parent[name] = parent[parent[name]]
            name = parent[name]
        return name

    for name in names:
        for dep in deps[name]:
            left, right = find(name), find(dep)
            if left != right:
                parent[right] = left
    grouped: dict[str, list[str]] = defaultdict(list)
    for name in names:
        grouped[find(name)].append(name)
    groups = [set(members) for members in grouped.values()]
    special = next((group for group in groups
                    if "rdct_tsan_scratch" in group), None)
    groups.sort(key=lambda members: -sum(weight(name) for name in members))
    bins: list[list[str]] = [[] for _ in range(count)]
    loads = [0.0] * count
    pinned: set[int] = set()
    if special is not None:
        groups.remove(special)
        bins[0].extend(special)
        loads[0] += sum(weight(name) for name in special)
        pinned.add(0)
    for members in groups:
        target = min((idx for idx in range(count) if idx not in pinned
                      or idx == 0), key=lambda idx: loads[idx])
        bins[target].extend(members)
        loads[target] += sum(weight(name) for name in members)
    return [[by_name[name] for name in sorted(bin_names)]
            for bin_names in bins]


def select_shards(binary_dir: Path, count: int) -> list[list[dict]]:
    return select_shards_from_data(show_json(binary_dir), count)


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print("usage: ctest_shards.py <binary-dir> <shard-index> <shard-count>",
              file=sys.stderr)
        return 2
    binary_dir = Path(argv[1]).resolve()
    shard = int(argv[2])
    count = int(argv[3])
    data = show_json(binary_dir)
    names = [str(test.get("name", "")) for test in data.get("tests", [])]
    numbered = {name: index + 1 for index, name in enumerate(names)}
    bins = select_shards_from_data(data, count)
    numbers = sorted(numbered[str(test.get("name", ""))] for test in bins[shard])
    if not numbers:
        return 1
    print("0,0,0," + ",".join(str(number) for number in numbers))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
