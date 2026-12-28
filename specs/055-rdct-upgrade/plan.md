# Implementation Plan: RDCT Upgrade

**Branch**: `feat/rdct-upgrade` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/055-rdct-upgrade/spec.md`

## Summary

The feature adds the RDCT system to `speedgun-ng`. Requirement and use-case records become programmatic artifacts under `datamodel/`. Design views become PlantUML sources under `datamodel/views/`. A build-time SQLite database gives agents a fast query surface. Validators and CI gates enforce schema, EARS, links, design, and test existence. The 54 merged specs remain immutable. A registry build script adds records and record resolution entries for every old FR.

## Technical Context

**Language/Version**: C++23 for the library. Python 3.12 for the RDCT tools.

**Primary Dependencies**: Python standard library, PyYAML, CMake, and CTest.

**Storage**: YAML source records. The SQLite database lives at `build/generated/rdct/rdct.db`.

**Testing**: CTest entries for the validators, database, CLI, and registry build.

**Target Platform**: Linux.

**Project Type**: C++ library with Python build tooling.

**Performance Goals**: `rdct query` answers in under one second on the development host.

**Constraints**: Do not edit merged specs. Do not track generated artifacts. Keep the 100 percent line, branch, and DBC coverage gates.

**Scale/Scope**: The corpus holds 54 specs and 1,878 FR definitions. The corpus holds 269 user stories, 266 acceptance-scenario headers, and 228 CTest entries.

## Constitution Check

| Principle | Gate | Verdict |
|---|---|---|
| I. Standard-first | C++23 and Python standards | PASS |
| II. Design By Contract | No new public C++ interface | PASS |
| III. R-D-C-T | Requirements, design, code, test, trace | PASS |
| IV. Documentation | Add `docs/pages/rdct.md` and README rows | PASS |
| V. Style | Python PEP 8, C++ format | PASS |
| VI. Test-backed | Each tool has CTest coverage | PASS |
| VII. Performance | Query latency target | PASS |
| VIII. CI gates | Add `rdct-gate` context | PASS |
| IX. Spec-driven | This feature uses Spec Kit | PASS |
| X. Anti-slop | Small diffs, binary checks | PASS |
| XI. Prose | ASD-STE100 and anti-slop checks | PASS |

## Design

### Naming ruling

The reference registry uses `level` in one tree and `tier` in another.
`speedgun-ng` uses `tier` on requirement records and `level` on use-case records.
The plan records this resolution of the inconsistency.

### Requirements

- Central YAML tree under `datamodel/requirements/`.
- One file per program category and one file per microarchitecture domain.
- EARS templates and forbidden-word list.
- `source.original_id` and the record resolution register resolve old FR IDs.
- Validators split into schema/link and named structural checks.

### Use cases

- Records under `datamodel/requirements/usecases/` and per-area `usecases/` directories.
- Thirteen-field use-case shape.
- Rationale citations and the `usecases` field compare as sets.

### Design views

- PlantUML sources under `datamodel/views/`.
- One `diagrams.yaml` manifest per view directory.
- Shared `datamodel/puml_lib/`.
- `' Source:` or `' Ref:` on every view.
- Design rationale under `datamodel/design_rationale/`.

### Database

- `tools/rdct/rdct_db.py` ingests YAML, manifests, rationale, tests, and record resolutions. No baseline table remains.
- Tables: requirements, use cases, design views, design rationale, code artifacts, tests, edges, record resolutions, and amendments.
- FTS5 tables for requirements, use cases, views, and rationale.
- The database is deterministic and records a source hash.

### Migration

- `tools/rdct/registry builder` parses the 54 `spec.md` files.
- Each FR becomes one record with `source.original_id`.
- Each `(spec, FR)` pair gets a record resolution row.
- Each user story becomes a use case with `provenance: reverse-derived`.
- Each spec gets flow and block views, plus a design-rationale record.
- The registry build writes no baseline file.

## Project Structure

### Documentation

```text
specs/055-rdct-upgrade/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── clarify.md
├── tasks.md
├── analyze.md
└── contracts/
    ├── requirement-schema.md
    ├── usecase-schema.md
    ├── design-view-schema.md
    ├── rdct-cli.md
    ├── rdct-db.md
    └── rdct-gate.md
```

### Source

```text
datamodel/
├── schemas/
├── requirements/
├── views/
├── design_rationale/
└── puml_lib/
tools/rdct/
├── rdct
├── rdct_db.py
├── rdct_validate.py
├── rdct_hierarchy.py
├── rdct_usecases.py
├── rdct_baseline.py
├── rdct_trace.py
├── rdct_prose.py
├── registry builder
└── tests/
cmake/rdct.cmake
```

## Test Plan

- `rdct_schema`: the schemas load and required fields validate.
- `rdct_ears`: EARS templates, forbidden words, single shall, 60-word cap.
- `rdct_ids`: global IDs, split suffix, record resolution resolution.
- `rdct_hierarchy`: named structural checks.
- `rdct_usecases`: required fields, relationship keys, set equality.
- `rdct_test_inventory`: test IDs exist and are deterministic.
- `rdct_design`: views parse, render, carry provenance, and link.
- `rdct_baseline`: zero-tolerance validation.
- `rdct_freshness`: database source hash matches.
- `rdct_query`: known queries return known records.
- `rdct_prose`: extracted text is checked by the prose gate and every finding fails it.

## Risks

- The source corpus pre-existing debt is repaired. The gate is zero tolerance and holds no baseline.
- The design registry build is broad. Views are generated from the spec and code layout.
- The database adds a build dependency. The default build builds it.
- The constitution amendment changes a non-negotiable principle. The amendment records the change.

## Complexity Tracking

No additional complexity table entries. The feature deletes the duplicate requirement authority over time.
