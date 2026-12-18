# Mutation audit

Final seed: 20261218 (50 of 50 killed).

Seed history: 20261208 (one survivor, SG-HARN-REGISTRATION-017, fixed by requiring both fixture halves); 20261209 (50 of 50 killed, superseded by the store fixes); 20261210 (50 of 50 killed, archived); 20261218 (current, 50 of 50 killed; the sample no longer carries SG-HUNT-CORE-413 because the VIPER-26-02 fix grew the record pool by one; the 413 evidence stands as a history item below).

Target rule: the mutation changes code, a gate script, or a registry entry that the deciding case runs. No row touches test/, and no row changes line 1. The store has 2,165 records at this seed.

Evidence method: for each killed row the worktree carried one mutation under source/, include/, tools/, or cmake/; the deciding ctest entry ran alone and printed an exact RDCT-CASE FAIL line with nonzero exit; the original bytes returned, the target rebuilt, and the baseline ctest printed the exact RDCT-CASE PASS line with exit zero. Scratch evidence is under build/rdct-scratch/.

Weak tests fixed: this seed lifts the five document and record cases that read only spec, doc, or constitution files into gate scripts under tools/docs with good and bad fixtures (building_destinations_gate.py, platform_definition_gate.py, host_acceptance_gate.py, finding_lists_gate.py, sampling_figures_gate.py), so the mainpage destinations, platform definition, acceptance host fields, analyzer finding lists, and sampling figures cases each decide a real gate. The remaining rows mutate product code, gate scripts, or registry entries that their deciding cases run.

## Seed 20261218 main table: the exact seed-20261218 sample

| record | deciding case | file:line | mutation | result |
| --- | --- | --- | --- | --- |
| SG-HARN-REPORTING-133 | case:harness_compare_cli_test::compare_cli.usage_fault | source/harness/options.cpp:286 | misspell the compare option name in the usage fault message | killed |
| SG-CNT-COLLECTION-021 | case:counters_fake_test::fake.compile_zero_reads | include/speedgun-ng/counters_fake.hpp:254 | answer a nonzero read count so the zero-read case fails | killed |
| SG-HARN-EXECUTION-409 | case:harness_topdown_run_test::tdrun.the_block_stands_after_the_result_tables | source/harness/report.cpp:454 | return from the topdown block printer before printing it | killed |
| SG-HARN-EXECUTION-461 | case:harness_fwq_ftq_test::fwq_series_stats | source/harness/jitter_probe.cpp:687 | cap the series buffer at 500 samples so the 1000-unit clean series drops half its samples | killed |
| SG-CNT-COLLECTION-052.2 | case:counters_tsc_test::tsc.frequency_zero | source/counters/clock_provider.cpp:287 | publish a nonzero TSC frequency so the zero-frequency case fails | killed |
| SG-HARN-EXECUTION-513.3 | case:rdct_product_cases::product.tests.tsan_concurrent | source/counters/system.cpp:393 | drop the handle-map lock so concurrent object resolution races under the thread sanitizer | killed |
| SG-HUNT-CORE-015.1 | case:harness_hunt_rank_test::rank.statistics_summary | source/harness/hunt_plan.cpp:325 | report the mean instead of the median as each event's rate | killed |
| SG-HUNT-CORE-167 | case:foundation_docs::mainpage.execution_graphs_example | tools/docs/execution_graphs_example_gate.py:34 | misspell the report_shape needle the example gate searches for | killed |
| SG-FND-PROSE-004 | case:foundation_docs::prose.exemptions | tools/prose/prose_gate.py:112 | match a blockquote line only under a hash marker instead of the quote marker | killed |
| SG-HARN-EXECUTION-349 | case:harness_precheck_test::precheck.attribution | source/harness/jitter_probe.cpp:2607 | reverse the interrupt snapshot subtraction order so the window delta resolves absent | killed |
| SG-HARN-REPORTING-152 | case:harness_json_load_test::json.loader_error | source/harness/json_load.cpp:3448 | misspell the schema version key in the loader | killed |
| SG-HUNT-CORE-412 | case:rdct_migrated_cases::migrated.hunt.identity_tokens | source/harness/hunt.cpp:2 | place a person email token in the hunt driver comment | killed |
| SG-HARN-TOPOLOGY-020 | case:harness_placement_report_test::topology.console_line | source/harness/report.cpp:499 | rename the l3-groups label in the topology console line | killed |
| SG-HARN-EXECUTION-092.1 | case:harness_label_test::label.trailing | source/harness/report.cpp:775 | rename the repetition row's trailing label field key so no row ends with the label field | killed |
| SG-CNT-COLLECTION-023.3 | case:counters_linux_pmu_seam_test::pmu.fast_window_only_fast | source/counters/linux_pmu/group_io.cpp:594 | the fast-window layout guard refuses an empty layout rather than a multi-source one | killed |
| SG-FND-CONTRACTS-002 | case:dbc_test::contracts.precondition | include/speedgun-ng/dbc.hpp:255 | dispatch the precondition check under the postcondition kind | killed |
| SG-HARN-EXECUTION-504 | case:harness_json_load_test::json.pass_forms_load | source/harness/json_report.cpp:928 | rename the writer's pass-count key in the entry object | killed |
| SG-HARN-EXECUTION-555 | case:prose_gate_fixtures::home_path | tools/prose/prose_rules.yaml:153 | misspell the home path token in the rule | killed |
| SG-HARN-EXECUTION-021 | case:harness_time_columns_test::metric.attach_fields | source/harness/report.cpp:741 | invert the scaled flag print of the metric field | killed |
| SG-HARN-EXECUTION-570 | case:counters_limit_lifecycle_test::limit.ended_system | source/counters/system.cpp:289 | a scripted limit stages only when it exceeds one | killed |
| SG-HARN-REPORTING-221.1 | case:rdct_product_cases::product.report.fixture_render | tools/report_view.cpp:211 | exit 0 instead of 2 when the report document is missing | killed |
| SG-HARN-EXECUTION-385 | case:counters_topdown_select_test::topdown.table_selection | source/counters/linux_pmu/table_parse.cpp:781 | a mapping row hits only when both the stepping key and the model key match | killed |
| SG-HUNT-CORE-131 | case:harness_hunt_cli_test::cli.machine_leaf_refusal | source/harness/hunt_cli.cpp:677 | reword the catalog-address refusal line | killed |
| SG-HARN-EXECUTION-680 | case:rdct_migrated_cases::migrated.acceptance.host_fields | tools/docs/host_acceptance_gate.py:29 | misspell the kernel token in the record check | killed |
| SG-HARN-EXECUTION-139 | case:harness_execution_context_test::ctx.wait_modes | source/harness/execution_context.cpp:729 | policy() answers the default policy for every context, so an explicit wait mode reads back block | killed |
| SG-FND-CONTRACTS-039 | case:foundation_docs::contracts.out_of_line_dispatch | include/speedgun-ng/dbc.hpp:131 | print the predicate text in place of the violation message | killed |
| SG-FND-PLATFORM-002 | case:foundation_gate::platform_supported_definition | tools/docs/platform_definition_gate.py:36 | misspell the Linux toolchain token in the check | killed |
| SG-CNT-COLLECTION-068 | case:counters_clock_raw_test::clock.cumulative_points | source/counters/clock_provider.cpp:106 | the raw monotonic clock subtracts its nanosecond term instead of adding it | killed |
| SG-HARN-REPORTING-196 | case:harness_jitter_cli_test::jitter.cpuset_limit | source/harness/cli.cpp:1797 | never set the cpuset-limit flag | killed |
| SG-HARN-REPORTING-223 | case:rdct_product_cases::product.dbc.public_contracts | tools/dbc/dbc_pair_gate.py:777 | rename the documented-not-enforced drift token | killed |
| SG-HARN-REPORTING-063 | case:harness_json_report_test::json.write_figures | source/harness/json_report.cpp:1382 | rename the pre-check stats gap-count key | killed |
| SG-HARN-EXECUTION-662 | case:rdct_migrated_cases::migrated.analyzer.finding_lists | tools/docs/finding_lists_gate.py:50 | misspell the throwaway branch token in the check | killed |
| SG-HARN-EXECUTION-096 | case:harness_custom_stats_test::custom_stats.refused | source/harness/runner.cpp:3585 | push the statistic value regardless of the function's answer, so a declined statistic prints its default field | killed |
| SG-HARN-REPORTING-094 | case:harness_compare_test::compare.added_removed | source/harness/compare.cpp:1941 | carry a zero absolute change on the added and removed entries | killed |
| SG-CNT-COLLECTION-112 | case:counters_linux_pmu_seam_test::pmu.per_device_mode | source/counters/linux_pmu/group_io.cpp:126 | a syscall-mode member never opens a read group of its own once any member has, so the refused device's leaf rides the granting device's group and the fast-window guard admits the plan | killed |
| SG-HARN-REGISTRATION-018 | case:harness_callback_test::registration.callbacks | source/harness/runner.cpp:2926 | run the setup callback twice per run | killed |
| SG-FND-CONTRACTS-038 | case:foundation_docs::contracts.predicate_first | include/speedgun-ng/dbc.hpp:473 | invert the precondition guard so the check fires only when satisfied | killed |
| SG-DOC-MAINPAGE-023 | case:foundation_docs::mainpage.build_page_destinations | tools/docs/building_destinations_gate.py:28 | append a wrong letter to the Quality gates heading token | killed |
| SG-CNT-COLLECTION-032 | case:counters_recorder_test::recorder.overhead_floor | source/counters/plan.cpp:309 | the calibrated minimum accessor answers the negated minimum | killed |
| SG-FND-NAMING-302 | case:rdct_migrated_cases::migrated.foundation.sampling_figures | tools/docs/sampling_figures_gate.py:17 | lower the sampling move allowance to one percent | killed |
| SG-HUNT-CORE-011 | case:harness_hunt_plan_test::plan.seed_order | source/harness/hunt.cpp:809 | treat seed 1 like seed 0 so two seeds give one order | killed |
| SG-CNT-COLLECTION-025.1 | case:counters_trap_checked::trap.overrun | include/speedgun-ng/counters_measurement.hpp:510 | the recorder handle samples through the ring core instead of the hard-stop core | killed |
| SG-HARN-EXECUTION-463.5 | case:harness_jitter_bytes_test::jitter.default_document | source/harness/json_report.cpp:392 | rename the gaps-per-second JSON key | killed |
| SG-VND-HWLOC-011 | case:vendored_cases::vendored.hwloc.module_delivery | tools/hwloc/hwloc_purity_scan.sh:120 | reword the zero-findings summary line | killed |
| SG-CNT-PROBE-034.3 | case:rdct_product_cases::product.counters.no_layout_accessor | include/speedgun-ng/counters_measurement.hpp:888 | add a public CompiledPlan type carrying a layout accessor | killed |
| SG-HARN-EXECUTION-010.1 | case:harness_growth_test::growth.divisor_floor | source/harness/detail/calibration.hpp:143 | raise the ordinary growth factor from 1.4 to 1.5 so an equal decision time answers 1500 instead of 1400 | killed |
| SG-HARN-EXECUTION-373 | case:harness_hunt_cli_test::cli.baseline_refusals | source/harness/hunt_cli.cpp:787 | rename the baseline needs-hunt refusal word | killed |
| SG-HUNT-CORE-212 | case:harness_hunt_cli_test::cli.topdown_level | source/harness/report.cpp:364 | invert the supported-record gate in the topdown printer | killed |
| SG-CNT-COLLECTION-157 | case:counters_linux_pmu_seam_test::pmu.uncore_instances | source/counters/linux_pmu/provider.cpp:480 | a suffixed unit reaches a device only when that device's class carries no instance suffix | killed |
| SG-HARN-EXECUTION-327 | case:rdct_product_cases::product.example.hunt_rank_gate | tools/docs/hunt_rank_example_gate.py:24 | rename the promotion token the hunt rank gate requires | killed |

## Extra table: foundation records

| record | deciding case | file:line | mutation | result |
| --- | --- | --- | --- | --- |
| SG-FND-CONTRACTS-003 | case:dbc_test::contracts.postcondition | include/speedgun-ng/dbc.hpp:274 | dispatch the postcondition check under the precondition kind | killed |
| SG-FND-CONTRACTS-007 | case:dbc_test::contracts.assertion | include/speedgun-ng/dbc.hpp:312 | dispatch the assertion check under the invariant kind | killed |
| SG-FND-CONTRACTS-025 | case:foundation_docs::contracts.one_enforcement | tools/docs/contracts_registry_gate.py:45 | accept a registry entry with no enforcement function | killed |
| SG-FND-CONTRACTS-026 | case:foundation_docs::contracts.macro_registry | tools/dbc/dbc_gate_common.py:115 | accept a registry enforcement function that does not match its kind | killed |
| SG-FND-CONTRACTS-027 | case:foundation_docs::contracts.doc_gate | tools/dbc/dbc_doc_gate.py:460 | report no missing contract documentation | killed |
| SG-FND-CONTRACTS-028 | case:foundation_docs::contracts.pair_gate | tools/dbc/dbc_pair_gate.py:774 | drop enforced-not-documented kinds from the pair check | killed |
| SG-FND-CONTRACTS-032 | case:foundation_docs::contracts.coverage_roots | cmake/coverage.cmake:112 | omit the public include root from the coverage extract | killed |
| SG-FND-CONTRACTS-033 | case:dbc_dependency_scan::contracts.no_external_dependency | tools/dbc/dependency_scan.sh:106 | classify the hwloc vendor link as a library runtime dependency | killed |
| SG-FND-CONTRACTS-037 | case:foundation_docs::contracts.self_contained | tools/docs/contracts_header_gate.py:35 | accept a non-standard header include | killed |

## SG-HUNT-CORE-413 lift note

The child-environment check decides through a compiled probe (VULTURE-26-02). The deciding case compiles source/harness/cli.cpp fresh, links the built libraries, calls sg::detail::environmentRows and environmentRowOf, and forks a child with the explicit environment array the rows build. The recorded mutation changes the entry split at source/harness/cli.cpp:335 from '=' to ':'; the child then inherits no rows, the case answers FAIL at rc 8, and the baseline answers PASS at rc 0. SG-HUNT-CORE-413 left the seed sample when the VIPER-26-02 fix grew the record pool by one record; the probe, the hygiene gate, and the evidence stay shipped. The hygiene gate at tools/rdct/child_environment_gate.py strips comments before scanning the child-launch body, so setenv(, putenv(, and clearenv( cannot hide in a comment; the bad fixture plants a live call and a comment-hidden call, and the gate rejects both.
