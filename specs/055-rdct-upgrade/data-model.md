# Data Model: RDCT Upgrade

## Source Artifacts

### Requirement record

A requirement record lives in a YAML file with a `metadata:` block and a `requirements:` list.

| Field | Type | Required |
|---|---|---|
| id | string | yes |
| tier | enum | yes |
| type | enum | yes |
| ears_pattern | enum | yes |
| statement | string | yes |
| verification | mapping | yes |
| relationships | mapping | no |

`verification` holds `method`, `criteria`, and `deciding`. `deciding` is `case:<ctest>::<case>`; no stored `ears` block exists. `criteria` names one observable and does not name a registry ID.

### Use case record

A use case record lives in a YAML file with a `metadata:` block and a `usecases:` list.

| Field | Type | Required |
|---|---|---|
| id | string | yes |
| name | string | yes |
| scope | string | yes |
| level | enum | yes |
| status | enum | yes |
| provenance | enum | yes |
| actors | mapping | yes |
| preconditions | list | yes |
| trigger | string | yes |
| main_flow | list of mappings | yes |
| extensions | list of mappings | yes |
| postconditions | mapping | yes |
| relationships | mapping | yes |

`actors` holds `primary` and `supporting`.
`main_flow` steps hold `step`, `actor`, and `action`.
`postconditions` holds `success` and `failure`.
`relationships` holds `derives_from`, `derived_by`, `includes`, `extends`, `extended_by`, and `satisfies_requirements`.

### Test inventory

`test_inventory.yaml` holds one entry per CTest name. Each entry carries `sources` (at least one repository path that declares the case) and `cases` (the case names the entry holds).

### Design view

A design view is a PlantUML file. The manifest `diagrams.yaml` holds the view list.

| Field | Type | Required |
|---|---|---|
| id | string | yes |
| kind | enum | yes |
| `source` | path | yes |
| requirements | list | yes |

### Design rationale

A design rationale record lives under `datamodel/design_rationale/`.

| Field | Type | Required |
|---|---|---|
| id | string | yes |
| title | string | yes |
| `rationale` | string | yes |
| enforced_by | mapping | yes |
| citations | list | no |

`enforced_by` holds `requirements`.

### Record resolution

A record resolution record maps one source ID to one result.

| Field | Type | Required |
|---|---|---|
| source_document | path | yes |
| source_original_id | string | yes |
| record resolution_type | enum | yes |
| `rationale` | string | yes |
| superseded_by | string | no |
| new_id | string | no |

### Test inventory

The test inventory holds one row per test.

| Field | Type | Required |
|---|---|---|
| id | string | yes |
| kind | enum | yes |
| path | path | yes |
| requirements | list | no |

## Database Tables

| Table | Purpose |
|---|---|
| rdct_meta | schema version and source hash |
| requirements | requirement records |
| use_cases | use-case records |
| design_views | view records |
| design_rationale | rationale records |
| code_artifacts | source files |
| test_cases | test inventory |
| edges | links between records |
| amendments | change records |
| record_resolutions | legacy source FR resolution, ingested from the register |

The record resolution register is a source artifact. The database ingests it into a `record_resolutions` query table.

## Relationships

- A requirement `satisfies` a higher-tier requirement.
- A requirement `verified_by` its deciding case and at most two supporting cases.
- A use case `satisfies_requirements` a requirement ID.
- A requirement `usecases` a use case ID.
- A design rationale `enforced_by` a requirement ID.
- A test `requirements` a requirement ID.

## State

Requirement status values: `draft`, `proposed`, `approved`, `implemented`, `verified`, `deprecated`.
Use-case status values use the same six values.
A requirement at `approved`, `implemented`, or `verified` has a four-answer review.
