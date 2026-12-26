# Feature Specification: CI Speed-Up v2

**Feature Branch**: `057-ci-speedup-v2`

**Created**: 2026-12-27

**Status**: Ready

## Summary

This feature keeps the faster Continuous Integration design of pull request
116 and states its soundness rules. The design uses a content-addressed
analyzer result cache, parallel coverage shards with one `GCOV_PREFIX` per
CTest entry, and a coverage shard result cache. The feature records the
replacement of the older rules in `specs/057-ci-speedup-v2/superseded.md`.

## Mechanisms and soundness invariants

### Content-addressed analyzer result cache

The analyzer result cache is allowed for CI builds. A cache hit is valid
only when the tool version, the tool configuration (`.clang-tidy`), the full
argument list, the environment include paths, the source, every included
file, and the include-directory listings that decide header lookup are
unchanged. A cached non-zero exit status is replayed. The workflow names the
cache path and key as an analyzer result cache, and the gate rejects a cache
that lacks these invariants.

### Parallel coverage shards with one GCOV_PREFIX per CTest entry

Every CTest entry of the coverage tree runs in exactly one shard. Each entry
runs with its own `GCOV_PREFIX`. Each shard merges its per-test profiles and
uploads the merged profile tree. The report job merges the four shard profile
trees and captures one trace from the merged profile. The merged trace and
the merged JUnit hold the same results as one serial run. The coverage
configuration and workflow add no coverage waiver.

### Coverage shard result cache

A coverage shard result cache hit is valid only when every input that the
shard tests, the trace capture, and the gates read is unchanged, and when the
recorded compiler, lcov, uv, and Python tool versions are unchanged. The
restore key names every input pattern and every version file. A cache hit
still uploads the `coverage-raw-<shard>` and `coverage-junit-<shard>`
artifacts.

## Relation to spec 030

`specs/030-ci-speedup/` stays unchanged. This spec replaces spec 030 FR-017
(no cached analyzer result), FR-042 (no gcov-matching logic), and FR-044
(coverage parallelism `-j 1` or `RESOURCE_LOCK`). Spec 030 FR-040 (no new
`--ignore-errors` entry) stays in force. The new records stand outside the
spec 055 mutation-audit sample scope; `mutation-audit-exclude.txt` names them.

## Requirements

- [SG-HUNT-BUDGETS-335](../../datamodel/requirements/hunter/budgets.yaml)
- [SG-HARN-EXECUTION-731](../../datamodel/requirements/harness/execution.yaml)
- [SG-HARN-EXECUTION-732](../../datamodel/requirements/harness/execution.yaml)
- [SG-HARN-EXECUTION-733](../../datamodel/requirements/harness/execution.yaml)

## Acceptance criteria

- The analyzer cache gate accepts a sound content-addressed cache and
  rejects a cache with no content check or a cache script that drops a
  dependency.
- A cache entry misses when its analyzer version, configuration, arguments,
  include paths, included files, or include-directory listings change, and a
  cached failure returns its non-zero exit status.
- The coverage report captures one trace from the merged shard profiles
  without a waiver and keeps line coverage at 100.0% with branch shortfall
  at most 21.
- The coverage shard cache key changes when a datamodel, specs, or workflow
  input changes, and a missing required pattern fails the gate.
- The product test runner serializes every case that builds, installs, or
  runs CTest on the main build tree before the parallel cases.
