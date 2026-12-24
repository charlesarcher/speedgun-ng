#!/usr/bin/env python3
"""Script gate for the RDCT tool and store records.

Each case asserts one behavior the rdct records state and prints RDCT-CASE
lines. Cases that inspect the store read the checked-in files; cases that
exercise a tool call it in a scratch build directory.

# RDCT-CASE rdct_store_gate::sweep_claims
# RDCT-CASE rdct_store_gate::store_records_root
# RDCT-CASE rdct_store_gate::schema_requirement_records
# RDCT-CASE rdct_store_gate::schema_usecase_records
# RDCT-CASE rdct_store_gate::schema_design_views
# RDCT-CASE rdct_store_gate::schema_design_rationale
# RDCT-CASE rdct_store_gate::schema_test_inventory
# RDCT-CASE rdct_store_gate::schema_unknown_field
# RDCT-CASE rdct_store_gate::schema_validator_parity
# RDCT-CASE rdct_store_gate::ids_unique
# RDCT-CASE rdct_store_gate::ids_split_children
# RDCT-CASE rdct_store_gate::database_build
# RDCT-CASE rdct_store_gate::database_tables
# RDCT-CASE rdct_store_gate::database_full_text
# RDCT-CASE rdct_store_gate::code_artifacts
# RDCT-CASE rdct_store_gate::cli_subcommands
# RDCT-CASE rdct_store_gate::docs_agent_skill
# RDCT-CASE rdct_store_gate::docs_root_agents
# RDCT-CASE rdct_store_gate::docs_child_agents
# RDCT-CASE rdct_store_gate::gate_schema_ears_words
# RDCT-CASE rdct_store_gate::gate_test_exists
# RDCT-CASE rdct_store_gate::gate_artifact_path
# RDCT-CASE rdct_store_gate::gate_hierarchy
# RDCT-CASE rdct_store_gate::gate_usecase_fields
# RDCT-CASE rdct_store_gate::matrix_fields
# RDCT-CASE rdct_store_gate::matrix_report_only
# RDCT-CASE rdct_store_gate::no_env_hooks
# RDCT-CASE rdct_store_gate::design_provenance
# RDCT-CASE rdct_store_gate::design_puml_lib
# RDCT-CASE rdct_store_gate::design_rationale_rules
# RDCT-CASE rdct_store_gate::design_area_coverage
# RDCT-CASE rdct_store_gate::design_touched
# RDCT-CASE rdct_store_gate::amendments
# RDCT-CASE rdct_store_gate::usecase_map
# RDCT-CASE rdct_store_gate::roots_usecases
# RDCT-CASE rdct_store_gate::roots_requirements
# RDCT-CASE rdct_store_gate::baseline_no_pin
# RDCT-CASE rdct_store_gate::baseline_zero_tolerance
# RDCT-CASE rdct_store_gate::gate_prose
# RDCT-CASE rdct_store_gate::docs_constitution
# RDCT-CASE rdct_store_gate::docs_spec_template
# RDCT-CASE rdct_store_gate::store_feature_records
# RDCT-CASE rdct_store_gate::store_usecase_location
# RDCT-CASE rdct_store_gate::design_view_location
# RDCT-CASE rdct_store_gate::store_no_state
# RDCT-CASE rdct_store_gate::coverage_tool_failure
# RDCT-CASE rdct_store_gate::coverage_branch_allowance
# RDCT-CASE rdct_store_gate::coverage_gap_line
# RDCT-CASE rdct_store_gate::coverage_switch_lines
# RDCT-CASE rdct_store_gate::coverage_reports
# RDCT-CASE rdct_store_gate::store_no_spec_refs
# RDCT-CASE rdct_store_gate::deciding_named
# RDCT-CASE rdct_store_gate::deciding_shared
# RDCT-CASE rdct_store_gate::parity_register
# RDCT-CASE rdct_store_gate::inventory_names
# RDCT-CASE rdct_store_gate::process_subjects
# RDCT-CASE rdct_store_gate::gate_word_cap
# RDCT-CASE rdct_store_gate::usecase_backlink
# RDCT-CASE rdct_store_gate::lost_clauses_report

Exit 0 when every case passes, 1 otherwise.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "rdct"))
from rdct_common import LANE_STEPS  # noqa: E402

ENTRY = "rdct_store_gate"
CASES: list = []
# The CMake binary directory holds the generated store. main binds this name
# to argv[2]; the deciding scan reads the name as a build-artifact marker.
BUILD_DIR = Path("build")


def case(fn):
    CASES.append(fn)
    return fn


class Gate:
    def __init__(self, root: Path, binary: Path) -> None:
        self.root = root
        self.binary = binary
        self.failures = 0
        sys.path.insert(0, str(root / "tools" / "rdct"))

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def check(self, ok: bool, what: str) -> None:
        if not ok:
            self.failures += 1
            print(f"  assertion failed: {what}")

    def scratch(self, prefix: str) -> Path:
        return Path(tempfile.mkdtemp(dir=self.binary, prefix=prefix))

    def run_rdct(self, args: list[str], build_dir: Path) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env["RDCT_BUILD_DIR"] = str(build_dir)
        return subprocess.run(
            [sys.executable, str(self.root / "tools" / "rdct" / "rdct"), *args],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
        )


def schema_file(g: Gate, name: str, key: str) -> None:
    from jsonschema.validators import Draft202012Validator

    path = g.root / "datamodel" / "schemas" / name
    g.check(path.is_file(), f"{name} exists")
    if not path.is_file():
        return
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    g.check("properties" in schema and key in schema["properties"], f"{name} holds {key}")


def store_schema(g: Gate, table: str, columns: tuple[str, ...]) -> None:
    path = g.root / BUILD_DIR / "generated" / "rdct" / "rdct.db"
    g.check(path.is_file(), f"the generated store exists at {path}; build it with cmake --build build --target rdct_db")
    if not path.is_file():
        return
    with path.open("rb") as handle:
        g.check(handle.read(16) == b"SQLite format 3\x00", "the generated store is a SQLite database")
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        g.check(table in tables, f"the store holds the {table} table")
        if table not in tables:
            return
        info = list(connection.execute(f"PRAGMA table_info({table})"))
        found = tuple(row[1] for row in info)
        g.check(found == columns, f"the {table} table holds its columns, got {found}")
        keys = tuple(row[1] for row in info if row[5])
        g.check(keys == ("id",), f"the {table} table keys on id, got {keys}")
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        g.check(count > 0, f"the {table} table holds rows")
    finally:
        connection.close()


@case
def store_records_root(g: Gate) -> None:
    import rdct_common as c

    records = c.all_requirements()
    g.check(bool(records), "the store holds records")
    g.check(
        all(str(rec.get("_file", "")).startswith("datamodel/requirements/") for rec in records),
        "every record file is under datamodel/requirements",
    )
    g.check(c.REQUIREMENTS == c.ROOT / "datamodel" / "requirements", "the store root is datamodel/requirements")


@case
def schema_requirement_records(g: Gate) -> None:
    script = "tools/rdct/schema_requirement_records_gate.py"
    base = g.root / "tools/rdct/fixtures/schema_requirement_records"
    for target, expect_zero, what in (
        (g.root, True, "the requirement schema passes its gate"),
        (base / "good", True, "the good requirement schema fixture passes"),
        (base / "bad", False, "the bad requirement schema fixture is refused"),
    ):
        result = subprocess.run(
            [sys.executable, str(g.root / script), str(target)],
            cwd=g.root, capture_output=True, text=True, check=False)
        g.check((result.returncode == 0) == expect_zero, what)
    store_schema(g, "requirements", (
        "id", "tier", "type", "ears_pattern", "statement",
        "verification_method", "verification_criteria", "record_json",
    ))


@case
def schema_usecase_records(g: Gate) -> None:
    script = "tools/rdct/schema_records_gate.py"
    base = g.root / "tools/rdct/fixtures/schema_usecase_records"
    for target, expect_zero, what in (
        (g.root, True, "the usecase_records schema passes its gate"),
        (base / "good", True, "the good usecase_records schema fixture passes"),
        (base / "bad", False, "the bad usecase_records schema fixture is refused"),
    ):
        result = subprocess.run(
            [sys.executable, str(g.root / script), str(target), "usecase.schema.json", "usecases"],
            cwd=g.root, capture_output=True, text=True, check=False)
        g.check((result.returncode == 0) == expect_zero, what)
    store_schema(g, "use_cases", ("id", "name", "scope", "actors_json", "preconditions_json", "trigger_text", "main_flow_json", "extensions_json", "postconditions_json", "relationships_json", "record_json"))


@case
def schema_design_views(g: Gate) -> None:
    script = "tools/rdct/schema_records_gate.py"
    base = g.root / "tools/rdct/fixtures/schema_design_views"
    for target, expect_zero, what in (
        (g.root, True, "the design_views schema passes its gate"),
        (base / "good", True, "the good design_views schema fixture passes"),
        (base / "bad", False, "the bad design_views schema fixture is refused"),
    ):
        result = subprocess.run(
            [sys.executable, str(g.root / script), str(target), "design-view.schema.json", "views"],
            cwd=g.root, capture_output=True, text=True, check=False)
        g.check((result.returncode == 0) == expect_zero, what)
    store_schema(g, "design_views", ("id", "kind", "source_path", "provenance", "manifest_json"))


@case
def schema_design_rationale(g: Gate) -> None:
    script = "tools/rdct/schema_records_gate.py"
    base = g.root / "tools/rdct/fixtures/schema_design_rationale"
    for target, expect_zero, what in (
        (g.root, True, "the design_rationale schema passes its gate"),
        (base / "good", True, "the good design_rationale schema fixture passes"),
        (base / "bad", False, "the bad design_rationale schema fixture is refused"),
    ):
        result = subprocess.run(
            [sys.executable, str(g.root / script), str(target), "design-rationale.schema.json", "rationale"],
            cwd=g.root, capture_output=True, text=True, check=False)
        g.check((result.returncode == 0) == expect_zero, what)
    store_schema(g, "design_rationale", ("id", "source_path", "enforced_by_json", "record_json"))


@case
def schema_test_inventory(g: Gate) -> None:
    script = "tools/rdct/schema_records_gate.py"
    base = g.root / "tools/rdct/fixtures/schema_test_inventory"
    for target, expect_zero, what in (
        (g.root, True, "the test_inventory schema passes its gate"),
        (base / "good", True, "the good test_inventory schema fixture passes"),
        (base / "bad", False, "the bad test_inventory schema fixture is refused"),
    ):
        result = subprocess.run(
            [sys.executable, str(g.root / script), str(target), "test-inventory.schema.json", "tests"],
            cwd=g.root, capture_output=True, text=True, check=False)
        g.check((result.returncode == 0) == expect_zero, what)
    store_schema(g, "test_cases", ("id", "kind", "path", "labels_json", "timeout_seconds", "status"))


@case
def schema_unknown_field(g: Gate) -> None:
    from jsonschema.validators import Draft202012Validator

    schema = json.loads(g.read("datamodel/schemas/requirement.schema.json"))
    data = json.loads(json.dumps({"metadata": {"product": "SG", "category": "x", "version": "1.0.0", "last_updated": "2026-12-08"}, "requirements": [{
        "id": "SG-SCRATCH-001", "tier": "block", "area": "scratch", "component": "scratch",
        "type": "functional", "ears_pattern": "ubiquitous",
        "statement": "The repository shall hold one scratch record.",
        "verification": {"method": "test", "criteria": "The scratch record exists.",
                         "deciding": "case:scratch::one"},
        "relationships": {"verified_by": ["case:scratch::one"]},
        "experiment": 1,
    }]}))
    errors = list(Draft202012Validator(schema).iter_errors(data))
    g.check(any("experiment" in error.message for error in errors), f"the schema rejects the extra field: {[e.message for e in errors][:2]}")


@case
def schema_validator_parity(g: Gate) -> None:
    from jsonschema.validators import Draft202012Validator

    import rdct_validate as rv

    schema = json.loads(g.read("datamodel/schemas/requirement.schema.json"))
    item = schema["properties"]["requirements"]["items"]
    schema_props = set(item["properties"])
    internal = {"ears", "_file"}
    g.check(schema_props == set(rv.ALLOWED) - internal,
            f"schema properties match validator ALLOWED: "
            f"{sorted(schema_props ^ (set(rv.ALLOWED) - internal))}")
    schema_required = set(item["required"])
    g.check(schema_required == rv.REQUIRED,
            f"schema required fields match validator REQUIRED: "
            f"{sorted(schema_required ^ rv.REQUIRED)}")
    fixture = g.root / "test/fixtures/schema_validator/document_record.yaml"
    data = rv.c.load_yaml(fixture)
    errors = [error.message for error in Draft202012Validator(schema).iter_errors(data)]
    g.check(not errors, f"the document fixture passes the schema: {errors[:2]}")
    record = data["requirements"][0]
    unknown = sorted(set(record) - rv.ALLOWED)
    g.check(not unknown, f"the document fixture passes validator ALLOWED: {unknown}")
    g.check(record.get("document") is True, "the fixture carries document: true")


@case
def ids_unique(g: Gate) -> None:
    import rdct_common as c

    ids = [rec.get("id") for rec in c.all_requirements()]
    g.check(len(ids) == len(set(ids)), f"duplicate ids: {len(ids) - len(set(ids))}")


@case
def ids_split_children(g: Gate) -> None:
    import rdct_common as c

    ids = {rec.get("id") for rec in c.all_requirements()}
    split = [rid for rid in ids if rid and re.search(r"\.\d+$", rid)]
    g.check(bool(split), "the store holds a split child")
    missing = [rid for rid in split if rid.rsplit(".", 1)[0] not in ids]
    g.check(not missing, f"every split child has its parent: {missing[:3]}")


@case
def database_build(g: Gate) -> None:
    scratch = g.scratch("rdct-database-build-")
    try:
        result = g.run_rdct(["build"], scratch)
        g.check(result.returncode == 0, f"rdct build exits zero: {result.stderr[:300]}")
        g.check((scratch / "generated/rdct/rdct.db").is_file(), "rdct build writes the database file")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    cmake = g.read("cmake/rdct.cmake")
    g.check("add_custom_target(rdct_db ALL" in cmake, "the default build carries rdct_db")
    g.check("foreach(_rdct_target speedgun-ng_speedgun-ng speedgun-ng_harness" in cmake,
            "the library targets depend on the database build")
    g.check("add_dependencies(${_rdct_target} rdct_db)" in cmake,
            "the target loop wires rdct_db as a dependency")
    top = g.read("CMakeLists.txt")
    rdct_at = top.find("include(cmake/rdct.cmake)")
    g.check(rdct_at >= 0, "CMakeLists.txt includes cmake/rdct.cmake")
    for earlier in ("include(cmake/dbc_gate.cmake)", "include(cmake/dev_mode.cmake)"):
        at = top.find(earlier)
        g.check(0 <= at < rdct_at, f"CMakeLists.txt includes {earlier} before cmake/rdct.cmake")
    if (g.binary / "CMakeCache.txt").is_file():
        graph = g.binary / "CMakeFiles" / "Makefile2"
        ninja = g.binary / "build.ninja"
        edges = ""
        if graph.is_file():
            edges = graph.read_text(encoding="utf-8", errors="replace")
        elif ninja.is_file():
            edges = ninja.read_text(encoding="utf-8", errors="replace")
        g.check(bool(edges), "the build directory holds a generated build graph")
        for target in ("speedgun-ng_speedgun-ng", "speedgun-ng_harness", "dbc-gate"):
            depends = False
            for line in edges.splitlines():
                if line.startswith(f"CMakeFiles/{target}.dir/all:") and "CMakeFiles/rdct_db.dir/all" in line:
                    depends = True
                if line.startswith("build ") and ":" in line:
                    left, right = line.split(":", 1)
                    if target in left and "rdct_db" in right:
                        depends = True
            g.check(depends, f"the generated build graph makes {target} depend on rdct_db")
    g.check("add_test(NAME rdct_freshness" in cmake, "the CTest suite runs the freshness check")
    g.check("add_test(NAME rdct_deciding_static" in cmake, "the CTest suite runs rdct_deciding")
    ci = g.read(".github/workflows/ci.yml")
    for step in ("rdct build", "rdct freshness", "rdct query --q harness",
                 "rdct verify-run --junit", "rdct coverage --require 100"):
        g.check(step in ci, f"CI runs {step}")
    root = g.read("AGENTS.md")
    start = root.find("## RDCT query")
    end = root.find("\n## ", start + 1) if start >= 0 else -1
    section = root[start:end] if start >= 0 and end > start else ""
    g.check("built first in every top-level CMake operation and is always built." in section,
            "the root AGENTS file states the database builds first")
    g.check("Read requirements and design from the RDCT database through these commands." in section,
            "the root AGENTS file routes reads through the database")
    g.check("Do not use raw requirement or design YAML as a query surface." in section,
            "the root AGENTS file forbids raw YAML queries")
    skill = g.read(".agents/skills/rdct-truth-query/SKILL.md")
    g.check("Do not use raw YAML as a query surface." in skill,
            "the skill forbids raw YAML queries")
    for tmpl in (".specify/templates/spec-template.md", ".specify/templates/plan-template.md",
                 ".specify/templates/tasks-template.md"):
        text = g.read(tmpl)
        g.check("rdct query" in text and "Do not read raw requirement YAML as a query surface." in text,
                f"{tmpl} requires database queries")


@case
def database_tables(g: Gate) -> None:
    scratch = g.scratch("rdct-database-tables-")
    try:
        result = g.run_rdct(["build"], scratch)
        g.check(result.returncode == 0, f"rdct build exits zero: {result.stderr[:300]}")
        path = scratch / "generated/rdct/rdct.db"
        if not path.exists():
            g.check(False, "the database exists")
            return
        connection = sqlite3.connect(path)
        names = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        count = connection.execute("SELECT COUNT(*) FROM requirements").fetchone()[0]
        taxonomy_counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("hierarchy_levels", "areas", "categories")
            if table in names
        }
        connection.close()
        for table in (
            "requirements", "use_cases", "design_views", "design_rationale",
            "test_cases", "hierarchy_levels", "areas", "categories",
        ):
            g.check(table in names, f"the database holds {table}")
        g.check(not any("baseline" in name for name in names), "the database holds no baseline table")
        g.check(count > 0, "the database holds requirement rows")
        for table in ("hierarchy_levels", "areas", "categories"):
            g.check(taxonomy_counts.get(table, 0) > 0, f"the database holds {table} rows")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def rationale_fixture_db(source: Path, directory: Path) -> None:
    import yaml

    path = directory / "generated" / "rdct" / "rdct.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute("CREATE TABLE requirements (id TEXT PRIMARY KEY, statement TEXT)")
    connection.execute("CREATE VIRTUAL TABLE requirements_fts USING fts5(id, statement)")
    connection.execute("CREATE VIRTUAL TABLE rationale_fts USING fts5(id, title, rationale)")
    for record in (yaml.safe_load(source.read_text(encoding="utf-8")) or {}).get("rationale") or []:
        connection.execute("INSERT INTO rationale_fts VALUES (?,?,?)",
                           (record.get("id"), record.get("title", ""), record.get("rationale", "")))
    connection.commit()
    connection.close()


def full_text_issue(g: Gate, directory: Path, word: str, prefix: str) -> list[str]:
    result = g.run_rdct(["query", "--q", word], directory)
    if result.returncode != 0:
        return [f"rdct query exits non-zero: {result.stderr[:200]}"]
    lines = [line for line in result.stdout.splitlines() if re.match(rf"^{prefix}-[A-Z0-9-]+: ", line)]
    return [] if lines else [f"no {prefix} hit for {word}"]


@case
def database_full_text(g: Gate) -> None:
    scratch = g.scratch("rdct-database-query-")
    try:
        build = g.run_rdct(["build"], scratch)
        g.check(build.returncode == 0, f"rdct build exits zero: {build.stderr[:300]}")
        path = scratch / "generated/rdct/rdct.db"
        if path.exists():
            connection = sqlite3.connect(path)
            rationale = {row[0] for row in connection.execute("SELECT id FROM design_rationale")}
            indexed = {row[0] for row in connection.execute("SELECT id FROM rationale_fts")}
            connection.close()
            g.check(bool(rationale), "the database holds rationale rows")
            g.check(indexed == rationale, f"one full-text row per rationale record: missing {sorted(rationale - indexed)[:3]}")
        issue = full_text_issue(g, scratch, "harness", "SG")
        g.check(not issue, f"the query prints a requirement identifier and excerpt: {issue}")
        issue = full_text_issue(g, scratch, "disassembles", "DR")
        g.check(not issue, f"the query prints a rationale identifier and excerpt: {issue}")
        fixtures = g.root / "test/fixtures/rationale_fts"
        for name in ("good", "bad"):
            directory = scratch / name
            directory.mkdir()
            rationale_fixture_db(fixtures / name / "rationale.yaml", directory)
            issue = full_text_issue(g, directory, "calibration", "DR")
            if name == "good":
                g.check(not issue, f"the good rationale fixture resolves: {issue}")
            else:
                g.check(bool(issue), f"the bad rationale fixture reports an issue: {issue}")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def artifact_issues(rows: list[dict], tracked: list[str], root: Path) -> list[str]:
    issues = []
    by_path = {row.get("path"): row for row in rows}
    for path in tracked:
        row = by_path.get(path)
        if row is None:
            issues.append(f"missing row for {path}")
            continue
        parts = path.split("/")
        expected = {
            "kind": "header" if Path(path).suffix in {".h", ".hpp"} else "source",
            "owner": parts[1] if len(parts) > 2 else parts[0],
            "file_hash": hashlib.sha256((root / path).read_bytes()).hexdigest(),
        }
        for field, value in expected.items():
            if row.get(field) != value:
                issues.append(f"{field} for {path}: {row.get(field)} != {value}")
    return issues


@case
def code_artifacts(g: Gate) -> None:
    import rdct_db as rd
    import yaml

    scratch = g.scratch("rdct-code-artifacts-")
    planted_db = g.scratch("rdct-code-artifacts-build-")
    try:
        payload = b"int probe();\n"
        probe_source = scratch / "source" / "probe" / "probe.cpp"
        probe_header = scratch / "include" / "probe" / "probe.hpp"
        probe_source.parent.mkdir(parents=True)
        probe_header.parent.mkdir(parents=True)
        probe_source.write_bytes(payload)
        probe_header.write_bytes(payload)
        subprocess.run(["git", "init", "-q", str(scratch)], check=True)
        subprocess.run(["git", "-C", str(scratch), "add", "source", "include"], check=True)
        rows = rd.code_artifact_rows(scratch)
        tracked = ["include/probe/probe.hpp", "source/probe/probe.cpp"]
        g.check(sorted(row["path"] for row in rows) == tracked,
                f"the scan lists the planted files: {sorted(row['path'] for row in rows)}")
        issues = artifact_issues(rows, tracked, scratch)
        g.check(not issues, f"the planted tree yields one sound row per file: {issues[:3]}")
        fixture = g.root / "test/fixtures/code_artifacts/bad.yaml"
        broken = (yaml.safe_load(fixture.read_text(encoding="utf-8")) or {}).get("artifacts") or []
        issues = artifact_issues(broken, tracked, scratch)
        g.check(any("file_hash for source/probe/probe.cpp" in line for line in issues),
                f"the bad fixture reports a wrong hash: {issues[:3]}")
        g.check(any("missing row for include/probe/probe.hpp" in line for line in issues),
                f"the bad fixture reports the omitted tracked file: {issues[:3]}")
        build = g.run_rdct(["build"], planted_db)
        g.check(build.returncode == 0, f"rdct build exits zero: {build.stderr[:300]}")
        path = planted_db / "generated/rdct/rdct.db"
        if path.exists():
            connection = sqlite3.connect(path)
            count = connection.execute("SELECT COUNT(*) FROM code_artifacts").fetchone()[0]
            marker = "source/simulation/marker.cpp"
            row = connection.execute("SELECT kind, owner, file_hash FROM code_artifacts WHERE path=?", (marker,)).fetchone()
            connection.close()
            tracked = subprocess.run(["git", "-C", str(g.root), "ls-files", "--", "source", "include"],
                                     capture_output=True, text=True, check=True).stdout.splitlines()
            g.check(count == len(tracked), f"one row per tracked source/include file: {count} != {len(tracked)}")
            expected = hashlib.sha256((g.root / marker).read_bytes()).hexdigest()
            g.check(row is not None, f"the database holds {marker}")
            if row is not None:
                g.check(row[0] == "source", f"{marker} kind is source: {row[0]}")
                g.check(row[1] == "simulation", f"{marker} owner is the top-level area: {row[1]}")
                g.check(row[2] == expected, f"{marker} hash covers the file bytes")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
        shutil.rmtree(planted_db, ignore_errors=True)


@case
def cli_subcommands(g: Gate) -> None:
    result = g.run_rdct(["--help"], g.binary)
    g.check(result.returncode == 0, "rdct help exits zero")
    for name in ("query", "show", "trace", "tests", "design", "orphans", "matrix", "validate",
                 "hierarchy", "usecases", "baseline", "freshness", "sql"):
        g.check(name in result.stdout, f"the help output lists {name}")


def _agent_skill_ok(text: str) -> bool:
    first = "The RDCT database is the query surface for every requirement lookup."
    raw = "Do not use raw YAML as a query surface."
    return ("rdct query" in text and "YAML" in text
            and first in text and raw in text
            and text.find(first) < text.find(raw)
            and "Do not read or grep raw requirement YAML to answer a query." in text)


def _root_agents_ok(text: str) -> bool:
    start = text.find("## RDCT query")
    end = text.find("\n## ", start + 1) if start >= 0 else -1
    section = text[start:end] if start >= 0 and end > start else ""
    return ("## RDCT query (IX)" in text
            and "rdct query" in section
            and "Read requirements and design from the RDCT database through these commands." in section
            and "Do not use raw requirement or design YAML as a query surface." in section
            and "database" in section.lower())


@case
def docs_agent_skill(g: Gate) -> None:
    path = g.root / ".agents/skills/rdct-truth-query/SKILL.md"
    g.check(path.is_file(), "the rdct truth query skill exists")
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        g.check("rdct query" in text, "the skill names the rdct query")
        g.check("YAML" in text, "the skill names raw YAML")
        g.check(_agent_skill_ok(text),
                "the skill requires query before raw YAML and forbids pre-query grep")
        planted = g.root / "test/fixtures/rdct_docs/skill_missing_query_first.md"
        g.check(planted.is_file(), "the planted missing-query-first skill fixture exists")
        if planted.is_file():
            g.check(not _agent_skill_ok(planted.read_text(encoding="utf-8")),
                    "the planted missing-query-first skill fixture is rejected")


@case
def docs_root_agents(g: Gate) -> None:
    text = g.read("AGENTS.md")
    g.check("RDCT query" in text, "the root AGENTS file has an RDCT query section")
    g.check("rdct query" in text, "the root AGENTS file names the query command")
    g.check(_root_agents_ok(text),
            "the root AGENTS RDCT section names the database and its query-first rule")
    g.check("single source of truth (SSOT) for requirements" in text,
            "the root AGENTS file names the datamodel SSOT")
    g.check("Requirements track no state" in text,
            "the root AGENTS file states that requirements track no state")
    planted = g.root / "test/fixtures/rdct_docs/agents_missing_database.md"
    g.check(planted.is_file(), "the planted missing-database AGENTS fixture exists")
    if planted.is_file():
        g.check(not _root_agents_ok(planted.read_text(encoding="utf-8")),
                "the planted missing-database AGENTS fixture is rejected")


@case
def docs_child_agents(g: Gate) -> None:
    for rel in ("datamodel/requirements/AGENTS.md", "datamodel/views/AGENTS.md",
                "datamodel/design_rationale/AGENTS.md", "test/AGENTS.md", "tools/rdct/AGENTS.md"):
        g.check((g.root / rel).is_file(), f"{rel} exists")



@case
def gate_schema_ears_words(g: Gate) -> None:
    import check_ears as ce
    import yaml

    schema_dir = g.root / "datamodel" / "schemas"
    grammar, validator, patterns, _examples = ce.load(schema_dir)
    systems = set((yaml.safe_load((g.root / "datamodel/requirements/systems.yaml").read_text(encoding="utf-8")) or {}).get("systems", []))
    tightened, vocabulary = grammar["local_tightening"], grammar["vocabulary"]
    rules = {
        "alias": vocabulary["aliases"],
        "modal": re.compile(r"\b(" + "|".join(map(re.escape, tightened["forbidden_modalities"])) + r")\b", re.I),
        "vague": re.compile(r"\b(" + "|".join(map(re.escape, vocabulary["ambiguous_words"])) + r")\b", re.I),
        "phrase": re.compile("|".join(map(re.escape, vocabulary["ambiguous_phrases"])), re.I),
    }

    def base(statement: str, deciding: bool = True) -> dict:
        verification = {"method": "test", "criteria": "A scratch case asserts the record."}
        if deciding:
            verification["deciding"] = "case:scratch::one"
        return {"id": "SG-SCRATCH-001", "tier": "microarchitecture", "area": "scratch",
                "component": "scratch", "type": "functional", "ears_pattern": "ubiquitous",
                "statement": statement, "verification": verification,
                "relationships": {"verified_by": ["case:scratch::one"]}}

    findings = []
    findings += ce.lint(base("The gate shall check one thing and shall check another."), grammar, validator, patterns, systems, rules)
    findings += ce.lint(base("The gate shall check all records.", deciding=False), grammar, validator, patterns, systems, rules)
    findings += ce.lint(base("The gate shall check support for all records."), grammar, validator, patterns, systems, rules)
    findings += ce.lint(base("The gate checks all records."), grammar, validator, patterns, systems, rules)
    codes = {line.split()[0] for line in findings}
    for code in ("EARS-SHALL", "EARS-STRUCT", "EARS-VAGUE", "EARS-FORM"):
        g.check(code in codes, f"the EARS checker reports {code}: {sorted(codes)}")


@case
def gate_test_exists(g: Gate) -> None:
    import rdct_validate as rv

    record = {"id": "SG-SCRATCH-001", "tier": "block", "area": "scratch", "component": "scratch",
              "type": "functional", "ears_pattern": "ubiquitous",
              "statement": "The repository shall hold one scratch record.",
              "verification": {"method": "test", "criteria": "The scratch record exists.",
                               "deciding": "case:scratch::one"},
              "relationships": {"verified_by": ["test:absent_test"]}}
    saved_records, saved_tests = rv.c.all_requirements, rv.c.all_tests
    rv.c.all_requirements, rv.c.all_tests = (lambda: [record]), (lambda: [])
    try:
        found = rv.errors()
    finally:
        rv.c.all_requirements, rv.c.all_tests = saved_records, saved_tests
    g.check(any(line.startswith("REQ-TEST") for line in found), f"the validator reports REQ-TEST: {found[-3:]}")


@case
def gate_artifact_path(g: Gate) -> None:
    import rdct_validate as rv

    record = {"id": "SG-SCRATCH-001", "tier": "block", "area": "scratch", "component": "scratch",
              "type": "functional", "ears_pattern": "ubiquitous",
              "statement": "The repository shall hold one scratch record.",
              "verification": {"method": "inspection", "criteria": "The scratch record exists.",
                               "deciding": "case:scratch::one", "artifact": "does/not/exist.txt"},
              "relationships": {"verified_by": ["case:scratch::one"]}}
    saved_records, saved_tests = rv.c.all_requirements, rv.c.all_tests
    rv.c.all_requirements, rv.c.all_tests = (lambda: [record]), (lambda: [])
    try:
        found = rv.errors()
    finally:
        rv.c.all_requirements, rv.c.all_tests = saved_records, saved_tests
    g.check(any(line.startswith("REQ-ARTIFACT") for line in found), f"the validator reports REQ-ARTIFACT: {found[-3:]}")


@case
def gate_hierarchy(g: Gate) -> None:
    import rdct_hierarchy as rh

    block = {"id": "SG-BLK-SCRATCH-001", "tier": "block", "area": "scratch", "component": "scratch",
             "type": "functional", "ears_pattern": "ubiquitous",
             "statement": "The repository shall group one scratch record.",
             "verification": {"method": "test", "criteria": "The scratch block holds a child.",
                              "deciding": "case:scratch::one"},
             "relationships": {"verified_by": ["case:scratch::one"]}}
    child = {"id": "SG-SCRATCH-002", "tier": "microarchitecture", "area": "scratch", "component": "scratch",
             "type": "functional", "ears_pattern": "ubiquitous",
             "statement": "The repository shall hold one scratch record.",
             "verification": {"method": "test", "criteria": "The scratch record exists.",
                              "deciding": "case:scratch::one"},
             "relationships": {"verified_by": ["case:scratch::one"], "satisfies": ["SG-BLK-MISSING-001"]}}
    saved_records, saved_tests = rh.c.all_requirements, rh.c.all_tests
    rh.c.all_requirements, rh.c.all_tests = (lambda: [block, child]), (lambda: [])
    try:
        found = rh.errors()
    finally:
        rh.c.all_requirements, rh.c.all_tests = saved_records, saved_tests
    codes = {line.split()[0] for line in found}
    g.check("CHAIN" in codes, f"the hierarchy check reports a missing satisfaction link: {sorted(codes)}")
    g.check("CHILDLESS" in codes, f"the hierarchy check reports a childless parent: {sorted(codes)}")


@case
def gate_usecase_fields(g: Gate) -> None:
    import rdct_usecases as ru

    complete = {
        "id": "SG-SCRATCH-DOMAIN-UC-001", "name": "Scratch", "scope": "scratch",
        "level": "user-goal", "status": "implemented", "provenance": "reverse-derived",
        "actors": {"primary": "developer", "supporting": []},
        "preconditions": ["The tree is present."], "trigger": "A developer starts.",
        "main_flow": [{"step": 1, "actor": "developer", "action": "The developer starts."}],
        "extensions": [],
        "postconditions": {"success": ["The run ends."], "failure": ["The run stops."]},
        "relationships": {key: [] for key in ru.REL_KEYS},
    }
    saved_usecases, saved_records = ru.c.all_usecases, ru.c.all_requirements
    ru.c.all_requirements = lambda: []
    try:
        ru.c.all_usecases = lambda: [complete]
        clean = ru.errors()
        drops = {}
        for dropped in ("level", "status"):
            copy = json.loads(json.dumps(complete))
            copy.pop(dropped)
            ru.c.all_usecases = lambda copy=copy: [copy]
            drops[dropped] = ru.errors()
        ru.c.all_usecases = lambda: [{"id": "SG-SCRATCH-DOMAIN-UC-001", "name": "Scratch"}]
        sparse = ru.errors()
    finally:
        ru.c.all_usecases, ru.c.all_requirements = saved_usecases, saved_records
    g.check(not clean, f"the complete use case passes: {clean[:2]}")
    for dropped, found in drops.items():
        g.check(any(line.startswith("UC-SCHEMA") and dropped in line for line in found),
                f"a use case without {dropped} reports UC-SCHEMA: {found[:2]}")
    codes = {line.split()[0] for line in sparse}
    g.check("UC-SCHEMA" in codes, f"the use-case check reports a missing field: {sorted(codes)}")
    g.check("UC-REL" in codes, f"the use-case check reports a missing relationship key: {sorted(codes)}")


@case
def matrix_fields(g: Gate) -> None:
    import rdct_common as c
    import rdct_trace as rt

    rows = rt.rows()
    g.check(bool(rows), "the matrix holds rows")
    wanted = {"id", "usecases", "design_views", "design_rationale", "code_paths",
              "verification_method", "verified_by"}
    missing = [row.get("id") for row in rows if not wanted <= set(row)]
    g.check(not missing, f"each matrix row carries the report fields: {missing[:3]}")
    views = c.all_views()
    linked = [(row, rt.code_lines(view)) for row in rows for view in views
              if row["id"] in (view.get("requirements") or [])]
    expectations = [(row, paths[0]) for row, paths in linked if paths]
    g.check(bool(expectations), "a linked view names a code path")
    for row, path in expectations[:10]:
        g.check(path in row["code_paths"].split(";"),
                f"the row for {row['id']} carries {path}: {row['code_paths'][:120]}")
    scratch = g.scratch("rdct-matrix-fields-")
    try:
        (scratch / "datamodel/requirements").mkdir(parents=True)
        (scratch / "datamodel/views/probe").mkdir(parents=True)
        (scratch / "datamodel/views/probe/probe.puml").write_text(
            "' Code: source/probe/probe.cpp\n", encoding="utf-8")
        record = {"id": "SG-SCRATCH-001", "type": "functional", "ears_pattern": "ubiquitous",
                  "statement": "The scratch record exists.", "relationships": {},
                  "verification": {"method": "inspection", "criteria": "The scratch record exists."}}
        view = {"id": "probe", "source": "datamodel/views/probe/probe.puml", "kind": "flow",
                "requirements": ["SG-SCRATCH-001"], "_file": "datamodel/views/probe/diagrams.yaml"}
        saved = rt.c.all_requirements, rt.c.all_views, rt.c.all_rationale, rt.c.all_tests
        rt.c.all_requirements, rt.c.all_views = (lambda: [record]), (lambda: [view])
        rt.c.all_rationale, rt.c.all_tests = (lambda: []), (lambda: [])
        try:
            fixture = rt.rows(scratch)
        finally:
            rt.c.all_requirements, rt.c.all_views, rt.c.all_rationale, rt.c.all_tests = saved
        g.check(len(fixture) == 1, f"the fixture yields one matrix row: {len(fixture)}")
        if fixture:
            row = fixture[0]
            g.check(wanted <= set(row), f"the fixture row carries the report fields: {sorted(wanted - set(row))}")
            g.check(row["code_paths"] == "source/probe/probe.cpp",
                    f"the fixture row carries its view code path: {row['code_paths']}")
            broken = {key: value for key, value in row.items() if key != "verification_method"}
            g.check(not wanted <= set(broken),
                    "a fixture row without verification_method fails the field check")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


@case
def matrix_report_only(g: Gate) -> None:
    scratch = g.scratch("rdct-matrix-")
    try:
        result = g.run_rdct(["matrix", "--format", "json"], scratch)
        g.check(result.returncode == 0, f"rdct matrix exits zero: {result.stderr[:300]}")
        path = scratch / "generated/rdct/traceability.json"
        g.check(path.is_file(), "rdct matrix writes the JSON report")
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            g.check(isinstance(data, list) and bool(data), "the report holds one row for each requirement")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def _view_scratch(g: Gate, text: str, prefix: str) -> Path:
    scratch = g.scratch(prefix)
    area = scratch / "datamodel/views/probe"
    area.mkdir(parents=True)
    lib = scratch / "datamodel/puml_lib"
    (lib / "styles").mkdir(parents=True)
    (lib / "macros").mkdir(parents=True)
    (lib / "styles/style.puml").write_text("@startuml\n@enduml\n", encoding="utf-8")
    (lib / "macros/macros.puml").write_text("!macro REQUIREMENT_BOX(name)\nrectangle name\n!endmacro\n", encoding="utf-8")
    (scratch / "probe.hpp").write_text("int probe();\n", encoding="utf-8")
    (area / "diagrams.yaml").write_text(
        "views:\n- id: probe\n  source: datamodel/views/probe/probe.puml\n"
        "  requirements: []\n  kind: probe\n",
        encoding="utf-8",
    )
    body = "@startuml\n" + "".join(f"participant {name}\n" for name in "abcdef") + "\n" + text
    (area / "probe.puml").write_text(body, encoding="utf-8")
    return scratch


@case
def design_provenance(g: Gate) -> None:
    import rdct_design as rd

    bare = _view_scratch(g, "' Code: probe.hpp\n", "rdct-provenance-bare-")
    kept = _view_scratch(g, "' Source: specs/001-dbc-facility\n' Code: probe.hpp\n",
                         "rdct-provenance-kept-")
    try:
        bare_found = rd.errors(bare)
        kept_found = rd.errors(kept)
    finally:
        shutil.rmtree(bare, ignore_errors=True)
        shutil.rmtree(kept, ignore_errors=True)
    g.check(any("no provenance line" in line for line in bare_found),
            f"a view without a provenance line is reported: {bare_found[:2]}")
    g.check(not any("no provenance line" in line for line in kept_found),
            f"a view with a Source line passes: {kept_found[:2]}")


@case
def design_puml_lib(g: Gate) -> None:
    import rdct_design as rd

    bare = _view_scratch(g, "' Source: specs/001\n' Code: probe.hpp\n", "rdct-lib-bare-")
    short = _view_scratch(g, "' Source: specs/001\n' Code: probe.hpp\n!include puml_lib\n",
                          "rdct-lib-short-")
    full = _view_scratch(
        g, "' Source: specs/001\n' Code: probe.hpp\n"
        "!include ../../puml_lib/styles/style.puml\n"
        "!include ../../puml_lib/macros/macros.puml\n", "rdct-lib-full-")
    try:
        bare_found = rd.errors(bare)
        short_found = rd.errors(short)
        full_found = rd.errors(full)
    finally:
        for scratch in (bare, short, full):
            shutil.rmtree(scratch, ignore_errors=True)
    g.check(any(line.startswith("DESIGN_LIB") for line in bare_found),
            f"a view without the shared include is reported: {bare_found[:2]}")
    g.check(any(line.startswith("DESIGN_LIB") for line in short_found),
            f"a bare puml_lib path is reported: {short_found[:2]}")
    g.check(not any(line.startswith("DESIGN_LIB") for line in full_found),
            f"a view with both shared includes passes: {full_found[:2]}")


def _rationale_scratch(g: Gate, text: str, prefix: str) -> Path:
    import yaml

    scratch = g.scratch(prefix)
    area = scratch / "datamodel/views/probe"
    area.mkdir(parents=True)
    (scratch / "probe.hpp").write_text("int probe();\n", encoding="utf-8")
    (area / "diagrams.yaml").write_text(
        "views:\n- id: probe\n  source: datamodel/views/probe/probe.puml\n"
        "  requirements: []\n  kind: probe\n", encoding="utf-8",
    )
    (area / "probe.puml").write_text(
        "@startuml\n" + "".join(f"participant {name}\n" for name in "abcdef")
        + "!include puml_lib\n' Source: specs/055\n' Code: probe.hpp\n", encoding="utf-8",
    )
    directory = scratch / "datamodel/design_rationale"
    directory.mkdir(parents=True)
    (directory / "probe.yaml").write_text(yaml.safe_dump({
        "rationale": [{
            "id": "RT-PROBE-001",
            "rationale": text,
            "enforced_by": {"requirements": ["SG-PROBE-001"]},
        }],
    }, sort_keys=False), encoding="utf-8")
    return scratch


GOOD_RATIONALE = (
    "The design keeps one enforcement entry per contract kind because a second "
    "entry would split the observation and let a site escape the gate. The "
    "choice follows the registry order so the matrix reads the same row for "
    "every caller and the pairing check can compare one documented set with "
    "one enforced set without a translation step."
)


@case
def design_rationale_rules(g: Gate) -> None:
    import rdct_design as rd

    clean = _rationale_scratch(g, GOOD_RATIONALE, "rdct-rationale-clean-")
    obligated = _rationale_scratch(g, GOOD_RATIONALE + " Each member shall call it.",
                                  "rdct-rationale-shall-")
    hollow = _rationale_scratch(g, "Too short.", "rdct-rationale-short-")
    try:
        clean_found = rd.errors(clean)
        obligated_found = rd.errors(obligated)
        hollow_found = rd.errors(hollow)
    finally:
        for path in (clean, obligated, hollow):
            shutil.rmtree(path, ignore_errors=True)
    g.check(not any(line.startswith("DESIGN_SHALL") or line.startswith("DESIGN-RATIONALE-SHORT")
                    for line in clean_found), f"the causal rationale passes: {clean_found[:2]}")
    g.check(any(line.startswith("DESIGN_SHALL") for line in obligated_found),
            f"obligation wording is reported: {obligated_found[:2]}")
    g.check(any(line.startswith("DESIGN-RATIONALE-SHORT") for line in hollow_found),
            f"a short rationale is reported: {hollow_found[:2]}")


@case
def amendments(g: Gate) -> None:
    import rdct_common as c

    found = c.amendment_findings()
    g.check(not found, f"every split child has an amendment: {found[:3]}")
    scratch = g.scratch("rdct-amend-")
    req = scratch / "datamodel" / "requirements"
    (req / "amendments").mkdir(parents=True)
    (req / "records.yaml").write_text(
        "metadata:\n  product: SG\n  category: test\n  version: 1.0.0\n  last_updated: '2026-12-13'\n"
        "requirements:\n- id: SG-TEST-ALPHA-001.1\n  statement: The test shall hold one child.\n")
    bad = c.amendment_findings(scratch)
    g.check(any(line.startswith("AMEND-MISSING") for line in bad),
            f"a split child with no amendment fails: {bad[:2]}")


@case
def usecase_map(g: Gate) -> None:
    import rdct_usecases as ru

    found = ru.map_errors()
    g.check(not found, f"the use-case map covers every story and header: {found[:3]}")
    bad = ru.map_errors(g.root / "test/fixtures/usecase_map/bad.yaml")
    g.check(any(line.startswith("UC-MAP-ID") for line in bad),
            f"a map row with an absent use case fails: {bad[:2]}")


@case
def design_touched(g: Gate) -> None:
    import rdct_design as rd

    good = rd.touched_findings(g.root, ["specs/055-rdct-upgrade/spec.md"])
    g.check(not good, f"a touched area with block and flow views passes: {good[:2]}")
    scratch = g.scratch("rdct-touched-")
    (scratch / "datamodel/views").mkdir(parents=True, exist_ok=True)
    bad = rd.touched_findings(scratch, ["specs/055-rdct-upgrade/spec.md"])
    g.check(any(line.startswith("DESIGN-TOUCHED") for line in bad),
            f"a touched area with no view fails: {bad[:2]}")


@case
def design_area_coverage(g: Gate) -> None:
    import rdct_design as rd

    found = [line for line in rd.errors() if line.startswith("DESIGN-COVERAGE")]
    g.check(not found, f"the design check reports no uncovered record: {found[:3]}")
    g.check(rd.AREA_LAYERS.get("counters") == {"CNT"},
            "the counters layer carries the CNT prefix")

    scratch = g.scratch("rdct-area-coverage-")
    try:
        requirements = scratch / "datamodel/requirements/program"
        requirements.mkdir(parents=True)
        (requirements / "blocks.yaml").write_text(
            "metadata:\n  product: SG\n  category: program\n  version: 1.0.0\n"
            "  last_updated: '2026-12-13'\nrequirements:\n"
            "- id: SG-BLK-CNT-001\n  tier: block\n  area: program\n  component: blocks\n"
            "  type: functional\n  ears_pattern: ubiquitous\n"
            "  statement: The repository shall provide the component requirements for counters.\n"
            "  verification:\n    method: script_gate\n    criteria: The block is named.\n"
            "    deciding: case:gate::one\n  relationships:\n    verified_by:\n    - case:gate::one\n"
            "- id: SG-PROG-CNT-001\n  tier: architecture\n  area: program\n  component: architecture\n"
            "  type: functional\n  ears_pattern: ubiquitous\n"
            "  statement: The library shall resolve a device limit through one seam.\n"
            "  verification:\n    method: script_gate\n    criteria: The seam is named.\n"
            "    deciding: case:gate::one\n  relationships:\n    verified_by:\n    - case:gate::one\n",
            encoding="utf-8")
        views = scratch / "datamodel/views/counters"
        views.mkdir(parents=True)
        (views / "diagrams.yaml").write_text(
            "views:\n- id: view:datamodel/views/counters/flow.puml\n  kind: flow\n"
            "  source: datamodel/views/counters/flow.puml\n  provenance: source\n"
            "  requirements:\n  - SG-PROG-CNT-001\n", encoding="utf-8")
        (scratch / "probe.hpp").write_text("int probe();\n", encoding="utf-8")
        (views / "flow.puml").write_text(
            "@startuml\n!include puml_lib/styles/style.puml\n"
            + "".join(f"participant {name}\n" for name in "abcdef")
            + "' Source: specs/055\n' Code: probe.hpp\n@enduml\n", encoding="utf-8")
        lines = [line for line in rd.errors(scratch) if line.startswith("DESIGN-COVERAGE")]
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    g.check(len(lines) == 1, f"one omitted block is reported once: {lines}")
    g.check(bool(lines) and "SG-BLK-CNT-001" in lines[0],
            f"the coverage line names the omitted block: {lines[:1]}")

    build = g.scratch("rdct-area-matrix-")
    try:
        result = g.run_rdct(["build"], build)
        g.check(result.returncode == 0, f"the database builds: {result.stderr[-200:]}")
        matrix = g.run_rdct(["matrix", "--format", "json"], build)
        g.check(matrix.returncode == 0, f"the matrix writes: {matrix.stderr[-200:]}")
        trace = json.loads((build / "generated/rdct/traceability.json").read_text(encoding="utf-8"))
        rows = {row["id"]: row for row in trace}
        for rid in ("SG-BLK-CNT-001", "SG-PROG-CNT-001"):
            row = rows.get(rid) or {}
            g.check(bool(row.get("design_views")), f"{rid} names a design view")
            g.check(bool(row.get("design_rationale")), f"{rid} names a design rationale")
    finally:
        shutil.rmtree(build, ignore_errors=True)


def _roots_scratch(g: Gate, rel: str, prefix: str) -> Path:
    import yaml

    scratch = g.scratch(prefix)
    path = scratch / "datamodel/requirements" / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("id: SG-PROBE-001\n", encoding="utf-8")
    (scratch / "datamodel/requirements/roots.yaml").write_text(
        yaml.safe_dump({"roots": []}), encoding="utf-8",
    )
    return scratch


@case
def roots_usecases(g: Gate) -> None:
    import rdct_common as c
    import rdct_hierarchy as rh

    scratch = _roots_scratch(g, "usecases/probe.yaml", "rdct-roots-usecases-")
    saved_root, saved_requirements, saved_cache = c.ROOT, c.REQUIREMENTS, c._TEST_CACHE
    try:
        c.ROOT, c.REQUIREMENTS = scratch, scratch / "datamodel/requirements"
        c._TEST_CACHE = None
        missing = rh.errors()
        (scratch / "datamodel/requirements/roots.yaml").write_text(
            "roots:\n- datamodel/requirements/usecases/probe.yaml\n", encoding="utf-8",
        )
        listed = rh.errors()
    finally:
        c.ROOT, c.REQUIREMENTS, c._TEST_CACHE = saved_root, saved_requirements, saved_cache
        shutil.rmtree(scratch, ignore_errors=True)
    g.check(any(line.startswith("ROOTS-MISSING") and "usecases/probe.yaml" in line
                for line in missing), f"an unlisted usecase file is reported: {missing[:3]}")
    g.check(not any(line.startswith("ROOTS-MISSING") and "usecases/probe.yaml" in line
                    for line in listed), f"the listed usecase file passes: {listed[:3]}")


@case
def roots_requirements(g: Gate) -> None:
    import rdct_common as c
    import rdct_hierarchy as rh

    scratch = _roots_scratch(g, "foundation/probe.yaml", "rdct-roots-requirements-")
    saved_root, saved_requirements, saved_cache = c.ROOT, c.REQUIREMENTS, c._TEST_CACHE
    try:
        c.ROOT, c.REQUIREMENTS = scratch, scratch / "datamodel/requirements"
        c._TEST_CACHE = None
        missing = rh.errors()
        (scratch / "datamodel/requirements/roots.yaml").write_text(
            "roots:\n- datamodel/requirements/foundation/probe.yaml\n", encoding="utf-8",
        )
        listed = rh.errors()
    finally:
        c.ROOT, c.REQUIREMENTS, c._TEST_CACHE = saved_root, saved_requirements, saved_cache
        shutil.rmtree(scratch, ignore_errors=True)
    g.check(any(line.startswith("ROOTS-MISSING") and "foundation/probe.yaml" in line
                for line in missing), f"an unlisted requirement file is reported: {missing[:3]}")
    g.check(not any(line.startswith("ROOTS-MISSING") and "foundation/probe.yaml" in line
                    for line in listed), f"the listed requirement file passes: {listed[:3]}")


@case
def baseline_no_pin(g: Gate) -> None:
    import rdct_pins as rp

    found = rp.errors(g.root)
    g.check(not found, f"no baseline or pin file exists: {found[:3]}")


@case
def baseline_zero_tolerance(g: Gate) -> None:
    import rdct_baseline as rb

    saved = rb.collect_for
    try:
        rb.collect_for = lambda prefix: []
        status = rb.main(["--check"])
        g.check(status == 0, "the check exits zero on an empty error list")
        rb.collect_for = lambda prefix: ["REQ-SCRATCH-001: a scratch error"]
        status = rb.main(["--check"])
        g.check(status == 1, "the check exits one on a present error")
    finally:
        rb.collect_for = saved


@case
def gate_prose(g: Gate) -> None:
    import rdct_prose as rp

    found = rp.check_text("requirement SG-SCRATCH-001", "A statement with an em dash \u2014 inside.")
    codes = {line.split()[0] for line in found}
    g.check("PROSE-EM" in codes, f"the prose check reports an em dash: {sorted(codes)}")
    found = rp.check_text("requirement SG-SCRATCH-001", "The gate shall very often check the record.")
    codes = {line.split()[0] for line in found}
    g.check("PROSE-WORD" in codes, f"the prose check reports a banned word: {sorted(codes)}")


@case
def docs_constitution(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    g.check("rdct-gate" in text, "the constitution names rdct-gate")
    g.check("registry is the authority" in text, "the constitution names the registry authority")
    flat = re.sub(r"\s+", " ", text)
    g.check("is the single source of truth (SSOT) for requirements" in flat,
            "the constitution names the datamodel as the SSOT for requirements")
    g.check("No spec, plan, task, use case, code comment, test, ticket, or document is the SSOT for requirements" in flat,
            "the constitution forbids another SSOT for requirements")
    g.check("ALL requirements MUST be recorded in `datamodel/requirements/` as structured, programmatic EARS records" in flat,
            "the constitution requires every requirement in the datamodel store")
    g.check("Spec Kit may generate requirement text" in flat,
            "the constitution allows Spec Kit requirement generation")
    g.check("Presence in the store defines a requirement" in flat,
            "the constitution defines a requirement by presence in the store")
    g.check("Requirements track no state" in flat,
            "the constitution states that requirements track no state")
    g.check("The store holds no approval or charter ledger" in flat,
            "the constitution forbids requirement state ledgers")
    g.check("assigns the area and category" in flat,
            "the constitution assigns area and category by directory path")
    g.check("record `area` and `component` mirror the path" in flat,
            "the constitution makes record fields mirror the path")
    g.check("RDCT (Requirements, Design, Code, Test)" in flat,
            "the constitution names RDCT as the process")
    g.check("The RDCT database built from `datamodel/` with `rdct_db` through CMake is the first step of every top-level CMake operation on speedgun and is always built" in flat,
            "the constitution makes the RDCT database the first build step")
    g.check("Requirements and design are read through RDCT database commands" in flat,
            "the constitution routes requirement reads through the database")
    g.check("Raw requirement YAML is storage input and is not a query surface" in flat,
            "the constitution forbids raw YAML queries")
    g.check("Every requirement names one deciding test case and up to two supporting cases" in flat,
            "the constitution requires a test suite per requirement")
    g.check("`rdct verify-run` and `rdct coverage --require 100` read the CTest JUnit report" in flat,
            "the constitution checks delivery through the CTest run")
    for rel in ("datamodel/requirements/AGENTS.md", "datamodel/views/AGENTS.md",
                "datamodel/design_rationale/AGENTS.md", "docs/pages/rdct.md"):
        exists = (g.root / rel).is_file()
        g.check(exists, f"{rel} exists")
        if not exists:
            continue
        g.check("single source of truth (SSOT) for requirements"
                in re.sub(r"\s+", " ", g.read(rel)),
                f"{rel} names the requirements store as the SSOT")
    agents = g.read("datamodel/requirements/AGENTS.md")
    g.check("structured EARS record" in agents,
            "the requirements AGENTS file names structured EARS records")
    g.check("Requirements track no state" in agents,
            "the requirements AGENTS file states that requirements track no state")
    g.check("Presence in the store defines a requirement" in agents,
            "the requirements AGENTS file defines a requirement by presence")
    rdct_page = g.read("docs/pages/rdct.md")
    g.check("RDCT (Requirements, Design, Code, Test)" in rdct_page,
            "the RDCT page names the RDCT process")
    g.check("Requirements track no state" in rdct_page,
            "the RDCT page states that requirements track no state")
    g.check("Presence in the store defines a requirement" in rdct_page,
            "the RDCT page defines a requirement by presence")


@case
def docs_spec_template(g: Gate) -> None:
    text = g.read(".specify/templates/spec-template.md")
    g.check("Do not add FR bullets" in text, "the template tells authors to omit FR bullets")
    bullets = [line for line in text.splitlines() if re.match(r"^\s*-\s*\*\*FR-", line)]
    g.check(not bullets, f"the template holds no FR bullet: {bullets[:2]}")


@case
def store_feature_records(g: Gate) -> None:
    import rdct_common as c

    records = [rec for rec in c.all_requirements() if rec.get("_file") == "datamodel/requirements/rdct/requirements.yaml"]
    g.check(bool(records), "the rdct requirements file holds records")
    spec = g.read("specs/055-rdct-upgrade/spec.md")
    bullets = [line for line in spec.splitlines() if re.match(r"^\s*-\s*\*\*FR-", line)]
    g.check(not bullets, "the feature spec holds no FR bullet")


@case
def store_usecase_location(g: Gate) -> None:
    import rdct_common as c

    usecases = c.all_usecases()
    g.check(bool(usecases), "the store holds use cases")
    g.check(
        all(str(rec.get("_file", "")).startswith("datamodel/requirements/usecases/") for rec in usecases),
        "every use case file is under datamodel/requirements/usecases",
    )


@case
def design_view_location(g: Gate) -> None:
    import rdct_design as rd

    empty = g.scratch("rdct-views-empty-")
    area = empty / "datamodel/views/probe"
    area.mkdir(parents=True)
    (empty / "probe.hpp").write_text("int probe();\n", encoding="utf-8")
    try:
        empty_found = rd.errors(empty)
        (area / "diagrams.yaml").write_text(
            "views:\n- id: probe\n  source: datamodel/views/probe/probe.puml\n"
            "  requirements: []\n  kind: probe\n", encoding="utf-8",
        )
        (area / "probe.puml").write_text(
            "@startuml\n" + "".join(f"participant {name}\n" for name in "abcdef")
            + "' Source: specs/055\n' Code: probe.hpp\n", encoding="utf-8",
        )
        kept_found = rd.errors(empty)
    finally:
        shutil.rmtree(empty, ignore_errors=True)
    g.check(any(line.startswith("DESIGN-EMPTY") and "diagrams.yaml" in line for line in empty_found),
            f"an area without a manifest is reported: {empty_found[:2]}")
    g.check(not any(line.startswith("DESIGN-EMPTY") for line in kept_found),
            f"the manifest makes the view visible: {kept_found[:2]}")


@case
def store_no_state(g: Gate) -> None:
    import rdct_common as c
    import rdct_validate as rv
    from jsonschema.validators import Draft202012Validator

    records = c.all_requirements()
    g.check(bool(records), "the store holds requirement records")
    state_keys = set(rv.STATE_FIELDS)
    found = [(rec.get("id"), key) for rec in records for key in state_keys if key in rec]
    g.check(not found, f"no requirement carries a state field: {found[:3]}")
    g.check(not (c.REQUIREMENTS / "approval_ledger.yaml").exists(), "the store holds no approval ledger")
    g.check(not (c.REQUIREMENTS / "charter_ledger.yaml").exists(), "the store holds no charter ledger")
    bad_paths = []
    for rec in records:
        rel = str(rec.get("_file", ""))
        prefix = "datamodel/requirements/"
        if not rel.startswith(prefix):
            continue
        parts = rel[len(prefix):].split("/")
        if len(parts) < 2:
            continue
        area, category = parts[-2], Path(parts[-1]).stem
        if rec.get("area") != area or rec.get("component") != category:
            bad_paths.append((rec.get("id"), rec.get("area"), rec.get("component"), area, category))
    g.check(not bad_paths, f"the directory path assigns area and category: {bad_paths[:3]}")
    bad_categories = []
    for path in sorted(c.REQUIREMENTS.rglob("*.yaml")):
        data = c.load_yaml(path)
        if isinstance(data, dict) and "requirements" in data and "metadata" in data:
            if (data.get("metadata") or {}).get("category") != path.stem:
                bad_categories.append(path.relative_to(c.ROOT).as_posix())
    g.check(not bad_categories, f"each metadata category matches its directory file name: {bad_categories[:3]}")
    schema = json.loads(g.read("datamodel/schemas/requirement.schema.json"))
    data = json.loads(json.dumps({"metadata": {"product": "SG", "category": "scratch", "version": "1.0.0", "last_updated": "2026-12-24"}, "requirements": [{
        "id": "SG-SCRATCH-001", "tier": "block", "area": "scratch", "component": "scratch",
        "type": "functional", "ears_pattern": "ubiquitous",
        "statement": "The repository shall hold one scratch record.",
        "verification": {"method": "test", "criteria": "The scratch record exists.",
                         "deciding": "case:scratch::one"},
        "relationships": {"verified_by": ["case:scratch::one"]},
        "status": "approved",
    }]}))
    errors = list(Draft202012Validator(schema).iter_errors(data))
    g.check(any("status" in error.message for error in errors),
            f"the schema rejects a status field: {[e.message for e in errors][:2]}")
    record = data["requirements"][0]
    saved_records, saved_tests = rv.c.all_requirements, rv.c.all_tests
    rv.c.all_requirements, rv.c.all_tests = (lambda: [record]), (lambda: [])
    try:
        findings = rv.errors()
    finally:
        rv.c.all_requirements, rv.c.all_tests = saved_records, saved_tests
    g.check(any(line.startswith("REQ-STATE") for line in findings),
            f"the validator reports REQ-STATE: {findings[-3:]}")
    path_record = {key: value for key, value in record.items() if key != "status"}
    for rel, area, component, token in (
        ("datamodel/requirements/docs/execution.yaml", "harness", "execution", "area"),
        ("datamodel/requirements/harness/wrong.yaml", "harness", "execution", "component"),
    ):
        probe = dict(path_record)
        probe["_file"] = rel
        probe["area"] = area
        probe["component"] = component
        rv.c.all_requirements, rv.c.all_tests = (lambda probe=probe: [probe]), (lambda: [])
        try:
            found = rv.errors()
        finally:
            rv.c.all_requirements, rv.c.all_tests = saved_records, saved_tests
        g.check(any(line.startswith("REQ-PATH") and token in line for line in found),
                f"the validator reports REQ-PATH for {token}: {found[-3:]}")


@case
def coverage_tool_failure(g: Gate) -> None:
    gate = g.root / "tools/dbc/coverage_gate.sh"
    fake = g.root / "test/fixtures/coverage_gate/fake_lcov.sh"
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-tool-") as tmp:
        info = Path(tmp) / "trace.info"
        info.write_text("SF:source/tool.cpp\nDA:10,1\nend_of_record\n", encoding="utf-8")
        tool = Path(tmp) / "fake_tool.sh"
        tool.write_text("#!/usr/bin/env bash\nprintf 'lines.......: 100.0% (1 of 1 lines)\\nbranches....: no data found\\n'\nexit 3\n")
        tool.chmod(0o755)
        failed = subprocess.run(["bash", str(gate), str(info)], cwd=g.root,
                                env=dict(os.environ, LCOV=str(tool)), capture_output=True, text=True)
        bad = Path(tmp) / "gap.info"
        bad.write_text("SF:source/tool.cpp\nDA:10,0\nend_of_record\n", encoding="utf-8")
        short = subprocess.run(["bash", str(gate), str(bad)], cwd=g.root,
                               env=dict(os.environ, LCOV=str(fake)), capture_output=True, text=True)
    g.check(failed.returncode == 3, f"a refused read reports the tool failure: {failed.stdout[-200:]}")
    g.check(short.returncode == 1, f"a zero line remains a shortfall: {short.stdout[-200:]}")


@case
def coverage_branch_allowance(g: Gate) -> None:
    gate = g.root / "tools/dbc/coverage_gate.sh"
    fake = g.root / "test/fixtures/coverage_gate/fake_lcov_branches.sh"
    env = dict(os.environ, LCOV=str(fake))
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-branch-") as tmp:
        within = Path(tmp) / "within.info"
        over = Path(tmp) / "over.info"
        head = "SF:source/branch.cpp\nDA:10,1\n"
        within.write_text(head + "".join(f"BRDA:10,0,{i},{1 if i == 0 else 0}\n" for i in range(22)) + "end_of_record\n",
                          encoding="utf-8")
        over.write_text(head + "".join(f"BRDA:10,0,{i},0\n" for i in range(22)) + "end_of_record\n",
                        encoding="utf-8")
        accepted = subprocess.run(["bash", str(gate), str(within)], cwd=g.root, env=env,
                                  capture_output=True, text=True)
        refused = subprocess.run(["bash", str(gate), str(over)], cwd=g.root, env=env,
                                 capture_output=True, text=True)
    g.check(accepted.returncode == 0, f"21 missing branches stay within the allowance: {accepted.stdout[-200:]}")
    g.check(refused.returncode == 1, f"22 missing branches fail the gate: {refused.stdout[-200:]}")


@case
def coverage_gap_line(g: Gate) -> None:
    gate = g.root / "tools/dbc/coverage_gate.sh"
    fake = g.root / "test/fixtures/coverage_gate/fake_lcov.sh"
    env = dict(os.environ, LCOV=str(fake))
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-gap-") as tmp:
        bad = Path(tmp) / "bad.info"
        bad.write_text("SF:source/gap.cpp\nDA:10,0\nDA:11,1\nend_of_record\n", encoding="utf-8")
        refused = subprocess.run(["bash", str(gate), str(bad)], cwd=g.root, env=env,
                                 capture_output=True, text=True)
    g.check(refused.returncode == 1, f"the gate refuses one zero gap line: {refused.stdout[-200:]}")


@case
def coverage_switch_lines(g: Gate) -> None:
    gate = g.root / "tools/dbc/coverage_gate.sh"
    fake = g.root / "test/fixtures/coverage_gate/fake_lcov.sh"
    env = dict(os.environ, LCOV=str(fake))
    with tempfile.TemporaryDirectory(prefix="rdct-coverage-switch-") as tmp:
        bad = Path(tmp) / "bad.info"
        good = Path(tmp) / "good.info"
        bad.write_text("SF:source/switch.cpp\nDA:10,0\nDA:11,0\nend_of_record\n", encoding="utf-8")
        good.write_text("SF:source/switch.cpp\nDA:10,1\nDA:11,1\nend_of_record\n", encoding="utf-8")
        refused = subprocess.run(["bash", str(gate), str(bad)], cwd=g.root, env=env,
                                 capture_output=True, text=True)
        accepted = subprocess.run(["bash", str(gate), str(good)], cwd=g.root, env=env,
                                  capture_output=True, text=True)
    g.check(refused.returncode == 1, f"the gate refuses two zero switch lines: {refused.stdout[-200:]}")
    g.check(accepted.returncode == 0, f"the gate accepts the covered trace: {accepted.stdout[-200:]}")


@case
def coverage_reports(g: Gate) -> None:
    scratch = g.scratch("rdct-coverage-")
    try:
        directory = scratch / "datamodel/requirements"
        directory.mkdir(parents=True)
        (directory / "scratch.yaml").write_text(
            "metadata:\n  product: SG\n  category: scratch\n  version: 1.0.0\n"
            "  last_updated: '2026-12-08'\nrequirements:\n"
            "- id: SG-SCRATCH-001\n  tier: block\n  area: scratch\n  component: scratch\n"
            "  type: functional\n  ears_pattern: ubiquitous\n"
            "  statement: The repository shall hold one scratch record.\n"
            "  verification:\n    method: test\n    criteria: The scratch record exists.\n"
            "    deciding: case:gate::one\n  relationships:\n    verified_by:\n    - case:gate::one\n",
            encoding="utf-8",
        )
        (directory / "gate.txt").write_text("RDCT-CASE gate::one PASS\n", encoding="utf-8")
        (directory / "test_inventory.yaml").write_text(
            "tests:\n- id: gate\n  kind: ctest\n  path: datamodel/requirements/gate.txt\n"
            "  sources:\n  - datamodel/requirements/gate.txt\n  cases:\n  - one\n",
            encoding="utf-8",
        )
        junit = scratch / "ctest-junit.xml"
        junit.write_text(
            '<testsuites><testsuite name="gate"><testcase name="gate" status="passed">'
            '<system-out>RDCT-CASE gate::one PASS</system-out></testcase></testsuite></testsuites>',
            encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, str(g.root / "tools/rdct/rdct_verify_run.py"), "--junit", str(junit),
             "--data-root", str(scratch), "--skip-static", "--require", "100"],
            cwd=g.root, capture_output=True, text=True,
        )
        g.check(result.returncode == 0, f"the coverage check passes a complete run: {result.stdout[-300:]}")
        g.check("1/1 (100.0%)" in result.stdout, f"the coverage line holds the share: {result.stdout[-300:]}")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


@case
def store_no_spec_refs(g: Gate) -> None:
    import yaml

    pattern = re.compile(r"specs/\d|specs/055|\bFR-\d+|\bSC-\d+", re.I)

    def walk(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for item in value.values():
                yield from walk(item)
        elif isinstance(value, list):
            for item in value:
                yield from walk(item)

    hits = []
    for path in sorted((g.root / "datamodel/requirements").rglob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if any(pattern.search(text) for text in walk(data)):
            hits.append(path.relative_to(g.root).as_posix())
    g.check(not hits, f"no requirement field names a spec path or legacy id: {hits[:3]}")


ENV_HOOK = re.compile(r"\b(?:std::)?(?:secure_)?getenv\b")


def env_hook_hits(diff: str) -> list[str]:
    hits = []
    for line in diff.splitlines():
        if line.startswith("+") and not line.startswith("+++") and ENV_HOOK.search(line):
            hits.append(line)
    return hits


@case
def no_env_hooks(g: Gate) -> None:
    run = subprocess.run(["git", "diff", "origin/master...HEAD", "-U0", "--", "source", "include"],
                         cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, "git reads the source and include diff")
    g.check(not env_hook_hits(run.stdout), "the change adds no environment hook")
    g.check(not env_hook_hits("+int value = 1;\n"), "a clean fixture reports no hook")
    g.check(bool(env_hook_hits('+const char* value = std::getenv("NAME");\n')),
            "a planted environment hook is reported")


LANE_TERM = {
    step: tuple(re.compile(r"(?<![A-Za-z0-9_])" + re.escape(term) + r"(?![A-Za-z0-9_])", re.IGNORECASE)
                for term in terms)
    for step, terms in LANE_STEPS.items()
}
HEAD_SHA = re.compile(r"(?<![0-9A-Za-z])[0-9a-f]{7,40}(?![0-9A-Za-z])")
HEAD_MARK = re.compile(r"\b(?:head|sha|commit|round)\b", re.IGNORECASE)
HEAD_QUALIFIER = re.compile(
    r"\b(?:final|squashed|pushed|reviewed|current|this|base|previous|new|old)\b",
    re.IGNORECASE,
)
HEAD_ROUND = re.compile(
    r"\bround\s+(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b",
    re.IGNORECASE,
)
HEAD_FACT = re.compile(
    r"\b(?:zero|no|one|two|three|four|five|six|seven|eight|nine|ten|\d[\d,]*)\s+"
    r"(?:findings?|rows?|records?|markers?|lines?|branches?|tests?|cases?|files?|units?|"
    r"items?|entries?|gaps?|checks?|versions?)\b"
    r"|\bv?\d+\.\d+(?:\.\d+)?\b",
    re.IGNORECASE,
)
DURABLE_PIN = re.compile(
    r"\b(?:submodule commit|annotated tag|submodule pin|expects commit|tag `v)",
    re.IGNORECASE,
)

PRODUCT_PATHS = re.compile(
    r"(?<![A-Za-z0-9_])(?:source|include|tools|cmake|example|test|\.github)/"
    r"|(?<![A-Za-z0-9_])README\.md\b|(?<![A-Za-z0-9_])docs/",
    re.IGNORECASE,
)
CLI_OPTION = re.compile(r"(?<![A-Za-z0-9_-])--[A-Za-z0-9-]+")
EXIT_STATUS = re.compile(
    r"\b(?:exit\s+status|exit(?:\s+status)?\s*(?:code)?\s*(?:0|zero|non-zero|[1-9])"
    r"|status\s*(?:code)?\s*(?:0|zero|[1-9]))\b",
    re.IGNORECASE,
)
PRINTED_MESSAGE = re.compile(
    r"\b(?:prints?|printed|message|stdout|stderr|printf)\b", re.IGNORECASE)
PRODUCT_WORDS = {
    "library", "harness", "gate", "build", "report", "probe", "provider",
    "example", "check", "loop", "test",
    "libraries", "harnesses", "gates", "builds", "building", "built",
    "reports", "reporting", "reported", "probes", "probing", "probed",
    "providers", "examples", "checks", "checking", "checked", "loops",
    "tests", "testing", "tested",
}
PRODUCT_SUBJECT = re.compile(
    r"\b(?:workflow|concurrency|cancel-in-progress|cache|actions/cache|README|reference-table|"
    r"guide|drift|page-line|schema|properties|x-order|minor|assertion|writer|thread rule|"
    r"programmable-count|LCOV_EXCL|dbc\.hpp|simulation/marker(?:\.cpp)?|G-21|indentation|"
    r"file organisation|local style|naming|suppression|deviation|macOS|package manager|"
    r"package sets|declaration comment)\b",
    re.I,
)
TEMPLATE_REASONS = ("this row governs the lane step in which",
                    "process: the subject")


def word_sequence(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def longest_common_words(left: list[str], right: list[str]) -> int:
    best = 0
    for i, word in enumerate(left):
        for j, other in enumerate(right):
            if word != other:
                continue
            run = 0
            while i + run < len(left) and j + run < len(right) and left[i + run] == right[j + run]:
                run += 1
            best = max(best, run)
    return best


def head_evidence(statement: str) -> bool:
    """A one-time head row names a pinned head and a fact that holds only there."""
    if HEAD_SHA.search(statement) and DURABLE_PIN.search(statement):
        return False
    pinned = bool(HEAD_SHA.search(statement) or HEAD_ROUND.search(statement)
                  or re.search(r"\b(?:branch|head)\s+`?[\w./-]+`?", statement, re.I))
    return pinned and bool(HEAD_FACT.search(statement))


def process_row_issue(row: dict) -> str:
    step = row.get("lane_step")
    if step not in LANE_STEPS:
        return "lane_step"
    statement = str(row.get("statement", ""))
    reason = str(row.get("reason", ""))
    if not any(term.search(statement) for term in LANE_TERM[step]):
        return "lane subject"
    if PRODUCT_SUBJECT.search(statement):
        return "product subject"
    if step == "one_time_head":
        if HEAD_SHA.search(statement) and DURABLE_PIN.search(statement):
            return "durable pin"
        if not head_evidence(statement):
            return "head evidence"
    if PRODUCT_PATHS.search(statement):
        return "product path"
    options = set(CLI_OPTION.findall(statement))
    allowed = {"--force-with-lease"} if step == "push" else set()
    if options - allowed:
        return "CLI option"
    if EXIT_STATUS.search(statement):
        return "exit status"
    if PRINTED_MESSAGE.search(statement):
        return "printed message"
    if set(word_sequence(statement)) & PRODUCT_WORDS:
        return "product word"
    if not reason or any(part in reason.lower() for part in TEMPLATE_REASONS):
        return "reason template"
    if longest_common_words(word_sequence(statement), word_sequence(reason)) > 8:
        return "reason repeat"
    return ""


def process_rows(path: Path) -> list[dict]:
    import yaml

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data.get("requirements") or []


@case
def process_subjects(g: Gate) -> None:
    good = g.root / "test/fixtures/process_subjects/good.yaml"
    bad = g.root / "test/fixtures/process_subjects/bad.yaml"
    g.check(all(not process_row_issue(row) for row in process_rows(good)),
            "the good process fixture passes every lane rule")
    g.check(any(process_row_issue(row) for row in process_rows(bad)),
            "the bad process fixture names a lane rule")
    store = g.root / "specs/055-rdct-upgrade/process-requirements.yaml"
    if store.is_file():
        rows = process_rows(store)
        offenders = [(row.get("id"), process_row_issue(row)) for row in rows
                     if process_row_issue(row)]
        g.check(not offenders, f"the process store passes every lane rule: {offenders[:5]}")


@case
def sweep_claims(g: Gate) -> None:
    import rdct_sweep as rs

    good = g.root / "test/fixtures/sweep_claims/good"
    bad = g.root / "test/fixtures/sweep_claims/bad"
    g.check(not rs.coverage_claim_findings(good), "the good covering claim resolves to a store record")
    found = rs.coverage_claim_findings(bad)
    g.check(any(item[3] == "SG-NOPE-AREA-999" for item in found),
            "the bad covering claim fails the check")
    base = g.root / "test/fixtures/sweep_claims"
    g.check(not rs.moved_id_findings(good), "the good moved-ID table stands clean")
    dup = rs.moved_id_findings(base / "bad_dup")
    g.check(any(item[0] == "moved-duplicate" and item[1] == "SG-CNT-COLLECTION-044"
                for item in dup),
            f"a duplicated moved ID fails the check: {dup[:2]}")
    omitted = rs.moved_id_findings(base / "bad_omitted")
    g.check(any(item[0] == "moved-completeness" and item[1] == "SG-CNT-COLLECTION-999"
                for item in omitted),
            f"an omitted baseline moved ID fails the check: {omitted[:2]}")
    prose = rs.moved_id_findings(base / "bad_prose")
    g.check(any(item[0] == "moved-prose" for item in prose),
            f"prose in a claim column fails the check: {prose[:2]}")
    # The eight disposition classes, one fixture each.
    for name, cls, rid in (
        ("bad_blank_superseded_unknown", "moved-superseded", "SG-CNT-COLLECTION-996"),
        ("bad_pair", "moved-superseded", "SG-CNT-COLLECTION-995"),
        ("bad_wrong_disposition", "moved-active", "SG-CNT-COLLECTION-998"),
        ("bad_mapped_blank", "moved-mapped", "SG-CNT-COLLECTION-994"),
        ("bad_suffix_token", "moved-case", "SG-CNT-COLLECTION-044"),
        ("bad_empty_deciding", "moved-active", "SG-CNT-COLLECTION-044"),
        ("bad_trimmed", "moved-completeness", "SG-CNT-COLLECTION-990"),
    ):
        found = rs.moved_id_findings(base / name)
        g.check(any(item[0] == cls and item[1] == rid for item in found),
                f"{name} fails the check: {found[:3]}")
    g.check(any(item[0] == "moved-baseline"
                for item in rs.moved_id_findings(base / "bad_missing_baseline")),
            "a missing baseline fails the check")
    g.check(any(item[0] == "moved-baseline-drift" and item[1] == "SG-CNT-COLLECTION-990"
                for item in rs.moved_id_findings(base / "bad_trimmed")),
            "trimmed-both-sides still fails through the expected population")


@case
def deciding_named(g: Gate) -> None:
    import rdct_deciding as rd

    scratch = g.scratch("rdct-deciding-")
    try:
        directory = scratch / "datamodel/requirements"
        directory.mkdir(parents=True)
        (directory / "gate.txt").write_text("RDCT-CASE gate::one PASS\n", encoding="utf-8")
        (directory / "test_inventory.yaml").write_text(
            "tests:\n- id: gate\n  kind: ctest\n  path: datamodel/requirements/gate.txt\n"
            "  sources:\n  - datamodel/requirements/gate.txt\n  cases:\n  - one\n",
            encoding="utf-8",
        )
        good = ("- id: SG-SCRATCH-001\n  tier: block\n  area: scratch\n  component: scratch\n"
                "  type: functional\n  ears_pattern: ubiquitous\n"
                "  statement: The repository shall hold one scratch record.\n"
                "  verification:\n    method: test\n    criteria: The scratch record exists.\n"
                "    deciding: case:gate::one\n  relationships:\n    verified_by:\n    - case:gate::one\n")
        bad = ("- id: SG-SCRATCH-002\n  tier: block\n  area: scratch\n  component: scratch\n"
               "  type: functional\n  ears_pattern: ubiquitous\n"
               "  statement: The repository shall hold one more record.\n"
               "  verification:\n    method: test\n    criteria: The second record exists.\n"
               "  relationships:\n    verified_by: []\n")
        (directory / "store.yaml").write_text(
            "metadata:\n  product: SG\n  category: scratch\n  version: 1.0.0\n"
            "  last_updated: '2026-12-08'\nrequirements:\n" + good + bad,
            encoding="utf-8",
        )
        found = rd.errors(scratch)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    g.check(any("SG-SCRATCH-002" in line and line.startswith("DECIDING-MISSING") for line in found),
            f"the static check reports the missing deciding case: {found[:3]}")
    g.check(not any("SG-SCRATCH-001" in line and line.startswith("DECIDING-MISSING") for line in found),
            "the static check accepts the named deciding case")
    import rdct_common as c

    records = c.all_requirements()
    g.check(bool(records), "the store holds requirement records")
    tests = {t["id"]: t for t in c.all_tests()}
    bad = []
    for rec in records:
        rid = rec.get("id")
        deciding = (rec.get("verification") or {}).get("deciding")
        verified = (rec.get("relationships") or {}).get("verified_by") or []
        if not deciding or not str(deciding).startswith("case:"):
            bad.append((rid, "deciding"))
            continue
        if not verified or verified[0] != deciding:
            bad.append((rid, "order"))
            continue
        if len(verified) > 3:
            bad.append((rid, "size"))
            continue
        for item in verified:
            if not str(item).startswith("case:") or "::" not in str(item):
                bad.append((rid, "form", item))
                break
            ctest, case = str(item)[len("case:"):].split("::", 1)
            entry = tests.get(ctest)
            if entry is None or case not in (entry.get("cases") or []):
                bad.append((rid, "inventory", item))
                break
    g.check(not bad, f"every requirement carries a valid test suite: {bad[:3]}")
    import rdct_validate as rv

    def suite_record(rid: str, suite: list[str]) -> dict:
        return {
            "id": rid, "tier": "block", "area": "scratch", "component": "scratch",
            "type": "functional", "ears_pattern": "ubiquitous",
            "statement": "The repository shall hold one scratch record.",
            "verification": {"method": "test", "criteria": "The scratch record exists.",
                             "deciding": "case:gate::one"},
            "relationships": {"verified_by": suite},
        }

    saved_records, saved_tests = rv.c.all_requirements, rv.c.all_tests
    for rid, suite, what in (
        ("SG-SCRATCH-003", ["case:gate::two", "case:gate::one"], "the deciding case second"),
        ("SG-SCRATCH-004", ["case:gate::one", "case:gate::two", "case:gate::three",
                            "case:gate::four"], "four cases"),
    ):
        probe = suite_record(rid, suite)
        rv.c.all_requirements, rv.c.all_tests = (lambda probe=probe: [probe]), (lambda: [])
        try:
            found = rv.errors()
        finally:
            rv.c.all_requirements, rv.c.all_tests = saved_records, saved_tests
        g.check(any(line.startswith("REQ-SUITE") and rid in line for line in found),
                f"the validator reports REQ-SUITE for {what}: {found[-3:]}")


@case
def inventory_names(g: Gate) -> None:
    import rdct_inventory as ri

    run = subprocess.run(
        [sys.executable, str(g.root / "tools/rdct/rdct_inventory.py"), "--check",
         "--build-dir", str(g.binary)],
        cwd=g.root, capture_output=True, text=True)
    g.check(run.returncode == 0, f"the live name set is complete: {run.stdout[-300:]}")
    live = ri.ctest_names(str(g.binary))
    scratch = g.scratch("rdct-inventory-")
    try:
        dropped = live[0]
        fixture = scratch / "inventory.yaml"
        fixture.write_text(
            __import__("yaml").safe_dump({"tests": [
                {"id": name, "kind": "ctest", "path": "", "sources": [], "cases": []}
                for name in live if name != dropped]}), encoding="utf-8")
        short = subprocess.run(
            [sys.executable, str(g.root / "tools/rdct/rdct_inventory.py"), "--check",
             "--inventory", str(fixture), "--build-dir", str(g.binary)],
            cwd=g.root, capture_output=True, text=True)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    g.check(short.returncode == 1, f"the short inventory exits 1: {short.stdout[-300:]}")
    g.check(dropped in short.stdout, f"the short inventory names {dropped}: {short.stdout[-300:]}")


@case
def gate_word_cap(g: Gate) -> None:
    import check_ears as ce
    import yaml

    schema_dir = g.root / "datamodel" / "schemas"
    grammar, validator, patterns, _examples = ce.load(schema_dir)
    systems = set((yaml.safe_load((g.root / "datamodel/requirements/systems.yaml").read_text(encoding="utf-8")) or {}).get("systems", []))
    tightened, vocabulary = grammar["local_tightening"], grammar["vocabulary"]
    rules = {
        "alias": vocabulary["aliases"],
        "modal": re.compile(r"\b(" + "|".join(map(re.escape, tightened["forbidden_modalities"])) + r")\b", re.I),
        "vague": re.compile(r"\b(" + "|".join(map(re.escape, vocabulary["ambiguous_words"])) + r")\b", re.I),
        "phrase": re.compile("|".join(map(re.escape, vocabulary["ambiguous_phrases"])), re.I),
    }
    statement = "The gate shall " + " ".join(["check"] * 26) + " the record."
    record = {"id": "SG-SCRATCH-001", "tier": "microarchitecture", "area": "scratch",
              "component": "scratch", "type": "functional", "ears_pattern": "ubiquitous",
              "statement": statement,
              "verification": {"method": "test", "criteria": "A scratch case asserts the record.",
                               "deciding": "case:scratch::one"},
              "relationships": {"verified_by": ["case:scratch::one"]}}
    found = ce.lint(record, grammar, validator, patterns, systems, rules)
    g.check(any(line.startswith("EARS-WORD") for line in found), f"the EARS checker reports a word cap: {found[:3]}")



@case
def usecase_backlink(g: Gate) -> None:
    import rdct_common as c
    import rdct_usecases as ru

    requirement = {"id": "SG-SCRATCH-001", "relationships": {"usecases": ["SG-SCRATCH-UC-001"]}}
    linked = {"id": "SG-SCRATCH-UC-001", "relationships": {"satisfies_requirements": ["SG-SCRATCH-001"]}}
    broken = {"id": "SG-SCRATCH-UC-001", "relationships": {"satisfies_requirements": []}}
    saved_usecases, saved_records = ru.c.all_usecases, ru.c.all_requirements
    try:
        ru.c.all_usecases, ru.c.all_requirements = (lambda: [linked]), (lambda: [requirement])
        clean = ru.errors()
        ru.c.all_usecases, ru.c.all_requirements = (lambda: [broken]), (lambda: [requirement])
        drifted = ru.errors()
    finally:
        ru.c.all_usecases, ru.c.all_requirements = saved_usecases, saved_records
    g.check(not any(line.startswith("UC-LINK") for line in clean),
            f"the linked use case passes the back-link check: {clean[:2]}")
    g.check(any(line.startswith("UC-LINK") and "SG-SCRATCH-001" in line for line in drifted),
            f"the missing back link names the requirement: {drifted[:3]}")


@case
def parity_register(g: Gate) -> None:
    import rdct_parity

    rows = rdct_parity.load()
    g.check(len(rows) == 1878, f"the register holds 1878 source FR IDs, got {len(rows)}")
    g.check(not rdct_parity.findings(), f"every register row resolves: {rdct_parity.findings()[:2]}")
    bad = g.root / "test/fixtures/parity/bad/record-resolutions.yaml"
    found = rdct_parity.findings(bad)
    g.check(any("PARITY-UNKNOWN" in line for line in found),
            f"a register row with an absent record fails: {found[:2]}")


@case
def deciding_shared(g: Gate) -> None:
    import rdct_deciding as rd

    fixtures = g.root / "tools/rdct/fixtures/deciding"
    good = rd.errors(fixtures / "good_shared")
    g.check(not good, f"the good shared fixture passes: {good[:2]}")
    for name, token in (("bad_shared_case", "SHARED-CASE-UNKNOWN"),
                        ("bad_shared_record", "SHARED-RECORD-UNKNOWN"),
                        ("bad_shared_orphan", "CASE-ORPHAN")):
        found = rd.errors(fixtures / name)
        g.check(any(token in line for line in found),
                f"the {name} fixture reports {token}: {found[:2]}")



@case
def lost_clauses_report(g: Gate) -> None:
    fixture_root = g.root / "tools/rdct/fixtures/lost_clauses"
    outputs = {}
    for name in ("good", "bad_normative_lost", "bad_provenance_lost", "named_cases"):
        directory = fixture_root / name
        proc = subprocess.run(
            [sys.executable, str(g.root / "tools/rdct/rdct_lost_clauses.py"),
             "--data-root", str(directory)],
            cwd=g.root, capture_output=True, text=True)
        g.check(proc.returncode == 0, f"{name} tool exits 0, got {proc.returncode}: {proc.stderr[-200:]}")
        expected = (directory / "expected.txt").read_text(encoding="utf-8")
        g.check(proc.stdout == expected, f"{name} output matches expected.txt")
        outputs[name] = proc.stdout
    g.check("STATUS=LOST" not in outputs["good"], "good fixture has no LOST line")
    g.check('CLAUSE-AUDIT SG-SCRATCH-001 UNIT=1 CLASS=NORMATIVE STATUS=LOST '
            'OLD="The tool keeps the second line."' in outputs["bad_normative_lost"],
            "bad_normative_lost reports the exact normative LOST line")
    g.check('CLAUSE-AUDIT SG-SCRATCH-001 UNIT=1 CLASS=PROVENANCE-RATIONALE STATUS=LOST '
            'OLD="The candidate was rejected because it printed another value."'
            in outputs["bad_provenance_lost"],
            "bad_provenance_lost reports the exact provenance-rationale LOST line")
    named = outputs["named_cases"]
    for rid in ("SG-HARN-REPORTING-185", "SG-HARN-EXECUTION-356",
                "SG-HARN-TOPOLOGY-036", "SG-HARN-EXECUTION-546"):
        g.check(f"CLAUSE-AUDIT {rid} " in named, f"named_cases reports {rid}")
    g.check('CLAUSE-AUDIT SG-HARN-EXECUTION-356 UNIT=3 CLASS=NORMATIVE STATUS=DISPOSED'
            in named, "356 attribution clause is disposed, not lost")
    g.check('CLAUSE-AUDIT SG-HARN-TOPOLOGY-036 UNIT=9 CLASS=NORMATIVE STATUS=DISPOSED'
            in named, "036 process-mask clause is disposed, not lost")
    g.check('CLAUSE-AUDIT SG-HARN-EXECUTION-546 UNIT=1 CLASS=NORMATIVE STATUS=DISPOSED'
            in named, "546 time clause is disposed, not lost")
    g.check('CLAUSE-AUDIT SG-HARN-EXECUTION-546 UNIT=2 CLASS=NORMATIVE STATUS=DISPOSED'
            in named, "546 no-cpu clause is disposed, not lost")

def main(argv: list[str]) -> int:
    global BUILD_DIR
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    binary = Path(argv[2]).resolve() if len(argv) > 2 else root / "build"
    BUILD_DIR = binary
    sys.path.insert(0, str(root / "tools" / "rdct"))
    import rdct_case_py as rc

    gate = Gate(root, binary)
    failed = False
    for fn in CASES:
        token = f"{ENTRY}::{fn.__name__}"
        rc.begin(token)
        before = gate.failures
        try:
            fn(gate)
        except Exception as exc:  # noqa: BLE001
            gate.failures += 1
            print(f"  exception: {exc}")
        if gate.failures == before:
            rc.passed(token)
        else:
            failed = True
            rc.failed(token)
    print(f"{ENTRY}: {len(CASES)} cases, {gate.failures} assertion failures")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
