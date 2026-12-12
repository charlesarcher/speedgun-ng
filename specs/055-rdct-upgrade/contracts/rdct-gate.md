# Contract: RDCT Gate

The CI job is `rdct-gate`.
The job runs the database build, `rdct validate`, `rdct hierarchy`, `rdct usecases`, `rdct baseline --check`, and `rdct freshness`.

The gate is a baseline ratchet. The gate fails on any error string not in the baseline.
The traceability matrix is an artifact. The matrix does not gate.
The gate does not re-run the general test suite.
