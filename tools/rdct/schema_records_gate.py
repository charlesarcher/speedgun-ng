#!/usr/bin/env python3
"""Check one RDCT schema file is a valid 2020-12 JSON Schema with its property.

Usage: schema_records_gate.py <root> <schema-name> <property>
Reads <root>/datamodel/schemas/<schema-name>. Exit 0 clean, 1 with a finding,
2 on a usage error.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3:
        print("usage: schema_records_gate.py <root> <schema-name> <property>", file=sys.stderr)
        return 2
    root = Path(args[0])
    name = args[1]
    key = args[2]
    path = root / "datamodel" / "schemas" / name
    if not path.is_file():
        print(f"schema_records_gate: {path} is missing", file=sys.stderr)
        return 2
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"{name} is not valid JSON: {exc}")
        return 1
    from jsonschema.validators import Draft202012Validator
    try:
        Draft202012Validator.check_schema(schema)
    except Exception as exc:
        print(f"{name} is not a valid 2020-12 JSON Schema: {exc}")
        return 1
    if not isinstance(schema, dict) or not isinstance(schema.get("properties"), dict) or key not in schema["properties"]:
        print(f"the schema lacks the {key} property")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
