#!/usr/bin/env python3
"""Print the closest source requirement text for a record. Read-only."""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c


def candidates() -> list[tuple[str, str, str]]:
    rows = []
    for path in sorted((c.ROOT / "specs").glob("*/spec.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            text = line.strip()
            if not text or text.startswith("#") or len(text.split()) < 4:
                continue
            rows.append((path.relative_to(c.ROOT).as_posix(), text, text))
    return rows


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    args = parser.parse_args(argv)
    target = next((r for r in c.all_requirements() if r.get("id") == args.id), None)
    if target is None:
        print(f"unknown record: {args.id}", file=sys.stderr)
        return 2
    statement = target.get("statement", "")
    scored = []
    for path, text, _ in candidates():
        scored.append((difflib.SequenceMatcher(None, statement, text).ratio(), path, text))
    for score, path, text in sorted(scored, reverse=True)[:3]:
        print(f"{score:.3f} {path}: {text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
