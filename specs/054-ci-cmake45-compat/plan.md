# Implementation Plan: CI cmake 4.5 Compatibility

**Branch**: `054-ci-cmake45-compat`

**Created**: 2026-11-29

**Status**: Draft

**Spec**: [spec.md](./spec.md)

## Overview

Two files change: `CMakePresets.json` (the `cmake-pedantic` schema bump) and the `test-rocky` job's install/Configure sequence in `.github/workflows/ci.yml` (the Kitware tarball cmake step). Every other preset, target, gate, job and tool is unchanged, as the spec's FR-003 and FR-008 record.

## Technical Context

| Concern | Value |
|---------|-------|
| Language | CMake (preset schema, workflow YAML) |
| Build | CMake 4.5+ (the file is unreadable below 4.5) |
| CI | ubuntu-26.04 image (ships cmake 4.5) and rockylinux/rockylinux:10 container (update via PyPI `cmake` wheel) |
| Scope | 2 files; 2 changes per file; no external/, no preset targets, no gate changes |

## Architecture Choices

- Schema v13: `version: 13` + `cmakeMinimumRequired: {major: 4, minor: 5, patch: 0}` (FR-001). The preset file becomes unreadable before cmake 4.5; that is the one broadcast consequence, and the ubuntu image and the updated rocky container are the intended readers (FR-001, FR-005).
- The `cmake-pedantic` shape renames `dev` -> `author` in `warnings` (v12 rename), drops `dev` entirely from `errors` (it is the aggregate class and can promote the non-target class back), adds `nonTargetDirective: true` to `warnings` (the vendored-tree classes surface as warnings) and `nonTargetDirective: false` to `errors` (only that class is demoted; every other class keeps its error) (FR-002).
- The `test-rocky` job gains an official Kitware binary tarball install before Configure (cmake 4.5.1), plus a `cmake --version` check answering >= 4.5 before `cmake --preset=ci-rocky` (FR-005). The container image, DNF_PACKAGES, the dnf `cmake` package, the ci-rocky preset and the schema shape are untouched. The PyPI `cmake` wheel tops out at 4.4.5 (verified on the CI run), which is why the tarball is used instead.
- No `-Wno-error=` flag on any Configure step: the owner rejected Option 2 (per-job flag). The fix is preset-native.
- No preset or target renames, no gate edits, no `external/` edits, no behavior changes (FR-003, FR-007, FR-008).

## Phases

| Phase | Content | Verify |
|-------|---------|--------|
| 1. Preset bump | CMakePresets.json: schema v13 + the new cmake-pedantic shape | JSON parses; the preset reads the expected warnings/errors |
| 2. Rocky tarball step | ci.yml test-rocky job: Kitware tarball install + version check | YAML parses; the step precedes Configure |
| 3. Local release build | ci-ubuntu/ci-rocky presets configure and build locally | both archives link |
| 4. Records + converge | implement report in tasks.md; converge pass | gates green |

## Risks

- The preset bump forces cmake >= 4.5 on every reader. No cmake < 4.5 machine or container may read the file; the two intended readers (ubuntu image, updated rocky container) carry 4.5. The Rocky container cannot be verified locally (no docker); the tarball install is verified in CI and the PR records that status.
- The tarball step pins the exact 4.5.1 URL; `cmake --version` must answer >= 4.5 before the Configure step, with the step failing closed otherwise.
- The schema bump is the one broadcast consequence. The Rocky preset name (`ci-rocky`) and every preset that inherits `cmake-pedantic` carry the same shape (FR-003).

## Constitution Check

- Anti-slop: minimal, surgical: every changed line traces to FR-001 through FR-008; no drive-by refactors and no vendored-tree edits.
- Spec-kit discipline (IX): a build change, handled via spec, plan, tasks and converge.
