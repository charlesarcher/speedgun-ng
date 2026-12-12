#!/usr/bin/env python3
"""Script gate for the RDCT tool and store records.

Each case asserts one behavior the rdct records state and prints RDCT-CASE
lines. Cases that inspect the store read the checked-in files; cases that
exercise a tool call it in a scratch build directory.

# RDCT-CASE rdct_store_gate::store_records_root
# RDCT-CASE rdct_store_gate::schema_requirement_records
# RDCT-CASE rdct_store_gate::schema_usecase_records
# RDCT-CASE rdct_store_gate::schema_design_views
# RDCT-CASE rdct_store_gate::schema_design_rationale
# RDCT-CASE rdct_store_gate::schema_test_inventory
# RDCT-CASE rdct_store_gate::schema_unknown_field
# RDCT-CASE rdct_store_gate::ids_unique
# RDCT-CASE rdct_store_gate::ids_split_children
# RDCT-CASE rdct_store_gate::database_build
# RDCT-CASE rdct_store_gate::database_tables
# RDCT-CASE rdct_store_gate::database_full_text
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
# RDCT-CASE rdct_store_gate::approval_four_answers
# RDCT-CASE rdct_store_gate::coverage_tool_failure
# RDCT-CASE rdct_store_gate::coverage_branch_allowance
# RDCT-CASE rdct_store_gate::coverage_gap_line
# RDCT-CASE rdct_store_gate::coverage_switch_lines
# RDCT-CASE rdct_store_gate::coverage_reports
# RDCT-CASE rdct_store_gate::store_no_spec_refs
# RDCT-CASE rdct_store_gate::deciding_named
# RDCT-CASE rdct_store_gate::process_subjects
# RDCT-CASE rdct_store_gate::gate_word_cap
# RDCT-CASE rdct_store_gate::usecase_backlink

Exit 0 when every case passes, 1 otherwise.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ENTRY = "rdct_store_gate"
CASES: list = []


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
    schema_file(g, "requirement.schema.json", "requirements")


@case
def schema_usecase_records(g: Gate) -> None:
    schema_file(g, "usecase.schema.json", "usecases")


@case
def schema_design_views(g: Gate) -> None:
    schema_file(g, "design-view.schema.json", "views")


@case
def schema_design_rationale(g: Gate) -> None:
    schema_file(g, "design-rationale.schema.json", "rationale")


@case
def schema_test_inventory(g: Gate) -> None:
    schema_file(g, "test-inventory.schema.json", "tests")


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
    g.check("add_custom_target(rdct_db ALL" in g.read("cmake/rdct.cmake"), "the default build carries rdct_db")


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
        connection.close()
        for table in ("requirements", "use_cases", "design_views", "design_rationale", "test_cases", "baseline_errors"):
            g.check(table in names, f"the database holds {table}")
        g.check(count > 0, "the database holds requirement rows")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


@case
def database_full_text(g: Gate) -> None:
    scratch = g.scratch("rdct-database-query-")
    try:
        result = g.run_rdct(["query", "--q", "harness"], scratch)
        g.check(result.returncode == 0, f"rdct query exits zero: {result.stderr[:300]}")
        lines = [line for line in result.stdout.splitlines() if re.match(r"^SG-[A-Z0-9-]+: ", line)]
        g.check(bool(lines), f"the query prints an identifier and excerpt: {result.stdout[:200]}")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


@case
def cli_subcommands(g: Gate) -> None:
    result = g.run_rdct(["--help"], g.binary)
    g.check(result.returncode == 0, "rdct help exits zero")
    for name in ("query", "show", "trace", "tests", "design", "orphans", "matrix", "validate",
                 "hierarchy", "usecases", "baseline", "freshness", "sql"):
        g.check(name in result.stdout, f"the help output lists {name}")


@case
def docs_agent_skill(g: Gate) -> None:
    path = g.root / ".agents/skills/rdct-truth-query/SKILL.md"
    g.check(path.is_file(), "the rdct truth query skill exists")
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        g.check("rdct query" in text, "the skill names the rdct query")
        g.check("YAML" in text, "the skill names raw YAML")


@case
def docs_root_agents(g: Gate) -> None:
    text = g.read("AGENTS.md")
    g.check("RDCT query" in text, "the root AGENTS file has an RDCT query section")
    g.check("rdct query" in text, "the root AGENTS file names the query command")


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

    usecase = {"id": "SG-SCRATCH-UC-001", "name": "Scratch"}
    saved_usecases, saved_records = ru.c.all_usecases, ru.c.all_requirements
    ru.c.all_usecases = lambda: [usecase]
    ru.c.all_requirements = lambda: []
    try:
        found = ru.errors()
    finally:
        ru.c.all_usecases, ru.c.all_requirements = saved_usecases, saved_records
    codes = {line.split()[0] for line in found}
    g.check("UC-SCHEMA" in codes, f"the use-case check reports a missing field: {sorted(codes)}")
    g.check("UC-REL" in codes, f"the use-case check reports a missing relationship key: {sorted(codes)}")


@case
def matrix_fields(g: Gate) -> None:
    import rdct_trace as rt

    rows = rt.rows()
    g.check(bool(rows), "the matrix holds rows")
    wanted = {"id", "usecases", "design_views", "design_rationale", "verification_method", "verified_by"}
    g.check(wanted <= set(rows[0]), f"each matrix row carries the report fields: {sorted(wanted - set(rows[0]))}")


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
    kept = _view_scratch(g, "' Source: specs/001\n' Code: probe.hpp\n!include puml_lib\n",
                         "rdct-lib-kept-")
    try:
        bare_found = rd.errors(bare)
        kept_found = rd.errors(kept)
    finally:
        shutil.rmtree(bare, ignore_errors=True)
        shutil.rmtree(kept, ignore_errors=True)
    g.check(any(line.startswith("DESIGN_LIB") for line in bare_found),
            f"a view without the shared include is reported: {bare_found[:2]}")
    g.check(not any(line.startswith("DESIGN_LIB") for line in kept_found),
            f"a view with the shared include passes: {kept_found[:2]}")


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
def design_area_coverage(g: Gate) -> None:
    import rdct_design as rd

    found = [line for line in rd.errors() if line.startswith("DESIGN-COVERAGE")]
    g.check(not found, f"the design check reports no uncovered record: {found[:3]}")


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
def approval_four_answers(g: Gate) -> None:
    import rdct_common as c

    data = c.load_yaml(g.root / "datamodel/requirements/approval_ledger.yaml") or {}
    entries = data.get("approval") or []
    g.check(bool(entries), "the approval ledger holds entries")
    for entry in entries:
        for key in ("scope", "decidable", "sourced", "cited"):
            g.check(entry.get(key) == "pass", f"{entry.get('requirement')} holds {key} pass")
        g.check(entry.get("decision") == "approved", f"{entry.get('requirement')} is approved")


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


LANE_STEPS = {
    "push": ("push", "force-with-lease", "ls-remote"),
    "rebase": ("rebase",),
    "squash": ("squash",),
    "pr_text": ("pull request", "pull-request", "description", "body", "comment"),
    "approval": ("approval", "approve", "review"),
    "one_time_head": ("head", "sha", "commit"),
    "host_acceptance": ("acceptance", "host"),
}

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


def process_row_issue(row: dict) -> str:
    step = row.get("lane_step")
    if step not in LANE_STEPS:
        return "lane_step"
    statement = str(row.get("statement", ""))
    low = statement.lower()
    reason = str(row.get("reason", ""))
    if not any(term in low for term in LANE_STEPS[step]):
        return "lane subject"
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


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    binary = Path(argv[2]).resolve() if len(argv) > 2 else root / "build"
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
