# Clarify: RDCT Upgrade

**Feature**: `specs/055-rdct-upgrade`

**Date**: 2026-12-06

**Status**: Resolved

## Feature Context

### C-1 Feature directory

- Decision: The feature directory is `specs/055-rdct-upgrade`. Every Spec Kit invocation sets `SPECIFY_FEATURE_DIRECTORY=specs/055-rdct-upgrade`.
- Rationale: The owner's input prompt names `specs/053-rdct-upgrade`. The repository already holds `specs/053-file-level-cleanup`, `specs/054-ci-cmake45-compat`, and `specs/055-rdct-upgrade`. The current `.specify/feature.json` names `specs/055-rdct-upgrade`.
- Files affected: `.specify/feature.json`, `specs/055-rdct-upgrade/`, `.specify/workflows/speckit/workflow.yml` run log.

### C-2 Branch

- Decision: The branch is `feat/rdct-upgrade`.
- Rationale: The name matches the feature and the suggested branch in the owner's input prompt.
- Files affected: repository branch, `specs/055-rdct-upgrade/spec.md`.

## Forge-Settled Decisions

### S-1 Registry layout

- Decision: The requirement registry is one central tree. At the program tier, one file holds one category. At the microarchitecture tier, one file holds one block or domain. The tree holds no per-feature file and no per-requirement file.
- Consequence: Program category files live at `datamodel/requirements/<area>/<category>.yaml`. Microarchitecture files live at `datamodel/requirements/microarchitecture/<component>/<domain>.yaml`. Category file names use snake_case. Microarchitecture file names use kebab-case.
- Files affected: `datamodel/requirements/`, `datamodel/requirements/AGENTS.md`, the validation roots list.

### S-2 ID shape

- Decision: One ID regex covers the base ID. The regex covers an optional middle block segment and a three-digit sequence. The regex also covers an optional `.N` split suffix. The regex covers the `AMD-<ORIGINAL_ID>-<SEQ>` amendment branch.
- Consequence: An author takes the highest ID in the target file and adds one. The project builds no allocator, no count table, and no reservation service.
- Files affected: `datamodel/schemas/requirement.schema.json`, `tools/rdct/rdct_validate.py`, `datamodel/requirements/AGENTS.md`.

### S-3 Authority and specs

- Decision: The registry is the authority for requirement text. Merged specs stay immutable. Requirement text stays in old specs. Duplication is accepted and resolved by authority order.
- Consequence: The migration is a parity audit. Every old FR resolves to one record or one disposition entry. No old spec text is rewritten or deleted. New or modified specs carry no FR bullets.
- Files affected: `.specify/memory/constitution.md` Principle IX, `.specify/templates/spec-template.md`, `datamodel/requirements/the baseline file`, `datamodel/requirements/the baseline file`, `specs/055-rdct-upgrade/spec.md`.

### S-4 Splits

- Decision: A split uses an amendment with `change_type: split`. The parent keeps the unsuffixed ID on response 1. Later responses take `.2`, `.3`, and onward.
- Consequence: The amendment chain is machine-readable. IDs stay immutable after baseline.
- Files affected: `datamodel/requirements/amendments/`, `datamodel/schemas/requirement.schema.json`, `tools/rdct/rdct_validate.py`.

### S-5 Use cases

- Decision: Use cases live at `datamodel/requirements/usecases/<domain>.yaml` and at `datamodel/requirements/<area>/usecases/<domain>.yaml`. The ID is `SG-<AREA>-<DOMAIN>-UC-<NNN>`. Every use case carries the thirteen required fields. `main_flow`, `extensions`, and `postconditions` are structured. Six relationship keys are required. The record carries no `acceptance` field. Migrated stories use `provenance: reverse-derived`. The rationale citations and the `usecases` field are checked as equal sets. Every `usecases/` directory is in the explicit root list. Coverage is a report. A use-case JSON Schema is intentional divergence 3.
- Consequence: A use case points down with `relationships.satisfies_requirements`. A requirement points back with `usecases` and cites the same IDs in `rationale`. The gate compares the two directions.
- Files affected: `datamodel/requirements/usecases/`, per-area `usecases/`, `datamodel/schemas/usecase.schema.json`, `tools/rdct/rdct_validate.py`, `datamodel/requirements/AGENTS.md`.

### S-6 Design identity

- Decision: The registry has no `DSG-*` namespace and no `design` field on a requirement record. Views are stored by kind under `datamodel/views/`, with `diagrams.yaml` manifests. Shared styles, macros, and blocks live in `datamodel/puml_lib/`. Every `.puml` file carries a `' Source:` or `' Ref:` provenance comment. Design is unconditional for new and touched features. Legacy features are grandfathered and converted on touch.
- Consequence: A design view links to a requirement through a design-rationale record or the traceability matrix. The gate fails a touched feature with no required view. The plan names the `.puml` views, the `diagrams.yaml` manifests, and the requirement-to-design-to-code-to-test chain. The plan creates no `design.md`.
- Files affected: `datamodel/views/`, `datamodel/puml_lib/`, `datamodel/design_rationale/`, `tools/rdct/rdct_validate.py`, `datamodel/views/AGENTS.md`, `.specify/templates/plan-template.md`.

### S-7 Requirement IDs in design prose

- Decision: The chosen rule is CE. Design prose carries no requirement IDs inline. A trace block or a design-rationale record carries `enforced_by.requirements`.
- Consequence: The design-rationale validator checks the link. The constitution records the resolution of the forge conflict.
- Files affected: `datamodel/design_rationale/`, `datamodel/schemas/design-rationale.schema.json`, `datamodel/views/AGENTS.md`, `.specify/memory/constitution.md`.

### S-8 Tests

- Decision: The test source carries requirement IDs. `relationships.verified_by` is the machine-resolved mirror. The verification obligation follows the method. The inventory is the checked-in test inventory unioned with live CTest names and literal `add_test(NAME ...)` registrations. Reverse orphan checks are warnings or per-area opt-in.
- Consequence: A `test` requirement names at least one test ID. A non-test requirement names an existing artifact path. The gate checks test existence and recorded results. The gate does not run the general test suite. Every task names `Files`, `FR`, `RED`, and `Verify`. Tests are mandatory.
- Files affected: `datamodel/requirements/test_inventory.yaml`, `.specify/templates/tasks-template.md`, `tools/rdct/rdct_trace.py`, `test/rdct-gate/run_rdct_gates.py`, `test/CMakeLists.txt`, `example/CMakeLists.txt`.

### S-9 Spec Kit mechanics

- Decision: `.specify/workflows/workflow-registry.json` is metadata only. Steps live in `.specify/workflows/speckit/workflow.yml`. A gate step accepts a human approve or reject input. The gate step runs no command. Add a human `review-traceability` gate after `implement`. CTest and CI run the mechanical checks.
- Consequence: The human gate records the decision. The `rdct-gate` CI job and the RDCT CTest entries decide pass or fail.
- Files affected: `.specify/workflows/speckit/workflow.yml`, `.specify/workflows/workflow-registry.json`, `.github/workflows/`, `test/rdct-gate/run_rdct_gates.py`.

## Local Recommendations

### L-1 Registry areas and categories

- Recommendation: Use seven requirement areas and these area codes. The existing `tools/rdct/rdct_common.py` defines these codes. The plan checks each feature-to-area row against the source tree:

  - `datamodel/requirements/foundation/`: area code `FND`, categories `contracts.yaml` (`CTR`), `naming.yaml` (`NAM`), `prose.yaml` (`PRS`), and `platform.yaml` (`PLT`).
  - `datamodel/requirements/vendored/`: area code `VND`, categories `hwloc.yaml` (`HWL`), `simdjson.yaml` (`SMD`), `hdrhistogram.yaml` (`HDR`), `yaml_cpp.yaml` (`YML`), and `quill.yaml` (`QLL`).
  - `datamodel/requirements/counters/`: area code `CNT`, categories `collection.yaml` (`COL`), `metrics.yaml` (`MET`), `topdown.yaml` (`TOP`), and `probe.yaml` (`PRB`).
  - `datamodel/requirements/harness/`: area code `HARN`, categories `execution.yaml` (`EXE`), `registration.yaml` (`REG`), `reporting.yaml` (`RPT`), `comparison.yaml` (`CMP`), `topology.yaml` (`TPL`), and `graph.yaml` (`GRP`).
  - `datamodel/requirements/hunter/`: area code `HUNT`, categories `core.yaml` (`COR`), `budgets.yaml` (`BDG`), and `sensitivity.yaml` (`SEN`).
  - `datamodel/requirements/docs/`: area code `DOC`, categories `main_page.yaml` (`MPG`) and `cleanup.yaml` (`CLN`).
  - `datamodel/requirements/rdct/`: area code `RDCT`, categories `requirements.yaml` (`REQ`), `gates.yaml` (`GAT`), and `database.yaml` (`DB`).

- Microarchitecture files use kebab-case under the component that owns the block. Examples: `microarchitecture/counters/linux-pmu.yaml`, `microarchitecture/harness/run-loop.yaml`, `microarchitecture/hunter/budget-plan.yaml`, and `microarchitecture/rdct/db-ingest.yaml`.
- Rejected: `CORE`, `CNTR`, `REPT`, and `SIM` as separate area codes. The existing map already places foundation, vendored, counters, harness, hunter, docs, and RDCT records. Also rejected: one area or one file per feature.
- Rationale: The seven names match the legacy feature groups and the `source/` trees. The migration assigns each old FR to one area.
- Files affected: `datamodel/requirements/`, `datamodel/requirements/AGENTS.md`, `datamodel/schemas/requirement.schema.json`, `tools/rdct/rdct_common.py`, the validation roots list, the ID regex.

### L-2 Final SG ID prefix

- Recommendation: Use `SG` as the product prefix. The ID form is `SG-<AREA>-<CAT>-<NNN>`.
- Rejected: `SGN` and `SPG`.
- Rationale: `SG` is the existing macro prefix (`SG_BENCHMARK`, `SG_ENSURE`) and the product token. The ID and the code share one name.
- Files affected: `datamodel/schemas/requirement.schema.json`, `datamodel/schemas/usecase.schema.json`, `tools/rdct/rdct_validate.py`, `datamodel/requirements/AGENTS.md`.

### L-3 Verification method subset

- Recommendation: Adopt the subset `test`, `inspection`, `analysis`, `demonstration`, `measurement`.
- Rejected: The full forge enum, including the hardware labels `rtl_sim`, `gate_sim`, `sta`, `cdc`, `formal`, `emulation`, `silicon`, and `ate`.
- Rationale: The five chosen methods map to CTest, code review, static analysis, example runs, and benchmark results. The software labels `unit_test`, `integration`, `conformance`, `fuzz`, `perf_test`, `compliance_test`, and `script_audit` fold into these five classes.
- Files affected: `datamodel/schemas/requirement.schema.json`, `tools/rdct/rdct_validate.py`, `datamodel/requirements/AGENTS.md`, `datamodel/requirements/rdct/requirements.yaml`.

### L-4 Requirement tier field

- Recommendation: Keep `tier` optional. The validator infers the tier from the path and the ID. A program category file defaults to `program`. A microarchitecture component file defaults to `microarchitecture`. A record in a program file that serves an architecture or block role carries `tier` explicitly.
- Rejected: A required `tier` field on every record.
- Rationale: The path and the ID already encode the level. A required field adds a second source that can disagree with the path.
- Files affected: `datamodel/schemas/requirement.schema.json`, `tools/rdct/rdct_hierarchy.py`, `datamodel/requirements/AGENTS.md`, `datamodel/requirements/rdct/requirements.yaml`.

### L-5 Design view directory names

- Recommendation: Use seven design view directories: `datamodel/views/foundation/`, `datamodel/views/counters/`, `datamodel/views/harness/`, `datamodel/views/hunter/`, `datamodel/views/report/`, `datamodel/views/simulation/`, and `datamodel/views/rdct/`. Each directory holds a `diagrams.yaml` manifest and files named `<component>-<kind>.puml`. The kinds are `flow`, `timing`, and `block`.
- Extra flow files carry a subject prefix, for example `harness-run-flow.puml`, `hunter-budget-flow.puml`, and `harness-report-flow.puml`.
- Rejected: One directory per feature, and the `datamodel/design/<feature>/{logical,physical}` layout.
- Rationale: The directory names match the public headers and the `source/` trees. The per-directory manifest keeps each diagram set local.
- Files affected: `datamodel/views/`, `datamodel/views/AGENTS.md`, `datamodel/puml_lib/`, `.specify/templates/plan-template.md`, `specs/055-rdct-upgrade/plan.md`.

### L-6 Speckit RDCT command step

- Recommendation: Add no `speckit.rdct` command step. Add the human `review-traceability` gate after `implement`. CI runs `rdct-gate`, and CTest runs the RDCT entries.
- Rejected: A `speckit.rdct` command step that runs `rdct verify`.
- Rationale: The gate step accepts a human input and runs no command. A command step creates a second mechanical check outside CI and outside CTest.
- Files affected: `.specify/workflows/speckit/workflow.yml`, `.specify/workflows/workflow-registry.json`, `.specify/commands/`, `.github/workflows/`.

### L-7 Database first version

- Recommendation: Include the typed tables, the `edges` table, the FTS5 tables, and the required views. Omit a separate ontology table.
- Rejected: A first-version ontology table with no CLI consumer.
- Rationale: `rdct query`, `rdct show`, `rdct trace`, `rdct tests`, and `rdct design` need the typed tables and edges. An ontology table adds a second model with no query path.
- Files affected: `tools/rdct/rdct_db.py`, `tools/rdct/rdct`, `specs/055-rdct-upgrade/contracts/` database contract.

### L-8 Baseline burn-down

- Recommendation: Record every pre-existing error string. Order the burn-down by check name, then by area. Target zero new errors at every pull request. Target zero remaining at the end of Phase H.
- Rejected: A clean-corpus requirement on the first migration day.
- Rationale: The baseline ratchet blocks new debt while the migration report keeps the old debt visible.
- Files affected: `datamodel/requirements/baseline/validate_requirements_baseline.json`, `datamodel/requirements/the baseline file`, `tools/rdct/rdct_baseline.py`, `specs/055-rdct-upgrade/tasks.md`.

## Draft Reconciliation

The current scaffolding is a draft. The plan changes these items:

- `datamodel/requirements/legacy/<area>.yaml`: move each record to `datamodel/requirements/<area>/<category>.yaml`. `source.original_id` and the disposition register carry the legacy identity. Remove the `legacy/` bucket.
- `SG-LEG-<AREA>-UC-<NNN>` use-case IDs: replace with `SG-<AREA>-<DOMAIN>-UC-<NNN>`.
- `datamodel/views/<spec>/`: replace with the L-5 component directories.
- `datamodel/requirements/rdct/requirements.yaml` and its `SG-RDCT-REQ-NNN` IDs: keep. The file is the seed for the RDCT area.
- Rationale: S-1, S-5, and L-5 name the final paths. The draft keeps interim paths.
- Files affected: `datamodel/requirements/legacy/` and `datamodel/views/`; no migration module remains.

## Decision Status

- Open decisions: none.
- Forge-settled decisions: S-1 through S-9.
- Local recommendations: L-1 through L-8.
