#!/usr/bin/env python3
"""Validate RDCT design views and rationale (055 B6, C1).

Rejects placeholder diagrams, views with fewer than six nodes, a ' Code: path
that does not exist, two views whose bodies are equal after swapping the area
name, a manifest that names an unknown record, an area whose views miss one of
its records, and a hollow rationale (under 40 words, obligation wording, more
than 25 cited records).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

MIN_NODES = 6
MIN_RATIONALE_WORDS = 40
MAX_RATIONALE_IDS = 25
PLACEHOLDER_LINES = ("[Requirements] --> [Design]", "[Spec] --> [Build] --> [Test]")
PLACEHOLDER_NODES = {"Requirements", "Design", "Code", "Test"}
RECT = re.compile(r'rectangle\s+"([^"]*)"\s*\{(.*?)\}', re.S)
CODE_LINE = re.compile(r"' Code:\s*(\S+)")
DECL = re.compile(
    r"^(?:actor|participant|component|class|interface|usecase|rectangle|node|database|"
    r"boundary|control|entity|collections|package|folder|frame|cloud|storage|queue|"
    r"artifact|card|agent|file|person|circle|hexagon|label)\s+"
    r'(?:"([^"]+)"|([A-Za-z0-9_.@/-]+))',
    re.I,
)
AREA_LAYERS = {
    "counters": {"CNT"},
    "foundation": {"FND", "VND"},
    "harness": {"HARN"},
    "hunter": {"HUNT"},
    "rdct": {"RDCT"},
    "report": {"DOC"},
}
AREA_BY_RECORD = {
    "counters": "counters",
    "harness": "harness",
    "hunter": "hunter",
    "foundation": "foundation",
    "vendored": "foundation",
    "docs": "report",
    "rdct": "rdct",
}


def requirements_dir(root: Path) -> Path:
    return root / "datamodel" / "requirements"


def views_dir(root: Path) -> Path:
    return root / "datamodel" / "views"


def rationale_dir(root: Path) -> Path:
    return root / "datamodel" / "design_rationale"


def load_store(root: Path) -> list[dict]:
    import yaml
    records: list[dict] = []
    directory = requirements_dir(root)
    if not directory.exists():
        return records
    for path in sorted(directory.rglob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict) and "metadata" in data:
            records.extend(rec for rec in data.get("requirements") or [] if isinstance(rec, dict))
    return records


def load_rationale(root: Path) -> list[dict]:
    import yaml
    records: list[dict] = []
    directory = rationale_dir(root)
    if not directory.exists():
        return records
    for path in sorted(directory.rglob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict):
            records.extend(rec for rec in data.get("rationale") or [] if isinstance(rec, dict))
    return records


def layer_of(rec: dict) -> str | None:
    parts = rec.get("id", "").split("-")
    if len(parts) >= 3 and parts[1] in {"PROG", "BLK"}:
        return parts[2]
    return None


def expected_ids(area: str, records: list[dict]) -> set[str]:
    if area == "simulation":
        return {r["id"] for r in records if "simulation_start" in (r.get("statement") or "")}
    out = set()
    for rec in records:
        rid = rec.get("id")
        if not rid:
            continue
        if AREA_BY_RECORD.get(rec.get("area", "")) == area:
            out.add(rid)
        elif layer_of(rec) in AREA_LAYERS.get(area, set()):
            out.add(rid)
        elif area == "harness" and rid == "SG-PROG-PROD-001":
            out.add(rid)
    return out


def node_names(text: str) -> set[str]:
    names: set[str] = set()
    for raw in text.splitlines():
        line = raw.split("'", 1)[0].strip()
        if not line or line.startswith(("@", "!", "title", "header", "footer", "legend", "skinparam", "hide", "show", "scale", "note", "/")):
            continue
        for match in re.finditer(r"\[([^\[\]]+)\]", line):
            name = match.group(1).strip()
            if name and not name.startswith("<"):
                names.add(name)
        match = DECL.match(line)
        if match:
            names.add(match.group(1) or match.group(2))
    return names


def is_placeholder(text: str) -> bool:
    if any(line in text for line in PLACEHOLDER_LINES):
        return True
    for match in RECT.finditer(text):
        body = node_names(match.group(2))
        if body and body <= PLACEHOLDER_NODES:
            return True
    return False


def view_area(path: Path, root: Path) -> str:
    try:
        rel = path.resolve().relative_to((root / "datamodel" / "views").resolve())
    except ValueError:
        return path.parent.name
    return rel.parts[0] if rel.parts else path.parent.name


def view_kind(path: Path, manifest_kind: str | None) -> str:
    if manifest_kind:
        return manifest_kind
    stem = path.stem
    return stem.rsplit("-", 1)[-1] if "-" in stem else stem


def errors(data_root: str | Path | None = None) -> list[str]:
    root = Path(data_root).resolve() if data_root else c.ROOT
    records = load_store(root)
    ids = {r["id"] for r in records if r.get("id")}
    out: list[str] = []
    if not views_dir(root).exists():
        return ["DESIGN-EMPTY: no datamodel/views directory under " + str(root)]
    manifests = sorted(views_dir(root).rglob("diagrams.yaml"))
    if not manifests:
        return ["DESIGN-EMPTY: no diagrams.yaml under " + str(views_dir(root))]
    coverage: dict[str, set[str]] = {}
    bodies: dict[str, list[tuple[str, str, str]]] = {}
    view_count = 0
    for manifest in manifests:
        try:
            data = c.load_yaml(manifest) if root == c.ROOT else __import__("yaml").safe_load(manifest.read_text(encoding="utf-8"))
        except Exception as exc:
            out.append(f"MANIFEST_ERROR {manifest}: {exc}")
            continue
        data = data or {}
        area = manifest.parent.name
        coverage.setdefault(area, set())
        for view in data.get("views") or []:
            view_count += 1
            view_id = view.get("id", "<missing>")
            source = root / str(view.get("source", ""))
            if not view.get("source") or not source.exists():
                out.append(f"MISSING_SOURCE {view_id}: {source}")
                continue
            text = source.read_text(encoding="utf-8", errors="replace")
            if "' Source:" not in text and "' Ref:" not in text:
                out.append(f"MISSING_SOURCE {view_id}: no provenance line")
            if not view.get("requirements"):
                out.append(f"INVALID_REGISTER {view_id}: no requirements")
            for req in view.get("requirements") or []:
                coverage[area].add(str(req))
                if ids and req not in ids:
                    out.append(f"DESIGN-MANIFEST-ID {view_id}: unknown record {req}")
            if is_placeholder(text):
                out.append(f"DESIGN-PLACEHOLDER {view_id}: placeholder diagram text")
            names = node_names(text)
            if len(names) < MIN_NODES:
                out.append(f"DESIGN-NODES {view_id}: {len(names)} nodes, need {MIN_NODES}")
            code_lines = CODE_LINE.findall(text)
            if not code_lines:
                out.append(f"DESIGN-CODE-NONE {view_id}: no ' Code: source comment")
            for rel in code_lines:
                if not (root / rel).exists():
                    out.append(f"DESIGN-CODE-MISSING {view_id}: {rel}")
            kind = view_kind(source, view.get("kind"))
            bodies.setdefault(kind, []).append((area, text, view_id))
    if view_count == 0:
        out.append("DESIGN-EMPTY: no views in the manifests")
    areas = sorted({area for rows in bodies.values() for area, _text, _id in rows}, key=len, reverse=True)
    def normalized(text: str) -> str:
        for name in areas:
            text = re.sub(r"\b" + re.escape(name) + r"\b", "<AREA>", text, flags=re.I)
        return text
    for kind, rows in bodies.items():
        for index, (area_a, body_a, id_a) in enumerate(rows):
            for area_b, body_b, id_b in rows[index + 1 :]:
                if area_a != area_b and normalized(body_a) == normalized(body_b):
                    out.append(f"DESIGN-DUPLICATE {id_a} and {id_b}: equal bodies after the area swap")
    for area, seen in sorted(coverage.items()):
        if area not in AREA_BY_RECORD and area != "simulation":
            continue
        want = expected_ids(area, records)
        missing = sorted(want - seen)
        if missing:
            sample = ", ".join(missing[:4])
            out.append(f"DESIGN-COVERAGE {area}: {len(missing)} records uncovered ({sample})")
    includes = ("puml_lib/styles/style.puml", "puml_lib/macros/macros.puml")
    for path in sorted(views_dir(root).rglob("*.puml")):
        text = path.read_text(encoding="utf-8", errors="replace")
        found = re.findall(r"^\s*!include\s+(\S+)\s*$", text, re.M)
        for rel in includes:
            target = (root / "datamodel" / rel).resolve()
            present = any((path.parent / value).resolve() == target and target.is_file()
                          for value in found)
            if not present:
                out.append(
                    f"DESIGN_LIB {path.relative_to(root).as_posix()}: no include of datamodel/{rel}")
    for rec in load_rationale(root):
        rid = rec.get("id", "<missing>")
        rationale = rec.get("rationale") or ""
        if len(rationale.split()) < MIN_RATIONALE_WORDS:
            out.append(f"DESIGN-RATIONALE-SHORT {rid}: fewer than {MIN_RATIONALE_WORDS} words")
        if "shall" in rationale.lower():
            out.append(f"DESIGN_SHALL {rid}: design rationale carries shall")
        enforced = (rec.get("enforced_by") or {}).get("requirements") or []
        if not enforced:
            out.append(f"INVALID_REGISTER {rid}: no enforced_by requirements")
        if len(enforced) > MAX_RATIONALE_IDS:
            out.append(f"DESIGN-RATIONALE-IDS {rid}: {len(enforced)} cited records, maximum {MAX_RATIONALE_IDS}")
    return out


SPEC_PATH = re.compile(r"(?:^|/)specs/(\d{3})-")
SPEC_AREA = {"FND": "foundation", "VND": "foundation", "CNT": "counters",
             "HARN": "harness", "HUNT": "hunter", "RDCT": "rdct", "DOC": "report"}
REQUIRED_KINDS = ("block", "flow")


def feature_area(path: str) -> str | None:
    match = SPEC_PATH.search(path)
    if not match:
        return None
    number = match.group(1)
    return "rdct" if number == "055" else SPEC_AREA.get(c.AREA_BY_SPEC.get(number, "HARN"), "harness")


def touched_findings(root: Path, changed: list[str]) -> list[str]:
    out = []
    areas = {feature_area(path) for path in changed}
    for area in sorted(name for name in areas if name):
        kinds = set()
        manifest = views_dir(root) / area / "diagrams.yaml"
        if manifest.is_file():
            for view in (c.load_yaml(manifest) or {}).get("views") or []:
                kinds.add(view_kind(root / str(view.get("source", "")), view.get("kind")))
        if not kinds:
            out.append(f"DESIGN-TOUCHED {area}: no design view for the touched feature")
            continue
        for kind in REQUIRED_KINDS:
            if kind not in kinds:
                out.append(f"DESIGN-TOUCHED {area}: no {kind} view for the touched feature")
    return out


def changed_paths(root: Path, revision_range: str | None = None,
                  changed_file: str | None = None) -> list[str] | None:
    if changed_file:
        return [line.strip() for line in Path(changed_file).read_text(encoding="utf-8").splitlines() if line.strip()]
    if revision_range:
        import subprocess
        result = subprocess.run(["git", "-C", str(root), "diff", "--name-only", revision_range],
                                check=True, capture_output=True, text=True)
        return [line for line in result.stdout.splitlines() if line]
    return None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--touched-files", default=None)
    parser.add_argument("--touched-range", default=None)
    args = parser.parse_args(argv)
    found = errors(args.data_root)
    root = Path(args.data_root).resolve() if args.data_root else c.ROOT
    paths = changed_paths(root, args.touched_range, args.touched_files)
    if paths is not None:
        found += touched_findings(root, paths)
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
        print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
