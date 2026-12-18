# Contract: RDCT Gate

The CI job is `rdct-gate`.
The job runs the database build, `rdct validate`, `rdct hierarchy`, `rdct usecases`, `rdct baseline --check`, and `rdct freshness`.

The gate is a zero-tolerance check. The gate fails on any error string.
The traceability matrix is an artifact. The matrix does not gate.
The gate does not re-run the general test suite.
