---
name: rdct-truth-query
description: Query the speedgun-ng RDCT requirement and design registry through the build-time SQLite database before reading raw YAML.
---

# RDCT Truth Query

The RDCT registry under `datamodel/` is the authority for requirement and design text.
CMake builds the database first in every top-level operation and always builds it.
The build creates `$RDCT_BUILD_DIR/generated/rdct/rdct.db`; `RDCT_BUILD_DIR` defaults to `build`.
The RDCT database is the query surface for every requirement lookup.
Do not use raw YAML as a query surface.

## Resolve the CLI

```bash
.venv/bin/python tools/rdct/rdct --help
```

## Check freshness

```bash
.venv/bin/python tools/rdct/rdct freshness
```

A stale result means the database does not match its sources.
Rebuild with `cmake --build build --target rdct_db`.

## Query

```bash
.venv/bin/python tools/rdct/rdct query --q "command queue"
.venv/bin/python tools/rdct/rdct show SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct trace SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct tests SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct usecase SG-HARN-EXECUTION-UC-001
.venv/bin/python tools/rdct/rdct design view:datamodel/views/harness/harness-flow.puml
.venv/bin/python tools/rdct/rdct orphans
.venv/bin/python tools/rdct/rdct sql --query "SELECT id, statement FROM requirements LIMIT 5"
```

The record-returning commands accept `--format json`; `validate`, `hierarchy`, and `freshness` print text.
`sql` is read-only.

## Anti-patterns

Do not read or grep raw requirement YAML to answer a query.
Do not hand-edit the database.
Do not hand-edit the traceability matrix.
Do not treat a stale database as truth.

## Deciding cases

Each requirement names a suite of test cases: `verification.deciding`, a case in the form `case:<ctest>::<case>`, and up to two supporting cases in `relationships.verified_by`. The case prints `RDCT-CASE <ctest>::<case> BEGIN` and `PASS` or `FAIL`. Run `.venv/bin/python tools/rdct/rdct verify-run --junit build/ctest-junit.xml` and `rdct coverage --require 100` after CTest. A missing JUnit file, a skipped case, or a duplicate line fails the gate.
