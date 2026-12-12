# Convergence: 055-rdct-upgrade

Snapshot from the working tree. Re-run the commands after each area.

## Current counts

- Requirement records: 1,934.
- Records with `verification.deciding`: 936.
- Complete areas: BLK 7, DOC 73, FND 117, PROG 8, RDCT 43, VND 107.
- Counters: 275 of 281; 6 records live in harness or probe tests.
- Harness: 153 of 1,145.
- Hunter: 153 of 153 complete.
- Test inventory: 632 cases.
- `rdct_sweep`: 0 findings.
- `rdct_design`: 0 findings.
- `rdct_pins`: 0 findings.
- `rdct_process`: 0 findings.
- `rdct_fixtures`: 52 of 52 checks pass.
- `rdct validate`: no crash; remaining findings follow from the records that still lack a case and criteria.
- Baseline files: none. The gate is zero tolerance.
- Mutation audit: absent until the cases are final.
- `rdct coverage`: not measured; the JUnit file is absent until CTest runs.

## Open tasks

T046, T047, T048, T050, T051, T061, and T066 remain open. T067 remains open
until the EARS gate is zero.

## Remaining work

The store repair runs one area at a time. Counters is under the one worker.
Hunter follows, then harness. Each record gets one reviewed deciding case and
one criterion true of that case. The vendored area is complete. The mutation
audit is written only after the cases are final. No commit and no push happen
before Part F is zero.
