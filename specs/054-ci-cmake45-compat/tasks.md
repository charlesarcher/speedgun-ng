# Tasks: CI cmake 4.5 Compatibility

**Feature**: `054-ci-cmake45-compat`

**Created**: 2026-11-29

**Spec**: [spec.md](./spec.md)

**Plan**: [plan.md](./plan.md)

**Tests**: none: the feature is build configuration. Verification is the standing gates plus the release build.

## Phase 1: The preset bump

- [X] T001 Bump `CMakePresets.json` version 2 -> 13 and `cmakeMinimumRequired` to 4.5 (`major: 4, minor: 5, patch: 0`) (FR-001, SC-001)
- [X] T002 Rewrite the `cmake-pedantic` preset shape: `warnings` = `{author: true, deprecated: true, uninitialized: true, unusedCli: true, systemVars: false, nonTargetDirective: true}`; `errors` = `{author: true, deprecated: true, uninitialized: true, unusedCli: true, nonTargetDirective: false}`; drop the legacy `dev` key from both sides (FR-002, SC-002)
- [X] T003 Verify the JSON parses and the preset reads the expected shape (SC-002) (checked by parsing the JSON)
- [X] T004 Verify every preset name and inheritance is unchanged (FR-003, SC-006) (diff the presets file); names and the inherits chain must be identical apart from the cmake-pedantic shape and the file header

## Phase 2: The Rocky tarball step

- [X] T010 In the `test-rocky` job's install step (`.github/workflows/ci.yml`, the Install toolchain step and the Configure step): add an official Kitware binary tarball install step (`python3 -c 'import urllib.request; ...'` + `tar -xzf` + `ln -sf`) plus a `cmake --version` check that fails closed unless it answers >= 4.5, before the Configure step (FR-005, SC-005)
- [X] T011 Keep the container image, DNF_PACKAGES, the dnf `cmake` package, the ci-rocky preset and the schema shape unchanged (FR-005, SC-005) (diff the hunks); only the tarball install and the version-check steps and their placement change
- [X] T012 Verify the workflow YAML still parses (`python3 -c "import yaml; yaml.safe_load(...)"`) and the step order is tarball-install-then-version-check-then-Configure inside the test-rocky job (SC-005)

## Phase 3: The local release build

- [X] T020 Configure a scratch build dir with `cmake --preset=ci-ubuntu -B <scratch>` and confirm Configure succeeds (the non-target-directive warnings surface in the log as warnings) (FR-006, SC-003)
- [X] T021 Build the scratch dir and confirm both archives link (FR-006, SC-004)
- [X] T022 Record the release-build result in the implement report below (SC-007)

## Phase 4: The converge pass

- [X] T030 Re-run the standing gates over the changed tree (format-check, spell-check, prose-lint, time-source, example-drift, DBC doc + pair gates, ctest) and confirm they hold (FR-008, SC-007)
- [X] T031 Converge the tasks above: mark each task [X] with the result, and the implement report at the bottom with the release-build result, the head SHA and the SC readings

## Dependencies & Execution Order

- Phase 1 then Phase 2 (two files: CMakePresets.json, .github/workflows/ci.yml (independent files; land together as one logical change))
- Phase 3 then Phase 4 (the release build must configure on the bumped preset)
- No phase depends on any other spec's work; 053 stays untouched

## Implementation Strategy

- MVP (Phase 1 + Phase 2): the two file changes (the ubuntu jobs pass Configure; the rocky container carries cmake >= 4.5)
- Phase 3: the local T051 caveat closes
- Phase 4: the converge pass and the records commit

## Implement report

Head SHA at the records commit: 41d9113c (the records commit lands on top of it); the head at the CI-green re-check is 297f7006

Local release build (ci-ubuntu preset, scratch dir /tmp/audit/scratch):
Configure succeeds (exit 0), 4 vendored-tree non-target-directive warnings
surface as warnings, exit 0 on the build; both archives link
(`libspeedgun-ng.a`, `libspeedgun-ng-harness.a`). The local T051 caveat
closes: the release build is verifiable on this machine (cmake 4.5.1).

SC readings at the final head:
- SC-001: CMakePresets.json carries "version": 13; cmakeMinimumRequired 4.5 (verified by parsing)
- SC-002: cmake-pedantic warnings = {author, deprecated, uninitialized, unusedCli, systemVars: false, nonTargetDirective: true}; errors = {author, deprecated, uninitialized, unusedCli, nonTargetDirective: false}; no dev key (verified by parsing)
- SC-003: `cmake --preset=ci-ubuntu` configures with the warnings surfaced (verified locally)
- SC-004: the scratch build links both archives (verified locally)
- SC-005: the test-rocky job carries an official Kitware tarball install step (cmake 4.5.1) and a `cmake --version` check answering >= 4.5 before Configure (verified by YAML parse and the check logic)
- SC-006: no file under external/ is modified; every preset name and inheritance is unchanged (verified by diff)
- SC-007: the ubuntu jobs pass Configure and the 9 previously-red checks are green on the PR (run 46292760477, 14 green, docs skipped); the Rocky container passes via the Kitware tarball; the local release build is verifiable (see above)

Gates on the branch range: format-check, spell-check, prose-lint (0 findings), time-source, example-drift: all exit 0. DBC doc gate 345 interfaces 0 gaps; DBC pair gate 345 interfaces 0 gaps (headers unchanged on this branch).
