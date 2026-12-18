# Tasks: RDCT Upgrade

**Input**: Design documents from `specs/055-rdct-upgrade/`

**Prerequisites**: `spec.md`, `plan.md`, `data-model.md`, `contracts/`, `research.md`, `quickstart.md`

**Tests**: Every task names a requirement and a verifier. Test tasks precede the code tasks they gate.

## Phase 1: Governance and scaffolding

- [x] T001 Amend the constitution for RDCT. (SG-RDCT-REQ-035)
  Files: `.specify/memory/constitution.md`. Verify: the footer names 3.0.0.
- [x] T002 Update the root `AGENTS.md` routing. (SG-RDCT-REQ-016)
  Files: `AGENTS.md`. Verify: `grep -n rdct AGENTS.md`.
- [x] T003 Add `datamodel/requirements/AGENTS.md`. (SG-RDCT-REQ-017)
  Files: that path. Verify: the file names EARS and IDs.
- [x] T004 Add `datamodel/views/AGENTS.md` and design rationale guidance. (SG-RDCT-REQ-017)
  Files: those paths. Verify: the files name provenance and rationale.
- [x] T005 Add `test/AGENTS.md` and `tools/rdct/AGENTS.md`. (SG-RDCT-REQ-017)
  Files: those paths. Verify: the files name test links and queries.

## Phase 2: Schemas

- [x] T006 Add the requirement schema. (SG-RDCT-REQ-002)
  Files: `datamodel/schemas/requirement.schema.json`. Verify: the schema loads.
- [x] T007 Add the use-case schema. (SG-RDCT-REQ-003)
  Files: `datamodel/schemas/usecase.schema.json`. Verify: the schema loads.
- [x] T008 Add the design-view schema. (SG-RDCT-REQ-004)
  Files: `datamodel/schemas/design-view.schema.json`. Verify: the schema loads.
- [x] T009 Add the design-rationale schema. (SG-RDCT-REQ-005)
  Files: `datamodel/schemas/design-rationale.schema.json`. Verify: the schema loads.
- [x] T010 Add the test-inventory schema. (SG-RDCT-REQ-006)
  Files: `datamodel/schemas/test-inventory.schema.json`. Verify: the schema loads.
- [x] T011 Retire the disposition schema. (SG-RDCT-REQ-007)
  Retired with the disposition concept; SG-RDCT-REQ-007 now requires rejection of an unknown requirement field.

## Phase 3: Tools and database

- [x] T012 Write `tools/rdct/rdct_db.py`. (SG-RDCT-REQ-011)
  Files: the module. Verify: the module builds the database.
- [x] T013 Write `tools/rdct/rdct_validate.py`. (SG-RDCT-REQ-018)
  Files: the module. Verify: the validator prints named checks.
- [x] T014 Write `tools/rdct/rdct_hierarchy.py`. (SG-RDCT-REQ-021)
  Files: the module. Verify: the named structural checks run.
- [x] T015 Write `tools/rdct/rdct_usecases.py`. (SG-RDCT-REQ-022)
  Files: the module. Verify: the set equality check runs.
- [x] T016 Write `tools/rdct/rdct_baseline.py`. (SG-RDCT-REQ-032)
  Files: the module. Verify: the baseline capture and check run.
- [x] T017 Write `tools/rdct/rdct_trace.py`. (SG-RDCT-REQ-024)
  Files: the module. Verify: the matrix writes CSV and JSON.
- [x] T018 Write `tools/rdct/rdct_prose.py`. (SG-RDCT-REQ-034)
  Files: the module. Verify: the prose checks run.
- [x] T019 Write `tools/rdct/rdct_design.py`. (SG-RDCT-REQ-029)
  Files: the module. Verify: the design checks run.
- [x] T020 Write `tools/rdct/rdct`. (SG-RDCT-REQ-014)
  Files: the wrapper. Verify: each command prints help.
- [x] T021 Retire the migration module. (SG-RDCT-REQ-008)
  No file remains; the migration concept was deleted and the store is hand-authored.

## Phase 4: Migration and corpus

- [x] T022 Retire the migration parity report. (SG-RDCT-REQ-008)
  The migration concept was deleted; no parity report exists.
- [x] T023 Generate use cases from the stories. (SG-RDCT-REQ-039)
  Files: `datamodel/requirements/usecases/`. Verify: the use-case validator runs.
- [x] T024 Generate the test inventory. (SG-RDCT-REQ-019)
  Files: `datamodel/requirements/test_inventory.yaml`. Verify: 218 entries cover 217 live CTest names, including `rdct_ears_form`.
- [x] T025 Generate the baseline error file. (SG-RDCT-REQ-032)
  Files: the baseline JSON. Verify: the file loads.
- [x] T026 Generate views by area. (SG-RDCT-REQ-026)
  Files: `datamodel/views/`. Verify: each `.puml` carries provenance.
- [x] T027 Generate design rationale by area. (SG-RDCT-REQ-028)
  Files: `datamodel/design_rationale/`. Verify: each record names requirements.
- [x] T028 Generate the roots manifest. (SG-RDCT-REQ-030)
  Files: `roots.yaml`. Verify: every requirement and usecase root is listed.

## Phase 5: Build and gate integration

- [x] T029 Add `cmake/rdct.cmake`. (SG-RDCT-REQ-011)
  Files: `CMakeLists.txt` and the module. Verify: the target builds.
- [x] T030 Register the RDCT CTest entries. (SG-RDCT-REQ-018)
  Files: `cmake/rdct.cmake`. Verify: `ctest -N` lists them.
- [x] T031 Add the `rdct-gate` CI job. (SG-RDCT-REQ-033)
  Files: `.github/workflows/ci.yml`. Verify: the job runs the CLI.
- [x] T032 Add the `review-traceability` gate. (SG-RDCT-REQ-035)
  Files: `.specify/workflows/speckit/workflow.yml`. Verify: the gate follows implement.

## Phase 6: Templates and docs

- [x] T033 Update the spec template. (SG-RDCT-REQ-036)
  Files: `spec-template.md`. Verify: no `FR-001` placeholder remains.
- [x] T034 Update the plan template. (SG-RDCT-REQ-029)
  Files: `plan-template.md`. Verify: the template names `.puml` views.
- [x] T035 Update the tasks template. (SG-RDCT-REQ-014)
  Files: `tasks-template.md`. Verify: the template names `Files`, `FR`, `RED`, and `Verify`.
- [x] T036 Add `docs/pages/rdct.md`. (SG-RDCT-REQ-014)
  Files: the page and README. Verify: the page lists the CLI commands.

## Phase 7: Validation and closeout

- [x] T037 Run the prose gate on the new artifacts. (SG-RDCT-REQ-034)
  Files: new Markdown and YAML. Verify: zero errors.
- [x] T038 Run the RDCT validators. (SG-RDCT-REQ-018)
  Files: build. Verify: `rdct verify` exits zero against the baseline.
- [x] T039 Run the full CTest suite. (SG-RDCT-REQ-014)
  Files: build. Verify: every entry passes.
- [x] T040 Run the default build. (SG-RDCT-REQ-011)
  Files: build. Verify: the `rdct_db` target and the build exit zero.
- [x] T041 Run the release build. (SG-RDCT-REQ-001)
  Files: build. Verify: static analysis reports no new finding.
- [x] T042 Commit the feature. (SG-RDCT-REQ-038)
  Files: changed paths. Verify: `git status` is clean and CI is green.

## Phase 8: Owner rules

- [x] T043 Add SG-RDCT-REQ-042 and the coverage gate. (SG-RDCT-REQ-042)
  Files: `datamodel/requirements/rdct/requirements.yaml`, `cmake/rdct.cmake`. Verify: `rdct coverage --require 100`.
- [x] T044 Add SG-RDCT-REQ-043 and the spec-reference check. (SG-RDCT-REQ-043)
  Files: the requirement store and `rdct_validate.py`. Verify: `rdct validate` reports no REQ-SPECREF.

- [x] T045 Add SG-RDCT-REQ-044 and the no-exemption check. (SG-RDCT-REQ-044)
  Files: the requirement store and `rdct_validate.py`. Verify: `rdct coverage --require 100`.

## Phase 9: Quality ratchet

- [x] T053 Run a decidability audit of the 15 program-tier records: 7 block, 7 architecture, and 1 program. Evidence: 8 of 15 decidable as cited, 7 need a product verifier or the T061 flag; note in `converge.md`.
- [x] T054 Run the per-area decidability audit starting with counters and harness. Evidence: per-area verdicts in `converge.md`; the 1,937-record table is the pre-merge snapshot.
- [x] T046 Split multi-obligation statements in the counters area. Evidence: all 324 counters records carry at most one shall clause; `check_ears.py` exits 0 and reports 1,632/1,632 conform with 0 EARS-SHALL findings. The single 055 commit carries the split. The baseline-shrink clause is superseded by SG-RDCT-REQ-032, which keeps no baseline file.
- [x] T047 Split multi-obligation statements in the harness area. Evidence: all 803 harness records carry at most one shall clause; `check_ears.py` exits 0 and reports 1,632/1,632 conform with 0 EARS-SHALL findings. The single 055 commit carries the split.
- [x] T048 Split multi-obligation statements in the hunter area. Evidence: all 164 hunter records carry at most one shall clause; `check_ears.py` exits 0 and reports 1,632/1,632 conform with 0 EARS-SHALL findings. The single 055 commit carries the split.
- [x] T049 Split multi-obligation statements in the docs area. Evidence: 0 multi-obligation docs records among 73 docs records at the current store.
- [x] T050 Split multi-obligation statements in the foundation area. Evidence: foundation scope has 0 EARS findings after the docs/foundation rewrite; 102 foundation records decided.
- [x] T051 Split multi-obligation statements in the vendored area. Evidence: all 108 vendored records carry at most one shall clause; `check_ears.py` exits 0 and reports 1,632/1,632 conform with 0 EARS-SHALL findings. The single 055 commit carries the split.
- [x] T052 Split multi-obligation statements in the rdct area. Evidence: 0 multi-obligation rdct records at tree 2060b8d0.

- [x] T055 Remove the one-shot citation promotion. (SG-RDCT-REQ-042)
  No `promote_citations.py` exists; `rdct_coverage.py` reports 100 percent.

- [x] T056 Delete the migration concept and replace legacy-document references with requirement records. (SG-RDCT-REQ-043)

- [x] T057 Remove spec provenance from the schema, registry headers, register, ledgers, records, use cases, and SG-RDCT-REQ-010. (SG-RDCT-REQ-010)
  Files: `datamodel/schemas/requirement.schema.json`, `datamodel/requirements/`. Verify: `REQ-SPECREF` is zero over every YAML file in `datamodel/requirements/`.
- [x] T058 Rewrite the 15 fragment endings and 3 meta statements into obligations. One area per commit. Evidence: 0 fragment endings remain in 2,648 statements.

- [x] T059 Regenerate test_inventory.yaml from the live CTest list. Add the 12 RDCT names and the two counters names. Remove the templated parent name and repoint its records. Verify against `ctest -N`. Evidence: 218 entries cover 217 live CTest names, including `rdct_ears_form`. The EARS checker reports 26 conforming records.

- [x] T060 Land the EARS schema phase A. Add the YAML grammar, record schema, examples, `check_ears.py`, and `systems.yaml`. Label the local tightenings in `contracts/ears-grammar.md`. Add `jsonschema`, add `rdct_ears_form`, and pin 7,727 findings. Add two system registry golden cases.

## Phase 10: EARS conformance

- [x] T061 Mark statements that cannot be rewritten safely as `[NEEDS CLARIFICATION]` and publish the count. Evidence: 0 statements carry the marker; `check_ears.py` exits 0 and reports 1,551/1,551 conform with 0 findings, so no statement needed the flag. Published count: 0. The store layout is unchanged.

## Phase 11: Proof focus

- [x] T066 Add the PROOF-FOCUS ratchet for the maximum and total citations per record. Evidence: `rdct_deciding.py` exits 0 and reports 0 findings; it enforces `MAX_FAN_IN = 3` on `relationships.verified_by` and on case fan-in. Fresh counts: 1,551 records, 1,638 citations, maximum 3 per record (1,480 at one, 55 at two, 16 at three), maximum 3 records per case. Each record has one `verification.deciding`. The task's one-verifier wording is superseded by SC-003, which caps a record at three cases.

## Phase 12: EARS block decision

- [x] T067 Choose option B: derive the EARS clauses from the statement at check time; no stored block remains. Evidence: `datamodel/schemas/ears.schema.yaml` has no `ears` property; `check_ears.py` emits no EARS-CLAUSE finding (the literal appears only in the self-test filter); `datamodel/requirements/ears_baseline.txt` is absent; `check_ears.py` exits 0 over 1,632 records, so the grammar self-test passes. The store repairs are complete under T046-T051.

## Phase 13: Convergence

- [ ] T068 Match lane terms on whole words and require a head-only fact for `one_time_head` per prompt3 Part 2.1 and prompt4 Part 2.2 (contradicts). CRITICAL: the gate fails open while `sha` matches `shall`.
  Files: `test/rdct_store_gate.py` (`LANE_STEPS`, `process_row_issue`), `test/fixtures/process_subjects/good.yaml`, `test/fixtures/process_subjects/bad.yaml`.
  Requirement: SG-RDCT-REQ-018; add a gate record for the lane allow list if the store has none. Verify: a fixture row with `lane_step: one_time_head` and the text `The tool shall print X` fails; a row with the word `shall` alone fails; the `one_time_head` rows with no whole word head, SHA, or commit fail; the review counts 223 such rows; `ctest -R '^rdct_store_gate$'` exits zero after the rewrite. Do not widen `LANE_STEPS`.

- [ ] T069 Restore every process-row statement in `specs/055-rdct-upgrade/process-requirements.yaml` to its `db4c6823` text, then classify each row again per prompt4 Part 2.1 (contradicts). CRITICAL: 622 statements differ today, and 463 start `At the final commit`.
  Files: `specs/055-rdct-upgrade/process-requirements.yaml`; source `git show db4c6823:specs/055-rdct-upgrade/process-requirements.yaml`.
  Requirement: each row ID, for example SG-HARN-EXECUTION-125.6. Verify: every statement equals the `db4c6823` text, or the pull request lists the row and the reason for the edit; `ctest -R '^rdct_store_gate$'` exits zero.

- [ ] T070 Move every process row whose subject is a tool, gate, script, example, CI job, document cap, or test rule into `datamodel/requirements/` as an EARS requirement per prompt3 Part 2.2 and prompt4 Part 2.3 (missing). CRITICAL: rows such as SG-HUNT-BUDGETS-035 still start `The lane shall`.
  Files: `specs/055-rdct-upgrade/process-requirements.yaml`; `datamodel/requirements/hunter/budgets.yaml`; `datamodel/requirements/rdct/requirements.yaml`; `datamodel/requirements/harness/execution.yaml`; `datamodel/requirements/harness/comparison.yaml`; `datamodel/requirements/harness/reporting.yaml`.
  Requirement: SG-HUNT-BUDGETS-035, SG-HUNT-BUDGETS-044, SG-HUNT-BUDGETS-044.1, SG-HUNT-BUDGETS-049, SG-RDCT-REQ-037, SG-HARN-EXECUTION-184.2, SG-HARN-COMPARISON-003, SG-HARN-EXECUTION-298, SG-HUNT-BUDGETS-029, SG-HARN-REPORTING-195. Write each behavior as `When <condition>, the <gate or tool> shall fail` where the clause states a gate result. Verify: `rg '^(The lane|The run) ' datamodel/requirements/hunter/budgets.yaml` prints nothing; `rdct verify-run` reports 100 percent; the process store holds no row whose statement names a repository path, a command option, an exit status, or a printed message.

- [ ] T071 Replace each template manual note in `specs/055-rdct-upgrade/obligation-ledger.yaml` with a note that quotes the clause words and the target words, and make `tools/rdct/rdct_obligations.py` reject the template and a missing clause noun per prompt3 Part 3.2 and prompt4 Part 3.2 (contradicts). CRITICAL: all 1,707 `manual` rows use the same template.
  Files: `specs/055-rdct-upgrade/obligation-ledger.yaml`, `tools/rdct/rdct_obligations.py`.
  Requirement: the `manual` rows, for example SG-HARN-EXECUTION-356, SG-HARN-TOPOLOGY-036, SG-HARN-EXECUTION-546. Verify: the gate fails a note that starts `The source clause maps to`; it fails a note that lacks a literal, number, option, file name, or domain noun from the clause; `ctest -R rdct_obligations` exits zero after the rewrite.

- [ ] T072 Restore the `skipped groups` and `affinity change` items to SG-HARN-REPORTING-185 and test all seven disclosures inside the `jitter.disclosure` case scope per prompt3 Part 5.1 and prompt4 Part 3.3 (contradicts). CRITICAL: the statement lost two items, and the case checks four of the seven.
  Files: `datamodel/requirements/harness/reporting.yaml`, `test/source/harness_jitter_window_test.cpp`, `source/harness/report.cpp`.
  Requirement: SG-HARN-REPORTING-185. Verify: the statement names the probe cpus, loop period, threshold, dropped gaps, skipped groups, affinity change, and kept-gap basis; the case fails when any one print is removed; `ctest -R harness_jitter_window` exits zero.

- [ ] T073 Make `rdct verify-run` fail when a declared inventory case has no function or case block, and add a marker-only fixture per prompt4 Part 1.3 (partial). HIGH: `source_literal` accepts a marker comment as a case.
  Files: `tools/rdct/rdct_verify_run.py`, `tools/rdct/rdct_deciding.py` (`source_literal`), `tools/rdct/rdct_verify_run_fixtures.py`, `tools/rdct/fixtures/verify_run/`.
  Requirement: SG-RDCT-REQ-019 and SG-RDCT-REQ-046. Verify: a fixture store declares a case that appears only in a `# RDCT-CASE` comment; `rdct verify-run` exits non-zero with a named finding; a case with a function or block passes; `python tools/rdct/rdct_verify_run_fixtures.py` exits zero.

- [ ] T074 Write each process-row reason by hand, and make the gate reject a template or a reason that repeats more than eight words of the statement per prompt3 Part 2.3 (partial). HIGH: several reasons repeat word for word across rows.
  Files: `specs/055-rdct-upgrade/process-requirements.yaml`, `test/rdct_store_gate.py`, `test/fixtures/process_subjects/bad.yaml`.
  Requirement: every retained process row. Verify: no two rows share the same reason text; a fixture row whose reason copies the statement fails; `ctest -R '^rdct_store_gate$'` exits zero.

- [ ] T075 Put every record of snapshot `1d6c6fab` in `specs/055-rdct-upgrade/master-obligations.yaml`, and split each statement into shall clauses and list items per prompt3 Part 3.1 and prompt4 Part 3.1 (missing). HIGH: the file holds only the 879 multi-shall records of 2,211.
  Files: `specs/055-rdct-upgrade/master-obligations.yaml`, `tools/rdct/rdct_obligations.py` (`split_clauses`), `specs/055-rdct-upgrade/obligation-ledger.yaml`.
  Requirement: all 2,211 snapshot records, for example SG-HARN-REPORTING-185 and SG-CNT-COLLECTION-064. Verify: a script compares the record IDs at `1d6c6fab` with the file and reports 2,211; the file has units for single-shall records and for each item after `disclose`, `print`, `name`, and `carry`; `ctest -R rdct_obligations` exits zero.

- [ ] T076 Make the obligation gate report a finding when a master clause maps to a process row that fails the lane allow list per prompt3 Part 3.3 (missing). HIGH: 761 ledger rows use `allowed-process`.
  Files: `tools/rdct/rdct_obligations.py`, `test/rdct_store_gate.py` (`process_row_issue`), `specs/055-rdct-upgrade/obligation-ledger.yaml`.
  Requirement: the `allowed-process` rows. Verify: a fixture ledger maps a clause to a process row with `lane_step: one_time_head` and a tool statement; the gate exits non-zero; after the store fixes, `ctest -R rdct_obligations` exits zero.

- [ ] T077 Give each row in `specs/055-rdct-upgrade/superseded.md` a real reason and a ruling or commit, and make the gate reject a missing row or a repeated reason or ruling per prompt3 Part 3.4 and prompt4 Part 3.4 (contradicts). HIGH: all 16 rows share one ruling, and 14 reasons name only the ledger.
  Files: `specs/055-rdct-upgrade/superseded.md`, `tools/rdct/rdct_obligations.py`.
  Requirement: the 16 superseded rows, for example SG-CNT-COLLECTION-061, SG-CNT-COLLECTION-095, SG-CNT-COLLECTION-104. Verify: no two rows share the same reason or ruling text; a `match: superseded` ledger row with no matching master text fails; `ctest -R rdct_obligations` exits zero.

- [ ] T078 Script a jitter run with a known nonzero dropped count, and assert the exact line `jitter: cpu <n> kept <k> dropped <d>` in `jitter.disclosure` per prompt4 Part 5.2 (partial). HIGH: the case checks only that the words `jitter: cpu` and ` dropped ` appear.
  Files: `test/source/harness_jitter_window_test.cpp`, `source/harness/report.cpp`.
  Requirement: SG-HARN-REPORTING-185. Verify: the mutation at `source/harness/report.cpp:1136` that prints `0ULL` makes the case FAIL; `ctest -R harness_jitter_window` exits zero on the unmutated tree.

- [ ] T079 Route the raw clock read in `source/counters/clock_provider.cpp` through the existing private seam, and assert that one sample calls the vDSO-backed path with no `syscall` entry per prompt4 Part 5.1 (partial). HIGH: the case counts perf-event seam calls only.
  Files: `source/counters/clock_provider.cpp`, the existing private clock seam header, `test/source/counters_clock_push_test.cpp`, `datamodel/requirements/counters/collection.yaml`.
  Requirement: SG-CNT-COLLECTION-064.2. Verify: the mutation at `source/counters/clock_provider.cpp:104` that calls `syscall(SYS_clock_gettime, ...)` makes the case FAIL; the case counts zero `syscall` entries on the real path.

- [ ] T080 Change each stamp field once in `tools/rdct/vendored_cases.py`, expect a new prefix for each change, and expect the same prefix when no field changes per prompt3 Part 4.3 and prompt4 Part 4.3 (partial). HIGH: the case changes only `SANITIZER`.
  Files: `tools/rdct/vendored_cases.py` (`stamp_diff`), `cmake/vendor_stamp.cmake`.
  Requirement: SG-VND-HWLOC-016. Verify: the case computes a different prefix for a single change to compiler, compiler version, build type, sanitizer state, submodule SHA, or configure arguments, and the same prefix when no field changes; the mutation that removes compiler and version from the hash makes the case FAIL.

- [ ] T081 Compile each vendored gate file against a scratch header with real new lines and a wrong version, expect failure, and compile against the pinned header, expect success per prompt3 Part 4.3 and prompt4 Part 4.2 (contradicts). HIGH: the current hwloc header carries a literal `\n` and the other components pass when the file is not empty.
  Files: `tools/rdct/vendored_cases.py` (`gate_check`), `source/hwloc/hwloc_gate.cpp`, `source/quill/quill_gate.cpp`, `source/simdjson/simdjson_gate.cpp`, `source/yaml/yaml_gate.cpp`, `source/hdrhistogram/hdrhistogram_gate.cpp`.
  Requirement: SG-VND-HWLOC-003, SG-VND-QUILL-003, and the other gate records. Verify: the mutation that makes the hwloc `static_assert` always true and the mutation that deletes all five quill `static_assert` lines each make their deciding case FAIL; `python tools/rdct/rdct_deciding.py` reports 0 findings.

- [ ] T082 Parse `.github/workflows/ci.yml` with `yaml.safe_load`, check every build job for a checkout step with submodules, and check every lint or analysis job for the vendored path in its exclude list per prompt3 Part 4.3 and prompt4 Part 4.4 (missing). HIGH: the current check reads two substrings.
  Files: `tools/rdct/vendored_cases.py` (`ci_check`), `.github/workflows/ci.yml`.
  Requirement: SG-VND-HWLOC-009, SG-VND-HDRHISTOGRAM-010, SG-VND-SIMDJSON-009, SG-VND-YAMLCPP-009. Verify: a scratch workflow that drops submodules from a build job or drops `external/` from the lint exclude list makes the deciding case FAIL; `ctest -R vendored_cases` exits zero.

- [ ] T083 Rewrite the `system`, `system_include`, `project_diagnostics`, and `link` vendored checks to configure a scratch build or read generated build files, and check the target property, flag, or link line that the record states per prompt3 Part 4.3 and prompt4 Part 4.5 (missing). HIGH: the current checks read checked-in text.
  Files: `tools/rdct/vendored_cases.py`, `CMakeLists.txt`, `cmake/*.cmake`, `source/quill/quill_gate.cpp`.
  Requirement: SG-VND-HWLOC-004, SG-VND-QUILL-005, SG-VND-QUILL-012.1, SG-VND-QUILL-012.2, SG-VND-HWLOC-013, SG-VND-QUILL-020, SG-VND-YAMLCPP-014. Verify: a mutation to the target property, flag, or link line makes the deciding case FAIL; `python tools/rdct/rdct_deciding.py` reports 0 findings.

- [ ] T084 Delete the `.1` to `.6` vendored case aliases and give each check one case name, with at most three records per case and a shared justification per prompt3 Part 4.2 and prompt4 Part 4.6 (contradicts). HIGH: one gate check decides up to six records.
  Files: `tools/rdct/vendored_cases.py`, `datamodel/requirements/test_inventory.yaml`, `datamodel/requirements/shared_verifiers.yaml`, `datamodel/requirements/vendored/`.
  Requirement: the vendored records, for example SG-VND-HWLOC-003 and SG-VND-QUILL-003. Verify: `rg 'vendored\.(hwloc|quill)\.gate\.[2-6]' datamodel/requirements` prints nothing; `python tools/rdct/rdct_deciding.py` reports 0 `DECIDING-FANIN` and 0 `DECIDING-SHARED` findings.

- [ ] T085 Delete every unused `subprocess.run` call in `tools/rdct/vendored_cases.py`, and make RDCT-SCAN count a call as a run only when the case uses its return code or output per prompt4 Part 4.1 (contradicts). HIGH: nine calls discard their result, and RDCT-SCAN reads the module import as behavior.
  Files: `tools/rdct/vendored_cases.py`, `tools/rdct/rdct_deciding.py` (`case_runs_behavior`).
  Requirement: the vendored records and SG-RDCT-REQ-019. Verify: `rg 'subprocess\.run\(\["(cmake|git)"' tools/rdct/vendored_cases.py` shows only calls whose result feeds a decision; a fixture case with an unused run and a text check yields `RDCT-SCAN`; the same case with a used output yields no finding; `python tools/rdct/rdct_deciding.py` exits zero.

- [ ] T086 Point SG-VND-QUILL-011 and every other vendored or foundation record at a case that tests its statement, and split each record that states several facts per prompt4 Part 4.7 (partial). HIGH: SG-VND-QUILL-011 is decided by a submodule check.
  Files: `datamodel/requirements/vendored/quill.yaml`, `datamodel/requirements/vendored/`, `tools/rdct/vendored_cases.py`.
  Requirement: SG-VND-QUILL-011, SG-VND-HDRHISTOGRAM-019, SG-VND-HWLOC-024, SG-VND-SIMDJSON-016, SG-VND-YAMLCPP-018. Verify: each record's deciding case fails when its stated fact is mutated; `python tools/rdct/rdct_criteria.py` and `python tools/rdct/rdct_deciding.py` report 0 findings; the QUILL-011 macro fact and instrument-exclusion fact each have a case or a child record.

- [ ] T087 Rewrite every criterion that uses `The check reports the observed output value`, `The ctest entry completes`, the word `shall`, or a lower-case sentence after `Given <fragment>.`, and cover every clause of the statement per prompt3 Part 6.1 and prompt4 Part 6.1 (contradicts). HIGH: 257 criteria use the observed-output phrase, 116 use entry-completes, 259 use `shall`, and 302 break the `Given` sentence.
  Files: `datamodel/requirements/`.
  Requirement: the cited criteria, for example SG-HARN-REPORTING-038.1, SG-DOC-MAINPAGE-006, SG-HARN-REPORTING-209, SG-FND-PROSE-012, SG-HARN-REGISTRATION-012.1, SG-HARN-TOPOLOGY-015, SG-HARN-EXECUTION-573, SG-VND-QUILL-011. Verify: `python tools/rdct/rdct_criteria.py` reports 0 findings; `rg -c 'observed output value|entry completes' datamodel/requirements` prints nothing; no criterion contains the word `shall`.

- [ ] T088 Extend `tools/rdct/rdct_criteria.py` to reject `observed output value`, `The ctest entry completes`, the word `shall`, and a sentence that starts with a lower-case letter, and add one bad fixture for each per prompt3 Part 6.2 and prompt4 Part 6.2 (missing). HIGH: the gate reports 0 findings today.
  Files: `tools/rdct/rdct_criteria.py`, the criteria fixture root under `tools/rdct/fixtures/`.
  Requirement: SG-RDCT-REQ-034 and the criteria gate. Verify: the gate exits non-zero on each new fixture and zero on the store after T087; `ctest -R rdct_criteria` exits zero.

- [ ] T089 Run the mutation audit again from seed `20261210` after the store fixes, record every seed and survivor, and require the table IDs to equal the sample and each row case to equal the current deciding case per prompt3 Part 7.2 and prompt4 Part 7.1 (partial). HIGH: the final seed is `20261209`.
  Files: `specs/055-rdct-upgrade/mutation-audit.md`, `tools/rdct/rdct_mutation_audit.py`.
  Requirement: the 50 audit rows and the final seed. Verify: `rdct sample --count 50 --seed <final seed>` equals the table IDs; `ctest -R rdct_mutation_audit` exits zero; the seed history lists each seed and its survivors.

- [ ] T090 Reject every mutation-audit row whose `file:line` is under `test/` or at line 1, and mutate only `source/`, `include/`, `tools/`, `cmake/`, or the gate script that the case runs per prompt4 Part 7.2 (missing). HIGH: four rows change a test file and seven rows name line 1.
  Files: `tools/rdct/rdct_mutation_audit.py`, `specs/055-rdct-upgrade/mutation-audit.md`.
  Requirement: the audit rows SG-HARN-REPORTING-221.2, SG-HARN-REPORTING-179, SG-HARN-TOPOLOGY-072.1, SG-CNT-PROBE-043, SG-HARN-EXECUTION-207. Verify: a fixture row under `test/` fails the audit; a row at line 1 fails; the real table holds no `test/` row and no line 1 row; `ctest -R rdct_mutation_audit` exits zero.

- [ ] T091 Replace the SG-HUNT-BUDGETS-044.1 coverage-trace check with a case that observes the exec-child counts in the trace per prompt4 Part 5.3 (partial). HIGH: the case checks the build root and one lcov flag only.
  Files: `test/rdct_product_cases.py` (`product.ci.coverage_trace`), `datamodel/requirements/hunter/budgets.yaml`, `cmake/coverage.cmake`.
  Requirement: SG-HUNT-BUDGETS-044.1. Verify: a coverage capture confined to one subdirectory or with no exec-child counts makes the case FAIL; the real capture passes; `ctest -R rdct_product_cases` exits zero.

- [ ] T092 Make SG-HARN-COMPARISON-015 state and test the marker count 84 and the R-1, R-2, and W-1 facts, or split the record per prompt4 Part 5.4 (partial). HIGH: the case checks at most two omit lines and no marker count.
  Files: `datamodel/requirements/harness/comparison.yaml`, `test/rdct_product_cases.py` (`product.coverage.no_exclusions`), `cmake/coverage.cmake`.
  Requirement: SG-HARN-COMPARISON-015. Verify: a planted omit pattern or a marker count of 83 makes the case FAIL; the accepted R-1, R-2, and W-1 patterns pass; the criterion names no lane head.

- [ ] T093 Restore the promotion round-trip clause to SG-HARN-EXECUTION-327 and test it per prompt4 Part 5.5 (partial). HIGH: the statement at `db4c6823` names the round trip, and the current text does not.
  Files: `datamodel/requirements/harness/execution.yaml`, `test/rdct_product_cases.py` (`product.example.hunt_rank_gate`), `tools/docs/hunt_rank_example_gate.py`, `example/docs/hunt_rank.cpp`, `example/docs/hunt_rank.expected`.
  Requirement: SG-HARN-EXECUTION-327. Verify: the statement names the promotion round trip, the expected file, the `run_docs_` entry, and the `example_run` gate; a sample without the round-trip coverage makes the case FAIL; `ctest -R rdct_product_cases` exits zero.

- [ ] T094 Run every static gate and `rdct verify-run`, and clear each finding before the PR update per prompt3 Part 10 and prompt4 Part 9 (contradicts). HIGH: `rdct_sweep.py --fail` exits 1 with 3 lane findings today.
  Files: `tools/rdct/`, `datamodel/requirements/`, `build/`.
  Requirement: SC-003, SC-004, SG-RDCT-REQ-033, SG-RDCT-REQ-042, SG-RDCT-REQ-044. Verify: `rdct validate`, `check_ears.py`, `rdct_criteria.py`, `rdct_design.py`, `rdct_sweep.py --fail`, `rdct_deciding.py`, and `rdct_obligations.py` each exit zero; `rdct verify-run` reports 100 percent and every inventory case printed; the coverage preset reports lines 100 percent, branch shortfall at most 21, and `LCOV_EXCL` count 84.

- [ ] T095 Squash, push, and prove CI green on `feat/rdct-upgrade` after the fixes per prompt3 Part 11 and prompt4 Part 10 (missing). HIGH: the worktree is dirty and the head is `7be1fd0f`.
  Files: the git history and the remote branch `feat/rdct-upgrade`.
  Requirement: SG-RDCT-REQ-038. Verify: one commit, author and committer `OmO <omo@speedgun-ng.local>`, title at most 50 characters in `Section: Imperative description` form, body lines at most 72 characters, `Refs:` lines then `Approved-by: OmO`; `git ls-remote origin refs/heads/feat/rdct-upgrade` prints the new SHA; every CI job passes. Do not merge.

- [ ] T096 Read the configure command that the build records for each vendor step, and expect no `-fsanitize` under a sanitizer preset fixture per prompt3 Part 4.3 and prompt4 Part 4.5 (missing). MEDIUM: the current check reads two files for the word `sanitizer`.
  Files: `tools/rdct/vendored_cases.py` (`sanitizer` branch), `cmake/import_autotools_submodule.cmake`, the sanitizer preset files.
  Requirement: SG-VND-HWLOC-010, SG-VND-QUILL-013, SG-VND-SIMDJSON-010, SG-VND-HDRHISTOGRAM-011. Verify: a fixture that adds `-fsanitize` to the vendor configure command makes the deciding case FAIL; the real configure command has no `-fsanitize`.

- [ ] T097 Include at least ten vendored or foundation records in the mutation audit, and add a second marked table when the seed sample holds fewer per prompt3 Part 7.3 and prompt4 Part 7.3 (missing). MEDIUM: 8 rows name vendored or foundation records today, and the review counts 7 that cover records prompt3 Part 4 changed.
  Files: `specs/055-rdct-upgrade/mutation-audit.md`, `tools/rdct/rdct_mutation_audit.py`.
  Requirement: the vendored and foundation records, for example SG-VND-HWLOC-016 and SG-FND-CONTRACTS-026. Verify: the table holds at least ten rows from those areas; a count below ten fails; `ctest -R rdct_mutation_audit` exits zero.

- [ ] T098 Audit every `RdctCase` in `test/source/`, move each `check` that names a record criterion into that record's scope, and record the audit result per prompt3 Part 5.2 (partial). MEDIUM: the `jitter.disclosure` scope is the known example.
  Files: `test/source/`, `specs/055-rdct-upgrade/case-scope-audit.md`.
  Requirement: every record cited by a `check` outside its case scope; SG-HARN-REPORTING-185 is the known example. Verify: a scan lists the `check` calls that follow a case closing brace and cite a record criterion; the scan reports zero after the move; `ctest` exits zero.

- [ ] T099 Update `specs/055-rdct-upgrade/sweep-report.md` with the moved IDs and the count per lane step per prompt3 Part 2.4 and prompt4 Part 2.4 (missing). MEDIUM: the report lists six zero rows and no moved IDs.
  Files: `specs/055-rdct-upgrade/sweep-report.md`, `specs/055-rdct-upgrade/process-requirements.yaml`.
  Requirement: each `lane_step` value. Verify: the report lists the retained count and the moved IDs for `push`, `rebase`, `squash`, `pr_text`, `approval`, `one_time_head`, and `host_acceptance`; a script compares the counts with the YAML and reports zero differences.

- [ ] T100 Replace the PR 114 description numbers with the new CI log values, and add the obligation-check result, the count per lane step, and the CI times with the time zone per prompt3 Part 9 and prompt4 Part 8 (contradicts). MEDIUM: the body says lines 19079/19079 and branches 9428/9441, and CI run 49005328874 says 19093/19093 and 9989/10002.
  Files: the PR 114 description.
  Requirement: SC-002, SC-003, SG-RDCT-REQ-042. Verify: the body gives the new coverage numbers, the registry record count, the process row count per lane step, the mutation seeds, and the CI start and end times with the zone; it carries no home path and no host name.

## Phase 14: Convergence

- [ ] T101 Restore `specs/045-merge-fixes/results/probe-unit-closeout.md` to its `7be1fd0f` text, or record the owner ruling that authorizes the edit in the PR 114 description per the merged-spec diff gate finding, spec Assumptions line 164, and Constitution III (contradicts). HIGH: checkpoint `e12c310a` adds two lines under a merged specification tree, and no Phase 13 task names the edit.
  Files: `specs/045-merge-fixes/results/probe-unit-closeout.md`, the PR 114 description.
  Requirement: the spec Assumptions and SG-FND-PLATFORM-019. Verify: `git diff 7be1fd0f -- specs/045-merge-fixes` prints nothing, or the PR description names the ruling and the authorization; `git diff --name-only 230d6c8a..HEAD -- specs/045-merge-fixes` prints nothing.

- [ ] T102 Align SG-RDCT-REQ-032 and SG-RDCT-REQ-033 with SC-006 and the spec requirement index per the SC-006 store contradiction gate finding and spec lines 119, 120, and 141 (contradicts). HIGH: REQ-032 states "record a baseline" while its own criterion and SC-006 state that no baseline file exists, and REQ-033 states "outside the baseline" while the check fails on any error.
  Files: `datamodel/requirements/rdct/requirements.yaml` (lines 502 and 518).
  Requirement: SG-RDCT-REQ-032, SG-RDCT-REQ-033, SC-006. Verify: `rg 'record a baseline|outside the baseline' datamodel/requirements/rdct/requirements.yaml` prints nothing; `.venv/bin/python tools/rdct/check_ears.py` exits zero; `.venv/bin/python tools/rdct/rdct_validate.py` exits zero; `ctest -R '^rdct_store_gate$'` exits zero after T068 to T074.

## Phase 15: Convergence

- [ ] T103 Restore the legacy FR record resolution per SC-002, User Story 4 acceptance scenario 1, the FR-005 edge case, plan: Migration and Database, data-model: Record resolution, and clarify S-3 (missing). CRITICAL: the store has no `source.original_id`, no resolution register, no `record_resolutions` table, and `rdct --help` lists no parity command, so the 1,878 source FR definitions have no traceable record.
  Files: `specs/055-rdct-upgrade/record-resolutions.yaml` (new register with `source_document`, `source_original_id`, `resolution_type`, `new_id` or `exclusion`, and `rationale`), `tools/rdct/rdct_db.py` (`record_resolutions` table and ingest), `tools/rdct/rdct_validate.py` (coverage check), `tools/rdct/rdct` (parity command), `test/rdct_store_gate.py` (new case), `datamodel/requirements/test_inventory.yaml`, `cmake/rdct.cmake`.
  Requirement: SC-002, User Story 4 acceptance scenario 1, the FR-005 edge case, SG-RDCT-REQ-043. Verify: `rdct parity` prints 1,878 source FR IDs and each row names one new record ID or one exclusion; a fixture register with one unmapped FR exits non-zero; the database holds a `record_resolutions` table; `.venv/bin/python tools/rdct/rdct validate` exits zero; `ctest -R '^rdct_store_gate$'` exits zero. Keep the register outside `datamodel/requirements` so SG-RDCT-REQ-043 stays true.

- [ ] T104 Index design rationale for full-text search and make `rdct query` read it per SG-RDCT-REQ-013 and plan: Database (partial). HIGH: the database has no rationale full-text table, `design_fts` holds views only, and `query` reads `requirements_fts` only.
  Files: `tools/rdct/rdct_db.py` (rationale full-text table and insert), `tools/rdct/rdct` (`query` reads both indexes), `test/rdct_store_gate.py` (`database_full_text` and a fixture), `datamodel/requirements/rdct/requirements.yaml` (SG-RDCT-REQ-013 criterion).
  Requirement: SG-RDCT-REQ-013. Verify: a build creates one full-text row for each rationale record; `rdct query --q <a word that appears only in a rationale record>` prints the `DR-` ID; the deciding case fails when the rationale insert is removed; `ctest -R '^rdct_store_gate$'` exits zero.

- [ ] T105 Populate `code_artifacts` from a build-time scan of tracked `source/` and `include/` files and report `code_paths` from the view `' Code:` lines plus `review_state` in each traceability matrix row per SG-RDCT-REQ-024, SG-RDCT-REQ-050, and plan: Database (missing). HIGH: `code_artifacts` held 0 rows, and the matrix rows carried no code path and no review state.
  Files: `tools/rdct/rdct_db.py` (ingest code artifacts), `tools/rdct/rdct_trace.py` (`code_paths` and `review_state`), `test/rdct_store_gate.py` (`matrix_fields` and a fixture), `datamodel/requirements/approval_ledger.yaml` (review source), `datamodel/requirements/rdct/requirements.yaml` (SG-RDCT-REQ-024 criterion).
  Requirement: SG-RDCT-REQ-024 and SG-RDCT-REQ-050. Verify: the `code_artifacts` count equals `git ls-files source include`; every row names a path, kind, owner, and the sha256 of the file bytes; every matrix row carries `code_paths` (the distinct view `' Code:` paths) and `review_state`; a planted scratch file adds one row with the right hash and a wrong hash fails the case; `ctest -R '^rdct_store_gate$'` and `ctest -R rdct_matrix` exit zero.

- [ ] T106 Add the touched-feature design view check to `tools/rdct/rdct_design.py` per SG-RDCT-REQ-029 and SC-005 (missing). HIGH: the design check reads the manifest areas only, and no code reads a diff range, so a touched spec with no view passes.
  Files: `tools/rdct/rdct_design.py` (touched-feature mode over a supplied range), `test/rdct_store_gate.py` (`design_area_coverage` or a new case), `tools/rdct/fixtures/design/` (new fixtures), `datamodel/requirements/test_inventory.yaml`, `cmake/rdct.cmake`.
  Requirement: SG-RDCT-REQ-029, SC-005. Verify: a fixture diff that touches a spec area with no view reports a named finding and exits non-zero; a fixture diff with no touched spec exits zero; the real tree exits zero; the mutation that deletes a view for a touched area makes the case FAIL; `ctest -R '^rdct_store_gate$'` and `ctest -R rdct_design` exit zero.

- [ ] T107 Map every non-055 user story and acceptance-scenario header to one stable ID and one requirement link, and set `provenance: reverse-derived` on each migrated use case per SC-008, clarify S-5, and plan: Migration (partial). HIGH: 269 non-055 stories exist, 258 use cases exist, 0 use cases carry `provenance`, and 258 success entries cover 266 acceptance headers.
  Files: `datamodel/requirements/usecases/*.yaml`, `datamodel/schemas/usecase.schema.json` (scenario ID and link), `tools/rdct/rdct_usecases.py` (coverage check), `specs/055-rdct-upgrade/use-case-map.yaml` (new map outside the store), `datamodel/requirements/test_inventory.yaml`, `cmake/rdct.cmake`.
  Requirement: SC-008, clarify S-5, plan: Migration. Verify: a script reports 269 non-055 user stories and 266 acceptance-scenario headers, and each item names one stable ID and at least one requirement link; every migrated use case carries `provenance: reverse-derived`; a fixture story with no use case makes the gate exit non-zero; `ctest -R rdct_usecases` exits zero.

- [ ] T108 Write one amendment record for each split requirement and ingest it into the `amendments` table per clarify S-4 and plan: Database (missing). MEDIUM: 519 split child IDs exist, and the `amendments` table holds 0 rows.
  Files: `datamodel/requirements/amendments/` (new records with `id`, `supersedes`, `change_type: split`, `rationale`, `effective_date`), `tools/rdct/rdct_db.py` (`amendments` ingest), `tools/rdct/rdct_validate.py` or `tools/rdct/rdct_hierarchy.py` (split chain check), `test/rdct_store_gate.py` (new case), `datamodel/requirements/test_inventory.yaml`, `cmake/rdct.cmake`.
  Requirement: clarify S-4, SG-RDCT-REQ-009, plan: Database. Verify: every split child ID has one amendment row; the database `amendments` count equals the number of split children; a fixture split child with no amendment fails the case; `ctest -R '^rdct_store_gate$'` exits zero.

- [ ] T109 Remove the wall-clock value from `rdct_meta` so two builds of the same tree produce the same database per plan: Database (contradicts). LOW: `tools/rdct/rdct_db.py` writes `datetime('now')`, and two builds print different `sha256sum` values.
  Files: `tools/rdct/rdct_db.py` (`rdct_meta` schema and insert).
  Requirement: plan: Database "The database is deterministic and records a source hash." Verify: two consecutive `.venv/bin/python tools/rdct/rdct build` runs from the same tree print the same `sha256sum` for `build/generated/rdct/rdct.db`; `rdct_meta` holds `schema_version` and `source_hash`; `.venv/bin/python tools/rdct/rdct freshness` exits zero; `ctest -R rdct_freshness` exits zero.

## Phase 16: Convergence

- [ ] T110 Add the counters layer to the design area coverage check and link the two uncovered records per SG-RDCT-REQ-029, SC-005, and plan: Design views (partial). HIGH: `tools/rdct/rdct_design.py` `AREA_LAYERS` has no `counters` entry, so `SG-BLK-CNT-001` and `SG-PROG-CNT-001` pass with no view and no rationale; adding `"counters": {"CNT"}` makes `rdct_design.py` report `DESIGN-COVERAGE counters: 2 records uncovered`.
  Files: `tools/rdct/rdct_design.py` (`AREA_LAYERS`), `datamodel/views/counters/diagrams.yaml`, `datamodel/design_rationale/counters.yaml`, `test/rdct_store_gate.py` (`design_area_coverage`).
  Requirement: SG-RDCT-REQ-029, SC-005. T106 covers touched features only; this area coverage hole remains.
  Verify: `rdct_design.py` exits zero with the counters layer present; a fixture manifest that omits `SG-BLK-CNT-001` prints one `DESIGN-COVERAGE` line; the `rdct matrix` rows for `SG-BLK-CNT-001` and `SG-PROG-CNT-001` hold a `design_views` value and a `design_rationale` value.

- [ ] T111 Replace the placeholder `the checked file` in each criterion with the file or value that the deciding case checks, and reject the phrase in the criteria gate per Constitution VIII, prompt3 Part 6.1, and prompt4 Part 6.1 (contradicts). HIGH: 121 criteria hold the phrase, 72 of them raise no current finding, and the gate passes text such as `The check confirms the gate finds no file at the checked file`; the feature records SG-RDCT-REQ-030, SG-RDCT-REQ-031, and SG-RDCT-REQ-040 are in the set.
  Files: `datamodel/requirements/` (the 121 criteria), `tools/rdct/rdct_criteria.py` (`CRITERIA-PLACEHOLDER`), `tools/rdct/fixtures/criteria/bad_placeholder/` (criterion and `expected.txt`).
  Requirement: Constitution VIII, prompt3 Part 6.1, prompt4 Part 6.1. T087 and T088 name four patterns; this phrase is outside them.
  Verify: `rg -n 'the checked file' datamodel/requirements` prints nothing; the `bad_placeholder` fixture yields one `CRITERIA-PLACEHOLDER` finding and a non-zero exit; the gate reports 0 `CRITERIA-PLACEHOLDER` findings on the store.

- [ ] T112 Complete the thirteen-field use-case shape in the schema, the validator, and the records per SG-RDCT-REQ-022 and clarify S-5 (partial). HIGH: the schema and `rdct_usecases.py` require 9 fields, `level` and `status` are absent from all 258 use cases, and `provenance` is absent too; T107 sets `provenance`, and `extensions` is present but not required.
  Files: `datamodel/schemas/usecase.schema.json` (`required`), `tools/rdct/rdct_usecases.py` (`REQUIRED`), `datamodel/requirements/usecases/*.yaml` (`level` and `status`), `test/rdct_store_gate.py` (`gate_usecase_fields`).
  Requirement: SG-RDCT-REQ-022, clarify S-5. T107 covers `provenance` only.
  Verify: the schema `required` list holds 13 fields (id, name, scope, level, status, provenance, actors, preconditions, trigger, main_flow, extensions, postconditions, relationships); every use case holds all 13; a fixture that drops `level` or `status` yields `UC-SCHEMA`; `rdct_usecases.py` exits zero.

- [ ] T113 Add the two missing live CTest names to `test_inventory.yaml` and check the live name set per plan: Testing and data-model: Test inventory (missing). MEDIUM: `ctest -N` lists 228 names, the inventory holds 226, and `rdct_obligations` and `rdct_obligation_fixtures` are absent.
  Files: `datamodel/requirements/test_inventory.yaml`, `tools/rdct/rdct_inventory.py` (`--check`), `cmake/rdct.cmake` (a case), `test/rdct_store_gate.py` or a new gate case.
  Requirement: plan: Testing, data-model: Test inventory. T059 closed before the two gate entries arrived.
  Verify: `.venv/bin/python tools/rdct/rdct_inventory.py --check` exits zero; a fixture inventory that drops one live name exits non-zero; the list of `ctest --test-dir build -N` names minus the inventory IDs is empty.

- [ ] T114 Resolve the shared `puml_lib` includes and require the style and macro files per SG-RDCT-REQ-027 (partial). MEDIUM: `design_puml_lib` accepts the fixture `!include puml_lib`, a path that does not exist, and no view includes `datamodel/puml_lib/macros/macros.puml`.
  Files: `tools/rdct/rdct_design.py` (`DESIGN_LIB`), `test/rdct_store_gate.py` (`design_puml_lib` fixtures), `datamodel/views/*/*.puml`, `datamodel/puml_lib/macros/macros.puml`.
  Requirement: SG-RDCT-REQ-027. T026 generated the views; the include check remains a substring test.
  Verify: a fixture view with `!include puml_lib` reports `DESIGN_LIB`; every `.puml` file under `datamodel/views` includes `puml_lib/styles/style.puml` and `puml_lib/macros/macros.puml` at paths that exist; `rg 'REQUIREMENT_BOX' datamodel/views` prints at least one line; `rdct_design.py` exits zero.

- [ ] T115 Remove the unused baseline table and align the 055 artifacts with the zero-tolerance gate and the record resolution register per SG-RDCT-REQ-012, SC-006, and plan: Database (contradicts). MEDIUM: `rdct_db.py` creates an empty `baseline_errors` table, `database_tables` asserts it, `rdct_baseline.py` holds a dead path, and `clarify.md`, `research.md`, `data-model.md`, `contracts/rdct-gate.md`, and `contracts/rdct-db.md` still name a baseline ratchet, a disposition register, and `source.original_id`; the data-model record tables also list `source`, `rationale`, `attributes`, and `review`, which the schema rejects.
  Files: `tools/rdct/rdct_db.py`, `tools/rdct/rdct_baseline.py`, `datamodel/requirements/rdct/requirements.yaml` (SG-RDCT-REQ-012), `test/rdct_store_gate.py` (`database_tables`), `specs/055-rdct-upgrade/clarify.md`, `specs/055-rdct-upgrade/research.md`, `specs/055-rdct-upgrade/data-model.md`, `specs/055-rdct-upgrade/contracts/rdct-gate.md`, `specs/055-rdct-upgrade/contracts/rdct-db.md`.
  Requirement: SG-RDCT-REQ-012, SC-006, plan: Database. T102 aligned SG-RDCT-REQ-032 and SG-RDCT-REQ-033 only.
  Verify: the built database holds no `baseline_errors` table; `rg -n 'baseline_errors|validate_requirements_baseline' tools datamodel test` prints nothing; `rg -n '\bbaseline\b|baseline_errors|disposition|source\.original_id' specs/055-rdct-upgrade/clarify.md specs/055-rdct-upgrade/research.md specs/055-rdct-upgrade/data-model.md` prints nothing; `rg -n 'baseline ratchet|dispositions' specs/055-rdct-upgrade/contracts` prints nothing; `rg -n '^\| (source|rationale|attributes|review) \|' specs/055-rdct-upgrade/data-model.md` prints nothing; `rg -c '^\| (level|status|provenance) \|' specs/055-rdct-upgrade/data-model.md` prints 3; `rdct validate`, `check_ears.py`, and `ctest -R '^rdct_store_gate$'` exit zero after T068 to T114.

## Phase 17: Convergence

- [ ] T116 Give SG-HARN-REGISTRATION-001.3 a deciding case that exercises the plural `argNames` behavior named by its statement per the 13:19 reviewer ruling (contradicts). HIGH: the current deciding case `harness_instance_name_test::registration.label_forms` observes singular `argName` labels only, and an earlier criteria round silently remapped it to `harness_family_test::registration.arg_names`.
  Files: `datamodel/requirements/harness/registration.yaml`, `test/source/harness_family_test.cpp`, `test/source/harness_instance_name_test.cpp`, `datamodel/requirements/test_inventory.yaml`.
  Requirement: SG-HARN-REGISTRATION-001.3. Verify: the deciding case prints `list` output that shows two labeled positions set by one plural `argNames` call; a bad fixture that sets one position fails the case; the criterion quotes the clause words and the case body facts; `rdct_deciding.py` and `rdct_criteria.py` report 0 findings; no remap to a singular-only case.

- [ ] T117 Give SG-HUNT-CORE-195 a deciding case that observes the no-clock and no-kernel-event rule it states per the 13:19 reviewer ruling (contradicts). HIGH: its current case `harness_noise_test::noise.parsed_forms` parses noise lines and observes no clock or kernel-event read.
  Files: `datamodel/requirements/hunter/core.yaml`, `test/source/harness_noise_test.cpp`, `test/source/harness_hunt_test.cpp`, `datamodel/requirements/test_inventory.yaml`.
  Requirement: SG-HUNT-CORE-195. Verify: the deciding case runs the no-clock and no-kernel-event gate on a good fixture and a bad fixture that reads a clock; the bad fixture fails the case; the criterion quotes the clause words and the case body facts; `rdct_deciding.py` and `rdct_criteria.py` report 0 findings; if a clause is no longer true, `superseded.md` carries it with a real reason and ruling.

- [ ] T118 Correct the SG-HARN-EXECUTION-071.1 criterion to the unit its deciding case observes, or correct the case to the nanoseconds default the criterion states (contradicts). HIGH: the criterion says the nanoseconds default reads back, and the case sets microseconds before registration.
  Files: `datamodel/requirements/harness/execution.yaml`, the deciding case source for `SG-HARN-EXECUTION-071.1`.
  Requirement: SG-HARN-EXECUTION-071.1. Verify: the criterion names the unit the case actually sets and reads back; a bad fixture that sets the other unit fails or the criterion states the observed unit; `rdct_criteria.py` and `rdct_deciding.py` report 0 findings.

- [ ] T119 Correct the SG-HARN-EXECUTION-065.1 criterion to the per-iteration work its deciding case observes, or correct the case to the 1200 step the criterion states (contradicts). HIGH: the criterion says work= at 1200 per iteration, and the case divides the 1200 step by four to 300.
  Files: `datamodel/requirements/harness/execution.yaml`, the deciding case source for `SG-HARN-EXECUTION-065.1`.
  Requirement: SG-HARN-EXECUTION-065.1. Verify: the criterion names the observed per-iteration work; a bad fixture with the other value fails or the case shows the 1200 step; `rdct_criteria.py` and `rdct_deciding.py` report 0 findings.

- [ ] T120 Repair the 35 covering IDs that the sweep report cites but the store does not hold, per the implement-9 report (contradicts). HIGH: SG-CNT-COLLECTION-163, SG-CNT-PROBE-031.1, SG-HARN-COMPARISON-017, SG-HARN-EXECUTION-052.1, -469, -589, -611, SG-HARN-GRAPH-002, SG-HUNT-BUDGETS-009, -017, -022, -023, -034, -037, -047, -049, -054, -058, SG-HUNT-CORE-026, -063, -068, -071, -073, -074, -098, -105, -149.1, -173.1, -206, -210, -227, -229, -231, -655, SG-HUNT-EXECUTION-551.1 are cited as covering records and do not exist.
  Files: `specs/055-rdct-upgrade/sweep-report.md`, the area requirement files, `test/rdct_migrated_cases.py`.
  Requirement: the cited IDs. Verify: a script extracts every covering ID from sweep-report.md and finds it in the EARS store; each repaired ID has a real statement, criterion, and deciding case, or the sweep text names the actual record that covers it; `rdct_deciding.py` and `rdct_criteria.py` report 0 findings.

- [ ] T121 Record the 8 retired process rows in superseded.md with a real reason and ruling, or restore a covering record per the implement-9 report (partial). HIGH: SG-HUNT-CORE-144, SG-HARN-COMPARISON-010, -012, -016, -019, -030, SG-CNT-COLLECTION-104.1, SG-CNT-METRICS-039.2 were retired as one-time facts without an owner ruling.
  Files: `specs/055-rdct-upgrade/superseded.md`, `specs/055-rdct-upgrade/sweep-report.md`.
  Requirement: the 8 retired IDs. Verify: each ID has a superseded row with a specific reason and ruling, or a covering EARS record with a deciding case; no two rows share the same reason or ruling; `rdct_obligations.py` reports 0 findings for the retired clauses.

## Phase 18: External review findings

- [x] T122 Make the Python discovery force the venv interpreter: `cmake/python.cmake:17` sets `Python3_EXECUTABLE` as a CACHE entry, so a stale value survives an `RDCT_PYTHON` change. Verify: configure once with `-DRDCT_PYTHON=A`, reconfigure with `-DRDCT_PYTHON=B`, and the cache and the build use B; the poisoned-PATH library-only configure still works.
  Files: `cmake/python.cmake`, `CMakeLists.txt`.

- [x] T123 Remove the PATH Python fallbacks: `cmake/prose_lint.cmake:21` defaults to bare `python3`, and `cmake/docs_ci.cmake:40` finds `python3` or `python` from PATH. Both must use `${RDCT_PYTHON}` or fail with `run uv sync`. Verify: a configure with `-DRDCT_PYTHON` pointing at the venv sets both commands to it; `rg 'python3|find_program\(Python3' cmake/prose_lint.cmake cmake/docs_ci.cmake` prints no bare fallback.
  Files: `cmake/prose_lint.cmake`, `cmake/docs_ci.cmake`.

- [x] T124 Replace the direct `python3` calls in shell tests with the project interpreter. Verify: `rg -n 'python3' test/*.sh tools/*.sh` prints nothing; the affected tests pass.
  Files: `test/report_view_cli.sh`, `test/tier_labels.sh`, and any other shell test with a bare `python3`.

- [x] T125 Change the Python error messages to the uv environment. Replace `install python3-yaml` and `pip install jsonschema` with `run uv sync`. Verify: `rg -n 'python3-yaml|pip install jsonschema' tools test cmake` prints nothing.
  Files: `tools/dbc/dbc_gate_common.py`, `tools/prose/prose_gate.py`, `tools/rdct/check_ears.py`, `test/dbc-gate-fixture/run_gate_fixtures.py`, `test/prose-gate-fixture/run_prose_gate_fixtures.py`.

- [x] T126 Correct SG-RDCT-REQ-045: it says `60-word cap` and the grammar and checker use 25. Verify: the statement names 25; `check_ears.py` reports 0 findings; a statement above 25 words fails.
  Files: `datamodel/requirements/rdct/requirements.yaml`.

- [x] T127 Repair the ledger citations: both ledgers cite stale SG-RDCT-REQ-010 and omit SG-RDCT-REQ-042 to -045. Verify: each ledger names 042, 043, 044, and 045 where relevant and names no stale 010; `rdct validate` reports 0 findings.
  Files: `datamodel/requirements/charter_ledger.yaml`, `datamodel/requirements/approval_ledger.yaml`, `datamodel/requirements/rdct/requirements.yaml`.

- [x] T128 Repair `shared_verifiers.yaml`: stale record IDs and a wrong case name remain. Verify: every record ID in the file exists in the store, every case exists in the inventory, and every shared entry has a real justification; `rdct_deciding.py` reports 0 findings.
  Files: `datamodel/requirements/shared_verifiers.yaml`.

- [x] T129 Tighten the orphan gate in `rdct_deciding.py:567`: a case in `shared_records` is treated as covered even when it decides records that do not cite it. Require the shared entry to list the citing records, or report `CASE-ORPHAN`. Verify: a fixture with a shared entry whose records do not cite the case fails; the real store passes.
  Files: `tools/rdct/rdct_deciding.py`, `tools/rdct/fixtures/`.

- [x] T130 Verify the SC-002 and US4 parity claims against the parity command and the resolution register. Correct the claim or the command. Verify: the parity command produces the claimed count; the spec names the exact register and command.
  Files: `specs/055-rdct-upgrade/spec.md`, `tools/rdct/rdct_parity.py` or the claim's source.

- [x] T131 Refresh the stale counts in spec.md, plan.md, converge.md, and tasks.md. Verify: each count equals a fresh query over the store; no line claims a count a command does not print.
  Files: `specs/055-rdct-upgrade/spec.md`, `plan.md`, `converge.md`, `tasks.md`.

- [x] T132 Correct `docs/pages/building.md:303` and `:319`: the clang-format version and the CI job name must match `.clang-format`, `CMakePresets.json`, and `.github/workflows/ci.yml`. Verify: the page names the pinned version and the job that runs the analyzers.
  Files: `docs/pages/building.md`.

- [x] T133 Check the library-only poison list at `.github/workflows/ci.yml:66` covers every Python entry point the build can call, including versioned names. Verify: the job passes with the venv absent and each poison name exits 127.
  Files: `.github/workflows/ci.yml`.

## Phase 19: Convergence

- [ ] T134 Restore the lost clauses in the obligation ledger: for each OBLIG-DROP row, add an EARS requirement with one "shall", a deciding case and a criterion, or record the clause in `specs/055-rdct-upgrade/superseded.md` with a real reason and ruling, per prompt3 Part 3.5 and prompt4 Part 3.3 (missing). HIGH: 2,127 ledger rows carry no requirement (1,500 harness, 458 hunter, 148 vendored, 14 rdct, 7 program).
  Files: `specs/055-rdct-upgrade/obligation-ledger.yaml`, `specs/055-rdct-upgrade/superseded.md`, `datamodel/requirements/<area>/<category>.yaml`, `test/rdct_migrated_cases.py` and the deciding cases, `tools/rdct/rdct_obligations.py`.
  Requirement: SC-002, SC-006, prompt3 Part 3.5, prompt4 Part 3.3.
  Verify: `.venv/bin/python tools/rdct/rdct_obligations.py` exits zero and prints `0 findings`; a script compares the ledger rows with the master units and reports zero rows with no requirement and no superseded row.

- [ ] T135 Refresh the stale count claims in the 055 artifacts so each count equals a fresh query (contradicts). MEDIUM: spec.md SC-009 still says the tree has 740 RDCT prose findings, and plan.md still names 190 CTest entries.
  Files: `specs/055-rdct-upgrade/spec.md`, `specs/055-rdct-upgrade/plan.md`, `specs/055-rdct-upgrade/converge.md`.
  Requirement: T131, SC-009, plan: Scale/Scope.
  Verify: `grep -n '740\|190 CTest' specs/055-rdct-upgrade/spec.md specs/055-rdct-upgrade/plan.md specs/055-rdct-upgrade/converge.md` prints nothing; the prose gate prints zero findings; the plan scale line names 228 live CTest entries.
