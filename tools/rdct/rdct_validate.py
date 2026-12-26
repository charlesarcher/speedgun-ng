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
STATE_FIELDS = (
    "status", "state", "lifecycle", "stage", "approval", "approval_state",
    "review", "review_state", "approved", "decision", "draft", "proposed",
    "completion", "completed", "proposal",
)
CORRUPT = re.compile(
    r"\b(?:the requirement record|the requirement and the requirement|"
    r"this feature|the feature|the the)\b",
    re.I,
)

def duplicate_yaml_key_errors() -> list[str]:
    """Report duplicate mapping keys in datamodel YAML.

    YAML merge keys (<<) are skipped because explicit keys overriding a
    merged key are legal merge semantics, not duplicate-key errors.
    """
    import yaml

    class StrictLoader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
        pass

    def construct_mapping(loader, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                continue
            key = loader.construct_object(key_node, deep=True)
            if key in mapping:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"found duplicate key {key!r}",
                    key_node.start_mark,
                )
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    StrictLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping
    )
    out: list[str] = []
    for path in sorted(c.DATAMODEL.rglob("*.yaml")):
        try:
            yaml.load(path.read_text(encoding="utf-8"), Loader=StrictLoader)
        except yaml.constructor.ConstructorError as exc:
            rel = path.relative_to(c.ROOT).as_posix()
            mark = getattr(exc, "problem_mark", None)
            line = f" at line {mark.line + 1}" if mark is not None else ""
            out.append(f"REQ-SCHEMA {rel}: {exc.problem}{line}")
    return out


_SCHEMA_VALIDATORS: dict[str, object] = {}


def _schema_validator(schema_name: str):
    schemas = c.ROOT / "datamodel" / "schemas"
    key = (str(schemas / schema_name), schema_name)
    validator = _SCHEMA_VALIDATORS.get(key)
    if validator is None:
        schema = json.loads((schemas / schema_name).read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        _SCHEMA_VALIDATORS[key] = validator
    return validator


_DUP_CACHE: dict[tuple, list[str]] = {}
_SCHEMA_ERRORS_CACHE: dict[tuple, list[str]] = {}


def _schema_signature() -> tuple:
    parts = []
    bases = (c.REQUIREMENTS, c.VIEWS, c.RATIONALE,
             c.ROOT / "datamodel" / "schemas")
    for base in bases:
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.yaml")):
            try:
                stat = path.stat()
            except OSError:
                continue
            parts.append((str(path), stat.st_mtime_ns, stat.st_size))
    return tuple(parts)


def json_schema_errors() -> list[str]:
    """Apply the JSON Schemas to the files they describe."""
    key = _schema_signature()
    cached = _SCHEMA_ERRORS_CACHE.get(key)
    if cached is not None:
        return list(cached)
    out: list[str] = list(duplicate_yaml_key_errors())

    def check(schema_name: str, path, label: str, key: str) -> None:
        validator = _schema_validator(schema_name)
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
    taxonomy = c.REQUIREMENTS / "taxonomy.yaml"
    if taxonomy.is_file():
        check("taxonomy.schema.json", taxonomy, "taxonomy", "hierarchy")
    for path in c.VIEWS.rglob("*.yaml"):
        check("design-view.schema.json", path, "design-view", "views")
    for path in c.RATIONALE.rglob("*.yaml"):
        check("design-rationale.schema.json", path, "design-rationale", "rationale")
    _SCHEMA_ERRORS_CACHE[key] = list(out)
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
        for key in STATE_FIELDS:
            if key in rec:
                out.append(f"REQ-STATE {rid}: requirement records carry no state field {key}")
        rel = str(rec.get("_file", ""))
        req_prefix = "datamodel/requirements/"
        if rel.startswith(req_prefix):
            parts = rel[len(req_prefix):].split("/")
            if len(parts) >= 2 and parts[0] not in {"amendments", "usecases"}:
                area, category = parts[-2], Path(parts[-1]).stem
                if rec.get("area") != area:
                    out.append(f"REQ-PATH {rid}: area {rec.get('area')} does not match directory {area}")
                if rec.get("component") != category:
                    out.append(f"REQ-PATH {rid}: component {rec.get('component')} does not match file {category}")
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
    for rec in records:
        rid = rec.get("id", "<missing>")
        deciding = (rec.get("verification") or {}).get("deciding")
        suite = (rec.get("relationships") or {}).get("verified_by") or []
        if not suite or not deciding or suite[0] != deciding:
            out.append(f"REQ-SUITE {rid}: verified_by must start with deciding")
        if len(suite) > 3:
            out.append(f"REQ-SUITE {rid}: verified_by exceeds 3 cases")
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
    taxonomy_path = c.REQUIREMENTS / "taxonomy.yaml"
    if not taxonomy_path.is_file():
        out.append("TAXONOMY-MISSING datamodel/requirements/taxonomy.yaml: taxonomy metadata is absent")
    else:
        taxonomy = c.load_yaml(taxonomy_path) or {}
        levels = [
            level.get("name") for level in taxonomy.get("hierarchy") or []
            if isinstance(level, dict)
        ]
        if levels != ["program", "architecture", "block", "microarchitecture"]:
            out.append(
                "TAXONOMY-LEVELS: expected program, architecture, block, "
                f"microarchitecture; got {levels}"
            )
        for level in taxonomy.get("hierarchy") or []:
            if (
                not isinstance(level, dict)
                or not (level.get("brief") or "").strip()
                or not (level.get("detail") or "").strip()
            ):
                name = level.get("name") if isinstance(level, dict) else level
                out.append(f"TAXONOMY-LEVEL {name}: brief and detail are required")
        area_names = {rec.get("area") for rec in records if rec.get("area")}
        areas = taxonomy.get("areas") or {}
        described = set(areas)
        for area in sorted(area_names - described):
            out.append(f"TAXONOMY-AREA {area}: area has no taxonomy description")
        for area in sorted(described - area_names):
            out.append(f"TAXONOMY-AREA {area}: taxonomy describes an area with no records")
        for area, info in areas.items():
            if (
                not isinstance(info, dict)
                or not (info.get("brief") or "").strip()
                or not (info.get("detail") or "").strip()
            ):
                out.append(f"TAXONOMY-AREA {area}: brief and detail are required")
    for path in sorted(c.REQUIREMENTS.rglob("*.yaml")):
        data = c.load_yaml(path) or {}
        if not isinstance(data, dict) or "requirements" not in data:
            continue
        meta = data.get("metadata") or {}
        if not (meta.get("brief") or "").strip() or not (meta.get("detail") or "").strip():
            rel = path.relative_to(c.ROOT).as_posix()
            out.append(f"TAXONOMY-CATEGORY {rel}: metadata brief and detail are required")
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
