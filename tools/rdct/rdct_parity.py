#!/usr/bin/env python3
"""Report the legacy source FR resolution register."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

REGISTER = c.ROOT / "specs" / "055-rdct-upgrade" / "record-resolutions.yaml"
FIELDS = ("source_document", "source_original_id", "resolution_type", "rationale")


def load(path: Path | None = None) -> list[dict]:
    import yaml
    data = yaml.safe_load((path or REGISTER).read_text(encoding="utf-8")) or {}
    rows = data.get("resolutions") if isinstance(data, dict) else data
    return [row for row in rows or [] if isinstance(row, dict)]


def findings(path: Path | None = None, root: Path | None = None) -> list[str]:
    rows = load(path)
    store = {str(rec.get("id")) for rec in c.all_requirements()} if root is None else {
        str(rec.get("id")) for rec in c.all_requirements()}
    out: list[str] = []
    seen = set()
    for row in rows:
        rid = f"{row.get('source_document')}::{row.get('source_original_id')}"
        for field in FIELDS:
            if not str(row.get(field) or "").strip():
                out.append(f"PARITY-FIELD {rid}: {field} is absent")
        key = (str(row.get("source_document")), str(row.get("source_original_id")))
        if key in seen:
            out.append(f"PARITY-DUPLICATE {rid}: the register holds the row twice")
        seen.add(key)
        kind = str(row.get("resolution_type") or "")
        if kind == "record":
            if not row.get("new_id"):
                out.append(f"PARITY-NEW-ID {rid}: a record resolution names no new_id")
            elif str(row.get("new_id")) not in store:
                out.append(f"PARITY-UNKNOWN {rid}: {row.get('new_id')} is not in the store")
        elif kind == "exclusion":
            if not row.get("rationale"):
                out.append(f"PARITY-EXCLUSION {rid}: an exclusion names no rationale")
        else:
            out.append(f"PARITY-TYPE {rid}: resolution_type {kind!r} is not record or exclusion")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--path", default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    path = Path(args.path) if args.path else REGISTER
    rows = load(path)
    found = findings(path)
    if args.format == "json":
        print(json.dumps({"count": len(rows), "findings": found}, indent=2))
    else:
        for line in found:
            print(line)
        print(f"parity: {len(rows)} source FR IDs, {len(found)} findings")
    if args.check:
        return 0 if not found else 1
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
