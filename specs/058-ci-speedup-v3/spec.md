# Feature Specification: CI Speed-Up v3

**Feature Branch**: `058-ci-speedup-v3`

**Created**: 2026-12-27

**Status**: Ready

## Summary

This feature keeps the faster Continuous Integration design of pull
requests 116 and 057 and removes the cache churn, cold restart, and
serial test tails that keep the long lanes above ten minutes. It adds a
bounded cache-retention job, rolling analyzer caches, pull-request ccache
saves, content-addressed lane result caches, a direct TSan recorder build,
and faster coverage profile transport and lcov trace capture.

## Mechanisms and soundness invariants

### Cache retention and visibility

The master push runs a cache-cleanup job with actions write permission.
The script keeps the newest entries per cache family and removes legacy
or superseded entries. Pull requests may save content-addressed ccache
archives scoped to their own ref when the pull request head belongs to the
repository; default-branch archives remain readable by every pull request.
The ccache restore prefix includes the compiler version and falls back to
the same prefix without the tree hash, so ccache content addressing
decides every object hit.

### Rolling analyzer cache

The static-analysis restore key includes the scope, the analyzer
configuration hash, the run id, and the run attempt. The restore prefix
includes the scope and the configuration hash. Each run saves the archive
under the restore primary key, so a later run can restore new translation
units without overwriting an immutable key. The analyzer cache soundness
invariants of spec 057 stay in force.

### Content-addressed lane result cache

The test, test-rocky, sanitize, and tsan lanes save and restore a result
cache whose key names every repository, workflow, documentation,
requirement, validation, toolchain, and top-level input that the lane's
build, tests, and gates read, plus the recorded compiler, CMake, ccache,
lcov, uv, Python, and Rocky package versions. A cache hit skips build and
test steps and still runs every post-test gate that reads the restored
JUnit, install tree, or binaries. A cache miss runs the full lane and
saves the result only after the lane succeeds.

### Coverage and TSan acceleration

The coverage TSan scratch binary is no longer restored through a stale
prefix. The recorder test and counters sources compile directly with the
lane compiler and thread sanitizer flags and link generated PMU table
objects from the already built lane tree. Coverage profiles bundle with
zstd and merge by streaming zstd extraction with the same path and member
checks. The coverage trace captures with lcov parallel workers.

## Relation to earlier specs

`specs/030-ci-speedup/` and `specs/057-ci-speedup-v2/` stay unchanged.
This spec replaces the pull-request save prohibition of SG-HUNT-BUDGETS-008
with SG-HUNT-BUDGETS-336 and replaces the commit identity rule of
SG-FND-PROSE-024 with SG-FND-PROSE-026, and records both replacements in
`superseded.md`. The analyzer-cache soundness invariants of
SG-HUNT-BUDGETS-335 and SG-HARN-EXECUTION-731 stay in force; this spec adds
the rolling-key rule in SG-HARN-EXECUTION-735 and the main-build-tree lock
rule in SG-HARN-EXECUTION-736.

## Requirements

- [SG-HUNT-BUDGETS-336](../../datamodel/requirements/hunter/budgets.yaml)
- [SG-HUNT-BUDGETS-337](../../datamodel/requirements/hunter/budgets.yaml)
- [SG-HARN-EXECUTION-734](../../datamodel/requirements/harness/execution.yaml)
- [SG-HARN-EXECUTION-735](../../datamodel/requirements/harness/execution.yaml)
- [SG-HARN-EXECUTION-736](../../datamodel/requirements/harness/execution.yaml)
- [SG-FND-PROSE-026](../../datamodel/requirements/foundation/prose.yaml)

## Acceptance criteria

- The cache-cleanup job runs on master pushes with actions write
  permission and the prune script keeps the newest entries per family.
- Analyzer result caches save under a unique run key and restore the
  newest archive matching the scope and configuration hash.
- Lane result cache keys name every required input and recorded tool
  version; cache hits skip build and test while post-test gates still run.
- The TSan recorder test builds directly with the lane compiler and TSan
  flags, links generated PMU table objects, and passes its concurrent
  recorder checks.
- Coverage profile bundling and merging use zstd and preserve the exact
  trace gates; the strict coverage gate still reports 100.0% lines.
- Every CTest entry that writes the main build tree holds
  RESOURCE_LOCK main_build_tree, while read-only entries stay parallel.
- A merged master commit may carry the owner committer while the author
  stays OmO <omo@speedgun-ng.local>; a pull-request commit must carry OmO
  for both roles.
- Master pushes stay green for the migrated commit identity and push hash
  checks and for the product test process schedule.
