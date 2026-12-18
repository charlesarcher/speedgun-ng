# Tests and RDCT Links

Parent: root `AGENTS.md` and `.specify/memory/constitution.md`.

## Hard rules

- Keep each test deterministic and free of clock reads and external hosts.
- Cite the requirement IDs the test exercises.
- Name the test in the requirement `relationships.verified_by`.
- Keep the inventory in `datamodel/requirements/test_inventory.yaml`.
- Do not re-run the general test suite inside the RDCT gate.

A case prints `RDCT-CASE <ctest>::<case> BEGIN` and then `PASS` or `FAIL`. Use `test/source/detail/rdct_case.hpp`, `test/rdct_case.sh`, or `tools/rdct/rdct_case_py.py`. The `RDCT-CASE` literal in the test source is the declaration the inventory reads.

## Commands

```bash
ctest --test-dir build --output-on-failure
.venv/bin/python tools/rdct/rdct tests SG-RDCT-REQ-001
```
