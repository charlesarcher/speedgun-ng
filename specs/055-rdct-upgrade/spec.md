# Feature Specification: RDCT Upgrade

**Feature Branch**: `feat/rdct-upgrade`
**Created**: 2026-12-06
**Status**: Draft
**Input**: the owner's input prompt, `rdct_upgrade.md`; it is not tracked.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Query the requirement registry (Priority: P1)

A developer or agent needs the requirements for a component. The developer runs `rdct query` or `rdct trace` against the build-time database. The database returns the requirement records, their use cases, design views, code paths, and tests.

**Why this priority**: The registry is the new authority. Fast query access makes the registry usable.

**Independent Test**: Run `rdct query --q "harness"` after a default build. The command returns known records and exits zero.

**Acceptance Scenarios**:

1. **Given** a configured build, **when** the developer runs `rdct query --q "harness"`, **then** the command prints a record ID and a statement excerpt.
2. **Given** a requirement ID, **when** the developer runs `rdct trace SG-RDCT-REQ-001`, **then** the command prints the record and its links.

### User Story 2 - Verify every requirement (Priority: P1)

A reviewer needs proof that each requirement has a verifier. The reviewer runs the RDCT gate. The gate reports each missing verifier as a named check failure.

**Why this priority**: A requirement without a verifier is incomplete.

**Independent Test**: Run `rdct validate` and `rdct hierarchy`. The commands report named checks and exit zero on a clean baseline.

**Acceptance Scenarios**:

1. **Given** a requirement with `verification.method: test`, **when** the validator runs, **then** the record names at least one existing test ID.
2. **Given** a requirement with `verification.method: inspection`, **when** the validator runs, **then** the record names an artifact path that exists.

### User Story 3 - Review design views (Priority: P2)

An architect needs to see how a requirement maps to design and code. The architect runs `rdct design` or opens the generated SVG. The view carries a `' Source:` line and links to requirement IDs.

**Why this priority**: The design stage must be a programmatic artifact.

**Independent Test**: Run `rdct design view:datamodel/views/rdct/rdct-flow.puml`. The command prints linked requirements and code paths.

**Acceptance Scenarios**:

1. **Given** a touched feature, **when** the design gate runs, **then** the feature has the required views.
2. **Given** a `.puml` file, **when** the design gate runs, **then** the file carries a `' Source:` or `' Ref:` line.

### User Story 4 - Represent the source requirements (Priority: P1)

A maintainer needs the 54 existing specs represented in the registry. The registry builder extracts each FR and creates a record or a requirement record. The parity report lists every old ID.

**Why this priority**: The repository must leave the split-authority state.

**Independent Test**: Run the coverage report. Every old FR from the 54 `spec.md` files has one record or one requirement record.

**Acceptance Scenarios**:

1. **Given** an old FR ID, **when** the parity report runs, **then** the report prints its new ID or record resolution.
2. **Given** a merged spec, **when** the registry build runs, **then** the spec file remains unchanged.

### User Story 5 - Keep the database fresh (Priority: P2)

An agent needs current data. The agent runs `rdct freshness` before a query. A stale database fails the gate.

**Why this priority**: A stale index is not the truth.

**Independent Test**: Change a requirement record, run `rdct freshness` without a rebuild, and observe a nonzero exit.

**Acceptance Scenarios**:

1. **Given** a changed requirement file, **when** the developer runs `rdct freshness`, **then** the command reports a stale database.
2. **Given** a rebuilt database, **when** the developer runs `rdct freshness`, **then** the command exits zero.

### Edge Cases

- A requirement cites a use case that is not in any registered usecase root. The roots-completeness check reports the missing root.
- A requirement has two `shall` clauses. The registry build marks it for split and records the parent ID.
- A `.puml` file lacks a provenance line. The design gate reports `MISSING_SOURCE`.
- Two specs define `FR-005`. The record resolution register keys the old ID by source document and original ID.
- A test file cites a requirement from another spec. The inventory resolves the citation through the spec number on the same line.

## Requirements *(mandatory)*

The authoritative requirement records live in `datamodel/requirements/rdct/requirements.yaml`. This specification does not duplicate the requirement text. The index below links each record to this feature.

| Requirement | Statement summary |
|---|---|
| SG-RDCT-REQ-001 | Keep requirement records under `datamodel/requirements/`. |
| SG-RDCT-REQ-002 | Provide a requirement schema. |
| SG-RDCT-REQ-003 | Provide a use-case schema. |
| SG-RDCT-REQ-004 | Provide a design-view schema. |
| SG-RDCT-REQ-005 | Provide a design-rationale schema. |
| SG-RDCT-REQ-006 | Provide a test-inventory schema. |
| SG-RDCT-REQ-007 | Reject an unknown requirement field. |
| SG-RDCT-REQ-008 | Assign one global ID to each requirement. |
| SG-RDCT-REQ-009 | Keep the parent ID on a split. |
| SG-RDCT-REQ-011 | Build the SQLite database during the default build. |
| SG-RDCT-REQ-012 | Expose all artifact kinds in the database. |
| SG-RDCT-REQ-013 | Support full-text search. |
| SG-RDCT-REQ-014 | Provide the RDCT CLI commands. |
| SG-RDCT-REQ-015 | Provide an agent query skill. |
| SG-RDCT-REQ-016 | Route agents from the root `AGENTS.md`. |
| SG-RDCT-REQ-017 | Provide child `AGENTS.md` files. |
| SG-RDCT-REQ-018 | Check schema and EARS rules. |
| SG-RDCT-REQ-019 | Check test existence. |
| SG-RDCT-REQ-020 | Check non-test artifact paths. |
| SG-RDCT-REQ-021 | Check the hierarchy. |
| SG-RDCT-REQ-022 | Check the use-case fields and relationship keys. |
| SG-RDCT-REQ-023 | Compare rationale citations and the `usecases` field. |
| SG-RDCT-REQ-024 | Report the traceability matrix. |
| SG-RDCT-REQ-025 | Keep the matrix report-only. |
| SG-RDCT-REQ-026 | Require a PlantUML provenance line. |
| SG-RDCT-REQ-027 | Use shared `puml_lib` styles and macros. |
| SG-RDCT-REQ-028 | Forbid `shall` in design rationale. |
| SG-RDCT-REQ-029 | Check touched features for required views. |
| SG-RDCT-REQ-030 | Register every `usecases/` directory. |
| SG-RDCT-REQ-031 | Register every requirements directory. |
| SG-RDCT-REQ-032 | Keep no baseline file for validation errors. |
| SG-RDCT-REQ-033 | Fail on any validation error. |
| SG-RDCT-REQ-034 | Run the prose gate over requirement text. |
| SG-RDCT-REQ-035 | Define RDCT in the constitution. |
| SG-RDCT-REQ-036 | Stop new specs from emitting FR bullets. |
| SG-RDCT-REQ-037 | Keep merged specs unchanged. |
| SG-RDCT-REQ-038 | Store this feature in the registry. |
| SG-RDCT-REQ-039 | Place use cases beside requirements. |
| SG-RDCT-REQ-040 | Place design views by kind. |
| SG-RDCT-REQ-041 | Require the four-answer review before approved. |
| SG-RDCT-REQ-042 | Report coverage over every record. |
| SG-RDCT-REQ-043 | Do not reference feature specification documents. |
| SG-RDCT-REQ-044 | Name a verifier for every requirement. |
| SG-RDCT-REQ-045 | Check the 60-word cap. |

## Success Criteria *(mandatory)*

1. **SC-001**: The `rdct` database builds during the default build. The `rdct query` command answers in under one second on the development host.
2. **SC-002**: Every source `spec.md` FR definition resolves to one record or one requirement record. The count command is `grep -rhE '^\s*- \*\*FR-' specs/*/spec.md | wc -l`, which prints 1,878 at HEAD `230d6c8a`.
3. **SC-003**: Every requirement record has one `verification.deciding` case, the first `relationships.verified_by` entry is that case, and no record names more than three cases.
4. **SC-004**: Every deciding case exists in `test_inventory.yaml`, its `sources` file holds the literal case name, and the case passes in the CTest JUnit report.
5. **SC-005**: Every touched feature has the required design views.
6. **SC-006**: The RDCT gate reports its findings; a finding fails the gate. No pin or baseline file exists.
7. **SC-007**: The roots-completeness check reports every requirement root and every usecase root.
8. **SC-008**: The 269 user stories and 266 acceptance-scenario headers have stable IDs and links. The user-story command is `grep -rh '^### User Story' specs/*/spec.md | wc -l`, minus the five 055 stories. The acceptance command is `grep -rhE '^\*\*Acceptance Scenario' specs/*/spec.md | wc -l`.
9. **SC-009**: The repository prose gate reports its findings over the branch range for Markdown, C and C++ sources, shell, and CMake files. The RDCT prose validator reports its findings over requirement statements; the current tree has 740 RDCT prose findings. Use-case flow, design rationale, and notes are outside both scopes. The forge STE checker over the full README and AGENTS is follow-on work outside this feature.
10. **SC-010**: The existing 100 percent line, branch, and DBC coverage gates remain green.
11. **SC-011**: Every registry field is standalone. No requirement or use-case field names a spec path or a source FR or SC id.

## Key Entities

- **Requirement record**: one EARS obligation with an ID, verification method, criteria, deciding case, and links.
- **Deciding case**: one named, self-reporting block of checks inside one CTest entry.
- **Use case record**: one actor goal with a structured flow and requirement links.
- **Design view**: one PlantUML source with a provenance line and a manifest.
- **Design rationale**: one record with `enforced_by.requirements`.
- **Test inventory**: the union of checked-in test IDs and live CTest names.
- **Record resolution**: one source ID mapping to a record or an exclusion.
- **Baseline error**: one recorded validation error string.

## Assumptions

- The forge patterns in the forge reference repository (read-only, outside this tree) are the target.
- The repository uses Linux, C++23, CMake, CTest, Python, and `uv`.
- Python standard library `sqlite3` and PyYAML cover the new tooling.
- The 54 existing specs remain immutable. The registry build adds records and requirement records.
- The current feature number is 055. `053` and `054` exist at HEAD `230d6c8a`.
- The RDCT gate is zero tolerance. A finding fails the gate.

## Constitution Checklist

- Main-page impact check (IV.1): `rdct` is a developer tool and adds no user-visible library behavior, so the feature keeps one README pointer and updates `docs/pages/rdct.md`.
- R-D-C-T: the feature adds the traceability stage and the gates.
- Generate-first: the build generates the database and matrix from source records.
- Zero tolerance: a finding fails the gate.

## Dependencies

- Current Spec Kit templates and workflows.
- Existing CTest registration.
- Existing prose, DBC, and coverage gates.
