# Tasks: File-Level Cleanup

**Input**: Design documents from `specs/053-file-level-cleanup/`

**Branch**: `053-file-level-cleanup` | **Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

**Tests**: none: the cleanup adds no tests; every task verifies via the standing gates and `git`/`grep` checks

**Organization**: Tasks grouped into the four phases the plan made (Phase 1 untrack/remove, Phase 2 rename sweep, Phase 3 skeleton removal, Phase 4 gates), each a trivially bisectable step, with user-story labels for traceability.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: US1 = drift eliminated, US2 = gates stay green, US3 = references complete
- Include exact file paths

## Phase 1: Setup: captures untracked, orphaned placeholders removed

**Purpose**: Zero code touched. The captures leave the index (stay on disk; gitignore takes over) and the empty placeholders go.

- [X] T001 [P] [US1] git rm --cached the 209 files under harness_host_record_roots/ (verify: `git ls-files harness_host_record_roots | wc -l` → 0 (SC-001, FR-001)
- [X] T002 [P] [US1] git rm --cached harness_host_record_schema.json harness_host_record_stdout.txt harness_host_record_stderr.txt (verify: `git ls-files | grep -E '^harness_host_record_(schema|stdout|stderr)' | wc -l` → 0 (FR-002)
- [X] T003 [P] [US1] git rm source/counters/.gitkeep source/counters/detail/.gitkeep source/counters/linux_pmu/.gitkeep (verify: `git ls-files | grep '.gitkeep'` → 0 (FR-004)
- [X] T004 [P] [US1] Confirm the captures remain on disk and the gitignore still covers the pattern (verify: `test -f harness_host_record_roots/cap_standing_pid855794/GenuineIntel-6-C6-2.json` and `git check-ignore -v harness_host_record_zzz_new_file.json` (FR-003)

**Checkpoint**: captures untracked, gitkeeps gone, files still on disk

## Phase 2: User Story 3: the rename sweep (14 modules + live references)

**Goal**: every `.cmake` file under `cmake/` carries the `lower_case_with_underscores` name and every live reference names the new path

**Independent Test**: the SC-002 grep and a live-file grep for each old name both report zero hits

- [X] T010 [US3] The 14 `git mv` renames (full mapping in spec FR-005) (verify: `ls cmake/*.cmake | xargs -n1 basename | grep -v '^[a-z0-9][a-z0-9_]*\.cmake$'` → empty (SC-002, FR-005)
- [X] T011 [P] [US3] Update the 14 references in CMakeLists.txt (line 93 `project-is-top-level.cmake`, line 208 bare `include(ImportAutotoolsSubmodule)`, line 304 `SimdjsonArchiveMerge.cmake`, line 323 comment, line 485 `install-rules.cmake`, line 695 comment, line 1035 `VendoredArchiveMerge.cmake`, line 1108 `EmbedPmuEvents.cmake`, lines 1142-1143 `dbc-gate.cmake`/`dev-mode.cmake`) and the internal comment at cmake/ImportAutotoolsSubmodule.cmake:9 (verify: no old name remains in CMakeLists.txt or the renamed module's own doc comment)
- [X] T012 [P] [US3] Update the references in example/CMakeLists.txt, test/CMakeLists.txt, tools/CMakeLists.txt (line 5 each: `project_is_top_level.cmake`) (verify: no old name remains
- [X] T013 [P] [US3] Update the internal cmake references: cmake/SimdjsonArchiveMerge.cmake (lines 6, 16, 19), cmake/VendoredArchiveMerge.cmake (lines 14, 28), cmake/dev-mode.cmake (lines 19-21), cmake/install-rules.cmake (line 51, FILES line), cmake/prose-lint-targets.cmake (line 5), cmake/validate.cmake (lines 9, 31 comments) (verify: no old name remains
- [X] T014 [P] [US3] Update the CI workflow (.github/workflows/ci.yml lines 750, 1382, 1470), docs/pages/building.md (line 321, prose-lint), .specify/memory/constitution.md (lines 366, 744, 763), tools/dbc/dependency_scan.sh (line 141 grep pattern) and test/source/counters_topdown_source_test.cpp (line 8 comment) (verify: no old name remains in any of these
- [X] T015 [US3] Verify zero hits for every old module name across the live file set (grep over everything outside specs/) (verify: `grep -rln -E 'EmbedPmuEvents\.cmake|ImportAutotoolsSubmodule\.cmake|SimdjsonArchiveMerge\.cmake|VendoredArchiveMerge\.cmake|dbc-gate\.cmake|dev-mode\.cmake|docs-ci\.cmake|install-config\.cmake|install-rules\.cmake|lint-targets\.cmake|prose-lint\.cmake|spell-targets\.cmake|project-is-top-level\.cmake|prose-lint-targets\.cmake' --exclude-dir=specs -r .` → 0 files (SC-004)

**Checkpoint**: SC-002 and SC-004 pass: every cmake file is compliant, no live file references an old name

## Phase 3: User Story 1: the skeleton removal + version/SOVERSION move

**Goal**: every trace of the ExportedClass skeleton gone; the counters archive's hand-kept number moves with the header

**Independent Test**: the consumer builds, the counters library links, zero ExportedClass mentions outside specs/

- [X] T020 [US1] `git rm` include/speedgun-ng/speedgun-ng.hpp, source/speedgun-ng.cpp, test/source/speedgun-ng_test.cpp (verify: paths no longer exist (FR-008, FR-009, FR-010)
- [X] T021 [US1] Remove the whole speedgun-ng_test block from test/CMakeLists.txt:33-39 (the blank line, add_executable, target_link_libraries, target_compile_features, the blank line and add_test, leaving the "# ---- Tests ----" header and the DBC facility tests intact) and strip source/speedgun-ng.cpp from the add_library(speedgun-ng_speedgun-ng ...) declaration at CMakeLists.txt:115-118 (verify: no reference to the removed TU or target remains and the library target still carries its counters sources (FR-009, FR-010)
- [X] T022 [US1] Strip test/consumer/main.cpp: remove the stale comment at lines 7-13, the <speedgun-ng/speedgun-ng.hpp> include at line 33, the ExportedClass const library; block at line 52, and the if (library.name() == nullptr) { return 1; } guard at lines 54-56; keep the simulationStart() call at line 53, the harness entry point at line 60 (sg::speedgunMain(argc, argv)) and the pmu-catalog block at lines 62-75 (verify: the consumer program carries no ExportedClass mention (FR-016)
- [X] T023 [P] [US1] Remove the `### include/speedgun-ng/speedgun-ng.hpp` section (heading + one data row, ~docs/pages/identifier-rename-map.md line 267-271) (verify: the section no longer exists (FR-011)
- [X] T024 [P] [US1] Strip the stale reference in cmake/variables.cmake line 14 (comment), include/speedgun-ng/counters.hpp line 10 (comment) and tools/dbc/dbc_doc_gate.py line 17 (docstring) (verify: no mention of the deleted header in each file (FR-011)
- [X] T025 [P] [US1] Strip the stale reference in tools/dbc/dbc_gate_common.py line 27 (docstring) (verify: no mention of the deleted header (FR-011)
- [X] T026 [US1] Bump SOVERSION 8 → 9 and VERSION 0.35.0 → 0.36.0 in CMakeLists.txt, recording the move beside each line (harness SOVERSION stays 22) (verify: the lines read 9 and 0.36.0 (FR-012)
- [X] T027 [US1] Verify zero ExportedClass mentions in the live file set (verify: `grep -rln -E 'ExportedClass' --exclude-dir=specs -r .` → 0 files (SC-005); `cmake --build build` links both archives (SC-006)

**Checkpoint**: the skeleton is gone end-to-end, the counters archive links, the version/SOVERSION move is recorded

## Phase 4: User Story 2: the gates stay green

**Goal**: the build, tests, consumer and every standing gate pass after the cleanup

**Independent Test**: build + ctest + the gate commands all pass (SC-006, SC-007)

- [X] T030 [US2] `cmake --build build`: both archives link (verify: exit 0, SC-006)
- [X] T031 [US2] `ctest --test-dir build --output-on-failure`: every remaining test passes, the speedgun-ng_test entry is gone (verify: all tests pass, SC-006)
- [X] T032 [P] [US2] format-check (`cmake --build build -t format-check`) (verify: exit 0, SC-007)
- [X] T033 [P] [US2] spell-check (`cmake --build build -t spell-check`) (verify: exit 0, SC-007)
- [X] T034 [P] [US2] prose-lint (`cmake --build build -t prose-lint`) (verify: exit 0, SC-007)
- [X] T035 [P] [US2] time-source gate (`bash test/time_source_gate.sh .`) (verify: exit 0, SC-007)
- [X] T036 [P] [US2] example-drift (`python3 tools/docs/example_drift.py .`) (verify: exit 0, SC-007)
- [X] T037 [P] [US2] DBC doc + pair gates (doxygen scratch + tools/dbc/dbc_doc_gate.py + tools/dbc/dbc_pair_gate.py) (verify: exit 0, interface count recorded in the implement report, SC-007)
- [X] T038 [US2] the downstream-consumer job builds the consumer program against the installed package (or a local install + build + run of test/consumer/main.cpp) (verify: exit 0, the catalog line prints, FR-016, SC-007)
- [X] T039 [P] [US2] FR-013/FR-007 verification: `git diff --stat origin/master -- include/speedgun-ng/` shows only the speedgun-ng.hpp deletion (no other exported header or layout changes); `git diff --stat origin/master -- specs/` → empty (FR-007); the harness SOVERSION line stays 22 (verify: zero other exported changes, FR-013, FR-007)

**Checkpoint**: SC-001..SC-007 all pass

## Phase 5: Polish & Cross-Cutting Concerns

- [X] T050 [P] Constraints: no edit to specs/ (FR-007) and no main-page update (IV.1 not triggered; both verified by `git diff --stat specs/` and `git diff --stat README.md example/`)
- [ ] T051 Release build: `cmake --preset=ci-ubuntu && cmake --build build` (the constitution's per-feature release-build obligation, IX)
- [X] T052 [P] Record the final implement report in this file: the head SHA measured at the end, the final dbc interface count, and the SC readings (SC-001..SC-007)

## Dependencies & Execution Order

- **Phase 1**: No dependencies; first, zero code touched.
- **Phase 2 (US3, P3)**: Depends on Phase 1. The rename sweep is self-contained; its reference updates land in the same sweep.
- **Phase 3 (US1, P1)**: Depends on Phase 2; the skeleton removal lands after the renames are in place (the consumer's build depends on the live state, and the skeleton removal is the last edit that touches the build).
- **Phase 4 (US2, P2)**: Depends on Phase 3; the gates pass only after every rename and every skeleton removal have landed.
- **Phase 5**: Depends on Phase 4.
- Dependency order: Phase 2 (references) → Phase 3 (skeleton) → Phase 4 (gates). The spec's own story order (P1 → P2 → P3) does not match this order; the skeleton removal lands between the renames and the gates.

### Parallel Opportunities
- Phase 1: T001 | T002 | T003 (disjoint paths)
- Phase 2: T011 | T012 | T013 | T014 | T015: five disjoint file groups
- Phase 3: T024 | T025 (disjoint docstrings); T020 | T021 | T022 are mostly sequential (they touch the same registration sites in test/CMakeLists.txt + CMakeLists.txt)
- Phase 4: T032 | T033 | T034 | T035 | T036 | T037 (six gate tasks, disjoint); T030/T031/T038 sequenced

### Within Each Story
- US3 (rename sweep): renames first, references second, verify last
- US1 (skeleton): file deletion → the consumer strip → the rename-map/docstrings → the SOVERSION move → link verification
- US2 (gates): build → tests → gates → consumer

## Implementation Strategy

- **MVP (Phase 1 + Phase 2 + Phase 3)**: the drift is eliminated end-to-end; SC-001..SC-005 pass at the Phase-3 checkpoint.
- **Then Phase 4**: the gates (build, ctest, every standing gate, the consumer) all pass.
- **Then Phase 5**: the records and the release build.
- Each phase is a trivially bisectable commit: Phase 1 (captures+gitkeeps), Phase 2 (renames+references), Phase 3 (skeleton+consumer+SOVERSION/version), Phase 4 (gates), Phase 5 (release build+records).

## Implement report

Head SHA before the records commit: 60455822 (the records commit lands on top of it)

SC readings (all measured at the branch head):

- SC-001: 0 tracked captures under `harness_host_record_roots/`; 0 root-level captures (the captures stay on disk)
- SC-002: 0 `.cmake` files violate `^[a-z0-9][a-z0-9_]*\.cmake$`
- SC-003: 0 tracked files under a populated directory match `.gitkeep`
- SC-004: 0 tracked live files reference any of the 14 old module names
- SC-005: `include/speedgun-ng/speedgun-ng.hpp` absent; 0 `ExportedClass` hits in the tracked live file set
- SC-006: `cmake --build build` links the archives; `ctest --test-dir build` 100% passed (192/192, one intentional skip); no `speedgun-ng_test` entry
- SC-007: format-check (exit 0), spell-check (exit 0), prose-lint (0 findings), time-source gate (clean), example-drift (exit 0), DBC doc + pair gates (exit 0, 345 interfaces, 0 gaps each), downstream-consumer (built + ran; installed catalog 385 = build-tree 385; embedded skylake rows 809 = 809)

Final DBC interface count: 345 (post-cleanup; the 4 ExportedClass entries left the gate).

Harness SOVERSION stays 22; the counters archive moves to SOVERSION 9; the project moves to 0.36.0.

Release build caveat: the ci-ubuntu and ci-rocky presets fail at configure in this local environment on cmake 4.5.1 (the vendored upstream trees trigger non-target-directive errors under the cmake-pedantic errors=dev preset); the failure is pre-existing and is not introduced by this feature. The local dev build, full ctest and every gate pass. The per-feature release build is the CI run on the PR. It is not a local one.
