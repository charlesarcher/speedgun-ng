#!/usr/bin/env python3
"""Check the constitution states the on-ramp for a future port.

Reads <root>/.specify/memory/constitution.md. The on-ramp sentence and each
preset it restores are present. Exit 0 clean, 1 with a finding, 2 on a usage
error.
"""

from __future__ import annotations

import sys
from pathlib import Path

SENTENCE = "The on-ramp for a future port"
PRESETS = ("flags-appleclang", "flags-msvc", "ci-darwin", "ci-win64", "ci-macos", "ci-windows")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: port_onramp_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / ".specify" / "memory" / "constitution.md"
    if not path.is_file():
        print(f"port_onramp_gate: {path} is missing", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = [] if SENTENCE in text else [SENTENCE]
    hits += [preset for preset in PRESETS if preset not in text]
    if hits:
        print("the port on-ramp is incomplete: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
