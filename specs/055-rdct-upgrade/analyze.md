# Analyze: RDCT Upgrade

## Consistency

- The spec, plan, tasks, and clarification name feature 055.
- Requirement records live in `datamodel/requirements/`.
- Use cases live in `datamodel/requirements/usecases/`.
- Design views live in `datamodel/views/`.
- Design rationale lives in `datamodel/design_rationale/`.
- The database target is `rdct_db`.
- The CI job is `rdct-gate`.

## Findings

1. The first migration shared one criterion across the RDCT records. The fix gives each record its own criterion and verifier.
2. The first use-case migration wrote filler text. The fix uses the story body for the name, trigger, flow, and outcome.
3. The first use-case YAML used anchors. The dump now disables aliases.
4. The first design views used one directory for each spec. The fix uses one directory for each area.
5. The first requirement IDs kept a legacy prefix. The fix uses the final `SG-<AREA>-<CAT>-<NNN>` form.
6. The first CMake target wrote the database under a literal build path. The fix uses `CMAKE_BINARY_DIR`.
7. The hierarchy was a star. The fix adds the block tier and a real four-level ladder.
8. The registry carried spec paths. The fix moves provenance to the migration map and makes every record standalone.
9. The coverage gate now runs at 100 percent over the active set.

## Residual Debt

The baseline records the legacy EARS and prose debt.
The migration report lists the per-check counts and the area split.
The gate fails any new error string.

## Open Decisions

No decision remains open.
