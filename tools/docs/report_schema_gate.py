#!/usr/bin/env python3
"""Refuse a report schema that does not name its schema version.

Reads <root>/docs/schema/report-v1.json and requires a JSON object whose
properties carry schemaVersion: the written report and the schema share that
key, so a schema without it cannot decide the document. Exit 0 clean, 1 with
a finding, 2 on a usage error.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: report_schema_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / "docs" / "schema" / "report-v1.json"
    if not path.is_file():
        print(f"report_schema_gate: {path} is missing", file=sys.stderr)
        return 2
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"report_schema_gate: {path} is not valid JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(data, dict) or "schemaVersion" not in (data.get("properties") or {}):
        print(f"{path} has no schemaVersion property")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
