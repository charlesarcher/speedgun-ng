# Research: CI cmake 4.5 Compatibility

**Branch**: `054-ci-cmake45-compat`

**Created**: 2026-11-29

## Root cause (verified locally on cmake 4.5.1)

The ubuntu-26.04 image now ships cmake 4.5 (local: `/usr/bin/cmake` → 4.5.1). The ubuntu jobs fail at the Configure step with one error class: `CMake Error (non-target-directive)` at the vendored trees:

- `external/simdjson/cmake/developer-options.cmake:225` (`add_compile_definitions`)
- `external/simdjson/cmake/developer-options.cmake:240` (`add_compile_definitions`)
- `external/hdrhistogram_c/CMakeLists.txt:46` (`add_compile_options`)
- `external/hdrhistogram_c/CMakeLists.txt:54` (`add_definitions`)

The legacy `cmake-pedantic` preset (`warnings: {dev: true, ...}`, `errors: {dev: true, deprecated: true}`, schema v2) promotes every cmake developer warning, including the non-target-directive class cmake 4.5 introduced, into an error. cmake 4.5.1 locally errors on this class (0.7-0.8s configure, 12 non-target-directive warnings surface in the output). The green jobs pass because their presets skip `cmake-pedantic` (linux-audit, linux-ignore) or the container ships an older cmake (Rocky container).

## Owner ruling (2026-11-29)

- Option 1 (preset-native). Option 2 (per-job Configure-step flag) was rejected.
- The Rocky release is fair game ("feel free to update the rocky release, it's OK").
- Scope: own spec, own branch, own PR. No changes on the 053 branch.

## Verified shape (mentor + local check, cmake 4.5.1)

`version: 13` + `cmakeMinimumRequired: {major: 4, minor: 5, patch: 0}`. `cmake-pedantic`:

- `warnings`: `author: true, deprecated: true, uninitialized: true, unusedCli: true, systemVars: false, nonTargetDirective: true`
- `errors`: `author: true, deprecated: true, uninitialized: true, unusedCli: true, nonTargetDirective: false`

The legacy `dev` key is `author` in warnings; it is dropped entirely from `errors` (it is the aggregate class and can promote the non-target class back). `nonTargetDirective: true` in warnings surfaces the vendored-tree classes as warnings; `nonTargetDirective: false` in errors suppresses that class from erroring. The schema rule (`errors.X` not true while `warnings.X` is false) forces `warnings.nonTargetDirective` to stay true. Every other class keeps its error. Measured locally: the configure succeeds in 0.7-0.8s with all non-target-directive warnings surfaced.

## The Rocky container

`rockylinux/rockylinux:10` container (test-rocky job, dnf-based toolchain, `DNF_PACKAGES` includes `cmake`). The dnf `cmake` package is below 4.5 and the PyPI `cmake` wheel tops out at 4.4.5 (verified on the CI run: `No matching distribution found for cmake>=4.5`). The schema v13 bump requires >= 4.5, so the container takes cmake 4.5.1 from the official Kitware binary GitHub release tarball: `python3 -c 'import urllib.request; urllib.request.urlretrieve("https://github.com/Kitware/CMake/releases/download/v4.5.1/cmake-4.5.1-linux-x86_64.tar.gz", "/tmp/cmake-4.5.1.tar.gz")'`, then `tar -xzf` and `ln -sf` into /usr/local/bin, plus a `cmake --version` check answering >= 4.5 before Configure. The container image, dnf stack and ci-rocky preset name are untouched. urllib keeps the container curl-free; python3 is already present.

## Local T051 caveat (closes with the fix)

The local release build (ci-ubuntu/ci-rocky presets) previously failed at Configure on cmake 4.5.1 for the same cause; the bumped preset makes the release build verifiable locally. The 053 records commit (`ff5beef9`) is not amended: the closure is recorded here and in the 054 PR.

## Per-job preset map (from the workflow)

| Job | Preset(s) | Configure failure |
|-----|-----------|-------------------|
| coverage | ci-coverage | yes (pedantic) |
| sanitize | ci-sanitize | yes |
| tsan | ci-tsan | yes |
| static-analysis (×3) | ci-ubuntu | yes |
| test | ci-ubuntu-test | yes |
| dbc-gate | ci-ubuntu | yes |
| prose-lint | ci-ubuntu | yes (lint step passes; fixture build fails) |
| test-rocky | ci-rocky | no (Rocky container ships older cmake); needs the Kitware tarball step |
| shared-audit | ci-linux-audit | no (skips pedantic) |
| downstream-consumer | ci-linux-audit | no (skips pedantic) |
| consumer-release | ci-linux-ignore | no (skips pedantic) |
| lint | (no build) | no |
