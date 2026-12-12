# Contract: RDCT CLI

The CLI lives at `tools/rdct/rdct`.

Commands: `build`, `query`, `show`, `trace`, `usecase`, `design`, `tests`, `orphans`, `matrix`, `validate`, `hierarchy`, `usecases`, `baseline`, `freshness`, `verify`, `sql`, `inventory`, `sample`, `verify-run`.

The record-returning commands support `--format json`; `validate`, `hierarchy`, and `freshness` print text.
`sql` opens the database in read-only mode.
`inventory --regen` rewrites `test_inventory.yaml` from the live CTest names and `RDCT-CASE` lines. `sample --count N --seed S` prints record IDs from `random.Random(S).sample(sorted(ids), N)`. `verify-run --junit <file>` checks the deciding cases in a CTest JUnit report and fails when the file is absent.
Exit 0 means pass. Exit 1 means a validation finding. Exit 2 means a usage error.
