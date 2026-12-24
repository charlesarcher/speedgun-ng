# RDCT Tools

Parent: root `AGENTS.md` and `.specify/memory/constitution.md`.

## Hard rules

- Keep the database generated under `$RDCT_BUILD_DIR/generated/rdct/`, where `RDCT_BUILD_DIR` defaults to `build`.
- Build the database first in every top-level CMake operation. The database is the query surface; raw requirement YAML is storage input.

`rdct verify-run --junit <file>` checks every deciding case against the CTest JUnit report. It fails on a missing run, a skipped case, a duplicate line, or a case with no PASS.
- Keep the database out of git.
- Check freshness before a query in a new session.
- Keep the CLI JSON output stable.
- Keep the validators split by check name.
- Keep the matrix report-only.

## Commands

```bash
.venv/bin/python tools/rdct/rdct build
.venv/bin/python tools/rdct/rdct verify
.venv/bin/python tools/rdct/rdct matrix --format json
```
