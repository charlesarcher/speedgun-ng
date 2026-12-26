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
    if not path.exists():
        return
    for item in sorted(path.rglob("*.yaml")):
        try:
            yield item, c.load_yaml(item)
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


def _code_only(text: str, suffix: str) -> str:
    """The text with comment bodies removed; string bodies stay."""
    out: list[str] = []
    index = 0
    length = len(text)
    if suffix == ".py":
        quote = ""
        triple = False
        while index < length:
            char = text[index]
            if quote:
                out.append(char)
                if char == "\\" and index + 1 < length:
                    out.append(text[index + 1])
                    index += 2
                    continue
                if triple:
                    if text.startswith(quote * 3, index):
                        out.append(quote * 3)
                        index += 3
                        quote = ""
                        triple = False
                        continue
                elif char == quote:
                    quote = ""
                index += 1
                continue
            if char in "'\"":
                triple = text.startswith(char * 3, index)
                if triple:
                    out.append(char * 3)
                    index += 3
                    quote = char
                    continue
                out.append(char)
                index += 1
                quote = char
                continue
            if char == "#":
                while index < length and text[index] != "\n":
                    index += 1
                continue
            out.append(char)
            index += 1
        return "".join(out)
    quote = ""
    block = False
    while index < length:
        char = text[index]
        if block:
            if text.startswith("*/", index):
                block = False
                index += 2
                continue
            index += 1
            continue
        if quote:
            out.append(char)
            if char == "\\" and index + 1 < length:
                out.append(text[index + 1])
                index += 2
                continue
            if char == quote:
                quote = ""
            index += 1
            continue
        if char in "'\"":
            out.append(char)
            quote = char
            index += 1
            continue
        if text.startswith("/*", index):
            block = True
            index += 2
            continue
        if text.startswith("//", index):
            while index < length and text[index] != "\n":
                index += 1
            continue
        if suffix in {".sh", ".cmake", ".txt"} and char == "#":
            while index < length and text[index] != "\n":
                index += 1
            continue
        out.append(char)
        index += 1
    return "".join(out)


_CODE_CACHE: dict[tuple[str, int, int], str | None] = {}
_TEXT_CACHE: dict[tuple[str, int, int], str] = {}
_AST_CACHE: dict[tuple[str, int, int], object] = {}


def _file_text(path: Path) -> str:
    stat = path.stat()
    key = (str(path.resolve()), stat.st_mtime_ns, stat.st_size)
    text = _TEXT_CACHE.get(key)
    if text is None:
        text = path.read_text(encoding="utf-8", errors="ignore")
        _TEXT_CACHE[key] = text
    return text


def _parse_tree(path: Path):
    import ast

    stat = path.stat()
    key = (str(path.resolve()), stat.st_mtime_ns, stat.st_size)
    tree = _AST_CACHE.get(key)
    if tree is None:
        tree = ast.parse(_file_text(path))
        _AST_CACHE[key] = tree
    return tree


def _source_code(path: Path) -> str | None:
    """The comment-free code of one source file, cached for the gate run."""
    try:
        stat = path.stat()
    except OSError:
        return None
    key = (str(path), stat.st_mtime_ns, stat.st_size)
    if key not in _CODE_CACHE:
        try:
            text = _code_only(_file_text(path), path.suffix)
        except OSError:
            text = None
        if text is not None and path.suffix in {".cpp", ".cc", ".cxx", ".hpp", ".h"}:
            text = re.sub(r'"\s*"', "", text)
        _CODE_CACHE[key] = text
    return _CODE_CACHE[key]


def source_literal(root: Path, entry: dict, case: str) -> bool:
    """True when a case block in the sources declares the inventory case.

    A `# RDCT-CASE` or `// RDCT-CASE` marker is a comment and declares
    nothing. A declaration is a call, wrapper, decorator, or table string
    in code that the entry runs.
    """
    name = entry.get("id", "")
    token = f"{name}::{case}"
    combined = re.compile(r"""["']""" + re.escape(token) + r"""["']""")
    call = re.compile(r"RDCT-CASE\s+" + re.escape(token) + r"\b")
    wrapper = re.compile(r'RdctCase\s+\w+\s*\(\s*"' + re.escape(name) + r'"\s*,\s*"' + re.escape(case) + r'"')
    decorator = re.compile(r"@\s*case\s*\(\s*[\"']" + re.escape(case) + r"[\"']")
    named = re.compile(r"@\s*case\b[^\n]*\n(?:\s*#[^\n]*\n)*\s*def\s+" + re.escape(case) + r"\s*\(")
    registration = re.compile(r"\bcase\s*\(\s*[\"']" + re.escape(case) + r"[\"']")
    shell = re.compile(r"\bcase_(?:begin|end)\s+" + re.escape(case) + r"\b")
    table = re.compile(r"""["'][^"'\n]*""" + re.escape(case) + r"""[^"'\n]*["']""")
    for rel in entry.get("sources") or []:
        path = root / rel
        if not path.exists() or not path.is_file():
            continue
        text = _source_code(path)
        if text is None:
            continue
        if combined.search(text) or call.search(text) or wrapper.search(text):
            return True
        if path.suffix == ".py" and (decorator.search(text) or named.search(text) or registration.search(text)):
            return True
        if path.suffix == ".sh" and shell.search(text):
            return True
        if "." in case and table.search(text):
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
        if str(item.get("case") or "").removeprefix("case:") != str(case).removeprefix("case:"):
            continue
        records = {str(x) for x in item.get("records") or []}
        if not wanted.issubset(records):
            continue
        words = len(str(item.get("justification") or "").split())
        if words < MIN_JUSTIFICATION_WORDS:
            continue
        return True
    return False



DOCUMENT_AREA = {"docs"}
DOCUMENT_TEXT_SUFFIXES = (
    ".md", ".markdown", ".rst", ".adoc", ".tex",
)
DOCUMENT_SUBJECT_RE = re.compile(
    r"(?i)\b(?:constitution|documentation(?:\s+page)?|primary\s+page|building\s+page|"
    r"README|option\s+table|lineage[- ]table|lineage\s+row|spec\s+template|template\s+document|"
    r"rename\s+map|exception\s+list|successor\s+log|agent\s+skill|agent\s+instructions|"
    r"re-?pin(?:ning)?|module\s+input\s+table|module\s+inputs?|contract\s+comment|"
    r"header\s+contract\s+comment|naming\s+rules|comment-convention|file-organisation|"
    r"merged\s+spec|amendment)\b"
)
DOCUMENT_PREDICATE_VERBS = frozenset({
    "amend", "carry", "correct", "define", "document", "follow", "give", "have",
    "keep", "list", "make", "name", "provide", "publish", "record", "route", "emit",
})
HEADER_COMMENT_SUBJECT_RE = re.compile(
    r"(?i)\b(?:contract\s+comment|header\s+contract\s+comment|module\s+input\s+table|"
    r"module\s+inputs?)\b"
)
HEADER_COMMENT_SUFFIXES = (".hpp", ".h", ".cmake")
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
    """A record whose subject is a document by area only."""
    return rec.get("area") in DOCUMENT_AREA


def statement_document_subject(statement: str) -> bool:
    """True when the statement names a specific document object with a document verb."""
    if not DOCUMENT_SUBJECT_RE.search(statement or ""):
        return False
    match = re.search(r"\bshall\s+(?:not\s+)?([a-z]+)", statement or "", re.I)
    return bool(match and match.group(1).lower() in DOCUMENT_PREDICATE_VERBS)


def _header_comment_hint(hint: str) -> bool:
    return any(part.endswith(HEADER_COMMENT_SUFFIXES) for part in hint.split("/"))


def _literal_comment_checks(bodies: list, tree) -> bool:
    """True when the case checks literal text and runs no runtime behavior."""
    import ast

    nodes: list = []
    for body in bodies:
        nodes.extend(body if isinstance(body, list) else [body])
    functions = source_functions(tree)
    checks: list = []
    for node in nodes:
        for sub in ast.walk(node):
            if not isinstance(sub, ast.Call):
                continue
            named = isinstance(sub.func, ast.Name) and sub.func.id in {"check", "emit"}
            checked = isinstance(sub.func, ast.Attribute) and sub.func.attr == "check"
            if named or checked:
                checks.append(sub)
    if not checks:
        return False

    def has_literal(node, seen: frozenset[str] = frozenset()) -> bool:
        if any(isinstance(sub, ast.Constant) and isinstance(sub.value, str)
               for sub in ast.walk(node)):
            return True
        for call in ast.walk(node):
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)):
                continue
            name = call.func.id
            if name in seen or name not in functions:
                continue
            for function in functions[name]:
                for statement in function.body:
                    if has_literal(statement, seen | {name}):
                        return True
        return False

    for call in checks:
        args = list(call.args[1:]) if isinstance(call.func, ast.Name) and call.func.id == "emit" else list(call.args)
        if not args or not any(has_literal(arg) for arg in args):
            return False
    return True


def case_checks_read_content(bodies: list, tree) -> bool:
    """True when a check/emit/assert decision depends on read document text."""
    import ast

    functions = source_functions(tree)
    read_cache: dict[int, bool] = {}

    def has_read_call(node) -> bool:
        for sub in ast.walk(node):
            if (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr in READ_ATTRS):
                return True
        return False

    def fn_reads(function, seen: frozenset[int]) -> bool:
        key = id(function)
        if key in read_cache:
            return read_cache[key]
        if key in seen:
            return False
        result = has_read_call(function)
        if not result:
            for sub in ast.walk(function):
                if (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name)
                        and sub.func.id in functions):
                    for candidate in functions[sub.func.id]:
                        if fn_reads(candidate, seen | {key}):
                            result = True
                            break
                if result:
                    break
        read_cache[key] = result
        return result

    def expr_tainted(expr, env: set[str], seen: frozenset[int]) -> bool:
        if expr is None:
            return False
        for sub in ast.walk(expr):
            if isinstance(sub, ast.Name) and sub.id in env:
                return True
            if isinstance(sub, ast.Call):
                if (isinstance(sub.func, ast.Attribute)
                        and sub.func.attr in READ_ATTRS):
                    return True
                if isinstance(sub.func, ast.Name) and sub.func.id in functions:
                    for function in functions[sub.func.id]:
                        if fn_reads(function, frozenset()):
                            return True
                if any(expr_tainted(arg, env, seen) for arg in sub.args):
                    return True
        return False

    def scope_has(stmts, seen: frozenset[int]) -> bool:
        if len(seen) > 12:
            return False
        def flat(items):
            out: list = []
            for item in items:
                if isinstance(item, list):
                    out.extend(flat(item))
                elif isinstance(item, ast.AST):
                    out.append(item)
            return out

        nodes: list = []
        stack = flat(stmts)
        while stack:
            node = stack.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            nodes.append(node)
            for child in ast.iter_child_nodes(node):
                if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    stack.append(child)
        env: set[str] = set()
        changed = True
        while changed:
            changed = False
            for node in nodes:
                value = None
                target_names: list[str] = []
                if isinstance(node, ast.Assign):
                    value = node.value
                    for target in node.targets:
                        for sub in ast.walk(target):
                            if isinstance(sub, ast.Name):
                                target_names.append(sub.id)
                elif isinstance(node, ast.AnnAssign) and node.value is not None:
                    value = node.value
                    if isinstance(node.target, ast.Name):
                        target_names.append(node.target.id)
                elif isinstance(node, ast.NamedExpr):
                    value = node.value
                    target_names.append(node.target.id)
                elif isinstance(node, ast.For):
                    if expr_tainted(node.iter, env, seen):
                        for sub in ast.walk(node.target):
                            if isinstance(sub, ast.Name) and sub.id not in env:
                                env.add(sub.id)
                                changed = True
                if value is not None and expr_tainted(value, env, seen):
                    for name in target_names:
                        if name not in env:
                            env.add(name)
                            changed = True
        for item in flat(stmts):
            if not isinstance(item, ast.stmt) and expr_tainted(item, env, seen):
                return True
        for node in nodes:
            if isinstance(node, ast.Return) and expr_tainted(node.value, env, seen):
                return True
            if isinstance(node, ast.Call):
                attr_check = isinstance(node.func, ast.Attribute) and node.func.attr == "check"
                name_check = isinstance(node.func, ast.Name) and node.func.id == "check"
                if attr_check or name_check:
                    if node.args and expr_tainted(node.args[0], env, seen):
                        return True
                    for keyword in node.keywords:
                        if keyword.arg in {"ok", "condition", "result", "value"} and expr_tainted(
                                keyword.value, env, seen):
                            return True
                if isinstance(node.func, ast.Name) and node.func.id == "emit":
                    if len(node.args) >= 2 and expr_tainted(node.args[1], env, seen):
                        return True
                if isinstance(node.func, ast.Name) and node.func.id in functions:
                    for function in functions[node.func.id]:
                        if id(function) in seen:
                            continue
                        if scope_has(function.body, seen | {id(function)}):
                            return True
            elif isinstance(node, ast.Assert) and expr_tainted(node.test, env, seen):
                return True
        return False

    return scope_has(bodies, frozenset())


def document_marker_ok(statement: str, bodies: list, tree) -> bool:
    """True when a marked document record has a document subject and text evidence."""
    if not statement_document_subject(statement):
        return False
    reads = expanded_reads(bodies, source_functions(tree))
    if not reads or any(kind != "text" for kind, _hint in reads):
        return False
    if not case_checks_read_content(bodies, tree):
        return False
    hints = [hint for _kind, hint in reads]
    if any(hint.endswith(DOCUMENT_TEXT_SUFFIXES) for hint in hints):
        return True
    if len(set(hints)) != 1:
        return False
    hint = hints[0]
    if (not _header_comment_hint(hint)
            or not HEADER_COMMENT_SUBJECT_RE.search(statement or "")
            or not _literal_comment_checks(bodies, tree)):
        return False
    return True


def source_imports(tree) -> dict[str, str]:
    """Bind each imported name to its dotted module path."""
    import ast

    key = id(tree)
    cached = _IMPORTS_CACHE.get(key)
    if cached is not None:
        return cached
    binds: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                binds[alias.asname or alias.name.split(".")[0]] = alias.name
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                binds[alias.asname or alias.name] = node.module + "." + alias.name
    _IMPORTS_CACHE[key] = binds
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


_FUNCTIONS_CACHE: dict[int, dict[str, list]] = {}
_IMPORTS_CACHE: dict[int, dict[str, str]] = {}
_CASE_BODIES_CACHE: dict[tuple[int, str], list] = {}
_MARKER_BODIES_CACHE: dict[tuple[int, str, str], list] = {}


def source_functions(tree) -> dict[str, list]:
    import ast

    key = id(tree)
    found = _FUNCTIONS_CACHE.get(key)
    if found is not None:
        return found
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            found.setdefault(node.name, []).append(node)
    _FUNCTIONS_CACHE[key] = found
    return found


_CASE_INDEX_CACHE: dict[int, tuple[list, dict[str, list]]] = {}


def _case_index(tree):
    import ast

    key = id(tree)
    cached = _CASE_INDEX_CACHE.get(key)
    if cached is not None:
        return cached
    functions = source_functions(tree)
    entries: list = []

    def callable_bodies(arg) -> list:
        out: list = []
        if isinstance(arg, ast.Lambda):
            out.append(arg.body)
        elif isinstance(arg, ast.Name) and arg.id in functions:
            for func in functions[arg.id]:
                out.extend(func.body)
        return out

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in node.decorator_list:
                if not (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name)
                        and dec.func.id in {"case", "check"} and dec.args):
                    continue
                token = dec.args[0].value if isinstance(dec.args[0], ast.Constant) else None
                if isinstance(token, str):
                    entries.append(([token], list(node.body)))
        if not isinstance(node, ast.Call):
            continue
        func_name = node.func.id if isinstance(node.func, ast.Name) else None
        if (func_name in {"case", "check"} and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)):
            direct = node.args[0].value
            bodies: list = []
            if len(node.args) >= 2:
                bodies.extend(callable_bodies(node.args[1]))
            entries.append(([direct], bodies))
        for keyword in node.keywords:
            if keyword.arg != "rdct":
                continue
            value = keyword.value
            values = list(value.elts) if isinstance(value, (ast.Tuple, ast.List)) else [value]
            tokens = [item.value for item in values
                      if isinstance(item, ast.Constant) and isinstance(item.value, str)]
            bodies = []
            for arg in node.args:
                bodies.extend(callable_bodies(arg))
            if func_name:
                for func in functions.get(func_name, []):
                    bodies.extend(func.body)
            entries.append((tokens, bodies))
    cached = (entries, functions)
    _CASE_INDEX_CACHE[key] = cached
    return cached


def case_bodies(tree, case: str) -> list:
    """The expression or function bodies registered for one case name."""
    key = (id(tree), case)
    cached = _CASE_BODIES_CACHE.get(key)
    if cached is not None:
        return cached
    entries, functions = _case_index(tree)

    def token_matches(token: str) -> bool:
        return (token.rsplit("::", 1)[-1] == case
                or token.split(".")[-1] == case)

    bodies: list = []
    for tokens, item_bodies in entries:
        if any(token_matches(token) for token in tokens):
            bodies.extend(item_bodies)
    bodies.extend(func.body for func in functions.get(case, []))
    _CASE_BODIES_CACHE[key] = bodies
    return bodies


def case_runs_behavior(root: Path, bodies: list, tree) -> bool:
    """True when a case runs a tool, compiler, or subprocess whose result it checks."""
    import ast

    imports = source_imports(tree)
    functions = source_functions(tree)

    def imported_behavior(name: str | None) -> bool:
        if not name:
            return False
        dotted = imports.get(name)
        return bool(dotted and module_runs_behavior(root, dotted))

    def behavior_call(call: ast.Call) -> bool:
        func = call.func
        if isinstance(func, ast.Name):
            return func.id in BEHAVIOR_CALLS or imported_behavior(func.id)
        if isinstance(func, ast.Attribute):
            if func.attr in BEHAVIOR_ATTRS:
                return True
            receiver = func.value
            while isinstance(receiver, ast.Attribute):
                receiver = receiver.value
            return isinstance(receiver, ast.Name) and imported_behavior(receiver.id)
        return False

    def check_call(call: ast.Call) -> bool:
        func = call.func
        if isinstance(func, ast.Name):
            return func.id in {"check", "assert"}
        if isinstance(func, ast.Attribute):
            return func.attr in {"check", "assert"}
        return False

    def root_name(node) -> set[str]:
        while isinstance(node, (ast.Attribute, ast.Subscript)):
            node = node.value
        return {node.id} if isinstance(node, ast.Name) else set()

    def target_names(target) -> set[str]:
        if isinstance(target, ast.Name):
            return {target.id}
        if isinstance(target, (ast.Tuple, ast.List)):
            out: set[str] = set()
            for item in target.elts:
                out |= target_names(item)
            return out
        if isinstance(target, (ast.Attribute, ast.Subscript)):
            return root_name(target)
        return set()

    def resolve_function(func, bindings: dict):
        if isinstance(func, ast.Name):
            seen: set[str] = set()
            current = func
            while isinstance(current, ast.Name) and current.id in bindings:
                if current.id in seen:
                    return None
                seen.add(current.id)
                bound = bindings[current.id]
                if isinstance(bound, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                    return bound
                if isinstance(bound, ast.Name):
                    current = bound
                    continue
                return None
            if current.id in functions and current.id not in imports:
                return functions[current.id][0]
            return None
        if (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                and func.attr in functions and func.value.id not in imports):
            return functions[func.attr][0]
        return None

    def helper_call(call: ast.Call, bindings: dict):
        func = call.func
        resolved = resolve_function(func, bindings)
        if resolved is None:
            return None
        offset = 0
        if isinstance(func, ast.Attribute) and isinstance(resolved, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if resolved.args.args and resolved.args.args[0].arg in {"self", "cls"}:
                offset = 1
        return resolved, offset

    def scope_nodes(stmts):
        """Nodes in these statements, yielding nested definitions but not their bodies."""
        stack = list(stmts)
        while stack:
            node = stack.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                yield node
                continue
            yield node
            for child in ast.iter_child_nodes(node):
                stack.append(child)

    def name_loads(expr) -> set[str]:
        return {node.id for node in ast.walk(expr) if isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)}

    def flatten(items) -> list:
        if isinstance(items, ast.AST):
            return [items]
        out: list = []
        for item in items:
            if isinstance(item, list):
                out.extend(flatten(item))
            elif isinstance(item, ast.AST):
                out.append(item)
        return out

    def analyze_scope(stmts, return_observed: bool, bindings: dict, stack: tuple) -> bool:
        if len(stack) > 8:
            return False
        stmts = flatten(stmts)
        local_defs = {node.name: node for node in scope_nodes(stmts)
                      if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        scope_bindings = dict(bindings)
        scope_bindings.update(local_defs)
        assignments: list[tuple[set[str], ast.AST]] = []
        decisions: list[ast.AST] = []
        for node in scope_nodes(stmts):
            if isinstance(node, ast.Assign):
                targets = set()
                for target in node.targets:
                    targets |= target_names(target)
                if targets:
                    assignments.append((targets, node.value))
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                targets = target_names(node.target)
                if targets:
                    assignments.append((targets, node.value))
            elif isinstance(node, ast.AugAssign):
                targets = target_names(node.target)
                if targets:
                    assignments.append((targets, node.value))
            elif isinstance(node, (ast.If, ast.While)):
                decisions.append(node.test)
            elif isinstance(node, ast.For):
                decisions.append(node.iter)
            elif isinstance(node, ast.Assert):
                decisions.append(node.test)
            elif isinstance(node, ast.Return) and node.value is not None and return_observed:
                decisions.append(node.value)
            elif isinstance(node, ast.Call) and check_call(node):
                local_helper = (isinstance(node.func, ast.Name)
                                and node.func.id == "check"
                                and node.func.id in functions)

                def constant_expr(expr) -> bool:
                    if isinstance(expr, ast.Constant):
                        return True
                    if isinstance(expr, ast.JoinedStr):
                        return True
                    if isinstance(expr, (ast.Tuple, ast.List, ast.Set)):
                        return all(constant_expr(item) for item in expr.elts)
                    if isinstance(expr, ast.Dict):
                        return all(key is not None and value is not None
                                   and constant_expr(key) and constant_expr(value)
                                   for key, value in zip(expr.keys, expr.values))
                    return False

                if local_helper:
                    for arg in node.args:
                        if not constant_expr(arg):
                            decisions.append(arg)
                    for keyword in node.keywords:
                        if not constant_expr(keyword.value):
                            decisions.append(keyword.value)
                else:
                    if node.args:
                        arg = node.args[0]
                        if not constant_expr(arg):
                            decisions.append(arg)
                    for keyword in node.keywords:
                        if keyword.arg in {"ok", "condition", "result", "value"}:
                            if not constant_expr(keyword.value):
                                decisions.append(keyword.value)

        observed_names: set[str] = set()
        for expr in decisions:
            observed_names |= name_loads(expr)
        changed = True
        while changed:
            changed = False
            for targets, value in assignments:
                if targets & observed_names:
                    before = len(observed_names)
                    observed_names |= name_loads(value)
                    changed = changed or len(observed_names) != before

        observed_nodes: set[int] = set()
        for expr in decisions:
            for node in ast.walk(expr):
                observed_nodes.add(id(node))
        for targets, value in assignments:
            if targets & observed_names:
                for node in ast.walk(value):
                    observed_nodes.add(id(node))

        for node in scope_nodes(stmts):
            if not isinstance(node, ast.Call):
                continue
            observed = id(node) in observed_nodes
            helper = helper_call(node, scope_bindings)
            if helper is not None:
                helper_fn, offset = helper
                key = id(helper_fn)
                if key in stack:
                    continue
                if isinstance(helper_fn, ast.Lambda):
                    call_body = ([ast.Return(value=helper_fn.body)] if observed
                                 else [ast.Expr(value=helper_fn.body)])
                    params = [item.arg for item in helper_fn.args.args]
                else:
                    call_body = helper_fn.body
                    params = [item.arg for item in
                              helper_fn.args.posonlyargs + helper_fn.args.args][offset:]
                child_bindings = {}
                for param, arg in zip(params, node.args):
                    child_bindings[param] = _resolved(arg, scope_bindings)
                for keyword in node.keywords:
                    if keyword.arg:
                        child_bindings[keyword.arg] = _resolved(keyword.value, scope_bindings)
                if analyze_scope(call_body, observed, child_bindings,
                                 stack + (key,)):
                    return True
            elif observed and behavior_call(node):
                return True
        return False

    return analyze_scope(bodies, True, {}, ())


READ_ATTRS = frozenset({"read", "read_text", "read_bytes"})
BUILD_ARTIFACT_MARKERS = (
    "CMakeFiles", "flags.make", "CMakeCache.txt", "compile_commands.json",
    "link.txt", "CTestTestfile.cmake",
)
BUILD_ROOTS = frozenset({"BUILD", "BUILD_DIR", "build_dir"})
def _resolved(expr, bindings: dict, depth: int = 0):
    """The expression with locally bound names replaced by their values."""
    import ast

    if expr is None or depth > 8:
        return expr
    if isinstance(expr, ast.Name):
        if expr.id in bindings:
            return _resolved(bindings[expr.id], bindings, depth + 1)
        return expr
    if isinstance(expr, ast.BinOp):
        return ast.BinOp(left=_resolved(expr.left, bindings, depth + 1), op=expr.op,
                         right=_resolved(expr.right, bindings, depth + 1))
    if isinstance(expr, ast.Attribute):
        return ast.Attribute(value=_resolved(expr.value, bindings, depth + 1),
                             attr=expr.attr, ctx=expr.ctx)
    if isinstance(expr, ast.Call):
        return ast.Call(
            func=_resolved(expr.func, bindings, depth + 1),
            args=[_resolved(item, bindings, depth + 1) for item in expr.args],
            keywords=[ast.keyword(arg=item.arg,
                                  value=_resolved(item.value, bindings, depth + 1))
                      for item in expr.keywords])
    if isinstance(expr, ast.Subscript):
        return ast.Subscript(value=_resolved(expr.value, bindings, depth + 1),
                             slice=_resolved(expr.slice, bindings, depth + 1),
                             ctx=expr.ctx)
    return expr


def _bindings(nodes: list, inherited: dict | None = None) -> dict:
    """Names assigned in these statements, resolved against each other."""
    import ast

    out = dict(inherited or {})
    for node in nodes:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Assign):
                for target in sub.targets:
                    if isinstance(target, ast.Name):
                        out[target.id] = _resolved(sub.value, out)
            elif (isinstance(sub, ast.AnnAssign) and isinstance(sub.target, ast.Name)
                  and sub.value is not None):
                out[sub.target.id] = _resolved(sub.value, out)
            elif isinstance(sub, (ast.For, ast.AsyncFor)) and isinstance(sub.target, ast.Name):
                out[sub.target.id] = _resolved(sub.iter, out)
            elif isinstance(sub, (ast.With, ast.AsyncWith)):
                for item in sub.items:
                    if isinstance(item.optional_vars, ast.Name):
                        out[item.optional_vars.id] = _resolved(item.context_expr, out)
            elif isinstance(sub, ast.comprehension) and isinstance(sub.target, ast.Name):
                out[sub.target.id] = _resolved(sub.iter, out)
    return out


def _path_markers(expr, bindings: dict) -> tuple[set[str], set[str]]:
    """The string literals and unresolved names a path expression denotes."""
    import ast

    expr = _resolved(expr, bindings)
    texts: set[str] = set()
    names: set[str] = set()
    for node in ast.walk(expr):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            texts.add(node.value)
        elif isinstance(node, ast.Name):
            names.add(node.id)
    return texts, names


def _is_build_artifact(expr, bindings: dict) -> bool:
    texts, names = _path_markers(expr, bindings)
    if names & BUILD_ROOTS:
        return True
    joined = "\n".join(texts)
    return any(marker in joined for marker in BUILD_ARTIFACT_MARKERS)


def expanded_reads(bodies: list, functions: dict[str, list], depth: int = 0,
                   inherited: dict | None = None,
                   seen: frozenset[str] = frozenset()) -> list[tuple[str, str]]:
    """(kind, hint) for each text read in the case and its helpers, to depth 4."""
    import ast

    found: list[tuple[str, str]] = []
    nodes = []
    for body in bodies:
        nodes.extend(body if isinstance(body, list) else [body])
    bindings = _bindings(nodes, inherited)
    for node in nodes:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute):
                if sub.func.attr not in READ_ATTRS:
                    continue
                exprs = [sub.func.value, *sub.args]
                texts: set[str] = set()
                names: set[str] = set()
                for expr in exprs:
                    more_texts, more_names = _path_markers(expr, bindings)
                    texts |= more_texts
                    names |= more_names
                hint = "/".join(sorted(texts)) or "/".join(sorted(names)) or "<expression>"
                kind = "build" if any(_is_build_artifact(expr, bindings)
                                      for expr in exprs) else "text"
                found.append((kind, hint))
            elif (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name)
                  and sub.func.id in functions
                  and sub.func.id not in seen):
                helper = functions[sub.func.id][0]
                params = [item.arg for item in helper.args.posonlyargs + helper.args.args]
                call_bindings = {
                    name: _resolved(arg, bindings)
                    for name, arg in zip(params, sub.args)
                }
                for keyword in sub.keywords:
                    if keyword.arg:
                        call_bindings[keyword.arg] = _resolved(keyword.value, bindings)
                found.extend(expanded_reads(
                    helper.body, functions, depth + 1, call_bindings,
                    seen | {sub.func.id}))
    return found


def case_constant_decision(bodies: list) -> bool:
    import ast

    def constant_expr(node) -> bool:
        if isinstance(node, ast.Constant):
            return True
        if isinstance(node, ast.UnaryOp):
            return constant_expr(node.operand)
        if isinstance(node, ast.BinOp):
            return constant_expr(node.left) and constant_expr(node.right)
        if isinstance(node, ast.BoolOp):
            return all(constant_expr(value) for value in node.values)
        if isinstance(node, ast.Compare):
            return constant_expr(node.left) and all(
                constant_expr(value) for value in node.comparators)
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            return all(constant_expr(value) for value in node.elts)
        if isinstance(node, ast.Dict):
            return all((key is None or constant_expr(key)) and constant_expr(value)
                       for key, value in zip(node.keys, node.values))
        if isinstance(node, ast.IfExp):
            return (constant_expr(node.test) and constant_expr(node.body)
                    and constant_expr(node.orelse))
        if isinstance(node, ast.Subscript):
            return constant_expr(node.value) and constant_expr(node.slice)
        if isinstance(node, ast.JoinedStr):
            return all(constant_expr(value) for value in node.values)
        return False

    nodes = []
    for body in bodies:
        nodes.extend(body if isinstance(body, list) else [body])
    saw_decision = False
    for node in nodes:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call):
                func = sub.func
                name = (func.id if isinstance(func, ast.Name)
                        else func.attr if isinstance(func, ast.Attribute) else "")
                if name not in {"check", "assert"}:
                    return False
                if not all(constant_expr(arg) for arg in sub.args):
                    return False
                saw_decision = True
            elif isinstance(sub, ast.Return) and sub.value is not None:
                if not constant_expr(sub.value):
                    return False
                saw_decision = True
    return saw_decision


def case_text_findings(bodies: list, tree, statement: str) -> list[str]:
    """The scan reasons one case earns from its expanded body."""
    reads = expanded_reads(bodies, source_functions(tree))
    source = sorted({hint for kind, hint in reads if kind == "text"})
    artifacts = sorted({hint for kind, hint in reads if kind == "build"})
    if source and artifacts:
        return ["reads source text (" + ", ".join(source)
                + ") and the build artifact " + ", ".join(artifacts)
                + ", which cannot decide the stated behavior"]
    if source:
        return ["only reads source text (" + ", ".join(source) + ")"]
    if artifacts:
        return ["reads the build artifact " + ", ".join(artifacts)
                + ", which cannot decide the stated behavior"]
    return []


def case_checks_repository_text(bodies: list, tree) -> bool:
    """True when the case is a repository-wide forbidden-pattern text scan."""
    import ast

    nodes: list = []
    for body in bodies:
        nodes.extend(body if isinstance(body, list) else [body])
    reads = expanded_reads(bodies, source_functions(tree))
    if not reads or any(kind != "text" for kind, _hint in reads):
        return False
    has_glob = False
    appended_names: set[str] = set()
    for node in nodes:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute):
                if sub.func.attr in {"glob", "rglob"}:
                    has_glob = True
                if sub.func.attr in {"write", "write_text", "write_bytes"}:
                    return False
                if (sub.func.attr == "append" and isinstance(sub.func.value, ast.Name)):
                    appended_names.add(sub.func.value.id)
    if not has_glob or not appended_names:
        return False
    for node in nodes:
        for sub in ast.walk(node):
            if not (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr == "check" and sub.args):
                continue
            arg = sub.args[0]
            if (isinstance(arg, ast.UnaryOp) and isinstance(arg.op, ast.Not)
                    and isinstance(arg.operand, ast.Name)
                    and arg.operand.id in appended_names):
                return True
    return False


def case_checks_real_and_planted(bodies: list, tree) -> bool:
    """True when a case applies one predicate to a real file read and to a
    scratch file it wrote, and both results flow into g.check.

    The predicate is the same same-file helper call or the same AST expression
    shape with the artifact operand replaced by a placeholder.
    """
    import ast
    import copy

    REAL = "real"
    SCRATCH = "scratch"
    MUTATED = "mutated"
    LOC = "loc"
    SUBJ_REAL = "__rdct_subj_real__"
    SUBJ_SCRATCH = "__rdct_subj_scratch__"
    SUBJ_MUTATED = "__rdct_subj_mutated__"
    SUBJ_MIX = "__rdct_subj_mix__"
    WRITE_ATTRS = frozenset({"write", "write_text", "write_bytes"})
    COPY_ATTRS = frozenset({"copytree", "copy", "copy2", "move"})
    REMOVE_ATTRS = frozenset({"remove", "rmdir", "unlink"})
    MUTATING_METHODS = frozenset({
        "replace", "split", "rsplit", "strip", "lstrip",
        "rstrip", "join", "lower", "upper", "format", "copy",
    })
    TEMP_ATTRS = frozenset({
        "TemporaryDirectory", "TemporaryFile", "NamedTemporaryFile",
        "mkdtemp", "mkstemp",
    })
    DIR_ATTRS = frozenset({"TemporaryDirectory", "mkdtemp"})
    TOKEN_PREFIX = "__rdct_hcall_"
    PREDICATE_NODES = (
        ast.Compare, ast.BoolOp, ast.UnaryOp, ast.Call, ast.IfExp,
        ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp,
    )

    functions = source_functions(tree)
    imported = set(source_imports(tree))

    def sentinel(kind: str):
        return ast.Name(id=kind, ctx=ast.Load())

    class Invocation:
        def __init__(self, helper_id: int, subject_kinds: set[str],
                     reads_real: bool, reads_scratch: bool,
                     arg_real_read: bool = False,
                     arg_scratch_read: bool = False) -> None:
            self.helper_id = helper_id
            self.subject_kinds = set(subject_kinds)
            self.reads_real = reads_real
            self.reads_scratch = reads_scratch
            self.arg_real_read = arg_real_read
            self.arg_scratch_read = arg_scratch_read

    class State:
        def __init__(self) -> None:
            self.real_read = False
            self.scratch_written = False
            self.scratch_read = False
            self.real_read_count = 0
            self.scratch_read_count = 0
            self.scratch_dir_created = False
            self.real_shapes: set[str] = set()
            self.scratch_shapes: set[str] = set()
            self.invocations: dict[str, Invocation] = {}
            self.invocation_at_node: dict[int, str] = {}
            self.checked_real_tokens: set[str] = set()
            self.checked_scratch_tokens: set[str] = set()
            self.checked_mutated_tokens: set[str] = set()

    def tags_of_name(name: str, env: dict) -> set[str]:
        entry = env.get(name)
        return set(entry[0]) if entry else set()

    def pure_tags(node, env: dict) -> set[str]:
        if node is None:
            return set()
        if isinstance(node, ast.Name):
            return tags_of_name(node.id, env)
        out: set[str] = set()
        for child in ast.iter_child_nodes(node):
            out |= pure_tags(child, env)
        return out

    def expand(node, env: dict, stack: frozenset[str] = frozenset(), depth: int = 0):
        if node is None or depth > 12:
            return copy.deepcopy(node)
        if isinstance(node, ast.Name):
            tags = tags_of_name(node.id, env)
            entry = env.get(node.id)
            binding = entry[1] if entry else None
            if (any(tag.startswith(TOKEN_PREFIX) for tag in tags)
                    and (REAL in tags or MUTATED in tags)
                    and binding is not None and node.id not in stack):
                return expand(binding, env, stack | {node.id}, depth + 1)
            if MUTATED in tags and SCRATCH not in tags:
                return sentinel(SUBJ_MUTATED)
            if LOC in tags and not (REAL in tags or SCRATCH in tags):
                return sentinel(SUBJ_SCRATCH)
            if REAL in tags or SCRATCH in tags:
                if REAL in tags and SCRATCH in tags:
                    return sentinel(SUBJ_MIX)
                return sentinel(SUBJ_REAL if REAL in tags else SUBJ_SCRATCH)
            entry = env.get(node.id)
            binding = entry[1] if entry else None
            if binding is not None and node.id not in stack:
                return expand(binding, env, stack | {node.id}, depth + 1)
            return copy.deepcopy(node)
        if (isinstance(node, ast.Attribute) and node.attr == "root"
                and isinstance(node.value, ast.Name) and node.value.id == "g"):
            return sentinel(SUBJ_REAL)
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in READ_ATTRS):
            receiver = pure_tags(node.func.value, env)
            if LOC in receiver:
                return sentinel(SUBJ_SCRATCH)
            return sentinel(SUBJ_REAL)
        clone = copy.deepcopy(node)
        for field, value in ast.iter_fields(clone):
            if isinstance(value, list):
                setattr(clone, field, [
                    expand(child, env, stack, depth + 1)
                    if isinstance(child, ast.AST) else child
                    for child in value
                ])
            elif isinstance(value, ast.AST):
                setattr(clone, field, expand(value, env, stack, depth + 1))
        return clone

    def subject_kinds_of(expr, env: dict, tags: set[str] | None = None) -> set[str]:
        expanded = expand(expr, env)
        kinds = {
            sub.id for sub in ast.walk(expanded)
            if isinstance(sub, ast.Name)
            and sub.id in {SUBJ_REAL, SUBJ_SCRATCH, SUBJ_MUTATED, SUBJ_MIX}
        }
        if tags:
            if MUTATED in tags:
                kinds.add(SUBJ_MUTATED)
            elif SCRATCH in tags:
                kinds.add(SUBJ_SCRATCH)
            elif REAL in tags:
                kinds.add(SUBJ_REAL)
        return kinds

    def shape_dump(node) -> str:
        return (ast.dump(node, include_attributes=False)
                .replace(SUBJ_REAL, "SUBJ").replace(SUBJ_SCRATCH, "SUBJ")
                .replace(SUBJ_MUTATED, "SUBJ"))

    def record_check_arg(expr, env: dict, state: State) -> None:
        expanded = expand(expr, env)
        for node in ast.walk(expanded):
            if not isinstance(node, PREDICATE_NODES):
                continue
            kinds = {
                sub.id for sub in ast.walk(node)
                if isinstance(sub, ast.Name)
                and sub.id in {SUBJ_REAL, SUBJ_SCRATCH, SUBJ_MUTATED, SUBJ_MIX}
            }
            if not kinds or SUBJ_MIX in kinds:
                continue
            dump = shape_dump(node)
            if SUBJ_REAL in kinds or SUBJ_MUTATED in kinds:
                state.real_shapes.add(dump)
            if SUBJ_SCRATCH in kinds:
                state.scratch_shapes.add(dump)

    def collect_invocation_tokens(expr, env: dict, state: State,
                                  seen: frozenset[str] = frozenset()) -> set[str]:
        out: set[str] = set()
        if isinstance(expr, ast.Name):
            entry = env.get(expr.id)
            if entry:
                tags, binding = entry
                out.update(tag for tag in tags if tag in state.invocations)
                if binding is not None and expr.id not in seen:
                    out |= collect_invocation_tokens(
                        binding, env, state, seen | {expr.id})
        if isinstance(expr, ast.Call):
            token = state.invocation_at_node.get(id(expr))
            if token is not None:
                out.add(token)
        for child in ast.iter_child_nodes(expr):
            out |= collect_invocation_tokens(child, env, state, seen)
        return out

    def record_checked_tokens(tokens: set[str], state: State) -> None:
        for token in tokens:
            invocation = state.invocations.get(token)
            if invocation is None:
                continue
            if (SUBJ_REAL in invocation.subject_kinds
                    and SUBJ_SCRATCH not in invocation.subject_kinds
                    and SUBJ_MUTATED not in invocation.subject_kinds
                    and SUBJ_MIX not in invocation.subject_kinds):
                state.checked_real_tokens.add(token)
            if SUBJ_SCRATCH in invocation.subject_kinds:
                state.checked_scratch_tokens.add(token)
            if (SUBJ_MUTATED in invocation.subject_kinds
                    and SUBJ_SCRATCH not in invocation.subject_kinds
                    and SUBJ_MIX not in invocation.subject_kinds):
                state.checked_mutated_tokens.add(token)

    def helper_match(state: State) -> bool:
        for real_token in state.checked_real_tokens:
            real_invocation = state.invocations[real_token]
            if not real_invocation.reads_real:
                continue
            for scratch_token in state.checked_scratch_tokens:
                scratch_invocation = state.invocations[scratch_token]
                if (scratch_invocation.helper_id == real_invocation.helper_id
                        and scratch_invocation.reads_scratch):
                    return True
        return False

    def parsed_match(state: State) -> bool:
        for real_token in state.checked_real_tokens:
            real_invocation = state.invocations[real_token]
            if not real_invocation.arg_real_read:
                continue
            if (SUBJ_REAL not in real_invocation.subject_kinds
                    or SUBJ_SCRATCH in real_invocation.subject_kinds
                    or SUBJ_MUTATED in real_invocation.subject_kinds
                    or SUBJ_MIX in real_invocation.subject_kinds):
                continue
            for scratch_token in state.checked_scratch_tokens:
                scratch_invocation = state.invocations[scratch_token]
                if (scratch_invocation.helper_id == real_invocation.helper_id
                        and scratch_invocation.arg_scratch_read
                        and scratch_invocation.reads_scratch):
                    return True
        return False

    def inmemory_match(state: State) -> bool:
        for real_token in state.checked_real_tokens:
            real_invocation = state.invocations[real_token]
            if (SUBJ_REAL not in real_invocation.subject_kinds
                    or SUBJ_SCRATCH in real_invocation.subject_kinds
                    or SUBJ_MUTATED in real_invocation.subject_kinds
                    or SUBJ_MIX in real_invocation.subject_kinds):
                continue
            for mutated_token in state.checked_mutated_tokens:
                mutated_invocation = state.invocations[mutated_token]
                if (mutated_invocation.helper_id == real_invocation.helper_id
                        and SUBJ_MUTATED in mutated_invocation.subject_kinds
                        and SUBJ_SCRATCH not in mutated_invocation.subject_kinds
                        and SUBJ_MIX not in mutated_invocation.subject_kinds):
                    return True
        return False

    def resolve_function(func):
        if (isinstance(func, ast.Name) and func.id in functions
                and func.id not in imported):
            return functions[func.id][0]
        if (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                and func.attr in functions and func.value.id not in imported):
            return functions[func.attr][0]
        return None

    def bind_name(env: dict, name: str, tags: set[str], binding) -> None:
        env[name] = (set(tags), binding)

    def mark_written(arg, env: dict) -> None:
        if isinstance(arg, ast.Name):
            current = tags_of_name(arg.id, env)
            current.discard(REAL)
            current.add(SCRATCH)
            entry = env.get(arg.id)
            bind_name(env, arg.id, current, entry[1] if entry else None)

    def assign_targets(targets, tags: set[str], value, env: dict) -> None:
        names: list[str] = []
        def gather(target) -> None:
            if isinstance(target, ast.Name):
                names.append(target.id)
            elif isinstance(target, (ast.Tuple, ast.List)):
                for item in target.elts:
                    gather(item)
        for target in targets:
            gather(target)
        for name in names:
            bind_name(env, name, tags, value)

    def read_provenance(expr, env: dict,
                        seen: frozenset[str] = frozenset()) -> tuple[bool, bool]:
        real = False
        scratch = False
        if expr is None:
            return False, False
        if isinstance(expr, ast.Name):
            entry = env.get(expr.id)
            if entry:
                tags, binding = entry
                if REAL in tags and SCRATCH not in tags:
                    real = True
                if SCRATCH in tags:
                    scratch = True
                if binding is not None and expr.id not in seen:
                    more_real, more_scratch = read_provenance(
                        binding, env, seen | {expr.id})
                    real = real or more_real
                    scratch = scratch or more_scratch
        if (isinstance(expr, ast.Call) and isinstance(expr.func, ast.Attribute)
                and expr.func.attr in READ_ATTRS):
            receiver = pure_tags(expr.func.value, env)
            if LOC in receiver:
                scratch = True
            else:
                real = True
        for child in ast.iter_child_nodes(expr):
            more_real, more_scratch = read_provenance(child, env, seen)
            real = real or more_real
            scratch = scratch or more_scratch
        return real, scratch

    def propagate_container(target, tags: set[str], env: dict,
                            force_mutated: bool = False) -> None:
        root = target
        while isinstance(root, (ast.Subscript, ast.Attribute)):
            root = root.value
        if not isinstance(root, ast.Name):
            return
        current = tags_of_name(root.id, env)
        extra = tags & {REAL, SCRATCH, MUTATED}
        if force_mutated:
            extra.add(MUTATED)
        if MUTATED in current:
            extra.add(MUTATED)
        if extra:
            current |= extra
            entry = env.get(root.id)
            bind_name(env, root.id, current, entry[1] if entry else None)

    def process_expr(node, env: dict, state: State, stack: tuple) -> set[str]:
        if node is None:
            return set()
        if isinstance(node, ast.Constant):
            return set()
        if isinstance(node, ast.Name):
            return tags_of_name(node.id, env)
        if isinstance(node, ast.Attribute):
            return process_expr(node.value, env, state, stack)
        if isinstance(node, ast.Lambda):
            return set()
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == "check":
                for arg in node.args:
                    checked_tags = process_expr(arg, env, state, stack)
                    tokens = {tag for tag in checked_tags if tag in state.invocations}
                    tokens |= collect_invocation_tokens(arg, env, state)
                    record_checked_tokens(tokens, state)
                    record_check_arg(arg, env, state)
                for keyword in node.keywords:
                    checked_tags = process_expr(keyword.value, env, state, stack)
                    tokens = {tag for tag in checked_tags if tag in state.invocations}
                    tokens |= collect_invocation_tokens(keyword.value, env, state)
                    record_checked_tokens(tokens, state)
                    record_check_arg(keyword.value, env, state)
                return set()
            if isinstance(func, ast.Name) and func.id == "check":
                for arg in node.args:
                    checked_tags = process_expr(arg, env, state, stack)
                    tokens = {tag for tag in checked_tags if tag in state.invocations}
                    tokens |= collect_invocation_tokens(arg, env, state)
                    record_checked_tokens(tokens, state)
                    record_check_arg(arg, env, state)
                for keyword in node.keywords:
                    checked_tags = process_expr(keyword.value, env, state, stack)
                    tokens = {tag for tag in checked_tags if tag in state.invocations}
                    tokens |= collect_invocation_tokens(keyword.value, env, state)
                    record_checked_tokens(tokens, state)
                    record_check_arg(keyword.value, env, state)
                return set()
            if isinstance(func, ast.Attribute) and func.attr in READ_ATTRS:
                receiver = pure_tags(func.value, env)
                process_expr(func.value, env, state, stack)
                for arg in node.args:
                    process_expr(arg, env, state, stack)
                for keyword in node.keywords:
                    process_expr(keyword.value, env, state, stack)
                if LOC in receiver:
                    state.scratch_read = True
                    state.scratch_read_count += 1
                    return {SCRATCH}
                state.real_read = True
                state.real_read_count += 1
                return {REAL}
            if isinstance(func, ast.Attribute) and func.attr in WRITE_ATTRS:
                receiver = pure_tags(func.value, env)
                process_expr(func.value, env, state, stack)
                arg_tags: set[str] = set()
                for arg in node.args:
                    arg_tags |= process_expr(arg, env, state, stack)
                for keyword in node.keywords:
                    arg_tags |= process_expr(keyword.value, env, state, stack)
                if LOC in receiver:
                    state.scratch_written = True
                    for arg in node.args:
                        mark_written(arg, env)
                return set()
            if isinstance(func, ast.Attribute) and func.attr in COPY_ATTRS:
                process_expr(func.value, env, state, stack)
                arg_tags = [process_expr(arg, env, state, stack) for arg in node.args]
                for keyword in node.keywords:
                    process_expr(keyword.value, env, state, stack)
                dst = node.args[1] if len(node.args) > 1 else None
                if dst is None:
                    for keyword in node.keywords:
                        if keyword.arg in {"dst", "destination"}:
                            dst = keyword.value
                            break
                if dst is not None and LOC in pure_tags(dst, env):
                    state.scratch_written = True
                out: set[str] = set()
                for tags in arg_tags:
                    out |= tags
                return out
            if isinstance(func, ast.Name) and func.id in COPY_ATTRS:
                process_expr(func, env, state, stack)
                arg_tags = [process_expr(arg, env, state, stack) for arg in node.args]
                for keyword in node.keywords:
                    process_expr(keyword.value, env, state, stack)
                dst = node.args[1] if len(node.args) > 1 else None
                if dst is None:
                    for keyword in node.keywords:
                        if keyword.arg in {"dst", "destination"}:
                            dst = keyword.value
                            break
                if dst is not None and LOC in pure_tags(dst, env):
                    state.scratch_written = True
                out: set[str] = set()
                for tags in arg_tags:
                    out |= tags
                return out
            if isinstance(func, ast.Attribute) and func.attr in REMOVE_ATTRS:
                receiver = pure_tags(func.value, env)
                process_expr(func.value, env, state, stack)
                arg_tags = [process_expr(arg, env, state, stack) for arg in node.args]
                for keyword in node.keywords:
                    process_expr(keyword.value, env, state, stack)
                if func.attr == "unlink":
                    if LOC in receiver:
                        state.scratch_written = True
                elif func.attr in {"remove", "rmdir"}:
                    if node.args and LOC in pure_tags(node.args[0], env):
                        state.scratch_written = True
                    elif not node.args and LOC in receiver:
                        state.scratch_written = True
                out: set[str] = set()
                for tags in arg_tags:
                    out |= tags
                return out
            if isinstance(func, ast.Attribute) and func.attr in TEMP_ATTRS:
                if func.attr in DIR_ATTRS:
                    state.scratch_dir_created = True
                for arg in node.args:
                    process_expr(arg, env, state, stack)
                for keyword in node.keywords:
                    process_expr(keyword.value, env, state, stack)
                return {LOC}
            if isinstance(func, ast.Name) and func.id in TEMP_ATTRS:
                if func.id in DIR_ATTRS:
                    state.scratch_dir_created = True
                for arg in node.args:
                    process_expr(arg, env, state, stack)
                for keyword in node.keywords:
                    process_expr(keyword.value, env, state, stack)
                return {LOC}
            helper = resolve_function(func)
            if helper is not None and id(helper) not in stack and len(stack) < 8:
                before_real = state.real_read_count
                before_scratch = state.scratch_read_count
                arg_tags = [process_expr(arg, env, state, stack) for arg in node.args]
                keyword_tags = [
                    process_expr(keyword.value, env, state, stack)
                    for keyword in node.keywords
                ]
                subject_kinds: set[str] = set()
                for arg, tags in zip(node.args, arg_tags):
                    subject_kinds |= subject_kinds_of(arg, env, tags)
                for keyword, tags in zip(node.keywords, keyword_tags):
                    subject_kinds |= subject_kinds_of(keyword.value, env, tags)
                arg_real_read = False
                arg_scratch_read = False
                for expr in [*node.args, *[kw.value for kw in node.keywords]]:
                    real, scratch = read_provenance(expr, env)
                    arg_real_read = arg_real_read or real
                    arg_scratch_read = arg_scratch_read or scratch
                child_env = dict(env)
                params = [item.arg for item in
                          helper.args.posonlyargs + helper.args.args]
                offset = 0
                if (isinstance(func, ast.Attribute)
                        and params and params[0] in {"self", "cls"}):
                    offset = 1
                for param, arg, tags in zip(params[offset:], node.args, arg_tags):
                    bind_name(child_env, param, tags, arg)
                for keyword, kw_tags in zip(node.keywords, keyword_tags):
                    if keyword.arg:
                        bind_name(child_env, keyword.arg, kw_tags, keyword.value)
                returns: list[set[str]] = []
                walk_stmts(helper.body, child_env, state, stack + (id(helper),), returns)
                token = f"{TOKEN_PREFIX}{len(state.invocations)}__"
                state.invocations[token] = Invocation(
                    id(helper), subject_kinds,
                    state.real_read_count > before_real,
                    state.scratch_read_count > before_scratch,
                    arg_real_read, arg_scratch_read)
                state.invocation_at_node[id(node)] = token
                out: set[str] = set()
                for tags in returns:
                    out |= tags
                for tags in arg_tags + keyword_tags:
                    if REAL in tags:
                        out.add(REAL)
                    if MUTATED in tags:
                        out.add(MUTATED)
                out.add(token)
                return out
            out = process_expr(func, env, state, stack)
            for arg in node.args:
                out |= process_expr(arg, env, state, stack)
            for keyword in node.keywords:
                out |= process_expr(keyword.value, env, state, stack)
            if not stack:
                receiver_tags = (pure_tags(func.value, env)
                                 if isinstance(func, ast.Attribute) else set())
                mutating = (
                    isinstance(func, ast.Attribute) and func.attr in MUTATING_METHODS
                ) or (isinstance(func, ast.Name) and func.id == "dict")
                arg_kinds: set[str] = set()
                if mutating:
                    for arg in node.args:
                        arg_kinds |= subject_kinds_of(arg, env)
                    for keyword in node.keywords:
                        arg_kinds |= subject_kinds_of(keyword.value, env)
                if mutating and (REAL in out or MUTATED in out
                                 or REAL in receiver_tags
                                 or MUTATED in receiver_tags
                                 or arg_kinds & {SUBJ_REAL, SUBJ_MUTATED}):
                    out.add(MUTATED)
            return out
        if isinstance(node, (ast.List, ast.Tuple, ast.Set, ast.Dict,
                             ast.ListComp, ast.SetComp, ast.DictComp,
                             ast.GeneratorExp)):
            tags: set[str] = set()
            for child in ast.iter_child_nodes(node):
                tags |= process_expr(child, env, state, stack) & {
                    LOC, REAL, SCRATCH, MUTATED}
            has_read = any(
                isinstance(sub, ast.Call)
                and isinstance(sub.func, ast.Attribute)
                and sub.func.attr in READ_ATTRS
                for sub in ast.walk(node))
            if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
                return tags & {LOC}
            if (not stack
                    and isinstance(node, (ast.List, ast.Set, ast.Dict,
                                          ast.DictComp))
                    and (REAL in tags or MUTATED in tags)
                    and not has_read):
                tags.add(MUTATED)
            return tags
        if isinstance(node, (ast.Compare, ast.BoolOp, ast.UnaryOp, ast.IfExp)):
            loc: set[str] = set()
            for child in ast.iter_child_nodes(node):
                loc |= process_expr(child, env, state, stack) & {LOC}
            return loc
        out: set[str] = set()
        for child in ast.iter_child_nodes(node):
            out |= process_expr(child, env, state, stack)
        if (not stack and isinstance(node, (ast.BinOp, ast.Subscript))
                and (REAL in out or MUTATED in out)):
            out.add(MUTATED)
        return out

    def walk_stmts(stmts, env: dict, state: State, stack: tuple,
                   returns: list[set[str]]) -> None:
        for node in stmts:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                 ast.ClassDef)):
                continue
            if isinstance(node, ast.Assign):
                tags = process_expr(node.value, env, state, stack)
                assign_targets(node.targets, tags, node.value, env)
                for target in node.targets:
                    propagate_container(target, tags, env)
            elif isinstance(node, ast.AnnAssign):
                if node.value is not None:
                    tags = process_expr(node.value, env, state, stack)
                    assign_targets([node.target], tags, node.value, env)
                    propagate_container(node.target, tags, env)
            elif isinstance(node, ast.AugAssign):
                tags = process_expr(node.value, env, state, stack)
                assign_targets([node.target], tags, node.value, env)
                propagate_container(node.target, tags, env)
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                for item in node.items:
                    tags = process_expr(item.context_expr, env, state, stack)
                    if isinstance(item.optional_vars, ast.Name):
                        bind_name(env, item.optional_vars.id, tags,
                                  item.context_expr)
                walk_stmts(node.body, env, state, stack, returns)
            elif isinstance(node, ast.Return):
                tags = process_expr(node.value, env, state, stack) if node.value else set()
                returns.append(tags)
            elif isinstance(node, ast.Expr):
                process_expr(node.value, env, state, stack)
            elif isinstance(node, ast.Assert):
                process_expr(node.test, env, state, stack)
            elif isinstance(node, ast.If):
                process_expr(node.test, env, state, stack)
                walk_stmts(node.body, env, state, stack, returns)
                walk_stmts(node.orelse, env, state, stack, returns)
            elif isinstance(node, (ast.While, ast.For, ast.AsyncFor)):
                if isinstance(node, ast.While):
                    process_expr(node.test, env, state, stack)
                else:
                    iter_tags = process_expr(node.iter, env, state, stack)
                    if isinstance(node.target, ast.Name):
                        bind_name(env, node.target.id, iter_tags, node.iter)
                walk_stmts(node.body, env, state, stack, returns)
                walk_stmts(node.orelse, env, state, stack, returns)
            elif isinstance(node, ast.Try):
                walk_stmts(node.body, env, state, stack, returns)
                for handler in node.handlers:
                    walk_stmts(handler.body, env, state, stack, returns)
                walk_stmts(node.orelse, env, state, stack, returns)
                walk_stmts(node.finalbody, env, state, stack, returns)
            elif isinstance(node, ast.NamedExpr):
                tags = process_expr(node.value, env, state, stack)
                bind_name(env, node.target.id, tags, node.value)

    state = State()
    env: dict[str, tuple[set[str], object]] = {}

    def flatten(items) -> list:
        out: list = []
        for item in items:
            if isinstance(item, list):
                out.extend(flatten(item))
            elif isinstance(item, ast.AST):
                out.append(item)
        return out

    walk_stmts(flatten(bodies), env, state, (), [])
    shape_ok = (state.real_read and state.scratch_written
                and bool(state.real_shapes & state.scratch_shapes))
    helper_ok = (state.scratch_dir_created and state.scratch_written
                 and state.real_read and state.scratch_read
                 and (helper_match(state) or parsed_match(state)))
    inmemory_ok = state.real_read and inmemory_match(state)
    return shape_ok or helper_ok or inmemory_ok


_MARKER_INDEX_CACHE: dict[int, tuple[list, list[str]]] = {}


def _marker_index(tree):
    import ast

    key = id(tree)
    cached = _MARKER_INDEX_CACHE.get(key)
    if cached is not None:
        return cached
    functions: list = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        values = [sub.value for sub in ast.walk(node)
                  if isinstance(sub, ast.Constant) and isinstance(sub.value, str)]
        if values:
            functions.append((node.body, values))
    tree_values = [sub.value for sub in ast.walk(tree)
                   if isinstance(sub, ast.Constant) and isinstance(sub.value, str)]
    cached = (functions, tree_values)
    _MARKER_INDEX_CACHE[key] = cached
    return cached


def marker_bodies(tree, entry_name: str, case: str) -> list:
    """The body of a Python function that prints one RDCT-CASE marker."""
    key = (id(tree), entry_name, case)
    cached = _MARKER_BODIES_CACHE.get(key)
    if cached is not None:
        return cached
    token = f"RDCT-CASE {entry_name}::{case}"
    functions, tree_values = _marker_index(tree)
    bodies: list = []
    for node_body, values in functions:
        if any(token in value for value in values):
            bodies.extend(node_body)
    if not bodies and any(token in value for value in tree_values):
        bodies.extend(tree.body)
    _MARKER_BODIES_CACHE[key] = bodies
    return bodies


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
        tree_owner = None
        python_sources: list[str] = []
        for rel in entry.get("sources") or []:
            path = root / rel
            if path.suffix != ".py" or not path.is_file():
                continue
            python_sources.append(rel)
            tree = _parse_tree(path)
            found = case_bodies(tree, case)
            if not found:
                found = marker_bodies(tree, entry_name, case)
            if found:
                bodies.extend(found)
                if tree_owner is None:
                    tree_owner = tree
        if not bodies:
            if python_sources:
                out.append(f"RDCT-SCAN-UNKNOWN {rid}: {entry_name}::{case} has no Python body")
            continue
        if tree_owner is None:
            continue
        if case_runs_behavior(root, [b for b in bodies], tree_owner):
            continue
        if case_checks_real_and_planted(bodies, tree_owner):
            continue
        if case_checks_repository_text(bodies, tree_owner):
            continue
        if rec.get("document") is True and document_marker_ok(
                rec.get("statement") or "", bodies, tree_owner):
            continue
        reads = expanded_reads(bodies, source_functions(tree_owner))
        if not reads and case_constant_decision(bodies):
            out.append(f"RDCT-SCAN {rid}: {entry_name}::{case} takes a constant decision with no observed read or tool call")
            continue
        for reason in case_text_findings(bodies, tree_owner, rec.get("statement") or ""):
            out.append(f"RDCT-SCAN {rid}: {entry_name}::{case} {reason}")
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
    declared_cases = {f"case:{name}::{case}"
                      for name, entry in entries.items()
                      for case in entry.get("cases") or []}
    stored = {str(rec.get("id")) for rec in recs}
    for item in shared:
        shared_case = str(item.get("case") or "")
        if shared_case and shared_case not in declared_cases:
            out.append(f"SHARED-CASE-UNKNOWN {shared_case}: the case is not declared in test_inventory.yaml")
        for rid in item.get("records") or []:
            if str(rid) not in stored:
                out.append(f"SHARED-RECORD-UNKNOWN {shared_case}::{rid}: the record is not in the store")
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
    for name, entry in sorted(entries.items()):
        if entry.get("supporting") is True:
            continue
        for case in entry.get("cases") or []:
            full = f"case:{name}::{case}"
            if full in cited:
                continue
            out.append(f"CASE-ORPHAN {name}::{case}: no record cites it")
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
