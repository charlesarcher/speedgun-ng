- master_id: SG-HUNT-BUDGETS-330
  unit: 0
  text: The build shall run every test entry in each sanitizer job.
  reason: The sanitizer lanes now run every runtime entry and every meta-toolchain entry, while the meta-and-gates lane runs the meta-portable entries once.
  ruling: Replaced by SG-HARN-EXECUTION-737 and SG-HARN-EXECUTION-739; cases rdct_migrated_cases::migrated.ci.lane_roles and rdct_migrated_cases::migrated.ci.meta_toolchain_lanes decide the partitioned rule.
- master_id: SG-HUNT-BUDGETS-331
  unit: 0
  text: The build shall skip no test entry and drop no test entry from CI.
  reason: Each lane now registers the entries of its role via SPEEDGUN_LANE_ROLE, and the union of the lanes holds every entry with no entry dropped from Continuous Integration.
  ruling: Replaced by SG-HARN-EXECUTION-737, which keeps the rule that no entry leaves Continuous Integration; case rdct_migrated_cases::migrated.ci.lane_roles decides it.
