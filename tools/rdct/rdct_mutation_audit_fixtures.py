#!/usr/bin/env python3
"""Synthetic fixtures for the mutation audit gate.

Rows under a historical heading must not escape the row checks. Each
fixture row sits under an archived table heading and must still yield
its finding: a missing file, a line past the end of the file, and a
survivor result.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rdct_mutation_audit

FIXTURES = HERE / "fixtures" / "mutation_audit"
MD = FIXTURES / "historical_table.md"
STORE = FIXTURES / "store"

WANTED = (
    ("MUTATION-FILE-MISSING", "row 1"),
    ("MUTATION-LINE-RANGE", "row 2"),
    ("MUTATION-RESULT", "row 3"),
)


def main() -> int:
    found = rdct_mutation_audit.errors(MD, STORE)
    failures = 0
    for token, where in WANTED:
        hit = [line for line in found if token in line and where in line]
        if hit:
            print(f"PASS {where}: {hit[0]}")
        else:
            failures += 1
            print(f"FAIL {where}: no {token} finding")
            for line in found:
                print(f"  got: {line}")
    print(f"rdct mutation audit fixtures: {len(WANTED) - failures}/{len(WANTED)} checks pass")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
