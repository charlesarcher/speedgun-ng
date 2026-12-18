"""Validate RDCT use-case records."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

REQUIRED = ["id", "name", "scope", "level", "status", "provenance", "actors", "preconditions", "trigger", "main_flow", "extensions", "postconditions", "relationships"]
REL_KEYS = ["derives_from", "derived_by", "includes", "extends", "extended_by", "satisfies_requirements"]


def errors() -> list[str]:
    out: list[str] = []
    recs = c.all_requirements()
    req_ids = {r["id"] for r in recs if r.get("id")}
    for rec in c.all_usecases():
        uid = rec.get("id", "<missing>")
        for key in REQUIRED:
            if key not in rec:
                out.append(f"UC-SCHEMA {uid}: missing field {key}")
        if not c.UC_RE.match(uid):
            out.append(f"UC-ID {uid}: invalid id")
        actors = rec.get("actors") or {}
        if not actors.get("primary"):
            out.append(f"UC-ACTOR {uid}: primary actor missing")
        flow = rec.get("main_flow") or []
        if not flow:
            out.append(f"UC-FLOW {uid}: main_flow is empty")
        for step in flow:
            if not isinstance(step, dict) or not {"step", "actor", "action"} <= set(step):
                out.append(f"UC-FLOW {uid}: step missing step/actor/action")
        post = rec.get("postconditions") or {}
        if "success" not in post or "failure" not in post:
            out.append(f"UC-POST {uid}: postconditions needs success and failure")
        rel = rec.get("relationships") or {}
        for key in REL_KEYS:
            if key not in rel:
                out.append(f"UC-REL {uid}: relationships missing {key}")
        for rid in rel.get("satisfies_requirements", []) or []:
            if rid not in req_ids:
                out.append(f"UC-REQ {uid}: satisfies_requirements id {rid} does not exist")
        text = " ".join([rec.get("trigger", "")] + [str(s.get("action", "")) for s in flow] + [str(x) for x in (rec.get("postconditions") or {}).get("success", [])])
        for phrase in ("Use the feature.", "The feature works.", "The feature fails.", "A developer uses the feature."):
            if phrase in text:
                out.append(f"UC-FILLER {uid}: filler phrase {phrase}")
    import re as _re
    spec_ref = _re.compile(r"specs/\d{3}-|specs/055|\bFR-\d+|\bSC-\d+|\bspec \d{3}\b", _re.I)
    def walk(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for item in value.values():
                yield from walk(item)
        elif isinstance(value, list):
            for item in value:
                yield from walk(item)
    for rec in c.all_usecases():
        for text in walk(rec):
            if spec_ref.search(text):
                out.append(f"REQ-SPECREF {rec.get('id', '<missing>')}: use-case field names a spec or legacy id")
                break
    by_id = {u.get("id"): u for u in c.all_usecases()}
    for rec in recs:
        rid = rec.get("id", "<missing>")
        listed = (rec.get("relationships") or {}).get("usecases", []) or []
        for uid in listed:
            use_case = by_id.get(uid)
            if use_case is None:
                out.append(f"UC-LINK {rid}: use case {uid} does not resolve")
                continue
            back = (use_case.get("relationships") or {}).get("satisfies_requirements", []) or []
            if rid not in back:
                out.append(f"UC-LINK {rid}: use case {uid} does not point back")
    usecase_root = c.REQUIREMENTS / "usecases"
    why_lines = 0
    path_lines = 0
    for path in usecase_root.rglob("*.yaml"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if "Why this priority" in line:
                why_lines += 1
            if "path reports an error" in line:
                path_lines += 1
    if path_lines:
        out.append(f"UC-FILLER {path_lines}: 'path reports an error' failure lines remain")
    if why_lines:
        out.append(f"UC-FILLER {why_lines}: 'Why this priority' filler lines remain")
    return out


MAP = c.ROOT / "specs" / "055-rdct-upgrade" / "use-case-map.yaml"


def _expected_keys() -> set[tuple[str, str]]:
    import re
    keys: set[tuple[str, str]] = set()
    for path in sorted((c.ROOT / "specs").glob("*/spec.md")):
        if path.parent.name.startswith(("055", "056")):
            continue
        current = None
        has_header = False
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^###\s+User Story\s+(\d+)", line)
            if match or re.match(r"^###\s", line) or re.match(r"^##\s", line):
                if current is not None:
                    keys.add((path.relative_to(c.ROOT).as_posix(), current))
                    if has_header:
                        keys.add((path.relative_to(c.ROOT).as_posix(), current + "/AC"))
                current = f"US{match.group(1)}" if match else None
                has_header = False
                continue
            if current and re.match(r"^\*\*Acceptance Scenarios\*\*", line):
                has_header = True
        if current is not None:
            keys.add((path.relative_to(c.ROOT).as_posix(), current))
            if has_header:
                keys.add((path.relative_to(c.ROOT).as_posix(), current + "/AC"))
    return keys


def map_errors(path: Path | None = None) -> list[str]:
    import yaml
    source = path or MAP
    data = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
    rows = [row for row in (data.get("map") or []) if isinstance(row, dict)]
    uc_ids = {u["id"]: u for u in c.all_usecases()}
    req_ids = {r["id"] for r in c.all_requirements() if r.get("id")}
    out: list[str] = []
    stories = [row for row in rows if row.get("kind") == "user_story"]
    headers = [row for row in rows if row.get("kind") == "acceptance_header"]
    if path is None:
        if len(stories) != 269:
            out.append(f"UC-MAP-COUNT user story rows: {len(stories)}, expected 269")
        if len(headers) != 266:
            out.append(f"UC-MAP-COUNT acceptance header rows: {len(headers)}, expected 266")
        expected = _expected_keys()
        actual = {(str(row.get("source_document")), str(row.get("source_id"))) for row in rows}
        for document, source_id in sorted(expected - actual):
            out.append(f"UC-MAP-MISSING {document}::{source_id}")
    for row in rows:
        key = f"{row.get('source_document')}::{row.get('source_id')}"
        stable = row.get("stable_id")
        if stable not in uc_ids:
            out.append(f"UC-MAP-ID {key}: {stable} is not a use case")
            continue
        if uc_ids[stable].get("provenance") != "reverse-derived":
            out.append(f"UC-MAP-PROVENANCE {key}: {stable} carries no reverse-derived provenance")
        link = row.get("requirement_link")
        if not link:
            out.append(f"UC-MAP-LINK {key}: no requirement link")
        elif link not in req_ids:
            out.append(f"UC-MAP-LINK {key}: {link} is not a requirement")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--map-check", action="store_true")
    parser.add_argument("--map", default=None)
    args = parser.parse_args(argv)
    found = map_errors(Path(args.map) if args.map else None) if args.map_check else errors()
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
