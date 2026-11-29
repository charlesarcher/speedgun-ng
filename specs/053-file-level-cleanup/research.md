# Research: File-Level Cleanup

**Feature**: 053-file-level-cleanup | **Date**: 2026-11-29
**Head**: `8f5fd652` (origin/master, head of the branch)

## Measurement

The plan-phase facts, measured against the live tree (not the stale audit):

### Scope 1: the committed scratch captures

- `git ls-files harness_host_record_roots | wc -l` → **209** (836 KB, all pid-suffixed by suite name — the two host-record suites' captures).
- `git ls-files | grep -E '^harness_host_record_(schema|stdout|stderr)'` → **3** (`harness_host_record_schema.json`, `harness_host_record_stderr.txt`, `harness_host_record_stdout.txt`).
- Both suites write these into the working directory on every run (test/source/harness_host_record_test.cpp:367,434-435,528; test/source/harness_host_record_schema_test.cpp:467,469,528). The `.gitignore` rule `/harness_host_record_*` already covers the pattern (verified with `git check-ignore` on a new file — it matches); the tracked copies are stale since `c9f58897` committed them (2026-10-30, the host-record squash).
- Decision: `git rm --cached` the 209 + 3 — the files stay on disk, only the index entries leave. Delete = data loss on a fresh clone for a file the suite regenerates anyway.

### Scope 2: the orphaned .gitkeep files

- `git ls-files '*.gitkeep'` → **3**: `source/counters/.gitkeep`, `source/counters/detail/.gitkeep`, `source/counters/linux_pmu/.gitkeep`.
- All three parent directories hold live files (source/counters/: 7 top-level `.cpp` + 2 subdirectories (`detail/` with 5 `.hpp`, `linux_pmu/` with 18 live files)).
- Decision: delete. The placeholders have no purpose once the directories are populated.

### Scope 3: the 14 cmake renames

Every `.cmake` file under `cmake/` was checked against `lower_case_with_underscores`. 14 break the convention (4 capitalized, 10 hyphenated). Nothing else: the remaining 10 are already compliant; target names, preset names, option names and package names are exempt by design.

| # | Old → New |
| --- | --- |
| 1 | EmbedPmuEvents.cmake → embed_pmu_events.cmake |
| 2 | ImportAutotoolsSubmodule.cmake → import_autotools_submodule.cmake |
| 3 | SimdjsonArchiveMerge.cmake → simdjson_archive_merge.cmake |
| 4 | VendoredArchiveMerge.cmake → vendored_archive_merge.cmake |
| 5 | dbc-gate.cmake → dbc_gate.cmake |
| 6 | dev-mode.cmake → dev_mode.cmake |
| 7 | docs-ci.cmake → docs_ci.cmake |
| 8 | install-config.cmake → install_config.cmake |
| 9 | install-rules.cmake → install_rules.cmake |
| 10 | lint-targets.cmake → lint_targets.cmake |
| 11 | prose-lint.cmake → prose_lint.cmake |
| 12 | prose-lint-targets.cmake → prose_lint_targets.cmake |
| 13 | spell-targets.cmake → spell_targets.cmake |
| 14 | project-is-top-level.cmake → project_is_top_level.cmake |

**Live reference sites** (grep-confirmed):
- `cmake/ImportAutotoolsSubmodule.cmake`: line 9 (internal comment `#   include(ImportAutotoolsSubmodule)` — part of the renamed module's own text)
- `CMakeLists.txt`: lines 93-94 (`project-is-top-level.cmake`, `variables.cmake` — the latter NOT renamed), 208 (bare `ImportAutotoolsSubmodule`), 304 (`SimdjsonArchiveMerge.cmake`), 323 (comment), 485 (`install-rules.cmake`), 695 (comment), 1035 (`VendoredArchiveMerge.cmake`), 1108 (`EmbedPmuEvents.cmake`), 1142-1143 (`dbc-gate.cmake`, `dev-mode.cmake`)
- `example/CMakeLists.txt:5`, `test/CMakeLists.txt:5`, `tools/CMakeLists.txt:5` (`project-is-top-level.cmake`)
- `cmake/SimdjsonArchiveMerge.cmake`: lines 6, 16, 19 (comment + `include()` of `VendoredArchiveMerge.cmake`)
- `cmake/VendoredArchiveMerge.cmake`: lines 14, 28 (comments)
- `cmake/dev-mode.cmake`: lines 19-21 (`lint-targets`, `spell-targets`, `prose-lint-targets`)
- `cmake/install-rules.cmake`: line 51 (`FILES cmake/install-config.cmake`)
- `cmake/prose-lint-targets.cmake`: line 5 (`-P .../prose-lint.cmake`)
- `cmake/validate.cmake`: lines 9, 31 (comments)
- `.github/workflows/ci.yml`: line 750 (comment), line 1382 (`prose-lint.cmake` — the lint.cmake at line 37 is NOT renamed), line 1470 (`docs-ci.cmake`)
- `docs/pages/building.md`: line 321 (`prose-lint.cmake`); line 259 (`lint.cmake` — NOT renamed, untouched)
- `.specify/memory/constitution.md`: lines 366, 744 (`ImportAutotoolsSubmodule.cmake`), 763 (`prose-lint.cmake`)
- `tools/dbc/dependency_scan.sh`: line 141 (the `'dbc-gate.cmake'` grep pattern)
- `test/source/counters_topdown_source_test.cpp`: line 8 (comment citing `cmake/EmbedPmuEvents.cmake`)
- `specs/` — historical, NEVER edited

**Note on `CMakeLists.txt:208`**: the bare `include(ImportAutotoolsSubmodule)` resolves via `CMAKE_MODULE_PATH`; the new form is the bare `include(import_autotools_submodule)`.

### Scope 4: the stale skeleton

- Skeleton files: `include/speedgun-ng/speedgun-ng.hpp` (public header, installed), `source/speedgun-ng.cpp` (the TU + the `add_library(... source/speedgun-ng.cpp)` declaration in CMakeLists.txt), `test/source/speedgun-ng_test.cpp` (the only consumer, deleted).
- Live references: cmake/variables.cmake:14 (comment), include/speedgun-ng/counters.hpp:10 (comment), test/consumer/main.cpp (comment line 8, include line 33, `ExportedClass` at line 52), docs/pages/identifier-rename-map.md (section + one data row, lines 267-271), tools/dbc/dbc_doc_gate.py:17 (docstring), tools/dbc/dbc_gate_common.py:27 (docstring), test/source/speedgun-ng_test.cpp (the test), and CMakeLists.txt's `add_library` declaration (source/speedgun-ng.cpp) + the export-header target property.
- Decision: strip the consumer program to entry point + simulationStart + pmu-catalog check (the consumer's real job), rewriting the stale comment.
- DBC doc gate at the implement head: 349 interfaces, 0 gaps — recorded live (re-derived); the implement report records the count after the header goes away.
- Decision: `SOVERSION 8` → 9 (public header change — hard rule 12); `VERSION 0.35.0` → 0.36.0; harness stays at 22.

## Decision log

- **N-9 convention**: file names — applied to modules. Target names, preset names, option names and package names exempt (constitution V.1 N-9).
- **No spec edits**: merged specs stay unedited, even where they cite renamed modules.
- **No gate redesign**: existing gates, ctest, and the consumer CI job are the acceptance signals.
- **No test added**: the cleanup is verified by the standing gates.
- **Scratch captures stay on disk**: only index entries leave (D-2).
- **`specs/` excluded from the live-file set**: zero-hit claims exclude specs/ (SC-004, SC-005).
