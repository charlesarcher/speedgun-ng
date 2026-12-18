# Convergence: 055-rdct-upgrade

Snapshot from the working tree at head c889233c, 2026-12-13. Re-run the
commands after each area.

## Current counts

- Requirement records: 2,135.
- Records with `verification.deciding`: 2,135 (100 percent).
- Areas: harness 1,088; counters 436; hunter 247; foundation 117; vendored 110; docs 75; rdct 47; program 15.
- Test inventory: 1,804 cases over 228 live CTest names.
- `rdct_sweep`: 0 findings.
- `rdct_design`: 0 findings.
- `rdct_pins`: 0 findings.
- `rdct_process`: 0 findings.
- `rdct_fixtures`: 70 of 70 checks pass.
- `rdct validate`: 0 findings.
- `rdct_obligations`: 2,127 drops.
- `rdct_mutation_audit`: 15 findings; the table needs a redraw from the final seed.
- Baseline files: none. The gate is zero tolerance.
- `rdct coverage`: not measured; the JUnit file is absent until CTest runs.

## Open work

The open tasks stand in `tasks.md`. The obligation ledger, the mutation
audit, the Phase 18 review findings, and the parity register (T103) remain.

## Closeout correction

- O-8 correction: the 045 merge record keeps its `7be1fd0f` text.
- Owner ruling G-35 authorizes this correction in feature 055, dated
  2026-11-10.
- The correction reverts the added ruling line and records the ruling here.
