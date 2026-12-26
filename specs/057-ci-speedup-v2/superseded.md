- master_id: SG-HUNT-BUDGETS-312
  unit: 0
  text: The build shall store no analyzer result in a CI cache.
  reason: Pull request 116 introduces a content-addressed analyzer result cache with dependency and include-directory checks.
  ruling: The old prohibition is superseded by SG-HUNT-BUDGETS-335, which states the soundness invariants; case rdct_migrated_cases::migrated.hunt.analyzer_cache decides it.
- master_id: SG-HUNT-BUDGETS-044
  unit: 0
  text: The gate shall run the coverage job's instrumented suite under the unlocked `gcda` merge limit with `-j 1` or a `RESOURCE_LOCK` over fork-exec entries (D-8).
  reason: Per-test GCOV_PREFIX directories and merged profile trees remove the unlocked gcda merge limit that required serial coverage tests.
  ruling: The old parallelism limit is superseded by SG-HARN-EXECUTION-731, which permits four shards with one GCOV_PREFIX per entry; case rdct_migrated_cases::migrated.ci.coverage_shards decides it.
- master_id: SG-HARN-EXECUTION-658
  unit: 0
  text: The gate shall reject workflow jobs whose ctest parallelism differs from the runner cpu count, except filtered no-flag runs and coverage -j 1 or RESOURCE_LOCK.
  reason: Coverage now runs ctest at the runner cpu count with per-test GCOV_PREFIX directories and merged profiles.
  ruling: The coverage exception is stated by SG-HARN-EXECUTION-731; cases rdct_migrated_cases::migrated.ci.coverage_shards and rdct_migrated_cases::migrated.ci.ctest_parallel decide the workflow shape.
- master_id: SG-HARN-EXECUTION-686
  unit: 0
  text: The build shall pin no compiler and add no toolchain source or gcov logic.
  reason: Coverage test environments now assign per-test GCOV_PREFIX paths and the report job merges shard profiles with gcov-tool.
  ruling: The coverage profile rule is stated by SG-HARN-EXECUTION-731; case rdct_migrated_cases::migrated.ci.coverage_shards decides it and rdct_migrated_cases::migrated.build.no_pin keeps the no-pin rule.
