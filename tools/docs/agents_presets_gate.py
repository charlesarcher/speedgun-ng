#!/usr/bin/env python3
"""Check the agent instructions name Linux presets only.

Reads <root>/AGENTS.md. The CI line names ci-ubuntu and ci-rocky and no
unsupported platform preset. Exit 0 clean, 1 with a finding, 2 on a usage
error.
"""

from __future__ import annotations

import sys
from pathlib import Path

REQUIRED = ("ci-ubuntu", "ci-rocky")
FORBIDDEN = ("ci-macos", "ci-windows", "ci-darwin")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: agents_presets_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / "AGENTS.md"
    if not path.is_file():
        print(f"agents_presets_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = [name for name in REQUIRED if name not in text]
    hits += [name for name in FORBIDDEN if name in text]
    if hits:
        print("the agent instructions break the preset rule: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
