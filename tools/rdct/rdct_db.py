"""Build the RDCT SQLite database."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

SCHEMA = """
CREATE TABLE IF NOT EXISTS rdct_meta (schema_version INTEGER, source_hash TEXT, generated_at TEXT);
CREATE TABLE IF NOT EXISTS requirements (id TEXT PRIMARY KEY, tier TEXT, type TEXT, ears_pattern TEXT, statement TEXT, verification_method TEXT, verification_criteria TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS use_cases (id TEXT PRIMARY KEY, name TEXT, scope TEXT, actors_json TEXT, preconditions_json TEXT, trigger_text TEXT, main_flow_json TEXT, extensions_json TEXT, postconditions_json TEXT, relationships_json TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS design_views (id TEXT PRIMARY KEY, kind TEXT, source_path TEXT, provenance TEXT, manifest_json TEXT);
CREATE TABLE IF NOT EXISTS design_rationale (id TEXT PRIMARY KEY, source_path TEXT, enforced_by_json TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS code_artifacts (id TEXT PRIMARY KEY, path TEXT, kind TEXT, owner TEXT, file_hash TEXT);
CREATE TABLE IF NOT EXISTS test_cases (id TEXT PRIMARY KEY, kind TEXT, path TEXT, labels_json TEXT, timeout_seconds INTEGER, status TEXT);
CREATE TABLE IF NOT EXISTS edges (src_id TEXT, relation TEXT, dst_id TEXT, evidence TEXT);
CREATE TABLE IF NOT EXISTS amendments (id TEXT PRIMARY KEY, supersedes TEXT, change_type TEXT, rationale TEXT, effective_date TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS baseline_errors (check_name TEXT, error TEXT, status TEXT, note TEXT);
"""


def build() -> Path:
    c.BUILD_DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(c.BUILD_DB)
    cur = con.cursor()
    for table in ("requirements", "use_cases", "design_views", "design_rationale", "code_artifacts", "test_cases", "edges", "dispositions", "amendments", "baseline_errors", "rdct_meta"):
        cur.execute(f"DROP TABLE IF EXISTS {table}")
    for fts in ("requirements_fts", "usecases_fts", "design_fts"):
        try:
            cur.execute(f"DROP TABLE IF EXISTS {fts}")
        except sqlite3.OperationalError:
            pass
    cur.executescript(SCHEMA)
    for table in ("requirements", "use_cases", "design_views", "design_rationale", "code_artifacts", "test_cases", "edges", "amendments", "baseline_errors"):
        cur.execute(f"DELETE FROM {table}")
    for fts in ("requirements_fts", "usecases_fts", "design_fts"):
        try:
            cur.execute(f"DELETE FROM {fts}")
        except sqlite3.OperationalError:
            pass
    try:
        cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS requirements_fts USING fts5(id, statement)")
        cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS usecases_fts USING fts5(id, name, scope)")
        cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS design_fts USING fts5(id, kind, source_path)")
    except sqlite3.OperationalError:
        pass
    cur.execute("DELETE FROM rdct_meta")
    cur.execute("INSERT INTO rdct_meta VALUES (?,?,datetime('now'))", (1, c.source_hash()))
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
    for test in c.all_tests():
        cur.execute("INSERT OR REPLACE INTO test_cases VALUES (?,?,?,?,?,?)", (test.get("id"), test.get("kind"), test.get("path"), json.dumps(test.get("requirements", [])), None, test.get("status")))
        for dst in test.get("requirements", []) or []:
            cur.execute("INSERT INTO edges VALUES (?,?,?,?)", (test.get("id"), "verifies", dst, test.get("path")))
    con.commit()
    con.close()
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
