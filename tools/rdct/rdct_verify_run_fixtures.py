#!/usr/bin/env python3
"""Synthetic JUnit fixtures for the C2 run gate."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rdct_verify_run

FIXTURES = HERE / "fixtures" / "verify_run"


def run(junit: Path, store: Path) -> tuple[int, str]:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
        code = rdct_verify_run.main(["--junit", str(junit), "--data-root", str(store), "--skip-static"])
    return code, buffer.getvalue()


def main() -> int:
    store = FIXTURES / "store"
    marker_store = FIXTURES / "marker_store"
    program = FIXTURES / "program"
    checks = [
        ("all_pass", store, "all_pass.xml", "rdct coverage: 2/2 (100.0%)", 0),
        ("one_fail", store, "one_fail.xml", "VERIFY-FAIL", 1),
        ("one_skip", store, "one_skip.xml", "VERIFY-SKIP", 1),
        ("missing_line", store, "missing_line.xml", "VERIFY-NO-LINE", 1),
        ("duplicate", store, "duplicate.xml", "VERIFY-DUPLICATE", 1),
        ("program_verifier", program, "all_pass.xml", "VERIFY-DECIDING-FORM", 1),
        ("entry_skipped", store, "entry_skipped.xml", "VERIFY-ENTRY-SKIPPED", 1),
        ("begin_no_end", store, "begin_no_end.xml", "VERIFY-BEGIN-NO-END", 1),
        ("unknown_case", store, "unknown_case.xml", "VERIFY-UNKNOWN-CASE", 1),
        ("entry_no_case", store, "entry_no_case.xml", "VERIFY-ENTRY-NO-CASE", 1),
        ("inventory_no_line", store, "inventory_no_line.xml", "VERIFY-CASE-NO-LINE", 1),
        ("marker_only", marker_store, "marker_only.xml", "VERIFY-CASE-NO-SOURCE", 1),
    ]
    failures = 0
    for name, data_root, junit, token, wanted in checks:
        code, output = run(FIXTURES / "junit" / junit, data_root)
        if code != wanted or token not in output:
            failures += 1
            print(f"FAIL {name}: exit {code}, expected exit {wanted} with {token}\n{output}")
        else:
            print(f"PASS {name}")
    print(f"rdct verify-run fixtures: {len(checks) - failures}/{len(checks)} checks pass")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
