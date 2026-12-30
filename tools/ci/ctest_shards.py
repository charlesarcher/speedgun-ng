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

# Weights start from the coverage test times of run 52803869297.  A
# RUN_SERIAL test, or a test whose PROCESSORS value is four or more,
# counts its full time, because CTest runs it alone.  A parallel test
# counts its time divided by the four cores.  A few weights are then
# tuned so that the simulated wall time of the slowest coverage shard
# is small.  The meta lane keeps its earlier weights.
WEIGHTS = {
    "vendored_cases": 180.00,
    "rdct_migrated_cases": 180.00,
    "rdct_tsan_scratch": 0.30,
    "rdct_product_cases": 15.64,
    "rdct_product_cases_meta": 65.00,
    "rdct_migrated_cases_runtime": 27.56,
    "vendored_cases_runtime": 0.04,
    "foundation_docs_runtime": 0.37,
    "dbc_matrix_off_o0": 95.00,
    "dbc_matrix_off_o2": 95.00,
    "dbc_matrix_on_o0": 95.00,
    "dbc_matrix_on_o2": 95.00,
    "dbc_matrix_observe_off_o0": 95.00,
    "harness_graph_report_test": 8.84,
    "rdct_cpu_affinity_suite": 29.81,
    "rdct_store_gate": 65.00,
    "harness_precheck_test": 166.50,
    "rdct_program_gate": 40.00,
    "harness_spectrum_test": 5.56,
    "snippet_compile": 37.00,
    "rdct_deciding_static": 33.00,
    "foundation_docs": 32.00,
    "example_run": 16.84,
    "counters_gate_cases": 26.00,
    "harness_cli_test": 15.78,
    "harness_jitter_cli_test": 67.38,
    "harness_cli_sources_test": 6.34,
    "foundation_gate": 12.50,
    "harness_cli_placement_test": 5.84,
    "harness_threads_test": 12.37,
    "report_shape_guide_sample": 4.39,
    "base_cli_matrix": 20.78,
    "harness_hunt_cli_test": 13.87,
    "harness_fwq_ftq_test": 20.45,
    "harness_pause_test": 6.27,
    "harness_numa_placement_test": 2.53,
    "harness_jitter_window_test": 41.01,
    "dbc_compile_fail": 40.00,
    "counters_compile_fail": 25.00,
    "counters_clock_raw_test": 26.88,
    "counters_tsc_read_shape": 19.00,
    "dbc_semantic_shapes": 17.00,
    "report_shape_fwq_ftq_sample": 0.00,
    "harness_topdown_run_test": 2.00,
    "harness_topdown_option_test": 2.00,
    "harness_user_counters_test": 0.00,
    "harness_group_cli_test": 11.72,
    "ignore_contracts_shape": 12.00,
    "counters_clock_push_test": 1.41,
    "dbc_literal_fixture": 0.00,
    "counters_tsc_test": 0.01,
    "counters_noalloc_test": 0.01,
    "quill_dependency_check": 0.02,
    "counters_registration_order_test_clock_first": 0.01,
    "counters_pmu_test": 0.01,
    "counters_group_probe_test": 0.01,
    "counters_metric_formula_test": 0.01,
    "counters_overhead": 0.01,
    "counters_objects_limit_test": 0.01,
    "host_record_check": 0.02,
    "counters_raw_event_test": 0.06,
    "host_record_gate_bad_record": 0.03,
    "simdjson_nm_proof": 0.43,
    "report_shape_hunt_topdown_sample": 0.33,
    "report_shape_jitter_sample": 0.39,
    "counters_core_test": 0.01,
    "counters_registration_order_test_pmu_first": 0.01,
    "counters_kernel_calls_test": 0.00,
    "dbc_trap_checked": 0.06,
    "counters_limit_source_test": 0.01,
    "counters_topdown_source_test": 0.06,
    "counters_standalone_example": 0.01,
    "counters_limit_lifecycle_test": 0.03,
    "simulation_test": 0.00,
    "hdrhistogram_nm_proof": 0.30,
    "harness_percentile_test": 0.39,
    "counters_trap_checked": 0.80,
    "counters_metric_lookup_test": 0.94,
    "harness_calibration_test": 0.93,
    "harness_latency_counters_test": 0.05,
    "harness_jitter_probe_alloc_test": 0.07,
    "harness_noise_report_test": 0.01,
    "harness_cli_interleave_test": 0.42,
    "harness_compare_cli_test": 0.82,
    "harness_topology_test": 0.28,
    "harness_json_load_test": 1.25,
    "harness_group_report_test": 0.34,
    "harness_argument_test": 0.43,
    "harness_instance_name_test": 0.51,
    "harness_family_test": 0.83,
    "harness_cpu_leaf_test": 0.21,
    "harness_aggregates_only_test": 0.47,
    "harness_pass_plan_test": 0.64,
    "harness_pass_report_test_identity": 0.02,
    "harness_hunt_rank_trap_test": 0.07,
    "harness_throughput_test": 0.00,
    "harness_graph_model_test": 0.04,
    "harness_host_record_check_test": 0.08,
    "host_record_check_bogus_option": 0.03,
    "report_shape": 1.82,
    "harness_hunt_report_test": 3.45,
    "report_shape_hwlat_probe_sample": 2.00,
    "harness_cli_graph_test": 2.12,
    "report_shape_execution_graphs_sample": 1.82,
    "harness_execution_context_test": 5.00,
    "harness_group_run_test": 7.84,
    "dbc_standalone_test": 0.00,
    "counters_trap_checked_rejects_unknown_mode": 0.00,
    "counters_limit_fill_test": 0.01,
    "counters_fake_test": 0.01,
    "counters_metric_trees_test": 0.04,
    "counters_giraffe_example": 0.04,
    "harness_json_report_test": 0.17,
    "counters_topdown_select_test": 0.31,
    "zlib_nm_proof": 0.38,
    "counters_linux_pmu_seam_test": 0.40,
    "views_test": 0.03,
    "harness_cli_table_test": 0.17,
    "harness_catalog_test": 0.15,
    "harness_limit_disclosure_test": 0.46,
    "harness_jitter_bytes_test": 0.07,
    "harness_placement_preset_test": 0.53,
    "harness_hwlat_probe_test": 0.97,
    "harness_group_layout_test": 0.03,
    "harness_noise_test": 2.00,
    "harness_statistics_test": 0.12,
    "harness_capture_macro_test": 0.43,
    "harness_disabled_test": 0.49,
    "counters_metric_columns_test": 0.04,
    "harness_fixture_test": 1.01,
    "harness_real_time_test": 0.45,
    "harness_complexity_test": 0.14,
    "harness_label_test": 0.58,
    "harness_hunt_json_test": 0.64,
    "harness_host_record_schema_test": 0.05,
    "host_record_write": 0.02,
    "report_shape_percentiles_sample": 0.18,
    "harness_hunt_plan_test": 1.30,
    "harness_graph_file_test": 0.02,
    "report_shape_numa_sample": 0.39,
    "harness_topdown_report_test": 0.60,
    "harness_pass_collect_test": 1.96,
    "harness_hunt_collect_test": 1.61,
    "harness_context_barrier_test": 2.66,
    "dbc_test": 1.00,
    "counters_objects_test": 0.01,
    "counters_provider_ext_test": 0.01,
    "counters_pmu_window_test": 0.01,
    "counters_pmu_provider_test": 0.24,
    "yaml_nm_proof": 2.00,
    "counters_metric_threadless_test": 0.01,
    "counters_topdown_groups_test": 0.16,
    "counters_counter_limits_test": 0.00,
    "harness_growth_test": 0.02,
    "harness_capture_test": 0.56,
    "harness_json_schema_test": 0.56,
    "harness_compare_test": 0.04,
    "harness_cli_threads_test": 0.14,
    "report_view_cli_test": 1.31,
    "harness_jitter_probe_test": 0.39,
    "hwloc_nm_proof": 4.20,
    "harness_hwlat_tracer_test": 0.42,
    "harness_gap_test": 0.00,
    "harness_placement_report_test": 0.27,
    "harness_group_partition_test": 0.06,
    "harness_registry_test": 0.63,
    "harness_template_test": 0.16,
    "harness_callback_test": 0.91,
    "harness_time_columns_test": 0.25,
    "harness_manual_time_test": 0.00,
    "harness_context_report_test": 2.00,
    "harness_custom_stats_test": 0.91,
    "harness_time_unit_test": 0.81,
    "harness_hunt_rank_test": 0.06,
    "harness_pass_report_test": 0.70,
    "harness_raw_events_test": 1.08,
    "harness_host_record_test": 0.21,
    "harness_hunt_json_test_no_hunt": 0.70,
    "host_record_gate_good_record": 0.07,
    "report_shape_json_reports_sample": 0.40,
    "report_shape_hunt_rank_sample": 1.05,
    "harness_graph_gate_test": 2.81,
    "harness_hunt_topdown_test": 1.96,
    "counters_recorder_test": 0.30,
    "harness_jitter_preset_test": 0.63,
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
