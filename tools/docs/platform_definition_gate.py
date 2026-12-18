#!/usr/bin/env python3
"""Check the constitution states the supported platform definition.

Reads <root>/.specify/memory/constitution.md. The Additional Constraints
section before Governance names Linux on GCC and Clang as the supported
platform and names macOS and Windows unsupported. Exit 0 clean, 1 with a
finding, 2 on a usage error.
"""

from __future__ import annotations

import sys
from pathlib import Path


def _section(text: str, start: str, end: str) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i + len(start))
    return text[i:j if j >= 0 else len(text)]


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: platform_definition_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / ".specify" / "memory" / "constitution.md"
    if not path.is_file():
        print(f"platform_definition_gate: {path} is missing", file=sys.stderr)
        return 2
    section = _section(path.read_text(encoding="utf-8", errors="ignore"),
                       "## Additional Constraints", "## Governance")
    hits = []
    if "Linux on GCC and Clang" not in section:
        hits.append("Linux toolchains")
    if "is the supported platform" not in section:
        hits.append("supported-platform sentence")
    if "macOS and Windows" not in section or "unsupported" not in section:
        hits.append("unsupported pair")
    if hits:
        print("the constitution platform definition is incomplete: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
