# Data Model: File-Level Cleanup

**Feature**: 053-file-level-cleanup | **Date**: 2026-11-29

Four entities, each with a before/after shape. No storage, schema, or data model is created — this cleanup changes file placement, not data.

## Entity 1: Committed scratch capture

- **What it is**: a pid-suffixed copy or a fixed-name file written into the working directory by `harness_host_record_test` / `harness_host_record_schema_test` on every run.
- **Before**: 209 tracked files under `harness_host_record_roots/` + 3 tracked root files; `.gitignore` covers the pattern; the tracked copies are stale since `c9f58897`.
- **After**: zero tracked files; files remain on disk (harness regenerates them per run); the index leaves; the `.gitignore` rule is unchanged.
- **Constraints**: never deleted (data loss on the next reader's disk); never re-tracked.

## Entity 2: Orphaned .gitkeep

- **What it is**: an empty placeholder file sitting in a directory that holds real files.
- **Before**: 3 tracked files (`source/counters/`, `source/counters/detail/`, `source/counters/linux_pmu/`).
- **After**: zero tracked `.gitkeep` files in populated directories.
- **Constraints**: empty directories left behind are never tracked.

## Entity 3: CMake module file

- **What it is**: a file under `cmake/` referenced by `include()` in the build, by `-P` invocation in the CI workflow, or by internal references inside other cmake modules.
- **Before**: 24 files; 14 break `lower_case_with_underscores` (4 capitalized, 10 hyphenated).
- **After**: 24 files, every name matching `^[a-z0-9][a-z0-9_]*\.cmake$`.
- **Constraints**: target names, preset names, option names and package names stay; `specs/` citations stay unchanged (historical).

## Entity 4: Stale skeleton (ExportedClass)

- **What it is**: the template-project `ExportedClass` skeleton — public header, translation unit, test, and every live consumer.
- **Before**: installed public header + its TU + one test + the consumer program (imports and constructs the class) + stale citations in five live files.
- **After**: deleted files; live references removed; the consumer program carries no `ExportedClass` mentions; the counters archive's `SOVERSION` moves 8 → 9 (public header change); the project version moves 0.35.0 → 0.36.0.
- **Constraints**: no other exported type, function, alias, enumerator, or layout changes; the harness archive's `SOVERSION` stays 22.
