# RDCT Registry

The RDCT registry holds the requirement and design records for `speedgun-ng`.
The registry lives under `datamodel/`.
The build creates a SQLite database under the build directory. `RDCT_BUILD_DIR`
names that directory and defaults to `build`, so the database is
`$RDCT_BUILD_DIR/generated/rdct/rdct.db`.

## Query

```bash
.venv/bin/python tools/rdct/rdct query --q "harness"
.venv/bin/python tools/rdct/rdct show SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct trace SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct tests SG-RDCT-REQ-001
.venv/bin/python tools/rdct/rdct design view:datamodel/views/harness/harness-flow.puml
```

Check freshness in a new session.

```bash
.venv/bin/python tools/rdct/rdct freshness
```

`rdct freshness` compares the source hash in the build-tree database. Run
`rdct build` after editing the store.

## Validate

```bash
.venv/bin/python tools/rdct/rdct validate
.venv/bin/python tools/rdct/rdct hierarchy
.venv/bin/python tools/rdct/rdct usecases
.venv/bin/python tools/rdct/rdct baseline --check
```

`rdct validate` exits 0 when the store is clean. The gate fails on any finding.
The schema, ID, hierarchy, use-case, EARS, criteria, deciding-case, design,
pins, sweep, and process-file gates run in `rdct-gate` and in local CTest.

Process obligations live in
`specs/055-rdct-upgrade/process-requirements.yaml`. They are outside the
product coverage count and are checked by `rdct_process.py`.

The traceability matrix is an artifact.

```bash
.venv/bin/python tools/rdct/rdct matrix --format json
```

## Deciding cases

Each record names one deciding case in `verification.deciding`, in the form
`case:<ctest>::<case>`. The first `relationships.verified_by` entry is that
case. At most two supporting cases follow it, and no record names a program,
test, or script as a verifier.

A test prints one line when a case starts and one line when it ends:

```text
RDCT-CASE <ctest>::<case> BEGIN
RDCT-CASE <ctest>::<case> PASS
RDCT-CASE <ctest>::<case> FAIL
RDCT-CASE <ctest>::<case> SKIP <reason>
```

The C++ helper is `test/source/detail/rdct_case.hpp`. The shell helper is
`test/rdct_case.sh`. The Python helper is `tools/rdct/rdct_case_py.py`.

After CTest writes a JUnit file, `verify-run` reads every case line and checks
the entry status, the case state, and that each case line appears once:

```bash
ctest --test-dir build --test-output-size-passed 50000 --test-output-size-failed 50000 --output-junit "$PWD/build/ctest-junit.xml"
.venv/bin/python tools/rdct/rdct verify-run --junit build/ctest-junit.xml
.venv/bin/python tools/rdct/rdct coverage --require 100 --junit build/ctest-junit.xml
```

`verify-run` fails when the JUnit file is missing. A case that decides more
than three records needs an entry in
`datamodel/requirements/shared_verifiers.yaml` with a 25-word justification.
A case that decides one record needs no entry.



## Mutation audit

`specs/055-rdct-upgrade/mutation-audit.md` records a sampled audit. Each row
names a record, its deciding case, the mutated file and line, the mutation,
and the result. `rdct_mutation_audit` fails on any row that survives.

## Add a record with its case

1. Add the record to the owning `datamodel/requirements/<area>/<file>.yaml` file.
2. Add one case to the CTest entry that exercises the behavior. In C++ use
   `sg::test::RdctCase c("<ctest>", "<case>", failures);`; in a shell gate call
   `rdct_case_begin "<ctest>::<case>"`; in Python call
   `rdct_case_py.begin("<ctest>::<case>")`.
3. Set `verification.deciding` to `case:<ctest>::<case>`, put that case first in
   `relationships.verified_by`, and add at most two supporting cases.
4. Write `verification.criteria` as one observable the case asserts.
5. Run `.venv/bin/python tools/rdct/rdct inventory --regen`, then
   `ctest --test-dir build --test-output-size-passed 50000 --test-output-size-failed 50000 --output-junit "$PWD/build/ctest-junit.xml"` and
   `.venv/bin/python tools/rdct/rdct verify-run --junit build/ctest-junit.xml`.

## Source rules

- Requirement records live under `datamodel/requirements/`.
- Use cases live beside the requirements.
- Design views live under `datamodel/views/`.
- Design rationale lives under `datamodel/design_rationale/`.
- Merged specs stay immutable.
- A record names no spec path, no registry ID in its criterion, and no
  host-specific acceptance run.
