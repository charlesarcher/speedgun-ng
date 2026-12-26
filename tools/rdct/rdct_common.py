"""Shared constants and loaders for the RDCT tools."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import jsonschema
    import yaml
except ImportError:
    print("run uv sync", file=sys.stderr)
    raise SystemExit(2)
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATAMODEL = ROOT / "datamodel"
REQUIREMENTS = DATAMODEL / "requirements"
VIEWS = DATAMODEL / "views"
RATIONALE = DATAMODEL / "design_rationale"
SCHEMAS = DATAMODEL / "schemas"
BUILD_DB = Path(os.environ.get("RDCT_BUILD_DIR", str(ROOT / "build"))) / "generated" / "rdct" / "rdct.db"

ID_RE = re.compile(r"^SG-([A-Z0-9]+-)?[A-Z0-9]+-\d{3}(\.\d+)?$")
AMD_RE = re.compile(r"^AMD-SG-[A-Z0-9]+-([A-Z]+-)?[A-Z]+-\d{3}-\d{3}$")
UC_RE = re.compile(r"^SG-[A-Z]+-[A-Z]+-UC-\d{3}$")
UC_CITE_RE = re.compile(r"\bSG-[A-Z]+-[A-Z]+-UC-\d{3}\b")

LANE_STEPS = {
    "push": ("push", "force-with-lease", "ls-remote"),
    "rebase": ("rebase",),
    "squash": ("squash",),
    "pr_text": ("pull request", "pull-request", "description", "body", "comment"),
    "approval": ("approval", "approve", "review"),
    "one_time_head": ("head", "sha", "commit"),
    "host_acceptance": ("acceptance", "host"),
}

EARS_PATTERNS = {
    "ubiquitous": re.compile(r"^The\s+.+\s+shall\s+.+\.$"),
    "event_driven": re.compile(r"^When\s+.+,\s+the\s+.+\s+shall\s+.+\.$"),
    "unwanted_behavior": re.compile(r"^If\s+.+,\s+then\s+the\s+.+\s+shall\s+.+\.$"),
    "state_driven": re.compile(r"^While\s+.+,\s+the\s+.+\s+shall\s+.+\.$"),
    "optional_feature": re.compile(r"^Where\s+.+,\s+the\s+.+\s+shall\s+.+\.$"),
    "complex": re.compile(r"^While\s+.+,\s+when\s+.+,\s+the\s+.+\s+shall\s+.+\.$"),
}
AMBIGUOUS_WORDS = [
    "should", "may", "might", "could", "would", "can", "possibly", "probably",
    "approximately", "roughly", "about", "around", "nearly", "almost",
    "adequate", "sufficient", "reasonable", "appropriate", "as needed",
    "as required", "as appropriate", "etc", "and/or", "tbd", "to be determined", "legacy",
]
AREA_BY_SPEC = {
    "001": "FND", "002": "FND", "010": "FND", "014": "FND",
    "003": "VND", "004": "VND", "005": "VND", "006": "VND", "009": "VND",
    "007": "CNT", "008": "CNT", "011": "CNT", "012": "CNT", "013": "CNT", "022": "CNT", "041": "CNT",
    "015": "HARN", "016": "HARN", "017": "HARN", "019": "HARN", "020": "HARN",
    "021": "HARN", "023": "HARN", "024": "HARN", "025": "HARN", "026": "HARN",
    "027": "HARN", "028": "HARN", "033": "HARN", "034": "HARN", "037": "HARN",
    "038": "HARN", "039": "HARN", "040": "HARN", "042": "HARN", "043": "HARN",
    "044": "HARN", "045": "HARN", "047": "HARN", "048": "HARN", "049": "HARN",
    "050": "HARN", "051": "HARN", "052": "HARN", "054": "HARN",
    "018": "DOC", "053": "DOC",
    "029": "HUNT", "030": "HUNT", "031": "HUNT", "032": "HUNT", "035": "HUNT", "036": "HUNT", "046": "HUNT",
}


def spec_number(name: str) -> str:
    m = re.match(r"^(\d{3})-", name)
    return m.group(1) if m else "000"


def area_for_spec(name: str) -> str:
    return AREA_BY_SPEC.get(spec_number(name), "HARN")


_YAML_CACHE: dict[tuple[str, int, int], Any] = {}


def load_yaml(path: Path) -> Any:
    import yaml
    path = Path(path)
    stat = path.stat()
    key = (str(path.resolve()), stat.st_mtime_ns, stat.st_size)
    if key in _YAML_CACHE:
        return _YAML_CACHE[key]
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    with path.open(encoding="utf-8") as handle:
        data = yaml.load(handle, Loader=loader)
    _YAML_CACHE[key] = data
    return data


class NoAliasDumper:
    pass


def dump_yaml(path: Path, data: Any) -> None:
    import yaml
    class Dumper(yaml.SafeDumper):
        def ignore_aliases(self, value):
            return True
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        yaml.dump(data, handle, Dumper=Dumper, sort_keys=False, allow_unicode=True)


def iter_yaml(directory: Path):
    if not directory.exists():
        return
    for path in sorted(directory.rglob("*.yaml")):
        try:
            yield path, load_yaml(path)
        except FileNotFoundError:
            continue


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def source_hash() -> str:
    parts = []
    extra = [ROOT / "CMakeLists.txt", ROOT / "test/CMakeLists.txt",
             ROOT / "example/CMakeLists.txt", ROOT / "cmake/rdct.cmake"]
    extra += sorted((ROOT / "tools" / "rdct").glob("*.py"))
    inventory = REQUIREMENTS / "test_inventory.yaml"
    if inventory.exists():
        data = load_yaml(inventory) or {}
        for entry in data.get("tests") or []:
            if isinstance(entry, dict):
                extra += [ROOT / rel for rel in entry.get("sources") or []]
    for base in (REQUIREMENTS, VIEWS, RATIONALE):
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file() and path.suffix in {".yaml", ".yml", ".json", ".puml"}:
                parts.append(path.relative_to(ROOT).as_posix())
                parts.append(sha256_text(path.read_text(encoding="utf-8")))
    for path in extra:
        if path.is_file():
            rel = path.resolve().relative_to(ROOT).as_posix()
            parts.append(rel)
            parts.append(sha256_text(path.read_text(encoding="utf-8", errors="ignore")))
    return sha256_text("\n".join(sorted(set(parts))))


def detect_ears(statement: str) -> str | None:
    for name, pattern in EARS_PATTERNS.items():
        if pattern.match(statement):
            return name
    return None


def word_count(statement: str) -> int:
    return len(statement.split())


def contains_ambiguous(statement: str) -> list[str]:
    found = []
    for word in AMBIGUOUS_WORDS:
        if re.search(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", statement, re.I):
            found.append(word)
    return found


_REQUIREMENT_CACHE: tuple[tuple, list[dict[str, Any]]] | None = None
_USECASE_CACHE: tuple[tuple, list[dict[str, Any]]] | None = None


def _yaml_signature(base: Path, pattern: str = "*.yaml") -> tuple:
    if not base.exists():
        return ()
    parts = []
    for path in sorted(base.rglob(pattern)):
        try:
            stat = path.stat()
        except OSError:
            continue
        parts.append((str(path), stat.st_mtime_ns, stat.st_size))
    return tuple(parts)


def all_requirements() -> list[dict[str, Any]]:
    global _REQUIREMENT_CACHE
    signature = (str(REQUIREMENTS), _yaml_signature(REQUIREMENTS))
    if _REQUIREMENT_CACHE is not None and _REQUIREMENT_CACHE[0] == signature:
        return _REQUIREMENT_CACHE[1]
    records = []
    for path, data in iter_yaml(REQUIREMENTS):
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("requirements", []) or []:
            if not isinstance(rec, dict):
                continue
            rec = dict(rec)
            rec["_file"] = path.relative_to(ROOT).as_posix()
            records.append(rec)
    _REQUIREMENT_CACHE = (signature, records)
    return records


def all_usecases() -> list[dict[str, Any]]:
    global _USECASE_CACHE
    signature = (str(REQUIREMENTS), _yaml_signature(REQUIREMENTS))
    if _USECASE_CACHE is not None and _USECASE_CACHE[0] == signature:
        return _USECASE_CACHE[1]
    records = []
    for path, data in iter_yaml(REQUIREMENTS):
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("usecases", []) or []:
            if not isinstance(rec, dict):
                continue
            rec = dict(rec)
            rec["_file"] = path.relative_to(ROOT).as_posix()
            records.append(rec)
    _USECASE_CACHE = (signature, records)
    return records


_TEST_CACHE: list[dict[str, Any]] | None = None


def all_tests() -> list[dict[str, Any]]:
    global _TEST_CACHE
    if _TEST_CACHE is not None:
        return _TEST_CACHE
    path = REQUIREMENTS / "test_inventory.yaml"
    data = (load_yaml(path) or {}) if path.exists() else {}
    tests = list(data.get("tests", []) or [])
    seen = {t["id"] for t in tests if t.get("id")}
    pattern = re.compile(r"add_test\(\s*NAME\s+([A-Za-z0-9_.:-]+)", re.I)
    for cmake in (ROOT / "test" / "CMakeLists.txt", ROOT / "example" / "CMakeLists.txt", ROOT / "cmake" / "rdct.cmake"):
        if not cmake.exists():
            continue
        for name in pattern.findall(cmake.read_text(encoding="utf-8", errors="replace")):
            if name not in seen:
                seen.add(name)
                tests.append({"id": name, "kind": "ctest", "path": cmake.relative_to(ROOT).as_posix(), "status": "registered", "requirements": []})
    build = Path(os.environ.get("RDCT_BUILD_DIR", str(ROOT / "build")))
    if (build / "CTestTestfile.cmake").exists():
        try:
            run = subprocess.run(["ctest", "--test-dir", str(build), "-N", "--show-only=json-v1"], capture_output=True, text=True, timeout=5)
            payload = json.loads(run.stdout or "{}")
            for entry in payload.get("tests", []) or []:
                name = entry.get("name")
                if name and name not in seen:
                    seen.add(name)
                    tests.append({"id": name, "kind": "ctest", "path": "build/CTestTestfile.cmake", "status": "registered", "requirements": []})
        except Exception:
            pass
    _TEST_CACHE = tests
    return tests


_VIEW_CACHE: tuple[tuple, list[dict[str, Any]]] | None = None
_RATIONALE_CACHE: tuple[tuple, list[dict[str, Any]]] | None = None


def all_views() -> list[dict[str, Any]]:
    global _VIEW_CACHE
    signature = (str(VIEWS), _yaml_signature(VIEWS, "diagrams.yaml"))
    if _VIEW_CACHE is not None and _VIEW_CACHE[0] == signature:
        return _VIEW_CACHE[1]
    records = []
    for path in sorted(VIEWS.rglob("diagrams.yaml")):
        data = load_yaml(path) or {}
        for view in data.get("views", []) or []:
            view = dict(view)
            view["_file"] = path.relative_to(ROOT).as_posix()
            records.append(view)
    _VIEW_CACHE = (signature, records)
    return records


def all_rationale() -> list[dict[str, Any]]:
    global _RATIONALE_CACHE
    signature = (str(RATIONALE), _yaml_signature(RATIONALE))
    if _RATIONALE_CACHE is not None and _RATIONALE_CACHE[0] == signature:
        return _RATIONALE_CACHE[1]
    records = []
    for path, data in iter_yaml(RATIONALE):
        if not isinstance(data, dict):
            continue
        for rec in data.get("rationale", []) or []:
            rec = dict(rec)
            rec["_file"] = path.relative_to(ROOT).as_posix()
            records.append(rec)
    _RATIONALE_CACHE = (signature, records)
    return records


def amendment_findings(root: Path | None = None) -> list[str]:
    import re
    base = Path(root) if root else ROOT
    recs = []
    for path in sorted((base / "datamodel" / "requirements").rglob("*.yaml")):
        if "amendments" in path.parts:
            continue
        data = load_yaml(path) or {}
        if isinstance(data, dict):
            recs.extend(rec.get("id") for rec in data.get("requirements", []) or [] if rec.get("id"))
    split = [rid for rid in recs if re.search(r"\.\d+$", rid)]
    rows = []
    for path in sorted((base / "datamodel" / "requirements" / "amendments").glob("*.yaml")):
        data = load_yaml(path) or {}
        rows.extend(row for row in data.get("amendments", []) or [] if isinstance(row, dict))
    by_supersedes = {str(row.get("supersedes")): row for row in rows}
    out = []
    for rid in sorted(split):
        parent = rid.rsplit(".", 1)[0]
        row = by_supersedes.get(parent)
        if row is None or row.get("change_type") != "split":
            out.append(f"AMEND-MISSING {rid}: no split amendment for {parent}")
    return out
