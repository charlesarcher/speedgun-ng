#!/usr/bin/env python3
"""Check the requirement schema is a valid 2020-12 JSON Schema with requirements.

Reads <root>/datamodel/schemas/requirement.schema.json. Exit 0 clean, 1 with a
finding, 2 on a usage error.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: schema_requirement_records_gate.py <root>", file=sys.stderr)
        return 2
    path = Path(args[0]) / "datamodel" / "schemas" / "requirement.schema.json"
    if not path.is_file():
        print(f"schema_requirement_records_gate: {path} is missing", file=sys.stderr)
        return 2
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"the requirement schema is not valid JSON: {exc}")
        return 1
    from jsonschema.validators import Draft202012Validator
    try:
        Draft202012Validator.check_schema(schema)
    except Exception as exc:
        print(f"the requirement schema is not a valid 2020-12 JSON Schema: {exc}")
        return 1
    if not isinstance(schema, dict) or not isinstance(schema.get("properties"), dict) or "requirements" not in schema["properties"]:
        print("the requirement schema lacks the requirements property")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
