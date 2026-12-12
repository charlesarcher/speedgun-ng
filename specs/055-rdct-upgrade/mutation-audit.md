# Mutation audit

Final seed: 20261209

Seed history: 20261208 (one survivor SG-HARN-REGISTRATION-017, fixed by requiring both fixture halves), 20261209 (final sample).

Weak tests fixed: fixture.setUp both halves; taskset made-up cpu scan; percentile output switch order; recorder start-gap order; threads index order; jitter.root_stats scope; topology child failure counter; area scenario order; cli disclosure case shape; 185 split.

| record | deciding case | file:line | mutation | result |
| --- | --- | --- | --- | --- |
| SG-HARN-EXECUTION-005.2 | case:harness_calibration_test::calib.walk | source/harness/report.cpp:719 | write row.iterations as 1 | killed |
| SG-HUNT-CORE-021 | case:harness_hunt_json_test::json.hunt_keys | source/harness/json_report.cpp:978 | rename hunt noisePercent to noise | killed |
| SG-HARN-REPORTING-221.2 | case:rdct_product_cases::product.counters.taskset | test/source/counters_fake_test.cpp:518 | change fake cpu 0 to cpu 3 | killed |
| SG-HARN-EXECUTION-152 | case:harness_threads_test::threads.index_count | source/harness/runner.cpp:930 | pass body index 0 instead of index | killed |
| SG-HARN-EXECUTION-256 | case:harness_cli_sources_test::cli.file_unknown | source/harness/options.cpp:2093 | change unknown option text to bad option | killed |
| SG-HARN-EXECUTION-579 | case:counters_raw_event_test::raw.leaf_word | source/counters/linux_pmu/provider.cpp:802 | change kHexRadix 16 to 10 | killed |
| SG-HARN-TOPOLOGY-066.2 | case:harness_json_load_test::json.context_group | source/harness/json_report.cpp:805 | rename context group key to contextGroup | killed |
| SG-HARN-COMPARISON-006.3 | case:harness_jitter_window_test::jitter.disclosure | source/harness/report.cpp:1129 | change jitter threshold label ns to ms | killed |
| SG-HARN-REPORTING-066 | case:harness_cli_test::option.no_output_file | source/harness/detail/internal.hpp:678 | default jsonPath to speedgun-ng.json | killed |
| SG-HARN-REPORTING-056 | case:harness_json_report_test::json.refused_column | source/harness/detail/json_report.hpp:82 | treat ABSENT as figure-bearing | killed |
| SG-HARN-REPORTING-013.2 | case:harness_percentile_test::percentile.holds_chunk | source/harness/percentiles.cpp:121 | use rank instead of rank-1 above p90 | killed |
| SG-HUNT-CORE-024 | case:harness_hunt_json_test::json.schema_keys | docs/schema/report-v1.json:1150 | remove norm from hunt x-order | killed |
| SG-HARN-EXECUTION-062.1 | case:harness_manual_time_test::manual.real_sum | source/harness/runner.cpp:2172 | set manual realNs to 0 | killed |
| SG-HARN-REPORTING-179 | case:rdct_product_cases::product.jitter.placement_plan | test/source/harness_jitter_probe_test.cpp:1 | rename synthetic to fixture | killed |
| SG-HUNT-CORE-127 | case:harness_hunt_cli_test::cli.raw_code | source/harness/detail/hunt_selection.hpp:116 | make hasRawCodeShape return false | killed |
| SG-CNT-COLLECTION-018.3 | case:counters_recorder_test::recorder.first_to_last_fold | include/speedgun-ng/counters_measurement.hpp:695 | end first-to-last fold at point 1 | killed |
| SG-HUNT-CORE-029 | case:harness_cli_table_test::table.hunt_names | source/harness/detail/options.hpp:107 | change kHuntOption 270 to 269 | killed |
| SG-FND-CONTRACTS-033 | case:dbc_dependency_scan::contracts.no_external_dependency | CMakeLists.txt:1 | link speedgun-ng_speedgun-ng PUBLIC fmt::fmt | killed |
| SG-RDCT-REQ-019 | case:rdct_store_gate::gate_test_exists | tools/rdct/rdct_validate.py:152 | skip missing test verifier | killed |
| SG-HARN-TOPOLOGY-072.1 | case:rdct_product_cases::product.topology.synthetic_tests | test/source/harness_group_layout_test.cpp:100 | rename layoutPath and installTest tokens | killed |
| SG-DOC-MAINPAGE-003 | case:foundation_docs::mainpage.setup_requirements | README.md:20 | change C++23 to C++20 in getting started | killed |
| SG-HARN-TOPOLOGY-052 | case:harness_group_layout_test::topology.group_reader | source/harness/group_layout.cpp:38 | change kGroupsKey groups to group | killed |
| SG-DOC-MAINPAGE-001 | case:foundation_docs::mainpage.opening_part | README.md:68 | change What speedgun does heading | killed |
| SG-FND-CONTRACTS-016 | case:dbc_semantic_shapes::contracts.default_enforce | include/speedgun-ng/dbc.hpp:11 | default SG_CONTRACTS_SEMANTIC to 1 | killed |
| SG-VND-QUILL-008 | case:vendored_cases::vendored.quill.gate.2 | source/quill/quill_gate.cpp:1 | empty the quill gate source | killed |
| SG-FND-NAMING-015 | case:foundation_gate::naming_rename_map | docs/pages/identifier-rename-map.md:1 | change f7591cc to f7591cd | killed |
| SG-CNT-PROBE-012 | case:counters_group_probe_test::probe.cap_no_bound | source/counters/linux_pmu/group_probe.cpp:139 | change cap loop <= to < | killed |
| SG-FND-PROSE-011 | case:foundation_docs::prose.non_imperative | tools/prose/prose_gate.py:1135 | bypass non-imperative rule | killed |
| SG-VND-YAMLCPP-011 | case:vendored_cases::vendored.yaml_cpp.symbol.2 | source/yaml/yaml_gate.cpp:27 | point link proof at nullptr | killed |
| SG-CNT-PROBE-043 | case:rdct_product_cases::product.tests.no_sleep_clock_counters | test/source/counters_core_test.cpp:1 | plant clock_gettime in counters test source | killed |
| SG-HARN-TOPOLOGY-055 | case:harness_group_layout_test::topology.group_file | source/harness/group_layout.cpp:38 | change kGroupsKey groups to group | killed |
| SG-RDCT-REQ-012 | case:rdct_store_gate::database_tables | tools/rdct/rdct_db.py:20 | rename test_cases table to test_case | killed |
| SG-HARN-EXECUTION-276 | case:harness_cli_interleave_test::il.permutation | source/harness/options.cpp:1269 | corrupt shuffledOrder return | killed |
| SG-HARN-TOPOLOGY-003 | case:harness_topology_test::topology.layout_record | source/harness/topology.cpp:238 | set layout.packages to 0 | killed |
| SG-HARN-REPORTING-047 | case:harness_json_load_test::json.entry_fields | source/harness/json_load.cpp:2700 | force hideRepetitionRows false | killed |
| SG-CNT-COLLECTION-031 | case:counters_linux_pmu_seam_test::pmu.target_binding | source/counters/detail/pmu.hpp:616 | bind CPU target to cpu 0 | killed |
| SG-HARN-COMPARISON-006.1 | case:harness_jitter_window_test::jitter.raw_gaps | source/harness/json_report.cpp:1342 | pass rawGaps false | killed |
| SG-HARN-REPORTING-122 | case:harness_compare_test::compare.uncountable | source/harness/compare.cpp:1894 | disable uncountable metric check | killed |
| SG-HARN-GRAPH-010.2 | case:harness_graph_file_test::graph.schema_shape | docs/schema/graph-v1.json:13 | set additionalProperties true | killed |
| SG-HARN-EXECUTION-207 | case:rdct_product_cases::product.disclosure.printer | source/harness/report.cpp:1 | append a marker line | killed |
| SG-HARN-EXECUTION-298 | case:rdct_product_cases::product.drift.option_row_move | tools/docs/example_drift.py:537 | read last table cell instead of first | killed |
| SG-HUNT-CORE-216 | case:harness_hunt_report_test::report.area_cell_presence | source/harness/report.cpp:1322 | always print area cell | killed |
| SG-FND-PLATFORM-005 | case:foundation_gate::platform_amendment_lineage | .specify/memory/constitution.md:1 | change lineage Linux to Unix | killed |
| SG-HARN-EXECUTION-245 | case:harness_cli_sources_test::cli.env_interleave | source/harness/options.cpp:660 | disable interleave environment flag | killed |
| SG-HARN-COMPARISON-001.2 | case:counters_linux_pmu_seam_test::pmu.identity_words | source/counters/linux_pmu/table_parse.cpp:80 | return empty PmuIdent | killed |
| SG-FND-CONTRACTS-029 | case:foundation_docs::contracts.gate_scope | tools/dbc/dbc_doc_gate.py:58 | empty FUNCTION_REQUIRED | killed |
| SG-HARN-EXECUTION-262 | case:harness_cli_test::disclosure.line | source/harness/cli.cpp:120 | change disclosure lead text | killed |
| SG-HUNT-CORE-180 | case:harness_noise_report_test::noise.report_block | source/harness/report.cpp:1665 | change tracer engine header text | killed |
| SG-HARN-REPORTING-043 | case:foundation_docs::mainpage.report_schema | docs/schema/report-v1.json:11 | rename schemaVersion property | killed |
| SG-CNT-PROBE-005 | case:counters_group_probe_test::probe.both_kernel_shapes | source/counters/linux_pmu/group_probe.cpp:158 | return size instead of size-1 | killed |
