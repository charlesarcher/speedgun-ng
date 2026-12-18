# Sweep report

Findings: 0


## Retained process rows per lane step

| lane_step | Retained rows |
|---|---:|
| approval | 3 |
| host_acceptance | 5 |
| one_time_head | 0 |
| pr_text | 18 |
| push | 8 |
| rebase | 5 |
| squash | 0 |
| Total | 39 |

### approval: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-HARN-EXECUTION-508 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-011 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-508.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-011 | SG-HARN-EXECUTION-508 unit 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-034 | SG-HARN-EXECUTION-709 |  | rdct_migrated_cases::migrated.harness.example_scope | superseded.md row retained |
| SG-HARN-COMPARISON-034.1 | SG-HARN-EXECUTION-709 | SG-HARN-COMPARISON-034 unit 1 | rdct_migrated_cases::migrated.harness.example_scope | superseded.md row retained |
| SG-HARN-COMPARISON-021 | SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |

### host_acceptance: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-CNT-METRICS-039.2 |  |  |  | superseded.md row retained |

### one_time_head: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-CNT-COLLECTION-137 | SG-CNT-COLLECTION-137 |  | rdct_migrated_cases::migrated.coverage.touched_scope | active EARS requirement |
| SG-CNT-COLLECTION-138 | SG-CNT-COLLECTION-138 |  | rdct_migrated_cases::migrated.analyzer.warning_count | active EARS requirement |
| SG-CNT-COLLECTION-141 | SG-CNT-COLLECTION-141 |  | rdct_migrated_cases::migrated.prose.counters_gate | active EARS requirement |
| SG-CNT-COLLECTION-142 | SG-CNT-COLLECTION-142 |  | rdct_migrated_cases::migrated.fast.pinning | active EARS requirement |
| SG-CNT-COLLECTION-142.1 | SG-CNT-COLLECTION-142.1 |  | rdct_migrated_cases::migrated.fast.require | active EARS requirement |
| SG-CNT-COLLECTION-142.2 | SG-CNT-COLLECTION-142.2 |  | rdct_migrated_cases::migrated.contract.ignore_emission | active EARS requirement |
| SG-CNT-COLLECTION-142.3 | SG-CNT-COLLECTION-142.3 |  | rdct_migrated_cases::migrated.fast.test_path | active EARS requirement |
| SG-CNT-COLLECTION-164 | SG-CNT-COLLECTION-164 |  | rdct_migrated_cases::migrated.version.package_compat | active EARS requirement |
| SG-CNT-COLLECTION-164.1 | SG-CNT-COLLECTION-164.1 |  | rdct_migrated_cases::migrated.version.soversion_rule | active EARS requirement |
| SG-CNT-COLLECTION-165 | SG-CNT-COLLECTION-165 |  | rdct_migrated_cases::migrated.ci.unprivileged_runner | active EARS requirement |
| SG-CNT-COLLECTION-165.1 | SG-CNT-COLLECTION-165.1 |  | rdct_migrated_cases::migrated.ci.unprivileged_runner | active EARS requirement |
| SG-CNT-COLLECTION-166 | SG-CNT-COLLECTION-166, SG-CNT-COLLECTION-166.1, SG-CNT-COLLECTION-166.2, SG-CNT-COLLECTION-166.3, SG-CNT-COLLECTION-166.4 |  | rdct_migrated_cases::migrated.tdd.red_green, rdct_migrated_cases::migrated.tdd.multiplex_fields, rdct_migrated_cases::migrated.tdd.gap_counts, rdct_migrated_cases::migrated.tdd.short_counter_form, rdct_migrated_cases::migrated.tdd.gap_distinct | active EARS requirement |
| SG-CNT-COLLECTION-166.1 | SG-CNT-COLLECTION-166, SG-CNT-COLLECTION-166.1, SG-CNT-COLLECTION-166.2, SG-CNT-COLLECTION-166.3, SG-CNT-COLLECTION-166.4 | SG-CNT-COLLECTION-166 unit 1 | rdct_migrated_cases::migrated.tdd.red_green, rdct_migrated_cases::migrated.tdd.multiplex_fields, rdct_migrated_cases::migrated.tdd.gap_counts, rdct_migrated_cases::migrated.tdd.short_counter_form, rdct_migrated_cases::migrated.tdd.gap_distinct | active EARS requirement |
| SG-CNT-COLLECTION-166.2 | SG-CNT-COLLECTION-166, SG-CNT-COLLECTION-166.1, SG-CNT-COLLECTION-166.2, SG-CNT-COLLECTION-166.3, SG-CNT-COLLECTION-166.4 | SG-CNT-COLLECTION-166 unit 2 | rdct_migrated_cases::migrated.tdd.red_green, rdct_migrated_cases::migrated.tdd.multiplex_fields, rdct_migrated_cases::migrated.tdd.gap_counts, rdct_migrated_cases::migrated.tdd.short_counter_form, rdct_migrated_cases::migrated.tdd.gap_distinct | active EARS requirement |
| SG-CNT-COLLECTION-166.3 | SG-CNT-COLLECTION-166, SG-CNT-COLLECTION-166.1, SG-CNT-COLLECTION-166.2, SG-CNT-COLLECTION-166.3, SG-CNT-COLLECTION-166.4 | SG-CNT-COLLECTION-166 unit 3 | rdct_migrated_cases::migrated.tdd.red_green, rdct_migrated_cases::migrated.tdd.multiplex_fields, rdct_migrated_cases::migrated.tdd.gap_counts, rdct_migrated_cases::migrated.tdd.short_counter_form, rdct_migrated_cases::migrated.tdd.gap_distinct | active EARS requirement |
| SG-CNT-COLLECTION-168 | SG-CNT-COLLECTION-166, SG-HARN-EXECUTION-692 |  | rdct_migrated_cases::migrated.tdd.red_green, rdct_migrated_cases::migrated.plan.tdd_mode | superseded.md row retained |
| SG-CNT-COLLECTION-169 | SG-CNT-COLLECTION-169, SG-CNT-COLLECTION-169.1 |  | rdct_migrated_cases::migrated.ci.paranoid, rdct_migrated_cases::migrated.tests.synthetic_inputs | active EARS requirement |
| SG-CNT-COLLECTION-169.1 | SG-CNT-COLLECTION-169, SG-CNT-COLLECTION-169.1 | SG-CNT-COLLECTION-169 unit 1 | rdct_migrated_cases::migrated.ci.paranoid, rdct_migrated_cases::migrated.tests.synthetic_inputs | active EARS requirement |
| SG-CNT-COLLECTION-169.2 | SG-CNT-COLLECTION-169, SG-CNT-COLLECTION-169.1 | SG-CNT-COLLECTION-169 unit 2 | rdct_migrated_cases::migrated.ci.paranoid, rdct_migrated_cases::migrated.tests.synthetic_inputs | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-173 | SG-CNT-COLLECTION-173 |  | rdct_migrated_cases::migrated.docs.citations_log | active EARS requirement |
| SG-CNT-COLLECTION-174 | SG-CNT-COLLECTION-174 |  | rdct_migrated_cases::migrated.plan.reproducing_issue | active EARS requirement |
| SG-CNT-COLLECTION-175 | SG-CNT-COLLECTION-175 |  | rdct_migrated_cases::migrated.plan.version_lineage | active EARS requirement |
| SG-CNT-COLLECTION-177 | SG-CNT-COLLECTION-141 |  | rdct_migrated_cases::migrated.prose.counters_gate | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-178 | SG-CNT-COLLECTION-178 |  | rdct_migrated_cases::migrated.plan.clarification_keep | active EARS requirement |
| SG-CNT-METRICS-030 | SG-CNT-METRICS-030 |  | rdct_migrated_cases::migrated.docs.metrics_section | active EARS requirement |
| SG-CNT-METRICS-030.1 | SG-CNT-METRICS-030 | SG-CNT-METRICS-030 unit 1 | rdct_migrated_cases::migrated.docs.metrics_section | mapped through historical Moved IDs row to current covering record |
| SG-CNT-METRICS-031 | SG-CNT-METRICS-031 |  | rdct_migrated_cases::migrated.docs.metrics_budget | active EARS requirement |
| SG-CNT-METRICS-032 | SG-CNT-METRICS-032 |  | rdct_migrated_cases::migrated.docs.quickref_rows | active EARS requirement |
| SG-CNT-METRICS-032.1 | SG-CNT-METRICS-032 | SG-CNT-METRICS-032 unit 1 | rdct_migrated_cases::migrated.docs.quickref_rows | mapped through historical Moved IDs row to current covering record |
| SG-CNT-METRICS-033 | SG-CNT-METRICS-033 |  | rdct_migrated_cases::migrated.docs.metrics_page | active EARS requirement |
| SG-CNT-METRICS-037 | SG-CNT-METRICS-037 |  | rdct_migrated_cases::migrated.version.soversion_both | active EARS requirement |
| SG-CNT-METRICS-037.1 | SG-CNT-METRICS-037 | SG-CNT-METRICS-037 unit 1 | rdct_migrated_cases::migrated.version.soversion_both | superseded.md row retained |
| SG-CNT-METRICS-037.2 | SG-CNT-METRICS-037 | SG-CNT-METRICS-037 unit 2 | rdct_migrated_cases::migrated.version.soversion_both | mapped through historical Moved IDs row to current covering record |
| SG-CNT-PROBE-036 | SG-CNT-PROBE-036 |  | rdct_migrated_cases::migrated.docs.probe_limit | active EARS requirement |
| SG-CNT-PROBE-039 |  |  |  | superseded.md row retained |
| SG-CNT-PROBE-039.1 |  | SG-CNT-PROBE-039 unit 1 |  | superseded.md row retained |
| SG-CNT-PROBE-041 | SG-CNT-COLLECTION-166 |  | rdct_migrated_cases::migrated.tdd.red_green | mapped through historical Moved IDs row to current covering record |
| SG-CNT-PROBE-041.1 | SG-CNT-COLLECTION-166 | SG-CNT-PROBE-041 unit 1 | rdct_migrated_cases::migrated.tdd.red_green | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-094 | SG-CNT-COLLECTION-094, SG-CNT-COLLECTION-094.1 |  | rdct_migrated_cases::migrated.tests.preserved_branches, rdct_migrated_cases::migrated.build.configuration_scope | active EARS requirement |
| SG-CNT-COLLECTION-094.1 | SG-CNT-COLLECTION-094, SG-CNT-COLLECTION-094.1 | SG-CNT-COLLECTION-094 unit 1 | rdct_migrated_cases::migrated.tests.preserved_branches, rdct_migrated_cases::migrated.build.configuration_scope | active EARS requirement |
| SG-CNT-COLLECTION-124 | SG-CNT-COLLECTION-124 |  | rdct_migrated_cases::migrated.coverage.marker_count | active EARS requirement |
| SG-CNT-COLLECTION-136 | SG-CNT-COLLECTION-174 |  | rdct_migrated_cases::migrated.plan.reproducing_issue | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-040 | SG-HARN-EXECUTION-693 |  | rdct_migrated_cases::migrated.exec.time_source_scope | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-046 | SG-CNT-COLLECTION-164, SG-CNT-COLLECTION-164.1, SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-047 | SG-HARN-EXECUTION-074 |  | rdct_product_cases::product.naming.clean | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-048 | SG-HARN-EXECUTION-171 |  | rdct_product_cases::product.naming.clean | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-055 | SG-HARN-EXECUTION-694, SG-HARN-EXECUTION-692 |  | rdct_migrated_cases::migrated.exec.plan_p2, rdct_migrated_cases::migrated.plan.tdd_mode | superseded.md row retained |
| SG-HARN-EXECUTION-072 | SG-DOC-MAINPAGE-009, SG-HARN-EXECUTION-114 |  | foundation_docs::mainpage.capability_sections, rdct_product_cases::product.example.run_entry | superseded.md row retained |
| SG-HARN-EXECUTION-077 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1, SG-CNT-COLLECTION-164.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-078 | SG-HARN-EXECUTION-695, SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-079 | SG-HARN-EXECUTION-699, SG-HARN-EXECUTION-692, SG-HARN-EXECUTION-042, SG-CNT-COLLECTION-036 |  | rdct_migrated_cases::migrated.exec.tests_no_pmu, rdct_migrated_cases::migrated.plan.tdd_mode | superseded.md row retained |
| SG-HARN-EXECUTION-080 | SG-HARN-EXECUTION-696 |  | rdct_migrated_cases::migrated.exec.prose_scope | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-109 | SG-HARN-EXECUTION-697, SG-HARN-EXECUTION-697.1, SG-HARN-EXECUTION-697.2, SG-HARN-EXECUTION-697.3, SG-HARN-EXECUTION-697.4, SG-HARN-EXECUTION-697.5, SG-DOC-MAINPAGE-008, SG-DOC-MAINPAGE-009, SG-DOC-MAINPAGE-010, SG-DOC-MAINPAGE-011, SG-DOC-MAINPAGE-031 |  | rdct_migrated_cases::migrated.exec.docs_user_counters, rdct_migrated_cases::migrated.exec.docs_throughput, rdct_migrated_cases::migrated.exec.docs_labels, rdct_migrated_cases::migrated.exec.docs_custom_statistics, rdct_migrated_cases::migrated.exec.docs_aggregate_modes, rdct_migrated_cases::migrated.exec.docs_complexity_fitting | superseded.md row retained |
| SG-HARN-EXECUTION-110 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  | foundation_docs::mainpage.api_table_surface, foundation_docs::mainpage.option_table_rows | superseded.md row retained |
| SG-HARN-EXECUTION-112 | SG-HARN-EXECUTION-698, SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-113 | SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  | foundation_docs::mainpage.marked_blocks, rdct_product_cases::product.example.run_entry, example_drift_fixtures::drift.names_file_region_lines | superseded.md row retained |
| SG-HARN-EXECUTION-113.1 | SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 | SG-HARN-EXECUTION-113 unit 1 | foundation_docs::mainpage.marked_blocks, rdct_product_cases::product.example.run_entry, example_drift_fixtures::drift.names_file_region_lines | superseded.md row retained |
| SG-HARN-EXECUTION-117 | SG-HARN-EXECUTION-114, SG-FND-PROSE-022 |  | rdct_product_cases::product.example.run_entry, foundation_gate::prose_constitution_amendment | superseded.md row retained |
| SG-HARN-EXECUTION-117.1 | SG-HARN-EXECUTION-114, SG-FND-PROSE-022 | SG-HARN-EXECUTION-117 unit 0 | rdct_product_cases::product.example.run_entry, foundation_gate::prose_constitution_amendment | superseded.md row retained |
| SG-HARN-EXECUTION-120 | SG-HARN-EXECUTION-105 |  | rdct_product_cases::product.pause.no_allowance | superseded.md row retained |
| SG-HARN-EXECUTION-122 | SG-HARN-EXECUTION-071, SG-HARN-EXECUTION-071.1, SG-HARN-EXECUTION-108 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-122.1 | SG-HARN-EXECUTION-071, SG-HARN-EXECUTION-071.1, SG-HARN-EXECUTION-108 | SG-HARN-EXECUTION-122 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-126 | SG-HARN-EXECUTION-074, SG-HARN-EXECUTION-171, SG-HARN-REGISTRATION-016 |  | rdct_product_cases::product.naming.clean, harness_fixture_test::registration.fixture_macros | superseded.md row retained |
| SG-HARN-EXECUTION-126.1 | SG-HARN-EXECUTION-074, SG-HARN-EXECUTION-171, SG-HARN-REGISTRATION-016 | SG-HARN-EXECUTION-126 unit 0 | rdct_product_cases::product.naming.clean, harness_fixture_test::registration.fixture_macros | superseded.md row retained |
| SG-HARN-EXECUTION-128 | SG-HARN-EXECUTION-695, SG-CNT-COLLECTION-137 |  | rdct_migrated_cases::migrated.exec.marker_absent, rdct_migrated_cases::migrated.coverage.touched_scope | superseded.md row retained |
| SG-HARN-EXECUTION-128.1 | SG-HARN-EXECUTION-695, SG-CNT-COLLECTION-137 | SG-HARN-EXECUTION-128 unit 1 | rdct_migrated_cases::migrated.exec.marker_absent, rdct_migrated_cases::migrated.coverage.touched_scope | superseded.md row retained |
| SG-HARN-EXECUTION-129 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1, SG-CNT-COLLECTION-164.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-131 | SG-HARN-EXECUTION-692, SG-HARN-EXECUTION-042, SG-CNT-COLLECTION-036, SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-696 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-131.1 | SG-HARN-EXECUTION-692, SG-HARN-EXECUTION-042, SG-CNT-COLLECTION-036, SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-696 | SG-HARN-EXECUTION-131 unit 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-164 | SG-DOC-MAINPAGE-009, SG-DOC-MAINPAGE-010, SG-DOC-MAINPAGE-011 |  | foundation_docs::mainpage.capability_sections, foundation_docs::mainpage.section_shape, foundation_docs::mainpage.no_ellipsis | superseded.md row retained |
| SG-HARN-EXECUTION-164.1 | SG-DOC-MAINPAGE-009, SG-DOC-MAINPAGE-010, SG-DOC-MAINPAGE-011 | SG-HARN-EXECUTION-164 unit 1 | foundation_docs::mainpage.capability_sections, foundation_docs::mainpage.section_shape, foundation_docs::mainpage.no_ellipsis | superseded.md row retained |
| SG-HARN-EXECUTION-164.2 | SG-DOC-MAINPAGE-009, SG-DOC-MAINPAGE-010, SG-DOC-MAINPAGE-011 | SG-HARN-EXECUTION-164 unit 2 | foundation_docs::mainpage.capability_sections, foundation_docs::mainpage.section_shape, foundation_docs::mainpage.no_ellipsis | superseded.md row retained |
| SG-HARN-EXECUTION-164.3 | SG-DOC-MAINPAGE-009, SG-DOC-MAINPAGE-010, SG-DOC-MAINPAGE-011 |  | foundation_docs::mainpage.capability_sections, foundation_docs::mainpage.section_shape, foundation_docs::mainpage.no_ellipsis | superseded.md row retained |
| SG-HARN-EXECUTION-165 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 |  | rdct_product_cases::product.example.run_entry, example_drift_fixtures::drift.names_file_region_lines, foundation_docs::mainpage.marked_blocks | superseded.md row retained |
| SG-HARN-EXECUTION-166 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  | foundation_docs::mainpage.api_table_surface, foundation_docs::mainpage.option_table_rows | superseded.md row retained |
| SG-HARN-EXECUTION-166.1 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 | SG-HARN-EXECUTION-166 unit 0 | foundation_docs::mainpage.api_table_surface, foundation_docs::mainpage.option_table_rows | superseded.md row retained |
| SG-HARN-EXECUTION-168 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-698 |  | foundation_docs::mainpage.section_line_cap, rdct_migrated_cases::migrated.exec.docs_no_spec_number | superseded.md row retained |
| SG-HARN-EXECUTION-173 | SG-HARN-EXECUTION-695, SG-CNT-COLLECTION-137 |  | rdct_migrated_cases::migrated.exec.marker_absent, rdct_migrated_cases::migrated.coverage.touched_scope | superseded.md row retained |
| SG-HARN-EXECUTION-173.1 | SG-HARN-EXECUTION-695, SG-CNT-COLLECTION-137 | SG-HARN-EXECUTION-173 unit 1 | rdct_migrated_cases::migrated.exec.marker_absent, rdct_migrated_cases::migrated.coverage.touched_scope | superseded.md row retained |
| SG-HARN-EXECUTION-178 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-212 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-212.1 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 | SG-HARN-EXECUTION-212 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-212.2 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-213 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-213.1 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019, SG-HARN-EXECUTION-551.1 | SG-HARN-EXECUTION-213 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-214 | SG-DOC-MAINPAGE-017 |  | foundation_docs::mainpage.section_line_cap | superseded.md row retained |
| SG-HARN-EXECUTION-215 | SG-HARN-EXECUTION-125 |  | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-215.1 | SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-215 unit 1 | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-216 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1, SG-CNT-COLLECTION-164.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-216.2 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1, SG-CNT-COLLECTION-164.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-289 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-125 |  | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-289.1 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-289 unit 1 | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-290 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-290.1 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 | SG-HARN-EXECUTION-290 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-291 | SG-DOC-MAINPAGE-019 |  | foundation_docs::mainpage.option_table_rows | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-292 | SG-DOC-MAINPAGE-019 |  | foundation_docs::mainpage.option_table_rows | active EARS requirement |
| SG-HARN-EXECUTION-294 | SG-HARN-EXECUTION-125 |  | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-295 | SG-DOC-MAINPAGE-011, SG-DOC-MAINPAGE-031 |  | foundation_docs::mainpage.no_ellipsis, foundation_docs::mainpage.marked_blocks | superseded.md row retained |
| SG-HARN-EXECUTION-295.1 | SG-DOC-MAINPAGE-011, SG-DOC-MAINPAGE-031 | SG-HARN-EXECUTION-295 unit 1 | foundation_docs::mainpage.no_ellipsis, foundation_docs::mainpage.marked_blocks | superseded.md row retained |
| SG-HARN-EXECUTION-299 | SG-HARN-EXECUTION-328, SG-HARN-COMPARISON-028 |  | rdct_product_cases::product.version.soversion_move, rdct_product_cases::product.seam.internal | superseded.md row retained |
| SG-HARN-EXECUTION-300 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-326 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-326.1 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-329 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-333 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014, SG-FND-PROSE-024, SG-HARN-EXECUTION-648 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-337 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | superseded.md row retained |
| SG-HARN-EXECUTION-338 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-359 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-359.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-360 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-360.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 | SG-HARN-EXECUTION-360 unit 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-379 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-379.1 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 | SG-HARN-EXECUTION-379 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-380 | SG-HARN-EXECUTION-551.1, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-018 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-381 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-384 | SG-HARN-EXECUTION-513.1, SG-HARN-EXECUTION-513.2, SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-696, SG-FND-PROSE-009, SG-CNT-COLLECTION-108.4 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-428 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-428.1 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-431 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-431.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.2 | SG-HARN-EXECUTION-431 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-447 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1, SG-CNT-COLLECTION-164.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-447.4 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1, SG-CNT-COLLECTION-164.2 | SG-HARN-EXECUTION-447 unit 4 |  | superseded.md row retained |
| SG-HARN-EXECUTION-471 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-471.1 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 | SG-HARN-EXECUTION-471 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-471.2 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-474 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-474.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 | SG-HARN-EXECUTION-474 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-474.2 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-475 | SG-HARN-EXECUTION-687, SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-696, SG-HUNT-CORE-059 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-491 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-509 | SG-HARN-EXECUTION-328, SG-HARN-EXECUTION-638 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-509.2 | SG-HARN-EXECUTION-328, SG-HARN-EXECUTION-638 | SG-HARN-EXECUTION-509 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-550 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-698, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-550.1 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-698, SG-HARN-EXECUTION-551.1 | SG-HARN-EXECUTION-550 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-550.2 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-698, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-576 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-576.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-019 | SG-HARN-EXECUTION-576 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-590 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-590.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 | SG-HARN-EXECUTION-590 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-595 | SG-HARN-EXECUTION-114 |  | rdct_product_cases::product.example.run_entry | superseded.md row retained |
| SG-HARN-EXECUTION-600 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | superseded.md row retained |
| SG-HARN-EXECUTION-622 | SG-HARN-EXECUTION-636, SG-HARN-EXECUTION-637, SG-FND-PROSE-009 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-465 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-465.1 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031 | SG-HARN-EXECUTION-465 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-465.2 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031 | SG-HARN-EXECUTION-465 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-465.3 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-465.4 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-520 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-HARN-EXECUTION-125 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-163 | SG-BLK-HARN-001 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-167 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-167.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-019 | SG-HARN-EXECUTION-167 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-172 | SG-FND-CONTRACTS-027, SG-HARN-REPORTING-223, SG-HARN-TOPOLOGY-076 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-172.1 | SG-FND-CONTRACTS-027, SG-HARN-REPORTING-223, SG-HARN-TOPOLOGY-076 | SG-HARN-EXECUTION-172 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-176 | SG-CNT-COLLECTION-108.4 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-176.1 | SG-CNT-COLLECTION-108.4 | SG-HARN-EXECUTION-176 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-177 | SG-HARN-EXECUTION-692 |  | rdct_migrated_cases::migrated.plan.tdd_mode | superseded.md row retained |
| SG-HARN-EXECUTION-181 | SG-HARN-EXECUTION-029, SG-BLK-HARN-001 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-183 | SG-HARN-EXECUTION-696 |  | rdct_migrated_cases::migrated.exec.prose_scope | superseded.md row retained |
| SG-HARN-EXECUTION-183.1 | SG-HARN-EXECUTION-696 | SG-HARN-EXECUTION-183 unit 1 | rdct_migrated_cases::migrated.exec.prose_scope | superseded.md row retained |
| SG-HARN-EXECUTION-430 | SG-DOC-MAINPAGE-017 |  | foundation_docs::mainpage.section_line_cap | superseded.md row retained |
| SG-HARN-EXECUTION-432 | SG-HARN-EXECUTION-675, SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-696, SG-HARN-EXECUTION-511.2, SG-HARN-COMPARISON-029 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-621 | SG-HARN-EXECUTION-702 |  | rdct_migrated_cases::migrated.exec.plan_evidence | superseded.md row retained |
| SG-HARN-EXECUTION-621.1 | SG-HARN-EXECUTION-702 | SG-HARN-EXECUTION-621 unit 0 | rdct_migrated_cases::migrated.exec.plan_evidence | superseded.md row retained |
| SG-HARN-EXECUTION-293 | SG-HARN-EXECUTION-703 |  | rdct_migrated_cases::migrated.exec.option_reference | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-435 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-435.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695 | SG-HARN-EXECUTION-435 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-436 | SG-HARN-EXECUTION-395, SG-HARN-EXECUTION-412, SG-HARN-EXECUTION-440 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-436.1 | SG-HARN-EXECUTION-395, SG-HARN-EXECUTION-412, SG-HARN-EXECUTION-440 | SG-HARN-EXECUTION-436 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-436.2 | SG-HARN-EXECUTION-395, SG-HARN-EXECUTION-412, SG-HARN-EXECUTION-440 | SG-HARN-EXECUTION-436 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-441 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-507 | SG-HARN-REPORTING-082, SG-HARN-REPORTING-051 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-514 | SG-HARN-EXECUTION-675, SG-FND-PROSE-009 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-589 | SG-CNT-PROBE-031, SG-HARN-EXECUTION-511.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-602 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-468 | SG-HARN-REPORTING-185, SG-HARN-REPORTING-199 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-468.1 | SG-HARN-REPORTING-185, SG-HARN-REPORTING-199 | SG-HARN-EXECUTION-468 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-468.2 | SG-HARN-REPORTING-185, SG-HARN-REPORTING-199 | SG-HARN-EXECUTION-468 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-468.3 | SG-HARN-REPORTING-185, SG-HARN-REPORTING-199 | SG-HARN-EXECUTION-468 unit 3 |  | superseded.md row retained |
| SG-HARN-EXECUTION-468.4 | SG-HARN-REPORTING-185, SG-HARN-REPORTING-199 | SG-HARN-EXECUTION-468 unit 4 |  | superseded.md row retained |
| SG-HARN-EXECUTION-472 | SG-FND-CONTRACTS-001, SG-FND-CONTRACTS-027 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-472.1 | SG-FND-CONTRACTS-001, SG-FND-CONTRACTS-027 | SG-HARN-EXECUTION-472 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-473 | SG-HARN-REPORTING-185, SG-HARN-REPORTING-199 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-344 | SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-029, SG-CNT-COLLECTION-036 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-233 | SG-HARN-EXECUTION-229, SG-HARN-EXECUTION-234 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-233.1 | SG-HARN-EXECUTION-229, SG-HARN-EXECUTION-234 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-235 | SG-HARN-EXECUTION-260 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-283 | SG-HARN-REGISTRATION-009.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-283.1 | SG-HARN-REGISTRATION-009.2 | SG-HARN-EXECUTION-283 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-296 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-296.1 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-031 | SG-HARN-EXECUTION-296 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-297 | SG-DOC-MAINPAGE-019, SG-HUNT-CORE-108 |  | harness_cli_table_test::table.guide_page_precedence, foundation_docs::mainpage.option_table_rows, harness_cli_sources_test::sources.precedence | active EARS requirement |
| SG-HARN-EXECUTION-297.1 | SG-DOC-MAINPAGE-019, SG-HUNT-CORE-108 | SG-HARN-EXECUTION-297 unit 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-303 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-303.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656 | SG-HARN-EXECUTION-303 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-306 | SG-HARN-EXECUTION-693, SG-HARN-REGISTRATION-009.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-306.1 | SG-HARN-EXECUTION-693, SG-HARN-REGISTRATION-009.2 | SG-HARN-EXECUTION-306 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-309 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-332 | SG-HARN-EXECUTION-302, SG-HUNT-CORE-032 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-039 |  |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-041 | SG-HARN-EXECUTION-693, SG-CNT-COLLECTION-010 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-041.1 | SG-HARN-EXECUTION-693, SG-CNT-COLLECTION-010 | SG-HARN-EXECUTION-041 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-041.2 | SG-HARN-EXECUTION-693, SG-CNT-COLLECTION-010 | SG-HARN-EXECUTION-041 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-073 | SG-HARN-REPORTING-051, SG-HARN-REPORTING-053.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-217 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-217.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-217.2 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-220 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-220.1 | SG-HARN-EXECUTION-648 | SG-HARN-EXECUTION-220 unit 1 | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-220.2 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-222 | SG-HUNT-BUDGETS-044, SG-CNT-COLLECTION-108 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-030 | SG-HARN-EXECUTION-149, SG-HARN-EXECUTION-029, SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-043 | SG-FND-PLATFORM-005 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-045 | SG-FND-NAMING-010, SG-FND-PLATFORM-005 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-054 | SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-029 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-111 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-111.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 | SG-HARN-EXECUTION-111 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-111.2 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-116 | SG-HARN-EXECUTION-114 |  | rdct_product_cases::product.example.run_entry | superseded.md row retained |
| SG-HARN-EXECUTION-118 | SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-114 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-118.1 | SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-114 | SG-HARN-EXECUTION-118 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-119 | SG-DOC-MAINPAGE-010, SG-DOC-MAINPAGE-011, SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-125 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-123 | SG-HARN-EXECUTION-105, SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-339 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-339.1 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 | SG-HARN-EXECUTION-339 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-361 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-059 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-361.1 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-059 | SG-HARN-EXECUTION-361 unit 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-367 | SG-HARN-EXECUTION-362, SG-HARN-EXECUTION-693, SG-CNT-COLLECTION-010 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-367.1 | SG-HARN-EXECUTION-362, SG-HARN-EXECUTION-693, SG-CNT-COLLECTION-010 | SG-HARN-EXECUTION-367 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-367.2 | SG-HARN-EXECUTION-362, SG-HARN-EXECUTION-693, SG-CNT-COLLECTION-010 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-483 | SG-HARN-EXECUTION-675 |  | rdct_migrated_cases::migrated.commit.ships_test | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-484 | SG-HARN-COMPARISON-028 |  | rdct_product_cases::product.seam.internal | superseded.md row retained |
| SG-HARN-EXECUTION-484.1 | SG-HARN-COMPARISON-028 | SG-HARN-EXECUTION-484 unit 1 | rdct_product_cases::product.seam.internal | superseded.md row retained |
| SG-HARN-EXECUTION-486 | SG-HARN-EXECUTION-688 |  | rdct_migrated_cases::migrated.test.hygiene | superseded.md row retained |
| SG-HARN-EXECUTION-488 | SG-HARN-EXECUTION-688, SG-HARN-EXECUTION-693, SG-HARN-COMPARISON-029 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-490 | SG-HARN-COMPARISON-028, SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-494 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014, SG-HARN-EXECUTION-637 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-495 |  |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-510 | SG-HARN-EXECUTION-688 | SG-HARN-EXECUTION-589 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-510.1 | SG-HARN-EXECUTION-688 | SG-HARN-EXECUTION-510 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-548 |  | SG-HARN-EXECUTION-589 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-549 | SG-HARN-EXECUTION-675 |  | rdct_migrated_cases::migrated.commit.ships_test | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-599 | SG-FND-CONTRACTS-001, SG-FND-CONTRACTS-028 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-604 |  | SG-HARN-EXECUTION-589 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-604.1 |  | SG-HARN-EXECUTION-604 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-606 | SG-HARN-EXECUTION-637 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-606.1 | SG-HARN-EXECUTION-637 | SG-HARN-EXECUTION-606 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-611 | SG-HARN-EXECUTION-645, SG-HARN-EXECUTION-646, SG-HARN-EXECUTION-647, SG-HARN-EXECUTION-648 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-611.1 | SG-HARN-EXECUTION-645, SG-HARN-EXECUTION-646, SG-HARN-EXECUTION-647, SG-HARN-EXECUTION-648 | SG-HARN-EXECUTION-611 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-611.2 | SG-HARN-EXECUTION-645, SG-HARN-EXECUTION-646, SG-HARN-EXECUTION-647, SG-HARN-EXECUTION-648 | SG-HARN-EXECUTION-611 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-612 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-612.1 | SG-HARN-EXECUTION-648 | SG-HARN-EXECUTION-612 unit 1 | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-613 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-613.1 | SG-HARN-EXECUTION-648 | SG-HARN-EXECUTION-613 unit 1 | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-614 | SG-HARN-EXECUTION-555 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-614.1 | SG-HARN-EXECUTION-555 | SG-HARN-EXECUTION-614 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-615 | SG-HARN-EXECUTION-642, SG-HARN-EXECUTION-645, SG-HARN-EXECUTION-646, SG-HARN-EXECUTION-647, SG-HARN-EXECUTION-648 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-616 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-629 | SG-VND-HWLOC-004, SG-FND-PLATFORM-016 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-076 | SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-174, SG-HARN-REGISTRATION-025 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-088 | SG-HARN-REGISTRATION-009.2 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-088.1 | SG-HARN-REGISTRATION-009.2 | SG-HARN-EXECUTION-088 unit 0 |  | superseded.md row retained |
| SG-HARN-EXECUTION-115 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-115.1 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 | SG-HARN-EXECUTION-115 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-115.2 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 | SG-HARN-EXECUTION-115 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-121 | SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-121.1 | SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 | SG-HARN-EXECUTION-121 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-554 | SG-HARN-EXECUTION-555 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-554.1 | SG-HARN-EXECUTION-555 | SG-HARN-EXECUTION-554 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-594 | SG-HARN-EXECUTION-114 |  | rdct_product_cases::product.example.run_entry | superseded.md row retained |
| SG-HARN-EXECUTION-596 | SG-FND-PLATFORM-019, SG-FND-PLATFORM-011 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-597 | SG-FND-PLATFORM-011, SG-HARN-EXECUTION-513.1 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-597.1 | SG-FND-PLATFORM-011, SG-HARN-EXECUTION-513.1 | SG-HARN-EXECUTION-597 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-597.2 | SG-FND-PLATFORM-011, SG-HARN-EXECUTION-513.1 | SG-HARN-EXECUTION-597 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-598 | SG-HARN-EXECUTION-688 |  | rdct_migrated_cases::migrated.test.hygiene | superseded.md row retained |
| SG-HARN-EXECUTION-598.1 | SG-HARN-EXECUTION-688 | SG-HARN-EXECUTION-598 unit 1 | rdct_migrated_cases::migrated.test.hygiene | superseded.md row retained |
| SG-HARN-EXECUTION-607 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656, SG-HARN-EXECUTION-642 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-607.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656, SG-HARN-EXECUTION-642 | SG-HARN-EXECUTION-607 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-607.2 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656, SG-HARN-EXECUTION-642 | SG-HARN-EXECUTION-607 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-626 | SG-FND-PLATFORM-011 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-627 | SG-FND-PLATFORM-011 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-628 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-331 | SG-HARN-EXECUTION-362 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-383 | SG-HARN-EXECUTION-648, SG-HARN-EXECUTION-650 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-485 |  |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-485.1 |  | SG-HARN-EXECUTION-485 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-007 | SG-HARN-EXECUTION-704, SG-HARN-EXECUTION-705, SG-HARN-EXECUTION-706, SG-HARN-EXECUTION-707 |  | rdct_migrated_cases::migrated.exec.default_min_time, rdct_migrated_cases::migrated.exec.default_warmup, rdct_migrated_cases::migrated.exec.default_repetitions, rdct_migrated_cases::migrated.exec.default_calibration | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-544 | SG-HARN-EXECUTION-708 |  | rdct_migrated_cases::migrated.exec.interrupt_disclosure | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-493 | SG-HARN-EXECUTION-665, SG-HARN-EXECUTION-648 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-493.1 | SG-HARN-EXECUTION-665, SG-HARN-EXECUTION-648 | SG-HARN-EXECUTION-493 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-493.2 | SG-HARN-EXECUTION-665, SG-HARN-EXECUTION-648 | SG-HARN-EXECUTION-493 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-605 | SG-HARN-EXECUTION-648 |  | rdct_migrated_cases::migrated.acceptance.record_fields | superseded.md row retained |
| SG-HARN-EXECUTION-609 | SG-HARN-EXECUTION-642 | SG-HARN-EXECUTION-607 units 0, 1, 2, 3, 4 |  | superseded.md row retained |
| SG-HARN-EXECUTION-609.1 | SG-HARN-EXECUTION-642 | SG-HARN-EXECUTION-609 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-609.2 | SG-HARN-EXECUTION-642 | SG-HARN-EXECUTION-609 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-355 | SG-HARN-EXECUTION-362 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-355.1 | SG-HARN-EXECUTION-362 | SG-HARN-EXECUTION-355 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-575 | SG-FND-CONTRACTS-027, SG-HARN-REPORTING-223, SG-HARN-TOPOLOGY-076 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-480 | SG-HARN-EXECUTION-688, SG-HARN-EXECUTION-479 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-480.1 | SG-HARN-EXECUTION-688, SG-HARN-EXECUTION-479 | SG-HARN-EXECUTION-480 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-482 | SG-HARN-EXECUTION-479, SG-HARN-EXECUTION-137 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-237 | SG-HARN-EXECUTION-234 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-157 | SG-HARN-EXECUTION-271, SG-HARN-EXECUTION-137 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-157.1 | SG-HARN-EXECUTION-271, SG-HARN-EXECUTION-137 | SG-HARN-EXECUTION-157 unit 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-162 | SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-029 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-180 | SG-HARN-EXECUTION-137, SG-HARN-TOPOLOGY-030 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-180.1 | SG-HARN-EXECUTION-137, SG-HARN-TOPOLOGY-030 | SG-HARN-EXECUTION-180 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-180.2 | SG-HARN-EXECUTION-137, SG-HARN-TOPOLOGY-030 | SG-HARN-EXECUTION-180 unit 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-358 | SG-HARN-EXECUTION-161, SG-HARN-REPORTING-052 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-358.1 | SG-HARN-EXECUTION-161, SG-HARN-REPORTING-052 | SG-HARN-EXECUTION-358 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-044 | SG-FND-NAMING-005, SG-HARN-EXECUTION-693 |  |  | superseded.md row retained |
| SG-CNT-COLLECTION-117.1 | SG-CNT-COLLECTION-117 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-120.1 | SG-CNT-COLLECTION-120 |  | counters_linux_pmu_seam_test::pmu.embedded_tables | active EARS requirement |
| SG-CNT-COLLECTION-153.1 | SG-CNT-COLLECTION-153 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-170.1 | SG-CNT-COLLECTION-170 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-312.1 | SG-HARN-EXECUTION-312, SG-HARN-EXECUTION-315 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-117.2 | SG-CNT-COLLECTION-117 |  | counters_linux_pmu_seam_test::pmu.encodable_rows | mapped through historical Moved IDs row to current covering record |
| SG-CNT-PROBE-031.1 | SG-CNT-PROBE-031 |  | counters_limit_source_test::probe.limit_field_and_count | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-041.1 | SG-HARN-TOPOLOGY-041 |  | harness_group_report_test::topology.group_record | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-046.1 | SG-HUNT-CORE-046 |  | harness_host_record_test::record.one_per_type | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-055.1 | SG-HUNT-CORE-055 |  | harness_host_record_test::record.size_cap | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-062.1 | SG-HUNT-CORE-062 |  | harness_host_record_check_test::record.check_stale | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-067.1 | SG-HUNT-CORE-067 |  | harness_host_record_check_test::record.check_verdicts | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-149.1 | SG-HUNT-CORE-149 |  | harness_json_report_test::json.context_placement | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-173.1 | SG-HUNT-CORE-173 |  | harness_json_schema_test::json.schema_stamp | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-216.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-129.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-447.1 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-321.1 | SG-CNT-PROBE-043.2, SG-HARN-EXECUTION-511.2, SG-HARN-EXECUTION-693 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-488.1 | SG-HARN-EXECUTION-688, SG-HARN-EXECUTION-693 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-007.1 | SG-FND-NAMING-005 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-494.1 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014, SG-HARN-EXECUTION-675 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-514.1 | SG-HARN-EXECUTION-675, SG-FND-PROSE-009 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-121.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-077.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-337.1 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-338.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-381.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-299.1 | SG-HARN-EXECUTION-328, SG-HARN-COMPARISON-028 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-447.3 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-509.1 | SG-HARN-EXECUTION-328, SG-HARN-EXECUTION-638 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-432.1 | SG-HARN-EXECUTION-675, SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-696, SG-HARN-EXECUTION-511.2, SG-HARN-COMPARISON-029 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-229.1 |  | SG-HUNT-CORE-229 units 0, 1, 2, 3 |  | superseded.md row retained |
| SG-HARN-EXECUTION-601.2 | SG-HARN-EXECUTION-643 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-601.3 | SG-HARN-EXECUTION-642, SG-HARN-EXECUTION-648 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-080.2 | SG-HARN-EXECUTION-655 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-111.1 | SG-HARN-EXECUTION-656, SG-HARN-EXECUTION-686 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-129.1 | SG-HARN-EXECUTION-700 |  | rdct_migrated_cases::migrated.exec.pr_body_fields | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-009.1 |  | SG-HUNT-BUDGETS-009 units 0, 1 |  | superseded.md row retained |
| SG-HUNT-BUDGETS-054.2 | SG-HARN-EXECUTION-662 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-060.1 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-098.1 |  | SG-HUNT-CORE-098 units 0, 1, 2, 3 |  | superseded.md row retained |
| SG-HUNT-CORE-148.1 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-171.1 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-225.2 | SG-HUNT-CORE-173 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-229.2 |  | SG-HUNT-CORE-229 units 0, 1, 2, 3 |  | superseded.md row retained |
| SG-HUNT-CORE-229.3 |  | SG-HUNT-CORE-229 units 0, 1, 2, 3 |  | superseded.md row retained |
| SG-HUNT-CORE-230.1 | SG-HARN-EXECUTION-328, SG-HARN-EXECUTION-638 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-230.2 | SG-HARN-EXECUTION-328, SG-HARN-EXECUTION-638 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-230.3 | SG-HARN-EXECUTION-328, SG-HARN-EXECUTION-638 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-049.1 |  | SG-HUNT-BUDGETS-049 units 0, 1 |  | superseded.md row retained |
| SG-CNT-COLLECTION-163.2 |  | SG-CNT-COLLECTION-163 units 0, 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-017.1 |  | SG-HARN-COMPARISON-017 units 0, 1, 2 |  | superseded.md row retained |
| SG-HARN-COMPARISON-017.2 |  | SG-HARN-COMPARISON-017 units 0, 1, 2 |  | superseded.md row retained |
| SG-HARN-EXECUTION-469.1 | SG-HARN-EXECUTION-350, SG-CNT-METRICS-038 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-469.2 | SG-HARN-EXECUTION-350, SG-CNT-METRICS-038, SG-HARN-EXECUTION-668 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-476.1 | SG-HARN-EXECUTION-513, SG-HARN-EXECUTION-513.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-102.1 | SG-HARN-EXECUTION-688 |  | rdct_migrated_cases::migrated.test.hygiene | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-104.1 | SG-HARN-EXECUTION-555, SG-HARN-EXECUTION-700 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-073.1 | SG-CNT-COLLECTION-137, SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-688 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-074.1 | SG-CNT-COLLECTION-137 |  | rdct_migrated_cases::migrated.coverage.touched_scope | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-074.2 |  | SG-HUNT-CORE-074 units 0, 1, 2, 3, 4 |  | superseded.md row retained |
| SG-HUNT-CORE-074.3 |  | SG-HUNT-CORE-074 units 0, 1, 2, 3, 4 |  | superseded.md row retained |
| SG-HUNT-CORE-074.4 | SG-HARN-EXECUTION-695, SG-HARN-COMPARISON-015 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-107.1 | SG-HARN-EXECUTION-688 | SG-HARN-EXECUTION-589 unit 0 |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-231.2 | SG-CNT-COLLECTION-166, SG-HUNT-CORE-200 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-143.1 | SG-CNT-COLLECTION-142, SG-CNT-COLLECTION-123 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-143.2 | SG-CNT-COLLECTION-091, SG-CNT-COLLECTION-142.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-143.3 | SG-CNT-COLLECTION-137 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-143.4 | SG-CNT-COLLECTION-139.2, SG-CNT-COLLECTION-124 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-176.2 | SG-CNT-COLLECTION-137 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-176.3 | SG-CNT-COLLECTION-138 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-METRICS-040.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-METRICS-040.2 | SG-HARN-EXECUTION-656 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-017.1 | SG-HUNT-BUDGETS-312 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-017.2 | SG-HUNT-BUDGETS-312 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-022.1 | SG-CNT-COLLECTION-012 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-023.1 | SG-HUNT-BUDGETS-319 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-023.2 | SG-HUNT-BUDGETS-319 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-028.1 | SG-HUNT-BUDGETS-028 |  | rdct_migrated_cases::migrated.hunt.prepush_test_presets, rdct_migrated_cases::migrated.hunt.prepush_preset | active EARS requirement |
| SG-HUNT-BUDGETS-034.1 | SG-HUNT-BUDGETS-334, SG-CNT-COLLECTION-108, SG-CNT-COLLECTION-001 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-037.1 | SG-HUNT-BUDGETS-326.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-040.1 | SG-CNT-COLLECTION-137, SG-HARN-EXECUTION-656 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-040.2 | SG-HARN-EXECUTION-695, SG-HARN-COMPARISON-015 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-047.1 | SG-HARN-REPORTING-185, SG-HUNT-BUDGETS-331.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-058.1 | SG-HARN-EXECUTION-328 | SG-HUNT-BUDGETS-058 units 0, 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-026.1 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-026.2 | SG-HARN-REPORTING-199 | SG-HUNT-CORE-026 units 0, 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-027.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-068.1 | SG-HARN-EXECUTION-352 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-070.1 | SG-HARN-EXECUTION-693, SG-HARN-EXECUTION-029, SG-CNT-COLLECTION-036 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-071.1 | SG-HARN-EXECUTION-511.2, SG-CNT-PROBE-043.2 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-071.2 |  | SG-HUNT-CORE-071 units 0, 1, 2 |  | superseded.md row retained |
| SG-HUNT-CORE-073.1 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-073.2 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 | SG-HUNT-CORE-073 units 0, 1, 2 |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-076.1 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-059 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-082.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-100.1 |  |  |  | superseded.md row retained |
| SG-HUNT-CORE-118.1 | SG-HARN-COMPARISON-028, SG-HARN-EXECUTION-328 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-136.1 | SG-HARN-EXECUTION-688 |  | rdct_migrated_cases::migrated.test.hygiene | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-142.1 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-125 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-165.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-185.1 | SG-HARN-EXECUTION-511.2, SG-CNT-PROBE-043.2 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-188.1 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-191.1 | SG-FND-CONTRACTS-001, SG-FND-CONTRACTS-027 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-193.1 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-059 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-206.1 |  | SG-HUNT-CORE-206 units 0, 1, 2, 3, 4 |  | superseded.md row retained |
| SG-HUNT-CORE-206.2 |  | SG-HUNT-CORE-206 units 0, 1, 2, 3, 4 |  | superseded.md row retained |
| SG-HUNT-CORE-227.1 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-227.2 |  | SG-HUNT-CORE-227 units 0, 1, 2; SG-HUNT-CORE-098 units 0, 1, 2, 3 |  | superseded.md row retained |
| SG-HUNT-CORE-227.3 | SG-HARN-EXECUTION-551.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-232.2 | SG-HUNT-CORE-232 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-063.1 | SG-CNT-COLLECTION-010, SG-HARN-EXECUTION-352, SG-HUNT-CORE-420, SG-HARN-COMPARISON-015 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-210.1 | SG-HUNT-CORE-421 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-210.2 | SG-HUNT-CORE-421 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REGISTRATION-022.1 | SG-HARN-REGISTRATION-022 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REGISTRATION-022.2 | SG-HARN-REGISTRATION-022 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REGISTRATION-022.3 | SG-HARN-REGISTRATION-016, SG-HARN-REGISTRATION-014 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REGISTRATION-026.1 | SG-HARN-EXECUTION-328 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REGISTRATION-026.2 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REGISTRATION-027.1 | SG-HARN-EXECUTION-114 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REGISTRATION-027.2 | SG-DOC-MAINPAGE-017 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-025.1 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-028.1 | SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-551.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-034.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-695, SG-HARN-EXECUTION-656 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-070.1 | SG-HARN-TOPOLOGY-070 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-075.1 | SG-DOC-MAINPAGE-017, SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-072.1 | SG-DOC-MAINPAGE-017 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-074.1 | SG-HARN-EXECUTION-074, SG-HARN-EXECUTION-171, SG-HARN-REGISTRATION-016 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-078.1 | SG-HARN-EXECUTION-695 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-079.1 | SG-HARN-EXECUTION-699, SG-HARN-EXECUTION-042, SG-CNT-COLLECTION-036 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-109.1 | SG-HARN-EXECUTION-697 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-109.2 | SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-551.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-110.1 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-001 | SG-HUNT-BUDGETS-301 |  | rdct_migrated_cases::migrated.hunt.build_parallel | superseded.md row retained |
| SG-HUNT-BUDGETS-003 | SG-HUNT-BUDGETS-302 |  | rdct_migrated_cases::migrated.hunt.registration_processors | superseded.md row retained |
| SG-HUNT-BUDGETS-004 | SG-HUNT-BUDGETS-303 |  | rdct_migrated_cases::migrated.hunt.registration_resource_lock | superseded.md row retained |
| SG-HUNT-BUDGETS-005 | SG-HUNT-BUDGETS-304, SG-HUNT-BUDGETS-304.1 |  | rdct_migrated_cases::migrated.hunt.registration_no_repeat, rdct_migrated_cases::migrated.hunt.registration_until_pass | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-006 | SG-HUNT-BUDGETS-305 |  | rdct_migrated_cases::migrated.hunt.preset_launcher | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-011 | SG-HUNT-BUDGETS-306 |  | rdct_migrated_cases::migrated.hunt.ci_env_unset | superseded.md row retained |
| SG-HUNT-BUDGETS-012 | SG-HUNT-BUDGETS-307 |  | rdct_migrated_cases::migrated.hunt.preset_ci_ubuntu_test | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-013 | SG-HUNT-BUDGETS-308 |  | rdct_migrated_cases::migrated.hunt.preset_ci_ubuntu | superseded.md row retained |
| SG-HUNT-BUDGETS-014 | SG-HUNT-BUDGETS-309 |  | rdct_migrated_cases::migrated.hunt.job_test_steps | superseded.md row retained |
| SG-HUNT-BUDGETS-015 | SG-HUNT-BUDGETS-310 |  | rdct_migrated_cases::migrated.hunt.job_static_analysis | superseded.md row retained |
| SG-HUNT-BUDGETS-016 | SG-HUNT-BUDGETS-311 |  | rdct_migrated_cases::migrated.hunt.analyzer_finding | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-017 | SG-HUNT-BUDGETS-312 |  | rdct_migrated_cases::migrated.hunt.cache_scope | superseded.md row retained |
| SG-HUNT-BUDGETS-018 | SG-HUNT-BUDGETS-313 |  | rdct_migrated_cases::migrated.hunt.analyzer_shards | superseded.md row retained |
| SG-HUNT-BUDGETS-019 | SG-HUNT-BUDGETS-314 |  | rdct_migrated_cases::migrated.hunt.matrix_entries | superseded.md row retained |
| SG-HUNT-BUDGETS-020 | SG-HUNT-BUDGETS-315, SG-HUNT-BUDGETS-315.1 |  | rdct_migrated_cases::migrated.hunt.matrix_directory, rdct_migrated_cases::migrated.hunt.matrix_jobs | superseded.md row retained |
| SG-HUNT-BUDGETS-021 | SG-HUNT-BUDGETS-316 |  | rdct_migrated_cases::migrated.hunt.matrix_processors | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-022 | SG-HUNT-BUDGETS-317, SG-HUNT-BUDGETS-317.1 |  | rdct_migrated_cases::migrated.hunt.matrix_checks, rdct_migrated_cases::migrated.hunt.matrix_probe_once | superseded.md row retained |
| SG-HUNT-BUDGETS-023 | SG-HUNT-BUDGETS-318, SG-HUNT-BUDGETS-319 |  | rdct_migrated_cases::migrated.hunt.matrix_lane_value, rdct_migrated_cases::migrated.hunt.lane_compiler_version | superseded.md row retained |
| SG-HUNT-BUDGETS-025 | SG-HUNT-BUDGETS-320 |  | rdct_migrated_cases::migrated.hunt.tier_one_label | superseded.md row retained |
| SG-HUNT-BUDGETS-026 | SG-HUNT-BUDGETS-321 |  | rdct_migrated_cases::migrated.hunt.tier_lists | superseded.md row retained |
| SG-HUNT-BUDGETS-027 | SG-HUNT-BUDGETS-322 |  | rdct_migrated_cases::migrated.hunt.ci_no_label_filter | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-028 | SG-HUNT-BUDGETS-028, SG-HUNT-BUDGETS-028.1, SG-HUNT-BUDGETS-028.2 |  | rdct_migrated_cases::migrated.hunt.prepush_preset, rdct_migrated_cases::migrated.hunt.prepush_test_presets, rdct_migrated_cases::migrated.hunt.preset_dev_unused | active EARS requirement |
| SG-HUNT-BUDGETS-031 | SG-HUNT-BUDGETS-324, SG-HUNT-BUDGETS-324.1 |  | rdct_migrated_cases::migrated.hunt.timeout_fill, rdct_migrated_cases::migrated.hunt.timeout_keep_lower | superseded.md row retained |
| SG-HUNT-BUDGETS-033 | SG-HUNT-BUDGETS-325 |  | rdct_migrated_cases::migrated.hunt.budget_rows | superseded.md row retained |
| SG-HUNT-BUDGETS-034 | SG-HUNT-BUDGETS-334, SG-HUNT-BUDGETS-334.1, SG-HUNT-BUDGETS-334.2 |  | rdct_migrated_cases::migrated.hunt.no_ctest_timeout, rdct_migrated_cases::migrated.hunt.no_job_timeout, rdct_migrated_cases::migrated.hunt.ceiling_move | superseded.md row retained |
| SG-HUNT-BUDGETS-036 | SG-HUNT-BUDGETS-327 |  | rdct_migrated_cases::migrated.hunt.apt_cache | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-037 | SG-HUNT-BUDGETS-326, SG-HUNT-BUDGETS-326.1 |  | rdct_migrated_cases::migrated.hunt.install_time, rdct_migrated_cases::migrated.hunt.cache_miss_verdict | superseded.md row retained |
| SG-HUNT-BUDGETS-038 | SG-HUNT-BUDGETS-329 |  | rdct_migrated_cases::migrated.hunt.docs_needs | superseded.md row retained |
| SG-HUNT-BUDGETS-040 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-045 | SG-FND-PLATFORM-011 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-046 | SG-HUNT-BUDGETS-330 |  | rdct_migrated_cases::migrated.hunt.sanitizer_entries | superseded.md row retained |
| SG-HUNT-BUDGETS-047 | SG-HUNT-BUDGETS-331, SG-HUNT-BUDGETS-331.1 |  | rdct_migrated_cases::migrated.hunt.ci_test_set, rdct_migrated_cases::migrated.hunt.skip_rule_kept | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-048 | SG-CNT-METRICS-041, SG-HARN-EXECUTION-688, SG-HUNT-BUDGETS-304.1 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-050 | SG-HUNT-BUDGETS-332 |  | rdct_migrated_cases::migrated.hunt.quickstart_contract | superseded.md row retained |
| SG-HUNT-BUDGETS-057 | SG-HUNT-BUDGETS-333 |  | rdct_migrated_cases::migrated.hunt.change_scope_surface | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-058 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HUNT-CORE-003 | SG-HUNT-CORE-401, SG-HUNT-CORE-401.1, SG-HUNT-CORE-401.2, SG-CNT-COLLECTION-036, SG-HARN-EXECUTION-515 |  |  | superseded.md row retained |
| SG-HUNT-CORE-025 | SG-HUNT-CORE-402 |  | rdct_migrated_cases::migrated.hunt.two_stage_scope | superseded.md row retained |
| SG-HUNT-CORE-026 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-327, SG-HARN-EXECUTION-169 |  |  | superseded.md row retained |
| SG-HUNT-CORE-027 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HUNT-CORE-028 | SG-HARN-EXECUTION-125 |  |  | superseded.md row retained |
| SG-HUNT-CORE-035 | SG-HARN-EXECUTION-354, SG-HARN-EXECUTION-688, SG-CNT-PROBE-043.2 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-036 | SG-HARN-EXECUTION-308, SG-HARN-EXECUTION-687 |  |  | superseded.md row retained |
| SG-HUNT-CORE-068 | SG-HARN-EXECUTION-515, SG-HUNT-CORE-174 |  |  | superseded.md row retained |
| SG-HUNT-CORE-070 | SG-CNT-METRICS-041, SG-HARN-EXECUTION-693, SG-HUNT-CORE-403 |  |  | superseded.md row retained |
| SG-HUNT-CORE-071 | SG-HARN-EXECUTION-511.2, SG-CNT-PROBE-043.2, SG-HARN-GRAPH-027 |  |  | superseded.md row retained |
| SG-HUNT-CORE-073 | SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031, SG-HARN-EXECUTION-169 |  |  | superseded.md row retained |
| SG-HUNT-CORE-076 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-059, SG-HUNT-CORE-404 |  |  | superseded.md row retained |
| SG-HUNT-CORE-077 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1, SG-HUNT-CORE-405 |  |  | superseded.md row retained |
| SG-HUNT-CORE-079 | SG-HUNT-CORE-412 |  | rdct_migrated_cases::migrated.hunt.identity_tokens | superseded.md row retained |
| SG-HUNT-CORE-082 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HUNT-CORE-091 | SG-HUNT-CORE-406 |  | rdct_migrated_cases::migrated.hunt.reverts_present | superseded.md row retained |
| SG-HUNT-CORE-092 | SG-HUNT-CORE-407, SG-HUNT-CORE-407.1 |  | rdct_migrated_cases::migrated.hunt.test_setenv, rdct_migrated_cases::migrated.hunt.coverage_scan | superseded.md row retained |
| SG-HUNT-CORE-100 | SG-HUNT-CORE-408 |  | rdct_migrated_cases::migrated.hunt.loop_shape | superseded.md row retained |
| SG-HUNT-CORE-116 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HUNT-CORE-118 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HUNT-CORE-119 | SG-HUNT-CORE-410 |  | rdct_migrated_cases::migrated.hunt.flag_options | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-120 | SG-HUNT-CORE-404 |  | rdct_migrated_cases::migrated.hunt.maybe_unused | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-123 | SG-HUNT-CORE-411 |  | rdct_migrated_cases::migrated.hunt.parser_exit | superseded.md row retained |
| SG-HUNT-CORE-132 | SG-CNT-COLLECTION-137 |  |  | superseded.md row retained |
| SG-HUNT-CORE-136 | SG-HUNT-CORE-407, SG-HUNT-CORE-413 |  | rdct_migrated_cases::migrated.hunt.test_setenv, rdct_migrated_cases::migrated.hunt.child_environment | superseded.md row retained |
| SG-HUNT-CORE-137 | SG-HARN-EXECUTION-687 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-142 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-125, SG-HARN-EXECUTION-114 |  |  | superseded.md row retained |
| SG-HUNT-CORE-144 |  |  |  | superseded.md row retained |
| SG-HUNT-CORE-162 | SG-HARN-EXECUTION-511.2, SG-CNT-PROBE-043.2, SG-HARN-GRAPH-027 |  |  | superseded.md row retained |
| SG-HUNT-CORE-164 | SG-HUNT-CORE-415 |  | rdct_migrated_cases::migrated.hunt.nps_records | superseded.md row retained |
| SG-HUNT-CORE-165 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HUNT-CORE-166 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HUNT-CORE-185 | SG-HARN-EXECUTION-511.2, SG-HUNT-CORE-175 |  |  | superseded.md row retained |
| SG-HUNT-CORE-188 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HUNT-CORE-189 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HUNT-CORE-191 | SG-HUNT-CORE-416 |  | rdct_migrated_cases::migrated.hunt.setting_table | superseded.md row retained |
| SG-HUNT-CORE-193 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-404, SG-HUNT-CORE-059 |  |  | superseded.md row retained |
| SG-HUNT-CORE-196 | SG-HUNT-CORE-417 |  | rdct_migrated_cases::migrated.hunt.phase_runs | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-206 | SG-HUNT-CORE-418 |  | rdct_migrated_cases::migrated.hunt.accessor_scope | superseded.md row retained |
| SG-HUNT-CORE-226 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-018 |  |  | superseded.md row retained |
| SG-HUNT-CORE-227 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-327, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HUNT-CORE-228 | SG-DOC-MAINPAGE-018, SG-HARN-EXECUTION-169 |  |  | superseded.md row retained |
| SG-HUNT-CORE-234 | SG-FND-PROSE-001 |  |  | superseded.md row retained |
| SG-HUNT-CORE-063 | SG-HUNT-CORE-420 |  | rdct_migrated_cases::migrated.hunt.check_scope | superseded.md row retained |
| SG-HUNT-CORE-094 | SG-HUNT-CORE-101, SG-HARN-GRAPH-027 |  |  | superseded.md row retained |
| SG-HUNT-CORE-210 | SG-HARN-EXECUTION-244, SG-HUNT-CORE-421 |  |  | superseded.md row retained |
| SG-HUNT-CORE-095 | SG-HUNT-CORE-109 |  |  | superseded.md row retained |
| SG-HUNT-CORE-138 | SG-HUNT-CORE-422 |  | rdct_migrated_cases::migrated.hunt.user_text_data | superseded.md row retained |
| SG-HUNT-CORE-231.1 | SG-HARN-EXECUTION-675 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REPORTING-025 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-026 | SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REPORTING-027 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-028 | SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-029 | SG-HARN-EXECUTION-125 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-031 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-032 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-071 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-072 | SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-072.1 | SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 | SG-HARN-REPORTING-072 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-072.2 | SG-HARN-EXECUTION-551.1, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-074 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-074.1 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 | SG-HARN-REPORTING-074 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-075 | SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-079 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-080 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-080.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 | SG-HARN-REPORTING-080 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-080.2 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-144 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-146 | SG-DOC-MAINPAGE-018, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-147 | SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-148 | SG-HARN-EXECUTION-125 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-150 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-150.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 | SG-HARN-REPORTING-150 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-194 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-194.1 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018 | SG-HARN-REPORTING-194 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-194.2 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018 | SG-HARN-REPORTING-194 unit 2 |  | superseded.md row retained |
| SG-HARN-REPORTING-205 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-205.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 | SG-HARN-REPORTING-205 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-222 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-225 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-225.1 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031 | SG-HARN-REPORTING-225 unit 0 |  | superseded.md row retained |
| SG-HARN-REPORTING-034 | SG-HARN-EXECUTION-693 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-078 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-083 | SG-VND-SIMDJSON-014, SG-VND-QUILL-014 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-083.1 | SG-VND-SIMDJSON-014, SG-VND-QUILL-014 | SG-HARN-REPORTING-083 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-085 | SG-HARN-EXECUTION-305, SG-HARN-EXECUTION-710 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-154 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-157 | SG-HARN-EXECUTION-693, SG-HUNT-CORE-408 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-157.1 | SG-HARN-EXECUTION-693, SG-HUNT-CORE-408 | SG-HARN-REPORTING-157 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-202 | SG-HARN-EXECUTION-669 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-203 | SG-HARN-EXECUTION-648 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-137 | SG-HARN-EXECUTION-305, SG-HARN-EXECUTION-710, SG-HARN-EXECUTION-234 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-137.1 | SG-HARN-EXECUTION-305, SG-HARN-EXECUTION-710, SG-HARN-EXECUTION-234 | SG-HARN-REPORTING-137 unit 1 |  | superseded.md row retained |
| SG-HARN-REPORTING-180 | SG-HUNT-CORE-101 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-180.1 | SG-HUNT-CORE-101 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-180.2 | SG-HUNT-CORE-101 | SG-HARN-REPORTING-180 unit 2 |  | superseded.md row retained |
| SG-HARN-REPORTING-220 | SG-HARN-EXECUTION-238 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-220.1 | SG-HARN-EXECUTION-238 | SG-HARN-REPORTING-220 unit 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-012 |  |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-012.1 |  | SG-HARN-COMPARISON-012 unit 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-019 |  |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-027 | SG-HARN-EXECUTION-029 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-027.1 | SG-HARN-EXECUTION-029 | SG-HARN-COMPARISON-027 unit 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-027.2 | SG-HARN-EXECUTION-029 | SG-HARN-COMPARISON-027 unit 2 |  | superseded.md row retained |
| SG-HARN-COMPARISON-030 |  |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-030.1 |  | SG-HARN-COMPARISON-030 unit 1 |  | superseded.md row retained |
| SG-HARN-REGISTRATION-022 | SG-HARN-REGISTRATION-022 |  | rdct_migrated_cases::migrated.harness.h1_surface | active EARS requirement |
| SG-HARN-REGISTRATION-026 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-REGISTRATION-027 | SG-HARN-EXECUTION-114 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-025 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-031 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-026 | SG-DOC-MAINPAGE-018 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-027 | SG-DOC-MAINPAGE-017 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-028 | SG-HARN-EXECUTION-551.1, SG-HARN-EXECUTION-125 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-034 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-035 | SG-HARN-EXECUTION-693 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-070 | SG-HARN-TOPOLOGY-070 |  | rdct_migrated_cases::migrated.harness.rendezvous_seams | active EARS requirement |
| SG-HARN-TOPOLOGY-075 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-114, SG-DOC-MAINPAGE-018 |  |  | superseded.md row retained |
| SG-HARN-GRAPH-003 | SG-HARN-EXECUTION-328 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-GRAPH-028 | SG-CNT-COLLECTION-137, SG-FND-CONTRACTS-031 |  |  | superseded.md row retained |
| SG-HARN-GRAPH-028.1 | SG-CNT-COLLECTION-137, SG-FND-CONTRACTS-031 | SG-HARN-GRAPH-028 unit 0 |  | superseded.md row retained |
| SG-HARN-GRAPH-032 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018 |  |  | superseded.md row retained |
| SG-HARN-GRAPH-032.1 | SG-HARN-EXECUTION-169, SG-DOC-MAINPAGE-018 | SG-HARN-GRAPH-032 unit 1 |  | superseded.md row retained |
| SG-HARN-GRAPH-033 | SG-DOC-MAINPAGE-017, SG-DOC-MAINPAGE-019 |  |  | superseded.md row retained |
| SG-HARN-GRAPH-029 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-059 |  |  | superseded.md row retained |
| SG-HARN-GRAPH-029.1 | SG-HARN-EXECUTION-687, SG-HUNT-CORE-059 | SG-HARN-GRAPH-029 unit 1 |  | superseded.md row retained |
| SG-HARN-GRAPH-031 | SG-HARN-EXECUTION-669 |  |  | superseded.md row retained |
| SG-HARN-GRAPH-031.1 | SG-HARN-EXECUTION-669 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-036 | SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-039 | SG-HARN-EXECUTION-712 |  | rdct_migrated_cases::migrated.harness.probe_unit | superseded.md row retained |
| SG-HARN-COMPARISON-039.1 | SG-HARN-EXECUTION-712 | SG-HARN-COMPARISON-039 unit 1 | rdct_migrated_cases::migrated.harness.probe_unit | superseded.md row retained |
| SG-HARN-COMPARISON-039.2 | SG-HARN-EXECUTION-712 | SG-HARN-COMPARISON-039 unit 2 | rdct_migrated_cases::migrated.harness.probe_unit | superseded.md row retained |
| SG-HARN-COMPARISON-004.1 | SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-005 | SG-HARN-EXECUTION-608, SG-HARN-COMPARISON-015 |  | rdct_product_cases::product.coverage.marker_locations, rdct_product_cases::product.marker.count_84, rdct_product_cases::product.coverage.no_exclusions | active EARS requirement |
| SG-HARN-COMPARISON-005.3 | SG-HARN-EXECUTION-608, SG-HARN-COMPARISON-015 | SG-HARN-COMPARISON-005 unit 3 |  | superseded.md row retained |
| SG-HARN-COMPARISON-005.4 | SG-HARN-EXECUTION-608, SG-HARN-COMPARISON-015 | SG-HARN-COMPARISON-005 unit 4 | rdct_product_cases::product.coverage.marker_locations, rdct_product_cases::product.marker.count_84, rdct_product_cases::product.coverage.no_exclusions | active EARS requirement |
| SG-HARN-COMPARISON-009 | SG-HARN-COMPARISON-713 |  | rdct_migrated_cases::migrated.harness.check_tally | mapped through historical Moved IDs row to current covering record |
| SG-HARN-COMPARISON-009.1 | SG-HARN-COMPARISON-714 |  | rdct_migrated_cases::migrated.harness.tree_counters | superseded.md row retained |
| SG-HARN-COMPARISON-009.2 | SG-HARN-COMPARISON-715 |  | rdct_migrated_cases::migrated.harness.tree_exit | superseded.md row retained |
| SG-HARN-COMPARISON-010 |  |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-013 | SG-HARN-COMPARISON-028 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-013.1 | SG-HARN-COMPARISON-028 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-016 |  |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-016.1 |  | SG-HARN-COMPARISON-016 unit 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-018 | SG-HARN-COMPARISON-716 |  | rdct_migrated_cases::migrated.harness.repair_scope | superseded.md row retained |
| SG-HARN-COMPARISON-018.1 | SG-HARN-COMPARISON-716 | SG-HARN-COMPARISON-018 unit 1 | rdct_migrated_cases::migrated.harness.repair_scope | superseded.md row retained |
| SG-HARN-COMPARISON-018.2 | SG-HARN-COMPARISON-716 | SG-HARN-COMPARISON-018 unit 2 | rdct_migrated_cases::migrated.harness.repair_scope | superseded.md row retained |
| SG-HARN-COMPARISON-020 | SG-CNT-COLLECTION-137 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-022 | SG-HARN-COMPARISON-717 |  | rdct_migrated_cases::migrated.harness.cold_branches | superseded.md row retained |
| SG-HARN-COMPARISON-023 | SG-HARN-COMPARISON-718 |  | rdct_migrated_cases::migrated.harness.inconsistent_class | superseded.md row retained |
| SG-HARN-COMPARISON-024 | SG-HARN-COMPARISON-719 |  | rdct_migrated_cases::migrated.harness.branch_shortfall | superseded.md row retained |
| SG-HARN-COMPARISON-026 | SG-HARN-COMPARISON-720 |  | rdct_migrated_cases::migrated.harness.lane_record | superseded.md row retained |
| SG-HARN-COMPARISON-031 | SG-HARN-COMPARISON-721 |  | rdct_migrated_cases::migrated.harness.fix_cause | superseded.md row retained |
| SG-HARN-COMPARISON-031.1 | SG-HARN-COMPARISON-721 | SG-HARN-COMPARISON-031 unit 1 | rdct_migrated_cases::migrated.harness.fix_cause | superseded.md row retained |
| SG-HARN-COMPARISON-038 | SG-HARN-COMPARISON-041 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-038.1 | SG-HARN-COMPARISON-041 | SG-HARN-COMPARISON-038 unit 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-040 | SG-HARN-COMPARISON-029, SG-HARN-EXECUTION-712 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-040.1 | SG-HARN-COMPARISON-029, SG-HARN-EXECUTION-712 | SG-HARN-COMPARISON-040 unit 1 |  | superseded.md row retained |
| SG-HARN-COMPARISON-006.2 | SG-CNT-METRICS-041 |  |  | superseded.md row retained |
| SG-HARN-COMPARISON-007 | SG-HARN-COMPARISON-723 |  | rdct_migrated_cases::migrated.harness.sine_delta_type | superseded.md row retained |
| SG-HARN-COMPARISON-007.1 | SG-HARN-COMPARISON-723 | SG-HARN-COMPARISON-007 unit 1 | rdct_migrated_cases::migrated.harness.sine_delta_type | superseded.md row retained |
| SG-HARN-COMPARISON-007.2 | SG-HARN-COMPARISON-723 | SG-HARN-COMPARISON-007 unit 2 | rdct_migrated_cases::migrated.harness.sine_delta_type | superseded.md row retained |
| SG-HARN-COMPARISON-029.1 | SG-HARN-COMPARISON-724 |  | rdct_migrated_cases::migrated.harness.substitution_matrix | mapped through historical Moved IDs row to current covering record |
| SG-HARN-COMPARISON-005.1 | SG-HARN-EXECUTION-608, SG-HARN-COMPARISON-015 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-601.1 | SG-HARN-EXECUTION-725 |  | rdct_migrated_cases::migrated.harness.sanitizer_outcomes | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-077.2 | SG-HARN-EXECUTION-328 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-001 | SG-FND-NAMING-005 |  |  | superseded.md row retained |
| SG-FND-NAMING-002 | SG-FND-NAMING-301 |  | rdct_migrated_cases::migrated.foundation.object_text | superseded.md row retained |
| SG-FND-NAMING-003 | SG-FND-NAMING-302 |  | rdct_migrated_cases::migrated.foundation.sampling_figures | superseded.md row retained |
| SG-FND-NAMING-004 | SG-FND-NAMING-005 |  |  | superseded.md row retained |
| SG-FND-NAMING-007 | SG-FND-NAMING-304 |  | rdct_migrated_cases::migrated.foundation.bisectable | superseded.md row retained |
| SG-FND-NAMING-016 | SG-FND-NAMING-005, SG-FND-NAMING-301 |  |  | superseded.md row retained |
| SG-FND-NAMING-017 | SG-FND-NAMING-305 |  | rdct_migrated_cases::migrated.foundation.reference_update | superseded.md row retained |
| SG-FND-NAMING-018 | SG-FND-NAMING-306 |  | rdct_migrated_cases::migrated.foundation.qualification_sites | superseded.md row retained |
| SG-FND-NAMING-019 | SG-FND-NAMING-307 |  | rdct_migrated_cases::migrated.foundation.suppressions | superseded.md row retained |
| SG-FND-NAMING-021 | SG-FND-NAMING-308 |  | rdct_migrated_cases::migrated.foundation.baseline_record | superseded.md row retained |
| SG-FND-PLATFORM-017 | SG-FND-PLATFORM-309 |  | rdct_migrated_cases::migrated.foundation.platform_branch | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-022 | SG-FND-PLATFORM-310 |  | rdct_migrated_cases::migrated.foundation.build_surface | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-008 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |
| SG-FND-NAMING-013 | SG-FND-NAMING-311 |  | rdct_migrated_cases::migrated.foundation.naming_check | superseded.md row retained |
| SG-FND-NAMING-007.2 | SG-FND-NAMING-304 |  | rdct_migrated_cases::migrated.foundation.bisectable | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-017.1 | SG-FND-NAMING-305 |  | rdct_migrated_cases::migrated.foundation.reference_update | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-008.1 | SG-HARN-EXECUTION-328 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-008.2 | SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-001.1 | SG-FND-NAMING-005 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-007.3 | SG-FND-NAMING-304.1 |  | rdct_migrated_cases::migrated.foundation.whitespace_commit | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-008.4 | SG-CNT-COLLECTION-164 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-010.0 | SG-FND-NAMING-010 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-009.2 | SG-FND-NAMING-010 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-009.4 | SG-FND-NAMING-011 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-012.3 | SG-FND-NAMING-014 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-015.2 | SG-FND-NAMING-015, SG-HARN-EXECUTION-689 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-016.1 | SG-FND-NAMING-312 |  | rdct_migrated_cases::migrated.foundation.deprecated_alias | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-016.3 | SG-FND-PLATFORM-019 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-020.1 | SG-FND-NAMING-020 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-001.1 | SG-FND-PLATFORM-008 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-010.1 | SG-FND-PLATFORM-010 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-014.1 | SG-FND-PLATFORM-014 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-014.2 | SG-FND-PLATFORM-014 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-017.0 | SG-FND-PLATFORM-309 |  | rdct_migrated_cases::migrated.foundation.platform_branch | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-017.1 | SG-FND-PLATFORM-309 |  | rdct_migrated_cases::migrated.foundation.platform_branch | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-143 | SG-CNT-COLLECTION-091, SG-CNT-COLLECTION-142, SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |
| SG-CNT-COLLECTION-171 | SG-CNT-COLLECTION-132 |  |  | superseded.md row retained |
| SG-CNT-COLLECTION-176 | SG-CNT-COLLECTION-137, SG-CNT-COLLECTION-139.2, SG-CNT-COLLECTION-138 |  |  | superseded.md row retained |
| SG-CNT-METRICS-040 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-656 |  |  | superseded.md row retained |
| SG-CNT-PROBE-004 | SG-HARN-EXECUTION-680 |  |  | superseded.md row retained |
| SG-CNT-PROBE-040 | SG-HARN-EXECUTION-114, SG-HARN-EXECUTION-551.1 |  |  | superseded.md row retained |
| SG-CNT-COLLECTION-104.1 |  |  |  | superseded.md row retained |
| SG-CNT-COLLECTION-176.1 | SG-HARN-COMPARISON-015, SG-HARN-EXECUTION-608 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-PROBE-045.1 | SG-CNT-COLLECTION-137, SG-HARN-COMPARISON-719, SG-HARN-EXECUTION-608 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-163.1 | SG-HARN-EXECUTION-328 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-PROBE-037.3 | SG-HARN-EXECUTION-648 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-009.5 | SG-FND-NAMING-009 | SG-FND-NAMING-009 unit 5 |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-012.2 | SG-FND-NAMING-012 | SG-FND-NAMING-012 unit 2 |  | mapped through historical Moved IDs row to current covering record |
| SG-FND-PLATFORM-014.3 | SG-FND-PLATFORM-014 | SG-FND-PLATFORM-014 unit 3 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-COMPARISON-003 | SG-HARN-COMPARISON-003 |  | rdct_store_gate::coverage_switch_lines | active EARS requirement |
| SG-HARN-COMPARISON-003.1 | SG-HARN-COMPARISON-003.1 |  | rdct_store_gate::coverage_gap_line | active EARS requirement |
| SG-HARN-COMPARISON-011 | SG-HARN-COMPARISON-011 |  | rdct_store_gate::coverage_switch_lines | active EARS requirement |
| SG-HARN-COMPARISON-011.1 | SG-HARN-COMPARISON-011.1 |  | rdct_store_gate::coverage_branch_allowance | active EARS requirement |
| SG-HARN-COMPARISON-015 | SG-HARN-COMPARISON-015 |  | rdct_product_cases::product.coverage.no_exclusions | active EARS requirement |
| SG-HARN-COMPARISON-015.1 | SG-HARN-COMPARISON-015 | SG-HARN-COMPARISON-015 unit 1 | rdct_product_cases::product.coverage.no_exclusions | mapped through historical Moved IDs row to current covering record |
| SG-HARN-COMPARISON-015.2 | SG-HARN-COMPARISON-015 | SG-HARN-COMPARISON-015 unit 2 | rdct_product_cases::product.coverage.no_exclusions | mapped through historical Moved IDs row to current covering record |
| SG-HARN-COMPARISON-028.2 | SG-HARN-COMPARISON-028 | SG-HARN-COMPARISON-028 unit 2 | rdct_product_cases::product.seam.internal | mapped through historical Moved IDs row to current covering record |
| SG-HARN-COMPARISON-028.3 | SG-HARN-COMPARISON-028 | SG-HARN-COMPARISON-028 unit 3 | rdct_product_cases::product.seam.internal | superseded.md row retained |
| SG-HARN-COMPARISON-028.4 | SG-HARN-COMPARISON-028 | SG-HARN-COMPARISON-028 unit 4 | rdct_product_cases::product.seam.internal | superseded.md row retained |
| SG-HARN-COMPARISON-029.2 | SG-HARN-COMPARISON-029 | SG-HARN-COMPARISON-029 unit 2 | rdct_product_cases::product.tests.no_sleep_clock | superseded.md row retained |
| SG-HARN-COMPARISON-029.3 | SG-HARN-COMPARISON-029 | SG-HARN-COMPARISON-029 unit 3 | rdct_product_cases::product.tests.no_sleep_clock | superseded.md row retained |
| SG-HARN-COMPARISON-041 | SG-HARN-COMPARISON-041 |  | foundation_docs::comparison.probe_unit_record | active EARS requirement |
| SG-HARN-COMPARISON-041.1 | SG-HARN-COMPARISON-041.1 |  | foundation_docs::comparison.probe_unit_record | active EARS requirement |
| SG-HARN-EXECUTION-074 | SG-HARN-EXECUTION-074 |  | rdct_product_cases::product.naming.clean | active EARS requirement |
| SG-HARN-EXECUTION-074.2 | SG-HARN-EXECUTION-074.2 |  | rdct_product_cases::product.naming.clean | active EARS requirement |
| SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-125 |  | rdct_product_cases::product.drift.sections | active EARS requirement |
| SG-HARN-EXECUTION-125.1 | SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-125 unit 1 | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-125.2 | SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-125 unit 2 | rdct_product_cases::product.drift.sections | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-125.3 | SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-125 unit 3 | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-125.4 | SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-125 unit 4 | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-125.5 | SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-125 unit 5 | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-125.6 | SG-HARN-EXECUTION-125.6 |  | rdct_product_cases::product.drift.section_cap | active EARS requirement |
| SG-HARN-EXECUTION-125.7 | SG-HARN-EXECUTION-125 | SG-HARN-EXECUTION-125 unit 7 | rdct_product_cases::product.drift.sections | superseded.md row retained |
| SG-HARN-EXECUTION-154 |  |  |  | retired process text; no durable coverage |
| SG-HARN-EXECUTION-158.1 | SG-HARN-EXECUTION-158 | SG-HARN-EXECUTION-158 unit 1 |  | superseded.md row retained |
| SG-HARN-EXECUTION-169.2 | SG-HARN-EXECUTION-169 | SG-HARN-EXECUTION-169 unit 2 | rdct_product_cases::product.drift.sections | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-171 | SG-HARN-EXECUTION-171 |  | rdct_product_cases::product.naming.clean | active EARS requirement |
| SG-HARN-EXECUTION-171.1 | SG-HARN-EXECUTION-171 | SG-HARN-EXECUTION-171 unit 1 | rdct_product_cases::product.naming.clean | superseded.md row retained |
| SG-HARN-EXECUTION-184 | SG-HARN-EXECUTION-184 |  | harness_execution_context_test::ctx.last_access | active EARS requirement |
| SG-HARN-EXECUTION-184.1 | SG-HARN-EXECUTION-184 | SG-HARN-EXECUTION-184 unit 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-184.2 | SG-HARN-EXECUTION-184.2 |  | harness_execution_context_test::ctx.last_access | active EARS requirement |
| SG-HARN-EXECUTION-298 | SG-HARN-EXECUTION-298 |  | rdct_product_cases::product.drift.option_row_move | active EARS requirement |
| SG-HARN-EXECUTION-298.1 | SG-HARN-EXECUTION-298 | SG-HARN-EXECUTION-298 unit 1 | rdct_product_cases::product.drift.option_row_move | superseded.md row retained |
| SG-HARN-EXECUTION-301 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | superseded.md row retained |
| SG-HARN-EXECUTION-322.1 | SG-HARN-EXECUTION-322 | SG-HARN-EXECUTION-322 unit 1 |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-327 | SG-HARN-EXECUTION-327 |  | rdct_product_cases::product.example.hunt_rank_gate | active EARS requirement |
| SG-HARN-EXECUTION-327.1 | SG-HARN-EXECUTION-327 | SG-HARN-EXECUTION-327 unit 1 | rdct_product_cases::product.example.hunt_rank_gate | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-328 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | active EARS requirement |
| SG-HARN-EXECUTION-513 | SG-HARN-EXECUTION-513 |  | foundation_docs::naming.hard_gate_list | active EARS requirement |
| SG-HARN-EXECUTION-553 | SG-HARN-EXECUTION-553 |  | foundation_docs::contracts.amended_line | active EARS requirement |
| SG-HARN-EXECUTION-560 | SG-HARN-EXECUTION-560 |  | rdct_product_cases::product.marker.count_84 | active EARS requirement |
| SG-HARN-EXECUTION-568 | SG-HARN-EXECUTION-568 |  | rdct_product_cases::product.counters.limit_state_scope | active EARS requirement |
| SG-HARN-EXECUTION-568.1 | SG-HARN-EXECUTION-568.1 |  | rdct_product_cases::product.counters.thread_rule_comment | active EARS requirement |
| SG-HARN-EXECUTION-588 | SG-HARN-EXECUTION-588 |  | foundation_docs::mainpage.counter_acceptance | active EARS requirement |
| SG-HARN-EXECUTION-608 | SG-HARN-EXECUTION-608 |  | rdct_product_cases::product.marker.count_84 | active EARS requirement |
| SG-HARN-EXECUTION-630 | SG-HARN-EXECUTION-625, SG-CNT-COLLECTION-035 |  | rdct_product_cases::product.presets.inheritance | superseded.md row retained |
| SG-HARN-EXECUTION-630.1 | SG-HARN-EXECUTION-625, SG-CNT-COLLECTION-035 |  | rdct_product_cases::product.presets.inheritance | superseded.md row retained |
| SG-HARN-REPORTING-151 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | superseded.md row retained |
| SG-HARN-REPORTING-195 | SG-HARN-REPORTING-195 |  | report_shape_jitter_sample::sample | active EARS requirement |
| SG-HUNT-BUDGETS-008 | SG-HUNT-BUDGETS-008 |  | rdct_product_cases::product.ci.ccache | active EARS requirement |
| SG-HUNT-BUDGETS-008.1 | SG-HUNT-BUDGETS-008 | SG-HUNT-BUDGETS-008 unit 1 | rdct_product_cases::product.ci.ccache | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-BUDGETS-029 | SG-HUNT-BUDGETS-029 |  | rdct_product_cases::product.prepush.step_order | active EARS requirement |
| SG-HUNT-BUDGETS-035 | SG-HUNT-BUDGETS-035 |  | rdct_product_cases::product.ci.dnf_cache | active EARS requirement |
| SG-HUNT-BUDGETS-039 | SG-HUNT-BUDGETS-039 |  | rdct_product_cases::product.ci.concurrency | active EARS requirement |
| SG-HUNT-BUDGETS-043 | SG-HUNT-BUDGETS-043 |  | rdct_store_gate::coverage_tool_failure | active EARS requirement |
| SG-HUNT-BUDGETS-044 | SG-HUNT-BUDGETS-044 |  | rdct_product_cases::product.ci.coverage_parallel | active EARS requirement |
| SG-HUNT-CORE-225 | SG-HUNT-CORE-173, SG-HARN-REPORTING-045 |  |  | superseded.md row retained |
| SG-HUNT-CORE-225.1 | SG-HUNT-CORE-173 | SG-HUNT-CORE-225 unit 1 |  | superseded.md row retained |

### pr_text: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-HARN-EXECUTION-487 |  |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-054.1 | SG-HARN-EXECUTION-700, SG-HARN-EXECUTION-662 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-105.1 |  | SG-HUNT-CORE-105 units 0, 1 |  | superseded.md row retained |

### pre-lane-step: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-HARN-EXECUTION-618 | SG-HARN-EXECUTION-631, SG-HARN-EXECUTION-632, SG-HARN-EXECUTION-633, SG-HARN-EXECUTION-634, SG-HARN-EXECUTION-635, SG-HARN-EXECUTION-639 |  | rdct_migrated_cases::migrated.acceptance.first_pass, rdct_migrated_cases::migrated.acceptance.second_pass, rdct_migrated_cases::migrated.acceptance.carried_figure, rdct_migrated_cases::migrated.acceptance.pinned_count, rdct_migrated_cases::migrated.acceptance.pinned_shape, rdct_migrated_cases::migrated.acceptance.step_exit | superseded.md row retained |
| SG-HARN-EXECUTION-562 | SG-HARN-EXECUTION-636, SG-HARN-EXECUTION-637 |  | rdct_migrated_cases::migrated.presquash.tree_scope, rdct_migrated_cases::migrated.presquash.checks | superseded.md row retained |
| SG-HARN-EXECUTION-563 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014, SG-FND-PROSE-024, SG-FND-PROSE-025 |  | rdct_migrated_cases::migrated.commit.identity, rdct_migrated_cases::migrated.commit.footer | superseded.md row retained |
| SG-HARN-EXECUTION-577 | SG-HARN-EXECUTION-638, SG-HARN-EXECUTION-328 |  | rdct_migrated_cases::migrated.version.quoted_lines | superseded.md row retained |
| SG-HARN-EXECUTION-593 | SG-HARN-EXECUTION-640, SG-HARN-EXECUTION-641 |  | rdct_migrated_cases::migrated.measurement.provenance, rdct_migrated_cases::migrated.measurement.build_head | superseded.md row retained |
| SG-HARN-EXECUTION-601 | SG-HARN-EXECUTION-642, SG-HARN-EXECUTION-643, SG-HARN-EXECUTION-644 |  | rdct_migrated_cases::migrated.sanitizer.verdict, rdct_migrated_cases::migrated.sanitizer.blocked_head, rdct_migrated_cases::migrated.sanitizer.red_fields | superseded.md row retained |
| SG-HARN-GRAPH-030 | SG-HARN-EXECUTION-645, SG-HARN-EXECUTION-646, SG-HARN-EXECUTION-647 |  | rdct_migrated_cases::migrated.graph.acceptance_node_order, rdct_migrated_cases::migrated.graph.acceptance_boot, rdct_migrated_cases::migrated.graph.acceptance_host_shape | superseded.md row retained |
| SG-HARN-TOPOLOGY-068 | SG-HARN-EXECUTION-328, SG-CNT-PROBE-033.3 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-074 | SG-HARN-EXECUTION-648, SG-HARN-EXECUTION-649, SG-HARN-EXECUTION-650 |  | rdct_migrated_cases::migrated.acceptance.record_fields, rdct_migrated_cases::migrated.acceptance.seam_test, rdct_migrated_cases::migrated.acceptance.quickstart_links | superseded.md row retained |
| SG-HUNT-CORE-075 | SG-HARN-EXECUTION-651 |  | rdct_migrated_cases::migrated.coverage.keep_set | superseded.md row retained |
| SG-HUNT-CORE-078 | SG-HARN-EXECUTION-652 |  | rdct_migrated_cases::migrated.cpu_type.waiting_record | superseded.md row retained |
| SG-HUNT-CORE-187 | SG-HARN-EXECUTION-653, SG-HARN-EXECUTION-654 |  | rdct_migrated_cases::migrated.probe.acceptance_engine, rdct_migrated_cases::migrated.probe.acceptance_topology | superseded.md row retained |
| SG-HUNT-CORE-033 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HUNT-CORE-080 | SG-HARN-EXECUTION-655 |  | rdct_migrated_cases::migrated.validate.record_reader | superseded.md row retained |
| SG-HUNT-CORE-111 | SG-HARN-EXECUTION-656 |  | rdct_migrated_cases::migrated.coverage.waiver_gcov | superseded.md row retained |
| SG-HUNT-CORE-129 | SG-HARN-EXECUTION-657 |  | rdct_migrated_cases::migrated.pmu.catalog_entry | superseded.md row retained |
| SG-HUNT-BUDGETS-002 | SG-HARN-EXECUTION-658 |  | rdct_migrated_cases::migrated.ci.ctest_parallel | superseded.md row retained |
| SG-HUNT-BUDGETS-009 | SG-HARN-EXECUTION-659 |  | rdct_migrated_cases::migrated.ci.ccache_stats | superseded.md row retained |
| SG-HUNT-BUDGETS-024 | SG-FND-PLATFORM-011 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-032 | SG-HARN-EXECUTION-660 |  | rdct_migrated_cases::migrated.budget.exception_fields | superseded.md row retained |
| SG-HUNT-BUDGETS-052 | SG-HARN-EXECUTION-661 |  | rdct_migrated_cases::migrated.budget.timing_fields | superseded.md row retained |
| SG-HUNT-BUDGETS-054 | SG-HARN-EXECUTION-662 |  | rdct_migrated_cases::migrated.analyzer.finding_lists | superseded.md row retained |
| SG-HUNT-BUDGETS-055 | SG-HARN-EXECUTION-663 |  | rdct_migrated_cases::migrated.cache.run_verdicts | superseded.md row retained |
| SG-HUNT-BUDGETS-060 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014, SG-FND-PROSE-025 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-061 | SG-HARN-EXECUTION-664 |  | rdct_migrated_cases::migrated.prose.push_gate | superseded.md row retained |
| SG-CNT-PROBE-046 | SG-HARN-EXECUTION-665 |  | rdct_migrated_cases::migrated.acceptance.commands | superseded.md row retained |
| SG-HARN-COMPARISON-035 | SG-HARN-EXECUTION-666, SG-HARN-COMPARISON-041.2 |  | rdct_migrated_cases::migrated.comparison.record | superseded.md row retained |
| SG-HARN-EXECUTION-470 | SG-HARN-EXECUTION-668, SG-HARN-EXECUTION-669, SG-HARN-EXECUTION-650 |  | rdct_migrated_cases::migrated.acceptance.local_fields, rdct_migrated_cases::migrated.ci.no_acceptance_script, rdct_migrated_cases::migrated.acceptance.quickstart_links | superseded.md row retained |
| SG-HARN-EXECUTION-591 | SG-HARN-EXECUTION-670, SG-HARN-EXECUTION-672, SG-HARN-COMPARISON-015 |  | rdct_migrated_cases::migrated.acceptance.report_fields, rdct_migrated_cases::migrated.acceptance.raw_run | superseded.md row retained |
| SG-HUNT-CORE-081 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HUNT-CORE-084 | SG-HARN-EXECUTION-638 |  | rdct_migrated_cases::migrated.version.quoted_lines | superseded.md row retained |
| SG-HUNT-CORE-098 | SG-HARN-EXECUTION-673 |  | rdct_migrated_cases::migrated.docs.sample_agreement | superseded.md row retained |
| SG-HUNT-CORE-105 | SG-HARN-EXECUTION-674 |  | rdct_migrated_cases::migrated.comment.no_decision_record | superseded.md row retained |
| SG-HUNT-CORE-133 | SG-FND-PROSE-024, SG-FND-PROSE-025 |  |  | superseded.md row retained |
| SG-HUNT-CORE-135 | SG-HARN-EXECUTION-675 |  | rdct_migrated_cases::migrated.commit.ships_test | superseded.md row retained |
| SG-HUNT-CORE-141 | SG-HARN-EXECUTION-676 |  | rdct_migrated_cases::migrated.ci.figure_head | superseded.md row retained |
| SG-HUNT-CORE-143 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014 |  |  | superseded.md row retained |
| SG-HUNT-CORE-148 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HUNT-CORE-171 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HUNT-CORE-229 | SG-HARN-EXECUTION-677 |  | rdct_migrated_cases::migrated.docs.recorded_block | superseded.md row retained |
| SG-HUNT-CORE-230 | SG-HARN-EXECUTION-638, SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-010 | SG-HARN-EXECUTION-663 |  | rdct_migrated_cases::migrated.cache.run_verdicts | superseded.md row retained |
| SG-HUNT-BUDGETS-049 | SG-HARN-EXECUTION-678 |  | rdct_migrated_cases::migrated.analyzer.unit_set | superseded.md row retained |
| SG-HUNT-BUDGETS-065 | SG-FND-NAMING-005 |  |  | superseded.md row retained |
| SG-CNT-COLLECTION-129 | SG-HARN-EXECUTION-675 |  | rdct_migrated_cases::migrated.commit.ships_test | superseded.md row retained |
| SG-CNT-COLLECTION-163 | SG-HARN-EXECUTION-679 |  | rdct_migrated_cases::migrated.lineage.removal | superseded.md row retained |
| SG-HARN-COMPARISON-017 | SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-469 | SG-HARN-EXECUTION-680, SG-HARN-EXECUTION-645, SG-HARN-EXECUTION-646, SG-HARN-EXECUTION-647, SG-HARN-EXECUTION-668 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-476 | SG-HARN-EXECUTION-334, SG-CNT-COLLECTION-093 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-489 | SG-FND-PLATFORM-011, SG-HARN-EXECUTION-334 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-547 | SG-CNT-METRICS-041, SG-CNT-PROBE-043.1, SG-HARN-COMPARISON-029 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-552 | SG-HARN-EXECUTION-665 |  | rdct_migrated_cases::migrated.acceptance.commands | superseded.md row retained |
| SG-HARN-EXECUTION-556 | SG-HARN-EXECUTION-681 |  | rdct_migrated_cases::migrated.identity.tokens | superseded.md row retained |
| SG-HARN-EXECUTION-558 | SG-HARN-EXECUTION-681 |  | rdct_migrated_cases::migrated.identity.tokens | superseded.md row retained |
| SG-HARN-EXECUTION-559 | SG-HARN-EXECUTION-682 |  | rdct_migrated_cases::migrated.change.scope | superseded.md row retained |
| SG-HARN-EXECUTION-561 | SG-HARN-EXECUTION-683 |  | rdct_migrated_cases::migrated.history.rewrite | superseded.md row retained |
| SG-HARN-EXECUTION-565 | SG-HARN-EXECUTION-684 |  | rdct_migrated_cases::migrated.commit.requirement_ref | superseded.md row retained |
| SG-HARN-GRAPH-002 | SG-HARN-EXECUTION-227, SG-HARN-EXECUTION-371 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-224 | SG-HARN-EXECUTION-648, SG-HARN-EXECUTION-650, SG-HARN-EXECUTION-645 |  | rdct_migrated_cases::migrated.acceptance.record_fields, rdct_migrated_cases::migrated.acceptance.quickstart_links | superseded.md row retained |
| SG-HARN-TOPOLOGY-032 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-041 | SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |
| SG-HUNT-BUDGETS-042 | SG-HARN-EXECUTION-686 |  | rdct_migrated_cases::migrated.build.no_pin | superseded.md row retained |
| SG-HUNT-BUDGETS-051 | SG-HARN-EXECUTION-661 |  | rdct_migrated_cases::migrated.budget.timing_fields | superseded.md row retained |
| SG-HUNT-CORE-085 | SG-FND-NAMING-005 |  |  | superseded.md row retained |
| SG-HUNT-CORE-086 | SG-HUNT-CORE-222 |  |  | superseded.md row retained |
| SG-HUNT-CORE-087 | SG-HUNT-CORE-053, SG-FND-NAMING-005 |  |  | superseded.md row retained |
| SG-HUNT-CORE-088 | SG-HARN-EXECUTION-169, SG-HARN-EXECUTION-125 |  |  | superseded.md row retained |
| SG-HUNT-CORE-089 | SG-CNT-PROBE-043.2 |  |  | superseded.md row retained |
| SG-HUNT-CORE-090 | SG-FND-NAMING-005 |  |  | superseded.md row retained |
| SG-HUNT-CORE-093 | SG-HARN-EXECUTION-687 |  | rdct_migrated_cases::migrated.macro.no_lambda | superseded.md row retained |
| SG-HUNT-CORE-102 | SG-HARN-EXECUTION-688 |  | rdct_migrated_cases::migrated.test.hygiene | superseded.md row retained |
| SG-HUNT-CORE-104 | SG-HARN-EXECUTION-681 |  | rdct_migrated_cases::migrated.identity.tokens | superseded.md row retained |
| SG-CNT-PROBE-045 | SG-CNT-COLLECTION-137 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-512 | SG-HARN-COMPARISON-015 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-TOPOLOGY-073 | SG-HARN-COMPARISON-015, SG-CNT-METRICS-041 |  |  | superseded.md row retained |
| SG-HUNT-CORE-034 | SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |
| SG-HUNT-CORE-074 | SG-HARN-COMPARISON-015 |  |  | superseded.md row retained |
| SG-HUNT-CORE-231 | SG-HARN-EXECUTION-675 |  | rdct_migrated_cases::migrated.commit.ships_test | superseded.md row retained |
| SG-HUNT-CORE-233 | SG-HARN-COMPARISON-015 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-097 | SG-HARN-COMPARISON-015, SG-CNT-COLLECTION-091 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-121 | SG-HARN-EXECUTION-328, SG-HARN-EXECUTION-638 |  |  | superseded.md row retained |
| SG-CNT-COLLECTION-130 | SG-HARN-EXECUTION-692 |  | rdct_migrated_cases::migrated.plan.tdd_mode | superseded.md row retained |
| SG-CNT-COLLECTION-131 | SG-CNT-COLLECTION-036 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-CNT-COLLECTION-134 | SG-CNT-COLLECTION-091 |  | rdct_product_cases::product.dbc.declaration_pairing, rdct_product_cases::product.dbc.contract_pairing | active EARS requirement |
| SG-CNT-COLLECTION-135 | SG-HARN-EXECUTION-689 |  | rdct_migrated_cases::migrated.citations.log | superseded.md row retained |
| SG-RDCT-REQ-037 | SG-RDCT-REQ-037 |  | foundation_docs::merged_spec_diff | active EARS requirement |
| SG-HARN-EXECUTION-052.1 | SG-HARN-REGISTRATION-009.2 |  | rdct_product_cases::product.gate.loop_shape | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-433 | SG-CNT-PROBE-043.2 |  | rdct_product_cases::product.counters.taskset | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-171.2 | SG-HARN-EXECUTION-171 |  | rdct_product_cases::product.naming.clean | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-299.2 | SG-HARN-COMPARISON-028 |  | rdct_product_cases::product.seam.internal | mapped through historical Moved IDs row to current covering record |
| SG-FND-NAMING-011.1 | SG-FND-NAMING-011 |  | foundation_gate::naming_constitution_authority | mapped through historical Moved IDs row to current covering record |

### push: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-HARN-EXECUTION-619 | SG-HARN-EXECUTION-701 |  | rdct_migrated_cases::migrated.exec.push_remote_hash | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-232.1 | SG-CNT-PROBE-043.2, SG-HARN-EXECUTION-511.2 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-619.2 | SG-HARN-EXECUTION-701 |  | rdct_migrated_cases::migrated.exec.push_remote_hash | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-080.1 | SG-HUNT-CORE-038, SG-HUNT-BUDGETS-029 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HUNT-CORE-141.1 | SG-HARN-EXECUTION-700 |  | rdct_migrated_cases::migrated.exec.pr_body_fields | mapped through historical Moved IDs row to current covering record |
| SG-FND-PROSE-020 | SG-FND-PROSE-019 |  |  | superseded.md row retained |

### rebase: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-HARN-EXECUTION-448 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-448.1 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-448.2 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 |  |  | superseded.md row retained |
| SG-HARN-EXECUTION-448.3 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 | SG-HARN-EXECUTION-448 unit 3 |  | superseded.md row retained |
| SG-HARN-EXECUTION-448.4 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 | SG-HARN-EXECUTION-448 unit 4 |  | superseded.md row retained |
| SG-HARN-EXECUTION-448.5 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 | SG-HARN-EXECUTION-448 unit 5 |  | superseded.md row retained |
| SG-HARN-EXECUTION-448.6 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 | SG-HARN-EXECUTION-448 unit 6 |  | superseded.md row retained |
| SG-HARN-EXECUTION-378 | SG-HUNT-CORE-173, SG-HUNT-CORE-149 |  |  | superseded.md row retained |
| SG-HARN-TOPOLOGY-033.1 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-447.2 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-328.1 | SG-HARN-EXECUTION-328 |  | rdct_product_cases::product.version.soversion_move | mapped through historical Moved IDs row to current covering record |
| SG-HARN-GRAPH-002.1 | SG-HUNT-CORE-032 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-REPORTING-030 | SG-HARN-EXECUTION-328 |  |  | superseded.md row retained |
| SG-HARN-REPORTING-035 | SG-HARN-EXECUTION-709 |  | rdct_migrated_cases::migrated.harness.example_scope | superseded.md row retained |
| SG-HARN-TOPOLOGY-033 | SG-HARN-EXECUTION-328, SG-CNT-COLLECTION-164.1 |  |  | superseded.md row retained |

### squash: moved IDs

| Moved ID | Covering record | Superseded master/unit | Deciding case | Current disposition |
|---|---|---|---|---|
| SG-HARN-EXECUTION-617 | SG-HARN-EXECUTION-700 |  | rdct_migrated_cases::migrated.exec.pr_body_fields | superseded.md row retained |
| SG-HARN-EXECUTION-617.3 | SG-HARN-EXECUTION-700 | SG-HARN-EXECUTION-617 unit 3 | rdct_migrated_cases::migrated.exec.pr_body_fields | superseded.md row retained |
| SG-HARN-EXECUTION-562.1 | SG-HARN-EXECUTION-636, SG-HARN-EXECUTION-637 |  |  | mapped through historical Moved IDs row to current covering record |
| SG-HARN-EXECUTION-617.1 | SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-014, SG-HARN-EXECUTION-637 |  |  | mapped through historical Moved IDs row to current covering record |
