"""Build the RDCT SQLite database."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

SCHEMA = """
CREATE TABLE IF NOT EXISTS rdct_meta (schema_version INTEGER, source_hash TEXT);
CREATE TABLE IF NOT EXISTS requirements (id TEXT PRIMARY KEY, tier TEXT, type TEXT, ears_pattern TEXT, statement TEXT, verification_method TEXT, verification_criteria TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS use_cases (id TEXT PRIMARY KEY, name TEXT, scope TEXT, actors_json TEXT, preconditions_json TEXT, trigger_text TEXT, main_flow_json TEXT, extensions_json TEXT, postconditions_json TEXT, relationships_json TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS design_views (id TEXT PRIMARY KEY, kind TEXT, source_path TEXT, provenance TEXT, manifest_json TEXT);
CREATE TABLE IF NOT EXISTS design_rationale (id TEXT PRIMARY KEY, source_path TEXT, enforced_by_json TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS code_artifacts (id TEXT PRIMARY KEY, path TEXT, kind TEXT, owner TEXT, file_hash TEXT);
CREATE TABLE IF NOT EXISTS test_cases (id TEXT PRIMARY KEY, kind TEXT, path TEXT, labels_json TEXT, timeout_seconds INTEGER, status TEXT);
CREATE TABLE IF NOT EXISTS edges (src_id TEXT, relation TEXT, dst_id TEXT, evidence TEXT);
CREATE TABLE IF NOT EXISTS amendments (id TEXT PRIMARY KEY, supersedes TEXT, change_type TEXT, rationale TEXT, effective_date TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS record_resolutions (source_document TEXT, source_original_id TEXT, resolution_type TEXT, rationale TEXT, new_id TEXT, PRIMARY KEY (source_document, source_original_id));
CREATE TABLE IF NOT EXISTS hierarchy_levels (id TEXT PRIMARY KEY, rank INTEGER, brief TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS areas (id TEXT PRIMARY KEY, brief TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS categories (id TEXT PRIMARY KEY, area TEXT, category TEXT, brief TEXT, detail TEXT);
"""


def code_artifact_rows(root: Path | None = None) -> list[dict]:
    root = Path(root).resolve() if root else c.ROOT
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", "source", "include"],
                            check=True, capture_output=True)
    rows = []
    for rel in sorted(path for path in result.stdout.decode("utf-8").split("\0") if path):
        suffix = Path(rel).suffix
        rows.append({
            "id": "code:" + rel,
            "path": rel,
            "kind": "header" if suffix in {".h", ".hpp"} else "source",
            "owner": rel.split("/")[1] if rel.count("/") >= 2 else rel.split("/")[0],
            "file_hash": hashlib.sha256((root / rel).read_bytes()).hexdigest(),
        })
    return rows


def build() -> Path:
    c.BUILD_DB.parent.mkdir(parents=True, exist_ok=True)
    tmp = c.BUILD_DB.with_name(f".{c.BUILD_DB.name}.{os.getpid()}.tmp")
    tmp.unlink(missing_ok=True)
    try:
        con = sqlite3.connect(tmp)
        cur = con.cursor()
        for table in ("requirements", "use_cases", "design_views", "design_rationale", "code_artifacts", "test_cases", "edges", "amendments", "record_resolutions", "hierarchy_levels", "areas", "categories", "baseline_errors", "rdct_meta"):
            cur.execute(f"DROP TABLE IF EXISTS {table}")
        for fts in ("requirements_fts", "usecases_fts", "design_fts", "rationale_fts"):
            try:
                cur.execute(f"DROP TABLE IF EXISTS {fts}")
            except sqlite3.OperationalError:
                pass
        cur.executescript(SCHEMA)
        for table in ("requirements", "use_cases", "design_views", "design_rationale", "code_artifacts", "test_cases", "edges", "amendments", "record_resolutions", "hierarchy_levels", "areas", "categories"):
            cur.execute(f"DELETE FROM {table}")
        for fts in ("requirements_fts", "usecases_fts", "design_fts", "rationale_fts"):
            try:
                cur.execute(f"DELETE FROM {fts}")
            except sqlite3.OperationalError:
                pass
        try:
            cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS requirements_fts USING fts5(id, statement)")
            cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS usecases_fts USING fts5(id, name, scope)")
            cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS design_fts USING fts5(id, kind, source_path)")
            cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS rationale_fts USING fts5(id, title, rationale)")
        except sqlite3.OperationalError:
            pass
        cur.execute("DELETE FROM rdct_meta")
        cur.execute("INSERT INTO rdct_meta VALUES (?,?)", (1, c.source_hash()))
        for rec in c.all_requirements():
            rel = rec.get("relationships") or {}
            src = rec.get("source") or {}
            ver = rec.get("verification") or {}
            cur.execute("INSERT OR REPLACE INTO requirements VALUES (?,?,?,?,?,?,?,?)", (
                rec.get("id"), rec.get("tier"), rec.get("type"), rec.get("ears_pattern"), rec.get("statement"),
                ver.get("method"), ver.get("criteria"), json.dumps(rec, sort_keys=True)))
            for relation in ("satisfies", "decomposes_to", "derived_from", "usecases", "verified_by"):
                for dst in rel.get(relation, []) or []:
                    cur.execute("INSERT INTO edges VALUES (?,?,?,?)", (rec.get("id"), relation, dst, rec.get("_file")))
            try:
                cur.execute("INSERT INTO requirements_fts VALUES (?,?)", (rec.get("id"), rec.get("statement", "")))
            except sqlite3.OperationalError:
                pass
        for rec in c.all_usecases():
            rel = rec.get("relationships") or {}
            cur.execute("INSERT OR REPLACE INTO use_cases VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
                rec.get("id"), rec.get("name"), rec.get("scope"),
                json.dumps(rec.get("actors") or {}), json.dumps(rec.get("preconditions") or []), rec.get("trigger"),
                json.dumps(rec.get("main_flow") or []), json.dumps(rec.get("extensions") or []), json.dumps(rec.get("postconditions") or {}),
                json.dumps(rel), json.dumps(rec, sort_keys=True)))
            for dst in rel.get("satisfies_requirements", []) or []:
                cur.execute("INSERT INTO edges VALUES (?,?,?,?)", (rec.get("id"), "satisfies_requirements", dst, rec.get("_file")))
            try:
                cur.execute("INSERT INTO usecases_fts VALUES (?,?,?)", (rec.get("id"), rec.get("name", ""), rec.get("scope", "")))
            except sqlite3.OperationalError:
                pass
        for view in c.all_views():
            cur.execute("INSERT OR REPLACE INTO design_views VALUES (?,?,?,?,?)", (view.get("id"), view.get("kind"), view.get("source"), view.get("provenance"), json.dumps(view, sort_keys=True)))
            for dst in view.get("requirements", []) or []:
                cur.execute("INSERT INTO edges VALUES (?,?,?,?)", (view.get("id"), "specifies", dst, view.get("_file")))
            try:
                cur.execute("INSERT INTO design_fts VALUES (?,?,?)", (view.get("id"), view.get("kind", ""), view.get("source", "")))
            except sqlite3.OperationalError:
                pass
        for rec in c.all_rationale():
            cur.execute("INSERT OR REPLACE INTO design_rationale VALUES (?,?,?,?)", (rec.get("id"), rec.get("_file"), json.dumps(rec.get("enforced_by") or {}), json.dumps(rec, sort_keys=True)))
            for dst in (rec.get("enforced_by") or {}).get("requirements", []) or []:
                cur.execute("INSERT INTO edges VALUES (?,?,?,?)", (rec.get("id"), "enforced_by", dst, rec.get("_file")))
            try:
                cur.execute("INSERT INTO rationale_fts VALUES (?,?,?)", (
                    rec.get("id"), rec.get("title", ""), rec.get("rationale", "")))
            except sqlite3.OperationalError:
                pass
        for row in code_artifact_rows():
            cur.execute("INSERT OR REPLACE INTO code_artifacts VALUES (?,?,?,?,?)",
                        (row["id"], row["path"], row["kind"], row["owner"], row["file_hash"]))
        for test in c.all_tests():
            cur.execute("INSERT OR REPLACE INTO test_cases VALUES (?,?,?,?,?,?)", (test.get("id"), test.get("kind"), test.get("path"), json.dumps(test.get("requirements", [])), None, test.get("status")))
            for dst in test.get("requirements", []) or []:
                cur.execute("INSERT INTO edges VALUES (?,?,?,?)", (test.get("id"), "verifies", dst, test.get("path")))
        amendments_dir = c.ROOT / "datamodel" / "requirements" / "amendments"
        if amendments_dir.is_dir():
            import yaml
            for path in sorted(amendments_dir.glob("*.yaml")):
                data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
                for row in data.get("amendments") or []:
                    cur.execute("INSERT OR REPLACE INTO amendments VALUES (?,?,?,?,?,?)", (
                        row.get("id"), row.get("supersedes"), row.get("change_type"),
                        row.get("rationale"), row.get("effective_date"), json.dumps(row, sort_keys=True)))
        register = c.ROOT / "specs" / "055-rdct-upgrade" / "record-resolutions.yaml"
        if register.is_file():
            import yaml
            rows = (yaml.safe_load(register.read_text(encoding="utf-8")) or {}).get("resolutions") or []
            for row in rows:
                cur.execute("INSERT OR REPLACE INTO record_resolutions VALUES (?,?,?,?,?)", (
                    row.get("source_document"), row.get("source_original_id"), row.get("resolution_type"),
                    row.get("rationale"), row.get("new_id")))
        taxonomy_path = c.REQUIREMENTS / "taxonomy.yaml"
        if taxonomy_path.is_file():
            taxonomy = c.load_yaml(taxonomy_path) or {}
            for rank, level in enumerate(taxonomy.get("hierarchy") or [], start=1):
                if not isinstance(level, dict) or not level.get("name"):
                    continue
                cur.execute("INSERT OR REPLACE INTO hierarchy_levels VALUES (?,?,?,?)", (
                    level.get("name"), rank, level.get("brief"), level.get("detail")))
            for name, info in sorted((taxonomy.get("areas") or {}).items()):
                if not isinstance(info, dict):
                    info = {}
                cur.execute("INSERT OR REPLACE INTO areas VALUES (?,?,?)", (
                    name, info.get("brief"), info.get("detail")))
        for path in sorted(c.REQUIREMENTS.rglob("*.yaml")):
            data = c.load_yaml(path) or {}
            if not isinstance(data, dict) or "requirements" not in data:
                continue
            meta = data.get("metadata") or {}
            area = path.parent.name
            category = path.stem
            cur.execute("INSERT OR REPLACE INTO categories VALUES (?,?,?,?,?)", (
                f"{area}/{category}", area, category, meta.get("brief"), meta.get("detail")))
        con.commit()
        con.execute("VACUUM")
        con.commit()
        con.close()
        data = bytearray(tmp.read_bytes())
        if len(data) >= 100:
            data[24:28] = (0).to_bytes(4, "big")
            data[40:44] = (0).to_bytes(4, "big")
            data[92:96] = (0).to_bytes(4, "big")
            tmp.write_bytes(data)
        os.replace(tmp, c.BUILD_DB)
    finally:
        tmp.unlink(missing_ok=True)
    return c.BUILD_DB


def freshness() -> int:
    if not c.BUILD_DB.exists():
        print("not generated yet: database missing")
        return 1
    con = sqlite3.connect(c.BUILD_DB)
    row = con.execute("SELECT source_hash FROM rdct_meta").fetchone()
    con.close()
    expected = c.source_hash()
    if not row or row[0] != expected:
        print("stale: source hash changed")
        return 1
    matrix = c.BUILD_DB.parent / "traceability.json"
    if not matrix.exists():
        print("not generated yet: traceability.json missing")
        return 1
    try:
        data = json.loads(matrix.read_text(encoding="utf-8"))
        if len(data) != len(c.all_requirements()):
            print("stale: traceability row count differs")
            return 1
    except Exception:
        print("stale: traceability.json unreadable")
        return 1
    print("fresh")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-freshness", action="store_true")
    args = parser.parse_args(argv)
    if args.check_freshness:
        return freshness()
    path = build()
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
