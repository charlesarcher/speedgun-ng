"""Print RDCT-CASE lines from a Python gate."""
from __future__ import annotations


def begin(case: str) -> None:
    print(f"RDCT-CASE {case} BEGIN")


def passed(case: str) -> None:
    print(f"RDCT-CASE {case} PASS")


def failed(case: str) -> None:
    print(f"RDCT-CASE {case} FAIL")


def skipped(case: str, reason: str = "") -> None:
    print(f"RDCT-CASE {case} SKIP {reason}".rstrip())
