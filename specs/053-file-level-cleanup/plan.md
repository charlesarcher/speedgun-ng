# Implementation Plan: File-Level Cleanup

**Branch**: `053-file-level-cleanup` | **Date**: 2026-11-29 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/053-file-level-cleanup/spec.md`

## Summary

The repository carries four file-level defects found by the two 2026-11-29 audits: (1) 209 committed scratch captures under `harness_host_record_roots/` plus three fixed-name root captures the host-record suites write into the working directory; (2) three orphaned `.gitkeep` files in populated directories; (3) fourteen `.cmake` module files that break the `lower_case_with_underscores` convention (four capitalized, ten hyphenated); (4) the stale `ExportedClass` template skeleton — a public header, its translation unit, its test, and its consumers — left over from the project template. This plan untracks the captures, removes the placeholders, renames the fourteen modules with every reference updated, and removes the skeleton — with the counters archive's hand-kept `SOVERSION` moving 8 to 9 and the project version moving 0.35.0 to 0.36.0, because the header goes away (hard rule 12). `specs/` holds historical records and is never edited. No behavior changes.

The approach: four phases in ascending risk — Phase 1 untracks the captures and removes the placeholders (no code touched); Phase 2 renames the fourteen modules with their live references and the CI workflow updated; Phase 3 removes the skeleton including its live consumers and the consumer program's stale include/comment; Phase 4 verifies everything with the standing gates. The cleanup is surgical and evidence-backed: every file carries an exact line cite of its reference, so no orphaned reference survives.

## Technical Context

**Language/Version**: C++23 (`cxx_std_23`); the cleanup is file-level, so no source code changes except the skeleton removal.

**Primary Dependencies**: none added or removed. No new library, no new tool. The cleanup touches CMake modules, Makefiles, docs, one live tools file (`tools/dbc/dependency_scan.sh`), and one CI workflow — no source file.

**Storage**: no file format, no schema, no data change. The scratch captures stay on disk; only their index entries leave.

**Testing**: frameworkless C++ test binaries + shell/python gate scripts, all driven by CTest. This feature removes exactly one test entry (`speedgun-ng_test`) and adds none; every other test is unchanged and must pass.

**Target Platform**: Linux on x86-64 (the CI runners); the `ci-ubuntu` and `ci-rocky` presets. macOS and Windows stay unsupported.

**Project Type**: two static archives with a CLI front end. This change touches the counters archive alone (the harness reaches no new header and its SOVERSION stays 22).

**Performance Goals**: none priced. A file-level cleanup costs nothing on the measured path; the design must not touch the `Runner::run()` function (recorded as out of scope).

**Constraints**: `specs/` never edited (historical records); the `dbc-gate` target and `prose-lint` job keep their names (targets and jobs are not file names); the scratch captures stay on disk (`git rm --cached`, never delete); no gate, spec, or tooling is redesigned. The constitution's V.1 N-9 file-name rule applies to the fourteen modules (FR-005).

**Scale/Scope**: four phases, ~250 tracked paths removed or renamed, 14 module renames, two line-level edits in the consumer, two tools docstrings, one rename-map section, and one comment each in `cmake/variables.cmake`, `include/speedgun-ng/counters.hpp` and `docs/pages/identifier-rename-map.md`.

## Constitution Check

**Pre-implementation gate (2026-11-29, head of branch `053-file-level-cleanup` @ `8f5fd652`)**:

- Builds: the branch builds at origin/master (the branch carries no changes to the build logic; the four phases change files, not the build graph).
- Tests: `ctest --test-dir build` — 100% passed (189 pass + 1 intentional skip, 0 failures) at the branch head.
- Coverage/DBC: 349 interfaces, 0 gaps (re-derived against the live head).
- Static analysis: `readability-identifier-naming` reports zero findings (the gates check identifiers, not files; the renames touch file names).
- Format/spell/prose/time-source: all clean at the branch head.
- No violation of I (standard-first), II (design-by-contract), III (R-DCUT), IV (docs), V (style), VI (tests), VIII (gates), X (anti-slop) is introduced — this feature removes code and stale files, it does not add behavior.

**Post-design re-check**: none — the plan carries no gate violations. Complexity is not inflated: the four phases each carry a binary verify; nothing exceeds the brief.

## Project Structure

### Documentation (this feature)

```text
specs/053-file-level-cleanup/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output (verification guide)
├── contracts/           # Phase 1 output (acceptance invariants)
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
.
├── CMakeLists.txt                 # the include(...) lines and the skeleton's file list
├── example/CMakeLists.txt         # include(../cmake/project_is_top_level.cmake)
├── test/CMakeLists.txt            # speedgun-ng_test registration removed
├── tools/CMakeLists.txt           # include(../cmake/project_is_top_level.cmake)
├── cmake/                         # 14 renames + internal references
├── .github/workflows/ci.yml       # 3 file references (prose-lint, docs-ci, install-rules)
├── docs/pages/building.md         # 1 file reference (prose-lint)
├── .specify/memory/constitution.md  # 3 file references (import_autotools_submodule x2, prose_lint)
├── tools/dbc/dependency_scan.sh    # the grep pattern (dbc-gate.cmake -> dbc_gate.cmake)
├── test/source/counters_topdown_source_test.cpp  # 1 comment citation
├── test/consumer/main.cpp          # strip the include, construction and comment
├── test/source/speedgun-ng_test.cpp # deleted
├── include/speedgun-ng/speedgun-ng.hpp # deleted
├── source/speedgun-ng.cpp          # deleted
├── cmake/variables.cmake           # stale comment removed
├── include/speedgun-ng/counters.hpp # stale comment rewritten
├── docs/pages/identifier-rename-map.md # section removed
├── tools/dbc/dbc_doc_gate.py       # docstring citation dropped
├── tools/dbc/dbc_gate_common.py    # docstring citation dropped
├── harness_host_record_roots/      # untracked only (git rm --cached)
├── harness_host_record_schema.json # untracked only
├── harness_host_record_stdout.txt  # untracked only
├── harness_host_record_stderr.txt  # untracked only
├── source/counters/.gitkeep        # deleted
├── source/counters/detail/.gitkeep # deleted
└── source/counters/linux_pmu/.gitkeep # deleted
```

**Structure Decision**: the file set is the union of the spec's four scopes and nothing else. No new files ship in this feature; the build graph is unchanged apart from the 14 renames and the removed translation unit.

## Design

### Phase 1: Untrack the captures and remove the placeholders

**1.1** `git rm --cached` the 209 files under `harness_host_record_roots/` and the three root-level captures — the files stay on disk.
**1.2** `git rm` the three `.gitkeep` files.

**Verify**: `git ls-files harness_host_record_roots | wc -l` → 0; `git ls-files | grep -E '^harness_host_record_(schema|stdout|stderr)'` → 0 lines; no `.gitkeep` tracked; `git status` clean (only the `.gitignore`-covered captures unchanged).

### Phase 2: The 14 cmake module renames

**2.1** `git mv` each of the 14 modules to its new name (exact old → new mapping in the spec FR-005).
**2.2** Update every live reference (the grep-confirmed list, exact lines at `8f5fd652`): the bare `include(ImportAutotoolsSubmodule)` at `CMakeLists.txt:208` → `include(import_autotools_submodule)` and the internal comment at `cmake/ImportAutotoolsSubmodule.cmake:9` → `#   include(import_autotools_submodule)`; the `include()` lines at `CMakeLists.txt:93` (`project-is-top-level.cmake`), `:304` (`SimdjsonArchiveMerge.cmake`), `:1035` (`VendoredArchiveMerge.cmake`), `:1108` (`EmbedPmuEvents.cmake`), `:1142` (`dbc-gate.cmake`), `:1143` (`dev-mode.cmake`), `:485` (`install-rules.cmake`); the `-P` invocations and comments at `.github/workflows/ci.yml:750`, `:1382` (`prose-lint.cmake`), `:1470` (`docs-ci.cmake`); the `FILES cmake/install-config.cmake` line at `cmake/install-rules.cmake:51`; the comments at `CMakeLists.txt:323` and `:695`; the internal references in `cmake/SimdjsonArchiveMerge.cmake` (lines 6, 16, 19), `cmake/VendoredArchiveMerge.cmake` (lines 14, 28), `cmake/dev-mode.cmake` (lines 19-21), `cmake/prose-lint-targets.cmake` (line 5), `cmake/validate.cmake` (lines 9, 31); the `example/CMakeLists.txt`, `test/CMakeLists.txt`, `tools/CMakeLists.txt` `project_is_top_level.cmake` includes (line 5 each); the comment at `docs/pages/building.md:321` (`prose-lint.cmake`); the citations at `.specify/memory/constitution.md:366`, `:744`, `:763`; the grep pattern at `tools/dbc/dependency_scan.sh:141`; the comment at `test/source/counters_topdown_source_test.cpp:8`.

**Verify**: every `.cmake` under `cmake/` matches `^[a-z0-9][a-z0-9_]*\.cmake$`; no live file mentions any old module name; `cmake --build build` links.

### Phase 3: Remove the skeleton

**3.1** Delete `include/speedgun-ng/speedgun-ng.hpp`, `source/speedgun-ng.cpp`, `test/source/speedgun-ng_test.cpp`; remove the whole `speedgun-ng_test` block from `test/CMakeLists.txt:33-39` (the blank line, `add_executable`, `target_link_libraries`, `target_compile_features`, the blank line and `add_test` — leaving the section header and the DBC tests intact); strip `source/speedgun-ng.cpp` from the `add_library(speedgun-ng_speedgun-ng ...)` declaration at `CMakeLists.txt:115-118`, keeping the target declaration, its ALIAS and everything below it — the target still carries its counters sources and links as a library.
**3.2** Strip `test/consumer/main.cpp`: remove the stale comment at lines 7-13 (the lines claiming the file routes consumers through the skeleton); remove the `<speedgun-ng/speedgun-ng.hpp>` include at line 33; remove the `ExportedClass const library;` construction at line 52, the `if (library.name() == nullptr) { return 1; }` guard at lines 54-56 (it typechecks only with the construction); keep the harness entry point via `sg::speedgunMain(argc, argv)` at line 60, the `sg::simulationStart();` call at line 53, and the pmu-catalog block at lines 62-75 — the consumer's real job.
**3.3** Remove the stale references: the `speedgun-ng.hpp` section (heading + one row) in `docs/pages/identifier-rename-map.md`; the comment in `cmake/variables.cmake`; the comment in `include/speedgun-ng/counters.hpp`; the docstrings in `tools/dbc/dbc_doc_gate.py` and `tools/dbc/dbc_gate_common.py`.
**3.4** Bump the counters archive `SOVERSION` 8 → 9 and record the move beside the `SOVERSION` line; bump the version 0.35.0 → 0.36.0 beside the `VERSION` line. Harness stays at 22.

**Verify**: no tracked live file mentions `ExportedClass`; the counters archive links; the harness archive stays unchanged; the DBC doc and pair gates pass (the interface count drops from 349 — record the exact live count in the implement report); the consumer builds against the installed package.

### Phase 4: Verification

- `cmake --build build` links both archives.
- `ctest --test-dir build` passes (the `speedgun-ng_test` entry gone; every other test passes).
- format-check, spell-check, prose-lint, time-source, example-drift, DBC doc and pair gates — all exit 0.
- Final grep: zero tracked live file mentions an old module name or `ExportedClass`.

**Verify**: every SC in spec.md passes.

## Test Plan

This feature adds no tests; verification is the standing gate suite. The plan-level verify per phase is:

- Phase 1: `git ls-files harness_host_record_roots | wc -l` → 0; `git ls-files | grep -E '^harness_host_record_(schema|stdout|stderr)'` → 0; `git ls-files | grep '\.gitkeep'` → 0.
- Phase 2: `ls cmake/*.cmake` shows only `lower_case_with_underscores` names; `grep -rn 'EmbedPmuEvents\|ImportAutotoolsSubmodule\|SimdjsonArchiveMerge\|VendoredArchiveMerge\|dbc-gate\.cmake\|dev-mode\.cmake\|docs-ci\.cmake\|install-config\.cmake\|install-rules\.cmake\|lint-targets\.cmake\|prose-lint\.cmake\|spell-targets\.cmake\|project-is-top-level\.cmake\|prose-lint-targets\.cmake' --exclude-dir=specs -r .` → 0 live hits.
- Phase 3: `grep -rn 'ExportedClass' --exclude-dir=specs -r .` → 0 hits; no tracked file under `include/`, `source/`, `test/`, `tools/`, `example/`, `.github/` references the deleted header; consumer builds.
- Phase 4: build + ctest + gates; SC-001..SC-007 all pass.

## Constitution Check: design re-check

Post-design, no gate violation is introduced — the plan is file operations plus a version bump, no new code, no new dependencies, no API change beyond the removal the spec carries. Complexity Tracking stays empty.

## Complexity Tracking

(No violations — the plan is a file-level cleanup inside the existing build graph.)
