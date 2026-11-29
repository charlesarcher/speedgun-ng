# Feature Specification: CI cmake 4.5 Compatibility

**Feature Branch**: `054-ci-cmake45-compat`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Work with your mentor to fix CI." Owner ruling: Option 1 (preset-native), with the Rocky release update authorized ("feel free to update the rocky release, it's OK").

## Overview

Nine CI checks fail at the Configure step on the ubuntu-26.04 image: coverage, sanitize, tsan, static-analysis (library), static-analysis (tests), static-analysis (examples), test, dbc-gate, prose-lint. The ubuntu image now ships cmake 4.5, and the `cmake-pedantic` preset (inherited by every preset these jobs use) promotes cmake's new non-target-directive warning into an error. The vendored upstream trees use non-target directives (`add_compile_definitions` in `external/simdjson/cmake/developer-options.cmake:225` and `:240`; `add_compile_options` and `add_definitions` in `external/hdrhistogram_c/CMakeLists.txt:46` and `:54`), so the configure dies before any build.

This feature fixes the preset. It does not touch the vendored trees, does not touch any target, tool, gate or job, and does not edit the 053 cleanup branch. The preset moves to schema v13 with the non-target class switched from error to warning (the vendored-tree class surfaces as warnings, every other class stays an error). The Rocky container gets cmake >= 4.5 via the official Kitware binary tarball in the test-rocky job, keeping the container image and the dnf stack untouched. The local T051 release-build caveat closes as a consequence of the preset bump.

## Clarifications

### Session 2026-11-29 (owner ruling + mentor verification)

- **Q1:** Which fix does the owner want for the cmake 4.5 configure failure? → A: Option 1 (preset-native). Option 2 (per-job Configure-step flag) was rejected. The owner ruled Option 1 and authorized the Rocky release update. Option 1 also closes the local T051 caveat.
- **Q2:** What is the schema-v13 shape? → A: `version: 13`; `cmakeMinimumRequired: {major: 4, minor: 5, patch: 0}`; `cmake-pedantic` warnings = `{author: true, deprecated: true, uninitialized: true, unusedCli: true, systemVars: false, nonTargetDirective: true}`; errors = `{author: true, deprecated: true, uninitialized: true, unusedCli: true, nonTargetDirective: false}`. The legacy `dev` key is renamed to `author`; no legacy `dev` key stays in `errors` (it is the aggregate class and can promote the class back). The legacy `dev` key is also dropped from `warnings` (v12 rename) and `nonTargetDirective` is added on both sides. `nonTargetDirective: true` in warnings surfaces the vendored-tree classes as warnings; `nonTargetDirective: false` in errors keeps them from erroring. Schema rule: `errors.X` cannot be `true` while `warnings.X` is `false`, so `warnings.nonTargetDirective` is true, never false.
- **Q3:** What is the Rocky update? → A: A Kitware binary tarball install in the test-rocky job's toolchain step, before Configure. The `cmake` PyPI wheel tops out at 4.4.5 (verified: the ubuntu CI run fails on it), so the container takes cmake 4.5.1 from the official Kitware GitHub release tarball instead. The container image and the dnf stack are not changed; the `ci-rocky` preset name and the cmake-pedantic shape are unchanged (the rocky release is only the container environment). `cmake --version` must answer >= 4.5 before Configure.
- **Q4:** What is the scope of this feature? → A: own spec, own branch, own PR. specs/054-ci-cmake45-compat, branch cut from origin/master. specs/001-053 are untouched (053 stays clean on its branch). No CI-gate edits. The owner's 053 PR stays open and unmerged.

## Decisions

- **D-1 Number and branch.** The feature is `054-ci-cmake45-compat`, cut from origin/master, whose specs/ directory holds 001 to 052. Cut from origin/master and not from the 053 branch, because this fix is orthogonal to the cleanup it sits beside.
- **D-2 The preset bump is the fix.** The `cmake-pedantic` preset moves to schema v13 (version 13, cmakeMinimumRequired 4.5). The legacy `dev` key is renamed to `author` (the v12 rename) in warnings; in errors, the legacy `dev` key is dropped entirely (it is the aggregate class and can promote the non-target class back). The non-target class is switched from error to warning: `nonTargetDirective: true` in warnings, `nonTargetDirective: false` in errors. All other classes keep their current errors. The schema consequence: any machine or container reading the preset must carry cmake >= 4.5; that is the one broadcast.
- **D-3 The Rocky update is a Kitware tarball install, nothing else.** The test-rocky job (rockylinux/rockylinux:10 container, dnf-based toolchain) gains an official Kitware binary tarball install (cmake 4.5.1) inside the existing toolchain step, before Configure. The container image, the dnf package list (DNF_PACKAGES), the cmake package in DNF_PACKAGES, the ci-rocky preset, and the preset shape are unchanged. `cmake --version` must answer >= 4.5 before Configure.
- **D-4 The presets bump closes the local T051 caveat.** The local release build (ci-ubuntu/ci-rocky presets) becomes verifiable on this machine as a consequence of the bump; the T051 record in the 053 records commit is not amended (053 stays clean). This spec records the closure as the new state.
- **D-5 No vendored-tree edits, no preset compatibility shims.** The fix treats the vendored trees (external/) as read-only. No `-Wno-error=` flag is added to any Configure step (that was Option 2, rejected by the owner), no job is removed, no gate is renamed, and no tool or job is added.
- **D-6 Spec/PR discipline.** This feature is committed on its own branch as its own spec, plan, tasks and records commit. No changes land on the 053 branch. The 053 PR stays open and unmerged; this feature does not merge.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The ubuntu jobs pass at Configure (Priority: P1)

The maintainer pushes a change to the repository and every ubuntu CI job passes its Configure step: coverage, sanitize, tsan, static-analysis (library/tests/examples), test, dbc-gate, prose-lint. The pedantic errors that remain (author, deprecated, uninitialized, unusedCli) still error; only the non-target class is demoted to a visible warning.

**Why this priority**: This is the owner's request: fix CI.

**Acceptance Scenarios**:

1. **Given** the branch with the preset bump, **When** an ubuntu job runs Configure, **Then** cmake configures cleanly (0 errors from the non-target class) and the build continues through Build, ccache stats and Test.
2. **Given** the same branch, **When** a vendored-tree source is rebuilt, **Then** the non-target-directive class surfaces as warnings in the log and never as a configure error.

### User Story 2 - The Rocky job and the local release build recover (Priority: P2)

The maintainer runs the local release build and it configures and builds; the Rocky CI job runs the same presets against cmake >= 4.5 in the container.

**Why this priority**: The preset bump is the one broadcast consequence, and the local T051 caveat closes as a result.

**Acceptance Scenarios**:

1. **Given** the local machine (cmake 4.5.1) and the bumped preset, **When** the release build runs, **Then** Configure succeeds and the build links both archives.
2. **Given** the test-rocky job in CI, **When** the cmake >= 4.5 install step runs before Configure, **Then** `cmake --preset=ci-rocky` configures and the job runs green as before.

### Edge Cases

- The preset schema bump requires cmake >= 4.5 everywhere the file is read. Machines and containers that carry older cmake refuse the file; the ubuntu image (which ships 4.5) and the Rocky container (via the Kitware tarball install) are the intended readers. The `ci-rocky` preset name and every ci-* preset that inherits `cmake-pedantic` are bound by the same requirement; the preset shape stays one consistent change (no per-preset fork).
- The legacy `dev` key is renamed to `author` in warnings and dropped from errors entirely. cmake 4.5 still honors the legacy `dev` key as deprecated/legacy and could promote the non-target class back into an error through the aggregate class; dropping it is required.
- `errors.nonTargetDirective: false` is valid only while `warnings.nonTargetDirective` is true (schema rule). The warnings side is true so the vendored-tree classes surface; it is never false.
- The rockycontainer tarball step runs inside the container; `cmake --version` must answer >= 4.5 before Configure, and the 4.5.1 tarball URL is pinned in the same step so the step can be re-run and audited.
- The preset bump also closes the local T051 caveat; the T051 record in the 053 records commit is not amended (053 stays clean). The closure is recorded in this spec and its PR.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When the tree is inspected at the head of the fix, `CMakePresets.json` shall carry `"version": 13` and `cmakeMinimumRequired: {major: 4, minor: 5, patch: 0}`.
- **FR-002**: When the tree is inspected at the head of the fix, the `cmake-pedantic` preset shall carry `warnings` = `{author: true, deprecated: true, uninitialized: true, unusedCli: true, systemVars: false, nonTargetDirective: true}` and `errors` = `{author: true, deprecated: true, uninitialized: true, unusedCli: true, nonTargetDirective: false}`; the legacy `dev` key shall not appear in either side.
- **FR-003**: When the tree is inspected at the head of the fix, the names and inheritance of every existing preset shall be unchanged (`cmake-pedantic`, `dev-mode`, `ci-linux`, `ci-ubuntu`, `ci-ubuntu-test`, `ci-rocky`, `ci-coverage`, `ci-sanitize`, `ci-tsan`, `ci-linux-audit`, `ci-linux-ignore`, `ci-cache`, `ci-std`, `flags-gcc-clang`, `coverage-linux`, `ci-ubuntu-test`, `prepush`).
- **FR-004**: After the fix, every ubuntu CI job that configured before the failure shall configure without cmake errors from the non-target-directive class.
- **FR-005**: When the tree is inspected at the head of the fix, the `test-rocky` job shall install cmake via the official Kitware binary tarball (cmake 4.5.1) in its toolchain step and require `cmake --version` to answer >= 4.5 before the Configure step runs.
- **FR-006**: After the fix, the local release build shall configure and build on this machine (cmake 4.5.1): Configure succeeds and the build links both archives.
- **FR-007**: No file under `external/` shall be modified.
- **FR-008**: No target, tool, gate, job, or preset name shall be renamed, added, or removed, and no gate shall be edited.

### Key Entities *(include if feature involves data)*

- **Preset**: an entry in `CMakePresets.json`. `cmake-pedantic` is the hidden base preset every ci-* preset inherits; it carries the `warnings`/`errors` classes.
- **Non-target-directive class**: the warning class cmake 4.5 introduced for non-target directives (`add_compile_definitions`, `add_compile_options`, `add_definitions`, ...) used by vendored upstream trees. It is not a compile-failure class; it is a developer-facing note about the vendored style.
- **test-rocky job**: the rockylinux/rockylinux:10 container job that runs the ci-rocky preset; the container image, dnf stack and preset are unchanged, only the cmake it carries is updated.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `grep -E '"version": 13' CMakePresets.json` matches; `CMakePresets.json` carries cmakeMinimumRequired 4.5.
- **SC-002**: the `cmake-pedantic` preset reads `warnings` with `nonTargetDirective: true` and `systemVars: false`, and `errors` with no `dev` key and `nonTargetDirective: false` (checked by parsing the JSON).
- **SC-003**: `cmake --preset=ci-ubuntu -B <scratch>` succeeds locally (the local release/ci-ubuntu preset configures; the vendored-tree non-target warnings surface in the output as warnings).
- **SC-004**: `cmake --build <scratch>` links both archives (the release build works locally).
- **SC-005**: the `test-rocky` job carries a Kitware tarball install step (cmake 4.5.1) before the Configure step, and a `cmake --version` check answering >= 4.5.
- **SC-006**: no file under `external/` is modified; no target, tool, gate, job or preset name changes; every existing preset name and inheritance is unchanged.
- **SC-007**: after the PR, the red jobs (coverage, sanitize, tsan, static-analysis x3, test, dbc-gate, prose-lint) run Configure green and pass the rest of the job; the local T051 caveat is closed by the same change.

## Assumptions

- The ubuntu-26.04 image ships cmake 4.5; the preset schema bump is the right fix over a per-job flag (Option 1, owner ruling 2026-11-29).
- The Rocky container cannot be verified locally (no docker); the tarball install is verified in CI, and the PR records the status of that verification.
- The preset-native bump is one consistent change: every preset that inherits `cmake-pedantic` carries the same shape; no per-preset fork.
- The fix does not alter any cmake target, gate, test, workflow step or tool; it only changes the preset file and one workflow environment step.
- The 053 branch and the 053 PR are untouched; this feature lands separately and does not merge.
- The preset schema bump is a build-config change; the spec covers it as the only edit besides the one workflow step.

## Constitution Checklist

- Main-page impact check (IV.1): no. This feature changes no user-visible behavior, adds no main-page section, and changes no example region.
- Spec-kit discipline (IX): this feature is a build change (preset/schema) and is handled via a spec, plan, tasks and converge pass. It is not an ad-hoc fix.
- Anti-slop check: minimal and surgical: every changed line traces to one of FR-001 to FR-008; no drive-by refactors and no vendored-tree edits.
