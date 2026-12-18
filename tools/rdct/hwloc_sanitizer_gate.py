#!/usr/bin/env python3
"""Check recorded hwloc vendor configure commands exclude sanitizer flags.

Reads <root>/build/**/hwloc_vendor-prefix-*/tmp/*-cfgcmd.txt. At least one
command must stand and none may carry -fsanitize. Exit 0 clean, 1 with a
finding, 2 on a usage error.
"""
from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: hwloc_sanitizer_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    commands = sorted(path for path in
                      (root / "build").glob("**/hwloc_vendor-prefix-*/tmp/*-cfgcmd.txt")
                      if "rdct-scratch" not in path.relative_to(root).parts)
    if not commands:
        print("no recorded hwloc vendor configure command stands under build")
        return 1
    hits = [path for path in commands
            if "-fsanitize" in path.read_text(encoding="utf-8", errors="ignore")]
    if hits:
        for path in hits:
            print(f"instrumented hwloc configure command: {path.relative_to(root)} carries -fsanitize")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
