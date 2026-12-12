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
