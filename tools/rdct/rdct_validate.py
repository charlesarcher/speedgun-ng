"""Validate RDCT requirement records."""
from __future__ import annotations

import argparse
import json
import re
import sys

try:
    import jsonschema
except ImportError as exc:  # the uv environment provides it
    raise SystemExit(f"jsonschema is required: {exc}")
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

ALLOWED = {
    "id", "tier", "area", "component", "type", "ears_pattern", "statement",
    "verification", "relationships", "ears", "_file", "document",
}
REQUIRED = {"id", "tier", "area", "component", "type", "ears_pattern", "statement", "verification"}
CORRUPT = re.compile(
    r"\b(?:the requirement record|the requirement and the requirement|"
    r"this feature|the feature|the the)\b",
    re.I,
)

def json_schema_errors() -> list[str]:
    """Apply the five JSON Schemas to the files they describe."""
    out: list[str] = []
    schemas = c.ROOT / "datamodel" / "schemas"

    def check(schema_name: str, path, label: str, key: str) -> None:
        schema = json.loads((schemas / schema_name).read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        data = c.load_yaml(path)
        if not isinstance(data, dict):
            out.append(f"REQ-SCHEMA {label}: {path.relative_to(c.ROOT).as_posix()} is not an object")
            return
        for err in validator.iter_errors(data):
            where = path.relative_to(c.ROOT).as_posix()
            out.append(f"REQ-SCHEMA {label}: {where}: {err.message}")

    for path in c.REQUIREMENTS.rglob("*.yaml"):
        data = c.load_yaml(path)
        if isinstance(data, dict) and "requirements" in data and "metadata" in data:
            check("requirement.schema.json", path, "requirement", "requirements")
    for path in (c.REQUIREMENTS / "usecases").rglob("*.yaml"):
        check("usecase.schema.json", path, "usecase", "usecases")
    check("test-inventory.schema.json", c.REQUIREMENTS / "test_inventory.yaml", "test-inventory", "tests")
    for path in c.VIEWS.rglob("*.yaml"):
        check("design-view.schema.json", path, "design-view", "views")
    for path in c.RATIONALE.rglob("*.yaml"):
        check("design-rationale.schema.json", path, "design-rationale", "rationale")
    return out



def errors(prefix: str = "") -> list[str]:
    out: list[str] = []
    records = c.all_requirements()
    if prefix == "REQ-SCHEMA":
        return json_schema_errors()
    if prefix == "REQ-ID":
        seen = set()
        for rec in records:
            rid = rec.get("id", "<missing>")
            if rid != "<missing>" and rid in seen:
                out.append(f"REQ-ID-DUPLICATE {rid}: id appears more than once")
            seen.add(rid)
            if rid != "<missing>" and not c.ID_RE.match(rid):
                out.append(f"REQ-ID {rid}: invalid id")
        return out
    if prefix == "REQ-EARS":
        for rec in records:
            rid = rec.get("id", "<missing>")
            statement = rec.get("statement", "")
            detected = c.detect_ears(statement)
            declared = rec.get("ears_pattern")
            if detected is None:
                out.append(f"REQ-EARS {rid}: statement does not match an EARS template")
            elif declared != detected:
                out.append(f"REQ-EARS {rid}: declared {declared} but detected {detected}")
        return out
    out.extend(json_schema_errors())
    test_entries = {t["id"]: t for t in c.all_tests()}
    tests = set(test_entries)
    seen_ids = set()
    for rec in records:
        rid = rec.get("id", "<missing>")
        if rid != "<missing>" and rid in seen_ids:
            out.append(f"REQ-ID-DUPLICATE {rid}: id appears more than once")
        seen_ids.add(rid)
        for key in sorted(REQUIRED - set(rec)):
            out.append(f"REQ-SCHEMA {rid}: missing field {key}")
        for key in sorted(set(rec) - ALLOWED):
            out.append(f"REQ-UNKNOWN {rid}: unknown field {key}")
        if rid != "<missing>" and not c.ID_RE.match(rid):
            out.append(f"REQ-ID {rid}: invalid id")
        statement = rec.get("statement", "")
        if CORRUPT.search(statement) or "`the requirement`" in statement:
            out.append(f"REQ-CORRUPT {rid}: statement carries a corrupted phrase")
        detected = c.detect_ears(statement)
        declared = rec.get("ears_pattern")
        if detected is None:
            out.append(f"REQ-EARS {rid}: statement does not match an EARS template")
        elif declared != detected:
            out.append(f"REQ-EARS {rid}: declared {declared} but detected {detected}")
        if statement.lower().count(" shall ") != 1:
            out.append(f"REQ-SHALL {rid}: statement must contain exactly one shall")
        if re.search(r"shall\s+(the|a|an|this|these|it|they|there|of|in|for|and|with|is|are|was|were)\b", statement, re.I):
            out.append(f"REQ-CLAUSE {rid}: obligation has no verb after shall")
        if c.word_count(statement) > 60:
            out.append(f"REQ-WORDS {rid}: statement exceeds 60 words")
        for word in c.contains_ambiguous(statement):
            out.append(f"REQ-WORD {rid}: forbidden word {word}")
        import json as _legacy_json
        if "legacy" in _legacy_json.dumps(rec, default=str).lower():
            out.append(f"REQ-LEGACY {rid}: record field names legacy")
        if re.search(r"\b(state the requirement(?=[.,;]|$)|be correct|work correctly|function as expected)\b", statement, re.I):
            out.append(f"REQ-FILLER {rid}: statement names no observable behavior")
        verification = rec.get("verification") or {}
        method = verification.get("method")
        if method not in {"test", "simulation", "rtl_sim", "script_gate"}:
            artifact = verification.get("artifact")
            source_doc = (rec.get("source") or {}).get("document")
            path = artifact or source_doc
            if not path or not (c.ROOT / path).exists():
                out.append(f"REQ-ARTIFACT {rid}: non-test method {method} names no existing artifact")
            if artifact and artifact == source_doc:
                out.append(f"REQ-ARTIFACT {rid}: artifact equals source.document")
        else:
            verified = (rec.get("relationships") or {}).get("verified_by") or []
            if not verified:
                out.append(f"REQ-VERIFIER {rid}: method {method} requires verified_by")
            for tid in verified:
                if tid.startswith("case:"):
                    rest = tid[len("case:"):]
                    if "::" not in rest:
                        out.append(f"REQ-TEST {rid}: case verifier {tid} has no ctest name")
                        continue
                    ctest_name, case_name = rest.split("::", 1)
                    entry = test_entries.get(ctest_name)
                    if entry is None:
                        out.append(f"REQ-TEST {rid}: ctest {ctest_name} is not in the inventory")
                    elif case_name not in (entry.get("cases") or []):
                        out.append(f"REQ-TEST {rid}: case {case_name} is not listed for {ctest_name}")
                elif tid.startswith("test:"):
                    name = tid[len("test:"):]
                    if name not in tests:
                        out.append(f"REQ-TEST {rid}: test {tid} is not in the inventory")
    import json as _json
    spec_ref = re.compile(r"specs/|\bFR-\d+|\bSC-\d+", re.I)
    def walk(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for item in value.values():
                yield from walk(item)
        elif isinstance(value, list):
            for item in value:
                yield from walk(item)
    for path, data in c.iter_yaml(c.REQUIREMENTS):
        for text in walk(data):
            if spec_ref.search(text):
                out.append(f"REQ-SPECREF {path.relative_to(c.ROOT).as_posix()}: field names a spec or legacy id")
                break
    store_ids = {r.get("id") for r in records}
    id_re = re.compile(r"SG-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}(?:\.\d+)?")
    for base in (c.RATIONALE, c.VIEWS):
        for path, data in c.iter_yaml(base):
            for text in walk(data):
                for found in id_re.findall(text):
                    if found not in store_ids:
                        out.append(f"REQ-DANGLING {path.relative_to(c.ROOT).as_posix()}: id {found} does not exist")
                        break
    for rec in records:
        rid = rec.get("id", "<missing>")
        if not (rec.get("relationships") or {}).get("verified_by"):
            out.append(f"REQ-COVERAGE {rid}: no verifier")
    for rec in records:
        rid = rec.get("id", "<missing>")
        verifiers = (rec.get("relationships") or {}).get("verified_by", []) or []
        for verifier in verifiers:
            if not str(verifier).startswith("case:"):
                out.append(f"REQ-PROOF-KIND {rid}: verifier {verifier} is not a case: verifier")
    counts = {}
    for rec in records:
        crit = (rec.get("verification") or {}).get("criteria", "")
        counts[crit] = counts.get(crit, 0) + 1
    for rec in records:
        rid = rec.get("id", "<missing>")
        crit = (rec.get("verification") or {}).get("criteria", "")
        if not crit:
            out.append(f"REQ-FILLER {rid}: empty verification criteria")
        elif counts.get(crit, 0) > 1:
            out.append(f"REQ-FILLER {rid}: verification criteria shared by {counts[crit]} records")
        for phrase in ("as present", "generic", "placeholder", "tbd"):
            if phrase in crit.lower():
                out.append(f"REQ-FILLER {rid}: placeholder phrase {phrase}")
    criteria = {r.get("id"): (r.get("verification") or {}).get("criteria", "") for r in records}
    self_id = sum(1 for rid, crit in criteria.items() if rid and rid in crit)
    cited = sum(1 for crit in criteria.values() if "cited source file" in crit)
    if self_id:
        out.append(f"REQ-CRITERIA-SELF: {self_id} criteria embed their own id")
    if cited:
        out.append(f"REQ-CRITERIA-TEMPLATE: {cited} criteria use the cited-source template")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    found = errors()
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
