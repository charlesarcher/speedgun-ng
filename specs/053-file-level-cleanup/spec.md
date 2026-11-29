# Feature Specification: File-Level Cleanup

**Feature Branch**: `053-file-level-cleanup`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "I want to take all this feedback and do a comprehensive file level cleanup from all the issues you've noted."

## Overview

The repository carries four file-level defects found by the two 2026-11-29 audits:

1. Two kinds of stale capture files are tracked in the tree — 209 committed copies under `harness_host_record_roots/` plus three fixed-name root captures — when the test suites that produce them are supposed to keep those files untracked.
2. Three `.gitkeep` placeholders sit in directories that contain real files.
3. Fourteen `.cmake` module files break the project's `lower_case_with_underscores` file-name convention (four capitalized, ten hyphenated).
4. The stale `ExportedClass` template skeleton — a public header, its translation unit, its test — is leftover from the project template, not part of the library.

This feature removes all four. Nothing changes behavior, no public API is renamed or redesigned — one stale public class is removed — and no gate, test, documentation page, or build configuration is redesigned. The reader learns nothing new about the project because of this feature; the repository simply contains fewer leftovers.

## Clarifications

### Session 2026-11-29

- **Q5:** Is the "interface count from 349" in the Edge Cases a live observation the implementer must re-verify, or a contract? → A: A live observation from the audit; the plan re-derives the count at the implement head and records it in the implement report, never a contract the implementer must match.
- **Q1:** Does the skeleton removal break the downstream-consumer job, whose program includes the deleted header? → A: Yes — test/consumer/main.cpp is in scope: strip the include, the ExportedClass construction and the stale comment, keep the entry point, simulationStart and the pmu-catalog check unchanged.
- **Q2:** Does the "no tracked file mentions ExportedClass" zero-hit claim include historical specs/? → A: No — "tracked live file" means outside specs/, matching SC-004's wording; the historical rename-map and specs/014 citations stay unedited.
- **Q3:** Does FR-011 mean removing the section or just its heading? → A: Removing the entire `### include/speedgun-ng/speedgun-ng.hpp` section — heading and row — so no trace of the deleted header remains.
- **Q4:** Which files does FR-014 require to carry no stale reference? → A: Also the two tools/dbc docstrings that cite the deleted header (dbc_doc_gate.py, dbc_gate_common.py) — drop the citation, keep the docstring's own content.
- **Q6:** Which number does this feature take on origin/master, where 052 is already taken? → A: 053-file-level-cleanup, cut from origin/master; the spec directory, feature branch and `.specify/feature.json` all renumber together. Branch created from origin/master rather than the stale local-master head, so the live tree is re-read at the implement head.
- **Q7:** What is the project version at the implement head, and what does it become? → A: 0.35.0 (specs/051-raw-events took it, with no public header moving), so the cleanup takes the next free minor, 0.36.0; the spec's earlier "0.34.0 → 0.35.0" reading was measured against the stale local-master head and is corrected here.

## Decisions

The request names four file-level issues found by two audits of this tree (a constitutional audit and a file-level audit, 2026-11-29, head `1f1f9b20`). Each one is taken as in scope, with explicit readings:

- **D-1 Number and branch.** The feature is `053` on `053-file-level-cleanup`, cut from `origin/master`. `specs/` on origin/master holds 001 to 052, and 052 is taken by `specs/052-intel-closeout-repairs` (the Intel closeout repairs feature), so 053 stands free; verified against `git ls-tree origin/master -- specs/` at branch time, not from memory. 049 and 051 stand tracked on origin/master (landed via their PRs); this feature leaves them alone.
- **D-2 Scratch captures stay on disk, leave the tree.** The committed `harness_host_record_roots/` captures and the three root-level captures are untracked (`git rm --cached`), never deleted. The host-record test suites write them fresh on every run, and `.gitignore` already covers the pattern; the tracked copies are stale since `c9f58897` committed them. Deleting a tracked capture would not change the tests and would leave the git status unreadable to the next reader.
- **D-3 The `.cmake` file renames apply to live files only.** `specs/` holds historical records of merged work; a file that was renamed after a spec was written stays cited as it stood, the same rule the constitution's own superseded artifacts follow. The renames touch `CMakeLists.txt`, `example/CMakeLists.txt`, `test/CMakeLists.txt`, `tools/CMakeLists.txt`, `.github/workflows/ci.yml`, `cmake/*.cmake`, `docs/pages/building.md`, `.specify/memory/constitution.md`, `tools/dbc/dependency_scan.sh` and `test/source/counters_topdown_source_test.cpp`.
- **D-4 The stale `ExportedClass` skeleton leaves the tree, and the version line moves to 0.35.0 with the counters archive's hand-kept `SOVERSION` moving 8 to 9.** Hard rule 12 asks the number to move with a public header change, and this feature removes the header, so the counters archive moves with it. The harness archive stays at 22, no other exported type, function, alias, or enumerator changes, and the project version takes the next free minor (0.35.0 → 0.36.0) beside the `SOVERSION` move. The stale skeleton names a consumer beyond its own test — `test/consumer/main.cpp` includes the header and constructs the class — so the skeleton removal also strips the include, the construction and the stale comment from that consumer, keeping the harness entry point and the pmu-catalog check unchanged. The archive-version history in `docs/pages/building.md` is not refreshed — it stops at 0.11.0 and is not maintained release by release; this feature does not rebuild that history.
- **D-5 The cleanup is file-level only.** The `Runner::run()` refactor (about 2,400 lines), the 21-row branch-coverage allowance and the coverage/docs owner-gate are recorded as decisions that want their own spec and an owner ruling, and are out of scope here. No behavior changes: no README section, no example region, no gate, no test.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The drift is eliminated (Priority: P1)

The developer inspects the tree and finds the file-level drift gone: no tracked scratch captures, no `.gitkeep` files in populated directories, no `.cmake` file that breaks the `lower_case_with_underscores` convention, no `ExportedClass` skeleton.

**Why this priority**: This is the request itself. The audits found the drift; this feature removes it.

**Independent Test**: `git ls-files` over the four areas the cleanup touches reports nothing, and the tree carries no `ExportedClass`.

**Acceptance Scenarios**:

1. **Given** the tree at the head of this feature, **When** the developer inspects `git ls-files`, **Then** zero files match `harness_host_record_roots/` and zero match the three root-level scratch names, zero match `.gitkeep` under a populated directory, zero `.cmake` files break `lower_case_with_underscores`, and `include/speedgun-ng/speedgun-ng.hpp` does not exist.
2. **Given** the tree after the cleanup, **When** the host-record suites run, **Then** the tree stays clean — the captures regenerate under `.gitignore`'s rule and no capture is tracked.

### User Story 2 - The gates stay green (Priority: P2)

The developer builds and tests the tree after the cleanup, and every gate the repository carries passes — the build, ctest, the format, spell, prose, time-source, DBC and example-drift gates.

**Why this priority**: The request asks for a cleanup, not a behavior change; a cleanup that regresses the build or a gate is not a cleanup.

**Independent Test**: a full build, ctest, and the machine gates all exit zero after the cleanup.

**Acceptance Scenarios**:

1. **Given** the tree mid-cleanup, **When** the gates run, **Then** the build links the counters library without the removed translation unit and the test entry that carried the `ExportedClass` test is gone with the file.
2. **Given** the final state, **When** ctest runs, **Then** every remaining test passes and the `speedgun-ng_test` entry no longer exists.
3. **Given** the final state, **When** the downstream-consumer job builds the consumer program against the installed package, **Then** it links, registers, reports and prints the catalog as before — no `ExportedClass` in the program, the same entry-point and catalog checks.

### User Story 3 - The references are complete (Priority: P3)

The developer searches the tree for every renamed module and the removed skeleton, and every live file names the new path or carries no reference to the removed names.

**Why this priority**: A rename that leaves one stale reference anywhere — a comment, a doc, a CI step — is a broken rename.

**Independent Test**: a grep over the tracked live files for each old module name and the old skeleton names reports zero hits.

**Acceptance Scenarios**:

1. **Given** the final tree, **When** the developer greps for each of the 14 old module names, **Then** no tracked live file (the live file set of the Key Entities) matches.
2. **Given** the final tree, **When** the developer greps for `ExportedClass`, **Then** no tracked live file mentions it.

### Edge Cases

- The committed scratch captures regenerate on the next host-record run: the gitignore covers the pattern and the pid-suffixed directories, so the tree must stay clean without any delete.
- `specs/` holds historical citations of the renamed modules; those stay exactly as they read — the feature never edits a merged spec to refresh a citation.
- The `dbc-gate` target and the `prose-lint` job are named by target name and job name, not by file name; the renames leave both.
- The constitution cites the two renamed modules by path (twice for `import_autotools_submodule`, once for `prose_lint.cmake`); the citations update in place, never by renumbering or restructuring the governance text.
- The DBC doc and pair gates scan the public headers; removing the header lowers the interface count (a live observation from the 2026-11-29 audit — 349 — re-derived at the implement head, not a number the implementer must match) — the gates must still pass over what remains.
- The counters library target declaration loses `source/speedgun-ng.cpp`; the target still carries its counters sources and links as a library.
- The downstream-consumer job is a live CI gate that builds the consumer program against the installed package: if the cleanup leaves the `<speedgun-ng/speedgun-ng.hpp>` include or the `ExportedClass` construction in `test/consumer/main.cpp`, that job fails at the compile step. The cleanup must strip both in the same change.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When the tree is inspected at the head of the cleanup, the tree shall not track any file under `harness_host_record_roots/`.
- **FR-002**: When the tree is inspected at the head of the cleanup, the tree shall not track `harness_host_record_schema.json`, `harness_host_record_stdout.txt`, or `harness_host_record_stderr.txt` at the repository root.
- **FR-003**: When the host-record suites run after the cleanup, they shall write their scratch captures into the working directory and the gitignore shall keep them untracked.
- **FR-004**: When the tree is inspected at the head of the cleanup, the tree shall not track any `.gitkeep` file whose directory holds other files.
- **FR-005**: When the tree is inspected at the head of the cleanup, every `.cmake` file under `cmake/` shall be named `lower_case_with_underscores` (V.1 N-9) with no exceptions, and the 14 files that break the convention shall be renamed: `EmbedPmuEvents.cmake` → `embed_pmu_events.cmake`, `ImportAutotoolsSubmodule.cmake` → `import_autotools_submodule.cmake`, `SimdjsonArchiveMerge.cmake` → `simdjson_archive_merge.cmake`, `VendoredArchiveMerge.cmake` → `vendored_archive_merge.cmake`, `dbc-gate.cmake` → `dbc_gate.cmake`, `dev-mode.cmake` → `dev_mode.cmake`, `docs-ci.cmake` → `docs_ci.cmake`, `install-config.cmake` → `install_config.cmake`, `install-rules.cmake` → `install_rules.cmake`, `lint-targets.cmake` → `lint_targets.cmake`, `prose-lint.cmake` → `prose_lint.cmake`, `prose-lint-targets.cmake` → `prose_lint_targets.cmake`, `spell-targets.cmake` → `spell_targets.cmake`, `project-is-top-level.cmake` → `project_is_top_level.cmake`.
- **FR-006**: When the 14 modules are renamed, every live file that references one — `include(...)` lines, `-P` invocations, `files(...)` lines, comments — shall carry the new path, without changing any cmake target name, preset name, option name, or package name.
- **FR-007**: When the renames land, the `specs/` tree shall carry no edits: the renamed modules stay cited by their old name in merged specs, as the constitution's own superseded-artifact rule requires.
- **FR-008**: When the cleanup lands, the tree shall not contain `include/speedgun-ng/speedgun-ng.hpp`.
- **FR-009**: When the cleanup lands, the tree shall not contain `source/speedgun-ng.cpp`, and the counters library target shall not list it as a source.
- **FR-010**: When the cleanup lands, the tree shall not contain `test/source/speedgun-ng_test.cpp`, and the test registration in `test/CMakeLists.txt` shall have no `speedgun-ng_test` entry.
- **FR-011**: When the cleanup lands, `docs/pages/identifier-rename-map.md` shall carry no `speedgun-ng.hpp` section at all — heading and one data row, removed together, `cmake/variables.cmake`, `include/speedgun-ng/counters.hpp` and the two `tools/dbc/` docstrings that cite the deleted header (`dbc_doc_gate.py`, `dbc_gate_common.py`) shall carry no stale reference to it.
- **FR-012**: When the cleanup lands, the counters archive `SOVERSION` shall move from 8 to 9 and the move shall be recorded beside the `SOVERSION` line, the project version shall move from 0.35.0 to 0.36.0 beside the `VERSION` line, and no other number in the build system shall change.
- **FR-013**: When the cleanup lands, no exported class, function, alias, enumerator, or layout in the counters archive shall change beyond the removal of the `ExportedClass` skeleton.
- **FR-014**: When the cleanup lands, every tracked live file shall reference each renamed module by its new path, and no tracked live file shall carry a stale reference to the deleted skeleton.
- **FR-015**: After the cleanup, every machine gate the repository carries — format-check, spell-check, prose-lint, time-source, DBC doc and pair gates, example-drift, and the full build and ctest — shall pass.
- **FR-016**: When the cleanup lands, `test/consumer/main.cpp` shall carry no `<speedgun-ng/speedgun-ng.hpp>` include, no `ExportedClass` construction, and no comment citing the deleted header; its harness entry point, `simulationStart` call and pmu-catalog check shall stay unchanged, so the downstream-consumer job builds against the installed package as before.

### Key Entities *(include if feature involves data)*

- **Committed scratch capture**: a pid-suffixed or fixed-name capture written by the two host-record suites into the repository root; it is a by-design scratch output the gitignore rule keeps untracked.
- **Orphaned `.gitkeep`**: an empty placeholder whose parent directory holds real files.
- **CMake module file**: a file under `cmake/` that is referenced by `include()` in the build or by `-P` invocation in the CI or developer gates; named by convention, not by target.
- **Stale skeleton**: the `ExportedClass` template skeleton — a public header, its translation unit, its test, its rename-map entry, and the consumer program that included the header — whose consumer was that test and that consumer program.
- **Tracked live file**: a tracked file under `include/`, `source/`, `test/`, `example/`, `tools/`, `docs/pages/`, `docs/schema/`, `cmake/`, the CMake entry files, `.github/workflows/`, `.specify/memory/`, or the repository-root governance files — anything other than `specs/`, `external/`, `build/`, `build-tidy/` and the untracked scratch directories. The zero-hit claims in SC-004 and SC-005 apply to this set, and `specs/` holds historical citations that stay unedited (FR-007).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `git ls-files harness_host_record_roots` reports 0 files, and the three root scratch names report 0 tracked files.
- **SC-002**: every `.cmake` file under `cmake/` matches `^[a-z0-9][a-z0-9_]*\.cmake$` — 0 violations.
- **SC-003**: no tracked file under a populated directory matches `.gitkeep` — 0 violations.
- **SC-004**: no tracked live file references any old module name — 0 hits across the tracked live file set.
- **SC-005**: `include/speedgun-ng/speedgun-ng.hpp` does not exist; no tracked live file mentions `ExportedClass` — 0 hits.
- **SC-006**: `cmake --build build` links the counters library and `ctest --test-dir build` passes with no `speedgun-ng_test` entry — every remaining test passes.
- **SC-007**: format-check, spell-check, prose-lint, time-source, DBC doc and pair gates, and example-drift all exit 0 after the cleanup.

## Assumptions

- The cleanup is file-level hygiene, not a behavior change: no README section, no example region, no gate configuration changes, and no new gate or test is added. The main page is unchanged (IV.1 is not triggered).
- `specs/`, `docs/images/`, `build/`, `build-tidy/`, `prompt.md`, `validation/`, and the untracked `049-names-old-records/` and `051-raw-events/` directories are all out of scope and are not edited, moved, or deleted.
- The ten hyphenated and four capitalized `cmake/*.cmake` files are all in scope for the `lower_case_with_underscores` convention (V.1 N-9); the CMake target names, preset names, option names, and package names that are exempt from the naming rule are unchanged.
- The committed scratch captures stay on disk after `git rm --cached`; the filesystem is never mutated beyond the untrace.
- `test/consumer/main.cpp` is in scope (FR-016): its `ExportedClass` include and construction leave the file with the header, and nothing else in the consumer changes — the harness entry point, `simulationStart` and the pmu-catalog check stand as they are, so the downstream-consumer job still exercises link, registration, the report and the catalog.
- The constitution and `docs/pages/building.md` are edited only where they cite a renamed module path; no governance text changes.
- The counters archive's `SOVERSION` moves 8 to 9 and the project version moves 0.35.0 to 0.36.0 with the header removal (hard rule 12); the harness archive stays at 22.
- No public header or test outside the skeleton changes, so no other ABI-bearing number moves.
- The three `.gitkeep` removals carry no behavior; empty directories left behind are never tracked.

## Constitution Checklist

- Main-page impact check (IV.1): no. The cleanup changes no user-visible behavior, no README section, and no `example/` region; the page teaches no `.cmake` module name and no skeleton header.
- Anti-slop check: minimal, surgical, traceable — every changed line traces to one of the four scopes above; no drive-by refactors are permitted.
