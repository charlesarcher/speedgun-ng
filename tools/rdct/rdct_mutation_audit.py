#!/usr/bin/env python3
"""Mutation audit record gate (055 C3).

The audit report must name a final seed, carry the final 50-row sample, and
refuse every row that breaks the mutation rules. Each row names a record in
the store, its current deciding case, a real file:line under the code roots,
a mutation, and the result killed. A second table, marked as extra, holds
vendored and foundation records when the sample holds fewer than ten.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

MIN_ROWS = 50
MIN_SPECIAL = 10
CODE_ROOTS = ("source/", "include/", "tools/", "cmake/")
SPECIAL_AREAS = frozenset({"vendored", "foundation"})
SEED = re.compile(r"\bseeds?\b[^\n]{0,40}?(\d{4,})", re.I)
FILE_LINE = re.compile(r"^(?P<file>[^\s:`]+)(?::(?P<line>\d+)(?:-\d+)?)?$")
EXTRA_TABLE = re.compile(r"\bextra table\b", re.I)
HEADER = ("record", "case", "file", "mutation", "result")


def requirements_dir(root: Path) -> Path:
    return root / "datamodel" / "requirements"


def load_store(root: Path) -> dict[str, dict[str, str]]:
    import yaml
    out: dict[str, dict[str, str]] = {}
    directory = requirements_dir(root)
    if not directory.exists():
        return out
    for path in sorted(directory.rglob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("requirements") or []:
            if isinstance(rec, dict) and rec.get("id"):
                out[rec["id"]] = {
                    "deciding": str((rec.get("verification") or {}).get("deciding") or ""),
                    "area": str(rec.get("area") or ""),
                }
    return out


def cells(line: str) -> list[str]:
    return [part.strip().strip("`") for part in line.strip().strip("|").split("|")]


def is_separator(values: list[str]) -> bool:
    return bool(values) and all(set(value) <= set("-: ") for value in values if value)


def is_header(values: list[str]) -> bool:
    return bool(values) and values[0].lower() == "record"


def tables(text: str) -> list[dict]:
    """Every pipe table under its nearest heading, header and separator gone."""
    out: list[dict] = []
    heading = ""
    current: dict | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            heading = stripped.lstrip("#").strip()
            current = None
            continue
        if not stripped.startswith("|"):
            current = None
            continue
        values = cells(stripped)
        if current is None:
            current = {"heading": heading, "rows": [], "bad": []}
            out.append(current)
            if is_separator(values) or is_header(values):
                continue
        if is_separator(values) or is_header(values):
            continue
        if len(values) < 5:
            current["bad"].append((values, stripped))
            continue
        current["rows"].append(values)
    return out


def errors(md_path: str | Path | None = None, data_root: str | Path | None = None) -> list[str]:
    root = Path(data_root).resolve() if data_root else c.ROOT
    path = Path(md_path) if md_path else root / "specs" / "055-rdct-upgrade" / "mutation-audit.md"
    if not path.exists():
        return [f"MUTATION-FILE-MISSING: {path}"]
    text = path.read_text(encoding="utf-8", errors="replace")
    out: list[str] = []
    final_seed = re.search(r"Final seed:\s*(\d{4,})", text, re.I)
    seed_match = final_seed or SEED.search(text)
    if not seed_match:
        out.append("MUTATION-SEED: the audit names no seed")
    parsed = tables(text)
    if not parsed:
        out.append("MUTATION-EMPTY: the audit holds no table")
    main: list[list[str]] = []
    extra: list[list[str]] = []
    for table in parsed:
        marked = bool(EXTRA_TABLE.search(table["heading"]))
        target = extra if marked else main
        for values, raw in table["bad"]:
            out.append(f"MUTATION-TABLE-ROW: {table['heading']!r} holds {len(values)} cells in {raw!r}")
        target.extend(table["rows"])
    main_special = 0
    store = load_store(root)
    main_ids = {row[0] for row in main}
    every_row = [("main", row) for row in main] + [("extra", row) for row in extra]
    for number, (kind, row) in enumerate(every_row, start=1):
        rid, case, location, mutation, result = row[:5]
        where = f"row {number} ({rid or '?'})"
        area = ""
        if kind == "extra" and rid in main_ids:
            out.append(f"MUTATION-DUPLICATE {where}: the extra table repeats a main-table record")
        if rid not in store:
            out.append(f"MUTATION-UNKNOWN-RECORD {where}: record is not in the store")
        else:
            area = store[rid]["area"]
            if case != store[rid]["deciding"]:
                out.append(f"MUTATION-CASE-MISMATCH {where}: {case} is not the deciding case {store[rid]['deciding']}")
        if area in SPECIAL_AREAS and kind == "main":
            main_special += 1
        match = FILE_LINE.match(location)
        if not location or not match or not match.group("line"):
            out.append(f"MUTATION-FILE-LINE {where}: {location!r} is not file:line")
        elif match.group("file").startswith("test/") or match.group("file").startswith("./test/"):
            out.append(f"MUTATION-TEST-FILE {where}: {match.group('file')} is a test file")
        elif int(match.group("line")) == 1:
            out.append(f"MUTATION-LINE-ONE {where}: line 1 is not a code mutation")
        elif not match.group("file").startswith(CODE_ROOTS):
            out.append(f"MUTATION-LOCATION {where}: {match.group('file')} is outside the code roots")
        elif not (root / match.group("file")).exists():
            out.append(f"MUTATION-FILE-MISSING {where}: {match.group('file')} does not exist")
        elif not 1 <= int(match.group("line")) <= len((root / match.group("file")).read_text(encoding="utf-8", errors="ignore").splitlines()):
            out.append(f"MUTATION-LINE-RANGE {where}: line {match.group('line')} is past the end of {match.group('file')}")
        if not mutation:
            out.append(f"MUTATION-MUTATION {where}: mutation is empty")
        if result.lower() != "killed":
            out.append(f"MUTATION-RESULT {where}: result is {result!r}, not killed")
    if seed_match and root == c.ROOT and path == c.ROOT / "specs" / "055-rdct-upgrade" / "mutation-audit.md":
        import random
        excluded: set[str] = set()
        for scope_file in sorted((root / "specs").glob("*/mutation-audit-exclude.txt")):
            excluded.update(line.strip() for line in scope_file.read_text(encoding="utf-8").splitlines()
                            if line.strip() and not line.lstrip().startswith("#"))
        population = [rid for rid in sorted(store) if rid not in excluded]
        sampled = random.Random(int(seed_match.group(1))).sample(
            population, min(MIN_ROWS, len(population)))
        listed = [row[0] for row in main]
        if sampled != listed:
            out.append("MUTATION-SAMPLE: the table IDs do not equal the final-seed sample")
    if not main and not extra:
        out.append("MUTATION-EMPTY: the audit holds no table rows")
    if len(main) < MIN_ROWS:
        out.append(f"MUTATION-ROWS: {len(main)} rows, need {MIN_ROWS}")
    if root == c.ROOT and path == c.ROOT / "specs" / "055-rdct-upgrade" / "mutation-audit.md":
        total_special = sum(1 for _kind, row in every_row
                            if store.get(row[0], {}).get("area") in SPECIAL_AREAS)
        if total_special < MIN_SPECIAL:
            out.append(f"MUTATION-SPECIAL: {total_special} vendored or foundation rows, need {MIN_SPECIAL}")
        elif main_special < MIN_SPECIAL and not extra:
            out.append("MUTATION-EXTRA-MISSING: the sample holds fewer than ten special rows and no extra table follows")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default=None)
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    found = errors(args.path, args.data_root)
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
        print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
