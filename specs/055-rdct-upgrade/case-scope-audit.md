# Case scope audit

Feature 055, task T098. Repository head 12fb748c with the uncommitted worktree. This audit reads the current `test/source/` tree and the current RDCT store; it does not read an earlier report. It is read-only apart from this file.

## Method

1. A lexical scan masks comments, string literals, character literals, raw strings, and digit separators, then finds every `RdctCase` declaration in `test/source/*.cpp`. The case scope is the innermost compound statement that holds the declaration.
2. `Direct` counts the `check(` calls written inside that scope. `Helpers` counts the distinct check sites in same-file functions and lambdas that the scope calls, transitively, because those checks run while the case is open. `Total` is the sum.
3. A tail check is a `check(` call after the scope closing brace, in the same parent block, before the next sibling case scope, with only declarations between it and the brace. Appendix A lists every tail check and what it asserts.
4. The deciding records of a case are the records whose `verification.deciding` names `case:<ctest>::<case>` in the current RDCT store. Membership in `verified_by` alone does not decide a record.
5. A tail check outside every scope is kept outside only when it observes another record or a fixture fact, and Appendix A records that reason. Appendix A holds 223 rows: 137 observe another record and 86 observe a fixture fact. Of those, 34 are former supported tail checks: 29 observe another record, 5 observe a fixture fact, and 0 cite the closing case's own record criterion.

## Result

- Files with an `RdctCase`: 97.
- Case declarations: 874. Unique case keys: 870.
- Declarations with a deciding record: 829.
- `check(` sites in scopes: 1530. Check sites reachable through helpers: 1306.
- Tail checks outside every scope: 223 in 76 cases. Appendix A records 137 as another record and 86 as a fixture fact, and every row carries one of those two reasons. 0 cite the closing case's own record criterion, and 0 reference an undecided record.
- Checks outside every scope that cite another record's criterion: 137; 0 cite the closing case's own record criterion; 0 cite an undecided record.
- Former supported tail-check subset: 34 remain outside; 29 observe another record, 5 observe a fixture fact, and 0 cite the closing case's own record criterion.

### Corrected stale rows

| Case | Records | Old row | Current source | Current row |
| --- | --- | --- | --- | --- |
| `harness_context_report_test::ctx_report.noise_warning` | SG-HARN-EXECUTION-161, SG-HARN-REPORTING-185.2 | 0 -> 0 | `test/source/harness_context_report_test.cpp:1263` holds `check(failed == before, ...)` inside the scope | 1 direct, 0 helper, 1 total |
| `harness_placement_report_test::topology.no_clock` | — | SG-HARN-TOPOLOGY-024 as deciding, 0 -> 0 | `test/source/harness_placement_report_test.cpp:405` holds `check(failed == before, ...)` inside the scope | 1 direct, 0 helper, 1 total |
| `harness_group_partition_test::groups.coverage` | SG-HARN-TOPOLOGY-037, SG-HARN-TOPOLOGY-038, SG-HARN-TOPOLOGY-049 | 3 -> 3 (scope in `exactCover`) | `test/source/harness_group_partition_test.cpp:739-740` opens the case in `main` and `741-757` call every helper, so all helper checks run inside it | 0 direct, 31 helper, 31 total |

`SG-HARN-TOPOLOGY-024` is decided by the shell case `time_source_gate::topology.no_sampling`, which scans the clock terms and the sampling-start terms over `source/harness/topology.cpp` and `source/harness/report.cpp` and prints its `RDCT-CASE` lines at `test/time_source_gate.sh:352-371`; `time_source_gate::hunt.no_plan_time_source` remains in `verified_by` and decides `SG-HUNT-CORE-009.3` alone. The C++ case `harness_placement_report_test::topology.no_clock` remains in `verified_by` as a supporting case: it runs the printed report and checks that the scenario keeps its failures, but it now decides no record. Any earlier statement that the topology clock case decided `SG-HARN-TOPOLOGY-024` is withdrawn.

### SG-VND-HWLOC-016

`datamodel/requirements/vendored/hwloc.yaml` sets `verification.deciding: case:vendored_cases::vendored.hwloc.stamp`. The tree resolves the item; it is not a blocker.

## Per case

`Direct` counts checks written in the scope. `Helpers` counts checks in same-file helpers the scope calls. `Total` is the sum. `—` means no record names this case as its deciding case.

| Case | File:line | Records | Direct | Helpers | Total |
| --- | --- | --- | ---: | ---: | ---: |
| `counters_clock_push_test::clock.catalog_modes` | `test/source/counters_clock_push_test.cpp:344` | SG-CNT-COLLECTION-023.1 | 10 | 12 | 22 |
| `counters_clock_push_test::clock.fast_path_no_syscall` | `test/source/counters_clock_push_test.cpp:256` | SG-CNT-COLLECTION-064.2 | 6 | 0 | 6 |
| `counters_clock_push_test::clock.machine_root` | `test/source/counters_clock_push_test.cpp:351` | SG-CNT-COLLECTION-004.1, SG-CNT-COLLECTION-033 | 1 | 0 | 1 |
| `counters_clock_push_test::clock.tsc_instruction` | `test/source/counters_clock_push_test.cpp:250` | SG-CNT-COLLECTION-064.1 | 1 | 0 | 1 |
| `counters_clock_push_test::clock.tsc_no_frequency` | `test/source/counters_clock_push_test.cpp:327` | SG-CNT-COLLECTION-061 | 2 | 0 | 2 |
| `counters_clock_push_test::clock.tsc_open_matches_catalog` | `test/source/counters_clock_push_test.cpp:435` | SG-CNT-COLLECTION-053 | 1 | 0 | 1 |
| `counters_clock_raw_test::clock.cumulative_points` | `test/source/counters_clock_raw_test.cpp:215` | SG-CNT-COLLECTION-013.1, SG-CNT-COLLECTION-067, SG-CNT-COLLECTION-068 | 1 | 0 | 1 |
| `counters_clock_raw_test::clock.monotonic_samples` | `test/source/counters_clock_raw_test.cpp:222` | SG-CNT-COLLECTION-069, SG-CNT-COLLECTION-069.4 | 1 | 0 | 1 |
| `counters_clock_raw_test::clock.new_thread_may_fall` | `test/source/counters_clock_raw_test.cpp:424` | SG-CNT-COLLECTION-127, SG-CNT-COLLECTION-128.3, SG-CNT-COLLECTION-127.2 | 1 | 0 | 1 |
| `counters_clock_raw_test::clock.no_oracle` | `test/source/counters_clock_raw_test.cpp:173` | SG-CNT-COLLECTION-069.1, SG-CNT-COLLECTION-069.2, SG-CNT-COLLECTION-069.3 | 4 | 0 | 4 |
| `counters_clock_raw_test::clock.order_guarantees` | `test/source/counters_clock_raw_test.cpp:393` | SG-CNT-COLLECTION-126, SG-CNT-COLLECTION-127.1 | 4 | 2 | 6 |
| `counters_clock_raw_test::clock.published_every_build` | `test/source/counters_clock_raw_test.cpp:462` | SG-CNT-COLLECTION-066 | 1 | 0 | 1 |
| `counters_clock_raw_test::clock.raw_epoch_ns` | `test/source/counters_clock_raw_test.cpp:147` | SG-CNT-COLLECTION-064 | 5 | 0 | 5 |
| `counters_clock_raw_test::clock.raw_leaf_address` | `test/source/counters_clock_raw_test.cpp:470` | SG-CNT-COLLECTION-062 | 1 | 0 | 1 |
| `counters_clock_raw_test::clock.raw_unit_and_mode` | `test/source/counters_clock_raw_test.cpp:479` | SG-CNT-COLLECTION-063, SG-CNT-COLLECTION-063.1 | 3 | 0 | 3 |
| `counters_core_test::core.catalog_fields` | `test/source/counters_core_test.cpp:329` | SG-CNT-COLLECTION-005 | 1 | 0 | 1 |
| `counters_core_test::core.deltas_carry_tags` | `test/source/counters_core_test.cpp:115` | SG-CNT-COLLECTION-014 | 0 | 0 | 0 |
| `counters_core_test::core.dimension_quotient` | `test/source/counters_core_test.cpp:98` | SG-CNT-COLLECTION-015.2 | 0 | 0 | 0 |
| `counters_core_test::core.fold_from_deltas` | `test/source/counters_core_test.cpp:274` | SG-CNT-COLLECTION-018 | 1 | 0 | 1 |
| `counters_core_test::core.gap_and_target_mask` | `test/source/counters_core_test.cpp:167` | SG-CNT-COLLECTION-149 | 0 | 0 | 0 |
| `counters_core_test::core.near_miss_suggestion` | `test/source/counters_core_test.cpp:301` | SG-CNT-COLLECTION-008 | 2 | 0 | 2 |
| `counters_core_test::core.outside_unit_unmapped` | `test/source/counters_core_test.cpp:354` | SG-CNT-COLLECTION-017.3 | 1 | 0 | 1 |
| `counters_core_test::core.read_path_no_tags` | `test/source/counters_core_test.cpp:148` | SG-CNT-COLLECTION-016 | 0 | 0 | 0 |
| `counters_core_test::core.result_disclosure_fields` | `test/source/counters_core_test.cpp:280` | SG-CNT-COLLECTION-019, SG-CNT-COLLECTION-019.2 | 1 | 0 | 1 |
| `counters_core_test::core.scalar_keeps_tag` | `test/source/counters_core_test.cpp:133` | SG-CNT-COLLECTION-015.3 | 0 | 0 | 0 |
| `counters_core_test::core.unit_dimension` | `test/source/counters_core_test.cpp:189` | SG-CNT-COLLECTION-017 | 5 | 0 | 5 |
| `counters_core_test::core.unknown_unit_named` | `test/source/counters_core_test.cpp:217` | SG-CNT-COLLECTION-017.1 | 1 | 0 | 1 |
| `counters_core_test::core.unknown_unit_no_substitute` | `test/source/counters_core_test.cpp:223` | SG-CNT-COLLECTION-017.2 | 1 | 0 | 1 |
| `counters_counter_limits_test::probe.device_scope` | `test/source/counters_counter_limits_test.cpp:735` | SG-CNT-PROBE-021, SG-CNT-PROBE-022 | 1 | 0 | 1 |
| `counters_fake_test::fake.availability_states` | `test/source/counters_fake_test.cpp:930` | SG-CNT-COLLECTION-006.1, SG-CNT-COLLECTION-103.5 | 5 | 0 | 5 |
| `counters_fake_test::fake.compile_zero_reads` | `test/source/counters_fake_test.cpp:488` | SG-CNT-COLLECTION-021, SG-CNT-COLLECTION-036 | 0 | 0 | 0 |
| `counters_fake_test::fake.composite_provenance` | `test/source/counters_fake_test.cpp:564` | SG-CNT-COLLECTION-020 | 1 | 0 | 1 |
| `counters_fake_test::fake.composite_ratio_product` | `test/source/counters_fake_test.cpp:1020` | SG-CNT-COLLECTION-019.3, SG-CNT-COLLECTION-019.1 | 1 | 0 | 1 |
| `counters_fake_test::fake.expression_shares_plan` | `test/source/counters_fake_test.cpp:749` | SG-CNT-COLLECTION-022.1 | 5 | 0 | 5 |
| `counters_fake_test::fake.fold_zero_reads` | `test/source/counters_fake_test.cpp:612` | SG-CNT-COLLECTION-021.1, SG-CNT-COLLECTION-048 | 1 | 0 | 1 |
| `counters_fake_test::fake.leaf_column_slot` | `test/source/counters_fake_test.cpp:577` | SG-CNT-COLLECTION-022 | 1 | 0 | 1 |
| `counters_fake_test::fake.open_no_window_stated` | `test/source/counters_fake_test.cpp:1327` | SG-CNT-COLLECTION-024.3 | 1 | 0 | 1 |
| `counters_fake_test::fake.open_refused` | `test/source/counters_fake_test.cpp:1320` | SG-CNT-COLLECTION-024.2 | 1 | 0 | 1 |
| `counters_fake_test::fake.permission_state` | `test/source/counters_fake_test.cpp:404` | SG-CNT-COLLECTION-006 | 1 | 0 | 1 |
| `counters_fake_test::fake.ratio_recipe` | `test/source/counters_fake_test.cpp:1144` | SG-CNT-COLLECTION-152 | 6 | 0 | 6 |
| `counters_fake_test::fake.register_after_open` | `test/source/counters_fake_test.cpp:419` | SG-CNT-COLLECTION-009.1 | 1 | 0 | 1 |
| `counters_fake_test::fake.register_before_open` | `test/source/counters_fake_test.cpp:352` | SG-CNT-COLLECTION-009 | 1 | 0 | 1 |
| `counters_fake_test::fake.repeated_fold_value` | `test/source/counters_fake_test.cpp:603` | SG-CNT-COLLECTION-021.2 | 1 | 0 | 1 |
| `counters_fake_test::fake.scope_matches_recorder` | `test/source/counters_fake_test.cpp:545` | SG-CNT-COLLECTION-030 | 1 | 0 | 1 |
| `counters_fake_test::fake.shared_ratio_exponent` | `test/source/counters_fake_test.cpp:1059` | SG-CNT-COLLECTION-041.2 | 2 | 0 | 2 |
| `counters_fake_test::fake.two_plans_own_window` | `test/source/counters_fake_test.cpp:624` | SG-CNT-COLLECTION-031.3 | 1 | 0 | 1 |
| `counters_fake_test::fake.wrap_delta` | `test/source/counters_fake_test.cpp:981` | SG-CNT-COLLECTION-013.2 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.both_kernel_shapes` | `test/source/counters_group_probe_test.cpp:513` | SG-CNT-PROBE-005, SG-CNT-PROBE-042.1 | 2 | 0 | 2 |
| `counters_group_probe_test::probe.cap_no_bound` | `test/source/counters_group_probe_test.cpp:395` | SG-CNT-PROBE-012, SG-CNT-PROBE-013, SG-CNT-PROBE-013.1 | 3 | 0 | 3 |
| `counters_group_probe_test::probe.closes_each_path` | `test/source/counters_group_probe_test.cpp:543` | SG-CNT-PROBE-016 | 3 | 1 | 4 |
| `counters_group_probe_test::probe.event_data` | `test/source/counters_group_probe_test.cpp:445` | SG-CNT-PROBE-023 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.every_nonfit_kind` | `test/source/counters_group_probe_test.cpp:545` | SG-CNT-PROBE-012.2 | 3 | 1 | 4 |
| `counters_group_probe_test::probe.exclude_kernel` | `test/source/counters_group_probe_test.cpp:455` | SG-CNT-PROBE-009 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.fitted_count` | `test/source/counters_group_probe_test.cpp:224` | SG-CNT-PROBE-006.1, SG-CNT-PROBE-011.1, SG-CNT-PROBE-012.3 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.gate_no_further` | `test/source/counters_group_probe_test.cpp:304` | SG-CNT-PROBE-015.1 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.gate_refusal_none` | `test/source/counters_group_probe_test.cpp:296` | SG-CNT-PROBE-015, SG-CNT-PROBE-042.4 | 2 | 0 | 2 |
| `counters_group_probe_test::probe.one_group_per_size` | `test/source/counters_group_probe_test.cpp:419` | SG-CNT-PROBE-008, SG-CNT-PROBE-042 | 2 | 0 | 2 |
| `counters_group_probe_test::probe.one_options_struct` | `test/source/counters_group_probe_test.cpp:493` | SG-CNT-PROBE-006 | 0 | 0 | 0 |
| `counters_group_probe_test::probe.one_read_per_size` | `test/source/counters_group_probe_test.cpp:243` | SG-CNT-PROBE-003, SG-CNT-PROBE-011 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.open_refused_stop` | `test/source/counters_group_probe_test.cpp:263` | SG-CNT-PROBE-002, SG-CNT-PROBE-042.2 | 2 | 0 | 2 |
| `counters_group_probe_test::probe.open_result_not_size` | `test/source/counters_group_probe_test.cpp:321` | SG-CNT-PROBE-011.3, SG-CNT-PROBE-042.3 | 3 | 0 | 3 |
| `counters_group_probe_test::probe.pinned_clear` | `test/source/counters_group_probe_test.cpp:467` | SG-CNT-PROBE-009.2 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.runs_short_stop` | `test/source/counters_group_probe_test.cpp:231` | SG-CNT-PROBE-002.1 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.seam_opens` | `test/source/counters_group_probe_test.cpp:439` | SG-CNT-PROBE-007 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.size_one_none` | `test/source/counters_group_probe_test.cpp:374` | SG-CNT-PROBE-014, SG-CNT-PROBE-042.5 | 3 | 0 | 3 |
| `counters_group_probe_test::probe.start_disabled` | `test/source/counters_group_probe_test.cpp:461` | SG-CNT-PROBE-009.1 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.stop_first_nonfit` | `test/source/counters_group_probe_test.cpp:237` | SG-CNT-PROBE-012.1 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.thread_binding` | `test/source/counters_group_probe_test.cpp:472` | SG-CNT-PROBE-009.3 | 1 | 0 | 1 |
| `counters_group_probe_test::probe.zero_enabled_not_fitting` | `test/source/counters_group_probe_test.cpp:348` | SG-CNT-PROBE-010, SG-CNT-PROBE-011.2 | 3 | 0 | 3 |
| `counters_kernel_calls_test::kernel.real_open_refused` | `test/source/counters_kernel_calls_test.cpp:148` | SG-HARN-COMPARISON-002 | 17 | 0 | 17 |
| `counters_limit_fill_test::probe.decode_pays_no_open` | `test/source/counters_limit_fill_test.cpp:229` | SG-CNT-PROBE-020.1, SG-CNT-PROBE-042.7 | 1 | 0 | 1 |
| `counters_limit_fill_test::probe.decoded_one_keeps_none` | `test/source/counters_limit_fill_test.cpp:221` | SG-CNT-PROBE-030 | 2 | 0 | 2 |
| `counters_limit_fill_test::probe.no_usable_event` | `test/source/counters_limit_fill_test.cpp:356` | SG-CNT-PROBE-024 | 3 | 0 | 3 |
| `counters_limit_fill_test::probe.no_watchdog_deduction` | `test/source/counters_limit_fill_test.cpp:299` | SG-CNT-PROBE-017, SG-CNT-PROBE-028 | 2 | 0 | 2 |
| `counters_limit_fill_test::probe.one_answer_per_process` | `test/source/counters_limit_fill_test.cpp:280` | SG-CNT-PROBE-019, SG-CNT-PROBE-042.6 | 2 | 0 | 2 |
| `counters_limit_fill_test::probe.own_type_and_words` | `test/source/counters_limit_fill_test.cpp:260` | SG-CNT-PROBE-009.4 | 1 | 0 | 1 |
| `counters_limit_fill_test::probe.silent_decode_searches` | `test/source/counters_limit_fill_test.cpp:252` | SG-CNT-PROBE-020 | 2 | 0 | 2 |
| `counters_limit_source_test::probe.clear_erases_source` | `test/source/counters_limit_source_test.cpp:140` | SG-CNT-PROBE-026 | 4 | 0 | 4 |
| `counters_limit_source_test::probe.limit_field_and_count` | `test/source/counters_limit_source_test.cpp:218` | SG-CNT-PROBE-025, SG-CNT-PROBE-031 | 4 | 0 | 4 |
| `counters_linux_pmu_seam_test::move.partial_open` | `test/source/counters_linux_pmu_seam_test.cpp:1174` | SG-CNT-COLLECTION-110, SG-HARN-EXECUTION-481 | 2 | 0 | 2 |
| `counters_linux_pmu_seam_test::pmu.absent_device_scope` | `test/source/counters_linux_pmu_seam_test.cpp:2242` | SG-CNT-COLLECTION-116.1 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.constraint_keys` | `test/source/counters_linux_pmu_seam_test.cpp:1886` | SG-CNT-COLLECTION-155 | 2 | 0 | 2 |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2129` | SG-CNT-COLLECTION-158 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.core_row_reaches_core` | `test/source/counters_linux_pmu_seam_test.cpp:2107` | SG-CNT-COLLECTION-116 | 3 | 0 | 3 |
| `counters_linux_pmu_seam_test::pmu.cpu_target_scope_gate` | `test/source/counters_linux_pmu_seam_test.cpp:4446` | SG-CNT-COLLECTION-119 | 4 | 0 | 4 |
| `counters_linux_pmu_seam_test::pmu.decode_recipe` | `test/source/counters_linux_pmu_seam_test.cpp:758` | SG-CNT-COLLECTION-040, SG-CNT-COLLECTION-100, SG-CNT-COLLECTION-151 | 6 | 0 | 6 |
| `counters_linux_pmu_seam_test::pmu.decode_width` | `test/source/counters_linux_pmu_seam_test.cpp:788` | SG-CNT-COLLECTION-100.1 | 6 | 0 | 6 |
| `counters_linux_pmu_seam_test::pmu.destroy_before_open` | `test/source/counters_linux_pmu_seam_test.cpp:1196` | SG-CNT-COLLECTION-111 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.destroy_releases` | `test/source/counters_linux_pmu_seam_test.cpp:1131` | SG-CNT-COLLECTION-109 | 2 | 0 | 2 |
| `counters_linux_pmu_seam_test::pmu.device_scope_data` | `test/source/counters_linux_pmu_seam_test.cpp:3879` | SG-CNT-COLLECTION-159 | 5 | 0 | 5 |
| `counters_linux_pmu_seam_test::pmu.embedded_tables` | `test/source/counters_linux_pmu_seam_test.cpp:3736` | SG-CNT-COLLECTION-120, SG-CNT-COLLECTION-120.1 | 4 | 0 | 4 |
| `counters_linux_pmu_seam_test::pmu.encodable_rows` | `test/source/counters_linux_pmu_seam_test.cpp:1423` | SG-CNT-COLLECTION-117, SG-CNT-COLLECTION-156 | 32 | 0 | 32 |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3000` | SG-CNT-COLLECTION-114 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.fast_window_only_fast` | `test/source/counters_linux_pmu_seam_test.cpp:3865` | SG-CNT-COLLECTION-023.3, SG-CNT-COLLECTION-023.2 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.identity_words` | `test/source/counters_linux_pmu_seam_test.cpp:2417` | SG-HARN-COMPARISON-001.2 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.mapfile_stepping_sweep` | `test/source/counters_linux_pmu_seam_test.cpp:2699` | SG-CNT-METRICS-036 | 6 | 0 | 6 |
| `counters_linux_pmu_seam_test::pmu.mapped_mask_keys` | `test/source/counters_linux_pmu_seam_test.cpp:1635` | SG-CNT-COLLECTION-154 | 2 | 0 | 2 |
| `counters_linux_pmu_seam_test::pmu.metric_formula_row` | `test/source/counters_linux_pmu_seam_test.cpp:3036` | SG-CNT-METRICS-013 | 5 | 0 | 5 |
| `counters_linux_pmu_seam_test::pmu.migrated_thread` | `test/source/counters_linux_pmu_seam_test.cpp:1025` | — | 4 | 1 | 5 |
| `counters_linux_pmu_seam_test::pmu.moving_sequence_zeroes` | `test/source/counters_linux_pmu_seam_test.cpp:722` | SG-CNT-COLLECTION-099 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.not_encodable_arms` | `test/source/counters_linux_pmu_seam_test.cpp:2259` | SG-CNT-COLLECTION-115, SG-CNT-COLLECTION-113.1 | 4 | 0 | 4 |
| `counters_linux_pmu_seam_test::pmu.page_gate` | `test/source/counters_linux_pmu_seam_test.cpp:476` | SG-CNT-COLLECTION-040.1, SG-HARN-EXECUTION-437 | 14 | 0 | 14 |
| `counters_linux_pmu_seam_test::pmu.per_device_mode` | `test/source/counters_linux_pmu_seam_test.cpp:3837` | SG-CNT-COLLECTION-112, SG-CNT-COLLECTION-160, SG-CNT-COLLECTION-161 | 5 | 0 | 5 |
| `counters_linux_pmu_seam_test::pmu.pinning_predicate` | `test/source/counters_linux_pmu_seam_test.cpp:1007` | — | 3 | 0 | 3 |
| `counters_linux_pmu_seam_test::pmu.read_mode_selection` | `test/source/counters_linux_pmu_seam_test.cpp:3698` | SG-CNT-COLLECTION-023 | 5 | 0 | 5 |
| `counters_linux_pmu_seam_test::pmu.register_filter` | `test/source/counters_linux_pmu_seam_test.cpp:1697` | SG-CNT-COLLECTION-153 | 9 | 0 | 9 |
| `counters_linux_pmu_seam_test::pmu.sampling_keys_no_encoding` | `test/source/counters_linux_pmu_seam_test.cpp:2297` | SG-CNT-COLLECTION-113 | 1 | 0 | 1 |
| `counters_linux_pmu_seam_test::pmu.stepping_boundary` | `test/source/counters_linux_pmu_seam_test.cpp:2580` | SG-CNT-METRICS-034, SG-CNT-METRICS-035 | 3 | 0 | 3 |
| `counters_linux_pmu_seam_test::pmu.target_binding` | `test/source/counters_linux_pmu_seam_test.cpp:4699` | SG-CNT-COLLECTION-031 | 2 | 0 | 2 |
| `counters_linux_pmu_seam_test::pmu.target_bits` | `test/source/counters_linux_pmu_seam_test.cpp:4328` | SG-CNT-COLLECTION-118, SG-CNT-COLLECTION-159.1 | 10 | 0 | 10 |
| `counters_linux_pmu_seam_test::pmu.time_recipe` | `test/source/counters_linux_pmu_seam_test.cpp:327` | SG-CNT-COLLECTION-101, SG-CNT-COLLECTION-150 | 14 | 0 | 14 |
| `counters_linux_pmu_seam_test::pmu.uncore_instances` | `test/source/counters_linux_pmu_seam_test.cpp:2197` | SG-CNT-COLLECTION-157 | 9 | 0 | 9 |
| `counters_metric_formula_test::metrics.conditional_form` | `test/source/counters_metric_formula_test.cpp:272` | SG-CNT-METRICS-005 | 7 | 0 | 7 |
| `counters_metric_formula_test::metrics.grammar_forms` | `test/source/counters_metric_formula_test.cpp:492` | SG-CNT-METRICS-003 | 0 | 20 | 20 |
| `counters_metric_formula_test::metrics.host_constant` | `test/source/counters_metric_formula_test.cpp:383` | SG-CNT-METRICS-006 | 3 | 0 | 3 |
| `counters_metric_formula_test::metrics.parser_functions` | `test/source/counters_metric_formula_test.cpp:220` | SG-CNT-METRICS-004 | 9 | 0 | 9 |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:331` | SG-CNT-METRICS-007 | 1 | 0 | 1 |
| `counters_metric_formula_test::metrics.refused_row_keeps_others` | `test/source/counters_metric_formula_test.cpp:465` | SG-CNT-METRICS-007.1 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.cycle_refused` | `test/source/counters_metric_lookup_test.cpp:383` | SG-CNT-METRICS-009 | 2 | 0 | 2 |
| `counters_metric_lookup_test::metrics.directory_parse_once` | `test/source/counters_metric_lookup_test.cpp:457` | SG-CNT-METRICS-002, SG-CNT-METRICS-019 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.duplicate_collision` | `test/source/counters_metric_lookup_test.cpp:392` | SG-CNT-METRICS-011, SG-HARN-COMPARISON-004, SG-HARN-COMPARISON-004.2 | 5 | 0 | 5 |
| `counters_metric_lookup_test::metrics.every_definition_row` | `test/source/counters_metric_lookup_test.cpp:875` | SG-CNT-METRICS-001 | 2 | 0 | 2 |
| `counters_metric_lookup_test::metrics.every_row_verdict` | `test/source/counters_metric_lookup_test.cpp:921` | SG-CNT-METRICS-038 | 0 | 0 | 0 |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:320` | SG-CNT-METRICS-012 | 2 | 0 | 2 |
| `counters_metric_lookup_test::metrics.host_table_once` | `test/source/counters_metric_lookup_test.cpp:466` | SG-CNT-METRICS-019.1 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.lookup_by_name` | `test/source/counters_metric_lookup_test.cpp:208` | SG-CNT-METRICS-015 | 2 | 0 | 2 |
| `counters_metric_lookup_test::metrics.miss_reason` | `test/source/counters_metric_lookup_test.cpp:435` | SG-CNT-METRICS-016 | 3 | 0 | 3 |
| `counters_metric_lookup_test::metrics.no_table_no_listing` | `test/source/counters_metric_lookup_test.cpp:751` | SG-CNT-METRICS-024 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.no_table_reason` | `test/source/counters_metric_lookup_test.cpp:741` | SG-CNT-METRICS-017 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.outside_cycle_available` | `test/source/counters_metric_lookup_test.cpp:407` | SG-CNT-METRICS-009.1 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.reference_expands` | `test/source/counters_metric_lookup_test.cpp:368` | SG-CNT-METRICS-008 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.scale_factor` | `test/source/counters_metric_lookup_test.cpp:227` | SG-CNT-METRICS-018 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.scale_table_complete` | `test/source/counters_metric_lookup_test.cpp:938` | SG-CNT-METRICS-018.2 | 1 | 0 | 1 |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:239` | SG-CNT-METRICS-018.1 | 3 | 0 | 3 |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:510` | SG-CNT-METRICS-010 | 2 | 0 | 2 |
| `counters_metric_lookup_test::metrics.unavailable_reason` | `test/source/counters_metric_lookup_test.cpp:500` | SG-CNT-METRICS-020 | 2 | 0 | 2 |
| `counters_metric_lookup_test::metrics.unknown_scale_refused` | `test/source/counters_metric_lookup_test.cpp:489` | SG-CNT-METRICS-018.3 | 1 | 0 | 1 |
| `counters_metric_trees_test::fact.core_wide` | `test/source/counters_metric_trees_test.cpp:544` | SG-HARN-EXECUTION-426 | 0 | 24 | 24 |
| `counters_metric_trees_test::fact.refusal` | `test/source/counters_metric_trees_test.cpp:191` | SG-HARN-EXECUTION-427 | 1 | 0 | 1 |
| `counters_metric_trees_test::fact.smt_fallback` | `test/source/counters_metric_trees_test.cpp:221` | SG-HARN-EXECUTION-438 | 4 | 1 | 5 |
| `counters_metric_trees_test::fact.smt_priority` | `test/source/counters_metric_trees_test.cpp:511` | — | 1 | 1 | 2 |
| `counters_noalloc_test::recorder.no_allocation` | `test/source/counters_noalloc_test.cpp:282` | SG-CNT-COLLECTION-026.1 | 1 | 0 | 1 |
| `counters_objects_test::objects.alias_canonical_path` | `test/source/counters_objects_test.cpp:283` | SG-CNT-COLLECTION-002.1 | 4 | 0 | 4 |
| `counters_objects_test::objects.alias_resolves` | `test/source/counters_objects_test.cpp:272` | SG-CNT-COLLECTION-002 | 1 | 0 | 1 |
| `counters_objects_test::objects.canonical_path` | `test/source/counters_objects_test.cpp:229` | SG-CNT-COLLECTION-001.2 | 1 | 0 | 1 |
| `counters_objects_test::objects.catalog_attachment` | `test/source/counters_objects_test.cpp:255` | SG-CNT-COLLECTION-001.6, SG-CNT-COLLECTION-004 | 1 | 0 | 1 |
| `counters_objects_test::objects.description` | `test/source/counters_objects_test.cpp:234` | SG-CNT-COLLECTION-001.3 | 1 | 0 | 1 |
| `counters_objects_test::objects.diagnostic_path` | `test/source/counters_objects_test.cpp:297` | SG-CNT-COLLECTION-002.3 | 2 | 0 | 2 |
| `counters_objects_test::objects.leaf_reads_one_action` | `test/source/counters_objects_test.cpp:401` | SG-CNT-COLLECTION-047 | 1 | 0 | 1 |
| `counters_objects_test::objects.object_kind` | `test/source/counters_objects_test.cpp:224` | SG-CNT-COLLECTION-001.1 | 1 | 0 | 1 |
| `counters_objects_test::objects.parent_link` | `test/source/counters_objects_test.cpp:248` | SG-CNT-COLLECTION-001.4 | 1 | 0 | 1 |
| `counters_objects_test::objects.provenance_path` | `test/source/counters_objects_test.cpp:321` | SG-CNT-COLLECTION-002.2 | 2 | 0 | 2 |
| `counters_objects_test::objects.root_children` | `test/source/counters_objects_test.cpp:206` | SG-CNT-COLLECTION-001 | 1 | 0 | 1 |
| `counters_objects_test::objects.selection` | `test/source/counters_objects_test.cpp:337` | SG-CNT-COLLECTION-003 | 12 | 0 | 12 |
| `counters_objects_test::objects.undeclared_alias` | `test/source/counters_objects_test.cpp:239` | SG-CNT-COLLECTION-001.5 | 1 | 0 | 1 |
| `counters_pmu_provider_test::pmu.errno_state` | `test/source/counters_pmu_provider_test.cpp:677` | SG-CNT-COLLECTION-039, SG-HARN-COMPARISON-002.2, SG-HARN-COMPARISON-002.1 | 1 | 0 | 1 |
| `counters_pmu_provider_test::pmu.identity_merge` | `test/source/counters_pmu_provider_test.cpp:502` | SG-HARN-COMPARISON-001.3, SG-HARN-COMPARISON-001.1 | 3 | 0 | 3 |
| `counters_pmu_provider_test::pmu.kernel_alias_wins` | `test/source/counters_pmu_provider_test.cpp:549` | SG-CNT-COLLECTION-037 | 2 | 0 | 2 |
| `counters_pmu_provider_test::pmu.no_row_identity` | `test/source/counters_pmu_provider_test.cpp:565` | SG-HARN-COMPARISON-001 | 1 | 0 | 1 |
| `counters_pmu_provider_test::pmu.table_selected` | `test/source/counters_pmu_provider_test.cpp:528` | SG-CNT-COLLECTION-038 | 1 | 0 | 1 |
| `counters_pmu_window_test::pmu.enabled_running_leaves` | `test/source/counters_pmu_window_test.cpp:255` | SG-CNT-COLLECTION-041 | 1 | 0 | 1 |
| `counters_pmu_window_test::pmu.refused_fast_read_gap` | `test/source/counters_pmu_window_test.cpp:570` | SG-CNT-COLLECTION-162 | 7 | 0 | 7 |
| `counters_pmu_window_test::pmu.short_read_gap` | `test/source/counters_pmu_window_test.cpp:379` | SG-CNT-COLLECTION-102 | 1 | 0 | 1 |
| `counters_pmu_window_test::pmu.time_pair_cumulative` | `test/source/counters_pmu_window_test.cpp:291` | SG-CNT-COLLECTION-041.1 | 3 | 0 | 3 |
| `counters_provider_ext_test::provider.catalog_state` | `test/source/counters_provider_ext_test.cpp:188` | SG-CNT-COLLECTION-007 | 1 | 0 | 1 |
| `counters_provider_ext_test::provider.default_thunk` | `test/source/counters_provider_ext_test.cpp:323` | — | 1 | 0 | 1 |
| `counters_provider_ext_test::provider.new_source` | `test/source/counters_provider_ext_test.cpp:209` | SG-CNT-COLLECTION-012 | 1 | 0 | 1 |
| `counters_provider_ext_test::provider.not_countable_refused` | `test/source/counters_provider_ext_test.cpp:345` | SG-CNT-COLLECTION-024 | 1 | 0 | 1 |
| `counters_provider_ext_test::provider.out_of_tree_measures` | `test/source/counters_provider_ext_test.cpp:223` | SG-CNT-COLLECTION-012.1 | 1 | 0 | 1 |
| `counters_provider_ext_test::provider.refusal_names_state` | `test/source/counters_provider_ext_test.cpp:354` | SG-CNT-COLLECTION-024.1 | 1 | 0 | 1 |
| `counters_provider_ext_test::provider.virtual_only_window` | `test/source/counters_provider_ext_test.cpp:307` | SG-CNT-COLLECTION-022.2 | 0 | 0 | 0 |
| `counters_provider_ext_test::provider.virtual_read` | `test/source/counters_provider_ext_test.cpp:291` | — | 1 | 0 | 1 |
| `counters_recorder_test::recorder.action_isolation` | `test/source/counters_recorder_test.cpp:501` | SG-CNT-COLLECTION-026.4, SG-CNT-COLLECTION-026.2 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.adjacent_intervals` | `test/source/counters_recorder_test.cpp:153` | SG-CNT-COLLECTION-018.2, SG-CNT-COLLECTION-048.2 | 2 | 0 | 2 |
| `counters_recorder_test::recorder.availability_surface` | `test/source/counters_recorder_test.cpp:352` | SG-CNT-COLLECTION-147, SG-CNT-COLLECTION-103.3 | 15 | 0 | 15 |
| `counters_recorder_test::recorder.capacity_columns` | `test/source/counters_recorder_test.cpp:119` | SG-CNT-COLLECTION-025.3, SG-CNT-COLLECTION-048.1 | 3 | 0 | 3 |
| `counters_recorder_test::recorder.concurrent_compiles` | `test/source/counters_recorder_test.cpp:605` | SG-CNT-COLLECTION-108 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.concurrent_reads` | `test/source/counters_recorder_test.cpp:598` | SG-CNT-COLLECTION-009.2, SG-CNT-COLLECTION-106, SG-CNT-COLLECTION-107 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.cumulative_points` | `test/source/counters_recorder_test.cpp:139` | SG-CNT-COLLECTION-013 | 2 | 0 | 2 |
| `counters_recorder_test::recorder.disclosure_column` | `test/source/counters_recorder_test.cpp:398` | SG-CNT-COLLECTION-098, SG-CNT-COLLECTION-146, SG-CNT-COLLECTION-103.1 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.disclosure_sink_signature` | `test/source/counters_recorder_test.cpp:908` | SG-CNT-COLLECTION-103.2 | 0 | 0 | 0 |
| `counters_recorder_test::recorder.dropped_count` | `test/source/counters_recorder_test.cpp:183` | SG-CNT-COLLECTION-028.2 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.embedded_loop` | `test/source/counters_recorder_test.cpp:270` | SG-CNT-COLLECTION-050, SG-CNT-COLLECTION-132, SG-CNT-COLLECTION-050.1 | 3 | 0 | 3 |
| `counters_recorder_test::recorder.first_to_last_fold` | `test/source/counters_recorder_test.cpp:162` | SG-CNT-COLLECTION-018.3 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.fold_gap_no_delta` | `test/source/counters_recorder_test.cpp:873` | SG-CNT-COLLECTION-144 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:417` | SG-CNT-COLLECTION-103, SG-CNT-COLLECTION-098.2, SG-CNT-COLLECTION-103.4 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.independent_cursors` | `test/source/counters_recorder_test.cpp:312` | SG-CNT-COLLECTION-029.1, SG-CNT-COLLECTION-105 | 2 | 0 | 2 |
| `counters_recorder_test::recorder.one_point_per_leaf_action` | `test/source/counters_recorder_test.cpp:246` | SG-CNT-COLLECTION-011, SG-HARN-EXECUTION-017.1 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.overhead_floor` | `test/source/counters_recorder_test.cpp:777` | SG-CNT-COLLECTION-032 | 4 | 0 | 4 |
| `counters_recorder_test::recorder.retained_window_fold` | `test/source/counters_recorder_test.cpp:192` | SG-CNT-COLLECTION-028.3 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.ring_capacity_guard` | `test/source/counters_recorder_test.cpp:217` | SG-CNT-COLLECTION-028, SG-HARN-EXECUTION-019 | 2 | 0 | 2 |
| `counters_recorder_test::recorder.ring_mint` | `test/source/counters_recorder_test.cpp:225` | SG-CNT-COLLECTION-025.2, SG-HARN-EXECUTION-019.1 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.sample_noexcept` | `test/source/counters_recorder_test.cpp:486` | SG-CNT-COLLECTION-026, SG-CNT-COLLECTION-104, SG-CNT-COLLECTION-170 | 0 | 0 | 0 |
| `counters_recorder_test::recorder.start_gap_field` | `test/source/counters_recorder_test.cpp:865` | SG-CNT-COLLECTION-148, SG-CNT-COLLECTION-098.3 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.subrange_fold` | `test/source/counters_recorder_test.cpp:339` | SG-CNT-COLLECTION-018.1, SG-CNT-COLLECTION-021.3 | 1 | 0 | 1 |
| `counters_recorder_test::recorder.trivially_copyable` | `test/source/counters_recorder_test.cpp:74` | SG-CNT-COLLECTION-029 | 0 | 0 | 0 |
| `counters_recorder_test::recorder.wrapped_flag` | `test/source/counters_recorder_test.cpp:178` | SG-CNT-COLLECTION-028.1 | 1 | 0 | 1 |
| `counters_trap_checked::trap.fold_out_of_extent` | `test/source/counters_trap_checked_test.cpp:213` | SG-CNT-COLLECTION-018.5 | 0 | 0 | 0 |
| `counters_trap_checked::trap.fold_range` | `test/source/counters_trap_checked_test.cpp:206` | SG-CNT-COLLECTION-018.4 | 0 | 0 | 0 |
| `counters_trap_checked::trap.overrun` | `test/source/counters_trap_checked_test.cpp:220` | SG-CNT-COLLECTION-025.1, SG-CNT-COLLECTION-027 | 0 | 0 | 0 |
| `counters_trap_checked::trap.push_cross_thread` | `test/source/counters_trap_checked_test.cpp:227` | SG-CNT-COLLECTION-035.3 | 0 | 0 | 0 |
| `counters_trap_checked::trap.push_decrement` | `test/source/counters_trap_checked_test.cpp:234` | SG-CNT-COLLECTION-035.5 | 0 | 0 | 0 |
| `counters_trap_checked::trap.push_foreign_sample` | `test/source/counters_trap_checked_test.cpp:241` | SG-CNT-COLLECTION-035.4 | 0 | 0 | 0 |
| `counters_trap_checked::trap.recorder_cross_thread` | `test/source/counters_trap_checked_test.cpp:248` | SG-CNT-COLLECTION-031.2 | 0 | 0 | 0 |
| `counters_trap_checked::trap.scope_cross_thread` | `test/source/counters_trap_checked_test.cpp:255` | SG-CNT-COLLECTION-031.1 | 0 | 0 | 0 |
| `counters_tsc_test::tsc.absent_entry` | `test/source/counters_tsc_test.cpp:146` | SG-CNT-COLLECTION-058 | 2 | 0 | 2 |
| `counters_tsc_test::tsc.absent_provider` | `test/source/counters_tsc_test.cpp:121` | SG-CNT-COLLECTION-057 | 2 | 0 | 2 |
| `counters_tsc_test::tsc.accessor_same_counter` | `test/source/counters_tsc_test.cpp:245` | SG-CNT-COLLECTION-054, SG-CNT-COLLECTION-095.2 | 2 | 0 | 2 |
| `counters_tsc_test::tsc.entry_countable` | `test/source/counters_tsc_test.cpp:206` | SG-CNT-COLLECTION-052 | 1 | 0 | 1 |
| `counters_tsc_test::tsc.entry_published` | `test/source/counters_tsc_test.cpp:190` | SG-CNT-COLLECTION-051 | 1 | 0 | 1 |
| `counters_tsc_test::tsc.frequency_zero` | `test/source/counters_tsc_test.cpp:220` | SG-CNT-COLLECTION-052.2 | 1 | 0 | 1 |
| `counters_tsc_test::tsc.registration_after_lookup` | `test/source/counters_tsc_test.cpp:165` | SG-CNT-COLLECTION-055, SG-CNT-COLLECTION-056 | 2 | 0 | 2 |
| `counters_tsc_test::tsc.unit_none` | `test/source/counters_tsc_test.cpp:212` | SG-CNT-COLLECTION-052.1 | 2 | 0 | 2 |
| `dbc_test::contracts.assertion` | `test/source/dbc_test.cpp:326` | SG-FND-CONTRACTS-007 | 3 | 0 | 3 |
| `dbc_test::contracts.class_invariant` | `test/source/dbc_test.cpp:315` | SG-FND-CONTRACTS-006 | 3 | 0 | 3 |
| `dbc_test::contracts.default_terminates` | `test/source/dbc_test.cpp:468` | SG-FND-CONTRACTS-008.1 | 1 | 0 | 1 |
| `dbc_test::contracts.diagnostic` | `test/source/dbc_test.cpp:473` | SG-FND-CONTRACTS-008 | 1 | 0 | 1 |
| `dbc_test::contracts.enforce_observer` | `test/source/dbc_test.cpp:525` | SG-FND-CONTRACTS-014 | 1 | 0 | 1 |
| `dbc_test::contracts.enforce_terminates` | `test/source/dbc_test.cpp:485` | SG-FND-CONTRACTS-014.1 | 1 | 0 | 1 |
| `dbc_test::contracts.exactly_once` | `test/source/dbc_test.cpp:338` | SG-FND-CONTRACTS-019 | 2 | 0 | 2 |
| `dbc_test::contracts.identity` | `test/source/dbc_test.cpp:278` | SG-FND-CONTRACTS-021 | 3 | 0 | 3 |
| `dbc_test::contracts.invariant_placement` | `test/source/dbc_test.cpp:722` | — | 8 | 0 | 8 |
| `dbc_test::contracts.loop_invariant` | `test/source/dbc_test.cpp:304` | SG-FND-CONTRACTS-005 | 3 | 0 | 3 |
| `dbc_test::contracts.no_continue` | `test/source/dbc_test.cpp:481` | SG-FND-CONTRACTS-010.1 | 1 | 0 | 1 |
| `dbc_test::contracts.observer_exception_propagates` | `test/source/dbc_test.cpp:530` | SG-FND-CONTRACTS-014.2 | 1 | 0 | 1 |
| `dbc_test::contracts.observer_record` | `test/source/dbc_test.cpp:518` | SG-FND-CONTRACTS-009, SG-FND-CONTRACTS-009.1 | 2 | 0 | 2 |
| `dbc_test::contracts.observer_replaced` | `test/source/dbc_test.cpp:509` | SG-FND-CONTRACTS-010 | 3 | 0 | 3 |
| `dbc_test::contracts.observer_throw_ends` | `test/source/dbc_test.cpp:567` | SG-FND-CONTRACTS-009.2 | 2 | 0 | 2 |
| `dbc_test::contracts.postcondition` | `test/source/dbc_test.cpp:287` | SG-FND-CONTRACTS-003 | 3 | 0 | 3 |
| `dbc_test::contracts.postcondition_capture` | `test/source/dbc_test.cpp:295` | SG-FND-CONTRACTS-004 | 1 | 0 | 1 |
| `dbc_test::contracts.precondition` | `test/source/dbc_test.cpp:271` | SG-FND-CONTRACTS-002 | 3 | 0 | 3 |
| `dbc_test::contracts.primitives` | `test/source/dbc_test.cpp:261` | SG-FND-CONTRACTS-001 | 1 | 0 | 1 |
| `dbc_test::contracts.uncatchable` | `test/source/dbc_test.cpp:477` | SG-FND-CONTRACTS-008.2 | 1 | 0 | 1 |
| `dbc_trap_checked::contracts.default_terminates` | `test/source/dbc_trap_checked_test.cpp:72` | — | 0 | 0 | 0 |
| `dbc_trap_checked::contracts.enforce_terminates` | `test/source/dbc_trap_checked_test.cpp:79` | — | 0 | 0 | 0 |
| `dbc_trap_checked::contracts.no_continue` | `test/source/dbc_trap_checked_test.cpp:86` | — | 0 | 0 | 0 |
| `harness_aggregates_only_test::aggregates.display_only` | `test/source/harness_aggregates_only_test.cpp:257` | SG-HARN-EXECUTION-098, SG-HARN-EXECUTION-098.1 | 1 | 0 | 1 |
| `harness_aggregates_only_test::aggregates.report_only` | `test/source/harness_aggregates_only_test.cpp:250` | SG-HARN-EXECUTION-097 | 1 | 0 | 1 |
| `harness_aggregates_only_test::aggregates.single_row` | `test/source/harness_aggregates_only_test.cpp:265` | SG-HARN-EXECUTION-099 | 1 | 0 | 1 |
| `harness_argument_test::registration.arg_count` | `test/source/harness_argument_test.cpp:231` | SG-HARN-REGISTRATION-008 | 2 | 0 | 2 |
| `harness_argument_test::registration.arg_index` | `test/source/harness_argument_test.cpp:204` | SG-HARN-EXECUTION-004, SG-HARN-REGISTRATION-008.1 | 2 | 0 | 2 |
| `harness_argument_test::registration.arg_noalloc` | `test/source/harness_argument_test.cpp:264` | SG-HARN-REGISTRATION-008.2 | 1 | 0 | 1 |
| `harness_calibration_test::calib.calibrated` | `test/source/harness_calibration_test.cpp:613` | SG-HARN-EXECUTION-012, SG-HARN-EXECUTION-012.1, SG-HARN-EXECUTION-195 | 7 | 0 | 7 |
| `harness_calibration_test::calib.dry_run` | `test/source/harness_calibration_test.cpp:676` | SG-HARN-EXECUTION-014, SG-HARN-EXECUTION-034.3 | 2 | 0 | 2 |
| `harness_calibration_test::calib.fixed` | `test/source/harness_calibration_test.cpp:644` | SG-HARN-EXECUTION-006, SG-HARN-EXECUTION-034.1 | 1 | 0 | 1 |
| `harness_calibration_test::calib.warmup_report` | `test/source/harness_calibration_test.cpp:656` | SG-HARN-EXECUTION-011.1, SG-HARN-EXECUTION-034.2 | 2 | 0 | 2 |
| `harness_callback_test::registration.callbacks` | `test/source/harness_callback_test.cpp:398` | SG-HARN-REGISTRATION-018 | 4 | 1 | 5 |
| `harness_capture_macro_test::registration.capture` | `test/source/harness_capture_macro_test.cpp:239` | SG-HARN-REGISTRATION-013 | 4 | 0 | 4 |
| `harness_capture_macro_test::registration.capture_name` | `test/source/harness_capture_macro_test.cpp:241` | SG-HARN-REGISTRATION-013.1 | 4 | 0 | 4 |
| `harness_capture_test::capture.chunk_columns` | `test/source/harness_capture_test.cpp:496` | — | 6 | 0 | 6 |
| `harness_capture_test::capture.loop_no_alloc` | `test/source/harness_capture_test.cpp:451` | SG-HARN-REPORTING-067 | 2 | 0 | 2 |
| `harness_capture_test::capture.metric_fields` | `test/source/harness_capture_test.cpp:355` | SG-HARN-EXECUTION-022, SG-HARN-EXECUTION-024, SG-HARN-REPORTING-003 | 2 | 0 | 2 |
| `harness_capture_test::plan.overhead_floor` | `test/source/harness_capture_test.cpp:346` | SG-CNT-COLLECTION-122, SG-HARN-EXECUTION-026 | 1 | 0 | 1 |
| `harness_capture_test::registration.timed_loop_alloc` | `test/source/harness_capture_test.cpp:449` | SG-HARN-EXECUTION-052, SG-HARN-EXECUTION-175 | 2 | 0 | 2 |
| `harness_cli_graph_test::graph.count_mismatch` | `test/source/harness_cli_graph_test.cpp:1208` | SG-HARN-GRAPH-012.1 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.equals_file` | `test/source/harness_cli_graph_test.cpp:1193` | SG-HARN-GRAPH-009 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.no_path` | `test/source/harness_cli_graph_test.cpp:1203` | SG-HARN-GRAPH-009.4, SG-HARN-GRAPH-009.3 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.no_threaded` | `test/source/harness_cli_graph_test.cpp:1213` | SG-HARN-GRAPH-012.2 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.option_file` | `test/source/harness_cli_graph_test.cpp:1198` | SG-HARN-GRAPH-009.1 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.option_row` | `test/source/harness_cli_graph_test.cpp:1188` | SG-HARN-GRAPH-001, SG-HARN-GRAPH-001.4, SG-HARN-GRAPH-001.3 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.parse_once` | `test/source/harness_cli_graph_test.cpp:1228` | SG-HARN-GRAPH-010.12, SG-HARN-GRAPH-010.10 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.run_record` | `test/source/harness_cli_graph_test.cpp:1223` | SG-HARN-GRAPH-005.1 | 0 | 1 | 1 |
| `harness_cli_graph_test::graph.single_context` | `test/source/harness_cli_graph_test.cpp:1218` | SG-HARN-GRAPH-012.3 | 0 | 1 | 1 |
| `harness_cli_interleave_test::il.held_order` | `test/source/harness_cli_interleave_test.cpp:876` | SG-HARN-EXECUTION-279 | 0 | 0 | 0 |
| `harness_cli_interleave_test::il.interrupt` | `test/source/harness_cli_interleave_test.cpp:892` | SG-HARN-EXECUTION-280 | 0 | 0 | 0 |
| `harness_cli_interleave_test::il.master_order` | `test/source/harness_cli_interleave_test.cpp:887` | SG-HARN-EXECUTION-282 | 0 | 0 | 0 |
| `harness_cli_interleave_test::il.pass_group` | `test/source/harness_cli_interleave_test.cpp:882` | SG-HARN-EXECUTION-278 | 0 | 0 | 0 |
| `harness_cli_interleave_test::il.permutation` | `test/source/harness_cli_interleave_test.cpp:850` | SG-HARN-EXECUTION-276 | 0 | 1 | 1 |
| `harness_cli_interleave_test::il.pinned` | `test/source/harness_cli_interleave_test.cpp:845` | SG-HARN-EXECUTION-274 | 0 | 1 | 1 |
| `harness_cli_interleave_test::il.seed_attached` | `test/source/harness_cli_interleave_test.cpp:861` | SG-HARN-EXECUTION-275 | 0 | 0 | 0 |
| `harness_cli_interleave_test::il.seed_fault` | `test/source/harness_cli_interleave_test.cpp:866` | SG-HARN-EXECUTION-277 | 0 | 1 | 1 |
| `harness_cli_interleave_test::il.seed_fault` | `test/source/harness_cli_interleave_test.cpp:871` | SG-HARN-EXECUTION-277 | 0 | 1 | 1 |
| `harness_cli_interleave_test::il.seed_text` | `test/source/harness_cli_interleave_test.cpp:855` | SG-HARN-EXECUTION-277.1 | 0 | 2 | 2 |
| `harness_cli_placement_test::cli.node_handle` | `test/source/harness_cli_placement_test.cpp:1012` | — | 1 | 0 | 1 |
| `harness_cli_placement_test::cli.node_name` | `test/source/harness_cli_placement_test.cpp:1006` | SG-HUNT-CORE-146 | 1 | 0 | 1 |
| `harness_cli_placement_test::cli.node_unknown` | `test/source/harness_cli_placement_test.cpp:1018` | SG-HUNT-CORE-160 | 1 | 0 | 1 |
| `harness_cli_placement_test::cli.topo_no_memory` | `test/source/harness_cli_placement_test.cpp:1030` | SG-HUNT-CORE-152 | 1 | 0 | 1 |
| `harness_cli_placement_test::cli.topo_nodes` | `test/source/harness_cli_placement_test.cpp:1024` | SG-HUNT-CORE-151 | 1 | 0 | 1 |
| `harness_cli_placement_test::cli.topo_unreadable` | `test/source/harness_cli_placement_test.cpp:1000` | SG-HUNT-CORE-153 | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.cpu_list_refusal` | `test/source/harness_cli_placement_test.cpp:954` | SG-HARN-TOPOLOGY-017 | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.fit_refusal` | `test/source/harness_cli_placement_test.cpp:961` | SG-HARN-TOPOLOGY-018 | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.handle_refusal` | `test/source/harness_cli_placement_test.cpp:973` | — | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.handle_wins` | `test/source/harness_cli_placement_test.cpp:967` | SG-HARN-TOPOLOGY-016 | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.listing_flag` | `test/source/harness_cli_placement_test.cpp:992` | — | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.none_skip` | `test/source/harness_cli_placement_test.cpp:980` | — | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.option_refusal` | `test/source/harness_cli_placement_test.cpp:947` | SG-HARN-EXECUTION-272, SG-HARN-TOPOLOGY-016.1 | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.single_run` | `test/source/harness_cli_placement_test.cpp:986` | — | 1 | 0 | 1 |
| `harness_cli_placement_test::topology.unreadable` | `test/source/harness_cli_placement_test.cpp:998` | SG-HARN-TOPOLOGY-005.2 | 1 | 0 | 1 |
| `harness_cli_sources_test::cli.ambiguous` | `test/source/harness_cli_sources_test.cpp:3391` | SG-HARN-EXECUTION-232 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.empty_env` | `test/source/harness_cli_sources_test.cpp:3527` | SG-HARN-EXECUTION-248.1 | 0 | 3 | 3 |
| `harness_cli_sources_test::cli.empty_path` | `test/source/harness_cli_sources_test.cpp:3554` | SG-HARN-EXECUTION-255.1 | 0 | 2 | 2 |
| `harness_cli_sources_test::cli.env_flags` | `test/source/harness_cli_sources_test.cpp:3422` | SG-HARN-EXECUTION-248 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.env_interleave` | `test/source/harness_cli_sources_test.cpp:3433` | SG-HARN-EXECUTION-245 | 0 | 3 | 3 |
| `harness_cli_sources_test::cli.env_names` | `test/source/harness_cli_sources_test.cpp:3406` | SG-HARN-EXECUTION-242, SG-HARN-EXECUTION-243 | 0 | 4 | 4 |
| `harness_cli_sources_test::cli.env_off` | `test/source/harness_cli_sources_test.cpp:3502` | SG-HARN-EXECUTION-251 | 0 | 6 | 6 |
| `harness_cli_sources_test::cli.env_pair` | `test/source/harness_cli_sources_test.cpp:3438` | SG-HARN-EXECUTION-246 | 0 | 0 | 0 |
| `harness_cli_sources_test::cli.env_repeatable` | `test/source/harness_cli_sources_test.cpp:3416` | SG-HARN-EXECUTION-247 | 0 | 3 | 3 |
| `harness_cli_sources_test::cli.env_unflagged` | `test/source/harness_cli_sources_test.cpp:3411` | SG-HARN-EXECUTION-244 | 0 | 2 | 2 |
| `harness_cli_sources_test::cli.env_unknown` | `test/source/harness_cli_sources_test.cpp:3427` | SG-HARN-EXECUTION-249 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.file_comment` | `test/source/harness_cli_sources_test.cpp:1243` | SG-HARN-EXECUTION-253 | 5 | 0 | 5 |
| `harness_cli_sources_test::cli.file_dash` | `test/source/harness_cli_sources_test.cpp:3491` | SG-HARN-EXECUTION-259 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.file_line` | `test/source/harness_cli_sources_test.cpp:3444` | SG-HARN-EXECUTION-252 | 0 | 5 | 5 |
| `harness_cli_sources_test::cli.file_missing_eq` | `test/source/harness_cli_sources_test.cpp:3496` | — | 0 | 2 | 2 |
| `harness_cli_sources_test::cli.file_name` | `test/source/harness_cli_sources_test.cpp:3449` | SG-HARN-EXECUTION-254 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.file_second` | `test/source/harness_cli_sources_test.cpp:3459` | SG-HARN-EXECUTION-255 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.file_unknown` | `test/source/harness_cli_sources_test.cpp:3454` | SG-HARN-EXECUTION-256 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.file_unreadable` | `test/source/harness_cli_sources_test.cpp:3475` | SG-HARN-EXECUTION-257 | 0 | 2 | 2 |
| `harness_cli_sources_test::cli.file_value` | `test/source/harness_cli_sources_test.cpp:3470` | SG-HARN-EXECUTION-258 | 0 | 0 | 0 |
| `harness_cli_sources_test::cli.missing_value` | `test/source/harness_cli_sources_test.cpp:3396` | SG-HARN-EXECUTION-231 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.nearest_name` | `test/source/harness_cli_sources_test.cpp:3386` | — | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.no_short` | `test/source/harness_cli_sources_test.cpp:3401` | SG-HARN-EXECUTION-228, SG-HARN-EXECUTION-229 | 0 | 1 | 1 |
| `harness_cli_sources_test::cli.percentile_last` | `test/source/harness_cli_sources_test.cpp:3545` | SG-HARN-EXECUTION-246.2 | 0 | 5 | 5 |
| `harness_cli_sources_test::cli.repeatable_join` | `test/source/harness_cli_sources_test.cpp:3464` | SG-HARN-EXECUTION-263.1 | 0 | 3 | 3 |
| `harness_cli_sources_test::cli.replace_list` | `test/source/harness_cli_sources_test.cpp:3485` | SG-HARN-EXECUTION-261 | 0 | 6 | 6 |
| `harness_cli_sources_test::cli.scalar_source` | `test/source/harness_cli_sources_test.cpp:3540` | SG-HARN-EXECUTION-286.2 | 0 | 6 | 6 |
| `harness_cli_sources_test::cli.shadowed_fault` | `test/source/harness_cli_sources_test.cpp:3515` | SG-HARN-EXECUTION-260.1 | 0 | 4 | 4 |
| `harness_cli_sources_test::cli.unknown_name` | `test/source/harness_cli_sources_test.cpp:3381` | SG-HARN-EXECUTION-230, SG-HARN-EXECUTION-234 | 0 | 1 | 1 |
| `harness_cli_sources_test::sources.method_precedence` | `test/source/harness_cli_sources_test.cpp:2079` | SG-HARN-EXECUTION-208 | 2 | 0 | 2 |
| `harness_cli_sources_test::sources.method_refusal` | `test/source/harness_cli_sources_test.cpp:3185` | SG-HARN-EXECUTION-211 | 0 | 2 | 2 |
| `harness_cli_sources_test::sources.precedence` | `test/source/harness_cli_sources_test.cpp:3480` | SG-HARN-EXECUTION-210, SG-HARN-EXECUTION-260, SG-HUNT-CORE-108 | 0 | 8 | 8 |
| `harness_cli_table_test::table.base_values` | `test/source/harness_cli_table_test.cpp:2193` | SG-HARN-EXECUTION-226 | 0 | 0 | 0 |
| `harness_cli_table_test::table.getopt_entry` | `test/source/harness_cli_table_test.cpp:2227` | SG-HARN-EXECUTION-033 | 1 | 0 | 1 |
| `harness_cli_table_test::table.graph_row` | `test/source/harness_cli_table_test.cpp:2209` | SG-HARN-GRAPH-001.2, SG-HARN-GRAPH-001.1, SG-HARN-GRAPH-009.2 | 0 | 10 | 10 |
| `harness_cli_table_test::table.guide_page_precedence` | `test/source/harness_cli_table_test.cpp:2270` | SG-HARN-EXECUTION-297 | 0 | 3 | 3 |
| `harness_cli_table_test::table.guide_page_rows` | `test/source/harness_cli_table_test.cpp:2265` | SG-HARN-EXECUTION-292 | 0 | 1 | 1 |
| `harness_cli_table_test::table.help_lines` | `test/source/harness_cli_table_test.cpp:2243` | SG-HARN-EXECUTION-238, SG-HARN-EXECUTION-241 | 0 | 0 | 0 |
| `harness_cli_table_test::table.help_status` | `test/source/harness_cli_table_test.cpp:2253` | SG-HARN-EXECUTION-240, SG-HARN-EXECUTION-240.1 | 0 | 4 | 4 |
| `harness_cli_table_test::table.hunt_names` | `test/source/harness_cli_table_test.cpp:2217` | SG-HARN-EXECUTION-316, SG-HARN-EXECUTION-371, SG-HUNT-CORE-029 | 0 | 0 | 0 |
| `harness_cli_table_test::table.no_environment` | `test/source/harness_cli_table_test.cpp:943` | SG-HUNT-CORE-096 | 2 | 0 | 2 |
| `harness_cli_table_test::table.one_table` | `test/source/harness_cli_table_test.cpp:2184` | SG-HARN-EXECUTION-224, SG-HARN-EXECUTION-225 | 0 | 1 | 1 |
| `harness_cli_table_test::table.reserved_constants` | `test/source/harness_cli_table_test.cpp:2198` | SG-HARN-EXECUTION-227 | 0 | 0 | 0 |
| `harness_cli_table_test::table.tracer_constant` | `test/source/harness_cli_table_test.cpp:1288` | SG-HUNT-CORE-168 | 7 | 0 | 7 |
| `harness_cli_table_test::table.uniqueness` | `test/source/harness_cli_table_test.cpp:2203` | SG-HUNT-CORE-032 | 0 | 0 | 0 |
| `harness_cli_table_test::table.value_blocks` | `test/source/harness_cli_table_test.cpp:958` | SG-HUNT-CORE-083 | 0 | 0 | 0 |
| `harness_cli_table_test::table.version_line` | `test/source/harness_cli_table_test.cpp:2248` | SG-HARN-EXECUTION-239 | 0 | 0 | 0 |
| `harness_cli_table_test::table.walk_first` | `test/source/harness_cli_table_test.cpp:2258` | SG-HARN-EXECUTION-240.2 | 0 | 7 | 7 |
| `harness_cli_threads_test::threads.affinity_count` | `test/source/harness_cli_threads_test.cpp:511` | SG-HARN-EXECUTION-270 | 0 | 3 | 3 |
| `harness_cli_threads_test::threads.range_list` | `test/source/harness_cli_threads_test.cpp:485` | SG-HARN-EXECUTION-268 | 0 | 4 | 4 |
| `harness_cli_threads_test::threads.range_list` | `test/source/harness_cli_threads_test.cpp:490` | SG-HARN-EXECUTION-268 | 0 | 0 | 0 |
| `harness_cli_threads_test::threads.refusals` | `test/source/harness_cli_threads_test.cpp:495` | SG-HARN-EXECUTION-269 | 0 | 0 | 0 |
| `harness_cli_threads_test::threads.refusals` | `test/source/harness_cli_threads_test.cpp:500` | SG-HARN-EXECUTION-269 | 0 | 0 | 0 |
| `harness_cli_threads_test::threads.refusals` | `test/source/harness_cli_threads_test.cpp:505` | SG-HARN-EXECUTION-269 | 0 | 0 | 0 |
| `harness_cli_threads_test::threads.single_count` | `test/source/harness_cli_threads_test.cpp:480` | SG-HARN-EXECUTION-267, SG-HARN-EXECUTION-271 | 0 | 0 | 0 |
| `harness_compare_cli_test::compare_cli.absent_node` | `test/source/harness_compare_cli_test.cpp:1542` | SG-HARN-REPORTING-121 | 0 | 4 | 4 |
| `harness_compare_cli_test::compare_cli.filter_limits` | `test/source/harness_compare_cli_test.cpp:656` | SG-HARN-REPORTING-135 | 3 | 0 | 3 |
| `harness_compare_cli_test::compare_cli.headers` | `test/source/harness_compare_cli_test.cpp:543` | SG-HARN-REPORTING-141 | 8 | 0 | 8 |
| `harness_compare_cli_test::compare_cli.identical_bytes` | `test/source/harness_compare_cli_test.cpp:1104` | SG-HARN-REPORTING-143 | 1 | 0 | 1 |
| `harness_compare_cli_test::compare_cli.json_document` | `test/source/harness_compare_cli_test.cpp:1055` | SG-HARN-REPORTING-142 | 1 | 0 | 1 |
| `harness_compare_cli_test::compare_cli.no_benchmark` | `test/source/harness_compare_cli_test.cpp:761` | SG-HARN-REPORTING-092, SG-HARN-REPORTING-132 | 1 | 0 | 1 |
| `harness_compare_cli_test::compare_cli.no_volatile_key` | `test/source/harness_compare_cli_test.cpp:1182` | SG-HARN-REPORTING-158 | 1 | 0 | 1 |
| `harness_compare_cli_test::compare_cli.noisy_reason` | `test/source/harness_compare_cli_test.cpp:1231` | SG-HARN-REPORTING-126 | 4 | 0 | 4 |
| `harness_compare_cli_test::compare_cli.pair_fault` | `test/source/harness_compare_cli_test.cpp:838` | SG-HARN-EXECUTION-502 | 1 | 4 | 5 |
| `harness_compare_cli_test::compare_cli.quoted_cells` | `test/source/harness_compare_cli_test.cpp:1441` | SG-HUNT-CORE-110 | 3 | 0 | 3 |
| `harness_compare_cli_test::compare_cli.refused_path` | `test/source/harness_compare_cli_test.cpp:1372` | SG-HARN-REPORTING-136, SG-HARN-REPORTING-159 | 3 | 0 | 3 |
| `harness_compare_cli_test::compare_cli.rules_comment` | `test/source/harness_compare_cli_test.cpp:1809` | SG-HARN-EXECUTION-285 | 0 | 7 | 7 |
| `harness_compare_cli_test::compare_cli.rules_fault` | `test/source/harness_compare_cli_test.cpp:1815` | SG-HARN-EXECUTION-287, SG-HARN-EXECUTION-261.2, SG-HARN-EXECUTION-284.1 | 0 | 4 | 4 |
| `harness_compare_cli_test::compare_cli.rules_order` | `test/source/harness_compare_cli_test.cpp:1803` | SG-HARN-EXECUTION-284, SG-HARN-EXECUTION-286, SG-HARN-REPORTING-134 | 0 | 8 | 8 |
| `harness_compare_cli_test::compare_cli.rules_unreadable` | `test/source/harness_compare_cli_test.cpp:1821` | SG-HARN-EXECUTION-288 | 0 | 5 | 5 |
| `harness_compare_cli_test::compare_cli.schema_checked` | `test/source/harness_compare_cli_test.cpp:1070` | SG-HARN-REPORTING-153 | 1 | 0 | 1 |
| `harness_compare_cli_test::compare_cli.usage_fault` | `test/source/harness_compare_cli_test.cpp:789` | SG-HARN-REPORTING-133 | 3 | 0 | 3 |
| `harness_compare_test::compare.absent_detector` | `test/source/harness_compare_test.cpp:3499` | SG-HARN-REPORTING-155 | 3 | 0 | 3 |
| `harness_compare_test::compare.absent_figure` | `test/source/harness_compare_test.cpp:3719` | SG-HARN-EXECUTION-542.3, SG-HARN-EXECUTION-542.4 | 0 | 10 | 10 |
| `harness_compare_test::compare.absolute_test` | `test/source/harness_compare_test.cpp:889` | SG-HARN-REPORTING-112 | 0 | 3 | 3 |
| `harness_compare_test::compare.added_removed` | `test/source/harness_compare_test.cpp:1217` | SG-HARN-REPORTING-094 | 1 | 0 | 1 |
| `harness_compare_test::compare.aggregate_row` | `test/source/harness_compare_test.cpp:769` | SG-HARN-REPORTING-117 | 1 | 0 | 1 |
| `harness_compare_test::compare.both_thresholds` | `test/source/harness_compare_test.cpp:919` | SG-HARN-REPORTING-113 | 0 | 3 | 3 |
| `harness_compare_test::compare.default_aggregate` | `test/source/harness_compare_test.cpp:2853` | SG-HARN-REPORTING-101 | 4 | 0 | 4 |
| `harness_compare_test::compare.default_rule` | `test/source/harness_compare_test.cpp:2335` | SG-HARN-REPORTING-118 | 2 | 1 | 3 |
| `harness_compare_test::compare.delta_direction` | `test/source/harness_compare_test.cpp:832` | SG-HARN-REPORTING-110 | 0 | 3 | 3 |
| `harness_compare_test::compare.entry_order` | `test/source/harness_compare_test.cpp:2268` | SG-HARN-REPORTING-087 | 1 | 0 | 1 |
| `harness_compare_test::compare.entry_values` | `test/source/harness_compare_test.cpp:2287` | SG-HARN-REPORTING-086 | 5 | 0 | 5 |
| `harness_compare_test::compare.escaped_label` | `test/source/harness_compare_test.cpp:349` | SG-HARN-REPORTING-105 | 9 | 0 | 9 |
| `harness_compare_test::compare.filter_nothing` | `test/source/harness_compare_test.cpp:1337` | SG-HARN-REPORTING-124 | 0 | 2 | 2 |
| `harness_compare_test::compare.filter_regex` | `test/source/harness_compare_test.cpp:281` | SG-HARN-REPORTING-109 | 0 | 1 | 1 |
| `harness_compare_test::compare.first_fault` | `test/source/harness_compare_test.cpp:1483` | SG-HARN-REPORTING-120 | 2 | 0 | 2 |
| `harness_compare_test::compare.hwlat_fields` | `test/source/harness_compare_test.cpp:3333` | SG-HARN-EXECUTION-542, SG-HARN-EXECUTION-730 | 1 | 1 | 2 |
| `harness_compare_test::compare.improved` | `test/source/harness_compare_test.cpp:933` | SG-HARN-REPORTING-114 | 0 | 3 | 3 |
| `harness_compare_test::compare.jitter_fields` | `test/source/harness_compare_test.cpp:3171` | SG-HARN-EXECUTION-463, SG-HARN-EXECUTION-542.1 | 1 | 1 | 2 |
| `harness_compare_test::compare.jitter_no_probe` | `test/source/harness_compare_test.cpp:3709` | SG-HARN-REPORTING-192 | 0 | 2 | 2 |
| `harness_compare_test::compare.match_names` | `test/source/harness_compare_test.cpp:1138` | SG-HARN-REPORTING-093, SG-HARN-REPORTING-104 | 1 | 0 | 1 |
| `harness_compare_test::compare.named_rule_only` | `test/source/harness_compare_test.cpp:2355` | SG-HARN-REPORTING-119 | 2 | 1 | 3 |
| `harness_compare_test::compare.no_record_guard` | `test/source/harness_compare_test.cpp:1839` | SG-HARN-REPORTING-131 | 0 | 4 | 4 |
| `harness_compare_test::compare.noisy_ratio` | `test/source/harness_compare_test.cpp:1799` | SG-HARN-REPORTING-128 | 0 | 4 | 4 |
| `harness_compare_test::compare.noisy_reason` | `test/source/harness_compare_test.cpp:1532` | SG-HARN-REPORTING-129 | 2 | 1 | 3 |
| `harness_compare_test::compare.noisy_stddev` | `test/source/harness_compare_test.cpp:1765` | SG-HARN-REPORTING-127 | 0 | 4 | 4 |
| `harness_compare_test::compare.ok_word` | `test/source/harness_compare_test.cpp:951` | SG-HARN-REPORTING-115 | 0 | 3 | 3 |
| `harness_compare_test::compare.order_ignored` | `test/source/harness_compare_test.cpp:1124` | SG-HARN-REPORTING-095 | 4 | 1 | 5 |
| `harness_compare_test::compare.parse_error` | `test/source/harness_compare_test.cpp:2444` | SG-HARN-REPORTING-088, SG-HARN-REPORTING-090 | 1 | 0 | 1 |
| `harness_compare_test::compare.parse_fields` | `test/source/harness_compare_test.cpp:2382` | SG-HARN-REPORTING-089 | 1 | 0 | 1 |
| `harness_compare_test::compare.percentile_cell` | `test/source/harness_compare_test.cpp:540` | SG-HARN-REPORTING-099 | 0 | 1 | 1 |
| `harness_compare_test::compare.percentile_missing` | `test/source/harness_compare_test.cpp:1367` | SG-HARN-REPORTING-123 | 0 | 2 | 2 |
| `harness_compare_test::compare.percentile_no_aggregate` | `test/source/harness_compare_test.cpp:241` | SG-HARN-REPORTING-103 | 0 | 1 | 1 |
| `harness_compare_test::compare.prefix_first` | `test/source/harness_compare_test.cpp:2408` | SG-HARN-REPORTING-106 | 1 | 0 | 1 |
| `harness_compare_test::compare.prefixed_label` | `test/source/harness_compare_test.cpp:326` | SG-HARN-REPORTING-100 | 1 | 0 | 1 |
| `harness_compare_test::compare.relative_test` | `test/source/harness_compare_test.cpp:867` | SG-HARN-REPORTING-111 | 0 | 3 | 3 |
| `harness_compare_test::compare.rule_fields` | `test/source/harness_compare_test.cpp:2377` | SG-HARN-REPORTING-097, SG-HARN-REPORTING-190, SG-HARN-REPORTING-191 | 4 | 0 | 4 |
| `harness_compare_test::compare.scope_unreadable` | `test/source/harness_compare_test.cpp:1418` | SG-HARN-REPORTING-125 | 0 | 2 | 2 |
| `harness_compare_test::compare.single_row_aggregate` | `test/source/harness_compare_test.cpp:631` | SG-HARN-REPORTING-102 | 0 | 1 | 1 |
| `harness_compare_test::compare.skipped_entry` | `test/source/harness_compare_test.cpp:1459` | SG-HARN-REPORTING-096 | 1 | 0 | 1 |
| `harness_compare_test::compare.strict_off` | `test/source/harness_compare_test.cpp:1547` | SG-HARN-REPORTING-130 | 2 | 0 | 2 |
| `harness_compare_test::compare.table_rows` | `test/source/harness_compare_test.cpp:3020` | SG-HARN-REPORTING-138 | 2 | 0 | 2 |
| `harness_compare_test::compare.table_states` | `test/source/harness_compare_test.cpp:3076` | SG-HARN-REPORTING-139 | 1 | 0 | 1 |
| `harness_compare_test::compare.table_units` | `test/source/harness_compare_test.cpp:2722` | SG-HARN-REPORTING-140 | 6 | 0 | 6 |
| `harness_compare_test::compare.threshold_forms` | `test/source/harness_compare_test.cpp:2395` | SG-HARN-REPORTING-107, SG-HARN-REPORTING-108 | 4 | 0 | 4 |
| `harness_compare_test::compare.time_names` | `test/source/harness_compare_test.cpp:492` | SG-HARN-REPORTING-098 | 0 | 1 | 1 |
| `harness_compare_test::compare.uncountable` | `test/source/harness_compare_test.cpp:1399` | SG-HARN-REPORTING-122 | 0 | 2 | 2 |
| `harness_compare_test::compare.zero_baseline` | `test/source/harness_compare_test.cpp:976` | SG-HARN-REPORTING-116 | 1 | 0 | 1 |
| `harness_context_report_test::ctx_report.disclosure` | `test/source/harness_context_report_test.cpp:1244` | SG-HARN-EXECUTION-160 | 0 | 0 | 0 |
| `harness_context_report_test::ctx_report.noise_warning` | `test/source/harness_context_report_test.cpp:1256` | SG-HARN-EXECUTION-161, SG-HARN-REPORTING-185.2 | 1 | 0 | 1 |
| `harness_context_report_test::ctx_report.single_context` | `test/source/harness_context_report_test.cpp:1250` | SG-HARN-EXECUTION-160.1 | 0 | 0 | 0 |
| `harness_cpu_leaf_test::cpu.process_leaf` | `test/source/harness_cpu_leaf_test.cpp:298` | SG-HARN-EXECUTION-059 | 0 | 2 | 2 |
| `harness_cpu_leaf_test::cpu.process_with_real` | `test/source/harness_cpu_leaf_test.cpp:303` | SG-HARN-EXECUTION-059.1, SG-HARN-EXECUTION-063.1 | 0 | 3 | 3 |
| `harness_custom_stats_test::custom_stats.fields` | `test/source/harness_custom_stats_test.cpp:435` | SG-HARN-EXECUTION-094, SG-HARN-EXECUTION-095 | 1 | 0 | 1 |
| `harness_custom_stats_test::custom_stats.refused` | `test/source/harness_custom_stats_test.cpp:442` | SG-HARN-EXECUTION-096 | 1 | 0 | 1 |
| `harness_disabled_test::registration.disabled` | `test/source/harness_disabled_test.cpp:215` | SG-HARN-EXECUTION-031, SG-HARN-REGISTRATION-020 | 2 | 0 | 2 |
| `harness_execution_context_test::ctx.barrier_inside` | `test/source/harness_execution_context_test.cpp:2460` | SG-HARN-EXECUTION-150 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.barrier_release` | `test/source/harness_execution_context_test.cpp:2455` | SG-HARN-EXECUTION-149 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.concept` | `test/source/harness_execution_context_test.cpp:2435` | SG-HARN-EXECUTION-143 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.drain_pending_inbox` | `test/source/harness_execution_context_test.cpp:2465` | SG-HARN-EXECUTION-185.2 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.identity` | `test/source/harness_execution_context_test.cpp:2399` | SG-HARN-EXECUTION-137 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.last_access` | `test/source/harness_execution_context_test.cpp:2424` | SG-HARN-EXECUTION-184, SG-HARN-EXECUTION-184.2 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.lifecycle` | `test/source/harness_execution_context_test.cpp:2414` | SG-HARN-EXECUTION-136, SG-HARN-EXECUTION-141 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.live_node` | `test/source/harness_execution_context_test.cpp:2512` | SG-HARN-EXECUTION-147 | 1 | 0 | 1 |
| `harness_execution_context_test::ctx.nested` | `test/source/harness_execution_context_test.cpp:2445` | SG-HARN-EXECUTION-145 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.noalloc` | `test/source/harness_execution_context_test.cpp:2430` | SG-HARN-EXECUTION-138 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.node_state` | `test/source/harness_execution_context_test.cpp:2404` | SG-HARN-EXECUTION-144 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.order` | `test/source/harness_execution_context_test.cpp:2419` | SG-HARN-EXECUTION-148 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.placement` | `test/source/harness_execution_context_test.cpp:2440` | SG-HARN-EXECUTION-140 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.stop_race` | `test/source/harness_execution_context_test.cpp:2471` | SG-HARN-EXECUTION-185 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.stop_token` | `test/source/harness_execution_context_test.cpp:2450` | SG-HARN-EXECUTION-146 | 0 | 1 | 1 |
| `harness_execution_context_test::ctx.wait_modes` | `test/source/harness_execution_context_test.cpp:2409` | SG-HARN-EXECUTION-139, SG-HARN-EXECUTION-142 | 0 | 1 | 1 |
| `harness_family_test::registration.arg_names` | `test/source/harness_family_test.cpp:480` | SG-HARN-REGISTRATION-001.3 | 2 | 0 | 2 |
| `harness_family_test::registration.builders` | `test/source/harness_family_test.cpp:266` | SG-HARN-REGISTRATION-002, SG-HARN-REGISTRATION-002.2, SG-HARN-REGISTRATION-002.1 | 13 | 0 | 13 |
| `harness_family_test::registration.built_list` | `test/source/harness_family_test.cpp:457` | — | 0 | 0 | 0 |
| `harness_family_test::registration.dense_range` | `test/source/harness_family_test.cpp:270` | SG-HARN-REGISTRATION-005 | 13 | 0 | 13 |
| `harness_family_test::registration.expansion` | `test/source/harness_family_test.cpp:448` | SG-HARN-REGISTRATION-003, SG-HARN-REGISTRATION-003.1 | 2 | 0 | 2 |
| `harness_family_test::registration.family_calls` | `test/source/harness_family_test.cpp:455` | SG-HARN-REGISTRATION-001, SG-HARN-REGISTRATION-001.1 | 0 | 0 | 0 |
| `harness_family_test::registration.multiplier` | `test/source/harness_family_test.cpp:272` | SG-HARN-REGISTRATION-004.2 | 13 | 0 | 13 |
| `harness_family_test::registration.oversize` | `test/source/harness_family_test.cpp:518` | SG-HARN-REGISTRATION-007, SG-HARN-REGISTRATION-007.1 | 4 | 0 | 4 |
| `harness_family_test::registration.preconditions` | `test/source/harness_family_test.cpp:537` | SG-HARN-REGISTRATION-006 | 6 | 0 | 6 |
| `harness_family_test::registration.range_growth` | `test/source/harness_family_test.cpp:268` | SG-HARN-REGISTRATION-004, SG-HARN-REGISTRATION-004.1 | 13 | 0 | 13 |
| `harness_fixture_test::registration.fixture_base` | `test/source/harness_fixture_test.cpp:417` | SG-HARN-REGISTRATION-015 | 3 | 0 | 3 |
| `harness_fixture_test::registration.fixture_macros` | `test/source/harness_fixture_test.cpp:419` | SG-HARN-REGISTRATION-016 | 3 | 0 | 3 |
| `harness_fixture_test::registration.fixture_untimed` | `test/source/harness_fixture_test.cpp:441` | SG-HARN-EXECUTION-005.1, SG-HARN-REGISTRATION-017 | 10 | 2 | 12 |
| `harness_fwq_ftq_test::ftq_dropped` | `test/source/harness_fwq_ftq_test.cpp:1643` | — | 0 | 7 | 7 |
| `harness_fwq_ftq_test::ftq_series_stats` | `test/source/harness_fwq_ftq_test.cpp:1632` | SG-HARN-EXECUTION-457, SG-HARN-EXECUTION-458 | 0 | 23 | 23 |
| `harness_fwq_ftq_test::fwq_calibration` | `test/source/harness_fwq_ftq_test.cpp:1587` | SG-HARN-EXECUTION-452, SG-HARN-EXECUTION-454 | 0 | 35 | 35 |
| `harness_fwq_ftq_test::fwq_dropped` | `test/source/harness_fwq_ftq_test.cpp:1613` | SG-HARN-EXECUTION-464 | 0 | 8 | 8 |
| `harness_fwq_ftq_test::fwq_noise` | `test/source/harness_fwq_ftq_test.cpp:1608` | SG-HARN-EXECUTION-451 | 0 | 7 | 7 |
| `harness_fwq_ftq_test::fwq_options` | `test/source/harness_fwq_ftq_test.cpp:1538` | SG-HARN-REPORTING-162 | 12 | 0 | 12 |
| `harness_fwq_ftq_test::fwq_percentiles` | `test/source/harness_fwq_ftq_test.cpp:1618` | SG-HARN-EXECUTION-450 | 0 | 8 | 8 |
| `harness_fwq_ftq_test::fwq_series_stats` | `test/source/harness_fwq_ftq_test.cpp:1602` | SG-HARN-EXECUTION-449, SG-HARN-EXECUTION-455, SG-HARN-EXECUTION-461 | 0 | 10 | 10 |
| `harness_graph_file_test::graph.cycle` | `test/source/harness_graph_file_test.cpp:797` | SG-HARN-GRAPH-010.8 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.edge_target` | `test/source/harness_graph_file_test.cpp:787` | SG-HARN-GRAPH-010.6 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.extra_key` | `test/source/harness_graph_file_test.cpp:807` | SG-HARN-GRAPH-008.4 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.first_fault` | `test/source/harness_graph_file_test.cpp:802` | SG-HARN-GRAPH-010.11 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.missing_slot` | `test/source/harness_graph_file_test.cpp:777` | SG-HARN-GRAPH-010.4 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.parser_reject` | `test/source/harness_graph_file_test.cpp:757` | SG-HARN-GRAPH-007, SG-HARN-GRAPH-010.1 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.repeated_name` | `test/source/harness_graph_file_test.cpp:772` | SG-HARN-GRAPH-008.1, SG-HARN-GRAPH-010.3 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.schema_file` | `test/source/harness_graph_file_test.cpp:767` | SG-HARN-GRAPH-007.5, SG-HARN-GRAPH-007.1 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.schema_shape` | `test/source/harness_graph_file_test.cpp:762` | SG-HARN-GRAPH-010.2 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.self_edge` | `test/source/harness_graph_file_test.cpp:792` | SG-HARN-GRAPH-010.7 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.slot_range` | `test/source/harness_graph_file_test.cpp:782` | SG-HARN-GRAPH-010.5 | 0 | 0 | 0 |
| `harness_graph_file_test::graph.unreadable` | `test/source/harness_graph_file_test.cpp:752` | SG-HARN-GRAPH-010 | 0 | 0 | 0 |
| `harness_graph_gate_test::graph.fan_rules` | `test/source/harness_graph_gate_test.cpp:1759` | SG-HARN-GRAPH-014 | 0 | 1 | 1 |
| `harness_graph_gate_test::graph.held_reason` | `test/source/harness_graph_gate_test.cpp:1786` | SG-HARN-GRAPH-020 | 0 | 1 | 1 |
| `harness_graph_gate_test::graph.held_rounds` | `test/source/harness_graph_gate_test.cpp:1766` | SG-HARN-GRAPH-015 | 0 | 1 | 1 |
| `harness_graph_gate_test::graph.no_window` | `test/source/harness_graph_gate_test.cpp:1771` | SG-HARN-GRAPH-016 | 0 | 1 | 1 |
| `harness_graph_gate_test::graph.noexcept_item` | `test/source/harness_graph_gate_test.cpp:1781` | SG-HARN-GRAPH-018 | 0 | 1 | 1 |
| `harness_graph_gate_test::graph.placement_unchanged` | `test/source/harness_graph_gate_test.cpp:1776` | SG-HARN-GRAPH-017 | 0 | 1 | 1 |
| `harness_graph_gate_test::graph.run_failure` | `test/source/harness_graph_gate_test.cpp:1792` | SG-HARN-GRAPH-021 | 0 | 1 | 1 |
| `harness_graph_gate_test::graph.two_cpus` | `test/source/harness_graph_gate_test.cpp:1797` | SG-HARN-GRAPH-027 | 0 | 1 | 1 |
| `harness_graph_model_test::graph.low_slot_first` | `test/source/harness_graph_model_test.cpp:471` | SG-HARN-GRAPH-013.1 | 0 | 6 | 6 |
| `harness_graph_model_test::graph.nodes` | `test/source/harness_graph_model_test.cpp:458` | SG-HARN-GRAPH-008, SG-HARN-GRAPH-008.3, SG-HARN-GRAPH-008.2 | 0 | 11 | 11 |
| `harness_graph_model_test::graph.outcomes` | `test/source/harness_graph_model_test.cpp:463` | SG-HARN-GRAPH-019 | 0 | 5 | 5 |
| `harness_graph_model_test::graph.read_once` | `test/source/harness_graph_model_test.cpp:487` | SG-HARN-GRAPH-011 | 0 | 5 | 5 |
| `harness_graph_model_test::graph.seam` | `test/source/harness_graph_model_test.cpp:482` | SG-HARN-GRAPH-025 | 0 | 6 | 6 |
| `harness_graph_model_test::graph.slot_map` | `test/source/harness_graph_model_test.cpp:477` | SG-HARN-GRAPH-010.9 | 0 | 7 | 7 |
| `harness_graph_model_test::graph.start_order` | `test/source/harness_graph_model_test.cpp:468` | SG-HARN-GRAPH-013 | 0 | 6 | 6 |
| `harness_graph_report_test::graph.block_once` | `test/source/harness_graph_report_test.cpp:1434` | SG-HARN-GRAPH-012 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.console` | `test/source/harness_graph_report_test.cpp:1429` | SG-HARN-GRAPH-022 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.no_graph_bytes` | `test/source/harness_graph_report_test.cpp:1459` | SG-HARN-GRAPH-006 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.no_timing` | `test/source/harness_graph_report_test.cpp:1470` | SG-HARN-GRAPH-024 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.node_order` | `test/source/harness_graph_report_test.cpp:1444` | SG-HARN-GRAPH-013.2 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.record` | `test/source/harness_graph_report_test.cpp:1439` | SG-HARN-GRAPH-023 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.report_member` | `test/source/harness_graph_report_test.cpp:1464` | SG-HARN-GRAPH-004 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.schema_keys` | `test/source/harness_graph_report_test.cpp:1449` | SG-HARN-GRAPH-005, SG-HARN-GRAPH-005.2 | 0 | 0 | 0 |
| `harness_graph_report_test::graph.schema_refusals` | `test/source/harness_graph_report_test.cpp:1454` | SG-HARN-GRAPH-007.4, SG-HARN-GRAPH-007.3, SG-HARN-GRAPH-007.2 | 0 | 0 | 0 |
| `harness_group_cli_test::topology.group_option` | `test/source/harness_group_cli_test.cpp:932` | SG-HARN-TOPOLOGY-047, SG-HARN-TOPOLOGY-036.1 | 0 | 51 | 51 |
| `harness_group_layout_test::groups.cpus_key` | `test/source/harness_group_layout_test.cpp:394` | SG-HARN-TOPOLOGY-050 | 0 | 4 | 4 |
| `harness_group_layout_test::groups.name_form` | `test/source/harness_group_layout_test.cpp:422` | SG-HARN-TOPOLOGY-051 | 0 | 4 | 4 |
| `harness_group_layout_test::groups.one_line` | `test/source/harness_group_layout_test.cpp:462` | SG-HARN-TOPOLOGY-054 | 0 | 4 | 4 |
| `harness_group_layout_test::groups.one_per_entry` | `test/source/harness_group_layout_test.cpp:225` | SG-HARN-TOPOLOGY-048 | 0 | 4 | 4 |
| `harness_group_layout_test::groups.refused` | `test/source/harness_group_layout_test.cpp:406` | SG-HARN-TOPOLOGY-053 | 0 | 4 | 4 |
| `harness_group_layout_test::topology.group_file` | `test/source/harness_group_layout_test.cpp:482` | SG-HARN-TOPOLOGY-055 | 0 | 8 | 8 |
| `harness_group_layout_test::topology.group_reader` | `test/source/harness_group_layout_test.cpp:480` | SG-HARN-TOPOLOGY-052 | 0 | 8 | 8 |
| `harness_group_partition_test::groups.coverage` | `test/source/harness_group_partition_test.cpp:739` | SG-HARN-TOPOLOGY-037, SG-HARN-TOPOLOGY-038, SG-HARN-TOPOLOGY-049 | 0 | 31 | 31 |
| `harness_group_partition_test::groups.group_name` | `test/source/harness_group_partition_test.cpp:717` | SG-HARN-TOPOLOGY-044 | 5 | 0 | 5 |
| `harness_group_partition_test::groups.node_plan` | `test/source/harness_group_partition_test.cpp:611` | SG-HARN-TOPOLOGY-042 | 3 | 0 | 3 |
| `harness_group_partition_test::groups.none_preset` | `test/source/harness_group_partition_test.cpp:538` | SG-HARN-TOPOLOGY-043 | 0 | 0 | 0 |
| `harness_group_partition_test::topology.group_plan` | `test/source/harness_group_partition_test.cpp:752` | SG-HARN-TOPOLOGY-045 | 0 | 0 | 0 |
| `harness_group_report_test::topology.group_record` | `test/source/harness_group_report_test.cpp:990` | SG-HARN-TOPOLOGY-041 | 0 | 1 | 1 |
| `harness_group_report_test::topology.group_segment` | `test/source/harness_group_report_test.cpp:992` | SG-HARN-TOPOLOGY-064 | 0 | 1 | 1 |
| `harness_group_run_test::groups.layout_refusal` | `test/source/harness_group_run_test.cpp:634` | SG-HARN-TOPOLOGY-057 | 1 | 0 | 1 |
| `harness_group_run_test::groups.one_group_run` | `test/source/harness_group_run_test.cpp:420` | SG-HARN-TOPOLOGY-058 | 1 | 0 | 1 |
| `harness_group_run_test::groups.setup_failure` | `test/source/harness_group_run_test.cpp:747` | SG-HARN-TOPOLOGY-062 | 2 | 0 | 2 |
| `harness_group_run_test::groups.single_context` | `test/source/harness_group_run_test.cpp:469` | SG-HARN-TOPOLOGY-046 | 2 | 0 | 2 |
| `harness_group_run_test::groups.sources_agree` | `test/source/harness_group_run_test.cpp:597` | SG-HARN-TOPOLOGY-039 | 3 | 0 | 3 |
| `harness_group_run_test::groups.stranded` | `test/source/harness_group_run_test.cpp:835` | SG-HARN-TOPOLOGY-063 | 1 | 0 | 1 |
| `harness_group_run_test::groups.ungrouped` | `test/source/harness_group_run_test.cpp:493` | SG-HARN-TOPOLOGY-040, SG-HARN-TOPOLOGY-061 | 2 | 0 | 2 |
| `harness_group_run_test::topology.group_read_before` | `test/source/harness_group_run_test.cpp:915` | SG-HARN-TOPOLOGY-056 | 1 | 0 | 1 |
| `harness_group_run_test::topology.group_round_rules` | `test/source/harness_group_run_test.cpp:911` | SG-HARN-TOPOLOGY-060 | 1 | 0 | 1 |
| `harness_group_run_test::topology.group_rounds` | `test/source/harness_group_run_test.cpp:909` | SG-HARN-TOPOLOGY-059 | 1 | 0 | 1 |
| `harness_group_run_test::topology.group_synthetic` | `test/source/harness_group_run_test.cpp:913` | SG-HARN-TOPOLOGY-072 | 1 | 0 | 1 |
| `harness_growth_test::growth.bound` | `test/source/harness_growth_test.cpp:62` | SG-HARN-EXECUTION-016 | 4 | 0 | 4 |
| `harness_growth_test::growth.divisor_floor` | `test/source/harness_growth_test.cpp:138` | SG-HARN-EXECUTION-010.1 | 3 | 0 | 3 |
| `harness_growth_test::growth.factor` | `test/source/harness_growth_test.cpp:83` | SG-HARN-EXECUTION-010 | 3 | 0 | 3 |
| `harness_growth_test::growth.fivefold` | `test/source/harness_growth_test.cpp:104` | SG-HARN-EXECUTION-008 | 2 | 0 | 2 |
| `harness_growth_test::growth.interrupt` | `test/source/harness_growth_test.cpp:121` | SG-HARN-EXECUTION-032, SG-HARN-EXECUTION-032.2 | 2 | 0 | 2 |
| `harness_host_record_check_test::record.check_arguments` | `test/source/harness_host_record_check_test.cpp:2145` | — | 0 | 7 | 7 |
| `harness_host_record_check_test::record.check_entries` | `test/source/harness_host_record_check_test.cpp:2079` | SG-HUNT-CORE-066 | 0 | 11 | 11 |
| `harness_host_record_check_test::record.check_exit` | `test/source/harness_host_record_check_test.cpp:2110` | SG-HUNT-CORE-064 | 0 | 9 | 9 |
| `harness_host_record_check_test::record.check_listing` | `test/source/harness_host_record_check_test.cpp:2071` | SG-HUNT-CORE-061 | 0 | 7 | 7 |
| `harness_host_record_check_test::record.check_planted` | `test/source/harness_host_record_check_test.cpp:2032` | SG-HUNT-CORE-056, SG-HUNT-CORE-072 | 0 | 9 | 9 |
| `harness_host_record_check_test::record.check_roots` | `test/source/harness_host_record_check_test.cpp:2153` | SG-HUNT-CORE-065 | 0 | 8 | 8 |
| `harness_host_record_check_test::record.check_rows` | `test/source/harness_host_record_check_test.cpp:2161` | SG-HUNT-CORE-053, SG-HUNT-CORE-054 | 0 | 8 | 8 |
| `harness_host_record_check_test::record.check_stale` | `test/source/harness_host_record_check_test.cpp:2045` | SG-HUNT-CORE-062 | 0 | 14 | 14 |
| `harness_host_record_check_test::record.check_verdicts` | `test/source/harness_host_record_check_test.cpp:2093` | SG-HUNT-CORE-067 | 0 | 25 | 25 |
| `harness_host_record_schema_test::schema.pinned` | `test/source/harness_host_record_schema_test.cpp:678` | SG-HUNT-CORE-057 | 0 | 14 | 14 |
| `harness_host_record_schema_test::schema.round_trip` | `test/source/harness_host_record_schema_test.cpp:689` | SG-HUNT-CORE-058 | 0 | 10 | 10 |
| `harness_host_record_test::record.default_root` | `test/source/harness_host_record_test.cpp:1749` | — | 0 | 4 | 4 |
| `harness_host_record_test::record.evidence` | `test/source/harness_host_record_test.cpp:1733` | SG-HUNT-CORE-052 | 0 | 6 | 6 |
| `harness_host_record_test::record.host_facts` | `test/source/harness_host_record_test.cpp:1775` | SG-HUNT-CORE-044, SG-HUNT-CORE-045, SG-HUNT-CORE-051 | 0 | 18 | 18 |
| `harness_host_record_test::record.identity_refusal` | `test/source/harness_host_record_test.cpp:1743` | SG-HUNT-CORE-047 | 0 | 5 | 5 |
| `harness_host_record_test::record.key_order` | `test/source/harness_host_record_test.cpp:1707` | SG-HUNT-CORE-060 | 0 | 6 | 6 |
| `harness_host_record_test::record.machine_block` | `test/source/harness_host_record_test.cpp:1684` | SG-HUNT-CORE-049 | 1 | 0 | 1 |
| `harness_host_record_test::record.missing_catalog` | `test/source/harness_host_record_test.cpp:1754` | — | 0 | 7 | 7 |
| `harness_host_record_test::record.node_block` | `test/source/harness_host_record_test.cpp:1693` | SG-HUNT-CORE-050 | 1 | 0 | 1 |
| `harness_host_record_test::record.null_spelling` | `test/source/harness_host_record_test.cpp:1763` | — | 0 | 4 | 4 |
| `harness_host_record_test::record.one_per_type` | `test/source/harness_host_record_test.cpp:1712` | SG-HUNT-CORE-046 | 0 | 4 | 4 |
| `harness_host_record_test::record.refresh` | `test/source/harness_host_record_test.cpp:1728` | SG-HUNT-CORE-043 | 0 | 8 | 8 |
| `harness_host_record_test::record.roots` | `test/source/harness_host_record_test.cpp:1723` | SG-HUNT-CORE-039, SG-HUNT-CORE-040, SG-HUNT-CORE-042 | 0 | 10 | 10 |
| `harness_host_record_test::record.size_cap` | `test/source/harness_host_record_test.cpp:1718` | SG-HUNT-CORE-055 | 0 | 8 | 8 |
| `harness_host_record_test::record.usage` | `test/source/harness_host_record_test.cpp:1738` | SG-HUNT-CORE-041 | 0 | 6 | 6 |
| `harness_host_record_test::record.write_refusal` | `test/source/harness_host_record_test.cpp:1770` | SG-HUNT-CORE-048 | 0 | 10 | 10 |
| `harness_hunt_cli_test::cli.all_selection` | `test/source/harness_hunt_cli_test.cpp:1327` | SG-HUNT-CORE-004 | 4 | 1 | 5 |
| `harness_hunt_cli_test::cli.ambient_refusal` | `test/source/harness_hunt_cli_test.cpp:1059` | SG-HUNT-CORE-114, SG-HUNT-CORE-125 | 0 | 5 | 5 |
| `harness_hunt_cli_test::cli.core_catalog` | `test/source/harness_hunt_cli_test.cpp:1226` | SG-HUNT-CORE-004.1 | 2 | 1 | 3 |
| `harness_hunt_cli_test::cli.counter_file_sources` | `test/source/harness_hunt_cli_test.cpp:3079` | SG-HARN-EXECUTION-320.3, SG-HUNT-CORE-112 | 3 | 5 | 8 |
| `harness_hunt_cli_test::cli.hunt_none` | `test/source/harness_hunt_cli_test.cpp:1368` | SG-HUNT-CORE-124 | 3 | 1 | 4 |
| `harness_hunt_cli_test::cli.hunt_probe` | `test/source/harness_hunt_cli_test.cpp:1012` | SG-HUNT-CORE-115, SG-HUNT-CORE-099 | 5 | 0 | 5 |
| `harness_hunt_cli_test::cli.hunt_threads` | `test/source/harness_hunt_cli_test.cpp:977` | SG-HUNT-CORE-126 | 2 | 1 | 3 |
| `harness_hunt_cli_test::cli.list_file_refusals` | `test/source/harness_hunt_cli_test.cpp:556` | SG-CNT-PROBE-032.3, SG-HUNT-CORE-006 | 0 | 2 | 2 |
| `harness_hunt_cli_test::cli.machine_leaf_refusal` | `test/source/harness_hunt_cli_test.cpp:593` | SG-HUNT-CORE-131 | 0 | 2 | 2 |
| `harness_hunt_cli_test::cli.n10_refusal_once` | `test/source/harness_hunt_cli_test.cpp:3376` | SG-HUNT-CORE-219 | 5 | 1 | 6 |
| `harness_hunt_cli_test::cli.no_coverage_line` | `test/source/harness_hunt_cli_test.cpp:3200` | SG-HUNT-CORE-213 | 8 | 1 | 9 |
| `harness_hunt_cli_test::cli.no_topdown_document` | `test/source/harness_hunt_cli_test.cpp:3342` | SG-HUNT-CORE-214 | 4 | 1 | 5 |
| `harness_hunt_cli_test::cli.noise_grammar` | `test/source/harness_hunt_cli_test.cpp:647` | SG-HUNT-CORE-130 | 0 | 2 | 2 |
| `harness_hunt_cli_test::cli.option_refusals` | `test/source/harness_hunt_cli_test.cpp:624` | SG-HUNT-CORE-030 | 0 | 2 | 2 |
| `harness_hunt_cli_test::cli.plan_line_first` | `test/source/harness_hunt_cli_test.cpp:1695` | SG-HARN-EXECUTION-325, SG-HUNT-CORE-009 | 6 | 1 | 7 |
| `harness_hunt_cli_test::cli.rank_grammar` | `test/source/harness_hunt_cli_test.cpp:627` | SG-HARN-EXECUTION-368, SG-HARN-EXECUTION-369, SG-HUNT-CORE-017 | 0 | 2 | 2 |
| `harness_hunt_cli_test::cli.raw_code` | `test/source/harness_hunt_cli_test.cpp:541` | SG-HUNT-CORE-005, SG-HUNT-CORE-127 | 0 | 2 | 2 |
| `harness_hunt_cli_test::cli.repeats_range` | `test/source/harness_hunt_cli_test.cpp:637` | SG-HUNT-CORE-012.2 | 0 | 2 | 2 |
| `harness_hunt_cli_test::cli.selection_forms` | `test/source/harness_hunt_cli_test.cpp:1095` | SG-HUNT-CORE-001 | 9 | 3 | 12 |
| `harness_hunt_cli_test::cli.topdown_level` | `test/source/harness_hunt_cli_test.cpp:3254` | SG-HUNT-CORE-212, SG-HUNT-CORE-211.1 | 7 | 1 | 8 |
| `harness_hunt_collect_test::collect.all_refused` | `test/source/harness_hunt_collect_test.cpp:686` | SG-HUNT-CORE-020 | 10 | 9 | 19 |
| `harness_hunt_collect_test::collect.availability_skip` | `test/source/harness_hunt_collect_test.cpp:558` | SG-HUNT-CORE-014, SG-HUNT-CORE-014.1, SG-HUNT-CORE-014.2 | 7 | 9 | 16 |
| `harness_hunt_collect_test::collect.body_once_per_pass` | `test/source/harness_hunt_collect_test.cpp:1004` | SG-HUNT-CORE-012 | 6 | 1 | 7 |
| `harness_hunt_collect_test::collect.first_pass_no_retry` | `test/source/harness_hunt_collect_test.cpp:922` | SG-HUNT-CORE-117 | 1 | 0 | 1 |
| `harness_hunt_collect_test::collect.group_retry` | `test/source/harness_hunt_collect_test.cpp:885` | SG-HUNT-CORE-013, SG-HUNT-CORE-013.1, SG-HUNT-CORE-013.3 | 7 | 1 | 8 |
| `harness_hunt_collect_test::collect.kind_mapping` | `test/source/harness_hunt_collect_test.cpp:2122` | SG-HUNT-CORE-113 | 13 | 0 | 13 |
| `harness_hunt_collect_test::collect.solo_refusal_kind` | `test/source/harness_hunt_collect_test.cpp:1143` | SG-HUNT-CORE-013.2, SG-HUNT-CORE-128 | 6 | 8 | 14 |
| `harness_hunt_json_test::json.area_after_delta` | `test/source/harness_hunt_json_test.cpp:1457` | SG-HUNT-CORE-221 | 0 | 0 | 0 |
| `harness_hunt_json_test::json.budget_keys` | `test/source/harness_hunt_json_test.cpp:1805` | SG-HARN-EXECUTION-322 | 0 | 0 | 0 |
| `harness_hunt_json_test::json.budget_round_trip` | `test/source/harness_hunt_json_test.cpp:1829` | — | 1 | 0 | 1 |
| `harness_hunt_json_test::json.hunt_keys` | `test/source/harness_hunt_json_test.cpp:943` | SG-HUNT-CORE-021 | 2 | 0 | 2 |
| `harness_hunt_json_test::json.no_budget_keys` | `test/source/harness_hunt_json_test.cpp:1949` | SG-HARN-EXECUTION-324 | 0 | 0 | 0 |
| `harness_hunt_json_test::json.no_hunt_bytes` | `test/source/harness_hunt_json_test.cpp:1739` | SG-HUNT-CORE-023, SG-HUNT-CORE-220, SG-HUNT-CORE-224 | 4 | 0 | 4 |
| `harness_hunt_json_test::json.reader_refusals` | `test/source/harness_hunt_json_test.cpp:1428` | — | 0 | 0 | 0 |
| `harness_hunt_json_test::json.round_trip` | `test/source/harness_hunt_json_test.cpp:994` | SG-HUNT-CORE-022, SG-HUNT-CORE-223 | 4 | 0 | 4 |
| `harness_hunt_json_test::json.schema_keys` | `test/source/harness_hunt_json_test.cpp:1614` | SG-HUNT-CORE-024 | 1 | 0 | 1 |
| `harness_hunt_plan_test::plan.anchor_once` | `test/source/harness_hunt_plan_test.cpp:519` | SG-HUNT-CORE-007.1 | 8 | 4 | 12 |
| `harness_hunt_plan_test::plan.budget_grammar` | `test/source/harness_hunt_plan_test.cpp:1054` | SG-HUNT-CORE-010.3 | 0 | 4 | 4 |
| `harness_hunt_plan_test::plan.catalog_order` | `test/source/harness_hunt_plan_test.cpp:731` | SG-HUNT-CORE-002.1 | 1 | 0 | 1 |
| `harness_hunt_plan_test::plan.column_shape` | `test/source/harness_hunt_plan_test.cpp:415` | SG-HUNT-CORE-007 | 9 | 0 | 9 |
| `harness_hunt_plan_test::plan.default_repeats` | `test/source/harness_hunt_plan_test.cpp:2169` | SG-HUNT-CORE-012.1 | 1 | 0 | 1 |
| `harness_hunt_plan_test::plan.estimate_product` | `test/source/harness_hunt_plan_test.cpp:1281` | SG-HUNT-CORE-009.2 | 3 | 0 | 3 |
| `harness_hunt_plan_test::plan.limit_rule` | `test/source/harness_hunt_plan_test.cpp:469` | SG-HUNT-CORE-008 | 10 | 4 | 14 |
| `harness_hunt_plan_test::plan.mux_groups` | `test/source/harness_hunt_plan_test.cpp:2018` | SG-HARN-EXECUTION-313 | 5 | 2 | 7 |
| `harness_hunt_plan_test::plan.no_budget` | `test/source/harness_hunt_plan_test.cpp:1265` | SG-HUNT-CORE-010.2 | 0 | 0 | 0 |
| `harness_hunt_plan_test::plan.no_limit_mux` | `test/source/harness_hunt_plan_test.cpp:932` | SG-HUNT-CORE-008.1 | 14 | 0 | 14 |
| `harness_hunt_plan_test::plan.repeat_first` | `test/source/harness_hunt_plan_test.cpp:747` | SG-HUNT-CORE-002 | 1 | 0 | 1 |
| `harness_hunt_plan_test::plan.sample_derived` | `test/source/harness_hunt_plan_test.cpp:1589` | SG-HARN-EXECUTION-311 | 7 | 0 | 7 |
| `harness_hunt_plan_test::plan.sample_over_budget` | `test/source/harness_hunt_plan_test.cpp:1660` | — | 6 | 0 | 6 |
| `harness_hunt_plan_test::plan.sample_repriced` | `test/source/harness_hunt_plan_test.cpp:1631` | SG-HARN-EXECUTION-312 | 4 | 0 | 4 |
| `harness_hunt_plan_test::plan.sample_stage_price` | `test/source/harness_hunt_plan_test.cpp:1773` | SG-HARN-EXECUTION-315 | 5 | 0 | 5 |
| `harness_hunt_plan_test::plan.seed_order` | `test/source/harness_hunt_plan_test.cpp:829` | SG-HUNT-CORE-011 | 7 | 0 | 7 |
| `harness_hunt_plan_test::plan.stage_one` | `test/source/harness_hunt_plan_test.cpp:1097` | SG-HUNT-CORE-010 | 2 | 0 | 2 |
| `harness_hunt_plan_test::plan.stage_two` | `test/source/harness_hunt_plan_test.cpp:1108` | SG-HUNT-CORE-010.1 | 7 | 0 | 7 |
| `harness_hunt_rank_test::rank.emit_area_invariant` | `test/source/harness_hunt_rank_test.cpp:1385` | SG-HUNT-CORE-208, SG-HUNT-CORE-209 | 0 | 0 | 0 |
| `harness_hunt_rank_test::rank.equal_table` | `test/source/harness_hunt_rank_test.cpp:1095` | SG-HUNT-CORE-015 | 11 | 0 | 11 |
| `harness_hunt_rank_test::rank.noise_threshold` | `test/source/harness_hunt_rank_test.cpp:745` | SG-HUNT-CORE-015.3 | 3 | 0 | 3 |
| `harness_hunt_rank_test::rank.noisy_top_excluded` | `test/source/harness_hunt_rank_test.cpp:903` | SG-HUNT-CORE-018 | 9 | 6 | 15 |
| `harness_hunt_rank_test::rank.noisy_unranked` | `test/source/harness_hunt_rank_test.cpp:2490` | SG-HARN-EXECUTION-369.2 | 3 | 0 | 3 |
| `harness_hunt_rank_test::rank.norm_cycle` | `test/source/harness_hunt_rank_test.cpp:406` | SG-HUNT-CORE-016.1 | 3 | 0 | 3 |
| `harness_hunt_rank_test::rank.norm_instr` | `test/source/harness_hunt_rank_test.cpp:351` | SG-HUNT-CORE-016 | 6 | 0 | 6 |
| `harness_hunt_rank_test::rank.norm_iter` | `test/source/harness_hunt_rank_test.cpp:443` | SG-HUNT-CORE-016.2 | 3 | 0 | 3 |
| `harness_hunt_rank_test::rank.statistics_summary` | `test/source/harness_hunt_rank_test.cpp:695` | SG-HUNT-CORE-015.1, SG-HUNT-CORE-015.2, SG-HUNT-CORE-015.4 | 7 | 0 | 7 |
| `harness_hunt_rank_test::rank.to_compare_rules` | `test/source/harness_hunt_rank_test.cpp:1364` | SG-HARN-EXECUTION-375 | 1 | 0 | 1 |
| `harness_hunt_rank_test::rank.to_counter_set` | `test/source/harness_hunt_rank_test.cpp:1166` | SG-HARN-EXECUTION-319 | 1 | 0 | 1 |
| `harness_hunt_report_test::report.area_cell_position` | `test/source/harness_hunt_report_test.cpp:1206` | SG-HUNT-CORE-215 | 1 | 0 | 1 |
| `harness_hunt_report_test::report.area_cell_presence` | `test/source/harness_hunt_report_test.cpp:1266` | SG-HUNT-CORE-216 | 1 | 0 | 1 |
| `harness_hunt_report_test::report.entry_figures` | `test/source/harness_hunt_report_test.cpp:1712` | SG-HUNT-CORE-217 | 5 | 0 | 5 |
| `harness_hunt_report_test::report.hunt_block_order` | `test/source/harness_hunt_report_test.cpp:1012` | SG-HUNT-CORE-019 | 9 | 0 | 9 |
| `harness_hunt_report_test::report.one_topdown_block` | `test/source/harness_hunt_report_test.cpp:1631` | SG-HUNT-CORE-218, SG-HUNT-CORE-211.2 | 5 | 0 | 5 |
| `harness_hunt_report_test::report.plan_line_fields` | `test/source/harness_hunt_report_test.cpp:495` | SG-HUNT-CORE-009.1 | 2 | 0 | 2 |
| `harness_hunt_report_test::report.plan_mux_word` | `test/source/harness_hunt_report_test.cpp:632` | SG-HUNT-CORE-008.2 | 2 | 0 | 2 |
| `harness_hunt_topdown_test::topdown.area_deepest` | `test/source/harness_hunt_topdown_test.cpp:428` | SG-HUNT-CORE-198, SG-HUNT-CORE-205 | 2 | 0 | 2 |
| `harness_hunt_topdown_test::topdown.asks_level_only` | `test/source/harness_hunt_topdown_test.cpp:1038` | SG-HUNT-CORE-211, SG-HUNT-CORE-198.1 | 2 | 2 | 4 |
| `harness_hunt_topdown_test::topdown.index_prefix` | `test/source/harness_hunt_topdown_test.cpp:752` | SG-HUNT-CORE-202 | 0 | 0 | 0 |
| `harness_hunt_topdown_test::topdown.no_node_for_alias` | `test/source/harness_hunt_topdown_test.cpp:501` | SG-HUNT-CORE-199 | 3 | 0 | 3 |
| `harness_hunt_topdown_test::topdown.repeatable_area` | `test/source/harness_hunt_topdown_test.cpp:843` | SG-HUNT-CORE-204 | 0 | 0 | 0 |
| `harness_hunt_topdown_test::topdown.stamp_every_entry` | `test/source/harness_hunt_topdown_test.cpp:1334` | SG-HUNT-CORE-207 | 4 | 0 | 4 |
| `harness_hunt_topdown_test::topdown.tie_first_row` | `test/source/harness_hunt_topdown_test.cpp:471` | SG-HUNT-CORE-200 | 2 | 0 | 2 |
| `harness_hunt_topdown_test::topdown.unsupported_unmapped` | `test/source/harness_hunt_topdown_test.cpp:656` | SG-HUNT-CORE-203 | 0 | 1 | 1 |
| `harness_hunt_topdown_test::topdown.vendor_stem` | `test/source/harness_hunt_topdown_test.cpp:727` | SG-HUNT-CORE-201 | 0 | 0 | 0 |
| `harness_hwlat_probe_test::hwlat.latch` | `test/source/harness_hwlat_probe_test.cpp:685` | SG-HARN-COMPARISON-008, SG-HARN-COMPARISON-008.1 | 7 | 0 | 7 |
| `harness_instance_name_test::registration.clash_keep` | `test/source/harness_instance_name_test.cpp:349` | SG-HARN-REGISTRATION-012, SG-HARN-REGISTRATION-012.2, SG-HARN-REGISTRATION-012.1 | 6 | 0 | 6 |
| `harness_instance_name_test::registration.clash_line` | `test/source/harness_instance_name_test.cpp:382` | SG-HARN-REGISTRATION-012.5, SG-HARN-REGISTRATION-012.4, SG-HARN-REGISTRATION-012.3 | 5 | 0 | 5 |
| `harness_instance_name_test::registration.filter_match` | `test/source/harness_instance_name_test.cpp:299` | SG-HARN-REGISTRATION-011 | 2 | 0 | 2 |
| `harness_instance_name_test::registration.instance_names` | `test/source/harness_instance_name_test.cpp:268` | SG-HARN-REGISTRATION-010 | 0 | 0 | 0 |
| `harness_instance_name_test::registration.label_forms` | `test/source/harness_instance_name_test.cpp:266` | SG-HARN-REGISTRATION-001.4, SG-HARN-REGISTRATION-001.2 | 0 | 0 | 0 |
| `harness_instance_name_test::registration.suite_case` | `test/source/harness_instance_name_test.cpp:487` | SG-HARN-REGISTRATION-021 | 4 | 0 | 4 |
| `harness_instance_name_test::registration.suite_order` | `test/source/harness_instance_name_test.cpp:542` | SG-HARN-REGISTRATION-021.2 | 0 | 0 | 0 |
| `harness_jitter_bytes_test::jitter.default_document` | `test/source/harness_jitter_bytes_test.cpp:524` | SG-HARN-EXECUTION-462.4, SG-HARN-EXECUTION-463.5 | 0 | 9 | 9 |
| `harness_jitter_cli_test::jitter.alongside` | `test/source/harness_jitter_cli_test.cpp:3731` | SG-HARN-REPORTING-170, SG-HARN-REPORTING-165 | 1 | 0 | 1 |
| `harness_jitter_cli_test::jitter.cpuset_limit` | `test/source/harness_jitter_cli_test.cpp:1203` | SG-HARN-REPORTING-196 | 2 | 0 | 2 |
| `harness_jitter_cli_test::jitter.default_mode` | `test/source/harness_jitter_cli_test.cpp:4173` | SG-HARN-REPORTING-171, SG-HARN-REPORTING-172 | 1 | 0 | 1 |
| `harness_jitter_cli_test::jitter.default_threshold` | `test/source/harness_jitter_cli_test.cpp:1326` | SG-HARN-REPORTING-166 | 1 | 0 | 1 |
| `harness_jitter_cli_test::jitter.duplicate_cpu` | `test/source/harness_jitter_cli_test.cpp:4007` | SG-HARN-REPORTING-170.2, SG-HUNT-CORE-109 | 0 | 2 | 2 |
| `harness_jitter_cli_test::jitter.family_folds` | `test/source/harness_jitter_cli_test.cpp:2302` | SG-HARN-REPORTING-174, SG-HARN-REPORTING-187 | 8 | 0 | 8 |
| `harness_jitter_cli_test::jitter.file_refusal` | `test/source/harness_jitter_cli_test.cpp:3413` | SG-HARN-REPORTING-198 | 3 | 0 | 3 |
| `harness_jitter_cli_test::jitter.hwlat_method` | `test/source/harness_jitter_cli_test.cpp:3336` | SG-HARN-EXECUTION-516 | 4 | 2 | 6 |
| `harness_jitter_cli_test::jitter.hwlat_refusal` | `test/source/harness_jitter_cli_test.cpp:3370` | SG-HARN-EXECUTION-519 | 1 | 2 | 3 |
| `harness_jitter_cli_test::jitter.idle_empty` | `test/source/harness_jitter_cli_test.cpp:948` | SG-HARN-REPORTING-176 | 5 | 2 | 7 |
| `harness_jitter_cli_test::jitter.missing_leaf` | `test/source/harness_jitter_cli_test.cpp:2608` | SG-HARN-REPORTING-197 | 1 | 0 | 1 |
| `harness_jitter_cli_test::jitter.one_method` | `test/source/harness_jitter_cli_test.cpp:3387` | SG-HARN-EXECUTION-443 | 1 | 3 | 4 |
| `harness_jitter_cli_test::jitter.overlap` | `test/source/harness_jitter_cli_test.cpp:1006` | SG-HARN-REPORTING-177 | 3 | 2 | 5 |
| `harness_jitter_cli_test::jitter.precheck_mode` | `test/source/harness_jitter_cli_test.cpp:1081` | SG-HARN-EXECUTION-340, SG-HARN-EXECUTION-446, SG-HARN-REPORTING-173 | 4 | 0 | 4 |
| `harness_jitter_cli_test::jitter.precheck_value` | `test/source/harness_jitter_cli_test.cpp:3908` | SG-HARN-EXECUTION-336 | 0 | 2 | 2 |
| `harness_jitter_cli_test::jitter.serial_word` | `test/source/harness_jitter_cli_test.cpp:3924` | SG-HARN-EXECUTION-335 | 1 | 2 | 3 |
| `harness_jitter_cli_test::jitter.threshold_refusal` | `test/source/harness_jitter_cli_test.cpp:3879` | SG-HARN-REPORTING-167 | 0 | 2 | 2 |
| `harness_jitter_cli_test::jitter.unpinned_narrowed` | `test/source/harness_jitter_cli_test.cpp:3135` | SG-HARN-REPORTING-178 | 2 | 0 | 2 |
| `harness_jitter_cli_test::jitter.unused_noise` | `test/source/harness_jitter_cli_test.cpp:3474` | SG-HARN-EXECUTION-726 | 2 | 0 | 2 |
| `harness_jitter_cli_test::jitter.value_keys` | `test/source/harness_jitter_cli_test.cpp:4036` | SG-HARN-EXECUTION-444 | 8 | 12 | 20 |
| `harness_jitter_cli_test::jitter.value_refusals` | `test/source/harness_jitter_cli_test.cpp:4052` | SG-HARN-EXECUTION-445 | 4 | 10 | 14 |
| `harness_jitter_preset_test::preset.idle_group` | `test/source/harness_jitter_preset_test.cpp:758` | SG-HARN-REPORTING-175, SG-HARN-REPORTING-185.1 | 2 | 0 | 2 |
| `harness_jitter_probe_alloc_test::jitter.loop_no_alloc` | `test/source/harness_jitter_probe_alloc_test.cpp:390` | SG-HARN-EXECUTION-728, SG-HARN-REPORTING-164 | 3 | 4 | 7 |
| `harness_jitter_probe_test::jitter.buffer_pre_size` | `test/source/harness_jitter_probe_test.cpp:827` | SG-HARN-EXECUTION-456, SG-HARN-REPORTING-168 | 3 | 0 | 3 |
| `harness_jitter_probe_test::jitter.dropped_gaps` | `test/source/harness_jitter_probe_test.cpp:1070` | SG-HARN-REPORTING-169 | 4 | 0 | 4 |
| `harness_jitter_window_test::jitter.attribution_beside_gaps` | `test/source/harness_jitter_window_test.cpp:3581` | SG-HARN-EXECUTION-356.1 | 0 | 9 | 9 |
| `harness_jitter_window_test::jitter.block_order` | `test/source/harness_jitter_window_test.cpp:1642` | SG-HARN-REPORTING-183 | 16 | 2 | 18 |
| `harness_jitter_window_test::jitter.disclosure` | `test/source/harness_jitter_window_test.cpp:1667` | SG-HARN-COMPARISON-006.3, SG-HARN-REPORTING-185 | 9 | 2 | 11 |
| `harness_jitter_window_test::jitter.raw_gaps` | `test/source/harness_jitter_window_test.cpp:1927` | SG-HARN-COMPARISON-006, SG-HARN-COMPARISON-006.1, SG-HARN-REPORTING-188 | 1 | 0 | 1 |
| `harness_jitter_window_test::jitter.root_stats` | `test/source/harness_jitter_window_test.cpp:1828` | SG-HARN-EXECUTION-453, SG-HARN-REPORTING-161, SG-HARN-REPORTING-186 | 8 | 19 | 27 |
| `harness_jitter_window_test::jitter.series_console` | `test/source/harness_jitter_window_test.cpp:3147` | SG-HARN-EXECUTION-461.1 | 14 | 1 | 15 |
| `harness_jitter_window_test::jitter.series_fields` | `test/source/harness_jitter_window_test.cpp:3360` | SG-HARN-EXECUTION-463.1 | 15 | 4 | 19 |
| `harness_jitter_window_test::jitter.split_windows` | `test/source/harness_jitter_window_test.cpp:2069` | SG-HARN-REPORTING-181 | 4 | 3 | 7 |
| `harness_jitter_window_test::jitter.worst_cpu_line` | `test/source/harness_jitter_window_test.cpp:2054` | SG-HARN-REPORTING-184 | 1 | 0 | 1 |
| `harness_json_load_test::json.absent_pair_key` | `test/source/harness_json_load_test.cpp:3910` | SG-HARN-EXECUTION-498 | 0 | 1 | 1 |
| `harness_json_load_test::json.context_group` | `test/source/harness_json_load_test.cpp:51` | SG-HARN-TOPOLOGY-066.2 | 3 | 0 | 3 |
| `harness_json_load_test::json.context_record` | `test/source/harness_json_load_test.cpp:332` | SG-HARN-REPORTING-051 | 1 | 0 | 1 |
| `harness_json_load_test::json.counter_stats` | `test/source/harness_json_load_test.cpp:343` | SG-HARN-REPORTING-049 | 7 | 0 | 7 |
| `harness_json_load_test::json.detector_figures` | `test/source/harness_json_load_test.cpp:3930` | SG-HARN-EXECUTION-539 | 0 | 7 | 7 |
| `harness_json_load_test::json.entry_fields` | `test/source/harness_json_load_test.cpp:318` | SG-HARN-REPORTING-037, SG-HARN-REPORTING-047, SG-HARN-REPORTING-060 | 2 | 0 | 2 |
| `harness_json_load_test::json.hunt_entry_pair` | `test/source/harness_json_load_test.cpp:3905` | SG-HARN-EXECUTION-497 | 0 | 2 | 2 |
| `harness_json_load_test::json.hunt_rank_fields` | `test/source/harness_json_load_test.cpp:3827` | SG-HARN-EXECUTION-377 | 0 | 9 | 9 |
| `harness_json_load_test::json.jitter_series_load` | `test/source/harness_json_load_test.cpp:3861` | SG-HARN-EXECUTION-462.1 | 0 | 25 | 25 |
| `harness_json_load_test::json.limit_record_minor` | `test/source/harness_json_load_test.cpp:3920` | SG-CNT-PROBE-034, SG-CNT-PROBE-033, SG-HARN-EXECUTION-543 | 0 | 5 | 5 |
| `harness_json_load_test::json.loader_error` | `test/source/harness_json_load_test.cpp:236` | SG-HARN-REPORTING-059, SG-HARN-REPORTING-062, SG-HARN-REPORTING-152 | 4 | 0 | 4 |
| `harness_json_load_test::json.major_refused` | `test/source/harness_json_load_test.cpp:186` | SG-HARN-REPORTING-058 | 4 | 0 | 4 |
| `harness_json_load_test::json.minor_loads` | `test/source/harness_json_load_test.cpp:161` | SG-HARN-REPORTING-045 | 2 | 0 | 2 |
| `harness_json_load_test::json.noise_warning` | `test/source/harness_json_load_test.cpp:1571` | SG-HARN-REPORTING-052 | 1 | 0 | 1 |
| `harness_json_load_test::json.pair_refusal_path` | `test/source/harness_json_load_test.cpp:3889` | SG-HARN-EXECUTION-501 | 0 | 1 | 1 |
| `harness_json_load_test::json.pass_forms_load` | `test/source/harness_json_load_test.cpp:3915` | SG-HARN-EXECUTION-504 | 0 | 8 | 8 |
| `harness_json_load_test::json.pass_pair_presence` | `test/source/harness_json_load_test.cpp:3894` | SG-HARN-EXECUTION-496, SG-HARN-EXECUTION-223.2 | 0 | 1 | 1 |
| `harness_json_load_test::json.pass_tag_count` | `test/source/harness_json_load_test.cpp:3884` | SG-HARN-EXECUTION-500 | 0 | 1 | 1 |
| `harness_json_load_test::json.percentile_cell` | `test/source/harness_json_load_test.cpp:395` | SG-HARN-REPORTING-050.1 | 2 | 0 | 2 |
| `harness_json_load_test::json.precheck_round_trip` | `test/source/harness_json_load_test.cpp:3852` | SG-HARN-EXECUTION-357 | 0 | 13 | 13 |
| `harness_json_load_test::json.predating_pass_fields` | `test/source/harness_json_load_test.cpp:3842` | SG-HARN-EXECUTION-506, SG-HARN-EXECUTION-223.6 | 0 | 2 | 2 |
| `harness_json_load_test::json.round_trip_bytes` | `test/source/harness_json_load_test.cpp:134` | SG-HARN-REPORTING-046, SG-HARN-REPORTING-061, SG-HARN-REPORTING-189 | 1 | 0 | 1 |
| `harness_json_load_test::json.row_fields` | `test/source/harness_json_load_test.cpp:373` | SG-HARN-REPORTING-048 | 5 | 0 | 5 |
| `harness_json_load_test::json.spread_count` | `test/source/harness_json_load_test.cpp:3879` | SG-HARN-EXECUTION-499 | 0 | 1 | 1 |
| `harness_json_load_test::json.stopped_entry` | `test/source/harness_json_load_test.cpp:3900` | SG-HARN-EXECUTION-505 | 0 | 1 | 1 |
| `harness_json_load_test::json.tracer_settings` | `test/source/harness_json_load_test.cpp:3939` | SG-HARN-EXECUTION-541 | 0 | 2 | 2 |
| `harness_json_load_test::json.write_document` | `test/source/harness_json_load_test.cpp:97` | SG-HARN-REPORTING-036 | 7 | 0 | 7 |
| `harness_json_report_test::json.console_beside` | `test/source/harness_json_report_test.cpp:144` | SG-HARN-EXECUTION-036.2, SG-HARN-EXECUTION-036.1, SG-HARN-REPORTING-038.1 | 1 | 0 | 1 |
| `harness_json_report_test::json.context_placement` | `test/source/harness_json_report_test.cpp:350` | SG-HUNT-CORE-149 | 1 | 0 | 1 |
| `harness_json_report_test::json.detector_figures` | `test/source/harness_json_report_test.cpp:1394` | — | 2 | 1 | 3 |
| `harness_json_report_test::json.identical_bytes` | `test/source/harness_json_report_test.cpp:203` | SG-HARN-REPORTING-046.1, SG-HUNT-CORE-147 | 1 | 0 | 1 |
| `harness_json_report_test::json.jitter_series` | `test/source/harness_json_report_test.cpp:1567` | SG-HARN-EXECUTION-462 | 0 | 8 | 8 |
| `harness_json_report_test::json.limits_key` | `test/source/harness_json_report_test.cpp:1588` | SG-HARN-EXECUTION-545 | 0 | 4 | 4 |
| `harness_json_report_test::json.load_call` | `test/source/harness_json_report_test.cpp:116` | SG-HARN-REPORTING-057, SG-HARN-REPORTING-091 | 4 | 0 | 4 |
| `harness_json_report_test::json.no_date` | `test/source/harness_json_report_test.cpp:759` | SG-HARN-REPORTING-040.1 | 1 | 0 | 1 |
| `harness_json_report_test::json.no_run_object` | `test/source/harness_json_report_test.cpp:1545` | SG-HARN-EXECUTION-264 | 0 | 3 | 3 |
| `harness_json_report_test::json.pass_disclosure_round_trip` | `test/source/harness_json_report_test.cpp:1558` | SG-HARN-EXECUTION-223, SG-HARN-EXECUTION-323 | 0 | 11 | 11 |
| `harness_json_report_test::json.raw_capture` | `test/source/harness_json_report_test.cpp:89` | SG-HARN-REPORTING-055 | 1 | 0 | 1 |
| `harness_json_report_test::json.raw_chunks` | `test/source/harness_json_report_test.cpp:135` | SG-HARN-REPORTING-053 | 1 | 0 | 1 |
| `harness_json_report_test::json.raw_none` | `test/source/harness_json_report_test.cpp:548` | SG-HARN-REPORTING-054, SG-HARN-REPORTING-064 | 1 | 0 | 1 |
| `harness_json_report_test::json.refused_column` | `test/source/harness_json_report_test.cpp:612` | SG-HARN-REPORTING-056 | 14 | 0 | 14 |
| `harness_json_report_test::json.round_trip_fields` | `test/source/harness_json_report_test.cpp:1551` | SG-HARN-REGISTRATION-021.6 | 0 | 4 | 4 |
| `harness_json_report_test::json.run_object` | `test/source/harness_json_report_test.cpp:1535` | SG-HARN-EXECUTION-263 | 0 | 5 | 5 |
| `harness_json_report_test::json.seed_key` | `test/source/harness_json_report_test.cpp:1540` | SG-HARN-EXECUTION-281 | 0 | 3 | 3 |
| `harness_json_report_test::json.smi_mark` | `test/source/harness_json_report_test.cpp:1329` | SG-HARN-EXECUTION-540 | 3 | 1 | 4 |
| `harness_json_report_test::json.tracer_settings` | `test/source/harness_json_report_test.cpp:1368` | — | 1 | 1 | 2 |
| `harness_json_report_test::json.write_figures` | `test/source/harness_json_report_test.cpp:1295` | SG-HARN-REPORTING-038, SG-HARN-REPORTING-063 | 1 | 0 | 1 |
| `harness_json_schema_test::json.key_order` | `test/source/harness_json_schema_test.cpp:916` | SG-HARN-REPORTING-044, SG-HARN-TOPOLOGY-066, SG-HUNT-CORE-097 | 1 | 1 | 2 |
| `harness_json_schema_test::json.schema_stamp` | `test/source/harness_json_schema_test.cpp:239` | SG-HARN-REPORTING-042, SG-HUNT-CORE-173, SG-HUNT-CORE-222 | 1 | 0 | 1 |
| `harness_label_test::label.aggregate_consensus` | `test/source/harness_label_test.cpp:373` | SG-HARN-EXECUTION-093 | 1 | 0 | 1 |
| `harness_label_test::label.trailing` | `test/source/harness_label_test.cpp:366` | SG-HARN-EXECUTION-092, SG-HARN-EXECUTION-092.1 | 1 | 0 | 1 |
| `harness_manual_time_test::manual.aggregate` | `test/source/harness_manual_time_test.cpp:506` | SG-HARN-EXECUTION-061.1 | 1 | 0 | 1 |
| `harness_manual_time_test::manual.conflict_aborts` | `test/source/harness_manual_time_test.cpp:527` | SG-HARN-EXECUTION-063 | 1 | 0 | 1 |
| `harness_manual_time_test::manual.empty_sum` | `test/source/harness_manual_time_test.cpp:498` | — | 1 | 0 | 1 |
| `harness_manual_time_test::manual.fivefold_exempt` | `test/source/harness_manual_time_test.cpp:490` | SG-HARN-EXECUTION-061.2 | 1 | 0 | 1 |
| `harness_manual_time_test::manual.growth` | `test/source/harness_manual_time_test.cpp:482` | SG-HARN-EXECUTION-034 | 1 | 0 | 1 |
| `harness_manual_time_test::manual.per_iteration` | `test/source/harness_manual_time_test.cpp:472` | SG-HARN-EXECUTION-062.3 | 1 | 0 | 1 |
| `harness_manual_time_test::manual.real_sum` | `test/source/harness_manual_time_test.cpp:466` | SG-HARN-EXECUTION-061, SG-HARN-EXECUTION-062, SG-HARN-EXECUTION-062.1 | 1 | 0 | 1 |
| `harness_manual_time_test::manual.rule` | `test/source/harness_manual_time_test.cpp:514` | — | 1 | 0 | 1 |
| `harness_manual_time_test::manual.sum_not_clock` | `test/source/harness_manual_time_test.cpp:469` | SG-HARN-EXECUTION-062.2 | 1 | 0 | 1 |
| `harness_noise_report_test::noise.report_absent` | `test/source/harness_noise_report_test.cpp:774` | SG-HUNT-CORE-182 | 0 | 5 | 5 |
| `harness_noise_report_test::noise.report_block` | `test/source/harness_noise_report_test.cpp:743` | SG-HUNT-CORE-179, SG-HUNT-CORE-180 | 0 | 4 | 4 |
| `harness_noise_report_test::noise.report_figures` | `test/source/harness_noise_report_test.cpp:754` | SG-HUNT-CORE-177, SG-HUNT-CORE-195.3 | 0 | 2 | 2 |
| `harness_noise_report_test::noise.report_json` | `test/source/harness_noise_report_test.cpp:766` | SG-HUNT-CORE-181 | 0 | 8 | 8 |
| `harness_noise_report_test::noise.report_not_available` | `test/source/harness_noise_report_test.cpp:748` | — | 0 | 2 | 2 |
| `harness_noise_report_test::noise.report_tracerless` | `test/source/harness_noise_report_test.cpp:760` | — | 0 | 2 | 2 |
| `harness_noise_test::noise.absent_session` | `test/source/harness_noise_test.cpp:2493` | — | 0 | 16 | 16 |
| `harness_noise_test::noise.cpu_rules` | `test/source/harness_noise_test.cpp:2544` | — | 0 | 21 | 21 |
| `harness_noise_test::noise.defaults` | `test/source/harness_noise_test.cpp:2441` | — | 0 | 3 | 3 |
| `harness_noise_test::noise.figures` | `test/source/harness_noise_test.cpp:2470` | SG-HUNT-CORE-194.2 | 0 | 10 | 10 |
| `harness_noise_test::noise.grammar` | `test/source/harness_noise_test.cpp:2447` | SG-HUNT-CORE-169, SG-HUNT-CORE-170, SG-HUNT-CORE-175 | 0 | 26 | 26 |
| `harness_noise_test::noise.not_available` | `test/source/harness_noise_test.cpp:2549` | SG-HUNT-CORE-183 | 0 | 12 | 12 |
| `harness_noise_test::noise.parsed_forms` | `test/source/harness_noise_test.cpp:2476` | SG-HUNT-CORE-194.1 | 0 | 19 | 19 |
| `harness_noise_test::noise.source_order` | `test/source/harness_noise_test.cpp:2506` | SG-HUNT-CORE-172 | 0 | 13 | 13 |
| `harness_noise_test::noise.tracefs_setup` | `test/source/harness_noise_test.cpp:2464` | SG-HUNT-CORE-184, SG-HUNT-CORE-174 | 0 | 14 | 14 |
| `harness_noise_test::noise.window` | `test/source/harness_noise_test.cpp:2539` | SG-HUNT-CORE-176, SG-HUNT-CORE-194, SG-HUNT-CORE-195.2 | 0 | 26 | 26 |
| `harness_noise_test::noise.window_refusal` | `test/source/harness_noise_test.cpp:2558` | SG-HARN-EXECUTION-517, SG-HUNT-CORE-178 | 0 | 10 | 10 |
| `harness_numa_placement_test::place.bind_bypass` | `test/source/harness_numa_placement_test.cpp:1190` | — | 1 | 0 | 1 |
| `harness_numa_placement_test::place.bind_start` | `test/source/harness_numa_placement_test.cpp:1166` | SG-HUNT-CORE-155 | 1 | 0 | 1 |
| `harness_numa_placement_test::place.binder` | `test/source/harness_numa_placement_test.cpp:1140` | SG-HUNT-CORE-161 | 1 | 0 | 1 |
| `harness_numa_placement_test::place.field` | `test/source/harness_numa_placement_test.cpp:1184` | SG-HUNT-CORE-156 | 1 | 0 | 1 |
| `harness_numa_placement_test::place.field_text` | `test/source/harness_numa_placement_test.cpp:1161` | — | 1 | 0 | 1 |
| `harness_numa_placement_test::place.fit` | `test/source/harness_numa_placement_test.cpp:1211` | — | 1 | 0 | 1 |
| `harness_numa_placement_test::place.no_memory_refusal` | `test/source/harness_numa_placement_test.cpp:1206` | SG-HUNT-CORE-159 | 1 | 0 | 1 |
| `harness_numa_placement_test::place.one_node` | `test/source/harness_numa_placement_test.cpp:1195` | — | 1 | 0 | 1 |
| `harness_numa_placement_test::place.plan` | `test/source/harness_numa_placement_test.cpp:1148` | SG-HUNT-CORE-154 | 1 | 0 | 1 |
| `harness_numa_placement_test::place.predicate` | `test/source/harness_numa_placement_test.cpp:1156` | SG-HUNT-CORE-157 | 1 | 0 | 1 |
| `harness_numa_placement_test::place.refusal` | `test/source/harness_numa_placement_test.cpp:1200` | SG-HUNT-CORE-158 | 2 | 0 | 2 |
| `harness_numa_placement_test::place.walk` | `test/source/harness_numa_placement_test.cpp:1132` | SG-HUNT-CORE-150 | 1 | 0 | 1 |
| `harness_pass_collect_test::pass.auto_one_pass` | `test/source/harness_pass_collect_test.cpp:2759` | SG-HARN-EXECUTION-193, SG-HARN-EXECUTION-209 | 0 | 1 | 1 |
| `harness_pass_collect_test::pass.execute_per_pass` | `test/source/harness_pass_collect_test.cpp:2736` | SG-HARN-EXECUTION-194 | 0 | 1 | 1 |
| `harness_pass_collect_test::pass.merge_measured` | `test/source/harness_pass_collect_test.cpp:2739` | SG-HARN-EXECUTION-201 | 0 | 1 | 1 |
| `harness_pass_collect_test::pass.multiplex_single_plan` | `test/source/harness_pass_collect_test.cpp:2769` | SG-HARN-EXECUTION-209.3 | 0 | 1 | 1 |
| `harness_pass_collect_test::pass.no_limit_host` | `test/source/harness_pass_collect_test.cpp:2764` | SG-HARN-EXECUTION-209.1 | 0 | 1 | 1 |
| `harness_pass_collect_test::pass.same_contexts` | `test/source/harness_pass_collect_test.cpp:2745` | SG-HARN-EXECUTION-196, SG-HARN-REPORTING-004.1 | 0 | 1 | 1 |
| `harness_pass_collect_test::pass.threaded_order` | `test/source/harness_pass_collect_test.cpp:2748` | SG-HARN-EXECUTION-198, SG-HARN-EXECUTION-219, SG-HARN-REPORTING-068 | 0 | 1 | 1 |
| `harness_pass_collect_test::pass.window_span` | `test/source/harness_pass_collect_test.cpp:2754` | SG-HARN-EXECUTION-197, SG-HARN-REPORTING-182 | 0 | 1 | 1 |
| `harness_pass_plan_test::pass.clock_leaves` | `test/source/harness_pass_plan_test.cpp:1668` | SG-HARN-EXECUTION-192 | 0 | 0 | 0 |
| `harness_pass_plan_test::pass.column_index` | `test/source/harness_pass_plan_test.cpp:1648` | SG-HARN-EXECUTION-204 | 0 | 0 | 0 |
| `harness_pass_plan_test::pass.events_one_pass` | `test/source/harness_pass_plan_test.cpp:1659` | SG-HARN-EXECUTION-188 | 0 | 0 | 0 |
| `harness_pass_plan_test::pass.first_fit` | `test/source/harness_pass_plan_test.cpp:1654` | SG-HARN-EXECUTION-187 | 0 | 0 | 0 |
| `harness_pass_plan_test::pass.merge_columns` | `test/source/harness_pass_plan_test.cpp:1673` | SG-HARN-EXECUTION-199 | 0 | 0 | 0 |
| `harness_pass_plan_test::pass.merge_primary` | `test/source/harness_pass_plan_test.cpp:1678` | SG-HARN-EXECUTION-200 | 0 | 0 | 0 |
| `harness_pass_plan_test::pass.method_resolution` | `test/source/harness_pass_plan_test.cpp:1291` | SG-CNT-PROBE-015.2, SG-CNT-PROBE-027, SG-CNT-PROBE-029 | 2 | 0 | 2 |
| `harness_pass_plan_test::pass.oversubscribed` | `test/source/harness_pass_plan_test.cpp:1662` | SG-HARN-EXECUTION-189 | 0 | 0 | 0 |
| `harness_pass_plan_test::pass.split_table` | `test/source/harness_pass_plan_test.cpp:1645` | SG-HARN-EXECUTION-186 | 0 | 0 | 0 |
| `harness_pause_test::pause.every_iteration` | `test/source/harness_pause_test.cpp:945` | SG-HARN-EXECUTION-065, SG-HARN-EXECUTION-107 | 1 | 0 | 1 |
| `harness_pause_test::pause.mode_breaches` | `test/source/harness_pause_test.cpp:1006` | SG-HARN-EXECUTION-064, SG-HARN-EXECUTION-066 | 1 | 0 | 1 |
| `harness_pause_test::pause.no_pause_pair` | `test/source/harness_pause_test.cpp:938` | SG-HARN-EXECUTION-134 | 1 | 0 | 1 |
| `harness_pause_test::pause.non_pause_reserve` | `test/source/harness_pause_test.cpp:959` | SG-HARN-EXECUTION-106 | 1 | 0 | 1 |
| `harness_pause_test::pause.room_history` | `test/source/harness_pause_test.cpp:952` | SG-HARN-EXECUTION-069 | 1 | 0 | 1 |
| `harness_pause_test::pause.scoped_guard` | `test/source/harness_pause_test.cpp:966` | SG-HARN-EXECUTION-067 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.after_run` | `test/source/harness_percentile_test.cpp:394` | SG-HARN-REPORTING-009 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.chunk_diff` | `test/source/harness_percentile_test.cpp:570` | SG-HARN-REPORTING-002, SG-HARN-REPORTING-002.1 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.chunk_line` | `test/source/harness_percentile_test.cpp:446` | SG-HARN-REPORTING-007 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.context_folds` | `test/source/harness_percentile_test.cpp:925` | SG-HARN-REPORTING-004 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.default_points` | `test/source/harness_percentile_test.cpp:193` | SG-HARN-REPORTING-012, SG-HARN-REPORTING-023 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.endpoint_count` | `test/source/harness_percentile_test.cpp:682` | SG-HARN-EXECUTION-026.1, SG-HARN-EXECUTION-068, SG-HARN-REPORTING-002.2 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.endpoint_samples` | `test/source/harness_percentile_test.cpp:477` | SG-HARN-REPORTING-023.1 | 2 | 0 | 2 |
| `harness_percentile_test::percentile.gapped` | `test/source/harness_percentile_test.cpp:991` | SG-HARN-REPORTING-016 | 2 | 0 | 2 |
| `harness_percentile_test::percentile.holds_chunk` | `test/source/harness_percentile_test.cpp:182` | SG-HARN-REPORTING-013.2 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.merged_contexts` | `test/source/harness_percentile_test.cpp:918` | SG-HARN-REPORTING-014 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.min_samples` | `test/source/harness_percentile_test.cpp:130` | SG-HARN-REPORTING-013.1 | 6 | 0 | 6 |
| `harness_percentile_test::percentile.no_chunk` | `test/source/harness_percentile_test.cpp:147` | SG-HARN-REPORTING-013 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.noalloc` | `test/source/harness_percentile_test.cpp:708` | SG-HARN-REPORTING-008.1 | 3 | 0 | 3 |
| `harness_percentile_test::percentile.output_switch` | `test/source/harness_percentile_test.cpp:458` | SG-HARN-REPORTING-019, SG-HARN-REPORTING-020 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.pause_net` | `test/source/harness_percentile_test.cpp:593` | SG-HARN-REPORTING-015 | 2 | 0 | 2 |
| `harness_percentile_test::percentile.per_column` | `test/source/harness_percentile_test.cpp:368` | SG-HARN-REPORTING-010 | 6 | 0 | 6 |
| `harness_percentile_test::percentile.point_list` | `test/source/harness_percentile_test.cpp:204` | SG-HARN-REPORTING-021, SG-HARN-REPORTING-024, SG-HARN-REPORTING-050 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.points` | `test/source/harness_percentile_test.cpp:558` | SG-HARN-REPORTING-001 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.rank_exact` | `test/source/harness_percentile_test.cpp:165` | SG-HARN-REPORTING-011 | 1 | 0 | 1 |
| `harness_percentile_test::percentile.reservation` | `test/source/harness_percentile_test.cpp:688` | SG-HARN-REPORTING-008 | 1 | 0 | 1 |
| `harness_placement_preset_test::place.distinct_cpus` | `test/source/harness_placement_preset_test.cpp:847` | — | 1 | 0 | 1 |
| `harness_placement_preset_test::topology.compact_preset` | `test/source/harness_placement_preset_test.cpp:737` | SG-HARN-TOPOLOGY-014 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.context_index` | `test/source/harness_placement_preset_test.cpp:711` | SG-HARN-TOPOLOGY-009, SG-HARN-TOPOLOGY-009.1 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.core_preset` | `test/source/harness_placement_preset_test.cpp:701` | SG-HARN-TOPOLOGY-011 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.handle_preset` | `test/source/harness_placement_preset_test.cpp:798` | SG-HARN-TOPOLOGY-015, SG-HARN-TOPOLOGY-015.2, SG-HARN-TOPOLOGY-015.1 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.l3_preset` | `test/source/harness_placement_preset_test.cpp:716` | SG-HARN-TOPOLOGY-012 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.no_cpu_twice` | `test/source/harness_placement_preset_test.cpp:733` | SG-HARN-TOPOLOGY-008.1 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.none_preset` | `test/source/harness_placement_preset_test.cpp:771` | SG-HARN-TOPOLOGY-010, SG-HARN-TOPOLOGY-010.2, SG-HARN-TOPOLOGY-010.1 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.one_cpu_each` | `test/source/harness_placement_preset_test.cpp:697` | SG-HARN-TOPOLOGY-008 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.presets` | `test/source/harness_placement_preset_test.cpp:779` | SG-HARN-TOPOLOGY-007 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.same_cpu_twice` | `test/source/harness_placement_preset_test.cpp:762` | SG-HARN-TOPOLOGY-009.2 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.single_context` | `test/source/harness_placement_preset_test.cpp:747` | SG-HARN-TOPOLOGY-019 | 0 | 0 | 0 |
| `harness_placement_preset_test::topology.smt_preset` | `test/source/harness_placement_preset_test.cpp:725` | SG-HARN-TOPOLOGY-013 | 0 | 0 | 0 |
| `harness_placement_report_test::topology.console_line` | `test/source/harness_placement_report_test.cpp:391` | SG-HARN-TOPOLOGY-020 | 0 | 0 | 0 |
| `harness_placement_report_test::topology.disclosure` | `test/source/harness_placement_report_test.cpp:409` | SG-HARN-TOPOLOGY-021 | 0 | 0 | 0 |
| `harness_placement_report_test::topology.disclosure_smt` | `test/source/harness_placement_report_test.cpp:418` | — | 0 | 0 | 0 |
| `harness_placement_report_test::topology.no_clock` | `test/source/harness_placement_report_test.cpp:399` | — | 1 | 0 | 1 |
| `harness_placement_report_test::topology.no_preset_bytes` | `test/source/harness_placement_report_test.cpp:428` | SG-HARN-TOPOLOGY-005.3, SG-HARN-TOPOLOGY-022 | 0 | 0 | 0 |
| `harness_real_time_test::real.aggregate` | `test/source/harness_real_time_test.cpp:356` | SG-HARN-EXECUTION-056, SG-HARN-EXECUTION-057.2, SG-HARN-EXECUTION-060.1 | 1 | 0 | 1 |
| `harness_real_time_test::real.cpu_walk` | `test/source/harness_real_time_test.cpp:349` | SG-HARN-EXECUTION-056.4, SG-HARN-EXECUTION-056.1, SG-HARN-EXECUTION-057.3 | 1 | 0 | 1 |
| `harness_real_time_test::real.endpoint_fold` | `test/source/harness_real_time_test.cpp:339` | SG-HARN-EXECUTION-056.2 | 1 | 0 | 1 |
| `harness_real_time_test::real.real_walk` | `test/source/harness_real_time_test.cpp:336` | SG-HARN-EXECUTION-020, SG-HARN-EXECUTION-057.1, SG-HARN-EXECUTION-060 | 1 | 0 | 1 |
| `harness_real_time_test::real.scripted_columns` | `test/source/harness_real_time_test.cpp:359` | SG-HARN-EXECUTION-009, SG-HARN-EXECUTION-056.3 | 1 | 0 | 1 |
| `harness_registry_test::registry.duplicate_refused` | `test/source/harness_registry_test.cpp:176` | SG-HARN-EXECUTION-002, SG-HARN-EXECUTION-002.1 | 3 | 0 | 3 |
| `harness_registry_test::registry.fixed_iterations` | `test/source/harness_registry_test.cpp:252` | SG-HARN-EXECUTION-003, SG-HARN-EXECUTION-013 | 1 | 0 | 1 |
| `harness_registry_test::registry.macro_listed` | `test/source/harness_registry_test.cpp:229` | SG-HARN-EXECUTION-001.1 | 1 | 0 | 1 |
| `harness_registry_test::registry.one_registration` | `test/source/harness_registry_test.cpp:235` | SG-HARN-EXECUTION-001, SG-HARN-EXECUTION-002.2 | 1 | 0 | 1 |
| `harness_registry_test::registry.runtime_name` | `test/source/harness_registry_test.cpp:198` | SG-HARN-EXECUTION-001.2 | 2 | 0 | 2 |
| `harness_statistics_test::stats.gap_dropped` | `test/source/harness_statistics_test.cpp:272` | SG-HARN-EXECUTION-025.1 | 2 | 0 | 2 |
| `harness_statistics_test::stats.gap_reported` | `test/source/harness_statistics_test.cpp:288` | SG-HARN-EXECUTION-025 | 1 | 0 | 1 |
| `harness_statistics_test::stats.no_percentile` | `test/source/harness_statistics_test.cpp:242` | SG-HARN-EXECUTION-028 | 1 | 0 | 1 |
| `harness_statistics_test::stats.row_shape` | `test/source/harness_statistics_test.cpp:208` | SG-HARN-EXECUTION-035, SG-HARN-REPORTING-017 | 2 | 0 | 2 |
| `harness_statistics_test::stats.six_fields` | `test/source/harness_statistics_test.cpp:222` | SG-HARN-EXECUTION-027, SG-HARN-EXECUTION-027.2, SG-HARN-EXECUTION-027.1 | 7 | 0 | 7 |
| `harness_template_test::registration.template` | `test/source/harness_template_test.cpp:206` | SG-HARN-REGISTRATION-014, SG-HARN-REGISTRATION-014.1 | 4 | 0 | 4 |
| `harness_threads_test::threads.count_breach` | `test/source/harness_threads_test.cpp:2523` | SG-HARN-EXECUTION-159 | 0 | 1 | 1 |
| `harness_threads_test::threads.custom_runner` | `test/source/harness_threads_test.cpp:2440` | SG-HARN-EXECUTION-156 | 0 | 1 | 1 |
| `harness_threads_test::threads.fold_disclosed` | `test/source/harness_threads_test.cpp:2456` | SG-HARN-EXECUTION-135 | 0 | 1 | 1 |
| `harness_threads_test::threads.index_count` | `test/source/harness_threads_test.cpp:2419` | SG-HARN-EXECUTION-152 | 0 | 1 | 1 |
| `harness_threads_test::threads.merged_row` | `test/source/harness_threads_test.cpp:2435` | SG-HARN-EXECUTION-155 | 0 | 1 | 1 |
| `harness_threads_test::threads.own_plan` | `test/source/harness_threads_test.cpp:2430` | SG-HARN-EXECUTION-153 | 0 | 1 | 1 |
| `harness_threads_test::threads.pause_room` | `test/source/harness_threads_test.cpp:2451` | SG-HARN-EXECUTION-132, SG-HARN-EXECUTION-133 | 0 | 1 | 1 |
| `harness_threads_test::threads.selection` | `test/source/harness_threads_test.cpp:2424` | SG-HARN-EXECUTION-151, SG-HARN-EXECUTION-273 | 0 | 1 | 1 |
| `harness_threads_test::threads.setup_once` | `test/source/harness_threads_test.cpp:2445` | SG-HARN-EXECUTION-158 | 0 | 1 | 1 |
| `harness_throughput_test::throughput.bases` | `test/source/harness_throughput_test.cpp:582` | SG-HARN-EXECUTION-090 | 1 | 0 | 1 |
| `harness_throughput_test::throughput.name_conflict` | `test/source/harness_throughput_test.cpp:603` | SG-HARN-EXECUTION-089 | 1 | 0 | 1 |
| `harness_throughput_test::throughput.primary_modes` | `test/source/harness_throughput_test.cpp:589` | SG-HARN-EXECUTION-091 | 1 | 0 | 1 |
| `harness_time_unit_test::unit.captured_default` | `test/source/harness_time_unit_test.cpp:456` | SG-HARN-EXECUTION-108, SG-HARN-EXECUTION-071.1 | 1 | 0 | 1 |
| `harness_time_unit_test::unit.handle_scale` | `test/source/harness_time_unit_test.cpp:439` | SG-HARN-EXECUTION-070, SG-HARN-EXECUTION-124, SG-HARN-EXECUTION-070.1 | 1 | 0 | 1 |
| `harness_time_unit_test::unit.library_default` | `test/source/harness_time_unit_test.cpp:449` | — | 1 | 0 | 1 |
| `harness_time_unit_test::unit.out_of_range` | `test/source/harness_time_unit_test.cpp:470` | — | 1 | 0 | 1 |
| `harness_time_unit_test::unit.test_hook` | `test/source/harness_time_unit_test.cpp:463` | SG-HARN-EXECUTION-071 | 1 | 0 | 1 |
| `harness_topdown_option_test::tdopt.bad_level` | `test/source/harness_topdown_option_test.cpp:392` | SG-HARN-EXECUTION-434 | 0 | 0 | 0 |
| `harness_topology_test::topology.host_read` | `test/source/harness_topology_test.cpp:546` | SG-HARN-TOPOLOGY-001 | 0 | 0 | 0 |
| `harness_topology_test::topology.hwloc_read` | `test/source/harness_topology_test.cpp:552` | SG-HARN-TOPOLOGY-004 | 0 | 0 | 0 |
| `harness_topology_test::topology.install_call` | `test/source/harness_topology_test.cpp:584` | SG-HARN-TOPOLOGY-006.1 | 0 | 0 | 0 |
| `harness_topology_test::topology.layout_record` | `test/source/harness_topology_test.cpp:549` | SG-HARN-TOPOLOGY-003 | 0 | 0 | 0 |
| `harness_topology_test::topology.listing` | `test/source/harness_topology_test.cpp:605` | SG-HARN-TOPOLOGY-036 | 0 | 0 | 0 |
| `harness_topology_test::topology.load_refusal` | `test/source/harness_topology_test.cpp:612` | — | 0 | 0 | 0 |
| `harness_topology_test::topology.mask_bound` | `test/source/harness_topology_test.cpp:592` | SG-HARN-TOPOLOGY-005.1 | 0 | 0 | 0 |
| `harness_topology_test::topology.mask_narrowed` | `test/source/harness_topology_test.cpp:565` | SG-HARN-TOPOLOGY-005 | 0 | 0 | 0 |
| `harness_topology_test::topology.online_fallback` | `test/source/harness_topology_test.cpp:626` | SG-HUNT-CORE-101 | 0 | 0 | 0 |
| `harness_topology_test::topology.read_once` | `test/source/harness_topology_test.cpp:619` | SG-HARN-TOPOLOGY-002, SG-HARN-TOPOLOGY-002.1 | 0 | 0 | 0 |
| `harness_topology_test::topology.synthetic` | `test/source/harness_topology_test.cpp:581` | SG-HARN-TOPOLOGY-006, SG-HARN-TOPOLOGY-006.2 | 0 | 0 | 0 |
| `views_test::views.column_selector` | `test/source/views_test.cpp:344` | SG-HARN-REPORTING-207, SG-HARN-REPORTING-209 | 18 | 0 | 18 |
| `views_test::views.histogram_bars` | `test/source/views_test.cpp:573` | SG-HARN-REPORTING-210 | 1 | 0 | 1 |
| `views_test::views.histogram_sample` | `test/source/views_test.cpp:610` | SG-HARN-REPORTING-211 | 1 | 0 | 1 |
| `views_test::views.not_available` | `test/source/views_test.cpp:604` | SG-HARN-REPORTING-208, SG-HARN-REPORTING-219 | 1 | 0 | 1 |
| `views_test::views.page_absent` | `test/source/views_test.cpp:1037` | SG-HARN-REPORTING-215, SG-HARN-REPORTING-218 | 1 | 0 | 1 |
| `views_test::views.page_identity` | `test/source/views_test.cpp:993` | SG-HARN-REPORTING-214 | 1 | 0 | 1 |
| `views_test::views.plot_empty` | `test/source/views_test.cpp:783` | SG-HARN-REPORTING-213 | 4 | 0 | 4 |
| `views_test::views.plot_order` | `test/source/views_test.cpp:705` | SG-HARN-REPORTING-212 | 1 | 0 | 1 |
| `views_test::views.schema_version` | `test/source/views_test.cpp:999` | SG-HARN-REPORTING-206 | 1 | 0 | 1 |
| `views_test::views.text_figures` | `test/source/views_test.cpp:845` | SG-HARN-REPORTING-216 | 8 | 0 | 8 |

## Appendix A: tail checks outside every scope

Each row follows the closing brace of the named case in the same parent block. Of the 223 rows, 137 assert another record and 86 assert a fixture fact; 0 cite the closing case's own record criterion and 0 name an undecided record. The 34 former supported tail checks are a subset of these rows: 29 assert another record and 5 assert a fixture fact.

| Case | File:line | Check | Reason |
| --- | --- | --- | --- |
| `counters_clock_push_test::clock.fast_path_no_syscall` | `test/source/counters_clock_push_test.cpp:322` | `check(tsc->avail == Availability::COUNTABLE, "the raw tsc entry is countable (FR-002)");` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-052 and SG-CNT-COLLECTION-052.1, decided by counters_tsc_test. Deciding case for the observed record: SG-CNT-COLLECTION-052 (case:counters_tsc_test::tsc.entry_countable); SG-CNT-COLLECTION-052.1 (case:counters_tsc_test::tsc.unit_none). |
| `counters_clock_push_test::clock.fast_path_no_syscall` | `test/source/counters_clock_push_test.cpp:324` | `check(tsc->unit == Unit::NONE, "the raw tsc entry carries a count, not a duration (FR-002)");` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-052 and SG-CNT-COLLECTION-052.1, decided by counters_tsc_test. Deciding case for the observed record: SG-CNT-COLLECTION-052 (case:counters_tsc_test::tsc.entry_countable); SG-CNT-COLLECTION-052.1 (case:counters_tsc_test::tsc.unit_none). |
| `counters_clock_push_test::clock.machine_root` | `test/source/counters_clock_push_test.cpp:355` | `check(entry->avail == Availability::COUNTABLE, "clock leaf is countable");` | Reason: fixture fact. availability fact; no record criterion names it. |
| `counters_clock_push_test::clock.machine_root` | `test/source/counters_clock_push_test.cpp:356` | `check(entry->mode == ReadMode::SYSCALL, "clock leaf reports the syscall read mode");` | Reason: fixture fact. read-mode fact; no record criterion names it. |
| `counters_clock_push_test::clock.machine_root` | `test/source/counters_clock_push_test.cpp:358` | `check(!entry->description.empty(), "clock leaf is described");` | Reason: fixture fact. description fact; no record criterion names it. |
| `counters_clock_push_test::clock.tsc_no_frequency` | `test/source/counters_clock_push_test.cpp:333` | `check(contains(tsc->description, "raw"), "the tsc description states that the count is raw (FR-002)");` | Reason: fixture fact. The remaining check asserts a description fact. No record criterion names it. |
| `counters_clock_raw_test::clock.monotonic_samples` | `test/source/counters_clock_raw_test.cpp:227` | `check(smallestStep > 0, "at least one of ten million reads advanced the clock (FR-008)");` | Reason: fixture fact. advance fact; the record names only the decrease count. |
| `counters_clock_raw_test::clock.monotonic_samples` | `test/source/counters_clock_raw_test.cpp:237` | `check(smallestStep >= resolutionBound, "no sample-to-sample step is finer than the resolution the platform " "reports for this clock (FR-008)");` | Reason: fixture fact. resolution fact; the record names only the decrease count. |
| `counters_clock_raw_test::clock.published_every_build` | `test/source/counters_clock_raw_test.cpp:468` | `check(raw->name() == "monotonic_raw", "the leaf names itself (FR-001)");` | Reason: fixture fact. The remaining check asserts the leaf name, a fixture fact. |
| `counters_core_test::core.catalog_fields` | `test/source/counters_core_test.cpp:338` | `check(found->frequencyHz == 0 && !found->scaled, "a counter declaring neither calibration nor a scaled tick source " "discloses frequency 0 and unscaled (FR-...` | Reason: another record. The remaining check asserts SG-CNT-COLLECTION-061, decided by counters_clock_push_test. Deciding case for the observed record: SG-CNT-COLLECTION-061 (case:counters_clock_push_test::clock.tsc_no_frequency). |
| `counters_core_test::core.outside_unit_unmapped` | `test/source/counters_core_test.cpp:359` | `check(mapped.error().message == "unit value outside the closed enumeration", "the defensive close names the closed enumeration");` | Reason: fixture fact. The remaining checks assert the error text, the empty suggestion list, and the unitName fallback. No record criterion names them. |
| `counters_core_test::core.outside_unit_unmapped` | `test/source/counters_core_test.cpp:361` | `check(mapped.error().suggestions.empty(), "the defensive close carries no suggestion");` | Reason: fixture fact. The remaining checks assert the error text, the empty suggestion list, and the unitName fallback. No record criterion names them. |
| `counters_core_test::core.outside_unit_unmapped` | `test/source/counters_core_test.cpp:363` | `check(unitName(outside) == "unknown", "a unit value outside the enumeration has no canonical name");` | Reason: fixture fact. The remaining checks assert the error text, the empty suggestion list, and the unitName fallback. No record criterion names them. |
| `counters_fake_test::fake.compile_zero_reads` | `test/source/counters_fake_test.cpp:505` | `check(moveCompiled.has_value(), "the move-case plan compiles (FR-031)");` | Reason: another record. The remaining checks assert the plan compile and fold records, decided by other fake-provider cases. |
| `counters_fake_test::fake.fold_zero_reads` | `test/source/counters_fake_test.cpp:619` | `check(second.has_value(), "multiple plans over one system (FR-031)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_fake_test::fake.permission_state` | `test/source/counters_fake_test.cpp:411` | `check(!missing.has_value(), "unknown path rejected (FR-008)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_fake_test::fake.permission_state` | `test/source/counters_fake_test.cpp:412` | `check(std::ranges::find(missing.error().suggestions, "package-1") != missing.error().suggestions.end(), "near-miss path suggestion offered (FR-008)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_fake_test::fake.scope_matches_recorder` | `test/source/counters_fake_test.cpp:550` | `check(sameDouble(metric.runningRatio, 1.0) && !metric.scaled, "disclosure defaults: unscaled, full ratio");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_group_probe_test::probe.event_data` | `test/source/counters_group_probe_test.cpp:452` | `check(record.excludeHv == 1, "the attribute excludes the hypervisor from the count (FR-013)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_group_probe_test::probe.thread_binding` | `test/source/counters_group_probe_test.cpp:478` | `check(record.readFormat == (PERF_FORMAT_TOTAL_TIME_ENABLED \| PERF_FORMAT_TOTAL_TIME_RUNNING), "the read format asks for the pair F-3 settles a size with (FR...` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_limit_fill_test::probe.own_type_and_words` | `test/source/counters_limit_fill_test.cpp:266` | `check(gGroupMemberOpens > 0, "a search opens group members (FR-012)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_limit_fill_test::probe.own_type_and_words` | `test/source/counters_limit_fill_test.cpp:267` | `check(gOpenedFds.size() == gClosedFds.size(), "every descriptor the search opened is closed (FR-019)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_limit_fill_test::probe.own_type_and_words` | `test/source/counters_limit_fill_test.cpp:277` | `check(again.count.value_or(0U) == 6U, "the settled answer survives the second pass (FR-022)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2135` | `check(!scopeReaches("uncore_arb", "iMC"), "a row scoped to one uncore class reaches no other (FR-019)");` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-157, decided by pmu.uncore_instances. Deciding case for the observed record: SG-CNT-COLLECTION-157 (case:counters_linux_pmu_seam_test::pmu.uncore_instances). |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2144` | `check(scopeReaches("uncore_imc_0", "iMC") && scopeReaches("uncore_arb_3", "ARB"), "a suffixed uncore device is reached by the unit naming its class " "(FR-01...` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-157, decided by pmu.uncore_instances. Deciding case for the observed record: SG-CNT-COLLECTION-157 (case:counters_linux_pmu_seam_test::pmu.uncore_instances). |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2148` | `check(scopeReaches("uncore_imc_a", "imc_a"), "a trailing letter is part of the class name, so the device " "reaches that unit");` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-157, decided by pmu.uncore_instances. Deciding case for the observed record: SG-CNT-COLLECTION-157 (case:counters_linux_pmu_seam_test::pmu.uncore_instances). |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2151` | `check(scopeReaches("uncore_imc_", "imc_"), "a trailing underscore is part of the class name");` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-157, decided by pmu.uncore_instances. Deciding case for the observed record: SG-CNT-COLLECTION-157 (case:counters_linux_pmu_seam_test::pmu.uncore_instances). |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2153` | `check(scopeReaches("uncore_imc_0", "iMC") && scopeReaches("uncore_imc_1", "iMC"), "every numbered instance of one class is reached by the one unit " "naming ...` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-157, decided by pmu.uncore_instances. Deciding case for the observed record: SG-CNT-COLLECTION-157 (case:counters_linux_pmu_seam_test::pmu.uncore_instances). |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2157` | `check(!scopeReaches("uncore_imc_0-1", "iMC"), "a suffix that is not a run of digits is not an instance suffix " "(FR-014)");` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-157, decided by pmu.uncore_instances. Deciding case for the observed record: SG-CNT-COLLECTION-157 (case:counters_linux_pmu_seam_test::pmu.uncore_instances). |
| `counters_linux_pmu_seam_test::pmu.core_excludes_uncore` | `test/source/counters_linux_pmu_seam_test.cpp:2160` | `check(!scopeReaches("uncore_imc_0", "ARB") && !scopeReaches("uncore_arb_3", "iMC"), "a suffixed device is reached by the unit naming its own class alone, " "...` | Reason: another record. The remaining checks assert SG-CNT-COLLECTION-157, decided by pmu.uncore_instances. Deciding case for the observed record: SG-CNT-COLLECTION-157 (case:counters_linux_pmu_seam_test::pmu.uncore_instances). |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3009` | `check(lower != nullptr && fieldsOf(*lower) == "event=1,umask=4", "the lowercase mask spelling maps to the umask field");` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3012` | `check(full != nullptr && full->description == "full prose" && full->unit == "iMC", "the description precedence starts at Description");` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3016` | `check(brief != nullptr && brief->description == "public prose", "the description precedence falls through to PublicDescription");` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3019` | `check(bare != nullptr && bare->description.empty() && bare->unit.empty(), "a row carrying no unit scope reads as the core scope, which is what " "reaches a c...` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3024` | `check(descNumber != nullptr && descNumber->description == "brief prose", "a non-string description candidate falls through to the next");` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3027` | `check(unitNumber != nullptr && unitNumber->unit.empty(), "a non-string unit leaves the default unit in place");` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3030` | `check(unitMissing != nullptr && unitMissing->unit.empty(), "a null unit leaves the default unit in place");` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.encoding_keys` | `test/source/counters_linux_pmu_seam_test.cpp:3033` | `check(briefNumber != nullptr && briefNumber->description.empty(), "a row whose every description candidate is non-string has none");` | Reason: another record. The remaining checks assert the description and unit precedence records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.fast_window_only_fast` | `test/source/counters_linux_pmu_seam_test.cpp:3873` | `check(state.devices.back().entries.front().avail == Availability::COUNTABLE, "the refused device stays countable. The open records no gap");` | Reason: fixture fact. availability of the refused device; other fact. |
| `counters_linux_pmu_seam_test::pmu.metric_formula_row` | `test/source/counters_linux_pmu_seam_test.cpp:3062` | `check(findRow(table, "77*77") == nullptr, "a row whose event name and metric name are both no string is " "passed by (FR-001)");` | Reason: another record. The remaining checks assert the table parse records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.metric_formula_row` | `test/source/counters_linux_pmu_seam_test.cpp:3071` | `check(table.size() == before, "a file that does not parse contributes no entry");` | Reason: another record. The remaining checks assert the table parse records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.metric_formula_row` | `test/source/counters_linux_pmu_seam_test.cpp:3075` | `check(table.size() == before, "a file that is neither an array nor an object contributes no entry");` | Reason: another record. The remaining checks assert the table parse records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.metric_formula_row` | `test/source/counters_linux_pmu_seam_test.cpp:3081` | `check(absent.empty(), "a file that cannot be read contributes no entry");` | Reason: another record. The remaining checks assert the table parse records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.moving_sequence_zeroes` | `test/source/counters_linux_pmu_seam_test.cpp:733` | `check(sg::counters::detail::fastDecode( 7, 7, 1, 1, 0x10, -16, kRnpmcCounterWidth, value) == FastReadVerdict::OK && value == 0, "a negative kernel offset sub...` | Reason: another record. The remaining checks assert the fast-decode offset and mask records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.moving_sequence_zeroes` | `test/source/counters_linux_pmu_seam_test.cpp:738` | `check(sg::counters::detail::fastDecode( 7, 7, 1, 1, 0x10, 16, kRnpmcCounterWidth, value) == FastReadVerdict::OK && value == 0x20, "a positive kernel offset a...` | Reason: another record. The remaining checks assert the fast-decode offset and mask records, decided by other PMU cases. |
| `counters_linux_pmu_seam_test::pmu.moving_sequence_zeroes` | `test/source/counters_linux_pmu_seam_test.cpp:743` | `check(sg::counters::detail::fastDecode(7, 7, 1, 1, 0x1234, 0, 8, value) == FastReadVerdict::OK && value == 0x34, "the value is masked to the counter width th...` | Reason: another record. The remaining checks assert the fast-decode offset and mask records, decided by other PMU cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:338` | `check(refusalOf("a b") == MetricRefusal::MALFORMED, "text after a complete expression refuses (FR-007)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:340` | `check(reasonOf("a b").find("trailing text") != std::string::npos, "the trailing-text reason says what was left over (FR-021)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:342` | `check(refusalOf("max(a b)") == MetricRefusal::MALFORMED, "arguments with no comma between them refuse (FR-004)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:344` | `check(reasonOf("max(a b)").find("expected ',' or ')'") != std::string::npos, "the argument-list reason names the separator it wanted (FR-021)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:346` | `check(refusalOf("max(a +)") == MetricRefusal::MALFORMED, "a malformed argument refuses the call (FR-004, FR-007)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:348` | `check(refusalOf("has_event(a, b)") == MetricRefusal::MALFORMED, "a helper given two references refuses (FR-004)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:350` | `check(reasonOf("has_event(a, b)").find("takes one argument") != std::string::npos, "the helper reason names the arity it holds (FR-021)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:353` | `check(refusalOf("(a +") == MetricRefusal::MALFORMED, "a parenthesised term that fails refuses (FR-007)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:355` | `check(refusalOf("-(a +") == MetricRefusal::MALFORMED, "a negation of a failing term refuses (FR-007)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:357` | `check(refusalOf("#foo@bar") == MetricRefusal::MALFORMED, "a constant whose at-form never closes refuses (FR-006)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:359` | `check(reasonOf("#foo@bar").find("unterminated") != std::string::npos, "the at-form reason says the marker never closed (FR-021)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:361` | `check(refusalOf("#") == MetricRefusal::MALFORMED, "a constant marker with no name refuses (FR-006)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:363` | `check(refusalOf("1e") == MetricRefusal::MALFORMED, "an exponent with no digits refuses (FR-006)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:365` | `check(refusalOf("a if b > c else +") == MetricRefusal::MALFORMED, "a malformed else arm refuses the conditional (FR-005)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.reason_names_construct` | `test/source/counters_metric_formula_test.cpp:367` | `check(refusalOf("a if (b if 1 > 0 else c) > 1 else d") == MetricRefusal::UNSUPPORTED, "a conditional inside the test of a conditional refuses (FR-005)");` | Reason: another record. The remaining checks assert the other malformed-form refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.refused_row_keeps_others` | `test/source/counters_metric_formula_test.cpp:472` | `check(!table.rows[0].parsed && table.rows[0].refusal == MetricRefusal::MALFORMED, "the first row carries its parse refusal (FR-007)");` | Reason: another record. The remaining checks assert the per-row refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.refused_row_keeps_others` | `test/source/counters_metric_formula_test.cpp:475` | `check(!table.rows[1].parsed && table.rows[1].refusal == MetricRefusal::NESTED, "the second row carries its own refusal, not the first's (FR-007)");` | Reason: another record. The remaining checks assert the per-row refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.refused_row_keeps_others` | `test/source/counters_metric_formula_test.cpp:477` | `check(!table.rows[2].parsed && table.rows[2].refusal == MetricRefusal::UNSUPPORTED, "the third row carries its own refusal (FR-007)");` | Reason: another record. The remaining checks assert the per-row refusal records, decided by other formula cases. |
| `counters_metric_formula_test::metrics.refused_row_keeps_others` | `test/source/counters_metric_formula_test.cpp:482` | `check(settled.has_value(), "a row after three refusals still resolves (FR-007)");` | Reason: another record. The remaining checks assert the per-row refusal records, decided by other formula cases. |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:329` | `check(sameDouble(foldValue(eventsOf(guardRight)), sg::test::kCyclesDelta), "a guard's literal may sit on the helper's right (FR-004)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:332` | `check(sameDouble(foldValue(eventsOf(guardLeftDim)), sg::test::kCyclesDelta), "a guard's literal may sit on the helper's left (FR-004)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:334` | `check(guardLeftDim.events == 1 && guardLeftDim.time == 0, "a left guard takes its sibling's dimension too (FR-004, FR-010)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:337` | `check(blockedPair.published, "a blocked leaf rides a pairing and the row still publishes " "(FR-011, FR-022)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:341` | `check(guardLeft.published, "a parenthesized conditional rides an addition's left (FR-005)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:344` | `check(guardRight2.published, "a parenthesized conditional rides an addition's right (FR-005)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.has_event_settled` | `test/source/counters_metric_lookup_test.cpp:349` | `check(sameDouble(foldValue(coreOf(bandwidth)), foldValue(handRate)), "a row whose leaf carries the time exponent folds as the same " "hand-composed rate does...` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.host_table_once` | `test/source/counters_metric_lookup_test.cpp:474` | `check( resolvedMetricTable(sg::counters::detail::metricHostCurrent()).rows.size() == listed.size(), "the shared table holds the resolved rows (FR-021)");` | Reason: fixture fact. The remaining check asserts the shared-table record SG-CNT-METRICS-019. Deciding case for the observed record: SG-CNT-METRICS-019 (case:counters_metric_lookup_test::metrics.directory_parse_once). |
| `counters_metric_lookup_test::metrics.miss_reason` | `test/source/counters_metric_lookup_test.cpp:452` | `check(!empty.has_value(), "a host that selected no event table has no metric to name (FR-017)");` | Reason: another record. The remaining check asserts SG-CNT-METRICS-017, decided by metrics.no_table_reason. Deciding case for the observed record: SG-CNT-METRICS-017 (case:counters_metric_lookup_test::metrics.no_table_reason). |
| `counters_metric_lookup_test::metrics.no_table_no_listing` | `test/source/counters_metric_lookup_test.cpp:765` | `check(currentLines.size() == currentRows.size(), "the catalog lines mirror the metric rows of this host (FR-021)");` | Reason: another record. The remaining checks assert the metric listing and lookup records decided by counters_metric_lookup_test and counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.no_table_reason` | `test/source/counters_metric_lookup_test.cpp:747` | `check( sg::counters::detail::metricRowsOnHost(sg::test::noMetricHost()).empty(), "a host that named no directory lists no metric row (FR-017)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:254` | `check(sameDouble(foldValue(eventsOf(operand)), sg::test::kCyclesDelta), "a helper settled to one scales its operand spine (FR-004)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:257` | `check(sameDouble(foldValue(productOf(product)), sg::test::kCyclesDelta * sg::test::kInstructionsDelta), "a product of two leaves folds on both operands (FR-0...` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:261` | `check(sameDouble(foldValue(eventsOf(paren)), sg::test::kCyclesDelta), "a settled conditional in a parenthesized arm walks as its taken " "literal (FR-005)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:265` | `check(sameDouble(foldValue(eventsOf(guard)), sg::test::kInstructionsDelta), "a guarded division of a counted left keeps the counted dimension " "(FR-008)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:269` | `check(sameDouble(foldValue(eventsOf(hex)), 2.0 * sg::test::kCyclesDelta), "a hexadecimal literal loads like its decimal spelling (FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:272` | `check(sameDouble(foldValue(eventsOf(escaped)), sg::test::kCyclesDelta), "an escaped name in a bare reference decodes to the row it names " "(FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:276` | `check(sameDouble(foldValue(eventsOf(hexUpper)), 2.0 * sg::test::kCyclesDelta), "an uppercase hexadecimal prefix loads like the lowercase one " "(FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:280` | `check(sameDouble(foldValue(eventsOf(expPos)), 100.0 * sg::test::kCyclesDelta), "an exponent carrying its sign loads like its product (FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:283` | `check(sameDouble(foldValue(eventsOf(expNeg)), sg::test::kCyclesDelta / 100.0), "a negative exponent divides by its power (FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:286` | `check( sameDouble(foldValue(eventsOf(expUpper)), 100.0 * sg::test::kCyclesDelta), "the exponent letter may stand uppercase (FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:290` | `check(sameDouble(foldValue(eventsOf(expSignUpper)), 100.0 * sg::test::kCyclesDelta), "an uppercase exponent letter carries its sign too (FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:294` | `check(sameDouble(foldValue(eventsOf(bothCond)), 6.0 * sg::test::kCyclesDelta), "a conditional rides the right operand's seat of a pairing " "(FR-005, FR-010)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:299` | `check( sameDouble(foldValue(eventsOf(thirdCond)), 4.0 * sg::test::kCyclesDelta), "a conditional nests in its own else-branch (FR-005)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:303` | `check(sameDouble(foldValue(eventsOf(minLeft)), 2.0), "a guard's literal may sit on the helper's left (FR-004)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:306` | `check(scaled.unit == "4Bytes", "the row keeps the scale unit it spells (FR-020)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:309` | `check(sameDouble(foldValue(eventsOf(eventBlocked)), sg::test::kCyclesDelta), "a leaf the host will not count answers has_event false (FR-011)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:312` | `check(sameDouble(foldValue(eventsOf(devCore)), sg::test::kCyclesDelta), "a device token seats the reference on its object (FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.scale_unit_text` | `test/source/counters_metric_lookup_test.cpp:315` | `check(sameDouble(foldValue(eventsOf(devCpu)), sg::test::kCyclesDelta), "the cpu token reaches the same counted leaves (FR-003)");` | Reason: another record. The remaining checks assert the metric grammar records SG-CNT-METRICS-003, SG-CNT-METRICS-005 and SG-CNT-METRICS-006, decided by counters_metric_formula_test. Deciding case for the observed record: SG-CNT-METRICS-003 (case:counters_metric_formula_test::metrics.grammar_forms); SG-CNT-METRICS-005 (case:counters_metric_formula_test::metrics.conditional_form); SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:518` | `check(refused("bad_divide").refusal == MetricRefusal::UNSUPPORTED, "a formula that divides by zero refuses (FR-012)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:520` | `check(refused("bad_modifier").refusal == MetricRefusal::UNSUPPORTED, "a modifier the catalog entry does not carry refuses (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:522` | `check(refused("bare_cmp").refusal == MetricRefusal::MALFORMED, "a comparison outside a conditional strands text the root refuses " "malformed (FR-002, FR-005...` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:525` | `check(refused("bad_test_close").refusal == MetricRefusal::MALFORMED, "a test that fails its nested parse refuses malformed (FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:527` | `check(refused("bad_test_star").refusal == MetricRefusal::MALFORMED, "a comparison whose right operand fails its parse refuses malformed " "(FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:530` | `check( refused("unterminated").refusal == MetricRefusal::UNSUPPORTED, "a character the grammar does not seat refuses unsupported " "(FR-005)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:533` | `check(refused("bad_arity").refusal == MetricRefusal::MALFORMED, "a helper called with two arguments refuses malformed (FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:536` | `check(refused("dotted_ref").refusal == MetricRefusal::UNRESOLVED, "a dot joins a reference's characters (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:538` | `check(refused("dashed_ref").refusal == MetricRefusal::UNRESOLVED, "a dash joins a reference's characters (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:540` | `check(refused("underscore_ref").refusal == MetricRefusal::UNRESOLVED, "an identifier may open on an underscore (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:542` | `check(refused("dangling").refusal == MetricRefusal::UNSUPPORTED, "an escape at the text's end strands the scan (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:544` | `check(refused("colon_tail").refusal == MetricRefusal::UNSUPPORTED, "a colon without a privilege word after it refuses (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:546` | `check(refused("colon_slash").refusal == MetricRefusal::UNSUPPORTED, "a colon before a non-word character refuses (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:548` | `check(refused("hex_mid").refusal == MetricRefusal::DIMENSION, "a hexadecimal digit run hands the next character back (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:550` | `check(refused("empty_call").refusal == MetricRefusal::MALFORMED, "a helper call that closes empty refuses malformed (FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:552` | `check(refused("time_mix").refusal == MetricRefusal::DIMENSION, "a duration term does not add into a counted one (FR-006, FR-010)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:554` | `check(refused("tight_dash").refusal == MetricRefusal::DIMENSION, "a digit hands the dash back mid-token and the difference reads " "(FR-003, FR-010)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:557` | `check(refused("plus_mid").refusal == MetricRefusal::DIMENSION, "a plus after an exponent's digits reads and the sum refuses " "(FR-003, FR-010)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:560` | `check(refused("time_stack").refusal == MetricRefusal::DIMENSION, "a squared duration does not add into a plain one (FR-006, FR-010)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:562` | `check(refused("nest_deep").refusal == MetricRefusal::NESTED, "a helper under a guard inside a guard refuses nested (FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:564` | `check(refused("test_add_plain").refusal == MetricRefusal::DIMENSION, "a sum as the test composes no pair and refuses (FR-005, FR-010)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:568` | `check(refused("trailing_escape").refusal == MetricRefusal::UNSUPPORTED, "an escape with no partner at the text's edge refuses (FR-003)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:570` | `check(refused("test_cond").refusal == MetricRefusal::UNSUPPORTED, "a conditional inside a test without a comparison refuses " "(FR-005)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:572` | `check(refused("guard_left_cmp").refusal == MetricRefusal::UNSUPPORTED, "a conditional on a comparison's left refuses (FR-005)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:574` | `check(refused("guard_right_cmp").refusal == MetricRefusal::UNSUPPORTED, "a conditional on a comparison's right refuses (FR-005)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:576` | `check(refused("guard_left_deep").refusal == MetricRefusal::UNSUPPORTED, "a conditional under a sum on a comparison's left refuses (FR-005)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:578` | `check(refused("guard_right_deep").refusal == MetricRefusal::UNSUPPORTED, "a conditional under a sum on a comparison's right refuses (FR-005)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:580` | `check(refused("nested_arg").refusal == MetricRefusal::NESTED, "a helper inside a guard's argument refuses nested (FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:582` | `check(refused("nest_left").refusal == MetricRefusal::NESTED, "a helper under an arithmetic argument refuses nested (FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:584` | `check(refused("nest_right").refusal == MetricRefusal::NESTED, "a helper two guards deep refuses nested (FR-002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:586` | `check( refused("nest_add_right").refusal == MetricRefusal::NESTED, "a helper on a sum's right seat under a guard refuses nested " "(FR-" "002)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:591` | `check( nofact.refusal == MetricRefusal::UNKNOWN_CONSTANT, "a settled test whose right constant this host lacks refuses " "(FR-" "006)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:595` | `check(resolved("test_source").published, "a source_count test settles on the table's own rows (FR-004)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:599` | `check(memory.objectPath == sg::test::kMemoryObject, "a row of the memory class resolves against that class's object " "(FR-013, FR-014)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:604` | `check(sameDouble(foldValue(coreOf(present)), sg::test::kCyclesDelta), "the then arm answers a predicate the host satisfies (FR-004)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:607` | `check(sameDouble(foldValue(coreOf(absent)), sg::test::kRefCyclesDelta), "the else arm answers a predicate the host fails (FR-004)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:610` | `check(sameDouble(foldValue(coreOf(sources)), sg::test::kCyclesDelta), "source_count counts the directory's own rows (FR-004)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:613` | `check(sameDouble(foldValue(coreOf(floors)), sg::test::kRefCyclesDelta), "the min of three rows folds to the least (FR-004)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:617` | `check(sameDouble(foldValue(coreOf(ratio)), foldValue(handRatio)), "d_ratio's guard never fires against a running counter (FR-004)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:620` | `check(resolved("smt_row").published, "the conditional pair resolves on the side the host fact answers " "(FR-005)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.terms_do_not_compose` | `test/source/counters_metric_lookup_test.cpp:623` | `check(resolved("core_row").published, "a literal constant inside a formula resolves (FR-006)");` | Reason: another record. The remaining checks assert the metric refusal records decided by counters_metric_formula_test. |
| `counters_metric_lookup_test::metrics.unknown_scale_refused` | `test/source/counters_metric_lookup_test.cpp:496` | `check(refused("bad_pmem").refusal == MetricRefusal::UNKNOWN_CONSTANT, "a constant with no reader refuses (FR-006)");` | Reason: fixture fact. The remaining check asserts the constant-refusal record SG-CNT-METRICS-006. Deciding case for the observed record: SG-CNT-METRICS-006 (case:counters_metric_formula_test::metrics.host_constant). |
| `counters_metric_trees_test::fact.core_wide` | `test/source/counters_metric_trees_test.cpp:550` | `check(::waitpid(child, &status, 0) == child, "the priority child is waited for");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_metric_trees_test::fact.core_wide` | `test/source/counters_metric_trees_test.cpp:552` | `check(WIFEXITED(status) && WEXITSTATUS(status) == 0, "the priority child saw the tree keep priority (FR-054)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_objects_test::objects.alias_canonical_path` | `test/source/counters_objects_test.cpp:294` | `check(!missing.has_value(), "an unknown counter name is refused (FR-008)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_objects_test::objects.catalog_attachment` | `test/source/counters_objects_test.cpp:261` | `check(cycles != entries.end() && !cycles->description.empty() && cycles->avail == Availability::COUNTABLE, "the cycles entry carries description and state (F...` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_objects_test::objects.leaf_reads_one_action` | `test/source/counters_objects_test.cpp:407` | `check(sameDouble(m.value, 0.002), "imc bytes over monotonic folds to 4000 / 2000000 (scenario 4)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_objects_test::objects.provenance_path` | `test/source/counters_objects_test.cpp:328` | `check(provenance->count == 2 && provenance->points[0] == 400 && provenance->points[1] == 1000, "the provenance line carries the raw scripted column (FR-020)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_objects_test::objects.provenance_path` | `test/source/counters_objects_test.cpp:331` | `check(sameDouble(misses.fold(rec.view()).value, 600.0), "the same window folds 1000 - 400 to 600 (FR-018)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_objects_test::objects.undeclared_alias` | `test/source/counters_objects_test.cpp:243` | `check(pkg1.children().size() == 2, "package-1 has two core children");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_objects_test::objects.undeclared_alias` | `test/source/counters_objects_test.cpp:246` | `check(core3.kind() == "core", "core kind (FR-001)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_pmu_window_test::pmu.enabled_running_leaves` | `test/source/counters_pmu_window_test.cpp:260` | `check(cells[6] == static_cast<std::uint64_t>(Availability::COUNTABLE), "the disclosure column names a countable action");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_provider_ext_test::provider.catalog_state` | `test/source/counters_provider_ext_test.cpp:194` | `check(sleeps != nullptr && sleeps->avail == Availability::ABSENT && !sleeps->description.empty(), "sleeps is described but not countable (scenario 1)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_provider_ext_test::provider.refusal_names_state` | `test/source/counters_provider_ext_test.cpp:363` | `check(!honks.has_value(), "a request for the wrong dimension resolves to nothing (FR-015)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_provider_ext_test::provider.refusal_names_state` | `test/source/counters_provider_ext_test.cpp:365` | `check(honks.error().message.find("honks") != std::string::npos && honks.error().message.find("events^1") != std::string::npos, "the resolution error names th...` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_provider_ext_test::provider.refusal_names_state` | `test/source/counters_provider_ext_test.cpp:374` | `check(!both.has_value(), "a request matching only the time exponent resolves to nothing");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_provider_ext_test::provider.refusal_names_state` | `test/source/counters_provider_ext_test.cpp:376` | `check(both.error().message.find("events^0") != std::string::npos, "the resolution error names the event exponent that did not match");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_recorder_test::recorder.capacity_columns` | `test/source/counters_recorder_test.cpp:136` | `check(cycles.has_value() && instructions.has_value(), "the full recorder exposes both retained columns (FR-020)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_recorder_test::recorder.dropped_count` | `test/source/counters_recorder_test.cpp:188` | `check(sameDouble(whole.value, 5.25), "the wrapped fold reads the retained window: 2100/400 (FR-028)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:425` | `check(startPointGap.availability == gap, "a window whose start point is the gap discloses the gap (FR-001)");` | Reason: fixture fact. start-point fold; the records name the end-point gap. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:428` | `check( insideGap.availability != gap, "a window with the gap strictly inside is not a gap window " "(FR-001)");` | Reason: fixture fact. interior fold availability; other fact. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:431` | `check(sameDouble(insideGap.value, 6000.0 / 600.0), "a window with the gap strictly inside folds the delta between its " "two measured end points, which the c...` | Reason: fixture fact. interior fold value; other fact. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:439` | `check(sameDouble(overGap.runningRatio, 1.0), "a fold across an action the disclosure marks as a gap discloses no " "measured multiplex ratio (FR-005)");` | Reason: another record. multiplex-ratio fact; other record. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:442` | `check(sameDouble(endPointGap.runningRatio, 1.0), "a fold whose end point is the gap discloses no measured multiplex " "ratio, and the state beside it names t...` | Reason: another record. multiplex-ratio fact; other record. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:459` | `check(fromGap.availability == sg::counters::Availability::GAP && sameDouble(fromGap.value, 0.0), "a fold starting at the gap reports no value, so the refused...` | Reason: fixture fact. start-point fold value; other fact. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:463` | `check(overGapSpan.availability != sg::counters::Availability::GAP, "the fold spanning the gap has two measured end points, so it is not " "a gap window (FR-0...` | Reason: fixture fact. spanning-fold availability; other fact. |
| `counters_recorder_test::recorder.group_gap_disclosure` | `test/source/counters_recorder_test.cpp:466` | `check(sameDouble(overGapSpan.value, static_cast<double>(drivenInstructions) / static_cast<double>(drivenCycles)), "a fold spanning the gap row reports only t...` | Reason: another record. spanning-fold delta; other record. |
| `counters_recorder_test::recorder.retained_window_fold` | `test/source/counters_recorder_test.cpp:204` | `check(column.has_value() && column->count == 2 && column->points[0] == 5200 && column->points[1] == 7300, "a wrapped raw view spans the retained window oldest...` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_recorder_test::recorder.retained_window_fold` | `test/source/counters_recorder_test.cpp:208` | `check(column.has_value() && sameDouble(column->ratio, 1.0), "a source with no time pair discloses ratio 1.0 in its raw view " "(FR-020)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_tsc_test::tsc.absent_entry` | `test/source/counters_tsc_test.cpp:155` | `check(absent.error().suggestions.empty(), "the absent-entry error carries no catalog suggestion (FR-008)");` | Reason: fixture fact. The remaining check asserts the empty suggestion list, a detail no record criterion names. |
| `counters_tsc_test::tsc.absent_provider` | `test/source/counters_tsc_test.cpp:129` | `check(absent.error().suggestions.empty(), "the absent-provider error carries no catalog suggestion (FR-008)");` | Reason: fixture fact. The remaining check asserts the empty suggestion list, a detail no record criterion names. |
| `counters_tsc_test::tsc.accessor_same_counter` | `test/source/counters_tsc_test.cpp:252` | `check(direct->name() == "tsc", "the counter names itself (FR-004)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `counters_tsc_test::tsc.frequency_zero` | `test/source/counters_tsc_test.cpp:225` | `check(!raw->scaled, "the raw entry attaches no scaled flag (FR-002)");` | Reason: another record. The remaining checks assert the scaled flag and the description text, other records. |
| `counters_tsc_test::tsc.frequency_zero` | `test/source/counters_tsc_test.cpp:226` | `check(raw->description.find("raw") != std::string::npos, "the description states that the count is raw (FR-002)");` | Reason: another record. The remaining checks assert the scaled flag and the description text, other records. |
| `harness_calibration_test::calib.warmup_report` | `test/source/harness_calibration_test.cpp:671` | `check(repeatedRows.size() == 4, "three repetitions print three rows plus the aggregate (FR-012)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_capture_test::capture.chunk_columns` | `test/source/harness_capture_test.cpp:532` | `check(windowHandle.name() == "bmWindow", "the probe entry registers");` | Reason: another record. The case is supporting; the remaining check asserts a fixture or another record. |
| `harness_capture_test::capture.loop_no_alloc` | `test/source/harness_capture_test.cpp:481` | `check(timePerIteration, "a time column reports the value divided by the iterations (FR-022)");` | Reason: another record. The remaining checks assert the per-iteration column records, decided by other capture cases. |
| `harness_capture_test::capture.loop_no_alloc` | `test/source/harness_capture_test.cpp:487` | `check(eventsPerIteration, "an events column reports the value divided by the iterations " "(FR-022)");` | Reason: another record. The remaining checks assert the per-iteration column records, decided by other capture cases. |
| `harness_capture_test::capture.loop_no_alloc` | `test/source/harness_capture_test.cpp:490` | `check(!ratioKeepsWindow, "a ratio column keeps its window value (FR-022)");` | Reason: another record. The remaining checks assert the per-iteration column records, decided by other capture cases. |
| `harness_capture_test::plan.overhead_floor` | `test/source/harness_capture_test.cpp:351` | `check(sameDouble(fieldOf(scriptedLine, "real time/iter (ns)="), static_cast<double>(kMonotonicStep) / 8.0), "time per iteration is the scripted delta over N ...` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_capture_test::registration.timed_loop_alloc` | `test/source/harness_capture_test.cpp:481` | `check(timePerIteration, "a time column reports the value divided by the iterations (FR-022)");` | Reason: another record. per-iteration rule; other record. |
| `harness_capture_test::registration.timed_loop_alloc` | `test/source/harness_capture_test.cpp:487` | `check(eventsPerIteration, "an events column reports the value divided by the iterations " "(FR-022)");` | Reason: another record. per-iteration rule; other record. |
| `harness_capture_test::registration.timed_loop_alloc` | `test/source/harness_capture_test.cpp:490` | `check(!ratioKeepsWindow, "a ratio column keeps its window value (FR-022)");` | Reason: another record. per-iteration rule; other record. |
| `harness_cli_placement_test::cli.topo_no_memory` | `test/source/harness_cli_placement_test.cpp:1036` | `check(scenario.run() == 0, scenario.name);` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_cli_table_test::table.getopt_entry` | `test/source/harness_cli_table_test.cpp:2237` | `check(!version.empty(), "the project version of the build can be read (FR-016)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_compare_test::compare.default_aggregate` | `test/source/harness_compare_test.cpp:2762` | `check(plainEscape.has_value() && plainEscape->valueName == "counter:a\\xb", "a backslash before a plain character stands inside the label " "(FR-019)");` | Reason: fixture fact. The remaining checks assert the label and topdown value records SG-HARN-REPORTING-190 and SG-HARN-REPORTING-191. Deciding case for the observed record: SG-HARN-REPORTING-190 (case:harness_compare_test::compare.rule_fields); SG-HARN-REPORTING-191 (case:harness_compare_test::compare.rule_fields). |
| `harness_compare_test::compare.default_aggregate` | `test/source/harness_compare_test.cpp:2767` | `check(levelOne.has_value() && levelOne->valueName == "topdown:backend_bound" && levelOne->direction == sg::Direction::HIGHER_IS_BETTER && !levelOne->aggregat...` | Reason: fixture fact. The remaining checks assert the label and topdown value records SG-HARN-REPORTING-190 and SG-HARN-REPORTING-191. Deciding case for the observed record: SG-HARN-REPORTING-190 (case:harness_compare_test::compare.rule_fields); SG-HARN-REPORTING-191 (case:harness_compare_test::compare.rule_fields). |
| `harness_compare_test::compare.default_aggregate` | `test/source/harness_compare_test.cpp:2777` | `check(deeper.has_value() && deeper->valueName == "topdown:intel.tma_l1_bound" && deeper->direction == sg::Direction::LOWER_IS_BETTER && !deeper->aggregate.ha...` | Reason: fixture fact. The remaining checks assert the label and topdown value records SG-HARN-REPORTING-190 and SG-HARN-REPORTING-191. Deciding case for the observed record: SG-HARN-REPORTING-190 (case:harness_compare_test::compare.rule_fields); SG-HARN-REPORTING-191 (case:harness_compare_test::compare.rule_fields). |
| `harness_compare_test::compare.entry_values` | `test/source/harness_compare_test.cpp:2318` | `check( clean.has_value() && clean->passed, "a pair with no regression answers one verdict of true (FR-001, FR-044)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_compare_test::compare.skipped_entry` | `test/source/harness_compare_test.cpp:1464` | `check(answer->passed, "a SKIPPED row does not fail the run (spec D-20)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_cpu_leaf_test::cpu.process_with_real` | `test/source/harness_cpu_leaf_test.cpp:313` | `check(WIFEXITED(status) && WEXITSTATUS(status) == 0, "the missing-leaf scenario passes in its own process (FR-004)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_family_test::registration.arg_names` | `test/source/harness_family_test.cpp:493` | `check(namesUnder(listed, "bmChain") == std::vector<std::string> {"bmChain/8", "bmChain/64"}, "the chained SG_BENCHMARK site expands to the range set (FR-013)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_family_test::registration.arg_names` | `test/source/harness_family_test.cpp:501` | `check(linesOf(selected, "bmProduct/").size() == 1 && lineOf(selected, "bmProduct/1/4").size() > 0, "one instance name selects one instance (FR-003)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_family_test::registration.arg_names` | `test/source/harness_family_test.cpp:510` | `check(rows.size() == 4, "the product family runs one run per instance");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_family_test::registration.arg_names` | `test/source/harness_family_test.cpp:511` | `check(familyRuns == 4, "every instance of the family reaches the function");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_family_test::registration.arg_names` | `test/source/harness_family_test.cpp:512` | `check(rows[0].rfind("bmProduct/1/3", 0) == 0, "the report keeps the product order of the cited revision");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_fwq_ftq_test::fwq_options` | `test/source/harness_fwq_ftq_test.cpp:1578` | `check(!fold.series.has_value(), "a default fold carries no series record (FR-020)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_fwq_ftq_test::fwq_options` | `test/source/harness_fwq_ftq_test.cpp:1581` | `check(!report.jitterRun.has_value(), "a default loaded report carries no run record (FR-020)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_group_run_test::groups.layout_refusal` | `test/source/harness_group_run_test.cpp:642` | `check(bodyReturns.load(std::memory_order_acquire) == 0, "the file the run cannot read starts no body of its attempt");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_group_run_test::groups.layout_refusal` | `test/source/harness_group_run_test.cpp:644` | `check(run.groups.empty(), "the run the reader refused discloses no context of its own");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_host_record_test::record.node_block` | `test/source/harness_host_record_test.cpp:1703` | `check(WIFEXITED(ceilingStatus) && WEXITSTATUS(ceilingStatus) == 0, "the standing record no read reaches ended clean (FR-011, SC-004)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_instance_name_test::registration.instance_names` | `test/source/harness_instance_name_test.cpp:285` | `check(lineOf(listed, "bmPlain") == "bmPlain", "a family with no family call owes the family name alone, with no " "'/' (FR-010)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_instance_name_test::registration.label_forms` | `test/source/harness_instance_name_test.cpp:285` | `check(lineOf(listed, "bmPlain") == "bmPlain", "a family with no family call owes the family name alone, with no " "'/' (FR-010)");` | Reason: fixture fact. family-name shape; no record criterion names it. |
| `harness_jitter_cli_test::jitter.value_refusals` | `test/source/harness_jitter_cli_test.cpp:4063` | `check(scenarioDetectorWordAccepted() == 0, "detectorWordAccepted");` | Reason: another record. The remaining checks assert the detector word and status records decided by other jitter CLI cases. |
| `harness_jitter_cli_test::jitter.value_refusals` | `test/source/harness_jitter_cli_test.cpp:4064` | `check(scenarioDetectorWordRefused() == 0, "detectorWordRefused");` | Reason: another record. The remaining checks assert the detector word and status records decided by other jitter CLI cases. |
| `harness_jitter_cli_test::jitter.value_refusals` | `test/source/harness_jitter_cli_test.cpp:4065` | `check(scenarioDetectorMethodTwiceRefused() == 0, "detectorMethodTwiceRefused");` | Reason: another record. The remaining checks assert the detector word and status records decided by other jitter CLI cases. |
| `harness_jitter_cli_test::jitter.value_refusals` | `test/source/harness_jitter_cli_test.cpp:4067` | `check(scenarioDetectorFileLineRefused() == 0, "detectorFileLineRefused");` | Reason: another record. The remaining checks assert the detector word and status records decided by other jitter CLI cases. |
| `harness_jitter_cli_test::jitter.value_refusals` | `test/source/harness_jitter_cli_test.cpp:4068` | `check(scenarioDetectorStatusSurface() == 0, "detectorStatusSurface");` | Reason: another record. The remaining checks assert the detector word and status records decided by other jitter CLI cases. |
| `harness_jitter_probe_test::jitter.buffer_pre_size` | `test/source/harness_jitter_probe_test.cpp:850` | `check(window.start < window.end && window.entry == 1 && window.pass == 4, "the window carries the E-06 fields in order (E-06)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_jitter_window_test::jitter.root_stats` | `test/source/harness_jitter_window_test.cpp:1869` | `check( quiet != nullptr && quiet->jitterFolds.empty(), "the entry whose windows kept no gap loads no fold (FR-027, " "E-" "08)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_json_load_test::json.percentile_cell` | `test/source/harness_json_load_test.cpp:408` | `check(loaded->rowRaw.size() == 1 && loaded->rowRaw[0].size() == 1 && loaded->rowRaw[0][0].columns.size() == 1 && sg::test::sameValue(loaded->rowRaw[0][0].col...` | Reason: another record. The remaining checks assert the raw chunk column records, decided by other JSON load cases. |
| `harness_json_load_test::json.percentile_cell` | `test/source/harness_json_load_test.cpp:412` | `check(loaded->contextRaw.size() == 1 && loaded->contextRaw[0].size() == 1 && loaded->contextRaw[0][0].size() == 2 && loaded->contextRaw[0][0][0].columns.size...` | Reason: another record. The remaining checks assert the raw chunk column records, decided by other JSON load cases. |
| `harness_numa_placement_test::place.field` | `test/source/harness_numa_placement_test.cpp:1188` | `check(captured[1].run() == 0, captured[1].name);` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_percentile_test::percentile.after_run` | `test/source/harness_percentile_test.cpp:408` | `check(offResult.rows.size() == 1, "the off run produces one measured row");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_percentile_test::percentile.chunk_diff` | `test/source/harness_percentile_test.cpp:590` | `check(sameValue(window1, 8'000'000.0), "the scripted window of chunk two holds its pause interval");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_percentile_test::percentile.chunk_line` | `test/source/harness_percentile_test.cpp:451` | `check(onReport.find(" percentile primary time/iter (ns) p50=") != std::string::npos, "the percentile line names the primary column and its points");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_percentile_test::percentile.chunk_line` | `test/source/harness_percentile_test.cpp:454` | `check(onReport.find("real time/iter (ns) p50=") != std::string::npos, "the second line carries the label of the time column the primary " "is not (SC-001)");` | Reason: fixture fact. The remaining check asserts another record or a fixture fact. |
| `harness_percentile_test::percentile.context_folds` | `test/source/harness_percentile_test.cpp:933` | `check(other != nullptr, "the expansion produced the manual instance");` | Reason: another record. The remaining checks assert the threaded-context and primary-column records, decided by other percentile cases. |
| `harness_percentile_test::percentile.context_folds` | `test/source/harness_percentile_test.cpp:935` | `check(manualResult.rows.size() == 1, "the threaded manual run produces one merged row");` | Reason: another record. The remaining checks assert the threaded-context and primary-column records, decided by other percentile cases. |
| `harness_percentile_test::percentile.context_folds` | `test/source/harness_percentile_test.cpp:937` | `check(!manualResult.rows[0].percentiles[0][0].available, "the threaded manual run carries no fold behind its primary time " "(FR-006)");` | Reason: another record. The remaining checks assert the threaded-context and primary-column records, decided by other percentile cases. |
| `harness_percentile_test::percentile.context_folds` | `test/source/harness_percentile_test.cpp:943` | `check( quietResult.percentilePoints.empty(), "the opted-out threaded family reports no percentile points " "(FR-023)");` | Reason: another record. The remaining checks assert the threaded-context and primary-column records, decided by other percentile cases. |
| `harness_percentile_test::percentile.context_folds` | `test/source/harness_percentile_test.cpp:949` | `check(realResult.primaryIsCpu == false, "the threaded run made the real column its primary (FR-005)");` | Reason: another record. The remaining checks assert the threaded-context and primary-column records, decided by other percentile cases. |
| `harness_percentile_test::percentile.context_folds` | `test/source/harness_percentile_test.cpp:951` | `check(realResult.rows[0].percentiles.size() == 4, "the real-time threaded row answers its four columns (FR-005)");` | Reason: another record. The remaining checks assert the threaded-context and primary-column records, decided by other percentile cases. |
| `harness_placement_preset_test::place.distinct_cpus` | `test/source/harness_placement_preset_test.cpp:854` | `check(WIFEXITED(status) && WEXITSTATUS(status) == 0, scenario.what);` | Reason: another record. The case is supporting; the remaining check asserts a fixture or another record. |
| `views_test::views.page_absent` | `test/source/views_test.cpp:1042` | `check(page->find("0.25.0") == std::string::npos, "page: the version the document does not carry stands nowhere");` | Reason: another record. The remaining check asserts the page version record, decided by other view cases. |
| `views_test::views.plot_order` | `test/source/views_test.cpp:712` | `check(svg->find("time (us)") != std::string::npos, "plot: the column axis names the column and the unit");` | Reason: another record. The remaining checks assert the plot axis records, decided by other view cases. |
| `views_test::views.plot_order` | `test/source/views_test.cpp:714` | `check(svg->find("row") != std::string::npos, "plot: the row axis names the row");` | Reason: another record. The remaining checks assert the plot axis records, decided by other view cases. |
| `views_test::views.schema_version` | `test/source/views_test.cpp:1004` | `check(page->find("bmViews/threads:2") != std::string::npos, "page: the benchmark name stands");` | Reason: another record. The remaining checks assert the page content records, decided by other view cases. |
| `views_test::views.schema_version` | `test/source/views_test.cpp:1006` | `check(page->find("time") != std::string::npos, "page: the column stands");` | Reason: another record. The remaining checks assert the page content records, decided by other view cases. |
