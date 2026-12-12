#!/usr/bin/env python3
"""Static gate: every requirement names one real deciding case.

C1 of 055: verification.deciding is a case:<ctest>::<case> string, the case is
declared in test_inventory.yaml and its literal stands in one of the entry's
sources, verified_by starts with it and holds at most three case entries, a
case decides at most three records and more than one only with a justified
shared_verifiers.yaml entry, and a deciding entry is not on the CI-skip list.
Orphan cases fail unless the inventory marks the entry supporting.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

CASE_RE = re.compile(r"^case:([a-z0-9_]+)::([a-z0-9_]+(?:\.[a-z0-9_]+)*)$")
CASE_NAME_RE = re.compile(r"^[a-z0-9_]+(?:\.[a-z0-9_]+)*$")
MAX_FAN_IN = 3
MIN_JUSTIFICATION_WORDS = 25
# Entries that CI skips, so no record may be decided by them. C2 computes the
# same list from the run log; this is the static fallback.
STATIC_SKIP = frozenset({"counters_pmu_test", "counters_overhead"})


def requirements_dir(root: Path) -> Path:
    return root / "datamodel" / "requirements"


def iter_yaml(path: Path):
    import yaml
    if not path.exists():
        return
    for item in sorted(path.rglob("*.yaml")):
        try:
            with item.open(encoding="utf-8") as handle:
                yield item, yaml.safe_load(handle)
        except Exception:
            continue


def store(root: Path) -> list[dict]:
    out = []
    for _path, data in iter_yaml(requirements_dir(root)):
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("requirements") or []:
            if isinstance(rec, dict):
                out.append(rec)
    return out


def inventory(root: Path) -> dict[str, dict]:
    path = requirements_dir(root) / "test_inventory.yaml"
    import yaml
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {entry["id"]: entry for entry in data.get("tests") or [] if entry.get("id")}


def shared_entries(root: Path) -> list[dict]:
    path = requirements_dir(root) / "shared_verifiers.yaml"
    import yaml
    if not path.exists():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return list(data.get("shared") or data.get("verifiers") or [])


def source_literal(root: Path, entry: dict, case: str) -> bool:
    name = entry.get("id", "")
    token = f"{name}::{case}"
    quoted = (f'"{token}"', f"'{token}'")
    call = re.compile(r"RDCT-CASE\s+" + re.escape(token) + r"\b")
    wrapper = re.compile(r'RdctCase\s+\w+\s*\(\s*"' + re.escape(name) + r'"\s*,\s*"' + re.escape(case) + r'"')
    shell = re.compile(r'rdct_case_(?:begin|pass|fail|skip)\s+"?' + re.escape(token))
    for rel in entry.get("sources") or []:
        path = root / rel
        if not path.exists() or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if call.search(text) or wrapper.search(text) or shell.search(text) or any(q in text for q in quoted):
            return True
        if token in text:
            return True
        separate = re.compile(
            r"RdctCase\s+\w+\s*\(\s*\"" + re.escape(name) + r"\"\s*,\s*\"" + re.escape(case) + r"\""
        )
        if separate.search(text):
            return True
    return False


def skip_entries(root: Path, entries: dict[str, dict]) -> set[str]:
    out = set(STATIC_SKIP)
    for name, entry in entries.items():
        for rel in entry.get("sources") or []:
            path = root / rel
            if path.exists() and path.is_file():
                try:
                    if "GTEST_SKIP" in path.read_text(encoding="utf-8", errors="ignore"):
                        out.add(name)
                except OSError:
                    pass
    return out


def valid_share(shared: list[dict], case: str, ids: list[str]) -> bool:
    wanted = set(ids)
    for item in shared:
        if item.get("case") != case:
            continue
        records = {str(x) for x in item.get("records") or []}
        if not wanted.issubset(records):
            continue
        words = len(str(item.get("justification") or "").split())
        if words < MIN_JUSTIFICATION_WORDS:
            continue
        return True
    return False



DOCUMENT_WORDS = (
    "document", "documentation", "page", "readme", "markdown", "specification",
    "constitution", "agent instructions", "skill", "rename map", "plan",
    "template", "prose", "sentence", "comment", "table", "guide",
    "amendment", "on-ramp", "example",
)
DOCUMENT_AREA = {"docs"}
DATA_MODULES = frozenset({
    "argparse", "collections", "dataclasses", "difflib", "functools", "glob",
    "html", "io", "itertools", "json", "os", "pathlib", "re", "shutil",
    "string", "sys", "tempfile", "textwrap", "typing", "urllib", "yaml",
})
BEHAVIOR_CALLS = frozenset({"compile", "eval", "exec", "run_script"})
BEHAVIOR_ATTRS = frozenset({
    "clang_tidy_run", "cxx_compile", "cxx_exec", "cxx_preprocess", "git_run",
    "run", "run_gate", "run_git", "run_rdct", "run_script", "system", "popen",
    "tool_run",
})


def is_document_record(rec: dict) -> bool:
    """A record whose subject is the text of a document, not a runtime path."""
    if rec.get("area") in DOCUMENT_AREA:
        return True
    statement = str(rec.get("statement") or "").lower()
    return any(re.search(r"\b" + re.escape(word) + r"\b", statement) for word in DOCUMENT_WORDS)


def source_imports(tree) -> dict[str, str]:
    """Bind each imported name to its dotted module path."""
    import ast

    binds: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                binds[alias.asname or alias.name.split(".")[0]] = alias.name
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                binds[alias.asname or alias.name] = node.module + "." + alias.name
    return binds


def module_runs_behavior(root: Path, dotted: str) -> bool:
    """A module is behavior when it is a tool tree file or a tool package."""
    top = dotted.split(".")[0]
    if top == "subprocess":
        return True
    if top in DATA_MODULES:
        return False
    for base in (root / "tools", root / "test"):
        if base.is_dir() and any(base.rglob(top + ".py")):
            return True
    if (root / (top + ".py")).is_file():
        return True
    return top not in sys.stdlib_module_names


def source_functions(tree) -> dict[str, list]:
    import ast

    found: dict[str, list] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            found.setdefault(node.name, []).append(node)
    return found


def case_bodies(tree, case: str) -> list:
    """The expression or function bodies registered for one case name."""
    import ast

    bodies: list = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in node.decorator_list:
                if not (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name)
                        and dec.func.id in {"case", "check"} and dec.args):
                    continue
                token = dec.args[0].value if isinstance(dec.args[0], ast.Constant) else None
                if isinstance(token, str) and (token.rsplit("::", 1)[-1] == case
                                               or token.split(".")[-1] == case):
                    bodies.extend(node.body)
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in {"case", "check"}):
            continue
        if not node.args or not isinstance(node.args[0], ast.Constant):
            continue
        token = node.args[0].value
        if not isinstance(token, str):
            continue
        name = token.rsplit("::", 1)[-1]
        if name != case and name.split(".")[-1] != case:
            continue
        if len(node.args) < 2:
            continue
        arg = node.args[1]
        if isinstance(arg, ast.Lambda):
            bodies.append(arg.body)
        elif isinstance(arg, ast.Name) and arg.id in source_functions(tree):
            bodies.extend(func.body for func in source_functions(tree)[arg.id])
    bodies.extend(func.body for func in source_functions(tree).get(case, []))
    return bodies


def case_runs_behavior(root: Path, bodies: list, tree) -> bool:
    """True when a case calls a tool, a compiler, or a subprocess."""
    import ast

    imports = source_imports(tree)
    functions = source_functions(tree)
    visited: set[str] = set()

    def file_fixture_behavior() -> bool:
        read = write = check = False
        expanded = list(bodies)
        called = set()
        for body in bodies:
            for node in ast.walk(body if isinstance(body, ast.AST) else ast.Module(body, [])):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    called.add(node.func.id)
        for name in called:
            expanded.extend(func.body for func in functions.get(name, []))
        for body in expanded:
            for node in ast.walk(body if isinstance(body, ast.AST) else ast.Module(body, [])):
                if isinstance(node, ast.Attribute):
                    read = read or node.attr in {"read_text", "read"}
                    write = write or node.attr in {"write_text", "write"}
                    check = check or node.attr == "check"
        return read and write and check

    if file_fixture_behavior():
        return True

    def call_runs(func, depth: int) -> bool:
        if depth > 4:
            return False
        if isinstance(func, ast.Name):
            if func.id in BEHAVIOR_CALLS:
                return True
            if func.id in imports and module_runs_behavior(root, imports[func.id]):
                return True
            for helper in functions.get(func.id, []):
                if helper.name in visited:
                    continue
                visited.add(helper.name)
                if nodes_run(helper.body, depth + 1):
                    return True
        elif isinstance(func, ast.Attribute):
            if func.attr in BEHAVIOR_ATTRS:
                return True
            receiver = func.value
            if isinstance(receiver, ast.Name):
                if receiver.id in imports and module_runs_behavior(root, imports[receiver.id]):
                    return True
                for helper in functions.get(receiver.id, []):
                    if helper.name in visited:
                        continue
                    visited.add(helper.name)
                    if nodes_run(helper.body, depth + 1):
                        return True
        return False

    def noop_run(call) -> bool:
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
            return False
        if call.func.attr != "run" or not call.args:
            return False
        first = call.args[0]
        if isinstance(first, (ast.List, ast.Tuple)):
            if not first.elts:
                return True
            first = first.elts[0]
        return isinstance(first, ast.Constant) and isinstance(first.value, str) and first.value in {"true", ":", "printf"}

    def nodes_run(bodies, depth: int) -> bool:
        for body in bodies:
            for node in (body if isinstance(body, list) else [body]):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and not noop_run(sub) and call_runs(sub.func, depth):
                        return True
        return False

    return nodes_run(bodies, 0)


def case_reads_text(bodies: list) -> bool:
    """True when a case inspects repository text and not values."""
    import ast

    text_attrs = frozenset({
        "absent", "find", "git_lines", "has", "headings", "prose", "read",
        "read_text", "regex", "scan", "section", "startswith", "endswith",
        "findall", "search", "match", "sub",
    })
    for body in bodies:
        for node in ast.walk(body if isinstance(body, ast.AST) else ast.Module(body, [])):
            if isinstance(node, ast.Attribute) and node.attr in text_attrs:
                return True
            if isinstance(node, ast.Compare):
                operands = [node.left, *node.comparators]
                if any(isinstance(item, (ast.Constant, ast.JoinedStr)) for item in operands):
                    return True
    return False


def scan_findings(root: Path, recs: list[dict], entries: dict[str, dict]) -> list[str]:
    import ast

    out: list[str] = []
    for rec in recs:
        rid = rec.get("id", "<missing>")
        deciding = (rec.get("verification") or {}).get("deciding")
        if not isinstance(deciding, str) or not CASE_RE.match(deciding):
            continue
        entry_name, case = CASE_RE.match(deciding).groups()
        entry = entries.get(entry_name)
        if entry is None or is_document_record(rec):
            continue
        bodies: list = []
        for rel in entry.get("sources") or []:
            path = root / rel
            if path.suffix != ".py" or not path.is_file():
                continue
            tree = ast.parse(path.read_text(encoding="utf-8", errors="ignore"))
            bodies.extend(case_bodies(tree, case))
        if not bodies:
            python_sources = [rel for rel in entry.get("sources") or []
                              if str(rel).endswith(".py")]
            if python_sources:
                out.append(f"RDCT-SCAN-UNKNOWN {rid}: {entry_name}::{case} has no Python body")
            continue
        tree_owner = None
        for rel in entry.get("sources") or []:
            path = root / rel
            if path.suffix == ".py" and path.is_file():
                candidate = ast.parse(path.read_text(encoding="utf-8", errors="ignore"))
                if case_bodies(candidate, case):
                    tree_owner = candidate
                    break
        if tree_owner is None:
            continue
        if case_runs_behavior(root, [b for b in bodies], tree_owner):
            continue
        if case_reads_text(bodies):
            out.append(f"RDCT-SCAN {rid}: {entry_name}::{case} only reads source text")
    return out

def errors(data_root: str | Path | None = None) -> list[str]:
    root = Path(data_root).resolve() if data_root else c.ROOT
    recs = store(root)
    entries = inventory(root)
    shared = shared_entries(root)
    skip = skip_entries(root, entries)
    out: list[str] = []
    if not recs:
        return ["DECIDING-EMPTY: no requirement records under " + str(requirements_dir(root))]
    if not entries:
        return ["DECIDING-EMPTY: no test inventory entries under " + str(requirements_dir(root))]
    by_case: dict[str, list[str]] = defaultdict(list)
    cited: set[str] = set()
    for rec in recs:
        rid = rec.get("id", "<missing>")
        verification = rec.get("verification") or {}
        deciding = verification.get("deciding")
        relationships = rec.get("relationships") or {}
        verified_by = list(relationships.get("verified_by") or [])
        if not deciding:
            out.append(f"DECIDING-MISSING {rid}: verification.deciding is absent")
        elif not isinstance(deciding, str) or not CASE_RE.match(deciding):
            out.append(f"DECIDING-FORM {rid}: deciding {deciding!r} is not case:<ctest>::<case>")
        else:
            match = CASE_RE.match(deciding)
            entry_name, case = match.group(1), match.group(2)
            by_case[deciding].append(rid)
            entry = entries.get(entry_name)
            if entry is None:
                out.append(f"DECIDING-NO-ENTRY {rid}: ctest entry {entry_name} is not in test_inventory.yaml")
            else:
                declared = list(entry.get("cases") or [])
                if case not in declared:
                    out.append(f"DECIDING-CASE-UNDECLARED {rid}: case {case} is not listed for {entry_name}")
                if not source_literal(root, entry, case):
                    out.append(
                        f"DECIDING-CASE-NOT-IN-SOURCE {rid}: no RDCT-CASE {entry_name}::{case} line in the entry sources"
                    )
                if entry_name in skip:
                    out.append(f"DECIDING-SKIP-ENTRY {rid}: {entry_name} is on the CI-skip list")
        if not verified_by:
            out.append(f"DECIDING-VERIFIED-MISSING {rid}: relationships.verified_by is absent")
        else:
            if deciding and verified_by[0] != deciding:
                out.append(f"DECIDING-VERIFIED-ORDER {rid}: verified_by[0] is not the deciding case")
            if len(verified_by) > MAX_FAN_IN:
                out.append(f"DECIDING-VERIFIED-MAX {rid}: verified_by holds {len(verified_by)} entries, maximum {MAX_FAN_IN}")
            for item in verified_by:
                cited.add(str(item))
                if not isinstance(item, str) or not item.startswith("case:"):
                    out.append(f"DECIDING-VERIFIED-FORM {rid}: verified_by entry {item!r} is not a case: verifier")
                elif not CASE_RE.match(item):
                    out.append(f"DECIDING-VERIFIED-FORM {rid}: verified_by entry {item!r} is not case:<ctest>::<case>")
    for case, ids in sorted(by_case.items()):
        if len(ids) > MAX_FAN_IN:
            out.append(f"DECIDING-FANIN {case}: decides {len(ids)} records, maximum {MAX_FAN_IN}")
        elif len(ids) > 1 and not valid_share(shared, case, ids):
            out.append(f"DECIDING-SHARED {case}: decides {len(ids)} records without a valid shared entry")
    shared_records = {item.get("case") for item in shared}
    for name, entry in sorted(entries.items()):
        if entry.get("supporting") is True:
            continue
        for case in entry.get("cases") or []:
            full = f"case:{name}::{case}"
            if full in cited or full in shared_records:
                continue
            out.append(f"CASE-ORPHAN {name}::{case}: no record cites it and no shared entry covers it")
    out.extend(scan_findings(root, recs, entries))
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    found = errors(args.data_root)
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
        print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
