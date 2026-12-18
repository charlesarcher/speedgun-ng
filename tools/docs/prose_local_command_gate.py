#!/usr/bin/env python3
"""Check the local prose lint wrapper and its documented command.

Reads <root>/cmake/prose_lint.cmake and <root>/docs/pages/building.md. The
wrapper exists and invokes tools/prose/prose_gate.py; the building page shows
the local command with the --check all option. Exit 0 clean, 1 with a finding,
2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: prose_local_command_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    findings: list[str] = []
    wrapper = root / "cmake" / "prose_lint.cmake"
    if not wrapper.is_file():
        findings.append("cmake/prose_lint.cmake is missing")
    else:
        text = wrapper.read_text(encoding="utf-8", errors="ignore")
        if "tools/prose/prose_gate.py" not in text:
            findings.append("cmake/prose_lint.cmake does not invoke tools/prose/prose_gate.py")
    page = root / "docs" / "pages" / "building.md"
    if not page.is_file():
        findings.append("docs/pages/building.md is missing")
    else:
        text = page.read_text(encoding="utf-8", errors="ignore")
        if "prose_gate.py --check all" not in text:
            findings.append("docs/pages/building.md shows no prose_gate.py --check all command")
    if findings:
        print("the local prose lint command is incomplete: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
