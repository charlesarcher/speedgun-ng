# RDCT Registry

The RDCT registry holds the requirement and design records for `speedgun-ng`.
The registry lives under `datamodel/`.

## Single source of truth

The datamodel under `datamodel/` is the single source of truth (SSOT) for
requirements. A requirement is a structured EARS record present under
`datamodel/requirements/`. Presence in the store defines a requirement. The
schemas and gates validate every record. Requirements track no state: a
requirement record carries no status, lifecycle, draft, proposal, approval,
review, or completion field, and the store holds no approval or charter
ledger. Proposal or draft requirement text lives outside `datamodel/` and is
not a requirement. No spec, plan, task, use case, code comment, test,
ticket, or document is the SSOT for requirements. Spec Kit may generate
requirement text; every requirement MUST be recorded in this store before
design, code, or tests cite it.

The directory path `datamodel/requirements/<area>/<category>.yaml` assigns
the area and category. Record `area` and `component` mirror the path.

RDCT (Requirements, Design, Code, Test) runs every feature. Traceability
runs from each requirement record to its use cases, design views, code
paths, and tests. Every requirement names a suite of test cases: one deciding case and up
to two supporting cases. `rdct_deciding`, `rdct verify-run`, and
`rdct coverage --require 100` check the suite and its delivery.

## Database first

CMake builds the RDCT database first in every top-level operation and
always builds it. The database under `$RDCT_BUILD_DIR/generated/rdct/` is
the programmatic query surface. Read requirements and design with the RDCT
commands (`rdct query`, `show`, `trace`, `tests`, `design`, `sql`). Raw
requirement YAML is storage input and is not a query surface. Specification,
design, implementation, and review start from the database.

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

## Requirements by category

`tools/rdct/rdct_categories.py` reads the populated RDCT database and lists
every requirement grouped by area and category.

```bash
.venv/bin/python tools/rdct/rdct_categories.py --format text
.venv/bin/python tools/rdct/rdct_categories.py --format brief
.venv/bin/python tools/rdct/rdct_categories.py --format rich
.venv/bin/python tools/rdct/rdct_categories.py --format markdown
.venv/bin/python tools/rdct/rdct_categories.py --format html
.venv/bin/python tools/rdct/rdct_categories.py --format json
.venv/bin/python tools/rdct/rdct_categories.py --format csv
```

The `brief` format prints the hierarchy and group briefs, then one
indented `ID: statement` line per requirement under area and category
headings. The `rich` format renders boxed requirement cards with ANSI
styling for a terminal. Use `--color never` to disable styling or
`--color always` to keep it when piping.

Run the CMake report targets:

```bash
cmake --build build --target rdct-report
```

`rdct-report` builds every report style. Individual targets are also
available:

```bash
cmake --build build --target rdct-report-text
cmake --build build --target rdct-report-brief
cmake --build build --target rdct-report-rich
cmake --build build --target rdct-report-html
cmake --build build --target rdct-report-json
cmake --build build --target rdct-report-csv
```

`rdct-report` writes `build/generated/rdct/requirements-by-category.md`.
The other targets write:

- `rdct-report-text`: `requirements-by-category.txt`
- `rdct-report-brief`: `requirements-by-category-brief.txt`
- `rdct-report-rich`: `requirements-by-category-rich.ansi`
- `rdct-report-html`: `requirements-by-category.html`
- `rdct-report-json`: `requirements-by-category.json`
- `rdct-report-csv`: `requirements-by-category.csv`

Every report presents the requirement schema fields: tier, type, EARS
pattern, statement, verification, relationships, document flag, and
source file. The HTML report is self-contained, searchable, and dark
themed.

The traceability matrix is an artifact.

```bash
.venv/bin/python tools/rdct/rdct matrix --format json
```

## Taxonomy metadata

`datamodel/requirements/taxonomy.yaml` carries the hierarchy metadata:
the program, architecture, block, and microarchitecture levels and the
eight areas, each with a `brief` and a `detail` description. Every
category file under `datamodel/requirements/<area>/<category>.yaml`
carries its own `brief` and `detail` in its `metadata` block.

The database ingests the taxonomy into the `hierarchy_levels`, `areas`,
and `categories` tables when `rdct_db` builds. `rdct validate` checks the
taxonomy schema and requires a description for every hierarchy level,
area, and category. All report formats carry the area and category
descriptions; the text, rich, markdown, HTML, and JSON formats also carry
the hierarchy descriptions, and the brief format prints the briefs for
hierarchy levels, areas, and categories. The HTML report renders the
hierarchy as cards and shows the area and category descriptions beside
their tables.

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
