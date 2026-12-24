- master_id: SG-CNT-COLLECTION-061
  unit: 3
  text: The provider shall be recorded as superseding the calibration and publication obligations of the
    requirement of 007 for this counter.
  reason: The current record SG-CNT-COLLECTION-061 keeps only the no-frequency rule; the 041 counter-probe
    rewrite (commit b1975200) removed the CPUID nominal-frequency read, and the 007 supersession sentence
    was a bookkeeping note.
  ruling: Registry commit 7be1fd0f restated the surviving no-frequency behavior; case counters_clock_push_test::clock.tsc_no_frequency
    decides it.
- master_id: SG-CNT-COLLECTION-095
  unit: 1
  text: The new counter shall be a leaf entry in the existing clock provider's machine root, and the new
    API
  reason: The clock-provider machine root now carries the tsc leaf, stated by SG-CNT-COLLECTION-095.2,
    and the free-function API is stated by SG-CNT-PROBE-035; the master clause split across those two
    records.
  ruling: "Registry commit 7be1fd0f split the unit-1 clause of SG-CNT-COLLECTION-095 case counters_tsc_test::tsc.accessor_same_counter decides the leaf and case rdct_product_cases::product.counters.limit_symbol decides the accessor."
- master_id: SG-CNT-COLLECTION-104
  unit: 0
  text: '`recorder::sample()` shall remain `noexcept`, allocation-free, and lock-free after the counters
    collection, and a registered test'
  reason: The current record keeps the no-throw, allocation-free and lock-free sample; the master's 'after
    the counters collection' context and its CPUID-era wording were replaced when the registry restated
    the property.
  ruling: Registry commit 7be1fd0f restated the sample property; case counters_recorder_test::recorder.sample_noexcept
    decides it.
- master_id: SG-CNT-COLLECTION-104
  unit: 1
  text: '`recorder::sample()` shall assert all three with no recorded constant, because a CI runner can
    decide them (007 the requirement, Principle VII).'
  reason: This unit repeats the three sample properties of unit 0 with the registered-test demand; the
    current record and its case make the same three checks, so no separate requirement remains.
  ruling: Registry commit 7be1fd0f merged the duplicate into SG-CNT-COLLECTION-104; case counters_recorder_test::recorder.sample_noexcept
    holds all three assertions.
- master_id: SG-CNT-COLLECTION-104
  unit: 3
  retired_id: SG-CNT-COLLECTION-104.1
  text: measured as the median over 64 repeats of 1000 actions at a fixed iteration count on a pinned
    processor, and that bound
  reason: The retired process child SG-CNT-COLLECTION-104.1 asked the lane to record a sample median within
    five percent of a pre-fix baseline, 64 runs of 1000 actions on a pinned processor, with no CTest entry.
    The median was a one-time comparison at that head; the lasting sample properties are decided by SG-CNT-COLLECTION-104.
  ruling: Commit 79ca822d retired the recorder sample child; the sample_noexcept case still decides
    SG-CNT-COLLECTION-104.
- master_id: SG-CNT-COLLECTION-104
  unit: 4
  text: Its release-build median cost on the reference host shall be a recorded measurement with no CTest
    test asserting it.
  reason: The recorded median with no CTest entry was a process measurement, and no current requirement
    pins a benchmark figure that no test can decide.
  ruling: Registry commit 7be1fd0f kept the sample property only; the omitted median is recorded in this
    row, not in the registry.
- master_id: SG-CNT-COLLECTION-104
  unit: 5
  text: The plan shall measure each gated plan's median at `6aafd2d` and again after the correction, on
    the reference host, under one run method across both measurements, and
  reason: The plan's two medians at 6aafd2d were a one-time pre-fix and post-fix comparison, and the registry
    keeps no plan record for that historical measurement.
  ruling: Commit 7be1fd0f moved the lasting sample property into the registry and left the historical
    comparison out.
- master_id: SG-CNT-COLLECTION-104
  unit: 6
  text: The plan shall record both figures and that run method.
  reason: Recording both figures and the run method belongs to the one-time measurement of unit 4, so
    no lasting behavior remains after the merge.
  ruling: Commit 7be1fd0f omitted the plan record; this row keeps the historical text.
- master_id: SG-CNT-COLLECTION-104
  unit: 7
  text: Each measurement shall be the median over repeated runs at a fixed iteration count on a pinned
    processor, because a single run on a shared host moves further than that tolerance.
  reason: The repeated-run protocol describes how unit 4's one-time measurement was taken; it names measurement
    method, not a behavior a test can decide.
  ruling: Commit 7be1fd0f kept no measurement protocol; the row stands for the historical method only.
- master_id: SG-CNT-COLLECTION-104
  unit: 8
  text: The measurement shall cover the disclosure column the requirement adds as well.
  reason: The disclosure-column coverage extends unit 4's one-time comparison; it states no lasting behavior
    beyond the sample properties the current record keeps.
  ruling: Commit 7be1fd0f omitted the measurement extension; SG-CNT-COLLECTION-104 keeps the sample property.
- master_id: SG-CNT-METRICS-034
  unit: 1
  text: 'The stepping shall be carried in the private identifier the loader builds: no public header changes,
    the counters archive `SOVERSION` stays 2 and the harness `SOVERSION` stays 6.'
  reason: The stepping stays private in the current record, but the fixed counters SOVERSION 2 and harness
    SOVERSION 6 were superseded by later version moves.
  ruling: "Specs 053 file-level cleanup FR-012 and D-4 moved the archive numbers for unit 1; CMakeLists.txt now states counters SOVERSION 8 and harness SOVERSION 22, and commit 51fedefc moved the project to 0.34.0."
- master_id: SG-CNT-METRICS-034
  unit: 4
  text: 'The stepping shall be carried in the private identifier the loader builds: no public header changes,
    the counters archive `SOVERSION` stays 2 and the harness `SOVERSION` stays 6.'
  reason: The unit 4 second sentence repeats the private stepping clause and pins the superseded counters
    SOVERSION 2 and harness SOVERSION 6 pair.
  ruling: "Specs 053 file-level cleanup FR-012 and D-4 moved the archive numbers for unit 4; the live record SG-CNT-METRICS-034 keys only vendor family model and stepping, so no record pins the loader's private identifier or the old version pair."
- master_id: SG-CNT-PROBE-033
  unit: 1
  text: '`kSchemaVersion` shall move from 1.14 to 1.15 (`source/harness/json_report.cpp:49`), `docs/schema/report-v1.json`'
  reason: The schema now carries one version, 1.17, and the counterLimits order is stated by SG-CNT-PROBE-033.2;
    the master's 1.14 to 1.15 step was a one-time stamp move.
  ruling: Commit b1975200 moved the schema to 1.15 and commit 7be1fd0f restated the current order; case
    rdct_product_cases::product.report.schema_minor decides the single version.
- master_id: SG-CNT-PROBE-035
  unit: 0
  text: The source shall travel over one exported free function (`objectLimitSource`)
  reason: The objectLimitSource export survives in the current record, but the fixed counters SOVERSION
    6 to 7 and harness SOVERSION 21 were later version moves.
  ruling: "Commit 51fedefc moved the project version to 0.34.0, and CMakeLists.txt now states counters SOVERSION 8 and harness SOVERSION 22; case rdct_product_cases::product.counters.limit_symbol decides the export for unit 0."
- master_id: SG-CNT-PROBE-035
  unit: 2
  text: The source shall move, so the counters archive `SOVERSION` rises from 6 to 7 for that one accessor
    and the harness `SOVERSION` stays 21 (D-3).
  reason: The branch record's SOVERSION check and commit-body reason were one-time process rows; the surviving
    export rule is the current record and the version numbers now come from CMake.
  ruling: "Registry commit 7be1fd0f kept the export and dropped the pinned SOVERSION step; case rdct_product_cases::product.counters.limit_symbol decides the export for unit 2."
- master_id: SG-CNT-PROBE-035
  unit: 3
  text: The record of the branch shall state the check of both `SOVERSION` figures against the base values
    in `Spec identity and run-time binding`, and the commit body
  reason: The demand that the branch record check both SOVERSION figures against the base was a process
    step for the earlier move, and no current requirement pins a base comparison.
  ruling: Commit 51fedefc moved the version and CMakeLists.txt holds the current numbers; the registry
    (7be1fd0f) states no base-comparison requirement.
- master_id: SG-CNT-PROBE-035
  unit: 4
  text: The record of the branch shall name the reason one accessor moved the archive number.
  reason: The commit-body reason for the archive move was a one-time delivery step; the surviving export
    rule and the current CMake numbers replace it.
  ruling: "Commit 8f5fd652 landed the objectLimitSource accessor and 51fedefc moved the version; case rdct_product_cases::product.counters.limit_symbol decides the export for unit 4."
- master_id: SG-CNT-METRICS-037
  unit: 0
  text: The counters metrics shall ship as the next free minor version at merge time, 0.11.0 when it merges
    first.
  reason: The 0.11.0 figure was a forecast of a branch order and did not hold; later features took the
    project to 0.36.0, and the lasting rule about both SOVERSION numbers is stated by SG-CNT-METRICS-037.
  ruling: The version lineage in the plan of specs/053 at commit 230d6c8a records 0.36.0; case rdct_migrated_cases::migrated.version.soversion_both
    decides the lasting rule.
- master_id: SG-CNT-PROBE-039
  unit: 0
  text: '`README.md` shall gain at most 3 lines (1001 at branch time, 1004 is the cap of ruling G-7),
    or none.'
  reason: The three-line cap and the 1001 and 1004 readings were one-time branch facts; the drift gate
    now owns page section size, so the line cap states no lasting product behavior.
  ruling: The drift gate of specs/018 holds the page structure in tools/docs/example_drift.py; no current
    record states the cap.
- master_id: SG-CNT-PROBE-039
  unit: 1
  text: The record shall state the line count at both ends.
  reason: The two line counts belonged to the same one-time branch record, and no lasting requirement
    states them after the cap left the registry.
  ruling: The drift gate of specs/018 holds the page structure; case rdct_migrated_cases::migrated.docs.metrics_section
    decides the main-page section rule.
- master_id: SG-HUNT-CORE-144
  unit: 0
  reason: The retired row SG-HUNT-CORE-144 demanded a reading of the base-head CI run and a token request
    before work. Both are actions at that head, and no test can observe them after the merge.
  ruling: Commit 79ca822d removed SG-HUNT-CORE-144 from the process store; the base-head CI state has
    no lasting requirement.
  text: The full CI run of the base head shall be read before the work starts
- master_id: SG-HARN-COMPARISON-010
  unit: 0
  reason: 'The retired row SG-HARN-COMPARISON-010 governed the 055 implementation checklist: a tick followed
    its gate. The checklist closed at the reviewed head, so the rule has no lasting behavior.'
  ruling: Commit 79ca822d removed the phase checklist row; the task state now lives in specs/055-rdct-upgrade/tasks.md.
  text: When the implementation phase runs, every row shall be ticked only when its gate passes.
- master_id: SG-HARN-COMPARISON-012
  unit: 0
  reason: 'The retired row SG-HARN-COMPARISON-012 asked for a one-time comment that named PR #70 as the
    archive SOVERSION move to 5. CMakeLists.txt now carries the current numbers, so the PR-70 text cannot
    return.'
  ruling: Commit 79ca822d removed the comparison clause while the soversion move product case decides
    SG-HARN-EXECUTION-328.
  text: 'When a reader reads a `CMakeLists.txt` comment about the harness SOVERSION, the comment shall
    name PR #70 (T-LCOV) as the change that moved the archive SOVERSION to 5, never the requirement.'
- master_id: SG-HARN-COMPARISON-012
  unit: 1
  reason: The second clause of SG-HARN-COMPARISON-012 limited the comment fix to comments. That commit
    is in history, and a scope rule for one edit states no lasting requirement.
  ruling: Commit 79ca822d removed SG-HARN-COMPARISON-012; the version rule it cited stands in SG-CNT-COLLECTION-164.1.
  text: The change shall touch comments alone
- master_id: SG-HARN-COMPARISON-012
  unit: 2
  reason: The third clause of SG-HARN-COMPARISON-012 barred a number change in the comment commit. The
    archive numbers now come from CMakeLists.txt, so the clause has no current subject.
  ruling: Commit 79ca822d dropped the comparison clause; the version soversion_rule migration case now
    decides SG-CNT-COLLECTION-164.1.
  text: no number shall change.
- master_id: SG-HARN-COMPARISON-016
  unit: 0
  reason: 'The retired row SG-HARN-COMPARISON-016 opened the 055 coverage repair: reproduce the fault
    in a fresh instrumented build, then classify it. The repair landed, and no lasting rule reproduces
    a past fault.'
  ruling: Commit 79ca822d removed SG-HARN-COMPARISON-016; the standing coverage rules are SG-HARN-COMPARISON-718
    and SG-HARN-COMPARISON-015.
  text: When the phase starts, the work shall reproduce the fault from a fresh local instrumented build
    and classify it.
- master_id: SG-HARN-COMPARISON-016
  unit: 1
  reason: The second clause of SG-HARN-COMPARISON-016 kept the raw gcov and lcov data, the tool versions
    and the commands of one diagnosis. That record belongs to the closed repair, not to a shipped behavior.
  ruling: Commit 79ca822d removed the diagnosis clause; no current case reads a stored diagnosis file.
  text: The record shall preserve the raw gcov and lcov diagnostics, the tool versions and the exact commands.
- master_id: SG-HARN-COMPARISON-016
  unit: 2
  reason: The third clause of SG-HARN-COMPARISON-016 asked the diagnosis to read function records and
    the contract-macro and omit-lines interaction. The repair answered the question, and the gate now
    holds the exclusion rule.
  ruling: Commit 79ca822d withdrew the comparison clause; the product coverage no-exclusions case
    decides SG-HARN-COMPARISON-015.
  text: The record shall read the affected function records and the interaction between the contract macros
    and the `--omit-lines` filter, and
- master_id: SG-HARN-COMPARISON-016
  unit: 3
  reason: The fourth clause of SG-HARN-COMPARISON-016 asked one diagnosis to separate stale data, instrument
    defects and source shape. That classification closed with the repair and reads no current artifact.
  ruling: Commit 79ca822d retired the comparison clause; the migrated harness inconsistent-class case
    decides SG-HARN-COMPARISON-718.
  text: The record shall separate stale build data, instrumentation defects and source shape.
- master_id: SG-HARN-COMPARISON-019
  unit: 0
  reason: The retired row SG-HARN-COMPARISON-019 opened with a clean capture of the phase head. That head
    and its capture belong to the closed 055 repair, so no lasting behavior remains.
  ruling: Commit 79ca822d removed SG-HARN-COMPARISON-019 from the process store; SG-HARN-COMPARISON-718
    states the inconsistent-class rule for the gate.
  text: When the phase head is measured, a full clean capture, extraction
- master_id: SG-HARN-COMPARISON-019
  unit: 1
  reason: This fragment of SG-HARN-COMPARISON-019 demanded that the extract read ignore no inconsistent
    record. The gate now carries that rule, and the phase capture itself is past.
  ruling: Commit 79ca822d removed the phase row; case rdct_migrated_cases::migrated.harness.inconsistent_class
    decides SG-HARN-COMPARISON-718.
  text: listing and summary shall complete with no inconsistent data ignored at the extract
- master_id: SG-HARN-COMPARISON-019
  unit: 2
  reason: The last fragment of SG-HARN-COMPARISON-019 named the list, summary and genhtml reads of one
    capture. The capture is closed, and no current case runs genhtml on that tree.
  ruling: Commit 79ca822d removed the capture clause; the inconsistent-class behavior stays in SG-HARN-COMPARISON-718.
  text: list and summary reads and at the `genhtml` step.
- master_id: SG-HARN-COMPARISON-030
  unit: 0
  reason: The retired row SG-HARN-COMPARISON-030 ran the FWQ sample in three forms at the phase head.
    The run was a measurement of one tree and no test repeats it.
  ruling: "Commit 79ca822d removed SG-HARN-COMPARISON-030 for unit 0; no current requirement pins a past FWQ sample."
  text: The work shall run the FWQ sample on the current code in three forms, the full parallel suite,
    the two-cpu pinned suite, and the `ci-coverage` tree, and
- master_id: SG-HARN-COMPARISON-030
  unit: 1
  reason: The second clause of SG-HARN-COMPARISON-030 recorded the stderr, exit, grant, cpu set, calibration
    figures and context of three past runs. That is a measurement record, not a shipped behavior.
  ruling: Commit 79ca822d removed the measurement record; the acceptance fields that remain are SG-HARN-EXECUTION-680
    and SG-HARN-EXECUTION-668.
  text: 'The work shall record what each form shows: the child''s stderr, the child''s exit, which grant
    ended the run, the cpu set the run held, the calibration figures and work count, the pre-check window,
    and the resource and concurrency context.'
- master_id: SG-HARN-COMPARISON-030
  unit: 2
  reason: The third clause of SG-HARN-COMPARISON-030 separated a 110 s script grant from the 120 s ctest
    ceiling. Those figures describe one run, and SG-HUNT-BUDGETS-334 states the lasting rule against a
    ctest timeout flag.
  ruling: "Commit 79ca822d removed SG-HARN-COMPARISON-030 for unit 2; case rdct_migrated_cases::migrated.hunt.no_ctest_timeout decides SG-HUNT-BUDGETS-334."
  text: The record shall distinguish the 110 s grant of `tools/docs/report_shape.py` from the 120 s ceiling
    of `ctest`.
- master_id: SG-CNT-METRICS-039
  unit: 2
  retired_id: SG-CNT-METRICS-039.2
  reason: The retired process child SG-CNT-METRICS-039.2 asked the lane to run the real-PMU check on the
    reference host and record it. That is a host acceptance reading with no unit assertion; SG-CNT-METRICS-039
    keeps the fake-provider rule and bars a real PMU in a unit test.
  ruling: Commit 79ca822d deleted the metrics duplicate child; the fake_provider case decides
    SG-CNT-METRICS-039.
  text: The real-PMU check shall run on the reference host and be recorded with the run that shows it.
- master_id: SG-CNT-COLLECTION-034
  unit: 0
  text: The `clock` provider shall offer a fast `tsc` leaf (rdtsc-grade) whose frequency is calibrated
    at provider construction from platform data
  reason: The fast tsc leaf's frequency calibration at provider construction was removed when the 041
    counter-probe rewrite deleted the CPUID nominal-frequency read; the current leaf publishes frequency
    zero, kept by SG-CNT-COLLECTION-061.
  ruling: Commit b1975200 removed the CPUID nominal-frequency read and the calibration; case counters_clock_push_test::clock.tsc_no_frequency
    decides the surviving no-frequency rule.
- master_id: SG-CNT-COLLECTION-037
  unit: 0
  text: The library shall ship a `linux_pmu` provider whose catalog merges bundled vendored tables with
    kernel-discovered aliases (kernel discoveries winning conflicts), encodes events by composing table
    semantics with the running kernel's format bit layouts
  reason: The master unit joins the vendored/kernel merge rule with the format-layout encoding rule; the
    registry states the merge and not_encodable outcome in SG-CNT-COLLECTION-037 and the encoding composition
    in SG-CNT-COLLECTION-114 and SG-CNT-COLLECTION-153, so no single record carries both halves.
  ruling: "Registry commit 7be1fd0f split the unit-0 clause of SG-CNT-COLLECTION-037 cases counters_pmu_provider_test::pmu.kernel_alias_wins and counters_linux_pmu_seam_test::pmu.encoding_keys decide the two halves."
- master_id: SG-CNT-COLLECTION-061
  unit: 1
  text: no longer read the CPUID nominal-frequency leaf
  reason: The CPUID nominal-frequency read was a 041 phase action; the rewrite removed it and the lasting
    no-frequency rule survives in SG-CNT-COLLECTION-061, which states that the provider reads no counter
    frequency and populates no scaled flag.
  ruling: Commit b1975200 removed the CPUID nominal-frequency read; case counters_clock_push_test::clock.tsc_no_frequency
    decides SG-CNT-COLLECTION-061.
- master_id: SG-CNT-COLLECTION-069
  unit: 1
  text: The new counter shall establish that consecutive samples never decrease, that no observed step
    is finer than the resolution the platform reports for that clock, and that the per-sampling-action
    cost distribution matches the published figure for the reference platform.
  reason: The master unit joins three testable properties; the registry states them separately in SG-CNT-COLLECTION-069.4
    for no decrease, SG-CNT-COLLECTION-069.2 for the resolution bound, and SG-CNT-COLLECTION-069.3 for
    the cost distribution, so the conjunction has no separate requirement.
  ruling: "Registry commit 7be1fd0f split the unit-1 clause of SG-CNT-COLLECTION-069 cases counters_clock_raw_test::clock.monotonic_samples and counters_clock_raw_test::clock.no_oracle decide the parts."
- master_id: SG-CNT-PROBE-037
  unit: 0
  text: The lane shall add `example/docs/counter_probe.cpp` with its `.expected` file named `example/docs/counter_probe.expected`
  reason: The clause is a 055 phase action that told the implementation lane to add the counter probe
    example; the lasting example and its expected file are stated by SG-CNT-PROBE-037.1, so the lane instruction
    has no separate requirement.
  ruling: "Commit 79ca822d migrated the unit-0 clause of SG-CNT-PROBE-037; current record SG-CNT-PROBE-037.1 and case foundation_docs::mainpage.counter_probe_example decide the surviving example rule."
- master_id: SG-CNT-PROBE-037
  unit: 2
  text: The `.expected` file shall record the acceptance host's run, and the lane
  reason: The clause asked the expected file to record one acceptance host's run; that host run was a
    one-time acceptance fact, while the lasting expected-file rule is stated by SG-CNT-PROBE-037.1.
  ruling: "Commit 79ca822d migrated the unit-2 clause of SG-CNT-PROBE-037; current record SG-CNT-PROBE-037.1 carries the expected-file rule, and no current record carries a host-specific run."
- master_id: SG-DOC-MAINPAGE-030
  unit: 0
  text: The same amendment shall add the example compile gate of C-9 to the Principle VIII hard gate list.
  reason: The clause instructed one constitutional amendment (C-9) to add the example compile gate to
    the Principle VIII list; the amendment event and principle number are historical context, while the
    lasting hard-gate rule is stated by SG-DOC-MAINPAGE-030.
  ruling: "Commit 79ca822d migrated the unit-0 clause of SG-DOC-MAINPAGE-030; current record SG-DOC-MAINPAGE-030 and case foundation_docs::mainpage.constitution_example_gate decide the surviving hard-gate rule."
- master_id: SG-FND-NAMING-009
  unit: 0
  text: The foundation naming shall amend `.specify/memory/constitution.md`.
  reason: The clause is the 014 amendment action that edited the constitution; the lasting rule that every
    naming rule, constant spelling, and exception lives in the constitution survives in SG-FND-NAMING-009.
  ruling: "Commit 79ca822d migrated the unit-0 clause of SG-FND-NAMING-009; current record SG-FND-NAMING-009 and case foundation_gate::naming_constitution_rules decide the surviving rule."
- master_id: SG-FND-NAMING-009
  unit: 1
  text: The amendment shall write every naming rule (N-1 to N-11), the constant spelling, and the full
    exception list into the constitution text.
  reason: The clause is part of the same 014 amendment action, writing the rule text into the constitution;
    the lasting content rule is stated by SG-FND-NAMING-009, so the amendment step has no separate requirement.
  ruling: "Commit 79ca822d migrated the unit-1 clause of SG-FND-NAMING-009; current record SG-FND-NAMING-009 and case foundation_gate::naming_constitution_rules decide the rule content."
- master_id: SG-FND-NAMING-009
  unit: 2
  text: The amendment shall resolve the conflict with X.3.
  reason: The clause was a one-time 014 amendment step to resolve the conflict with X.3; the lasting naming
    rule it produced is stated by SG-FND-NAMING-009, and the conflict itself no longer exists.
  ruling: Commit 79ca822d migrated the 014 amendment step; the X.3 conflict was resolved in the constitution
    text, and SG-FND-NAMING-009 with case foundation_gate::naming_constitution_rules decides the surviving
    naming rule.
- master_id: SG-FND-NAMING-010
  unit: 0
  text: The amendment shall follow the Governance procedure at the audit point.
  reason: The clause was the one-time 014 amendment step that followed the Governance procedure at that
    audit point; the lasting amendment procedure is stated by SG-FND-NAMING-010.
  ruling: "Commit 79ca822d migrated the unit-0 clause of SG-FND-NAMING-010; current record SG-FND-NAMING-010 and case foundation_gate::naming_constitution_amendment decide the procedure."
- master_id: SG-FND-NAMING-010
  unit: 6
  text: The constitution version shall become 2.14.0.
  reason: The clause recorded the one-time version result 2.14.0 of the 014 amendment; a version number
    is a head fact, while the lasting bump rule is stated by SG-FND-NAMING-010.
  ruling: "Commit 79ca822d migrated the unit-6 clause of SG-FND-NAMING-010; current record SG-FND-NAMING-010 and case foundation_gate::naming_constitution_amendment decide the version-bump rule."
- master_id: SG-FND-NAMING-014
  unit: 2
  text: The specification shall list each applied exception with its reason.
  reason: The clause placed the applied-exception list in the 014 specification; the list moved into the
    constitution as the only list, stated by SG-FND-NAMING-014.
  ruling: "Commit 79ca822d migrated the unit-2 clause of SG-FND-NAMING-014; current record SG-FND-NAMING-014 and case foundation_gate::naming_exception_list prove the move."
- master_id: SG-CNT-COLLECTION-042
  unit: 1
  text: the reduced catalog shall be the whole difference. **Vendored tables and the upgrade tool**.
  reason: The unit joins the normative reduced-catalog sentence with the trailing bold text 'Vendored
    tables and the upgrade tool', which is a document section heading, not a requirement; the normative
    clause is stated by SG-CNT-COLLECTION-042.1.
  ruling: Commit 79ca822d migrated the normative sentence to SG-CNT-COLLECTION-042.1; case rdct_product_cases::product.providers.non_linux_set
    decides that reduced-catalog rule, and no requirement remains for the heading.
- master_id: SG-CNT-COLLECTION-092
  unit: 1
  text: Where a documented contract of the counters collection has no runtime-observable effect to assert
    against, the library shall record in the plan which gate proves each remaining property.
  reason: The clause is the 041 plan rule that told the lane to record in the plan which gate proves each
    remaining property; the lasting rule is the compile-time assertion stated by SG-CNT-COLLECTION-092,
    and the plan column was a one-time phase artifact.
  ruling: "Commit 79ca822d migrated the unit-1 clause of SG-CNT-COLLECTION-092; SG-CNT-COLLECTION-092 and case counters_gate_cases::counters.gate.compile_fail.c decide the surviving assertion rule."
- master_id: SG-CNT-COLLECTION-104
  unit: 2
  text: Its release-build median cost on the reference host shall stay within 5 percent of the figure
    measured at the pre-fix head
  reason: The clause is the one-time release-build median comparison at the pre-fix head, five percent
    on the reference host; the median was a measurement at that head and no lasting requirement remains,
    while the sample property is stated by SG-CNT-COLLECTION-104.
  ruling: "Commit 79ca822d migrated the unit-2 clause of SG-CNT-COLLECTION-104; SG-CNT-COLLECTION-104 and case counters_recorder_test::recorder.sample_noexcept decide the lasting sample property."
- master_id: SG-CNT-COLLECTION-108
  unit: 3
  text: The preset shall carry either the thread-sanitizer flags on the vendored trees or a suppressions
    file under version control, and the file's contents are the only accepted suppression.
  reason: The clause offers two alternatives for the thread-sanitizer preset, flags on the vendored trees
    or a suppressions file; the ci-tsan preset takes the first alternative and carries no suppressions
    file, so the file branch has no subject.
  ruling: "Commit 79ca822d migrated the unit-3 clause of SG-CNT-COLLECTION-108; SG-CNT-COLLECTION-108.3 and case rdct_product_cases::product.preset.tsan_flags decide the flags rule, and no record states a suppressions file."
- master_id: SG-CNT-COLLECTION-117
  unit: 1
  text: The plan shall measure each count over the pinned tree after the correction and record it, and
    a fixture test
  reason: The clause is the 041 plan action that told the lane to measure and record each encodable-row
    count after the correction; the lasting pinned-count rule is stated by SG-CNT-COLLECTION-117, and
    the measurement step is a one-time phase action.
  ruling: "Commit 79ca822d migrated the unit-1 clause of SG-CNT-COLLECTION-117; SG-CNT-COLLECTION-117 and case counters_linux_pmu_seam_test::pmu.encodable_rows decide the pinned-count rule."
- master_id: SG-CNT-COLLECTION-117
  unit: 2
  text: The plan shall pin those exact numbers for `skylake`, `icelake`, `alderlake`, and `sapphirerapids`.
  reason: The clause pins the exact numbers for skylake, icelake, alderlake, and sapphirerapids in the
    041 plan; those numbers are a one-time recorded fixture fact, and the lasting rule that the fixture
    pins them is stated by SG-CNT-COLLECTION-117.
  ruling: "Commit 79ca822d migrated the unit-2 clause of SG-CNT-COLLECTION-117; SG-CNT-COLLECTION-117 and case counters_linux_pmu_seam_test::pmu.encodable_rows decide the pinned fixture."
- master_id: SG-CNT-COLLECTION-117
  unit: 3
  text: Each count shall be measured against the named synthetic sysfs format list the fixture supplies,
    so one number gates every host on the matrix, and the plan
  reason: The clause is the 041 plan rule that measures each count against a named synthetic sysfs list
    so one number gates every host; the lasting fixture test is stated by SG-CNT-COLLECTION-117, and the
    plan's host-matrix wording is a one-time phase rule.
  ruling: "Commit 79ca822d migrated the unit-3 clause of SG-CNT-COLLECTION-117; SG-CNT-COLLECTION-117 and case counters_linux_pmu_seam_test::pmu.encodable_rows decide the synthetic-list rule."
- master_id: SG-CNT-COLLECTION-117
  unit: 4
  text: Each count shall record the count the reference host's own formats yield beside it (the requirement).
  reason: The clause records the reference host's own format count beside each pinned count, which is
    a one-time host reading; the lasting pinned fixture is stated by SG-CNT-COLLECTION-117, and no requirement
    remains for the host-specific reading.
  ruling: "Commit 79ca822d migrated the unit-4 clause of SG-CNT-COLLECTION-117; SG-CNT-COLLECTION-117 and case counters_linux_pmu_seam_test::pmu.encodable_rows decide the pinned count, and the host reading is not retained."
- master_id: SG-CNT-COLLECTION-117
  unit: 5
  text: The counts for `amdzen4` and `amdzen5` shall NOT fall, and a count of one row
  reason: The clause records the one-time amdzen4 and amdzen5 counts that shall not fall; those counts
    were a measurement at that head, and the lasting fixture rule is stated by SG-CNT-COLLECTION-117.
  ruling: "Commit 79ca822d migrated the unit-5 clause of SG-CNT-COLLECTION-117; SG-CNT-COLLECTION-117 and case counters_linux_pmu_seam_test::pmu.encodable_rows decide the fixture, and the amdzen comparison is not retained."
- master_id: SG-CNT-COLLECTION-117
  unit: 6
  text: The counts for `amdzen4` and `amdzen5` shall NOT satisfy this requirement.
  reason: The clause states that the amdzen4 and amdzen5 counts shall not satisfy the requirement, which
    is a one-time comparison at that head; the lasting fixture rule is stated by SG-CNT-COLLECTION-117,
    and no requirement remains for the comparison.
  ruling: "Commit 79ca822d migrated the unit-6 clause of SG-CNT-COLLECTION-117; SG-CNT-COLLECTION-117 and case counters_linux_pmu_seam_test::pmu.encodable_rows decide the surviving fixture rule."
- master_id: SG-CNT-METRICS-040
  unit: 0
  text: New code shall hold 100% line and 100% branch coverage with no exclusion marker
  reason: The clause is the 041 phase coverage demand for new code, one hundred percent line and branch
    with no exclusion marker; the lasting coverage gate and its marker budget are stated by the coverage
    gate and SG-CNT-METRICS-039, and the phase target was a one-time rule.
  ruling: "Commit 79ca822d migrated the phase rule for unit 0 of SG-CNT-METRICS-040; SG-CNT-METRICS-039 and case rdct_product_cases::product.counters.fake_provider decide the standing fake-provider coverage rule, and tools/dbc/coverage_gate.sh carries the gate."
- master_id: SG-CNT-METRICS-040
  unit: 1
  text: no waiver and no partial row.
  reason: The fragment 'no waiver and no partial row' is the tail of the same 041 phase coverage demand;
    the lasting no-waiver rule is stated by the coverage gate, which fails an unmarked gap.
  ruling: "Commit 79ca822d migrated the unit-1 fragment of SG-CNT-METRICS-040; the coverage gate at tools/dbc/coverage_gate.sh carries the no-waiver rule, and SG-CNT-METRICS-039 states the fake-provider coverage rule."
- master_id: SG-CNT-METRICS-040
  unit: 2
  text: A remaining gap shall stop the work and be reported with `gcov -b` evidence.
  reason: The clause is the 041 phase stop rule that a remaining coverage gap stops the work and is reported
    with gcov -b evidence; the lasting coverage gate reports the gap itself.
  ruling: Commit 79ca822d migrated the stop rule; the coverage gate at tools/dbc/coverage_gate.sh and
    SG-CNT-METRICS-039 carry the surviving rule.
- master_id: SG-CNT-PROBE-001
  unit: 0
  text: 'The lane shall carry `tools/group_probe.c`, a stand-alone program that opens one group of k copies
    of one general-purpose event and prints, for each k from 1 to its cap, the open result, `errno`, `time_enabled`,
    `time_running`, and whether the group ran fully. *Verifier: the program builds with a C compiler and
    no project header, and the table in this spec carries its output.*.'
  reason: The clause is the 041 phase action that added tools/group_probe.c and its measurement table;
    the lasting tool requirement and its verifier are stated by SG-CNT-PROBE-001.
  ruling: "Commit 79ca822d migrated the unit-0 phase action of SG-CNT-PROBE-001 SG-CNT-PROBE-001 and case rdct_product_cases::product.group_probe.standalone decide the tool rule."
- master_id: SG-CNT-PROBE-003
  unit: 1
  text: 'reads, closes, and wall time. *Verifier: Table 3 of this spec.*.'
  reason: The unit is the tail of the 041 probe measurement sentence plus its Table 3 verifier note; the
    normative reads, closes, and wall-time rule is stated by SG-CNT-PROBE-003.
  ruling: Commit 79ca822d migrated the tail; SG-CNT-PROBE-003 and case counters_group_probe_test::probe.one_read_per_size
    decide the measurement rule.
- master_id: SG-CNT-PROBE-004
  unit: 0
  text: 'The lane shall state the measured host, kernel, `kernel.perf_event_paranoid`, `kernel.nmi_watchdog`,
    the CPUID words the program reads, and the date, beside the table it quotes. *Verifier: the record
    at `results/` names each.*.'
  reason: The clause is the one-time 041 host record that named the measured host, kernel, paranoid setting,
    watchdog, CPUID words, and date beside the table; a host reading at one head leaves no lasting requirement,
    and the probe rule is stated by SG-CNT-PROBE-001.
  ruling: Commit 79ca822d migrated the host record; SG-CNT-PROBE-001 and case rdct_product_cases::product.group_probe.standalone
    decide the lasting tool rule, and no host reading is retained.
- master_id: SG-CNT-PROBE-031
  unit: 1
  text: 'Where a probed limit raises a refusal the acceptance run records, the record shall name it. *Verifier:
    one test drives the same count through the decoded path and the probed path and reads one plan from
    both.*.'
  reason: The clause is the 041 acceptance-run rule that a refusal raised by a probed limit is named in
    the acceptance record; the lasting equal-treatment rule is stated by SG-CNT-PROBE-031, and the acceptance
    record was a one-time run artifact.
  ruling: Commit 79ca822d migrated the acceptance rule; SG-CNT-PROBE-031 and case counters_limit_source_test::probe.limit_field_and_count
    decide the equal-treatment rule.
- master_id: SG-CNT-PROBE-040
  unit: 0
  text: '`tools/docs/example_drift.py` shall pass with the new example registered.'
  reason: The clause is the 041 phase action that registered the new example so tools/docs/example_drift.py
    passes; the lasting example gate is stated by SG-CNT-PROBE-037 and its example drift case.
  ruling: "Commit 79ca822d migrated the unit-0 phase action of SG-CNT-PROBE-040 SG-CNT-PROBE-037 and case foundation_docs::mainpage.counter_probe_example decide the example rule."
- master_id: SG-CNT-PROBE-045
  unit: 1
  text: Line coverage shall read 21 or less with the figure stated, and the `LCOV_EXCL` marker count
  reason: The clause is the one-time 041 coverage reading of 21 or less and its LCOV_EXCL marker count;
    the lasting coverage gate is stated by tools/dbc/coverage_gate.sh, and the reading was a head fact.
  ruling: 'Commit 79ca822d migrated the reading; the coverage gate at tools/dbc/coverage_gate.sh carries
    the no-marker rule, and SG-CNT-METRICS-039 states the fake-provider coverage rule. SG-HARN-EXECUTION-691
    and case migrated.package.read_bound were removed as a malformed process-row extraction of the 21-row
    coverage shortfall: the clause read 21 or less as a package read count, no repository gate measured that
    count, and the generic bound fixture was not a deciding case; the lasting rule is tools/dbc/coverage_gate.sh
    and SG-CNT-METRICS-039.'
- master_id: SG-CNT-PROBE-045
  unit: 3
  text: no `--omit-lines`
  reason: The fragment 'no `--omit-lines`' is part of the 041 coverage invocation rule; the lasting invocation
    rule is stated by the coverage gate, which names no omit option.
  ruling: "Commit 79ca822d migrated the unit-3 fragment of SG-CNT-PROBE-045; the coverage gate at tools/dbc/coverage_gate.sh carries the invocation rule."
- master_id: SG-CNT-PROBE-045
  unit: 4
  text: no `--ignore-errors` and no `--remove`
  reason: The fragment 'no `--ignore-errors` and no `--remove`' is part of the 041 coverage invocation rule;
    the lasting invocation rule is stated by the coverage gate, which names neither option.
  ruling: "Commit 79ca822d migrated the unit-4 fragment of SG-CNT-PROBE-045; the coverage gate at tools/dbc/coverage_gate.sh carries the no-suppression rule."
- master_id: SG-CNT-PROBE-045
  unit: 5
  text: no code shaped only for coverage.
  reason: The fragment 'no code shaped only for coverage' is part of the 041 coverage rule; the lasting
    rule is stated by the coverage gate and the constitution anti-slop principle, and the fragment was
    a phase reminder.
  ruling: "Commit 79ca822d migrated the unit-5 fragment of SG-CNT-PROBE-045; the coverage gate at tools/dbc/coverage_gate.sh and Constitution X carry the anti-slop rule."
- master_id: SG-FND-CONTRACTS-004
  unit: 2
  text: any reference to pre-call state shall be an explicit named capture taken at function entry.
  reason: The clause is the 002 design note that any reference to pre-call state is an explicit named
    capture at function entry; the current facility captures only the return value, stated by SG-FND-CONTRACTS-004,
    and the pre-call capture note was not adopted.
  ruling: Commit 79ca822d migrated the design note; SG-FND-CONTRACTS-004 and case dbc_test::contracts.postcondition_capture
    decide the adopted return-value capture rule.
- master_id: SG-FND-NAMING-015
  unit: 2
  text: '`citations-log.md` shall gain one entry that points to the map.'
  action: superseded
  reason: The clause was a 014 documentation step that added one citations-log entry pointing at the rename
    map; the entry now stands at citations-log.md:714 and the lasting rename-map rule is stated by SG-FND-NAMING-015,
    so the one-time addition states no separate requirement.
  ruling: Commit 79ca822d migrated the 014 phase clause; current record SG-FND-NAMING-015 and case foundation_gate::naming_rename_map
    decide the surviving rename-map rule.
- master_id: SG-FND-NAMING-015
  unit: 3
  text: A search shall find no old shipped-header spelling outside the map and the exception list.
  action: superseded
  reason: The search was the 014 verification action that checked the tree at the rename head for old
    shipped-header spellings; the lasting no-stale-spelling rule is stated by SG-FND-NAMING-015 and the
    exception list is stated by SG-FND-NAMING-014, so the one-time search states no separate requirement.
  ruling: Commit 79ca822d migrated the 014 verification clause; current records SG-FND-NAMING-015 and
    SG-FND-NAMING-014 and cases foundation_gate::naming_rename_map and foundation_gate::naming_exception_list
    decide the surviving rules.
- master_id: SG-CNT-COLLECTION-120
  unit: 3
  text: The plan shall record the size this adds to the archive and to each executable that links the
    library
  reason: The clause is the 041 plan action that recorded the archive and executable size the embedding
    adds. The size was a one-time plan measurement, and the lasting unconditional-embed rule is stated
    by SG-CNT-COLLECTION-120 and SG-CNT-COLLECTION-120.2.
  ruling: "Commit 79ca822d migrated the plan action for unit 3 of SG-CNT-COLLECTION-120; SG-CNT-COLLECTION-120 and SG-CNT-COLLECTION-120.2 and cases counters_linux_pmu_seam_test::pmu.embedded_tables and rdct_product_cases::product.source.embed_unconditional decide the embed rule."
- master_id: SG-CNT-COLLECTION-120
  unit: 4
  text: measured on the reference host (Principle VII).
  reason: The fragment 'measured on the reference host' is the tail of the one-time size measurement under
    Principle VII. The lasting embed rule is stated by SG-CNT-COLLECTION-120.2, and the host reading was
    a head fact.
  ruling: "Commit 79ca822d migrated the unit-4 fragment of SG-CNT-COLLECTION-120; SG-CNT-COLLECTION-120.2 and case rdct_product_cases::product.source.embed_unconditional decide the embed rule, and no host reading is retained."
- master_id: SG-CNT-COLLECTION-121
  unit: 0
  text: The counters collection shall ship as version 0.3.0, and `SOVERSION`
  reason: The clause is the one-time 041 release decision that shipped the counters collection as version
    0.3.0 with its SOVERSION. A version number is a head fact, and the lasting semver rule is stated by
    SG-CNT-COLLECTION-164, SG-CNT-COLLECTION-164.1, and the release presets.
  ruling: Commit 79ca822d migrated the release decision; SG-CNT-COLLECTION-164, SG-CNT-COLLECTION-164.1,
    and the release presets carry the semver rule, and no record states version 0.3.0.
- master_id: SG-CNT-COLLECTION-121
  unit: 1
  text: The counters collection shall stay at 0. the requirement adds public surface, a countability value
    that separates a scope refusal from an encoding refusal beside a fixed-size bitmask of supported target
    kinds
  reason: The clause is the 041 semver argument that the new countability value and target bitmask stay
    at the current minor because the change is additive. The lasting additive-bump rule is stated by SG-CNT-COLLECTION-164.
  ruling: Commit 79ca822d migrated the semver argument; SG-CNT-COLLECTION-164 and case rdct_product_cases::product.version.soversion_move
    decide the additive-bump rule.
- master_id: SG-CNT-COLLECTION-121
  unit: 2
  text: 'changes no existing signature, so the change is additive and takes the minor bump under the precedent
    the requirement set. the requirement widens no signature: the disclosure travels in a managed column
    written through the existing `point_sink::put`.'
  reason: The clause is the 041 semver conclusion that the change widens no signature and takes the minor
    bump. The lasting signature and bump rule is stated by SG-CNT-COLLECTION-164.1 and the managed-disclosure
    record.
  ruling: Commit 79ca822d migrated the conclusion; SG-CNT-COLLECTION-164.1 and case rdct_product_cases::product.version.soversion_move
    decide the bump rule.
- master_id: SG-CNT-COLLECTION-123
  unit: 2
  text: A test registered with the test runner shall hide the calibration from that test.
  reason: The clause was the 041 coverage action that hid the calibration from a test it does not belong
    to. The lasting rule is the registered calibration test with no coverage exclusion, stated by SG-CNT-COLLECTION-123.
  ruling: Commit 79ca822d migrated the coverage action; SG-CNT-COLLECTION-123 and case rdct_product_cases::product.calibration.covered
    decide the surviving test rule.
- master_id: SG-CNT-COLLECTION-129
  unit: 0
  text: Every fix in the counters collection shall ship with a test that fails at `6aafd2d` and passes
    after the fix (Principle VI, X.4).
  reason: The clause is the 041 TDD process rule that every fix ships with a test failing at 6aafd2d.
    The commit is a one-time head, and the lasting test rule is the registered suite and the constitution
    TDD principle.
  ruling: Commit 79ca822d migrated the TDD rule; the registered suite and Constitution III carry the lasting
    rule, and no record states the 6aafd2d head.
- master_id: SG-CNT-COLLECTION-135
  unit: 0
  text: Every correction in the counters collection shall be recorded in `citations-log.md` as an entry
    in that file's format
  reason: The clause is the 041 documentation action that recorded each correction in citations-log.md.
    The log entry was a one-time phase artifact, and the lasting correction rule is stated by the surviving
    records of the corrected behavior.
  ruling: Commit 79ca822d migrated the documentation action; the corrected records and their cases carry
    the lasting behavior, and no requirement states the log entry.
- master_id: SG-CNT-COLLECTION-135
  unit: 1
  text: naming the 007, 008, or 011 requirement it restores.
  reason: The fragment 'naming the 007, 008, or 011 requirement it restores' is the tail of the citations-log
    action. The spec numbers were a one-time phase reference, and no lasting requirement remains.
  ruling: "Commit 79ca822d migrated the unit-1 fragment of SG-CNT-COLLECTION-135; the corrected records carry the lasting behavior, and no record names the 007, 008, or 011 reference."
- master_id: SG-CNT-COLLECTION-139
  unit: 0
  text: The pre-existing clang-tidy and coverage-exclusion backlog outside the lines the counters collection
    touches shall stay untouched, and every changed line
  reason: The clause is the 041 phase boundary that left the pre-existing clang-tidy and coverage-exclusion
    backlog untouched. The lasting rule is that touched lines trace to a requirement, stated by the specification
    trace rule, and the backlog was a one-time head fact.
  ruling: Commit 79ca822d migrated the phase boundary; the trace rule in the change process and SG-CNT-COLLECTION-139.1
    carry the lasting rule, and the backlog is not retained.
- master_id: SG-CNT-COLLECTION-139
  unit: 1
  text: The pre-existing clang-tidy and coverage-exclusion backlog outside the lines the counters collection
    touches shall trace to a requirement in this specification (Principle X.3).
  reason: The clause is the 041 trace rule for the pre-existing backlog outside the touched lines. The
    backlog itself was a one-time head fact, and the lasting changed-line trace rule is stated by the
    change process.
  ruling: Commit 79ca822d migrated the trace rule; the changed-line trace rule and the review process
    carry the lasting rule, and no record states the backlog.
- master_id: SG-CNT-COLLECTION-143
  unit: 0
  text: Every corrected decision on a path the kernel alone can execute shall be extracted into a small
    pure function declared in the project's existing private seam header.
  reason: The clause is the 041 correction action that extracted a kernel-only decision into a small pure
    function in the private seam header. The extraction was a phase action, and the lasting corrected
    behavior is stated by the surviving seam records.
  ruling: Commit 79ca822d migrated the extraction action; the surviving seam records and their cases carry
    the corrected behavior, and no requirement states the extraction step.
- master_id: SG-CNT-COLLECTION-143
  unit: 1
  text: That function shall carry a doxygen clause and a paired enforcement site, and a registered test
  reason: The clause is the 041 phase demand that the extracted function carry a doxygen clause, a paired
    enforcement site, and a registered test. The function now stands, and the lasting contract rule is
    stated by SG-CNT-COLLECTION-134.
  ruling: "Commit 79ca822d migrated the unit-1 phase demand of SG-CNT-COLLECTION-143 SG-CNT-COLLECTION-134 and case rdct_product_cases::product.dbc.declaration_pairing decide the pairing rule."
- master_id: SG-CNT-COLLECTION-143
  unit: 2
  text: That function shall drive it over synthetic input.
  reason: The clause is the 041 phase demand that the extracted function be driven over synthetic input.
    The test now stands, and the lasting synthetic-input rule is stated by SG-CNT-COLLECTION-169.1.
  ruling: "Commit 79ca822d migrated the unit-2 phase demand of SG-CNT-COLLECTION-143 SG-CNT-COLLECTION-169.1 and case rdct_migrated_cases::migrated.tests.synthetic_inputs decide the synthetic-input rule."
- master_id: SG-CNT-COLLECTION-143
  unit: 3
  text: The corrected decision shall reach the coverage gates through that function.
  reason: The clause is the 041 phase goal that the corrected decision reach the coverage gates through
    the extracted function. The coverage gate now reads the function, and the phase goal states no separate
    requirement.
  ruling: Commit 79ca822d migrated the phase goal; tools/dbc/coverage_gate.sh and the surviving seam records
    carry the lasting coverage rule.
- master_id: SG-CNT-COLLECTION-143
  unit: 4
  text: A coverage-exclusion marker standing on the kernel-facing wrapper that a granted event alone can
    enter shall stay in place, and the coverage-exclusion marker standing on a release arm of a corrected
    decision
  reason: The clause is the 041 phase instruction that the coverage marker on the granted-event wrapper
    stay in place. The marker placement was a one-time phase decision, and the lasting coverage rule is
    stated by the coverage gate.
  ruling: "Commit 79ca822d migrated the marker instruction for unit 4 of SG-CNT-COLLECTION-143; tools/dbc/coverage_gate.sh carries the lasting marker rule, and the phase placement is not retained."
- master_id: SG-CNT-COLLECTION-143
  unit: 5
  text: A coverage-exclusion marker standing on the kernel-facing wrapper that a granted event alone can
    enter shall go (Principle VI, X.2, X.3).
  reason: The clause is the 041 phase instruction that the coverage marker on a release arm of a corrected
    decision go. The marker removal was a one-time phase action, and the lasting coverage rule is stated
    by the coverage gate.
  ruling: "Commit 79ca822d migrated the marker instruction for unit 5 of SG-CNT-COLLECTION-143; tools/dbc/coverage_gate.sh carries the lasting marker rule, and the phase removal is not retained."
- master_id: SG-CNT-COLLECTION-163
  unit: 0
  text: Each public declaration that commit `cd5cbd1` removed shall have its removal recorded in the version
    lineage with its version bump.
  reason: The clause is the one-time version-lineage entry for two public declarations that commit cd5cbd1
    removed. The commit and the bump were head facts, and the lasting removal is stated by the surviving
    archive surface.
  ruling: Commit 79ca822d migrated the version-lineage entry; the surviving archive surface and case rdct_product_cases::product.counters.limit_symbol
    carry the removal, and no requirement states cd5cbd1.
- master_id: SG-CNT-COLLECTION-163
  unit: 1
  text: Neither declaration shall be restored by the counters collection.
  reason: The clause is the one-time assurance that neither removed declaration is restored. The declarations
    are absent from the current archive, and no lasting requirement remains.
  ruling: Commit 79ca822d migrated the assurance; the current archive surface and case rdct_product_cases::product.counters.limit_symbol
    prove the declarations stay absent.
- master_id: SG-CNT-COLLECTION-168
  unit: 1
  text: Every fix in the counters collection shall record TDD mode (Principle III, 012 the requirement,
    012 the requirement).
  reason: The clause is the 041 process rule that every fix records TDD mode. The mode record was a phase
    artifact, and the lasting test rule is the registered suite under Constitution III.
  ruling: Commit 79ca822d migrated the TDD record rule; the registered suite and Constitution III carry
    the lasting rule, and no record states a per-fix mode field.
- master_id: SG-CNT-COLLECTION-170
  unit: 1
  text: Its release-build median on the reference host shall stay within 5 percent of the median measured
    at the pre-fix head.
  reason: The clause is the one-time release-build median comparison at the pre-fix head, within five
    percent on the reference host. The median was a head measurement, and the lasting sample property
    is stated by SG-CNT-COLLECTION-170.
  ruling: Commit 79ca822d migrated the median comparison; SG-CNT-COLLECTION-170 and case counters_recorder_test::recorder.sample_noexcept
    decide the lasting sample property.
- master_id: SG-CNT-COLLECTION-170
  unit: 2
  text: That bound shall be a recorded measurement with no test asserting it.
  reason: The clause is the one-time rule that the median bound is a recorded measurement with no test
    asserting it. The record was a phase artifact, and the lasting sample property is stated by SG-CNT-COLLECTION-170.
  ruling: Commit 79ca822d migrated the measurement rule; SG-CNT-COLLECTION-170 and case counters_recorder_test::recorder.sample_noexcept
    decide the lasting property, and no median record is retained.
- master_id: SG-CNT-COLLECTION-170
  unit: 3
  text: The measurement shall cover the changes 007 and 012 make to the compile and sampling paths.
  reason: The clause is the one-time scope of the measurement over the compile and sampling paths of 007
    and 012. The scope was a phase fact, and the lasting sample property is stated by SG-CNT-COLLECTION-170.
  ruling: Commit 79ca822d migrated the measurement scope; SG-CNT-COLLECTION-170 and case counters_recorder_test::recorder.sample_noexcept
    decide the lasting property.
- master_id: SG-CNT-COLLECTION-171
  unit: 2
  text: The counters classes shall enter the library (007 the requirement, 007 the requirement, 012 the
    requirement).
  reason: The clause is the 041 refactor action that moved the counters classes into the library archive.
    The move was a one-time phase action, and the lasting archive surface is stated by the symbol test
    and SG-CNT-COLLECTION-132.
  ruling: Commit 79ca822d migrated the move; SG-CNT-COLLECTION-132 and case rdct_product_cases::product.counters.limit_symbol
    carry the lasting archive surface.
- master_id: SG-CNT-COLLECTION-176
  unit: 0
  text: The code the counters collection adds or changes shall reach 100 percent line, branch, and contract
    coverage (012 the requirement).
  reason: The clause is the 041 phase coverage demand that new counters code reach one hundred percent
    line, branch, and contract coverage. The lasting coverage gate is stated by tools/dbc/coverage_gate.sh
    and the contract coverage rules.
  ruling: "Commit 79ca822d migrated the unit-0 phase demand of SG-CNT-COLLECTION-176 tools/dbc/coverage_gate.sh and the contract coverage rules carry the lasting gate."
- master_id: SG-CNT-COLLECTION-176
  unit: 1
  text: The count of coverage-exclusion markers in `source/counters/` shall NOT rise (012 the requirement).
  reason: The clause is the 041 phase rule that the coverage-exclusion marker count in source/counters
    does not rise. The lasting marker budget is stated by the coverage gate and its allowance record.
  ruling: Commit 79ca822d migrated the marker rule; tools/dbc/coverage_gate.sh and the coverage allowance
    record carry the lasting marker budget.
- master_id: SG-CNT-COLLECTION-176
  unit: 2
  text: The clang-tidy warning count of each touched translation unit shall NOT rise (012 the requirement).
  reason: The clause is the 041 phase rule that the clang-tidy warning count of each touched translation
    unit does not rise. The lasting static-analysis gate is the CI naming and tidy check, and the count
    was a head fact.
  ruling: "Commit 79ca822d migrated the phase rule for unit 2 of SG-CNT-COLLECTION-176; the CI naming and tidy gate and the naming check carry the lasting rule, and no record states a warning count."
- master_id: SG-FND-CONTRACTS-034
  unit: 0
  text: The facility shall compile without warnings under the project's strict warning settings, as C++20
    without extensions, on every supported platform (Linux GCC/Clang, macOS AppleClang, Windows MSVC).
  reason: The clause is the 002 compile-warning rule that listed Linux GCC/Clang, macOS AppleClang, and
    Windows MSVC as supported platforms. The later platform decision removed macOS and Windows, so the
    lasting rule is the Linux-only strict compile stated by SG-FND-PLATFORM-001 and SG-FND-PLATFORM-009.
  ruling: Commit 79ca822d migrated the platform list; SG-FND-PLATFORM-001 and SG-FND-PLATFORM-009 and
    case rdct_product_cases::product.presets.pedantic decide the Linux-only strict compile.
- master_id: SG-FND-NAMING-001
  unit: 0
  text: The rename shall change no observable behavior.
  reason: The clause is the 014 rename constraint that the rename changes no observable behavior. The
    rename landed, and the lasting behavior is the current test suite and the renamed public surface.
  ruling: "Commit 79ca822d migrated the rename constraint for unit 0 of SG-FND-NAMING-001; the current suite and SG-FND-NAMING-311 and case rdct_migrated_cases::migrated.foundation.naming_check carry the lasting naming rule, and the rename phase is complete."
- master_id: SG-FND-NAMING-001
  unit: 1
  text: Every test that passed at the gate baseline shall pass after the rename.
  reason: The clause is the 014 rename verification that every test passing at the gate baseline still
    passes. The baseline was a one-time head fact, and the lasting rule is the current green suite.
  ruling: "Commit 79ca822d migrated the verification for unit 1 of SG-FND-NAMING-001; the current suite carries the lasting rule, and no baseline head is retained."
- master_id: SG-FND-NAMING-001
  unit: 3
  text: No test shall be weakened.
  reason: The clause is the 014 rename constraint that no test is weakened. The lasting no-weakening rule
    is the review and test-quality gate, and the rename phase is complete.
  ruling: Commit 79ca822d migrated the constraint; the review and test-quality gate carry the lasting
    rule.
- master_id: SG-FND-NAMING-002
  unit: 0
  text: Each release-preset object file, built with contracts ignored, shall have machine-code text identical
    to its gate-baseline twin after symbol names are normalized.
  reason: The clause is the 014 rename verification that each release-preset object file matches its gate-baseline
    twin after symbol normalization. The baseline twin was a one-time head fact, and the lasting rule
    is the current release build.
  ruling: "Commit 79ca822d migrated the verification for unit 0 of SG-FND-NAMING-002; the current release preset and its tests carry the lasting rule, and no baseline twin is retained."
- master_id: SG-FND-NAMING-003
  unit: 0
  text: The published sampling figures in `docs/pages/counters-overhead.md` shall stay within five percent
    of the gate-baseline figures on the reference host `Linux 7.2.4-1-cachyos x86_64`, AMD Ryzen 9 9950X3D.
  reason: The clause is the 014 rename check that the published sampling figures stay within five percent
    of the gate-baseline figures on one reference host. The host reading was a one-time fact, and the
    lasting overhead page is stated by SG-CNT-COLLECTION-071.
  ruling: Commit 79ca822d migrated the host check; SG-CNT-COLLECTION-071 and case rdct_product_cases::product.docs.counter_overhead
    decide the lasting overhead page, and no baseline host reading is retained.
- master_id: SG-FND-NAMING-004
  unit: 0
  text: The name check shall report zero findings across the tree after the rename.
  reason: The clause is the 014 rename verification that the name check reports zero findings after the
    rename. The rename head was a one-time fact, and the lasting naming gate is stated by SG-FND-NAMING-311.
  ruling: "Commit 79ca822d migrated the verification for unit 0 of SG-FND-NAMING-004; SG-FND-NAMING-311 and case rdct_migrated_cases::migrated.foundation.naming_check decide the lasting naming gate."
- master_id: SG-FND-NAMING-004
  unit: 1
  text: A finding at the rename head shall fail the build.
  reason: The clause is the 014 rename rule that a finding at the rename head fails the build. The head
    was a one-time fact, and the lasting gate is the naming check that fails any finding.
  ruling: Commit 79ca822d migrated the head rule; SG-FND-NAMING-311 and case rdct_migrated_cases::migrated.foundation.naming_check
    decide the lasting gate.
- master_id: SG-FND-NAMING-004
  unit: 2
  text: No other static-analysis count of a translation unit shall rise.
  reason: The clause is the 014 rename rule that no other static-analysis count of a translation unit
    rises. The counts were a head fact, and the lasting static-analysis gate is the CI tidy and naming
    check.
  ruling: Commit 79ca822d migrated the count rule; the CI tidy and naming gate carry the lasting rule,
    and no record states a count.
- master_id: SG-FND-NAMING-007
  unit: 0
  text: The rename shall land as a bisectable sequence.
  reason: The clause is the 014 rename plan rule that the rename lands as a bisectable sequence. The sequence
    was a one-time phase plan, and the lasting review rule is the atomic-commit rule.
  ruling: "Commit 79ca822d migrated the plan rule for unit 0 of SG-FND-NAMING-007; the atomic-commit review rule carries the lasting requirement."
- master_id: SG-FND-NAMING-007
  unit: 3
  text: Each commit shall rename one coherent group, for example one header and its users.
  reason: "The clause is the 014 rename plan rule that each commit renames one coherent group. the plan was a one-time phase action of unit 3, and the lasting review rule is the atomic-commit rule."
  ruling: "Commit 79ca822d migrated the plan rule for unit 3 of SG-FND-NAMING-007; the atomic-commit review rule and the one-group-per-commit review carry the lasting requirement."
- master_id: SG-FND-NAMING-007
  unit: 4
  text: A formatting change that a longer or shorter name forces shall go in the same commit as that name.
  reason: "The clause is the 014 rename plan rule that a formatting change forced by a longer or shorter name goes in the same commit as the name. the plan was a one-time phase action of unit 4, and the lasting review rule is the atomic-commit rule."
  ruling: "Commit 79ca822d migrated the plan rule for unit 4 of SG-FND-NAMING-007; the atomic-commit review rule and the same-commit formatting rule carry the lasting requirement."
- master_id: SG-FND-NAMING-008
  unit: 0
  text: The public API change shall carry a version bump.
  reason: The clause is the 014 rename action that the public API change carries a version bump. The bump
    was a one-time phase action, and the lasting version rule is the release preset and SG-CNT-COLLECTION-164.1.
  ruling: Commit 79ca822d migrated the bump action; SG-CNT-COLLECTION-164.1 and the release preset carry
    the lasting version rule.
- master_id: SG-FND-NAMING-008
  unit: 1
  text: The project version shall move from 0.4.1 to 0.5.0.
  reason: The clause is the one-time 014 version move from 0.4.1 to 0.5.0. A version number is a head
    fact, and the lasting version rule is the release preset.
  ruling: Commit 79ca822d migrated the version move; the release preset carries the lasting version rule,
    and no record states 0.4.1 or 0.5.0.
- master_id: SG-FND-NAMING-008
  unit: 2
  text: The shared-object version shall move from 1 to 2.
  reason: The clause is the one-time 014 shared-object version move from 1 to 2. A SOVERSION is a head
    fact, and the lasting version rule is the release preset and the symbol test.
  ruling: Commit 79ca822d migrated the SOVERSION move; the release preset and case rdct_product_cases::product.counters.limit_symbol
    carry the lasting version rule.
- master_id: SG-FND-NAMING-008
  unit: 5
  text: The version table in the foundation naming's plan shall record the rename.
  reason: The clause is the 014 plan action that the version table records the rename. The table row was
    a one-time phase artifact, and the lasting version rule is the release preset.
  ruling: "Commit 79ca822d migrated the plan action for unit 5 of SG-FND-NAMING-008; the release preset carries the lasting version rule, and the version table row is not retained."
- master_id: SG-FND-CONTRACTS-035
  unit: 2
  text: loop and type invariants shall remain facility-based and be documented as such. **Call-site performance
    and always-on enforcement** (added 2026-09-06, plan review).
  reason: The clause is the 2026-09-06 plan-review note that loop and type invariants remain facility-based
    and that call-site performance and always-on enforcement stay as planned. The note was a plan decision,
    and the lasting contract primitives are stated by SG-FND-CONTRACTS-001.
  ruling: Commit 79ca822d migrated the plan note; SG-FND-CONTRACTS-001 and case dbc_test::contracts.primitives
    decide the lasting facility contract rule.
- master_id: SG-FND-NAMING-016
  unit: 0
  text: The foundation naming shall not change behavior, output text, catalog names, object paths, provenance
    strings, unit tokens, read-mode labels, or error messages.
  reason: The clause is the 014 rename constraint that the rename changes no behavior, output text, catalog
    names, object paths, provenance strings, unit tokens, read-mode labels, or error messages. The rename
    landed, and the lasting behavior is the current suite and public surface.
  ruling: "Commit 79ca822d migrated the rename constraint for unit 0 of SG-FND-NAMING-016; the current suite and SG-FND-NAMING-311 carry the lasting naming rule, and the rename phase is complete."
- master_id: SG-CNT-PROBE-033
  unit: 2
  text: '`kSchemaVersion` shall carry the record in its `x-order` and `properties`'
  reason: The unit text is the split fragment whose subject is the schema version constant; the master
    clause asks the report schema to carry counterLimits in x-order and properties, which SG-CNT-PROBE-033.2
    states.
  ruling: Registry commit 7be1fd0f kept SG-CNT-PROBE-033.2; case rdct_product_cases::product.report.limit_schema
    rejects a schema copy without the counterLimits key.
- master_id: SG-CNT-PROBE-033
  unit: 4
  text: '`kSchemaVersion` shall stand in `required`.'
  reason: The unit text is a split fragment that reads kSchemaVersion shall stand in required, while the
    master sentence says no key of the counterLimits record stands in required; the schema still lists
    schemaVersion in required, so the fragment contradicts the master.
  ruling: Commit b1975200 set the report schema; SG-CNT-PROBE-033.2 and case rdct_product_cases::product.report.limit_schema
    prove counterLimits stays out of required.
- master_id: SG-CNT-PROBE-037
  unit: 1
  text: registered in `example/CMakeLists.txt`, that prints each core device, its limit, and where the
    limit came from, or `no limit` where no `perf_event_open` answers.
  reason: The clause is the 055 instruction that the counter probe example print each core device, its
    limit, and the limit source; the example and its expected file are stated by SG-CNT-PROBE-037.1, and
    SG-CNT-PROBE-037.4 keeps a byte compare out because a runner may refuse perf_event_open.
  ruling: Commit 79ca822d migrated the example instruction; SG-CNT-PROBE-037.1 and case foundation_docs::mainpage.counter_probe_example
    decide the example and expected file, and SG-CNT-PROBE-037.4 decides the absent fold test.
- master_id: SG-FND-NAMING-016
  unit: 2
  text: It shall not rename a file, a CMake target, a CMake option, a preset, or the package.
  reason: The clause is the 014 change-scope rule that the rename touched no file name, CMake target,
    CMake option, preset, or package name; the rename landed without those edits and the lasting surface
    is the current tree.
  ruling: "Commit 79ca822d migrated the 014 constraint for unit 2 of SG-FND-NAMING-016; the names in CMakeLists.txt and CMakePresets.json carry the surface, and SG-FND-NAMING-311 with case foundation_gate::naming_gate decides the naming rule."
- master_id: SG-FND-NAMING-016
  unit: 3
  text: It shall not edit a closed spec directory, except the logged wording correction in the requirement.
  reason: The clause is the 014 change-scope rule that no closed spec directory was edited except one
    logged wording correction; that edit is the 013 spec correction the successor log records.
  ruling: "Commit 79ca822d migrated the 014 constraint for unit 3 of SG-FND-NAMING-016; commit 12d01dcb returned specs/045-merge-fixes to its 7be1fd0f text, and SG-FND-PLATFORM-019 with case foundation_docs::platform.merged_platform_text decides the merged-tree rule."
- master_id: SG-FND-NAMING-017
  unit: 1
  text: Implementation shall search every gate, script, and workflow again at the rename head and
  reason: The clause is the 014 verification step that searched every gate, script, and workflow at the
    rename head and listed each hit; the hit list was a one-time audit artifact in the 014 specification.
  ruling: Commit 79ca822d migrated the audit step; SG-FND-NAMING-305 and case rdct_migrated_cases::migrated.foundation.reference_update
    decide the lasting reference-update rule.
- master_id: SG-FND-NAMING-018
  unit: 1
  text: A further site of the same clash, found at implementation, shall join the list and
  reason: The clause is the 014 plan step that a further clash site joins the specification list; the
    list was a plan artifact, and the lasting removal rule covers every clash site.
  ruling: "Commit 79ca822d migrated the plan step for unit 1 of SG-FND-NAMING-018; SG-FND-NAMING-306 and case rdct_migrated_cases::migrated.foundation.qualification_sites decide the removal at each site."
- master_id: SG-FND-NAMING-019
  unit: 1
  text: The specification shall list each suppression that remains, with its exception entry.
  reason: The clause is the 014 plan step that the specification list each suppression that remains with
    its exception entry; the two remaining suppression sites were retired, so the list holds no entry.
  ruling: "Commit 79ca822d migrated the plan step for unit 1 of SG-FND-NAMING-019; SG-FND-NAMING-012 and case foundation_gate::naming_suppressions prove the retired sites, and SG-FND-NAMING-014 decides the exception list."
- master_id: SG-FND-NAMING-020
  unit: 1
  text: The closed-directory edit shall be recorded in the successor log, beside the section "Corrections
    after the 013 merge".
  reason: The clause is the 014 documentation step that the closed-directory edit appears in the successor
    log beside the Corrections section; that entry was written at the amendment and no test reads a successor
    log.
  ruling: Commit 79ca822d migrated the documentation step; SG-FND-NAMING-020 and case foundation_gate::naming_stale_docs
    decide the two stale claims, and no current record names a successor log.
- master_id: SG-FND-NAMING-021
  unit: 0
  text: No rename commit shall land before the gate baseline exists.
  reason: The clause is the 014 ordering rule that no rename commit lands before the gate baseline exists;
    the sequence is history, and the baseline commit is recorded by SG-FND-NAMING-308.
  ruling: Commit 79ca822d migrated the ordering rule; SG-FND-NAMING-308 and case rdct_migrated_cases::migrated.foundation.baseline_record
    decide the baseline record, and no current record orders past commits.
- master_id: SG-FND-PLATFORM-012
  unit: 0
  text: '`README.md` shall state that Linux is the supported platform, and'
  reason: The clause asked README to state Linux is the supported platform; commit 245e6de6 rewrote the
    main page and moved that sentence to docs/pages/building.md, where SG-FND-PLATFORM-012 now points.
  ruling: Commit 245e6de6 moved the platform text to the building page; SG-FND-PLATFORM-012 and case foundation_gate::platform_docs_platform
    decide the Linux-supported sentence there.
- master_id: SG-FND-PLATFORM-012
  unit: 1
  text: '`README.md` shall tell a macOS or Windows reader that no build is offered.'
  reason: The clause asked README to tell a macOS or Windows reader that no build is offered; commit 245e6de6
    moved the no-build sentence to docs/pages/building.md.
  ruling: Commit 245e6de6 moved the no-build sentence; SG-FND-PLATFORM-012 and case foundation_gate::platform_docs_platform
    decide that sentence on the building page.
- master_id: SG-FND-PLATFORM-013
  unit: 0
  text: '`README.md`''s vendored-autotools bootstrap section shall carry the Debian-family and RPM-family
    instructions and'
  reason: The clause asked README's vendored-autotools bootstrap section to carry Debian-family and RPM-family
    instructions; commit 245e6de6 moved the bootstrap section to docs/pages/building.md.
  ruling: "Commit 245e6de6 moved the bootstrap section for unit 0 of SG-FND-PLATFORM-013; SG-FND-PLATFORM-013 and case foundation_gate::platform_docs_bootstrap decide the apt-get and dnf lines on the building page."
- master_id: SG-FND-PLATFORM-013
  unit: 1
  text: '`README.md`''s vendored-autotools bootstrap section shall no longer instruct a reader to install
    the toolchain with a macOS package manager.'
  reason: The clause asked README's bootstrap section to drop the macOS package-manager instruction; the
    section moved to docs/pages/building.md, where the instruction is absent.
  ruling: "Commit 245e6de6 moved the bootstrap section for unit 1 of SG-FND-PLATFORM-013; SG-FND-PLATFORM-013 and case foundation_gate::platform_docs_bootstrap prove no brew install line remains."
- master_id: SG-FND-PLATFORM-014
  unit: 5
  text: Its header comment listing the package sets it handles shall drop the macOS package manager.
  reason: The clause is the 014 header/declaration-comment edit that dropped the brew macOS package
    manager from the package sets the module handles; the comment now names apt-get and dnf only, and no
    test reads a comment.
  ruling: Commit 5d169a01 changed the header comment with the four diagnostic sites; SG-FND-PLATFORM-014
    and case foundation_gate::platform_autotools_diagnostics decide the surviving diagnostic text.
- master_id: SG-FND-PLATFORM-015
  unit: 2
  text: verify instructions, and its CI matrix line
  reason: The unit is the split fragment verify instructions, and its CI matrix line, which carries no
    verb; the master sentence is stated by SG-FND-PLATFORM-015.
  ruling: Commit 79ca822d migrated the fragment with the AGENTS instruction rule; SG-FND-PLATFORM-015
    and case foundation_gate::platform_agents_presets decide the Linux presets and the CI line.
- master_id: SG-FND-PLATFORM-019
  unit: 0
  text: No file under the merged specification tree shall change, apart from this specification's own
    files created after it.
  reason: The clause is the 014 change-scope check that no merged spec file changed apart from the feature's
    own new files; commit 12d01dcb returned the one edited file to its 7be1fd0f text.
  ruling: Commit 12d01dcb restored specs/045-merge-fixes; SG-FND-PLATFORM-019 and case foundation_docs::platform.merged_platform_text
    decide the merged spec text.
- master_id: SG-FND-PLATFORM-020
  unit: 1
  text: test shall change in behaviour
  reason: The unit is the split fragment that lost the master's no, so it reads test shall change in behaviour
    while the master forbids any behaviour change; the 014 change touched no C++ source, header, or test.
  ruling: Commit 5d169a01 changed only documents and CMake diagnostic text; the current suite carries
    behavior, and SG-FND-PLATFORM-020 with case foundation_docs::platform.header_no_platform_branch decides
    the header rule.
- master_id: SG-FND-PLATFORM-020
  unit: 3
  text: no data model
  reason: The unit is the split fragment no data model from the 014 no-change constraint; the platform
    narrowing added or removed no data model, and the registry holds no data-model change record.
  ruling: "Commit 5d169a01 changed documents and diagnostic strings only for unit 3 of SG-FND-PLATFORM-020; no current record states a data model, and SG-FND-PLATFORM-020 with case foundation_docs::platform.header_no_platform_branch decides the surviving header rule."
- master_id: SG-FND-PLATFORM-020
  unit: 4
  text: no runtime behaviour
  reason: The unit is the split fragment no runtime behaviour from the 014 no-change constraint; the change
    touched no runtime path, and the suite is the lasting proof.
  ruling: "Commit 5d169a01 changed documents and diagnostic strings only for unit 4 of SG-FND-PLATFORM-020; the current suite carries runtime behavior, and SG-FND-PLATFORM-020 with case foundation_docs::platform.header_no_platform_branch decides the header rule."
- master_id: SG-FND-PLATFORM-021
  unit: 0
  text: The file's presets shall be brought into line with the committed set so `cmake --preset=dev` and
    `ctest --preset=dev` keep working locally.
  reason: The clause is the 014 local action that brought a developer's ignored CMakeUserPresets file
    into line with the committed set; the file is untracked, so the action leaves no tracked diff and
    no test reads it.
  ruling: Commit 5d169a01 landed the tracked preset change; SG-FND-PLATFORM-021 and case foundation_docs::platform.presets_gitignored
    decide the ignored-file rule.
- master_id: SG-FND-NAMING-021
  unit: 2
  text: The plan shall record the passing test set, the gate results, and the name-check finding count
    per translation unit at that commit.
  reason: The clause asks the 014 plan to record the passing test set, the gate results, and the name-check
    finding count per translation unit at the baseline commit; the per-translation-unit split was a plan
    artifact, and SG-FND-NAMING-308 keeps the baseline record with one finding count.
  ruling: "Commit 79ca822d migrated the plan step for unit 2 of SG-FND-NAMING-021; SG-FND-NAMING-308 and case rdct_migrated_cases::migrated.foundation.baseline_record decide the baseline record, and no current record splits a finding count by translation unit."
- master_id: SG-FND-PROSE-009
  unit: 0
  text: 'For every commit in the checked range, the title shall have the form `<Section>: <Imperative
    description>`, with a single space after the colon'
  reason: 'The master''s single-space demand is the form rule at its sharpest: the gate regex `^([^: ]+):
    (\S.*)$` requires exactly one space after the colon, and the record states the same form Section:
    imperative description. The master''s phrasing adds no lasting requirement beyond the stated form.'
  ruling: The form regex in tools/prose/prose_gate.py (TITLE_FORMAT_RE, line 1000) enforces the one-space
    form; case prose_gate_fixtures::commit.title_form decides the form rule.
- master_id: SG-FND-PROSE-009
  unit: 1
  text: no trailing period, and a total length of 50 characters or fewer.
  reason: The record states the clause's two demands in full; the demands are no trailing period and a total length
    of 50 characters or fewer. Its deciding case observes the trailing-period fixture and the 51-character title.
    The master's phrasing adds no separate requirement.
  ruling: Case prose_gate_fixtures::commit.title_form decides the trailing period and the 51-character title for
    registry record SG-FND-PROSE-009.
- master_id: SG-FND-PROSE-010
  unit: 1
  text: The section token shall be editable as data so a new section token is a one-line change carried
    in the pull request that first uses it.
  reason: The master's "carried in the pull request that first uses it" framing is a process statement
    about how a new token arrives, not a gate obligation; the record keeps the editable-list rule and
    the one-line data change, decided by the sections-data case.
  ruling: Case foundation_docs::prose.sections_data decides the editable configured list for registry record
    SG-FND-PROSE-010.
- master_id: SG-FND-PROSE-013
  unit: 0
  text: A body shall follow the title after one blank line, wrapped at 72 columns or fewer, with any exemption
    marker substring stripped before measuring, except where the commit changes no more than the configured
    number of lines (default 5), the mechanical stand-in for the template's `genuinely trivial` exemption.
  reason: The clause's substantive demands, the body after one blank line, the 72-column wrap with the
    marker stripped before measuring, and the five-line trivial exemption, are all carried by the record's
    statement and decided by its deciding case; the master's "mechanical stand-in for the template's genuinely
    trivial exemption" phrasing adds no lasting requirement.
  ruling: Case prose_gate_fixtures::commit.body_wrap decides the body, the wrap, the marker strip, and the trivial
    exemption for registry record SG-FND-PROSE-013.
- master_id: SG-FND-PROSE-016
  unit: 0
  text: The commit check shall cover every commit in the head range of a pull request and every commit
    newly pushed to the default branch, so a squash-merged landing commit is checked separately from the
    commits it collapses. **Reporting and integration**.
  reason: The record's "every commit newly pushed to the default branch" covers the squash-merged landing
    commit directly, because a landing commit is the new commit that lands; the master's "checked separately
    from the commits it collapses" framing and its "Reporting and integration" heading are process notes,
    not registry requirements.
  ruling: Case foundation_docs::prose.commit_range decides the head-range and newly-pushed-branch commit checks for
    registry record SG-FND-PROSE-016.
- master_id: SG-FND-PROSE-017
  unit: 0
  text: Every report shall name the source (a file with a line number, or a commit with a short hash),
    the stable rule identifier, the offending token, and the rule family, in a form a reviewer can act
    on and a machine can parse.
  reason: The record states the report-fields clause in full and demands each violation report carry its source,
    stable rule identifier, offending token and rule family in a machine-parseable form; the master's
    file-with-line-number and commit-with-short-hash parenthetical and the reviewer-can-act framing add no lasting
    requirement.
  ruling: Case foundation_docs::prose.report_fields decides the source, id, token and family report for registry
    record SG-FND-PROSE-017.
- master_id: SG-FND-PROSE-018
  unit: 0
  text: The gate shall exit zero when it finds nothing and non-zero otherwise, so any caller can use it
    as a binary check (constitution Principle X.4).
  reason: 'The record states the binary-exit clause in full: the gate exits zero when it finds nothing and non-zero
    otherwise. The master''s constitution parenthetical adds no registrable requirement.'
  ruling: Case foundation_docs::prose.exit_status decides the zero-on-clean and non-zero-on-finding rule for
    registry record SG-FND-PROSE-018.
- master_id: SG-FND-PROSE-019
  unit: 0
  text: One command shall run both checks locally from a clean checkout, using tooling already present
    in the developer environment, and that command
  reason: 'The record states the one-command local-check clause in full: one command runs both checks locally from a
    clean checkout with existing tooling, documented in the README. The master''s developer-environment framing adds
    no lasting requirement.'
  ruling: Case foundation_gate::prose_local_command decides the one-command rule for registry record
    SG-FND-PROSE-019.
- master_id: SG-FND-PROSE-020
  unit: 0
  text: The gate shall run as a Linux CI job on every pull request and on every push to the default branch
  reason: The CI-job demand is carried by the nine-hard-gate job-set record and the gate-commands record,
    which both name the prose-lint job and its gate commands; the master's Linux-platform qualifier and
    the re-creable-interactively framing add no lasting requirement.
  ruling: Cases foundation_docs::naming.hard_gate_list and foundation_docs::ci.gate_commands decide the job set and
    the gate commands for registry records SG-HARN-EXECUTION-513 and SG-HARN-EXECUTION-513.1.
- master_id: SG-FND-PROSE-020
  unit: 1
  text: following the existing job conventions so the CI artifact is re-creable interactively from the
    same commands (constitution Principle VIII).
  reason: The job-conventions clause is carried by the hard-gate job-set record, which asserts the job
    names against the constitution; the master's re-creable-interactively framing adds no registry requirement.
  ruling: Case foundation_docs::naming.hard_gate_list decides the nine hard-gate jobs with no waiver for registry
    record SG-HARN-EXECUTION-513.
- master_id: SG-FND-PROSE-021
  unit: 0
  text: 'The gate shall add no external runtime dependency to the library and no dependency to the project
    beyond tooling the CI runners already install for the existing checks (constitution, Additional Constraints:
    Dependencies).'
  reason: 'The record states the no-external-dependency clause in full: no external runtime dependency on the library
    and no dependency beyond CI-installed tooling. The master''s constitution citation and runner phrasing add no
    requirement.'
  ruling: Case foundation_gate::prose_no_runtime_dependency decides the import check for registry record
    SG-FND-PROSE-021.
- master_id: SG-FND-PROSE-022
  unit: 0
  text: 'Landing the foundation prose shall amend the constitution in three parts: (i) the deferral-resolution
    edits, the two deferred items in the Sync Impact Report resolve, Principle XI.6 names the delivered
    check in place of the deferral, and Principle VIII''s gate bullet names it, so the tree carries no
    stale deferral after the merge'
  reason: 'The record states the constitution-amendment clause in full: the change amends the constitution deferral
    resolutions, self-quotation markers, version, lineage row and footer dates. The master''s process-step framing
    adds no lasting requirement.'
  ruling: Case foundation_gate::prose_constitution_amendment decides the prose-lint mentions in the constitution for
    registry record SG-FND-PROSE-022.
- master_id: SG-FND-PROSE-023
  unit: 0
  text: The checker's own fixtures shall cover every rule family in both directions, a case that must
    be reported and a case that must stay silent, and those fixtures
  reason: 'The record states the fixtures-both-directions clause in full: the gate covers every rule family in both
    directions with its own fixtures, run inside the gate itself. The master''s checker-framing adds no lasting
    requirement.'
  ruling: Case foundation_docs::prose.fixtures_both_directions decides the fixture families for registry record
    SG-FND-PROSE-023.
- master_id: SG-HARN-COMPARISON-002
  unit: 0
  text: When the host sets perf_event_paranoid to -1, the library shall refuse an attribute naming no
    pmu type.
  reason: The record states the attribute-refusal clause in full with the same trigger and the same demand; the
    master's "when the host sets" wording adds no separate requirement.
  ruling: Case counters_kernel_calls_test::kernel.real_open_refused decides the refusal for registry record
    SG-HARN-COMPARISON-002.
- master_id: SG-HARN-COMPARISON-003
  unit: 0
  text: When the coverage gate reads the trace, the gate shall report both swapped switch lines as covered.
  reason: The master's report-both-switch-lines-as-covered demand was replaced by the fail-on-uncovered
    restatement, which the record keeps; no current record carries the master's coverage-report wording.
  ruling: Case rdct_store_gate::coverage_switch_lines decides the fail on the uncovered switch lines for registry
    record SG-HARN-COMPARISON-003.
- master_id: SG-HARN-COMPARISON-004
  unit: 0
  text: When the coverage gate reads the trace, the gate shall report every unmarked counters line as
    covered.
  reason: The master's report-every-unmarked-line-as-covered demand is no longer the restated coverage
    behavior; the registry keeps the collision-refusal record and the fail-on-uncovered-switch-lines record,
    and no record carries the master's coverage-report wording.
  ruling: Case counters_metric_lookup_test::metrics.duplicate_collision decides the collision refusal for registry
    record SG-HARN-COMPARISON-004.
- master_id: SG-HARN-COMPARISON-004.1
  unit: 0
  text: The gate shall keep a kept marker's lines out of the coverage denominator.
  reason: No current record carries the coverage-denominator demand; the coverage records keep the pass/fail
    demands and the accepted-exceptions rule, and no record pins a kept-marker exclusion of lines from
    a denominator.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides the no-exclusion rule with no kept-marker
    denominator exclusion for registry record SG-HARN-COMPARISON-015.
- master_id: SG-HARN-COMPARISON-005
  unit: 0
  text: When the fix lands, `git grep -c LCOV_EXCL -- source include` shall read less than 94, or
  reason: The LCOV_EXCL marker-count clause is a process/spec demand for the 055 phase; the registry keeps
    the no-exclusion-setting rule and no record pins an exact marker count.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides the no-exclusion rule, keeping the marker
    count out of any record for registry record SG-HARN-COMPARISON-015.
- master_id: SG-HARN-COMPARISON-005
  unit: 1
  text: When the fix lands, `git grep -c LCOV_EXCL -- source include` shall read 94 with a written reason
    for each kept marker.
  reason: The written-reason-per-kept-marker clause is a process/spec demand; no current record pins a
    reason per marker. The registry keeps the no-exclusion-setting rule and the accepted-exceptions rule.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides the no-exclusion rule, with no per-marker
    reason for registry record SG-HARN-COMPARISON-015.
- master_id: SG-HARN-COMPARISON-005
  unit: 2
  text: Each marker a scripted answer now reaches shall be removed.
  reason: The remove-markers-a-scripted-answer-reaches clause is process-spec language; no current record
    carries a marker-removal rule. The registry keeps the no-exclusion rule and no record names a marker
    removal.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides the no-exclusion rule, with no marker
    removal for registry record SG-HARN-COMPARISON-015.
- master_id: SG-HARN-COMPARISON-005
  unit: 4
  text: 'The PR body shall give the count by file and the kept list, one reason per marker. **Part B:
    jitter probe** (Refs the requirement N13c-F).'
  reason: The PR-body-count-by-file-and-kept-list clause is a process/spec demand for one PR; the registry
    keeps the probe-record lane-table rule and no record pins the per-file marker reason.
  ruling: Case foundation_docs::comparison.probe_unit_record decides the final-head lane table for registry record
    SG-HARN-COMPARISON-041.2.
- master_id: SG-HARN-COMPARISON-006.2
  unit: 0
  text: While the window test runs its scripted clock, the repository shall carry no banned time source
    in its test sources.
  reason: The no-banned-time-source-in-test-sources clause is carried by the no-sleep-and-time-source-read
    rule; the master's scripted-clock framing adds no registry requirement.
  ruling: Case rdct_product_cases::product.tests.no_sleep_clock decides the no-sleep rule for registry record
    SG-HARN-COMPARISON-029.
- master_id: SG-HARN-COMPARISON-007
  unit: 0
  text: When the scripted plan runs the sine arm of `harness_fwq_ftq_test`, the sine arm shall compute
    the delta in a signed 64-bit type (`windowStep` plus the amplitude times the sine, truncated toward
    zero, the value the standing path answered) and
  reason: The sine-arm signed-delta clause is carried by the signed-delta record; the master's scripted-plan
    framing, the windowStep detail and the signed-64-bit elaboration add no registry requirement beyond
    the record's own signed-delta demand.
  ruling: Case rdct_migrated_cases::migrated.harness.sine_delta_type decides the signed-delta type for registry
    record SG-HARN-COMPARISON-723.
- master_id: SG-HARN-COMPARISON-007
  unit: 1
  text: When the scripted plan runs the sine arm of `harness_fwq_ftq_test`, the sine arm shall clamp the
    result at 0.
  reason: The clamp-the-result-at-zero clause is process-spec language for the scripted plan; no current
    record carries a clamp rule. The registry keeps the signed-delta rule.
  ruling: Case rdct_migrated_cases::migrated.harness.sine_delta_type decides the signed-delta type, and no record
    clamps the delta for registry record SG-HARN-COMPARISON-723.
- master_id: SG-HARN-COMPARISON-007
  unit: 2
  text: The sanitize and tsan presets shall report no finding in the jitter tests.
  reason: The sanitize-and-tsan-no-finding-in-jitter-tests clause is process-spec language; the registry
    keeps the ci-tsan preset and tsan-suite records and no record pins the jitter-test finding silence.
  ruling: Cases rdct_product_cases::product.preset.tsan and product.tests.tsan_concurrent decide the sanitizer rules
    for the ci-tsan preset and tsan suite, and no entry pins the jitter-test silence.
- master_id: SG-HARN-COMPARISON-009.2
  unit: 0
  text: When a tree-mode run finishes, the run shall exit zero or one.
  reason: "The record states the exit-zero-or-one-in-tree-mode clause in full; the 'when a run finishes' trigger adds no lasting requirement to the clause of SG-HARN-COMPARISON-009.2."
  ruling: Case rdct_migrated_cases::migrated.harness.tree_exit decides the tree-mode exit rule for registry record
    SG-HARN-COMPARISON-715.
- master_id: SG-HARN-COMPARISON-009.1
  unit: 0
  text: When a tree-mode run finishes, the gate shall report source, unit and skip counters equal to its
    own discovery.
  reason: "The record states the counters-equal-to-discovery clause in full; the 'when a run finishes' trigger adds no lasting requirement to the clause of SG-HARN-COMPARISON-009.1."
  ruling: Case rdct_migrated_cases::migrated.harness.tree_counters decides the tree-mode counter report for registry
    record SG-HARN-COMPARISON-714.
- master_id: SG-HARN-COMPARISON-013
  unit: 0
  text: When a seam-driven counters test runs (the `kernel_calls`, `pmu_provider`, `pmu_window` and `linux_pmu_seam`
    tests and every other counters test the fix touches), it shall use no sleep
  reason: The no-sleep-no-clock-no-real-CPU/sysfs/procfs/perf clause is carried by the no-sleep-and-time-source
    rule and the real-open-refused record; the master's seam-driven phrasing adds no registry requirement.
  ruling: Cases rdct_product_cases::product.tests.no_sleep_clock and
    counters_kernel_calls_test::kernel.real_open_refused decide the no-sleep and the refusal rules for registry
    records SG-HARN-COMPARISON-029 and SG-HARN-COMPARISON-002.
- master_id: SG-HARN-COMPARISON-013
  unit: 2
  text: no real CPU identity
  reason: "The no-real-CPU-identity clause is carried by the refusal and identity records; the master's seam framing adds no lasting requirement beyond the no-real-CPU-identity clause this unit carries."
  ruling: Cases counters_pmu_provider_test::pmu.no_row_identity and kernel.real_open_refused decide the identity and
    refusal rules for registry records SG-HARN-COMPARISON-001 and SG-HARN-COMPARISON-002.
- master_id: SG-HARN-COMPARISON-013
  unit: 4
  text: no procfs and no real `perf_event_open` answer.
  reason: "The no-procfs-and-no-real-perf_event_open clause is carried by the refusal record; the master's seam framing adds no lasting requirement beyond the no-procfs-and-no-real-perf_event_open clause this unit carries."
  ruling: Case counters_kernel_calls_test::kernel.real_open_refused decides the real-open refusal for registry
    record SG-HARN-COMPARISON-002.
- master_id: SG-HARN-COMPARISON-014
  unit: 1
  text: User-visible behavior shall change by the fixes above alone
  reason: The user-visible-change-only clause is process-spec language; the registry keeps the exit-2
    record and the no-new-option rule, and no entry pins the change-by-fixes-alone prohibition.
  ruling: Case harness_cli_test::option.invalid_value decides the exit-2 rule for registry record
    SG-HARN-COMPARISON-014.
- master_id: SG-HARN-COMPARISON-015
  unit: 0
  text: When the fix lands, the tree shall carry no exclusion marker
  reason: 'The record states the no-exclusion-marker-and-keep-exceptions clause in full: the coverage gate adds no
    exclusion setting and keeps the accepted exceptions. The master''s exact marker-count framing adds no registry
    requirement.'
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides the no-exclusion rule for registry record
    SG-HARN-COMPARISON-015.
- master_id: SG-HARN-COMPARISON-015
  unit: 4
  text: 'The time-source gate (`test/time_source_gate.sh`) shall pass: the bound files of Part B introduce
    no new time source.'
  reason: The time-source-gate clause is carried by the time-source-gate case, which scans every file
    and confirms the gate exits 0; the master's Part B bound-files phrasing adds no lasting requirement.
  ruling: Case time_source_gate::registration.time_source decides the time-source scan for registry record
    SG-HARN-REGISTRATION-025.
- master_id: SG-HARN-COMPARISON-017
  unit: 1
  text: no repository read of the written trace shall suppress the `inconsistent` class.
  reason: 'The no-suppression clause is carried by the inconsistent-class rule: the gate shall report
    no `inconsistent` class; the master''s capture-is-one-read framing adds no lasting requirement beyond
    the rule.'
  ruling: Case rdct_migrated_cases::migrated.harness.inconsistent_class decides the no-inconsistent-class rule for
    registry record SG-HARN-COMPARISON-718.
- master_id: SG-HARN-COMPARISON-017
  unit: 2
  text: The capture list carries a second `inconsistent` cause, the end-line record of the function that
    `SG_BENCHMARK_F` generates, which `0eed39c2` recorded for the requirement the requirement shall classify
    it.
  reason: The capture-list-second-cause narrative of the phase is process-spec language; the registry
    keeps the inconsistent-class rule and no entry pins one capture's second cause.
  ruling: Case rdct_migrated_cases::migrated.harness.inconsistent_class decides the no-inconsistent-class rule, and
    no entry pins the second cause for registry record SG-HARN-COMPARISON-718.
- master_id: SG-HARN-COMPARISON-018
  unit: 0
  text: When the cause stands known, the repair shall remove it without changing the contract or the run
    behavior.
  reason: 'The record states the repair-scope clause in full: the change removes the cause without changing the
    contract or the run behavior. The master''s wording adds no separate requirement.'
  ruling: Case rdct_migrated_cases::migrated.harness.repair_scope decides the repair scope for registry record
    SG-HARN-COMPARISON-716.
- master_id: SG-HARN-COMPARISON-018
  unit: 1
  text: The repair shall not move code merely to lose counters
  reason: The no-moving-code-to-lose-counters prohibition is process-spec language; the registry keeps
    the repair-scope rule and no entry pins the counter-loss prohibition.
  ruling: Case rdct_migrated_cases::migrated.harness.repair_scope decides the repair scope, and no entry pins the
    counter-loss prohibition for registry record SG-HARN-COMPARISON-716.
- master_id: SG-HARN-COMPARISON-018
  unit: 2
  text: add a dummy path or remove a check.
  reason: The add-a-dummy-path-or-remove-a-check prohibition is process-spec language; the registry keeps
    the repair-scope rule and no entry pins the dummy-path prohibition.
  ruling: Case rdct_migrated_cases::migrated.harness.repair_scope decides the repair scope, and no entry pins the
    dummy-path prohibition for registry record SG-HARN-COMPARISON-716.
- master_id: SG-HARN-COMPARISON-020
  unit: 0
  text: When the phase measures coverage, it shall cover the remaining legitimate inputs with real tests.
  reason: The phase-coverage clause is process-spec language for the coverage phase; the registry keeps
    the coverage-gate fail-below-100-percent rule and no entry pins the remaining-inputs wording.
  ruling: Case rdct_migrated_cases::migrated.coverage.touched_scope decides the coverage gate for registry record
    SG-CNT-COLLECTION-137.
- master_id: SG-HARN-COMPARISON-021
  unit: 0
  text: When the phase lands, the tree shall keep only the two already-approved closed-enumeration `BR`
    markers on `switch (slot.source)` in `source/counters/linux_pmu/group_io.cpp` under G-29, beside the
    separately accepted existing exceptions.
  reason: The approved-BR-marker-count clause is process-spec language for the phase; the registry keeps
    the no-exclusion-setting rule and no entry pins one approved marker count.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides the no-exclusion rule, keeping the
    approved marker counts in specs for registry record SG-HARN-COMPARISON-015.
- master_id: SG-HARN-COMPARISON-022
  unit: 0
  text: When a required cold branch position is not reachable through the legitimate input contract, the
    record shall list the exact file, line and arms with its evidence, and the row
  reason: The cold-branch-evidence clause is process-spec language for the record; the registry keeps
    the cold-branch-listing record and no entry pins the file-line-arm listing.
  ruling: Case rdct_migrated_cases::migrated.harness.cold_branches decides the cold-branch listing for registry
    record SG-HARN-COMPARISON-717.
- master_id: SG-HARN-COMPARISON-022
  unit: 1
  text: When a required cold branch position is not reachable through the legitimate input contract, the
    record shall stay open inside the allowance of 21.
  reason: The record-stays-open-within-the-allowance clause is carried by the shortfall rule, which keeps
    the branch shortfall at or below the recorded allowance; the master's process framing adds no registry
    requirement.
  ruling: Case rdct_migrated_cases::migrated.harness.branch_shortfall decides the shortfall rule for registry record
    SG-HARN-COMPARISON-719.
- master_id: SG-HARN-COMPARISON-022
  unit: 2
  text: The phase shall not change the allowance and
  reason: The no-changing-the-allowance prohibition is process-spec language; the registry keeps the shortfall
    rule and no entry pins the allowance prohibition.
  ruling: Case rdct_migrated_cases::migrated.harness.branch_shortfall decides the shortfall rule, with no allowance
    prohibition for registry record SG-HARN-COMPARISON-719.
- master_id: SG-HARN-COMPARISON-022
  unit: 3
  text: The phase shall not invent an exception.
  reason: The no-inventing-an-exception prohibition is process-spec language; the registry keeps the cold-branch-listing
    record and no entry pins the exception prohibition.
  ruling: Case rdct_migrated_cases::migrated.harness.cold_branches decides the cold-branch listing, with no
    exception prohibition for registry record SG-HARN-COMPARISON-717.
- master_id: SG-HARN-COMPARISON-023
  unit: 0
  text: The harness comparison component shall no repository coverage command carries the `inconsistent`
    class, the capture list included.
  reason: The harness-comparison-no-inconsistent-class clause is carried by the no-inconsistent-class
    record; the master's capture-list framing adds no lasting requirement.
  ruling: Case rdct_migrated_cases::migrated.harness.inconsistent_class decides the no-inconsistent-class rule for
    the harness comparison component for registry record SG-HARN-COMPARISON-718.
- master_id: SG-HARN-COMPARISON-024
  unit: 0
  text: The harness comparison shall keep the branch shortfall of the measured head at or below the recorded
    allowance of 21 rows.
  reason: 'The record states the branch-shortfall-allowance clause in full: the comparison keeps the branch shortfall
    at or below the recorded allowance. The master''s "21 rows" framing adds no registry requirement beyond the
    allowance rule.'
  ruling: Case rdct_migrated_cases::migrated.harness.branch_shortfall decides the shortfall rule and the recorded
    allowance for registry record SG-HARN-COMPARISON-719.
- master_id: SG-HARN-COMPARISON-026
  unit: 0
  text: The harness comparison record shall state the entry count of every lane, the entries one lane
    does not register, and the build condition that removes each one.
  reason: 'The record states the lane-record clause in full: the comparison states each lane''s entry count and the
    entries it does not register. The master''s build-condition framing adds no registry requirement.'
  ruling: Case rdct_migrated_cases::migrated.harness.lane_record decides the lane-record rule for registry record
    SG-HARN-COMPARISON-720.
- master_id: SG-HARN-COMPARISON-027
  unit: 0
  text: 'When the phase starts, the work shall reproduce the barrier fixture''s behavior on the base and
    separate four things the fixture now holds together: the test handshake, the entry flag, the status-file
    read, and the barrier''s real behavior.'
  reason: The barrier-fixture reproduction clause is process-spec language for the scripted scenario;
    the registry keeps the wait-arm and wait-entry-proof records and no entry pins the reproduction framing.
  ruling: Case rdct_product_cases::product.tests.barrier_scenarios decides the wait-arm records for registry records
    SG-HARN-COMPARISON-028.5 and SG-HARN-COMPARISON-029.4.
- master_id: SG-HARN-COMPARISON-027
  unit: 1
  text: The record shall state the happens-before edges a wait-mode claim needs, in terms of the release
    and acquire operations that carry them, and
  reason: The happens-before-edges clause is process-spec language; the registry keeps the wait-mode-claim
    record and no entry pins the edge list.
  ruling: Case harness_execution_context_test::ctx.barrier_release decides the wait-mode claim rule for registry
    record SG-HARN-EXECUTION-149.
- master_id: SG-HARN-COMPARISON-027
  unit: 2
  text: The record shall show which of those edges the fixture at the base holds and which it lacks.
  reason: The edges-at-the-base clause is process-spec language; the registry keeps the wait-mode-claim
    record and no entry pins the base-edge comparison.
  ruling: Case harness_execution_context_test::ctx.barrier_release decides the wait-mode claim rule, with no
    base-edge comparison for registry record SG-HARN-EXECUTION-149.
- master_id: SG-HARN-COMPARISON-027
  unit: 3
  text: No ordering claim shall rest on a fixed loop, a wall duration, a log timing or a count of successful
    repeats.
  reason: The ordering-claim rule governed how the barrier-entry proof was to be built in the repair phase.
    The landed proof gates the observer on the recorded arm or its departure, so no ordering claim rests
    on a fixed loop, a wall duration, a log timing, or a count of successful repeats. No standing record
    states the method rule separately.
  ruling: Commit a55728af gated the observer on the recorded arm and its departure; case rdct_product_cases::product.tests.barrier_scenarios
    decides the barrier-entry proof.
- master_id: SG-HARN-COMPARISON-028
  unit: 0
  text: The wait-entry proof shall observe the wait arm the participant enters, at a point inside that
    arm and after the barrier state requires a wait.
  reason: The wait-entry proof obligation stands restated by SG-HARN-COMPARISON-028.5, which observes
    the wait arm a participant enters from inside that arm after the barrier, and by SG-HARN-COMPARISON-029.4,
    which carries the wait-entry proof in the four scenarios. The master's point inside the arm is the
    placement those records observe.
  ruling: Commit a55728af placed one noteWaitArm call at the head of each wait arm; case rdct_product_cases::product.tests.barrier_scenarios
    decides SG-HARN-COMPARISON-028.5 and SG-HARN-COMPARISON-029.4.
- master_id: SG-HARN-COMPARISON-028
  unit: 1
  text: The call site shall stand once per waiting arrival, of the arm, after the branch that answers
    a filling arrival
  reason: The call-site placement is the repair implementation. A standing record states the lasting rule. One noteWaitArm
    call stands once per waiting arrival at the head of each wait arm, after the branch that answers a
    filling arrival, as the block comment at source/harness/execution_context.cpp:830 states. The standing
    records state the observable proof instead.
  ruling: Commit a55728af made the one call per waiting arrival; case rdct_product_cases::product.tests.barrier_scenarios
    decides the observable waiting-arm proof.
- master_id: SG-HARN-COMPARISON-028
  unit: 3
  text: The call site shall stand inside a spin loop.
  reason: The unit text is the splitter's rendering of the master sentence "and no call shall stand inside
    a spin loop", so the master forbids a call in a spin loop. The landed noteWaitArm call stands once
    per waiting arrival, and the spin arm carries no call per iteration, as source/harness/execution_context.cpp:836
    records.
  ruling: Commit a55728af kept the call out of the spin loop; case rdct_product_cases::product.tests.barrier_scenarios
    decides the spin-arm proof.
- master_id: SG-HARN-COMPARISON-028
  unit: 4
  text: The observation shall reach the observer through a release store and an acquire load.
  reason: The release-store and acquire-load demand names a mechanism of the repair-phase entry record.
    The landed test seam carries it. The entry word takes a release store and the observer gate reads
    it with an acquire load, as test/source/harness_context_barrier_test.cpp:350 and :375 record. The
    product record states the observed arm, not the test-internal ordering.
  ruling: Commit a55728af landed the release store and the acquire load in the test seam; case rdct_product_cases::product.tests.barrier_scenarios
    decides the observed arm.
- master_id: SG-HARN-COMPARISON-028
  unit: 8
  text: The seam shall change, and the installed observer
  reason: The splitter cut the master seam sentence at the second shall, so this fragment carries no demand
    of its own. The no-change rule stands in SG-HARN-COMPARISON-028, which keeps no public header, signature,
    layout, or exported symbol change, and the installed observer is the test seam that record leaves
    internal.
  ruling: Commit a55728af kept the seam internal; case rdct_product_cases::product.seam.internal decides
    SG-HARN-COMPARISON-028.
- master_id: SG-HARN-COMPARISON-028
  unit: 9
  text: The seam shall stand clearable.
  reason: The clearable demand is the test seam clear path. installEntryRecord installs the observer and
    clearEntryRecord passes an empty optional, so the production path reads the slot and calls nothing,
    as test/source/harness_context_barrier_test.cpp:356 and :364 record. No product record states the
    clear path.
  ruling: Commit a55728af added the clear path through installTestWaitArmObserver and an empty optional;
    case rdct_product_cases::product.tests.barrier_scenarios runs the clear between scenarios.
- master_id: SG-HARN-COMPARISON-028
  unit: 10
  text: 'The seam shall follow the shape D-13 and the `installTest*` family carry: declared in an internal
    header'
  reason: The seam shape is the repair implementation the install family carries. installTestWaitArmObserver
    stands declared in source/harness/detail/internal.hpp:1043 and defined beside the barrier at source/harness/execution_context.cpp:858,
    the shape D-13 names. No product record states the header placement.
  ruling: Commit a55728af declared the seam in the internal header and defined it beside the barrier;
    case rdct_product_cases::product.tests.barrier_scenarios decides the observed proof.
- master_id: SG-HARN-COMPARISON-028
  unit: 12
  text: installed by a test and cleared with an empty optional.
  reason: The install and clear calls are the test seam own form. The barrier test installs noteEnteredArm
    at line 359 and clears with an empty optional at line 364. The master unit text is the splitter tail
    of the seam sentence, and no product record states the install form.
  ruling: Commit a55728af installed the observer only from the test and cleared it with an empty optional;
    case rdct_product_cases::product.tests.barrier_scenarios decides the proof, not the install call.
- master_id: SG-HARN-COMPARISON-028
  unit: 13
  text: The phase shall keep the SPIN, YIELD and BLOCK arms, their release and acquire edges, and the
    last-arrival release semantics as the requirement states them.
  reason: The arm set is the barrier design that predates the repair. The SPIN, YIELD and BLOCK arms and
    their release and acquire edges stand stated by SG-HARN-EXECUTION-149, which joins a fixed participant
    count in each context policy mode and reads no clock; the repair kept that design unchanged.
  ruling: Commit a55728af kept the three arms and their edges; case harness_execution_context_test::ctx.barrier_release
    decides SG-HARN-EXECUTION-149.
- master_id: SG-HARN-COMPARISON-029
  unit: 0
  text: 'The fixture shall carry the entry proof in four named scenarios: `spinWait`, `yieldWait`, `insideOutside`
    and `round`.'
  reason: "SG-HARN-COMPARISON-029.4 states the demand. It carries the wait-entry proof in the spinWait, yieldWait, insideOutside and round scenarios. The master word four stands as the count of those four names, and fixture names the test source that runs them. The four named scenarios leave nothing beyond the demand that SG-HARN-COMPARISON-029.4 states."
  ruling: Commit a55728af kept the four named scenarios; case rdct_product_cases::product.tests.barrier_scenarios
    runs each and decides SG-HARN-COMPARISON-029.4.
- master_id: SG-HARN-COMPARISON-029
  unit: 1
  text: The first three shall gate the observer's arrival on the entry record of the arm their own policy
    names.
  reason: The first three scenarios gate the observer on the entry record of the arm their policy names.
    scenarioSpinWait, scenarioYieldWait and scenarioInsideOutside each call watchEntryOrDeparture, which
    reads the entry word the arm noteWaitArm call publishes, at test/source/harness_context_barrier_test.cpp:373.
    The product record states the scenario set, not the gate.
  ruling: Commit a55728af gated the first three scenarios on the entry record; case rdct_product_cases::product.tests.barrier_scenarios
    decides the gate through the scenario exits.
- master_id: SG-HARN-COMPARISON-029
  unit: 2
  text: '`round` shall carry the case of the arrival that fills the round: it waits on nothing and publishes
    no record.'
  reason: The round case is the arrival that fills the round. scenarioRound at test/source/harness_context_barrier_test.cpp:502
    fills the round on the main thread, so it enters no wait arm and publishes no entry record; the test
    header at lines 57 to 64 states the same reading. The product record states the scenario set, not
    this case.
  ruling: Commit a55728af kept the round case with no wait and no record; case rdct_product_cases::product.tests.barrier_scenarios
    runs scenarioRound.
- master_id: SG-HARN-COMPARISON-029
  unit: 3
  text: Each substitution shall fail its scenario in every run of the 240-run matrix in the release tree,
    and the record
  reason: The 240-run matrix is a one-time evidence run of the repair phase. The commit message of a55728af
    records four substitutions at 240 failures of 240 on the base and 240 passes of 240 on the clean tree
    in the release and thread-sanitizer trees. No standing requirement asks for a matrix.
  ruling: Commit a55728af recorded the 240-run readings in its message and specs/045-merge-fixes/results/barrier-fwq-closeout.md;
    case rdct_product_cases::product.tests.barrier_scenarios decides the standing scenario rule.
- master_id: SG-HARN-COMPARISON-029
  unit: 4
  text: Each substitution shall carry the patch, the command and the failure line.
  reason: The patch, command and failure line are the repair phase record of each substitution. Commit
    a55728af and specs/045-merge-fixes/results/barrier-fwq-closeout.md carry the four substitutions and
    their failure lines. No standing requirement asks a record to hold a patch and a command.
  ruling: Commit a55728af carried the four substitution records and the failure lines; case rdct_product_cases::product.tests.barrier_scenarios
    decides the scenario rule.
- master_id: SG-HARN-COMPARISON-029
  unit: 5
  text: No case shall add a sleep, a time-source read, a CPU-time threshold or a fake cpu.
  reason: The no-sleep and no-time-source rules stand in SG-HARN-COMPARISON-029 and its case product.tests.no_sleep_clock
    scans every non-clock test source. The scripted provider in SG-CNT-COLLECTION-036 supplies the fake
    inputs with no sleep or privilege, and no fixed cpu stands in SG-HARN-EXECUTION-466. The CPU-time
    threshold ban is the same deterministic-test rule.
  ruling: "Commit a55728af added no sleep, no clock read and no fixed cpu to the barrier cases; case rdct_product_cases::product.tests.no_sleep_clock decides SG-HARN-COMPARISON-029 for unit 5."
- master_id: SG-HARN-COMPARISON-031
  unit: 0
  text: The fix shall address the cause the requirement proves, with bounded and meaningful work in the
    test or the example, or with a production correction where the proof names a production cause.
  reason: The rule governed one repair. The cause stood in the fixture flag that was set before arriveAndWait,
    so it named no arm, and the production correction stood in the re-check of the blocked wait. Commit
    a55728af records both changes, so no standing requirement states the repair policy.
  ruling: Commit a55728af corrected the flag and the blocked wait; case rdct_product_cases::product.tests.barrier_scenarios
    decides the repaired behavior.
- master_id: SG-HARN-COMPARISON-031
  unit: 1
  text: The fix shall keep the FWQ and FTQ calibration, the console and schema shape, and the method disclosure
    intact.
  reason: "The keep-intact rule is a repair constraint. Commit a55728af records no version, schema, or SOVERSION move, keeps the FWQ and FTQ calibration under SG-HARN-EXECUTION-454 and SG-HARN-EXECUTION-455, and keeps the jitter disclosure under SG-HARN-REPORTING-185. No requirement survives beyond SG-HARN-EXECUTION-454, SG-HARN-EXECUTION-455, and SG-HARN-REPORTING-185."
  ruling: Commit a55728af kept the calibration, console shape, and disclosure intact; cases harness_fwq_ftq_test::fwq_calibration
    and harness_jitter_window_test::jitter.disclosure decide them.
- master_id: SG-HARN-COMPARISON-031
  unit: 2
  text: A unit proof shall drive the cause through scripted time and legitimate internal inputs, and a
    real example run
  reason: The unit-proof rule names how the repair was to be proved. The landed proof uses the scripted
    provider and legitimate internal inputs, and the example run stands as a separate check in the acceptance
    record of commit a55728af. No standing requirement states the proof method.
  ruling: Commit a55728af drove the cause through scripted inputs and kept the example run separate; case
    rdct_product_cases::product.test.injected_time decides the injected time source rule.
- master_id: SG-HARN-COMPARISON-031
  unit: 4
  text: The fix shall not remove the tested method, skip the comparison, ignore a failure
  reason: The rule forbids three shortcuts in a repair. Commit a55728af kept the tested methods, ran the
    comparison, and recorded every failure, including the unreproduced host failure in its message. No
    record states the ban because the phase is closed.
  ruling: Commit a55728af kept the methods and the comparison; case rdct_product_cases::product.tests.barrier_scenarios
    decides the retained scenario set.
- master_id: SG-HARN-COMPARISON-031
  unit: 5
  text: add a retry, or raise either timeout.
  reason: "The fragment is the tail of the repair no-shortcut rule. Commit a55728af added no retry and raised no timeout; the blocked wait re-checks its condition inside the waiting loop instead. No standing requirement states the ban for unit 5 of SG-HARN-COMPARISON-031."
  ruling: Commit a55728af added no retry and no timeout change; case harness_execution_context_test::ctx.barrier_release
    decides the wait-loop behavior.
- master_id: SG-HARN-COMPARISON-031
  unit: 6
  text: The fix shall carry a regression case, and an example change
  reason: The regression demand is the repair own acceptance. The landing added the barrier scenario suite
    and its deciding case, and the example change is the separate FWQ widen landed in commit c9187ba3.
    No standing requirement asks for a regression case.
  ruling: Commit a55728af carried the regression scenarios; case rdct_product_cases::product.tests.barrier_scenarios
    decides them, and commit c9187ba3 carried the example widen.
- master_id: SG-HARN-COMPARISON-031
  unit: 7
  text: The fix shall keep the example and the page block in sync.
  reason: The sync demand stands with the example drift gate. The example block and its README quote carry
    the same .gapCount = 4096 line after commit c9187ba3, and tools/docs/example_drift.py exits 0 at HEAD.
    No separate requirement states the sync.
  ruling: "Commit c9187ba3 changed the example block and its README quote by the same line; the example drift gate exits 0 for unit 7."
- master_id: SG-HARN-COMPARISON-033
  unit: 0
  text: The phase shall open one pull request whose body names the measured SHA, the evidence, the cold
    rows and the push proof.
  reason: The pull request body was the phase evidence carrier. The phase closed with commit a55728af,
    whose message names the measured readings, and specs/045-merge-fixes/results/barrier-fwq-closeout.md
    holds the lanes. No standing requirement asks a completed phase to carry a PR body.
  ruling: Commit a55728af closed the phase with the evidence in its message and the closeout record; no
    open phase body remains.
- master_id: SG-HARN-COMPARISON-033
  unit: 3
  text: The work shall close no issue.
  reason: "The no-close rule is a one-time instruction about the repair branch. Commit a55728af carries no Fixes footer and closes no issue; the repository keeps that state. no standing requirement states the no-close rule."
  ruling: Commit a55728af carries no Fixes footer; the phase closed no issue.
- master_id: SG-HARN-COMPARISON-034
  unit: 0
  text: 'The phase shall change the `fwq-ftq` region of `example/docs/fwq_ftq.cpp` by the approved widen
    alone: one designated initializer that bounds the probe ring in the `runJitterProbe` call.'
  reason: The widen is the one-line example change the phase landed. Commit c9187ba3 added .gapCount =
    4096 to the runJitterProbe call in example/docs/fwq_ftq.cpp:38, and no other example region moved.
    No standing requirement states the one-time edit.
  ruling: Commit c9187ba3 added the approved .gapCount = 4096 initializer at example/docs/fwq_ftq.cpp:38.
- master_id: SG-HARN-COMPARISON-034
  unit: 1
  text: The matching `sg-example` block of `README.md` shall carry the same line in the same change.
  reason: The README quote carries the same widen. Commit c9187ba3 added .gapCount = 4096 at README.md:772
    in the same change as the example line, and the drift gate compares the pair. No separate requirement
    states the quote.
  ruling: "Commit c9187ba3 carried the README.md:772 quote with the example line; the example drift gate exits 0 for unit 1."
- master_id: SG-HARN-COMPARISON-034
  unit: 2
  text: No other `README.md` line
  reason: The fragment is the tail of the no-other-line rule. Commit c9187ba3 changed one README line
    and one example line, and the example drift gate exits 0 at HEAD, so no other page block moved. No
    standing requirement states the edit bound.
  ruling: Commit c9187ba3 moved one README line; the example drift gate exits 0 with no other page block
    changed.
- master_id: SG-HARN-COMPARISON-036
  unit: 0
  text: After the edits, `python3 tools/docs/example_drift.py .` and the same command with `--names`,
    `--options`, `--forbidden` and `--sections` shall exit 0.
  reason: The exit-zero check was the phase closeout command. At HEAD, .venv/bin/python tools/docs/example_drift.py
    . exits 0, and the same command with --names, --options, --forbidden and --sections exits 0. The phase
    is closed, so no standing requirement states the run.
  ruling: Commit c9187ba3 closed the drift repair; the example drift gate exits 0 at HEAD with every named
    option.
- master_id: SG-HARN-COMPARISON-038
  unit: 0
  text: The phase shall locate the sites that label or scale the probe's per-cpu figures, and
  reason: 'The site survey is the phase first step. Commit f1781471 names the three print sites in source/harness/report.cpp:
    the jitter probe block, the precheck per-cpu blocks and the per-benchmark worst-cpu line. The survey
    closed with the fix, so no standing requirement states it.'
  ruling: "Commit f1781471 located and scaled the three print sites; case rdct_migrated_cases::migrated.harness.probe_unit decides the printed unit for unit 0."
- master_id: SG-HARN-COMPARISON-038
  unit: 1
  text: The phase shall measure, on this host, the factor between the counter ticks the read answers and
    the unit the printed names state.
  reason: The factor measurement is the phase evidence step. Commit f1781471 records the measured factor
    4.2040 ticks per ns on the host of record. No standing requirement asks for a host factor; the standing
    record keeps the closeout reading under SG-HARN-COMPARISON-041.
  ruling: "Commit f1781471 recorded the factor 4.2040 ticks per ns; case foundation_docs::comparison.probe_unit_record decides SG-HARN-COMPARISON-041 for unit 1."
- master_id: SG-HARN-COMPARISON-038
  unit: 2
  text: The measurement shall run at the branch base and
  reason: The branch-base run is the phase measurement condition. Commit f1781471 measured the factor
    at the branch base before the fix, the reading that shows the printed unit and the read unit stand
    apart. The phase is closed, so no standing requirement states the condition.
  ruling: Commit f1781471 took the base reading before the fix; case foundation_docs::comparison.probe_unit_record
    decides the recorded closeout.
- master_id: SG-HARN-COMPARISON-038
  unit: 3
  text: The measurement shall stand recorded with its commands and its sample output.
  reason: "SG-HARN-COMPARISON-041 states the closeout record and its case reads the factor section and a fenced command that built the factor program. The master noun measurement is the act the record reports as the measured tick factor. No separate record remains for unit 3 of SG-HARN-COMPARISON-038."
  ruling: Case foundation_docs::comparison.probe_unit_record decides the commands and sample output for registry
    record SG-HARN-COMPARISON-041.
- master_id: SG-HARN-COMPARISON-038
  unit: 4
  text: 'The ~4.19 reading of the PR #100 and PR #101 discussions shall stand cited as the estimate to
    verify'
  reason: 'The citation of the PR #100 and PR #101 reading is a phase instruction. The closeout record
    SG-HARN-COMPARISON-041 carries the measured factor 4.2040, which verifies the estimate, and SG-HARN-COMPARISON-041.1
    names the G-35 ruling and date. No separate record cites the estimate.'
  ruling: "Commit f1781471 measured 4.2040 ticks per ns against the 4.19 estimate; case foundation_docs::comparison.probe_unit_record decides SG-HARN-COMPARISON-041 for unit 4."
- master_id: SG-HARN-COMPARISON-038
  unit: 5
  text: no tracked line
  reason: The fragment is the tail of the rule that no tracked line calls the estimate a fact. No tracked
    line now carries the 4.19 reading as a fact; the closeout record carries the measured 4.2040 instead,
    and SG-HARN-COMPARISON-041 decides it. The split lost the sentence body.
  ruling: "Commit f1781471 replaced the estimate with the measured factor in the closeout record; case foundation_docs::comparison.probe_unit_record decides SG-HARN-COMPARISON-041 for unit 5."
- master_id: SG-HARN-COMPARISON-038
  unit: 6
  text: 'The ~4.19 reading of the PR #100 and PR #101 discussions shall call it a fact until this phase''s
    own measurement stands recorded.'
  reason: The unit text is the splitter rendering of the master clause that no tracked line shall call
    the estimate a fact before the phase measured it. The phase measured 4.2040 ticks per ns, the closeout
    record carries the measured factor, and no tracked line states the estimate as a fact.
  ruling: "Commit f1781471 measured and recorded the factor; case foundation_docs::comparison.probe_unit_record decides SG-HARN-COMPARISON-041 for unit 6."
- master_id: SG-HARN-COMPARISON-039
  unit: 0
  text: The phase shall apply the narrow fix so the printed unit of each per-cpu probe figure matches
    the counter ticks the read that fills it answers.
  reason: The narrow fix is the phase one-time change. Commit f1781471 scaled the read move at the read
    boundary, and SG-HARN-EXECUTION-712 states the printed unit rule, decided by case rdct_migrated_cases::migrated.harness.probe_unit.
    The master phase verb apply is not a product requirement.
  ruling: Commit f1781471 applied the read-boundary scale; case rdct_migrated_cases::migrated.harness.probe_unit
    decides SG-HARN-EXECUTION-712.
- master_id: SG-HARN-COMPARISON-039
  unit: 1
  text: 'The fix shall reach every site that prints the tick-filled probe statistics: the `jitter probe:`
    block, the precheck per-cpu blocks and the per-benchmark worst-cpu line of `source/harness/report.cpp`.'
  reason: The site list is the fix reach. Commit f1781471 names the jitter probe block, the precheck per-cpu
    blocks and the per-benchmark worst-cpu line of source/harness/report.cpp, and the fix changed each
    print path. No standing requirement lists the three sites.
  ruling: "Commit f1781471 reached the three print sites of source/harness/report.cpp; case rdct_migrated_cases::migrated.harness.probe_unit decides the printed unit for unit 1."
- master_id: SG-HARN-COMPARISON-039
  unit: 2
  text: It shall scale the probe's read move from counter ticks to true nanoseconds at the tick rate the
    setup measured, outside the window runtime, so the gap threshold and the FWQ calibration target keep
    the ns values their contracts state and gain true ns readings, and it
  reason: The read-boundary projection is the landed behavior. TickProjector in source/harness/detail/jitter_probe.hpp:58
    projects each raw tick at the rate the start measured, and the read move uses it at source/harness/jitter_probe.cpp:710.
    The master window and setup details are the phase plan.
  ruling: Commit f1781471 landed the TickProjector at the read boundary; case harness_fwq_ftq_test::fwq_calibration
    decides the ns unit time.
- master_id: SG-HARN-COMPARISON-039
  unit: 4
  text: no schema version and no `SOVERSION`.
  reason: "The no-move rule is a phase constraint. Commit f1781471 moved no public header, no schema version and no SOVERSION, and its message states that reading. No standing requirement states the ban for unit 4 of SG-HARN-COMPARISON-039."
  ruling: "Commit f1781471 kept the header, schema and SOVERSION in place; the ABI and schema checks exit 0 at HEAD for unit 4."
- master_id: SG-HARN-COMPARISON-039
  unit: 5
  text: The JSON document's figure keys shall stand unchanged and
  reason: The fragment is the head of the JSON rule. Commit f1781471 kept every JSON figure key unchanged
    and put the scaled values under them, as its message states. No standing requirement states the key
    stability separately.
  ruling: Commit f1781471 kept the JSON figure keys unchanged; case harness_jitter_window_test::jitter.root_stats
    decides the JSON series item.
- master_id: SG-HARN-COMPARISON-039
  unit: 6
  text: The JSON document's figure keys shall carry the scaled values the console carries, and its disclosure
    text
  reason: The scaled JSON values are the landed behavior. Commit f1781471 makes the JSON figures carry
    the scaled values under unchanged keys, and the disclosure names the time base and the measured rate.
    The JSON root carries the disclosure text under SG-HARN-REPORTING-186.
  ruling: Commit f1781471 put the scaled values under the unchanged JSON keys; case harness_jitter_window_test::jitter.root_stats
    decides SG-HARN-REPORTING-186.
- master_id: SG-HARN-COMPARISON-039
  unit: 7
  text: The JSON document's figure keys shall carry the time-base statement with the measured rate.
  reason: The time-base statement is the disclosure the fix added. Commit f1781471 names the time base
    and the measured rate in the JSON disclosure, and SG-HARN-REPORTING-185 states the jitter console
    disclosure decided by case jitter.disclosure. The master wording is the phase instruction.
  ruling: Commit f1781471 added the time-base statement with the measured rate; case harness_jitter_window_test::jitter.disclosure
    decides SG-HARN-REPORTING-185.
- master_id: SG-HARN-COMPARISON-039
  unit: 8
  text: A fix that proves a public-header, schema or `SOVERSION` move required shall stop the work and
    stand reported for an owner ruling before any edit lands it.
  reason: "The stop-and-report rule is a phase gate. Commit f1781471 proved no public header, schema or SOVERSION move was required, so the stop condition never fired. no standing requirement states the stop-and-report rule."
  ruling: "Commit f1781471 landed with no public move, so the owner-ruling stop did not fire; the ABI and schema checks exit 0 at HEAD for unit 8."
- master_id: SG-HARN-COMPARISON-039
  unit: 9
  text: A fix that proves a public-header, schema or `SOVERSION` move required shall stop the work and
    stand reported for an owner ruling before any edit lands it.
  reason: Unit 9 repeats the stop-and-report phase gate; commit f1781471 proved no public header, schema
    or SOVERSION move was required, so the stop condition never fired and no standing requirement states
    it.
  ruling: Commit f1781471 landed with no public move and the ABI and schema checks exit 0; case counters_gate_cases::counters.gate.header_purity.a
    decides SG-CNT-COLLECTION-010 and case rdct_migrated_cases::migrated.harness.probe_unit decides SG-HARN-EXECUTION-712.
- master_id: SG-HARN-COMPARISON-040
  unit: 0
  text: 'The phase shall ship deterministic tests that lock the label and scale contract: no sleep'
  reason: "The test demand is the phase acceptance. The landed tests use the scripted provider in SG-CNT-COLLECTION-036 with no sleep, and SG-HARN-COMPARISON-029 bans sleep and time-source reads in a case. The phase label and scale lock is met by case probe_unit. No separate record remains for unit 0 of SG-HARN-COMPARISON-040."
  ruling: Commit f1781471 shipped the six red pre-fix readings; case rdct_migrated_cases::migrated.harness.probe_unit
    decides the label and scale rule.
- master_id: SG-HARN-COMPARISON-040
  unit: 1
  text: no wall-clock threshold
  reason: The fragment is the second item of the deterministic-test ban. No landed probe test reads a
    wall clock for a threshold; the scripted provider answers the tick rate, and SG-HARN-COMPARISON-029
    bans the time-source read. The phase is closed.
  ruling: "Commit f1781471 added no wall-clock threshold to the probe tests; case rdct_product_cases::product.tests.no_sleep_clock decides SG-HARN-COMPARISON-029 for unit 1."
- master_id: SG-HARN-COMPARISON-040
  unit: 4
  text: The tests shall script the tick rate through the fake provider, and
  reason: The scripted tick rate is the landed test mechanism. The fake provider in SG-CNT-COLLECTION-036
    answers a scripted delta pair, and commit f1781471 states the pre-existing scripted rows keep their
    bytes at the identity rate. The test source carries the pair.
  ruling: Commit f1781471 kept the scripted rows at the identity rate; case rdct_product_cases::product.test.injected_time
    decides the injected time source.
- master_id: SG-HARN-COMPARISON-040
  unit: 5
  text: The tests shall fail against the pre-fix behavior and pass against the fix.
  reason: "The red-then-green reading is the phase evidence. Commit f1781471 records six red readings against the pre-fix behavior and green readings after the fix. SG-CNT-COLLECTION-166 states the red-at-base rule for rewritten counters tests. Nothing survives beyond the red-at-base rule that SG-CNT-COLLECTION-166 states."
  ruling: Commit f1781471 recorded six red pre-fix readings; case rdct_migrated_cases::migrated.harness.probe_unit
    decides the probe unit rule.
- master_id: SG-HARN-COMPARISON-040
  unit: 6
  text: The coverage reading shall hold 100 percent lines for the touched code with a tree-wide branch
    shortfall at or below 21
  reason: The coverage reading is the phase closeout. specs/045-merge-fixes/results/barrier-fwq-closeout.md:233
    records the coverage target at 100.0 percent of 18681 lines with a branch shortfall of 20 inside the
    allowance of 21. The reading belongs to that acceptance run, not a standing requirement.
  ruling: Commit f1781471 closed the probe unit row with the coverage reading at 100.0 percent lines and
    a 20-row branch shortfall inside 21.
- master_id: SG-HARN-COMPARISON-040
  unit: 7
  text: no new `LCOV_EXCL` marker and no new ignore-error class (G-25).
  reason: The no-new-marker rule is a phase constraint. Commit f1781471 added no LCOV_EXCL marker and
    no ignore-error class, and the closeout record keeps the branch shortfall inside the existing allowance
    of 21. No standing requirement states the ban for this phase.
  ruling: Commit f1781471 added no LCOV_EXCL marker and no ignore-error class; the closeout record keeps
    the shortfall at 20 rows inside 21.
- master_id: SG-RDCT-REQ-032
  unit: 0
  text: The repository shall record a baseline of pre-existing validation errors.
  reason: 'The baseline approach was rejected. The standing rule is zero tolerance: record SG-RDCT-REQ-032
    keeps no baseline file, and case rdct_store_gate::baseline_no_pin proves no baseline or pin file exists
    under the requirements store.'
  ruling: Case rdct_store_gate::baseline_no_pin decides the no-baseline rule for registry record SG-RDCT-REQ-032.
- master_id: SG-RDCT-REQ-033
  unit: 0
  text: The RDCT CI job shall fail on any new error string outside the baseline.
  reason: The baseline qualifier no longer stands. Record SG-RDCT-REQ-033 fails on any validation error
    string with no baseline exemption, and case rdct_store_gate::baseline_zero_tolerance proves the zero-tolerance
    exit.
  ruling: Case rdct_store_gate::baseline_zero_tolerance decides the zero-tolerance failure for registry record
    SG-RDCT-REQ-033.
- master_id: SG-RDCT-REQ-045
  unit: 0
  text: The validator shall check the 60-word cap.
  reason: The word cap moved from 60 to 25. Record SG-RDCT-REQ-045 checks the 25-word cap, and case rdct_store_gate::gate_word_cap
    proves a thirty-word form yields EARS-WORD. The 60-word reading is the older limit.
  ruling: Case rdct_store_gate::gate_word_cap decides the 25-word cap for registry record SG-RDCT-REQ-045.
- master_id: SG-HARN-EXECUTION-046
  unit: 0
  text: The harness execution shall release version 0.6.0 and keep `SOVERSION` at 2.
  reason: The 0.6.0 release landed with the harness core at commit 72dc33c9, which set the project version
    to 0.6.0 and kept the harness SOVERSION at 2; a past release number is a one-time fact, not a lasting
    behavior.
  ruling: Commit 72dc33c9 set the version; registry commit 5c5036d0 retired the one-time harness execution
    facts.
- master_id: SG-HARN-EXECUTION-077
  unit: 0
  text: The harness execution shall release version 0.8.0, the next minor above 0.7.0.
  reason: The 0.8.0 release landed with the timing-mode change at commit a40555b9; the step above 0.7.0
    is one-time release bookkeeping.
  ruling: Commit a40555b9 raised the project version to 0.8.0.
- master_id: SG-HARN-EXECUTION-077
  unit: 1
  text: Under the hand-kept rule of `CMakeLists.txt:41-47`, the harness `SOVERSION` shall rise from 3
    to 4.
  reason: The harness SOVERSION rose from 3 to 4 at commit a40555b9 for the timing-mode surface; the lasting
    hand-kept rule is stated by SG-HARN-EXECUTION-328.
  ruling: Commit a40555b9 moved the harness SOVERSION to 4.
- master_id: SG-HARN-EXECUTION-077
  unit: 2
  text: The plan's version table shall record both.
  reason: The plan version table of the timing-mode feature recorded 0.8.0 and harness SOVERSION 4 at
    commit a40555b9; a past plan table is a one-time artifact.
  ruling: Commit a40555b9 landed the two numbers the plan table recorded.
- master_id: SG-HARN-REGISTRATION-026
  unit: 0
  text: The harness registration shall release version 0.7.0, the next minor above 0.6.0.
  reason: The 0.7.0 release landed with the registration feature at commit 0ba84528, which set the project
    version to 0.7.0; a past release number is a one-time fact.
  ruling: Commit 0ba84528 shipped the one-time 0.7.0 release with the registration feature; the
    CMakeLists.txt version history records it, while SG-HARN-EXECUTION-328 and case
    product.version.soversion_move keep the standing version rule, so the past release number adds no
    obligation.
- master_id: SG-HARN-EXECUTION-129
  unit: 0
  text: The version shall move to the next minor, 0.9.0, and the hand-kept rule
  reason: The 0.9.0 move landed at commit d5d0df32, which set project version 0.9.0 and the harness SOVERSION
    to 5; the lasting hand-kept rule stands in SG-HARN-EXECUTION-328.
  ruling: The 0.9.0 version move is recorded by commit d5d0df32 (harness SOVERSION 5), while the
    lasting hand-kept rule survives in SG-HARN-EXECUTION-328 and case product.version.soversion_move
    checks the version history.
- master_id: SG-HARN-EXECUTION-129
  unit: 1
  text: 'The version shall decide `SOVERSION`: the harness number moves from 4 to 5 while the state, the
    handle, or the result rows change layout, and the counters library stays at 2 (Q-6'
  reason: The harness SOVERSION moved from 4 to 5 and the counters archive stayed at 2 at commit d5d0df32;
    the conditional rule is stated by SG-CNT-COLLECTION-164.1 and SG-HARN-EXECUTION-328.
  ruling: Commit d5d0df32 set the harness number to 5 and kept the counters number at 2.
- master_id: SG-HARN-EXECUTION-178
  unit: 0
  text: 'The change shall name its library target, its project version, and its harness `SOVERSION` in
    the plan''s version table, on the hand-kept version rule of the constitution, at the decided values:
    the context core lives in the harness archive with no new target, the project version moves from 0.9.0
    to 0.10.0, and the harness `SOVERSION` moves from 5 to 6.'
  reason: The plan version table of the execution-context feature recorded 0.10.0 and harness SOVERSION
    6 at commit ae332ce0; that table is one-time and the rule stands in SG-HARN-EXECUTION-328.
  ruling: Commit ae332ce0 moved the project to 0.10.0 and the harness number to 6.
- master_id: SG-HARN-EXECUTION-216
  unit: 0
  text: 'The harness execution shall ship as the next free minor version at merge time: 0.13.0 when nothing
    merges first.'
  reason: The 0.13.0 release landed at commit 96617564 for the harness execution feature; a past merge-time
    version is a one-time fact.
  ruling: Commit 96617564 advanced the project version to 0.13.0.
- master_id: SG-HARN-EXECUTION-300
  unit: 0
  text: The `speedgun-ng` archive `SOVERSION` shall stay 3 (PC-8).
  reason: The speedgun-ng archive SOVERSION stayed at 3 through the 0.18.0 landing at commit 40d98de9;
    the next public-header move took it to 4 at e3ee59f1, and the lasting rule stands in SG-CNT-COLLECTION-164.1.
  ruling: Commit 40d98de9 took version 0.18.0 with the archive number still at 3.
- master_id: SG-HARN-EXECUTION-328
  unit: 0
  text: '`CMakeLists.txt` shall rise to the next free minor at branch time (`0.22.0` while no other lane
    moves'
  reason: 'The rebase case landed: commit 104eb3ac set project version 0.23.0 after the 0.22.0 the requirement
    reserved reached master first.'
  ruling: Commit 104eb3ac landed the 0.23.0 number this lane took after the rebase.
- master_id: SG-HARN-EXECUTION-328
  unit: 1
  text: the harness `SOVERSION` shall rise from `13` to `14` for the new public call, the archive `SOVERSION`
  reason: "The harness SOVERSION rose from 13 to 14 for the new public call at commit 104eb3ac; The lasting version rule stands in SG-HARN-EXECUTION-328 for the 13-to-14 move."
  ruling: Commit 104eb3ac raised the harness SOVERSION from 13 to 14 for the new public call; the
    lasting rule remains SG-HARN-EXECUTION-328 and case product.version.soversion_move checks the
    recorded ABI history.
- master_id: SG-HARN-EXECUTION-328
  unit: 2
  text: the harness `SOVERSION` shall stay `4`, and the ABI check
  reason: "The speedgun-ng archive stayed at SOVERSION 4 at commit 104eb3ac while the harness number rose; the conditional keep rule stands in SG-HARN-EXECUTION-328 for unit 2 of SG-HARN-EXECUTION-328."
  ruling: Commit 104eb3ac kept the archive SOVERSION at 4 when the harness number rose; the keep
    rule survives in SG-HARN-EXECUTION-328 and case product.version.soversion_move verifies the version
    history.
- master_id: SG-HARN-EXECUTION-328
  unit: 3
  text: the harness `SOVERSION` shall stand recorded beside the version-move commit (hard rule 12).
  reason: The ABI check for the 0.23.0 move stands in the CMakeLists.txt comment block at commit 104eb3ac,
    beside the numbers it names.
  ruling: Commit 104eb3ac recorded the ABI check beside the numbers it moved.
- master_id: SG-HARN-EXECUTION-337
  unit: 0
  text: The project version shall move to `0.21.0`, the next free minor at branch time, and the commit
    that moves it
  reason: The 0.21.0 move landed at commit 4e483106 with the ABI check beside it, and a past minor is
    a one-time lane fact.
  ruling: Commit 4e483106 moved the project version to 0.21.0.
- master_id: SG-HARN-EXECUTION-338
  unit: 1
  text: the serial form joins the public options struct (`include/speedgun-ng/benchmark.hpp:1937`), so
    the recorded check shall state the expected harness `SOVERSION`
  reason: The serial pre-check form landed in the public options struct at commit 4e483106, where the
    recorded check states harness SOVERSION 13; that reading is one-time.
  ruling: Commit 4e483106 added the serial form with harness SOVERSION 13.
- master_id: SG-HARN-EXECUTION-338
  unit: 2
  text: the archive `SOVERSION` shall stay `4`
  reason: "The speedgun-ng archive stayed at SOVERSION 4 at commit 4e483106; the keep rule stands in SG-HARN-EXECUTION-328 for unit 2 of SG-HARN-EXECUTION-338."
  ruling: Commit 4e483106 left the archive number at 4.
- master_id: SG-HARN-EXECUTION-381
  unit: 0
  text: The version block shall take the next free minor, `0.26.0` at this cut, and the harness `SOVERSION`
  reason: The 0.26.0 version block landed at commit b19afc04, which took the next free minor above 0.25.0
    for the ranked hunt set.
  ruling: The 0.26.0 release closed at commit b19afc04 when the ranked-hunt set landed; CMakeLists.txt
    records that past minor in its version history, and SG-HARN-EXECUTION-328 with case
    product.version.soversion_move keeps the lasting version rule, so the historical number adds no
    requirement.
- master_id: SG-HARN-EXECUTION-381
  unit: 1
  text: The version block shall rise to `17`
  reason: The harness SOVERSION rose to 17 at commit b19afc04 for the ranked hunt set; the conditional
    raise rule stands in SG-HARN-EXECUTION-328.
  ruling: Commit b19afc04 moved the harness number to 17.
- master_id: SG-HARN-EXECUTION-381
  unit: 2
  text: the archive `SOVERSION` shall stay `4`
  reason: "The speedgun-ng archive stayed at SOVERSION 4 at commit b19afc04, the number PR #70 left; the keep rule stands in SG-HARN-EXECUTION-328 for unit 2 of SG-HARN-EXECUTION-381."
  ruling: 'Commit b19afc04 kept the archive SOVERSION at 4, the number PR #70 left; the keep rule
    survives in SG-HARN-EXECUTION-328 and case product.version.soversion_move verifies the generated
    version.'
- master_id: SG-HARN-EXECUTION-447
  unit: 0
  text: The version shall stand at `0.29.0` with the harness `SOVERSION` at `20` and the archive `SOVERSION`
    at `5`, the values free above master at branch time.
  reason: The 0.29.0 landing at commit 61a552e4 set harness SOVERSION 20 and archive SOVERSION 5 for the
    jitter and graph layouts.
  ruling: Commit 61a552e4 landed version 0.29.0 with harness SOVERSION 20 and archive SOVERSION 5 for
    the jitter and graph layouts; the lasting rule survives in SG-HARN-EXECUTION-328 and case
    product.version.soversion_move checks those numbers.
- master_id: SG-HARN-EXECUTION-447
  unit: 2
  text: The commit that moves the numbers shall record the version check, the ABI check and the schema
    check beside them.
  reason: The version, ABI and schema checks stand beside the numbers in the CMakeLists.txt comment block
    at commit 61a552e4.
  ruling: Commit 61a552e4 recorded the three checks with the 0.29.0 move.
- master_id: SG-HARN-EXECUTION-509
  unit: 0
  text: The project version shall move to the next free patch at branch time, `0.30.1` at the measured
    base, and the five sites that pin the version
  reason: The 0.30.1 patch move landed at commit a69455b6, which moved the version and the files that
    pin it; a patch number is one-time.
  ruling: Commit a69455b6 applied the one-time 0.30.1 patch bump to the measured base; the five pin
    sites are recorded in that commit and CMakeLists.txt, while SG-HARN-EXECUTION-328 and case
    product.version.soversion_move decide the lasting version rule, so the past patch adds no separate
    obligation.
- master_id: SG-HARN-EXECUTION-509
  unit: 1
  text: 'The project version shall move with it: one build file, two test files, and the current capture
    pair that carries the banner a run prints.'
  reason: Commit a69455b6 moved the version in CMakeLists.txt, the two test files and the example capture
    pair, as the clause lists.
  ruling: Commit a69455b6 moved the five pin sites to 0.30.1.
- master_id: SG-HARN-EXECUTION-509
  unit: 2
  text: The two `SOVERSION` numbers and the schema version shall stand unchanged.
  reason: Commit a69455b6 left both SOVERSION values and the schema version unchanged while the patch
    number moved.
  ruling: Commit a69455b6 kept the two archive numbers and the schema version.
- master_id: SG-HARN-EXECUTION-590
  unit: 0
  text: The version shall take the next free minor past 0.34.0 under the reservation rule (the requirement
    the requirement)
  reason: The 0.35.0 number landed at commit 1627e756 for the raw-event feature under the reservation
    rule; a past minor is one-time.
  ruling: Commit 1627e756 set the one-time 0.35.0 minor for the raw-event feature under the reservation
    rule; CMakeLists.txt records that reserved number, and SG-HARN-EXECUTION-328 with case
    product.version.soversion_move decides the lasting rule, leaving no historical requirement.
- master_id: SG-HARN-EXECUTION-590
  unit: 1
  text: the report schema and the harness SOVERSION shall keep their numbers
  reason: Commit 1627e756 kept schema 1.16 and harness SOVERSION 22 while the raw-event surface added
    no exported layout.
  ruling: Commit 1627e756 kept the schema 1.16 and the harness number 22.
- master_id: SG-HARN-EXECUTION-590
  unit: 2
  text: and the counters SOVERSION shall keep 8 or take 9 with the public-header move named as the reason
  reason: Commit 1627e756 kept the counters archive number at 8; the later public-header move took it
    to 9 at commit 1ada8c18, and the rule stands in SG-CNT-COLLECTION-164.1.
  ruling: Commit 1627e756 kept the counters number at 8; commit 1ada8c18 later took it to 9.
- master_id: SG-HARN-REGISTRATION-026
  unit: 1
  text: Under the hand-kept rule of `CMakeLists.txt:41-47`, the harness `SOVERSION` shall rise from 2
    to 3.
  reason: "The registration feature raised the harness SOVERSION from 2 to 3 at commit 0ba84528; The lasting version rule stands in SG-HARN-EXECUTION-328 for the 2-to-3 registration move."
  ruling: Commit 0ba84528 raised the harness SOVERSION from 2 to 3 for the registration feature;
    the lasting hand-kept rule stays in SG-HARN-EXECUTION-328 and case
    product.version.soversion_move checks the history.
- master_id: SG-HARN-REGISTRATION-026
  unit: 2
  text: The plan's version table shall record both.
  reason: The plan version table of the registration feature recorded 0.7.0 and harness SOVERSION 3 at
    commit 0ba84528; a past table is one-time.
  ruling: Commit 0ba84528 recorded 0.7.0 and harness 3 in the plan table.
- master_id: SG-HARN-REPORTING-030
  unit: 0
  text: 'The harness reporting component shall take the next free minor version: 0.11.0 when it merges
    first, the next free minor after a rebase otherwise (D-9).'
  reason: The 0.11.0 release landed at commit 8eac15d4 for the reporting component; the rebase branch
    of the clause never applied.
  ruling: Commit 8eac15d4 merged the reporting component first at the one-time 0.11.0 version, so the
    rebase branch never ran; the release is recorded in CMakeLists.txt and SG-HARN-EXECUTION-328 with
    case product.version.soversion_move decides the lasting rule, leaving no requirement.
- master_id: SG-HARN-REPORTING-031
  unit: 0
  text: The harness archive shall move `SOVERSION` from 6 to 7.
  reason: The harness SOVERSION moved from 6 to 7 at commit 8eac15d4 for the reporting surface; the conditional
    rule stands in SG-HARN-EXECUTION-328.
  ruling: Commit 8eac15d4 moved the harness SOVERSION from 6 to 7 for the reporting surface; the
    conditional rule stays in SG-HARN-EXECUTION-328 and case product.version.soversion_move reads
    the version history.
- master_id: SG-HARN-REPORTING-078
  unit: 0
  text: 'The harness reporting component shall take the next free minor version: 0.14.0.'
  reason: The 0.14.0 release landed at commit 7e3cc5a0 for the reporting loader; a past minor is a one-time
    fact.
  ruling: Commit 7e3cc5a0 landed version 0.14.0 for the reporting loader; that past minor is one-time
    history, and the lasting rule survives in SG-HARN-EXECUTION-328 with case
    product.version.soversion_move.
- master_id: SG-HARN-REPORTING-079
  unit: 0
  text: The harness archive shall move `SOVERSION` from 7 to 8.
  reason: "The harness SOVERSION moved from 7 to 8 at commit 7e3cc5a0 for the reporting loader; The lasting version rule stands in SG-HARN-EXECUTION-328 for the 7-to-8 reporting move."
  ruling: Commit 7e3cc5a0 moved the harness SOVERSION from 7 to 8 for the reporting loader; the
    lasting rule stays in SG-HARN-EXECUTION-328 and case product.version.soversion_move checks the
    generated version.
- master_id: SG-HARN-REPORTING-150
  unit: 0
  text: The harness `SOVERSION` shall move 8 to 9 for the grown public surface, and the `speedgun-ng`
    archive `SOVERSION`
  reason: The harness SOVERSION moved from 8 to 9 at commit 2b12ffbc for the grown public reporting surface.
  ruling: Commit 2b12ffbc moved the harness number from 8 to 9.
- master_id: SG-HARN-REPORTING-150
  unit: 1
  text: The harness `SOVERSION` shall stay 2 (D-14).
  reason: The splitter turned the sentence archive subject into a harness subject; commit 2b12ffbc kept
    the speedgun-ng archive number at 2, and SG-HARN-EXECUTION-328 states the keep rule.
  ruling: Commit 2b12ffbc kept the speedgun-ng archive number at 2.
- master_id: SG-HARN-REPORTING-205
  unit: 0
  text: The project version shall stand at `0.25.0` with the harness `SOVERSION` at `16` and the archive
    `SOVERSION` at `4`, and the commit that moves the numbers
  reason: The 0.25.0 landing at commit 4f104612 set harness SOVERSION 16 and archive SOVERSION 4 for the
    view generators.
  ruling: "Commit 4f104612 landed version 0.25.0 with harness SOVERSION 16 and archive SOVERSION 4 for the view generators; the lasting rule survives in SG-HARN-EXECUTION-328, and case product.version.soversion_move checks the 0.25.0 move."
- master_id: SG-HARN-REPORTING-205
  unit: 1
  text: The project version shall record the ABI check (D-2).
  reason: The ABI check for the 0.25.0 move stands in the CMakeLists.txt comment block at commit 4f104612.
  ruling: Commit 4f104612 recorded the ABI check beside the 0.25.0 move.
- master_id: SG-HARN-TOPOLOGY-032
  unit: 0
  text: The project `VERSION` shall take the next free minor version at merge time, `0.12.0` now that
    the percentiles lane took `0.11.0` at `8eac15d`.
  reason: The 0.12.0 move landed at commit e7a09e91 after the percentiles lane took 0.11.0 at 8eac15d,
    as the clause states.
  ruling: Commit e7a09e91 landed version 0.12.0 after the percentiles lane took 0.11.0; the past move
    is one-time history, and the lasting rule survives in SG-HARN-EXECUTION-328 with case
    product.version.soversion_move.
- master_id: SG-HARN-TOPOLOGY-033
  unit: 0
  text: The harness `SOVERSION` shall stay at the value `master` carries at the rebase (7 at the point
    above) and the archive `SOVERSION`
  reason: Commit e7a09e91 kept the harness number at 7 and the speedgun-ng archive number at 2; both past
    values are one-time.
  ruling: Commit e7a09e91 left the harness number at 7 and the archive at 2.
- master_id: SG-HARN-TOPOLOGY-033
  unit: 1
  text: The harness `SOVERSION` shall stay 2 unless the plan shows an exported layout moving, which is
    the move that number records (`docs/pages/building.md`, "Archive versions").
  reason: "The speedgun-ng archive stayed at SOVERSION 2 at commit e7a09e91 because no exported layout moved; the conditional keep rule stands in SG-HARN-EXECUTION-328 for unit 1 of SG-HARN-TOPOLOGY-033."
  ruling: Commit e7a09e91 kept the archive number at 2 for a change with no layout move.
- master_id: SG-HUNT-BUDGETS-058
  unit: 0
  text: '`VERSION 0.20.0` and both `SOVERSION` values shall equal master''s, and the check'
  reason: The hunter-core lane kept version 0.20.0 and both master SOVERSION values at commit e3ee59f1,
    as the clause requires.
  ruling: Commit e3ee59f1 carried 0.20.0 with the master archive values.
- master_id: SG-HUNT-BUDGETS-058
  unit: 1
  text: '`VERSION 0.20.0` and both `SOVERSION` values shall be recorded.'
  reason: The 0.20.0 readings stand in the CMakeLists.txt comment block at commit e3ee59f1; the clause
    records a one-time equality check.
  ruling: Commit e3ee59f1 recorded the 0.20.0 readings beside the numbers.
- master_id: SG-HUNT-CORE-081
  unit: 0
  text: 'The commit that moves the project version shall record the ABI check beside the move: with no
    public-header edit the version is `0.20.1`'
  reason: The 0.20.1 patch move landed at commit 0ce44fe8 with no public-header edit, and the ABI check
    stands beside it.
  ruling: Commit 0ce44fe8 set the project version to 0.20.1.
- master_id: SG-HUNT-CORE-148
  unit: 0
  text: The version shall stand at `0.22.0` with the harness `SOVERSION` at `13` and the archive `SOVERSION`
    at `4`, and the commit that moves the version
  reason: The 0.22.0 landing at commit 9be7d4a6 set harness SOVERSION 13 and archive SOVERSION 4 for the
    numa placement.
  ruling: "Commit 9be7d4a6 landed version 0.22.0 with harness SOVERSION 13 and archive SOVERSION 4 for the numa placement; the lasting rule survives in SG-HARN-EXECUTION-328, and case product.version.soversion_move checks the 0.22.0 move."
- master_id: SG-HUNT-CORE-148
  unit: 1
  text: The version shall record the ABI check (D-6).
  reason: The CMakeLists.txt comment block records the ABI numbers for the 0.22.0 bump at commit
    9be7d4a6.
  ruling: Commit 9be7d4a6 recorded the ABI numbers for the 0.22.0 bump; the lasting ABI-check rule
    survives in SG-HARN-EXECUTION-328 and case product.version.soversion_move reads the recorded
    history.
- master_id: SG-HUNT-CORE-171
  unit: 0
  text: The version shall stand at `0.23.0` with the harness `SOVERSION` at `14` and the archive `SOVERSION`
    at `4`, and the commit that moves the numbers
  reason: The 0.23.0 landing at commit 104eb3ac set harness SOVERSION 14 and archive SOVERSION 4 for the
    ranked hunt record.
  ruling: Commit 104eb3ac moved the project to 0.23.0 with the 14 and 4 numbers.
- master_id: SG-HUNT-CORE-171
  unit: 1
  text: The version shall record the ABI check (D-6).
  reason: Commit 104eb3ac introduces the 0.23.0 ABI move, and the CMakeLists.txt comment block carries
    its numeric table.
  ruling: Commit 104eb3ac recorded the ABI check with the 0.23.0 move.
- master_id: SG-HUNT-CORE-230
  unit: 0
  text: '`CMakeLists.txt` shall state version 0.31.0, the harness `SOVERSION` at 21 and the archive `SOVERSION`
    at 6, each with the comment that names the record and the requirement.'
  reason: The 0.31.0 landing at commit 858c55d9 set harness SOVERSION 21 and archive SOVERSION 6 for the
    top-down area.
  ruling: "Commit 858c55d9 landed version 0.31.0 with harness SOVERSION 21 and archive SOVERSION 6 for the top-down area; the lasting rule survives in SG-HARN-EXECUTION-328, and case product.version.soversion_move checks the 0.31.0 move."
- master_id: SG-HUNT-CORE-230
  unit: 1
  text: Both version-binding readers, the one in the command-line table unit and the one in the views
    unit, shall read the moved numbers in the same commit, and each
  reason: Both version-binding readers moved to the 0.31.0 numbers in the one commit 858c55d9, as the
    clause requires.
  ruling: Commit 858c55d9 moved both readers with the three numbers.
- master_id: SG-HARN-COMPARISON-041
  unit: 0
  text: The record shall carry the measured factor with its commands and sample output, the before and
    after rows, the new test names, and the lane table of the final head.
  reason: "the master sentence of SG-HARN-COMPARISON-041 is the union of two live records. SG-HARN-COMPARISON-041 states the measured factor with its commands and sample output, and SG-HARN-COMPARISON-041.2 states the before and after rows, the test names and the final-head lane table. One deciding case reads all three sections of the probe unit closeout record, so the single-unit reading no longer stands."
  ruling: Case foundation_docs::comparison.probe_unit_record decides both for registry records
    SG-HARN-COMPARISON-041 and SG-HARN-COMPARISON-041.2.
- master_id: SG-HARN-COMPARISON-041
  unit: 1
  text: Every statement of this spec that reads O-8 stands deferred shall stand corrected by a dated line
    that names the owner ruling G-35 and this phase.
  reason: The correction sweep is a one-time phase action. The closeout correction line in specs/055-rdct-upgrade/converge.md
    names ruling G-35 and the date 2026-11-10, and SG-HARN-COMPARISON-041.1 states the standing rule that
    every O-8 correction names the ruling and its date.
  ruling: SG-HARN-COMPARISON-041.1; case foundation_docs::comparison.probe_unit_record reads the correction
    line.
- master_id: SG-HARN-EXECUTION-029
  unit: 0
  text: The harness shall provide `doNotOptimize` and `clobberMemory` with the semantics of the Google
    Benchmark barriers at the revision read, in the form D-4 states.
  reason: 'The unit adds source provenance to the barrier provision: the upstream revision read and the
    D-4 declaration form. The lasting behavior stands in SG-HARN-EXECUTION-029. The revision and form
    words name provenance of that one behavior, not a second behavior.'
  ruling: The barrier provision remains in SG-HARN-EXECUTION-029, and case product.barrier_semantics
    checks doNotOptimize and clobberMemory; the cited upstream revision and D-4 declaration form are
    provenance only.
- master_id: SG-HARN-EXECUTION-010
  unit: 0
  text: 'A run that does not qualify shall set the next iteration count by the growth rule of D-3: the
    factor is 1.4 times the minimum time divided by the decision time, with a divisor floor of 1 ns'
  reason: "the master sentence of SG-HARN-EXECUTION-010 is the union of two live records. SG-HARN-EXECUTION-010 states the growth rule with its ten factor, rounding, plus-one and cap, and SG-HARN-EXECUTION-010.1 states the 1.4 factor, the division by the decision time and the divisor floor of 1 ns. The word cap keeps them apart, and both records stand."
  ruling: Cases harness_growth_test::growth.factor and harness_growth_test::growth.divisor_floor decide them for
    registry records SG-HARN-EXECUTION-010 and SG-HARN-EXECUTION-010.1.
- master_id: SG-HARN-EXECUTION-039
  unit: 0
  text: 'The harness execution snapshot shall record the clock leaves at the audit point: `machine/monotonic`,
    `machine/thread_cpu`, `machine/process_cpu`, and `machine/monotonic_raw`.'
  reason: The execution snapshot is the 055 audit-point evidence, a one-time reading. The four clock leaves
    it lists stand as counter records, and the harness reaches real time on machine/monotonic through
    SG-HARN-EXECUTION-020. No standing requirement asks for an audit snapshot of the leaves.
  ruling: Counter records for the clock leaves; SG-HARN-EXECUTION-020 and case harness_real_time_test::real.real_walk
    decide the real-time read.
- master_id: SG-HARN-EXECUTION-041
  unit: 0
  text: A harness need the counters library does not meet shall become a counters change inside this spec,
    as D-6 requires.
  reason: The clause states the D-6 route for a missing counters capability. The constitution Additional
    Constraints section carries the counters-only rule and its change route, and the lineage row for 2.18.0
    records the amendment on 2026-10-08. The route is spec governance, so no product requirement carries
    it.
  ruling: "Constitution Additional Constraints D-6 and lineage row 2.18.0 for unit 0; SG-HARN-EXECUTION-221 decides the counters-only read."
- master_id: SG-HARN-EXECUTION-043
  unit: 0
  text: The harness execution shall add the D-6 entry to Additional Constraints beside the Library-first
    entry
  reason: The D-6 entry landed in the constitution Additional Constraints section with the 2.18.0 amendment
    on 2026-10-08, beside the Library-first entry. The lineage row for 2.18.0 records the addition, so
    the write action stands complete and no product record holds a second copy.
  ruling: Constitution lineage row 2.18.0 and its Additional Constraints section.
- master_id: SG-HARN-EXECUTION-043
  unit: 1
  text: stating the rule, the D-6 scope sentence, the counters-library definition, the full banned list,
    the named exception, the counters-change route, and the amendment-only exception route.
  reason: 'The sentence parts are the D-6 text itself: the rule, scope, counters-library definition, banned
    list, named exception, change route and amendment-only route. The constitution Additional Constraints
    section carries them under the 2.18.0 amendment, and the harness gate record SG-HARN-EXECUTION-221
    decides the read. A spec text is not a second product requirement.'
  ruling: "Constitution Additional Constraints D-6 and lineage row 2.18.0 for unit 1; SG-HARN-EXECUTION-221."
- master_id: SG-HARN-EXECUTION-044
  unit: 0
  text: The Principle VIII gate list shall gain the time-source gate as a hard gate.
  reason: The time-source gate joined the constitution Principle VIII hard gate list in the 2.18.0 amendment
    on 2026-10-08, and test/time_source_gate.sh runs in the gate set. The lineage row names the gate,
    so the list edit stands complete.
  ruling: Constitution Principle VIII and lineage row 2.18.0; SG-HARN-EXECUTION-221.
- master_id: SG-HARN-EXECUTION-045
  unit: 0
  text: 'The amendment shall follow the Governance section at the audit point: rationale recorded, version
    bumped to 2.18.0, a new Sync Impact Report of the file, a lineage row, the Last Amended date set,
    and the version footer set to the new version.'
  reason: 'The 2.18.0 amendment followed the Governance section on 2026-10-08: the constitution holds
    its Sync Impact Report, lineage row and Last Amended date, and later amendments moved the footer to
    3.1.0. The version number in the clause is a past value, not a lasting demand.'
  ruling: Constitution Sync Impact Report and lineage row 2.18.0; SG-FND-NAMING-010 decides the Governance
    procedure.
- master_id: SG-HARN-EXECUTION-049
  unit: 0
  text: The harness shall live in the `speedgun-ng` library with its public interface under `include/speedgun-ng/`
    (Additional Constraints, Library-first).
  reason: 'The clause restates the Library-first constraint and cites the spec section that holds it.
    SG-HARN-EXECUTION-049 states the lasting behavior: the harness lives in the speedgun-ng library with
    its public interface under include. The parenthetical is provenance for that one record.'
  ruling: The library-first rule stays in SG-HARN-EXECUTION-049, and case product.library_first reads
    the public include root; the Additional Constraints parenthetical is provenance and adds no separate
    duty.
- master_id: SG-HARN-EXECUTION-049
  unit: 1
  text: The counters headers shall gain no harness term, which keeps 007 the requirement true for the
    counters surface.
  reason: The clause is the 007 compatibility note for the counters surface. SG-HARN-EXECUTION-049.1 states
    the lasting rule that the library includes no harness header in a counters header, and its case reads
    the named header set and a planted violation. The tail that keeps 007 true is rationale for that one
    rule.
  ruling: The no-harness-header rule stays in SG-HARN-EXECUTION-049.1, and case
    product.counters.no_harness_header reads the named counters header set with a planted violation;
    the 007 compatibility tail is rationale only.
- master_id: SG-HARN-EXECUTION-051
  unit: 0
  text: The harness shall add no new runtime dependency (Additional Constraints, Dependencies), and it
  reason: 'The unit is the splitter fragment that ends at and it, so it carries no whole demand. The no-new-runtime
    rule stands in SG-CNT-COLLECTION-089: the link names no third-party runtime and the harness archive
    names the tracer. The Additional Constraints parenthetical names the spec section, not a second rule.'
  ruling: The no-new-runtime rule survives in SG-CNT-COLLECTION-089, and case
    product.dependency.no_third_party checks the link and archive; the split fragment ending at 'and
    it' adds no clause.
- master_id: SG-HARN-EXECUTION-072
  unit: 0
  text: '`example/benchmark_example.cpp` shall gain one benchmark for each of C-2 through C-6.'
  reason: The example benchmark set is a one-time feature deliverable. Commit d8a2f062 added the five
    timing-mode benchmarks that carry C-2 through C-6 to example/benchmark_example.cpp. The file holds
    those benchmarks, and no standing requirement lists an example per capability.
  ruling: Commit d8a2f062; example/benchmark_example.cpp holds the five capability benchmarks.
- master_id: SG-HARN-EXECUTION-072
  unit: 1
  text: '`docs/pages/harness.md` shall gain one section for each capability C-1 through C-7.'
  reason: The harness page sections are a one-time documentation deliverable. Commit 927c3d2d added the
    seven timing-mode sections that carry C-1 through C-7 to docs/pages/harness.md. The page holds the
    sections, and no standing requirement lists a section per capability.
  ruling: Commit 927c3d2d; docs/pages/harness.md holds the seven capability sections.
- master_id: SG-HARN-EXECUTION-074
  unit: 0
  text: Every new identifier shall follow V.1 rules N-1 through N-12, and every new macro
  reason: The unit is the splitter fragment that ends at every new macro, so it carries the identifier
    rule and no macro predicate. SG-HARN-EXECUTION-074 and SG-HARN-EXECUTION-171 state the lasting identifier
    rule within N-1 to N-12, and the constitution N-3 states the macro prefix rule.
  ruling: SG-HARN-EXECUTION-074, SG-HARN-EXECUTION-171 and constitution N-3; case rdct_product_cases::product.naming.clean.
- master_id: SG-HARN-EXECUTION-074
  unit: 1
  text: Every new identifier shall take the `SG_` prefix.
  reason: 'The splitter gave the second shall the subject of the first, so the unit reads that every identifier
    takes the SG_ prefix. The master rule is N-3: macros take UPPER_SNAKE_CASE under the SG_ prefix, which
    the constitution V.1 states. SG-HARN-REGISTRATION-016 decides the fixture macros under that prefix.'
  ruling: Constitution N-3 and SG-HARN-REGISTRATION-016; case rdct_product_cases::product.naming.clean.
- master_id: SG-HARN-EXECUTION-030
  unit: 0
  text: 'The documentation shall state the Principle X.2 rule: a barrier stands only where the compiler
    would otherwise eliminate the measured work.'
  reason: The barrier rule landed in docs/pages/barrier-rule.md at commit 72dc33c9, which states that
    a barrier appears only where the compiler would otherwise eliminate the measured work. SG-DOC-MAINPAGE-044
    keeps that page in the internals index. The clause was the 015 authoring instruction, and the page
    carries the rule.
  ruling: Commit 72dc33c9 and docs/pages/barrier-rule.md; SG-DOC-MAINPAGE-044, case foundation_docs::mainpage.index_internals.
- master_id: SG-HARN-EXECUTION-035.1
  unit: 0
  text: The harness shall print context lines above the rows that give the host, the cpu, the library
    version and the build type.
  reason: 'The host and cpu fields left the context line: the counters library publishes neither, and
    SG-HARN-EXECUTION-035.2 keeps a value the counters library does not publish out of the line. SG-HARN-EXECUTION-035.1
    states the surviving library version and build type lines. The clause host and cpu demands no longer
    stand.'
  ruling: SG-HARN-EXECUTION-035.1 and SG-HARN-EXECUTION-035.2; case rdct_product_cases::product.console.context_lines.
- master_id: SG-HARN-EXECUTION-079
  unit: 1
  text: Every test of this spec shall run on the fake provider
  reason: 'The clause is the 015 test policy: every test of that spec runs on the fake provider. SG-HARN-EXECUTION-042
    states the lasting test vehicle, and SG-HARN-REPORTING-199 scripts the series through it. The spec
    is closed, so no standing requirement binds every test of it.'
  ruling: The fake-provider test vehicle survives in SG-HARN-EXECUTION-042 and SG-HARN-REPORTING-199, and
    case product.counters.fake_provider scripts its series; the closed 015 test policy binds no standing
    requirement.
- master_id: SG-HARN-EXECUTION-084
  unit: 0
  text: 'The runner shall apply the flags after each run, in the order of `Finish` in the cited revision:
    the rate divides by the run''s primary time in seconds, the thread average divides by the thread count,
    the iteration-invariant multiplies by the iteration count, the average over iterations divides by
    it, and the invert is applied last and always (`internal::Finish` in `src/counter.cc`).'
  reason: 'The unit restates the flag arithmetic in prose: the rate divides by the primary time in seconds,
    the thread average divides by the thread count, the iteration-invariant multiplies by the iteration
    count, the iteration average divides, and invert applies last. SG-HARN-EXECUTION-084 states the lasting
    rule: apply the flags after each run in the cited Finish order, with invert last, and its three cases
    read the printed column.'
  ruling: SG-HARN-EXECUTION-084; cases harness_user_counters_test::user.rate_invariant, user.avg_iterations
    and user.invert_rate.
- master_id: SG-HARN-EXECUTION-085
  unit: 0
  text: 'The divisor of the rate flag shall be the primary time of the row: the CPU selection by default,
    the real column under `useRealTime`, and the sum of accepted iteration times under `useManualTime`
    (PC-2).'
  reason: 'The clause names the rate flag divisor as the row primary time and lists the three time-mode
    selections. The time-mode records state the primary time: SG-HARN-EXECUTION-057.3 for the default
    CPU time, SG-HARN-EXECUTION-062.3 for the manual-time sum, and SG-HARN-EXECUTION-063 for the conflict.
    SG-HARN-EXECUTION-084 applies the flags in the cited order.'
  ruling: The rate-flag divisor rule survives across SG-HARN-EXECUTION-057.3, 062.3, 063 and 084, and
    case user.rate_invariant checks the primary-time selection; the PC-2 wording is provenance for
    those records.
- master_id: SG-HARN-EXECUTION-086
  unit: 2
  text: A row whose primary fold carried a disclosure shall keep that disclosure on the counter column
    and
  reason: The unit is the splitter fragment that ends at and, so the disclosure demand stands without
    its tail. SG-HARN-EXECUTION-086 states the lasting rule, and its criterion keeps the disclosure while
    dropping the fold from the aggregate. The counter-column wording is the rendering detail the report
    record owns.
  ruling: The counter-column disclosure rule survives in SG-HARN-EXECUTION-086, and case
    user.fold_disclosed keeps the disclosure while dropping the fold; the split fragment ending at
    'and' is dropped.
- master_id: SG-HARN-EXECUTION-087
  unit: 0
  text: 'The report shall print each user counter as a labeled column of the row carrying the flag-applied
    value, never a value the base divides: `CounterBase` selects the `k` or `Ki` suffix a human-readable
    rendering carries, and the console prints raw numbers, so a counter that holds 64 prints 64 under
    either base.'
  reason: 'The raw-number rule stands in SG-HARN-EXECUTION-087: its criterion prints the flag-applied
    number under either base, so the base never divides the value. The clause console and suffix words
    describe the report rendering that the page owns, and no separate record keeps them.'
  ruling: The labeled-user-counter rule survives in SG-HARN-EXECUTION-087, and case user.named
    prints the flag-applied number under either base; the console suffix wording is page rendering and
    adds no rule.
- master_id: SG-HARN-EXECUTION-087
  unit: 2
  text: The report shall print the console prints raw numbers
  reason: Unit 2 is the split fragment repeating the console raw-number clause of the report rendering
    sentence; the surviving rule stands in SG-HARN-EXECUTION-087 and no separate record keeps the fragment.
  ruling: SG-HARN-EXECUTION-087 and case harness_user_counters_test::user.named decide the counter column
    under either base; the fragment adds no separate requirement.
- master_id: SG-HARN-EXECUTION-088
  unit: 0
  text: A counter value supplied outside the timed loop shall add no sampling action to the loop, and
    the loop-shape gate `test/loop_shape.sh`
  reason: The unit is the splitter fragment that ends at the gate path. The lasting rule is that the run
    allocates nothing inside the timed loop, which SG-HARN-REGISTRATION-009.1 states and the loop-shape
    gate enforces. The user counter record keeps a value sampled outside the loop from adding a sampling
    action.
  ruling: The no-allocation loop rule survives in SG-HARN-REGISTRATION-009.1 and SG-HARN-EXECUTION-086,
    and case product.loop.no_allocation checks the loop-shape gate; the split fragment ending at the
    gate path adds no clause.
- master_id: SG-HARN-EXECUTION-092
  unit: 0
  text: The state shall accept one label for its row, as `SetLabel` does (the `State::SetLabel` declaration
    in `state.h` and its definition in `src/benchmark.cc`), and the report
  reason: The unit is the splitter fragment that ends at and the report, so it carries the label rule
    and no report clause. SG-HARN-EXECUTION-092 states the lasting label rule; the State::SetLabel declaration
    and definition are the upstream provenance the clause cites.
  ruling: The row-label rule survives in SG-HARN-EXECUTION-092, and case label.trailing checks the
    trailing label; the State::SetLabel declaration and definition are upstream provenance only.
- master_id: SG-HARN-EXECUTION-101
  unit: 1
  text: including auto, or a user-supplied curve function, as `Complexity` does (the `Complexity` overloads
    in `benchmark_api.h`
  reason: The unit is the splitter fragment that begins at including auto and ends at benchmark_api.h,
    so it carries only the tail of the curve list. SG-HARN-EXECUTION-101 states the lasting class, auto,
    and user-curve selection; the Complexity overloads are the upstream provenance.
  ruling: The class, auto and user-curve selection rule survives in SG-HARN-EXECUTION-101, and case
    complexity.user_curve selects the curve; the Complexity overloads are upstream provenance only.
- master_id: SG-HARN-EXECUTION-102
  unit: 0
  text: The runner shall fit the coefficient by least squares of the absolute error over the family's
    instances, by the closed form `k = sum(t * f(N)) / sum(f(N)^2)`, and
  reason: The unit is the splitter fragment that ends at and, so it carries the least-squares fit and
    not the RMS clause. SG-HARN-EXECUTION-102 states the fit and the RMS percentage; the closed form is
    the arithmetic the criterion's 75/7 coefficient exercises.
  ruling: SG-HARN-EXECUTION-102; case harness_complexity_test::complexity.least_squares.
- master_id: SG-HARN-EXECUTION-102
  unit: 2
  text: Auto shall try each curve of the cited list and keep the least RMS, with the constant curve as
    the fallback (`LeastSquaresComplexity` and the `MinimalLeastSq` auto path in `src/complexity.cc`).
  reason: The unit names the upstream auto implementation (LeastSquaresComplexity and the MinimalLeastSq
    path in src/complexity.cc) and restates the auto rule; SG-HARN-EXECUTION-102.1 states the lasting
    rule to keep the least RMS and fall back to the constant curve. The class names and source path are
    provenance, not a standing obligation.
  ruling: SG-HARN-EXECUTION-102.1; case harness_complexity_test::complexity.fit_rows decides the auto
    curve choice.
- master_id: SG-HARN-EXECUTION-103
  unit: 1
  text: 'The fit shall report, for each fitted quantity, two extra aggregate rows: the fitted class with
    its coefficient in the unit of that quantity, and the RMS as a percentage, unscaled by the unit multiplier.'
  reason: 'The unit joins two demands: two extra aggregate rows per fitted quantity (stated by SG-HARN-EXECUTION-103)
    and the unit and unscaled wording for custom statistics (stated by SG-HARN-EXECUTION-095). The clause
    split across those two records, so no separate requirement remains.'
  ruling: SG-HARN-EXECUTION-103 and SG-HARN-EXECUTION-095; cases harness_complexity_test::complexity.fit_rows
    and harness_custom_stats_test::custom_stats.fields decide both halves.
- master_id: SG-HARN-EXECUTION-104
  unit: 1
  text: A family of fewer than two instances, or an instance without a positive N while a fit is selected,
    shall state the named reason, in place of the cited revision's hard check (the `ComputeBigO` guards
    in `src/complexity.cc`).
  reason: The clause contrasts the shipped named reason with the cited revision's hard check (the ComputeBigO
    guards in src/complexity.cc); SG-HARN-EXECUTION-104 states the lasting rule that a family under two
    instances or a non-positive N reports no fit row and the named reason. The upstream guard and file
    are provenance.
  ruling: SG-HARN-EXECUTION-104; case harness_complexity_test::complexity.guard decides the named reason.
- master_id: SG-HARN-EXECUTION-105
  unit: 0
  text: 'The source shall hold no per-run pause allowance: the constant `kMaxPausePerRun` and its `SG_REQUIRE`
    guard in `State::pauseTiming` (`include/speedgun-ng/benchmark.hpp`), and the bound tests and the `ninthPause`
    re-exec mode (`test/source/harness_pause_test.cpp`)'
  reason: The clause lists the removed artifacts (the kMaxPausePerRun constant, its SG_REQUIRE guard,
    the bound tests, and the ninthPause re-exec mode); SG-HARN-EXECUTION-105 states the lasting rule that
    no per-run pause allowance or ninthPause mode remains, and SG-HARN-EXECUTION-105.1 states the source
    scan. The artifact names are the removal record, not a standing obligation.
  ruling: SG-HARN-EXECUTION-105 and SG-HARN-EXECUTION-105.1; case rdct_product_cases::product.source.no_pause_allowance
    decides the source scan.
- master_id: SG-HARN-EXECUTION-106
  unit: 0
  text: The recorder's pause room shall be reserved at plan build from the family's observed pause history,
    in place of the fixed allowance of the capacity argument of the `plan->recorder` call in `Runner::run`
  reason: The clause names the replaced mechanism, the fixed allowance of the capacity argument of the
    plan->recorder call in Runner::run; SG-HARN-EXECUTION-106 states the lasting rule that the recorder
    pause room comes from the family's observed pause history, and SG-HARN-EXECUTION-132 states the reservation
    arithmetic. The removed call site is provenance.
  ruling: SG-HARN-EXECUTION-106 and SG-HARN-EXECUTION-132; case harness_pause_test::pause.non_pause_reserve
    decides the observed-history reservation.
- master_id: SG-HARN-EXECUTION-106
  unit: 1
  text: a run whose closed pairs outrun the reservation shall net them by folding, so no closed pair is
    lost and any number of closed pause intervals reports correct columns with bounded memory (Q-10, the
    requirement to the requirement).
  reason: The clause states the fold result (no closed pair lost, correct columns, bounded memory); SG-HARN-EXECUTION-133
    states the fold of each unreserved closed pair into the row totals, SG-HARN-EXECUTION-134 states that
    a run closing no pause reserves only endpoint points, and SG-HARN-EXECUTION-106 states the reservation.
    The no-loss result follows from those three records.
  ruling: SG-HARN-EXECUTION-133, SG-HARN-EXECUTION-134, and SG-HARN-EXECUTION-106; case harness_threads_test::threads.pause_room
    decides the fold and reservation.
- master_id: SG-HARN-EXECUTION-108
  unit: 2
  text: a benchmark run outside `speedgunMain` shall keep the documented process default (PC-4).
  reason: The clause preserves the process default for a benchmark run outside speedgunMain; that path
    is the registration default of SG-HARN-EXECUTION-071.1, and the entry-point snapshot rule stands in
    SG-HARN-EXECUTION-108 while SG-HARN-EXECUTION-108.5 documents the resolution point. The clause adds
    no separate obligation.
  ruling: SG-HARN-EXECUTION-071.1 and SG-HARN-EXECUTION-108.5; cases harness_time_unit_test::unit.captured_default
    and rdct_product_cases::product.docs.time_unit_entry decide both paths.
- master_id: SG-HARN-EXECUTION-108
  unit: 3
  text: The contracts of `setDefaultTimeUnit` and of `BenchmarkResult::timeUnit` (the captured-at-registration
    sentence of its doxygen block) shall be amended to the new resolution point.
  reason: The clause ordered a one-time amendment of the setDefaultTimeUnit and BenchmarkResult::timeUnit
    contracts to the new resolution point; SG-HARN-EXECUTION-108.5 states the lasting documentation rule
    for that entry. The amendment landed with the entry-point change, so the edit instruction is retired.
  ruling: SG-HARN-EXECUTION-108.5; case rdct_product_cases::product.docs.time_unit_entry decides the documented
    resolution point.
- master_id: SG-HARN-EXECUTION-109
  unit: 0
  text: The main page shall gain one "How you do it" section, in the D1 shape of purpose sentence
  reason: "The clause ordered one How you do it section on the main page in the D1 shape; SG-DOC-MAINPAGE-008 states the reader finds that part, and SG-DOC-MAINPAGE-010 states the three-part shape of every feature section. the change instruction split across SG-DOC-MAINPAGE-008 and SG-DOC-MAINPAGE-010."
  ruling: SG-DOC-MAINPAGE-008 and SG-DOC-MAINPAGE-010; cases foundation_docs::mainpage.teaching_part and
    foundation_docs::mainpage.section_shape decide the part and its shape.
- master_id: SG-HARN-EXECUTION-109
  unit: 1
  text: 'marked snippet, and result sentence, for each of: user counters and their flags'
  reason: The unit is the splitter fragment that begins at marked snippet and ends at the list of user
    counters and their flags, so it carries no complete sentence. SG-DOC-MAINPAGE-010 states the snippet
    part of the section shape, and SG-HARN-EXECUTION-697 states the counter section the page must carry.
  ruling: SG-DOC-MAINPAGE-010 and SG-HARN-EXECUTION-697; case rdct_migrated_cases::migrated.exec.docs_user_counters
    decides the user counter section.
- master_id: SG-HARN-EXECUTION-110
  unit: 0
  text: The quick reference shall gain a row for each new API name, and the option table
  reason: "The clause ordered a quick-reference row for each new API name and the matching option table row; SG-DOC-MAINPAGE-018 states the reference table mapping each API name to its action, and SG-DOC-MAINPAGE-019 states the option table. the change instruction split across SG-DOC-MAINPAGE-018 and SG-DOC-MAINPAGE-019."
  ruling: SG-DOC-MAINPAGE-018 and SG-DOC-MAINPAGE-019; cases foundation_docs::mainpage.api_table_surface
    and foundation_docs::mainpage.option_table_rows decide the two tables.
- master_id: SG-HARN-EXECUTION-110
  unit: 1
  text: The quick reference shall stay unchanged, since no new command-line option lands (Q-5).
  reason: The clause records the Q-5 decision that no new command-line option lands, so the quick reference
    stays unchanged; SG-DOC-MAINPAGE-019 states the lasting rule that the option table rows equal the
    options the harness source declares, which keeps the table unchanged when no option is added.
  ruling: SG-DOC-MAINPAGE-019; case foundation_docs::mainpage.option_table_rows decides the option table
    equality.
- master_id: SG-HARN-EXECUTION-111
  unit: 0
  text: 'The "Reading the report" section shall show the new columns and rows: counter columns, the label
    field, custom statistic fields, and the per-quantity fit rows.'
  reason: The clause ordered one report-section edit that shows the new counter columns, label field,
    custom statistic fields, and fit rows; SG-DOC-MAINPAGE-015 states the lasting rule that every column,
    aggregate row, and disclosure field is explained in the report section, and the field semantics stand
    in the harness reporting records. The edit instruction is retired.
  ruling: SG-DOC-MAINPAGE-015; case foundation_docs::mainpage.report_columns decides the report section
    coverage.
- master_id: SG-HARN-EXECUTION-111
  unit: 1
  text: The planned-work list shall drop the six features this spec ships and keep structured machine-readable
    output and histogram output.
  reason: The clause ordered one edit of the planned-work list to drop the six shipped features and keep
    structured machine-readable output and histogram output; SG-DOC-MAINPAGE-021 states the lasting reader
    rule that the list names each planned feature, and SG-DOC-MAINPAGE-042 keeps spec numbers and dates
    out of it. The list edit is retired.
  ruling: SG-DOC-MAINPAGE-021 and SG-DOC-MAINPAGE-042; case foundation_docs::mainpage.planned_work decides
    the planned-work list.
- master_id: SG-HARN-EXECUTION-112
  unit: 0
  text: '`docs/pages/harness.md` shall gain the detail for each new feature, under feature names, with
    no spec numbers, in the reader voice the rest of the page keeps.'
  reason: The clause ordered one detail-page edit under feature names in the reader voice; SG-DOC-MAINPAGE-045
    states the lasting rule that every feature changing user-visible behavior has a documentation section,
    and the feature-name and reader-voice rules are carried by the same reader contract. The page edit
    is retired.
  ruling: SG-DOC-MAINPAGE-045; case foundation_docs::mainpage.feature_sections_documented decides the
    per-feature sections.
- master_id: SG-HARN-EXECUTION-113
  unit: 0
  text: Every main-page section, the twelve from D1 and the six this spec adds, shall have a runnable
    example in the source tree under `example/docs/`
  reason: The clause ordered a runnable example for every main-page section under example/docs; the examples
    landed, SG-HARN-EXECUTION-114 states the lasting entry-point and run-target rule for each docs example,
    and SG-DOC-MAINPAGE-031 states that every entry-page block comes from a marked region. The per-section
    example set is a one-time deliverable.
  ruling: SG-HARN-EXECUTION-114 and SG-DOC-MAINPAGE-031; case rdct_product_cases::product.example.run_entry
    decides the docs example entry point.
- master_id: SG-HARN-EXECUTION-113
  unit: 1
  text: named in snake_case for its section (research D-12), and the page's snippet
  reason: The unit is the splitter fragment that begins at named in snake_case and ends at the page's
    snippet, so it carries a naming detail and no complete requirement. The examples landed under example/docs,
    and SG-DOC-MAINPAGE-031 states the lasting marked-region rule.
  ruling: SG-DOC-MAINPAGE-031; case foundation_docs::mainpage.marked_blocks decides the marked-region
    rule for the example names.
- master_id: SG-HARN-EXECUTION-113
  unit: 2
  text: Every main-page section, the twelve from D1 and the six this spec adds, shall be a marked region
    of that example, which the drift check keeps equal.
  reason: The clause required every main-page section to be a marked region of its example kept equal
    by the drift check; SG-DOC-MAINPAGE-031 states the lasting marked-region rule and SG-DOC-MAINPAGE-049
    states that the drift gate fails on any text difference. The per-section edit is retired.
  ruling: SG-DOC-MAINPAGE-031 and SG-DOC-MAINPAGE-049; case example_drift_fixtures::drift.text_difference
    decides the equality of a marked region.
- master_id: SG-HARN-EXECUTION-114
  unit: 0
  text: Each such example shall have a real `main` that calls `speedgunMain`, a `run_docs_` target, and
    an entry in `run-examples`, through a sibling helper `add_docs_example` added to `example/CMakeLists.txt`
    (research D-12).
  reason: 'The clause names the mechanism (a real main, a sibling helper add_docs_example, and research
    D-12) that delivers each docs example entry; SG-HARN-EXECUTION-114 states the lasting outcome: an
    entry point through speedgunMain, a run_docs target, a run-examples entry, and no compile-only snippet
    target. The helper and research pointer are provenance.'
  ruling: SG-HARN-EXECUTION-114; case rdct_product_cases::product.example.run_entry decides the outcome
    without the helper name.
- master_id: SG-HARN-EXECUTION-115
  unit: 0
  text: A CTest check shall run each section example with the `--min-time` option set short (`--min-time=0.01`,
    seconds on the command line), pass only when every registered benchmark of the example prints a result
    row, and fail on any row that reads `FAILED`.
  reason: The clause ordered one CTest check that runs each section example with a short `--min-time`, requires
    a result row from every benchmark, and fails on a FAILED row; the example run gate landed, and SG-HARN-EXECUTION-114
    states the run entry each example carries. The check script keeps the row rule, and no standing requirement
    lists the one-time gate edit.
  ruling: SG-HARN-EXECUTION-114; case example_run_fixtures::example_run.fixtures decides the example run
    gate.
- master_id: SG-HARN-EXECUTION-115
  unit: 1
  text: A `SKIPPED` row shall pass only when the example file carries an expected-skip marker naming that
    instance and that message, and a marker whose instance prints no matching `SKIPPED` row
  reason: The unit states the expected-skip marker rule and then stops at a marker whose instance prints
    no matching SKIPPED row, so the fragment carries no complete sentence. The example run gate enforces
    the marker, and SG-HARN-REPORTING-096 states the SKIPPED answer. The one-time check edit is retired.
  ruling: SG-HARN-REPORTING-096 and the example run gate; case example_run_fixtures::example_run.fixtures
    decides the marker check.
- master_id: SG-HARN-EXECUTION-115
  unit: 2
  text: A `SKIPPED` row shall fail the check (research D-15).
  reason: The unit is the splitter fragment that begins at A SKIPPED row shall fail the check, so it carries
    the failure half of the skip rule. SG-HARN-REPORTING-096 states the lasting SKIPPED answer, and the
    example run gate fails a row the marker does not authorize.
  ruling: SG-HARN-REPORTING-096; case example_run_fixtures::example_run.fixtures decides the unauthorized
    SKIPPED row.
- master_id: SG-HARN-EXECUTION-116
  unit: 0
  text: A reader shall be able to build and run any section example with one documented command named
    in the docs.
  reason: The clause ordered one documented command a reader can use to build and run any section example;
    SG-HARN-EXECUTION-114 states the lasting run_docs target and run-examples entry for each docs example.
    The sentence is a one-time docs edit and the command stands with the run entry.
  ruling: SG-HARN-EXECUTION-114; case rdct_product_cases::product.example.run_entry decides the run entry
    the command invokes.
- master_id: SG-HARN-EXECUTION-117
  unit: 0
  text: Constitution IV.1 shall be amended at the next minor version so a main-page snippet must come
    from an example CI builds and runs, upgrading the rule from its compile-only form (IV.1 of the constitution),
    and Principle VIII's example gate
  reason: The clause ordered a one-time constitution amendment of IV.1 at the next minor version so a
    snippet must come from an example CI builds and runs, plus the Principle VIII example gate; SG-DOC-MAINPAGE-027
    states the IV.1 sub-rule and SG-DOC-MAINPAGE-030 states the example gate in the hard gate list. The
    amendment landed.
  ruling: SG-DOC-MAINPAGE-027 and SG-DOC-MAINPAGE-030; cases foundation_docs::mainpage.constitution_iv1
    and foundation_docs::mainpage.constitution_example_gate decide the amendment.
- master_id: SG-HARN-EXECUTION-118
  unit: 0
  text: The fixture section shall show `TableFixture` with its own `setUp` and `tearDown` overrides, and
    every method its snippet registers
  reason: The clause ordered the fixture section to show TableFixture with its setUp and tearDown overrides
    and every registered method; the fixture snippet landed as a marked region kept equal by the drift
    gate, and SG-DOC-MAINPAGE-010 states the lasting three-part section shape. No standing requirement
    lists the fixture example.
  ruling: SG-DOC-MAINPAGE-010; case foundation_docs::mainpage.section_shape decides the fixture section
    shape.
- master_id: SG-HARN-EXECUTION-118
  unit: 1
  text: The fixture section shall carry a body with a timed loop, so a pasted copy runs and prints a row
  reason: "The clause ordered the fixture section to carry a body with a timed loop so a pasted copy runs and prints a row; the fixture snippet landed as a marked region, and SG-DOC-MAINPAGE-031 keeps every entry-page block equal to its example region. The docs edit ordering the timed-loop body is retired."
  ruling: SG-DOC-MAINPAGE-031; case foundation_docs::mainpage.marked_blocks decides the fixture block
    equality.
- master_id: SG-HARN-EXECUTION-118
  unit: 2
  text: the sentence in the README fixture section that excuses the empty body shall be removed.
  reason: The clause ordered the removal of the README sentence that excused the empty fixture body; the
    fixture snippet now carries the timed loop and the drift gate keeps the marked block equal. The removal
    is a one-time docs edit with no standing requirement.
  ruling: SG-DOC-MAINPAGE-031; case foundation_docs::mainpage.marked_blocks decides the fixture block
    after the removal.
- master_id: SG-HARN-EXECUTION-119
  unit: 0
  text: The registration section shall gain a short runnable snippet for `SG_BENCHMARK_CAPTURE` and one
    for `SG_BENCHMARK_TEMPLATE`, each a marked region that builds and runs when pasted, within the per-section
    line cap.
  reason: "The clause ordered short runnable snippets for SG_BENCHMARK_CAPTURE and SG_BENCHMARK_TEMPLATE in the registration section, within the per-section line cap; the snippets landed, SG-DOC-MAINPAGE-010 states the three-part section shape, and SG-HARN-REGISTRATION-013 states the capture registration behavior. The docs edit ordering the short snippets is retired."
  ruling: SG-DOC-MAINPAGE-010 and SG-HARN-REGISTRATION-013; cases foundation_docs::mainpage.section_shape
    and rdct_product_cases::product.example.run_entry decide the snippets.
- master_id: SG-HARN-EXECUTION-120
  unit: 0
  text: With the requirement to the requirement removing the pause allowance, the sentence "a run carries
    at most eight closed pauses" in the README "Pause and resume" section and the `docs/pages/harness.md`
    "Pause and resume" texts that name the constant and its bound, with the re-exec mode list naming the
    ninth-pause scenario, shall be rewritten to the shipped rule.
  reason: "The clause ordered one rewrite of the pause texts in the README and the harness page to the shipped rule after the allowance removal; SG-HARN-EXECUTION-105 states the lasting no-allowance rule and SG-HARN-EXECUTION-105.1 states the source scan. the rewrite of the pause texts in the README and the harness page is a one-time docs edit."
  ruling: SG-HARN-EXECUTION-105 and SG-HARN-EXECUTION-105.1; case rdct_product_cases::product.pause.no_allowance
    decides the shipped pause rule.
- master_id: SG-HARN-EXECUTION-121
  unit: 0
  text: The fixture, capture, and template snippets shall build and run in CI, and the drift check
  reason: The unit is the splitter fragment that ends at and the drift check, so it carries the build-and-run
    demand and no drift clause. SG-DOC-MAINPAGE-031 states the lasting drift equality for marked blocks,
    and the example run gate runs the fixture, capture, and template snippets.
  ruling: SG-DOC-MAINPAGE-031; case example_drift_fixtures::drift.text_difference decides the drift half
    of the fragment.
- master_id: SG-HARN-EXECUTION-121
  unit: 1
  text: The fixture, capture, and template snippets shall pass over the page.
  reason: The clause ordered the fixture, capture, and template snippets to pass over the page; the snippets
    landed and the drift gate keeps each marked block equal to its example. The pass check is a one-time
    docs edit with no standing requirement.
  ruling: SG-DOC-MAINPAGE-049; case example_drift_fixtures::drift.text_difference decides the page equality
    after the snippets landed.
- master_id: SG-HARN-EXECUTION-122
  unit: 0
  text: 'The "The time unit" texts shall state the requirement resolution rule and stay true at the harness
    execution head: the README "The time unit" section and the `docs/pages/harness.md` "Time units" paragraph
    that describes the captured-at-registration default'
  reason: "The clause ordered one rewrite of the time-unit texts to the resolution rule at the execution head; SG-HARN-EXECUTION-108 states the resolution rule and SG-HARN-EXECUTION-108.5 states the lasting documentation rule for the entry point. the rewrite of the time-unit texts is a one-time docs edit."
  ruling: SG-HARN-EXECUTION-108 and SG-HARN-EXECUTION-108.5; case rdct_product_cases::product.docs.time_unit_entry
    decides the documented rule.
- master_id: SG-HARN-EXECUTION-122
  unit: 1
  text: The "The time unit" texts shall match the shipped behavior.
  reason: The unit is the splitter fragment that carries only the match demand for the time-unit texts;
    SG-HARN-EXECUTION-108.5 states the lasting documented resolution point, and the docs edit that made
    the texts match is retired.
  ruling: SG-HARN-EXECUTION-108.5; case rdct_product_cases::product.docs.time_unit_entry decides the matched
    text.
- master_id: SG-HARN-EXECUTION-123
  unit: 0
  text: The pause texts of the requirement and the time-unit texts of the requirement shall name no limit
    or capture point the source no longer carries.
  reason: The clause ordered one cleanup of the pause and time-unit texts so they name no limit or capture
    point the source no longer carries; SG-HARN-EXECUTION-105.1 states the source scan that keeps the
    removed allowance out, and SG-HARN-EXECUTION-108.5 states the documented resolution point. The cleanup
    is a one-time docs edit.
  ruling: SG-HARN-EXECUTION-105.1 and SG-HARN-EXECUTION-108.5; case rdct_product_cases::product.source.no_pause_allowance
    decides the source state.
- master_id: SG-HARN-EXECUTION-124
  unit: 2
  text: both statements shall stay true in the docs
  reason: "The clause ordered both scale statements to stay true in the docs; SG-HARN-EXECUTION-124 states the lasting scale rule for the handle calls and the command-line options, and the docs statements landed with it. The docs edit keeping the scale statements is retired."
  ruling: SG-HARN-EXECUTION-124; case harness_time_unit_test::unit.handle_scale decides both scale statements.
- master_id: SG-HARN-EXECUTION-124
  unit: 4
  text: both statements shall be reintroduced.
  reason: The clause ordered both scale statements to be reintroduced into the docs; SG-HARN-EXECUTION-124
    states the lasting scale rule and the statements stand in the docs again. The reintroduction is a
    one-time docs edit.
  ruling: SG-HARN-EXECUTION-124; case harness_time_unit_test::unit.handle_scale decides the reintroduced
    statements.
- master_id: SG-HARN-EXECUTION-125
  unit: 0
  text: The page cap of the drift gate shall move from 400 to 550 lines (the `PAGE_LINE_CAP` constant
    in `tools/docs/example_drift.py`).
  reason: The clause recorded one page-cap change from 400 to 550 lines; SG-HARN-EXECUTION-125 states
    the lasting rule that the drift section and page caps keep their measured values, and its criterion
    reads PAGE_LINE_CAP 1004 after later growth. The one-time number change is retired.
  ruling: The drift page and section cap rule stays in SG-HARN-EXECUTION-125, and case
    product.drift.sections reads PAGE_LINE_CAP; the retired 400-to-550 line change is one-time
    history.
- master_id: SG-HARN-EXECUTION-125
  unit: 1
  text: The fixed feature-section list (the `SECTIONS` constant of `example_drift.py`) shall gain the
    six new section titles.
  reason: The clause ordered one edit of the fixed feature-section list to add six titles; SG-HARN-EXECUTION-125
    states the lasting cap rule, and SG-DOC-MAINPAGE-009 states the reader finds one section per shipped
    capability. The section list now carries the titles, so the edit is retired.
  ruling: SG-DOC-MAINPAGE-009; case foundation_docs::mainpage.capability_sections decides the section
    list.
- master_id: SG-HARN-EXECUTION-125
  unit: 3
  text: Prose shall be trimmed first
  reason: The unit is the splitter fragment that carries only the first resort of the page-fit rule, prose
    trimming; SG-HARN-EXECUTION-125 states the lasting cap rule, and the fragment states no complete edit.
  ruling: SG-HARN-EXECUTION-125; case rdct_product_cases::product.drift.sections decides the cap that
    the trim served.
- master_id: SG-HARN-EXECUTION-125
  unit: 4
  text: no snippet shall be dropped to fit.
  reason: 'The clause bound the one-time cap growth: no snippet may be dropped to fit. The growth landed
    with every snippet kept, and SG-HARN-EXECUTION-125 states the lasting cap rule while SG-DOC-MAINPAGE-010
    keeps the three-part section shape. The editing rule applied to that change alone.'
  ruling: SG-HARN-EXECUTION-125 and SG-DOC-MAINPAGE-010; case foundation_docs::mainpage.section_shape
    decides the section shape that kept every snippet.
- master_id: SG-HARN-EXECUTION-125
  unit: 5
  text: 'Amendment (D-A of the PR #37 final pass, 2026-10-15): the main page shall teach every registration
    form in `Registration` and every fixture macro in `Fixtures`, each region copied from its example.'
  reason: 'The unit is the PR #37 amendment that added the registration and fixture regions to the main
    page. The lasting rule is the three-part main-page shape of SG-DOC-MAINPAGE-010 and the marked-region
    copy of SG-DOC-MAINPAGE-031; the amendment named the one-time content that filled them.'
  ruling: SG-DOC-MAINPAGE-010 and SG-DOC-MAINPAGE-031; case foundation_docs::mainpage.section_shape decides
    the page shape and case foundation_docs::mainpage.marked_blocks decides the marked-region copy.
- master_id: SG-HARN-EXECUTION-125
  unit: 7
  text: '`example_drift.py` shall stay 25 as the default for every other section, and the page cap'
  reason: 'The unit is a splitter fragment: its 25-line default is the lasting section cap of SG-HARN-EXECUTION-169,
    while the trailing and the page cap carries no predicate. The measured page cap moved on and the record
    now holds it.'
  ruling: SG-HARN-EXECUTION-169; case rdct_product_cases::product.drift.sections reads SECTION_LINE_CAP
    25 and PAGE_LINE_CAP 1004.
- master_id: SG-HARN-EXECUTION-125
  unit: 8
  text: '`example_drift.py` shall move to 570 lines, the smallest that holds the page: at 570 lines the
    page does not fit under 550, and prose elsewhere gives back less than the 32 lines the two sections
    add.'
  reason: The unit records the 570-line page size that held the page at that head. The page grew through
    later sections, and SG-HARN-EXECUTION-169 keeps the measured cap at 1004; the 570 value bound that
    change alone.
  ruling: SG-HARN-EXECUTION-169; case rdct_product_cases::product.drift.sections reads PAGE_LINE_CAP 1004,
    and the drift gate reports no finding at that cap.
- master_id: SG-HARN-EXECUTION-152
  unit: 1
  text: '`State::threadIndex()` shall report `N`.'
  reason: The splitter carried the first clause's subject into the second clause. The master sentence
    names State::threads() as the subject of shall report N, and SG-HARN-EXECUTION-152 states the context
    count N; State::threadIndex() reports the index, not N.
  ruling: SG-HARN-EXECUTION-152; case harness_threads_test::threads.index_count reads every thread index
    from zero to three and every body's thread count of four.
- master_id: SG-HARN-EXECUTION-284
  unit: 1
  text: '`--compare-rules=<file>` shall not change.'
  reason: The splitter replaced the true subject that grammar with the option literal. The master clause
    says the compare-rule grammar shall not change, and SG-HARN-EXECUTION-284 states that grammar and
    its one-rule-per-line read.
  ruling: SG-HARN-EXECUTION-284; case harness_compare_cli_test::compare_cli.rules_order reads one rule
    per line in the compare-rule grammar and prints the rows in line order.
- master_id: SG-HARN-EXECUTION-463
  unit: 4
  text: The table `kJitterFields` of `source/harness/compare.cpp:241-292` shall read `names none of the
    thirty-two jitter fields`.
  reason: The thirty-two-field fault text was true at the snapshot. The field table then grew to thirty-five
    entries, and SG-HARN-EXECUTION-463.1 states the grown table and the fault that names thirty-five fields.
  ruling: SG-HARN-EXECUTION-463.1; case harness_jitter_window_test::jitter.series_fields resolves the
    new names and checks that the fault names thirty-five fields.
- master_id: SG-HARN-EXECUTION-463
  unit: 6
  text: The `any` reading shall name `noisePercent` with `higher`, and the contract
  reason: The unit states the any reading through one example, a noise rule naming noisePercent with higher.
    SG-HARN-EXECUTION-463.1 restates the any reading as the largest count over every grown field, so the
    example no longer stands as the rule.
  ruling: SG-HARN-EXECUTION-463.1; case harness_jitter_window_test::jitter.series_fields checks the any
    reading answering the largest count over the thirty-five-field table.
- master_id: SG-HARN-EXECUTION-531
  unit: 3
  text: The mark of one gap shall change the run's exit status (D-14).
  reason: 'The splitter dropped the negation: the master clause reads no figure of the harness execution
    shall change the run''s exit status. SG-HARN-EXECUTION-531 states that no detector figure changes
    the exit status, and the unit says the opposite.'
  ruling: SG-HARN-EXECUTION-531; case harness_hwlat_probe_test::hwlat.nmi checks that the NMI change is
    disclosed, marks no gap, and changes no exit status.
- master_id: SG-HUNT-CORE-040
  unit: 3
  text: A `validate` run shall be copied there.
  reason: The splitter joined the first sentence's subject to the second predicate. The master clause
    says no benchmark result, recorded command output or cited figure shall be copied there, and SG-HUNT-CORE-040
    states that no result, output, or figure is copied outside the output root.
  ruling: SG-HUNT-CORE-040; case harness_host_record_test::record.roots leaves the planted tree with two
    entries and writes the record only under the handed output root.
- master_id: SG-HUNT-CORE-168
  unit: 1
  text: taking one required value, held as the named constant at the value `297`
  reason: The value 297 was the tracer option's constant at the snapshot. A later option-block allocation
    moved it to 320, and SG-HUNT-CORE-168 states the constant at 320.
  ruling: SG-HUNT-CORE-168; case harness_cli_table_test::table.tracer_constant reads kOsNoiseOptionValue
    and expects 320.
- master_id: SG-HUNT-CORE-173
  unit: 0
  text: The report schema minor shall stand at `1.7`
  reason: The report schema minor was 1.7 at the snapshot. Later features moved the version on, and SG-HUNT-CORE-173
    keeps the version unchanged while its criterion fixes the current minor at 1.17.
  ruling: SG-HUNT-CORE-173; case harness_json_schema_test::json.schema_stamp reads the schemaVersion text
    1.17.
- master_id: SG-HUNT-CORE-218
  unit: 1
  text: The call at `source/harness/report.cpp:765` shall stand for a run with no `--hunt` and
  reason: The unit ends at a splitter and and names a call site alone. The master sentence's lasting rule
    is one level-1 block per benchmark for a hunter run and suppression for a run with no --hunt, stated
    by SG-HUNT-CORE-218.
  ruling: SG-HUNT-CORE-218; case harness_hunt_report_test::report.one_topdown_block checks exactly one
    topdown block, opened after the hunt summary closes.
- master_id: SG-HARN-REPORTING-206
  unit: 0
  text: The report schema shall stay at `1.8`
  reason: The unit binds the report schema to 1.8 for that change. Later features moved the schema to
    1.17, and SG-HARN-REPORTING-206 states the lasting rule that the version stays unchanged with no new
    key.
  ruling: SG-HARN-REPORTING-206; case views_test::views.schema_version checks the schemaVersion the document
    records.
- master_id: SG-HARN-EXECUTION-452
  unit: 1
  text: The search shall double the count from 1 in at most 25 trials
  reason: The unit records the 25-trial doubling cap alone. The master's own total bound of 98 reads replaced
    that partial cap in SG-HARN-EXECUTION-452, which states doubling and bisection within 98 reads and
    the criteria script the search.
  ruling: SG-HARN-EXECUTION-452; case harness_fwq_ftq_test::fwq_calibration stops the search at its 98-read
    prefix and then keeps the closest count from a six-trial script.
- master_id: SG-HUNT-CORE-097
  unit: 0
  text: '`docs/schema/report-v1.json` shall carry one top-level `x-order` key, `["schemaVersion", "speedgun",
    "run", "jitter", "benchmarks", "hunt"]`'
  reason: The unit lists the six top-level keys of the snapshot. Later features added precheck, graph,
    and counterLimits, and SG-HUNT-CORE-097 states one x-order key whose criterion lists the nine current
    names.
  ruling: SG-HUNT-CORE-097; case harness_json_schema_test::json.key_order expects the nine names in order,
    ending with benchmarks and hunt.
- master_id: SG-HARN-EXECUTION-338
  unit: 4
  text: the archive `SOVERSION` shall go down.
  reason: 'The unit predicted that the archive SOVERSION would go down. D-6 kept it at 4 while the harness
    SOVERSION grew, and PR #70 later moved the archive to 5, so the prediction never held.'
  ruling: 'The project comment in CMakeLists.txt records the archive SOVERSION at 4 through specs/035
    to 043 (D-6), and PR #70 moved it to 5.'
- master_id: SG-HARN-EXECUTION-339
  unit: 2
  text: the top-level `x-order` shall move in the same commit.
  reason: The unit is a one-time commit-coordination demand for the x-order move. The move landed, and
    the lasting top-level order is stated by SG-HUNT-CORE-097 with the nine current names.
  ruling: SG-HUNT-CORE-097; case harness_json_schema_test::json.key_order reads the one top-level x-order
    list in its nine-name sequence.
- master_id: SG-HARN-EXECUTION-125
  unit: 6
  text: '`example_drift.py` shall gain a `SECTION_LINE_CAPS` table that caps those two sections and no
    other, `SECTION_LINE_CAP`'
  reason: The clause ordered the one-time addition of the SECTION_LINE_CAPS table, which is a code mechanism;
    SG-HARN-EXECUTION-169 keeps the lasting default section cap at 25 and the measured page cap, and SG-HARN-EXECUTION-125.6
    decides a section at its own override cap.
  ruling: SG-HARN-EXECUTION-169 and SG-HARN-EXECUTION-125.6; case rdct_product_cases::product.drift.section_cap
    decides the override cap and case rdct_product_cases::product.drift.sections reads the default and
    page caps.
- master_id: SG-HARN-EXECUTION-125
  unit: 10
  text: the drift gate shall check that each named region exists, `--emit-blocks`
  reason: The clause is a splitter fragment that names the sg-requires companion check inside a longer
    amendment sentence; the lasting rule that a marked region must exist is stated by SG-DOC-MAINPAGE-031
    and SG-DOC-MAINPAGE-050, and the companion comment is a code mechanism.
  ruling: SG-DOC-MAINPAGE-031 and SG-DOC-MAINPAGE-050; case foundation_docs::mainpage.marked_blocks decides
    the marked-region copy and case example_drift_fixtures::drift.no_region decides the missing-region
    refusal.
- master_id: SG-HARN-EXECUTION-125
  unit: 11
  text: the drift gate shall prepend it to the emitted snippet, and the snippet compile gate
  reason: 'The clause is a splitter fragment: it continues the sg-requires sentence and names how an emitted
    snippet receives its companion region. The lasting rule that every snippet compiles with its starter
    includes is SG-DOC-MAINPAGE-011, and the prepend is a code mechanism of the drift tool.'
  ruling: SG-DOC-MAINPAGE-011; case foundation_docs::mainpage.no_ellipsis decides the snippet shape and
    the snippet_compile gate compiles the emitted blocks.
- master_id: SG-HARN-EXECUTION-125
  unit: 12
  text: the drift gate shall thereby keep compiling every emitted block over the canonical prelude alone.
  reason: The clause closes the same amendment sentence and asks that emitted blocks compile over the
    canonical prelude. SG-DOC-MAINPAGE-011 states the lasting snippet rule and the snippet_compile gate
    runs the compile proof; the clause adds no separate behavior.
  ruling: SG-DOC-MAINPAGE-011; case foundation_docs::mainpage.no_ellipsis decides the snippet shape and
    the snippet_compile gate compiles every emitted block over the canonical prelude.
- master_id: SG-HARN-EXECUTION-133
  unit: 0
  text: An attempt that reserves no pause room, a family's first attempt included, or whose room cannot
    cover its closed pairs, shall fold each closed pause pair into the row's running pause totals, one
    accumulator per leaf, at the commit of the pair's second point, from the same two raw counter points
    and through the counters library alone
  reason: 'The clause is the detailed fold rule: an attempt with no room, or with room too small, folds
    each closed pair at the second point with one accumulator per leaf. SG-HARN-EXECUTION-133 states the
    lasting fold behavior, and the per-leaf accumulator and commit point are code details of that one
    fold.'
  ruling: SG-HARN-EXECUTION-133; case harness_threads_test::threads.pause_room decides the learned room
    and the fold into pause totals.
- master_id: SG-HARN-EXECUTION-133
  unit: 1
  text: the fold is the documented exception to the rule that every printed value is a fold over retained
    raw points, and the netted columns shall equal the raw path's (the requirement, the requirement).
  reason: The clause names the fold as the documented exception and asks that netted columns equal the
    raw path. SG-HARN-EXECUTION-107 states the lasting netting of every pause out of each time column
    and metric fold, and SG-HARN-EXECUTION-135 states the documentation duty.
  ruling: SG-HARN-EXECUTION-107 and SG-HARN-EXECUTION-135; case harness_pause_test::pause.every_iteration
    decides the netting and case harness_threads_test::threads.fold_disclosed decides the disclosure.
- master_id: SG-HARN-EXECUTION-135
  unit: 2
  text: and `docs/pages/harness.md` shall state the fold rule beside the sentence that every printed value
    is a fold over the raw point pair (the requirement).
  reason: The clause pins the fold rule to one page and one sentence beside the raw-pair statement. SG-HARN-EXECUTION-135
    states the lasting duty to document the fold rule, and the page text is prose that the documentation
    gate covers.
  ruling: SG-HARN-EXECUTION-135; case harness_threads_test::threads.fold_disclosed decides the fold disclosure
    that the page must describe.
- master_id: SG-HARN-EXECUTION-136
  unit: 2
  text: run it, and look again
  reason: The unit is a splitter fragment, "run it, and look again", that carries no complete predicate.
    The lasting loop behavior is stated by SG-HARN-EXECUTION-136, which runs the oldest inbox node or
    waits by the context policy.
  ruling: SG-HARN-EXECUTION-136; case harness_execution_context_test::ctx.lifecycle decides the one-thread
    loop and its node order.
- master_id: SG-HARN-EXECUTION-138
  unit: 0
  text: 'The inbox shall be an intrusive multi-producer single-consumer queue in the style of Vyukov:
    many threads enqueue at once, the context thread alone dequeues, the link lives in the node, and enqueue'
  reason: 'The clause describes the queue mechanism: many threads enqueue, the context thread dequeues,
    and the link lives in the node. SG-HARN-EXECUTION-138 states the lasting intrusive multi-producer
    single-consumer inbox in the Vyukov style and its no-allocation enqueue.'
  ruling: SG-HARN-EXECUTION-138; case harness_execution_context_test::ctx.noalloc decides the inbox style
    and the allocation-free enqueue.
- master_id: SG-HARN-EXECUTION-139
  unit: 0
  text: A context policy shall select one wait mode for an idle inbox from `SPIN`, which spins with a
    pause hint, `YIELD`, which yields to the scheduler, and `BLOCK`, which waits on the standard atomic
    wait of the inbox flag.
  reason: 'The clause defines each wait mode: spin with a pause hint, yield to the scheduler, and block
    on the standard atomic wait. SG-HARN-EXECUTION-139 states the lasting selection of SPIN, YIELD, or
    BLOCK for an idle inbox and the no-clock rule; the definitions are mechanism prose.'
  ruling: SG-HARN-EXECUTION-139; case harness_execution_context_test::ctx.wait_modes decides the three
    wait modes and their selection.
- master_id: SG-HARN-EXECUTION-139
  unit: 2
  text: Every wait mode shall pass the same dispatch test, and `BLOCK`
  reason: The clause is a splitter fragment that asks every wait mode to pass the same dispatch test and
    stops at BLOCK. SG-HARN-EXECUTION-139 states the lasting selection of SPIN, YIELD, or BLOCK, and its
    case runs one item under each mode on the context thread.
  ruling: SG-HARN-EXECUTION-139; case harness_execution_context_test::ctx.wait_modes runs the same dispatch
    under each wait mode.
- master_id: SG-HARN-EXECUTION-139
  unit: 3
  text: Every wait mode shall sleep while idle and wake on a dispatch.
  reason: The clause describes idle sleep and wake inside the wait modes. SG-HARN-EXECUTION-139 states
    the lasting mode selection and the no-clock rule, and its case settles each dispatched node under
    every mode; the sleep and wake calls are mechanism detail.
  ruling: SG-HARN-EXECUTION-139; case harness_execution_context_test::ctx.wait_modes runs and settles
    every node under the three modes.
- master_id: SG-HARN-EXECUTION-144
  unit: 0
  text: A work node of type `T` shall hold the item, its queue link, one erased run path for the item,
    and a completion state that reads `PENDING` before the loop takes the node, `RUNNING` while the item
    runs, `DONE` once the item ran, or `STOPPED` once a refused dispatch completed it (the requirement).
  reason: 'The clause fixes the moment of each completion-state transition: pending before the loop takes
    the node, running while the item runs, done after it ran, stopped after a refused dispatch. SG-HARN-EXECUTION-144
    states the lasting four states and the stored fields; the transition moments are code detail.'
  ruling: SG-HARN-EXECUTION-144; case harness_execution_context_test::ctx.node_state decides the four
    completion states.
- master_id: SG-HARN-EXECUTION-144
  unit: 1
  text: The completion state is a hook H16 builds continuations on, so its meaning and readability shall
    not change later (Hooks for H16, the requirement).
  reason: The clause names the completion state as a H16 hook and asks that its meaning and readability
    not change later. SG-HARN-EXECUTION-144 states the lasting state names and storage that any later
    hook must read.
  ruling: SG-HARN-EXECUTION-144; case harness_execution_context_test::ctx.node_state decides the completion
    state that the hook reads.
- master_id: SG-HARN-EXECUTION-145
  unit: 4
  text: including from inside work that is already running on that same context (Hooks for H16).
  reason: The clause extends the dispatch rule to work that is already running on the same context and
    cites the H16 hook. SG-HARN-EXECUTION-145 states the lasting dispatch rule, and its criterion runs
    work dispatched from inside running work.
  ruling: SG-HARN-EXECUTION-145; case harness_execution_context_test::ctx.nested decides dispatch from
    inside running work.
- master_id: SG-HARN-EXECUTION-149
  unit: 1
  text: '`ContextBarrier` shall wait until every expected context has arrived, and one round'
  reason: The clause asks the barrier to wait until every expected context arrives and names one round.
    SG-HARN-EXECUTION-149 states the lasting join of a fixed participant count and the waiting policy,
    and its case releases every participant at once.
  ruling: SG-HARN-EXECUTION-149; case harness_execution_context_test::ctx.barrier_release decides the
    wait and the one release.
- master_id: SG-HARN-EXECUTION-149
  unit: 5
  text: The barrier shall read no clock, so no round can time out.
  reason: 'The clause states a consequence of the no-clock rule: no round can time out. SG-HARN-EXECUTION-149
    states the lasting no-clock wait, so the absent timeout follows from it and needs no separate obligation.'
  ruling: SG-HARN-EXECUTION-149; case harness_execution_context_test::ctx.barrier_release decides the
    no-clock barrier wait.
- master_id: SG-HARN-EXECUTION-149
  unit: 7
  text: Its waiting mechanism shall be a small atomic counter, and `std::barrier`
  reason: 'The clause names the barrier mechanism: a small atomic counter and std::barrier. SG-HARN-EXECUTION-149
    states the lasting participant join and its case releases the participants; the counter type is code
    detail.'
  ruling: SG-HARN-EXECUTION-149; case harness_execution_context_test::ctx.barrier_release decides the
    join that the counter implements.
- master_id: SG-HARN-EXECUTION-149
  unit: 8
  text: Its waiting mechanism shall serve as the fallback for `BLOCK`.
  reason: The clause makes the barrier mechanism the fallback for the BLOCK wait mode. SG-HARN-EXECUTION-149
    states the lasting policy-mode wait, and SG-HARN-EXECUTION-139 states the BLOCK mode it falls back
    to; the sharing is code detail.
  ruling: SG-HARN-EXECUTION-149 and SG-HARN-EXECUTION-139; case harness_execution_context_test::ctx.barrier_release
    decides the barrier wait and case harness_execution_context_test::ctx.wait_modes decides BLOCK.
- master_id: SG-HARN-EXECUTION-153
  unit: 3
  text: No fold shall be read from or written into another context's plan, as the time-stamp rule requires
    of a caller that takes both endpoints on one thread.
  reason: The clause cites the time-stamp rule and a caller that takes both endpoints on one thread to
    forbid a fold from crossing context plans. SG-HARN-EXECUTION-153 states the lasting rule that each
    context has its own plan and no fold crosses contexts.
  ruling: SG-HARN-EXECUTION-153; case harness_threads_test::threads.own_plan decides the per-context plan
    and the no-crossing rule.
- master_id: SG-HARN-EXECUTION-155
  unit: 0
  text: 'The merged row of a threaded run shall combine the per-context results by summing, as the cited
    `RunInThread` and `CreateRunReport` do: the real column carries the summed manual time under manual
    timing and the summed real time otherwise, the CPU column carries the summed CPU time, the iterations
    are the summed per-context counts, and the user counters of the contexts are summed before the flag
    pass.'
  reason: The clause cites RunInThread and CreateRunReport and lists each column of the merged row. SG-HARN-EXECUTION-155
    states the lasting merge by summing real, CPU, iterations, and counters before the flag pass; the
    cited call names and per-column wording are reference detail.
  ruling: SG-HARN-EXECUTION-155; case harness_threads_test::threads.merged_row decides the summed merged
    row.
- master_id: SG-HARN-EXECUTION-155
  unit: 1
  text: The flag pass shall follow the cited `Finish`, the counters path the cited code enters through
    `CreateRunReport`
  reason: The clause follows the cited Finish and the counters path through CreateRunReport. SG-HARN-EXECUTION-155
    states the lasting flag pass over the merged counters, and the cited call names are reference detail.
  ruling: SG-HARN-EXECUTION-155; case harness_threads_test::threads.merged_row decides the flag pass over
    the merged counters.
- master_id: SG-HARN-EXECUTION-155
  unit: 2
  text: 'run with the real `N`: `CounterFlag::AVG_THREADS` divides by `N`, and the `RATE` flag divides
    by the summed decision seconds of the run''s timing mode divided by `N`'
  reason: The clause gives the arithmetic of AVG_THREADS and RATE under the real N. SG-HARN-EXECUTION-155
    states the lasting flag pass with the real N, and its case reads the merged row after that pass; the
    per-flag division is code detail.
  ruling: SG-HARN-EXECUTION-155; case harness_threads_test::threads.merged_row decides the flag pass with
    the real N.
- master_id: SG-HARN-EXECUTION-156
  unit: 6
  text: The harness shall keep the barriers of the requirement and the samples of the requirement around
    a runner it did not write.
  reason: The clause asks the harness to keep its run barriers and samples around a user thread runner.
    SG-HARN-EXECUTION-149 and SG-HARN-EXECUTION-150 state the lasting barrier contract, and SG-HARN-EXECUTION-156
    states the runner ledger check; the master wording described the 055 implementation placement.
  ruling: The clause splits across SG-HARN-EXECUTION-149, SG-HARN-EXECUTION-150 and SG-HARN-EXECUTION-156;
    case harness_threads_test::threads.custom_runner decides the runner check.
- master_id: SG-HARN-EXECUTION-158
  unit: 1
  text: Each difference from the fixture rule of the cited revision shall be recorded in the harness execution's
    records (the requirement).
  reason: The clause asks for a record of each difference from the cited revision's fixture rule. SG-HARN-EXECUTION-158
    states the lasting setUp and tearDown rule, and the difference itself stands in the requirement records;
    the demand described the 055 record-keeping step.
  ruling: SG-HARN-EXECUTION-158; case harness_threads_test::threads.setup_once decides the setUp and tearDown
    rule.
- master_id: SG-HARN-EXECUTION-160
  unit: 0
  text: 'For every benchmark that runs on more than one context, equivalently for every result whose policy-disclosure
    record set is non-empty, the console report shall print the context count and each context''s policy:
    the wait mode and the placement, which reads `NO_PIN`, one cpu index, or `UNAPPLIED` where the placement
    function landed no slot.'
  reason: 'The clause gives the full policy encoding of a multi-context disclosure: the record set, the
    console report, and the NO_PIN, cpu-index or UNAPPLIED placement. SG-HARN-EXECUTION-160 states the
    lasting disclosure of the context count, wait mode and placement; the encoding is code detail.'
  ruling: SG-HARN-EXECUTION-160; case harness_context_report_test::ctx_report.disclosure decides the context
    disclosure.
- master_id: SG-HARN-EXECUTION-160
  unit: 1
  text: A threaded run fills that set with one record per context it ran (the requirement), and a benchmark
    that runs on one context shall keep the bytes it prints today (Assumptions).
  reason: "The clause joins two demands: a threaded run fills the policy set with one record per context, and a single-context run keeps its bytes. SG-HARN-EXECUTION-160 states the first and SG-HARN-EXECUTION-160.1 states the second; the split fragment joins them for unit 1 of SG-HARN-EXECUTION-160."
  ruling: SG-HARN-EXECUTION-160 and SG-HARN-EXECUTION-160.1; case harness_context_report_test::ctx_report.single_context
    decides the single-context bytes.
- master_id: SG-HARN-EXECUTION-163
  unit: 0
  text: 'A test shall cover each case of the requirement: a shared-cpu spin pair, a spinning count above
    the runnable cpu count, a pinned setup with one context per cpu, and a blocking setup.'
  reason: The clause asks for a test that covers four setups for the noise warning. The case harness_context_report_test::ctx_report.noise_warning
    runs the shared-cpu, oversubscribed and narrowed-affinity setups; a test request is not an EARS behavior.
  ruling: SG-HARN-EXECUTION-161; case harness_context_report_test::ctx_report.noise_warning decides the
    noise warning over those setups.
- master_id: SG-HARN-EXECUTION-164
  unit: 0
  text: The main page shall gain one "Execution contexts" section and one "Threads" section, each in the
    D1 shape of one purpose sentence, one marked snippet, and one result sentence.
  reason: 'The clause is a one-time 055 page deliverable: the main page gains an Execution contexts section
    and a Threads section in the D1 shape. The sections landed in the same change, and no EARS record
    states a one-time page edit.'
  ruling: "The page edit of SG-HARN-EXECUTION-164 closed in the 055 change; the drift gate keeps the two section titles under SG-HARN-EXECUTION-169."
- master_id: SG-HARN-EXECUTION-164
  unit: 1
  text: The first shall teach a context, a policy, and the dispatch of a noise load.
  reason: "The clause names the teaching content of the first new page section: a context, a policy and the noise load dispatch. The content landed with that section in the 055 change and no separate record states it for unit 1."
  ruling: "The first section landed with the page edit; its reader content stays in the docs pages, and no CTest entry decides page prose for unit 1."
- master_id: SG-HARN-EXECUTION-164
  unit: 2
  text: The second shall teach `threads(4)` and `threadIndex()`.
  reason: "The clause names the teaching content of the second new page section: threads(4) and threadIndex(). The content landed with that section in the 055 change and no separate record states it for unit 2."
  ruling: "The second section landed with the page edit; its reader content stays in the docs pages, and no CTest entry decides page prose for unit 2."
- master_id: SG-HARN-EXECUTION-165
  unit: 0
  text: Each new section's snippet shall be a marked region of its own runnable file under `example/docs/`,
    built by a `run_docs_` target and run through an `example_run` entry, in the shape H4 set for every
    main-page section (PC-3).
  reason: 'The clause fixes the shape of each new page section snippet: a marked region of a runnable
    file under example/docs, built by a run_docs_ target and run through an example_run entry. That shape
    was a one-time 055 deliverable.'
  ruling: The snippet shape closed with the page edit; SG-DOC-MAINPAGE-034 decides that the build runs
    the harness example in CI.
- master_id: SG-HARN-EXECUTION-166
  unit: 0
  text: The quick reference shall gain a row for each new public name the harness execution ships, in
    the table's own columns, and the option table
  reason: "The clause splits between two reference tables: a row for each new public harness name and a row for the option table. SG-DOC-MAINPAGE-018 states the harness name table and SG-DOC-MAINPAGE-019 states the option table; the split fragment joins them for unit 0 of SG-HARN-EXECUTION-166."
  ruling: SG-DOC-MAINPAGE-018 and SG-DOC-MAINPAGE-019; case foundation_docs::mainpage.api_table_surface
    decides the name table.
- master_id: SG-HARN-EXECUTION-167
  unit: 0
  text: The "Reading the report" section shall show a `/threads:N` row, and the disclosure of the requirement
  reason: "The clause asks the Reading the report page section to show a /threads row and the context disclosure. that page edit of SG-HARN-EXECUTION-167 landed in the 055 change; no EARS record states the page section."
  ruling: "The page edit of SG-HARN-EXECUTION-167 closed in the 055 change; SG-HARN-EXECUTION-160 decides the printed disclosure the page describes."
- master_id: SG-HARN-EXECUTION-167
  unit: 1
  text: The "Reading the report" section shall be legible in it.
  reason: The clause asks that the Reading the report section stay legible with the new row. Legibility
    is page prose, and no CTest entry decides prose in that section.
  ruling: The prose stays with the page under the docs prose gate; no requirement record states section
    legibility.
- master_id: SG-HARN-EXECUTION-168
  unit: 0
  text: '`docs/pages/harness.md` shall gain the detail the page keeps its distance from: the aggregation
    table of the requirement and the lifecycle rules of the requirement, in the reader voice the rest
    of that page keeps and with no spec numbers.'
  reason: "The clause asks docs/pages/harness.md to gain the aggregation table and lifecycle rules in the page voice. that page edit of SG-HARN-EXECUTION-168 landed in the 055 change; no EARS record states it."
  ruling: "The page edit of SG-HARN-EXECUTION-168 closed in the 055 change; SG-HARN-EXECUTION-169 decides the drift gate section titles."
- master_id: SG-HARN-EXECUTION-169
  unit: 5
  text: The page cap shall be edited.
  reason: The clause asks that the page cap be edited when the two sections land. SG-HARN-EXECUTION-169
    states the lasting measured cap, and the edit itself was a one-time bookkeeping step.
  ruling: SG-HARN-EXECUTION-169; case rdct_product_cases::product.drift.sections decides the measured
    caps.
- master_id: SG-HARN-EXECUTION-169
  unit: 6
  text: Prose shall be trimmed first
  reason: 'The clause sets the trim order for the one-time page edit: prose is trimmed first. SG-HARN-EXECUTION-169
    states the lasting cap, and the trim order was a 055 editing rule.'
  ruling: "The trim order closed with the page edit; SG-HARN-EXECUTION-169 keeps the measured cap and its case for unit 6."
- master_id: SG-HARN-EXECUTION-169
  unit: 8
  text: Prose shall be dropped to fit.
  reason: The clause allows prose to be dropped to fit the one-time page edit. SG-HARN-EXECUTION-169 states
    the lasting cap, and the drop allowance was a 055 editing rule.
  ruling: "The drop allowance closed with the page edit; SG-HARN-EXECUTION-169 keeps the measured cap and its case for unit 8."
- master_id: SG-HARN-EXECUTION-171
  unit: 0
  text: Every new identifier shall follow Principle V.1, N-1 to N-12, and every new macro
  reason: The clause binds the new 055 identifiers to Principle V.1 and N-1 to N-12 and names every new
    macro. SG-FND-NAMING-009 states the rule set in the constitution, and the 055 bind was a review step.
  ruling: SG-FND-NAMING-009; case foundation_gate::naming_constitution_rules decides the rule set.
- master_id: SG-HARN-EXECUTION-171
  unit: 1
  text: Every new identifier shall carry the `SG_` prefix.
  reason: The clause repeats the standing rule that every project identifier carries the SG_ prefix for
    the new 055 identifiers. SG-FND-NAMING-009 states the naming rule set, and no separate harness record
    repeats the prefix.
  ruling: SG-FND-NAMING-009; case foundation_gate::naming_constitution_rules decides the spelling rule.
- master_id: SG-HARN-EXECUTION-172
  unit: 2
  text: The dbc pair gate shall report zero drifted interfaces at the harness execution head (Principle
    II, PC-3).
  reason: The clause asks the dbc pair gate to report zero drifted interfaces at the harness execution
    head. SG-FND-CONTRACTS-028 states the lasting gate rule that fails on drift; the zero-at-the-head
    report was a 055 acceptance check.
  ruling: SG-FND-CONTRACTS-028; case foundation_docs::contracts.pair_gate decides the drift rule.
- master_id: SG-HARN-EXECUTION-173
  unit: 1
  text: No `LCOV_EXCL` marker shall stay 100% line and 100% branch (Principle VI, PC-3).
  reason: The split fragment asks that the harness coverage stay at 100 percent line and branch. The coverage
    gate holds touched scope at that level, and SG-CNT-COLLECTION-137 states its counters case; the harness-specific
    demand was a 055 acceptance check.
  ruling: SG-CNT-COLLECTION-137; case rdct_migrated_cases::migrated.coverage.touched_scope decides touched-scope
    coverage.
- master_id: SG-HARN-EXECUTION-176
  unit: 0
  text: 'Every new path shall run under the thread sanitizer: the `ci-tsan` preset and the `tsan` job'
  reason: The clause asks every new path to run under the thread sanitizer and names the ci-tsan preset
    and the tsan job. SG-CNT-COLLECTION-108.1 states the preset, and the job is lane configuration.
  ruling: SG-CNT-COLLECTION-108.1; case rdct_product_cases::product.preset.tsan decides the thread-sanitizer
    preset.
- master_id: SG-HARN-EXECUTION-176
  unit: 1
  text: Every new path shall report no race, and the `ci-sanitize` preset
  reason: The clause asks the new paths to report no race under the ci-sanitize preset. That report is
    a lane run result, and no EARS record states a CI job outcome.
  ruling: "The lane run holds the result for unit 1; SG-CNT-COLLECTION-108.1 decides the sanitizer preset it configures."
- master_id: SG-HARN-EXECUTION-176
  unit: 2
  text: Every new path shall report no error (Principle VIII, PC-3).
  reason: The clause asks the new paths to report no error under Principle VIII and PC-3. The gate exit
    is a lane result, and no EARS record states an aggregate gate outcome for the harness.
  ruling: "The lane run holds the result for unit 2; the product registry records behavior. A one-time gate exit stays a lane result."
- master_id: SG-HARN-EXECUTION-177
  unit: 0
  text: The harness execution shall be built test-first on the fake provider, with each test observed
    failing before the code that turns it green, and `plan.md`
  reason: The clause asks that the harness be built test-first on the fake provider and that plan.md record
    the failing test first. That TDD history was a 055 process step, not a behavior.
  ruling: The process step closed with the 055 change; SG-HARN-EXECUTION-692 decides the plan TDD-mode
    gate.
- master_id: SG-HARN-EXECUTION-180
  unit: 0
  text: The four hooks of Hooks for H16 shall ship as part of the public surface and
  reason: The clause asks the four H16 hooks to ship in the public surface. The hooks have their own behavior
    records, and the surface list was a 055 plan item.
  ruling: The hooks split across SG-HARN-EXECUTION-137, SG-HARN-EXECUTION-140 and SG-HARN-EXECUTION-144;
    case harness_execution_context_test::ctx.identity decides the ContextId hook.
- master_id: SG-HARN-EXECUTION-180
  unit: 1
  text: 'The four hooks of Hooks for H16 shall hold one meaning: the node completion state, `dispatch()`
    from inside running work, `ContextId`, and the placement slot.'
  reason: 'The clause fixes one meaning for the four hooks: the node completion state, dispatch from inside
    running work, the ContextId and the placement slot. Each meaning has its own record, and the bundle
    adds no separate behavior.'
  ruling: The bundle splits across SG-HARN-EXECUTION-137, SG-HARN-EXECUTION-140 and SG-HARN-EXECUTION-144;
    case harness_execution_context_test::ctx.placement decides the placement slot.
- master_id: SG-HARN-EXECUTION-180
  unit: 2
  text: H16 shall add continuations and dependencies on top of them with these signatures unchanged.
  reason: 'The clause assigns future H16 work: continuations and dependencies on the four hooks with their
    signatures unchanged. H16 is not in this tree, and no current behavior exists to state.'
  ruling: The clause stays with the H16 plan; the current hooks keep their records, and no CTest entry
    decides a future feature.
- master_id: SG-HARN-EXECUTION-181
  unit: 0
  text: Every difference the harness execution keeps from the cited Google Benchmark revision shall be
    recorded in the harness execution's own records beside the semantic it belongs to
  reason: The clause asks that every difference from the cited Google Benchmark revision stand in the
    harness records beside its semantic. The differences were recorded during 055, and no EARS record
    states a record-of-differences obligation.
  ruling: The differences closed with the 055 records; SG-HARN-EXECUTION-155 decides the merged threaded
    row.
- master_id: SG-HARN-EXECUTION-181
  unit: 1
  text: 'including the fixture rule of the requirement, the barrier of the requirement, and the threading
    model of the requirement: the cited revision runs the callable on the threads it starts'
  reason: 'The clause states the threading-model difference from the cited revision: library-owned contexts
    with the same settled count per context. SG-HARN-EXECUTION-155 states the merged row and SG-HARN-EXECUTION-151
    states the context selection.'
  ruling: SG-HARN-EXECUTION-155; case harness_threads_test::threads.merged_row decides the merged count.
- master_id: SG-HARN-EXECUTION-183
  unit: 0
  text: All prose of the harness execution, in the spec, the plan, the tasks, the code comments, the page,
    and the commits, shall obey Principle XI, XI.7 included, and the prose and commit gates
  reason: The clause binds all 055 prose, in the spec, plan, tasks, comments, page and commits, to Principle
    XI. SG-FND-PROSE-001 states the lasting rule set, and the 055 bind was a review step.
  ruling: SG-FND-PROSE-001; case foundation_docs::prose.families decides the prose rule families.
- master_id: SG-HARN-EXECUTION-183
  unit: 1
  text: All prose of the harness execution, in the spec, the plan, the tasks, the code comments, the page,
    and the commits, shall report zero findings.
  reason: The clause asks the prose and commit gates to report zero findings at the 055 head. That gate
    result is a one-time acceptance check, and no EARS record states it.
  ruling: The check closed at the 055 head; SG-FND-PROSE-001 decides the prose gate families.
- master_id: SG-HARN-EXECUTION-185
  unit: 5
  text: a `drain()` without a prior `requestStop()` shall not stop the loop but block the same way, a
    flush
  reason: The clause restates unit 4's drain blocking rule, that a drain without a stop request blocks
    until the inbox is empty and the loop is idle, and the master's contrast wording and flush tail name
    the retired loop prose. The lasting rule stands in SG-HARN-EXECUTION-185.2.
  ruling: Commit 79ca822d kept the blocking drain rule in SG-HARN-EXECUTION-185.2; case harness_execution_context_test::ctx.drain_pending_inbox
    decides it. No separate requirement remains for the contrast wording.
- master_id: SG-HARN-EXECUTION-188
  unit: 1
  text: No requirement, option or error path shall fold one metric's events across passes.
  reason: The unit enumerates the places that must keep the no-cross-pass-fold invariant, a requirement,
    an option and an error path. SG-HARN-EXECUTION-188 states the invariant itself for one metric's events,
    and no record lists those three places as separate behavior.
  ruling: Registry commit 7be1fd0f kept the invariant in SG-HARN-EXECUTION-188; case harness_pass_plan_test::pass.events_one_pass
    decides it. The enumeration of places adds no second behavior.
- master_id: SG-HARN-EXECUTION-189
  unit: 1
  text: When one metric carries more events than the limit, the planner shall run oversubscribed under
    the kernel's rotation, and the metric's column
  reason: The unit restates SG-HARN-EXECUTION-189 with the kernel rotation mechanism that implements an
    oversubscribed pass. The record keeps the lasting oversubscribed pass and running ratio, and the rotation
    detail names the kernel method rather than a second behavior.
  ruling: Registry commit 7be1fd0f kept the oversubscribed plan in SG-HARN-EXECUTION-189; case harness_pass_plan_test::pass.oversubscribed
    decides it. The kernel rotation stands disclosed as the running ratio.
- master_id: SG-HARN-EXECUTION-190
  unit: 0
  text: The counters library shall publish, beside the catalog facts it already publishes, the number
    of programmable counters one context can hold at open time on an event source it can answer for, for
    each vendor and per device, as the research D-01 table gives.
  reason: The unit states the publication context, the research D-01 table that supplies the figures,
    and the per-vendor form. SG-HARN-EXECUTION-190 states the lasting published count for each device,
    and the catalog-fact placement and the D-01 table were design inputs, not separate behavior.
  ruling: Registry commit 7be1fd0f kept the published programmable counter count in SG-HARN-EXECUTION-190;
    case rdct_product_cases::product.counters.programmable_fact decides it.
- master_id: SG-HARN-EXECUTION-197
  unit: 3
  text: report output or an allocation of pass state (D-10).
  reason: The fragment lists report output and pass-state allocation as planner work. SG-HARN-EXECUTION-197
    states the lasting rule, that planner work stays out of every timed window, and the list adds no second
    behavior.
  ruling: Registry commit 7be1fd0f kept the planner-work exclusion in SG-HARN-EXECUTION-197; case harness_pass_collect_test::pass.window_span
    decides it.
- master_id: SG-HARN-EXECUTION-207
  unit: 1
  text: '`printContextDisclosure` shall stay byte-identical, because the placement feature edits it on
    its own lane.'
  reason: The unit states the byte-identity rule and a lane-coordination reason. SG-HARN-EXECUTION-207
    states the lasting rule, that one printer prints the disclosure with identical bytes, and the placement
    lane note is a process rationale, not a second behavior.
  ruling: Registry commit 7be1fd0f kept the single printer in SG-HARN-EXECUTION-207; case rdct_product_cases::product.disclosure.printer
    decides it.
- master_id: SG-HARN-EXECUTION-209
  unit: 2
  text: On a host with no published limit `auto` and a forced `passes` shall name `multiplex` (D-11, Q1,
    2026-10-20).
  reason: The unit states the disclosure name for the no-limit host. SG-HARN-EXECUTION-205 states the
    lasting multiplex name on the disclosure line, and SG-HARN-EXECUTION-209.1 states the no-limit plan
    selection; the citation numbers are provenance. The behavior stands across the two records.
  ruling: Registry commit 7be1fd0f kept the multiplex name in SG-HARN-EXECUTION-205 and the no-limit plan
    in SG-HARN-EXECUTION-209.1; cases harness_pass_report_test::passreport.multiplex_shape and harness_pass_collect_test::pass.no_limit_host
    decide both.
- master_id: SG-HARN-EXECUTION-209
  unit: 4
  text: '`multiplex` shall keep the single oversize plan that master performs today.'
  reason: "The unit restates the multiplex method's single oversize plan of SG-HARN-EXECUTION-209.3, and the master reference names the behavior the record keeps. The restatement leaves nothing beyond the single oversize plan of SG-HARN-EXECUTION-209.3."
  ruling: Registry commit 7be1fd0f kept the single oversize plan in SG-HARN-EXECUTION-209.3; case harness_pass_collect_test::pass.multiplex_single_plan
    decides it.
- master_id: SG-HARN-EXECUTION-212
  unit: 0
  text: The main page shall carry a section "Multi-pass collection" of at most `SECTION_LINE_CAP` lines,
    with one purpose sentence, one marked snippet and one result sentence.
  reason: 'The unit is a one-time 055 page deliverable: a Multi-pass collection section with a purpose
    sentence, a snippet and a result sentence. The section shape stands in SG-DOC-MAINPAGE-010, the marked-region
    copy stands in SG-DOC-MAINPAGE-031, and no EARS record states a one-time page section.'
  ruling: Registry commit 7be1fd0f kept the section shape in SG-DOC-MAINPAGE-010 and the marked blocks
    in SG-DOC-MAINPAGE-031; cases foundation_docs::mainpage.section_shape and foundation_docs::mainpage.marked_blocks
    decide both.
- master_id: SG-HARN-EXECUTION-212
  unit: 1
  text: The snippet shall come from a new owner file under `example/docs/` that CI builds through its
    `docs_` target and runs through its own `run_docs_` target and the run gate.
  reason: 'The unit is a one-time 055 example deliverable: a snippet from a new owner file under example/docs,
    built by a docs_ target and run through run_docs_ and the run gate. The lasting entry-point and run-target
    rule stands in SG-HARN-EXECUTION-114, and the marked-region rule stands in SG-DOC-MAINPAGE-031.'
  ruling: Registry commit 7be1fd0f kept the docs example entry in SG-HARN-EXECUTION-114 and the marked
    blocks in SG-DOC-MAINPAGE-031; cases rdct_product_cases::product.example.run_entry and foundation_docs::mainpage.marked_blocks
    decide both.
- master_id: SG-HARN-EXECUTION-213
  unit: 0
  text: 'The quick-reference table shall carry a row for each public name a benchmark author looks up:
    the `metricMethod` handle selector and the `Object::programmableCounters` limit fact, and the option
    table'
  reason: The unit is a one-time 055 reference-table edit for the two new public names. The lasting name-table
    rule stands in SG-DOC-MAINPAGE-018, and no EARS record states one row per new name.
  ruling: Registry commit 7be1fd0f kept the harness name table in SG-DOC-MAINPAGE-018; case foundation_docs::mainpage.api_table_surface
    decides it.
- master_id: SG-HARN-EXECUTION-213
  unit: 1
  text: The quick-reference table shall carry the `--metric-method` row, so the drift gate's option check
    passes.
  reason: The unit is a one-time 055 option-table edit for the metric method option. The lasting rule
    that the option table lists every command-line option stands in SG-DOC-MAINPAGE-019, and the drift
    check that reads the table runs in the same gate.
  ruling: Registry commit 7be1fd0f kept the option table in SG-DOC-MAINPAGE-019; case foundation_docs::mainpage.option_table_rows
    decides it.
- master_id: SG-HARN-EXECUTION-214
  unit: 0
  text: 'The detail a reader needs beyond the page shall live in `docs/pages/harness.md`: the split rule,
    the merge rule, the spread formula and the fallback of D-11.'
  reason: 'The unit is a one-time 055 detail-page deliverable: the split rule, the merge rule, the spread
    formula and the fallback in docs/pages/harness.md. The behavior records SG-HARN-EXECUTION-186, SG-HARN-EXECUTION-199,
    SG-HARN-EXECUTION-202 and SG-HARN-EXECUTION-209.1 state the rules, and SG-DOC-MAINPAGE-045 states
    the lasting section duty.'
  ruling: Registry commit 7be1fd0f kept the pass behavior in SG-HARN-EXECUTION-186 and SG-HARN-EXECUTION-202
    and the section duty in SG-DOC-MAINPAGE-045; case foundation_docs::mainpage.feature_sections_documented
    decides the section duty.
- master_id: SG-HARN-EXECUTION-215
  unit: 0
  text: The page's added lines shall move `PAGE_LINE_CAP` through a recorded raise that states the measured
    figure, on the precedent the file's own comments record, and the drift gate
  reason: The unit is the one-time 055 page-cap raise with its measured figure. SG-HARN-EXECUTION-169
    states the lasting measured page cap and SG-HARN-EXECUTION-125 states the cap rule, so the raise is
    a one-time bookkeeping step.
  ruling: Registry commit 7be1fd0f kept the measured cap in SG-HARN-EXECUTION-169; case rdct_product_cases::product.drift.sections
    decides it.
- master_id: SG-HARN-EXECUTION-216
  unit: 1
  text: It shall raise the counters archive `SOVERSION` from its master value by one when it changes the
    counters exported layout (the limit fact and the fake provider parameter are such changes), and the
    harness `SOVERSION` by one when it changes the harness exported layout (the handle selector and any
    exported disclosure field are such changes).
  reason: The unit states the one-time 055 SOVERSION raise with its per-feature list. SG-CNT-METRICS-037
    states the lasting rule, to keep both SOVERSION numbers unless an exported layout changes and to name
    the layout that moves, and SG-HARN-EXECUTION-328 states the public-call version rule. The limit fact,
    fake parameter, handle selector and disclosure field are the changes this feature lists.
  ruling: Registry commit 7be1fd0f kept the exported-layout rule in SG-CNT-METRICS-037 and the public-call
    rule in SG-HARN-EXECUTION-328; cases rdct_migrated_cases::migrated.version.soversion_both and rdct_product_cases::product.version.soversion_move
    decide both.
- master_id: SG-HARN-EXECUTION-217
  unit: 0
  text: New code shall hold 100% line and 100% branch coverage with no new exclusion marker
  reason: "The unit states the 055 coverage demand for new code. SG-CNT-COLLECTION-137 states the lasting gate for a counters collection change below 100 percent line, branch, or contract coverage, and SG-HARN-EXECUTION-695 states the no-marker rule under source/harness/. The 055 coverage demand leaves nothing beyond SG-CNT-COLLECTION-137 and SG-HARN-EXECUTION-695."
  ruling: Registry commit 7be1fd0f kept the 100 percent gate in SG-CNT-COLLECTION-137 and the no-marker
    rule in SG-HARN-EXECUTION-695; cases rdct_migrated_cases::migrated.coverage.touched_scope and rdct_migrated_cases::migrated.exec.marker_absent
    decide both.
- master_id: SG-HARN-EXECUTION-217
  unit: 3
  text: A remaining gap shall stop the work and be reported with `gcov -b` evidence.
  reason: 'The unit is a 055 process rule: a remaining coverage gap stops the work and is reported with
    gcov -b evidence. SG-CNT-COLLECTION-137 states the lasting below-100-percent gate, and SG-HARN-EXECUTION-656
    states the waiver evidence rule; no record states a stop-the-work rule.'
  ruling: Registry commit 7be1fd0f kept the coverage gate in SG-CNT-COLLECTION-137 and the waiver evidence
    in SG-HARN-EXECUTION-656; cases rdct_migrated_cases::migrated.coverage.touched_scope and rdct_migrated_cases::migrated.coverage.waiver_gcov
    decide both.
- master_id: SG-HARN-EXECUTION-218
  unit: 1
  text: merge, disclosure and warning branch shall run in a unit test on the fake provider with a set
    limit.
  reason: 'The unit is a 055 test-coverage demand: the merge, disclosure and warning branches run in a
    unit test on the fake provider with a set limit. SG-HARN-EXECUTION-191.1 states the fake provider
    carries the limit into the split, merge and disclosure paths, and SG-HARN-EXECUTION-203 states the
    spread warning; no record states a unit test list.'
  ruling: Registry commit 7be1fd0f kept the fake limit parameter in SG-HARN-EXECUTION-191.1 and the warning
    in SG-HARN-EXECUTION-203; cases rdct_product_cases::product.tests.fake_limit and harness_pass_report_test::passreport.spread_warning
    decide both.
- master_id: SG-HARN-EXECUTION-220
  unit: 0
  text: A script on the reference host shall collect one metric set that needs passes
  reason: 'The unit is a one-time reference-host measurement: a script collects one metric set that needs
    passes. The lasting pass behavior stands in SG-HARN-EXECUTION-186 and SG-HARN-EXECUTION-209, and no
    record pins a host script reading.'
  ruling: Registry commit 7be1fd0f kept the partition in SG-HARN-EXECUTION-186 and the method rule in
    SG-HARN-EXECUTION-209; cases harness_pass_plan_test::pass.split_table and harness_pass_collect_test::pass.auto_one_pass
    decide both.
- master_id: SG-HARN-EXECUTION-220
  unit: 3
  text: no CI job shall depend on its host.
  reason: 'The unit is a 055 CI rule: no CI job may depend on the reference host. SG-HARN-EXECUTION-492
    states the lasting test rule, with no sleep, no clock read and no made-up cpu, and the fake-provider
    records keep the suite host-free; no record states a per-job host rule.'
  ruling: Registry commit 7be1fd0f kept the host-free test rule in SG-HARN-EXECUTION-492; case rdct_product_cases::product.tests.no_sleep_clock_execution
    decides it.
- master_id: SG-HARN-EXECUTION-222
  unit: 0
  text: The coverage preset shall keep `-fprofile-update=atomic` and stay without `-D_GLIBCXX_ASSERTIONS`
  reason: 'The unit is a 055 build-preset fact: the coverage preset keeps -fprofile-update=atomic and
    stays without -D_GLIBCXX_ASSERTIONS. CMakePresets.json holds the two values and states the no-assertions
    reason, and no EARS record states a preset flag pair.'
  ruling: Commit d3f64023 set the atomic profile update; CMakePresets.json:111-118 holds the coverage
    flags and the no-assertions reason, and no requirement record pins the pair.
- master_id: SG-HARN-EXECUTION-222
  unit: 1
  text: the suite shall keep passing under `ctest -j 2`.
  reason: 'The unit is a one-time 055 acceptance reading: the suite keeps passing under ctest -j 2. The
    lasting concurrency rule stands in the registered suite and the CI jobs, and no record pins a parallel
    level.'
  ruling: Commit 7be1fd0f registered the suite; the ci-rocky preset runs ctest, and no requirement record
    pins the parallel level.
- master_id: SG-HARN-EXECUTION-223
  unit: 2
  text: The schema file shall read them and refuse a document whose `spreadWarning` disagrees with the
    spread beside it, and a round-trip test
  reason: The unit asks the schema and loader to refuse a spreadWarning that disagrees with the spread
    beside it. SG-HARN-EXECUTION-503 states the lasting spreadWarning rule, which keeps its present check,
    text and place ahead of the pass pair checks, and SG-HARN-EXECUTION-223 states the loader cross-checks.
    The disagreement case stands in the present spread check.
  ruling: Registry commit 7be1fd0f kept the spreadWarning check in SG-HARN-EXECUTION-503 and the loader
    cross-checks in SG-HARN-EXECUTION-223; case harness_pass_report_test::passreport.spread_warning decides
    the warning and case harness_json_report_test::json.pass_disclosure_round_trip decides the cross-checks.
- master_id: SG-HARN-EXECUTION-223
  unit: 3
  text: The schema file shall cover one pass, two passes, a spread above the warning limit and `multiplex`,
    with an error path for each field.
  reason: 'The unit lists the schema test matrix: one pass, two passes, a spread above the warning limit,
    multiplex, and an error path per field. SG-HARN-EXECUTION-504 states the loaded forms, SG-HARN-EXECUTION-223.1
    states the schema fields, and SG-HARN-EXECUTION-501 states the single error path; the matrix names
    test cases, not a second behavior.'
  ruling: Registry commit 7be1fd0f kept the loaded forms in SG-HARN-EXECUTION-504, the schema fields in
    SG-HARN-EXECUTION-223.1, and the error path in SG-HARN-EXECUTION-501; cases harness_json_load_test::json.pass_forms_load,
    rdct_product_cases::product.tests.pass_schema and harness_json_load_test::json.pair_refusal_path decide
    them.
- master_id: SG-HUNT-CORE-149
  unit: 0
  text: The report schema shall stay at minor `1.6`
  reason: The plan fixed schema minor 1.6 for the node feature at that time. The registry later restated
    the schema version rule, and SG-HUNT-CORE-222 keeps the current minor as kSchemaVersion.
  ruling: Registry commit 7be1fd0f keeps the schema stamp in SG-HUNT-CORE-222; case harness_json_schema_test::json.schema_stamp
    decides the current minor.
- master_id: SG-HUNT-CORE-173
  unit: 2
  text: the `precheck` object's `x-order` shall stay unchanged (D-3).
  reason: The plan guarded the precheck object against reordering during the node change. The current
    schema fixes the top-level key order in SG-HUNT-CORE-097, and the precheck object keys are unchanged,
    so no separate record states a one-time guard.
  ruling: Registry commit 7be1fd0f keeps the top-level key order in SG-HUNT-CORE-097; case harness_json_schema_test::json.key_order
    decides it.
- master_id: SG-HARN-TOPOLOGY-018
  unit: 1
  text: A preset whose place count stands below the context count of the run shall exit with status 2
    before any context starts, with no context run and no partial result printed (D-5).
  reason: The record SG-HARN-TOPOLOGY-018 exits with status 2 before any context starts when a preset
    cannot fill the context count, so the run starts no context and prints no partial result; the clause
    restates that consequence.
  ruling: The pre-start refusal is decided by case harness_cli_placement_test::topology.fit_refusal; the
    master adds no separate behavior.
- master_id: SG-HARN-TOPOLOGY-024
  unit: 1
  text: The topology line and the disclosure shall add no sampling action to any run, the separation feature
    020 the requirement states.
  reason: The record SG-HARN-TOPOLOGY-024 states that the topology line and the disclosure add no sampling
    action to any run; the trailing phrase names feature 020 as the source of that separation, a cross-reference
    with no extra norm.
  ruling: Case time_source_gate::topology.no_sampling decides the no-sampling separation, scanning the
    topology and report sources for a clock read and a sampling start; the feature 020 pointer adds no
    requirement.
- master_id: SG-HARN-TOPOLOGY-047
  unit: 6
  text: The row shall carry no environment source, the shape `--compare-rules` keeps.
  reason: The record SG-HARN-TOPOLOGY-047 states that the `--group-layout` row carries no environment source;
    the --compare-rules shape is an existing option cited as the model, not a further rule for this row.
  ruling: Case harness_group_cli_test::topology.group_option decides the no-environment-source row; the
    comparison shape adds no separate obligation.
- master_id: SG-HARN-TOPOLOGY-059
  unit: 1
  text: 'No round shall carry no round the standing shape did not carry in some form: the two standing
    rendezvous points split by group, they do not multiply (R-1).'
  reason: The record SG-HARN-TOPOLOGY-059 states that no round spans two groups and that the two rendezvous
    points split by group rather than multiply; the master's 'in some form' and repeated 'no round' are
    phrasing of that same rule.
  ruling: Case harness_group_run_test::topology.group_rounds decides that the two rendezvous
    points split by group. The case adds no rule that multiplies rendezvous points; the phrasing
    adds no further norm.
- master_id: SG-HARN-TOPOLOGY-062
  unit: 1
  text: A run whose partition holds more than one group shall run context 0's fixture teardown after every
    body of the attempt has settled, on context 0's own thread (D-7).
  reason: The record SG-HARN-TOPOLOGY-062 runs context 0's fixture teardown after every body settles;
    that teardown is context 0's own action on its thread, so the added thread phrase restates the actor.
  ruling: Case harness_group_run_test::groups.setup_failure decides the context 0 teardown ordering; the
    thread phrase adds no separate rule.
- master_id: SG-HARN-REPORTING-103
  unit: 3
  text: a written aggregate suffix on either shall read that single value (D-21).
  reason: 'The unit is a clause-split artifact: the master sentence reads ''a rule that writes none shall
    read that single value'', and the record SG-HARN-REPORTING-103 gives one value per benchmark with
    no aggregate, which states that single-value read.'
  ruling: Case harness_compare_test::compare.percentile_no_aggregate decides the one-value read and the
    rejected suffix; the split text adds no separate norm.
- master_id: SG-HARN-TOPOLOGY-062
  unit: 0
  text: A run whose partition holds more than one group shall publish context 0's fixture setup outcome
    to every body before any body's measured work through a route that carries no round across groups,
    and
  reason: 'The clause splits across two records: SG-HARN-TOPOLOGY-062 publishes context 0''s fixture setup
    before measured work for a multi-group partition, and SG-HARN-TOPOLOGY-059 states that no round spans
    two groups and the rendezvous points split by group.'
  ruling: Cases harness_group_run_test::groups.setup_failure and harness_group_run_test::topology.group_rounds
    decide the setup publication and the no-round route together.
- master_id: SG-VND-HDRHISTOGRAM-022
  unit: 1
  text: within the ingestion scope the zlib search shall resolve to the vendored pinned zlib (the concrete
    hint mechanism, such as a `ZLIB_ROOT` or the `ZLIB_INCLUDE_DIR`/`ZLIB_LIBRARY` cache variables, is
    recorded in the plan), a system zlib present in any prefix
  reason: The unit restates the vendored zlib resolve rule and records the plan hint mechanism, such as
    ZLIB_ROOT or the ZLIB cache variables, as a one-time build instruction. SG-VND-HDRHISTOGRAM-022 states
    the lasting rule that no host zlib is resolved.
  ruling: "Registry commit 7be1fd0f kept the host-exclusion rule in SG-VND-HDRHISTOGRAM-022; case vendored_cases::vendored.hdrhistogram.system.2 decides it for unit 1. The hint mechanism adds no second behavior."
- master_id: SG-VND-HDRHISTOGRAM-022
  unit: 4
  text: within the ingestion scope the zlib search shall build the vendored zlib ahead of HdrHistogram_c's
    configuration.
  reason: The unit states the build order, that the zlib search builds the vendored zlib ahead of HdrHistogram_c
    configuration. SG-VND-HDRHISTOGRAM-022 states the lasting rule that only the vendored pinned zlib
    is linked, and build order names the mechanism.
  ruling: "Registry commit 7be1fd0f kept the vendored-only resolve rule in SG-VND-HDRHISTOGRAM-022; case vendored_cases::vendored.hdrhistogram.system.2 decides it for unit 4. The ordering detail adds no second behavior."
- master_id: SG-VND-QUILL-008
  unit: 3
  text: 'Inspecting the shipped archive yields nothing: a test executable shall link the speedgun-ng library
    and quill, drive a real speedgun-ng counter to a real value'
  reason: The unit describes the interoperation test and its empty-archive observation. SG-VND-QUILL-009
    states the lasting test that obtains a counter value, logs it through quill and asserts the value,
    and SG-VND-QUILL-023 states that the installed shared object exports zero quill symbols.
  ruling: Registry commit 7be1fd0f kept the interoperation test in SG-VND-QUILL-009 and the zero-symbol
    rule in SG-VND-QUILL-023; cases vendored_cases::vendored.quill.interop and vendored_cases::vendored.quill.shared_symbols
    decide both.
- master_id: SG-VND-QUILL-012
  unit: 0
  text: Per the Clarifications (2026-09-30), the ingestion shall mark quill's include directory as a system
    include directory, which is the mechanism all four compiled prior imports already use for their vendored
    library.
  reason: The unit restates SG-VND-QUILL-012 and adds the Clarifications citation and the four prior imports
    as provenance. The lasting system-include rule stands in SG-VND-QUILL-012.
  ruling: Registry commit 7be1fd0f kept the system-include rule in SG-VND-QUILL-012; case vendored_cases::vendored.quill.system_include
    decides it. The citation and the prior-import count add no second behavior.
- master_id: SG-VND-QUILL-014
  unit: 1
  text: 'Both are independent switches guarding two separate install paths, and both shall be off: the
    install path produces a pkg-config file, package config files, the full vendored header tree, an export
    set, a packaging-generator configuration, and four cache variables naming its install directories,
    and the example path installs example binaries through its own unguarded rules.'
  reason: The unit states the two quill switches and enumerates what each install path produces as rationale.
    SG-VND-QUILL-014 states the lasting rule that both switches are off and neither install path reaches
    CMAKE_INSTALL_PREFIX or the exported target set.
  ruling: "Registry commit 7be1fd0f kept the switch-off rule in SG-VND-QUILL-014 for unit 1; case vendored_cases::vendored.quill.install_switches decides it for unit 1. The install-path inventory adds no second behavior."
- master_id: SG-VND-QUILL-014
  unit: 4
  text: no packaging-generator configuration file
  reason: The fragment names the packaging-generator configuration file, one item in the install-path
    list of unit 1. SG-VND-QUILL-014 states the lasting switch-off rule for both install and example paths.
  ruling: "Registry commit 7be1fd0f kept the switch-off rule in SG-VND-QUILL-014 for unit 4; case vendored_cases::vendored.quill.install_switches decides it for unit 4. The list item adds no second behavior."
- master_id: SG-VND-QUILL-016
  unit: 0
  text: Because upstream's declared minimum build-system version predates the policy that governs whether
    a switch declaration clears pre-set normal variables, the ingestion shall pin that policy explicitly
    to the new behavior before consuming the vendored tree.
  reason: The unit restates SG-VND-QUILL-016 and explains that the upstream minimum build-system version
    predates the switch-declaration policy for pre-set normal variables. The lasting pin rule stands in
    SG-VND-QUILL-016.
  ruling: Registry commit 7be1fd0f kept the policy pin in SG-VND-QUILL-016; case vendored_cases::vendored.quill.gate.3
    decides it. The upstream minimum and the normal-variable explanation add no second behavior.
- master_id: SG-VND-QUILL-021
  unit: 3
  text: The platform threading library that upstream's build requires unconditionally and propagates to
    consumers shall name any platform threading entry the merge introduces
  reason: "The master sentence's second shall-clause has a splitter artifact in unit 3: it joins the
    library subject to 'name any platform threading entry the merge introduces'. The real lasting
    obligation is SG-VND-QUILL-021's installed dependency rule, decided by case
    vendored_cases::vendored.quill.install_zero."
  ruling: "Case vendored_cases::vendored.quill.install_zero decides that the installed runtime dependency
    list names no quill-owned object; split unit 3's joined wording adds no behavior beyond that rule
    kept in SG-VND-QUILL-021."
- master_id: SG-VND-QUILL-021
  unit: 4
  text: The platform threading library that upstream's build requires unconditionally and propagates to
    consumers shall be recorded as a platform property and not as a leak.
  reason: "Unit 4 is the separate classification clause 'recorded as a platform property and not as a
    leak', not a second runtime requirement. SG-VND-QUILL-021 keeps the lasting dependency rule that
    case vendored_cases::vendored.quill.install_zero decides."
  ruling: "The installed-library check in case vendored_cases::vendored.quill.install_zero decides the
    lasting rule in SG-VND-QUILL-021; the platform-property label in unit 4 is bookkeeping and superseded."
- master_id: SG-HARN-EXECUTION-233
  unit: 0
  text: The parse shall live in `source/harness/detail/`
  reason: The parse moved from `source/harness/detail/` into `source/harness/cli.cpp`, and the detail
    directory now holds the option table header alone. The placement sentence named a plan-era file split,
    not a behavior the product keeps.
  ruling: The surviving parse behavior is stated by SG-HARN-EXECUTION-229 and SG-HARN-EXECUTION-234, decided
    by case harness_cli_sources_test::cli.unknown_name.
- master_id: SG-HARN-EXECUTION-237
  unit: 0
  text: The `std::exit(2)` of the expansion's preset-name refusal at `source/harness/family.cpp:382` shall
    stay as `master` has it (PC-2).
  reason: The preservation sentence pins one `std::exit(2)` call to `source/harness/family.cpp:382`. That
    call still stands, but a source line number is a plan-era construction note, and the lasting clause
    is the refusal behavior.
  ruling: The family preset refusal prints one line and answers status 2, stated by SG-HARN-TOPOLOGY-016.1
    and decided by case harness_cli_placement_test::topology.option_refusal.
- master_id: SG-HARN-EXECUTION-283
  unit: 0
  text: The line `const auto result = runner.run(*entry);` shall stand in the run loop, and the entry-point
    shape gate
  reason: The sentence pins the call line `const auto result = runner.run(*entry);` and the green entry-point
    shape gate. The line stands in source/harness/cli.cpp today, and the gate test/cli_shape.sh runs in
    CI; a source line is a construction note, not a product behavior.
  ruling: The entry-point shape gate is the cli_shape CTest entry, and the loop allocation rule is stated
    by SG-HARN-EXECUTION-175 with case harness_capture_test::registration.timed_loop_alloc.
- master_id: SG-HARN-EXECUTION-283
  unit: 1
  text: The line `const auto result = runner.run(*entry);` shall stay green with one interrupt-flag reading
    inside that loop (D-18, PC-3).
  reason: The sentence pins one interrupt-flag reading inside the benchmark run loop to a named source
    line. The reading stands and test/cli_shape.sh counts it once per pass, but the clause is a source-shape
    instruction for the 028 lane, and no product record states a call line.
  ruling: The cli_shape CTest entry counts one interruptFlag read per pass; the interrupt status rules
    are stated by SG-HARN-EXECUTION-032 and SG-HARN-EXECUTION-032.1.
- master_id: SG-HARN-EXECUTION-289
  unit: 0
  text: The main-page section `The command line` shall carry the new sources, the new options and the
    disclosure, and
  reason: 'The section content sentence was a 028 lane edit: it asked the `The command line` section to
    gain the new sources, options and disclosure. The page now carries them, and the lasting size rule
    is the 25-line drift section cap.'
  ruling: The drift gate holds that section at 25 lines under SG-HARN-EXECUTION-169, decided by case rdct_product_cases::product.drift.sections.
- master_id: SG-HARN-EXECUTION-294
  unit: 0
  text: '`PAGE_LINE_CAP` shall rise to the measured page length through a recorded decision in the gate''s
    own comment (PC-5).'
  reason: The sentence asks `PAGE_LINE_CAP` to rise to the measured page length through a comment in the
    drift gate. That cap move was a one-time 028 edit; the drift gate now holds the measured page cap,
    and a comment cannot be a product behavior.
  ruling: The drift gate keeps PAGE_LINE_CAP at its measured value under SG-HARN-EXECUTION-125, decided
    by case rdct_product_cases::product.drift.sections.
- master_id: SG-HARN-EXECUTION-295
  unit: 0
  text: The shell region `options` of `example/docs/command_line.sh` shall gain the command lines a reader
    types for the new options, and the snippet-compile check
  reason: The sentence asks the `options` shell region to gain the command lines for the new options and
    the snippet-compile check to stay clean. That page edit landed with the example; the lasting rule
    is that the example runs through the docs targets.
  ruling: The example runs through SG-HARN-EXECUTION-114, decided by case rdct_product_cases::product.example.run_entry.
- master_id: SG-HARN-EXECUTION-295
  unit: 1
  text: The shell region `options` of `example/docs/command_line.sh` shall stay clean.
  reason: This fragment repeats the clean-snippet half of the sentence above it. The shell region is read
    by the docs example run, so the fragment adds no separate demand.
  ruling: The snippet compile check is the docs example run under case rdct_product_cases::product.example.run_entry,
    stated by SG-HARN-EXECUTION-114.
- master_id: SG-HARN-EXECUTION-296
  unit: 0
  text: No new capability section title shall join `SECTIONS`, and the section
  reason: The sentence forbids a new capability section title from joining SECTIONS and asks the section
    to keep its marked block and source file. It was a 028 scope guard on one edit; the drift block registration
    is the lasting rule.
  ruling: The page block and its recorded source file are registered in the drift gate under SG-HARN-EXECUTION-551.1,
    decided by case example_drift_fixtures::drift.names_file_region_lines.
- master_id: SG-HARN-EXECUTION-296
  unit: 1
  text: No new capability section title shall keep its marked block and its recorded source file (PC-5).
  reason: This fragment repeats the marked-block half of the sentence above it. The block registration
    carries that demand, so the fragment adds no separate rule.
  ruling: The marked page block and its source file stand under SG-HARN-EXECUTION-551.1, decided by case
    example_drift_fixtures::drift.names_file_region_lines.
- master_id: SG-HARN-EXECUTION-298
  unit: 1
  text: The option-row check of `tools/docs/example_drift.py` shall show that the check can fail (PC-5).
  reason: The liveness sentence asks the option-row check to show that it can fail. The move case plants
    a row that leaves the moved table and reads only the row that remains, which is that liveness evidence;
    a test-method sentence adds no product behavior.
  ruling: Case rdct_product_cases::product.drift.option_row_move shows the moved-row failure under SG-HARN-EXECUTION-298.
- master_id: SG-HARN-EXECUTION-299
  unit: 2
  text: 'The oracle of the ABI check of hard rule 12 is one diff run from the checkout against `origin/master`:
    `git diff --name-only origin/master -- include/speedgun-ng` prints no path, and the harness `SOVERSION`
    shall stay at the value `master` carries while it prints nothing'
  reason: The oracle sentence records one diff command from the 028 checkout against origin/master and
    the SOVERSION of that head. It is a one-time ABI evidence step for the lane, not a standing product
    rule.
  ruling: The lasting version rule is the next-free-minor rule in SG-HARN-EXECUTION-328, decided by case
    rdct_product_cases::product.version.soversion_move.
- master_id: SG-HARN-EXECUTION-303
  unit: 1
  text: no waiver row and no partial row, and the coverage filter for brace lines
  reason: The sentence asks every line and branch of the new 028 code to be covered with no exclusion
    marker, no waiver row and no partial row, and keeps the brace-line filter as master had it. That was
    a lane coverage demand for the new lines; the coverage gate now holds the standing exclusion and keep-set
    rules.
  ruling: SG-HARN-EXECUTION-695 forbids a coverage-exclusion marker under source/harness and case migrated.exec.marker_absent
    decides it; SG-HARN-EXECUTION-651 rejects an unmatched keep-set row.
- master_id: SG-HARN-EXECUTION-303
  unit: 2
  text: Every line and branch of the new code shall stay as `master` has it.
  reason: The sentence asks every line and branch of the new code to stay as master had it. That is a
    one-time comparison at the 028 head, and the lasting coverage and exclusion rules stand in the store.
  ruling: Case migrated.exec.marker_absent decides SG-HARN-EXECUTION-695 at the current head, and no lane-local
    branch comparison remains.
- master_id: SG-HARN-EXECUTION-306
  unit: 0
  text: The time-source gate, the loop-shape gate and the entry-point shape gate shall stay green
  reason: The sentence asks the time-source, loop-shape and entry-point shape gates to stay green and
    no per-iteration path to change. Staying green is a build result, and the gates themselves are the
    lasting rule.
  ruling: The loop-shape gate is SG-HARN-EXECUTION-058.2, decided by case rdct_product_cases::product.gate.loop_shape_detects;
    the time-source and entry-point gates are the standing scripts.
- master_id: SG-HARN-EXECUTION-306
  unit: 1
  text: no per-iteration path
  reason: This fragment repeats the no-change half of the sentence above it and names no behavior of its
    own; the loop-shape gate carries the per-iteration rule.
  ruling: The per-iteration rule is SG-HARN-EXECUTION-058.2, decided by case rdct_product_cases::product.gate.loop_shape_detects.
- master_id: SG-HARN-EXECUTION-306
  unit: 2
  text: The time-source gate, the loop-shape gate and the entry-point shape gate shall change.
  reason: The sentence asks the three gates to change, which is a 028 lane edit instruction. The lasting
    gate rules are the loop-shape detector and the time-source script.
  ruling: The loop-shape detector stands in SG-HARN-EXECUTION-058.2 with case rdct_product_cases::product.gate.loop_shape_detects;
    the gate change itself left no record.
- master_id: SG-HARN-EXECUTION-309
  unit: 0
  text: The report schema shall take the next free schema minor, 1.3 under the planned merge order, and
    the writer
  reason: The sentence fixes the report schema minor to 1.3 under a planned merge order and asks the writer
    to stamp it. The 1.3 number was a lane-time merge assumption; the lasting rule is the next free minor.
  ruling: SG-HARN-EXECUTION-420 moves the schema to the next free version above the base, decided by case
    harness_topdown_report_test::tdreport.thewrittentreepassestheschemawiththekeyafterhunt.
- master_id: SG-HARN-TOPOLOGY-035
  unit: 1
  text: Every time and counter value on the new paths shall stay green.
  reason: 'Split artifact: the sentence joins the time-source-gate predicate to the counter subject, and
    the fragment "Every time and counter value on the new paths shall stay green" states no product behavior
    on its own.'
  ruling: The gate-green claim stands in SG-HARN-EXECUTION-174, decided by case rdct_product_cases::product.source.harness_time_source;
    the registry reading at commit 7be1fd0f carries it.
- master_id: SG-HARN-EXECUTION-321
  unit: 3
  text: no clock and no sleep (roadmap criterion 12.7-6
  reason: 'Split fragment: the sentence is the tail of the roadmap parenthetical after the CI round-trip
    clause, and the no-clock and no-sleep rule stands as a test constraint rather than as part of the
    round-trip sentence.'
  ruling: SG-HARN-EXECUTION-321 states the round trip, and SG-HARN-EXECUTION-174 states the time-source
    rule; case rdct_product_cases::product.source.harness_time_source decides the no-clock scan and case
    harness_hunt_cli_test::cli.emit_set_round_trip decides the round trip.
- master_id: SG-HARN-EXECUTION-376
  unit: 4
  text: the node shall stand absent (PC-5).
  reason: 'Split artifact: the splitter attached the node subject to the negative clause "no key shall
    stand absent" and printed the opposite claim; the hunt node rule is that no key stands absent.'
  ruling: SG-HARN-EXECUTION-376 states every key present with null where unmeasured; case harness_hunt_cli_test::cli.hunt_rank_fields
    decides it.
- master_id: SG-HARN-EXECUTION-476
  unit: 3
  text: no CI change and no gate-configuration change.
  reason: 'Change-scope restriction: the fragment bounds one lane''s edits to CI and gate configuration,
    and states no product behavior of its own.'
  ruling: The standing gate rules it protected stand in SG-HARN-COMPARISON-015 for the coverage gate;
    case rdct_product_cases::product.coverage.no_exclusions decides that record.
- master_id: SG-HARN-EXECUTION-489
  unit: 0
  text: The change shall NOT touch `.github/workflows/`, `cmake/`, `tools/ci/`, or `tools/dbc/`
  reason: 'Change-scope restriction: the sentence forbids one lane from touching four build-tool directories,
    and the 055 lane did not edit them.'
  ruling: The gate scripts it protected stand as product requirements in SG-RDCT-REQ-011 and SG-RDCT-REQ-014;
    the 055 lane kept its edits under datamodel/ and specs/, so no standing record follows.
- master_id: SG-HARN-EXECUTION-489
  unit: 1
  text: The change shall NOT alter any gate, and
  reason: 'Change-scope restriction: the fragment forbids altering any gate during one lane, and adds
    no gate behavior to the product store.'
  ruling: The gate rules stand in SG-HARN-COMPARISON-015 and SG-HARN-EXECUTION-516; case rdct_product_cases::product.coverage.no_exclusions
    decides the coverage gate.
- master_id: SG-HARN-EXECUTION-489
  unit: 2
  text: 'The change shall NOT modify any file the open pull request #68 (`reconcile-fix-2026-10-30`) changes.'
  reason: 'One-time coordination rule: it forbids edits to files that pull request #68 changed, and that
    pull request is not a standing product constraint.'
  ruling: 'No record follows: the rule belonged to the 055 lane''s rebase window, and the surviving gate
    rules stand in SG-HARN-COMPARISON-015.'
- master_id: SG-HARN-EXECUTION-490
  unit: 0
  text: The change shall NOT alter the public ABI, the installed headers, or the library versioning.
  reason: 'Change-scope prohibition: the sentence forbids one lane from altering the public ABI, the installed
    headers, or the versioning, and the live ABI rule is stated elsewhere.'
  ruling: SG-HARN-EXECUTION-328 states the harness SOVERSION move on a public ABI change; case rdct_product_cases::product.version.soversion_move
    decides it.
- master_id: SG-HARN-EXECUTION-476
  unit: 4
  text: It shall move no cap, threshold, preset, job, exclusion or allowance.
  reason: 'Change-scope restriction: the sentence forbids one lane from moving a cap, threshold, preset,
    job, exclusion, or allowance, and states no product behavior.'
  ruling: The measured caps it protected stand in SG-HARN-EXECUTION-125; case rdct_product_cases::product.drift.section_cap
    decides the drift section and page caps.
- master_id: SG-HARN-EXECUTION-326
  unit: 3
  text: a README that outgrows `PAGE_LINE_CAP` shall re-measure and record it through a recorded decision
    (P-5, PC-9).
  reason: 'Documentation bookkeeping: the sentence asks a lane whose README outgrows the page cap to re-measure
    and record a decision, and that recording step is lane bookkeeping rather than product behavior.'
  ruling: The measured page cap stands in SG-HARN-EXECUTION-125, and case rdct_product_cases::product.drift.sections
    decides the section and page caps.
- master_id: SG-HARN-EXECUTION-331
  unit: 0
  text: The timing bounds a test asserts shall sit an order of magnitude inside the contamination signal
    the requirement's record fixes.
  reason: 'Test-design instruction: the sentence asks a test''s timing bound to keep a margin inside the
    contamination signal, and no EARS record fixes a test margin. The timing tests read their own windows.'
  ruling: SG-HARN-EXECUTION-466 states the injected time source, and case rdct_product_cases::product.test.injected_time
    decides the window test.
- master_id: SG-HARN-EXECUTION-332
  unit: 0
  text: '`test/source/harness_cli_table_test.cpp` shall keep every option name and value unique as the
    new row joins, its row count and hunt-block bound moving in the row''s own commit (hard rule 10).'
  reason: 'Lane bookkeeping: the sentence adds one option row and asks its row count and hunt-block bound
    to move in the same commit. The lasting uniqueness rule is separate.'
  ruling: SG-HARN-EXECUTION-302 keeps every option name and value unique, and case rdct_product_cases::product.cli.table_unique
    decides it.
- master_id: SG-HARN-EXECUTION-333
  unit: 0
  text: 'The commit series shall follow the constitution template with `Refs: the requirement`, and the
    Zen 5 acceptance record'
  reason: 'Lane process: the sentence asks the commit series to follow the constitution template and to
    record the Zen 5 acceptance. The commit template is process, not product behavior.'
  ruling: SG-HARN-EXECUTION-670 states the acceptance report fields, and case rdct_migrated_cases::migrated.acceptance.report_fields
    decides it.
- master_id: SG-HARN-EXECUTION-333
  unit: 1
  text: The commit series shall stand under `results/` with commands and exit codes in the requirement's
    table shape (D-11).
  reason: 'Lane bookkeeping: the sentence asks the commit series to stand under results/ with commands
    and exit codes. The record fields survive in the acceptance-record rule.'
  ruling: SG-HARN-EXECUTION-648 requires an acceptance record to carry its commands and exit codes, and
    case rdct_migrated_cases::migrated.acceptance.record_fields decides it.
- master_id: SG-HARN-EXECUTION-335
  unit: 2
  text: the record shape, the `idle` preset and the overlap rule rows of that contract shall change none.
  reason: 'Change-scope restriction: the sentence forbids a change to the record shape, the idle preset,
    and the overlap rule rows of the cli-options contract. It states no new behavior.'
  ruling: SG-HARN-REPORTING-175 states the idle preset rule, and case harness_jitter_preset_test::preset.idle_group
    decides it.
- master_id: SG-HARN-EXECUTION-339
  unit: 0
  text: The schema minor shall take `1.6`, the next free value
  reason: 'One-time value: schema minor 1.6 was the next free value at that cut. The standing next-free
    rule replaces the fixed number.'
  ruling: SG-HARN-EXECUTION-420 moves the schema to the next free version above the base, and case harness_topdown_report_test::tdreport.thewrittentreepassestheschemawiththekeyafterhunt
    decides it.
- master_id: SG-HARN-EXECUTION-347
  unit: 1
  text: In strict mode, a planned cpu above the threshold shall complete its full window (every window
    in serial mode), one line
  reason: 'Split sentence: the strict-mode refusal and its full pre-check window stand in SG-HARN-EXECUTION-347,
    and the serial-mode window turn stands in SG-HARN-EXECUTION-342.'
  ruling: The strict-mode full window survives in SG-HARN-EXECUTION-347 and the serial window turn in
    SG-HARN-EXECUTION-342, verified by cases harness_precheck_test::precheck.strict and
    harness_precheck_test::precheck.serial.
- master_id: SG-HARN-EXECUTION-347
  unit: 2
  text: In strict mode, a planned cpu above the threshold shall then name the first noisy planned cpu
    in cpu order with the gap rate and the max gap, and the exit status
  reason: 'Split sentence: the first noisy planned cpu and the exit status stand in SG-HARN-EXECUTION-347,
    and the gap rate and max gap stand in SG-HARN-EXECUTION-345.'
  ruling: Cases harness_precheck_test::precheck.strict and harness_precheck_test::precheck.warning decide
    the two records.
- master_id: SG-HARN-EXECUTION-355
  unit: 0
  text: A timing bound in the tests shall sit an order of magnitude inside the contamination signal it
    discriminates against
  reason: 'Test-design instruction: the sentence asks a test''s timing bound to keep a margin inside the
    contamination signal it detects. No EARS record fixes a test margin.'
  ruling: Case rdct_product_cases::product.test.injected_time decides the timing window in SG-HARN-EXECUTION-466.
- master_id: SG-HARN-EXECUTION-355
  unit: 1
  text: the margin shall stand recorded beside the bound, the record of `results/record.md` standing as
    the precedent.
  reason: 'Process record: the sentence asks a margin to stand recorded beside the timing bound, with
    specs/032 record.md as precedent. The recorded margin is a lane artifact.'
  ruling: The timing window stands in SG-HARN-EXECUTION-466, and its case rdct_product_cases::product.test.injected_time
    decides the window; no record pins a recorded margin.
- master_id: SG-HARN-EXECUTION-358
  unit: 1
  text: the harness execution shall replace none of it.
  reason: 'Change-scope restriction: the fragment forbids the harness execution from replacing the NoiseWarning
    disclosure. The disclosure rule stands elsewhere.'
  ruling: SG-HARN-EXECUTION-357 carries the pre-check warning, and case harness_json_load_test::json.precheck_round_trip
    decides it.
- master_id: SG-HARN-EXECUTION-366
  unit: 0
  text: A baseline file `loadReport` refuses, a schema pairing the comparison refuses, and a baseline
    whose top-level hunt object names a norm different from the contender's norm, shall each print one
    stderr line naming the value or the mismatch and exit 2 (D-6).
  reason: 'Condensed restatement: the master sentence is the long form of the baseline, schema, and norm
    refusals. The record states the same refusals in one line.'
  ruling: SG-HARN-EXECUTION-366 states the one-line exit-2 refusal, and case harness_hunt_cli_test::cli.baseline_refusals
    decides it.
- master_id: SG-HARN-EXECUTION-367
  unit: 0
  text: 'The correlation and the slope shall run through the standing statistics surface: the correlation
    joins the surface beside `statisticsOf`, the slope reuses the standing least-squares sums or a helper
    moved beside them, and the hunt'
  reason: 'Code-placement instruction: the sentence asks the correlation and slope to join the statistics
    surface and reuse the least-squares sums. The record states the computation, not the placement.'
  ruling: SG-HARN-EXECUTION-362 computes the correlation and slope, and case harness_hunt_cli_test::cli.hunt_sensitivity
    decides it.
- master_id: SG-HARN-EXECUTION-367
  unit: 1
  text: The correlation and the slope shall add no second copy (D-8, R-4).
  reason: 'Change-scope restriction: the fragment forbids a second copy of the correlation and slope code.
    It adds no product behavior.'
  ruling: The single sensitivity computation stands in SG-HARN-EXECUTION-362, and case harness_hunt_cli_test::cli.hunt_sensitivity
    decides it.
- master_id: SG-HARN-EXECUTION-370
  unit: 2
  text: The top `--hunt-top` cap, the skipped list and the plan summary shall stand unchanged.
  reason: 'Change-scope restriction: the fragment keeps the top cap, the skipped list, and the plan summary
    unchanged. The block order stands in a separate record.'
  ruling: SG-HUNT-CORE-019 states the top events table, skipped list, and plan summary order, and case
    harness_hunt_report_test::report.hunt_block_order decides it.
- master_id: SG-HARN-EXECUTION-370
  unit: 4
  text: The top `--hunt-top` cap, the skipped list and the plan summary shall stand unchanged.
  reason: Unit 4 repeats the change-scope restriction keeping the top cap, skipped list, and plan summary
    unchanged; the block order stands in the hunt report record and no separate requirement pins this
    repeated fragment.
  ruling: "SG-HUNT-CORE-019 and case harness_hunt_report_test::report.hunt_block_order decide the top events table, skipped list, and plan summary order; unit 4 adds no separate rule."
- master_id: SG-HARN-EXECUTION-378
  unit: 0
  text: '`docs/schema/report-v1.json` shall gain the keys at schema minor `1.9`, the next free minor at
    this cut, or the next free minor at rebase, with the `x-order` moved in the same commit (hard rule
    11, the reservation rule of the requirement the requirement).'
  reason: 'One-time lane value: schema minor 1.9 was the next free minor at that cut. The standing next-free
    rule replaces the fixed number and the commit note.'
  ruling: SG-HARN-EXECUTION-420 states the next free schema version, and case harness_topdown_report_test::tdreport.thewrittentreepassestheschemawiththekeyafterhunt
    decides it.
- master_id: SG-HARN-EXECUTION-379
  unit: 0
  text: 'The README `Hunter mode` section shall move with the harness execution inside its 25-line cap:
    the sentences that teach the two ranks, one marked snippet sourced from an `example/` region CI builds
    and runs, and the result sentence'
  reason: 'Documentation lane step: the sentence plans the README Hunter mode section, its snippet, and
    its result sentence. The section cap stands in the drift gate.'
  ruling: SG-HARN-EXECUTION-169 keeps the section cap at 25, and case rdct_product_cases::product.drift.sections
    decides it.
- master_id: SG-HARN-EXECUTION-380
  unit: 0
  text: 'The drift gates shall carry the change: the region with its `.expected` file, an `example_run`
    entry, and the quick-reference rows checked against the option table (PC-7).'
  reason: 'Split sentence: the drift change splits across the example region record, the example run gate
    record, and the option reference gate record.'
  ruling: Cases example_drift_fixtures::drift.names_file_region_lines, foundation_docs::mainpage.report_shape_ci,
    and rdct_migrated_cases::migrated.exec.option_reference decide the three records.
- master_id: SG-HARN-EXECUTION-381
  unit: 3
  text: the commit that moves the numbers shall record the checks beside them (PD-20 precedent).
  reason: 'Lane bookkeeping: the sentence asks the commit that moves the numbers to record the checks
    beside them. The version rule stands elsewhere.'
  ruling: SG-HARN-EXECUTION-328 states the version and SOVERSION move, and case rdct_product_cases::product.version.soversion_move
    decides it.
- master_id: SG-HARN-EXECUTION-383
  unit: 0
  text: The acceptance runs on the reference host shall stand recorded under `results/`, one record per
    run naming the commands, the exit codes and the artifacts, the way the requirement recorded theirs
  reason: 'Lane acceptance step: the sentence asks host acceptance runs to stand under results/ as one
    record per run. The record fields stand in the acceptance-record rule.'
  ruling: SG-HARN-EXECUTION-648 carries the commands, exit codes, and artifacts of a record, and case
    rdct_migrated_cases::migrated.acceptance.record_fields decides it.
- master_id: SG-HARN-EXECUTION-384
  unit: 0
  text: 'The change shall clear the standing gates: 100 percent line and branch coverage with no `LCOV_EXCL`
    marker and no new `--ignore-errors` entry, the sanitizer and tsan gates, the suite under `taskset
    -c 0,1`, the DBC gate, the time-source scan (`test/time_source_gate.sh`), the format and spell checks,
    and the prose rules of XI.'
  reason: 'Lane gate checklist: the sentence gathers coverage, sanitizer, tsan, taskset, DBC, time-source,
    format, spell, and prose gates. Each gate stands in its own record.'
  ruling: SG-HARN-COMPARISON-015 states the coverage gate and SG-HARN-EXECUTION-330.1 states the no-sleep
    clock rule; cases rdct_product_cases::product.coverage.no_exclusions and rdct_product_cases::product.tests.no_sleep_clock_execution
    decide them.
- master_id: SG-HARN-EXECUTION-387
  unit: 1
  text: A test shall hand in synthetic CPUID words, a synthetic core type and a synthetic `MIDR`.
  reason: 'Test-design instruction: the sentence asks a test to hand in synthetic CPUID words, core type,
    and MIDR. The record keeps the two test-handed fields.'
  ruling: SG-HARN-EXECUTION-387 states the identity fields and the test-handed absent fields, and case
    counters_topdown_select_test::topdown.identity_fields decides it.
- master_id: SG-HARN-EXECUTION-390
  unit: 0
  text: When the selected directory publishes event rows for two core scopes, `cpu_core` and `cpu_atom`,
    the selection shall answer unsupported and state that the harness execution makes no claim for a hybrid
    part, because the core type stands absent (the requirement) and no hybrid host stands in the acceptance
    set.
  reason: 'Condensed restatement: the master sentence gives the reason a two-scope directory is unsupported.
    The record states the refusal and the no-claim message.'
  ruling: SG-HARN-EXECUTION-390 answers unsupported for a two-scope directory, and case counters_topdown_select_test::topdown.hybrid
    decides it.
- master_id: SG-HARN-EXECUTION-397
  unit: 0
  text: 'The parent of a node shall come from the table''s own group text: a group token of the shape
    `<stem>_group` whose stem names another top-down row of the same directory.'
  reason: 'Condensed restatement: the master sentence names the token shape and the directory rule. The
    record states the group-token parent rule.'
  ruling: SG-HARN-EXECUTION-397 derives the parent from the group token, and case counters_topdown_select_test::topdown.parent
    decides it.
- master_id: SG-HARN-EXECUTION-426
  unit: 2
  text: It shall read the sibling list the kernel publishes for the CPU that carries the run, at the first
    read of the metric table
  reason: 'Condensed restatement: the master sentence adds the first metric-table read as the moment of
    the sibling-list read. The record states the same read.'
  ruling: SG-HARN-EXECUTION-426 reads the kernel sibling list for the run cpu, and case counters_metric_trees_test::fact.core_wide
    decides it.
- master_id: SG-HARN-EXECUTION-426
  unit: 5
  text: 'The CPU set of the calling process shall settle nothing: it names the CPUs a process may run
    on, and it says no word about which counters the run opened.'
  reason: 'Condensed restatement: the master sentence explains that the process CPU set does not decide
    the answer. The record criteria states the same rule.'
  ruling: Case counters_metric_trees_test::fact.core_wide decides SG-HARN-EXECUTION-426 whatever the process
    cpu set holds.
- master_id: SG-HARN-EXECUTION-426
  unit: 6
  text: The library shall answer that one value to every benchmark of one process, because a conditional
    over the constant settles when the table resolves.
  reason: 'Condensed restatement: the master sentence explains that one constant answer serves every benchmark
    of one process. The record states one answer per run cpu.'
  ruling: 'SG-HARN-EXECUTION-426 answers #core_wide from the run cpu sibling list, and case counters_metric_trees_test::fact.core_wide
    decides the one-value rule.'
- master_id: SG-HARN-EXECUTION-426
  unit: 9
  text: 'The reader shall answer no slot width: the width is a literal of the table.'
  reason: 'Condensed restatement: the master sentence says the reader answers no slot width because the
    width is a table literal. The record states the constant answer only.'
  ruling: The constant answer stands in SG-HARN-EXECUTION-426, and case counters_metric_trees_test::fact.core_wide
    decides it.
- master_id: SG-HARN-EXECUTION-426
  unit: 10
  text: A seam test shall drive both answers from its own sibling lists, one CPU in one list and two in
    the other, and
  reason: 'Test-design instruction: the sentence asks a seam test to drive both answers from its own sibling
    lists. The record names the deciding case.'
  ruling: Case counters_metric_trees_test::fact.core_wide decides the two sibling-list answers in SG-HARN-EXECUTION-426.
- master_id: SG-HARN-EXECUTION-329
  unit: 0
  text: The change shall hold 100% line and branch coverage with no `LCOV_EXCL` marker and no new `--ignore-errors`
    entry.
  reason: 'Lane gate checklist: the sentence gathers the 100 percent coverage demand and the exclusion
    ban into one change gate. The live rules split across the below-100-percent failure record and the
    no-exclusion-setting record.'
  ruling: SG-CNT-COLLECTION-137 states the below-100-percent failure and SG-HARN-COMPARISON-015 states
    the no-exclusion-setting rule; cases rdct_migrated_cases::migrated.coverage.touched_scope and rdct_product_cases::product.coverage.no_exclusions
    decide them.
- master_id: SG-HARN-GRAPH-002
  unit: 0
  text: The row shall take the internal value `297`, the first free value of the free block `297` to `319`
    recorded at `source/harness/detail/options.hpp:76`, and at rebase the lane
  reason: 'One-time reservation: the sentence names internal value 297 in the free block 297 to 319 of
    the pre-rebase head. The rebased option table reserves 330 to 339 for the graph row, so the fixed
    value and its line reference no longer hold.'
  ruling: SG-HARN-GRAPH-001 states the graph row, and case harness_cli_graph_test::graph.option_row decides
    it.
- master_id: SG-HARN-GRAPH-002
  unit: 1
  text: 'The row shall read that block on master and take the first free value under the same reservation
    rule, with `298` standing when pull request #58 lands first'
  reason: 'Rebase instruction: the sentence asks the lane to read the free block on master and keep 298
    available for another pull request. The rebase landed the graph row in the 330 to 339 block, so the
    conditional reservation never applied.'
  ruling: SG-HARN-GRAPH-001.1 states the graph row argument kind, and case harness_cli_table_test::table.graph_row
    decides the row.
- master_id: SG-HARN-GRAPH-002
  unit: 2
  text: the block comment shall move in the same commit as the row
  reason: 'Lane bookkeeping: the sentence asks the block comment to move with the row. The comment at
    source/harness/detail/options.hpp:81 now reserves 330 to 339 for the graph row, so the move stands
    done and states no lasting behavior.'
  ruling: SG-HARN-GRAPH-001 states the graph row, and case harness_cli_graph_test::graph.option_row decides
    the row and its help line.
- master_id: SG-HARN-GRAPH-015
  unit: 2
  text: A node that never starts shall settle its context's arrival at both rounds with no body run and
    no measured window open, so no barrier round strands.
  reason: 'Split sentence: the arrival rule stands in SG-HARN-GRAPH-015 and the no-window rule in SG-HARN-GRAPH-016.
    The sentence joins both demands, and each record carries one.'
  ruling: The arrival rule survives in SG-HARN-GRAPH-015 and the no-window rule in SG-HARN-GRAPH-016,
    verified by cases harness_graph_gate_test::graph.held_rounds and
    harness_graph_gate_test::graph.no_window.
- master_id: SG-HARN-GRAPH-019
  unit: 3
  text: When a threaded run's merged row reads `FAILED`, the context whose body recorded an error shall
    settle its node failed, and a fixture setup failure
  reason: 'Split sentence: the master sentence separates the body-error arm from the setup-failure arm.
    The body-error arm is the failing-context outcome that SG-HARN-GRAPH-019 states, and case harness_graph_gate_test::graph.held_rounds
    drives the FAILED row.'
  ruling: SG-HARN-GRAPH-019 states the outcome words, decided by case harness_graph_model_test::graph.outcomes;
    case harness_graph_gate_test::graph.held_rounds drives the body-error arm.
- master_id: SG-HARN-GRAPH-019
  unit: 4
  text: When a threaded run's merged row reads `FAILED`, the context whose body recorded an error shall
    settle the node at slot 0, the context that runs the setup half.
  reason: 'Split sentence: the setup-failure arm is the setupFailureSettlesSlotZero scenario of test/source/harness_graph_gate_test.cpp,
    and SG-HARN-GRAPH-019 states the FAILED outcome word it settles. The slot-0 fixture detail stands
    outside the product record.'
  ruling: SG-HARN-GRAPH-019, decided by case harness_graph_model_test::graph.outcomes, states the outcome
    words; case harness_graph_gate_test::graph.held_rounds drives the failing-run shape.
- master_id: SG-HARN-GRAPH-023
  unit: 8
  text: The stopped list shall name the stopped nodes in ascending slot order and carries no reason (the
    requirement, the fourth Clarifications answer).
  reason: 'Split sentence: the slot order and the stopped list stand in SG-HARN-GRAPH-023, and the no-reason
    rule follows the held-reason record. The parenthetical is a clarifications citation, not a separate
    demand.'
  ruling: Case harness_graph_report_test::graph.record decides the record order and its stopped list;
    case harness_graph_gate_test::graph.held_reason decides the reason rule.
- master_id: SG-HARN-GRAPH-023
  unit: 9
  text: The stopped list shall name the stopped nodes in ascending slot order and carries no reason (the
    requirement, the fourth Clarifications answer).
  reason: Unit 9 is the split stopped-list clause repeating the branch-time slot-order and no-reason shape;
    the lasting graph record order stands in SG-HARN-GRAPH-023, and the held-reason rule follows SG-HARN-GRAPH-020.
  ruling: Case harness_graph_report_test::graph.record decides SG-HARN-GRAPH-023 over the stopped list
    and node order, and case harness_graph_gate_test::graph.held_reason decides SG-HARN-GRAPH-020 over
    the held-node reason; the parenthetical Clarifications citation adds no separate rule.
- master_id: SG-HARN-GRAPH-025
  unit: 1
  text: 'the tests shall drive every arm through synthetic graphs: a chain, a fan-out, a fan-in, a diamond,
    a cycle, an unsatisfiable dependency and a rejected file.'
  reason: 'Test-design instruction: the sentence lists the synthetic graph shapes the lane tests drive.
    Each shape stands as a case under the graph records, and no separate product behavior joins the list.'
  ruling: SG-HARN-GRAPH-025 states the synthetic drive, decided by case harness_graph_model_test::graph.seam;
    cases harness_graph_gate_test::graph.fan_rules, harness_graph_file_test::graph.cycle and harness_graph_file_test::graph.unreadable
    decide the fan, cycle and rejected-file arms.
- master_id: SG-HARN-GRAPH-028
  unit: 0
  text: Coverage shall read 100% lines and 100% branches, and the DBC completeness gate of Principle VI
  reason: 'Lane gate checklist: the sentence joins the 100 percent coverage demand and the DBC completeness
    gate. The coverage rule stands in SG-CNT-COLLECTION-137 and the DBC pairing rule in SG-FND-CONTRACTS-134.'
  ruling: Cases rdct_migrated_cases::migrated.coverage.touched_scope and rdct_product_cases::product.dbc.declaration_pairing
    decide the two gates.
- master_id: SG-HARN-GRAPH-029
  unit: 0
  text: No lambda shall stand inside an `SG_*` macro, and simdjson
  reason: 'Split sentence: the no-lambda rule stands in SG-HARN-EXECUTION-687 and the simdjson-only-reader
    rule in SG-HUNT-CORE-059. The unit joins the two rules at the split point.'
  ruling: Cases rdct_migrated_cases::migrated.macro.no_lambda and rdct_product_cases::product.json.single_reader
    decide the two halves.
- master_id: SG-HARN-GRAPH-029
  unit: 1
  text: No lambda shall stand the only JSON reader the change uses.
  reason: 'Split sentence: the tail of the master sentence states the simdjson-only-reader rule, which
    SG-HUNT-CORE-059 carries. The lambda words belong to the preceding macro ban and add no demand here.'
  ruling: SG-HUNT-CORE-059, decided by case rdct_product_cases::product.json.single_reader, states the
    only-reader rule.
- master_id: SG-HARN-GRAPH-030
  unit: 0
  text: 'The results directory shall carry one record of the acceptance run on the lane host: a fan-out
    and fan-in graph over the 16 cores, the printed node order (the record''s node array order, ascending
    slot), and the figures beside it'
  reason: 'Lane evidence step: the sentence plans one acceptance record with a fan-out and fan-in graph
    over 16 cores and the printed node order. The record gate states the lasting shape, and the run figures
    are evidence of one host.'
  ruling: SG-HARN-EXECUTION-646 states the acceptance record rule, decided by case rdct_migrated_cases::migrated.graph.acceptance_boot.
- master_id: SG-HARN-GRAPH-030
  unit: 1
  text: the record shall name the boot, the commands and the exit codes, the way the requirement recorded
    the NPS evidence.
  reason: 'Lane evidence step: the sentence asks the acceptance record to name the boot, the commands
    and the exit codes. SG-HARN-EXECUTION-646 states that demand as the gate that rejects an incomplete
    record.'
  ruling: SG-HARN-EXECUTION-646, decided by case rdct_migrated_cases::migrated.graph.acceptance_boot,
    states the boot, command and exit-code demand.
- master_id: SG-HARN-GRAPH-030
  unit: 2
  text: The record shall name the host's 16-core, 32-thread shape, beside the 24-core, 48-thread shape
    the requirement recorded.
  reason: 'One-time evidence value: the sentence names the lane host 16-core, 32-thread shape beside a
    24-core, 48-thread shape of an earlier record. Host shapes are evidence of one machine, not a lasting
    product rule.'
  ruling: SG-HARN-EXECUTION-646 states the acceptance record shape, decided by case rdct_migrated_cases::migrated.graph.acceptance_boot.
- master_id: SG-HARN-GRAPH-032
  unit: 0
  text: The root `README.md` shall carry a section of at most 25 lines teaching the graph, and the quick-reference
    tables
  reason: "Documentation lane step: the sentence plans the README graph section and its quick-reference rows. The feature-section rule stands in SG-DOC-MAINPAGE-045 and the section cap in SG-HARN-EXECUTION-169 for unit 0 of SG-HARN-GRAPH-032."
  ruling: Cases foundation_docs::mainpage.feature_sections_documented and rdct_product_cases::product.drift.sections
    decide the section and its cap.
- master_id: SG-HARN-GRAPH-032
  unit: 1
  text: The root `README.md` shall carry the option row and the record rows.
  reason: 'Documentation lane step: the sentence asks the README to carry the graph option row and the
    record rows. The option reference rule stands in SG-HARN-EXECUTION-703 and the record keys in SG-HARN-GRAPH-005.'
  ruling: Cases rdct_migrated_cases::migrated.exec.option_reference and harness_graph_report_test::graph.schema_keys
    decide the rows.
- master_id: SG-HARN-GRAPH-033
  unit: 0
  text: '`docs/pages/harness.md` shall carry the option and record detail beside the placement and pre-check
    sections.'
  reason: 'Documentation lane step: the sentence plans the option and record detail of docs/pages/harness.md
    beside the placement and pre-check sections. The page shape falls under the drift gate, and the option
    reference rule stands in SG-HARN-EXECUTION-703.'
  ruling: Cases rdct_product_cases::product.drift.sections and rdct_migrated_cases::migrated.exec.option_reference
    decide the page and its option rows.
- master_id: SG-HARN-GRAPH-034
  unit: 1
  text: One runnable example under `example/docs/` shall fold it against the binary's own run.
  reason: 'Test-design instruction: the sentence asks the example run to fold against the binary own run.
    SG-HARN-REPORTING-145 states the example run through its expected file, and the expected file carries
    the fold.'
  ruling: SG-HARN-REPORTING-145, decided by case rdct_product_cases::product.example.ci_entry, states
    the example run; case foundation_docs::mainpage.execution_graphs_example decides the example pair.
- master_id: SG-HARN-GRAPH-034
  unit: 2
  text: One runnable example under `example/docs/` shall fold it against the binary's own run.
  reason: Unit 2 is the split fragment repeating the branch-time test-design instruction that the graph
    example folds against the binary own run; SG-HARN-REPORTING-145 states the example run through its
    expected file, and SG-HUNT-CORE-167 states the node-planned graph example with its shape gate under
    example/docs.
  ruling: SG-HARN-REPORTING-145 and case rdct_product_cases::product.example.ci_entry decide the example
    run, and SG-HUNT-CORE-167 and case foundation_docs::mainpage.execution_graphs_example decide the example
    pair; the fold fragment adds no separate rule.
- master_id: SG-HARN-TOPOLOGY-018
  unit: 3
  text: A family that carries several context counts shall stop the process the same way (Clarifications
    Q-4).
  reason: 'Split sentence: the fit refusal for a family with several context counts stands in SG-HARN-TOPOLOGY-018,
    and the batch check stands in its own record. The clarifications citation adds no demand.'
  ruling: SG-HARN-TOPOLOGY-018 states the fit refusal, decided by case harness_cli_placement_test::topology.fit_refusal.
- master_id: SG-HARN-TOPOLOGY-025
  unit: 0
  text: '`README.md` shall gain one section "Topology placement" of at most 25 lines, and its snippet'
  reason: "Documentation lane step: the sentence plans the README Topology placement section and its snippet. The feature-section rule stands in SG-DOC-MAINPAGE-045 and the section cap in SG-HARN-EXECUTION-169 for unit 0 of SG-HARN-TOPOLOGY-025."
  ruling: SG-DOC-MAINPAGE-045 states the feature-section rule, decided by case foundation_docs::mainpage.feature_sections_documented,
    and SG-HARN-EXECUTION-169 states the section cap, decided by case rdct_product_cases::product.drift.sections.
- master_id: SG-HARN-TOPOLOGY-025
  unit: 1
  text: '`README.md` shall come from a runnable example under `example/docs/` that CI builds and runs
    through a `docs_` target and an `example_run` entry.'
  reason: 'Documentation lane step: the sentence asks the README snippet to come from a runnable example
    under example/docs through the docs target. The example run rule stands in SG-HARN-EXECUTION-114.'
  ruling: SG-HARN-EXECUTION-114 states the docs example run, decided by case rdct_product_cases::product.example.run_entry.
- master_id: SG-HARN-TOPOLOGY-026
  unit: 0
  text: The quick-reference table shall gain a row for every user-visible name the harness topology adds.
  reason: 'Documentation lane step: the sentence asks a quick-reference row for every user-visible topology
    name. The API reference table stands in SG-DOC-MAINPAGE-018 and the counters row rule in SG-CNT-METRICS-032.'
  ruling: Cases foundation_docs::mainpage.api_table_surface and rdct_migrated_cases::migrated.docs.quickref_rows
    decide the reference rows.
- master_id: SG-HARN-TOPOLOGY-028
  unit: 0
  text: The drift gate shall pass at the harness topology head, and `PAGE_LINE_CAP`
  reason: 'Lane gate step: the sentence asks the drift gate to pass at the topology head. The gate rule
    stands in SG-HARN-EXECUTION-125 and the measured cap in SG-HARN-EXECUTION-169.'
  ruling: Cases rdct_product_cases::product.drift.sections and foundation_docs::mainpage.doc_main_page_config
    decide the drift gate at the head.
- master_id: SG-HARN-TOPOLOGY-028
  unit: 1
  text: The drift gate shall rise by the measured size of the new section and its rows through a recorded
    decision (Budget note).
  reason: 'Lane bookkeeping: the sentence asks the drift cap to rise by the measured section size through
    a recorded decision. SG-HARN-EXECUTION-125.6 states the override cap rule, and the budget note is
    lane bookkeeping.'
  ruling: SG-HARN-EXECUTION-125.6 states the section override cap, decided by case rdct_product_cases::product.drift.sections.
- master_id: SG-HARN-TOPOLOGY-034
  unit: 0
  text: Every new path shall reach 100 percent line and branch coverage with no exclusion marker
  reason: 'Lane gate checklist: the sentence demands full line and branch coverage with no exclusion marker.
    The coverage rule stands in SG-CNT-COLLECTION-137 and the exclusion ban in SG-HARN-COMPARISON-015.'
  ruling: The coverage rule survives in SG-CNT-COLLECTION-137 and the exclusion ban in
    SG-HARN-COMPARISON-015; cases rdct_migrated_cases::migrated.coverage.touched_scope and
    rdct_product_cases::product.coverage.no_exclusions decide the two rules.
- master_id: SG-HARN-TOPOLOGY-034
  unit: 1
  text: no waiver row and no residual, and every Principle VIII gate
  reason: 'Lane gate checklist: the sentence bans a waiver row and a residual and names every Principle
    VIII gate. The waiver shape stands in SG-HARN-EXECUTION-656 and the hard gate list in SG-FND-NAMING-005.'
  ruling: Cases rdct_migrated_cases::migrated.coverage.waiver_gcov and foundation_docs::naming.hard_gate_list
    decide the waiver and gate rows.
- master_id: SG-HARN-TOPOLOGY-034
  unit: 2
  text: Every new path shall pass at the harness topology head.
  reason: 'Lane gate step: the sentence asks every new path to pass at the topology head. The coverage
    and exclusion rules stand in SG-CNT-COLLECTION-137 and SG-HARN-COMPARISON-015.'
  ruling: Case rdct_migrated_cases::migrated.coverage.touched_scope decides the coverage rule at the head.
- master_id: SG-HARN-TOPOLOGY-036
  unit: 4
  text: An unknown flag shall keep the standing unknown-option behavior (Clarifications Q-3, plan decision
    R-07).
  reason: 'Split sentence: the unknown option refusal stands in SG-HARN-EXECUTION-230. The clarifications
    and plan citations name that standing behavior and add no demand.'
  ruling: SG-HARN-EXECUTION-230, decided by case harness_cli_sources_test::cli.unknown_name, states the
    unknown option refusal.
- master_id: SG-HARN-TOPOLOGY-047
  unit: 1
  text: taking the internal value `340`
  reason: 'Split fragment: the internal value 340 is the option table code of the group-layout row, which
    SG-HARN-TOPOLOGY-047 states. The number carries no separate demand.'
  ruling: SG-HARN-TOPOLOGY-047 states the group-layout row, decided by case harness_group_cli_test::topology.group_option.
- master_id: SG-HARN-TOPOLOGY-050
  unit: 1
  text: 'naming the key, the entry and the reason: this release names slots, because a layout run carries
    no plan cpu to group by (D-6, Out of scope).'
  reason: 'Split sentence: the cpus key refusal stands in SG-HARN-TOPOLOGY-050. The parenthetical explains
    why this release names slots, and a layout run carries no plan cpu.'
  ruling: SG-HARN-TOPOLOGY-050, decided by case harness_group_layout_test::groups.cpus_key, states the
    cpus key refusal.
- master_id: SG-HARN-TOPOLOGY-051
  unit: 2
  text: A `name` shall take `g` plus its zero-based document index (D-4).
  reason: 'Split fragment: the default name rule is the reader naming rule, and SG-HARN-TOPOLOGY-051 states
    the accepted name form and its uniqueness. The default adds no separate demand.'
  ruling: SG-HARN-TOPOLOGY-051, decided by case harness_group_layout_test::groups.name_form, states the
    name form and uniqueness.
- master_id: SG-HARN-TOPOLOGY-052
  unit: 3
  text: the requirement purity scan and nm proof shall stay green (R-3).
  reason: 'Lane guard: the sentence restates the requirement purity scan and the symbol proof. SG-HARN-TOPOLOGY-052
    states the dependency and public-header rules those checks verify.'
  ruling: SG-HARN-TOPOLOGY-052 is decided by case harness_group_layout_test::topology.group_reader; cases
    vendored_cases::vendored.yaml_cpp.pristine and vendored_cases::vendored.yaml_cpp.shared_symbols decide the
    purity and symbol checks.
- master_id: SG-HARN-TOPOLOGY-070
  unit: 2
  text: The jitter probe, the hunt path, the idle reads and the noise tracers shall bind the instance's
    threaded run alone (D-11).
  reason: 'Phase boundary: the sentence binds the jitter, hunt, idle and noise paths to the instance threaded
    run alone. SG-HARN-TOPOLOGY-070 states the four rendezvous points, and SG-HARN-TOPOLOGY-037 states
    the partition boundary.'
  ruling: Cases rdct_migrated_cases::migrated.harness.rendezvous_seams and harness_group_partition_test::groups.coverage
    decide the points and the boundary.
- master_id: SG-HARN-TOPOLOGY-073
  unit: 0
  text: The suite shall carry a scenario for each FR of sections A to G
  reason: 'Test plan: the sentence asks a scenario for each functional requirement of the lane spec sections
    A to G. The lane test records carry the scenarios, and each group behavior stands in its own record.'
  ruling: Case harness_group_partition_test::groups.coverage decides the partition group behavior; case
    harness_group_layout_test::topology.group_file decides the layout file behavior.
- master_id: SG-HARN-TOPOLOGY-073
  unit: 1
  text: The suite shall reach 100 percent line and branch coverage over the code this lane adds with no
    exclusion marker and no new ignored error class (VI), and
  reason: 'Lane gate checklist: the sentence joins full coverage, the no-exclusion ban and the no-sleep
    clock rule. The coverage and exclusion rules stand in SG-HARN-COMPARISON-015, and the test clock rule
    in SG-HUNT-CORE-195.'
  ruling: Cases rdct_product_cases::product.coverage.no_exclusions and rdct_product_cases::product.tests.no_clock_kernel_hunt
    decide the two rules.
- master_id: SG-HARN-TOPOLOGY-074
  unit: 1
  text: 'naming its kind: a host run carries a shape the lane host''s own topology states, and a seam
    run names the test that installs a shape no host on the lane states.'
  reason: 'Lane evidence rule: the sentence splits an acceptance record by host run or seam run. SG-HARN-EXECUTION-646
    states the record shape, and SG-HARN-TOPOLOGY-072 states the seam shapes.'
  ruling: Cases rdct_migrated_cases::migrated.graph.acceptance_boot and harness_group_run_test::topology.group_synthetic
    decide the record and the seam run.
- master_id: SG-HARN-TOPOLOGY-075
  unit: 0
  text: The main page shall gain the groups section, its example region and its quick-reference rows in
    the same change as the behavior, and the example
  reason: 'Documentation lane step: the sentence plans the groups section, its example region and its
    quick-reference rows on the main page. The feature-section rule stands in SG-DOC-MAINPAGE-045 and
    the drift gate keeps the region.'
  ruling: Cases foundation_docs::mainpage.feature_sections_documented and rdct_product_cases::product.drift.sections
    decide the section and its region.
- master_id: SG-HARN-EXECUTION-428
  unit: 0
  text: 'The main page shall carry a section for the harness execution of at most 25 lines: one purpose
    sentence, one marked block, one result sentence, with its quick-reference rows and its option row,
    and the page'
  reason: 'Documentation lane step: the sentence plans the main-page harness execution section with its
    purpose sentence, marked block, result sentence, quick-reference rows and option row. The section
    shape stands in SG-DOC-MAINPAGE-010 and the 25-line cap in SG-HARN-EXECUTION-169, so no separate lasting
    rule joins the row list.'
  ruling: Cases foundation_docs::mainpage.section_shape and rdct_product_cases::product.drift.sections
    decide the section shape, its three parts and the cap.
- master_id: SG-HARN-EXECUTION-428
  unit: 2
  text: The main page shall carry one result sentence
  reason: "Unit 2 is the split fragment of the documentation-lane section plan for a main-page result sentence; the section shape stands in SG-DOC-MAINPAGE-010 and no separate lasting rule pins the fragment of unit 2."
  ruling: "SG-DOC-MAINPAGE-010 and case foundation_docs::mainpage.section_shape decide every feature section shape."
- master_id: SG-HARN-EXECUTION-428
  unit: 3
  text: The main page shall carry with its quick-reference rows and its option row
  reason: "Unit 3 is the split fragment of the documentation-lane section plan for quick-reference rows and the option row; the section shape stands in SG-DOC-MAINPAGE-010 and no separate lasting rule pins the fragment of unit 3."
  ruling: "SG-DOC-MAINPAGE-010 and case foundation_docs::mainpage.section_shape decide the feature section shape, and case foundation_docs::mainpage.option_table_rows decides the option table rows."
- master_id: SG-HARN-EXECUTION-429
  unit: 2
  text: registers one benchmark, so the run gate's listing demand and its exit-status demand both hold
    when it runs the binary.
  reason: 'Split sentence: the example registration stands in SG-HARN-EXECUTION-551 and the run gate demands
    stand in SG-HARN-EXECUTION-170. The unit joins the example program to the listing and exit-status
    checks that the gate already decides.'
  ruling: Cases foundation_docs::mainpage.example_program_source and example_run_fixtures::example_run.fixtures
    decide the registration and the run gate demands.
- master_id: SG-HARN-EXECUTION-430
  unit: 0
  text: 'The guide shall carry the longer explanation: the names, the levels, the source record, the unsupported
    reasons, and the rule form.'
  reason: 'Documentation lane step: the sentence plans the guide''s longer explanation of the option names,
    levels, source record, unsupported reasons and rule form. The explained behavior stands in the top-down
    selection and report records, and no case checks the guide prose.'
  ruling: Cases harness_topdown_run_test::tdrun.an_unsupported_host_prints_one_line_and_keeps_the_status
    and harness_topdown_report_test::tdreport.therecordcarriesrefusedrowsandnamesanunsupportedhost decide
    the unsupported line and the refused rows.
- master_id: SG-HARN-EXECUTION-431
  unit: 0
  text: The project version, the two `SOVERSION` values and the schema version shall move by the checks
    recorded in the Audit point and in D-4 and D-17, and each check
  reason: 'One-time version move: the sentence records the project, harness, archive and schema version
    checks for this release. The lasting version rules stand in SG-HARN-EXECUTION-328 and SG-HUNT-CORE-222,
    so only the release values remain.'
  ruling: The lasting version rules stand in SG-HARN-EXECUTION-328 and SG-HUNT-CORE-222; cases
    rdct_product_cases::product.version.soversion_move and harness_json_schema_test::json.schema_stamp
    decide the SOVERSION move and schema stamp.
- master_id: SG-HARN-EXECUTION-431
  unit: 1
  text: The project version, the two `SOVERSION` values and the schema version shall be recorded in the
    `CMakeLists.txt` comment the earlier features use.
  reason: 'Lane bookkeeping: the sentence asks the CMakeLists.txt comment to record the project, SOVERSION
    and schema moves. The comment beside the project block already carries that history, and the lasting
    version rule stands in SG-HARN-EXECUTION-328.'
  ruling: Cases foundation_docs::cleanup.version_and_soversion and harness_json_schema_test::json.schema_stamp
    decide the SOVERSION move and the schema stamp.
- master_id: SG-HARN-EXECUTION-432
  unit: 0
  text: Each new behavior shall have its test in the same commit as the code it covers, and every unit
    test of the harness execution
  reason: 'Split sentence: the master sentence joins the test-in-same-commit process rule to the no-sleep,
    no-clock, no-made-up-cpu rule. The running rule stands in SG-HARN-EXECUTION-330.1 as unit 1, and the
    process rule is a branch-review duty with no product case.'
  ruling: Case rdct_product_cases::product.tests.no_sleep_clock_execution decides the running rule that
    unit 1 carries.
- master_id: SG-HARN-EXECUTION-435
  unit: 0
  text: New code shall hold 100 percent line and branch coverage with the existing branch allowance unchanged
    at 21, and the harness execution
  reason: 'Lane gate checklist: the sentence joins the 100 percent line and branch coverage demand to
    the no-exclusion demand and names the standing branch allowance 21. The coverage rule stands in SG-CNT-COLLECTION-137
    and the exclusion rule in SG-HARN-COMPARISON-015.'
  ruling: The coverage rule survives in SG-CNT-COLLECTION-137 and the no-exclusion rule in
    SG-HARN-COMPARISON-015, with cases rdct_migrated_cases::migrated.coverage.touched_scope and
    rdct_product_cases::product.coverage.no_exclusions as the two gates.
- master_id: SG-HARN-EXECUTION-436
  unit: 0
  text: 'The fixtures shall carry both AMD pipeline tables, because their level-2 rows carry different
    names: Zen 4 names `backend_bound_cpu` where Zen 5 names `backend_bound_by_cpu`, and seven more rows
    differ the same way.'
  reason: 'Test fixture detail: the two AMD pipeline tables live in the counters fixtures so the level-2
    names of Zen 4 and Zen 5 both stand. The vendor-name behavior stands in SG-HARN-EXECUTION-396, and
    the selection test names the nodes.'
  ruling: Case counters_topdown_select_test::topdown.amd_names decides the AMD level-2 names from both
    tables.
- master_id: SG-HARN-EXECUTION-437
  unit: 1
  text: The fast read path shall have a unit test that fails at the base hash and passes at this change,
    with the fixed spellings read through a fake source and no event opened by the test.
  reason: 'Test-design instruction: the sentence asks for a unit test red at the base hash and green here,
    with the fixed spellings read through a fake source. The red-green rule stands in SG-HARN-EXECUTION-437
    and SG-CNT-COLLECTION-166, and the fake provider in SG-HARN-EXECUTION-042.'
  ruling: Cases counters_linux_pmu_seam_test::pmu.page_gate and rdct_product_cases::product.fake.clock_addresses
    decide the page gate and the fake provider.
- master_id: SG-HARN-EXECUTION-438
  unit: 2
  text: A seam test shall drive both shapes.
  reason: 'Test-design instruction: the sentence asks the seam test to drive the coreless tree and the
    core-tree priority shape. The two shapes stand in the criteria of SG-HARN-EXECUTION-438, and the case
    drives both.'
  ruling: Case counters_metric_trees_test::fact.smt_fallback decides the sibling-list answer and the object-tree
    priority.
- master_id: SG-HARN-EXECUTION-441
  unit: 0
  text: The acceptance record D-16 names shall list each part with no host (Intel parts measured through
    `PERF_METRICS`, Intel hybrid parts, Arm parts) as a pending row, and
  reason: 'One-time acceptance evidence: the sentence lists the Intel PERF_METRICS, Intel hybrid and Arm
    parts with no host as pending rows of the D-16 acceptance record. The pending list records one audit,
    and no product behavior depends on it.'
  ruling: Case rdct_migrated_cases::migrated.acceptance.record_fields decides the acceptance record fields.
- master_id: SG-HARN-EXECUTION-441
  unit: 1
  text: The acceptance record D-16 names shall state no hardware claim for one.
  reason: 'One-time acceptance evidence: the sentence bars a hardware claim for every part with no host
    in the D-16 record. The bar limits one audit record, and the record fields stand in SG-HARN-EXECUTION-647
    and its peers.'
  ruling: Case rdct_migrated_cases::migrated.acceptance.host_fields decides the host and hardware fields
    of an acceptance record.
- master_id: SG-HARN-EXECUTION-445
  unit: 0
  text: 'A bad value shall refuse one quoted line on standard error with exit status 2 before anything
    runs: a method word outside the three, a `quantum` value outside the range, a `quantum` value that
    is not a number, a `work` count of 0, a `work` count above 16,777,216, a `work` value that is not
    a number, a `noise` value outside the range, a `noise` value that is not a number, a fractional `quantum`,
    `work` or `noise` value, a `quantum` key with `method=fwq`, a `work` key with `method=ftq`, and a
    repeated key each name their fault.'
  reason: 'Test-design instruction: the sentence lists the bad method and key values that the refusal
    test feeds. Each listed value stands in the case table of SG-HARN-EXECUTION-445, and the refusal behavior
    is the record itself.'
  ruling: Case harness_jitter_cli_test::jitter.value_refusals decides every listed bad value and its one-line
    refusal.
- master_id: SG-HARN-EXECUTION-447
  unit: 3
  text: 'The ABI check shall name the four layout moves: the new fields of `JitterProbeOptions`, the series
    record of `JitterEntryFold`, the series record of `PrecheckCpuRecord`, and the run record of `ReportData`.'
  reason: 'One-time version record: the sentence names the four layout moves that make the ABI check for
    this release. The lasting ABI rule stands in SG-HARN-EXECUTION-328, and the four moves are the release
    evidence.'
  ruling: Case rdct_product_cases::product.version.soversion_move decides the version and ABI move.
- master_id: SG-HARN-EXECUTION-447
  unit: 4
  text: 'The ABI check shall name the four layout moves: the new fields of `JitterProbeOptions`'
  reason: "Unit 4 is the split fragment of the one-time ABI-check sentence naming JitterProbeOptions; The lasting ABI version rule stands in SG-HARN-EXECUTION-328, and the JitterProbeOptions fragment carries no separate requirement."
  ruling: "SG-HARN-EXECUTION-328 and case rdct_product_cases::product.version.soversion_move decide the version and ABI check rule."
- master_id: SG-HARN-EXECUTION-447
  unit: 5
  text: 'The ABI check shall name the series record of `JitterEntryFold`'
  reason: "Unit 5 is the split fragment of the one-time ABI-check sentence naming JitterEntryFold; The lasting ABI version rule stands in SG-HARN-EXECUTION-328, and the JitterEntryFold fragment carries no separate requirement."
  ruling: "sg-harn-execution-328 and case rdct_product_cases::product.version.soversion_move decide the version and abi check rule for unit 5; the JitterEntryFold fragment adds no separate rule."
- master_id: SG-HARN-EXECUTION-447
  unit: 6
  text: 'The ABI check shall name the series record of `PrecheckCpuRecord`'
  reason: "Unit 6 is the split fragment of the one-time ABI-check sentence naming PrecheckCpuRecord; The lasting ABI version rule stands in SG-HARN-EXECUTION-328, and the PrecheckCpuRecord fragment carries no separate requirement."
  ruling: "sg-harn-execution-328 and case rdct_product_cases::product.version.soversion_move decide the version and abi check rule for unit 6; the PrecheckCpuRecord fragment adds no separate rule."
- master_id: SG-HARN-EXECUTION-447
  unit: 7
  text: 'The ABI check shall name the run record of `ReportData`'
  reason: "Unit 7 is the split fragment of the one-time ABI-check sentence naming ReportData; The lasting ABI version rule stands in SG-HARN-EXECUTION-328, and the ReportData fragment carries no separate requirement."
  ruling: "sg-harn-execution-328 and case rdct_product_cases::product.version.soversion_move decide the version and abi check rule for unit 7; the ReportData fragment adds no separate rule."
- master_id: SG-HARN-EXECUTION-448
  unit: 0
  text: The report schema minor shall stand at `1.12` above master at branch time, and a rebase
  reason: 'One-time schema value: the sentence fixes the report schema minor at 1.12 and asks a rebase
    to take the next free minor. The lasting schema rule stands in SG-HARN-EXECUTION-543 and SG-HUNT-CORE-222,
    so only the branch-time value remains.'
  ruling: Case harness_json_schema_test::json.schema_stamp decides the schema stamp.
- master_id: SG-HARN-EXECUTION-448
  unit: 4
  text: 'Each nested object shall stand closed with its own `x-order`, `required` and `"additionalProperties":
    false`, the shape the standing `stats` item carries.'
  reason: 'Schema shape detail: the sentence asks each new nested object to stand closed with x-order,
    required and additionalProperties false, the standing stats shape. The schema writer keeps that form
    in SG-HARN-EXECUTION-462, so no separate demand joins.'
  ruling: Case harness_json_report_test::json.jitter_series decides the jitter series items and their
    nested objects.
- master_id: SG-HARN-EXECUTION-448
  unit: 6
  text: The per-benchmark `jitter` key shall keep its open shape, so no schema edit joins there.
  reason: 'Schema shape detail: the sentence keeps the per-benchmark jitter key open and adds no schema
    edit there. The entry fold stands in SG-HARN-EXECUTION-462, and the open key is the standing shape
    that record keeps.'
  ruling: Case harness_json_report_test::json.jitter_series decides the entry series fold and the open
    jitter key.
- master_id: SG-HARN-EXECUTION-448
  unit: 7
  text: The document root's `x-order` shall stay unchanged, and the `jitter` object's `x-order`
  reason: 'Split fragment: the sentence joins the unchanged document root x-order to the jitter object
    x-order that the schema edit extends. The document order stands in SG-HUNT-CORE-097 and the jitter
    keys in SG-HARN-EXECUTION-462.'
  ruling: Cases harness_json_schema_test::json.key_order and harness_json_report_test::json.jitter_series
    decide the document order and the jitter keys.
- master_id: SG-HARN-EXECUTION-452
  unit: 0
  text: 'Before its window, on its own probe cpu, the run shall find the work count that puts one unit
    near its target: 1 us for FWQ, and one thousandth of the quantum for FTQ.'
  reason: 'Condensed restatement: the sentence names the calibration targets, 1 us for FWQ and one thousandth
    of the quantum for FTQ, before the window. SG-HARN-EXECUTION-452 states the same calibration search
    with its bound.'
  ruling: Case harness_fwq_ftq_test::fwq_calibration decides the calibration target and the bounded search.
- master_id: SG-HARN-EXECUTION-452
  unit: 2
  text: counts 1 through 16,777,216, then narrow by bisection in at most 24 steps, each trial reading
    the probe's own time source twice around the body.
  reason: 'Condensed restatement: the sentence gives the doubling and bisection steps and the twice-around-the-body
    time read. SG-HARN-EXECUTION-452 states the same search within 98 reads.'
  ruling: Case harness_fwq_ftq_test::fwq_calibration decides the doubled and bisected search.
- master_id: SG-HARN-EXECUTION-454
  unit: 3
  text: The standing 1,024-read measurement pass shall run for every method, because it sets `loopPeriodNs`
    and the default threshold rule, so a scripted FWQ series carries the calibration prefix, then 1,024
    pass stamps, then one stamp per unit, then one tail stamp.
  reason: 'Condensed restatement: the sentence keeps the standing 1024-read measurement pass for every
    method because it sets loopPeriodNs and the default threshold. The pass stands in SG-HARN-EXECUTION-454
    and the series case reads its result.'
  ruling: Case harness_fwq_ftq_test::fwq_series_stats decides the series that the measurement pass feeds.
- master_id: SG-HARN-EXECUTION-459
  unit: 1
  text: The step shall stand at the median unit time of the kept FWQ series in nanoseconds, and the resample
  reason: 'Condensed restatement: the sentence fixes the resample step at the median unit time of the
    kept FWQ series in nanoseconds. SG-HARN-EXECUTION-459 states the resampled series and its pure transform.'
  ruling: Case harness_spectrum_test::spectrum.transform decides the spectrum input and its resample step.
- master_id: SG-HARN-EXECUTION-460
  unit: 3
  text: One bin shall mean one frequency bin of the transform, `1 / (N x Ts)`, so the tolerance of a planted
    period `P` stands at `P^2 / (N x Ts)`.
  reason: 'One-time formula evidence: the sentence derives the frequency bin and the planted-period tolerance
    from N and Ts. The transform behavior stands in SG-HARN-EXECUTION-459 and SG-HARN-EXECUTION-460.'
  ruling: Case harness_spectrum_test::spectrum.periods decides the reported periods and their bins.
- master_id: SG-HARN-EXECUTION-460
  unit: 6
  text: The transform shall cost `N x N/2` complex multiply-adds, four real each
  reason: 'Complexity evidence: the sentence states the transform cost as N x N/2 complex multiply-adds.
    The transform contract stands in SG-HARN-EXECUTION-459, and the cost figure records one implementation.'
  ruling: Case harness_spectrum_test::spectrum.transform decides the transform result.
- master_id: SG-HARN-EXECUTION-460
  unit: 7
  text: The transform shall build each bin's sine and cosine by recurrence with no library call in the
    inner loop, and
  reason: "Implementation detail: the sentence asks the transform to build each bin sine and cosine by recurrence with no library call in the inner loop. The transform contract for unit 7 stands in SG-HARN-EXECUTION-459 and fixes no construction order."
  ruling: Case harness_spectrum_test::spectrum.transform decides the transform bins that the recurrence
    fills.
- master_id: SG-HARN-EXECUTION-460
  unit: 9
  text: The transform shall build each bin's sine and cosine by recurrence with no library call in the
    inner loop
  reason: "Unit 9 is the split fragment repeating the recurrence implementation detail for sine and cosine with no library call in the inner loop; the transform contract for unit 9 stands in SG-HARN-EXECUTION-459 and fixes no construction order."
  ruling: SG-HARN-EXECUTION-459 and case harness_spectrum_test::spectrum.transform decide the transform
    bins; the recurrence fragment adds no separate rule.
- master_id: SG-HARN-EXECUTION-463
  unit: 8
  text: The noise-based strict refusal shall fire in the pre-check phase, after the pre-check window ends
    and before the batch's first run, on a probe cpu whose noise fraction stands at or above the `noise=`
    threshold, with one line and exit status 2.
  reason: 'Condensed restatement: the sentence places the strict noise refusal in the pre-check phase
    before the batch first run, on a probe cpu at or above the noise threshold. SG-HARN-EXECUTION-463
    states the strict refusal and its exit.'
  ruling: Case harness_compare_test::compare.jitter_fields decides the jitter field table and the strict
    refusal.
- master_id: SG-HARN-EXECUTION-465
  unit: 0
  text: The main page shall carry one section of at most 25 lines that teaches the two methods, their
    keys and the calibration disclosure, with its quick-reference rows.
  reason: 'Documentation lane step: the sentence plans a 25-line main-page section that teaches the two
    methods, their keys and the calibration disclosure. The section shape stands in SG-DOC-MAINPAGE-010
    and the cap in SG-HARN-EXECUTION-169.'
  ruling: Cases foundation_docs::mainpage.section_shape and rdct_product_cases::product.drift.sections
    decide the section shape and the cap.
- master_id: SG-HARN-EXECUTION-465
  unit: 1
  text: 'The page stands at 1004 lines against the cap, so the lane shall shorten the quoted regions inside
    the three jitter sections it owns, `Jitter probe`, `Host noise pre-check` and `Noise tracer`: a marked
    region is the floor of a section, so a shorter region is the trim.'
  reason: 'Lane bookkeeping: the sentence records the page at 1004 lines against the cap and plans to
    shorten the quoted regions inside the three jitter sections. The line counts are one-time branch readings,
    and the cap rule stands in SG-HARN-EXECUTION-125.'
  ruling: Cases foundation_docs::mainpage.section_line_cap and rdct_product_cases::product.drift.sections
    decide the line cap and the drift check.
- master_id: SG-HARN-EXECUTION-467
  unit: 1
  text: The suite shall test the transform as a pure function on a pure tone, on two tones, on a constant
    series, on one sample, and on a series at the cap.
  reason: 'Test-design instruction: the sentence lists the pure-tone, two-tone, constant, one-sample and
    capped series shapes that the spectrum suite drives. SG-HARN-EXECUTION-467 states the scripted series,
    and the suite case covers the shapes.'
  ruling: Case rdct_product_cases::product.tests.spectrum_suite decides the spectrum test shapes.
- master_id: SG-HARN-EXECUTION-469
  unit: 0
  text: 'The results directory shall carry the acceptance runs on the lane host before the lane closes:
    FWQ and FTQ on one idle cpu per L3 group, 10 s each, with and without a load on a sibling cpu.'
  reason: 'Lane evidence step: the sentence plans the FWQ and FTQ acceptance runs on the lane host before
    the lane closes. The host runs are evidence of one machine, and the acceptance record fields stand
    in SG-HARN-EXECUTION-668.'
  ruling: Case rdct_migrated_cases::migrated.acceptance.commands decides the acceptance run commands.
- master_id: SG-HARN-EXECUTION-454
  unit: 0
  text: The probe shall repeat one fixed unit of work, the calibrated loop body closed on `sg::doNotOptimize`,
    and
  reason: The master sentence splits at `and`; this arm is the fixed `sg::doNotOptimize` unit. SG-HARN-EXECUTION-454
    states that unit and SG-HARN-EXECUTION-452 states the calibration that sets it before the window.
  ruling: Case harness_fwq_ftq_test::fwq_calibration decides the calibration and the fixed unit repeat.
- master_id: SG-HARN-EXECUTION-459
  unit: 0
  text: 'The run shall read a plain DFT over the series: the FTQ count series, or the FWQ time series
    resampled to a fixed step.'
  reason: The master sentence splits at the colon; this arm is the plain DFT over the FTQ counts or the
    resampled FWQ times. SG-HARN-EXECUTION-459 states the DFT and SG-HARN-EXECUTION-459.1 states the resample
    step that fixes the bin width.
  ruling: Case harness_spectrum_test::spectrum.transform decides the DFT and case harness_spectrum_test::spectrum.resample
    decides the step.
- master_id: SG-HARN-EXECUTION-461
  unit: 1
  text: The console shall spell the method in lower case, `tsc`, `fwq` and `ftq`, the words the value
    takes, and the JSON
  reason: The master sentence splits at the conjunction; this arm is the console and JSON spelling of
    the method. SG-HARN-EXECUTION-461 states lower-case console and upper-case JSON, and SG-HARN-EXECUTION-443
    states the accepted tsc, fwq and ftq words.
  ruling: Case harness_jitter_window_test::jitter.series_console decides the lower-case console method.
- master_id: SG-HARN-EXECUTION-462
  unit: 6
  text: The resample step and the point count shall ride each cpu's series item.
  reason: 'The master sentence splits the resample step from the series item: SG-HARN-EXECUTION-459.1
    states the median resample step, and SG-HARN-EXECUTION-462.1 states the per-cpu series item and its
    point readings.'
  ruling: Case harness_spectrum_test::spectrum.resample decides the step and case harness_json_load_test::json.jitter_series_load
    decides the series item.
- master_id: SG-HARN-EXECUTION-462
  unit: 2
  text: Each benchmark entry's standing `jitter` object shall gain the same `series` array, folded over
    that benchmark's timed windows on the carrier `BenchmarkResult::jitterFolds`, with no `method` key
    and no `periods` key, and `null`
  reason: The master sentence names the fold carrier and the entry series; SG-HARN-EXECUTION-462.1 states
    the entry fold that carries the same series, and SG-HARN-EXECUTION-462.4 states the default-run key
    set with none of the new keys. The C++ carrier name is an implementation detail of the fold.
  ruling: Case harness_json_load_test::json.jitter_series_load decides the entry fold and case harness_jitter_bytes_test::jitter.default_document
    decides the default key set.
- master_id: SG-HUNT-BUDGETS-001
  unit: 0
  text: When any job of `.github/workflows/ci.yml` compiles a tree, the workflow shall set build parallelism
    to the runner's cpu count in place of the fixed `-j 2` at all twenty sites PC-1 names.
  reason: The twenty-site edit inventory was the branch-time count; the lasting rule that build parallelism
    follows the runner cpu count stands in SG-HUNT-BUDGETS-301, whose gate rejects a job that passes a
    fixed value such as two.
  ruling: The build-parallelism rule survives in SG-HUNT-BUDGETS-301, and case
    rdct_migrated_cases::migrated.hunt.build_parallel rejects a fixed value such as two; the
    twenty-site count was branch-time inventory.
- master_id: SG-HUNT-BUDGETS-002
  unit: 0
  text: When any job runs `ctest`, the workflow shall set test parallelism to the runner's cpu count,
    with the coverage-lane exception of the requirement.
  reason: The coverage-lane exception is the lane that merges gcda files; the lasting test-parallelism
    rule and that exception stand in SG-HARN-EXECUTION-658 and SG-HUNT-BUDGETS-044, so the master sentence
    split across those two records.
  ruling: Case rdct_migrated_cases::migrated.ci.ctest_parallel decides SG-HARN-EXECUTION-658 and case
    rdct_product_cases::product.ci.coverage_parallel decides the coverage lane.
- master_id: SG-HUNT-BUDGETS-003
  unit: 0
  text: Where a test starts more than one thread, or a matrix cell starts more than one compile job, the
    registration shall set `PROCESSORS` to that count, so `ctest` never places more spinning threads on
    a runner than that runner has cpus.
  reason: The master sentence merges two registration cases. The thread case stands in SG-HUNT-BUDGETS-302
    and the matrix compile case stands in SG-HUNT-BUDGETS-316, so no separate requirement remains.
  ruling: SG-HUNT-BUDGETS-302 keeps the thread PROCESSORS rule; SG-HUNT-BUDGETS-316 keeps the matrix compile
    processors rule. Cases rdct_migrated_cases::migrated.hunt.registration_processors and
    rdct_migrated_cases::migrated.hunt.matrix_processors decide them. The master sentence merges two registration
    cases.
- master_id: SG-HUNT-BUDGETS-004
  unit: 0
  text: Where two tests share a cpu pin, a cpu reservation, a file or a device node, the registration
    shall set `RESOURCE_LOCK` on both
  reason: The lasting resource-lock rule stands in SG-HUNT-BUDGETS-303, which requires one matching RESOURCE_LOCK
    on both tests that share a pin, a file or a device node. A cpu reservation is a held cpu pin, so the
    same lock rule covers it.
  ruling: The resource-lock rule survives in SG-HUNT-BUDGETS-303, and case
    rdct_migrated_cases::migrated.hunt.registration_resource_lock requires a matching lock on both
    tests; a cpu reservation is a held pin.
- master_id: SG-HUNT-BUDGETS-004
  unit: 1
  text: following the `counters_trap_checked_out` precedent of `test/CMakeLists.txt:297`.
  reason: This arm cites the counters_trap_checked_out precedent at test/CMakeLists.txt:297. The precedent
    was the branch-time example; the lasting rule and its lock form stand in SG-HUNT-BUDGETS-303.
  ruling: Case rdct_migrated_cases::migrated.hunt.registration_resource_lock decides SG-HUNT-BUDGETS-303,
    and the precedent arm adds no second record.
- master_id: SG-HUNT-BUDGETS-009
  unit: 0
  text: Each job shall print `ccache -z` before its build and `ccache -s` after it, and the pull request
  reason: The demand that each job print ccache -z before and ccache -s after its build stands in SG-HARN-EXECUTION-659.
    The pull-request report of the hit rates was the branch-time evidence and is not a lasting requirement.
  ruling: The ccache -z and ccache -s per-job rule survives in SG-HARN-EXECUTION-659, and case
    rdct_migrated_cases::migrated.ci.ccache_stats checks the job commands; the pull-request hit-rate
    report was branch-time evidence.
- master_id: SG-HUNT-BUDGETS-009
  unit: 1
  text: Each job shall report those hit rates.
  reason: The hit-rate report was the branch-time evidence for the ccache counters. The lasting rule that
    every build job prints the counters before and after its build stands in SG-HARN-EXECUTION-659.
  ruling: Case rdct_migrated_cases::migrated.ci.ccache_stats decides SG-HARN-EXECUTION-659, where the
    hit-rate report is the printed statistics.
- master_id: SG-HUNT-BUDGETS-010
  unit: 0
  text: A cold-cache run and a warm-cache run of one commit shall give the same verdict in every job.
  reason: The cold-cache and warm-cache verdict equality stands in SG-HUNT-BUDGETS-326.1, which keeps
    the verdict unchanged after a cache restore miss. SG-HARN-EXECUTION-663 states the cold, warm and
    sanitizer verdict fields the record carries.
  ruling: The cold-cache and warm-cache verdict rule survives in SG-HUNT-BUDGETS-326.1, with fields
    in SG-HARN-EXECUTION-663, and case rdct_migrated_cases::migrated.hunt.cache_miss_verdict checks
    the restored-cache verdict.
- master_id: SG-HUNT-BUDGETS-011
  unit: 0
  text: '`CCACHE_BASEDIR` and `CCACHE_SLOPPINESS` shall stay unset in every CI job: `CCACHE_BASEDIR` hands
    the compiler relative paths, which changes `__FILE__`, `std::source_location` and the source paths
    written into a `.gcno` file.'
  reason: The lasting ban on CCACHE_BASEDIR and CCACHE_SLOPPINESS in every job stands in SG-HUNT-BUDGETS-306.
    The __FILE__ and gcno rationale was the explanation in the master text, not a second rule.
  ruling: The CCACHE_BASEDIR and CCACHE_SLOPPINESS ban survives in SG-HUNT-BUDGETS-306, and case
    rdct_migrated_cases::migrated.hunt.ci_env_unset rejects those settings in a job; the __FILE__ and
    gcno text explains the ban.
- master_id: SG-HUNT-BUDGETS-013
  unit: 0
  text: The `ci-ubuntu` preset shall keep the inheritance master has, because `dbc-gate` (`ci.yml:689`)
    and `prose-lint` (`ci.yml:752`) configure it.
  reason: The inheritance list that the dbc-gate and prose-lint jobs configure stands in SG-HUNT-BUDGETS-308.
    The ci.yml line numbers were the branch-time sites of those two jobs.
  ruling: The ci-ubuntu inheritance list survives in SG-HUNT-BUDGETS-308, and case
    rdct_migrated_cases::migrated.hunt.preset_ci_ubuntu configures the dbc-gate and prose-lint jobs;
    the ci.yml line numbers were branch-time sites.
- master_id: SG-HUNT-BUDGETS-014
  unit: 0
  text: 'The `test` job shall configure `ci-ubuntu-test` and keep every step it holds today apart from
    the analyzer build: the analyzer install, the install-tree and package audits, the standalone example
    link manifest, the vendored pmu-events integrity check and `ctest`.'
  reason: The changed test job steps stand in SG-HUNT-BUDGETS-309, which names the install-tree audit,
    the package audit, the example link manifest and the vendored pmu-events check. The analyzer install
    and ctest steps were standing steps that the change left in place, so no lasting clause remains for
    them.
  ruling: The changed test-job steps survive in SG-HUNT-BUDGETS-309, and case
    rdct_migrated_cases::migrated.hunt.job_test_steps checks the install-tree audit, package audit,
    link manifest and pmu-events check; the analyzer install and ctest were standing steps.
- master_id: SG-HUNT-BUDGETS-015
  unit: 0
  text: A job named `static-analysis` shall configure `ci-ubuntu` and build the tree, so the same translation
    units reach both analyzers under the same Release flags by construction.
  reason: The static-analysis job that configures ci-ubuntu and builds the tree stands in SG-HUNT-BUDGETS-310.
    The same-flags argument was the rationale for that job, not a second requirement.
  ruling: The static-analysis job rule survives in SG-HUNT-BUDGETS-310, and case
    rdct_migrated_cases::migrated.hunt.job_static_analysis configures ci-ubuntu and builds under
    Release flags; the same-flags argument was rationale only.
- master_id: SG-HUNT-BUDGETS-018
  unit: 0
  text: '`static-analysis` shall shard its target list across two or three runners that together read
    every unit the requirement covers (D-1).'
  reason: The two-or-three-shard rule for the static-analysis target list stands in SG-HUNT-BUDGETS-313.
    The demand that the shards together read every unit stands in SG-HARN-EXECUTION-678, which requires
    the analyzer unit set to equal master's.
  ruling: SG-HUNT-BUDGETS-313 keeps the analyzer shard-count rule; SG-HARN-EXECUTION-678 keeps the unit-set
    equality. Cases rdct_migrated_cases::migrated.hunt.analyzer_shards and
    rdct_migrated_cases::migrated.analyzer.unit_set decide them. The sentence joins two demands.
- master_id: SG-HUNT-BUDGETS-019
  unit: 0
  text: The matrix shall register one `ctest` entry per cell of `tools/dbc/semantics_matrix.sh:323-326`
    and one for the observe probe of `:330`, five entries in all.
  reason: The five matrix entries at tools/dbc/semantics_matrix.sh:323-330 are the branch-time count and
    sites. The lasting rule that one entry stands per matrix cell and one for the observe probe is SG-HUNT-BUDGETS-314.
  ruling: The five matrix entries rule survives in SG-HUNT-BUDGETS-314, and case
    rdct_migrated_cases::migrated.hunt.matrix_entries checks one entry per cell plus the observe
    probe; the script lines were the branch-time count.
- master_id: SG-HUNT-BUDGETS-020
  unit: 0
  text: Each entry shall build into its own directory and take its `JOBS` value from a CMake value in
    place of `nproc` (`:60`).
  reason: The master sentence splits into the build directory rule and the JOBS value rule. SG-HUNT-BUDGETS-315
    states the own-directory rule and SG-HUNT-BUDGETS-316 states the PROCESSORS value from JOBS, so no
    separate requirement remains.
  ruling: SG-HUNT-BUDGETS-315 keeps the own-directory matrix rule; SG-HUNT-BUDGETS-316 keeps the PROCESSORS from
    JOBS rule. Cases rdct_migrated_cases::migrated.hunt.matrix_directory and
    rdct_migrated_cases::migrated.hunt.matrix_processors decide them. The sentence splits into two rules.
- master_id: SG-HUNT-BUDGETS-022
  unit: 0
  text: Each entry shall keep every check of the cell it comes from, and the probe sources
  reason: The rule that each matrix entry keeps every check of its cell stands in SG-HUNT-BUDGETS-317.
    The probe sources were the branch-time detail of the observe entry.
  ruling: The matrix check preservation rule survives in SG-HUNT-BUDGETS-317, and case
    rdct_migrated_cases::migrated.hunt.matrix_checks keeps every cell check; the probe sources were
    branch-time detail.
- master_id: SG-HUNT-BUDGETS-023
  unit: 0
  text: A CMake value shall decide registration.
  reason: The CMake value that decides matrix registration and the lane rule stand in SG-HUNT-BUDGETS-318.
    The value is the lane field the gate reads.
  ruling: The matrix-registration lane value rule survives in SG-HUNT-BUDGETS-318, and case
    rdct_migrated_cases::migrated.hunt.matrix_lane_value reads the lane field; the CMake value is that
    field.
- master_id: SG-HUNT-BUDGETS-023
  unit: 1
  text: It shall be set for the `test`, `test-rocky` and `tsan` lanes and left unset for `coverage` and
    `sanitize`, and each of the three registering lanes
  reason: The three registering lanes and the two lanes that leave the value unset stand in SG-HUNT-BUDGETS-318.
    The lane list is the gate input, not a separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.matrix_lane_value decides SG-HUNT-BUDGETS-318 for the
    lane list.
- master_id: SG-HUNT-BUDGETS-025
  unit: 0
  text: Every test entry shall carry exactly one label from one list in `test/CMakeLists.txt`, `quick`
    or `slow`, with `quick` as the default and a written reason beside each `slow` entry.
  reason: The one-label rule with quick as the default and a written reason on each slow entry stands
    in SG-HUNT-BUDGETS-320. The list site test/CMakeLists.txt was the branch-time location.
  ruling: The one-label rule with quick default and slow reason survives in SG-HUNT-BUDGETS-320, and
    case rdct_migrated_cases::migrated.hunt.tier_one_label checks each entry; test/CMakeLists.txt was
    branch-time location.
- master_id: SG-HUNT-BUDGETS-026
  unit: 0
  text: A test named `test_tier_labels` shall read `ctest -N -L quick` and `ctest -N -L slow` and fail
    when the two lists overlap or when their union leaves out an entry of `ctest -N`.
  reason: The tier check that fails on an overlap or a missing entry stands in SG-HUNT-BUDGETS-321. The
    test name test_tier_labels and the two ctest commands were the branch-time implementation.
  ruling: The tier overlap check survives in SG-HUNT-BUDGETS-321, and case
    rdct_migrated_cases::migrated.hunt.tier_lists reads the ctest quick and slow lists; the test name
    and commands were branch-time implementation.
- master_id: SG-HUNT-BUDGETS-031
  unit: 1
  text: keeping every lower value master sets.
  reason: The rule that a higher timeout keeps every lower value stands in SG-HUNT-BUDGETS-324.1. The
    master value was the branch-time default rather than a separate ceiling.
  ruling: The timeout lower-value preservation rule survives in SG-HUNT-BUDGETS-324.1, and case
    rdct_migrated_cases::migrated.hunt.timeout_keep_lower keeps every lower master value; the master
    value was branch-time default.
- master_id: SG-HUNT-BUDGETS-032
  unit: 0
  text: Each exception shall be listed in that same function with its reason and the measured per-lane
    number
  reason: The exception row with its reason and measured per-lane number stands in SG-HARN-EXECUTION-660.
    The same-function wording was the branch-time site of the list.
  ruling: The exception row fields rule survives in SG-HARN-EXECUTION-660, and case
    rdct_migrated_cases::migrated.budget.exception_fields checks the reason and measured per-lane
    number; the same-function wording was branch-time site.
- master_id: SG-HUNT-BUDGETS-033
  unit: 0
  text: No test entry shall exceed its budget in any job.
  reason: The rule that an entry timeout equals its budget row stands in SG-HUNT-BUDGETS-325. The per-job
    budget frame is the input to that gate.
  ruling: The entry timeout matching its budget row survives in SG-HUNT-BUDGETS-325, and case
    rdct_migrated_cases::migrated.hunt.budget_rows checks the per-job budget frame; the frame is the
    gate input.
- master_id: SG-HUNT-BUDGETS-034
  unit: 2
  text: No `ctest` line shall raise a `timeout-minutes` value
  reason: The ban on a timeout-minutes value in a ctest line stands in SG-HUNT-BUDGETS-334.1. The gate
    rejects the job-level ceiling as it rejects the command flag.
  ruling: The ban on timeout-minutes in a ctest line survives in SG-HUNT-BUDGETS-334.1, and case
    rdct_migrated_cases::migrated.hunt.no_job_timeout rejects the job-level ceiling; the gate also
    rejects the command flag.
- master_id: SG-HUNT-BUDGETS-034
  unit: 4
  text: No `ctest` line shall pass because a ceiling moved (the requirement).
  reason: The rule that no ctest line passes because a ceiling moved stands in SG-HUNT-BUDGETS-334.2.
    The parenthetical reference to the requirement was the master source note.
  ruling: The no-pass-by-ceiling-move rule survives in SG-HUNT-BUDGETS-334.2, and case
    rdct_migrated_cases::migrated.hunt.ceiling_move rejects a ctest line passing because a ceiling
    moved; the parenthetical was a master source note.
- master_id: SG-HUNT-BUDGETS-037
  unit: 0
  text: Every run shall record the time of each install step, and a cache restore miss
  reason: The install-time record stands in SG-HUNT-BUDGETS-326. The cache restore miss verdict stands
    in SG-HUNT-BUDGETS-326.1, which keeps the verdict unchanged with and without the cache.
  ruling: SG-HUNT-BUDGETS-326 keeps the install-time record; SG-HUNT-BUDGETS-326.1 keeps the cache-restore-miss
    verdict. Cases rdct_migrated_cases::migrated.hunt.install_time and
    rdct_migrated_cases::migrated.hunt.cache_miss_verdict decide them. The record sentence joins two rules.
- master_id: SG-HUNT-BUDGETS-040
  unit: 0
  text: Coverage shall hold 100% lines and 100% branches with the `brace` filter in place and no waiver.
  reason: The absolute 100 percent branch demand was replaced by the 21-row branch allowance, and the
    no-waiver rule stands in SG-HARN-COMPARISON-015. The brace filter is the documented lcov tool rule
    at cmake/coverage.cmake:109, not a second requirement.
  ruling: Case rdct_store_gate::coverage_branch_allowance decides the branch allowance and case rdct_product_cases::product.coverage.no_exclusions
    decides the no-exclusion rule.
- master_id: SG-HUNT-BUDGETS-040
  unit: 1
  text: No `LCOV_EXCL` marker shall be added, and `cmake/coverage.cmake`
  reason: The ban on a new LCOV_EXCL marker stands in SG-HARN-COMPARISON-015, and SG-HARN-EXECUTION-608
    keeps the summed marker count at 84. The cmake/coverage.cmake path was the branch-time site of the
    capture command.
  ruling: SG-HARN-COMPARISON-015 keeps the no-new-marker ban; SG-HARN-EXECUTION-608 keeps the summed marker count of
    84. Cases rdct_product_cases::product.coverage.no_exclusions and rdct_product_cases::product.marker.count_84
    decide them. The coverage.cmake path was branch-time site.
- master_id: SG-HUNT-BUDGETS-040
  unit: 2
  text: No `LCOV_EXCL` marker shall keep the capture command master has after the reverts, so no `--ignore-errors`
    entry grows.
  reason: The capture command keeps no ignore-errors entry, and the ban on a new marker stands in SG-HARN-COMPARISON-015.
    The master revert history was the branch-time account of that command.
  ruling: The no-new-exclusion-marker rule survives in SG-HARN-COMPARISON-015, and case
    rdct_product_cases::product.coverage.no_exclusions checks the capture command; the master revert
    history was branch-time account.
- master_id: SG-HUNT-BUDGETS-041
  unit: 0
  text: The extract command, the summary command and `genhtml` shall gain no ignore class, on the record
    of the residual table row for `45d5e42`, `f82406e` and `b0d0f9b`.
  reason: The extract, summary and genhtml commands gain no ignore class, and SG-HARN-COMPARISON-015 adds
    no exclusion setting. The residual-table rows for the named commits were the branch-time evidence.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides SG-HARN-COMPARISON-015 for the
    three coverage commands.
- master_id: SG-HUNT-BUDGETS-046
  unit: 0
  text: Each sanitizer job shall run every test entry it runs today, apart from the matrix entries D-5
    moves.
  reason: The rule that each sanitizer job runs every test entry stands in SG-HUNT-BUDGETS-330. The matrix
    entries that D-5 moves are the one-time exception the branch applied.
  ruling: The sanitizer-job test coverage rule survives in SG-HUNT-BUDGETS-330, and case
    rdct_migrated_cases::migrated.hunt.sanitizer_entries runs every test entry except the D-5 matrix
    moves; those moves were the branch-time exception.
- master_id: SG-HUNT-BUDGETS-048
  unit: 3
  text: no `--repeat until-pass`.
  reason: The no-repeat rule stands in SG-HUNT-BUDGETS-304, which fails an entry whose command carries
    repeat until-pass. This master fragment names the same selector and adds no separate rule.
  ruling: The no-repeat rule survives in SG-HUNT-BUDGETS-304, and case
    rdct_migrated_cases::migrated.hunt.registration_no_repeat rejects a repeat until-pass selector;
    this fragment names the same selector.
- master_id: SG-HUNT-BUDGETS-049
  unit: 0
  text: Both analyzers shall read every translation unit they read today, under the same configuration,
    flags and header filter (PC-4, D-13), and the sorted finding list of the branch
  reason: The rule that both analyzers read the same translation unit set as master stands in SG-HARN-EXECUTION-678.
    The configuration, flags and header filter were the branch-time conditions that defined that set,
    and the sorted finding list is a branch-time acceptance artifact.
  ruling: The analyzers unit-set rule survives in SG-HARN-EXECUTION-678, and case
    rdct_migrated_cases::migrated.analyzer.unit_set checks the configuration and header filter; the
    sorted finding list was branch-time artifact.
- master_id: SG-HUNT-BUDGETS-049
  unit: 1
  text: Both analyzers shall equal master's.
  reason: The equality of the branch finding lists to master's was branch-time acceptance evidence. The
    lasting record rule that both finding lists and the throwaway branch stand in the record is SG-HARN-EXECUTION-662.
  ruling: The finding-list and throwaway-branch record rule survives in SG-HARN-EXECUTION-662, and
    case rdct_migrated_cases::migrated.analyzer.finding_lists checks the equality; the branch
    acceptance evidence was one-time.
- master_id: SG-HUNT-BUDGETS-050
  unit: 0
  text: The `## Quick start` section of `README.md` shall name the two tiers and `tools/ci/prepush.sh`
    in 25 lines or fewer, with the command block and the step map on a page of `docs/pages/` the section
    links.
  reason: The quickstart section that names the two tiers and tools/ci/prepush.sh in 25 lines or fewer
    stands in SG-HUNT-BUDGETS-332. The command block and step map were the page detail the branch added.
  ruling: The quickstart contract survives in SG-HUNT-BUDGETS-332, and case
    rdct_migrated_cases::migrated.hunt.quickstart_contract checks the two tiers and prepush script in
    25 lines; the command block and step map were page detail.
- master_id: SG-HUNT-BUDGETS-051
  unit: 0
  text: The pull request shall carry a table of each job's wall time and each build and test step time,
    before (run 39708015373 and the re-measured run of section B) and after (the last run of the branch),
    each read with `gh`.
  reason: The timing record with each warm run, the cold run and the install time stands in SG-HARN-EXECUTION-661.
    The named run ids and the pull-request table were the branch-time evidence.
  ruling: The timing record rule survives in SG-HARN-EXECUTION-661, and case
    rdct_migrated_cases::migrated.budget.timing_fields checks the warm, cold and install times; the
    run ids and PR table were branch-time evidence.
- master_id: SG-HUNT-BUDGETS-052
  unit: 0
  text: 'The pull request shall report the median wall time of three master pushes and three pull-request
    pushes of the branch with a warm cache, the install-step time of each of those runs, one cold-cache
    run, and one run of the PR #47 head at the audit point with the slowest job named.'
  reason: 'The median of three warm runs, one cold run and the install times stands in SG-HARN-EXECUTION-661.
    The PR #47 audit point and the slowest job were the branch-time readings.'
  ruling: Case rdct_migrated_cases::migrated.budget.timing_fields decides SG-HARN-EXECUTION-661, and the
    median is the warm-run figure.
- master_id: SG-HUNT-BUDGETS-054
  unit: 0
  text: The pull request shall upload the sorted `file:line:check` finding lists of both analyzers from
    the last master run and from the branch as artifacts, and
  reason: The analyzer record with both finding lists stands in SG-HARN-EXECUTION-662. The uploaded artifacts
    and the last master run were the branch-time delivery of those lists.
  ruling: Case rdct_migrated_cases::migrated.analyzer.finding_lists decides SG-HARN-EXECUTION-662 for
    the uploaded lists.
- master_id: SG-HUNT-BUDGETS-054
  unit: 1
  text: The pull request shall show one throwaway branch where a single added `readability-identifier-naming`
    violation fails `static-analysis` on a warm cache.
  reason: The throwaway branch that fails static-analysis on one added violation stands in SG-HARN-EXECUTION-662.
    The warm cache and the single finding were the branch-time conditions of that run.
  ruling: Case rdct_migrated_cases::migrated.analyzer.finding_lists decides SG-HARN-EXECUTION-662, and
    the throwaway branch is its one added violation.
- master_id: SG-HUNT-BUDGETS-055
  unit: 0
  text: The pull request shall report one cold-cache run and two warm-cache runs of one commit with an
    equal verdict per job, and three `sanitize` and `tsan` runs at the full affinity of the runner.
  reason: The cold and warm verdict equality stands in SG-HUNT-BUDGETS-326.1, which keeps the verdict
    unchanged after a cache restore miss. The sanitizer run set stands in SG-HARN-EXECUTION-663, and the
    full affinity was the branch-time host condition.
  ruling: SG-HUNT-BUDGETS-326.1 keeps the cold and warm verdict equality; SG-HARN-EXECUTION-663 keeps the sanitizer
    run set. Cases rdct_migrated_cases::migrated.hunt.cache_miss_verdict and
    rdct_migrated_cases::migrated.cache.run_verdicts decide them. The full affinity was branch-time host condition.
- master_id: SG-HUNT-BUDGETS-060
  unit: 0
  text: 'Each commit shall carry a title of 50 characters or fewer, a body wrapped at 72 columns, and
    one footer block that names `Refs: the requirement` and then `Approved-by: OmO`, in that order.'
  reason: The commit title form stands in SG-FND-PROSE-009, the body wrap in SG-FND-PROSE-013, and the
    Refs footer in SG-HARN-EXECUTION-684. The Approved-by footer is the constitution's merge record.
  ruling: SG-FND-PROSE-009, SG-FND-PROSE-013 and SG-HARN-EXECUTION-684 keep the title, body wrap and requirement-ref
    rules. Cases prose_gate_fixtures::commit.title_form, prose_gate_fixtures::commit.body_wrap and
    rdct_migrated_cases::migrated.commit.requirement_ref decide them. The Approved-by footer is the constitution's
    merge record.
- master_id: SG-HARN-EXECUTION-466
  unit: 1
  text: 'No test shall read a clock: the series and the time edges come from the injected time source
    through `installTestReader` and the fake provider.'
  reason: The rule that execution tests neither sleep nor read a clock stands in SG-HARN-EXECUTION-466.1.
    The injected time source and the fake provider were the branch-time seam that supplied the series
    and its time edges.
  ruling: Case rdct_product_cases::product.hwlat.series_source decides SG-HARN-EXECUTION-466.1, and the
    case plants the clock read that rule refuses.
- master_id: SG-HARN-EXECUTION-477
  unit: 0
  text: '`FastContext` shall be move-only: the copy constructor and the copy assignment are deleted, and
    the move constructor and the move assignment transfer the descriptor, the mapping, and its length'
  reason: The move-only rule for FastContext stands in SG-HARN-EXECUTION-477, which transfers the descriptor,
    mapping, and length under enforced move contracts. The deleted copy operations are the compile-time
    form of that one rule, checked by a static_assert in the test translation unit.
  ruling: Case counters_linux_pmu_seam_test::move.construction decides SG-HARN-EXECUTION-477, and its
    translation unit holds the static_assert that deletes the copy operations.
- master_id: SG-HARN-EXECUTION-491
  unit: 0
  text: Line and branch coverage shall stay at 100% under the gate as it stands on the base, with the
    exclusion allowance at 21
  reason: The 100 percent line and branch coverage gate stands in SG-CNT-COLLECTION-137, and the 21-row
    allowance stands in SG-HARN-COMPARISON-011.1. The base reading and the unchanged gate were the branch-time
    conditions of that run.
  ruling: SG-CNT-COLLECTION-137 keeps the 100 percent coverage gate; SG-HARN-COMPARISON-011.1 keeps the 21-row
    allowance. Cases rdct_migrated_cases::migrated.coverage.touched_scope and
    rdct_store_gate::coverage_branch_allowance decide them. The base reading was branch-time condition.
- master_id: SG-HARN-EXECUTION-494
  unit: 1
  text: 'follow the repository''s commit template (title at 50 characters or fewer, a why-body wrapped
    at 72 columns, footer block `Refs: the requirement` then `Approved-by: OmO`), and the branch'
  reason: The commit title form stands in SG-FND-PROSE-009, the body wrap in SG-FND-PROSE-013, and the
    footer order in SG-FND-PROSE-025. The template sentence was the branch-time checklist for those standing
    gate rules.
  ruling: SG-FND-PROSE-009, SG-FND-PROSE-013 and SG-FND-PROSE-025 keep the title, body wrap and footer-order rules.
    Cases prose_gate_fixtures::commit.title_form, prose_gate_fixtures::commit.body_wrap and
    rdct_migrated_cases::migrated.commit.footer decide them. The template sentence was a branch-time checklist.
- master_id: SG-HARN-EXECUTION-494
  unit: 2
  text: Every commit shall stay linear through rebase only.
  reason: The rule that master history stays linear stands in SG-HARN-EXECUTION-683, which rejects a branch
    that rewrites master history. Rebase only was the branch-time means of keeping that line.
  ruling: Case rdct_migrated_cases::migrated.history.rewrite decides SG-HARN-EXECUTION-683.
- master_id: SG-HARN-EXECUTION-448
  unit: 5
  text: The standing `required` lists shall stay as they are, so a `FWQ` or `FTQ` run writes `mode`, `cpus`
    and `disclosure` as today, `thresholdNs` and `loopPeriodNs` as the standing default rule measured
    them, `droppedGaps` 0, and one `stats` item per probe cpu with the 16 gap fields at 0.
  reason: The unchanged required key set and the sixteen-field stats item stand in SG-HARN-EXECUTION-453,
    and the master-identical default-run document stands in SG-HARN-EXECUTION-462.4. The stated fill values
    were the branch-time compatibility check that the standing key set stayed the same.
  ruling: Case harness_jitter_window_test::jitter.root_stats decides SG-HARN-EXECUTION-453, and case harness_jitter_bytes_test::jitter.default_document
    decides SG-HARN-EXECUTION-462.4.
- master_id: SG-HARN-EXECUTION-448
  unit: 21
  text: 'Each nested object shall stand closed with its own `x-order`, `required` and `"additionalProperties":
    false`, the shape the standing `stats` item carries.'
  reason: Unit 21 repeats the schema-shape fragment requiring nested objects closed with x-order, required,
    and additionalProperties false; the shape stands in SG-HARN-EXECUTION-462 and no separate requirement
    pins the repeated fragment.
  ruling: "SG-HARN-EXECUTION-462 and case harness_json_report_test::json.jitter_series decide the jitter series items and nested objects; unit 21 adds no separate rule."
- master_id: SG-HARN-EXECUTION-448
  unit: 22
  text: The standing `required` lists shall stay as they are, so a `FWQ` or `FTQ` run writes `mode`, `cpus`
    and `disclosure` as today, `thresholdNs` and `loopPeriodNs` as the standing default rule measured
    them, `droppedGaps` 0, and one `stats` item per probe cpu with the 16 gap fields at 0.
  reason: Unit 22 repeats the branch-time compatibility check keeping required lists and the sixteen-field
    stats item; the lasting key set stands in SG-HARN-EXECUTION-453 and SG-HARN-EXECUTION-462.4.
  ruling: "SG-HARN-EXECUTION-453 and SG-HARN-EXECUTION-462.4 decide the unchanged required key set and default-run document."
- master_id: SG-HARN-EXECUTION-448
  unit: 23
  text: The per-benchmark `jitter` key shall keep its open shape, so no schema edit joins there.
  reason: Unit 23 repeats the schema-shape fragment keeping the per-benchmark jitter key open; the entry
    fold and open key stand in SG-HARN-EXECUTION-462 and no separate requirement pins the fragment.
  ruling: "SG-HARN-EXECUTION-462 and case harness_json_report_test::json.jitter_series decide the entry series fold and open jitter key."
- master_id: SG-HARN-EXECUTION-448
  unit: 24
  text: The document root's `x-order` shall stay unchanged, and the `jitter` object's `x-order`
  reason: Unit 24 repeats the split fragment joining the unchanged document root x-order to the jitter
    object x-order; the order stands in SG-HUNT-CORE-097 and jitter keys in SG-HARN-EXECUTION-462.
  ruling: "Cases harness_json_schema_test::json.key_order and harness_json_report_test::json.jitter_series decide the document order and jitter keys."
- master_id: SG-HARN-EXECUTION-462
  unit: 5
  text: '`JitterEntryFold` shall gain one run record with the method word, the way the requirement moved
    the harness `SOVERSION` when `ReportData` gained its graph member.'
  reason: The run record with the method word stands in SG-HARN-EXECUTION-462, and the SOVERSION bump
    for a changed record layout stands in SG-CNT-COLLECTION-164.1. The graph-member precedent was the
    branch-time citation for that standing version rule.
  ruling: SG-HARN-EXECUTION-462 keeps the run record with the method word; SG-CNT-COLLECTION-164.1 keeps the
    SOVERSION bump for a changed record layout. Cases harness_json_report_test::json.jitter_series and
    rdct_migrated_cases::migrated.version.soversion_rule decide them. The graph member was a branch-time precedent.
- master_id: SG-HARN-EXECUTION-463
  unit: 9
  text: 'In `mode=alongside` the method''s window runs while the batch records, so a refusal there would
    land after the record: the `strict` word shall keep its standing meaning, the noise figures'
  reason: The split fragment keeps the strict word's meaning through SG-HARN-EXECUTION-347, which fires
    the noise refusal only after the pre-check window, and through SG-HARN-EXECUTION-340, which runs no
    pre-check in alongside mode. The fragment's trailing noise phrase continues in the next fragment and
    is resolved there.
  ruling: SG-HARN-EXECUTION-347 keeps the strict pre-check refusal; SG-HARN-EXECUTION-340 keeps the alongside
    no-pre-check rule. Cases harness_precheck_test::precheck.strict and
    harness_jitter_cli_test::jitter.precheck_mode decide them. The trailing noise phrase continues in the next
    fragment.
- master_id: SG-HARN-EXECUTION-463
  unit: 10
  text: 'In `mode=alongside` the method''s window runs while the batch records, so a refusal there would
    land after the record: the `strict` word shall stand disclosed'
  reason: The disclosed noise figures stand in SG-HARN-EXECUTION-461 for the console block and SG-HARN-EXECUTION-464
    for the JSON record. The alongside window changes when the figures land, not whether the record discloses
    them.
  ruling: SG-HARN-EXECUTION-461 keeps the disclosed noise figures for the console block; SG-HARN-EXECUTION-464 keeps
    the disclosed noise figures for the JSON record. Cases harness_fwq_ftq_test::fwq_series_stats and
    harness_fwq_ftq_test::fwq_dropped decide them. The alongside window changes only when figures land.
- master_id: SG-HARN-EXECUTION-463
  unit: 12
  text: 'In `mode=alongside` the method''s window runs while the batch records, so a refusal there would
    land after the record: the `strict` word shall fire.'
  reason: This fragment drops the word no from the master sentence and reads as its opposite. The master
    clause says no noise gate shall fire in alongside mode, and that outcome stands in SG-HARN-EXECUTION-340,
    which runs no pre-check beside the batch, and in SG-HARN-EXECUTION-347, which places the gate in the
    pre-check phase.
  ruling: SG-HARN-EXECUTION-340 keeps the alongside no-noise-gate outcome; SG-HARN-EXECUTION-347 keeps the pre-check
    gate placement. Cases harness_jitter_cli_test::jitter.precheck_mode and harness_precheck_test::precheck.strict
    decide them. This fragment dropped the word no.
- master_id: SG-HARN-EXECUTION-465
  unit: 2
  text: The shared 17-line region shall split into complete top-level units, each quoted by the sections
    that name it.
  reason: The split of the shared quoted region was a branch-time documentation edit. The lasting section
    titles, the 25-line section cap, and the measured 1004-line page cap stand in SG-HARN-EXECUTION-169.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-169 and measures the
    page cap that the split preserved.
- master_id: SG-HARN-EXECUTION-467
  unit: 2
  text: 'The suite shall also cover the truncation arms: a 70,000-sample series, where the transform reads
    the last 65,536 points and discloses 4,464 skipped points'
  reason: The truncation and six-tone arms stand in the coverage rule of SG-HARN-EXECUTION-467.1, and
    the kept-point count and skipped disclosure stand in SG-HARN-EXECUTION-460. The named series lengths
    and the 4,464 figure were the branch-time fixture values for those two rules.
  ruling: SG-HARN-EXECUTION-467.1 keeps the truncation and six-tone coverage rule; SG-HARN-EXECUTION-460 keeps the
    kept-point count and skipped disclosure. Cases rdct_product_cases::product.tests.spectrum_suite and
    harness_spectrum_test::spectrum.periods decide them. The series lengths and skipped figure were branch-time
    fixture values.
- master_id: SG-HARN-EXECUTION-467
  unit: 4
  text: One cap case shall stay at or below 4,096 points.
  reason: The cap case and the tone scenarios stand in the coverage rule of SG-HARN-EXECUTION-467.1. The
    4,096-point bound was the branch-time fixture size of the tone cases, not a separate product rule.
  ruling: Case rdct_product_cases::product.tests.spectrum_suite decides SG-HARN-EXECUTION-467.1 over the
    cap and tone scenarios.
- master_id: SG-HARN-EXECUTION-468
  unit: 1
  text: A run with no `method` key shall stand covered by a byte-identity check against an inline fixture
    of master's bytes, the shape `test/source/harness_noise_report_test.cpp :456-462` carries.
  reason: The master-identical default-run document stands in SG-HARN-EXECUTION-462.4. The inline fixture
    and the cited line range were the branch-time shape of that one check.
  ruling: Case harness_jitter_bytes_test::jitter.default_document decides SG-HARN-EXECUTION-462.4 over
    the no-method run.
- master_id: SG-HARN-EXECUTION-468
  unit: 2
  text: The check shall mask `schemaVersion`, the version figures, and the host-measured probe fields
    `loopPeriodNs`, `thresholdNs`, `runtimeNs`, `gapCount`, `gapsPerSecond`, `totalNs`, `totalPercent`
    and `droppedGaps`, plus the host-calibrated overhead floor the precedent masks, and each mask
  reason: The byte-identity rule that masks only the schema minor and version spans stands in SG-HARN-EXECUTION-462.4.
    The listed host-measured fields and the overhead floor were the branch-time mask set of that test.
  ruling: Case harness_jitter_bytes_test::jitter.default_document decides SG-HARN-EXECUTION-462.4 with
    the host fields masked.
- master_id: SG-HARN-EXECUTION-468
  unit: 3
  text: The check shall check that the span holds a number, the way `maskHostFloor` does.
  reason: The mask contract that each masked span holds a number stands in the byte-identity test that
    SG-HARN-EXECUTION-462.4 names. The maskHostFloor helper was the branch-time implementation of that
    check.
  ruling: Case harness_jitter_bytes_test::jitter.default_document decides SG-HARN-EXECUTION-462.4, and
    its mask helper checks the number.
- master_id: SG-HARN-EXECUTION-468
  unit: 4
  text: The same test shall check that a `tsc` run's standing console lines match the recorded bytes.
  reason: The standing tsc console lines and gap rule stand in SG-HARN-EXECUTION-463.5. The recorded bytes
    were the branch-time fixture of that check.
  ruling: Case harness_jitter_bytes_test::jitter.default_document decides SG-HARN-EXECUTION-463.5 over
    the tsc console lines.
- master_id: SG-HARN-EXECUTION-469
  unit: 1
  text: Each record shall name the host, the kernel, `CONFIG_HZ`, the L3 group, the commands, the exit
    codes, the calibration count, the measured unit time, the noise fraction, the `gaps=` value the run
    passed, the kept span in milliseconds, and the detected periods.
  reason: The record-field rules stand in SG-HARN-EXECUTION-680 for the kernel, L3 group and calibration
    count, and in SG-HARN-EXECUTION-648 for the commands and exit codes. CONFIG_HZ, the unit time, the
    noise fraction, the gaps value, the span and the periods were the branch-time fields of this acceptance
    record.
  ruling: SG-HARN-EXECUTION-680 keeps the host-field rules; SG-HARN-EXECUTION-648 keeps the command and exit-code
    record fields. Cases rdct_migrated_cases::migrated.acceptance.host_fields and
    rdct_migrated_cases::migrated.acceptance.record_fields decide them. The other listed fields were branch-time
    acceptance values.
- master_id: SG-HARN-EXECUTION-469
  unit: 2
  text: The script shall pass `gaps=131072` for FTQ and `gaps=10485760` for FWQ, so a 10 s window keeps
    every sample.
  reason: "The gap values were the branch-time inputs of the acceptance run that kept every sample. The lasting buffer rule for unit 2 stands in SG-HARN-EXECUTION-456, which presizes from gaps and discloses lost records above the cap."
  ruling: Case harness_jitter_probe_test::jitter.buffer_pre_size decides SG-HARN-EXECUTION-456 over the
    gap-sized buffer.
- master_id: SG-HARN-EXECUTION-469
  unit: 3
  text: 'The record shall stand one markdown file per script run, with one section per run: two methods,
    two L3 groups and two load states, eight sections, each naming the command line, the exit status and
    the captured output.'
  reason: "The one-file and eight-section shape was the branch-time layout of this acceptance record. The lasting record-field rule for unit 3 stands in SG-HARN-EXECUTION-648, which names the commands, exit codes, artifacts and run kind a record must carry."
  ruling: Case rdct_migrated_cases::migrated.acceptance.record_fields decides SG-HARN-EXECUTION-648 over
    the record shape.
- master_id: SG-HARN-EXECUTION-469
  unit: 4
  text: The window shall come from a named benchmark run with `--min-time=10` and `--repetitions=1`, and
    the load
  reason: The named benchmark window and its repetitions were the branch-time measurement recipe of this
    acceptance run. The lasting record rule that names the host, kernel and calibration stands in SG-HARN-EXECUTION-680.
  ruling: Case rdct_migrated_cases::migrated.acceptance.host_fields decides SG-HARN-EXECUTION-680 over
    the measured window.
- master_id: SG-HARN-EXECUTION-469
  unit: 5
  text: The window shall come from a busy loop pinned to the SMT sibling thread of the probe cpu
  reason: The pinned busy loop and the SMT sibling choice were the branch-time load recipe of this acceptance
    run. The lasting host record rule stands in SG-HARN-EXECUTION-680.
  ruling: Case rdct_migrated_cases::migrated.acceptance.host_fields decides SG-HARN-EXECUTION-680 over
    the loaded window.
- master_id: SG-HARN-EXECUTION-469
  unit: 9
  text: '`CONFIG_HZ` shall come from `/proc/config.gz`, then `/boot/config-$(uname -r)`, and the record'
  reason: CONFIG_HZ was a branch-time field of the acceptance record, read from the host configuration.
    The lasting record rule that names the kernel, L3 group and calibration count stands in SG-HARN-EXECUTION-680.
  ruling: Case rdct_migrated_cases::migrated.acceptance.host_fields decides SG-HARN-EXECUTION-680 over
    the host configuration.
- master_id: SG-HARN-EXECUTION-469
  unit: 10
  text: '`CONFIG_HZ` shall read `unknown` when both stand absent.'
  reason: The unknown fallback was the branch-time reading of an absent CONFIG_HZ in the acceptance record.
    The lasting record rule stands in SG-HARN-EXECUTION-680, which requires the kernel, L3 group and calibration
    count.
  ruling: Case rdct_migrated_cases::migrated.acceptance.host_fields decides SG-HARN-EXECUTION-680 over
    the absent configuration.
- master_id: SG-HARN-EXECUTION-469
  unit: 11
  text: Each record shall name the noise fraction
  reason: Unit 11 repeats the branch-time acceptance-record field for the noise fraction; the lasting
    record-field rules stand in SG-HARN-EXECUTION-680 and SG-HARN-EXECUTION-648 and no separate requirement
    pins the noise fraction field.
  ruling: "SG-HARN-EXECUTION-680 and SG-HARN-EXECUTION-648 and cases rdct_migrated_cases::migrated.acceptance.host_fields and migrated.acceptance.record_fields decide the acceptance record fields."
- master_id: SG-HARN-EXECUTION-469
  unit: 12
  text: Each record shall name the `gaps=` value the run passed
  reason: Unit 12 repeats the branch-time acceptance-record field for the `gaps=` value; the lasting record-field
    rules stand in SG-HARN-EXECUTION-680 and SG-HARN-EXECUTION-648 and no separate requirement pins the
    gaps field.
  ruling: "sg-harn-execution-680 and sg-harn-execution-648 and cases rdct_migrated_cases::migrated.acceptance.host_fields and migrated.acceptance.record_fields decide the acceptance record fields for unit 12; the gaps fragment adds no separate rule."
- master_id: SG-HARN-EXECUTION-469
  unit: 13
  text: Each record shall name the kept span in milliseconds
  reason: Unit 13 repeats the branch-time acceptance-record field for the kept span in milliseconds; the
    lasting record-field rules stand in SG-HARN-EXECUTION-680 and SG-HARN-EXECUTION-648 and no separate
    requirement pins the kept span field.
  ruling: "sg-harn-execution-680 and sg-harn-execution-648 and cases rdct_migrated_cases::migrated.acceptance.host_fields and migrated.acceptance.record_fields decide the acceptance record fields for unit 13; the kept-span fragment adds no separate rule."
- master_id: SG-HARN-EXECUTION-469
  unit: 14
  text: Each record shall name the detected periods
  reason: Unit 14 repeats the branch-time acceptance-record field for the detected periods; the lasting
    record-field rules stand in SG-HARN-EXECUTION-680 and SG-HARN-EXECUTION-648 and no separate requirement
    pins the detected periods field.
  ruling: "sg-harn-execution-680 and sg-harn-execution-648 and cases rdct_migrated_cases::migrated.acceptance.host_fields and migrated.acceptance.record_fields decide the acceptance record fields for unit 14; the detected-periods fragment adds no separate rule."
- master_id: SG-HARN-EXECUTION-469
  unit: 15
  text: The script shall pass `gaps=131072` for FTQ and `gaps=10485760` for FWQ, so a 10 s window keeps
    every sample.
  reason: "Unit 15 is the split clause repeating the branch-time gaps values that kept every sample; the lasting buffer rule for unit 15 stands in SG-HARN-EXECUTION-456, which presizes from gaps and discloses lost records above the cap."
  ruling: SG-HARN-EXECUTION-456 and case harness_jitter_probe_test::jitter.buffer_pre_size decide the
    gap-presized series buffer; the acceptance gap values add no separate rule.
- master_id: SG-HARN-EXECUTION-469
  unit: 16
  text: 'The record shall stand one markdown file per script run, with one section per run: two methods,
    two L3 groups and two load states, eight sections, each naming the command line, the exit status and
    the captured output.'
  reason: "Unit 16 is the split clause repeating the branch-time one-file and eight-section acceptance record layout; the lasting record-field rule for unit 16 stands in SG-HARN-EXECUTION-648, which names the commands, exit codes, artifacts and run kind a record must carry."
  ruling: SG-HARN-EXECUTION-648 and case rdct_migrated_cases::migrated.acceptance.record_fields decide
    the acceptance record fields; the markdown one-file layout adds no separate rule.
- master_id: SG-HARN-EXECUTION-469
  unit: 17
  text: The window shall come from a named benchmark run with `--min-time=10` and `--repetitions=1`, and
    the load
  reason: Unit 17 is the split clause repeating the branch-time named benchmark window and repetitions
    recipe; the lasting record rule stands in SG-HARN-EXECUTION-680, which names the kernel, L3 group
    and calibration count a host record must carry.
  ruling: "SG-HARN-EXECUTION-680 and case rdct_migrated_cases::migrated.acceptance.host_fields decide the host acceptance record fields for unit 17; the window recipe adds no separate rule."
- master_id: SG-HARN-EXECUTION-469
  unit: 18
  text: The window shall come from a busy loop pinned to the SMT sibling thread of the probe cpu
  reason: Unit 18 is the split clause repeating the branch-time pinned busy loop and SMT sibling load
    recipe; the lasting host record rule stands in SG-HARN-EXECUTION-680, which names the kernel, L3 group
    and calibration count a host record must carry.
  ruling: "SG-HARN-EXECUTION-680 and case rdct_migrated_cases::migrated.acceptance.host_fields decide the host acceptance record fields for unit 18; the pinned busy-loop load recipe adds no separate rule."
- master_id: SG-HARN-EXECUTION-469
  unit: 20
  text: Each record shall name the measured span
  reason: "Unit 20 is the split acceptance-run record field for the measured span; mapped SG-CNT-COLLECTION-018.3 case counters_recorder_test::recorder.first_to_last_fold observes the recorder endpoint fold span value seven for the measured span. The lasting recorder endpoint span rule is SG-CNT-COLLECTION-018.3, and the acceptance-run record fields closed with the 055 runs."
  ruling: SG-CNT-COLLECTION-018.3 and case counters_recorder_test::recorder.first_to_last_fold decide
    the recorder endpoint fold span; the acceptance measured-span fragment adds no separate rule.
- master_id: SG-HARN-EXECUTION-469
  unit: 23
  text: '`CONFIG_HZ` shall read `unknown` when both stand absent.'
  reason: Unit 23 is the split clause repeating the absent-CONFIG_HZ fallback of the branch-time acceptance
    record; the lasting host record rule stands in SG-HARN-EXECUTION-680, which requires the kernel, L3
    group and calibration count.
  ruling: "SG-HARN-EXECUTION-680 and case rdct_migrated_cases::migrated.acceptance.host_fields decide the host acceptance record fields for unit 23; the absent-configuration fallback adds no separate rule."
- master_id: SG-HARN-EXECUTION-471
  unit: 3
  text: One runnable example under `example/docs/` shall carry a fixed work quanta run and a fixed time
    quanta run, with its `.expected` file, and the shape gate
  reason: Unit 3 is the split clause repeating the branch-time work-quanta and time-quanta sample of the
    docs example; the lasting example rule stands in SG-HARN-EXECUTION-551 and the docs sample option
    agreement stands in SG-HARN-EXECUTION-673.
  ruling: Case foundation_docs::mainpage.example_program_source decides SG-HARN-EXECUTION-551 over the
    example program and expected file, and case rdct_migrated_cases::migrated.docs.sample_agreement decides
    SG-HARN-EXECUTION-673 over the docs sample options; the quanta runs add no separate rule.
- master_id: SG-HARN-EXECUTION-471
  unit: 0
  text: '`docs/pages/harness.md` shall carry the keys, the calibration lines, the series fields and the
    period lines beside the standing jitter section.'
  reason: The page's lasting shape, section titles and caps stand in SG-HARN-EXECUTION-169, and the keys
    and lines it taught are the printed figures of SG-HARN-EXECUTION-461 and the JSON record of SG-HARN-EXECUTION-453.
    The page content was the branch-time documentation deliverable of the feature.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-169, case harness_fwq_ftq_test::fwq_series_stats
    decides SG-HARN-EXECUTION-461, and case harness_jitter_window_test::jitter.root_stats decides SG-HARN-EXECUTION-453.
- master_id: SG-HARN-EXECUTION-471
  unit: 1
  text: One runnable example under `example/docs/` shall carry a fixed work quanta run and a fixed time
    quanta run, with its `.expected` file, and the shape gate
  reason: The runnable example with its expected file, docs target and shape-check entry stands in SG-HARN-EXECUTION-551.
    The gate that rejects a docs sample omitting a code option or key stands in SG-HARN-EXECUTION-673.
    The two quanta runs were the branch-time sample of that standing example rule.
  ruling: SG-HARN-EXECUTION-551 keeps the runnable example and expected file rule; SG-HARN-EXECUTION-673 keeps the
    sample shape gate. Cases foundation_docs::mainpage.example_program_source and
    rdct_migrated_cases::migrated.docs.sample_agreement decide them. The two quanta runs were branch-time sample.
- master_id: SG-HARN-EXECUTION-472
  unit: 0
  text: 'Six standing contracts shall move, each named by path: `contracts/cli-options.md` gains the `method`,
    `quantum`, `work` and `noise` keys and the head rule'
  reason: The six named contract files were the branch-time documents of the feature. The lasting rules
    they carried stand in SG-HARN-EXECUTION-443 for the method word, SG-HARN-EXECUTION-444 for the value
    keys, SG-HARN-EXECUTION-462.1 for the series document, SG-HARN-EXECUTION-463.1 for the rule names,
    and SG-HARN-EXECUTION-461.1 for the console lines.
  ruling: Case harness_jitter_cli_test::jitter.one_method decides SG-HARN-EXECUTION-443, case harness_jitter_cli_test::jitter.value_keys
    decides SG-HARN-EXECUTION-444, case harness_json_load_test::json.jitter_series_load decides SG-HARN-EXECUTION-462.1,
    case harness_jitter_window_test::jitter.series_fields decides SG-HARN-EXECUTION-463.1, and case harness_jitter_window_test::jitter.series_console
    decides SG-HARN-EXECUTION-461.1.
- master_id: SG-HARN-EXECUTION-473
  unit: 0
  text: The standing `tsc` path, the pre-check window of the requirement and the tracer of the requirement
    shall keep their behavior, their console lines and their JSON keys.
  reason: The tsc gap rule stands in SG-HARN-EXECUTION-463.5, the pre-check refusal stands in SG-HARN-EXECUTION-347,
    and the tracer block that keeps every standing pre-check line identical stands in SG-HUNT-CORE-179.
    The no-change sentence was the branch-time regression guard over those three rules.
  ruling: The tracing gap rule survives in SG-HARN-EXECUTION-463.5, the pre-check refusal in
    SG-HARN-EXECUTION-347, and the tracer block in SG-HUNT-CORE-179; cases
    harness_jitter_bytes_test::jitter.default_document, harness_precheck_test::precheck.strict and
    harness_noise_report_test::noise.report_block decide the three rules, and the no-change sentence
    was a regression guard.
- master_id: SG-HARN-EXECUTION-474
  unit: 3
  text: no `--omit-lines` entry
  reason: The no-omit-lines rule stands in the coverage gate of SG-HARN-COMPARISON-015, which adds no
    exclusion setting, and in SG-CNT-COLLECTION-124, which fails a rising exclusion count. The fragment
    repeats the first sentence of the master text.
  ruling: "Cases rdct_product_cases::product.coverage.no_exclusions and rdct_migrated_cases::migrated.coverage.marker_count decide the no-exclusion and rising-marker rules for unit 3, and registry records SG-HARN-COMPARISON-015 and SG-CNT-COLLECTION-124 carry them. This ruling covers master unit SG-HARN-EXECUTION-474 unit 3."
- master_id: SG-HARN-EXECUTION-474
  unit: 4
  text: no `--ignore-errors` entry and no `--remove` entry shall join
  reason: The no-ignore-errors and no-remove rule stands in the coverage gate of SG-HARN-COMPARISON-015,
    which adds no exclusion setting. The fragment is the second list item of the same sentence that unit
    3 opens.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides the no-lcov-setting rule for the
    ignore-errors and remove entries. This ruling covers master unit SG-HARN-EXECUTION-474 unit 4 for registry
    record SG-HARN-COMPARISON-015.
- master_id: SG-HARN-EXECUTION-474
  unit: 7
  text: no `--omit-lines` entry
  reason: This fragment repeats unit 3 from the second sentence of the master text. The lasting no-omit-lines
    rule stands in SG-HARN-COMPARISON-015 and SG-CNT-COLLECTION-124.
  ruling: "Cases rdct_product_cases::product.coverage.no_exclusions and rdct_migrated_cases::migrated.coverage.marker_count decide the repeated omit-lines fragment for unit 7, and registry records SG-HARN-COMPARISON-015 and SG-CNT-COLLECTION-124 carry them. This ruling covers master unit SG-HARN-EXECUTION-474 unit 7."
- master_id: SG-HARN-EXECUTION-474
  unit: 8
  text: no `--ignore-errors` entry and no `--remove` entry shall join only to reach a branch.
  reason: This fragment joins the second sentence's list to the branch-reach clause. The lasting rule
    that no exclusion setting joins stands in SG-HARN-COMPARISON-015, and the no-code-only-for-a-branch
    rule is the coverage gate's own 100 percent branch measure in SG-CNT-COLLECTION-137.
  ruling: Cases rdct_product_cases::product.coverage.no_exclusions and
    rdct_migrated_cases::migrated.coverage.touched_scope decide the no-exclusion and 100 percent branch rules. This
    ruling covers master unit SG-HARN-EXECUTION-474 unit 8 for registry records SG-HARN-COMPARISON-015 and
    SG-CNT-COLLECTION-137.
- master_id: SG-HARN-EXECUTION-475
  unit: 0
  text: 'The change shall keep the standing gate shape: no lambda inside an `SG_*` macro, contract-only
    helpers marked `[[maybe_unused]]`, simdjson as the only JSON reader, the time-source gate clean, the
    drift gate clean, and the prose gate clean on every generated line.'
  reason: 'The six standing gates of the master sentence stand as separate records: SG-HARN-EXECUTION-687
    for the macro lambda, SG-HUNT-CORE-404 for the maybe-unused helper, SG-HUNT-CORE-059 for the single
    JSON reader, SG-HARN-REGISTRATION-025 for the time-source gate, SG-HARN-EXECUTION-125 for the drift
    gate, and SG-FND-PROSE-006 for the prose scope.'
  ruling: Registry records SG-HARN-EXECUTION-687, SG-HUNT-CORE-404, SG-HUNT-CORE-059, SG-HARN-REGISTRATION-025,
    SG-HARN-EXECUTION-125 and SG-FND-PROSE-006; cases migrated.macro.no_lambda, migrated.hunt.maybe_unused,
    product.json.single_reader, time_source_gate::registration.time_source, product.drift.sections and
    foundation_docs::prose.scope decide them. This ruling covers master unit SG-HARN-EXECUTION-475 unit
    0.
- master_id: SG-HARN-EXECUTION-480
  unit: 0
  text: 'No test site shall give `FastContext` a mapping the test does not own: the four sites that put
    a fake event page in a `FastContext` (the multiplex-window and raw-page sites in `multiplexWindowScenario`,
    and the two pinned-read sites in `migratedThreadScenario`, one per contract build)'
  reason: The four test sites were branch-time edits made when FastContext became move-only. The lasting
    contracts stand in SG-HARN-EXECUTION-477 for the move operations and SG-HARN-EXECUTION-479 for a moved-from
    destruction that releases nothing, which is why a page the test does not own cannot be handed to the
    context.
  ruling: Case counters_linux_pmu_seam_test::move.construction decides both the move contract and the empty
    destruction for registry records SG-HARN-EXECUTION-477 and SG-HARN-EXECUTION-479.
- master_id: SG-HARN-EXECUTION-480
  unit: 1
  text: No test site shall place the page in a real anonymous mapping the test creates, and
  reason: This fragment carries the subject No test site into the positive clause and so reverses it.
    The master rule places the fake page in a mapping the test owns, and that rule was the branch-time
    way to satisfy SG-HARN-EXECUTION-479 without clearing the mapping by hand.
  ruling: Case counters_linux_pmu_seam_test::move.construction decides that a moved-from destruction releases
    nothing for registry record SG-HARN-EXECUTION-479.
- master_id: SG-HARN-EXECUTION-480
  unit: 2
  text: No test site shall NOT clear the context's mapping before destruction as a work-around.
  reason: This fragment carries a double negation from the split. The lasting rule stands in SG-HARN-EXECUTION-479,
    which releases nothing when the moved-from context is destroyed, so no test must clear the mapping
    as a work-around.
  ruling: Case counters_linux_pmu_seam_test::move.construction decides the empty destruction that makes the
    work-around unnecessary for registry record SG-HARN-EXECUTION-479.
- master_id: SG-HARN-EXECUTION-482
  unit: 0
  text: 'The test suite shall add: a run-time test that a moved-from context''s destruction touches nothing'
  reason: The run-time test of a moved-from destruction stands in SG-HARN-EXECUTION-479, and the descriptor
    and mapping count helpers were the branch-time instruments of that test.
  ruling: Case counters_linux_pmu_seam_test::move.construction decides the moved-from destruction for registry
    record SG-HARN-EXECUTION-479.
- master_id: SG-HARN-EXECUTION-482
  unit: 1
  text: counted with the existing descriptor and mapping count helpers
  reason: The counted release of the target's old descriptor and mapping stands in SG-HARN-EXECUTION-478,
    and the compile-time copy check stands in SG-HARN-EXECUTION-477. The count helpers were the branch-time
    instruments of those two records.
  ruling: Cases counters_linux_pmu_seam_test::move.assignment and counters_linux_pmu_seam_test::move.construction
    decide the release and the move-only contract for registry records SG-HARN-EXECUTION-478 and
    SG-HARN-EXECUTION-477.
- master_id: SG-HARN-EXECUTION-484
  unit: 1
  text: The internal seam shall NOT alter the public ABI or the library versioning.
  reason: The rule that a public signature or record layout change bumps SOVERSION stands in SG-CNT-COLLECTION-164.1,
    so an internal seam that changes neither leaves the versioning unchanged. The base check with git
    grep was the branch-time evidence for that internal position.
  ruling: Case rdct_migrated_cases::migrated.version.soversion_rule decides the SOVERSION rule that the internal
    seam does not trigger for registry record SG-CNT-COLLECTION-164.1.
- master_id: SG-HARN-EXECUTION-485
  unit: 0
  text: 'B-2 shall be diagnosed before any change: the test'
  reason: The 500-run diagnosis under four setups was the branch-time evidence for B-2. The lasting rules
    it exercised stand in SG-HARN-EXECUTION-330.1 for a test with no sleep, clock, or fixed cpu, and in
    SG-HARN-EXECUTION-330 for catalog and limits from the injected provider.
  ruling: SG-HARN-EXECUTION-330.1 keeps the no-sleep-clock fixed-cpu test rule; SG-HARN-EXECUTION-330 keeps the
    fake-provider catalog rule. Cases rdct_product_cases::product.tests.no_sleep_clock_execution and
    rdct_product_cases::product.fake.scripted_catalog decide them. The 500-run diagnosis was branch-time evidence.
- master_id: SG-HARN-EXECUTION-485
  unit: 1
  text: 'B-2 shall be run 500 times under each of four setups: `taskset -c 0,1`'
  reason: The four setups were the branch-time conditions of the B-2 diagnosis. The lasting rule that
    every execution test takes its cpu and thread count from sched_getaffinity stands in SG-HARN-EXECUTION-304.2,
    and the no-clock wait rule stands in SG-HARN-EXECUTION-330.1.
  ruling: SG-HARN-EXECUTION-304.2 keeps the affinity-derived execution environment rule; SG-HARN-EXECUTION-330.1
    keeps the no-clock wait rule. Cases rdct_product_cases::product.tests.execution_env_cpu and
    rdct_product_cases::product.tests.no_sleep_clock_execution decide them. The four setups were branch-time
    conditions.
- master_id: SG-HARN-EXECUTION-486
  unit: 0
  text: When a run fails, the diagnosis shall record the gate that failed (`bmGate` or `bmPassGate`),
    the read-count values at each wait, the probe's measured threshold, and the kept-gap stamps against
    the window edges, using a temporary debug print that is never committed.
  reason: The failure record and its temporary debug print were branch-time diagnostic instruments for
    B-2. The lasting rule that the wait takes no clock or sleep stands in SG-CNT-COLLECTION-139.1, so
    a committed diagnostic print cannot replace a controlled event.
  ruling: Case rdct_product_cases::product.wait.no_sleep decides SG-CNT-COLLECTION-139.1 over the wait
    arm.
- master_id: SG-HARN-EXECUTION-487
  unit: 0
  text: If 2000 local runs over the four setups produce no failure, the test shall NOT be changed
  reason: The no-failure branch was a branch-time decision rule for the B-2 investigation. The lasting
    test environment rule stands in SG-HARN-EXECUTION-304.2, which takes every execution test cpu and
    thread count from sched_getaffinity.
  ruling: Case rdct_product_cases::product.tests.execution_env_cpu decides SG-HARN-EXECUTION-304.2 over
    the test environment.
- master_id: SG-HARN-EXECUTION-488
  unit: 1
  text: If a cause is isolated, the fix shall NOT add a sleep, a clock read, a timeout, or a retry, and
  reason: The ban on a sleep, clock read, timeout, or retry in a fix stands in SG-HARN-EXECUTION-330.1
    for sleep and clock and in SG-CNT-COLLECTION-139.1 for a wait arm. The conditional wording was the
    branch-time fix instruction for B-2.
  ruling: SG-HARN-EXECUTION-330.1 keeps the ban on sleep, clock read, timeout and retry for sleep and clock, and
    SG-CNT-COLLECTION-139.1 keeps the same ban for a wait arm. Cases
    rdct_product_cases::product.tests.no_sleep_clock_execution and rdct_product_cases::product.wait.no_sleep decide
    them. The conditional wording was branch-time instruction.
- master_id: SG-HARN-EXECUTION-488
  unit: 2
  text: 'If a cause is isolated, the fix shall make the gate''s wait end on an event the test controls:
    a count of the probe''s own reads, kept apart from the runner''s reads through the fake provider''s
    seam.'
  reason: The controlled wait on the probe's own read count through the fake provider seam stands in SG-HARN-REPORTING-199,
    which scripts the series and gaps through the fake provider with barriers for start and stop. The
    1,024-read target was the branch-time figure of that wait.
  ruling: Case rdct_product_cases::product.counters.fake_provider decides SG-HARN-REPORTING-199 over the
    barrier-driven fake provider.
- master_id: SG-HARN-EXECUTION-492
  unit: 1
  text: cpu values shall come from the affinity the host reports
  reason: The cpu source rule stands in SG-HARN-EXECUTION-354, which takes cpus from sched_getaffinity,
    and in SG-HARN-EXECUTION-304.2 for every execution test. The host-report wording was a restatement
    of the affinity set that sched_getaffinity returns.
  ruling: SG-HARN-EXECUTION-354 keeps the cpu-source rule; SG-HARN-EXECUTION-304.2 keeps the execution-test cpu
    rule. Cases rdct_product_cases::product.tests.cpu_affinity and
    rdct_product_cases::product.tests.execution_env_cpu decide them. The host-report wording restates the affinity
    set.
- master_id: SG-HARN-EXECUTION-493
  unit: 1
  text: The Rocky 10 check shall run in a local container with the packages the `test-rocky` job installs,
    or be reported as not run when the host has no container tool.
  reason: The local Rocky 10 container was the branch-time environment of the local acceptance run. The
    lasting rule that a local acceptance record names its local counts, host and kernel stands in SG-HARN-EXECUTION-668.
  ruling: Case rdct_migrated_cases::migrated.acceptance.local_fields decides SG-HARN-EXECUTION-668 over
    the local record.
- master_id: SG-HARN-EXECUTION-495
  unit: 0
  text: 'The spec of the requirement shall gain the rules of "The rules" in its the requirement, in a
    commit ahead of the loader commit and carrying `Refs: the requirement T-LCF`.'
  reason: The commit-order instruction was a branch-time process step for the spec amendment. The lasting
    rule that no file under a merged specification tree changes stands in SG-RDCT-REQ-037, and the commit
    requirement reference stands in SG-HARN-EXECUTION-684.
  ruling: SG-RDCT-REQ-037 keeps the no-change rule for merged spec files; SG-HARN-EXECUTION-684 keeps the commit
    requirement reference. Cases foundation_docs::merged_spec_diff and
    rdct_migrated_cases::migrated.commit.requirement_ref decide them. The commit-order instruction was branch-time
    process.
- master_id: SG-HARN-EXECUTION-507
  unit: 0
  text: The writer, the schema file, the schema checker and the comparison rules shall stand unchanged
    by the harness execution.
  reason: The no-change sentence was the branch-time regression guard over four artifacts. The writer
    and schema contracts stand in SG-HARN-EXECUTION-462.4 and SG-HARN-REPORTING-043.1, and the comparison
    rule stands in SG-HARN-REPORTING-143.
  ruling: SG-HARN-EXECUTION-462.4 and SG-HARN-REPORTING-043.1 keep the writer and schema contracts;
    SG-HARN-REPORTING-143 keeps the comparison rule. Cases harness_jitter_bytes_test::jitter.default_document,
    rdct_product_cases::product.schema.key_guard and harness_compare_cli_test::compare_cli.identical_bytes decide
    them. The no-change sentence was a regression guard.
- master_id: SG-HARN-EXECUTION-508
  unit: 0
  text: The loader section of `docs/pages/harness.md` shall state the three checks in two to four sentences,
    the page wrapping at 80 columns, and `README.md`
  reason: The sentence budget, the 80-column wrap, and the unchanged README were review items of the repair
    lane. The master sentence itself states that no gate counts lines of a docs section, so the count
    bound no lasting behavior. The prose gate reads added lines and the drift gate reads marked regions.
  ruling: Case foundation_docs::prose.commit_scope decides SG-FND-PROSE-007, and the standing prose gate
    reports only on added lines. Case foundation_docs::mainpage.drift_gate_registered decides SG-DOC-MAINPAGE-033,
    and that gate compares marked regions.
- master_id: SG-HARN-EXECUTION-508
  unit: 1
  text: The loader section of `docs/pages/harness.md` shall stand unchanged.
  reason: The instruction to leave the loader section unchanged was a branch-time guard for this repair
    lane. It named no lasting behavior of the page. The page's marked regions stand under the drift gate,
    and its added prose stands under the prose gate.
  ruling: Case foundation_docs::mainpage.drift_gate_registered decides SG-DOC-MAINPAGE-033, and the drift
    gate compares each marked region. Case foundation_docs::prose.commit_scope decides SG-FND-PROSE-007,
    and the prose gate reads only added lines.
- master_id: SG-HARN-EXECUTION-510
  unit: 0
  text: Each refusal of "The rules" shall carry its own test, and each accepted form of "The rules"
  reason: The one-test-per-refusal sentence was the branch-time test ledger for the load test. The lasting
    rule that the reader answers one passing case per loader error code stands in SG-HARN-REPORTING-152.
    The stopped entry stands in SG-HARN-EXECUTION-505, and the older schema form stands in SG-HARN-EXECUTION-543.
  ruling: Case harness_json_load_test::json.loader_error decides SG-HARN-REPORTING-152. Case harness_json_load_test::json.stopped_entry
    decides SG-HARN-EXECUTION-505. Case harness_json_load_test::json.limit_record_minor decides SG-HARN-EXECUTION-543.
- master_id: SG-HARN-EXECUTION-510
  unit: 2
  text: including the stopped-loop form and the schema 1.0 form.
  reason: The stopped-loop form and the schema 1.0 form were the two accepted shapes the branch-time test
    ledger named. Their lasting acceptance stands in SG-HARN-EXECUTION-505 for the stopped entry and SG-HARN-EXECUTION-543
    for the older document.
  ruling: Case harness_json_load_test::json.stopped_entry decides SG-HARN-EXECUTION-505, and that case
    loads a stopped entry in writer form. Case harness_json_load_test::json.limit_record_minor decides
    SG-HARN-EXECUTION-543, and that case loads a record at its own minor.
- master_id: SG-HARN-EXECUTION-510
  unit: 3
  text: including the stopped-loop form and the schema 1.0 form.
  reason: Unit 3 is the split clause repeating the branch-time stopped-loop and schema 1.0 acceptance
    forms; the lasting stopped-entry rule stands in SG-HARN-EXECUTION-505 and the older-record rule stands
    in SG-HARN-EXECUTION-543.
  ruling: Case harness_json_load_test::json.stopped_entry decides SG-HARN-EXECUTION-505 over the stopped
    entry, and case harness_json_load_test::json.limit_record_minor decides SG-HARN-EXECUTION-543 over
    the limit record at its own minor; the two branch-time shapes add no separate rule.
- master_id: SG-HARN-EXECUTION-513
  unit: 0
  text: The change shall pass `ctest --test-dir build --output-on-failure` in full and the same command
    under `taskset -c 0,1` on the lane host, and
  reason: The full ctest run and the taskset run on the lane host were branch-time evidence commands for
    this repair. The lasting rule that the repository runs the nine hard-gate jobs and waives none stands
    in SG-HARN-EXECUTION-513.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-HARN-EXECUTION-513, and that case reads
    the nine job names without a waiver.
- master_id: SG-HARN-EXECUTION-513
  unit: 1
  text: 'The change shall pass the five gates at their own command lines: `cmake -P cmake/lint.cmake`
    with the pinned clang-format 18.1.8 (`.github/workflows/ci.yml:33-34`), `cmake -P cmake/spell.cmake`,
    `python3 tools/docs/example_drift.py .`, `python3 tools/prose/prose_gate.py --check all --mode range
    --base origin/master`, and the dbc pair gate through its CMake target.'
  reason: The five gate command lines were the branch-time check list for this repair. The lasting rule
    that the repository runs the nine hard-gate jobs and waives none stands in SG-HARN-EXECUTION-513,
    and the prose gate scope stands in SG-FND-PROSE-007.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-HARN-EXECUTION-513, and that case reads
    the lint, spell, prose, drift and dbc gate jobs in the workflow.
- master_id: SG-HARN-EXECUTION-513
  unit: 2
  text: The change shall further leave the suite clean under `ci-sanitize` (ASan and USan) and under `ci-tsan`
    (the thread sanitizer), and the `ci-ubuntu` build
  reason: The sanitize and tsan suite runs and the ci-ubuntu finding count were branch-time evidence for
    this repair. The lasting rule that the CI workflow runs the nine hard-gate jobs and waives none stands
    in SG-HARN-EXECUTION-513.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-HARN-EXECUTION-513, and that case finds
    the sanitize and tsan jobs beside the seven other hard-gate jobs.
- master_id: SG-HARN-EXECUTION-514
  unit: 1
  text: Each test shall follow the commit template of the constitution.
  reason: The commit-template sentence was the branch-time contributor checklist for this repair. The
    lasting title, body and footer rules stand in SG-FND-PROSE-009, SG-FND-PROSE-013 and SG-FND-PROSE-014.
  ruling: SG-FND-PROSE-009, SG-FND-PROSE-013 and SG-FND-PROSE-014 keep the title, body wrap and footer rules. Cases
    prose_gate_fixtures::commit.title_form, prose_gate_fixtures::commit.body_wrap and
    foundation_docs::prose.approval_footer decide them. The template sentence was a contributor checklist.
- master_id: SG-HARN-EXECUTION-520
  unit: 0
  text: The lane shall document the harness execution in a section of `docs/pages/harness.md`, in `docs/schema/report-v1.json`,
    and in one example under `example/docs/` with its `.expected` file.
  reason: The documentation of the harness execution in the page, the schema and an example was a branch-time
    docs edit for this lane. The lasting drift rule for marked page regions stands in SG-DOC-MAINPAGE-033,
    and the example program rule stands in SG-HARN-EXECUTION-551.
  ruling: SG-DOC-MAINPAGE-033 keeps the marked-page drift rule; SG-HARN-EXECUTION-551 keeps the example program
    rule. Cases foundation_docs::mainpage.drift_gate_registered and foundation_docs::mainpage.example_program_source
    decide them. The page schema and example edit was branch-time documentation.
- master_id: SG-HARN-EXECUTION-520
  unit: 1
  text: '`README.md` shall stay at or under 1,004 lines.'
  reason: The 1,004-line README bound was the branch-time edit budget for this lane. No gate counts README
    lines, and the standing prose gate reports only on lines a pull request adds or changes.
  ruling: Case foundation_docs::prose.commit_scope decides SG-FND-PROSE-007, and that case reports findings
    only on added lines.
- master_id: SG-HARN-EXECUTION-548
  unit: 0
  text: Each attribution case, each not-available case and each restore path shall stand as one named
    test.
  reason: The one-named-test sentence was the branch-time test ledger for the detector work. The lasting
    restore rule stands in SG-HARN-EXECUTION-535, the not-available rule stands in SG-HARN-EXECUTION-537,
    and the attribution rule stands in SG-HARN-EXECUTION-349.
  ruling: SG-HARN-EXECUTION-535 keeps the restore rule; SG-HARN-EXECUTION-537 keeps the not-available rule;
    SG-HARN-EXECUTION-349 keeps the attribution rule. Cases harness_hwlat_tracer_test::tracer.restore,
    harness_hwlat_tracer_test::tracer.absent and harness_precheck_test::precheck.attribution decide them. The
    sentence was branch-time test ledger.
- master_id: SG-HARN-EXECUTION-550
  unit: 0
  text: '`docs/pages/harness.md` shall carry the method word in the jitter section and the engine word
    in the tracer subsection, each in the form the page''s standing sections use: one purpose sentence,
    one marked snippet where the section carries one, one result sentence, and the field names the new
    figures print.'
  reason: The page placement of the method and engine words was a branch-time docs edit for this lane.
    The lasting drift rule for marked regions stands in SG-DOC-MAINPAGE-033, and the added-line prose
    rule stands in SG-FND-PROSE-007.
  ruling: SG-DOC-MAINPAGE-033 keeps the marked-region drift rule; SG-FND-PROSE-007 keeps the added-line prose rule.
    Cases foundation_docs::mainpage.drift_gate_registered and foundation_docs::prose.commit_scope decide them. Page
    placement was branch-time documentation.
- master_id: SG-HARN-EXECUTION-550
  unit: 1
  text: 'The two sections shall state three rules a reader cannot read off the figures: a mark answers
    the span between two counter reads, the detector runs one thread per tracer cpu with interrupts off
    for its width, and a restore leaves the kernel''s own remembered threshold at the run''s value.'
  reason: The three explanation sentences were branch-time prose for the page edit. The standing prose
    gate reads the added lines and the drift gate compares the marked regions, so no requirement fixes
    that sentence list.
  ruling: SG-FND-PROSE-007 keeps the added-line prose gate; SG-DOC-MAINPAGE-033 keeps the marked-region drift gate.
    Cases foundation_docs::prose.commit_scope and foundation_docs::mainpage.drift_gate_registered decide them. The
    three explanation sentences were branch-time prose.
- master_id: SG-HARN-EXECUTION-551
  unit: 2
  text: '`example/docs/` shall pass on the page block, the example region and the README rows the lane
    moves.'
  reason: The example, page-block and README-row check was the branch-time drift command for this lane.
    The lasting drift rule stands in SG-DOC-MAINPAGE-033, and the example program rule stands in SG-HARN-EXECUTION-551.
  ruling: Case foundation_docs::mainpage.drift_gate_registered decides SG-DOC-MAINPAGE-033, and that case
    scans the prose pages for marked blocks and compares each with its region.
- master_id: SG-HARN-EXECUTION-551
  unit: 3
  text: '`README.md` shall stay at or under 1,004 lines, and the teaching of the two new words'
  reason: The 1,004-line README bound and the placement of the two words were branch-time edit constraints
    for this lane. No gate counts README lines, and the standing prose gate reads only added lines.
  ruling: Case foundation_docs::prose.commit_scope decides SG-FND-PROSE-007, and that case scopes prose
    findings to the lines a pull request adds or changes.
- master_id: SG-HARN-EXECUTION-551
  unit: 4
  text: '`README.md` shall ride the guide page, because the main page keeps three lines of headroom.'
  reason: The instruction that the README teaching rides the guide page was a branch-time placement choice
    for this lane. The lasting placement rule for user pages stands in SG-DOC-MAINPAGE-025.
  ruling: Case foundation_docs::mainpage.index_user_first decides SG-DOC-MAINPAGE-025, and that case finds
    user pages first in the documentation index.
- master_id: SG-HARN-EXECUTION-552
  unit: 0
  text: The prose gate, the spell gate, the lint gate, the DBC pair gate and the drift gate shall pass
    on the lane's diff.
  reason: The five-gate pass on the lane diff was the branch-time check list for this repair. The lasting
    hard-gate job rule stands in SG-HARN-EXECUTION-513, and the prose scope rule stands in SG-FND-PROSE-007.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-HARN-EXECUTION-513, and that case reads
    every hard-gate job without a waiver.
- master_id: SG-HARN-EXECUTION-553
  unit: 0
  text: 'The nine standing contract files this lane amends shall carry the new words in the commit that
    lands the code each row describes: `cli-options.md`, `report-json.md` and `rule-names.md` of spec
    `027`'
  reason: The nine-file list was the branch-time contract edit plan for this lane. The lasting rule that
    each harness execution contract file names the requirement it amends stands in SG-HARN-EXECUTION-553.
  ruling: Case foundation_docs::contracts.amended_line decides SG-HARN-EXECUTION-553, and that case reads
    each contract heading and body for a requirement citation.
- master_id: SG-HARN-EXECUTION-554
  unit: 0
  text: When the agreed name grep `git grep -nE 'arche[r]c|char[l]es|@gmai[l]' specs docs` runs at the
    branch head, the tool shall print only kept lines, and the kept list
  reason: The branch-head name grep was the branch-time privacy scrub for this lane. The lasting rule
    that the gate rejects a person identity token stands in SG-HARN-EXECUTION-681.
  ruling: Case rdct_migrated_cases::migrated.identity.tokens decides SG-HARN-EXECUTION-681, and that case
    rejects a line that carries a person identity token.
- master_id: SG-HARN-EXECUTION-554
  unit: 1
  text: When the agreed name grep `git grep -nE 'arche[r]c|char[l]es|@gmai[l]' specs docs` runs at the
    branch head, the tool shall be the empty list named in D-6.
  reason: The empty kept list from D-6 was the branch-time result expected of that scrub. The lasting
    person-identity rule stands in SG-HARN-EXECUTION-681, and the gate decides it on a planted token.
  ruling: Case rdct_migrated_cases::migrated.identity.tokens decides SG-HARN-EXECUTION-681, and that case
    accepts a role word and rejects an email address.
- master_id: SG-HARN-EXECUTION-555
  unit: 0
  text: The lane shall replace every home-path occurrence of a user home directory path in in-scope text
    with a user home directory path or a path relative to the repository root or build tree, preserving
    the remainder of the path and the evidence on the line.
  reason: The scrub of every home-path occurrence was the branch-time cleanup for this lane. The lasting
    rule that the gate rejects an added non-license line naming a home path stands in SG-HARN-EXECUTION-555.
  ruling: Case prose_gate_fixtures::home_path decides SG-HARN-EXECUTION-555, and that case reports the
    home-path rule at the absolute-path line.
- master_id: SG-HARN-EXECUTION-556
  unit: 0
  text: The lane shall replace every person-identity token (a repository login, a system user name, or
    an email address that names a person) in in-scope text with a role word or a placeholder
  reason: The replacement of every person-identity token was the branch-time cleanup for this lane. The
    lasting rule that the gate rejects in-scope text carrying a person identity token stands in SG-HARN-EXECUTION-681.
  ruling: Case rdct_migrated_cases::migrated.identity.tokens decides SG-HARN-EXECUTION-681, and that case
    prints the file that carries the token.
- master_id: SG-HARN-EXECUTION-556
  unit: 1
  text: keeping each sentence grammatical and its facts intact.
  reason: Keeping each sentence grammatical and its facts intact was the branch-time editing instruction
    for the cleanup. The lasting acceptance rule for a role word and the rejection rule for an identity
    token stand in SG-HARN-EXECUTION-681.
  ruling: Case rdct_migrated_cases::migrated.identity.tokens decides SG-HARN-EXECUTION-681, and that case
    accepts the role-word line with its facts unchanged.
- master_id: SG-HARN-EXECUTION-558
  unit: 0
  text: The lane shall leave unchanged the license copyright line of `LICENSE`, the prose-gate fixture
    data under `test/`, the CI workflow files, `CMakeLists.txt`, and `CODEOWNERS`.
  reason: The leave-unchanged list was the branch-time scope guard for this lane. The lasting change-scope
    rule stands in SG-HARN-EXECUTION-682, and those files sit outside the specification tree and the docs
    page set.
  ruling: Case rdct_migrated_cases::migrated.change.scope decides SG-HARN-EXECUTION-682, and that case
    refuses a changed file outside the specification tree and the docs page set.
- master_id: SG-HARN-EXECUTION-559
  unit: 0
  text: 'The lane shall change no file outside the merged specification tree and `docs/`, with one exception:
    the tracked tooling pointer `.specify/feature.json`, which every lane updates when it allocates a
    feature directory and which carries no record text.'
  reason: The file-scope sentence was the branch-time workspace guard for this lane, and the .specify
    feature pointer is an allocation detail of that workspace. The lasting change-scope rule stands in
    SG-HARN-EXECUTION-682.
  ruling: Case rdct_migrated_cases::migrated.change.scope decides SG-HARN-EXECUTION-682, and that case
    holds the change inside the specification tree and the docs page set.
- master_id: SG-HARN-EXECUTION-561
  unit: 0
  text: The lane shall not rewrite git history.
  reason: The no-history-rewrite sentence was the branch-time git instruction for this lane. The lasting
    rule that the gate rejects a branch that rewrites master history stands in SG-HARN-EXECUTION-683.
  ruling: Case rdct_migrated_cases::migrated.history.rewrite decides SG-HARN-EXECUTION-683, and that case
    rejects a branch that rewrites master history.
- master_id: SG-HARN-EXECUTION-562
  unit: 0
  text: When the lane's checks run at the tree built at the pre-squash head, the squashed commit differing
    from that tree only by lane-record files under the harness execution directory, the spell read `codespell`
    from the repository root, the drift read `python3 tools/docs/example_drift.py .`, and the prose read
    `python3 tools/prose/prose_gate.py --base origin/master` shall each exit 0, and one `ci-rocky` release
    build with the full `ctest` suite
  reason: The presquash check sentence named the spell, drift, and prose reads plus one release build
    with the full suite at the pre-squash tree. Those reads and that build ran once as this lane's acceptance
    step. The lasting gate rule for the three reads stands in SG-HARN-EXECUTION-637.
  ruling: Case rdct_migrated_cases::migrated.presquash.checks decides SG-HARN-EXECUTION-637 and names the failing
    spell, drift, or prose check. The release build with the full suite was the lane's one-time Principle VIII
    reading at that head, and it left no lasting rule.
- master_id: SG-HARN-EXECUTION-562
  unit: 1
  text: When the lane's checks run at the tree built at the pre-squash head, the squashed commit differing
    from that tree only by lane-record files under the harness execution directory, the spell read `codespell`
    from the repository root, the drift read `python3 tools/docs/example_drift.py .`, and the prose read
    `python3 tools/prose/prose_gate.py --base origin/master` shall pass, so the records-only lane still
    carries the Principle VIII build and suite reading.
  reason: The closing half of the presquash sentence asked the lane to keep the records-only tree under
    the full build and suite reading. That reading was a one-time acceptance measurement at the pre-squash
    head, not a standing behavior of the product.
  ruling: Case rdct_migrated_cases::migrated.presquash.checks decides SG-HARN-EXECUTION-637, and that
    case holds the presquash read set. The build and suite result was an acceptance figure of this lane,
    so no separate requirement remains.
- master_id: SG-HARN-EXECUTION-563
  unit: 0
  text: 'Every commit on the lane shall carry author and committer `OmO <omo@speedgun-ng.local>`, a title
    of the form `<Section>: <one-line imperative>` at 50 characters or fewer, a body wrapped at 72 columns,
    and a footer paragraph `Refs: the requirement` then `Approved-by: OmO`.'
  reason: 'The commit sentence joined five separate message rules: author and committer identity, title
    form and length, body wrap, the Refs line, and the Approved-by line. The lasting rules now stand apart
    in SG-FND-PROSE-009, SG-FND-PROSE-013, SG-FND-PROSE-024, SG-FND-PROSE-025, and SG-HARN-EXECUTION-684.'
  ruling: The five commit message rules now stand apart in SG-FND-PROSE-009, SG-FND-PROSE-013,
    SG-FND-PROSE-024, SG-FND-PROSE-025 and SG-HARN-EXECUTION-684; cases
    prose_gate_fixtures::commit.title_form, prose_gate_fixtures::commit.body_wrap,
    rdct_migrated_cases::migrated.commit.identity, rdct_migrated_cases::migrated.commit.footer and
    rdct_migrated_cases::migrated.commit.requirement_ref decide them.
- master_id: SG-HARN-EXECUTION-565
  unit: 0
  text: Every line this lane writes
  reason: The sentence told this lane that every line it writes must satisfy the requirement at the commit
    that carries it. That is the standing discipline of the registry gate, which validates each requirement
    and names a deciding verifier, so the branch-time instruction leaves no separate requirement.
  ruling: Case rdct_store_gate::deciding_named decides SG-RDCT-REQ-044, and that case rejects a requirement
    that names no deciding verifier.
- master_id: SG-HARN-EXECUTION-565
  unit: 1
  text: including the artifacts of ``, shall satisfy the requirement from the moment it is committed.
  reason: The second half of the sentence added an empty artifact literal and the moment-of-commit condition
    to the same lane discipline. The literal named no artifact, and the lasting check that each requirement
    carries a deciding verifier stands in SG-RDCT-REQ-044.
  ruling: Case rdct_store_gate::deciding_named decides SG-RDCT-REQ-044, and that case reports the requirement
    with no deciding verifier.
- master_id: SG-HARN-EXECUTION-566
  unit: 2
  text: When a reader cannot reach `System::Impl`, the change shall state the lifecycle in the code and
    in `docs/pages/`, and
  reason: The lifecycle sentence for readers that cannot reach System::Impl was the branch-time explanation
    for the move, and the code and page text it asked for was written in this lane. The lasting private-state
    and clear-on-end rule stands in SG-HARN-EXECUTION-566.
  ruling: Case counters_limit_lifecycle_test::limit.two_systems decides SG-HARN-EXECUTION-566, and that
    case reads each System's own count back while both Systems live.
- master_id: SG-HARN-EXECUTION-573
  unit: 0
  text: A program shall build a `System` of its own through the library's normal interface, so the two
    stories gain behavior tests that build two `System` objects in one process.
  reason: The demand that the two stories gain behavior tests in one process was this lane's test-writing
    step, not a rule about the product. The lasting rule that a program builds its own System through
    the normal interface stands in SG-HARN-EXECUTION-573.
  ruling: Case counters_limit_lifecycle_test::limit.two_systems decides SG-HARN-EXECUTION-573, and that
    case builds two System objects in one process and reads each count back.
- master_id: SG-HARN-EXECUTION-575
  unit: 0
  text: 'The constructor and the destructor the requirement makes reachable shall each carry a doxygen
    block with `@brief` text and `\pre` and `\post` lines in the house form: `none` where no fact stands
    checkable at that boundary, a stated fact with a matching enforcement macro where one stands checkable.'
  reason: The measured matrix, the friend-name exemption, and the file line numbers in the doxygen instruction
    were branch-time evidence for one header edit. The lasting rule that an added public interface carries
    doxygen pre, post, and invariant text and passes the DBC gate stands in SG-HARN-TOPOLOGY-076.
  ruling: Case rdct_product_cases::product.dbc.contract_pairing decides SG-HARN-TOPOLOGY-076, and that
    case passes the paired DBC gate and fails a documented invariant with no enforcement.
- master_id: SG-HARN-EXECUTION-576
  unit: 0
  text: The counters passage of `docs/pages/harness.md` named in D-7 shall state the ownership rule of
    the table in two to four sentences, and `README.md`
  reason: The two-to-four sentence passage on the ownership rule in docs/pages/harness.md was the branch-time
    prose for that page edit. The lasting ownership and clear-on-end rule that the passage described stands
    in SG-HARN-EXECUTION-566.
  ruling: Case counters_limit_lifecycle_test::limit.two_systems decides SG-HARN-EXECUTION-566, and that
    case shows the limit table belongs to one System and ends with it.
- master_id: SG-HARN-EXECUTION-576
  unit: 1
  text: The counters passage of `docs/pages/harness.md` named in D-7 shall stand unchanged.
  reason: The instruction that the counters passage stand unchanged was a branch-time edit guard for this
    lane. The lasting rule that every marked page region matches its source stands in SG-DOC-MAINPAGE-033.
  ruling: Case foundation_docs::mainpage.drift_gate_registered decides SG-DOC-MAINPAGE-033, and that case
    reports a marked page block that differs from its region.
- master_id: SG-HARN-EXECUTION-577
  unit: 0
  text: Nine lines across five files quote the version, and all nine shall read the minor number D-2 records.
  reason: The nine quoted version lines and the four untouched lines were the branch-time version edit
    list for this lane, tied to one public header change. The lasting rule that quoted version lines agree
    with the project version stands in SG-HARN-EXECUTION-638.
  ruling: Case rdct_migrated_cases::migrated.version.quoted_lines decides SG-HARN-EXECUTION-638 and names the docs
    sample whose number disagrees with the build version.
- master_id: SG-HARN-EXECUTION-578
  unit: 0
  text: When a counter address's leaf is a lower-case `r` followed by one or more hex digits of either
    case, the exact shape the pinned hunter contract recognizes, the counters core lookup shall treat
    the leaf as a raw event code and take its hex text as a 64-bit config word
  reason: The pinned hunter contract and the counters core lookup were the branch vocabulary around the
    lasting leaf rule. That rule, which reads a lower-case r plus hex-digit leaf as a raw event code and
    its hex text as a config word, stands in SG-HARN-EXECUTION-578.
  ruling: Case counters_raw_event_test::raw.leaf_word decides SG-HARN-EXECUTION-578, and that case opens
    a raw leaf's device attribute with its hex text as the 64-bit config word.
- master_id: SG-HARN-EXECUTION-583
  unit: 2
  text: the report schema shall keep the 1.16 minor.
  reason: The 1.16 report schema minor was the branch-time contract value at this lane's head, kept because
    the raw surface added no key. The lasting rule that a schema change takes the next free version stands
    in SG-HARN-EXECUTION-420.
  ruling: Case harness_topdown_report_test::tdreport.thewrittentreepassestheschemawiththekeyafterhunt
    decides SG-HARN-EXECUTION-420, and that case moves the schema to the next free version above the base.
- master_id: SG-HARN-EXECUTION-585
  unit: 0
  text: 'The harness sites that name a counter leaf and build its column shall consult the raw-aware core
    lookup for a raw-shaped leaf: the identity echo answers the standing listed-as line for a refused
    raw state, the column build takes the unit `none` and its events^1 dimension, and the no-such-leaf
    line stays reserved for names that are not raw-shaped.'
  reason: The harness sites, identity echo, and column-build list were the branch-time edit site inventory
    for the raw lookup. The lasting rule that the raw-aware core lookup keeps unit none and the no-such-leaf
    line stands in SG-HARN-EXECUTION-585.
  ruling: Case counters_raw_event_test::raw.listings decides SG-HARN-EXECUTION-585, and that case keeps
    the published listings byte-identical for non-raw names.
- master_id: SG-HARN-EXECUTION-585
  unit: 1
  text: The counters layer shall keep the raw entries in one raw-entry table beside the frozen tree
  reason: The one raw-entry table beside the frozen tree was the branch-time storage plan for the raw
    leaves. The lasting behavior of the raw-aware lookup and the byte-identical listings stands in SG-HARN-EXECUTION-585.
  ruling: Case counters_raw_event_test::raw.listings decides SG-HARN-EXECUTION-585, and that case reads
    a raw leaf through the lookup while the tree gains no leaf.
- master_id: SG-HARN-EXECUTION-589
  unit: 0
  text: 'Tests shall prove: one accept through the kernel seam with the recorded attribute naming type
    and config word'
  reason: The test list for the raw surface was this lane's test plan, and the cases now stand in the
    test inventory under the raw-event suite. The lasting behavior those tests prove is stated by SG-HARN-EXECUTION-578
    and its neighbors.
  ruling: Case counters_raw_event_test::raw.leaf_word decides SG-HARN-EXECUTION-578, and that case carries
    the raw leaf rule that the test plan was written to prove.
- master_id: SG-HARN-EXECUTION-593
  unit: 0
  text: The lane shall build every tree it measures from the head whose record carries its figures, and
    each figure
  reason: The rule that every measured tree comes from the head in its record was a branch-time measurement
    discipline for this acceptance lane. The lasting rule that a measurement figure names its head, tree,
    and host facts stands in SG-HARN-EXECUTION-640.
  ruling: Case rdct_migrated_cases::migrated.measurement.provenance decides SG-HARN-EXECUTION-640, and
    that case rejects a figure that omits its head, tree, or host facts.
- master_id: SG-HARN-EXECUTION-593
  unit: 1
  text: The lane shall name that head, the tree and the host facts behind it (ICR-001).
  reason: The order to name the head, tree, and host facts behind each figure was the branch-time reporting
    step of the same lane. The lasting provenance rule stands in SG-HARN-EXECUTION-640.
  ruling: Case rdct_migrated_cases::migrated.measurement.provenance decides SG-HARN-EXECUTION-640 and names the
    missing head, tree, or host fact field.
- master_id: SG-HARN-EXECUTION-594
  unit: 0
  text: '`source/harness/noise_tracer.cpp` shall compile with no unused name at the ignore semantic and
    at the enforce semantic, with `-Werror` on the unused-function and unused-variable warnings.'
  reason: "The dual-semantic compile of source/harness/noise_tracer.cpp with unused-name warnings was a branch-time compile witness for the DBC edit. The lasting rule that the ignore semantic emits no contract-check code stands in SG-FND-CONTRACTS-012 for unit 0 of SG-HARN-EXECUTION-594."
  ruling: Case dbc_semantic_shapes::contracts.ignore_predicate_unread decides SG-FND-CONTRACTS-012, and
    that case shows no predicate read under the ignore semantic.
- master_id: SG-HARN-EXECUTION-595
  unit: 0
  text: '`example/docs/hunt_ranks.cpp` shall compile with no unused name at the ignore semantic and at
    the enforce semantic, under the same flags.'
  reason: "The dual-semantic compile of example/docs/hunt_ranks.cpp was the second branch-time consumer witness for the same DBC edit. The lasting rule that the ignore semantic emits no executable contract code stands in SG-FND-CONTRACTS-018 for unit 0."
  ruling: Case dbc_semantic_shapes::contracts.ignore_no_abort decides SG-FND-CONTRACTS-018, and that case
    shows no abort path emitted for an ignored contract.
- master_id: SG-HARN-EXECUTION-596
  unit: 0
  text: 'Both ignore-semantic consumer trees shall build at the tip: the variant with `speedgun-ng_DEVELOPER_MODE=OFF`
    and the variant with it `ON`.'
  reason: The two developer-mode consumer builds were branch-time compile witnesses for the ignore semantic
    at OFF and ON. The lasting rule that an always-on contract site stays active under the ignore semantic
    stands in SG-FND-CONTRACTS-018.1.
  ruling: Case dbc_semantic_shapes::contracts.ignore_always_on decides SG-FND-CONTRACTS-018.1, and that
    case keeps the always-on site active while the gated site is dropped.
- master_id: SG-HARN-EXECUTION-597
  unit: 0
  text: A new CTest entry shall compile both files above for semantic 0 and semantic 2 with every compiler
    on `PATH` that targets the platform, and it
  reason: The proposed CTest entry that compiles both consumer files for semantic 0 and semantic 2 was
    this lane's compile matrix. The lasting rule that the ignore semantic emits no contract code stands
    in SG-FND-CONTRACTS-018.
  ruling: Case dbc_semantic_shapes::contracts.ignore_no_abort decides SG-FND-CONTRACTS-018, and that case
    compiles the gated contract site with no executable code.
- master_id: SG-HARN-EXECUTION-597
  unit: 1
  text: A new CTest entry shall exit 0 at the tip.
  reason: The instruction that the new compile entry exit 0 at the tip was a branch-time acceptance step
    for that entry. The lasting rule that an acceptance run whose lint, spell, drift, prose, or DBC pair
    check fails is rejected stands in SG-HARN-EXECUTION-665.
  ruling: Case rdct_migrated_cases::migrated.acceptance.commands decides SG-HARN-EXECUTION-665 and names the failing
    acceptance command.
- master_id: SG-HARN-EXECUTION-597
  unit: 2
  text: The entry's row shall print its wall time per compiler and per semantic
  reason: The per-compiler and per-semantic wall time on the new entry's row was a branch-time report
    field for that one entry. The lasting rule that a pinned row carries its entry count, exit status,
    and wall time stands in SG-HARN-EXECUTION-634.
  ruling: Case rdct_migrated_cases::migrated.acceptance.pinned_count decides SG-HARN-EXECUTION-634 and names the
    wall-time field a pinned row omits.
- master_id: SG-HARN-EXECUTION-597
  unit: 3
  text: read at the tip, with the compiler set it found.
  reason: The demand to read the compiler set at the tip was a branch-time measurement note for the compile
    entry. The lasting rule that a figure names the head, tree, and host facts behind it stands in SG-HARN-EXECUTION-640.
  ruling: Case rdct_migrated_cases::migrated.measurement.provenance decides SG-HARN-EXECUTION-640 and names the
    provenance field a figure lacks.
- master_id: SG-HARN-EXECUTION-598
  unit: 0
  text: 'That entry shall carry a planted probe: a scratch copy whose name feeds only a postcondition'
  reason: The planted scratch copy whose name feeds only a postcondition was a branch-time negative control
    for the compile entry. The lasting rule that the ignore semantic reads no gated predicate stands in
    SG-FND-CONTRACTS-012.
  ruling: Case dbc_semantic_shapes::contracts.ignore_predicate_unread decides SG-FND-CONTRACTS-012, and
    that case proves the ignored predicate is never read.
- master_id: SG-HARN-EXECUTION-598
  unit: 1
  text: That entry shall fail the semantic-0 compile and pass the semantic-2 compile, so a clean run cannot
    come from a scan that inspects nothing.
  reason: "The demand that the probe fail semantic 0 and pass semantic 2 was the branch-time acceptance condition for that negative control. The lasting rule that the ignore semantic emits no executable contract code stands in SG-FND-CONTRACTS-018 for unit 1."
  ruling: Case dbc_semantic_shapes::contracts.ignore_no_abort decides SG-FND-CONTRACTS-018, and that case
    shows the ignored contract adds no abort path.
- master_id: SG-HARN-EXECUTION-599
  unit: 0
  text: No change shall land in `include/speedgun-ng/dbc.hpp`, in any contract macro, or in the meaning
    of the ignore semantic.
  reason: "The freeze on include/speedgun-ng/dbc.hpp, the contract macros, and the meaning of the ignore semantic was this lane's change guard. The lasting rule that the ignore semantic emits no contract-check code stands in SG-FND-CONTRACTS-012 for unit 0 of SG-HARN-EXECUTION-599."
  ruling: Case dbc_semantic_shapes::contracts.ignore_predicate_unread decides SG-FND-CONTRACTS-012, and
    that case holds the ignore semantic to no predicate read.
- master_id: SG-HARN-EXECUTION-600
  unit: 0
  text: The version, the report schema and the two `SOVERSION` numbers shall keep the values the base
    carries.
  reason: The demand to keep the version, report schema, and two SOVERSION numbers at their base values
    was a branch-time guard for a change that moved no layout. The lasting rule that both SOVERSION numbers
    stay unless an exported layout changes stands in SG-CNT-METRICS-037.
  ruling: Case rdct_migrated_cases::migrated.version.soversion_both decides SG-CNT-METRICS-037, and that
    case keeps both SOVERSION numbers and names any moved layout.
- master_id: SG-HARN-EXECUTION-601
  unit: 0
  text: 'Each entry named red in the `sanitize` lane or the `tsan` lane, at the base or at the tip, shall
    reach one of two outcomes at the tip: it passes inside its ceiling, or its row states BLOCKED in the
    shape the requirement defines, with its measured figures added.'
  reason: "The two-outcome rule for every red sanitizer entry at the base or the tip was this lane's sanitizer acceptance step. SG-HARN-EXECUTION-642 keeps the pass-inside-ceiling or blocked-state rule that this lane's acceptance step fed."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.verdict decides SG-HARN-EXECUTION-642, and that
    case rejects a row with no verdict.
- master_id: SG-HARN-EXECUTION-601
  unit: 1
  text: Its row shall name the head that first named the entry (ICR-003).
  reason: The row's first-naming head was a branch-time tracing field for the sanitizer repair. The lasting
    rule that a blocked sanitizer row names the head that first named the entry stands in SG-HARN-EXECUTION-643.
  ruling: Case rdct_migrated_cases::migrated.sanitizer.blocked_head decides SG-HARN-EXECUTION-643 and names the head
    field a blocked row omits.
- master_id: SG-HARN-EXECUTION-601
  unit: 2
  text: A red that only a pinned bound or an isolated run names shall gain a row with its command, its
    exit, its wall time and its load witness, and that row carries no further obligation.
  reason: "The extra row for a red named only by a pinned bound or an isolated run was a branch-time exception in that lane's sanitizer ledger. The witness fields of a red row stand in SG-HARN-EXECUTION-644, which outlasts this lane's pinned-bound exception."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.red_fields decides SG-HARN-EXECUTION-644 and names the load
    witness a red row omits.
- master_id: SG-HARN-EXECUTION-602
  unit: 0
  text: 'Each such entry shall be measured in three shapes at the tip: bounded inside its ceiling from
    the CTest working directory, direct with no ceiling, and inside the parallel lane form.'
  reason: "The three measurement shapes for each red entry were the branch-time sanitizer measurement plan for this lane. SG-HARN-EXECUTION-644 keeps the command, exit status, wall time, and load witness fields that this branch-time measurement plan fed."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.red_fields decides SG-HARN-EXECUTION-644, and that
    case rejects a red row that omits one of the four fields.
- master_id: SG-HARN-EXECUTION-603
  unit: 2
  text: No ceiling value shall lose a case
  reason: "The guard that no ceiling value lose a case was a branch-time edit constraint on the sanitizer ceilings. The blocked-state and ceiling rule stands in SG-HARN-EXECUTION-642, beyond this branch-time edit constraint."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.verdict decides SG-HARN-EXECUTION-642, and that
    case shows the row verdict that a lost case would break.
- master_id: SG-HARN-EXECUTION-603
  unit: 4
  text: No ceiling value shall gain a sleep, a clock or a planted processor.
  reason: "The guard against a new sleep, clock, or planted processor in a ceiling edit was a branch-time test constraint. The lasting rule that the gate rejects a test with a sleep, a retry loop, or a debug print stands in SG-HARN-EXECUTION-688 for unit 4."
  ruling: Case rdct_migrated_cases::migrated.test.hygiene decides SG-HARN-EXECUTION-688 and names the added sleep or
    retry in a test.
- master_id: SG-HARN-EXECUTION-604
  unit: 0
  text: Any change that shortens a driver shall keep the driver's case names, its rows and its verdict
    rules intact, and its own fixtures
  reason: The demand that a shortened driver keep its case names, rows, and verdict rules was a branch-time
    edit guard for the driver files. The lasting rule that CI skips no test entry and drops no test entry
    stands in SG-HUNT-BUDGETS-331.
  ruling: Case rdct_migrated_cases::migrated.hunt.ci_test_set decides SG-HUNT-BUDGETS-331 and names a test entry
    that CI would drop.
- master_id: SG-HARN-EXECUTION-604
  unit: 1
  text: Any change that shortens a driver shall still plant each failure the fixture names.
  reason: "The demand that a shortened driver still plant each fixture failure was the second branch-time edit guard for those drivers. The lasting rule that the gate rejects a test with a sleep, a retry loop, or a debug print stands in SG-HARN-EXECUTION-688 for unit 1."
  ruling: Case rdct_migrated_cases::migrated.test.hygiene decides SG-HARN-EXECUTION-688, and that case
    rejects the shortcut that a shortened driver might add.
- master_id: SG-HARN-EXECUTION-605
  unit: 0
  text: The entry count of each lane shall stand recorded before and after, so a reader sees the count
    the figures belong to.
  reason: The before-and-after entry count for each lane was a branch-time report step for this acceptance
    lane. The lasting rule that the comparison states each lane's entry count and its unregistered entries
    stands in SG-HARN-COMPARISON-720.
  ruling: Case rdct_migrated_cases::migrated.harness.lane_record decides SG-HARN-COMPARISON-720 and names a lane
    whose entry count the record omits.
- master_id: SG-HARN-EXECUTION-606
  unit: 0
  text: A red whose cause sits outside the fence shall be reported with its reproduction and its owning
    path
  reason: "The report of a red whose cause sits outside the fence, with its reproduction and owning path, was a branch-time sanitizer routing rule. The red-row witness rule stands in SG-HARN-EXECUTION-644, beyond the branch-time routing rule this unit carried."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.red_fields decides SG-HARN-EXECUTION-644 and names the
    command or witness a red row omits.
- master_id: SG-HARN-EXECUTION-606
  unit: 1
  text: no code line outside the fence
  reason: The guard that no code line outside the fence change for such a red was a branch-time scope
    rule for the sanitizer repair. The lasting rule that the change touches no file outside the specification
    tree and the docs page set stands in SG-HARN-EXECUTION-682.
  ruling: Case rdct_migrated_cases::migrated.change.scope decides SG-HARN-EXECUTION-682, and that case
    refuses a changed file outside the allowed set.
- master_id: SG-HARN-EXECUTION-606
  unit: 2
  text: A red whose cause sits outside the fence shall change for it.
  reason: "The sentence that a red outside the fence shall change for it was the branch-time edit permission for the owning path. SG-HARN-EXECUTION-644 states the red-row witness rule that the branch-time edit permission never replaced."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.red_fields decides SG-HARN-EXECUTION-644, and that
    case records the fields that a repaired red row must show.
- master_id: SG-HARN-EXECUTION-607
  unit: 0
  text: The coverage gate at the tip shall read 100% lines, a branch shortfall of 21 rows or fewer, and
    it
  reason: The 100 percent line and 21-row branch shortfall reading at the tip was this lane's coverage
    acceptance number. The lasting rule that the gate fails a counters collection change below full line,
    branch, or contract coverage stands in SG-CNT-COLLECTION-137.
  ruling: Case rdct_migrated_cases::migrated.coverage.touched_scope decides SG-CNT-COLLECTION-137 and names the dark
    touched line or branch shortfall.
- master_id: SG-HARN-EXECUTION-607
  unit: 1
  text: The coverage gate at the tip shall reach that verdict with no `--ignore-errors` flag and no new
    exclusion marker (ICR-004).
  reason: The ban on a new `--ignore-errors` flag or exclusion marker was a branch-time guard on that coverage
    run. The lasting rule that the harness carries no coverage-exclusion marker under source/harness stands
    in SG-HARN-EXECUTION-695.
  ruling: Case rdct_migrated_cases::migrated.exec.marker_absent decides SG-HARN-EXECUTION-695 and names the marker
    left under source/harness.
- master_id: SG-HARN-EXECUTION-607
  unit: 2
  text: When the capture it reads stands above 21 rows on a host that holds no right to buy the rows the
    ledger names as purchased, the row shall state BLOCKED in the shape the requirement defines, with
    the reading the host answered and its line and branch denominators added.
  reason: "The blocked row for a host that cannot buy the named rows, with its reading and denominators, was a branch-time coverage exception. SG-HARN-EXECUTION-642 states the sanitizer row rule that this blocked-row reading depends on."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.verdict decides SG-HARN-EXECUTION-642 and names the missing
    verdict on a blocked row.
- master_id: SG-HARN-EXECUTION-607
  unit: 3
  text: When the gate exits for a tool fault, its usage exit or its capture exit, the row shall print
    the tool's own complaint and the command, and it
  reason: "The tool-fault row that prints the tool's own complaint and the command was a branch-time coverage fault report. The tool-fault report leaves the command, exit status, wall time, and load witness rule to SG-HARN-EXECUTION-644."
  ruling: Case rdct_migrated_cases::migrated.sanitizer.red_fields decides SG-HARN-EXECUTION-644 and names the
    command field a fault row must carry.
- master_id: SG-HARN-EXECUTION-584
  unit: 1
  text: '`--hunt` shall keep its pinned raw-code refusal'
  reason: The `--hunt` refusal line was the branch-time CLI guard inside the raw-surface work. The lasting
    rule that a list entry naming a raw code exits 2 and names the value stands in SG-HUNT-CORE-005.
  ruling: Case harness_hunt_cli_test::cli.raw_code decides SG-HUNT-CORE-005, and that case exits 2 and
    names the raw-code value.
- master_id: SG-HARN-EXECUTION-607
  unit: 4
  text: When the gate exits for a tool fault, its usage exit or its capture exit, the row shall name no
    verdict.
  reason: The rule that a coverage tool-fault row prints no verdict was part of the branch-time coverage
    fault report; the tool fault is reported by the gate command itself and the registry keeps no verdict
    for it.
  ruling: The lasting verdict rule stands in SG-HARN-EXECUTION-642; case rdct_migrated_cases::migrated.sanitizer.verdict
    decides that a row must report a pass inside its ceiling or a blocked state.
- master_id: SG-HARN-EXECUTION-609
  unit: 0
  text: Each entry the serial coverage run cuts at its ceiling shall also run by hand from the coverage
    tree, and its row
  reason: The hand re-run of each entry the serial coverage run cut at its ceiling was a branch-time acceptance
    step for that lane, and no lasting registry clause requires a second run from the coverage tree.
  ruling: The lasting red-row evidence rule stands in SG-HARN-EXECUTION-644; case rdct_migrated_cases::migrated.sanitizer.red_fields
    decides the command, exit, wall time, and load witness set.
- master_id: SG-HARN-EXECUTION-609
  unit: 1
  text: Each entry the serial coverage run cuts at its ceiling shall print the wall time and the exit
    of that run.
  reason: The wall time and exit print for each cut entry of the serial coverage run belonged to that
    branch-time acceptance table, not to the harness behavior the registry keeps.
  ruling: Case rdct_migrated_cases::migrated.sanitizer.red_fields decides the red row fields of SG-HARN-EXECUTION-644,
    which now carries the wall time and the exit print for a cut entry.
- master_id: SG-HARN-EXECUTION-609
  unit: 2
  text: When such a hand run answers non-zero, that entry shall carry the blocked row the requirement
    defines.
  reason: The blocked row for a cut entry whose hand run answered non-zero was a branch-time acceptance
    state for the serial coverage lane; the registry states the blocked rule once for sanitizer rows.
  ruling: Case rdct_migrated_cases::migrated.sanitizer.verdict decides SG-HARN-EXECUTION-642, which requires
    a pass inside the ceiling or a blocked state.
- master_id: SG-HARN-EXECUTION-610
  unit: 1
  text: The `dbc-gate` target shall print that interpreter by file name and the interface count its own
    run answered (ICR-005).
  reason: The second half of the dbc-gate sentence repeats the print demand that SG-HARN-EXECUTION-610
    already states for the interpreter and the interface count; the ICR-005 tag was prompt provenance,
    so no separate clause remains.
  ruling: Case rdct_product_cases::product.dbc_gate.interpreter decides SG-HARN-EXECUTION-610, which names
    the .venv interpreter and the interface count in its verbose row.
- master_id: SG-HARN-EXECUTION-611
  unit: 1
  text: 'That row, and every other blocked row the harness execution writes, shall carry the fields this
    requirement names: the reading that stands in the way, the right or tool the host or the target lacks,
    the operator action as a command an operator copies, the value to restore, the owning path, and, where
    the row stands in place of a hard gate, the clause of Principle VIII it answers together with the
    P2 registration the Constraints section requires.'
  reason: 'The field set for a blocked row was the branch-time acceptance ledger format for the dbc-gate
    lane. The lasting machine checks split it: SG-HARN-EXECUTION-643 checks the blocked head, SG-HARN-EXECUTION-648
    checks commands, exit codes, artifacts and run kind, and SG-HARN-EXECUTION-640 checks measurement
    provenance.'
  ruling: Case rdct_migrated_cases::migrated.sanitizer.blocked_head decides SG-HARN-EXECUTION-643, which
    keeps the head field of a blocked row.
- master_id: SG-HARN-EXECUTION-612
  unit: 1
  text: A dated repairs block shall each gain such a block only where a figure of theirs moved (ICR-006).
  reason: The conditional repairs block in the acceptance document and the quickstart was a branch-time
    documentation update tied to moved figures. The registry keeps the acceptance record fields and no
    dated documentation block.
  ruling: Case rdct_migrated_cases::migrated.acceptance.record_fields decides SG-HARN-EXECUTION-648, the
    standing acceptance record field gate.
- master_id: SG-HARN-EXECUTION-613
  unit: 0
  text: 'No dated block that PR #99, #102 or #103 landed shall lose a line, and every superseded row this
    phase answers'
  reason: 'The rule that no dated block from PR #99, #102 or #103 loses a line was branch-time preservation
    of this repair lane historical record. The registry keeps no dated PR block and states the acceptance
    record fields once.'
  ruling: Case rdct_migrated_cases::migrated.acceptance.record_fields decides SG-HARN-EXECUTION-648, which
    carries the standing acceptance record fields.
- master_id: SG-HARN-EXECUTION-613
  unit: 1
  text: 'No dated block that PR #99, #102 or #103 landed shall stand in a correction list that keeps the
    original line where it sits.'
  reason: The correction-list placement that kept an original dated line in place was a branch-time editing
    rule for the repair history. The lasting record rule is the acceptance record field gate, not a correction
    list.
  ruling: The acceptance record field gate SG-HARN-EXECUTION-648 is decided by case rdct_migrated_cases::migrated.acceptance.record_fields.
- master_id: SG-HARN-EXECUTION-614
  unit: 1
  text: Every row this phase adds or corrects shall state the spelling rule it followed (ICR-005, D-13).
  reason: The demand that each new block state the spelling rule it followed was a branch-time documentation
    note for this lane. The lasting prose rule states Principle XI once and the prose gate rejects a violation.
  ruling: Case rdct_migrated_cases::migrated.exec.prose_scope decides SG-HARN-EXECUTION-696, which rejects
    prose that fails Principle XI.
- master_id: SG-HARN-EXECUTION-614
  unit: 2
  text: Every row this phase adds or corrects shall state the spelling rule it followed (ICR-005, D-13).
  reason: Unit 2 is the split clause repeating the branch-time spelling-rule documentation demand for
    this lane; the lasting prose rule stands in SG-HARN-EXECUTION-696, which rejects spec, plan, task,
    or code prose that fails Principle XI.
  ruling: SG-HARN-EXECUTION-696 and case rdct_migrated_cases::migrated.exec.prose_scope decide prose scope
    under Principle XI; the branch-time spelling-rule note adds no separate rule.
- master_id: SG-HARN-EXECUTION-615
  unit: 0
  text: Every blocked root row shall carry the fields the requirement defines, with the refreshed host
    reading behind it added, and the set stays BLOCKED (ICR-007).
  reason: The refreshed host reading in a blocked root row was the branch-time acceptance shape for the
    root lane. The lasting checks are the blocked head gate and the measurement provenance gate.
  ruling: Case rdct_migrated_cases::migrated.sanitizer.blocked_head decides SG-HARN-EXECUTION-643, which
    requires the head on a blocked row.
- master_id: SG-HARN-EXECUTION-617
  unit: 3
  text: The pull request body shall print the tip hash, the count per lane, the root status and every
    deferred cause in lines of 72 columns or fewer (ICR-008).
  reason: The pull request body field list was a branch-time reporting rule. The lasting gate states the
    four fields in SG-HARN-EXECUTION-700, and the 72-column line cap is the prose rule in the pr_text
    lane step SG-HUNT-CORE-134.
  ruling: Case rdct_migrated_cases::migrated.exec.pr_body_fields decides SG-HARN-EXECUTION-700, which
    rejects a body that omits the tip hash, lane count, root status, or deferred cause.
- master_id: SG-HARN-EXECUTION-617
  unit: 4
  text: The pull request body shall print the count per lane
  reason: Unit 4 is the split clause repeating the branch-time pull request body field for the lane count;
    the lasting gate states the count per lane among its four fields in SG-HARN-EXECUTION-700.
  ruling: SG-HARN-EXECUTION-700 and case rdct_migrated_cases::migrated.exec.pr_body_fields decide the
    pull request body fields; the lane-count fragment adds no separate rule.
- master_id: SG-HARN-EXECUTION-617
  unit: 5
  text: The pull request body shall print the root status and every deferred cause in lines of 72 columns
    or fewer (ICR-008)
  reason: Unit 5 is the split clause repeating the branch-time root-status and deferred-cause pull request
    body fields with the 72-column line cap; the lasting gate states those fields in SG-HARN-EXECUTION-700
    and the prose cap rides the pr_text lane step SG-HUNT-CORE-134.
  ruling: SG-HARN-EXECUTION-700 and case rdct_migrated_cases::migrated.exec.pr_body_fields decide the
    pull request body fields, and SG-HUNT-CORE-134 carries the 72-column prose cap; the status and cause
    fragment adds no separate rule.
- master_id: SG-HARN-EXECUTION-621
  unit: 0
  text: Each requirement above shall name its check in `plan.md`, and each check
  reason: The lead fragment that each requirement names its check in plan.md was the plan-time evidence
    rule for this lane. The lasting machine check stands in SG-HARN-EXECUTION-702, which unit 1 already
    maps.
  ruling: Case rdct_migrated_cases::migrated.exec.plan_evidence decides SG-HARN-EXECUTION-702, which rejects
    a plan requirement that names no check or evidence class.
- master_id: SG-HARN-EXECUTION-622
  unit: 0
  text: The prose gate, the spell gate and the page-drift gate shall exit 0 over the text this phase adds,
    in both the tree form and the range form.
  reason: The run of the prose, spell, and page-drift gates over the text this phase added was a branch-time
    acceptance step. The lasting gate behavior is the binary exit rule in SG-FND-PROSE-018 and the drift
    caps.
  ruling: Case foundation_docs::prose.exit_status decides SG-FND-PROSE-018, which exits zero on a clean
    text and non-zero on a finding.
- master_id: SG-HARN-EXECUTION-626
  unit: 0
  text: After the fix, every ubuntu CI job that configured before the failure shall configure without
    cmake errors from the non-target-directive class.
  reason: The configure repair of every ubuntu CI job after the non-target-directive failure was a one-time
    CI fix. The lasting rule is the nine hard-gate job set, which the workflow runs and waives none.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-HARN-EXECUTION-513, which names the nine
    hard-gate jobs.
- master_id: SG-HARN-EXECUTION-627
  unit: 0
  text: The `test-rocky` job shall install cmake 4.5.1 from the official Kitware binary tarball and require
    `cmake --version` >= 4.5 before Configure.
  reason: The cmake 4.5.1 tarball install in the test-rocky job was a one-time CI toolchain repair. The
    registry keeps the hard-gate job set and no package pin.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-HARN-EXECUTION-513, which keeps test-rocky
    among the nine hard-gate jobs.
- master_id: SG-HARN-EXECUTION-628
  unit: 0
  text: 'After the fix, the local release build shall configure and build on this machine (cmake 4.5.1):
    Configure succeeds and the build links both archives.'
  reason: The local release configure and link check on this machine was a branch-time acceptance run.
    The lasting rule is that the build passes every hard gate at the head.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-FND-NAMING-005, which requires every
    hard gate at the rename head.
- master_id: SG-HARN-EXECUTION-630
  unit: 0
  text: No target, tool, gate, job, or preset name shall be renamed
  reason: The guard that no target, tool, gate, job, or preset name is renamed was a branch-time edit
    rule for this repair lane. The lasting preset rule keeps every preset name and inherits value.
  ruling: Case rdct_product_cases::product.presets.inheritance decides SG-HARN-EXECUTION-625, which keeps
    preset names and inheritance.
- master_id: SG-HARN-EXECUTION-630
  unit: 4
  text: No target, tool, gate, job, or preset name shall be edited.
  reason: The guard that no target, tool, gate, job, or preset is edited was the second half of the branch-time
    edit rule. The lasting rule keeps the preset names and inheritance unchanged.
  ruling: Case rdct_product_cases::product.presets.inheritance decides SG-HARN-EXECUTION-625, which keeps
    the preset inheritance list.
- master_id: SG-HARN-REGISTRATION-016
  unit: 2
  text: naming behavior of the cited revision.
  reason: The naming behavior and cited revision were provenance for the F-2 fixture macro shape. The
    lasting macro behavior is the declaration and registration decided by the fixture cases.
  ruling: Case harness_fixture_test::registration.fixture_base decides the fixture macro base behavior
    of SG-HARN-REGISTRATION-016.
- master_id: SG-HARN-REGISTRATION-027
  unit: 0
  text: '`example/benchmark_example.cpp` shall gain one argument family, one fixture, and one templated
    benchmark.'
  reason: The argument family, fixture, and templated benchmark were demonstration content for this feature
    example program. The lasting example rules state the entry point, expected file, and docs target.
  ruling: Case rdct_product_cases::product.example.run_entry decides SG-HARN-EXECUTION-114, which gives
    each docs example its entry point and run target.
- master_id: SG-HARN-REGISTRATION-027
  unit: 1
  text: A new page, `docs/pages/harness.md`, shall hold one section for each capability C-1 through C-10.
  reason: The new harness page with one section for each capability C-1 through C-10 was a documentation
    deliverable. The lasting docs rule gives every shipped capability one teaching section.
  ruling: Case foundation_docs::mainpage.capability_sections decides SG-DOC-MAINPAGE-009, which requires
    one section per shipped capability.
- master_id: SG-HARN-REPORTING-025
  unit: 0
  text: 'The main page shall gain a "Percentiles" section of at most 25 lines: one purpose sentence, one
    marked snippet, one result sentence (Principle IV.1).'
  reason: The Percentiles section with a 25-line budget was a documentation task for this feature main
    page. The lasting shape is the three-part feature section and the measured section cap.
  ruling: Case foundation_docs::mainpage.section_shape decides SG-DOC-MAINPAGE-010, which fixes the three-part
    form of every feature section.
- master_id: SG-HARN-REPORTING-027
  unit: 0
  text: The quick-reference table shall gain the rows of the new handle call and the new options.
  reason: The quick-reference rows for the new handle call and options were a documentation task. The
    lasting reference rules split into the API name table and the option table.
  ruling: Case foundation_docs::mainpage.api_table_surface decides SG-DOC-MAINPAGE-018, which maps each
    harness API name to its action and teaching section.
- master_id: SG-HARN-REPORTING-028
  unit: 0
  text: '`docs/pages/harness.md` shall carry the detail: the chunk rule, the rank rule, the merged-threaded
    rule, and the not-available rule.'
  reason: The harness page detail for the chunk, rank, merged-threaded, and not-available rules was a
    documentation task. The lasting behavior rules stand in the reporting requirements and the docs structure
    stands in the capability section rule.
  ruling: Case foundation_docs::mainpage.capability_sections decides SG-DOC-MAINPAGE-009, which gives
    each shipped capability its teaching section.
- master_id: SG-HARN-REPORTING-029
  unit: 0
  text: '`PAGE_LINE_CAP` shall rise by the measured size of the new section and its rows, through the
    recorded decision of the budget note (PC-4).'
  reason: The PAGE_LINE_CAP rise by the measured size of the new section was a branch-time page budget
    update. The lasting measured cap stands in the drift gate.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-169, which holds the
    section cap at 25 and the measured page cap.
- master_id: SG-HARN-REPORTING-032
  unit: 0
  text: The harness reporting component shall new code ships with tests at 100% line and 100% branch coverage,
    with no `LCOV_EXCL` marker, waiver, residual row, or open row.
  reason: The 100 percent line and branch bar for the reporting component was the feature coverage acceptance.
    The lasting coverage rules stand in the counters collection gate, the harness marker gate, and the
    hard-gate coverage job.
  ruling: Case rdct_migrated_cases::migrated.coverage.touched_scope decides SG-CNT-COLLECTION-137, which
    fails a change below full line, branch, or contract coverage.
- master_id: SG-HARN-REPORTING-034
  unit: 0
  text: The time-source gate shall stay clean over every file the harness reporting adds or edits.
  reason: The time-source gate run over every file the reporting feature added or edited was a branch-time
    acceptance step. The lasting report time-source rule stands in the report scope requirement.
  ruling: Case time_source_gate::report_clean decides SG-HARN-REPORTING-069.2, which keeps the report
    time-source gate clean over every report source.
- master_id: SG-HARN-REPORTING-035
  unit: 0
  text: The harness reporting shall edit no source file owned by N2 or N4.
  reason: The ban on editing a source file owned by N2 or N4 was a branch-time lane boundary. The lasting
    scope rule keeps the change inside the specification tree and the docs page set.
  ruling: Case rdct_migrated_cases::migrated.change.scope decides SG-HARN-EXECUTION-682, which keeps the
    change inside its allowed file set.
- master_id: SG-HARN-REPORTING-036
  unit: 0
  text: When the user names an output path, the harness shall write one JSON document for the whole run,
    after every selected benchmark has finished and every context of every threaded run has joined (D-2,
    D-10).
  reason: 'The writer timing sentence splits across two lasting records: SG-HARN-REPORTING-036 states
    the one JSON document after the last benchmark, and SG-HARN-REPORTING-068 states the writer runs after
    every context joins.'
  ruling: Case harness_pass_collect_test::pass.threaded_order decides SG-HARN-REPORTING-068, which runs
    the writer after every context joins.
- master_id: SG-HARN-REPORTING-048
  unit: 0
  text: Each row entry shall carry its kind, iteration count, the two time columns, the endpoint sample
    count, the pause-folded flag, the primary availability, the metric columns, the counter columns, the
    counter disclosure token, the label, the overhead floor, the complexity fit fields, the chunk count,
    the chunk iteration count, and the aggregate statistics of the row (PC-2).
  reason: The full row field list splits across SG-HARN-REPORTING-048 for the row record, SG-HARN-EXECUTION-200
    for the overhead floor and CPU primary column, and SG-HARN-EXECUTION-135 for the counter disclosure
    token.
  ruling: Case harness_json_load_test::json.row_fields decides SG-HARN-REPORTING-048, whose loaded row
    carries its fit and counter disclosure fields.
- master_id: SG-HARN-REPORTING-049
  unit: 0
  text: Each benchmark entry shall carry the metric labels, the counter labels, the counter statistics,
    the statistic values, the time unit, the hide-repetition-rows flag, the pause-folded flag, the primary-is-cpu
    flag, and the percentile points of the run (PC-2).
  reason: The benchmark entry field list splits across SG-HARN-REPORTING-049 for the entry record and
    the load test that checks the hide-repetition and primary flags. The folded flag stays in the same
    record.
  ruling: Case harness_json_load_test::json.entry_fields decides the entry field set of SG-HARN-REPORTING-049,
    including the unit, hide-repetition and primary flags.
- master_id: SG-HARN-REPORTING-053
  unit: 0
  text: With the raw content option at `chunks`, each row and each context shall carry the chunk value
    columns in the column order the percentile columns use, beside the chunk count and the chunk iteration
    count.
  reason: The chunk column sentence splits across SG-HARN-REPORTING-053 for the columns and order, SG-HARN-REPORTING-048
    for the chunk counts, and SG-HARN-REPORTING-007 for iterations per chunk.
  ruling: Case harness_json_report_test::json.raw_chunks decides SG-HARN-REPORTING-053, which carries
    the chunk value columns of a row and context.
- master_id: SG-HARN-REPORTING-053
  unit: 1
  text: Those columns shall reach the writer beside the result value, and the public layout of the result
    types
  reason: The writer and layout sentence splits across SG-HARN-REPORTING-038 for the document figures
    and SG-CNT-COLLECTION-164.1 for the public layout version rule.
  ruling: Case harness_json_report_test::json.write_figures decides SG-HARN-REPORTING-038, which writes
    the console figures into the document.
- master_id: SG-HARN-REPORTING-053
  unit: 2
  text: Those columns shall keep its fields (D-6, D-12, PC-3).
  reason: The fragment that the columns keep the result fields is the public layout half of the chunk
    sentence. The lasting rule bumps SOVERSION when a public record layout changes.
  ruling: Case rdct_migrated_cases::migrated.version.soversion_rule decides SG-CNT-COLLECTION-164.1, which
    moves the version on a public layout change.
- master_id: SG-HARN-REPORTING-058
  unit: 1
  text: The loader shall answer no partial result (D-11).
  reason: The demand that the loader answer no partial result is the negative half of the major-version
    refusal in SG-HARN-REPORTING-058. A refused document yields no value, so no separate requirement remains.
  ruling: Case harness_json_load_test::json.major_refused decides SG-HARN-REPORTING-058, which refuses
    the document and returns no report.
- master_id: SG-HARN-REPORTING-065
  unit: 0
  text: An empty path, or a raw value outside the two words, shall print one line on standard error and
    exit with status 2 before any benchmark runs, on the usage-error path the existing options already
    take (PC-4).
  reason: The empty path and invalid raw value refusal is stated by SG-HARN-REPORTING-065. The stream
    and usage-path words were prompt detail; the standing case checks the one line and status 2.
  ruling: Case harness_cli_test::option.report_refusal decides SG-HARN-REPORTING-065, which refuses an
    empty path or invalid raw value before any benchmark.
- master_id: SG-HARN-REPORTING-065
  unit: 1
  text: A path the file system refuses shall print the console report first, then one line naming the
    path, and the exit status
  reason: The console report ahead of the refused-path line splits across SG-HARN-REPORTING-038.1 for
    the console bytes beside the document and the writer check that a refused open names the path in one
    line.
  ruling: Case harness_json_report_test::json.console_beside decides SG-HARN-REPORTING-038.1, which keeps
    the console bytes beside the written document.
- master_id: SG-HARN-REPORTING-065
  unit: 2
  text: A path the file system refuses shall be 2, and that 2 stands even when a benchmark of the run
    failed with status 1 (D-8).
  reason: The status 2 that stands beside a failed benchmark is stated by SG-HARN-REPORTING-039, which
    keeps the run status except for the write-failure row.
  ruling: Case harness_cli_test::option.write_keeps_status decides SG-HARN-REPORTING-039, which keeps
    status 2 when the write fails beside a failed benchmark.
- master_id: SG-HARN-REPORTING-070
  unit: 2
  text: The loop-shape gate shall sit on the cold path the loop cursor already has.
  reason: The instruction that new boundary work sits on the cold path of the loop cursor was an implementation
    direction. The lasting loop shape is the gate that passes a timed loop and fails one extra action
    per iteration.
  ruling: Case rdct_product_cases::product.gate.loop_shape decides SG-HARN-REPORTING-070, which passes
    the shipped timed loop and fails the planted extra action.
- master_id: SG-HARN-REPORTING-071
  unit: 0
  text: 'The main page shall gain a "JSON reports" section of at most 25 lines: one purpose sentence,
    one marked snippet, one result sentence (Principle IV.1).'
  reason: The JSON reports section line budget and its three-part shape were a feature-page documentation
    budget for the reporting lane. The lasting section shape is the main-page feature-section rule, which
    needs a purpose sentence, a marked snippet, and an output explanation.
  ruling: Case foundation_docs::mainpage.section_shape decides SG-DOC-MAINPAGE-010, which requires those
    three parts in every feature section.
- master_id: SG-HARN-REPORTING-072
  unit: 0
  text: The section title shall join the harness reporting-section list of the drift gate.
  reason: The demand that the JSON reports section title join the drift gate reporting-section list repeated
    the generic drift-recognized section-title rule. The registry states that rule once for a capability
    page, not for each section title.
  ruling: Case rdct_migrated_cases::migrated.docs.metrics_section decides SG-CNT-METRICS-030, whose drift-recognized
    section title carries the title token.
- master_id: SG-HARN-REPORTING-072
  unit: 1
  text: Its snippet shall belong to one owner example file (PC-4, budget note).
  reason: The snippet ownership budget was the documentation lane PC-4 note for one feature section. The
    lasting budget record is the metric section size record, which names the owner file and the line counts
    against both caps.
  ruling: Case rdct_migrated_cases::migrated.docs.metrics_budget decides SG-CNT-METRICS-031, which records
    the owner file and the section and page counts.
- master_id: SG-HARN-REPORTING-074
  unit: 0
  text: The quick-reference table shall gain a row for each new option and for the load call, and the
    option rows
  reason: The master sentence joins two reference-table duties. The new option rows are stated by the
    command-line option table, and the load-call row is stated by the harness API name table, so no separate
    record remains.
  ruling: Case foundation_docs::mainpage.option_table_rows decides SG-DOC-MAINPAGE-019 for the option
    rows, and case foundation_docs::mainpage.api_table_surface decides SG-DOC-MAINPAGE-018 for the load-call
    row.
- master_id: SG-HARN-REPORTING-074
  unit: 1
  text: The quick-reference table shall match the option table the drift gate reads.
  reason: The match between the quick-reference table and the option table is the drift gate own option
    check. The registry states that check in the counters reference-table record, so the master sentence
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.docs.quickref_rows decides SG-CNT-METRICS-032, whose drift-gate
    option check reads the quick-reference table against the declared command-line option.
- master_id: SG-HARN-REPORTING-075
  unit: 0
  text: '`docs/pages/harness.md` shall carry the detail: the field list of the document, the version rule,
    the `null` rule, the raw column rule, and the loader''s error rule.'
  reason: The harness.md detail list named where to teach four loader rules. The rules stand in SG-HARN-REPORTING-058
    for the version, SG-HARN-REPORTING-056 for the null value, SG-HARN-REPORTING-057 for the raw column,
    and SG-HARN-REPORTING-059 for the loader error, and no requirement names that page.
  ruling: Case harness_json_load_test::json.major_refused decides SG-HARN-REPORTING-058, and case harness_json_load_test::json.loader_error
    decides SG-HARN-REPORTING-059, which are the version and loader rules the page named.
- master_id: SG-HARN-REPORTING-080
  unit: 0
  text: New code shall ship with tests at 100% line and 100% branch coverage, with no `LCOV_EXCL` marker,
    waiver, residual row, or open row.
  reason: The 100 percent line and branch demand was the acceptance bar of this feature lane. The lasting
    coverage rules forbid an added exclusion setting and a waiver row without gcov evidence.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides SG-HARN-COMPARISON-015, which
    adds no exclusion, and case rdct_migrated_cases::migrated.coverage.waiver_gcov decides SG-HARN-EXECUTION-656,
    which rejects a waiver row without its gcov block.
- master_id: SG-HARN-REPORTING-080
  unit: 1
  text: Where a gap stays, the change shall stop and report the cause with `gcov -b` evidence.
  reason: The stop-and-report step on a remaining coverage gap was the branch-time acceptance action for
    this lane. The lasting rule records the gap in a waiver row that carries its gcov block and arc data.
  ruling: Case rdct_migrated_cases::migrated.coverage.waiver_gcov decides SG-HARN-EXECUTION-656, which
    keeps the gcov block and arc data on a coverage waiver row.
- master_id: SG-HARN-REPORTING-082
  unit: 1
  text: The vendored simdjson shall write the document and read it back, and the pinned version
  reason: The master sentence restates SG-HARN-REPORTING-082, which keeps the vendored simdjson for the
    report write and read-back and holds its pin unchanged.
  ruling: Case vendored_cases::vendored.simdjson.pin decides SG-HARN-REPORTING-082, which keeps the
    vendored simdjson and its pin for the report.
- master_id: SG-HARN-REPORTING-083
  unit: 0
  text: 'The install tree shall stay free of the vendored library: no simdjson header, archive, package
    file, target reference, or exported symbol, and the harness'
  reason: The install-tree purity list splits across three simdjson records. SG-VND-SIMDJSON-014 covers
    installed headers, archives, and package files, SG-VND-SIMDJSON-015 covers target references, and
    SG-VND-SIMDJSON-016 covers exported symbols.
  ruling: Case vendored_cases::vendored.simdjson.install_zero decides SG-VND-SIMDJSON-014 for the installed
    files, and case vendored_cases::vendored.simdjson.shared_symbols decides SG-VND-SIMDJSON-016 for the
    exported symbols.
- master_id: SG-HARN-REPORTING-083
  unit: 1
  text: The install tree shall reach the vendored headers through a build-interface-only dependency (PC-5,
    the requirement the requirement, the requirement, the requirement).
  reason: The build-interface-only header dependency was a CMake design choice for the vendored wrapper.
    The lasting rule keeps simdjson headers out of public headers and links the archive privately.
  ruling: Case vendored_cases::vendored.simdjson.public_headers decides SG-VND-SIMDJSON-013, which keeps
    simdjson headers out of public headers, and case vendored_cases::vendored.simdjson.link decides
    SG-VND-SIMDJSON-011 for the private link.
- master_id: SG-HARN-REPORTING-085
  unit: 0
  text: The exit-status postcondition of the entry point and the status table of `contracts/cli.md` shall
    gain the write-failure row the requirement states
  reason: "The write-failure row is stated by SG-HARN-REPORTING-039, and the entry-point postcondition and status table are stated by SG-HARN-EXECUTION-305. The master sentence joins SG-HARN-REPORTING-039 with SG-HARN-EXECUTION-305."
  ruling: Case harness_cli_test::option.write_keeps_status decides SG-HARN-REPORTING-039, and case rdct_product_cases::product.contracts.cli_statuses
    decides SG-HARN-EXECUTION-305 for the postcondition and the status table.
- master_id: SG-HARN-REPORTING-085
  unit: 1
  text: including the precedence of status 2 over the failed-benchmark status (PC-4).
  reason: The precedence of status 2 over the failed-benchmark status is the write-failure row that SG-HARN-REPORTING-039
    keeps as the only case where the run status changes.
  ruling: Case harness_cli_test::option.report_refusal runs a failed write beside a failed benchmark and
    answers status 2, which is the precedence SG-HARN-REPORTING-039 keeps.
- master_id: SG-HARN-REPORTING-109
  unit: 0
  text: 'The filter field shall use the same pattern rule as the batch filter option: a search over the
    full benchmark name, and an invalid pattern'
  reason: The filter field sentence restates SG-HARN-REPORTING-109, which applies the batch filter pattern
    rule to the rule filter. The full-name search is that batch rule, not a second rule.
  ruling: Case harness_compare_test::compare.filter_regex decides SG-HARN-REPORTING-109, which applies
    the batch filter pattern rule to the rule filter.
- master_id: SG-HARN-REPORTING-112
  unit: 0
  text: 'The absolute test shall regress a row when the delta exceeds the absolute threshold, in the stored
    unit of the value: nanoseconds per iteration for a time column, a percentile cell or a statistic that
    holds a time, percentage points for a statistic that holds a percentage, and the counter''s own unit
    for a counter or metric column (D-22).'
  reason: The per-kind unit list explains the stored-unit rule of SG-HARN-REPORTING-112. The record keeps
    the rule that the delta is read in the value stored unit, and its case checks an absolute delta.
  ruling: Case harness_compare_test::compare.absolute_test decides SG-HARN-REPORTING-112, which regresses
    a row when the absolute delta exceeds the threshold in the stored unit.
- master_id: SG-HARN-REPORTING-121
  unit: 0
  text: A value name that matches no value of a matched benchmark within the rule's filter shall stop
    the run with one line naming the rule, the benchmark and the report, and status 2, except a benchmark
    whose rows hold no row the rule can read, which answers the `SKIPPED` entry of the requirement (D-18,
    D-20).
  reason: "The absent value-name stop is stated by SG-HARN-REPORTING-121, and the unreadable-row exception is stated by SG-HARN-REPORTING-096. The master sentence joins SG-HARN-REPORTING-121 with SG-HARN-REPORTING-096."
  ruling: Case harness_compare_cli_test::compare_cli.absent_node decides SG-HARN-REPORTING-121, and case
    harness_compare_test::compare.skipped_entry decides SG-HARN-REPORTING-096 for the SKIPPED entry.
- master_id: SG-HARN-REPORTING-127
  unit: 0
  text: 'A value whose statistics record exceeds the rule''s bound shall mark the row `NOISY`: the coefficient
    of variation against a relative threshold, the sample standard deviation against an absolute threshold
    in the stored unit of the value, and either report over its bound is enough (D-19).'
  reason: The coefficient-of-variation and sample-standard-deviation split explains the two bounds of
    SG-HARN-REPORTING-127. The record marks a row NOISY when either statistics record exceeds its bound.
  ruling: Case harness_compare_test::compare.noisy_stddev decides SG-HARN-REPORTING-127, which marks a
    row NOISY when a statistics record exceeds the rule bound.
- master_id: SG-HARN-REPORTING-136
  unit: 0
  text: A missing file, a file the reader refuses, a schema major the two reports do not share, a version
    text that reads no major, a malformed rule, an unknown value name, a missing value and a filter that
    matches nothing shall each print one line and answer status 2.
  reason: The fault list in the master sentence is the list SG-HARN-REPORTING-136 covers. The record prints
    one line and answers status 2 for each listed input fault.
  ruling: Case harness_compare_cli_test::compare_cli.refused_path decides SG-HARN-REPORTING-136, which
    answers one line and status 2 for a listed input fault.
- master_id: SG-HARN-REPORTING-137
  unit: 0
  text: The option table, the usage-error path and the closing postcondition of the entry point shall
    carry the compare mode, and the status table of `contracts/cli.md`
  reason: The compare-mode rows in the option table and the closing postcondition are the generic table
    rules. SG-HARN-EXECUTION-292 reads every option row, and SG-HARN-EXECUTION-305 carries the entry-point
    postcondition and status table.
  ruling: Case harness_cli_table_test::table.guide_page_rows decides SG-HARN-EXECUTION-292 for the option
    rows, and case rdct_product_cases::product.contracts.cli_statuses decides SG-HARN-EXECUTION-305 for
    the postcondition.
- master_id: SG-HARN-REPORTING-137
  unit: 1
  text: The option table, the usage-error path and the closing postcondition of the entry point shall
    gain the rows this mode answers (PC-3).
  reason: The rows the compare mode answers are the same generic option-table and status-table demand.
    The lasting records are the option table row rule and the entry-point postcondition.
  ruling: Case rdct_migrated_cases::migrated.harness.status_table decides SG-HARN-EXECUTION-710, which
    carries the compare status row, and case rdct_product_cases::product.contracts.cli_statuses decides
    the entry-point postcondition of SG-HARN-EXECUTION-305.
- master_id: SG-HARN-REPORTING-138
  unit: 1
  text: carrying the benchmark name, the rule, the baseline value, the contender value, the change in
    percent and in absolute terms, and the state word.
  reason: The baseline, contender, percent, and absolute terms are the change forms SG-HARN-REPORTING-138
    prints in its row. The record keeps one row per benchmark and rule with both values and the change.
  ruling: Case harness_compare_test::compare.table_rows decides SG-HARN-REPORTING-138, whose row carries
    both values, the change, and the state word.
- master_id: SG-HARN-REPORTING-144
  unit: 0
  text: The main page shall carry a `Regression gate` section of at most 25 lines whose snippet comes
    from one runnable example under `example/docs/`.
  reason: The Regression gate section was a feature-page addition. The lasting entry-page rules keep one
    section per shipped capability and take every code block from a marked example region.
  ruling: Case foundation_docs::mainpage.capability_sections decides SG-DOC-MAINPAGE-009 for one section
    per capability, and case foundation_docs::mainpage.marked_blocks decides SG-DOC-MAINPAGE-031 for the
    marked example region.
- master_id: SG-HARN-REPORTING-145
  unit: 0
  text: That example shall build and run in CI through a `run_docs_` target and an `example_run` entry,
    with a recorded expected output file, and the drift gate
  reason: "The run_docs target and example_run entry for the docs example are stated by SG-HARN-EXECUTION-327, and the expected-file run is stated by SG-HARN-REPORTING-145. The master sentence joins SG-HARN-EXECUTION-327 with SG-HARN-REPORTING-145."
  ruling: Case rdct_product_cases::product.example.hunt_rank_gate decides SG-HARN-EXECUTION-327 for the run_docs
    entry and example_run gate, and case rdct_product_cases::product.example.ci_entry decides SG-HARN-REPORTING-145
    for the expected-file run.
- master_id: SG-HARN-REPORTING-145
  unit: 1
  text: That example shall stay clean over the new section title and its owner (PC-9).
  reason: The clean drift over the new section title is the drift gate title set in SG-HARN-EXECUTION-169,
    and the owner record is SG-CNT-METRICS-031. No separate clause remains.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-169 for the section
    title set, and case rdct_migrated_cases::migrated.docs.metrics_budget decides SG-CNT-METRICS-031 for
    the owner file.
- master_id: SG-HARN-REPORTING-146
  unit: 0
  text: The quick-reference table shall gain a row for each new public name and each new option, each
    linking the new section.
  reason: The quick-reference rows for new public names and options are stated by SG-DOC-MAINPAGE-018
    and SG-DOC-MAINPAGE-019. The per-section link was a docs navigation detail with no lasting record.
  ruling: Case foundation_docs::mainpage.api_table_surface decides SG-DOC-MAINPAGE-018 for the public-name
    rows, and case foundation_docs::mainpage.option_table_rows decides SG-DOC-MAINPAGE-019 for the option
    rows.
- master_id: SG-HARN-REPORTING-147
  unit: 0
  text: '`docs/pages/harness.md` shall carry the detail: the value name space, the aggregate forms, the
    threshold grammar, the state words and the noise guard.'
  reason: The harness.md detail list named where to teach the compare grammar. The rules stand in SG-HARN-REPORTING-097
    for the rule fields, SG-HARN-REPORTING-139 for the state words, and SG-HARN-REPORTING-131 for the
    noise guard, and no requirement names that page.
  ruling: Case harness_compare_test::compare.rule_fields decides SG-HARN-REPORTING-097, and case harness_compare_test::compare.table_states
    decides SG-HARN-REPORTING-139 for the state words.
- master_id: SG-HARN-REPORTING-148
  unit: 0
  text: '`PAGE_LINE_CAP` shall rise by the measured size of the harness reporting''s own section and rows'
  reason: The PAGE_LINE_CAP rise was a one-time update of the measured page cap. SG-HARN-EXECUTION-125
    keeps the section and page caps at those measured values.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-125, which keeps SECTION_LINE_CAP
    25 and PAGE_LINE_CAP 1004.
- master_id: SG-HARN-REPORTING-148
  unit: 1
  text: recorded in the gate's own comment the way the requirement recorded theirs.
  reason: The comment that records the cap rise was a branch-time editing instruction. The lasting rule
    keeps the cap values and needs no comment beside them.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-125, which keeps the
    measured drift caps without a comment rule.
- master_id: SG-HARN-REPORTING-154
  unit: 1
  text: no waiver row and no partial row.
  reason: The no-waiver and no-partial-row demand was the lane acceptance bar. The lasting rules forbid
    an added coverage exclusion and require a waiver row that carries its gcov block and arc data.
  ruling: Case rdct_product_cases::product.coverage.no_exclusions decides SG-HARN-COMPARISON-015, and
    case rdct_migrated_cases::migrated.coverage.waiver_gcov decides SG-HARN-EXECUTION-656 for the waiver
    row fields.
- master_id: SG-HARN-REPORTING-155
  unit: 2
  text: holding the values the file carries (PC-2, D-17).
  reason: The clause that the optional noise record holds the values the file carries is the contract
    of SG-HARN-REPORTING-155. The record answers the noise warning the report carries for each result.
  ruling: Case harness_compare_test::compare.absent_detector decides SG-HARN-REPORTING-155, whose optional
    record answers the carried noise warning per result.
- master_id: SG-HARN-REPORTING-156
  unit: 1
  text: no sleep and no clock, and every value kind, aggregate, direction, threshold form, filter, fault
    and exit branch
  reason: The no-sleep and no-clock rule is stated by SG-HARN-REPORTING-156. The demand that every value
    kind and exit branch run was the lane test plan, not a registry clause.
  ruling: Case rdct_product_cases::product.tests.no_sleep_clock_reporting decides SG-HARN-REPORTING-156,
    which runs the report tests with no sleep and no clock.
- master_id: SG-HARN-REPORTING-157
  unit: 0
  text: The time-source gate, the loop-shape gate and the entry-point shape gate shall stay green
  reason: The three-green-gate demand was the lane acceptance check. The lasting gates are the time-source
    gate in SG-HARN-EXECUTION-221 and the loop-shape gate in SG-HARN-REPORTING-070, and each stands as
    its own record.
  ruling: Case rdct_product_cases::product.source.harness_time_source decides SG-HARN-EXECUTION-221 for
    the time-source gate, and case rdct_product_cases::product.gate.loop_shape decides SG-HARN-REPORTING-070
    for the loop-shape gate.
- master_id: SG-HARN-REPORTING-157
  unit: 1
  text: no per-iteration path
  reason: The demand that no per-iteration path change is the loop-shape gate of SG-HARN-REPORTING-070.
    The gate fails a loop with one extra action per iteration.
  ruling: Case rdct_product_cases::product.gate.loop_shape decides SG-HARN-REPORTING-070, which fails
    a loop with one extra action per iteration.
- master_id: SG-HARN-REPORTING-157
  unit: 2
  text: The time-source gate, the loop-shape gate and the entry-point shape gate shall change (PC-11).
  reason: The third unit is the split tail of the no-per-iteration-change clause. The lasting rule is
    that the gates stay green and the per-iteration path does not change, so the fragment states no separate
    duty.
  ruling: Case rdct_product_cases::product.gate.loop_shape decides SG-HARN-REPORTING-070, which keeps
    the timed loop passing and rejects an extra action per iteration.
- master_id: SG-HARN-REPORTING-158
  unit: 0
  text: The report reader shall keep accepting a key it does not recognize wherever the report schema
    leaves an object open, so a field another lane adds loads without fault (PC-4).
  reason: The forward-compatible open-object key rule is SG-HARN-REPORTING-158 itself. The clause that
    another lane new field loads without fault states that rule purpose.
  ruling: Case harness_compare_cli_test::compare_cli.no_volatile_key decides SG-HARN-REPORTING-158, which
    accepts an unrecognized key in an open object.
- master_id: SG-HARN-REPORTING-160
  unit: 0
  text: 'The harness shall provide the jitter probe as a built-in capability of every benchmark and test
    binary that links the harness: one spinning execution context for each probe cpu, pinned through the
    N4 placement'
  reason: The built-in probe demand repeats SG-HARN-REPORTING-160. The spinning context per cpu and the
    N4 placement are stated by the probe loop record and the placement preset record.
  ruling: Case rdct_product_cases::product.jitter.built_in decides SG-HARN-REPORTING-160, and case harness_jitter_preset_test::preset.idle_group
    decides SG-HARN-REPORTING-175 for the placement choice.
- master_id: SG-HARN-REPORTING-160
  unit: 1
  text: reads the time-stamp counter in a tight loop and records each gap above the threshold (the sysjitter
    method).
  reason: The TSC read in a tight loop and the gap record above the threshold are the probe loop of SG-HARN-REPORTING-164
    and the gap buffer of SG-HARN-REPORTING-168. The sysjitter name was provenance.
  ruling: Case harness_jitter_probe_alloc_test::jitter.loop_no_alloc decides SG-HARN-REPORTING-164, and
    case harness_jitter_probe_test::jitter.buffer_pre_size decides SG-HARN-REPORTING-168 for the gap buffer.
- master_id: SG-HARN-REPORTING-163
  unit: 0
  text: 'The probe shall read time only through `sg::counters`: the `ClockProvider` TSC read mode and
    the calibration the counters plan runs (PC-3).'
  reason: The probe time-source rule is SG-HARN-REPORTING-163. The ClockProvider TSC mode and the counters
    calibration are its mechanism, stated by the counters calibration record.
  ruling: Case rdct_product_cases::product.source.harness_time_source decides SG-HARN-REPORTING-163, and
    case rdct_product_cases::product.calibration.covered decides the calibration of SG-CNT-COLLECTION-123.
- master_id: SG-HARN-REPORTING-164
  unit: 6
  text: read one stop flag that stands on its own cache line (D-7).
  reason: The stop-flag read is stated by SG-HARN-REPORTING-164. The cache-line placement was a false-sharing
    implementation note that no requirement keeps.
  ruling: Case harness_jitter_probe_alloc_test::jitter.loop_no_alloc decides SG-HARN-REPORTING-164, which
    reads the stop flag in the allocation-free probe loop.
- master_id: SG-HARN-REPORTING-165
  unit: 1
  text: The probe shall stop after the last, outside every timed window of every benchmark (D-7).
  reason: The stop after the last benchmark is SG-HARN-REPORTING-165 itself. The outside-every-timed-window
    condition restates that stop point.
  ruling: Case harness_jitter_cli_test::jitter.alongside decides SG-HARN-REPORTING-165, which stops the
    probe after the last benchmark.
- master_id: SG-HARN-REPORTING-168
  unit: 0
  text: The gap buffer shall be pre-sized to 65,536 gaps for each probe cpu, 16 bytes each, allocated
    and first touched on the probe cpu before the probe window.
  reason: The 65,536-gap buffer of sixteen-byte records is SG-HARN-REPORTING-168. The first touch on the
    probe cpu is the pre-window allocation that record requires.
  ruling: Case harness_jitter_probe_test::jitter.buffer_pre_size decides SG-HARN-REPORTING-168, which
    pre-sizes the gap buffer before the probe window.
- master_id: SG-HARN-REPORTING-168
  unit: 2
  text: a value outside the range shall print one line and exit with status 2 (D-6).
  reason: The range 1 to 16,777,216 with exit 2 is SG-HARN-REPORTING-168. The one-line refusal is the
    generic invalid-value rule of SG-HUNT-CORE-030.
  ruling: Case harness_jitter_probe_test::jitter.buffer_pre_size decides SG-HARN-REPORTING-168 for the
    gaps range, and case harness_hunt_cli_test::cli.option_refusals decides SG-HUNT-CORE-030 for the one-line
    refusal.
- master_id: SG-HARN-REPORTING-169
  unit: 3
  text: The window split and the percentiles shall use only the kept gaps, and the report
  reason: The rule that the split and the percentiles use the kept gaps only is stated by SG-HARN-REPORTING-185
    in its disclosure criteria. The master sentence is that same rule.
  ruling: Case harness_jitter_window_test::jitter.disclosure decides SG-HARN-REPORTING-185, whose disclosure
    names the rule that the split and the percentiles use the kept gaps only.
- master_id: SG-HARN-REPORTING-169
  unit: 4
  text: The window split and the percentiles shall state it (D-6).
  reason: The statement that the split and the percentiles use the kept gaps only is the disclosure rule
    of SG-HARN-REPORTING-185, so the fragment adds no separate rule.
  ruling: Case harness_jitter_window_test::jitter.disclosure decides SG-HARN-REPORTING-185, which discloses
    the kept-gap basis of the split and the percentiles.
- master_id: SG-HARN-REPORTING-172
  unit: 1
  text: 'With no `--jitter-probe` option, there shall carry the same fields and shape as master''s: the
    `report_shape` fixture test holds the console shape, a digit that differs folding equal and a renamed
    or missing column failing, the schema validation holds the JSON to the key set, key order and value
    kinds master''s document carries, and the by-hand master-worktree diff of quickstart.md records the
    manual check (D-1).'
  reason: The no-option shape rule is SG-HARN-REPORTING-172. The report_shape fixture, the schema check,
    and the by-hand diff were the verification steps for that rule.
  ruling: Case harness_jitter_cli_test::jitter.default_mode decides SG-HARN-REPORTING-172, which leaves
    the console and JSON fields unchanged when no probe option is given.
- master_id: SG-HARN-REPORTING-173
  unit: 0
  text: '`precheck` shall run the probe only before the first benchmark, on all chosen cpus at the same
    time, for 200 ms'
  reason: The precheck placement and the 200 ms window are SG-HARN-REPORTING-173, and the all-chosen-cpus-at-once
    rule is SG-HARN-EXECUTION-341.
  ruling: Case harness_jitter_cli_test::jitter.precheck_mode decides SG-HARN-REPORTING-173, and case harness_precheck_test::precheck.measured_set
    decides SG-HARN-EXECUTION-341 for the measured set.
- master_id: SG-HARN-REPORTING-175
  unit: 0
  text: The `idle` preset shall give one probe cpu for each L3 group the benchmark plans use, taken from
    the cpus no plan uses and that are not SMT siblings of a planned cpu, the lowest such cpu in each
    group (D-4).
  reason: The idle preset rule is SG-HARN-REPORTING-175, whose statement chooses the lowest free cpu of
    each planned L3 group that is no planned cpu sibling.
  ruling: Case harness_jitter_preset_test::preset.idle_group decides SG-HARN-REPORTING-175, which gives
    one probe cpu per planned L3 group.
- master_id: SG-HARN-REPORTING-177
  unit: 0
  text: In `alongside` mode and in the alongside phase of `both`, a probe cpu that is a planned cpu of
    a benchmark context, or an SMT sibling of one, shall print one line naming the cpu and the benchmark
    and
  reason: The overlap refusal is SG-HARN-REPORTING-177. The one line that names the cpu and the benchmark
    is the generic invalid-value refusal of SG-HUNT-CORE-030.
  ruling: Case harness_jitter_cli_test::jitter.overlap decides SG-HARN-REPORTING-177, and case harness_hunt_cli_test::cli.option_refusals
    decides SG-HUNT-CORE-030 for the one-line refusal.
- master_id: SG-HARN-REPORTING-180
  unit: 0
  text: 'The host bound of a cpu index named for a placement shall stand in the online cpu set: the set
    the kernel owns, gaps and all'
  reason: The placement bound that reads the online cpu set, gaps included, is the host-lacks rule of
    SG-HARN-EXECUTION-140.1 together with the online-set seam of SG-HUNT-CORE-101. No single record states
    the bound twice.
  ruling: Case rdct_product_cases::product.tests.contract_breaches decides SG-HARN-EXECUTION-140.1 for
    the construction-call bound, and case harness_topology_test::topology.online_fallback decides SG-HUNT-CORE-101
    for the gapped online set.
- master_id: SG-HARN-REPORTING-180
  unit: 2
  text: A cpu the set holds shall pass that bound although the process affinity mask lacks it
  reason: The bound at the construction call is SG-HARN-EXECUTION-140.1. The clause that online membership
    passes although the affinity mask lacks the cpu is that same host-lacks rule.
  ruling: Case rdct_product_cases::product.tests.contract_breaches decides SG-HARN-EXECUTION-140.1, whose
    construction-call bound reads the online cpu set.
- master_id: SG-HUNT-BUDGETS-024
  unit: 1
  text: sets `CMAKE_BUILD_TYPE=None` and `CMAKE_CXX_FLAGS`
  reason: The unit is a list-item fragment of the branch-time evidence script sentence. That script existed
    only to prove the two matrix-dropping lanes lost no check during the migration, and the lasting rule
    is the per-cell matrix build that current records state.
  ruling: Case rdct_migrated_cases::migrated.hunt.matrix_entries decides SG-HUNT-BUDGETS-314, which keeps
    one ctest entry per matrix cell.
- master_id: SG-HUNT-BUDGETS-024
  unit: 3
  text: builds under `/tmp`
  reason: The unit is a list-item fragment naming the scratch directory of the one-off migration evidence
    script. A scratch path is not a lasting rule; the lasting rule is the per-cell build directory that
    the current build states.
  ruling: Case rdct_migrated_cases::migrated.hunt.matrix_directory decides SG-HUNT-BUDGETS-315, which
    builds each matrix entry in its own directory.
- master_id: SG-HUNT-BUDGETS-024
  unit: 4
  text: carries no `--coverage`.
  reason: The unit is a list-item fragment that withheld coverage instrumentation from the one-off migration
    evidence script. Withholding the flag from a retired script states no lasting rule; the lasting coverage
    lane rule is the parallelism record.
  ruling: Case rdct_product_cases::product.ci.coverage_parallel decides SG-HUNT-BUDGETS-044, which sets
    the coverage lane parallelism.
- master_id: SG-HUNT-CORE-003
  unit: 2
  text: no license change (D-4).
  reason: The no-license-change clause is stated by the current discovery-scope record, which forbids
    a change to any license file. The master fragment adds no separate rule and no separate case.
  ruling: Case rdct_migrated_cases::migrated.hunt.discovery_scope decides SG-HUNT-CORE-401.2, which requires
    that the change change no license file.
- master_id: SG-HUNT-BUDGETS-028
  unit: 1
  text: The preset name `dev` shall stay unused.
  reason: The rule that the preset name dev stays unused is decided by the same current prepush requirement
    and its case. The master sentence splits one preset rule into two, so the second fragment adds no
    separate record.
  ruling: Case rdct_migrated_cases::migrated.hunt.preset_dev_unused decides SG-HUNT-BUDGETS-028.2, whose
    check rejects a dev preset.
- master_id: SG-HARN-REPORTING-180
  unit: 3
  text: an index the set gaps, and an index above the highest the set holds, shall end the process at
    the construction call.
  requirement: superseded
  match: superseded
  note: The master sentence joins the online-set bound to the construction refusal. The refusal stands
    in SG-HARN-EXECUTION-140.1, which treats a cpu index the host lacks as a contract violation at the
    construction call, so the fragment adds no separate rule.
  reason: The master sentence joins the online-set bound to the construction refusal. The refusal stands
    in SG-HARN-EXECUTION-140.1, which treats a cpu index the host lacks as a contract violation at the
    construction call, so the fragment adds no separate rule.
  ruling: Case rdct_product_cases::product.tests.contract_breaches decides SG-HARN-EXECUTION-140.1, which
    ends the process at the construction call.
- master_id: SG-HARN-REPORTING-189
  unit: 2
  text: The writer shall use `builder::string_builder`, the reader
  requirement: superseded
  match: superseded
  note: The clause names the writer builder and the reader form. Both stand in SG-HUNT-CORE-022, whose
    statement names the vendored simdjson builder and the error-code reader, so the fragment adds no separate
    rule.
  reason: The clause names the writer builder and the reader form. Both stand in SG-HUNT-CORE-022, whose
    statement names the vendored simdjson builder and the error-code reader, so the fragment adds no separate
    rule.
  ruling: Case harness_hunt_json_test::json.round_trip decides SG-HUNT-CORE-022, which reads both hunt
    objects back through the vendored builder.
- master_id: SG-HARN-REPORTING-189
  unit: 3
  text: The writer shall use the DOM error-code form, and one test
  requirement: superseded
  match: superseded
  note: The clause joins the DOM error-code reader to the per-code test. The reader form stands in SG-HUNT-CORE-022
    and the per-code coverage stands in SG-HARN-EXECUTION-307, so the fragment needs no separate record.
  reason: The clause joins the DOM error-code reader to the per-code test. The reader form stands in SG-HUNT-CORE-022
    and the per-code coverage stands in SG-HARN-EXECUTION-307, so the fragment needs no separate record.
  ruling: SG-HUNT-CORE-022 keeps the DOM error-code reader form; SG-HARN-EXECUTION-307 keeps the per-code coverage
    test. Cases harness_hunt_json_test::json.round_trip and rdct_product_cases::product.reporting.writer_vendored
    decide them. The clause needs no separate record.
- master_id: SG-HARN-REPORTING-189
  unit: 4
  text: The writer shall cover each error code (Constraints).
  requirement: superseded
  match: superseded
  note: The clause demands one test per report error code. SG-HARN-EXECUTION-307 states one error-code
    test per code, so the fragment restates that record with a constraints tag only.
  reason: The clause demands one test per report error code. SG-HARN-EXECUTION-307 states one error-code
    test per code, so the fragment restates that record with a constraints tag only.
  ruling: Case rdct_product_cases::product.reporting.writer_vendored decides SG-HARN-EXECUTION-307, which
    keeps one error-code test per code.
- master_id: SG-HARN-REPORTING-189
  unit: 5
  text: The writer shall cover each error code (Constraints).
  reason: Unit 5 is the split clause repeating the branch-time error-code test demand with a constraints
    tag; SG-HARN-EXECUTION-307 states one error-code test per code.
  ruling: SG-HARN-EXECUTION-307 and case rdct_product_cases::product.reporting.writer_vendored decide
    the error-code test per code; the constraints-tagged fragment adds no separate rule.
- master_id: SG-HARN-REPORTING-194
  unit: 0
  text: The README shall carry a section "Jitter probe" of at most 25 lines, with its quick-reference
    rows, and
  requirement: superseded
  match: superseded
  note: The README jitter-probe section was a documentation lane task with a line budget. The lasting
    rule is one documentation section per user-visible feature, which the docs gate decides, so the section
    sentence adds no separate rule.
  reason: The README jitter-probe section was a documentation lane task with a line budget. The lasting
    rule is one documentation section per user-visible feature, which the docs gate decides, so the section
    sentence adds no separate rule.
  ruling: Case foundation_docs::mainpage.feature_sections_documented decides SG-DOC-MAINPAGE-045, which
    requires a section for every user-visible feature.
- master_id: SG-HARN-REPORTING-194
  unit: 1
  text: The README shall add no entry to `SECTION_LINE_CAPS` (the default cap 25 applies).
  requirement: superseded
  match: superseded
  note: The demand to add no SECTION_LINE_CAPS entry was a documentation lane budget instruction. The
    lasting line-cap rule is the drift section cap that the docs gate checks, so the fragment adds no
    separate rule.
  reason: The demand to add no SECTION_LINE_CAPS entry was a documentation lane budget instruction. The
    lasting line-cap rule is the drift section cap that the docs gate checks, so the fragment adds no
    separate rule.
  ruling: Case foundation_docs::mainpage.section_line_cap decides the drift section cap, and case rdct_product_cases::product.drift.section_cap
    checks the same cap.
- master_id: SG-HARN-REPORTING-194
  unit: 2
  text: The detail page `docs/pages/harness.md` shall carry the full option table and the field reference.
  requirement: superseded
  match: superseded
  note: The harness page detail list named where to teach the option table and field reference. Those
    reader-facing rules stand in SG-HARN-EXECUTION-292 and SG-DOC-MAINPAGE-015, so the page sentence adds
    no separate rule.
  reason: The harness page detail list named where to teach the option table and field reference. Those
    reader-facing rules stand in SG-HARN-EXECUTION-292 and SG-DOC-MAINPAGE-015, so the page sentence adds
    no separate rule.
  ruling: SG-HARN-EXECUTION-292 keeps the full option table; SG-DOC-MAINPAGE-015 keeps the field reference. Cases
    harness_cli_table_test::table.guide_page_rows and foundation_docs::mainpage.report_columns decide them, and the
    page sentence adds no separate rule.
- master_id: SG-HARN-REPORTING-198
  unit: 0
  text: 'An invalid command-line option or value of the harness reporting shall print one line and exit
    with status 2: a bad cpu, an unknown preset, an overlap in the alongside phase, a bad threshold, a
    bad mode, a bad `gaps` value, a bad `precheck` value'
  requirement: superseded
  match: superseded
  note: The clause lists the invalid harness reporting values. SG-HARN-REPORTING-198 states the one-line
    status-2 refusal for each listed fault, so the list adds examples and no separate rule.
  reason: The clause lists the invalid harness reporting values. SG-HARN-REPORTING-198 states the one-line
    status-2 refusal for each listed fault, so the list adds examples and no separate rule.
  ruling: Case harness_jitter_cli_test::jitter.file_refusal decides SG-HARN-REPORTING-198, which prints
    one line and exits 2 for an invalid value.
- master_id: SG-HARN-REPORTING-199
  unit: 0
  text: Tests shall script the time series and the gaps through the fake provider (`include/speedgun-ng/counters_fake.hpp`)
    or a probe seam, with barriers for start and stop, so every branch of the gap detection, the buffer-full
    path, the threshold, the window split, the `idle` preset, the overlap check, the unpinned-mask change,
    the modes, the option parse, the JSON write and read, and the rule names runs with no real noise
  requirement: superseded
  match: superseded
  note: The clause names the fake provider, the barriers, and a branch inventory. SG-HARN-REPORTING-199
    states the fake provider and barrier rule, and the no-sleep no-clock rule stands in SG-HARN-REPORTING-221,
    so the inventory adds no separate rule.
  reason: The clause names the fake provider, the barriers, and a branch inventory. SG-HARN-REPORTING-199
    states the fake provider and barrier rule, and the no-sleep no-clock rule stands in SG-HARN-REPORTING-221,
    so the inventory adds no separate rule.
  ruling: SG-HARN-REPORTING-199 keeps the fake-provider and barrier rule; SG-HARN-REPORTING-221 keeps the no-sleep
    no-clock rule. Cases rdct_product_cases::product.counters.fake_provider and
    rdct_product_cases::product.tests.no_sleep_clock_reporting decide them. The branch inventory adds no separate
    rule.
- master_id: SG-HARN-REPORTING-200
  unit: 0
  text: No test shall hold a fixed cpu number or a host-size assumption.
  requirement: superseded
  match: superseded
  note: The fixed-cpu half stands in SG-HARN-EXECUTION-330.1, and the host-size half stands in SG-HARN-REPORTING-200,
    which passes on two and four allowed cpus without a skip, so the sentence splits across two records.
  reason: The fixed-cpu half stands in SG-HARN-EXECUTION-330.1, and the host-size half stands in SG-HARN-REPORTING-200,
    which passes on two and four allowed cpus without a skip, so the sentence splits across two records.
  ruling: SG-HARN-EXECUTION-330.1 keeps the fixed-cpu ban; SG-HARN-REPORTING-200 keeps the host-size rule. Cases
    rdct_product_cases::product.tests.no_sleep_clock_execution and rdct_product_cases::product.tests.cpu_affinity
    decide them, and the sentence splits across two records.
- master_id: SG-HARN-REPORTING-201
  unit: 1
  text: The probe-loop test shall prove the probe loop takes no allocation by diffing the count around
    the region under test.
  requirement: superseded
  match: superseded
  note: The clause states the no-allocation property and its diffing method. SG-HARN-REPORTING-201 keeps
    the property with file-local new and delete hooks, and the diff wording was a method choice, so the
    method adds no separate rule.
  reason: The clause states the no-allocation property and its diffing method. SG-HARN-REPORTING-201 keeps
    the property with file-local new and delete hooks, and the diff wording was a method choice, so the
    method adds no separate rule.
  ruling: Case rdct_product_cases::product.test.local_alloc_hooks decides SG-HARN-REPORTING-201, which
    proves no allocation with the hooks.
- master_id: SG-HARN-REPORTING-202
  unit: 0
  text: '`tools/noise/jitter_probe_acceptance.sh`, a script and not a CI gate, shall run on the acceptance
    host: N4-V, each N4 preset with `--threads` at 24 and at 48'
  requirement: superseded
  match: superseded
  note: The jitter probe acceptance script was a one-off acceptance host run and not a CI gate. The lasting
    acceptance record fields stand in SG-HARN-EXECUTION-648, so the script invocation adds no lasting
    rule.
  reason: The jitter probe acceptance script was a one-off acceptance host run and not a CI gate. The
    lasting acceptance record fields stand in SG-HARN-EXECUTION-648, so the script invocation adds no
    lasting rule.
  ruling: Case rdct_migrated_cases::migrated.acceptance.record_fields decides SG-HARN-EXECUTION-648, which
    keeps the commands, exit codes, artifacts, and run kind.
- master_id: SG-HARN-REPORTING-203
  unit: 0
  text: The acceptance results shall be recorded under `results/` with the date, the kernel, the BIOS
    settings that are visible, and the `isolcpus` and `nohz_full` state.
  requirement: superseded
  match: superseded
  note: The results directory and its host fields were the acceptance lane record format. The lasting
    record rules stand in SG-HARN-EXECUTION-646 and SG-HARN-EXECUTION-647, so the field list adds no separate
    rule.
  reason: The results directory and its host fields were the acceptance lane record format. The lasting
    record rules stand in SG-HARN-EXECUTION-646 and SG-HARN-EXECUTION-647, so the field list adds no separate
    rule.
  ruling: SG-HARN-EXECUTION-646 and SG-HARN-EXECUTION-647 keep the acceptance record rules. Cases
    rdct_migrated_cases::migrated.graph.acceptance_boot and
    rdct_migrated_cases::migrated.graph.acceptance_host_shape decide them. The field list adds no separate rule.
- master_id: SG-HARN-REPORTING-204
  unit: 1
  text: the implementation shall live under `source/views/`, and the harness CLI
  requirement: superseded
  match: superseded
  note: The clause joins the implementation path to the harness CLI identity check. SG-HARN-REPORTING-204
    keeps the implementation under source/views, and the byte-identical CLI check was a branch-time comparison,
    so the fragment adds no separate rule.
  reason: The clause joins the implementation path to the harness CLI identity check. SG-HARN-REPORTING-204
    keeps the implementation under source/views, and the byte-identical CLI check was a branch-time comparison,
    so the fragment adds no separate rule.
  ruling: Case rdct_product_cases::product.views.header decides SG-HARN-REPORTING-204, which keeps the
    implementation under source/views.
- master_id: SG-HARN-REPORTING-204
  unit: 2
  text: the implementation shall stand byte-identical to master (R-1, R-2, D-2).
  requirement: superseded
  match: superseded
  note: The byte-identical-to-master sentence was a branch-time comparison of the harness CLI. The lasting
    view surface stands in SG-HARN-REPORTING-204, so the comparison adds no lasting rule.
  reason: The byte-identical-to-master sentence was a branch-time comparison of the harness CLI. The lasting
    view surface stands in SG-HARN-REPORTING-204, so the comparison adds no lasting rule.
  ruling: Case rdct_product_cases::product.views.header decides SG-HARN-REPORTING-204, which keeps the
    public view header and the source/views path.
- master_id: SG-HARN-REPORTING-204
  unit: 3
  text: the implementation shall stand byte-identical to master (R-1, R-2, D-2).
  reason: Unit 3 is the split clause repeating the branch-time byte-identical-to-master comparison of
    the harness CLI; the lasting view surface stands in SG-HARN-REPORTING-204.
  ruling: SG-HARN-REPORTING-204 and case rdct_product_cases::product.views.header decide the public view
    header and source/views path; the byte-identical comparison adds no lasting rule.
- master_id: SG-HARN-REPORTING-207
  unit: 3
  text: read a clock, throw to the caller or abort (R-1, D-10).
  requirement: superseded
  match: superseded
  note: The clause names the read-clock, throw, and abort refusals. SG-HARN-REPORTING-207 states no clock
    read and no abort, and a throw to the caller is the abort mechanism, so the fragment adds no separate
    rule.
  reason: The clause names the read-clock, throw, and abort refusals. SG-HARN-REPORTING-207 states no
    clock read and no abort, and a throw to the caller is the abort mechanism, so the fragment adds no
    separate rule.
  ruling: Case views_test::views.column_selector decides SG-HARN-REPORTING-207, which keeps view functions
    free of clock reads and aborts.
- master_id: SG-HARN-REPORTING-209
  unit: 2
  text: 'A user counter label shall stand outside the selector this spec fixes: the driver refuses it
    one line (the requirement), and a later spec extends the selector.'
  requirement: superseded
  match: superseded
  note: 'A user counter label stays outside the view selector by design: it prints as its own labeled
    column, and the driver refusal shape stands in SG-HARN-REPORTING-218. The later-spec extension is
    not part of this release.'
  reason: 'A user counter label stays outside the view selector by design: it prints as its own labeled
    column, and the driver refusal shape stands in SG-HARN-REPORTING-218. The later-spec extension is
    not part of this release.'
  ruling: SG-HARN-EXECUTION-087 keeps the user-counter label exclusion rule; SG-HARN-REPORTING-218 keeps the driver
    refusal. Cases harness_user_counters_test::user.named and views_test::views.page_absent decide them. The
    later-spec extension is outside this release.
- master_id: SG-HARN-REPORTING-209
  unit: 3
  text: The time columns shall print scaled by the `timeUnit` the benchmark records, the unit named beside
    the values
  requirement: superseded
  match: superseded
  note: The scaling rule stands in SG-HARN-EXECUTION-070.1, which prints each time value scaled to its
    unit with the unit label, and the time column sourcing stands in SG-HARN-EXECUTION-056.3, so the sentence
    splits across two records.
  reason: The scaling rule stands in SG-HARN-EXECUTION-070.1, which prints each time value scaled to its
    unit with the unit label, and the time column sourcing stands in SG-HARN-EXECUTION-056.3, so the sentence
    splits across two records.
  ruling: SG-HARN-EXECUTION-070.1 keeps the time-column scaling rule; SG-HARN-EXECUTION-056.3 keeps the time-column
    sourcing. Cases harness_time_unit_test::unit.handle_scale and harness_real_time_test::real.scripted_columns
    decide them, and the sentence splits across two records.
- master_id: SG-HARN-REPORTING-215
  unit: 3
  text: the page shall answer the value form (R-4, the requirement).
  requirement: superseded
  match: superseded
  note: The value form is the R-4 disclosure rule. SG-HARN-REPORTING-215 states the not-available text
    and the disclosure text in a figure place, so the cross-reference adds no separate rule.
  reason: The value form is the R-4 disclosure rule. SG-HARN-REPORTING-215 states the not-available text
    and the disclosure text in a figure place, so the cross-reference adds no separate rule.
  ruling: Case views_test::views.page_absent decides SG-HARN-REPORTING-215, which renders the disclosure
    text for a missing value.
- master_id: SG-HARN-REPORTING-218
  unit: 1
  text: The driver shall check the request against the loaded document (the benchmark name, the column
    selector, the view word) before it calls the view function, so a failed check refuses and every error
    a view function answers rides the requirement's disclosure shape (D-10).
  requirement: superseded
  match: superseded
  note: The clause states the request check before the view call and the refusal shape. SG-HARN-REPORTING-218
    states the one-line status-2 refusal before any view output, so the fragment adds no separate rule.
  reason: The clause states the request check before the view call and the refusal shape. SG-HARN-REPORTING-218
    states the one-line status-2 refusal before any view output, so the fragment adds no separate rule.
  ruling: Case views_test::views.page_absent decides SG-HARN-REPORTING-218, which refuses before any view
    output.
- master_id: SG-HARN-REPORTING-220
  unit: 0
  text: '`--help` shall print one line per argument row on standard output with exit status 0, and the
    harness CLI'
  requirement: superseded
  match: superseded
  note: The help line and status rule stands in SG-HARN-EXECUTION-238, which prints one line per table
    row and answers status 0. The harness CLI identity check was branch-time, so the sentence adds no
    separate rule.
  reason: The help line and status rule stands in SG-HARN-EXECUTION-238, which prints one line per table
    row and answers status 0. The harness CLI identity check was branch-time, so the sentence adds no
    separate rule.
  ruling: Case harness_cli_table_test::table.help_lines decides SG-HARN-EXECUTION-238, which prints one
    help line per option table row.
- master_id: SG-HARN-REPORTING-220
  unit: 1
  text: '`--help` shall stand byte-identical to master (D-9, the requirement).'
  requirement: superseded
  match: superseded
  note: The byte-identical-to-master demand was a branch-time comparison of the harness CLI. The lasting
    help behavior stands in SG-HARN-EXECUTION-238, so the comparison adds no lasting rule.
  reason: The byte-identical-to-master demand was a branch-time comparison of the harness CLI. The lasting
    help behavior stands in SG-HARN-EXECUTION-238, so the comparison adds no lasting rule.
  ruling: Case harness_cli_table_test::table.help_lines decides SG-HARN-EXECUTION-238, which keeps the
    help line per table row.
- master_id: SG-HARN-REPORTING-221
  unit: 3
  text: The tests shall sleep or read a clock, and the renderer
  requirement: superseded
  match: superseded
  note: The clause joins the no-sleep no-clock test rule to the renderer fragment. SG-HARN-REPORTING-221
    states the no-sleep no-clock rule, and the renderer half belongs to the timing-figure sentence, so
    the fragment adds no separate rule.
  reason: The clause joins the no-sleep no-clock test rule to the renderer fragment. SG-HARN-REPORTING-221
    states the no-sleep no-clock rule, and the renderer half belongs to the timing-figure sentence, so
    the fragment adds no separate rule.
  ruling: Case rdct_product_cases::product.tests.no_sleep_clock_reporting decides SG-HARN-REPORTING-221,
    which keeps report tests free of sleep and clock.
- master_id: SG-HARN-REPORTING-221
  unit: 4
  text: The tests shall carry no timing figure (the acceptance shape).
  requirement: superseded
  match: superseded
  note: The renderer timing-figure rule is the graph record rule. SG-HARN-GRAPH-024 states that the graph
    record carries no timing figure, so the acceptance-shape fragment adds no separate rule.
  reason: The renderer timing-figure rule is the graph record rule. SG-HARN-GRAPH-024 states that the
    graph record carries no timing figure, so the acceptance-shape fragment adds no separate rule.
  ruling: Case harness_graph_report_test::graph.no_timing decides SG-HARN-GRAPH-024, which carries no
    timing figure in the graph record.
- master_id: SG-HARN-REPORTING-222
  unit: 0
  text: Coverage shall stand at 100% line, 100% branch and 100% DBC, with no `LCOV_EXCL` marker and no
    new `--ignore-errors` entry (VI).
  requirement: superseded
  match: superseded
  note: The 100 percent coverage bar and the no-exclusion demand are standing coverage gate rules. SG-HARN-COMPARISON-015
    adds no exclusion setting and SG-HARN-EXECUTION-608 keeps the marker count, so the sentence adds no
    separate rule.
  reason: The 100 percent coverage bar and the no-exclusion demand are standing coverage gate rules. SG-HARN-COMPARISON-015
    adds no exclusion setting and SG-HARN-EXECUTION-608 keeps the marker count, so the sentence adds no
    separate rule.
  ruling: Case rdct_product_cases::product.marker.count_84 decides SG-HARN-EXECUTION-608, which keeps
    the exclusion marker count at 84, and case rdct_product_cases::product.coverage.no_exclusions decides
    SG-HARN-COMPARISON-015, which adds no exclusion setting.
- master_id: SG-HARN-REPORTING-224
  unit: 0
  text: The acceptance runs shall render the reports on the reference host, one record per run under `results/`,
    each record naming the commands, the exit codes, the report it rendered and the views it produced
  requirement: superseded
  match: superseded
  note: The acceptance run record fields stand in SG-HARN-EXECUTION-648, which rejects a record that omits
    its commands, exit codes, artifacts, or run kind. The reference-host wording was a run instruction,
    so the sentence adds no separate rule.
  reason: The acceptance run record fields stand in SG-HARN-EXECUTION-648, which rejects a record that
    omits its commands, exit codes, artifacts, or run kind. The reference-host wording was a run instruction,
    so the sentence adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.acceptance.record_fields decides SG-HARN-EXECUTION-648, which
    keeps the acceptance record fields.
- master_id: SG-HARN-REPORTING-224
  unit: 1
  text: the lane shall record the report documents beside the records, and the quickstart
  requirement: superseded
  match: superseded
  note: The report documents beside the records and the quickstart link were acceptance lane bookkeeping.
    The lasting acceptance record fields stand in SG-HARN-EXECUTION-648, so the fragment adds no separate
    rule.
  reason: The report documents beside the records and the quickstart link were acceptance lane bookkeeping.
    The lasting acceptance record fields stand in SG-HARN-EXECUTION-648, so the fragment adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.acceptance.record_fields decides SG-HARN-EXECUTION-648, which
    keeps the acceptance record fields, and case rdct_migrated_cases::migrated.acceptance.quickstart_links
    decides SG-HARN-EXECUTION-650, which requires the quickstart links.
- master_id: SG-HARN-REPORTING-224
  unit: 2
  text: the lane shall link every record.
  requirement: superseded
  match: superseded
  note: The quickstart back-link to every acceptance record was documentation lane bookkeeping for the
    branch. The lasting record fields stand in SG-HARN-EXECUTION-648, so the link instruction adds no
    lasting rule.
  reason: The quickstart back-link to every acceptance record was documentation lane bookkeeping for the
    branch. The lasting record fields stand in SG-HARN-EXECUTION-648, so the link instruction adds no
    lasting rule.
  ruling: Case rdct_migrated_cases::migrated.acceptance.quickstart_links decides SG-HARN-EXECUTION-650,
    which rejects a quickstart that links no acceptance record.
- master_id: SG-HARN-REPORTING-225
  unit: 0
  text: 'The main page shall gain its section teaching the views: one purpose sentence, one marked snippet
    from an `example/` region a target builds and runs, one result sentence, and the quick-reference rows
    naming the public header'
  requirement: superseded
  match: superseded
  note: The main page section for the view feature is the documented-section rule. SG-DOC-MAINPAGE-045
    requires one documentation section for every user-visible feature, so the section recipe adds no separate
    rule.
  reason: The main page section for the view feature is the documented-section rule. SG-DOC-MAINPAGE-045
    requires one documentation section for every user-visible feature, so the section recipe adds no separate
    rule.
  ruling: Case foundation_docs::mainpage.feature_sections_documented decides SG-DOC-MAINPAGE-045, whose
    section rule covers the new view feature.
- master_id: SG-HARN-TOPOLOGY-027
  unit: 0
  text: '`docs/pages/harness.md` shall carry the detail: the preset table, the fit limit a machine imposes,
    and the report shape with the topology line and the placement fields.'
  requirement: superseded
  match: superseded
  note: The harness page detail list named where to teach the placement table and report fields. Those
    fields stand in SG-HUNT-CORE-149 and SG-HUNT-CORE-156, so the page sentence adds no separate rule.
  reason: The harness page detail list named where to teach the placement table and report fields. Those
    fields stand in SG-HUNT-CORE-149 and SG-HUNT-CORE-156, so the page sentence adds no separate rule.
  ruling: SG-HUNT-CORE-149 and SG-HUNT-CORE-156 keep the placement table and report fields. Cases
    harness_json_report_test::json.context_placement and harness_numa_placement_test::place.field decide them, and
    the page sentence adds no separate rule.
- master_id: SG-HARN-TOPOLOGY-055
  unit: 0
  text: A layout file given beside a placement preset that names a partition for the machine read in hand
    shall refuse one line naming both with exit status 2, while a layout beside `--placement=none` and
    a layout beside a preset that names no partition for that read stand allowed when the preset's pins
    hold and the file names the run's one partition.
  requirement: superseded
  match: superseded
  note: The refusal half stands in SG-HARN-TOPOLOGY-055. The allowed cases stand in SG-HARN-TOPOLOGY-039,
    which names the partition from one source, so the sentence splits across two records.
  reason: The refusal half stands in SG-HARN-TOPOLOGY-055. The allowed cases stand in SG-HARN-TOPOLOGY-039,
    which names the partition from one source, so the sentence splits across two records.
  ruling: SG-HARN-TOPOLOGY-055 keeps the layout-file refusal; SG-HARN-TOPOLOGY-039 keeps the allowed-case partition
    rule. Cases harness_group_layout_test::topology.group_file and harness_group_run_test::groups.sources_agree
    decide them, and the sentence splits across two records.
- master_id: SG-HARN-TOPOLOGY-068
  unit: 0
  text: The lane shall land the version `0.27.0`, the harness `SOVERSION` `18`, the archive `SOVERSION`
    `4` and the schema minor `1.10`, each re-read at landing against the tree the base stands at and moved
    one step higher where a landing took it, the check named in the commit that moves the numbers.
  requirement: superseded
  match: superseded
  note: The exact version numbers were a landing instruction for this branch. The lasting version rule
    bumps a SOVERSION when a public layout changes and records it in the plan, so the landing text adds
    no lasting rule.
  reason: The exact version numbers were a landing instruction for this branch. The lasting version rule
    bumps a SOVERSION when a public layout changes and records it in the plan, so the landing text adds
    no lasting rule.
  ruling: SG-CNT-COLLECTION-164.1 keeps the version-bump rule; SG-CNT-COLLECTION-164.2 keeps the plan record rule.
    Cases rdct_migrated_cases::migrated.version.soversion_rule and rdct_migrated_cases::migrated.version.plan_record
    decide them. The landing numbers were branch-time instruction.
- master_id: SG-HUNT-BUDGETS-017
  unit: 1
  text: '`ccache` shall cache compiles only, because CMake runs both analyzers before the compile of every
    unit, also on a cache hit.'
  requirement: superseded
  match: superseded
  note: The ccache compiles-only rule is a build performance instruction. The analyzer finding rule stands
    in SG-HUNT-BUDGETS-311, which fails the static-analysis job on a finding, so the rationale adds no
    separate rule.
  reason: The ccache compiles-only rule is a build performance instruction. The analyzer finding rule
    stands in SG-HUNT-BUDGETS-311, which fails the static-analysis job on a finding, so the rationale
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.analyzer_finding decides SG-HUNT-BUDGETS-311, which
    fails the static-analysis job on a finding.
- master_id: SG-HUNT-BUDGETS-024
  unit: 0
  text: 'The spec, plan or pull request shall record the evidence that the two lanes which drop the matrix
    lose no check: the script configures with no preset'
  requirement: superseded
  match: superseded
  note: The evidence script proved that the two matrix-dropping lanes lost no check during the migration.
    The lasting matrix rules stand in SG-HUNT-BUDGETS-314 and SG-HUNT-BUDGETS-317, so the script sentence
    adds no lasting rule.
  reason: The evidence script proved that the two matrix-dropping lanes lost no check during the migration.
    The lasting matrix rules stand in SG-HUNT-BUDGETS-314 and SG-HUNT-BUDGETS-317, so the script sentence
    adds no lasting rule.
  ruling: SG-HUNT-BUDGETS-314 and SG-HUNT-BUDGETS-317 keep the matrix rules. Cases
    rdct_migrated_cases::migrated.hunt.matrix_entries and rdct_migrated_cases::migrated.hunt.matrix_checks decide
    them. The evidence script adds no lasting rule.
- master_id: SG-HUNT-BUDGETS-028
  unit: 0
  text: The repository shall carry the configure preset `prepush` (dev-mode with the ccache launcher)
    and the test presets `prepush-quick` (label `quick`) and `prepush-full` (no filter).
  requirement: superseded
  match: superseded
  note: The clause names the prepush configure preset and the two test presets. SG-HUNT-BUDGETS-028 states
    the configure preset and SG-HUNT-BUDGETS-028.2 states the two test presets, so the sentence splits
    across two records.
  reason: The clause names the prepush configure preset and the two test presets. SG-HUNT-BUDGETS-028
    states the configure preset and SG-HUNT-BUDGETS-028.2 states the two test presets, so the sentence
    splits across two records.
  ruling: SG-HUNT-BUDGETS-028 keeps the prepush configure preset; SG-HUNT-BUDGETS-028.2 keeps the two test presets.
    Cases rdct_migrated_cases::migrated.hunt.prepush_preset and
    rdct_migrated_cases::migrated.hunt.prepush_test_presets decide them, and the sentence splits across two records.
- master_id: SG-HUNT-BUDGETS-042
  unit: 2
  text: gain gcov-matching logic, on the record of the row for `a7e7ce5`, `c5d7a5f`, `ea75686` and `e9a3907`.
  requirement: superseded
  match: superseded
  note: The no-compiler-pin and no-gcov-matching rule was a branch process constraint on the coverage
    tooling. The lasting gate commands stand in SG-HARN-EXECUTION-513.1, so the history record adds no
    separate rule.
  reason: The no-compiler-pin and no-gcov-matching rule was a branch process constraint on the coverage
    tooling. The lasting gate commands stand in SG-HARN-EXECUTION-513.1, so the history record adds no
    separate rule.
  ruling: Case foundation_docs::ci.gate_commands decides SG-HARN-EXECUTION-513.1, which runs the format,
    spell, drift, prose, clang-tidy, and cppcheck commands.
- master_id: SG-HUNT-BUDGETS-043
  unit: 1
  text: reading lcov's own output, so the fix needs no ignore class.
  requirement: superseded
  match: superseded
  note: The lcov output reading and the no-ignore-class rule stand in SG-HUNT-BUDGETS-043, which reports
    a tool failure and keeps a shortfall separate. The fix mechanism adds no separate rule.
  reason: The lcov output reading and the no-ignore-class rule stand in SG-HUNT-BUDGETS-043, which reports
    a tool failure and keeps a shortfall separate. The fix mechanism adds no separate rule.
  ruling: Case rdct_store_gate::coverage_tool_failure decides SG-HUNT-BUDGETS-043, which reports the tool
    failure and keeps the shortfall separate.
- master_id: SG-HUNT-BUDGETS-044
  unit: 0
  text: The coverage lane shall run its instrumented suite at a parallelism the unlocked `gcda` merge
    tolerates, either `-j 1` or a `RESOURCE_LOCK` over the entries that fork exec children, and the coverage
    trace of that lane
  requirement: superseded
  match: superseded
  note: The coverage lane parallelism rule stands in SG-HUNT-BUDGETS-044, which uses -j 1 or a RESOURCE_LOCK
    over fork-exec entries. The trace half belongs to the same sentence and adds no separate rule.
  reason: The coverage lane parallelism rule stands in SG-HUNT-BUDGETS-044, which uses -j 1 or a RESOURCE_LOCK
    over fork-exec entries. The trace half belongs to the same sentence and adds no separate rule.
  ruling: Case rdct_product_cases::product.ci.coverage_parallel decides SG-HUNT-BUDGETS-044, which keeps
    the coverage lane parallelism.
- master_id: SG-HUNT-BUDGETS-045
  unit: 0
  text: 'Every job that runs on master shall still run: `lint`, `test`, `test-rocky`, `coverage`, `sanitize`,
    `tsan`, `consumer-release`, `downstream-consumer`, `shared-audit`, `dbc-gate`, `prose-lint` and `docs`,
    with `static-analysis` added.'
  requirement: superseded
  match: superseded
  note: The job list was a branch-time CI inventory for this change. The lasting gate command rule stands
    in SG-HARN-EXECUTION-513.1, so the list adds no separate rule.
  reason: The job list was a branch-time CI inventory for this change. The lasting gate command rule stands
    in SG-HARN-EXECUTION-513.1, so the list adds no separate rule.
  ruling: Case foundation_docs::ci.gate_commands decides SG-HARN-EXECUTION-513.1, which runs every gate
    command in CI.
- master_id: SG-HUNT-BUDGETS-065
  unit: 0
  text: The branch shall carry one formatting-only commit that clears the base `Lint` step.
  requirement: superseded
  match: superseded
  note: The formatting-only commit was a one-time branch action that cleared the base Lint step. The lasting
    format rule is the format target and the hard gate list, so the commit instruction adds no lasting
    rule.
  reason: The formatting-only commit was a one-time branch action that cleared the base Lint step. The
    lasting format rule is the format target and the hard gate list, so the commit instruction adds no
    lasting rule.
  ruling: Case foundation_docs::naming.format_target decides SG-FND-NAMING-005, which keeps the format
    target in the hard gate list.
- master_id: SG-HUNT-CORE-021
  unit: 1
  text: 'Each benchmark entry shall carry a `hunt` object: events (address, rate, cv, noisy, multiplexed,
    rank or null) and skipped (address, Availability kind) (D-17).'
  requirement: superseded
  match: superseded
  note: The per-benchmark hunt object stands in SG-HUNT-CORE-021. The key list is the report schema, decided
    by the hunt key case, so the key inventory adds no separate rule.
  reason: The per-benchmark hunt object stands in SG-HUNT-CORE-021. The key list is the report schema,
    decided by the hunt key case, so the key inventory adds no separate rule.
  ruling: Case harness_hunt_json_test::json.hunt_keys decides SG-HUNT-CORE-021, which writes the run and
    entry hunt keys in schema order.
- master_id: SG-HUNT-CORE-022
  unit: 1
  text: the writer shall use the `simdjson` builder via `builder::string_builder` and the reader the error-code
    form, with a test per error code (constitution Additional Constraints).
  requirement: superseded
  match: superseded
  note: The builder and error-code reader stand in SG-HUNT-CORE-022, which reads both hunt objects back
    through the vendored simdjson builder and error-code reader. The per-error-code test demand was already
    a constraint tag, so the fragment adds no separate rule.
  reason: The builder and error-code reader stand in SG-HUNT-CORE-022, which reads both hunt objects back
    through the vendored simdjson builder and error-code reader. The per-error-code test demand was already
    a constraint tag, so the fragment adds no separate rule.
  ruling: Case harness_hunt_json_test::json.round_trip decides SG-HUNT-CORE-022, which reads both hunt
    objects back with equal values.
- master_id: SG-HUNT-CORE-024
  unit: 1
  text: carrying the keys of lanes that merged earlier (hard rule 11).
  requirement: superseded
  match: superseded
  note: The carry-earlier-lane-keys rule is a rebase instruction for the schema minor. SG-HUNT-CORE-024
    states the next free schema version rule, so the rebase note adds no separate rule.
  reason: The carry-earlier-lane-keys rule is a rebase instruction for the schema minor. SG-HUNT-CORE-024
    states the next free schema version rule, so the rebase note adds no separate rule.
  ruling: "Case harness_hunt_json_test::json.schema_keys decides SG-HUNT-CORE-024, which adds the hunt keys at the next free schema version for unit 1."
- master_id: SG-HUNT-CORE-025
  unit: 0
  text: The hunter core component shall only the two-stage budget of D-2 is in scope.
  requirement: superseded
  match: superseded
  note: 'The sentence is a scope note over a garbled master line: the two-stage budget belongs to this
    component and the sample budgets to N14a-2. The lasting budget parse rule stands in SG-HARN-EXECUTION-314,
    so the note adds no separate rule.'
  reason: 'The sentence is a scope note over a garbled master line: the two-stage budget belongs to this
    component and the sample budgets to N14a-2. The lasting budget parse rule stands in SG-HARN-EXECUTION-314,
    so the note adds no separate rule.'
  ruling: Case harness_hunt_cli_test::cli.budget_accepted decides SG-HARN-EXECUTION-314, which parses
    the budget clauses and refuses a malformed clause.

- master_id: SG-HUNT-CORE-026
  unit: 0
  text: The README shall gain a "Hunter mode" section of at most 25 lines, sourced from the runnable `example/docs/hunt_rank.cpp`
    with a `run_docs_` target, an `example_run` entry and a host-independent `.expected` file (AC-9).
  reason: The 25-line Hunter mode README section and its hunt_rank sample were a one-time documentation
    addition for this change. The lasting feature-section rule stands in SG-DOC-MAINPAGE-045, so the size
    and sample details add no separate rule.
  ruling: Case foundation_docs::mainpage.feature_sections_documented decides SG-DOC-MAINPAGE-045, which
    requires a README section for each user-visible feature.

- master_id: SG-HUNT-CORE-026
  unit: 1
  text: The example shall use a scripted provider whose events are not countable, so the output shows the
    skipped list on every host.
  reason: The scripted provider with uncountable events was a one-time example fixture for this change.
    The lasting rule that an uncountable window places its event in the skipped list stands in SG-HUNT-CORE-014,
    so the example instruction adds no separate rule.
  ruling: Case harness_hunt_collect_test::collect.availability_skip decides SG-HUNT-CORE-014, which places
    an event of an uncountable window in the skipped list.

- master_id: SG-HUNT-CORE-027
  unit: 0
  text: '`docs/pages/harness.md` shall carry the option detail'
  reason: The edit to docs/pages/harness.md was a one-time documentation action for this change. The lasting
    rule that the guide page carries every option row with its detail stands in SG-HARN-EXECUTION-292, so
    the page edit adds no separate rule.
  ruling: Case harness_cli_table_test::table.guide_page_rows decides SG-HARN-EXECUTION-292, which finds
    every option table row on the guide page with its help text.

- master_id: SG-HUNT-CORE-027
  unit: 1
  text: the quick-reference table and the option table rows shall update in the shared lists.
  reason: The quick-reference and option table row updates were one-time documentation actions for this
    change. The lasting row rules stand in SG-CNT-METRICS-032 and SG-HARN-EXECUTION-703, so the update instruction
    adds no separate rule.
  ruling: SG-CNT-METRICS-032 and SG-HARN-EXECUTION-703 keep the shared quick-reference and option table row rules.
    Cases rdct_migrated_cases::migrated.docs.quickref_rows and rdct_migrated_cases::migrated.exec.option_reference
    decide them. The update instruction adds no separate rule.
- master_id: SG-HUNT-CORE-028
  unit: 0
  text: The `PAGE_LINE_CAP` shall be re-measured and recorded in `tools/docs/example_drift.py` through a
    recorded decision if the README outgrows the cap of 773 lines.
  reason: Re-measuring PAGE_LINE_CAP at 773 lines was a one-time documentation decision for this change.
    The lasting rule that the drift section and page caps keep their measured values stands in SG-HARN-EXECUTION-125,
    so the measurement instruction adds no separate rule.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-125, which keeps the
    drift section and page caps at their measured values.

- master_id: SG-HUNT-CORE-033
  unit: 0
  text: '`CMakeLists.txt` shall rise to version 0.19.0, or the next free minor at rebase (recorded reason),
    with harness `SOVERSION` 11 (the new `hunt.hpp` calls) and archive `SOVERSION` 4 (the scripted open-failure
    seam of D-18 joins the exported `FakeProvider`, per PC-3).'
  reason: The 0.19.0 version, harness SOVERSION 11, and archive SOVERSION 4 were the branch-time values
    for this change. The lasting rule that a public call raises the project version and harness SOVERSION
    while the archive SOVERSION stays stands in SG-HARN-EXECUTION-328 and SG-CNT-METRICS-037, so the concrete
    figures add no separate rule.
  ruling: "Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which raises the version and harness SOVERSION on a public call for unit 0. For unit 0 of SG-HUNT-CORE-033, Case rdct_migrated_cases::migrated.version.soversion_both decides SG-CNT-METRICS-037, which keeps both SOVERSION numbers unless a layout moves."

- master_id: SG-HUNT-CORE-034
  unit: 0
  text: The change shall hold 100% line and branch coverage with no exclusion marker
  reason: The 100 percent line and branch demand with no exclusion marker was the change's coverage bar.
    The lasting rule that no coverage-exclusion marker stands under source/harness and the no-exclusion-setting
    rule stand in SG-HARN-EXECUTION-695 and SG-HARN-COMPARISON-015, so the change bar adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.exec.marker_absent decides SG-HARN-EXECUTION-695, which carries no coverage-exclusion marker under source/harness. For unit 0, case rdct_product_cases::product.coverage.no_exclusions decides SG-HARN-COMPARISON-015, which adds no exclusion setting and keeps the accepted exceptions."

- master_id: SG-HUNT-CORE-034
  unit: 2
  text: no residual row
  reason: The no-residual-row fragment was a bookkeeping instruction for the coverage allowance table. The
    lasting rule that the gate reports a keep-set pattern or allowance row matching no code line stands
    in SG-HARN-EXECUTION-651, so the fragment adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.keep_set decides SG-HARN-EXECUTION-651, which reports
    a keep-set pattern or allowance row matching no code line.

- master_id: SG-HUNT-CORE-036
  unit: 0
  text: Every new public contract shall satisfy the dbc-gate form (`SG_REQUIRE` per `@pre`, `SG_ENSURE`
    per `@post`, `SG_ASSERT` per doc line), with named helpers (no lambda inside an `SG_*` macro) and `[[maybe_unused]]`
    on contract-only helpers (hard rules 5, 6).
  reason: The dbc-gate form for new public contracts was a one-time review checklist for this change. The
    lasting no-lambda-inside-an-SG-macro rule and the maybe-unused rule for contract-only helpers stand
    in SG-HARN-EXECUTION-687 and SG-HUNT-CORE-404, so the checklist adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.macro.no_lambda decides SG-HARN-EXECUTION-687, which places no lambda inside an SG macro for unit 0. Case rdct_migrated_cases::migrated.hunt.maybe_unused decides SG-HUNT-CORE-404, which requires maybe_unused on each contract-only helper for unit 0."

- master_id: SG-HUNT-CORE-041
  unit: 3
  text: Each argument of the new invocation paths (the host-check program and the reader) shall gain an
    entry.
  reason: The argument entries for the new host-check and reader programs were one-time docs table rows
    for this change. The lasting usage rule that an unusable argument of a new invocation path prints one
    line on standard error and exits 2 stands in SG-HUNT-CORE-041, so the table rows add no separate rule.
  ruling: "For unit 3, case harness_host_record_test::record.usage decides SG-HUNT-CORE-041, which prints one line on standard error and exits 2 for an unusable argument."

- master_id: SG-HUNT-CORE-047
  unit: 1
  text: meaning an empty vendor, an unset family or model, or an identity that selects no catalog directory,
    the target shall print one line on standard error naming the identity it read
  reason: The empty-vendor, unset-family, and no-catalog-directory conditions were the branch-time refusal
    list for the new writer. The lasting rule that the harness names an unnameable identity, exits 2, and
    writes no record stands in SG-HUNT-CORE-047, so the condition list adds no separate rule.
  ruling: Case harness_host_record_test::record.identity_refusal decides SG-HUNT-CORE-047, which names the
    unnameable identity, exits 2, and writes no record.

- master_id: SG-HUNT-CORE-050
  unit: 1
  text: 'Where the listing prints L3 group rows and node rows the record shall stand the JSON `null`, the
    value form of the standing `node: not available` console line (the requirement).'
  reason: The JSON null form of the L3 and node rows was a one-time report wiring detail for this change.
    The lasting rule that unavailable machine memory stands as null in those rows is stated by SG-HUNT-CORE-050,
    so the wiring detail adds no separate rule.
  ruling: Case harness_host_record_test::record.node_block decides SG-HUNT-CORE-050, which stores unavailable
    machine memory as null in the L3 and node rows.

- master_id: SG-HUNT-CORE-062
  unit: 0
  text: A record shall stand stale when its format version lags the pinned schema, when an evidence path
    it cites stands absent from the tree, when the line an entry cites no longer stands in that file, or
    when its identity selects no catalog directory in the mapfile under the root it is given
  reason: The four staleness triggers were the branch-time statement of the checker rule. The lasting rule
    that a record stands stale for an outdated version, absent evidence path, missing cited line, or unmapped
    identity stands in SG-HUNT-CORE-062, so the expanded trigger list adds no separate rule.
  ruling: Case harness_host_record_check_test::record.check_stale decides SG-HUNT-CORE-062, which marks
  ruling: "For unit 0, case harness_host_record_check_test::record.check_stale decides SG-HUNT-CORE-062, which marks a record stale for an outdated version, missing evidence path, missing cited line, or unmapped identity."

- master_id: SG-HUNT-CORE-062
  unit: 2
  text: the check shall go through the stream overload of `pmuSelectDirectory`, so a planted tree drives
    the rule (the requirement, R-06 of the plan).
  reason: The stream overload of pmuSelectDirectory was a one-time test seam for the staleness check. The
    lasting staleness rule and the planted-root argument rule stand in SG-HUNT-CORE-062 and SG-HUNT-CORE-065,
    so the seam instruction adds no separate rule.
  ruling: "For unit 2, case harness_host_record_check_test::record.check_stale decides SG-HUNT-CORE-062, which marks a record stale for an outdated version, missing evidence path, missing cited line, or unmapped identity. Case harness_host_record_check_test::record.check_roots decides SG-HUNT-CORE-065, which takes the tree root and record root as arguments for planted records."

- master_id: SG-HUNT-CORE-063
  unit: 3
  text: The check shall add no `--ignore-errors` entry to any configuration.
  reason: The no new `--ignore-errors` entry demand was a branch-time gate instruction for this change.
    The lasting rule that the coverage gate adds no exclusion setting and keeps the accepted exceptions
    stands in SG-HARN-COMPARISON-015, so the instruction adds no separate rule.
  ruling: "For unit 3, case rdct_product_cases::product.coverage.no_exclusions decides SG-HARN-COMPARISON-015, which adds no exclusion setting and keeps the accepted exceptions."

- master_id: SG-HUNT-CORE-068
  unit: 0
  text: Every `/proc` and `/sys` read of the hunter core shall resolve under the standing file root of `proc_root.hpp`
  reason: The proc_root.hpp file-root demand was a one-time test seam instruction for the hunter reads.
    The lasting rule that /proc and /sys reads route through a file-root seam and the no-/proc check scope
    stand in SG-HARN-EXECUTION-352 and SG-HUNT-CORE-420, so the seam instruction adds no separate rule.
  ruling: "Case harness_precheck_test::precheck.file_root decides SG-HARN-EXECUTION-352, which routes /proc and /sys pre-check reads through a file-root seam. For unit 0, case rdct_migrated_cases::migrated.hunt.check_scope decides SG-HUNT-CORE-420, which runs the check with no hardware, /proc, /sys, token, or network."

- master_id: SG-HUNT-CORE-068
  unit: 2
  text: Every `/proc` and `/sys` read of the hunter core shall join the tree.
  reason: The join-the-tree sentence was a scope note over the same hunter reads. The lasting file-root
    seam rule and the no-/proc check scope stand in SG-HARN-EXECUTION-352 and SG-HUNT-CORE-420, so the scope
    note adds no separate rule.
  ruling: "For unit 2, case rdct_migrated_cases::migrated.hunt.check_scope decides SG-HUNT-CORE-420, which runs the check with no hardware, /proc, /sys, token, or network. Case harness_precheck_test::precheck.file_root decides SG-HARN-EXECUTION-352, which routes /proc and /sys pre-check reads under the file root."

- master_id: SG-HUNT-CORE-069
  unit: 1
  text: The machine facts of a test shall reach the write path as values or as the readers the options struct
    of the write path scripts, because no test reads the CPUID or the installed layout of its host.
  reason: The options-struct route for machine facts was the branch-time test design. The lasting rule that
    hunt test machine facts come through the topology seam and not CPUID or the host layout stands in SG-HUNT-CORE-069,
    so the design note adds no separate rule.
  ruling: Case rdct_product_cases::product.hunt.machine_seams decides SG-HUNT-CORE-069, which reads hunt
    test machine facts through the topology seam, not CPUID or the host layout.

- master_id: SG-HUNT-CORE-070
  unit: 3
  text: No test shall carry no wall-clock instant, and where the hunter core reads time it
  reason: The no-wall-clock sentence over the hunter tests was a branch-time test rule. The lasting rule
    that a record carries no wall-clock instant stands in SG-HUNT-CORE-403, so the fragment adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.record_no_wallclock decides SG-HUNT-CORE-403, which carries
    no wall-clock instant in a record.

- master_id: SG-HUNT-CORE-071
  unit: 0
  text: No fixed cpu number shall stand in code or in a test of the hunter core, and the suite
  reason: The no-fixed-cpu demand was the branch-time test rule for the hunter suite. The lasting rule that
    no test names a made-up cpu and the counters suite passes under taskset stands in SG-HARN-EXECUTION-511.2,
    so the demand adds no separate rule.
  ruling: Case rdct_product_cases::product.counters.taskset decides SG-HARN-EXECUTION-511.2, which runs
    no test that names a made-up cpu and passes the counters suite under taskset.

- master_id: SG-HUNT-CORE-071
  unit: 1
  text: No fixed cpu number shall pass under `taskset -c 0,1` and on a 2-cpu host.
  reason: The taskset and two-cpu host run was a branch-time acceptance command. The lasting rule that the
    suite passes under taskset on two cpus and on a two-cpu host stands in SG-HARN-GRAPH-027, so the command
    adds no separate rule.
  ruling: Case harness_graph_gate_test::graph.two_cpus decides SG-HARN-GRAPH-027, which passes the suite
    under taskset -c 0,1 and on a two-cpu host.

- master_id: SG-HUNT-CORE-071
  unit: 2
  text: A narrow-mask run shall take an output root under the build directory, so the machine facts that
    mask yields never overwrite the committed record.
  reason: The build-directory output root for a narrow-mask run was a branch-time test instruction. The
    lasting rule that the harness takes an output root, defaulting to the validation directory, for planted-tree
    tests stands in SG-HUNT-CORE-039 and SG-HUNT-CORE-040, so the instruction adds no separate rule.
  ruling: Case harness_host_record_test::record.roots decides SG-HUNT-CORE-039 and SG-HUNT-CORE-040, which
    take an output root and write no record outside it.

- master_id: SG-HUNT-CORE-073
  unit: 0
  text: '`README.md` shall carry the target in 25 lines or fewer inside `## Quick start`, in the shape of
    one purpose sentence, one block marked with a region of `example/quickstart.sh` and one result sentence
    naming both exit statuses, and `docs/pages/building.md`'
  reason: The 25-line quick start block was a one-time README edit for this change. The lasting rules that
    each docs example has a run_docs target and entry and that each example carries its expected file stand
    in SG-HARN-EXECUTION-114 and SG-HARN-EXECUTION-551, so the block adds no separate rule.
  ruling: Case rdct_product_cases::product.example.run_entry decides SG-HARN-EXECUTION-114, which gives
    each docs example a run_docs target, a run-examples entry, and no compile-only snippet target. Case
    foundation_docs::mainpage.example_program_source decides SG-HARN-EXECUTION-551, which carries one example
    program with its expected file as a docs example target.

- master_id: SG-HUNT-CORE-073
  unit: 1
  text: '`README.md` shall carry the section that names the record path shape, the staleness rules and the
    exit statuses of both paths.'
  reason: The README section naming the record path shape, staleness rules, and exit statuses was a one-time
    documentation edit. The lasting staleness rule and the record path line stand in SG-HUNT-CORE-062 and
    SG-HUNT-CORE-042, so the edit adds no separate rule.
  ruling: "For unit 1, case harness_host_record_check_test::record.check_stale decides SG-HUNT-CORE-062, which marks a record stale for an outdated version, missing evidence path, missing cited line, or unmapped identity. Case harness_host_record_test::record.roots decides SG-HUNT-CORE-042, which prints one line naming the CPU type and written record path."

- master_id: SG-HUNT-CORE-073
  unit: 2
  text: No row shall join the root page's `Name` table or `Option` table, because the hunter core adds no
    public name and no option (the requirement, the requirement).
  reason: The no-row-in-the-root-tables sentence was a branch-time check that the hunter core adds no public
    name and no option. The lasting rules that the change adds no public name and no option row stand in
    SG-HUNT-CORE-405 and SG-HUNT-CORE-083, so the check adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.hunt.public_name_set decides SG-HUNT-CORE-405, which adds no public name to the installed headers for unit 2. Case harness_cli_table_test::table.value_blocks decides SG-HUNT-CORE-083, which adds no option row and moves no option value."

- master_id: SG-HUNT-CORE-074
  unit: 0
  text: 'Coverage of the code the hunter core adds under `source/`, the roots `cmake/coverage.cmake` measures,
    shall read 100% lines and 100% branches, the figure `tools/dbc/coverage_gate.sh` reports for them: lines
    at the full figure and any branch shortfall inside the standing allowance, while the files the hunter
    core adds read 100.0% on both.'
  reason: The 100 percent coverage demand on the hunter code under source/ was the change's bar. The lasting
    branch-shortfall allowance rule and the rule that coverage roots measure application code stand in SG-HARN-COMPARISON-719
    and SG-FND-CONTRACTS-032, so the change bar adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.harness.branch_shortfall decides SG-HARN-COMPARISON-719, which keeps the branch shortfall at or below the recorded allowance for unit 0 of SG-HUNT-CORE-074. Case foundation_docs::contracts.coverage_roots decides SG-FND-CONTRACTS-032, which excludes the facility's own check machinery from line and branch coverage."

- master_id: SG-HUNT-CORE-074
  unit: 1
  text: 'The two thin programs under `tools/` stand inside those roots beside the library entry points they
    call, and shall each run as a CTest entry: the reader over the committed records, the writer over one
    malformed-argument invocation pinned by a passing pattern.'
  reason: The two thin tools programs and their CTest entries were one-time build wiring for this change.
    The lasting validate-target rule and the usage rule for the new invocation paths stand in SG-HUNT-CORE-038
    and SG-HUNT-CORE-041, so the wiring adds no separate rule.
  ruling: "Case rdct_product_cases::product.build.validate_target decides SG-HUNT-CORE-038, which offers a validate target that writes and checks one host record for unit 1. For unit 1, case harness_host_record_test::record.usage decides SG-HUNT-CORE-041, which prints one line on standard error and exits 2 for an unusable argument."

- master_id: SG-HUNT-CORE-074
  unit: 2
  text: Each entry point shall stand in `source/harness/detail/` and
  reason: The source/harness/detail entry-point placement was a branch-time source layout instruction. The
    lasting rule that the report writer and reader stand in new translation units and the usage rule stand
    in SG-HARN-REPORTING-077 and SG-HUNT-CORE-041, so the layout note adds no separate rule.
  ruling: "Case rdct_product_cases::product.source.writer_reader_tus decides SG-HARN-REPORTING-077, which adds the report writer and reader in new translation units. For unit 2, case harness_host_record_test::record.usage decides SG-HUNT-CORE-041, which prints one line on standard error and exits 2 for an unusable argument."

- master_id: SG-HUNT-CORE-074
  unit: 3
  text: Each entry point shall parse its arguments before any host read, so every usage arm of either program
    runs in-process through that entry point and stands covered by the roots above (the requirement).
  reason: The parse-before-host-read demand was a branch-time testability instruction for the two programs.
    The lasting rule that an unusable argument of a new invocation path prints one line on standard error
    and exits 2 stands in SG-HUNT-CORE-041, so the instruction adds no separate rule.
  ruling: Case harness_host_record_test::record.usage decides SG-HUNT-CORE-041, which reports an unusable
    argument of a new invocation path with one standard-error line and exit status 2.

- master_id: SG-HUNT-CORE-074
  unit: 4
  text: No `LCOV_EXCL` marker and no new `--ignore-errors` entry shall join.
  reason: The no new `LCOV_EXCL` marker and no new `--ignore-errors` entry demand was the change's coverage
    hygiene bar. The lasting rule that no coverage-exclusion marker stands under source/harness and the
    no-exclusion-setting rule stand in SG-HARN-EXECUTION-695 and SG-HARN-COMPARISON-015, so the bar adds
    no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.exec.marker_absent decides SG-HARN-EXECUTION-695, which holds no coverage-exclusion marker under source/harness across the coverage run. For unit 4, case rdct_product_cases::product.coverage.no_exclusions decides SG-HARN-COMPARISON-015, which adds no exclusion setting and keeps the accepted exceptions."

- master_id: SG-HUNT-CORE-075
  unit: 0
  text: The lane shall report which coverage keep-set patterns and which allowance rows no longer match
    code, with the coverage trace as evidence, and
  reason: The lane report of stale keep-set patterns and allowance rows was a branch-time review action.
    The lasting rule that the gate reports a coverage keep-set pattern or allowance row matching no code
    line stands in SG-HARN-EXECUTION-651, so the review action adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.keep_set decides SG-HARN-EXECUTION-651, which reports
    each keep-set pattern or allowance row whose match to code has gone.

- master_id: SG-HUNT-CORE-075
  unit: 1
  text: The lane shall ask before any of them is removed (the requirement of the requirement the waiver
    note of 2026-10-26).
  reason: The ask-before-removal sentence was a branch-time review instruction for the coverage keep-set.
    The lasting rule that the gate reports an unmatched keep-set pattern or allowance row stands in SG-HARN-EXECUTION-651,
    so the instruction adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.keep_set decides SG-HARN-EXECUTION-651, which reports
    each keep-set pattern or allowance row that matches no code line.

- master_id: SG-HUNT-CORE-076
  unit: 0
  text: No lambda shall stand inside an `SG_*` macro, contract-only helpers
  reason: The no-lambda and maybe-unused contract rules were a branch-time review checklist for the new
    contracts. The lasting rules that no lambda stands inside an SG macro and that each contract-only helper
    carries maybe_unused stand in SG-HARN-EXECUTION-687 and SG-HUNT-CORE-404, so the checklist adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.macro.no_lambda decides SG-HARN-EXECUTION-687, which forbids
    a lambda expression inside an SG macro. Case rdct_migrated_cases::migrated.hunt.maybe_unused decides
    SG-HUNT-CORE-404, which puts maybe_unused on every contract-only helper.

- master_id: SG-HUNT-CORE-076
  unit: 1
  text: No lambda shall carry `[[maybe_unused]]`, and simdjson
  reason: The no-lambda-with-maybe_unused sentence was a branch-time naming check. The lasting maybe_unused
    rule for contract-only helpers and the no-lambda-SG-macro rule stand in SG-HUNT-CORE-404 and SG-HARN-EXECUTION-687,
    so the check adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.hunt.maybe_unused decides SG-HUNT-CORE-404, which requires maybe_unused on each contract-only helper for unit 1. Case rdct_migrated_cases::migrated.macro.no_lambda decides SG-HARN-EXECUTION-687, which places no lambda inside an SG macro for unit 1."

- master_id: SG-HUNT-CORE-076
  unit: 2
  text: No lambda shall stand the only JSON reader.
  reason: The no-lambda-as-sole-JSON-reader sentence was a branch-time implementation check. The lasting
    rule that simdjson is the only JSON reader stands in SG-HUNT-CORE-059, so the check adds no separate
    rule.
  ruling: Case rdct_product_cases::product.json.single_reader decides SG-HUNT-CORE-059, which uses simdjson
    as the only JSON reader.

- master_id: SG-HUNT-CORE-077
  unit: 2
  text: no report schema and no option table shall move
  reason: The no-move sentence for the report schema and option table was a branch-time scope check. The
    lasting hunt-key schema rule and the option reference rule stand in SG-HUNT-CORE-024 and SG-HARN-EXECUTION-703,
    so the scope check adds no separate rule.
  ruling: "For unit 2, case harness_hunt_json_test::json.schema_keys decides SG-HUNT-CORE-024, which adds the hunt keys to the report schema at the next free version. Case rdct_migrated_cases::migrated.exec.option_reference decides SG-HARN-EXECUTION-703, which rejects an option reference row the table does not carry."

- master_id: SG-HUNT-CORE-077
  unit: 6
  text: no report schema and no option table shall join `include/speedgun-ng/`.
  reason: The no-join sentence for the report schema and option table under include/speedgun-ng was a branch-time
    scope check. The lasting no-public-name rule and the hunt-key schema rule stand in SG-HUNT-CORE-405
    and SG-HUNT-CORE-024, so the scope check adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.hunt.public_name_set decides SG-HUNT-CORE-405, which adds no public name to the installed headers for unit 6. For unit 6, case harness_hunt_json_test::json.schema_keys decides SG-HUNT-CORE-024, which adds the hunt keys to the report schema at the next free version."

- master_id: SG-HUNT-CORE-078
  unit: 0
  text: The lane shall commit the record its own host writes.
  reason: The commit-the-record-its-host-writes demand was a branch-time evidence step. The lasting rule
    that the harness records the hunter rows of a CPU type once its host writes the record stands in SG-HUNT-CORE-053,
    so the step adds no separate rule.
  ruling: Case harness_host_record_check_test::record.check_rows decides SG-HUNT-CORE-053, which records
    the hunter rows of a CPU type once its host writes the record.

- master_id: SG-HUNT-CORE-079
  unit: 0
  text: No host name and no person name shall be authored into any file the hunter core adds
  reason: The no-host-name and no-person-name rule was a branch-time authorship check on the files the hunter
    core adds. The lasting rule that no file the change adds carries a host name or person name stands in
    SG-HUNT-CORE-412, so the check adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.identity_tokens decides SG-HUNT-CORE-412, which authors
    no host name or person name into a file it adds.

- master_id: SG-HUNT-CORE-080
  unit: 0
  text: The pre-push run shall carry one step that builds the `validate` target and fails the run with the
    status that target answers.
  reason: The pre-push validate step was a branch-time CI wiring instruction. The lasting rule that the
    validate target writes one host record, checks it, and fails a bad step stands in SG-HUNT-CORE-038,
    so the wiring adds no separate rule.
  ruling: "Case rdct_product_cases::product.build.validate_target decides SG-HUNT-CORE-038, which offers a validate target that writes and checks one host record for unit 0."

- master_id: SG-HUNT-CORE-080
  unit: 1
  text: 'CI shall check the committed records with the reader alone: the check runs the reader over the
    records under `validation/` against the schema under `docs/schema`, it writes no record and reads no
    host (the requirement), and it stands inside a job that builds the tests.'
  reason: The CI record check with the reader alone was a branch-time CI wiring instruction. The lasting
    no-hardware check scope and the output-root rule stand in SG-HUNT-CORE-420, SG-HUNT-CORE-039, and SG-HUNT-CORE-061,
    so the wiring adds no separate rule.
  ruling: "For unit 1, case rdct_migrated_cases::migrated.hunt.check_scope decides SG-HUNT-CORE-420, which runs the check with no hardware, /proc, /sys, token, or network. Case harness_host_record_test::record.roots decides SG-HUNT-CORE-039, which takes a tree root and an output root for planted-tree tests. Case harness_host_record_check_test::record.check_listing decides SG-HUNT-CORE-061, which checks every committed record against the pinned schema."

- master_id: SG-HUNT-CORE-082
  unit: 0
  text: A `SOVERSION` shall rise only when that target's public ABI changes, the archive `SOVERSION`
  reason: The SOVERSION-rise and archive-SOVERSION sentences restated the version rule for the merge. The
    lasting rule that a public call raises the project version and harness SOVERSION while the archive SOVERSION
    stays, with both numbers kept unless a layout moves, stands in SG-HARN-EXECUTION-328 and SG-CNT-METRICS-037,
    so the restatement adds no separate rule.
  ruling: "Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which raises the version and harness SOVERSION on a public call and keeps the archive SOVERSION. For unit 0 of SG-HUNT-CORE-082, Case rdct_migrated_cases::migrated.version.soversion_both decides SG-CNT-METRICS-037, which keeps both SOVERSION numbers unless a layout moves."

- master_id: SG-HUNT-CORE-082
  unit: 1
  text: A `SOVERSION` shall stay `4`, and a `SOVERSION`
  reason: The archive SOVERSION 4 figure was the branch-time value for this change. The lasting rule that
    the archive SOVERSION stays when the harness SOVERSION rises stands in SG-HARN-EXECUTION-328, so the
    figure adds no separate rule.
  ruling: Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which keeps
    the archive SOVERSION when a public call raises the harness SOVERSION.

- master_id: SG-HUNT-CORE-082
  unit: 2
  text: A `SOVERSION` shall never go down (D-11).
  reason: The SOVERSION-never-down rule was a branch-time version note. The lasting rule that a public signature
    or layout change bumps SOVERSION and that a public call raises the harness SOVERSION stands in SG-CNT-COLLECTION-164.1
    and SG-HARN-EXECUTION-328, so the note adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.version.soversion_rule decides SG-CNT-COLLECTION-164.1, which bumps SOVERSION when a public signature or record layout changes. Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which raises the version and harness SOVERSION on a public call for unit 2."

- master_id: SG-HUNT-CORE-084
  unit: 0
  text: 'The versions shall agree in each file the merge touched: the project version, the report schema
    version, both `SOVERSION` lines, and the version figures in the docs samples.'
  reason: The version-agreement check across the merge-touched files was a branch-time merge check. The
    lasting rule that quoted version lines must agree with the project version and that both SOVERSION numbers
    stay unless a layout moves stands in SG-HARN-EXECUTION-638 and SG-CNT-METRICS-037, so the merge check
    adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.version.quoted_lines decides SG-HARN-EXECUTION-638, which rejects a tree whose quoted version lines disagree with the project version. For unit 0 of SG-HUNT-CORE-084, Case rdct_migrated_cases::migrated.version.soversion_both decides SG-CNT-METRICS-037, which keeps both SOVERSION numbers unless a layout moves."

- master_id: SG-HUNT-CORE-085
  unit: 0
  text: The hunter core shall keep the shadow rename (`7d8dfdd`) and pass the build of each CI preset.
  reason: The shadow-rename commit and per-preset build demand was a branch-time history instruction. The
    lasting rule that every remaining preset resolves and stays valid, with the existing preset names and
    inheritance kept, stands in SG-FND-PLATFORM-010 and SG-HARN-EXECUTION-625, so the history instruction
    adds no separate rule.
  ruling: Case foundation_gate::platform_presets_valid decides SG-FND-PLATFORM-010, which leaves every remaining
    preset valid. Case rdct_product_cases::product.presets.inheritance decides SG-HARN-EXECUTION-625, which
    keeps the names and inheritance of every existing preset.

- master_id: SG-HUNT-CORE-086
  unit: 0
  text: The hunter core shall anchor the mutation test at schema `1.5` (`658af81`)
  reason: The mutation-test anchor at schema 1.5 was a branch-time test fixture edit. The lasting hunt-key
    schema rule and the one-schema-version rule stand in SG-HUNT-CORE-024 and SG-CNT-PROBE-033.3, so the
    fixture edit adds no separate rule.
  ruling: "For unit 0, case harness_hunt_json_test::json.schema_keys decides SG-HUNT-CORE-024, which adds the hunt keys to the report schema at the next free version. Case rdct_product_cases::product.report.schema_minor decides SG-CNT-PROBE-033.3, which carries one schema version in the writer and the schema text."

- master_id: SG-HUNT-CORE-086
  unit: 2
  text: remove no `1.4` figure from the test.
  reason: The keep-the-1.4-figure sentence was a branch-time instruction about the same mutation test. The
    lasting hunt-key schema rule and the one-schema-version rule stand in SG-HUNT-CORE-024 and SG-CNT-PROBE-033.3,
    so the instruction adds no separate rule.
  ruling: "Case harness_hunt_json_test::json.schema_keys decides SG-HUNT-CORE-024, which adds the hunt keys at the next free schema version for unit 2. Case rdct_product_cases::product.report.schema_minor decides SG-CNT-PROBE-033.3, which keeps one schema version across the writer and the schema text."

- master_id: SG-HUNT-CORE-087
  unit: 0
  text: The hunter core shall keep the hunt-block rows (`1c47e66`, `d7e22c2`), pass the test
  reason: The keep-the-hunt-block-rows commits were branch-time history markers. The lasting rule that the
    hunt block prints in the named order stands in SG-HUNT-CORE-019, so the markers add no separate rule.
  ruling: Case harness_hunt_report_test::report.hunt_block_order decides SG-HUNT-CORE-019, which prints
    the top events table, the skipped list, and the plan summary after the benchmark tables.

- master_id: SG-HUNT-CORE-087
  unit: 1
  text: report no `clang-format 18.1.8` change.
  reason: The no-clang-format-18.1.8-change report was a branch-time review note. The lasting rule that
    the gate stops when clang-format reports a version other than the pinned one stands in SG-HUNT-BUDGETS-030.1,
    so the note adds no separate rule.
  ruling: Case rdct_product_cases::product.prepush.bad_input_stops decides SG-HUNT-BUDGETS-030.1, which
    stops when clang-format reports a version other than the pinned one.
- master_id: SG-HUNT-CORE-088
  unit: 0
  text: The hunter core shall keep the trim (`cd2f2f1`, `f507b8f`)
  reason: The trim of two commits was a branch-time history repair. No requirement pins a commit hash,
    and the lasting rule that master history is not rewritten stands in SG-HARN-EXECUTION-683, so the
    hash list adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.history.rewrite decides SG-HARN-EXECUTION-683, which refuses
    a branch that rewrites master history.
- master_id: SG-HUNT-CORE-088
  unit: 1
  text: keep `README.md` at 835 lines
  reason: The 835-line figure was the README page cap measured at that head. The lasting rule that the
    drift gate holds the measured page cap stands in SG-HARN-EXECUTION-169, so the fixed figure adds no
    separate rule.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-169, which keeps the
    section cap at 25 and holds the measured page cap.
- master_id: SG-HUNT-CORE-088
  unit: 2
  text: keep `PAGE_LINE_CAP` once, and pass the drift gate.
  reason: One PAGE_LINE_CAP definition and a passing drift gate were checks at that head. The lasting
    rule that a section passes at its own cap and fails one line over stands in SG-HARN-EXECUTION-125.6,
    so the check adds no separate rule.
  ruling: Case rdct_product_cases::product.drift.section_cap decides SG-HARN-EXECUTION-125.6, which shows
    a section at its own override cap passing and one line over failing.
- master_id: SG-HUNT-CORE-089
  unit: 0
  text: The hunter core shall keep the affinity-cpu scenario (`502d42b`) and pass the test under `taskset
    -c 0,1`, `taskset -c 0-3`, and the full mask.
  reason: The affinity-cpu scenario hash named a branch-time commit. The lasting rule that the acceptance
    suite passes under a restricted affinity mask stands in SG-HARN-EXECUTION-513.2, so the hash and the
    mask list add no separate rule.
  ruling: Case rdct_product_cases::product.tests.cpu_affinity decides SG-HARN-EXECUTION-513.2, which passes
    the counters suite under taskset on two allowed cpus.
- master_id: SG-HUNT-CORE-090
  unit: 0
  text: The hunter core shall keep the lint job of run `40438223916` passing with the spell step.
  reason: CI run 40438223916 was one branch-time run. The lasting rule that the CI gate runs the format,
    spell, drift, prose, clang-tidy, and cppcheck commands stands in SG-HARN-EXECUTION-513.1, so the run
    number adds no separate rule.
  ruling: Case foundation_docs::ci.gate_commands decides SG-HARN-EXECUTION-513.1, which runs the format,
    spell, drift, prose, clang-tidy, and cppcheck commands in CI.
- master_id: SG-HUNT-CORE-091
  unit: 0
  text: The hunter core component shall each of the twelve reverts is on master, found by `git log --grep`
    on its hash (PC-6)
  reason: The hash search and the master suite run were branch-time checks of the base. The lasting rule
    that the twelve reverts stay on the base branch stands in SG-HUNT-CORE-406, so the search and the
    run add no separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.reverts_present decides SG-HUNT-CORE-406, which keeps
    the twelve reverts on the base branch.
- master_id: SG-HUNT-CORE-092
  unit: 0
  text: The hunter core shall keep the `setenv`, `GCOV_PREFIX`, and `sgcov` scan over `test/source` empty
  reason: The empty setenv, GCOV_PREFIX, and sgcov scan over test/source was a head-time cleanliness check.
    The lasting rules stand in SG-HUNT-CORE-407 and SG-HUNT-CORE-407.1, so the scan adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.test_setenv decides SG-HUNT-CORE-407 and case rdct_migrated_cases::migrated.hunt.coverage_scan
    decides SG-HUNT-CORE-407.1, which refuse a test that calls setenv or names GCOV_PREFIX or sgcov.
- master_id: SG-HUNT-CORE-093
  unit: 0
  text: The hunter core shall keep the rank mark outside the macro (`42ba692`, `hunt_plan.cpp:97`) and
    place no lambda inside an `SG_*` macro in `source/` or `include/`.
  reason: The rank-mark commit and the hunt_plan.cpp line were branch-time locations. The lasting rule
    that no lambda stands inside an SG macro stands in SG-HARN-EXECUTION-687, so the locations add no
    separate rule.
  ruling: Case rdct_migrated_cases::migrated.macro.no_lambda decides SG-HARN-EXECUTION-687, which refuses
    a lambda inside an SG macro and prints the macro name.
- master_id: SG-HUNT-CORE-094
  unit: 0
  text: The hunter core shall keep the online-set seam (`topology.cpp:327` to `:366`) and both bounds
    (`execution_context.cpp:655`, `jitter_probe.cpp:711`).
  reason: The topology.cpp, execution_context.cpp, and jitter_probe.cpp line ranges were head-time code
    locations. The lasting rule that the suite reads cpus through the online-set seam stands in SG-HARN-GRAPH-027,
    so the ranges add no separate rule.
  ruling: Case harness_graph_gate_test::graph.two_cpus decides SG-HARN-GRAPH-027, which passes the suite
    on a two-cpu host with the online set injected.
- master_id: SG-HUNT-CORE-095
  unit: 0
  text: The hunter core shall keep the duplicate-cpu requirement with its three records.
  reason: Keeping the duplicate-cpu requirement with its three records was a registry bookkeeping note.
    The lasting duplicate-cpu rule stands in SG-HUNT-CORE-109, so the note adds no separate rule.
  ruling: Case harness_jitter_cli_test::jitter.duplicate_cpu decides SG-HUNT-CORE-109, which tests the
    duplicate-cpu exit for the list and range shapes.
- master_id: SG-HUNT-CORE-098
  unit: 0
  text: the hunt samples shall be re-recorded from the current build (`docs/pages/harness.md:1509`, `example/docs/hunt_rank.expected:2`)
  reason: The hunt sample refresh named the page and expected-file lines of that head. The lasting rule
    that a recorded console block matches its example output stands in SG-HARN-EXECUTION-677, so the refresh
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.docs.recorded_block decides SG-HARN-EXECUTION-677, which
    rejects a recorded block that differs from its example output.
- master_id: SG-HUNT-CORE-098
  unit: 2
  text: a sweep over the three features' docs shall check each option, key and exit status against the
    code, and each disagreement
  reason: The sweep over three feature docs was a branch-time review pass. The lasting rule that a docs
    sample names every code option and key stands in SG-HARN-EXECUTION-673, so the sweep adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.docs.sample_agreement decides SG-HARN-EXECUTION-673, which
    rejects a docs sample that omits a code option or key.
- master_id: SG-HUNT-CORE-098
  unit: 3
  text: a sweep over the three features' docs shall carry its fix or its pull-request question.
  reason: Carrying each disagreement as a fix or a pull-request question was the review closing rule.
    The lasting rule that a docs sample agrees with the code stands in SG-HARN-EXECUTION-673, so the disposition
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.docs.sample_agreement decides SG-HARN-EXECUTION-673, which
    prints the option a sample omits.
- master_id: SG-HUNT-CORE-100
  unit: 0
  text: the `loop_shape` failure under GCC 14 shall be reproduced with the Rocky toolchain, the cause
  reason: The Rocky reproduction and the GCC 14 cause were branch-time diagnosis. The lasting rule that
    the loop shape passes every supported compiler stands in SG-HUNT-CORE-408, so the diagnosis adds no
    separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.loop_shape decides SG-HUNT-CORE-408, which keeps the
    loop shape every supported compiler accepts.
- master_id: SG-HUNT-CORE-100
  unit: 1
  text: the `loop_shape` failure under GCC 14 shall be named, and the fix
  reason: The named cause and the fix in code or test were the same one-time repair. The lasting rule
    that the timed loop shape holds at O2 stands in SG-HARN-REGISTRATION-009.4, so the cause and fix add
    no separate rule.
  ruling: Case rdct_product_cases::product.gate.loop_shape_o2 decides SG-HARN-REGISTRATION-009.4, which
    keeps the timed loop shape at the O2 optimization level.
- master_id: SG-HUNT-CORE-100
  unit: 4
  text: the `test` job (GCC 15.2.0) shall still pass.
  reason: The GCC 15.2.0 test job was one CI run at that head. The lasting rule that CI runs the hard-gate
    jobs and waives none stands in SG-HARN-EXECUTION-513, so the job version adds no separate rule.
  ruling: Case foundation_docs::naming.hard_gate_list decides SG-HARN-EXECUTION-513, which runs the nine
    hard-gate jobs and waives none.
- master_id: SG-HUNT-CORE-102
  unit: 0
  text: the family-probe intermittent failure shall be root-caused and fixed
  reason: The family-probe root cause and fix were a branch-time repair. The lasting rule that no test
    adds a retry, a sleep, a timeout, or a debug print stands in SG-HARN-EXECUTION-688, so the repair
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.test.hygiene decides SG-HARN-EXECUTION-688, which rejects
    a test that adds a sleep, a retry loop, or a debug print.
- master_id: SG-HUNT-CORE-102
  unit: 5
  text: the `e781eda` print shall be removed in the fix commit.
  reason: Removing the e781eda print in the fix commit was one line of that repair. The lasting rule that
    no debug print joins a test stands in SG-HARN-EXECUTION-688, so the line adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.test.hygiene decides SG-HARN-EXECUTION-688, which prints
    the pattern present in a test that carries a debug print.
- master_id: SG-HUNT-CORE-104
  unit: 0
  text: the files PR 46, PR 47 and PR 49 added or changed (`git diff --name-only fea69c5 4f701ae`) shall
    carry requirement text with no person's name
  reason: The file list from the PR 46, PR 47, and PR 49 diff was a review scope. The lasting rule that
    the change writes no host name or person name stands in SG-HUNT-CORE-412, so the file list adds no
    separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.identity_tokens decides SG-HUNT-CORE-412, which authors
    no host name or person name into an added file.
- master_id: SG-HUNT-CORE-104
  unit: 1
  text: no acceptance wording and no host name
  reason: The ban on acceptance wording beside the identity ban was a branch-time text review. The lasting
    identity rule stands in SG-HUNT-CORE-412, so the wording clause adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.identity_tokens decides SG-HUNT-CORE-412, which refuses
    a host name or person name in an added file.
- master_id: SG-HUNT-CORE-104
  unit: 2
  text: the named targets of Baseline B shall be rewritten
  reason: The named Baseline B targets were the reviewed names at that head. The lasting rule that the
    gate-baseline commit is recorded stands in SG-FND-NAMING-308, so the target list adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.foundation.baseline_record decides SG-FND-NAMING-308, which
    records the gate-baseline commit with its tests, gate results, and finding count.
- master_id: SG-HUNT-CORE-104
  unit: 3
  text: '`LICENSE`, `CODEOWNERS` and `CMakeLists.txt` shall stay untouched.'
  reason: The untouched LICENSE, CODEOWNERS, and CMakeLists.txt list was a head-time scope guard. The
    lasting rule that a change touches no file outside its allowed set stands in SG-HARN-EXECUTION-682,
    so the list adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.change.scope decides SG-HARN-EXECUTION-682, which reports
    a path outside the allowed tree and docs set.
- master_id: SG-HUNT-CORE-105
  unit: 0
  text: the two comments at `cmake/coverage.cmake:57` and `:85` to `:86` shall be rewritten as what the
    code does, with no name and no decision record
  reason: Rewriting the two coverage.cmake comments was a branch-time source cleanup. The lasting rule
    that a source comment names no decision record stands in SG-HARN-EXECUTION-674, so the rewrite adds
    no separate rule.
  ruling: Case rdct_migrated_cases::migrated.comment.no_decision_record decides SG-HARN-EXECUTION-674,
    which rejects a source comment that names a decision record.
- master_id: SG-HUNT-CORE-105
  unit: 1
  text: no other change in that file shall ride the commit.
  reason: Keeping the commit to those two comments was a one-commit scope rule. The lasting rule that
    a change touches no file outside its allowed set stands in SG-HARN-EXECUTION-682, so the one-file
    guard adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.change.scope decides SG-HARN-EXECUTION-682, which prints
    the path that stands outside the allowed set.
- master_id: SG-HUNT-CORE-107
  unit: 0
  text: the batch-probe arm reachable through a family path shall be covered by tests
  reason: The batch-probe arm is reachable through a family path, and leaving it untested adds to the branch
    shortfall. The lasting rule that the shortfall stays within the recorded allowance stands in
    SG-HARN-COMPARISON-719, so the arm adds no separate rule.
  ruling: "Case rdct_migrated_cases::migrated.harness.branch_shortfall decides SG-HARN-COMPARISON-719, which keeps the branch shortfall at or below the recorded allowance for unit 0 of SG-HUNT-CORE-107."
- master_id: SG-HUNT-CORE-107
  unit: 1
  text: code no input can reach shall be deleted, and the reason
  reason: Deleting unreachable code and naming the reason in the commit body was a branch-time cleanup.
    The lasting rule that every cold branch has a listed position stands in SG-HARN-COMPARISON-717, so
    the commit-body note adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.harness.cold_branches decides SG-HARN-COMPARISON-717, which
    keeps a listed position for each cold branch.
- master_id: SG-HUNT-CORE-107
  unit: 2
  text: code no input can reach shall stand in the commit body (the arm runs only while `familyProbes`
    is empty).
  reason: The familyProbes-empty note in the commit body explained one deletion. The lasting rule that
    an unreachable branch is listed stands in SG-HARN-COMPARISON-717, so the explanation adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.harness.cold_branches decides SG-HARN-COMPARISON-717, which
    lists the cold branch the contract cannot reach.
- master_id: SG-HUNT-CORE-111
  unit: 0
  text: the zero list shall be re-taken from the compiler the coverage job uses on the branch head, and
    that compiler
  reason: The zero-list refresh named the coverage compiler at that head and the single allowed gate change.
    The lasting rules stand in SG-HARN-EXECUTION-656 and SG-HARN-EXECUTION-651, so the refresh adds no
    separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.waiver_gcov decides SG-HARN-EXECUTION-656 and case
    rdct_migrated_cases::migrated.coverage.keep_set decides SG-HARN-EXECUTION-651, which require a waiver
    row to carry its gcov block and arc data and a keep-set pattern to match code.
- master_id: SG-HUNT-CORE-111
  unit: 2
  text: a side a real input reaches shall get a test
  reason: A reached side getting a test was the coverage repair rule at that head. The lasting rule that
    a counters change holds 100 percent coverage stands in SG-CNT-COLLECTION-137, so the side list adds
    no separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.touched_scope decides SG-CNT-COLLECTION-137, which
    fails a counters change below 100 percent line, branch, or contract coverage.
- master_id: SG-HUNT-CORE-111
  unit: 3
  text: a side D-13 accepts shall be listed here with its `gcov` block and arc data
  reason: Listing each accepted side with its gcov block and arc data was the D-13 waiver rule. The lasting
    rule stands in SG-HARN-EXECUTION-656, so the list adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.waiver_gcov decides SG-HARN-EXECUTION-656, which
    rejects a waiver row that omits its gcov block or arc data.
- master_id: SG-HUNT-CORE-111
  unit: 4
  text: when no narrow filter removes exactly the proven sides, the item shall stop and the data
  reason: Stopping when no narrow filter removes exactly the proven sides was the D-13 decision rule.
    The lasting rule that a keep-set pattern matches code or is reported stands in SG-HARN-EXECUTION-651,
    so the stop rule adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.keep_set decides SG-HARN-EXECUTION-651, which reports
    a keep-set pattern or allowance row that matches no code line.
- master_id: SG-HUNT-CORE-111
  unit: 5
  text: when no narrow filter removes exactly the proven sides, the item shall go to the pull request
    as a question.
  reason: Sending the data to the pull request as a question was the review disposition. The lasting rule
    that a keep-set pattern matches code or is reported stands in SG-HARN-EXECUTION-651, so the disposition
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.coverage.keep_set decides SG-HARN-EXECUTION-651, which prints
    the keep-set pattern that matches no code line.
- master_id: SG-HUNT-CORE-116
  unit: 0
  text: the `SkippedKind` addition shall land when an item needs it, with the recorded ABI check.
  reason: The SkippedKind addition was conditional on an item that needed it, and no item needed it before
    the lane closed. The lasting skip-report rule stands in SG-HARN-EXECUTION-031, so the conditional
    addition adds no separate rule.
  ruling: Case harness_disabled_test::registration.disabled decides SG-HARN-EXECUTION-031, which reports
    the reason when a benchmark skips.
- master_id: SG-HUNT-CORE-118
  unit: 0
  text: the seam-publicity evidence shall stand in the record, and the archive `SOVERSION`
  reason: The archive SOVERSION 4 and the seam-publicity record note were measured at that head. The layout
    moved after it, and the lasting rule that both SOVERSION numbers stay unless an exported layout changes
    stands in SG-CNT-METRICS-037, so the figure adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.version.soversion_both decides SG-CNT-METRICS-037, which
    keeps both SOVERSION numbers and names any layout that moves.
- master_id: SG-HUNT-CORE-118
  unit: 1
  text: the seam-publicity evidence shall stay `4`.
  reason: The repeated SOVERSION 4 fragment named the archive value that later moved with the layout.
    The lasting version and ABI rule stands in SG-HARN-EXECUTION-328, so the fragment adds no separate
    rule.
  ruling: Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which
    raises the project version and harness SOVERSION, keeps the archive SOVERSION, and records the ABI
    check.
- master_id: SG-HUNT-CORE-123
  unit: 0
  text: the hunt parsers' process exit shall be checked against master and closed with evidence or fixed
    with a test.
  reason: Checking the hunt parser exits against master was a branch-time review. The lasting rule that
    the gate checks each hunt parser process exit stands in SG-HUNT-CORE-411, so the review adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.parser_exit decides SG-HUNT-CORE-411, which checks the
    process exit status of each hunt parser.
- master_id: SG-HUNT-CORE-129
  unit: 0
  text: the real-PMU test item shall be closed against the host's catalog, or the gap
  reason: Closing the real-PMU test item against the host catalog was a host-time review. The lasting
    rule that no test requires a real PMU stands in SG-HARN-EXECUTION-511, so the item adds no separate
    rule.
  ruling: Case rdct_product_cases::product.counters.fake_provider decides SG-HARN-EXECUTION-511, which
    runs no test that needs a real PMU.
- master_id: SG-HUNT-CORE-129
  unit: 1
  text: the real-PMU test item shall be named in the pull request.
  reason: Naming the real-PMU gap in the pull request was the review disposition. The lasting rule that
    the harness runs no test requiring a real PMU stands in SG-HARN-EXECUTION-218, so the disposition
    adds no separate rule.
  ruling: Case rdct_product_cases::product.tests.no_sleep_clock decides SG-HARN-EXECUTION-218, which
    runs no test that sleeps, reads a clock, or requires a real PMU.
- master_id: SG-HUNT-CORE-132
  unit: 0
  text: coverage shall reach 100% including `detail/hunt_selection.hpp` and the glob star arm, through
    real inputs and tests.
  reason: The header and glob arm were the uncovered positions at that head. The lasting rule that an
    uncovered gap line fails the coverage gate stands in SG-HARN-COMPARISON-003.1, so the file and arm
    add no separate rule.
  ruling: Case rdct_store_gate::coverage_gap_line decides SG-HARN-COMPARISON-003.1, which fails an lcov trace
    that leaves a scripted gap line uncovered.
- master_id: SG-HUNT-CORE-133
  unit: 1
  text: no e-mail form anywhere in the footer.
  reason: The exact footer text and the ban on an e-mail form were the commit-message rules at that head.
    The lasting rule that Refs stands before Approved-by stands in SG-FND-PROSE-025, so the exact footer
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.commit.footer decides SG-FND-PROSE-025, which keeps Refs
    before Approved-by in the footer block.
- master_id: SG-HUNT-CORE-135
  unit: 0
  text: Each fix shall ship with its test, written first and seen failing, in the same commit.
  reason: Writing the test first and seeing it fail was the repair order. The lasting rule that a fix
    commit ships its test stands in SG-HARN-EXECUTION-675, so the order adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.commit.ships_test decides SG-HARN-EXECUTION-675, which rejects
    a fix commit that adds no test file.
- master_id: SG-HUNT-CORE-136
  unit: 0
  text: No test shall call `setenv` or `clearenv`
  reason: The setenv and clearenv ban and the child environment rule split across two records at that
    head. The lasting rules stand in SG-HUNT-CORE-407 and SG-HUNT-CORE-413, so the sentence adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.test_setenv decides SG-HUNT-CORE-407 and case rdct_migrated_cases::migrated.hunt.child_environment
    decides SG-HUNT-CORE-413, which fail a test that calls setenv and pass a child variable through its
    environment array.
- master_id: SG-HUNT-CORE-138
  unit: 0
  text: Text from a user shall never make a contract fail.
  reason: The rule that user text never makes a contract fail was a branch-time contract repair. The lasting
    rule that user text is data, never a contract predicate, stands in SG-HUNT-CORE-422, so the sentence
    adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.hunt.user_text_data decides SG-HUNT-CORE-422, which treats
    user text as data and never as a contract predicate.
- master_id: SG-HUNT-CORE-141
  unit: 0
  text: Each figure in the records shall come from the CI run of the last pushed commit, and each job
    log
  reason: Reading each job log and taking each figure from the last pushed CI run was the acceptance recording
    rule. The lasting rule that a figure head equals the last pushed head stands in SG-HARN-EXECUTION-676,
    so the log read adds no separate rule.
  ruling: Case rdct_migrated_cases::migrated.ci.figure_head decides SG-HARN-EXECUTION-676, which rejects
    a figure whose head differs from the last pushed head.
- master_id: SG-HUNT-CORE-142
  unit: 2
  text: the page cap shall stay 835 (D-16).
  reason: The 835-line page cap was the cap measured at that head. The lasting rule that the drift gate
    holds the measured page cap beside the 25-line section cap stands in SG-HARN-EXECUTION-169, so the
    fixed figure adds no separate rule.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-169, which carries
    the noise section titles, keeps the section cap at 25, and holds the measured page cap.
- master_id: SG-HUNT-CORE-143
  unit: 0
  text: Each new commit shall pass `prose-lint` (M-13).
  reason: Passing prose-lint on each new commit was the push rule at that head. The lasting rule that
    the prose check passes before a push stands in SG-HARN-EXECUTION-664, so the commit rule adds no separate
    rule.
  ruling: Case rdct_migrated_cases::migrated.prose.push_gate decides SG-HARN-EXECUTION-664, which rejects
    a commit whose prose check fails before a push.
- master_id: SG-HUNT-CORE-147
  unit: 0
  text: 'A run with no node preset shall produce the same console report and the same JSON bytes as master
    apart from the version figures the report carries: the report version moves with the requirement,
    and the schema version stands at `1.6` on both sides.'
  reason: The schema version 1.6 figure and the master comparison were measured before the later schema
    minors. The lasting rule that a no-node-preset run keeps JSON byte parity apart from version figures
    stands in SG-HUNT-CORE-147, so the stale figure adds no separate rule.
  ruling: Case harness_json_report_test::json.identical_bytes decides SG-HUNT-CORE-147, which writes byte-identical
    JSON apart from version figures and stamps schemaVersion 1.17.
- master_id: SG-HUNT-CORE-155
  unit: 2
  text: the jitter probe's measurement windows shall keep the standing memory policy (D-4).
  reason: The jitter probe's windows keep the standing memory policy, and that policy is unchanged by
    this binding. The lasting binding rule stands in SG-HUNT-CORE-155, so the policy reference adds no
    separate jitter rule.
  ruling: Case harness_numa_placement_test::place.bind_start decides SG-HUNT-CORE-155, which binds each
    context at start to the planned node beside the cpu pin and keeps the memory policy.
- master_id: SG-HUNT-CORE-158
  unit: 1
  text: A binding the system denies shall validate the binding before the contexts spawn, binding and
    restoring each planned context's node in plan order, and the refusal line
  reason: The validation-order detail and the refusal line repeat the denied-binding rule. The lasting
    rule stands in SG-HUNT-CORE-158, whose refusal case shows no benchmark output ahead of the validation
    refusal, so the detail adds no separate rule.
  ruling: Case harness_numa_placement_test::place.refusal decides SG-HUNT-CORE-158, which refuses a denied
    binding with one line naming the context and node before any benchmark.
- master_id: SG-HUNT-CORE-162
  unit: 0
  text: The suite shall pass under `taskset -c 0,1` and on a 2-cpu single-node host, with the cpus and
    the nodes read from the injected topology and the real machine read carrying no fixed node number.
  reason: The single-node phrasing named the same two-cpu gate. The lasting rule that the suite passes
    under taskset -c 0,1 on a two-cpu host with the online set injected and no fixed node count stands
    in SG-HARN-GRAPH-027, so the phrasing adds no separate rule.
  ruling: Case harness_graph_gate_test::graph.two_cpus decides SG-HARN-GRAPH-027, which passes the suite
    on a two-cpu host with the online set injected and no test naming a fixed node count.
- master_id: SG-HUNT-CORE-163
  unit: 1
  text: 'No test shall read a clock: the binding carries no timing figure, and the timing bounds the suite
    keeps stand an order of magnitude inside the contamination signal they discriminate against (the record
    of the requirement).'
  reason: The unit states the no-clock rule and adds a timing-margin rationale measured at the snapshot.
    The lasting rule that no harness test sleeps or reads a clock stands in SG-HUNT-CORE-163, and the
    one-time margin figure carries no test.
  ruling: Case rdct_product_cases::product.tests.no_sleep_clock_hunt decides SG-HUNT-CORE-163, which scans
    the hunt and graph sources for sleep and clock tokens.
- master_id: SG-HUNT-CORE-164
  unit: 1
  text: naming the setting, the boot, the commands, the exit codes and the listing the run printed, with
    the merged pre-check run beside the placement runs
  reason: The field list of an NPS record was the lane record layout at the snapshot. The lasting rule
    that the record set equals the board menu stands in SG-HUNT-CORE-415, and the boot, command, and exit
    fields stand in SG-HARN-EXECUTION-646.
  ruling: Case rdct_migrated_cases::migrated.hunt.nps_records decides SG-HUNT-CORE-415; case rdct_migrated_cases::migrated.graph.acceptance_boot
    decides SG-HARN-EXECUTION-646, which names a missing boot field.
- master_id: SG-HUNT-CORE-164
  unit: 2
  text: a state the menu cannot produce shall stand recorded as out of reach, with the gap named (D-7).
  reason: The out-of-reach row for a menu state the board cannot produce was a lane record detail. The
    lasting rule that every board menu setting has one record stands in SG-HUNT-CORE-415, and its case
    rejects a record set that omits a setting.
  ruling: Case rdct_migrated_cases::migrated.hunt.nps_records decides SG-HUNT-CORE-415, which compares
    the record set with the board menu set.
- master_id: SG-HUNT-CORE-165
  unit: 0
  text: The README shall carry a section of at most 25 lines teaching the node plans, and the quick-reference
    table
  reason: The README node-plan section and its quick-reference rows were the docs delivery at the snapshot.
    The lasting section cap stands in SG-HARN-EXECUTION-169, and the reference table rule stands in SG-DOC-MAINPAGE-018.
  ruling: Case rdct_product_cases::product.drift.sections decides SG-HARN-EXECUTION-169, which keeps the
    25-line section cap; case foundation_docs::mainpage.api_table_surface decides SG-DOC-MAINPAGE-018.
- master_id: SG-HUNT-CORE-166
  unit: 0
  text: '`docs/pages/harness.md` shall carry the option and field detail beside the placement sections
    the requirement landed.'
  reason: The option and field detail on the harness guide page was the docs delivery at the snapshot.
    The lasting rule that every command-line option has a reference row stands in SG-DOC-MAINPAGE-019,
    and the drift gate holds the page caps in SG-HARN-EXECUTION-169.
  ruling: Case foundation_docs::mainpage.option_table_rows decides SG-DOC-MAINPAGE-019, which compares
    the reference rows with the declared options.
- master_id: SG-HUNT-CORE-170
  unit: 0
  text: 'A bad value shall refuse one line on standard error with exit status 2 before anything runs:
    an engine word outside the two, a `cpus` value outside the standing cpu-list rules, and a repeated
    key each name their fault'
  reason: The unit joins three parser faults that the store states in separate records. SG-HUNT-CORE-169
    states the engine, cpus, and duplicate-key parsing, SG-HUNT-CORE-170 states the refusal line and exit
    status, and SG-HARN-TOPOLOGY-050 states the cpus-key refusal.
  ruling: The engine, cpus and duplicate-key parser rule survives in SG-HUNT-CORE-169 and the refusal
    line and exit status in SG-HUNT-CORE-170, with cpus-key refusal in SG-HARN-TOPOLOGY-050; cases
    harness_noise_test::noise.grammar and harness_group_layout_test::groups.cpus_key decide them.
- master_id: SG-HUNT-CORE-173
  unit: 1
  text: the `precheck` object's `x-order` shall move in the same commit, and the top-level `x-order`
  reason: The schema minor 1.7 and the precheck x-order move were the schema edit at the snapshot. The
    later version move retired the number, and the lasting top-level x-order rule stands in SG-HUNT-CORE-097
    with the schema stamp in SG-HUNT-CORE-173.
  ruling: Case harness_json_schema_test::json.key_order decides SG-HUNT-CORE-097; case harness_json_schema_test::json.schema_stamp
    decides SG-HUNT-CORE-173, which reads the current schema stamp.
- master_id: SG-HUNT-CORE-175
  unit: 3
  text: A `cpus=` list naming a planned cpu shall not refuse the overlap
  reason: The overlap tolerance and the perturbation note were details of the tracer cpu-list rule at
    the snapshot. The lasting rule that the tracer cpus are the cpus key or the candidate set stands in
    SG-HUNT-CORE-175.
  ruling: Case harness_noise_test::noise.grammar decides SG-HUNT-CORE-175, which reads the tracer cpu
    list from the key and the candidates.
- master_id: SG-HUNT-CORE-176
  unit: 1
  text: run it across the pre-check window the standing grammar owns (every window in serial mode)
  reason: The serial-mode window grammar was the pre-check invocation at the snapshot. The lasting single-window
    tracer rule stands in SG-HUNT-CORE-176, and the serial windows are run one cpu at a time in SG-HARN-EXECUTION-342.
  ruling: Case harness_noise_test::noise.window decides SG-HUNT-CORE-176; case harness_precheck_test::precheck.serial
    decides SG-HARN-EXECUTION-342, which gives each serial cpu its own window.
- master_id: SG-HUNT-CORE-176
  unit: 3
  text: no second timing window shall join and no new probe context
  reason: The no-second-window and no-new-probe-context guard states the design boundary of the tracer
    at the snapshot. The lasting rule that the tracer runs across the one pre-check window stands in SG-HUNT-CORE-176.
  ruling: Case harness_noise_test::noise.window decides SG-HUNT-CORE-176, which runs the tracer across
    the pre-check window only.
- master_id: SG-HUNT-CORE-176
  unit: 7
  text: the run shall write no engine reset between serial windows, and the record's standing `serial`
    and `windowMs` fields name the window shape beside them.
  reason: The serial and windowMs record fields and the no-reset rule were the tracer record shape at
    the snapshot. The lasting no-reset proof stands in SG-HUNT-CORE-195.2, the serial windows in SG-HARN-EXECUTION-342,
    and the record shape in SG-HUNT-CORE-181.
  ruling: The no-engine-reset proof survives in SG-HUNT-CORE-195.2, the serial windows in
    SG-HARN-EXECUTION-342, and the tracer record shape in SG-HUNT-CORE-181; cases
    harness_noise_test::noise.window, harness_precheck_test::precheck.serial and
    harness_noise_report_test::noise.report_json decide those records.
- master_id: SG-HUNT-CORE-180
  unit: 0
  text: The console shall disclose the tracer engine's name and the cpus it ran on beside one figure line
    per source per tracer cpu, the sources in the NMI, IRQ, softirq, thread and hardware order.
  reason: The unit joins the engine and cpu disclosure with the named source order. SG-HUNT-CORE-180 states
    the engine and cpu disclosure with one line per source, and SG-HUNT-CORE-177 states the five source
    names and their order.
  ruling: Case harness_noise_report_test::noise.report_block decides SG-HUNT-CORE-180; case harness_noise_report_test::noise.report_figures
    decides SG-HUNT-CORE-177, which names the five sources.
- master_id: SG-HUNT-CORE-185
  unit: 1
  text: the tracer cpus shall come from the standing candidate resolution over the injected topology,
    and the suite
  reason: The injected-topology and suite-pass details describe the test seam for the tracer cpu rule.
    The lasting rule that the tracer cpus come from the candidate set stands in SG-HUNT-CORE-175, and
    the suite passes under taskset in SG-HARN-EXECUTION-511.2.
  ruling: Case harness_noise_test::noise.grammar decides SG-HUNT-CORE-175; case rdct_product_cases::product.counters.taskset
    decides SG-HARN-EXECUTION-511.2.
- master_id: SG-HUNT-CORE-185
  unit: 2
  text: the tracer cpus shall pass under `taskset -c 0,1` and on a 2-cpu host.
  reason: The two-cpu host and taskset run are the suite invocation at the snapshot. The lasting taskset
    rule stands in SG-HARN-EXECUTION-511.2 and SG-CNT-PROBE-043.2, which run the counters suite on two
    allowed cpus.
  ruling: Case rdct_product_cases::product.counters.taskset decides SG-HARN-EXECUTION-511.2 and SG-CNT-PROBE-043.2.
- master_id: SG-HUNT-CORE-186
  unit: 1
  text: 'No test shall read a clock: the tracer figures come from the injected files, and the timing bounds
    the suite keeps stand an order of magnitude inside the contamination signal they discriminate against
    (the record of `results/record.md`).'
  reason: The unit states the no-clock rule and adds the injected-file and timing-margin rationale. The
    lasting rule that no hunt test sleeps or reads a clock stands in SG-HUNT-CORE-186.
  ruling: Case rdct_product_cases::product.tests.no_sleep_clock_hunt decides SG-HUNT-CORE-186, which scans
    the hunt sources for sleep and clock tokens.
- master_id: SG-HUNT-CORE-187
  unit: 0
  text: 'The results directory shall carry the acceptance runs on the reference host before the lane closes:
    one record per run'
  reason: The results-directory acceptance records were the lane record set at the snapshot. The lasting
    record fields stand in SG-HARN-EXECUTION-648, and the probe engine and topology fields stand in SG-HARN-EXECUTION-653
    and SG-HARN-EXECUTION-654.
  ruling: SG-HARN-EXECUTION-648 keeps the results-directory acceptance record fields; SG-HARN-EXECUTION-653 and
    SG-HARN-EXECUTION-654 keep the probe engine and topology fields. Cases
    rdct_migrated_cases::migrated.acceptance.record_fields, rdct_migrated_cases::migrated.probe.acceptance_engine
    and rdct_migrated_cases::migrated.probe.acceptance_topology decide them. The per-run lane record was one-time
    snapshot.
- master_id: SG-HUNT-CORE-187
  unit: 1
  text: naming the commands, the exit codes, the engine and the per-CCD tables, one probe cpu per L3 group,
    each recorded figure naming the CCD and the tracer engine it came from, the CCD names read from the
    `--topology` listing the same host prints
  reason: The per-CCD tables, the probe cpu per L3 group, and the topology listing were the lane record
    content at the snapshot. The lasting engine and topology checks stand in SG-HARN-EXECUTION-653 and
    SG-HARN-EXECUTION-654.
  ruling: SG-HARN-EXECUTION-653 keeps the engine checks; SG-HARN-EXECUTION-654 keeps the topology checks. Cases
    rdct_migrated_cases::migrated.probe.acceptance_engine and
    rdct_migrated_cases::migrated.probe.acceptance_topology decide them. The per-CCD tables and topology listing
    were branch-time record content.
- master_id: SG-HUNT-CORE-188
  unit: 0
  text: The README shall carry a section of at most 25 lines teaching the tracer option, its disclosure
    rule and the perturbation note for a `cpus=` list naming a planned cpu, and the quick-reference table
  reason: The README tracer section and quick-reference rows were the docs delivery at the snapshot. The
    lasting section cap stands in SG-HARN-EXECUTION-169, and the feature linking rule stands in SG-DOC-MAINPAGE-017.
  ruling: SG-HARN-EXECUTION-169 keeps the README tracer section cap; SG-DOC-MAINPAGE-017 keeps the feature linking
    rule. Cases rdct_product_cases::product.drift.sections and foundation_docs::mainpage.section_line_cap decide
    them. The README delivery was branch-time documentation.
- master_id: SG-HUNT-CORE-189
  unit: 0
  text: '`docs/pages/harness.md` shall carry the option and field detail beside the pre-check sections
    the requirement landed.'
  reason: The pre-check option and field detail on the harness guide page was the docs delivery at the
    snapshot. The lasting section cap stands in SG-DOC-MAINPAGE-017, and the option reference rows stand
    in SG-DOC-MAINPAGE-019.
  ruling: SG-DOC-MAINPAGE-017 keeps the harness guide section cap; SG-DOC-MAINPAGE-019 keeps the option reference
    rows. Cases foundation_docs::mainpage.section_line_cap and foundation_docs::mainpage.option_table_rows decide
    them. The pre-check detail delivery was branch-time documentation.
- master_id: SG-HUNT-CORE-191
  unit: 2
  text: the report-json contract of the requirement shall gain the tracer keys
  reason: The report-json contract wording gained tracer keys at the snapshot. The lasting rule that the
    JSON pre-check record carries the engine, cpus, and five figures stands in SG-HUNT-CORE-181.
  ruling: Case harness_noise_report_test::noise.report_json decides SG-HUNT-CORE-181, which loads the
    same values back.
- master_id: SG-HUNT-CORE-191
  unit: 3
  text: the report-shape contract of the requirement shall gain the fold rows the tracer lines need
  reason: The report-shape contract fold rows were the docs-shape delivery at the snapshot. The lasting
    recorded-block rule stands in SG-HARN-EXECUTION-677, and the tracer record shape stands in SG-HUNT-CORE-181.
  ruling: SG-HARN-EXECUTION-677 keeps the recorded-block rule, and SG-HUNT-CORE-181 keeps the tracer record shape.
    Cases rdct_migrated_cases::migrated.docs.recorded_block and harness_noise_report_test::noise.report_json decide
    them. The contract fold rows were branch-time docs shape.
- master_id: SG-HUNT-CORE-193
  unit: 2
  text: simdjson shall stand the only JSON reader the change uses (the standing gate shape of the requirement
    the requirement).
  reason: The parenthetical gate-shape note restates the single-reader rule at the snapshot. The lasting
    rule that simdjson is the only JSON reader stands in SG-HUNT-CORE-059.
  ruling: Case rdct_product_cases::product.json.single_reader decides SG-HUNT-CORE-059, which scans the
    sources for other JSON readers.
- master_id: SG-HUNT-CORE-194
  unit: 4
  text: For `osnoise`, a line shall stand one period line when its last nine whitespace-separated tokens
    answer the verified shape, digits, digits, digits-dot-digits, then six groups of digits, and the token
    ahead of them ends with the timestamp colon
  reason: The osnoise period-line token grammar is the parsing rule at the snapshot. The lasting rule
    that the read parses period and activation lines and leaves header lines out stands in SG-HUNT-CORE-194.1,
    and the five-figure sum stands in SG-HUNT-CORE-194.2.
  ruling: SG-HUNT-CORE-194.1 keeps the period and activation line parsing rule; SG-HUNT-CORE-194.2 keeps the
    five-figure sum rule. Cases harness_noise_test::noise.parsed_forms and harness_noise_test::noise.figures decide
    them. The token format was the parsing rule at snapshot.
- master_id: SG-HUNT-CORE-195
  unit: 0
  text: 'The parsed-form cases shall stand in `test/source/harness_noise_test.cpp` through injected tracefs
    text: the verified osnoise period line and timerlat activation line shapes byte for byte from the
    host read, header legend lines, malformed lines, a mixed buffer of parsed and malformed lines whose
    sums come from the parsed lines alone, a buffer with lines and no parsed line, an empty buffer, a
    missing file, a zero counter column, and the per-source absence of the three `timerlat` sources.'
  reason: The unit lists the parsed-form test inputs at the snapshot. Those inputs are the cases of SG-HUNT-CORE-194.1,
    which states the parsed-form rule and its malformed and missing-buffer answers.
  ruling: Case harness_noise_test::noise.parsed_forms decides SG-HUNT-CORE-194.1, which reads mixed, malformed,
    legend, and empty buffers.
- master_id: SG-HUNT-CORE-195
  unit: 1
  text: The standing serial-window, `mode=both` and tracer-cpu-list rows, `theWindowLifecycleRows` and
    `theTracerCpuRows`, shall stand re-anchored from the retired count-file fixture to buffer text through
    the same seam, so the read-once-after-the-window and no-reset-between-windows proofs stay observable.
  reason: The count-file fixture re-anchoring was the test mechanism at the snapshot. The lasting append-between-reads
    proof stands in SG-HUNT-CORE-195.2, and the serial and both-mode runs are decided by the same window
    case.
  ruling: Case harness_noise_test::noise.window decides SG-HUNT-CORE-195.2, which appends a second period
    line between reads.
- master_id: SG-HUNT-CORE-195
  unit: 7
  text: The root and tracefs needs of the acceptance runs shall stand explicit in the record, and a run
    without the rights
  reason: The root and tracefs needs of an acceptance run were lane record fields at the snapshot. The
    lasting unavailable-tracer behavior stands in SG-HUNT-CORE-183, and the acceptance record fields stand
    in SG-HARN-EXECUTION-648.
  ruling: SG-HUNT-CORE-183 keeps the unavailable-tracer behavior; SG-HARN-EXECUTION-648 keeps the acceptance record
    fields. Cases harness_noise_test::noise.not_available and rdct_migrated_cases::migrated.acceptance.record_fields
    decide them. The root and tracefs record needs were branch-time fields.
- master_id: SG-HUNT-CORE-195
  unit: 8
  text: The root and tracefs needs of the acceptance runs shall stand BLOCKED with the command and the
    refusal.
  reason: The BLOCKED row for a run without root or tracefs was a lane record rule. The lasting blocked-row
    shape stands in SG-HARN-EXECUTION-643, and the unavailable-tracer behavior stands in SG-HUNT-CORE-183.
  ruling: SG-HARN-EXECUTION-643 keeps the blocked-row shape; SG-HUNT-CORE-183 keeps the unavailable-tracer behavior.
    Cases rdct_migrated_cases::migrated.sanitizer.blocked_head and harness_noise_test::noise.not_available decide
    them. The BLOCKED requirement was a lane record rule.
- master_id: SG-HUNT-CORE-202
  unit: 2
  text: A unit shall plant a listing that repeats a name and settle that rule in process, with no host
    claim (D-16).
  reason: The planted repeated-name listing and the no-host-claim demand describe the unit that decides
    SG-HUNT-CORE-202. The lasting rule answers the first repeated name's group in that record.
  ruling: Case harness_hunt_topdown_test::topdown.index_prefix decides SG-HUNT-CORE-202, which strips
    the device prefix and returns the first repeated row.
- master_id: SG-HUNT-CORE-206
  unit: 0
  text: 'The counters change shall stay the one accessor D-16 names: one header declaration, one definition
    in `topdown_select.cpp`'
  reason: The one header declaration and the definition in topdown_select.cpp were the code locations
    of the accessor. The lasting rule that the change adds one accessor and no counters source file stands
    in SG-HUNT-CORE-418.
  ruling: "Case rdct_migrated_cases::migrated.hunt.accessor_scope decides SG-HUNT-CORE-418, which rejects a second counters source for unit 0."
- master_id: SG-HUNT-CORE-206
  unit: 3
  text: no vendor table and no change to the `N10` selection.
  reason: The no-vendor-table and N10-selection-unchanged guard was a scope constraint on the accessor
    change. The lasting accessor scope stands in SG-HUNT-CORE-418, and the event-table ban stands in SG-HUNT-CORE-401.
  ruling: SG-HUNT-CORE-418 keeps the accessor scope; SG-HUNT-CORE-401 keeps the event-table ban. Cases
    rdct_migrated_cases::migrated.hunt.accessor_scope and rdct_migrated_cases::migrated.hunt.discovery_scope decide
    them. The no-vendor guard was a scope constraint.
- master_id: SG-HUNT-CORE-206
  unit: 4
  text: The node event list shall be read through `counters::TopdownNode::events` alone (D-1).
  reason: The demand to read the node event list through TopdownNode::events alone was an API detail of
    the change. The lasting event-list comparison stands in SG-HUNT-CORE-199.
  ruling: Case harness_hunt_topdown_test::topdown.no_node_for_alias decides SG-HUNT-CORE-199, which compares
    an event name with a node's list.
- master_id: SG-HUNT-CORE-207
  unit: 0
  text: Every record of `EntryHunt::entries` of a hunter run shall carry its area before the console,
    the document and any later reader see it, the ranked records and the unranked ones alike, since that
    list covers every planned column of the run.
  reason: The ranked-and-unranked scope and the planned-column rationale add context to the stamp rule.
    The lasting rule that every EntryHunt record carries its area before any consumer stands in SG-HUNT-CORE-207.
  ruling: Case harness_hunt_topdown_test::topdown.stamp_every_entry decides SG-HUNT-CORE-207, which stamps
    the unranked row too.
- master_id: SG-HUNT-CORE-209
  unit: 1
  text: The proof shall be a unit that settles areas on one `EntryHunt` and compares `toCounterSet` and
    `toCompareRules` against the same record with its areas unset, beside a diff of `source/harness/hunt_plan.cpp`
    and `source/harness/hunt_cli.cpp` that names no hunk at all, since those two files hold all four emit
    functions.
  reason: The proof unit and the zero-hunk file diff were the evidence shape at the snapshot. The lasting
    invariant stands in SG-HUNT-CORE-209, which states the unit comparison and the file diff.
  ruling: Case harness_hunt_rank_test::rank.emit_area_invariant decides SG-HUNT-CORE-209, which compares
    emitted bytes with areas set and unset.
- master_id: SG-HUNT-CORE-209
  unit: 2
  text: 'No live run shall carry this proof: AP-10 measures that the emitted bytes of one unchanged binary
    differ from run to run.'
  reason: The no-live-run rule cites the run-to-run byte variance measured at the snapshot. The lasting
    invariant and its unit proof stand in SG-HUNT-CORE-209.
  ruling: Case harness_hunt_rank_test::rank.emit_area_invariant decides SG-HUNT-CORE-209, which proves
    the invariant in a unit.
- master_id: SG-HUNT-CORE-210
  unit: 2
  text: '`source/harness/detail/options.hpp` shall stand unchanged (D-2).'
  reason: The unchanged options.hpp file was a code-state fact at the snapshot. The lasting rule that
    the hunt core adds no option or environment variable stands in SG-HUNT-CORE-421.
  ruling: Case rdct_migrated_cases::migrated.hunt.hunt_surface decides SG-HUNT-CORE-421, which compares
    the option and environment sets with the base.
- master_id: SG-HUNT-CORE-212
  unit: 2
  text: The combination shall add no refusal (D-2).
  reason: The no-refusal clause states that the combination adds no new error path. The lasting topdown-level
    rule stands in SG-HUNT-CORE-212, and no refusal is part of that single block rule.
  ruling: Case harness_hunt_cli_test::cli.topdown_level decides SG-HUNT-CORE-212, which selects the block
    level without a refusal.
- master_id: SG-HUNT-CORE-213
  unit: 3
  text: The guard of `printTopdownRefusal` (`source/harness/cli.cpp:303`) shall stay gated on `topdownLevel`
    alone, since the one-per-process rule is the single call at `:1583` and no stored state.
  reason: The printTopdownRefusal guard and the one-per-process call were code-location details at the
    snapshot. The lasting gate on the topdown option stands in SG-HUNT-CORE-213 and SG-HUNT-CORE-213.1.
  ruling: SG-HUNT-CORE-213 and SG-HUNT-CORE-213.1 keep the topdown gate. Cases
    harness_hunt_cli_test::cli.no_coverage_line and rdct_product_cases::product.tests.topdown_lines decide them. The
    function guard and call site were branch-time code details.
- master_id: SG-HUNT-CORE-214
  unit: 0
  text: The companion's answer shall reach the printer through a path that leaves `BenchmarkResult::topdown`
    unset, because that field writes the document (`source/harness/json_report.cpp:867-869`) and feeds
    the pass disclosure (`source/harness/report.cpp:305`).
  reason: The field-wiring rationale names code locations that write the document and the pass disclosure.
    The lasting rule that the companion answer leaves the topdown object absent stands in SG-HUNT-CORE-214.
  ruling: Case harness_hunt_cli_test::cli.no_topdown_document decides SG-HUNT-CORE-214, which writes a
    hunter document with no topdown key.
- master_id: SG-HUNT-CORE-214
  unit: 2
  text: The companion's pass shall run with the instance handoff clear, so neither the retried list nor
    the refused list prints (`source/harness/detail/internal.hpp:326-330`, `source/harness/runner.cpp:3076`
    and `:3112`).
  reason: The instance-handoff clear rule was an internal code-path constraint at the snapshot. The lasting
    no-topdown-object rule stands in SG-HUNT-CORE-214, and the pass-line gate stands in SG-HUNT-CORE-213.1.
  ruling: SG-HUNT-CORE-214 keeps the no-topdown-object rule; SG-HUNT-CORE-213.1 keeps the pass-line gate. Cases
    harness_hunt_cli_test::cli.no_topdown_document and rdct_product_cases::product.tests.topdown_lines decide them.
    The instance-handoff clear was an internal code-path constraint.
- master_id: SG-HUNT-CORE-215
  unit: 0
  text: The ranked row shall print one `area=<path>` cell after the correlation, slope and delta cells
    and before the closing flag or mark cell of that row, with one leading space and no field width, in
    the shape of the cells beside it (D-13).
  reason: The leading space, absent field width, and cell shape were row-format details at the snapshot.
    The lasting position rule for the area cell stands in SG-HUNT-CORE-215.
  ruling: Case harness_hunt_report_test::report.area_cell_position decides SG-HUNT-CORE-215, which prints
    the area cell after delta and before the closing cell.
- master_id: SG-HUNT-CORE-221
  unit: 2
  text: The header comment of `writeEntryHunt` (`source/harness/json_report.cpp:569-572`) states that
    no key of the node is ever absent, and that comment shall move with the rule.
  reason: The header comment that stated no key is ever absent was a comment-maintenance rule. The lasting
    presence rule for the key stands in SG-HUNT-CORE-221, and the reader rule stands in SG-HUNT-CORE-223.
  ruling: SG-HUNT-CORE-221 keeps the key-presence rule; SG-HUNT-CORE-223 keeps the reader rule. Cases
    harness_hunt_json_test::json.area_after_delta and harness_hunt_json_test::json.round_trip decide them. The
    header comment was a comment-maintenance rule.
- master_id: SG-HUNT-CORE-222
  unit: 0
  text: '`kSchemaVersion` shall stand at `1.14`, the version-history comment'
  reason: The schema minor 1.14 was the version at the snapshot. Later features moved the stamp to 1.17,
    and the lasting rule that the writer stamps the current minor stands in SG-HUNT-CORE-222.
  ruling: Case harness_json_schema_test::json.schema_stamp decides SG-HUNT-CORE-222, which reads the current
    schema stamp.
- master_id: SG-HUNT-CORE-222
  unit: 2
  text: '`kSchemaVersion` shall list `topdownArea` in the `x-order` and the `properties` of the closed
    per-event object and keep it out of that object''s `required` list.'
  reason: The schema document row for topdownArea was a schema content detail at the snapshot. The lasting
    key presence and round-trip rules stand in SG-HUNT-CORE-221 and SG-HUNT-CORE-223, and the document
    schema lives in SG-HARN-REPORTING-043.
  ruling: SG-HUNT-CORE-221 and SG-HUNT-CORE-223 keep the key presence and round-trip rules; SG-HARN-REPORTING-043
    keeps the document schema. Cases harness_hunt_json_test::json.area_after_delta,
    harness_hunt_json_test::json.round_trip and foundation_docs::mainpage.report_schema decide them. The schema row
    was a content detail at snapshot.
- master_id: SG-HUNT-CORE-223
  unit: 0
  text: 'The reader shall read the key with the presence rule the loader uses for a key a later minor
    added: a present string keeps its value, an absent key leaves the member unset, and a value of another
    kind keeps its own refusal.'
  reason: The later-minor comparison and the loader's lack of a version gate were version-history context
    at the snapshot. The lasting presence rule for a present, absent, or other-kind key stands in SG-HUNT-CORE-223.
  ruling: Case harness_hunt_json_test::json.round_trip decides SG-HUNT-CORE-223, which keeps a present
    string and leaves an absent member unset.
- master_id: SG-HUNT-CORE-226
  unit: 0
  text: '`docs/pages/harness.md` shall gain the area in its hunter subsection: the cell, the three kinds
    of answer, the rule for a tie, the AMD spelling, the level-1 companion and the version rule for the
    new key.'
  reason: The hunter subsection content on the guide page was the docs delivery at the snapshot. The lasting
    feature-section cap stands in SG-DOC-MAINPAGE-017, and the reference table stands in SG-DOC-MAINPAGE-018.
  ruling: SG-DOC-MAINPAGE-017 keeps the feature-section cap; SG-DOC-MAINPAGE-018 keeps the reference table. Cases
    foundation_docs::mainpage.section_line_cap and foundation_docs::mainpage.api_table_surface decide them. The
    hunter subsection content was branch-time docs delivery.
- master_id: SG-HUNT-CORE-227
  unit: 0
  text: '`example/docs/hunt_topdown.cpp` shall be a runnable example with a marked region the guide page
    `docs/pages/harness.md` quotes, a row that prints, and its own `.expected` region of recorded output.'
  reason: The runnable top-down example and its recorded region were the docs example at the snapshot.
    The lasting example rule stands in SG-HARN-EXECUTION-114, and the marked-block rule stands in SG-DOC-MAINPAGE-031.
  ruling: SG-HARN-EXECUTION-114 keeps the example rule, and SG-DOC-MAINPAGE-031 keeps the marked-block rule. Cases
    rdct_product_cases::product.example.run_entry and foundation_docs::mainpage.marked_blocks decide them. The
    top-down example and recorded region were branch-time docs.
- master_id: SG-HUNT-CORE-227
  unit: 1
  text: The example shall build its rows the way `example/docs/hunt_rank.cpp` builds them, from records
    the example writes, so its bytes stand on any host and no host word enters the recorded region.
  reason: The example row construction from written records was the host-free example method at the snapshot.
    The lasting example and sample-agreement rules stand in SG-HARN-EXECUTION-114 and SG-HARN-EXECUTION-673.
  ruling: SG-HARN-EXECUTION-114 keeps the example rule, and SG-HARN-EXECUTION-673 keeps the sample-agreement rule.
    Cases rdct_product_cases::product.example.run_entry and rdct_migrated_cases::migrated.docs.sample_agreement
    decide them. The written-records method was branch-time host-free example method.
- master_id: SG-HUNT-CORE-227
  unit: 2
  text: The shape gate shall register that recorded region by the `hunt_rank` precedent in `test/CMakeLists.txt`,
    so a machine exists to check it.
  reason: The shape-gate registration of the example region was a build wiring step at the snapshot. The
    lasting marked-region rule stands in SG-DOC-MAINPAGE-031, and the drift gate holds the example bytes
    in SG-HARN-EXECUTION-551.1.
  ruling: SG-DOC-MAINPAGE-031 keeps the marked-region rule; SG-HARN-EXECUTION-551.1 keeps the example-bytes drift
    rule. Cases foundation_docs::mainpage.marked_blocks and example_drift_fixtures::drift.names_file_region_lines
    decide them. The shape-gate registration was a build wiring step.
- master_id: SG-HUNT-CORE-228
  unit: 0
  text: '`README.md` shall carry the new public member as one quick-reference row and no marked block.'
  reason: The README quick-reference row and the no-marked-block rule were the docs delivery at the snapshot.
    The lasting reference table rule stands in SG-DOC-MAINPAGE-018, and the section cap stands in SG-HARN-EXECUTION-169.
  ruling: SG-DOC-MAINPAGE-018 keeps the reference table rule; SG-HARN-EXECUTION-169 keeps the section cap. Cases
    foundation_docs::mainpage.api_table_surface and rdct_product_cases::product.drift.sections decide them. The
    README delivery was branch-time docs.
- master_id: SG-HUNT-CORE-229
  unit: 0
  text: Every recorded console block that quotes a hunt row shall be re-blessed in the same commit that
    changes the row, and every block of a run with no hunt
  reason: "The re-bless rule for recorded hunt blocks was the docs maintenance rule at the snapshot. The lasting rule that a recorded block matches its example output stands in SG-HARN-EXECUTION-677 for unit 0."
  ruling: Case rdct_migrated_cases::migrated.docs.recorded_block decides SG-HARN-EXECUTION-677, which
    rejects a block that differs from its example.
- master_id: SG-HUNT-CORE-229
  unit: 1
  text: Every recorded console block that quotes a hunt row shall keep its bytes.
  reason: "The byte-keeping rule for no-hunt blocks is one half of the recorded-block rule. The lasting rule that a recorded block matches its example output stands in SG-HARN-EXECUTION-677 for unit 1."
  ruling: Case rdct_migrated_cases::migrated.docs.recorded_block decides SG-HARN-EXECUTION-677, which
    prints both values when they differ.
- master_id: SG-HUNT-CORE-229
  unit: 2
  text: A recorded region shall hold no real level-1 block, so `tools/docs/report_shape.py` gains no fold
    rule.
  reason: The no-real-level-1-block rule and the absent shape fold were a shape-gate decision at the snapshot.
    The lasting recorded-block rule stands in SG-HARN-EXECUTION-677, and the marked-block rule stands
    in SG-DOC-MAINPAGE-031.
  ruling: SG-HARN-EXECUTION-677 keeps the recorded-block rule, and SG-DOC-MAINPAGE-031 keeps the marked-block rule.
    Cases rdct_migrated_cases::migrated.docs.recorded_block and foundation_docs::mainpage.marked_blocks decide them.
    The shape-gate decision was branch-time.
- master_id: SG-HUNT-CORE-229
  unit: 3
  text: A later change that puts a real block inside a recorded region shall add a value fold and a multiplicity
    fold in the shape of `fold_cpu_lists` and `fold_host`, and a third planted pair whose only difference
    is the count of `file` lines.
  reason: The future fold rule for a real level-1 block is a conditional task at the snapshot. The lasting
    recorded-block rule stands in SG-HARN-EXECUTION-677, and the shape gate reads marked regions under
    SG-DOC-MAINPAGE-031.
  ruling: Case rdct_migrated_cases::migrated.docs.recorded_block decides SG-HARN-EXECUTION-677, which
    holds the recorded bytes to the example.
- master_id: SG-HUNT-CORE-230
  unit: 2
  text: Both version-binding readers, the one in the command-line table unit and the one in the views
    unit, shall read a `SOVERSION` property line beside its target, so a comment that names an old number
    cannot settle the check.
  reason: The two version-binding readers and the SOVERSION property line were code-state details at the
    snapshot. The lasting version-move rule stands in SG-HARN-EXECUTION-328, and the quoted-line rule
    stands in SG-HARN-EXECUTION-638.
  ruling: SG-HARN-EXECUTION-328 keeps the version-move rule; SG-HARN-EXECUTION-638 keeps the quoted-line rule. Cases
    rdct_product_cases::product.version.soversion_move and rdct_migrated_cases::migrated.version.quoted_lines decide
    them. The two readers and property line were snapshot code-state details.
- master_id: SG-HUNT-CORE-230
  unit: 3
  text: 'The three numbers, both readers and the accessor of D-16 shall stand in one commit: a move of
    the archive number alone makes `soVersionNumbers` read `6 20` and fails both readers (`test/source/harness_cli_table_test.cpp:1459-1461`,
    `test/source/views_test.cpp:285-287`).'
  reason: The three numbers in one commit and the archive-only move evidence were the version move at
    the snapshot. The lasting version and ABI rule stands in SG-HARN-EXECUTION-328.
  ruling: Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which
    moves the version and records the ABI check.
- master_id: SG-HUNT-CORE-231
  unit: 1
  text: Synthetic identities shall cover Skylake-X, Zen 4, Zen 5, an unsupported AMD part, an Arm `MIDR`
    and an unknown vendor
  reason: The synthetic identity matrix was the test coverage plan at the snapshot. The lasting unit-commit
    rule stands in SG-HARN-EXECUTION-675, and the mapper reads a synthetic identity under SG-HUNT-CORE-198.1.
  ruling: SG-HARN-EXECUTION-675 keeps the unit-commit rule; SG-HUNT-CORE-198.1 keeps the mapper identity rule. Cases
    rdct_migrated_cases::migrated.commit.ships_test and harness_hunt_topdown_test::topdown.asks_level_only decide
    them. The synthetic identity matrix was branch-time test coverage plan.
- master_id: SG-HUNT-CORE-232
  unit: 1
  text: A unit shall name no device the host lacks, and a scripted seam may name any device, since a seam
    answers from its own record.
  reason: The no-device-host-lacks rule and the scripted seam allowance describe the test seam. The lasting
    rule that no unit requires a real PMU stands in SG-HARN-EXECUTION-511.
  ruling: Case rdct_product_cases::product.counters.fake_provider decides SG-HARN-EXECUTION-511, which
    registers the real-PMU unit as skipped.
- master_id: SG-HUNT-CORE-232
  unit: 2
  text: The two-cpu check shall be `taskset -c 0,1 ctest --preset prepush-quick -j 2`
  reason: The exact taskset ctest invocation was the lane command at the snapshot. The lasting rule that
    the counters suite passes under taskset on two allowed cpus stands in SG-HARN-EXECUTION-511.2 and
    SG-CNT-PROBE-043.2.
  ruling: Case rdct_product_cases::product.counters.taskset decides SG-HARN-EXECUTION-511.2 and SG-CNT-PROBE-043.2,
    which pass the counters suite on cpus 0 and 1.
- master_id: SG-HUNT-CORE-232
  unit: 4
  text: The two-cpu check shall add no name to the failures the base answers.
  reason: The base-to-head failure comparison was the lane run at the snapshot. The lasting taskset and
    no-made-up-cpu rules stand in SG-HARN-EXECUTION-511.2, and the hygiene rule stands in SG-HARN-EXECUTION-688.
  ruling: SG-HARN-EXECUTION-511.2 keeps the taskset and no-made-up-cpu rules; SG-HARN-EXECUTION-688 keeps the
    hygiene rule. Cases rdct_product_cases::product.counters.taskset and rdct_migrated_cases::migrated.test.hygiene
    decide them. The base-to-head comparison was lane run at snapshot.
- master_id: SG-HUNT-CORE-234
  unit: 0
  text: ASD-STE100 Simplified Technical English shall hold in every line the change writes, in code, prose,
    docs and commits.
  reason: ASD-STE100 is XI.7 of the constitution, which is reviewer-enforced and adds no rule identifier.
    The machine gate covers the six numbered prose families in SG-FND-PROSE-001.
  ruling: Case foundation_docs::prose.families decides SG-FND-PROSE-001, which enforces XI.1 to XI.6.

- master_id: SG-VND-HDRHISTOGRAM-015
  unit: 0
  text: The build shall link HdrHistogram_c and zlib on Linux and macOS unconditionally.
  reason: "Because amendment 2.11.0 names Linux alone, the macOS half of the library link demand has no supported platform; SG-VND-HDRHISTOGRAM-015 continues to require the Linux HdrHistogram_c and zlib link, verified by case vendored_cases::vendored.hdrhistogram.link."
  ruling: "The surviving Linux link behavior is SG-VND-HDRHISTOGRAM-015, decided by case vendored_cases::vendored.hdrhistogram.link; amendment 2.11.0 supersedes the removed macOS demand."
- master_id: SG-VND-QUILL-020
  unit: 0
  text: The build shall link quill on Linux and macOS unconditionally.
  reason: "Constitution amendment 2.11.0 and AGENTS.md make Linux the supported platform and supersede the five vendor specs' macOS promise. SG-VND-QUILL-020 keeps the Linux quill link rule decided by case vendored_cases::vendored.quill.link; the macOS clause is retired."
  ruling: "The macOS half of the quill link clause is superseded by amendment 2.11.0; the Linux link rule in SG-VND-QUILL-020 remains decided by case vendored_cases::vendored.quill.link."
- master_id: SG-VND-YAMLCPP-014
  unit: 0
  text: The build shall link yaml-cpp on Linux and macOS unconditionally.
  reason: "The platform amendment 2.11.0 limits supported targets to Linux, so the yaml-cpp macOS link demand is retired; SG-VND-YAMLCPP-014 keeps the Linux yaml-cpp link rule whose deciding case is vendored_cases::vendored.yaml_cpp.link."
  ruling: "Case vendored_cases::vendored.yaml_cpp.link decides the surviving Linux rule in SG-VND-YAMLCPP-014; the macOS clause is superseded by constitution amendment 2.11.0."
- master_id: SG-VND-HDRHISTOGRAM-009
  unit: 1
  text: When CI builds on Linux, every existing Linux job shall succeed on macOS.
  reason: "Constitution amendment 2.11.0 makes the CI matrix Linux-only and supersedes the vendor specs' macOS build demand; SG-VND-HDRHISTOGRAM-009 keeps the Linux submodule-fetch job rule, decided by case vendored_cases::vendored.hdrhistogram.ci_jobs."
  ruling: "The Linux CI behavior in SG-VND-HDRHISTOGRAM-009 is decided by case vendored_cases::vendored.hdrhistogram.ci_jobs; the macOS build clause is superseded under amendment 2.11.0."
- master_id: SG-CNT-COLLECTION-116
  unit: 2
  text: A core-scoped row shall stay out of the catalog
  reason: The clause splitter joined the core-scope subject of the first list item to the absent-device
    predicate of the second, so the extracted text reverses the master rule for core-scoped rows.
  ruling: The lasting rule is SG-CNT-COLLECTION-116.1, which keeps an absent-device row out of the catalog,
    decided by case counters_linux_pmu_seam_test::pmu.absent_device_scope.
- master_id: SG-CNT-COLLECTION-130
  unit: 0
  text: The plan for the counters collection shall record TDD mode (Principle III).
  reason: The clause asked this branch's plan to record its TDD mode under Principle III, which was a
    one-time planning step and not a product behavior any test can decide.
  ruling: The lasting plan gate is SG-HARN-EXECUTION-692, which rejects a plan without TDD mode, decided
    by case rdct_migrated_cases::migrated.plan.tdd_mode.
- master_id: SG-CNT-COLLECTION-164
  unit: 2
  text: The plan shall record that rule.
  reason: The sentence asked the branch's plan to copy the hand-kept SOVERSION rule into its own text,
    which was a one-time planning step with no product behavior of its own.
  ruling: The lasting rule is SG-CNT-COLLECTION-164.1, which bumps SOVERSION for a public signature or
    record layout change, decided by case rdct_migrated_cases::migrated.version.soversion_rule.
- master_id: SG-HARN-EXECUTION-055
  unit: 1
  text: The plan shall record TDD mode (Principle III).
  reason: This unit repeated the branch plan's TDD-mode record demand from the counters collection, and
    that planning step left no lasting product behavior behind.
  ruling: The surviving plan check is SG-HARN-EXECUTION-692, whose case rdct_migrated_cases::migrated.plan.tdd_mode
    rejects a plan without TDD mode.
- master_id: SG-HARN-EXECUTION-105
  unit: 1
  text: The source shall be removed (PC-3).
  reason: Removing the pause allowance constant and its guard was the branch-time action that satisfied
    the lasting absence rule, not a separate behavior a test can decide.
  ruling: The lasting absence is SG-HARN-EXECUTION-105.1, which holds no per-run pause allowance constant
    in the source, decided by case rdct_product_cases::product.source.no_pause_allowance.
- master_id: SG-HARN-EXECUTION-169
  unit: 3
  text: recorded in this spec's own budget note
  reason: The fragment asked this branch's spec to record a measured page-cap figure in its own budget
    note, which was a one-time measurement step with no lasting behavior.
  ruling: The lasting gate values are SG-HARN-EXECUTION-169, which carries the noise section titles and
    measured page cap, decided by case rdct_product_cases::product.drift.sections.
- master_id: SG-HARN-EXECUTION-215
  unit: 1
  text: The page's added lines shall stay green.
  reason: The phrase described the green drift result of this branch's page-line raise, a one-time change
    outcome rather than a lasting requirement any case can decide.
  ruling: The lasting page-cap check is SG-HARN-EXECUTION-169, whose case rdct_product_cases::product.drift.sections
    reads the noise titles and the measured cap.
- master_id: SG-HARN-EXECUTION-220
  unit: 1
  text: print the passes report and the multiplex report of the same set, and be recorded with the run
    that shows it.
  reason: The sentence demanded one reference-host acceptance run and its printed reports, a one-time
    evidence action that no CI job and no product case depends on.
  ruling: The lasting automatic selection is SG-CNT-PROBE-015.2, which settles MULTIPLEX when a needed
    device publishes no limit, decided by case harness_pass_plan_test::pass.method_resolution.
- master_id: SG-HARN-EXECUTION-337
  unit: 1
  text: The project version shall record the ABI check beside the move.
  reason: The ABI check belonged to the branch-time move of the project version to 0.21.0, and the move
    itself left no lasting version record in the registry.
  ruling: The lasting version-lineage rule is SG-CNT-COLLECTION-175, which records every counters public
    API change, decided by case rdct_migrated_cases::migrated.plan.version_lineage.
- master_id: SG-HARN-EXECUTION-498
  unit: 2
  text: A document that lacks one key of a pair shall become required.
  reason: The splitter cut the verb from the master's negative item 'no key of a pair shall become required',
    so the extracted text asserts the reverse of the lasting rule.
  ruling: The lasting load rule is SG-HARN-EXECUTION-498, which requires no pair key, decided by case
    harness_json_load_test::json.absent_pair_key.
- master_id: SG-HARN-EXECUTION-518
  unit: 1
  text: The schema minor shall move by one.
  reason: The schema minor bump was this branch's one-time version step for the new figures, and the lasting
    record fixes the resulting stamp rather than repeating the move.
  ruling: The lasting stamp is SG-HUNT-CORE-173, which keeps the report schema version at 1.17, decided
    by case harness_json_schema_test::json.schema_stamp.
- master_id: SG-HARN-EXECUTION-518
  unit: 4
  text: The schema minor shall move by one.
  reason: Unit 4 is the split clause repeating the branch-time schema minor move for the new figures;
    the lasting report stamp stands in SG-HUNT-CORE-173, which fixes the report schema minor at 1.17.
  ruling: SG-HUNT-CORE-173 and case harness_json_schema_test::json.schema_stamp decide the report schema
    stamp; the branch-time minor move adds no separate rule.
- master_id: SG-HARN-GRAPH-031
  unit: 0
  text: One script under `tools/` shall produce that record
  reason: The tools script produced a one-time evidence record for the lane, and no CI job or product
    case depends on that script or its output.
  ruling: The lasting vendored bootstrap behavior is SG-VND-HWLOC-014, which bootstraps autotools in a
    build-tree copy, decided by case vendored_cases::vendored.hwloc.bootstrap.
- master_id: SG-HARN-GRAPH-031
  unit: 2
  text: One script under `tools/` shall run it.
  reason: Running the evidence script was part of the same one-time lane record production, so no lasting
    product behavior survives beyond the vendored build itself.
  ruling: The lasting vendored bootstrap behavior is SG-VND-HWLOC-014, whose case vendored_cases::vendored.hwloc.bootstrap
    keeps the submodule pristine while configuring a copy.
- master_id: SG-HARN-TOPOLOGY-066
  unit: 0
  text: The report schema shall stand at the minor the requirements
  reason: The fragment named the schema minor fixed during this branch's group-key change, and the lasting
    record keeps the resulting version stamp instead.
  ruling: The lasting stamp is SG-HUNT-CORE-173, whose case harness_json_schema_test::json.schema_stamp
    reads schemaVersion 1.17 from the writer.
- master_id: SG-HARN-TOPOLOGY-075
  unit: 1
  text: The main page shall build and run and print the rows its result sentence names (IV.1).
  reason: The sentence described a one-time docs addition for this branch's groups section, while the
    lasting docs-example machinery is decided by the general example records.
  ruling: The lasting docs-example rule is SG-DOC-MAINPAGE-040, which builds and runs the example against
    an expected report, decided by case foundation_docs::mainpage.example_program_source.
- master_id: SG-HUNT-CORE-111
  unit: 1
  text: the zero list shall be named in this spec
  reason: Naming the coverage zero list belonged to this branch's one-time gcov proof, and the lasting
    coverage gate keeps the measured rule rather than the naming step.
  ruling: The lasting coverage gate is SG-CNT-COLLECTION-137, which fails a change below full coverage,
    decided by case rdct_migrated_cases::migrated.coverage.touched_scope.
- master_id: SG-HUNT-CORE-195
  unit: 6
  text: read a clock or name a fixed cpu (the requirement).
  reason: The splitter lifted an affirmative fragment from the master's negative sentence, so the extracted
    text states the reverse of the lasting no-clock no-fixed-cpu rule.
  ruling: The lasting rule is SG-HUNT-CORE-195.1, which runs no test that sleeps, reads a clock, or names
    a fixed cpu, decided by case rdct_product_cases::product.tests.no_sleep_clock_hunt.

- master_id: SG-CNT-PROBE-033
  unit: 3
  text: no key of the record
  reason: Master SG-CNT-PROBE-033 unit 3 (no key of the record) is the counterLimits report schema clause,
    not observed by SG-CNT-COLLECTION-003 case counters_objects_test::objects.selection.
  ruling: Supersede this row; the lasting schema clause is stated by SG-CNT-PROBE-033.2 (list counterLimits
    in report schema order and properties and omit it from required), decided by case:rdct_product_cases::product.report.limit_schema.

- master_id: SG-FND-NAMING-001
  unit: 4
  text: A test whose text names an identifier shall change that text alone.
  reason: The clause is the 014 rename constraint that a test whose text names an identifier changes that
    text alone; no current case observes that text-edit rule.
  ruling: The rename phase is complete; the lasting behavior is SG-FND-NAMING-301 (machine-code text identical
    after rename) with case rdct_migrated_cases::migrated.foundation.object_text.

- master_id: SG-FND-NAMING-021
  unit: 1
  text: The plan shall name that commit.
  reason: The clause is the 014 rename plan requirement that the plan names the gate-baseline commit;
    mapped SG-CNT-COLLECTION-166 case migrated.tdd.red_green observes base-commit and fixed-head test
    readings, not a plan naming that commit.
  ruling: Supersede this row; the lasting gate-baseline record rule is SG-FND-NAMING-308 (record the
    gate-baseline commit with passing tests, gate results, and finding count), decided by case rdct_migrated_cases::migrated.foundation.baseline_record;
    plan.md carrying a 40-hex gate-baseline hash is checked by foundation_docs::naming.baseline_commit
    in the test inventory.

- master_id: SG-FND-PROSE-023
  unit: 1
  text: The checker's own fixtures shall run inside the gate itself.
  reason: Master SG-FND-PROSE-023 unit 1 is stated by SG-FND-PROSE-023 and decided by case foundation_docs::prose.fixtures_both_directions
    (prose_fixture_gate.py on repository, good fixture exit 0, bad fixture nonzero); mapped SG-FND-PROSE-006.1
    case foundation_docs::prose.scope only reads the exclusions list.
  ruling: Supersede this row; the lasting behavior stands in SG-FND-PROSE-023, decided by case foundation_docs::prose.fixtures_both_directions.
- master_id: SG-HARN-COMPARISON-017
  unit: 0
  text: When the phase lands
  reason: The unit is only the temporal preface When the phase lands of the master inconsistent-class sentence;
    units 1 and 2 carry its substantive clauses and are already superseded.
  ruling: Supersede this fragment; registry record SG-HARN-COMPARISON-718 with case rdct_migrated_cases::migrated.harness.inconsistent_class
    decides the lasting no-inconsistent-class rule.
- master_id: SG-HARN-COMPARISON-028
  unit: 11
  text: defined beside the barrier
  reason: The unit fragment defined beside the barrier is part of the D-13 seam-shape narrative in the master;
    mapped SG-DOC-MAINPAGE-018 case foundation_docs::mainpage.api_table_surface only observes the API
    name table naming both barrier names.
  ruling: Supersede this fragment; the lasting internal-seam rule is SG-HARN-COMPARISON-028, decided by case
    rdct_product_cases::product.seam.internal (no public header change and no exported sg::detail seam
    symbol).
- master_id: SG-HARN-COMPARISON-031
  unit: 3
  text: A unit proof shall stand identified as a separate check.
  reason: The unit is the tail fragment and a real example run shall stand identified as a separate check
    split from unit 2 of the repair proof rule; commit a55728af kept the example run separate in its
    acceptance record, and no standing requirement states the proof method.
  ruling: Commit a55728af kept the example run separate; case rdct_product_cases::product.test.injected_time
    decides the injected time source rule and the vendored HdrHistogram nm proof is unrelated.

- master_id: SG-HARN-EXECUTION-169
  unit: 7
  text: no snippet
  reason: The unit clause no snippet shall be dropped to fit is the 055 page-cap trimming rule; mapped
    SG-CNT-METRICS-030 criterion only observes the page carries the drift-gated section title, one
    purpose sentence, one example snippet, one result sentence, and the CI run target.
  ruling: The no-snippet-dropped clause was a 055 page-cap trimming rule; it closed with the page edit.
    SG-CNT-METRICS-030; case rdct_migrated_cases::migrated.docs.metrics_section decides the lasting
    docs teaching rule.
- master_id: SG-HARN-EXECUTION-181
  unit: 2
  text: gives every thread the full settled count
  reason: The unit describes the cited Google Benchmark revision threading behavior (callable on its
    started threads, full settled count per thread); the harness runs on library-owned contexts with
    the same settled count per context, stated by SG-HARN-EXECUTION-155 and SG-HARN-EXECUTION-151,
    so the cited-revision clause has no standing requirement.
  ruling: Supersede this row; SG-HARN-EXECUTION-155 with case harness_threads_test::threads.merged_row
    decides the merged count and SG-HARN-EXECUTION-151 decides the context selection.


- master_id: SG-HARN-EXECUTION-457
  unit: 7
  text: Only a closed quantum shall stand dropped.
  reason: The ledger text Only a closed quantum shall stand dropped is a splitter fragment that reverses
    the master rule; a closed quantum records its count and only a trailing open quantum is dropped.
  ruling: Supersede this row; the lasting quantum rule is SG-HARN-EXECUTION-457, decided by case harness_fwq_ftq_test::ftq_series_stats,
    which observes the closed FTQ quantum record its finished count and the trailing open quantum dropped.

- master_id: SG-HARN-EXECUTION-465
  unit: 5
  text: No other section shall stay 1004.
  reason: The unit text No other section shall stay 1004 is a splitter tail of the master sentence No
    other section shall move, and the cap shall stay 1004, and mapped SG-CNT-COLLECTION-093 case product.runtime.no_new_dependency
    reads only the runtime NEEDED list.
  ruling: Supersede this row; the lasting metric section budget is SG-CNT-METRICS-031, decided by case
    rdct_migrated_cases::migrated.docs.metrics_budget, and the page line cap 1004 is checked by foundation_docs::prose.body_wrap.

- master_id: SG-HARN-EXECUTION-469
  unit: 7
  text: Each record shall name the measured span and
  reason: "The unit is a 055 acceptance-run record field for the kept span; mapped SG-CNT-COLLECTION-018.3 case counters_recorder_test::recorder.first_to_last_fold observes the recorder endpoint fold span value seven for the kept span."
  ruling: Supersede this row; the lasting recorder endpoint span rule is SG-CNT-COLLECTION-018.3, decided
    by case counters_recorder_test::recorder.first_to_last_fold, and the acceptance-run record fields
    closed with the 055 runs.
- master_id: SG-HARN-EXECUTION-472
  unit: 1
  text: No other standing rule shall move.
  reason: The unit is the 055 change-scope boundary for the six contract files; mapped SG-CNT-COLLECTION-069
    case counters_clock_raw_test::clock.monotonic_samples observes clock samples never decreasing, not
    contract movement.
  ruling: Supersede this row; the lasting contract-file rules are SG-HARN-EXECUTION-553, 553.1, and 553.2,
    decided by case foundation_docs::contracts.amended_line, and no current case forbids another rule moving.

- master_id: SG-HARN-EXECUTION-603
  unit: 0
  text: No ceiling value shall move
  reason: "The clause No ceiling value shall move is a branch-time edit guard on the time-budget ceiling list in test/CMakeLists.txt; mapped SG-HARN-REPORTING-006.1 case harness_calibration_test::calib.chunk_ceiling observes the chunk planner raising chunk size, not ceiling edits. SG-HARN-EXECUTION-642 keeps the sanitizer row rule beyond this branch-time ceiling-edit guard."
  ruling: Supersede this row; case rdct_migrated_cases::migrated.sanitizer.verdict decides SG-HARN-EXECUTION-642, and test/CMakeLists.txt records that no ceiling moves in its time-budget exception list.

- master_id: SG-HARN-EXECUTION-630
  unit: 3
  text: no gate
  reason: The tail no gate is the second half of the branch-time edit guard that no gate is edited; mapped SG-CNT-COLLECTION-035 case counters_gate_cases::counters.gate.push_atomic.a observes the push counter plain non-atomic add. The record leaves gate edits outside that check. The lasting push-atomic rule stands in SG-CNT-COLLECTION-035.
  ruling: Supersede this row; the gate edit guard closed with the repair lane, and SG-CNT-COLLECTION-035 is decided by case counters_gate_cases::counters.gate.push_atomic.a.

- master_id: SG-HARN-REGISTRATION-017
  unit: 1
  text: measured runs included, resting on the H1 rule.
  reason: The clause measured runs included, resting on the H1 rule restates fixture callbacks in warm-up and measured runs and cites the H1 callback rule; mapped SG-HARN-REPORTING-134 case harness_compare_cli_test::compare_cli.rules_order observes repeatable rule-option output. The record leaves fixture callbacks outside that check. The lasting untimed fixture rule stands in SG-HARN-REGISTRATION-017.
  ruling: Supersede this row; case harness_fixture_test::registration.fixture_untimed decides SG-HARN-REGISTRATION-017, which runs fixture setUp and tearDown in warm-up, calibration, and measured runs.

- master_id: SG-HUNT-CORE-098
  unit: 1
  text: every other sample shall stay unchanged
  reason: Every other sample shall stay unchanged was the one-time edit boundary for the hunt sample refresh; mapped SG-CNT-COLLECTION-021.1 case counters_fake_test::fake.fold_zero_reads observes provider reads during fold. The record leaves docs samples outside that check. The lasting rule that the gate rejects a recorded console block differing from its example output stands in SG-HARN-EXECUTION-677.
  ruling: Supersede this row; case rdct_migrated_cases::migrated.docs.recorded_block decides SG-HARN-EXECUTION-677, and case rdct_migrated_cases::migrated.docs.sample_agreement decides SG-HARN-EXECUTION-673 for docs sample agreement.
- master_id: SG-HUNT-CORE-100
  unit: 3
  text: no compiler check shall join
  reason: No compiler check shall join was the branch-time ban on adding a compiler-version check for the loop_shape failure; mapped SG-CNT-COLLECTION-084 case simulation_mark_shape::mark.gate_window_once compiles the marker unit. The record leaves compiler checks outside that check. The lasting rule that the loop shape passes every supported compiler stands in SG-HUNT-CORE-408.
  ruling: Supersede this row; case rdct_migrated_cases::migrated.hunt.loop_shape decides SG-HUNT-CORE-408, whose fixture exits 1 naming GCC 14 when that verdict fails.

- master_id: SG-HUNT-CORE-191
  unit: 4
  text: no other standing rule shall move.
  reason: No other standing rule shall move was the branch-time change-scope boundary for the four contract files; mapped SG-CNT-COLLECTION-069 case counters_clock_raw_test::clock.monotonic_samples observes raw clock monotonic samples. The record leaves contract movement outside that check. The lasting tracer record shape stands in SG-HUNT-CORE-181 and the recorded-block rule stands in SG-HARN-EXECUTION-677.
  ruling: Supersede this row; case harness_noise_report_test::noise.report_json decides SG-HUNT-CORE-181, and case rdct_migrated_cases::migrated.docs.recorded_block decides SG-HARN-EXECUTION-677.

- master_id: SG-HUNT-CORE-206
  unit: 1
  text: no new counters source file
  reason: "No new counters source file was the branch-time scope guard on the accessor change; mapped SG-CNT-COLLECTION-070 case counters_gate_cases::counters.gate.header_purity.b scans headers for clock_gettime. The record leaves new counters sources outside that check. The lasting accessor scope stands in SG-HUNT-CORE-418 for unit 1."
  ruling: "Supersede this row; case rdct_migrated_cases::migrated.hunt.accessor_scope decides SG-HUNT-CORE-418, which rejects a second counters source for unit 1."

- master_id: SG-HUNT-CORE-206
  unit: 2
  text: no formula grammar
  reason: "No formula grammar was the branch-time scope guard on the accessor change; mapped SG-CNT-METRICS-007 case counters_metric_formula_test::metrics.reason_names_construct observes refusal message wording. The record leaves grammar scope outside that check. The lasting accessor scope stands in SG-HUNT-CORE-418 for unit 2."
  ruling: Supersede this row; case rdct_migrated_cases::migrated.hunt.accessor_scope decides SG-HUNT-CORE-418, which confines the change to the selection unit.

- master_id: SG-HUNT-CORE-211
  unit: 7
  text: A unit shall gain a field for it.
  reason: "The sentence tail A unit shall gain a field for it is a splitter fragment of the master clause no public record of the harness shall gain a field for it; mapped SG-CNT-COLLECTION-005 case counters_core_test::core.catalog_fields reads catalog entry fields. The record leaves the public harness record surface outside that check. The lasting identity and selection rule stands in SG-HUNT-CORE-211 for unit 7."
  ruling: Supersede this row; case harness_hunt_topdown_test::topdown.asks_level_only decides SG-HUNT-CORE-211, which feeds both asks from one identity, selection, and table read.

- master_id: SG-HUNT-CORE-232
  unit: 3
  text: run at the base and at the head, and the head
  reason: Run at the base and at the head, and the head is a fragment of the snapshot two-cpu ctest check; mapped SG-CNT-COLLECTION-166 case rdct_migrated_cases::migrated.tdd.red_green observes red-green rewrite plans. The record leaves the taskset run outside that check. The lasting taskset and no-made-up-cpu rules stand in SG-HARN-EXECUTION-511.2 and SG-CNT-PROBE-043.2.
  ruling: Supersede this row; case rdct_product_cases::product.counters.taskset decides SG-HARN-EXECUTION-511.2 and SG-CNT-PROBE-043.2, and case rdct_migrated_cases::migrated.test.hygiene decides SG-HARN-EXECUTION-688.

- master_id: SG-VND-HDRHISTOGRAM-008
  unit: 1
  text: no PUBLIC dependency edge shall exist.
  reason: "No PUBLIC dependency edge shall exist is the CMake privacy constraint of the HdrHistogram_c link; The mapping names SG-HARN-GRAPH-008.3, and case harness_graph_model_test::graph.nodes reads the graph dependency lists around the HdrHistogram_c link. The HdrHistogram_c link privacy stays outside that check. The lasting privacy proof stands in SG-VND-HDRHISTOGRAM-020."
  ruling: Supersede this row; case vendored_cases::vendored.hdrhistogram.consumer decides SG-VND-HDRHISTOGRAM-020, which configures, builds, and runs a downstream consumer against the install and sees no hdr token or vendored path.

- master_id: SG-VND-HWLOC-007
  unit: 1
  text: no PUBLIC dependency edge shall exist.
  reason: "No PUBLIC dependency edge shall exist is the CMake privacy constraint of the hwloc link; The mapping names SG-HARN-GRAPH-008.3, and case harness_graph_model_test::graph.nodes reads the graph dependency lists around the hwloc link. The hwloc link privacy stays outside that check. The lasting privacy proof stands in SG-VND-HWLOC-026."
  ruling: Supersede this row; case vendored_cases::vendored.hwloc.consumer decides SG-VND-HWLOC-026, which configures and builds a downstream consumer against the install with system hwloc present and sees no vendored hwloc path.

- master_id: SG-VND-SIMDJSON-007
  unit: 1
  text: no PUBLIC dependency edge shall exist.
  reason: "No PUBLIC dependency edge shall exist is the CMake privacy constraint of the simdjson link; The mapping names SG-HARN-GRAPH-008.3, and case harness_graph_model_test::graph.nodes reads the graph dependency lists around the simdjson link. The simdjson link privacy stays outside that check. The lasting privacy proof stands in SG-VND-SIMDJSON-017."
  ruling: Supersede this row; case vendored_cases::vendored.simdjson.consumer decides SG-VND-SIMDJSON-017, which configures, builds, and runs a downstream consumer against the install while system simdjson is present and sees no simdjson path.

- master_id: SG-VND-YAMLCPP-007
  unit: 1
  text: no PUBLIC dependency edge shall exist.
  reason: "No PUBLIC dependency edge shall exist is the CMake privacy constraint of the yaml-cpp link; The mapping names SG-HARN-GRAPH-008.3, and case harness_graph_model_test::graph.nodes reads the graph dependency lists around the yaml-cpp link. The yaml-cpp link privacy stays outside that check. The lasting privacy proof stands in SG-VND-YAMLCPP-020."
  ruling: Supersede this row; case vendored_cases::vendored.yaml_cpp.consumer decides SG-VND-YAMLCPP-020, which configures, builds, and runs a downstream consumer against the install while system yaml-cpp is present and sees no yaml-cpp path.

- master_id: SG-CNT-COLLECTION-033
  unit: 0
  text: The library shall ship a `clock` provider offering monotonic wall time, thread CPU time, and process CPU time on the machine object, dimension `time^1`
  reason: The machine-object placement in this unit is stated by SG-CNT-COLLECTION-004.1 (attach every clock leaf to the machine root object), decided by case counters_clock_push_test::clock.machine_root; SG-CNT-COLLECTION-033 states the clock provider offered times and dimension. The unit repeats both existing rules and adds no separate rule.
  ruling: Supersede this row; case counters_clock_push_test::clock.machine_root decides SG-CNT-COLLECTION-004.1 for machine-root attachment and SG-CNT-COLLECTION-033 for the monotonic, thread CPU, and process CPU clock leaves.

- master_id: SG-HUNT-CORE-225
  unit: 0
  text: Every pinned assertion of the current minor, and every comment that names the current minor, shall move to
    1.14 in the same commit as the writer.
  reason: "The 1.13 to 1.14 schema-minor move was a one-time version move at that branch head; the lasting report schema version and older-document compatibility stand in SG-HUNT-CORE-173 (case harness_json_schema_test::json.schema_stamp) and SG-HARN-REPORTING-045 (case harness_json_load_test::json.minor_loads) for unit 0."
  ruling: Case harness_json_schema_test::json.schema_stamp decides SG-HUNT-CORE-173, which keeps the current report
    schema version, and case harness_json_load_test::json.minor_loads decides SG-HARN-REPORTING-045 for older minors.

- master_id: SG-HUNT-CORE-225
  unit: 1
  text: The two later-minor plants stand at 1.13 today, the current minor, so they shall move to 1.15, one minor above
    the new current.
  reason: "The later-minor plants moved from 1.13 to 1.15 as a one-time version move at that branch head; the lasting report schema version and older-document compatibility stand in SG-HUNT-CORE-173 (case harness_json_schema_test::json.schema_stamp) and SG-HARN-REPORTING-045 (case harness_json_load_test::json.minor_loads) for unit 1."
  ruling: Case harness_json_schema_test::json.schema_stamp decides SG-HUNT-CORE-173 for the current version, and case
    harness_json_load_test::json.minor_loads decides SG-HARN-REPORTING-045 for the two later-minor plants.

- master_id: SG-HARN-EXECUTION-301
  unit: 0
  text: The project version shall take the next free minor at rebase time, 0.18.0 under the planned merge order.
  reason: "The 0.18.0 minor and branch 028b patch 0.18.1 were branch-time version values under a planned merge order; the lasting version rule stands in SG-HARN-EXECUTION-328 for those branch-time version values."
  ruling: Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which moves the
    project version to the next free minor and records the ABI check.

- master_id: SG-HARN-REPORTING-151
  unit: 0
  text: The project version shall take the next free minor at rebase time, 0.15.0 or 0.16.0 by the merge order against
    N6.
  reason: "The 0.15.0 and 0.16.0 figures were merge-order forecasts at that branch head; the lasting version rule stands in SG-HARN-EXECUTION-328 for those merge-order forecasts."
  ruling: Case rdct_product_cases::product.version.soversion_move decides SG-HARN-EXECUTION-328, which chooses the
    next free minor at landing.
- master_id: SG-CNT-COLLECTION-011
  unit: 0
  text: When a provider's window reader samples, it shall yield for every managed leaf one cumulative
    raw `uint64` point per sampling action, and `point_sink::put` receives that integer alone (`include/speedgun-ng/counters_provider.hpp:201`).
  reason: The lasting cumulative-point rule stands in SG-CNT-COLLECTION-011, whose statement and deciding
    case counters_recorder_test::recorder.one_point_per_leaf_action require one raw uint64 point per managed
    leaf per sampling action and the one-integer PointSink::put signature. The source clause's point_sink::put
    spelling and include/speedgun-ng/counters_provider.hpp:201 line are old source names and provenance,
    not a second behavior.
  ruling: SG-CNT-COLLECTION-011 and case counters_recorder_test::recorder.one_point_per_leaf_action decide
    the lasting cumulative-point rule; the old point_sink::put identifier is the N-1 rename of PointSink::put,
    whose one-integer signature that case static-asserts.
- master_id: SG-CNT-COLLECTION-073
  unit: 0
  text: 'When `simulation_start` executes on a build targeting the marker instruction set, it shall emit
    the two-instruction marker sequence: a move of a 32-bit immediate into the 32-bit view of the designated
    callee-saved register'
  reason: The lasting two-instruction marker shape stands in SG-CNT-COLLECTION-073.1, decided by case
    simulation_mark_shape::mark.two_instruction_window, which checks the emitted move and prefixed no-op
    bytes. The source clause's simulation_start spelling is the N-2 old name of the current simulationStart
    API, not a separate behavior.
  ruling: SG-CNT-COLLECTION-073.1 and case simulation_mark_shape::mark.two_instruction_window decide the
    marker-shape rule; the simulation_start spelling is the N-2 rename of simulationStart, whose API signature
    another marker case checks.
- master_id: SG-CNT-COLLECTION-079
  unit: 0
  text: When `simulation_start` executes on a build targeting a processor family with no marker instruction,
    the call shall compile, link
  reason: SG-CNT-COLLECTION-079 keeps the no-marker fallback rule. Case
    rdct_product_cases::product.marker.no_isa_behavior checks that the marker call compiles and returns with no
    instruction sequence. The source clause's simulation_start spelling is the N-2 old name of simulationStart.
  ruling: SG-CNT-COLLECTION-079 and case rdct_product_cases::product.marker.no_isa_behavior decide the
    no-marker build rule; the simulation_start spelling is the N-2 rename of simulationStart, so the old
    name adds no requirement.
- master_id: SG-CNT-COLLECTION-103
  unit: 2
  text: The disclosure column shall be one managed column written through the existing `point_sink::put`,
    the mechanism the `enabled` and `running` ratio pair already uses, so `put` keeps its one-integer
    signature and 007 the requirement holds.
  reason: SG-CNT-COLLECTION-103.2 keeps the disclosure-column rule; its statement and criterion name the written
    managed column through PointSink::put with the one-integer signature. Case
    counters_recorder_test::recorder.disclosure_sink_signature observes that signature. The source clause's
    point_sink::put spelling is the N-1 old name of PointSink::put, and 007 is the old requirement citation.
  ruling: SG-CNT-COLLECTION-103.2 and case counters_recorder_test::recorder.disclosure_sink_signature
    decide the disclosure-column mechanism; PointSink::put keeps the one-integer signature observed by
    that case, and old references add no requirement.
- master_id: SG-CNT-COLLECTION-103
  unit: 3
  text: On a measured action the column shall carry the countability value the catalog publishes for the
    entry, which is the `availability` field of `catalog_entry` in `include/speedgun-ng/counters_core.hpp`.
  reason: "SG-CNT-COLLECTION-103.3 keeps the availability-field rule. Case counters_recorder_test::recorder.availability_surface reads the raw view's availability field on a measured row. In unit 3 of SG-CNT-COLLECTION-103, the source clause's catalog_entry spelling is the N-1 old name of CatalogEntry, and include/speedgun-ng/counters_core.hpp is its header path; the two name one behavior."
  ruling: SG-CNT-COLLECTION-103.3 and case counters_recorder_test::recorder.availability_surface decide
    the availability-field rule; the old catalog_entry identifier is the N-1 rename of CatalogEntry, so
    the old name adds no requirement.
- master_id: SG-CNT-COLLECTION-118
  unit: 3
  text: The countability state shall travel in the fixed-size bitmask field beside it, both on `catalog_entry`
    in `include/speedgun-ng/counters_core.hpp`.
  reason: SG-CNT-COLLECTION-118.3 keeps the countability rule for the availability enum and supported target bits; case rdct_product_cases::product.counters.availability_enum decides it. SG-CNT-COLLECTION-118.4 keeps the countability rule for the fixed-size bitmask field on catalog_entry; case rdct_product_cases::product.counters.fixed_target_mask decides it. In unit 3 of SG-CNT-COLLECTION-118, the source clause's catalog_entry spelling is the N-1 old name of CatalogEntry, and include/speedgun-ng/counters_core.hpp is its header path.
  ruling: SG-CNT-COLLECTION-118.3 with case rdct_product_cases::product.counters.availability_enum decides
    the availability-enum and target-bit rule, and SG-CNT-COLLECTION-118.4 with case rdct_product_cases::product.counters.fixed_target_mask
    decides the bitmask field; the old catalog_entry name is the N-1 rename of CatalogEntry and the header
    path adds no requirement.
- master_id: SG-CNT-COLLECTION-146
  unit: 0
  text: '`point_sink::put` shall keep its one-integer signature (012 the requirement, 012 D-04), and the
    disclosure column'
  reason: SG-CNT-COLLECTION-146 keeps the signature and disclosure-column rule. Case
    counters_recorder_test::recorder.disclosure_column static-asserts the one-integer PointSink::put signature and
    checks the disclosure column. The source clause's point_sink::put spelling is the N-1 old name of PointSink::put
    for the signature and disclosure-column rule.
  ruling: SG-CNT-COLLECTION-146 and case counters_recorder_test::recorder.disclosure_column decide the
    one-integer sink rule; the old point_sink::put name is the N-1 rename of PointSink::put, so the old
    spelling adds no requirement.
- master_id: SG-CNT-COLLECTION-146
  unit: 1
  text: '`point_sink::put` shall remain one managed column per sampling action written through it.'
  reason: SG-CNT-COLLECTION-146 keeps the one-managed-column-per-sampling-action rule. Case
    counters_recorder_test::recorder.disclosure_column checks the disclosure column's gap state beside the
    one-integer PointSink::put signature. The source clause's point_sink::put spelling is the N-1 old name of
    PointSink::put for the one-managed-column-per-sampling-action rule.
  ruling: SG-CNT-COLLECTION-146 and case counters_recorder_test::recorder.disclosure_column decide the
    managed disclosure-column rule; the old point_sink::put spelling is the N-1 rename of PointSink::put,
    and the written-through sink demand adds no separate requirement.
- master_id: SG-CNT-METRICS-037
  unit: 1
  text: It shall leave both `SOVERSION` numbers unchanged unless a change to an exported layout makes
    the 0.x rule in `CMakeLists.txt` move one, and any move names the layout that moved.
  reason: The lasting SOVERSION rule stands in SG-CNT-METRICS-037, whose statement and criterion describe
    the zero-rule behavior and whose deciding case rdct_migrated_cases::migrated.version.soversion_both
    tests moved layouts with and without a name. The source clause's CMakeLists.txt filename was branch-time
    file provenance, and the deciding case reads synthetic version cases rather than that file.
  ruling: SG-CNT-METRICS-037 and case rdct_migrated_cases::migrated.version.soversion_both decide the
    SOVERSION rule; the CMakeLists.txt provenance adds no requirement beyond the target's make-file rule.
- master_id: SG-CNT-PROBE-025
  unit: 0
  text: A probed count shall fill the same field the decode fills, `ObjectSeed::programmableCounters`
    (`include/speedgun-ng/counters_provider.hpp:78`), and `Object::programmableCounters()` (`include/speedgun-ng/counters_system.hpp:85`)
  reason: The lasting programmable-counter field rule stands in SG-CNT-PROBE-025, whose statement names
    ObjectSeed::programmableCounters and Object::programmableCounters and whose deciding case counters_limit_source_test::probe.limit_field_and_count
    reads cpu and imc programmable counters. The include paths and line numbers 78 and 85 were source-location
    provenance, and the deciding case does not observe them.
  ruling: SG-CNT-PROBE-025 and case counters_limit_source_test::probe.limit_field_and_count decide the
    programmable-counter field rule; the header path and line provenance add no requirement.
- master_id: SG-CNT-PROBE-026
  unit: 0
  text: 'Each limit shall carry its source beside it from the fill site to the reader: the provider records
    the source with the limit it publishes, and `objectLimitSource(objectPath)` answers `LimitSource::DECODE`
    for a value the decode produced, `LimitSource::PROBE` for a value the probe produced, and `LimitSource::NONE`
    for a path that publishes no limit and for a path no provider recorded (D-3).'
  reason: The lasting limit-source rule stands in SG-CNT-PROBE-026, whose statement names objectLimitSource
    with DECODE, PROBE and NONE, and whose deciding case counters_limit_source_test::probe.clear_erases_source
    records and clears sources and checks objectLimitSource answers NONE after a clear and PROBE for a
    later record. The source clause's objectLimitSource(objectPath) spelling and parameter name were API
    provenance; the deciding case exercises the accessor and the answer values it checks.
  ruling: SG-CNT-PROBE-026 and case counters_limit_source_test::probe.clear_erases_source decide the limit-source
    rule; the clause's objectLimitSource(objectPath) API spelling is provenance for the accessor observed
    by that case, so the old parameter-name spelling adds no separate requirement.
- master_id: SG-CNT-COLLECTION-158
  unit: 0
  text: No uncore row shall appear on a core device, and the core routing of 012 the requirement stays
    unchanged.
  reason: SG-CNT-COLLECTION-158 keeps the core-routing rule. Case
    counters_linux_pmu_seam_test::pmu.core_excludes_uncore checks that a core device accepts no uncore row. The
    source clause's 012 reference is an old cross-reference and adds no separate behavior.
  ruling: SG-CNT-COLLECTION-158 and case counters_linux_pmu_seam_test::pmu.core_excludes_uncore decide
    the no-uncore-row rule; the old 012 reference adds no requirement.
- master_id: SG-CNT-COLLECTION-170
  unit: 0
  text: '`recorder::sample()` shall remain `noexcept`, allocation-free, and lock-free (007 and 012).'
  reason: SG-CNT-COLLECTION-170 keeps the recorder-sample rule. Case
    counters_recorder_test::recorder.sample_noexcept checks the no-throw sample type and the changed path's
    no-allocation report. The source clause's 007 and 012 references are old cross-references and add no separate
    behavior.
  ruling: SG-CNT-COLLECTION-170 and case counters_recorder_test::recorder.sample_noexcept decide the recorder
    sample rule; the old 007 and 012 references add no separate requirement.
- master_id: SG-CNT-COLLECTION-173
  unit: 0
  text: Every correction in the counters collection shall be recorded in `citations-log.md` in that file's
    entry format, against the 007 or 012 requirement it restores.
  reason: SG-CNT-COLLECTION-173 keeps the citation-log rule. Case rdct_migrated_cases::migrated.docs.citations_log
    checks the 007 and 012 entries in the citations log. The source clause's citations-log.md filename was
    branch-time file provenance and adds no separate requirement.
  ruling: SG-CNT-COLLECTION-173 and case rdct_migrated_cases::migrated.docs.citations_log decide the citation-log
    rule; the citations-log.md filename adds no separate requirement.
- master_id: SG-CNT-PROBE-026
  unit: 1
  text: '`objectLimitSource` shall answer `None` whenever `Object::programmableCounters()` answers no
    value for that path.'
  reason: SG-CNT-PROBE-026 keeps the no-value source rule from unit 1, and case counters_limit_source_test::probe.clear_erases_source checks objectLimitSource answers NONE after a clear. The source clause's Object::programmableCounters() reference is an API spelling whose deciding case does not call that accessor.
  ruling: "SG-CNT-PROBE-026 and case counters_limit_source_test::probe.clear_erases_source decide the no-value source rule for unit 1; the Object::programmableCounters() name adds no separate requirement."
- master_id: SG-CNT-PROBE-026
  unit: 4
  text: '`objectLimitSource` shall answer `None` whenever `Object::programmableCounters()` answers no
    value for that path.'
  reason: SG-CNT-PROBE-026 keeps the no-value source rule from unit 4, and case counters_limit_source_test::probe.clear_erases_source checks objectLimitSource answers NONE after a clear. The source clause's repeated Object::programmableCounters() reference is API naming provenance.
  ruling: "SG-CNT-PROBE-026 and case counters_limit_source_test::probe.clear_erases_source decide the no-value source rule for unit 4; the repeated Object::programmableCounters() spelling is provenance only."
- master_id: SG-CNT-PROBE-028
  unit: 0
  text: A probed value shall NOT pass through the watchdog deduction that `usableCounters` applies to
    a decoded value (D-8), and a decoded value
  reason: SG-CNT-PROBE-028 keeps the no-watchdog-deduction rule. Case
    counters_limit_fill_test::probe.no_watchdog_deduction fills a probed device with watchdog one, checks the count
    stays six, and checks the source is LimitSource::PROBE. The source clause's usableCounters name was the internal
    deduction function and the deciding case observes those fill results.
  ruling: SG-CNT-PROBE-028 and case counters_limit_fill_test::probe.no_watchdog_deduction decide the no-watchdog-deduction
    rule; the usableCounters symbol provenance adds no separate requirement.
- master_id: SG-CNT-PROBE-030
  unit: 0
  text: A device whose decoded limit is 1 shall keep today's answer of no value (`publishMinusOne`, `counter_limits.cpp:122-129`),
    and this rule
  reason: SG-CNT-PROBE-030 keeps the decoded-one no-value rule. Case
    counters_limit_fill_test::probe.decoded_one_keeps_none deducts a watchdog from a decoded limit of one and checks
    no count and the NONE source. The source clause's publishMinusOne name and counter_limits.cpp:122-129 location
    were branch-time code provenance, and the deciding case observes the fill result.
  ruling: SG-CNT-PROBE-030 and case counters_limit_fill_test::probe.decoded_one_keeps_none decide the
    decoded-one no-value rule; the publishMinusOne symbol and line provenance add no separate requirement.
- master_id: SG-CNT-PROBE-032
  unit: 2
  text: No console line of the audit point shall change its bytes, the hunt refusal text of `source/harness/detail/hunt_selection.hpp:71-79`
    included, which `contracts/hunt-cli.md` pins (D-3).
  reason: SG-CNT-PROBE-032.3 keeps the byte-identical refusal-line rule. Case
    harness_hunt_cli_test::cli.list_file_refusals checks the hunt selection refusal lines and exit status two. The
    source clause's hunt_selection.hpp:71-79 and contracts/hunt-cli.md locations were branch-time code and document
    provenance.
  ruling: SG-CNT-PROBE-032.3 and case harness_hunt_cli_test::cli.list_file_refusals decide the refusal-line
    rule; the header and contract path provenance add no separate requirement.
- master_id: SG-CNT-PROBE-033
  unit: 0
  text: The written report shall carry one new run-level record, `counterLimits`, that lists one entry
    per needed device with its device name, its limit, and its source word `decode`, `probe` or `none`.
  reason: SG-CNT-PROBE-033 keeps the run-level counterLimits rule. Case
    harness_json_load_test::json.limit_record_minor writes and reads a probe source entry and an older document with
    no entry. The source clause's decode and none source words were branch-time spelling provenance; the deciding
    case observes probe and the absent-entry result.
  ruling: SG-CNT-PROBE-033 and case harness_json_load_test::json.limit_record_minor decide the counterLimits
    record rule; the decode and none spelling provenance add no separate requirement.
- master_id: SG-CNT-PROBE-042
  unit: 0
  text: 'The seam tests shall cover: an `armv8_` device with a scripted limit of 6'
  reason: SG-CNT-PROBE-042 keeps the seam group-probe coverage rule. Case
    counters_group_probe_test::probe.one_group_per_size checks the size-three group leader descriptors. The source
    clause's armv8_ device and scripted limit 6 were branch-time fixture coverage; the deciding case uses gMaxFit 2
    and observes the size-three stop.
  ruling: SG-CNT-PROBE-042 and case counters_group_probe_test::probe.one_group_per_size decide the seam
    group-probe coverage rule; the scripted limit 6 provenance adds no separate requirement.
- master_id: SG-DOC-CLEANUP-002
  unit: 0
  text: The repository shall track no `harness_host_record_schema.json`, `harness_host_record_stdout.txt`,
    or `harness_host_record_stderr.txt` at the repository root.
  reason: SG-DOC-CLEANUP-002 keeps the no-root-capture rule. Case foundation_docs::cleanup.no_root_capture_files
    runs the root capture gate on the repository and planted good and bad fixtures. The source clause's three exact
    filenames were branch-time file-name provenance for that gate; the deciding case observes the gate verdicts.
  ruling: SG-DOC-CLEANUP-002 and case foundation_docs::cleanup.no_root_capture_files decide the no-root-capture
    rule; the three filename spellings add no separate requirement.
- master_id: SG-DOC-CLEANUP-005
  unit: 0
  text: Every `.cmake` file under `cmake/` shall use lower_case_with_underscores (V.1 N-9).
  reason: SG-DOC-CLEANUP-005 keeps the lowercase cmake naming rule. Case foundation_docs::cleanup.cmake_lowercase
    checks every cmake file name against the lower-case underscore pattern. The source clause's V.1 N-9 reference
    was a citation to the style guide and adds no separate behavior.
  ruling: SG-DOC-CLEANUP-005 and case foundation_docs::cleanup.cmake_lowercase decide the cmake naming
    rule; the V.1 N-9 citation adds no separate requirement.
- master_id: SG-DOC-CLEANUP-008
  unit: 0
  text: The repository shall not contain `include/speedgun-ng/speedgun-ng.hpp`.
  reason: SG-DOC-CLEANUP-008 keeps the no-umbrella-header rule. Case foundation_docs::cleanup.no_skeleton_header
    checks that include/speedgun-ng/speedgun-ng.hpp is absent and that CMakeLists names no such source. The source
    clause's exact umbrella-header path is the absent-file provenance of that same check and adds no separate
    requirement.
  ruling: SG-DOC-CLEANUP-008 and case foundation_docs::cleanup.no_skeleton_header decide the no-umbrella-header
    rule; the include path provenance adds no requirement.
- master_id: SG-DOC-CLEANUP-009
  unit: 0
  text: The repository shall not contain `source/speedgun-ng.cpp`.
  reason: SG-DOC-CLEANUP-009 keeps the no-skeleton-source rule. Case foundation_docs::cleanup.no_skeleton_source
    checks that source/speedgun-ng.cpp is absent and that CMakeLists names no such source. The source clause's exact
    source path is the absent-file provenance of that same check and adds no separate requirement.
  ruling: SG-DOC-CLEANUP-009 and case foundation_docs::cleanup.no_skeleton_source decide the no-skeleton-source
    rule; the source path provenance adds no requirement.
- master_id: SG-DOC-CLEANUP-010
  unit: 0
  text: The repository shall not contain `test/source/speedgun-ng_test.cpp`.
  reason: SG-DOC-CLEANUP-010 keeps the no-skeleton-test rule. Case foundation_docs::cleanup.no_skeleton_test checks
    that test/source/speedgun-ng_test.cpp is absent and that the test registration names no such test. The source
    clause's exact test path is the absent-file provenance of that same check and adds no separate requirement.
  ruling: SG-DOC-CLEANUP-010 and case foundation_docs::cleanup.no_skeleton_test decide the no-skeleton-test
    rule; the test path provenance adds no requirement.
- master_id: SG-DOC-CLEANUP-011
  unit: 0
  text: The docs tree shall carry no `speedgun-ng.hpp` section in `docs/pages/identifier-rename-map.md`.
  reason: SG-DOC-CLEANUP-011 keeps the retired-umbrella-name rule. Case foundation_docs::cleanup.rename_map_clean
    checks that docs/pages/identifier-rename-map.md and the DBC documentation gate contain no speedgun-ng.hpp name.
    The source clause's page path and retired header name are the exact strings that case scans, so they add no
    separate requirement beyond that scan.
  ruling: SG-DOC-CLEANUP-011 and case foundation_docs::cleanup.rename_map_clean decide the rename-map
    and gate absence rule; the page path and retired header name provenance add no separate requirement.
- master_id: SG-DOC-CLEANUP-016
  unit: 0
  text: The consumer test shall carry no `<speedgun-ng/speedgun-ng.hpp>` include or `ExportedClass` construction.
  reason: SG-DOC-CLEANUP-016 keeps the clean-consumer rule. Case foundation_docs::cleanup.consumer_clean checks that
    the consumer program calls speedgunMain and contains neither the speedgun-ng header name nor ExportedClass. The
    source clause's full umbrella-header include path is the absent-header provenance of that same check and adds no
    separate requirement.
  ruling: SG-DOC-CLEANUP-016 and case foundation_docs::cleanup.consumer_clean decide the clean-consumer
    rule; the full umbrella-header path provenance adds no requirement.
- master_id: SG-DOC-MAINPAGE-009
  unit: 0
  text: 'That part shall hold one section for each shipped capability, and the list at the audit point
    is: the run loop with `doNotOptimize` and `clobberMemory`'
  reason: SG-DOC-MAINPAGE-009 keeps the capability-section rule. Case foundation_docs::mainpage.capability_sections
    checks one level-three heading for each drift section title. The audit-point run-loop API names doNotOptimize
    and clobberMemory are illustrative clause content.
  ruling: SG-DOC-MAINPAGE-009 and case foundation_docs::mainpage.capability_sections decide the capability-section
    rule; the illustrative run-loop API names add no separate requirement.
- master_id: SG-DOC-MAINPAGE-022
  unit: 0
  text: One new page under `docs/pages/` shall receive every dropped fact named in "Material the main
    page drops", with its commands and its tool names intact.
  reason: SG-DOC-MAINPAGE-022 keeps the dropped-fact rule. Case foundation_docs::mainpage.build_page_facts checks
    the building page for the named dependency, gate, and distribution facts. The source clause's quoted list title
    'Material the main page drops' is the heading provenance of that list and adds no separate requirement.
  ruling: SG-DOC-MAINPAGE-022 and case foundation_docs::mainpage.build_page_facts decide the dropped-fact
    rule; the quoted list title provenance adds no requirement.
- master_id: SG-DOC-MAINPAGE-028
  unit: 0
  text: The amendment shall take the next minor version above the audit-point version, which is 2.19.0.
  reason: SG-DOC-MAINPAGE-028 keeps the constitution-version rule. Case
    foundation_docs::mainpage.constitution_version checks the constitution footer version, its 3.1.0 lineage row,
    and Last Amended. The source clause's 2.19.0 audit-point version records the starting version.
  ruling: SG-DOC-MAINPAGE-028 and case foundation_docs::mainpage.constitution_version decide the constitution-version
    rule; the 2.19.0 starting-version provenance adds no requirement.
- master_id: SG-DOC-MAINPAGE-037
  unit: 0
  text: The project version shall stay 0.8.0 because no library file changes.
  reason: SG-DOC-MAINPAGE-037 keeps the no-pinned-version rule. Case foundation_docs::mainpage.no_pinned_version
    checks that README carries no digit-dot version string outside a fenced block. The source clause's 0.8.0 value
    records the current project version.
  ruling: SG-DOC-MAINPAGE-037 and case foundation_docs::mainpage.no_pinned_version decide the no-pinned-version
    rule; the 0.8.0 current-version provenance adds no requirement.
- master_id: SG-FND-NAMING-013
  unit: 0
  text: Every identifier the project owns in `include/`, `source/`, `test/`, `example/`, and `tools/`
    shall follow the naming rules.
  reason: SG-FND-NAMING-311 keeps the identifier-naming rule. Case foundation_gate::naming_gate runs the naming gate
    on the configuration and observes zero findings for valid names and readability-identifier-naming for a broken
    name. The source clause's include, source, test, example, and tools path list is the ownership scope provenance
    of that rule and adds no separate requirement.
  ruling: SG-FND-NAMING-311 and case foundation_gate::naming_gate decide the identifier-naming rule; the
    directory-list scope provenance adds no requirement.
- master_id: SG-FND-PLATFORM-009
  unit: 0
  text: '`CMakePresets.json` shall carry no preset naming macOS, Windows, Xcode, Visual Studio, AppleClang,
    or MSVC.'
  reason: SG-FND-PLATFORM-009 keeps the no-unsupported-preset rule. Case foundation_gate::platform_presets_absent
    runs cmake --list-presets=all and checks every listed name against the unsupported-platform pattern. The source
    clause's CMakePresets.json file name is the preset source provenance.
  ruling: SG-FND-PLATFORM-009 and case foundation_gate::platform_presets_absent decide the no-unsupported-preset
    rule; the CMakePresets.json file-name provenance adds no requirement.
- master_id: SG-FND-PLATFORM-014
  unit: 1
  text: Its unsupported-platform abort and its Windows-abort shall read "Linux" alone where they read
    "Linux and macOS", and each
  reason: 'SG-FND-PLATFORM-014 keeps the autotools-diagnostics rule. Case
    foundation_gate::platform_autotools_diagnostics checks the runtime configure outcomes and names Supported set:
    Linux, the Windows on-ramp, and the package-family lines. The source clause''s Linux and macOS wording is the
    pre-change phrase provenance.'
  ruling: SG-FND-PLATFORM-014 and case foundation_gate::platform_autotools_diagnostics decide the autotools-diagnostics
    rule; the pre-change Linux and macOS phrase provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-038
  unit: 0
  text: 'Every time and counter value the harness measures or reports shall come from the counters library:
    a plan, a recorder, a fold, or a value the plan publishes, for example `sampleOverheadNsMedian()`.'
  reason: SG-HARN-EXECUTION-221 keeps the harness-time-source rule. Case
    rdct_product_cases::product.source.harness_time_source scans the harness execution sources for clock calls and
    detects a planted clock_gettime line. The source clause's sampleOverheadNsMedian plan-published value is an
    illustrative example from the counters library.
  ruling: SG-HARN-EXECUTION-221 and case rdct_product_cases::product.source.harness_time_source decide
    the harness-time-source rule; the sampleOverheadNsMedian example provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-050
  unit: 0
  text: No public header shall gain a platform term (`test/counters_header_purity.sh`).
  reason: SG-HARN-EXECUTION-050 keeps the header-purity rule. Case rdct_product_cases::product.headers.no_hwloc
    scans every public header for hwloc and getopt_long tokens and detects a planted hwloc include. The source
    clause's test/counters_header_purity.sh path is the gate-script provenance of that check and adds no separate
    requirement.
  ruling: SG-HARN-EXECUTION-050 and case rdct_product_cases::product.headers.no_hwloc decide the header-purity
    rule; the test/counters_header_purity.sh script-path provenance adds no requirement.
- master_id: SG-HARN-COMPARISON-005
  unit: 3
  text: 'The six markers G-21 keeps shall stay: four in `dbc.hpp` on the abort path and two in `simulation/marker.cpp`
    on the comment-only `#else` branch.'
  reason: 'SG-HARN-COMPARISON-005.4 keeps the marker-location rule. Case
    rdct_product_cases::product.coverage.marker_locations reads include/speedgun-ng/dbc.hpp and
    source/simulation/marker.cpp and checks four LCOV_EXCL markers in the header abort path and two after #else in
    the source branch. The source clause''s G-21 decision identifier is master provenance.'
  ruling: SG-HARN-COMPARISON-005.4 and case rdct_product_cases::product.coverage.marker_locations decide
    the marker-location rule; the G-21 decision provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-051
  unit: 2
  text: The leak audits of specs 003 to 009 shall keep passing.
  reason: SG-HARN-EXECUTION-051.1 keeps the leak-audit rule. Case rdct_product_cases::product.tests.leak_audits runs
    the purity_scan or nm_proof ctest selection and checks the five vendored library proofs. The source clause's
    specs 003 to 009 numbers are the historical audit list provenance.
  ruling: SG-HARN-EXECUTION-051.1 and case rdct_product_cases::product.tests.leak_audits decide the leak-audit
    rule; the specs 003 to 009 list provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-082
  unit: 0
  text: The state shall hold named user counters, one value each, as the counters map of the state does
    at the cited revision (`State::counters` in `state.h`
  reason: SG-HARN-EXECUTION-082 keeps the user-counter cap rule. Case harness_user_counters_test::user.cap checks
    the sixteen-name cap, the seventeenth-name breach, and the last written value for a repeated name. The source
    clause's cited State::counters and state.h reference is upstream provenance.
  ruling: SG-HARN-EXECUTION-082 and case harness_user_counters_test::user.cap decide the user-counter
    cap rule; the State::counters and state.h reference provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-083
  unit: 0
  text: Each user counter shall carry flags for rate, average over threads, iteration invariant, average
    over iterations, and invert, and a base of 1000 or 1024, as the cited counter does (`Counter::Flags`
    and `Counter::OneK` in `counter.h`).
  reason: SG-HARN-EXECUTION-083 keeps the user-counter flags rule. Case harness_user_counters_test::user.flag_join
    builds a flag set at run time and checks the printed column shows the combined flags applied to the value. The
    source clause's cited Counter::Flags, Counter::OneK, and counter.h reference is upstream provenance.
  ruling: SG-HARN-EXECUTION-083 and case harness_user_counters_test::user.flag_join decide the user-counter
    flags rule; the Counter::Flags, Counter::OneK, and counter.h reference provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-087
  unit: 1
  text: The aggregate row shall summarize each counter across the clean repetitions with the statistic
    set of `Statistics`, as the cited `ComputeStats` collects counters by name (the counter collection
    of `ComputeStats` in `src/statistics.cc`).
  reason: SG-HARN-EXECUTION-087 keeps the aggregate-statistic rule. Case harness_user_counters_test::user.named
    checks the flag-applied counter columns and the aggregate statistic line over clean repetitions. The source
    clause's ComputeStats and src/statistics.cc reference is the upstream collection provenance.
  ruling: "SG-HARN-EXECUTION-087 and case harness_user_counters_test::user.named decide the aggregate-statistic rule; the ComputeStats and src/statistics.cc reference provenance adds no requirement to the aggregate-statistic rule."
- master_id: SG-HARN-EXECUTION-089
  unit: 1
  text: a disagreement shall fail the benchmark with a reason naming the name (`Edge Cases`).
  reason: SG-HARN-EXECUTION-089 keeps the name-conflict rule. Case harness_throughput_test::throughput.name_conflict
    runs the takenBytesName, bytesPlainName, bytesOtherBase, itemsPlainName, and itemsOtherBase conflict scenarios.
    The source clause's Edge Cases heading reference is documentation provenance.
  ruling: SG-HARN-EXECUTION-089 and case harness_throughput_test::throughput.name_conflict decide the
    name-conflict rule; the Edge Cases heading provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-090
  unit: 1
  text: each shall set a named rate counter as `SetBytesProcessed` and `SetItemsProcessed` do at the cited
    revision, bytes with the 1024 base and items with the 1000 base (`SetBytesProcessed` and `SetItemsProcessed`
    in `state.h`).
  reason: SG-HARN-EXECUTION-090 keeps the throughput-base rule. Case harness_throughput_test::throughput.bases runs
    the bases scenario and checks the bytes column at 4096 over the 1024 base and the items column on the 1000 base.
    The source clause's cited SetBytesProcessed, SetItemsProcessed, and state.h reference is upstream revision
    provenance; the test calls the local setBytesProcessed and setItemsProcessed methods and does not read state.h.
  ruling: SG-HARN-EXECUTION-090 and case harness_throughput_test::throughput.bases decide the throughput-base
    rule; the cited SetBytesProcessed, SetItemsProcessed, and state.h reference provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-092
  unit: 2
  text: printed only when the row carries a label, with the instance-name field unchanged (clarified 2026-10-14).
  reason: SG-HARN-EXECUTION-092 keeps the trailing-label rule. Case harness_label_test::label.trailing runs the
    trailing scenario and checks the repetition rows end with the label field carrying the body text. The source
    clause's clarified 2026-10-14 date is clarification provenance.
  ruling: SG-HARN-EXECUTION-092 and case harness_label_test::label.trailing decide the trailing-label
    rule; the clarified 2026-10-14 date provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-093
  unit: 1
  text: printed in the same trailing field, as `ComputeStats` decides (the label rule of `ComputeStats`
    in `src/statistics.cc`).
  reason: SG-HARN-EXECUTION-093 keeps the label-consensus rule. Case harness_label_test::label.aggregate_consensus
    runs the disagree scenario and checks each repetition row keeps its own label while the aggregate line carries
    no label field. The source clause's ComputeStats and src/statistics.cc reference is upstream provenance.
  ruling: "SG-HARN-EXECUTION-093 and case harness_label_test::label.aggregate_consensus decide the label-consensus rule; the ComputeStats and src/statistics.cc reference provenance adds no requirement to the label-consensus rule."
- master_id: SG-HARN-EXECUTION-094
  unit: 0
  text: A handle call shall add a named statistic computed over the repetition values of the primary time,
    as `ComputeStatistics` does (`ComputeStatistics` in `benchmark_api.h`
  reason: SG-HARN-EXECUTION-094 keeps the custom-statistic rule. Case harness_custom_stats_test::custom_stats.fields
    runs the printed scenario and checks the custom statistics print after the built-in fields in registration order
    from the three primary values. The source clause's ComputeStatistics and benchmark_api.h reference is upstream
    provenance.
  ruling: SG-HARN-EXECUTION-094 and case harness_custom_stats_test::custom_stats.fields decide the custom-statistic
    rule; the ComputeStatistics and benchmark_api.h reference provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-095
  unit: 0
  text: Each custom statistic shall declare a time unit or a percentage unit (`StatisticUnit` in `statistics.h`).
  reason: SG-HARN-EXECUTION-095 keeps the statistic-unit rule. Case harness_custom_stats_test::custom_stats.fields
    checks the TIME statistic prints 0.400 in the microsecond row and the PERCENTAGE statistic prints 42.500
    unscaled. The source clause's StatisticUnit and statistics.h reference is upstream provenance.
  ruling: SG-HARN-EXECUTION-095 and case harness_custom_stats_test::custom_stats.fields decide the statistic-unit
    rule; the StatisticUnit and statistics.h reference provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-097
  unit: 0
  text: A handle call shall restrict the report output to the aggregate rows, as `ReportAggregatesOnly`
    does (`ReportAggregatesOnly` in `benchmark_api.h`).
  reason: SG-HARN-EXECUTION-097 keeps the report-only rule. Case
    harness_aggregates_only_test::aggregates.report_only runs the reportOnly scenario and checks the aggregate row
    plus zero repetition rows while the plain family keeps three rows. The source clause's ReportAggregatesOnly and
    benchmark_api.h reference is upstream provenance.
  ruling: SG-HARN-EXECUTION-097 and case harness_aggregates_only_test::aggregates.report_only decide the
    report-only rule; the ReportAggregatesOnly and benchmark_api.h reference provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-098
  unit: 0
  text: A second handle call shall restrict the console display alone, as `DisplayAggregatesOnly` does
    (`DisplayAggregatesOnly` in `benchmark_api.h`), and
  reason: SG-HARN-EXECUTION-098 keeps the display-only rule. Case
    harness_aggregates_only_test::aggregates.display_only runs the displayOnly scenario and checks the console trims
    repetition rows and keeps the aggregate while the plain family keeps all rows. The source clause's
    DisplayAggregatesOnly and benchmark_api.h reference is upstream provenance.
  ruling: SG-HARN-EXECUTION-098 and case harness_aggregates_only_test::aggregates.display_only decide
    the display-only rule; the DisplayAggregatesOnly and benchmark_api.h reference provenance adds no
    requirement.
- master_id: SG-HARN-EXECUTION-100
  unit: 0
  text: The state shall accept a problem size N for its run, as `SetComplexityN` does (`SetComplexityN`
    in `state.h`).
  reason: SG-HARN-EXECUTION-100 keeps the stated-size rule. Case harness_complexity_test::complexity.stated_size
    checks the fitted coefficient and N^2 curve from the family that states its size. The source clause's
    SetComplexityN and state.h reference is upstream provenance; the test calls its local state.setComplexityN
    method and does not read state.h.
  ruling: SG-HARN-EXECUTION-100 and case harness_complexity_test::complexity.stated_size decide the stated-size
    rule; the SetComplexityN and state.h reference provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-102
  unit: 1
  text: The runner shall report the RMS as `sqrt(sum((t - k * f(N))^2) / n) / mean(t)` as a percentage.
  reason: SG-HARN-EXECUTION-102 keeps the complexity-fit rule. Case
    harness_complexity_test::complexity.least_squares checks the fitted BIG_O coefficient and RMS percentage for the
    noisy family. The source clause's RMS formula is the mathematical definition provenance.
  ruling: SG-HARN-EXECUTION-102 and case harness_complexity_test::complexity.least_squares decide the
    complexity-fit rule; the RMS formula provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-124
  unit: 0
  text: The handle calls `minTime` and `warmupTime` shall keep taking nanoseconds (the two declarations
    on `BenchmarkHandle` in `include/speedgun-ng/benchmark.hpp`) and the command-line options `--min-time`
    and `--warmup-time`
  reason: SG-HARN-EXECUTION-124 keeps the time-scale rule, and case harness_time_unit_test::unit.handle_scale runs the unitCall scenario and checks the scaled rows and aggregate under the millisecond unit for unit 0. The source clause's BenchmarkHandle and include/speedgun-ng/benchmark.hpp reference is declaration provenance.
  ruling: "SG-HARN-EXECUTION-124 and case harness_time_unit_test::unit.handle_scale decide the time-scale rule for unit 0; the BenchmarkHandle and include/speedgun-ng/benchmark.hpp declaration provenance adds no requirement."
- master_id: SG-HARN-EXECUTION-124
  unit: 1
  text: The handle calls `minTime` and `warmupTime` shall keep taking seconds (the seconds parsers `parseSeconds`
    and `parsePositiveSeconds` in `source/harness/cli.cpp`)
  reason: SG-HARN-EXECUTION-124 keeps the time-scale rule, and case harness_time_unit_test::unit.handle_scale runs the unitCall scenario and checks the scaled rows and aggregate under the millisecond unit for unit 1. The source clause's parseSeconds, parsePositiveSeconds, and source/harness/cli.cpp reference is parser provenance.
  ruling: "SG-HARN-EXECUTION-124 and case harness_time_unit_test::unit.handle_scale decide the time-scale rule for unit 1; the parseSeconds, parsePositiveSeconds, and source/harness/cli.cpp parser provenance adds no requirement."
- master_id: SG-HARN-EXECUTION-126
  unit: 0
  text: Every new identifier shall follow the constitution's Principle V.1 rules N-1 to N-12, and macros
    take the `SG_` prefix
  reason: SG-HARN-EXECUTION-171 keeps the naming-rule. Case rdct_product_cases::product.naming.clean runs the naming
    step on the changed execution unit and observes zero readability-identifier-naming findings. The source clause's
    SG_ macro prefix is the provenance of SG-HARN-REGISTRATION-016.
  ruling: SG-HARN-EXECUTION-171 and case rdct_product_cases::product.naming.clean decide the naming-rule;
    the SG_ macro prefix provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-128
  unit: 1
  text: No `LCOV_EXCL` marker shall stay 100% line and branch.
  reason: SG-HARN-EXECUTION-695 keeps the no-exclusion-marker rule. Case
    rdct_migrated_cases::migrated.exec.marker_absent exits 0 for a marker-free harness source and exits 1 printing
    the marker for a source carrying LCOV_EXCL. The source clause's 100% line and branch measure is coverage
    provenance.
  ruling: SG-HARN-EXECUTION-695 and case rdct_migrated_cases::migrated.exec.marker_absent decide the no-exclusion-marker
    rule; the 100% line and branch measure provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-130
  unit: 0
  text: The examples and the documentation shall use the new calls through the public `speedgun-ng` headers
    alone
  reason: SG-HARN-EXECUTION-130 keeps the public-header rule. Case
    rdct_product_cases::product.example.public_headers compiles every docs example through the public include path
    and rejects a planted private include. The source clause's speedgun-ng namespace name is header-path provenance.
  ruling: SG-HARN-EXECUTION-130 and case rdct_product_cases::product.example.public_headers decide the
    public-header rule; the speedgun-ng namespace provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-132
  unit: 1
  text: the pause room of any reservation shall not exceed `kMaxPauseSamplesPerLeaf` raw points per leaf
    column (the requirement, Q-10).
  reason: SG-HARN-EXECUTION-132 keeps the pause-room rule. Case harness_threads_test::threads.pause_room runs the
    pause-overflow scenario and checks the first attempt folds its pairs while the second runs raw inside the
    learned room. The source clause's kMaxPauseSamplesPerLeaf cap is internal provenance.
  ruling: SG-HARN-EXECUTION-132 and case harness_threads_test::threads.pause_room decide the pause-room
    rule; the kMaxPauseSamplesPerLeaf cap provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-146
  unit: 0
  text: '`WorkContext` shall give the running item the id of the context that runs it and a stop token
    that reads true once the context has been asked to stop.'
  reason: SG-HARN-EXECUTION-146 keeps the stop-token rule. Case harness_execution_context_test::ctx.stop_token runs
    stopTokenOffContext and checks a StopToken used off any context reads no stop request. The source clause's
    WorkContext type name is the type provenance.
  ruling: SG-HARN-EXECUTION-146 and case harness_execution_context_test::ctx.stop_token decide the stop-token
    rule; the WorkContext type name provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-147
  unit: 1
  text: The enforce semantic of the build shall abort with an `SG_REQUIRE` violation when a node is destroyed
    early.
  reason: SG-HARN-EXECUTION-147 keeps the early-destruction rule. Case harness_execution_context_test::ctx.live_node
    runs liveNode and checks the child ends by SIGABRT when a live node is destroyed early. The source clause's
    SG_REQUIRE name is the contract-facility provenance.
  ruling: "SG-HARN-EXECUTION-147 and case harness_execution_context_test::ctx.live_node decide the early-destruction rule; the SG_REQUIRE contract-facility provenance adds no requirement to the early-destruction rule."
- master_id: SG-HARN-EXECUTION-149
  unit: 4
  text: a participant that runs on no context shall wait in `BLOCK`.
  reason: SG-HARN-EXECUTION-149 keeps the barrier-wait rule. Case
    harness_execution_context_test::ctx.barrier_release runs barrierLateArrival and checks a participant waits until
    the caller's arrival releases all at once. The source clause's BLOCK wait mode is policy provenance.
  ruling: SG-HARN-EXECUTION-149 and case harness_execution_context_test::ctx.barrier_release decide the
    barrier-wait rule; the BLOCK policy-mode provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-149
  unit: 6
  text: A participant count a construction cannot honor, zero included, shall be an `SG_REQUIRE` violation
    at that call.
  reason: SG-HARN-EXECUTION-149.2 keeps the zero-participant rule. Case
    rdct_product_cases::product.tests.contract_breaches runs harness_context_barrier_test zeroParticipants and
    checks the child ends by SIGABRT with a [precondition] line naming the context barrier constructed with no
    participant. The source clause's SG_REQUIRE spelling is the contract-facility provenance.
  ruling: "SG-HARN-EXECUTION-149.2 and case rdct_product_cases::product.tests.contract_breaches decide the zero-participant rule; the SG_REQUIRE contract-facility provenance adds no requirement to the zero-participant rule."
- master_id: SG-HARN-EXECUTION-151
  unit: 0
  text: The handle shall offer `threads(n)`, `threadRange(min, max)`, and `denseThreadRange(min, max,
    step)`, and each
  reason: SG-HARN-EXECUTION-151 keeps the thread-selector rule. Case harness_threads_test::threads.selection runs
    the range-expansion and dense-range-expansion scenarios and checks each selected instance runs on its chosen
    count. The source clause's threadRange(min, max) and denseThreadRange(min, max, step) parameter notation is
    signature provenance.
  ruling: SG-HARN-EXECUTION-151 and case harness_threads_test::threads.selection decide the thread-selector
    rule; the threadRange and denseThreadRange parameter notation provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-169
  unit: 0
  text: The drift gate's `SECTIONS` list shall gain the two new section titles.
  reason: SG-HARN-EXECUTION-169 keeps the drift-section rule. Case rdct_product_cases::product.drift.sections checks
    the drift gate carries the Host noise pre-check and Noise tracer titles with its section and page caps. The
    source clause's SECTIONS list name is code-structure provenance.
  ruling: SG-HARN-EXECUTION-169 and case rdct_product_cases::product.drift.sections decide the drift-section
    rule; the SECTIONS list name provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-182
  unit: 0
  text: The examples and the documentation shall reach the new calls through the public `speedgun-ng`
    headers alone.
  reason: SG-HARN-EXECUTION-182 keeps the examples-and-docs public-header rule. Case
    rdct_product_cases::product.example.public_headers compiles each docs example through the public include path
    and refuses a planted private include. The source clause's speedgun-ng public-header spelling is
    source-namespace provenance.
  ruling: SG-HARN-EXECUTION-182 and case rdct_product_cases::product.example.public_headers decide the
    examples-and-docs public-header rule; the speedgun-ng public-header spelling provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-223
  unit: 4
  text: When the `metricMethod` key and the `passCount` key of an entry both stand present, and the entry
    names the `MEASURED` outcome and carries no `hunt` key, `loadReport` shall refuse an entry whose method
    is `AUTO` and whose count is not 0, an entry whose method is `MULTIPLEX` and whose count is not 1,
    and an entry whose method is `PASSES` and whose count is below 1.
  reason: SG-HARN-EXECUTION-497 keeps the measured-hunt-pair rule. Case harness_json_load_test::json.hunt_entry_pair
    loads a measured entry carrying metricMethod and passCount with its hunt key and checks both fields read back.
    The source clause's loadReport function spelling and refusal thresholds 0 and 1 are rule-detail provenance; the
    case checks the measured entry with method and count plus hunt key loads and keeps both fields.
  ruling: SG-HARN-EXECUTION-497 and case harness_json_load_test::json.hunt_entry_pair decide the measured-hunt-pair
    rule; the loadReport and refusal-threshold provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-233
  unit: 2
  text: The parse shall call `std::exit` nowhere in the parse path (D-16).
  reason: SG-HARN-EXECUTION-234 keeps the unknown-option rule. Case harness_cli_sources_test::cli.unknown_name runs
    theUnknownOptionNamesTheText and checks the unknown option line and usage error for --zzzz. The source clause's
    std::exit call prohibition is parse-source provenance.
  ruling: SG-HARN-EXECUTION-234 and case harness_cli_sources_test::cli.unknown_name decide the unknown-option
    rule; the std::exit call-prohibition provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-234
  unit: 0
  text: The entry point shall print the usage error the parse answers and return status 2, and the four
    `std::exit(2)` calls of the reject helpers
  reason: SG-HARN-EXECUTION-234 keeps the usage-error rule. Case harness_cli_sources_test::cli.unknown_name runs
    theUnknownOptionNamesTheText and checks the unknown option line plus status 2. The source clause's std::exit(2)
    helper spelling is parse-source provenance.
  ruling: SG-HARN-EXECUTION-234 and case harness_cli_sources_test::cli.unknown_name decide the usage-error
    rule; the std::exit(2) helper spelling provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-235
  unit: 0
  text: The parse shall take the environment and the option-file text in through its argument, so a test
    drives every source with no process environment and no `setenv` call (D-16, PC-7).
  reason: SG-HARN-EXECUTION-260 keeps the source-precedence rule. Case harness_cli_sources_test::sources.precedence
    checks command line, option file, environment, and master default values settle in order through the gathered
    source arguments. The source clause's setenv call prohibition is test-driver provenance.
  ruling: SG-HARN-EXECUTION-260 and case harness_cli_sources_test::sources.precedence decide the source-precedence
    rule; the setenv call-prohibition provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-246
  unit: 2
  text: 'Two percentile options on the command line shall keep the `master` answer: the last one wins
    and the status stays 0 (D-5, D-27).'
  reason: SG-HARN-EXECUTION-246.2 keeps the percentile-order rule. Case
    harness_cli_sources_test::cli.percentile_last checks the last percentile option wins and the run answers status
    0. The source clause's master baseline reference is default-source provenance.
  ruling: SG-HARN-EXECUTION-246.2 and case harness_cli_sources_test::cli.percentile_last decide the percentile-order
    rule; the master baseline provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-263
  unit: 0
  text: 'The `run` object shall carry two members: `interleave`, an unsigned integer present only when
    `--interleave` stands given, and `options`, an array of one object per option taken from a source
    other than the command line, in table order, each object holding the string keys `option`, `source`
    and `value` for the option name, the source that set it and the value that took effect.'
  reason: SG-HARN-EXECUTION-263 keeps the run-object rule. Case harness_json_report_test::json.run_object writes a
    run disclosure with seed 7 and two disclosed option uses and checks the run object between speedgun and
    benchmarks. The source clause's --interleave option spelling is command-line provenance.
  ruling: SG-HARN-EXECUTION-263 and case harness_json_report_test::json.run_object decide the run-object
    rule; the --interleave option spelling provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-271
  unit: 0
  text: 'The instance names the option produces shall follow the `master` name rule: no `/threads:` segment
    for a count of one, and `/threads:<n>` for a count above one (PC-2).'
  reason: SG-HARN-EXECUTION-151 keeps the instance-name rule. Case harness_threads_test::threads.selection runs the
    range-expansion and dense-range-expansion scenarios and checks each row name carries no threads segment at count
    1 and /threads:<n> above one. The source clause's master name rule reference is naming-convention provenance.
  ruling: SG-HARN-EXECUTION-151 and case harness_threads_test::threads.selection decide the instance-name
    rule; the master name-rule provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-276
  unit: 0
  text: The order shall come from a Fisher-Yates shuffle over `std::mt19937_64`, so one seed answers one
    order under every standard library (D-12).
  reason: SG-HARN-EXECUTION-276 keeps the permutation rule. Case harness_cli_interleave_test::il.permutation runs
    everyCountAnswersAPermutation and checks each count answers one permutation. The source clause's std::mt19937_64
    engine type is implementation provenance.
  ruling: SG-HARN-EXECUTION-276 and case harness_cli_interleave_test::il.permutation decide the permutation
    rule; the std::mt19937_64 engine-type provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-277
  unit: 1
  text: A text that reads no seed shall print one line naming the option or the variable and the text
    and answer status 2, and that answer stands when a higher source names the option with a text that
    reads, so `-1`, `0x10`, `7x`, `true` and a digit string above that limit each answer the fault in
    either form.
  reason: 'The source clause combines two already-decided rules: SG-HARN-EXECUTION-277, decided by case
    harness_cli_interleave_test::il.seed_fault, checks the seed texts -1, 0x10, 7x, true, and the 2^64
    digit text answer the seed fault line; SG-HARN-EXECUTION-260.1, decided by case harness_cli_sources_test::cli.shadowed_fault,
    checks a bad lower source still names its source while the higher source value stands. The specific
    text fragments add no separate requirement.'
  ruling: SG-HARN-EXECUTION-277 with case harness_cli_interleave_test::il.seed_fault and SG-HARN-EXECUTION-260.1
    with case harness_cli_sources_test::cli.shadowed_fault decide the combined seed-fault and shadowed-value
    rules; the specific text fragments add no separate requirement.
- master_id: SG-HARN-EXECUTION-289
  unit: 1
  text: The main-page section `The command line` shall stay at most 25 lines (PC-5).
  reason: SG-HARN-EXECUTION-169 keeps the command-line section-cap rule, and case
    rdct_product_cases::product.drift.sections checks the section line cap is 25 and the page line cap is 1004 with
    the two noise titles. The source clause's The command line section name is section-title provenance.
  ruling: SG-HARN-EXECUTION-169 and case rdct_product_cases::product.drift.sections decide the command-line
    section-cap rule; the The command line section-name provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-290
  unit: 0
  text: The snippet of that section shall come from the region `command-line-read` of `example/docs/command_line.cpp`,
    and the example
  reason: SG-HARN-EXECUTION-551.1 keeps the example-page registration rule. Case
    example_drift_fixtures::drift.names_file_region_lines plants a one-character drift in a page block and checks
    the output names the owning example file, block slug, line, and region difference. The source clause's
    command-line-read region and example/docs/command_line.cpp path are section-specific provenance.
  ruling: SG-HARN-EXECUTION-551.1 and case example_drift_fixtures::drift.names_file_region_lines decide
    the example-page registration rule; the command-line-read region and example/docs/command_line.cpp
    path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-302
  unit: 0
  text: One test file, `test/source/harness_cli_table_test.cpp`, shall check that every option name and
    every option value in the table is unique, and that the values 256 to 259 keep their options.
  reason: SG-HARN-EXECUTION-302 keeps the uniqueness-test rule. Case rdct_product_cases::product.cli.table_unique
    runs the table test and checks exit status 0 with the uniqueness, base-values, and value-blocks PASS lines. The
    source clause's test/source/harness_cli_table_test.cpp path is test-location provenance.
  ruling: SG-HARN-EXECUTION-302 and case rdct_product_cases::product.cli.table_unique decide the uniqueness-test
    rule; the test/source/harness_cli_table_test.cpp path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-305
  unit: 0
  text: The closing postcondition of the entry point and the exit status table of `contracts/cli.md` shall
    carry the statuses the harness execution answers (PC-1).
  reason: SG-HARN-EXECUTION-305 keeps the CLI-exit-status rule. Case
    rdct_product_cases::product.contracts.cli_statuses reads the CLI contract exit-status table and checks statuses
    0, 1, and 2 with normal and bad runs. The source clause's contracts/cli.md path is contract-location provenance.
  ruling: SG-HARN-EXECUTION-305 and case rdct_product_cases::product.contracts.cli_statuses decide the
    CLI-exit-status rule; the contracts/cli.md path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-311
  unit: 0
  text: When a sample budget stands set and a calibration figure prices the stage, the planner shall derive
    the stage's repeat count as the largest count that measures each event of the stage within the budget,
    never below one and at most the repeats the stage's own rule gives (one at stage 1 of a two-stage
    plan, `--hunt-repeats` elsewhere), and
  reason: SG-HARN-EXECUTION-311 keeps the sample-derived-repeat rule. Case
    harness_hunt_plan_test::plan.sample_derived checks the derived repeat count over six sample budgets, floored at
    one and capped at the stage rule. The source clause's --hunt-repeats option spelling and two-stage-plan literal
    are option and plan-shape provenance.
  ruling: SG-HARN-EXECUTION-311 and case harness_hunt_plan_test::plan.sample_derived decide the sample-derived-repeat
    rule; the --hunt-repeats option and two-stage-plan provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-323
  unit: 1
  text: the writer shall use the simdjson builder and the reader the error-code form, with a test per
    refusal code (hard rule 7).
  reason: SG-HARN-EXECUTION-307 keeps the JSON-writer rule. Case
    rdct_product_cases::product.reporting.writer_vendored checks the report writer names the vendored simdjson and
    the json.run_object and json.loader_error PASS lines from the JSON tests. The source clause's hard rule 7
    citation is process provenance.
  ruling: SG-HARN-EXECUTION-307 and case rdct_product_cases::product.reporting.writer_vendored decide
    the JSON-writer rule; the hard rule 7 citation provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-326
  unit: 0
  text: The README `Hunter mode` section shall grow within `SECTION_LINE_CAP` (25)
  reason: SG-HARN-EXECUTION-169 keeps the Hunter mode section-cap rule, and case
    rdct_product_cases::product.drift.sections checks the section line cap is 25 and the page line cap is 1004 with
    the two noise titles. The source clause's Hunter mode section name is section-title provenance.
  ruling: SG-HARN-EXECUTION-169 and case rdct_product_cases::product.drift.sections decide the Hunter
    mode section-cap rule; the Hunter mode section-name provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-335
  unit: 1
  text: the grammar row and the error-table row of `precheck=` in `contracts/cli-options.md` shall gain
    the word in the same commit as the parser
  reason: SG-HARN-EXECUTION-335 keeps the serial-word rule. Case harness_jitter_cli_test::jitter.serial_word checks
    the serial word stands accepted beside the precheck number and a misspelled or mixed token prints one refusal
    line. The source clause's contracts/cli-options.md path is document-location provenance.
  ruling: SG-HARN-EXECUTION-335 and case harness_jitter_cli_test::jitter.serial_word decide the serial-word
    rule; the contracts/cli-options.md path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-339
  unit: 1
  text: the pre-check record's keys shall join `docs/schema/report-v1.json`
  reason: SG-HARN-EXECUTION-357 keeps the precheck-round-trip rule. Case
    harness_json_load_test::json.precheck_round_trip writes a pre-check record and checks it reads back field by
    field. The source clause's docs/schema/report-v1.json path is schema-file provenance.
  ruling: SG-HARN-EXECUTION-357 and case harness_json_load_test::json.precheck_round_trip decide the precheck-round-trip
    rule; the docs/schema/report-v1.json path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-343
  unit: 0
  text: The window shall measure each planned cpu and each probe candidate, the cpus the `idle` preset
    would take, one per L3 group the plans touch, with the standing probe loop, the standing threshold
    and the standing gap buffer.
  reason: SG-HARN-EXECUTION-343 keeps the measured-set rule. Case harness_precheck_test::precheck.measured_set
    checks the planned cpus and probe candidates one per touched L3 group with skipped groups carried. The source
    clause's idle preset name is candidate-resolution provenance.
  ruling: SG-HARN-EXECUTION-343 and case harness_precheck_test::precheck.measured_set decide the measured-set
    rule; the idle preset-name provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-358
  unit: 0
  text: The `sg::NoiseWarning` disclosure shall stand beside the pre-check block
  reason: SG-HARN-EXECUTION-357 keeps the precheck-disclosure rule. Case
    harness_json_load_test::json.precheck_round_trip writes a pre-check record and checks every figure reads back
    field by field. The source clause's sg::NoiseWarning type spelling is warning-record provenance.
  ruling: SG-HARN-EXECUTION-357 and case harness_json_load_test::json.precheck_round_trip decide the precheck-disclosure
    rule; the sg::NoiseWarning type-spelling provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-359
  unit: 0
  text: The root `README.md` shall gain a pre-check section of at most 25 lines
  reason: SG-HARN-EXECUTION-169 keeps the root README pre-check section-cap rule, and case
    rdct_product_cases::product.drift.sections checks the section line cap is 25 and the page line cap is 1004 with
    the two noise titles. The source clause's README.md page path is page-location provenance.
  ruling: SG-HARN-EXECUTION-169 and case rdct_product_cases::product.drift.sections decide the root README
    pre-check section-cap rule; the README.md page-path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-359
  unit: 2
  text: one runnable example under `example/docs/` shall ship with its `.expected` file
  reason: SG-HARN-EXECUTION-551 keeps the example-program rule. Case
    foundation_docs::mainpage.example_program_source reads example/first_benchmark.cpp, its expected file, the
    example build file, and the root page anchors. The source clause's example/docs directory path is
    directory-location provenance.
  ruling: SG-HARN-EXECUTION-551 and case foundation_docs::mainpage.example_program_source decide the example-program
    rule; the example/docs directory-path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-364
  unit: 3
  text: When `--hunt-baseline=<file>` stands set beside a hunt, the run shall compute the delta as `100
    x (contender - baseline) / baseline`, a signed percent of the matched event's median rate (D-4, D-6).
  reason: SG-HARN-EXECUTION-364 keeps the baseline-delta rule. Case harness_hunt_cli_test::cli.hunt_baseline_delta
    runs baseline-rules-run-path and checks the baseline loads, the entries and addresses match, and the matched
    deltas read +100 and -50. The source clause's delta formula spelling with its factor 100 is
    arithmetic-definition provenance.
  ruling: SG-HARN-EXECUTION-364 and case harness_hunt_cli_test::cli.hunt_baseline_delta decide the baseline-delta
    rule; the delta formula and factor-100 provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-376
  unit: 0
  text: 'The per-entry hunt object shall carry, per entry of `hunt.entries`, the rank fields the run computed:
    the sensitivity correlation, the sensitivity slope and the delta, null for a figure the run did not
    measure'
  reason: SG-HARN-EXECUTION-376 keeps the per-entry rank-fields rule. Case
    harness_hunt_cli_test::cli.hunt_rank_fields checks the stamped hunt lines carry measured correlation and slope
    cells with delta=n/a and the JSON per-entry objects carry rank, correlation, slope, and null delta. The source
    clause's hunt.entries field path is JSON-structure provenance.
  ruling: SG-HARN-EXECUTION-376 and case harness_hunt_cli_test::cli.hunt_rank_fields decide the per-entry
    rank-fields rule; the hunt.entries field-path provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-382
  unit: 0
  text: The sensitivity computation, the delta computation, the matching and its disclosures, the sort
    keys, the refusals, the rules round trip and the JSON round trip shall stand tested on the scripted
    seam (`FakeProvider`, R-5), each requirement of (A) to (E) carrying at least one test.
  reason: SG-HARN-EXECUTION-382 keeps the scripted-seam test rule. Case
    rdct_product_cases::product.reporting.sensitivity runs the comparison and JSON report tests and the hunt
    stamp-pass-run-path scenario over its correlation and slope figures. The source clause's FakeProvider type name
    is scripted-provider provenance.
  ruling: SG-HARN-EXECUTION-382 and case rdct_product_cases::product.reporting.sensitivity decide the
    scripted-seam test rule; the FakeProvider type-name provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-371
  unit: 0
  text: 'The option table shall gain exactly two rows: `--hunt-emit-rules=<file>` at value `281` and `--hunt-baseline=<file>`
    at value `282`, both named constants, long spelling only'
  reason: SG-HARN-EXECUTION-371 keeps the option-table row rule. Case harness_cli_table_test::table.hunt_names checks the option table carries rows named hunt-emit-rules and hunt-baseline at their reserved constants. The source clause's <file> argument placeholder spelling is argument-shape provenance. The case asserts no row property from that provenance.
  ruling: SG-HARN-EXECUTION-371 and case harness_cli_table_test::table.hunt_names decide the option-table row rule; the <file> argument-placeholder provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-396
  unit: 0
  text: Every node below level 1 shall keep the vendor's own name behind a vendor prefix in the form `topdown.<vendor>.<table
    name>`.
  reason: SG-HARN-EXECUTION-396 keeps the vendor-name rule. Case counters_topdown_select_test::topdown.amd_names checks both AMD tables answer eight level-two nodes with each table's vendor spelling behind the topdown prefix. The source clause's topdown.<vendor>.<table name> placeholder form is naming-notation provenance. The case asserts no string from that provenance.
  ruling: SG-HARN-EXECUTION-396 and case counters_topdown_select_test::topdown.amd_names decide the vendor-name rule; the topdown.<vendor>.<table name> placeholder form adds no requirement.
- master_id: SG-HARN-EXECUTION-442
  unit: 0
  text: 'The example set shall carry one memory-bound benchmark whose working set exceeds the last-level
    cache of the acceptance host, because the acceptance run needs a memory-bound case and the shipped examples
    hold none: the largest working set today is 64 KiB (`example/docs/throughput.cpp:25`) against a 19.3
    MiB last-level cache.'
  reason: SG-HARN-EXECUTION-442 keeps the memory-bound benchmark rule. Case rdct_product_cases::product.example.memory_bound reads example/memory_walk.cpp, checks the working set exceeds the last-level cache, runs bmMemoryWalk, and detects a planted small set. The source clause's shipped-example figures of 64 KiB, throughput.cpp line 25, and a 19.3 MiB last-level cache are repository-measurement provenance.
  ruling: SG-HARN-EXECUTION-442 and case rdct_product_cases::product.example.memory_bound decide the memory-bound benchmark rule; the shipped-example baseline figures add no requirement.
- master_id: SG-HARN-EXECUTION-474
  unit: 1
  text: Coverage shall stay 21.
  reason: SG-HARN-COMPARISON-011.1 keeps the branch-shortfall allowance rule. Case rdct_store_gate::coverage_branch_allowance checks a trace with 21 missing branches passes and a trace with 22 missing branches fails. The source clause's coverage-stays-21 phrase is the allowance fact. A separate coverage requirement stands outside that source detail.
  ruling: SG-HARN-COMPARISON-011.1 and case rdct_store_gate::coverage_branch_allowance decide the 21-row branch allowance; the coverage-stays-21 clause adds no requirement.
- master_id: SG-HARN-EXECUTION-484
  unit: 0
  text: 'The internal seam shall stay internal: no public header may name `FastContext`, and the change'
  reason: SG-HARN-COMPARISON-028 keeps the internal-seam rule. Case rdct_product_cases::product.seam.internal checks the public header diff against origin/master is empty, the harness archive exports no seam symbol, and the detector reports a planted WaitEntryProofObserver header. The source clause's FastContext type name is seam-type provenance.
  ruling: SG-HARN-COMPARISON-028 and case rdct_product_cases::product.seam.internal decide the internal-seam rule; the FastContext type-name provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-456
  unit: 0
  text: The series buffer shall stand pre-sized from the standing `gaps=<n>` key, 65,536 entries by default,
    in the range 1 to 16,777,216.
  reason: "SG-HARN-EXECUTION-456 keeps the series-buffer rule. Case harness_jitter_probe_test::jitter.buffer_pre_size checks the series buffer pre-sizes to the default gap count with 16-byte records and the stop flag false. The source clause's gaps=<n> key placeholder spelling is grammar notation provenance. Case harness_jitter_probe_test::jitter.buffer_pre_size rests the rule on its own fixtures."
  ruling: SG-HARN-EXECUTION-456 and case harness_jitter_probe_test::jitter.buffer_pre_size decide the series-buffer rule; the gaps=<n> placeholder notation adds no requirement.
- master_id: SG-HARN-EXECUTION-616
  unit: 0
  text: No row shall name a machine other than the host that carried the measurement (G-24).
  reason: SG-HARN-EXECUTION-640 keeps the measurement-provenance rule. Case rdct_migrated_cases::migrated.measurement.provenance accepts a figure with a head, tree name, and host facts and refuses a copy without the host facts. The source clause's G-24 decision provenance adds no requirement.
  ruling: SG-HARN-EXECUTION-640 and case rdct_migrated_cases::migrated.measurement.provenance decide the host-fact rule; the G-24 provenance adds no requirement.
- master_id: SG-HARN-EXECUTION-502
  unit: 1
  text: 'One comparison test shall plant a pair fault into a document of schema major 1, so the line it
    quotes names the pair''s own fault: the standing fixture `test/data/gate_schema_20.json` names schema
    major 2, and the version gate refuses it ahead of the entry read (`source/harness/json_load.cpp:3129-3135`,
    `test/source/harness_compare_cli_test.cpp:875-884`).'
  reason: SG-HARN-EXECUTION-502 keeps the pair-fault rule. Case harness_compare_cli_test::compare_cli.pair_fault writes a schema major-1 document with a pair fault and checks one quoted line naming the method and pass count. The source clause's standing fixture path test/data/gate_schema_20.json and the json_load.cpp and compare-cli-test line citations are fixture and implementation provenance.
  ruling: SG-HARN-EXECUTION-502 and case harness_compare_cli_test::compare_cli.pair_fault decide the pair-fault rule; the fixture path and line citations add no requirement.
- master_id: SG-HARN-EXECUTION-533
  unit: 1
  text: The read form of `hwlat_detector/mode` lists the three words and marks the active one inside brackets
    (`kernel/trace/trace_hwlat.c:629-632`, `:642`), and the write handler compares one stripped word (`:692`,
    `:694`, `:706-711`), so the value the run saves
  reason: SG-HARN-EXECUTION-533 keeps the detector-mode rule. Cases harness_hwlat_tracer_test::tracer.setup_reads and tracer.setup_writes read the six standing values, save the bracket-stripped mode word, and write the seven files with per-cpu. The source clause's kernel/trace/trace_hwlat.c line citations 629-632, 642, 692, 694, and 706-711 are kernel-source provenance.
  ruling: SG-HARN-EXECUTION-533 and cases harness_hwlat_tracer_test::tracer.setup_reads and tracer.setup_writes decide the detector-mode rule; the kernel line citations add no requirement.
- master_id: SG-HARN-TOPOLOGY-072
  unit: 0
  text: Every machine layout a test exercises shall stand built on the standing synthetic seam or the
    installed-layout seam (`internal.hpp:790`, `:820-823`)
  reason: "SG-HARN-TOPOLOGY-072 keeps the machine-layout seam rule. Case harness_group_run_test::topology.group_synthetic installs the synthetic layout seam and checks the scripted group scenarios pass. The source clause's internal.hpp line citations 790 and 820-823 are implementation provenance. Case harness_group_run_test::topology.group_synthetic asserts no value from those provenance citations."
  ruling: SG-HARN-TOPOLOGY-072 and case harness_group_run_test::topology.group_synthetic decide the machine-layout seam rule; the internal.hpp line citations add no requirement.
- master_id: SG-HARN-EXECUTION-461
  unit: 0
  text: 'The console shall print the new figures in the standing jitter block, in the standing field-per-line
    shape with one column per probe cpu in the standing cpu order, each field printing once: `method`, `workCount`,
    `targetNs` and `calibrationSpanNs`, then the 16 figures of the requirement, then `period1Ns` through
    `period5Ns` and `period1Power` through `period5Power`, 30 new lines.'
  reason: SG-HARN-EXECUTION-461.1 keeps the console-series rule. Case harness_jitter_window_test::jitter.series_console checks the thirty named series lines print once in order with one column per cpu and the calibration lines before the window. The source clause's exact field list and thirty-line count are restated by that case and add no separate requirement.
  ruling: SG-HARN-EXECUTION-461.1 and case harness_jitter_window_test::jitter.series_console decide the console series-figure rule; the field-list restatement adds no requirement.
- master_id: SG-HUNT-CORE-213
  unit: 0
  text: 'Two lines of a process shall stay behind the option the user named: the `topdown: core-wide coverage=`
    line (`source/harness/cli.cpp:1584-1593`) and any pass disclosure of the companion''s own collection.'
  reason: SG-HUNT-CORE-213 keeps the silent-lines rule. Case harness_hunt_cli_test::cli.no_coverage_line checks a hunter run prints no topdown core-wide coverage line and no companion pass disclosure. The source clause's source/harness/cli.cpp line citations 1584-1593 are implementation provenance.
  ruling: SG-HUNT-CORE-213 and case harness_hunt_cli_test::cli.no_coverage_line decide the silent-lines rule; the cli.cpp line citations add no requirement.
- master_id: SG-HUNT-CORE-213
  unit: 2
  text: The guard of `printTopdownRefusal` (`source/harness/cli.cpp:303`) shall widen to that bit, and the
    coverage line at `:1584`
  reason: SG-HUNT-CORE-213 keeps the guard rule. Case harness_hunt_cli_test::cli.no_coverage_line checks the hunter run prints neither core-wide coverage nor companion pass disclosure. The source clause's printTopdownRefusal function name and source/harness/cli.cpp lines 303 and 1584 are implementation provenance.
  ruling: SG-HUNT-CORE-213 and case harness_hunt_cli_test::cli.no_coverage_line decide the guard rule; the function name and cli.cpp line citations add no requirement.
- master_id: SG-HUNT-CORE-215
  unit: 2
  text: not inside `printSensitivityCells`, whose post condition names exactly one correlation, slope
    and delta cell (`source/harness/report.cpp:1179-1182`).
  reason: SG-HUNT-CORE-215 keeps the area-cell position rule. Case harness_hunt_report_test::report.area_cell_position checks a ranked row prints its area cell after the delta cell and before the closing flag or mark. The source clause's printSensitivityCells function name and source/harness/report.cpp line citation 1179-1182 are implementation provenance.
  ruling: SG-HUNT-CORE-215 and case harness_hunt_report_test::report.area_cell_position decide the area-cell position rule; the function name and report.cpp line citation add no requirement.
- master_id: SG-HARN-REPORTING-201
  unit: 0
  text: The probe-loop test shall write its own file-local replaceable `operator new`/`operator delete`
    counting hooks, in the pattern of the harness tests (`test/source/harness_capture_test.cpp:33-44`),
    and
  reason: "SG-HARN-REPORTING-201 keeps the allocation-hooks rule. Case rdct_product_cases::product.test.local_alloc_hooks checks the probe loop source declares replaceable operator new and operator delete hooks, runs the no-allocation case, and detects removed hooks. The source clause's harness_capture_test.cpp line citation 33-44 is pattern provenance. Case rdct_product_cases::product.test.local_alloc_hooks rests the rule on its own fixtures."
  ruling: SG-HARN-REPORTING-201 and case rdct_product_cases::product.test.local_alloc_hooks decide the allocation-hooks rule; the pattern-file line citation adds no requirement.
- master_id: SG-HARN-TOPOLOGY-060
  unit: 2
  text: no round reads a clock or carries a timeout, and a stranded arrival stands a contract violation
    (`runner.cpp:2062-2065`, `execution_context.cpp:821-900`).
  reason: "SG-HARN-TOPOLOGY-060 keeps the group-round rule. Case harness_group_run_test::topology.group_round_rules runs the scripted group scenarios and the stranded-member child ledger. The source clause's runner.cpp and execution_context.cpp line citations 2062-2065 and 821-900 are implementation provenance. Case harness_group_run_test::topology.group_round_rules asserts no value from those provenance citations."
  ruling: SG-HARN-TOPOLOGY-060 and case harness_group_run_test::topology.group_round_rules decide the group-round rule; the runner.cpp and execution_context.cpp line citations add no requirement.
- master_id: SG-HARN-TOPOLOGY-047
  unit: 3
  text: standing in the table `options.cpp:470-714` with the standing row record
  reason: "SG-HARN-TOPOLOGY-047 keeps the group-layout option rule. Case harness_group_cli_test::topology.group_option checks the help and option table list `--group-layout` with a file path and no environment source. The source clause's options.cpp line citation 470-714 is implementation provenance. Case harness_group_cli_test::topology.group_option rests the rule on its own fixtures."
  ruling: SG-HARN-TOPOLOGY-047 and case harness_group_cli_test::topology.group_option decide the group-layout option rule; the options.cpp line citation adds no requirement.
- master_id: SG-HARN-TOPOLOGY-064
  unit: 1
  text: A grouped run's console line for one context shall keep the standing segments in the standing
    order (`report.cpp:168-191`).
  reason: "SG-HARN-TOPOLOGY-064 keeps the console-segment rule. Case harness_group_report_test::topology.group_segment checks a grouped context console line ends with the group name after the standing segments. The source clause's report.cpp line citation 168-191 is implementation provenance. Case harness_group_report_test::topology.group_segment rests the rule on its own fixtures."
  ruling: SG-HARN-TOPOLOGY-064 and case harness_group_report_test::topology.group_segment decide the console-segment rule; the report.cpp line citation adds no requirement.
- master_id: SG-HUNT-CORE-001
  unit: 0
  text: '`sg::hunt::EventCatalog` shall build its event list from the `sg::counters` catalog (`System::object(path)`
    then `Object::counters()`), from user lists given as `--hunt=<list>|all|none|@<file>` entries, and
    from globs over catalog addresses.'
  reason: "SG-HUNT-CORE-001 keeps the EventCatalog selection rule. Case harness_hunt_cli_test::cli.selection_forms expands comma, newline, glob, and file selection forms passed through the `--hunt` option to the scripted addresses. The source clause's EventCatalog type and System::object and Object::counters implementation names are implementation provenance, and the `--hunt` option spelling is CLI-surface provenance. Case harness_hunt_cli_test::cli.selection_forms asserts no value from those provenance citations."
  ruling: SG-HUNT-CORE-001 and case harness_hunt_cli_test::cli.selection_forms decide the EventCatalog selection rule; the implementation type and method names and the `--hunt` option spelling add no requirement.
- master_id: SG-HUNT-CORE-211
  unit: 5
  text: A unit shall plant the identity and the table on either path in process through `RunOptions::topdownIdentity`
    and `RunOptions::topdownTable` (`source/harness/detail/internal.hpp:759` and `:775`)
  reason: SG-HUNT-CORE-211 keeps the one-identity-and-table rule. Case harness_hunt_topdown_test::topdown.asks_level_only checks the area and companion asks share one identity and one table read and differ only in level. The source clause's RunOptions field spelling and source/harness/detail/internal.hpp line citations 759 and 775 are implementation provenance.
  ruling: SG-HUNT-CORE-211 and case harness_hunt_topdown_test::topdown.asks_level_only decide the one-identity-and-table rule; the RunOptions field spelling and internal.hpp line citations add no requirement.
- master_id: SG-HARN-TOPOLOGY-030
  unit: 0
  text: '`PlacementSlot`, `kNoPin`, `ContextPolicy`, `PlacementResult`, `PlacementFn`, `setPlacementFunction`,
    and `detail::placementRecordOf` shall keep their signatures (D-1).'
  reason: SG-HARN-TOPOLOGY-030 keeps the placement-signature rule. Case rdct_product_cases::product.placement.signatures compiles a consumer naming PlacementSlot, ContextPolicy, PlacementResult, PlacementFn, setPlacementFunction, and detail::placementRecordOf and rejects a changed one-argument place signature. The source clause's kNoPin constant name is API-name provenance. The case asserts no signature from that provenance.
  ruling: SG-HARN-TOPOLOGY-030 and case rdct_product_cases::product.placement.signatures decide the placement-signature rule; the kNoPin constant name adds no requirement.
- master_id: SG-HARN-TOPOLOGY-042
  unit: 2
  text: 'Where the machine read states no such unit, the plan carries `kNoGroup` (`source/harness/detail/internal.hpp:51-52`),
    and the preset shall name no partition: the run keeps the ungrouped shape of the requirement.'
  reason: SG-HARN-TOPOLOGY-042 keeps the ungrouped-plan rule. Case harness_group_partition_test::groups.node_plan checks a read with no memory unit answers a node plan with empty cpu and node and zero places. The source clause's kNoGroup sentinel name and source/harness/detail/internal.hpp lines 51-52, with numbers 51 and 52, are implementation provenance.
  ruling: SG-HARN-TOPOLOGY-042 and case harness_group_partition_test::groups.node_plan decide the ungrouped-plan rule; the kNoGroup sentinel name and source/harness/detail/internal.hpp lines 51 and 52, with numbers 51 and 52, add no requirement.
- master_id: SG-HUNT-BUDGETS-031
  unit: 0
  text: At the end of `test/CMakeLists.txt` and `example/CMakeLists.txt` the registration shall read the
    directory's `TESTS` property and set `TIMEOUT 300` on every entry that holds no `TIMEOUT`
  reason: SG-HUNT-BUDGETS-324 keeps the timeout-fill rule. Case rdct_migrated_cases::migrated.hunt.timeout_fill checks an entry with no declared timeout receives 300 and a registration applying no value exits 1 naming the entry. The source clause's file locations test/CMakeLists.txt and example/CMakeLists.txt are implementation provenance.
  ruling: SG-HUNT-BUDGETS-324 and case rdct_migrated_cases::migrated.hunt.timeout_fill decide the timeout-fill rule; the test/CMakeLists.txt and example/CMakeLists.txt file locations add no requirement.
- master_id: SG-HUNT-BUDGETS-061
  unit: 0
  text: '`python3 tools/prose/prose_gate.py --base origin/master` shall pass before each push.'
  reason: SG-HARN-EXECUTION-664 keeps the prose push-gate rule. Case rdct_migrated_cases::migrated.prose.push_gate accepts a commit that passes the prose rules and refuses a wrong-form title with exit 1 naming the title rule. The source clause's invocation python3 tools/prose/prose_gate.py --base origin/master, its --base option, the tools/prose/prose_gate.py file path, and the origin/master base reference are invocation provenance.
  ruling: SG-HARN-EXECUTION-664 and case rdct_migrated_cases::migrated.prose.push_gate decide the prose push-gate rule; the python3 tools/prose/prose_gate.py --base origin/master invocation, its --base option, the tools/prose/prose_gate.py file path, and the origin/master base reference add no requirement.
- master_id: SG-HUNT-CORE-211
  unit: 3
  text: The header of the block prints `passes=` from the collection that ran (`source/harness/report.cpp:365-368`),
    so the companion shall carry the pass count of its own pass, one on every host, and the entry figure
    of `include/speedgun-ng/benchmark.hpp:936`
  reason: SG-HUNT-CORE-211.2 keeps the companion pass-count rule. Case harness_hunt_report_test::report.one_topdown_block checks the block header carries the companion pass count passes=3; the run count 14 stands apart from the companion count. The source clause's source/harness/report.cpp lines 365-368 and include/speedgun-ng/benchmark.hpp line 936, and the numbers 365, 368, and 936, are implementation-source provenance.
  ruling: SG-HUNT-CORE-211.2 and case harness_hunt_report_test::report.one_topdown_block decide the companion pass-count rule; the source/harness/report.cpp lines 365 and 368 and include/speedgun-ng/benchmark.hpp line 936, with numbers 365, 368, and 936, add no requirement.
- master_id: SG-HUNT-CORE-211
  unit: 4
  text: The header of the block prints `passes=` from the collection that ran (`source/harness/report.cpp:365-368`),
    so the companion shall stand, the figure a `--topdown` run prints today.
  reason: SG-HUNT-CORE-211.2 keeps the companion-block rule. Case harness_hunt_report_test::report.one_topdown_block checks the block header prints the companion level, table, and passes=3. The source clause's source/harness/report.cpp lines 365-368 and the numbers 365 and 368 are implementation provenance, while the --topdown option spelling and its topdown word are CLI-surface provenance.
  ruling: SG-HUNT-CORE-211.2 and case harness_hunt_report_test::report.one_topdown_block decide the companion-block rule; the source/harness/report.cpp lines 365 and 368 and the --topdown option spelling (topdown) add no requirement.
- master_id: SG-HUNT-CORE-057
  unit: 0
  text: 'A pinned schema file under `docs/schema/` shall define the record: the key set, the normative
    key order carried as `x-order`, and the value kind of each key, the way `docs/schema/report-v1.json`
    stands.'
  reason: SG-HUNT-CORE-057 keeps the pinned-schema rule. Case harness_host_record_schema_test::schema.pinned checks the pinned host-record schema names the record key set, the normative x-order, and the value kind of every key. The source clause's docs/schema/ directory and docs/schema/report-v1.json file path are path provenance.
  ruling: SG-HUNT-CORE-057 and case harness_host_record_schema_test::schema.pinned decide the pinned-schema rule; the docs/schema/ directory and docs/schema/report-v1.json file path add no requirement.
- master_id: SG-HARN-GRAPH-011
  unit: 0
  text: The graph shall be parsed once, before the first context starts, the reading of the one layout
    read at the requirement the requirement (`spec.md:477-479`).
  reason: "SG-HARN-GRAPH-011 keeps the graph-parse rule. Case harness_graph_model_test::graph.read_once checks the graph slot answers the one graph the entry point read before the first context. The source clause's spec.md lines 477-479, with numbers 477 and 479, are requirement-document provenance. Case harness_graph_model_test::graph.read_once asserts no value from those provenance citations."
  ruling: SG-HARN-GRAPH-011 and case harness_graph_model_test::graph.read_once decide the graph-parse rule; the spec.md lines 477 and 479, with numbers 477 and 479, add no requirement.
- master_id: SG-HUNT-BUDGETS-038
  unit: 0
  text: The `docs` job shall add `static-analysis` to its `needs` at `ci.yml:759`.
  reason: "SG-HUNT-BUDGETS-329 keeps the docs-needs rule. Case rdct_migrated_cases::migrated.hunt.docs_needs checks a docs job whose needs list names static-analysis reports no finding and a docs job without it exits 1 naming the missing job. The source clause's ci.yml line 759, with number 759, is workflow-file provenance. Case rdct_migrated_cases::migrated.hunt.docs_needs rests the rule on its own fixtures."
  ruling: SG-HUNT-BUDGETS-329 and case rdct_migrated_cases::migrated.hunt.docs_needs decide the docs-needs rule; the ci.yml line 759, with number 759, adds no requirement.
- master_id: SG-HARN-TOPOLOGY-021
  unit: 1
  text: The placement field shall render the pair as `cpu@group`, for example `24@0`, and `NO_PIN`
  reason: SG-HARN-TOPOLOGY-021 keeps the placement-field rule, and case harness_placement_report_test::topology.disclosure checks context disclosures print the planned cpu@group pairs and keep NO_PIN unchanged. The source clause's illustrative example 24@0, with numbers 24 and 0, is example provenance. The case asserts no pair values from that provenance.
  ruling: "SG-HARN-TOPOLOGY-021 and case harness_placement_report_test::topology.disclosure decide the placement-field rule for unit 1; the example 24@0, with numbers 24 and 0, adds no requirement."
- master_id: SG-HARN-EXECUTION-463
  unit: 3
  text: The table `kJitterFields` of `source/harness/compare.cpp:241-292` shall grow from 16 to 32 entries,
    the 16 names `sampleCount`, `minValue`, `medianValue`, `meanValue`, `p90Value`, `p99Value`, `p999Value`,
    `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs`, `droppedSamples`, `unitTimeNs`, `quantumNs`,
    `resampleStepNs` and `spectrumPoints`, and the fault text
  reason: SG-HARN-EXECUTION-463.1 keeps the sixteen-name field-table rule. Case harness_jitter_window_test::jitter.series_fields resolves the sixteen names sampleCount, minValue, medianValue, meanValue, p90Value, p99Value, p999Value, p9999Value, maxValue, noisePercent, seriesRuntimeNs, droppedSamples, unitTimeNs, quantumNs, resampleStepNs, and spectrumPoints under the four jitter heads and checks the fault text names the thirty-five-field table. The source clause's kJitterFields identifier, source/harness/compare.cpp lines 241-292 with numbers 241 and 292, and the 16-to-32 table growth counts with numbers 16 and 32 are implementation-history provenance.
  ruling: SG-HARN-EXECUTION-463.1 and case harness_jitter_window_test::jitter.series_fields decide the rule that sampleCount, minValue, medianValue, meanValue, p90Value, p99Value, p999Value, p9999Value, maxValue, noisePercent, seriesRuntimeNs, droppedSamples, unitTimeNs, quantumNs, resampleStepNs, and spectrumPoints resolve; the kJitterFields identifier, source/harness/compare.cpp lines 241 and 292 with numbers 241 and 292, and the 16-to-32 growth counts with numbers 16 and 32 add no requirement.
- master_id: SG-HARN-REPORTING-174
  unit: 0
  text: 'The library shall expose the same capability: a suite-level call that runs the probe for the suite''s
    run, and a `BenchmarkHandle::jitterProbe(...)` fluent form beside the handle''s existing setters (`include/speedgun-ng/benchmark.hpp:1620`
    and below), both taking `JitterProbeOptions` (the requirement).'
  reason: SG-HARN-REPORTING-174 keeps the jitter-probe API rule. Case harness_jitter_cli_test::jitter.family_folds checks a handle calling jitterProbe with one cpu and a 65000 ns threshold names that cpu in its family's entries, run-level record, and console block. The source clause's include/speedgun-ng/benchmark.hpp line 1620, with number 1620, is header-location provenance.
  ruling: SG-HARN-REPORTING-174 and case harness_jitter_cli_test::jitter.family_folds decide the jitter-probe API rule; the include/speedgun-ng/benchmark.hpp line 1620, with number 1620, adds no requirement.
- master_id: SG-HUNT-CORE-209
  unit: 0
  text: The emitted lines shall be a function of `rank`, `address` and `delta` alone, so an area that stands
    or falls cannot move one byte of `--hunt-emit-set` or `--hunt-emit-rules`.
  reason: "SG-HUNT-CORE-209 keeps the area-invariance rule. Case harness_hunt_rank_test::rank.emit_area_invariant checks toCounterSet and toCompareRules emitted lines stand byte for byte under an area on every row. The source clause's `--hunt-emit-set` and `--hunt-emit-rules` options, with their hunt emit set and hunt emit rules spelling, are CLI-surface provenance. Case harness_hunt_rank_test::rank.emit_area_invariant asserts no value from those provenance citations."
  ruling: SG-HUNT-CORE-209 and case harness_hunt_rank_test::rank.emit_area_invariant decide the area-invariance rule; the `--hunt-emit-set` and `--hunt-emit-rules` options, with their hunt emit set and hunt emit rules spelling, add no requirement.
- master_id: SG-VND-HDRHISTOGRAM-018
  unit: 0
  text: The installed `speedgun-ngConfig.cmake` and `speedgun-ngTargets.cmake` shall contain zero references
    to any HdrHistogram_c target, path, or discovery call
  reason: "SG-VND-HDRHISTOGRAM-018 keeps the vendored-export rule. Case vendored_cases::vendored.hdrhistogram.export_clean checks the installed CMake config and target texts name no HdrHistogram_c archive and the installed library link interface carries no HdrHistogram_c entry. The source clause's installed filenames speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) are install-artifact naming provenance for the HdrHistogram_c export. Case vendored_cases::vendored.hdrhistogram.export_clean asserts no value from those provenance citations."
  ruling: "SG-VND-HDRHISTOGRAM-018 and case vendored_cases::vendored.hdrhistogram.export_clean decide the HdrHistogram_c vendored-export rule; the speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) filenames add no requirement for the HdrHistogram_c export."
- master_id: SG-VND-HWLOC-023
  unit: 0
  text: The installed `speedgun-ngConfig.cmake` and `speedgun-ngTargets.cmake` shall contain zero references
    to any hwloc target, path, or discovery call
  reason: "SG-VND-HWLOC-023 keeps the vendored-export rule. Case vendored_cases::vendored.hwloc.export_clean checks the installed CMake config and target texts name no hwloc archive and the installed library link interface carries no hwloc entry. The source clause's installed filenames speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) are install-artifact naming provenance for the hwloc export. Case vendored_cases::vendored.hwloc.export_clean asserts no value from those provenance citations."
  ruling: "SG-VND-HWLOC-023 and case vendored_cases::vendored.hwloc.export_clean decide the hwloc vendored-export rule; the speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) filenames add no requirement for the hwloc export."
- master_id: SG-VND-QUILL-022
  unit: 0
  text: The installed `speedgun-ngConfig.cmake` and `speedgun-ngTargets.cmake` shall contain zero references
    to any quill target, path, or discovery call
  reason: "SG-VND-QUILL-022 keeps the vendored-export rule. Case vendored_cases::vendored.quill.export_clean checks the installed CMake config and target texts name no quill archive and the installed library link interface carries no quill entry. The source clause's installed filenames speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) are install-artifact naming provenance for the quill export. Case vendored_cases::vendored.quill.export_clean asserts no value from those provenance citations."
  ruling: "SG-VND-QUILL-022 and case vendored_cases::vendored.quill.export_clean decide the quill vendored-export rule; the speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) filenames add no requirement for the quill export."
- master_id: SG-VND-SIMDJSON-015
  unit: 0
  text: The installed `speedgun-ngConfig.cmake` and `speedgun-ngTargets.cmake` shall contain zero references
    to any simdjson target, path, or discovery call
  reason: "SG-VND-SIMDJSON-015 keeps the vendored-export rule. Case vendored_cases::vendored.simdjson.export_clean checks the installed CMake config and target texts name no simdjson archive and the installed library link interface carries no simdjson entry. The source clause's installed filenames speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) are install-artifact naming provenance for the simdjson export. Case vendored_cases::vendored.simdjson.export_clean asserts no value from those provenance citations."
  ruling: "SG-VND-SIMDJSON-015 and case vendored_cases::vendored.simdjson.export_clean decide the simdjson vendored-export rule; the speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) filenames add no requirement for the simdjson export."
- master_id: SG-VND-YAMLCPP-017
  unit: 0
  text: The installed `speedgun-ngConfig.cmake` and `speedgun-ngTargets.cmake` shall contain zero references
    to any yaml-cpp target, path, or discovery call
  reason: "SG-VND-YAMLCPP-017 keeps the vendored-export rule. Case vendored_cases::vendored.yaml_cpp.export_clean checks the installed CMake config and target texts name no yaml-cpp archive and the installed library link interface carries no yaml-cpp entry. The source clause's installed filenames speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) are install-artifact naming provenance for the yaml-cpp export. Case vendored_cases::vendored.yaml_cpp.export_clean asserts no value from those provenance citations."
  ruling: "SG-VND-YAMLCPP-017 and case vendored_cases::vendored.yaml_cpp.export_clean decide the yaml-cpp vendored-export rule; the speedgun-ngConfig.cmake (ngconfig.cmake) and speedgun-ngTargets.cmake (ngtargets.cmake) filenames add no requirement for the yaml-cpp export."
- master_id: SG-HARN-EXECUTION-448
  unit: 3
  text: The item shall carry `cpu`, the calibration keys `workCount`, `unitTimeNs`, `targetNs`, `quantumNs`
    and `calibrationSpanNs`, the 12 series figures `sampleCount`, `minValue`, `medianValue`, `meanValue`,
    `p90Value`, `p99Value`, `p999Value`, `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and
    `droppedSamples`, the spectrum keys `resampleStepNs` and `spectrumPoints`, and a nested closed `periods`
    array whose item carries `periodNs` and `powerRatio`.
  reason: SG-HARN-EXECUTION-462.1 keeps the series-item schema rule. Case harness_json_load_test::json.jitter_series_load reads a document with method FWQ and two closed series items and checks every series key and period reads back and the entry folds carry the same series. The source clause's twelve series figures and item keys workCount, unitTimeNs, targetNs, quantumNs, calibrationSpanNs, sampleCount, minValue, medianValue, meanValue, p90Value, p99Value, p999Value, p9999Value, maxValue, noisePercent, seriesRuntimeNs, droppedSamples, resampleStepNs, spectrumPoints, periodNs, and powerRatio are carried by that case, while the number 12 counts the twelve series figures and adds no separate requirement.
  ruling: SG-HARN-EXECUTION-462.1 and case harness_json_load_test::json.jitter_series_load decide the series-item schema rule for the twelve figures workCount, unitTimeNs, targetNs, quantumNs, calibrationSpanNs, sampleCount, minValue, medianValue, meanValue, p90Value, p99Value, p999Value, p9999Value, maxValue, noisePercent, seriesRuntimeNs, droppedSamples, resampleStepNs, spectrumPoints, periodNs, and powerRatio; the number 12 count adds no requirement.
- master_id: SG-HARN-REPORTING-188
  unit: 1
  text: '`gaps` shall join the values `chunks` and `none` the N3 option carries today (`source/harness/cli.cpp:309`,
    `:383`).'
  reason: SG-HARN-REPORTING-188 keeps the raw-gap option rule. Case harness_jitter_window_test::jitter.raw_gaps checks the --json-raw=gaps run writes the raw gap list records with stamp and gapNs. The source clause's source/harness/cli.cpp lines 309 and 383, with numbers 309 and 383, are implementation provenance.
  ruling: SG-HARN-REPORTING-188 and case harness_jitter_window_test::jitter.raw_gaps decide the raw-gap option rule; the source/harness/cli.cpp lines 309 and 383, with numbers 309 and 383, add no requirement.
- master_id: SG-HUNT-CORE-218
  unit: 2
  text: The call at `source/harness/report.cpp:765` shall stand suppressed for a hunter run, so one block
    prints per benchmark either way (D-9).
  reason: SG-HUNT-CORE-218 keeps the one-block rule. Case harness_hunt_report_test::report.one_topdown_block checks a hunter run prints exactly one topdown block opened after its hunt summary closes. The source clause's source/harness/report.cpp line 765, with number 765, is implementation provenance.
  ruling: SG-HUNT-CORE-218 and case harness_hunt_report_test::report.one_topdown_block decide the one-block rule; the source/harness/report.cpp line 765, with number 765, adds no requirement.
- master_id: SG-HUNT-CORE-191
  unit: 0
  text: The option-table contract of `contracts/cli.md` shall gain the `--os-noise` row
  reason: SG-HUNT-CORE-416 keeps the setting-table rule. Case rdct_migrated_cases::migrated.hunt.setting_table checks a contract table equal to the option set reports no finding and a table lacking one option exits 1 and prints that option; the --os-noise row with its os noise spelling is carried by that case. The source clause's contracts/cli.md file path is contract-location provenance.
  ruling: SG-HUNT-CORE-416 and case rdct_migrated_cases::migrated.hunt.setting_table decide the setting-table rule; the contracts/cli.md file path adds no requirement, while the --os-noise option spelling (os noise) is carried by the case.
- master_id: SG-VND-QUILL-017
  unit: 0
  text: Per the Clarifications (2026-09-30), the ingestion shall define every quill option at its upstream
    default inside its own build bracket before consuming the subtree, relying on the policy pin so that
    upstream's declarations cannot change those values.
  reason: "SG-VND-QUILL-017 keeps the quill-option-defaults rule. Case vendored_cases::vendored.quill.option_defaults checks every option declared in the vendored quill build file has a matching default assignment in the project bracket and the project cache holds no quill option entry. The source clause's Clarifications date 2026-09-30, with numbers 2026, 09, and 30, is decision-date provenance. Case vendored_cases::vendored.quill.option_defaults asserts no value from those provenance citations."
  ruling: SG-VND-QUILL-017 and case vendored_cases::vendored.quill.option_defaults decide the quill-option-defaults rule; the Clarifications date 2026-09-30, with numbers 2026, 09, and 30, adds no requirement.
- master_id: SG-HUNT-CORE-029
  unit: 0
  text: 'The hunter core component shall options: `--hunt[=<list>|all|none|@<file>|glob]`, `--hunt-repeats=`,
    `--hunt-norm=`, `--hunt-rank=`, `--hunt-top=`, `--hunt-noise=`, `--hunt-budget=`, `--hunt-seed=`.'
  reason: SG-HUNT-CORE-029 keeps the hunt-option rule. Case harness_cli_table_test::table.hunt_names checks the option table carries every hunt name with its reserved constant and no short option letter. The source clause's option spellings `--hunt[=<list>|all|none|@<file>|glob]` with its hunt list all none file glob alternatives, `--hunt-repeats` (hunt repeats), `--hunt-norm` (hunt norm), `--hunt-rank` (hunt rank), `--hunt-top` (hunt top), `--hunt-noise` (hunt noise), `--hunt-budget` (hunt budget), and `--hunt-seed` (hunt seed) are CLI-surface grammar provenance beyond the row names and constants that case asserts.
  ruling: SG-HUNT-CORE-029 and case harness_cli_table_test::table.hunt_names decide the hunt-option rule; the `--hunt[=<list>|all|none|@<file>|glob]` alternatives (hunt list all none file glob), `--hunt-repeats` (hunt repeats), `--hunt-norm` (hunt norm), `--hunt-rank` (hunt rank), `--hunt-top` (hunt top), `--hunt-noise` (hunt noise), `--hunt-budget` (hunt budget), and `--hunt-seed` (hunt seed) CLI-surface spellings add no requirement.
- master_id: SG-VND-HDRHISTOGRAM-002
  unit: 1
  text: recording submodule commit `da607da739fa6047df13e66a2af6b8bec7c2a498` (annotated tag `v1.3.2`
    on `https://github.com/madler/zlib`), the pinned provider of the logging component's zlib requirement
    (Fixed decision 6, the requirement).
  reason: SG-VND-HDRHISTOGRAM-002 keeps the zlib-submodule rule. Case vendored_cases::vendored.hdrhistogram.pin_zlib checks git ls-tree HEAD external/zlib names the pinned commit da607da739fa6047df13e66a2af6b8bec7c2a498. The source clause's tag v1.3.2 and repository URL https://github.com/madler/zlib, including the github.com/madler/zlib path, are upstream-release provenance.
  ruling: SG-VND-HDRHISTOGRAM-002 and case vendored_cases::vendored.hdrhistogram.pin_zlib decide the zlib-submodule rule; the v1.3.2 tag and https://github.com/madler/zlib (github.com/madler/zlib) repository provenance add no requirement.
- master_id: SG-HUNT-CORE-024
  unit: 0
  text: '`docs/schema/report-v1.json` shall gain the hunt keys at schema minor 1.4, or the next free minor
    at rebase'
  reason: SG-HUNT-CORE-024 keeps the report-schema rule. Case harness_hunt_json_test::json.schema_keys checks the written hunt node passes the pinned schema at docs/schema/report-v1.json and out-of-order or extra keys are refused. The source clause's schema minor 1.4, with number 1.4, is branch-time version provenance that the case's next free minor supersedes, while the docs/schema/report-v1.json path is the schema path that case reads.
  ruling: SG-HUNT-CORE-024 and case harness_hunt_json_test::json.schema_keys decide the report-schema rule at the docs/schema/report-v1.json path; the schema minor 1.4, with number 1.4, adds no requirement.
- master_id: SG-HUNT-BUDGETS-043
  unit: 0
  text: When `lcov --summary` refuses a trace whose gated measures all read 100.00 percent, `tools/dbc/coverage_gate.sh`
    shall report a tool failure and keep a shortfall a separate exit
  reason: SG-HUNT-BUDGETS-043 keeps the coverage-tool-failure rule. Case rdct_store_gate::coverage_tool_failure invokes tools/dbc/coverage_gate.sh and checks a refused lcov read reports tool failure exit 3 while a zero line remains a shortfall exit 1. The source clause's tools/dbc/coverage_gate.sh path is the gate path that case invokes, while the lcov --summary invocation with its --summary option, the lcov summary wording, and the 100.00 percent figure are tool-invocation and output provenance not asserted by the case.
  ruling: SG-HUNT-BUDGETS-043 and case rdct_store_gate::coverage_tool_failure decide the coverage-tool-failure rule and invoke tools/dbc/coverage_gate.sh; the lcov --summary (lcov summary) option --summary and 100.00 percent figure add no requirement.
- master_id: SG-HUNT-CORE-019
  unit: 0
  text: 'The console shall print, after the benchmark tables: the ranked table of the top `--hunt-top` events
    (default 20, range 1 to 10000), then the skipped list with each `Availability` kind, then the plan summary
    (D-8, D-20).'
  reason: SG-HUNT-CORE-019 keeps the hunt-block-order rule. Case harness_hunt_report_test::report.hunt_block_order runs `--hunt-top=2` and checks the plan line, ranked rows, skipped rows, and closing summary in fixed order. The source clause's default 20 and range 1 to 10000 numbers are option-contract provenance, while the `--hunt-top` option and its hunt top spelling are CLI-surface provenance; neither adds a value beyond the case-checked order.
  ruling: SG-HUNT-CORE-019 and case harness_hunt_report_test::report.hunt_block_order decide the hunt-block-order rule; the hunt top spelling and `--hunt-top` option with default 20 and range 1 to 10000 add no requirement.
- master_id: SG-HARN-EXECUTION-372
  unit: 0
  text: A run with a hunt and `--hunt-emit-rules=<file>` shall write the promoted events, the top `--hunt-top`
    ranked events in rank order (D-7), as N5 rules in the standing grammar, one per line, for example `counter:<event>@median:lower:<n>%`
  reason: SG-HARN-EXECUTION-372 keeps the emit-rules rule. Case harness_hunt_cli_test::cli.emit_rules_file passes --hunt-emit-rules and checks the written lines counter:cpu/hunt000@median:higher:100% and counter:cpu/hunt001@median:lower:100%, the standing N5 grammar. The source clause's --hunt-top option and hunt top spelling, and its <file> placeholder and hunt emit rules file spelling, are CLI-surface provenance; the counter:<event>@median:lower:<n>% placeholder is grammar notation and the exact observed forms are carried by the case, so no separate requirement stands.
  ruling: SG-HARN-EXECUTION-372 and case harness_hunt_cli_test::cli.emit_rules_file decide the emit-rules rule; the `--hunt-emit-rules` and `--hunt-top` options with their hunt emit rules file and hunt top spellings and the counter event median lower n placeholder add no requirement beyond the case-carried lines.
- master_id: SG-HUNT-CORE-207
  unit: 1
  text: The stamp shall run after the ranks of every entry settle, at the end of the batch pass where the
    requirement stamps stand (`source/harness/cli.cpp:1987`), and before the deferred console (`:1563-1564`
  reason: SG-HUNT-CORE-207 keeps the area-stamp ordering rule, and case harness_hunt_topdown_test::topdown.stamp_every_entry checks that the stamp writes a path to every entry including the unranked row and adds no record for unit 1. The source clause's source/harness/cli.cpp:1987 citation with its file source/harness/cli.cpp and number 1987, and its :1563-1564 citation with numbers 1563 and 1564, are source-line provenance for the already-stated order after ranks settle and before console; they add no behavior for unit 1.
  ruling: "SG-HUNT-CORE-207 and case harness_hunt_topdown_test::topdown.stamp_every_entry decide the area-stamp ordering rule for unit 1; the source/harness/cli.cpp:1987 citation (file source/harness/cli.cpp, number 1987) and :1563-1564 citation (numbers 1563 and 1564) add no requirement."
- master_id: SG-HUNT-CORE-207
  unit: 2
  text: printed at `:2036-2042`), the document writer, and the two emit paths (`:2182-2204`).
  reason: SG-HUNT-CORE-207 keeps the area-stamp ordering rule, and case harness_hunt_topdown_test::topdown.stamp_every_entry checks that the stamp writes a path to every entry including the unranked row and adds no record for unit 2. The source clause's :2036-2042 citation with numbers 2036 and 2042 and its :2182-2204 citation with numbers 2182 and 2204 are source-line provenance for the already-stated ordering before the document writer and the two emit paths; they add no behavior for unit 2.
  ruling: "SG-HUNT-CORE-207 and case harness_hunt_topdown_test::topdown.stamp_every_entry decide the area-stamp ordering rule for unit 2; the :2036-2042 citation (numbers 2036 and 2042) and :2182-2204 citation (numbers 2182 and 2204) add no requirement."
- master_id: SG-HARN-REPORTING-161
  unit: 1
  text: The percentiles shall follow the nearest-rank rule of `source/harness/percentiles.cpp` (PC-4).
  reason: SG-HARN-REPORTING-161 keeps the nearest-rank percentiles rule. Case harness_jitter_window_test::jitter.root_stats checks the sixteen JitterStats fields in canonical order from gap count to dropped gaps. The source clause's file source/harness/percentiles.cpp citation and its PC-4 reference are source and design provenance for that nearest-rank rule.
  ruling: SG-HARN-REPORTING-161 and case harness_jitter_window_test::jitter.root_stats decide the nearest-rank percentiles rule; the file source/harness/percentiles.cpp citation and PC-4 reference add no requirement.
- master_id: SG-HARN-EXECUTION-542
  unit: 1
  text: The three probe figures shall join the standing jitter field table, which grows from 32 rows to
    35, and
  reason: SG-HARN-EXECUTION-542 keeps the probe-figures table rule. Case harness_compare_test::compare.hwlat_fields checks that the hwlat rule head resolves the three detector figures and the jitter table resolves the three probe figures with absent values read as zero. The source clause's numbers 32 and 35 are the before-and-after row counts of the jitter field table, count provenance for the three added probe figures. A separate requirement stands outside that source detail.
  ruling: SG-HARN-EXECUTION-542 and case harness_compare_test::compare.hwlat_fields decide the probe-figures table rule; the numbers 32 and 35 are table row-count provenance and add no requirement.
- master_id: SG-HARN-TOPOLOGY-021
  unit: 2
  text: The placement field shall keep the bytes feature 020 prints.
  reason: SG-HARN-TOPOLOGY-021 keeps the placement-field rule, and case harness_placement_report_test::topology.disclosure checks that each context report shows cpu@group in the placement field while NO_PIN stays unchanged. The source clause's number 020 is the prior feature reference whose printed bytes the field keeps, feature provenance.
  ruling: "SG-HARN-TOPOLOGY-021 and case harness_placement_report_test::topology.disclosure decide the placement-field rule for unit 2; the number 020 feature reference adds no requirement for unit 2."
- master_id: SG-HARN-TOPOLOGY-021
  unit: 3
  text: The group shall ride inside the placement field, so the field count of the disclosure line of
    `contracts/report-disclosure.md` stays as written (Clarifications Q-2).
  reason: SG-HARN-TOPOLOGY-021 keeps the placement-field rule, and case harness_placement_report_test::topology.disclosure checks each context report shows cpu@group in the placement field while NO_PIN stays unchanged. The source clause's contracts/report-disclosure.md citation with its file contracts/report-disclosure.md is the contract source of the unchanged disclosure line, design provenance.
  ruling: "SG-HARN-TOPOLOGY-021 and case harness_placement_report_test::topology.disclosure decide the placement-field rule for unit 3; the contracts/report-disclosure.md citation (file contracts/report-disclosure.md) adds no requirement."
- master_id: SG-HARN-REPORTING-179
  unit: 2
  text: Tests shall take synthetic layouts from the N4 seams in `source/harness/detail/internal.hpp` (PC-2).
  reason: SG-HARN-REPORTING-179 keeps the synthetic-seam rule. Case rdct_product_cases::product.jitter.placement_plan runs the probe test, checks its source names synthetic N4 seams through internal.hpp, and checks the preset diff adds or removes no name, inherits, generator or binaryDir line. The source clause's file source/harness/detail/internal.hpp citation is the header location provenance for the internal detail header the probe test includes.
  ruling: SG-HARN-REPORTING-179 and case rdct_product_cases::product.jitter.placement_plan decide the synthetic-seam rule; the file source/harness/detail/internal.hpp citation adds no requirement.
- master_id: SG-HARN-REPORTING-161
  unit: 0
  text: The probe shall produce, for each probe cpu, one `JitterStats` result holding the sixteen fields
    data-model.md E-03 carries, in the order that table is the canonical enumeration of.
  reason: SG-HARN-REPORTING-161 keeps the JitterStats canonical-fields rule. Case harness_jitter_window_test::jitter.root_stats checks each probe cpu answers the sixteen JitterStats fields in the canonical order from gap count to dropped gaps. The source clause's data-model.md file citation, with file model md, is the design-table source of that canonical enumeration. An additional behavior stands outside that source detail.
  ruling: SG-HARN-REPORTING-161 and case harness_jitter_window_test::jitter.root_stats decide the canonical-fields rule; the data-model.md citation (file model md) adds no requirement.
- master_id: SG-HARN-TOPOLOGY-023
  unit: 0
  text: The noise warning of feature 020 the requirement shall keep its condition and its text
  reason: SG-HARN-TOPOLOGY-023 keeps the noise-warning rule. Case rdct_product_cases::product.topology.noise_warning checks the noise condition, the printed warning text, and a planted extra condition. The source clause's number 020 is the prior feature reference whose warning condition and text are kept, feature provenance.
  ruling: "SG-HARN-TOPOLOGY-023 and case rdct_product_cases::product.topology.noise_warning decide the noise-warning rule; the number 020 feature reference adds no requirement for unit 0."
- master_id: SG-HARN-EXECUTION-532
  unit: 5
  text: no such file stands for the detector, so the new engine shall take its three figures from the detector's
    own lines (A-6).
  reason: SG-HARN-EXECUTION-532 keeps the detector-figures rule. Case harness_hwlat_tracer_test::tracer.buffer_figures checks the detector engine reads its three figures from the per-cpu buffer text under the file root. The source clause's number 6 in the A-6 appendix reference is design provenance for the detector's own lines.
  ruling: SG-HARN-EXECUTION-532 and case harness_hwlat_tracer_test::tracer.buffer_figures decide the detector-figures rule; the number 6 appendix A-6 reference adds no requirement.
- master_id: SG-HARN-REPORTING-142
  unit: 0
  text: A `--json=<path>` option in compare mode shall write the comparison as one document, built with
    the vendored JSON writer, and `docs/schema/compare-v1.json`
  reason: "The lasting comparison-document rules stand in SG-HARN-REPORTING-142, decided by case harness_compare_cli_test::compare_cli.json_document for writing the document, and SG-HARN-REPORTING-153, decided by case harness_compare_cli_test::compare_cli.schema_checked, which checks the written document against the docs/schema/compare-v1.json schema path. The source clause's docs/schema/compare-v1.json citation, with its file docs/schema/compare-v1.json, is that schema path provenance carried by the schema-checked case; the two requirements together add no separate behavior for unit 0 of SG-HARN-REPORTING-142."
  ruling: SG-HARN-REPORTING-142, SG-HARN-REPORTING-153, case harness_compare_cli_test::compare_cli.json_document, and case harness_compare_cli_test::compare_cli.schema_checked decide the comparison-document rules; the docs/schema/compare-v1.json citation (file docs/schema/compare-v1.json) adds no requirement.
- master_id: SG-VND-HWLOC-001
  unit: 1
  text: recording submodule commit `b5660dff631a171a96a4b3abf5a170c9cf62d6ef` (tag `hwloc-2.14.0`).
  reason: SG-VND-HWLOC-001 keeps the hwloc pin rule, and case vendored_cases::vendored.hwloc.pin runs git ls-tree HEAD external/hwloc and expects the pinned commit. SG-VND-HWLOC-003 keeps the hwloc version rule; case vendored_cases::vendored.hwloc.gate_version checks the gate diagnostic names hwloc 2.14.0. The source clause's tag hwloc-2.14.0, with literal hwloc 2 14 0 and number 2.14.0, is release-tag provenance for the pinned commit and gate version.
  ruling: SG-VND-HWLOC-001, SG-VND-HWLOC-003, case vendored_cases::vendored.hwloc.pin, and case vendored_cases::vendored.hwloc.gate_version decide the hwloc pin and version rules; the tag hwloc-2.14.0 (literal hwloc 2 14 0, number 2.14.0) adds no requirement.
- master_id: SG-VND-YAMLCPP-001
  unit: 1
  text: recording submodule commit `56e3bb550c91fd7005566f19c079cb7a503223cf` (tag `yaml-cpp-0.9.0`).
  reason: SG-VND-YAMLCPP-001 keeps the yaml-cpp pin rule, and case vendored_cases::vendored.yaml_cpp.pin runs git ls-tree HEAD external/yaml-cpp and expects the pinned commit. SG-VND-YAMLCPP-003 keeps the yaml-cpp version rule; case vendored_cases::vendored.yaml_cpp.version_diagnostic checks the diagnostic names expected 0.9.0. The source clause's tag yaml-cpp-0.9.0, with literal yaml cpp 0 9 0 and number 0.9.0, is release-tag provenance for the pinned commit and version diagnostic.
  ruling: SG-VND-YAMLCPP-001, SG-VND-YAMLCPP-003, case vendored_cases::vendored.yaml_cpp.pin, and case vendored_cases::vendored.yaml_cpp.version_diagnostic decide the yaml-cpp pin and version rules; the tag yaml-cpp-0.9.0 (literal yaml cpp 0 9 0, number 0.9.0) adds no requirement.
- master_id: SG-VND-HDRHISTOGRAM-001
  unit: 1
  text: recording submodule commit `18c7a324383dded1451d15621cd018b0048057d0` (tag `0.11.10`).
  reason: SG-VND-HDRHISTOGRAM-001 keeps the HdrHistogram_c pin rule, and case vendored_cases::vendored.hdrhistogram.pin_hdr runs git ls-tree HEAD external/hdrhistogram_c and expects the pinned commit. SG-VND-HDRHISTOGRAM-004 keeps the version-macro rule; case vendored_cases::vendored.hdrhistogram.gate_versions compiles source/hdrhistogram/hdrhistogram_gate.cpp asserting HDR_HISTOGRAM_VERSION 0.11.10 and fails a planted wrong header. The source clause's tag 0.11.10, with literal 0 11 10 and number 0.11.10, is release-tag provenance for the pinned commit and version gate.
  ruling: SG-VND-HDRHISTOGRAM-001, SG-VND-HDRHISTOGRAM-004, case vendored_cases::vendored.hdrhistogram.pin_hdr, and case vendored_cases::vendored.hdrhistogram.gate_versions decide the HdrHistogram_c pin and version rules; the tag 0.11.10 (literal 0 11 10, number 0.11.10) adds no requirement.
- master_id: SG-HARN-EXECUTION-532
  unit: 1
  text: The engine set of `--os-noise` shall reuse the standing setup, window, cpu rule and restore shape
    of spec `036`.
  reason: The lasting hwlat setup, window, cpu-rule, and restore rules stand in SG-HARN-EXECUTION-532, decided by case harness_hwlat_tracer_test::tracer.buffer_figures, SG-HARN-EXECUTION-533, decided by case harness_hwlat_tracer_test::tracer.setup_writes, SG-HARN-EXECUTION-533.1, decided by case harness_hwlat_tracer_test::tracer.setup_reads, and SG-HARN-EXECUTION-535, decided by case harness_hwlat_tracer_test::tracer.restore. The source clause's spec `036` reference, with literal 036 and number 036, is the prior specification provenance for the reused setup-window-cpu-rule-restore shape, not a separate behavior.
  ruling: SG-HARN-EXECUTION-532, SG-HARN-EXECUTION-533, SG-HARN-EXECUTION-533.1, SG-HARN-EXECUTION-535, case harness_hwlat_tracer_test::tracer.buffer_figures, case harness_hwlat_tracer_test::tracer.setup_writes, case harness_hwlat_tracer_test::tracer.setup_reads, and case harness_hwlat_tracer_test::tracer.restore decide the hwlat setup-window-cpu-rule-restore rules; the spec 036 reference (literal 036, number 036) adds no requirement.
- master_id: SG-HARN-REPORTING-200
  unit: 6
  text: The host check in `source/harness/execution_context.cpp` shall not weaken.
  reason: SG-HARN-REPORTING-200 keeps the affinity-host-check rule. Case rdct_product_cases::product.tests.cpu_affinity checks the affinity masks and both suite statuses under the allowed cpu sets. The source clause's file source/harness/execution_context.cpp citation is the implementation location of the host check the suite exercises.
  ruling: SG-HARN-REPORTING-200 and case rdct_product_cases::product.tests.cpu_affinity decide the affinity-host-check rule; the file source/harness/execution_context.cpp citation adds no requirement.
- master_id: SG-HARN-REPORTING-214
  unit: 0
  text: The page shall render one static HTML document carrying the run's identity as the document records
    it (the `speedgun` version, the `schemaVersion`, the benchmark name, the column) and the histogram and
    the plot views of the request, the text escaped
  reason: "SG-HARN-REPORTING-214 keeps the static-page identity rule; case views_test::views.page_identity decides it. SG-HARN-REPORTING-206 keeps the schemaVersion value rule; case views_test::views.schema_version decides it. The source clause's schemaVersion literal is observed by views.schema_version while views.page_identity carries the page identity for unit 0 of SG-HARN-REPORTING-214."
  ruling: SG-HARN-REPORTING-214, SG-HARN-REPORTING-206, case views_test::views.page_identity, and case views_test::views.schema_version decide the page identity and schemaVersion rules; the schemaVersion literal adds no requirement.
- master_id: SG-HARN-GRAPH-025
  unit: 0
  text: The graph shall stand behind one named detail seam that tests replace, the way `installTestOnlineCpus`
    replaces the online set and `installTestMemoryBinder` replaces the binder
  reason: SG-HARN-GRAPH-025 keeps the graph-seam rule. Case harness_graph_model_test::graph.seam installs a synthetic graph and clears it through the seam. The source clause's installTestOnlineCpus and installTestMemoryBinder names are analogy citations for existing test seams. Additional graph behavior stands outside that source detail.
  ruling: SG-HARN-GRAPH-025 and case harness_graph_model_test::graph.seam decide the graph-seam rule; the installTestOnlineCpus and installTestMemoryBinder analogy names add no requirement.
- master_id: SG-HUNT-CORE-161
  unit: 0
  text: The binding shall stand behind one named detail seam that tests replace, the way `installTestOnlineCpus`
    replaces the online set, and the tests
  reason: SG-HUNT-CORE-161 keeps the numa-binder seam rule. Case harness_numa_placement_test::place.binder checks the installed binder records the named node and a null installer restores the production binder. The source clause's installTestOnlineCpus name is an analogy citation for an existing test seam. Additional binder behavior stands outside that source detail.
  ruling: SG-HUNT-CORE-161 and case harness_numa_placement_test::place.binder decide the numa-binder seam rule; the installTestOnlineCpus analogy name adds no requirement.
- master_id: SG-VND-HDRHISTOGRAM-024
  unit: 0
  text: The vendored zlib objects shall compile with hidden visibility, so no `inflate`, `deflate`, `compress`,
    or `uncompress` symbol appears in a shared build's exported symbol table. zlib's `Z_PREFIX` compile
    macro is available to the plan as the symbol-renaming control equivalent to hwloc's `sg_` prefix.
  reason: SG-VND-HDRHISTOGRAM-024 keeps the zlib-hidden-visibility rule. Case vendored_cases::vendored.hdrhistogram.zlib_symbols checks the shared object exports no inflate, deflate, compress, uncompress, zlib, or prefixed symbols. The source clause's sg prefix literal is an analogy citation for hwloc's prefix. A zlib symbol requirement stands outside that source detail.
  ruling: SG-VND-HDRHISTOGRAM-024 and case vendored_cases::vendored.hdrhistogram.zlib_symbols decide the zlib-hidden-visibility rule; the sg analogy literal adds no requirement.
- master_id: SG-HUNT-CORE-023
  unit: 2
  text: its JSON shall be identical (AC-6).
  reason: SG-HARN-EXECUTION-357 keeps the pre-check JSON identity rule. Case harness_json_load_test::json.precheck_round_trip checks the written pre-check record loads back with the recorded figures and warnings. The source clause's number 6 is the AC-6 acceptance-criterion reference, provenance.
  ruling: SG-HARN-EXECUTION-357 and case harness_json_load_test::json.precheck_round_trip decide the pre-check JSON identity rule; the number 6 AC-6 reference adds no requirement.
- master_id: SG-HUNT-CORE-030
  unit: 0
  text: Every invalid option or value shall print exactly one line naming the value and exit with status
    2 (hard rule 3
  reason: SG-HUNT-CORE-030 keeps the invalid-option refusal rule. Case harness_hunt_cli_test::cli.option_refusals checks malformed option values exit 2 and print one line naming the value. The source clause's number 3 is the hard-rule 3 reference, provenance.
  ruling: SG-HUNT-CORE-030 and case harness_hunt_cli_test::cli.option_refusals decide the invalid-option refusal rule; the number 3 hard-rule reference adds no requirement.
- master_id: SG-VND-HDRHISTOGRAM-001
  unit: 0
  text: The repository shall carry the HdrHistogram_c sources as a git submodule at `external/hdrhistogram_c`,
    outside `include/`, `source/`, and `test/`
  reason: SG-VND-HDRHISTOGRAM-001 keeps the HdrHistogram_c pin rule. Case vendored_cases::vendored.hdrhistogram.pin_hdr runs git ls-tree HEAD external/hdrhistogram_c and expects the pinned commit. The source clause's include and test directory names are the exclusion placement provenance for the external/hdrhistogram_c submodule path the case read.
  ruling: "SG-VND-HDRHISTOGRAM-001 and case vendored_cases::vendored.hdrhistogram.pin_hdr decide the HdrHistogram_c pin rule; the include and test exclusion-directory names in the HdrHistogram_c pin clause add no requirement."
- master_id: SG-VND-HWLOC-001
  unit: 0
  text: The repository shall carry the hwloc sources as a git submodule at `external/hwloc`, outside `include/`,
    `source/`, and `test/`
  reason: SG-VND-HWLOC-001 keeps the hwloc pin rule. Case vendored_cases::vendored.hwloc.pin runs git ls-tree HEAD external/hwloc and expects the pinned commit. The source clause's include and test directory names are the exclusion placement provenance for the external/hwloc submodule path the case read.
  ruling: "SG-VND-HWLOC-001 and case vendored_cases::vendored.hwloc.pin decide the hwloc pin rule; the include and test exclusion-directory names in the hwloc pin clause add no requirement."
- master_id: SG-VND-QUILL-001
  unit: 0
  text: The repository shall carry the quill sources as a git submodule at `external/quill`, outside `include/`,
    `source/`, and `test/`
  reason: SG-VND-QUILL-001 keeps the quill pin rule. Case vendored_cases::vendored.quill.pin runs git ls-tree HEAD external/quill and expects the pinned commit. The source clause's include and test directory names are the exclusion placement provenance for the external/quill submodule path the case read.
  ruling: "SG-VND-QUILL-001 and case vendored_cases::vendored.quill.pin decide the quill pin rule; the include and test exclusion-directory names in the quill pin clause add no requirement."
- master_id: SG-VND-SIMDJSON-001
  unit: 0
  text: The repository shall carry the simdjson sources as a git submodule at `external/simdjson`, outside
    `include/`, `source/`, and `test/`
  reason: SG-VND-SIMDJSON-001 keeps the simdjson pin rule. Case vendored_cases::vendored.simdjson.pin runs git ls-tree HEAD external/simdjson and expects the pinned commit. The source clause's include and test directory names are the exclusion placement provenance for the external/simdjson submodule path the case read.
  ruling: "SG-VND-SIMDJSON-001 and case vendored_cases::vendored.simdjson.pin decide the simdjson pin rule; the include and test exclusion-directory names in the simdjson pin clause add no requirement."
- master_id: SG-VND-YAMLCPP-001
  unit: 0
  text: The repository shall carry the yaml-cpp sources as a git submodule at `external/yaml-cpp`, outside
    `include/`, `source/`, and `test/`
  reason: SG-VND-YAMLCPP-001 keeps the yaml-cpp pin rule. Case vendored_cases::vendored.yaml_cpp.pin runs git ls-tree HEAD external/yaml-cpp and expects the pinned commit. The source clause's include and test directory names are the exclusion placement provenance for the external/yaml-cpp submodule path the case read.
  ruling: "SG-VND-YAMLCPP-001 and case vendored_cases::vendored.yaml_cpp.pin decide the yaml-cpp pin rule; the include and test exclusion-directory names in the yaml-cpp pin clause add no requirement."
- master_id: SG-VND-HDRHISTOGRAM-002
  unit: 0
  text: The repository shall carry the zlib sources as a git submodule at `external/zlib`, outside `include/`,
    `source/`, and `test/`
  reason: SG-VND-HDRHISTOGRAM-002 keeps the zlib pin rule. Case vendored_cases::vendored.hdrhistogram.pin_zlib runs git ls-tree HEAD external/zlib and expects the pinned commit. The source clause's include and test directory names are the exclusion placement provenance for the external/zlib submodule path the case read.
  ruling: "SG-VND-HDRHISTOGRAM-002 and case vendored_cases::vendored.hdrhistogram.pin_zlib decide the zlib pin rule; the include and test exclusion-directory names in the zlib pin clause add no requirement."
- master_id: SG-HUNT-CORE-199
  unit: 1
  text: The mapper shall answer no node for an event whose spelling a formula lacks (AP-4).
  reason: SG-HUNT-CORE-199 keeps the node-mapper rule. Case harness_hunt_topdown_test::topdown.no_node_for_alias checks an event spelling absent from every node formula answers no node and a distinct area. The source clause's number 4 is the AP-4 reference, provenance.
  ruling: SG-HUNT-CORE-199 and case harness_hunt_topdown_test::topdown.no_node_for_alias decide the node-mapper rule; the number 4 AP-4 reference adds no requirement.
- master_id: SG-HUNT-CORE-205
  unit: 1
  text: joined by `" > "` in the spelling `N10` publishes.
  reason: SG-HUNT-CORE-205 keeps the area-path separator rule. Case harness_hunt_topdown_test::topdown.area_deepest checks the area text joins the level-one name and vendor names with the > separator. The source clause's N10 spelling reference is the design vocabulary provenance for the path spelling.
  ruling: SG-HUNT-CORE-205 and case harness_hunt_topdown_test::topdown.area_deepest decide the area-path separator rule; the N10 spelling reference adds no requirement.
- master_id: SG-HUNT-CORE-218
  unit: 0
  text: When the host supports `N10`, the hunt block shall print the level-1 values of the same run once
    for each benchmark, after that benchmark's hunt block closes, that is after `printHuntSkips`, through
    the `N10` block printer and its existing rules.
  reason: SG-HUNT-CORE-218 keeps the topdown-block ordering rule. Case harness_hunt_report_test::report.one_topdown_block checks one topdown block opens after the hunt plan summary closes. The source clause's printHuntSkips name is the implementation function provenance for the summary close.
  ruling: SG-HUNT-CORE-218 and case harness_hunt_report_test::report.one_topdown_block decide the topdown-block ordering rule; the printHuntSkips function name adds no requirement.
- master_id: SG-HUNT-CORE-110
  unit: 0
  text: the name cell and the rule-text cell shall be quoted with `detail::quotedText`, once, at the print
    site
  reason: SG-HUNT-CORE-110 keeps the quoted-cell rule. Case harness_compare_cli_test::compare_cli.quoted_cells checks the name cell stands quoted once and the row stays one line. The source clause's detail::quotedText name is the implementation helper provenance for the quoting rule.
  ruling: SG-HUNT-CORE-110 and case harness_compare_cli_test::compare_cli.quoted_cells decide the quoted-cell rule; the detail::quotedText helper name adds no requirement.
- master_id: SG-HARN-TOPOLOGY-007
  unit: 0
  text: 'The harness topology component shall provide five named presets: `none`, `core`, `l3`, `smt`,
    and `compact`, each defined by the table under "Reference read: the preset vocabulary".'
  reason: SG-HARN-TOPOLOGY-007 keeps the five-preset rule. Case harness_placement_preset_test::topology.presets checks the five presets none, core, l3, smt, and compact resolve to their cpu lists. The source clause's quoted heading Reference read the preset vocabulary is document-section provenance for the preset table.
  ruling: SG-HARN-TOPOLOGY-007 and case harness_placement_preset_test::topology.presets decide the five-preset rule; the Reference read preset-vocabulary heading adds no requirement.
- master_id: SG-HUNT-CORE-198
  unit: 4
  text: The identity shall reach it through the `N10` seam, so a test hands in a synthetic `CpuIdentity`
    (D-1, D-7).
  reason: SG-HUNT-CORE-198.1 keeps the synthetic-identity seam rule. Case harness_hunt_topdown_test::topdown.asks_level_only checks one option set yields area and companion asks with equal identity text and planted table content and different levels. The source clause's N10 seam name and CpuIdentity type name are the design vocabulary and type provenance for that synthetic identity.
  ruling: SG-HUNT-CORE-198.1 and case harness_hunt_topdown_test::topdown.asks_level_only decide the synthetic-identity seam rule; the N10 seam name and CpuIdentity type name add no requirement.
- master_id: SG-VND-QUILL-001
  unit: 1
  text: recording submodule commit `eb802a37c7d585840324886a3d8648c9c2159952` (tag `v13.0.0`).
  reason: SG-VND-QUILL-001 keeps the quill pin rule; case vendored_cases::vendored.quill.pin decides it. SG-VND-QUILL-003 keeps the full three-part quill version rule; case vendored_cases::vendored.quill.gate_versions checks the major, minor, patch, packed, and namespace version facts. The source clause's tag v13.0.0, with literal v13 0 0, is release-tag provenance for the pinned commit and three-part version gate.
  ruling: SG-VND-QUILL-001, SG-VND-QUILL-003, case vendored_cases::vendored.quill.pin, and case vendored_cases::vendored.quill.gate_versions decide the quill pin and three-part version rules; the tag v13.0.0 (literal v13 0 0) adds no requirement.
- master_id: SG-VND-SIMDJSON-001
  unit: 1
  text: recording submodule commit `f5de14f09256982933af2849beb43778bd421ca7` (tag `v4.6.11`, whose tag
    object is `e153ffadd9ae29b00c90bedc76f65d25a993d2b5`).
  reason: SG-VND-SIMDJSON-001 keeps the simdjson pin rule; case vendored_cases::vendored.simdjson.pin decides it. SG-VND-SIMDJSON-003 keeps the simdjson version rule; case vendored_cases::vendored.simdjson.gate_version compiles source/simdjson/simdjson_gate.cpp asserting 4.6.11. The source clause's tag v4.6.11, with literal v4 6 11, and tag object hash e153ffadd9ae29b00c90bedc76f65d25a993d2b5 are Git release-tag provenance for the pinned commit and version gate.
  ruling: SG-VND-SIMDJSON-001, SG-VND-SIMDJSON-003, case vendored_cases::vendored.simdjson.pin, and case vendored_cases::vendored.simdjson.gate_version decide the simdjson pin and version rules; the tag v4.6.11 (literal v4 6 11) and tag object hash e153ffadd9ae29b00c90bedc76f65d25a993d2b5 add no requirement.
- master_id: SG-HUNT-CORE-198
  unit: 1
  text: The tree it reads shall be the answer `topdownTree` gives for the identity of the run at the deepest
    ask the type takes, level 6, whose answer the table clamps to its own depth (D-17).
  reason: SG-HUNT-CORE-198.1 keeps the deepest-tree rule. Case harness_hunt_topdown_test::topdown.asks_level_only checks the area and companion asks carry the same identity and planted table and different levels. The source clause's topdownTree name is the implementation function provenance for the tree answer the case consumes.
  ruling: SG-HUNT-CORE-198.1 and case harness_hunt_topdown_test::topdown.asks_level_only decide the deepest-tree rule; the topdownTree function name adds no requirement.
- master_id: SG-HUNT-CORE-040
  unit: 0
  text: A `validate` run shall write no record outside its output root
  reason: SG-HUNT-CORE-040 keeps the output-root rule. Case harness_host_record_test::record.roots checks the run leaves the planted tree with its two standing entries and writes only under the output root. The source clause's validate target name is the command provenance for that write path.
  ruling: SG-HUNT-CORE-040 and case harness_host_record_test::record.roots decide the output-root rule; the validate target name adds no requirement.
- master_id: SG-HUNT-CORE-146
  unit: 0
  text: The preset grammar shall carry the name `node` beside the five standing names, matched in full and
    nothing else, and the standing `--placement` row and `BenchmarkHandle::placement(name)` handle
  reason: SG-HUNT-CORE-146 keeps the node-preset rule. Cases harness_cli_placement_test::cli.node_name and harness_cli_placement_test::cli.node_handle check the CLI placement name and the handle placement name settle node while near spellings exit two. The source clause's BenchmarkHandle::placement(name) name is the handle method provenance for the handle case.
  ruling: SG-HUNT-CORE-146 and cases harness_cli_placement_test::cli.node_name and harness_cli_placement_test::cli.node_handle decide the node-preset rule; the BenchmarkHandle::placement(name) method name adds no requirement.
- master_id: SG-HARN-EXECUTION-510
  unit: 1
  text: Each refusal of "The rules" shall carry its own test
  reason: SG-FND-NAMING-311 keeps the naming-gate refusal rule. Case foundation_gate::naming_gate checks the gate exits zero on camelBack and reports readability-identifier-naming for PascalCase. The source clause's The rules title is the document-section reference provenance for those rules.
  ruling: SG-FND-NAMING-311 and case foundation_gate::naming_gate decide the naming-gate refusal rule; the The rules title reference adds no requirement.
- master_id: SG-VND-SIMDJSON-005
  unit: 0
  text: The vendored simdjson license files (MIT and Apache-2.0) shall remain in-tree and ship with source
    distributions.
  reason: SG-VND-SIMDJSON-005 keeps the simdjson license-file rule. Case vendored_cases::vendored.simdjson.license checks external/simdjson/LICENSE is tracked and appears in the git archive tree. The source clause's Apache-2.0 license name, with number 2.0, is license-identifier provenance for the shipped license file.
  ruling: SG-VND-SIMDJSON-005 and case vendored_cases::vendored.simdjson.license decide the simdjson license-file rule; the Apache-2.0 license name (number 2.0) adds no requirement.
- master_id: SG-HUNT-CORE-044
  unit: 0
  text: 'The CPU identity of a record shall come from the detection the catalog already performs: the vendor,
    family, model and stepping `pmuIdentCurrent()` reads and the key `mapfileKey` renders.'
  reason: SG-HUNT-CORE-044 keeps the CPU-identity rule. Case harness_host_record_test::record.host_facts checks the facts seam answers the planted vendor, family, model and stepping values and the record key renders that identity. The source clause's pmuIdentCurrent and mapfileKey names are implementation function provenance for that detection and key rendering.
  ruling: SG-HUNT-CORE-044 and case harness_host_record_test::record.host_facts decide the CPU-identity rule; the pmuIdentCurrent and mapfileKey implementation names add no requirement.
- master_id: SG-HUNT-CORE-198
  unit: 0
  text: 'A pure function shall map the catalog address of one ranked event, the `N10` tree answer of the
    host and the vendor grouping of the event to that event''s area: the deepest node whose formula names
    the event, else the grouping D-3 names, else `unmapped`.'
  reason: SG-HUNT-CORE-198 keeps the area-mapper rule; case harness_hunt_topdown_test::topdown.area_deepest decides it. SG-HUNT-CORE-203 keeps the unmapped fallback; case harness_hunt_topdown_test::topdown.unsupported_unmapped decides it. The source clause's N10 tree-answer name and unmapped word are design vocabulary and fallback value provenance for those two requirements.
  ruling: SG-HUNT-CORE-198, SG-HUNT-CORE-203, case harness_hunt_topdown_test::topdown.area_deepest, and case harness_hunt_topdown_test::topdown.unsupported_unmapped decide the area-mapper and unmapped-fallback rules; the N10 name and unmapped word add no requirement.
- master_id: SG-HUNT-CORE-083
  unit: 3
  text: No option row shall stay in its lane block (`260` to `269`, `270` to `279`, `290` to `319`).
  reason: SG-HUNT-CORE-083 keeps the option-table lane rule. Case harness_cli_table_test::table.value_blocks checks every row value stays inside its assigned block and no value repeats. The source clause's 260, 269, 270, 279, 290 and 319 lane-block bounds are prior allocation provenance for that rule.
  ruling: SG-HUNT-CORE-083 and case harness_cli_table_test::table.value_blocks decide the option-table lane rule; the 260, 269, 270, 279, 290 and 319 prior allocation bounds add no requirement.
- master_id: SG-HARN-EXECUTION-515
  unit: 0
  text: When a path names a kernel source (`/dev/cpu/<cpu>/msr`, `/proc/interrupts`, `/proc/cpuinfo`,
    or tracefs), the harness execution shall resolve it under the injectable file root that specs `034`
    and `036` use, root-only or not.
  reason: SG-HARN-EXECUTION-515 keeps the kernel-source path rule. Case harness_precheck_test::precheck.file_root installs the injectable root, resolves proc/interrupts under it, and checks the default root is restored. The source clause's /dev/cpu/<cpu>/msr, /proc/interrupts, /proc/cpuinfo and tracefs paths are path examples for that same root resolution rule.
  ruling: SG-HARN-EXECUTION-515 and case harness_precheck_test::precheck.file_root decide the injectable file-root resolution rule; the /dev/cpu/<cpu>/msr, /proc/interrupts, /proc/cpuinfo and tracefs path examples add no requirement.
- master_id: SG-HARN-EXECUTION-444
  unit: 0
  text: The value grammar shall carry `quantum=<us>` for FTQ, `work=<n>` for FWQ, and `noise=<percent>`
    for the strict refusal, beside the standing keys `threshold`, `gaps`, `mode`, `precheck` and `strict`.
  reason: SG-HARN-EXECUTION-444 keeps the value-grammar rule. Case harness_jitter_cli_test::jitter.value_keys checks quantum in microseconds, work from 1 to 16,777,216 bodies, and noise in percent beside threshold, gaps and mode, with precheck values accepted in its scenarios. The source clause's quantum=<us>, work=<n>, noise=<percent>, precheck and strict tokens are grammar-key vocabulary for that requirement and the standing precheck and strict rules.
  ruling: SG-HARN-EXECUTION-444 and case harness_jitter_cli_test::jitter.value_keys decide the value-grammar rule; the quantum=<us>, work=<n>, noise=<percent>, precheck and strict tokens add no requirement.
- master_id: SG-HARN-REPORTING-197
  unit: 4
  text: With `--jitter-probe=...,strict` on the option value, the process shall exit with status 2.
  reason: SG-HARN-REPORTING-197 keeps the strict missing-leaf refusal rule. Case harness_jitter_cli_test::jitter.missing_leaf runs the strict scenario and checks exit status 2 and one line naming the missing machine/tsc leaf. The source clause's --jitter-probe=...,strict spelling and strict token are option grammar provenance for that strict refusal.
  ruling: SG-HARN-REPORTING-197 and case harness_jitter_cli_test::jitter.missing_leaf decide the strict missing-leaf refusal rule; the `--jitter-probe=...,strict` spelling and strict token add no requirement.
- master_id: SG-HARN-REGISTRATION-015
  unit: 0
  text: A fixture base class `sg::Fixture` shall carry virtual `setUp(State&)` and `tearDown(State&)`
    with empty defaults.
  reason: SG-HARN-REGISTRATION-015 keeps the fixture base rule. Case harness_fixture_test::registration.fixture_base derives QueueFixture from sg::Fixture with virtual overrides and empty defaults from the fixture base. The source clause's setUp(State&) and tearDown(State&) spellings are method-signature provenance for those virtual methods.
  ruling: SG-HARN-REGISTRATION-015 and case harness_fixture_test::registration.fixture_base decide the fixture base rule; the setUp(State&) and tearDown(State&) spellings add no requirement.
- master_id: SG-VND-HWLOC-012
  unit: 0
  text: 'The module inputs shall cover: vendored submodule path, configure invocation (`autogen.sh` then
    `configure`, or a pre-generated `configure`), configure arguments disabling optional features, expected
    output archive, and imported target name.'
  reason: SG-VND-HWLOC-012 keeps the module-input documentation rule. Case vendored_cases::vendored.hwloc.module_inputs_documented reads the ingestion module header and checks all six input names. The source clause's autogen.sh and configure invocation words are bootstrap tool provenance for the documented bootstrap mode.
  ruling: SG-VND-HWLOC-012 and case vendored_cases::vendored.hwloc.module_inputs_documented decide the module-input documentation rule; the autogen.sh and configure invocation words add no requirement.
- master_id: SG-VND-HWLOC-011
  unit: 0
  text: The vendored hwloc shall deliver a documented, reusable CMake module (final name `cmake/ImportAutotoolsSubmodule.cmake`)
    that ingests an autotools submodule
  reason: SG-VND-HWLOC-011 keeps the documented reusable CMake module rule. Case vendored_cases::vendored.hwloc.module_delivery reads the actual cmake/import_autotools_submodule.cmake module and checks the module static delivery. The source clause's cmake/ImportAutotoolsSubmodule.cmake final-name spelling is naming provenance for that module file.
  ruling: SG-VND-HWLOC-011 and case vendored_cases::vendored.hwloc.module_delivery decide the module delivery rule; the cmake/ImportAutotoolsSubmodule.cmake final-name spelling adds no requirement.
- master_id: SG-HARN-REPORTING-195
  unit: 0
  text: '`example/docs/jitter_probe.cpp` shall run one benchmark with `--jitter-probe=idle,mode=precheck`
    through the library, built as a `run_docs_` target with an entry in the example run list and an `.expected`
    file that checks only the fields with no host dependence: the block header, the field names, and the
    cpu count rule.'
  reason: SG-HARN-REPORTING-195 keeps the jitter example rule. Case report_shape_jitter_sample::sample runs the example binary, checks one recorded precheck run, and folds the block header, field names and cpu count rule. The source clause's example/docs/jitter_probe.cpp path, --jitter-probe=idle,mode=precheck value, --jitter-probe option, run_docs_ target and .expected file are example provenance for that run.
  ruling: SG-HARN-REPORTING-195 and case report_shape_jitter_sample::sample decide the jitter example rule; the example/docs/jitter_probe.cpp path, --jitter-probe=idle,mode=precheck value, --jitter-probe option, run_docs_ target and .expected file add no requirement.
- master_id: SG-HARN-TOPOLOGY-042
  unit: 1
  text: 'read from the plan in place: the L3 group under `core`, `l3`, `smt` and `compact`, the memory node
    under `node` (D-3).'
  reason: SG-HARN-TOPOLOGY-042 keeps the topology grouping rule. Case harness_group_partition_test::groups.node_plan checks the memory-node group plan shape when the machine read lacks the unit. The source clause's core, l3, smt and compact preset names are preset vocabulary provenance for that grouping rule.
  ruling: SG-HARN-TOPOLOGY-042 and case harness_group_partition_test::groups.node_plan decide the topology grouping rule; the core, l3, smt and compact preset names add no requirement.
- master_id: SG-HARN-EXECUTION-466
  unit: 4
  text: No test shall pass under `taskset -c 0,1` and on a 2-cpu host.
  reason: SG-HARN-EXECUTION-466 keeps the test-host independence rule. Case rdct_product_cases::product.tests.cpu_affinity reads cpus from sched_getaffinity, checks both masks and statuses, and requires at least two allowed cpus. The source clause's taskset -c 0,1 fixed-address example and 1 and 2 cpu host numbers are test-host examples for that rule.
  ruling: SG-HARN-EXECUTION-466 and case rdct_product_cases::product.tests.cpu_affinity decide the test-host independence rule; the taskset -c 0,1 example and 1 and 2 host numbers add no requirement.
- master_id: SG-HARN-EXECUTION-585
  unit: 2
  text: 'read by the core lookup, by the plan''s leaf-record read, and by the measurement-window resolve,
    and never by the published leaf listings: the tree itself gains no leaf, the compiled plan gains the
    raw leaf''s record, and the near-miss and `--catalog` listings answer as at base.'
  reason: SG-HARN-EXECUTION-585 keeps the raw-listing rule. Case counters_raw_event_test::raw.listings checks a raw resolve adds no leaf, the catalog shape answers as before, and near-miss candidates stay unchanged. The source clause's catalog word and `--catalog` option spelling are listing-route provenance for that rule.
  ruling: SG-HARN-EXECUTION-585 and case counters_raw_event_test::raw.listings decide the raw-listing rule; the catalog word and `--catalog` option spelling add no requirement.
- master_id: SG-HUNT-CORE-053
  unit: 0
  text: 'Once the host of a CPU type writes its record, the hunter rows of that CPU type shall stand as
    evidence in it: the `--hunt=all` run and its top 20.'
  reason: SG-HUNT-CORE-053 keeps the hunter-evidence rule. Case harness_host_record_check_test::record.check_rows checks a written evidence list carrying a hunter run row reads back with its path, command, status and cited line. The source clause's `--hunt=all` option, hunt all path name and top 20 count are evidence-row provenance for that rule.
  ruling: SG-HUNT-CORE-053 and case harness_host_record_check_test::record.check_rows decide the hunter-evidence rule; the `--hunt=all` option, hunt all path name and top 20 count add no requirement.
- master_id: SG-HARN-EXECUTION-446
  unit: 0
  text: 'The modes shall work for every method: `mode=alongside`, `mode=precheck` and `mode=both`'
  reason: SG-HARN-EXECUTION-446 keeps the mode-phase rule. Case harness_jitter_cli_test::jitter.precheck_mode runs the whole mask in precheck mode and checks the output and batch. The source clause's mode=alongside, mode=precheck and mode=both words are mode vocabulary for the every-method mode rule whose precheck path the case observes.
  ruling: SG-HARN-EXECUTION-446 and case harness_jitter_cli_test::jitter.precheck_mode decide the mode-phase rule; the mode=alongside, mode=precheck and mode=both words add no requirement.
- master_id: SG-HARN-REPORTING-177
  unit: 1
  text: In `alongside` mode and in the alongside phase of `both`, a probe cpu that is a planned cpu of
    a benchmark context, or an SMT sibling of one, shall exit with status 2 (D-3, D-9).
  reason: SG-HARN-REPORTING-177 keeps the overlap refusal rule. Case harness_jitter_cli_test::jitter.overlap checks a planned probe cpu exits 2 with one line naming the cpu and benchmark. The source clause's both word and alongside phase of both are mode vocabulary provenance for that refusal rule.
  ruling: SG-HARN-REPORTING-177 and case harness_jitter_cli_test::jitter.overlap decide the overlap refusal rule; the both word and alongside phase of both add no requirement.
- master_id: SG-HARN-REPORTING-170
  unit: 4
  text: 'A cpu that stands more than once in one value, as `0,0` or `0-1,1` spell it, shall stand an invalid
    value: the run'
  reason: SG-HARN-REPORTING-170.2 and SG-HARN-REPORTING-170.3 keep the repeated-cpu refusal rule. Case harness_jitter_cli_test::jitter.duplicate_cpu refuses the repeated cpu values 0,0 and 0-1,1 with one line naming the cpu and value at status 2. The source clause's 0,0 and 0-1,1 examples and 0 and 1 numbers are value examples for those requirements.
  ruling: SG-HARN-REPORTING-170.2, SG-HARN-REPORTING-170.3, and case harness_jitter_cli_test::jitter.duplicate_cpu decide the repeated-cpu refusal rule; the 0,0 and 0-1,1 examples and 0 and 1 numbers add no requirement.
- master_id: SG-HARN-REPORTING-020
  unit: 1
  text: A command-line option shall win over a family setting, as `--repetitions` does today.
  reason: SG-HARN-REPORTING-020 keeps the command-line precedence rule. Case harness_percentile_test::percentile.output_switch checks the percentile output switch and family setting behavior. The source clause's `--repetitions` option and repetitions word are analogy provenance for the standing command-line precedence rule.
  ruling: SG-HARN-REPORTING-020 and case harness_percentile_test::percentile.output_switch decide the command-line precedence rule; the `--repetitions` option and repetitions word add no requirement.
- master_id: SG-HARN-REGISTRATION-016
  unit: 3
  text: '`SG_BENCHMARK`, `SG_BENCHMARK_CAPTURE`, `SG_BENCHMARK_TEMPLATE`, `SG_BENCHMARK_REGISTER_F`, and
    `SG_BENCHMARK_TEMPLATE_INSTANTIATE_F` shall each expand to a namespace-scope declaration of one `sg::BenchmarkHandle`.'
  reason: SG-HARN-REGISTRATION-016 keeps the H1 macro declaration rule; case harness_fixture_test::registration.fixture_macros decides it. SG-HARN-REGISTRATION-013 keeps the captured-function registration rule; case harness_capture_macro_test::registration.capture decides it. The source clause's SG_BENCHMARK_CAPTURE macro name and sg::BenchmarkHandle type name are declaration vocabulary for those requirements.
  ruling: "SG-HARN-REGISTRATION-016, SG-HARN-REGISTRATION-013, case harness_fixture_test::registration.fixture_macros, and case harness_capture_macro_test::registration.capture decide the declaration rules; the SG_BENCHMARK_CAPTURE macro name and sg::BenchmarkHandle type name add no requirement for unit 3."
- master_id: SG-HARN-REGISTRATION-022
  unit: 2
  text: '`SG_BENCHMARK`, `SG_BENCHMARK_CAPTURE`, `SG_BENCHMARK_TEMPLATE`, `SG_BENCHMARK_REGISTER_F`, and
    `SG_BENCHMARK_TEMPLATE_INSTANTIATE_F` shall each expand to a namespace-scope declaration of one `sg::BenchmarkHandle`.'
  reason: SG-HARN-REGISTRATION-022 keeps the H1 surface rule; case rdct_migrated_cases::migrated.harness.h1_surface decides it. SG-HARN-REGISTRATION-016 keeps the H1 macro declaration rule, and case harness_fixture_test::registration.fixture_macros decides that rule. The source clause's SG_BENCHMARK_CAPTURE macro name and sg::BenchmarkHandle type name are declaration and surface vocabulary for those requirements.
  ruling: "SG-HARN-REGISTRATION-016, SG-HARN-REGISTRATION-022, case harness_fixture_test::registration.fixture_macros, and case rdct_migrated_cases::migrated.harness.h1_surface decide the declaration and surface rules; the SG_BENCHMARK_CAPTURE macro name and sg::BenchmarkHandle type name add no requirement for unit 2."
- master_id: SG-HARN-EXECUTION-582
  unit: 0
  text: A raw-shaped address whose hex part is wider than sixteen digits shall stay raw-shaped and be refused
    at the leaf-match stage, ahead of any probe for that leaf, with one line in the standing origin, address,
    and message shape whose message reads `raw event code exceeds 16 hex digits`
  reason: SG-HARN-EXECUTION-582 keeps the raw-width refusal rule. Case counters_raw_event_test::raw.width_library checks the seventeen-digit leaf is refused at leaf-match with no probe opened. The source clause's raw event code exceeds 16 hex digits message text and 16 hex digit bound are the width-line wording for that refusal rule, exercised by the raw width scenarios in harness_raw_events_test.
  ruling: SG-HARN-EXECUTION-582 and case counters_raw_event_test::raw.width_library decide the raw-width refusal rule; the raw event code exceeds 16 hex digits message text and 16 hex digit bound add no requirement.
- master_id: SG-CNT-PROBE-001
  unit: 1
  text: "The lane shall carry a stand-alone program that opens one group of k copies of one general-purpose event and prints"
  reason: "The lane-carry fragment 1 of SG-CNT-PROBE-001 is the 041 phase action text about the stand-alone program that opens one group and prints; the lasting tool requirement is SG-CNT-PROBE-001 for unit 1."
  ruling: "Commit 79ca822d migrated the unit-1 phase action of SG-CNT-PROBE-001 SG-CNT-PROBE-001 and case rdct_product_cases::product.group_probe.standalone decide the stand-alone program rule."
- master_id: SG-CNT-PROBE-001
  unit: 2
  text: "The lane shall carry for each k from 1 to its cap"
  reason: "The lane-carry fragment 2 of SG-CNT-PROBE-001 is the 041 phase action text about each k from one to its cap; the lasting tool requirement is SG-CNT-PROBE-001 for unit 2."
  ruling: "Commit 79ca822d migrated the unit-2 phase action of SG-CNT-PROBE-001 SG-CNT-PROBE-001 and case rdct_product_cases::product.group_probe.standalone decide the per-k loop rule."
- master_id: SG-CNT-PROBE-001
  unit: 3
  text: "The lane shall carry the open result"
  reason: "The continuation fragment 'The lane shall carry the open result' of SG-CNT-PROBE-001 repeats the already-superseded action wording recorded at unit 0; the unit 0 disposition and its lasting requirement stand for unit 3."
  ruling: "The unit 0 superseded entry for SG-CNT-PROBE-001 and its cited lasting requirement and deciding case decide the continuation fragment 'The lane shall carry the open result'."
- master_id: SG-CNT-PROBE-001
  unit: 4
  text: "The lane shall carry `errno`"
  reason: "The continuation fragment 'The lane shall carry `errno`' of SG-CNT-PROBE-001 repeats the already-superseded action wording recorded at unit 0; the unit 0 disposition and its lasting requirement stand for unit 4."
  ruling: "The unit 0 superseded entry for SG-CNT-PROBE-001 and its cited lasting requirement and deciding case decide the continuation fragment 'The lane shall carry `errno`'."
- master_id: SG-CNT-PROBE-001
  unit: 5
  text: "The lane shall carry `time_enabled`"
  reason: "The continuation fragment 'The lane shall carry `time_enabled`' of SG-CNT-PROBE-001 repeats the already-superseded action wording recorded at unit 0; the unit 0 disposition and its lasting requirement stand for unit 5."
  ruling: "The unit 0 superseded entry for SG-CNT-PROBE-001 and its cited lasting requirement and deciding case decide the continuation fragment 'The lane shall carry `time_enabled`'."
- master_id: SG-CNT-PROBE-001
  unit: 6
  text: "The lane shall carry `time_running`"
  reason: "The continuation fragment 'The lane shall carry `time_running`' of SG-CNT-PROBE-001 repeats the already-superseded action wording recorded at unit 0; the unit 0 disposition and its lasting requirement stand for unit 6."
  ruling: "The unit 0 superseded entry for SG-CNT-PROBE-001 and its cited lasting requirement and deciding case decide the continuation fragment 'The lane shall carry `time_running`'."
- master_id: SG-CNT-PROBE-001
  unit: 7
  text: "The lane shall carry whether the group ran fully. *Verifier: the program builds with a C compiler and no project header"
  reason: "The continuation fragment 'The lane shall carry whether the group ran fully. *Verifier: the program builds with a C compiler and no project header' of SG-CNT-PROBE-001 repeats the already-superseded action wording recorded at unit 0; the unit 0 disposition and its lasting requirement stand for unit 7."
  ruling: "The unit 0 superseded entry for SG-CNT-PROBE-001 and its cited lasting requirement and deciding case decide the continuation fragment 'The lane shall carry whether the group ran fully. *Verifier: the program builds with a C compiler and no project header'."











- master_id: SG-HARN-EXECUTION-469
  unit: 22
  text: "`CONFIG_HZ` shall come from `/proc/config.gz`, then `/boot/config-$(uname -r)`, and the record"
  reason: "Superseded unit 22 of SG-HARN-EXECUTION-469 keeps the migrated clause that `CONFIG_HZ` comes from `/proc/config.gz`, then `/boot/config-$(uname -r)`. The acceptance script tools/noise/fwq_ftq_acceptance.sh implements that sourcing and records the value with its source; the acceptance use case names CONFIG_HZ among the fields every record carries, and no requirement record restates the fallback."
  ruling: "Unit 0 of SG-HARN-EXECUTION-469 rules the acceptance-run commands, and case rdct_migrated_cases::migrated.acceptance.commands decides them; the acceptance record fields stand in SG-HARN-EXECUTION-668. The sourcing clause lives in the lane script, so this row keeps the clause without claiming that a registry record states it."










































- master_id: SG-HARN-EXECUTION-083
  unit: 6
  text: "as the cited counter does (`Counter::Flags` and `Counter::OneK` in `counter.h`)"
  reason: "Superseded unit 6 of SG-HARN-EXECUTION-083 keeps the clause fragment 'as the cited counter does (`Counter::Flags` and `Counter::OneK` in `counter.h`)'. The fragment ties the user-counter flag rule to the two cited counter names; the rule stands in SG-HARN-EXECUTION-083 itself."
  ruling: "Case harness_user_counters_test::user.flag_join decides the user-counter flags rule that unit 6 fragments, so the clause needs no record of its own."








- master_id: SG-HARN-REPORTING-048
  unit: 4
  text: "the endpoint sample count, the pause-folded flag, the primary availability"
  reason: "Superseded unit 4 of SG-HARN-REPORTING-048 keeps the migrated fragment 'the endpoint sample count, the pause-folded flag, the primary availability'. These three names belong to the row field list that unit 0 of the same master states; the bf5dc442 text is unit 4's original."
  ruling: "Case harness_json_load_test::json.row_fields decides the row field set named by unit 4's fragment, and SG-HARN-REPORTING-048 states the set; the superseded row keeps the fragment reachable without adding a rule."
- master_id: SG-HARN-REPORTING-048
  unit: 8
  text: "the counter columns, the counter disclosure token, the label"
  reason: "Unit 8 of SG-HARN-REPORTING-048 keeps the fragment 'the counter columns, the counter disclosure token, the label'. SG-HARN-EXECUTION-135 owns the disclosure token, because the token governs how a folded thread discloses counter columns."
  ruling: "Case harness_threads_test::threads.fold_disclosed decides the counter disclosure rule that unit 8 names; SG-HARN-EXECUTION-135 carries it, so the fragment stands superseded here."
- master_id: SG-HARN-REPORTING-048
  unit: 14
  text: "the aggregate statistics of the row (PC-2)."
  reason: "Unit 14 of SG-HARN-REPORTING-048 keeps the fragment 'the aggregate statistics of the row (PC-2).' The fragment points at the aggregate statistics item of the row field list; unit 14 keeps the bf5dc442 provenance line."
  ruling: "Case harness_json_load_test::json.row_fields decides the row field set that unit 14's fragment lists, and SG-HARN-REPORTING-048 states the set with the aggregate statistics item."
- master_id: SG-HARN-REPORTING-049
  unit: 5
  text: "the time unit, the hide-repetition-rows flag, the pause-folded flag, the primary-is-cpu flag"
  reason: "Unit 5 of SG-HARN-REPORTING-049 keeps the fragment 'the time unit, the hide-repetition-rows flag, the pause-folded flag, the primary-is-cpu flag'. These four names are entry fields of the counter statistics block that unit 0 of the master states."
  ruling: "Case harness_json_load_test::json.counter_stats decides the counter statistics entry fields that unit 5 fragments, and SG-HARN-REPORTING-049 states the block."
- master_id: SG-HARN-REPORTING-049
  unit: 6
  text: "the hide-repetition-rows flag, the pause-folded flag, the primary-is-cpu flag"
  reason: "Unit 6 of SG-HARN-REPORTING-049 keeps the fragment 'the hide-repetition-rows flag, the pause-folded flag, the primary-is-cpu flag'. The fragment repeats three entry flags of unit 5 with the time unit omitted; unit 6 traces the flags text to bf5dc442."
  ruling: "Case harness_json_load_test::json.counter_stats decides the entry flags that unit 6 of SG-HARN-REPORTING-049 names, so the row carries provenance and no separate rule."


- master_id: SG-HARN-REPORTING-048
  unit: 3
  text: "the endpoint sample count, the pause-folded flag"
  reason: "Unit 3 of SG-HARN-REPORTING-048 keeps the fragment 'the endpoint sample count, the pause-folded flag'. Unit 4 of the same master continues the list with the primary availability field; unit 3 keeps the bf5dc442 provenance of its clause text."
  ruling: "Case harness_json_load_test::json.row_fields decides the endpoint sample count and the pause-folded flag named by unit 3; SG-HARN-REPORTING-048 states the full row field set."


- master_id: SG-HARN-REPORTING-048
  unit: 5
  text: "the pause-folded flag, the primary availability"
  reason: "Unit 5 of SG-HARN-REPORTING-048 keeps the fragment 'the pause-folded flag, the primary availability'. Both names already stand in the row field list of unit 4; the fragment records how the master sentence split across units."
  ruling: "Case harness_json_load_test::json.row_fields decides the pause-folded flag and primary availability that unit 5 lists, and SG-HARN-REPORTING-048 carries the set."
- master_id: SG-HARN-REPORTING-048
  unit: 9
  text: "the counter disclosure token, the label"
  reason: "Unit 9 of SG-HARN-REPORTING-048 keeps the fragment 'the counter disclosure token, the label'. Unit 8 of the same master carries the fuller list with the counter columns; unit 9 traces its clause text to bf5dc442."
  ruling: "Case harness_json_load_test::json.row_fields decides the counter disclosure token and label that unit 9 names; the disclosure rule itself stands in SG-HARN-EXECUTION-135."

- master_id: SG-HUNT-BUDGETS-060
  unit: 2
  text: "one footer block that names `Refs: the requirement` and then `Approved-by: OmO`, in that order."
  reason: "Unit 2 of SG-HUNT-BUDGETS-060 keeps the fragment 'one footer block that names `Refs: the requirement` and then `Approved-by: OmO`, in that order.' The fragment fixes the commit footer order; the footer rule stands in SG-FND-PROSE-025; the budgets master carries no footer rule."
  ruling: "Case rdct_migrated_cases::migrated.commit.footer decides the footer block that unit 2 of SG-HUNT-BUDGETS-060 quotes, and SG-FND-PROSE-025 states the rule."

- master_id: SG-HARN-REPORTING-048
  unit: 11
  text: "the complexity fit fields"
  reason: "Unit 11 of SG-HARN-REPORTING-048 keeps the fragment 'the complexity fit fields'. The fragment names the complexity-fit item at the end of the row field list."
  ruling: "Case harness_json_load_test::json.row_fields decides the complexity fit fields of unit 11; SG-HARN-REPORTING-048 states the row field set they belong to."




- master_id: SG-HARN-EXECUTION-448
  unit: 9
  text: "the 12 series figures `sampleCount`, `minValue`, `medianValue`, `meanValue`, `p90Value`, `p99Value`, `p999Value`, `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 9 of SG-HARN-EXECUTION-448 keeps the full list of the 12 series figures, from `sampleCount` through `droppedSamples`. The jitter window record states the schema; the list shrinks across the following units as the master sentence splits."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the console series figures that unit 9 lists, and SG-HARN-EXECUTION-461.1 carries the schema."
- master_id: SG-HARN-EXECUTION-448
  unit: 10
  text: "`minValue`, `medianValue`, `meanValue`, `p90Value`, `p99Value`, `p999Value`, `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 10 of SG-HARN-EXECUTION-448 keeps the series list from `minValue` through `droppedSamples`; `sampleCount` heads unit 9. The fragment is one split of the 12-figure schema sentence."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the console figures that unit 10 names, and SG-HARN-EXECUTION-461.1 holds the schema field rule."
- master_id: SG-HARN-EXECUTION-448
  unit: 11
  text: "`medianValue`, `meanValue`, `p90Value`, `p99Value`, `p999Value`, `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 11 of SG-HARN-EXECUTION-448 keeps the series list from `medianValue` through `droppedSamples`, dropping `sampleCount` and `minValue` that units 9 and 10 already carry."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the figures from `medianValue` that unit 11 lists, and SG-HARN-EXECUTION-461.1 states the series schema."
- master_id: SG-HARN-EXECUTION-448
  unit: 12
  text: "`meanValue`, `p90Value`, `p99Value`, `p999Value`, `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 12 of SG-HARN-EXECUTION-448 keeps the series list from `meanValue` through `droppedSamples`; three figures precede it in units 9 through 11."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the console figures named by unit 12, and the series schema stands in SG-HARN-EXECUTION-461.1."
- master_id: SG-HARN-EXECUTION-448
  unit: 13
  text: "`p90Value`, `p99Value`, `p999Value`, `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 13 of SG-HARN-EXECUTION-448 keeps the series list from `p90Value` through `droppedSamples`. The percentile figures run through `droppedSamples` in this split of the schema sentence."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the percentile run that unit 13 quotes, and SG-HARN-EXECUTION-461.1 carries the schema field rule."
- master_id: SG-HARN-EXECUTION-448
  unit: 14
  text: "`p999Value`, `p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 14 of SG-HARN-EXECUTION-448 keeps the series list from `p999Value` through `droppedSamples`, five figures into the 12-figure schema."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the figures that unit 14 names, and the schema stands in SG-HARN-EXECUTION-461.1."
- master_id: SG-HARN-EXECUTION-448
  unit: 15
  text: "`p9999Value`, `maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 15 of SG-HARN-EXECUTION-448 keeps the series list from `p9999Value` through `droppedSamples`. Only four figures remain at this split."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the four trailing figures of unit 15, and SG-HARN-EXECUTION-461.1 states their schema."
- master_id: SG-HARN-EXECUTION-448
  unit: 16
  text: "`maxValue`, `noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 16 of SG-HARN-EXECUTION-448 keeps the series list from `maxValue` through `droppedSamples`; `noisePercent`, `seriesRuntimeNs`, and `droppedSamples` end the split."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the maxValue-led list of unit 16, and the schema stands in SG-HARN-EXECUTION-461.1."
- master_id: SG-HARN-EXECUTION-448
  unit: 18
  text: "`noisePercent`, `seriesRuntimeNs` and `droppedSamples`"
  reason: "Superseded unit 18 of SG-HARN-EXECUTION-448 keeps the closing list `noisePercent`, `seriesRuntimeNs` and `droppedSamples`; the three figures end the 12-figure schema."
  ruling: "Case harness_jitter_window_test::jitter.series_console decides the closing figures of unit 18, and SG-HARN-EXECUTION-461.1 carries the series schema."
- master_id: SG-HARN-EXECUTION-380
  unit: 1
  text: "an `example_run` entry"
  reason: "Unit 1 of SG-HARN-EXECUTION-380 keeps the fragment 'an `example_run` entry'. The example-run entry belongs to the main page report shape; the execution master carries no example-run entry."
  ruling: "Case foundation_docs::mainpage.report_shape_ci decides the example-run entry that unit 1 names, and SG-DOC-MAINPAGE-034 states the shape."





- master_id: SG-HARN-EXECUTION-035.1
  unit: 1
  text: "the library version and the build type"
  reason: "Unit 1 of SG-HARN-EXECUTION-035.1 keeps the fragment 'the library version and the build type'. The two names are console context lines of the harness; the original clause text traces to daeb47a7."
  ruling: "Case rdct_product_cases::product.console.context_lines decides the context lines that unit 1 lists, and SG-HARN-EXECUTION-035.1 states the rule."

- master_id: SG-HARN-EXECUTION-430
  unit: 1
  text: "the unsupported reasons"
  reason: "Unit 1 of SG-HARN-EXECUTION-430 keeps the fragment 'the unsupported reasons'. The unsupported-host reason line belongs to the topdown run record; the original clause text traces to 48996b4f."
  ruling: "Case harness_topdown_run_test::tdrun.an_unsupported_host_prints_one_line_and_keeps_the_status decides the unsupported-host line that unit 1 names, and SG-HARN-EXECUTION-424 carries it."
- master_id: SG-HARN-TOPOLOGY-066
  unit: 3
  text: "the optional `group` key of the context record"
  reason: "Unit 3 of SG-HARN-TOPOLOGY-066 keeps the fragment 'the optional `group` key of the context record'. The optional group key belongs to the split child that carries the context record rule."
  ruling: "Case rdct_product_cases::product.report.group_key decides the group key that unit 3 names, and SG-HARN-TOPOLOGY-066.1 states the rule."











- master_id: SG-HARN-EXECUTION-430
  unit: 3
  text: "the names, the levels"
  reason: "Unit 3 of SG-HARN-EXECUTION-430 keeps the fragment 'the names, the levels'. The node names and levels stand in the topdown run record."
  ruling: "Case harness_topdown_run_test::tdrun.the_node_figure_stands_in_the_record decides the node figure that unit 3 lists, and SG-HARN-EXECUTION-416 carries it."
- master_id: SG-HARN-EXECUTION-430
  unit: 4
  text: "the source record"
  reason: "Unit 4 of SG-HARN-EXECUTION-430 keeps the fragment 'the source record'. Eight provenance commits carry the original text of this clause: 95c6732c, b85dd603, 18f1a630, 36bc06e5, afc6a894, b1d5d3a1, 8809ab68, and 48996b4f."
  ruling: "Case harness_topdown_run_test::tdrun.the_node_figure_stands_in_the_record decides the node figure rule that unit 4's source record feeds, and SG-HARN-EXECUTION-416 carries it."





- master_id: SG-HUNT-BUDGETS-060
  unit: 4
  text: "a title of 50 characters or fewer"
  reason: "Unit 4 of SG-HUNT-BUDGETS-060 keeps the fragment 'a title of 50 characters or fewer'. The title length bound governs prose form; four provenance commits carry its original text: 2055fb54, b1975200, 2cc92541, and b5b264ae."
  ruling: "Case prose_gate_fixtures::commit.title_form decides the commit title bound that unit 4 quotes, and SG-FND-PROSE-009 states it."

- master_id: SG-CNT-PROBE-032
  unit: 5
  text: "No console line of the audit point shall change its bytes, the hunt refusal text of `source/harness/detail/hunt_selection.hpp:71-79` included, which `contracts/hunt-cli.md` pins (D-3)."
  reason: "The no-console-line-byte-change clause repeats the refusal-byte obligation already carried for this master under the current refusal record, and the hunt_selection.hpp and hunt-cli.md locations are source provenance that the deciding case does not read by path."
  ruling: "SG-CNT-PROBE-032.3 and case harness_hunt_cli_test::cli.list_file_refusals decide the hunt refusal-line bytes; the source path and contract path citations add no separate requirement."
- master_id: SG-HARN-TOPOLOGY-018
  unit: 6
  text: "A family that carries several context counts shall stop the process the same way (Clarifications Q-4)."
  reason: "The family-multiple-context-counts clause repeats the split-fragment text already carried for this master; the fit refusal stands in SG-HARN-TOPOLOGY-018, the batch check stands in its own current record, and the clarifications citation adds no demand."
  ruling: "SG-HARN-TOPOLOGY-018 and case harness_cli_placement_test::topology.fit_refusal decide the pre-start fit refusal; the clarifications citation adds no obligation."
- master_id: SG-HARN-TOPOLOGY-036
  unit: 9
  text: "An unknown flag shall keep the standing unknown-option behavior (Clarifications Q-3, plan decision R-07)."
  reason: "The unknown-flag clause repeats the unknown-option behavior already superseded for this master; SG-HARN-EXECUTION-230 states that behavior and the clarifications and plan citations add no demand."
  ruling: "SG-HARN-EXECUTION-230 and case harness_cli_sources_test::cli.unknown_name decide the standing unknown-option refusal; the citations add no separate requirement."
- master_id: SG-HUNT-CORE-021
  unit: 6
  text: "Each benchmark entry shall carry a `hunt` object: events (address, rate, cv, noisy, multiplexed, rank or null) and skipped (address, Availability kind) (D-17)."
  reason: "The benchmark-entry hunt-object clause repeats the key inventory already superseded for this master; the key list is the report schema decided by the hunt key case and adds no separate rule."
  ruling: "Case harness_hunt_json_test::json.hunt_keys decides SG-HUNT-CORE-021 and its run and entry hunt key schema; the key inventory adds no separate obligation."
- master_id: SG-HUNT-CORE-211
  unit: 9
  text: "A unit shall gain a field for it."
  reason: "The unit-gain-field clause repeats the splitter tail already superseded for this master: it is part of the no-public-record-field rule, and catalog entry fields are not the harness public record surface; the lasting identity and selection rule stands in SG-HUNT-CORE-211 for unit 9."
  ruling: "SG-HUNT-CORE-211 and case harness_hunt_topdown_test::topdown.asks_level_only decide the one-identity-selection-table rule; the split fragment adds no public field exception."
- master_id: SG-HUNT-CORE-221
  unit: 4
  text: "The header comment of `writeEntryHunt` (`source/harness/json_report.cpp:569-572`) states that no key of the node is ever absent, and that comment shall move with the rule."
  reason: "The header-comment clause repeats the comment-maintenance text already superseded for this master; the lasting key-presence rule stands in SG-HUNT-CORE-221 and the loader rule in SG-HUNT-CORE-223, so the comment words add no separate behavior."
  ruling: "Cases harness_hunt_json_test::json.area_after_delta and harness_hunt_json_test::json.round_trip decide SG-HUNT-CORE-221 and SG-HUNT-CORE-223; the comment maintenance carries no separate obligation."
- master_id: SG-HARN-TOPOLOGY-047
  unit: 7
  text: "The row shall carry the shape `--compare-rules` keeps"
  reason: "The shape clause is the splitter tail of the no-environment-source sentence: SG-HARN-TOPOLOGY-047 states the `--group-layout` row carries no environment source, and the `--compare-rules` row shape is the existing option cited as its model. The cited option supplies that model shape."
  ruling: "SG-HARN-TOPOLOGY-047 and case harness_group_cli_test::topology.group_option decide the no-environment-source option row; the cited compare-rules shape adds no obligation."
- master_id: SG-HUNT-BUDGETS-062
  unit: 1
  text: "The repository shall hold acceptance or approval text that names a person as the approver"
  reason: "The acceptance-or-approval-text fragment is the splitter tail of the master prohibition: the word no governs ruling, acceptance and approval text, while SG-HUNT-BUDGETS-062 states the repository holds no ruling, acceptance or approval text that names a person as the approver; the fragment adds no positive demand."
  ruling: "SG-HUNT-BUDGETS-062 keeps the full prohibition with its retained approval lane step; the split fragment carries no separate requirement."
- master_id: SG-HARN-EXECUTION-618
  unit: 0
  text: "The first pass shall run at the candidate head"
  reason: >-
    The db4c6823 process row recorded the candidate-head first pass and the
    squashed-tip second pass, including covered trees, pinned shapes, carried
    figures and per-row fields; commit 12d01dcb moved those report checks into
    current registry records SG-HARN-EXECUTION-631 through 635 and 639.
  ruling: >-
    Commit 12d01dcb migrated the acceptance-report obligations; cases
    rdct_migrated_cases::migrated.acceptance.first_pass,
    migrated.acceptance.second_pass, migrated.acceptance.carried_figure,
    migrated.acceptance.pinned_count, migrated.acceptance.pinned_shape and
    migrated.acceptance.step_exit decide the surviving records.
- master_id: SG-CNT-PROBE-046
  unit: 0
  text: "The local acceptance commands shall pass on the squashed head: `cmake -P cmake/lint.cmake`, `cmake -P cmake/spell.cmake`, `tools/docs/example_drift.py`, `tools/prose/prose_gate.py --base origin/master`, and `tools/dbc/dbc_pair_gate.py`."
  reason: >-
    The db4c6823 process row required the five local gate command lines at the
    squashed head; the existing superseded ruling for SG-HARN-EXECUTION-513
    unit 1 records those command lines as the branch-time check list.
  ruling: >-
    SG-HARN-EXECUTION-513 remains decided by
    foundation_docs::naming.hard_gate_list, and the prose gate scope remains in
    SG-FND-PROSE-007; the command list adds no separate durable requirement.
- master_id: SG-HARN-COMPARISON-035
  unit: 0
  text: "The phase shall measure the gain of the widen at the final squashed head against the pre-change example at the branch base, on this host, with the same binary target, the same cpu set and the same run count in each shape."
  reason: >-
    The db4c6823 process row asked for a one-time widen-gain measurement and
    comparison against the 17.6 estimate, the 92 reading and the ring sweep
    rows; commit c9187ba3 landed the actual widen as .gapCount = 4096 in the
    example and README pair, while SG-HARN-COMPARISON-034 states the lasting
    widen rule and SG-HARN-COMPARISON-024 holds the branch allowance.
  ruling: >-
    Commit c9187ba3 supplies the widen landing; the historical gain readings
    have no deciding case and add no requirement beyond SG-HARN-COMPARISON-034
    and SG-HARN-COMPARISON-024.
- master_id: SG-HARN-EXECUTION-470
  unit: 0
  text: "A script shall record the acceptance runs"
  reason: >-
    The db4c6823 process row required a script to record acceptance runs with
    no CI gate, a quickstart link on every record, and local counts, host and
    kernel in the pull-request body; existing superseded rulings for
    SG-HARN-REPORTING-224 units 1-3 treat the quickstart back-link as branch
    bookkeeping, and the surviving local counts, host and kernel field rule is
    current registry record SG-HARN-EXECUTION-668.
  ruling: >-
    SG-HARN-EXECUTION-668 in datamodel/requirements/harness/execution.yaml and
    case rdct_migrated_cases::migrated.acceptance.local_fields decide the local
    counts, host and kernel rejection rule; the script and quickstart-link
    clauses remain branch artifacts.
- master_id: SG-HARN-EXECUTION-591
  unit: 0
  text: "Local acceptance at the squashed head on this host shall carry: the full suite, the coverage gate (100 percent lines, branch shortfall at most the standing allowance of 21, at most 84 markers"
  reason: >-
    The db4c6823 process row listed the squashed-head local acceptance
    snapshot: full suite, coverage gate values, sanitizers and analyzers, and
    the two-column raw run with the host CPU family and model. The lasting
    coverage and exclusion rules are SG-HARN-COMPARISON-024 and
    SG-HARN-COMPARISON-040 units 6-7, where commit f1781471 added no LCOV_EXCL
    marker and no ignore-error class; the remaining run snapshot is branch
    acceptance evidence.
  ruling: >-
    SG-HARN-COMPARISON-024 and SG-HARN-COMPARISON-040 with commit f1781471
    decide the standing coverage and exclusion rules, while current local
    acceptance process rows SG-HARN-COMPARISON-032 and SG-HARN-COMPARISON-037
    govern the lane run; no record pins the 84-marker snapshot or a host raw
    run.
- master_id: SG-RDCT-REQ-041
  unit: 0
  text: "The repository shall require a four-answer review before a requirement reaches approved, implemented, or verified."
  reason: >-
    Constitution amendment 3.3.0 defines requirements without state and retires
    the four-answer approval review rule for requirement records.
  ruling: >-
    Case rdct_store_gate::store_no_state decides the state-free rule in
    SG-RDCT-REQ-041.
- master_id: SG-RDCT-REQ-041
  unit: 1
  text: "Every approval entry carries scope, decidable, sourced, and cited fields set to pass."
  reason: >-
    Constitution amendment 3.3.0 removes approval state from requirement
    records, so the old approval-ledger criteria no longer describe a
    requirement.
  ruling: >-
    Case rdct_store_gate::store_no_state decides the state-field rejection
    criteria in SG-RDCT-REQ-041.
- master_id: SG-RDCT-REQ-024
  unit: 2
  text: "tests, and review state."
  reason: >-
    Constitution amendment 3.3.0 removes requirement state and review, so the
    matrix no longer reports review state.
  ruling: >-
    Case rdct_store_gate::matrix_fields decides the revised traceability matrix
    fields of SG-RDCT-REQ-024.
