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

## Phase 2: The Rocky pip step

- [X] T010 In the `test-rocky` job's install step (`.github/workflows/ci.yml`, the Install toolchain step and the Configure step): add a pip-based cmake install step (`python3 -m pip install cmake`) plus a `cmake --version` check that fails closed unless it answers >= 4.5, before the Configure step (FR-005, SC-005)
- [X] T011 Keep the container image, DNF_PACKAGES, the dnf `cmake` package, the ci-rocky preset and the schema shape unchanged (FR-005, SC-005) (diff the hunks); only the install/version-check steps and their placement change
- [X] T012 Verify the workflow YAML still parses (`python3 -c "import yaml; yaml.safe_load(...)"`) and the step order is install-then-version-check-then-Configure inside the test-rocky job (SC-005)

## Phase 3: The local release build

- [X] T020 Configure a scratch build dir with `cmake --preset=ci-ubuntu -B <scratch>` and confirm Configure succeeds (the non-target-directive warnings surface in the log as warnings) (FR-006, SC-003)
- [X] T021 Build the scratch dir and confirm both archives link (FR-006, SC-004)
- [ ] T022 Record the release-build result in the implement report below (SC-007)

## Phase 4: The converge pass

- [ ] T030 Re-run the standing gates over the changed tree (format-check, spell-check, prose-lint, time-source, example-drift, DBC doc + pair gates, ctest) and confirm they hold (FR-008, SC-007)
- [ ] T031 Converge the tasks above: mark each task [X] with the result, and the implement report at the bottom with the release-build result, the head SHA and the SC readings

## Dependencies & Execution Order

- Phase 1 then Phase 2 (two files: CMakePresets.json, .github/workflows/ci.yml (independent files; land together as one logical change))
- Phase 3 then Phase 4 (the release build must configure on the bumped preset)
- No phase depends on any other spec's work; 053 stays untouched

## Implementation Strategy

- MVP (Phase 1 + Phase 2): the two file changes (the ubuntu jobs pass Configure; the rocky container carries cmake >= 4.5)
- Phase 3: the local T051 caveat closes
- Phase 4: the converge pass and the records commit

## Implement report

(filled in at the records commit: head SHA, release-build result, SC readings)
