# Contracts: File-Level Cleanup

Acceptance invariants for each phase. Format: the invariant | the check that proves it.

## Phase 1 — captures and placeholders

- Invariant: `git ls-files harness_host_record_roots` reports 0 files, and zero of the three root captures are tracked.
  Check: `git ls-files harness_host_record_roots | wc -l` → 0; `git ls-files | grep -E '^harness_host_record_(schema|stdout|stderr)' | wc -l` → 0
- Invariant: no tracked `.gitkeep` exists in a populated directory.
  Check: `git ls-files | grep '\.gitkeep'` → 0 lines
- Invariant: the scratch captures remain on disk and the gitignore keeps the pattern untracked.
  Check: `git check-ignore -v harness_host_record_zzz_new_file.json` → match at `.gitignore`; files remain on disk

## Phase 2 — renames

- Invariant: every `.cmake` file under `cmake/` matches `^[a-z0-9][a-z0-9_]*\.cmake$`.
  Check: `for f in cmake/*.cmake; do basename $f | grep -q '^[a-z0-9][a-z0-9_]*\.cmake$' || echo $f; done` → empty
- Invariant: no tracked live file (outside `specs/`) references any old module name.
  Check: `grep -rln -E '<old-names>' --exclude-dir=specs -r .` → 0 files
- Invariant: no cmake target, preset, option, or package name changes; no exported surface changes.
  Check: `git diff --stat` on CMakeLists.txt shows only `include()` lines, comments and the skeleton file list

## Phase 3 — skeleton removal

- Invariant: no tracked live file mentions `ExportedClass`.
  Check: `grep -rln 'ExportedClass' --exclude-dir=specs -r .` → 0 files
- Invariant: the counters archive links with the removed TU; the harness archive is unchanged.
  Check: `cmake --build build` → exit 0; harness SOVERSION line unchanged
- Invariant: the `SOVERSION` line records the 8 → 9 move; the `VERSION` line records the 0.35.0 → 0.36.0 move.
  Check: `grep -n 'SOVERSION\|VERSION' CMakeLists.txt` → counters 9, harness 22, version 0.36.0
- Invariant: the consumer program builds and prints as before.
  Check: the downstream-consumer CI job (or a local install + build + run of `test/consumer/main.cpp`) → exit 0 with the catalog line

## Phase 4 — verification

- Invariant: every SC passes (SC-001..SC-007).
  Check: the Phase 4 block of quickstart.md → all green
