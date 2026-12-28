# Research: RDCT Upgrade

## Sources

- Reference registry constitution and AGENTS hierarchy.
- Reference registry requirement schema and validators.
- Reference registry use-case validator.
- Reference registry design view and rationale patterns.
- Reference registry zero-tolerance gate.
- Current speedgun spec corpus and CTest registration.

## Decisions

### Registry layout

Use `datamodel/requirements/<area>/<category>.yaml` for program categories.
Use `datamodel/requirements/microarchitecture/<component>/<domain>.yaml` for component records.
Do not use per-feature files.

### ID model

Use `SG-<AREA>-<CAT>-<NNN>` with an optional dotted split suffix.
Use the record resolution register for old IDs keyed by source document and original ID.

### Authority

The registry is the authority for requirement text.
Merged specs stay immutable.
New specs link to the registry and do not emit FR bullets.

### Design

Views live by kind under `datamodel/views/`.
Each view carries a provenance line.
Design rationale carries `enforced_by.requirements`.
No `DSG-*` namespace exists.

### Validation

Split schema and structural checks.
Use stable check names.
Land the gate as a zero-tolerance check.
Report the matrix. Do not gate it.

### Spec Kit

The workflow registry is metadata only.
Steps live in `workflow.yml`.
Add a human `review-traceability` gate after implement.
CTest and CI carry the mechanical check.

## Open Debt

The legacy corpus has non-EARS statements and missing verifiers.
The sweep report lists this debt.
The migration report lists the burn-down order.
