# Feature Specification: CI 100x Speed-Up (PR 1)

**Feature Branch**: `059-ci-100x`

**Created**: 2026-12-29

**Status**: Ready

## Summary

This feature partitions the CTest suite by lane role using the CMake cache
variable `SPEEDGUN_LANE_ROLE` (`full`, `meta`, `runtime`,
`runtime-toolchain`), adds a 4-shard `meta-and-gates` job on
`ubuntu-26.04`, splits the four hybrid Python entries by `RDCT_CASE_SET`,
removes all main build-tree writes and `RESOURCE_LOCK main_build_tree`,
and verifies Requirement-Driven Contract Testing gates against the union
of runtime and `meta-and-gates` JUnit files.

## Mechanisms and soundness invariants

### Lane roles and union verification

- `meta-and-gates` configures `SPEEDGUN_LANE_ROLE=meta` with
  `SPEEDGUN_DBC_MATRIX=ON` and runs 4 shards via `tools/ci/ctest_shards.py`.
- `test` and `coverage` configure `SPEEDGUN_LANE_ROLE=runtime`
  (`test` sets `SPEEDGUN_DBC_MATRIX=OFF`). Their entry set is strictly
  disjoint from `meta-and-gates`, and the union equals the full suite.
- `test-rocky`, `sanitize`, and `tsan` configure
  `SPEEDGUN_LANE_ROLE=runtime-toolchain` so every alternate compiler and
  sanitizer configuration still runs every runtime entry and every
  meta-toolchain entry.
- `rdct-verify` (depending on `meta-and-gates`, `test`, and `test-rocky`)
  and `coverage-report` download the runtime and `meta-junit-*` shards
  and merge them with `tools/ci/merge_junit.py` before running
  `rdct verify-run` and `rdct coverage --require 100`, removing the
  `meta-and-gates` start barrier from `test` and `test-rocky`.
- Continuous Integration presets use the `Ninja` generator and `lld`
  (`cmake/variables.cmake` selects `-fuse-ld=lld` when `ld.lld` is present),
  with per-shard target builds sized for the 20-job concurrency cap
  across `coverage` (4 shards), `sanitize` (3 shards), `tsan` (2 shards),
  `test-rocky` (3 shards), `test` (2 shards), `meta-and-gates` (2 shards),
  while keeping the three-scope `static-analysis` matrix (`library`,
  `tests`, `examples`). `library-only` and `rdct_tsan_scratch.py` enable `ccache`.
- `docs-deploy` adds `meta-and-gates` to its `needs` list.

### Build-tree write removal

- `tools/rdct/vendored_cases.py` (`quill_gate_compile`) reads
  `CMakeFiles/speedgun-ng_speedgun-ng.dir/flags.make` and compiles
  `source/quill/quill_gate.cpp` into a temporary directory instead of
  deleting `quill_gate.cpp.o` or invoking `cmake --build` on the main tree.
- `test/foundation_docs_gate.py` (`_counter_probe_ok`) verifies target
  registration in `CMakeFiles/Makefile2` and runs the already-built
  `docs_counter_probe` binary without calling `cmake --build`.
- `test/rdct_product_cases.py` executes `dbc-gate` and `validate`
  recipes into scratch directories and installs via a patched copy of
  `cmake_install.cmake` so `install_manifest.txt` never writes to the
  main build tree.
- `RESOURCE_LOCK main_build_tree` and `PROCESSORS 4` are removed from
  `cmake/rdct.cmake` and `test/CMakeLists.txt`.

### Command-line tests under coverage (R-7 evaluation)

The six subprocess-heavy compiled command-line tests
(`harness_graph_report_test`, `harness_hunt_cli_test`, `harness_cli_test`,
`harness_precheck_test`, `harness_cli_sources_test`, and
`harness_topdown_run_test`) spawn child processes to isolate process-wide
provider registration, scripted host state, explicit `envp` environments,
and CPU affinity masks. They remain unchanged in pull request 1 to guarantee
identical `SF`, `DA`, and `BRDA` coverage records.

## New EARS requirements

- `SG-HARN-EXECUTION-737`: decided by `rdct_migrated_cases::migrated.ci.lane_roles`.
- `SG-HARN-EXECUTION-738`: decided by `rdct_migrated_cases::migrated.ci.union_junit`.
- `SG-HARN-EXECUTION-739`: decided by `rdct_migrated_cases::migrated.ci.meta_toolchain_lanes`.
- `SG-HARN-EXECUTION-740`: decided by `rdct_migrated_cases::migrated.ci.no_main_tree_writes`.

## CTest entry classification table (234 entries)

| Entry | Class | Lanes | Evidence |
| --- | --- | --- | --- |
| `barrier_shape` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `base_cli_matrix` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `cli_shape` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `counters_clock_push_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_clock_raw_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_compile_fail` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `counters_core_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_counter_limits_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_fake_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_gate_cases` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `counters_giraffe_example` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_group_probe_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_header_purity` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `counters_kernel_calls_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_limit_fill_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_limit_lifecycle_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_limit_source_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_linux_pmu_seam_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_metric_columns_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_metric_formula_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_metric_lookup_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_metric_threadless_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_metric_trees_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_noalloc_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_objects_limit_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_objects_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_overhead` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_pmu_provider_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_pmu_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_pmu_window_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_provider_ext_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_push_atomic_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `counters_raw_event_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_recorder_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_registration_order_test_clock_first` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_registration_order_test_pmu_first` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_standalone_example` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_topdown_groups_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_topdown_select_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_topdown_source_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_trap_checked` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_trap_checked_rejects_unknown_mode` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `counters_tsc_read_shape` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `counters_tsc_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `dbc_asm_smoke` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `dbc_compile_fail` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `dbc_dependency_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `dbc_gate_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `dbc_literal_fixture` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `dbc_matrix_observe_off_o0` | meta-toolchain | meta-and-gates, test-rocky, tsan | Design-by-contract semantics matrix cell gated by SPEEDGUN_DBC_MATRIX |
| `dbc_matrix_off_o0` | meta-toolchain | meta-and-gates, test-rocky, tsan | Design-by-contract semantics matrix cell gated by SPEEDGUN_DBC_MATRIX |
| `dbc_matrix_off_o2` | meta-toolchain | meta-and-gates, test-rocky, tsan | Design-by-contract semantics matrix cell gated by SPEEDGUN_DBC_MATRIX |
| `dbc_matrix_on_o0` | meta-toolchain | meta-and-gates, test-rocky, tsan | Design-by-contract semantics matrix cell gated by SPEEDGUN_DBC_MATRIX |
| `dbc_matrix_on_o2` | meta-toolchain | meta-and-gates, test-rocky, tsan | Design-by-contract semantics matrix cell gated by SPEEDGUN_DBC_MATRIX |
| `dbc_semantic_shapes` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `dbc_standalone_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `dbc_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `dbc_trap_checked` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `example_drift` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `example_drift_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `example_run` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `example_run_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `foundation_docs` | hybrid (meta half) | meta-and-gates | Meta sub-cases (RDCT_CASE_SET=meta) reading repository and static rules |
| `foundation_docs_runtime` | hybrid (runtime half) | test, coverage, test-rocky, sanitize, tsan | Runtime sub-cases (RDCT_CASE_SET=runtime) executing compiled lane binaries or probes |
| `foundation_gate` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `harness_aggregates_only_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_argument_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_calibration_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_callback_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_capture_macro_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_capture_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_catalog_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cli_graph_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cli_interleave_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cli_placement_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cli_sources_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cli_table_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cli_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cli_threads_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_compare_cli_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_compare_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_complexity_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_context_barrier_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_context_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_cpu_leaf_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_custom_stats_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_disabled_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_execution_context_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_family_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_fixture_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_fwq_ftq_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_gap_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_graph_file_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_graph_gate_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_graph_model_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_graph_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_group_cli_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_group_layout_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_group_partition_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_group_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_group_run_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_growth_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_host_record_check_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_host_record_schema_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_host_record_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_cli_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_collect_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_json_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_json_test_no_hunt` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_plan_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_rank_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_rank_trap_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hunt_topdown_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hwlat_probe_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_hwlat_tracer_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_instance_name_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_jitter_bytes_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_jitter_cli_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_jitter_preset_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_jitter_probe_alloc_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_jitter_probe_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_jitter_window_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_json_load_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_json_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_json_schema_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_label_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_latency_counters_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_limit_disclosure_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_manual_time_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_noise_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_noise_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_numa_placement_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_pass_collect_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_pass_plan_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_pass_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_pass_report_test_identity` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_pause_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_percentile_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_placement_preset_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_placement_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_precheck_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_raw_events_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_real_time_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_registry_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_spectrum_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_statistics_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_template_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_threads_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_throughput_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_time_columns_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_time_unit_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_topdown_option_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_topdown_report_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_topdown_run_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_topology_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `harness_user_counters_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `hdrhistogram_nm_proof` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `hdrhistogram_purity_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `host_record_check` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `host_record_check_bogus_option` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `host_record_gate_bad_record` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `host_record_gate_good_record` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `host_record_write` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `hwloc_nm_proof` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `hwloc_purity_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `ignore_contracts_shape` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `loop_shape` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `pause_bound_removed` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `pmu_events_check` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `prepush_fixture` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `prose_gate_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `quill_dependency_check` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `quill_purity_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_baseline` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_categories` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_cli_design` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_cpu_affinity_suite` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `rdct_criteria` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_deciding_static` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_design` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_ears` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_ears_form` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_freshness` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_hierarchy` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_ids` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_matrix` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_migrated_cases` | hybrid (meta half) | meta-and-gates | Meta sub-cases (RDCT_CASE_SET=meta) reading repository and static rules |
| `rdct_migrated_cases_runtime` | hybrid (runtime half) | test, coverage, test-rocky, sanitize, tsan | Runtime sub-cases (RDCT_CASE_SET=runtime) executing compiled lane binaries or probes |
| `rdct_mutation_audit` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_mutation_audit_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_obligation_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_obligations` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_pins` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_process` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_product_cases` | hybrid (runtime half) | test, coverage, test-rocky, sanitize, tsan | Runtime sub-cases (RDCT_CASE_SET=runtime) executing compiled lane binaries or probes |
| `rdct_product_cases_meta` | hybrid (meta half) | meta-and-gates | Meta sub-cases (RDCT_CASE_SET=meta) reading repository and static rules |
| `rdct_program_gate` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_prose` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_query` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_schema` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_store_gate` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_sweep` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_tsan_scratch` | runtime | test, coverage, test-rocky, sanitize | Builds TSan scratch recorder test for rdct_product_cases (excluded in tsan lane) |
| `rdct_usecases` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `rdct_verify_run_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `report_shape` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_execution_graphs_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_fixtures` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `report_shape_fwq_ftq_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_guide_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_hunt_rank_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_hunt_topdown_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_hwlat_probe_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_jitter_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_json_reports_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_numa_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_shape_percentiles_sample` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `report_view_cli_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `simdjson_nm_proof` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `simdjson_purity_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `simulation_mark_shape` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `simulation_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `snippet_compile` | meta-toolchain | meta-and-gates, test-rocky, sanitize, tsan | Compiles with the lane compiler or inspects lane build-tree artifacts |
| `test_tier_labels` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `time_source_gate` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `vendored_cases` | hybrid (meta half) | meta-and-gates | Meta sub-cases (RDCT_CASE_SET=meta) reading repository and static rules |
| `vendored_cases_runtime` | hybrid (runtime half) | test, coverage, test-rocky, sanitize, tsan | Runtime sub-cases (RDCT_CASE_SET=runtime) executing compiled lane binaries or probes |
| `views_test` | runtime | test, coverage, test-rocky, sanitize, tsan | Compiled C++ test binary built and executed under lane flags |
| `yaml_nm_proof` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `yaml_purity_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
| `zlib_nm_proof` | runtime | test, coverage, test-rocky, sanitize, tsan | Executes compiled lane binary or audits lane-built archive symbols |
| `zlib_purity_scan` | meta-portable | meta-and-gates | Repository, fixture, documentation, or RDCT registry check independent of lane flags |
