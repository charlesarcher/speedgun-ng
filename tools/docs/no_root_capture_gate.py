#!/usr/bin/env python3
"""Refuse host-record capture files at one root.

Reads one directory and exits 1 when a host-record schema, standard output,
or standard error capture file sits at its top level. Exit 2 on a usage
error. The foundation_docs cleanup case runs this gate on the repository and
on a planted bad fixture.
"""

from __future__ import annotations

import sys
from pathlib import Path

CAPTURES = (
    "harness_host_record_schema.json",
    "harness_host_record_stdout.txt",
    "harness_host_record_stderr.txt",
)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: no_root_capture_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print(f"no_root_capture_gate: {root} is not a directory", file=sys.stderr)
        return 2
    hits = [name for name in CAPTURES if (root / name).exists()]
    if hits:
        print("host-record capture file at the root: " + ", ".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
