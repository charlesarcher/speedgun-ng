#!/usr/bin/env python3
"""Refuse a prose fixture set that covers one direction only.

Reads <root>/test/prose-gate-fixture/fixture_rules.yaml and requires the
XI.1 to XI.6 families, the silent document, and the violations document: the
fixtures must hold a passing sample and a failing sample, or the harness
cannot show both directions. Exit 0 clean, 1 with a finding, 2 on a usage
error.
"""

from __future__ import annotations

import sys
from pathlib import Path

FAMILIES = ("XI.1", "XI.2", "XI.3", "XI.4", "XI.5", "XI.6")
SAMPLES = ("silent.md", "violations.md")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: prose_fixture_gate.py <root>", file=sys.stderr)
        return 2
    base = Path(args[0]) / "test" / "prose-gate-fixture"
    rules = base / "fixture_rules.yaml"
    if not rules.is_file():
        print(f"prose_fixture_gate: {rules} is missing", file=sys.stderr)
        return 2
    text = rules.read_text(encoding="utf-8", errors="ignore")
    missing = [family for family in FAMILIES if family not in text]
    if missing:
        print("the fixture rules omit prose families: " + ", ".join(missing))
        return 1
    absent = [name for name in SAMPLES if not (base / "prose" / name).is_file()]
    if absent:
        print("the prose fixtures omit samples: " + ", ".join(absent))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
