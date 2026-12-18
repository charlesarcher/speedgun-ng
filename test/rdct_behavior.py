"""Behavior helpers for the static gates.

A case that decides an EARS requirement must run that requirement's behavior: a gate
script on a good and a bad fixture, a compiler over a small translation unit,
or a tool over a scratch store. These helpers keep that boilerplate in one
place and leave each case to state its input and expected result.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def tool_run(root: Path, script: str, *args, cwd: Path | None = None,
             env: dict | None = None) -> subprocess.CompletedProcess:
    """Run one repository script with the active interpreter."""
    command = [sys.executable, str(root / script), *[str(arg) for arg in args]]
    return subprocess.run(command, cwd=str(cwd or root), capture_output=True,
                          text=True, env=env)


def cxx_compile(root: Path, source: str, flags: tuple[str, ...] = (),
                expect_success: bool | None = None) -> subprocess.CompletedProcess:
    """Compile one translation unit with the public header directory."""
    compiler = os.environ.get("CXX") or "c++"
    with tempfile.TemporaryDirectory(prefix="rdct-cxx-") as tmp:
        path = Path(tmp) / "probe.cpp"
        path.write_text(source, encoding="utf-8")
        command = [compiler, "-std=c++23", f"-I{root / 'include'}",
                   "-fsyntax-only", *flags, str(path)]
        return subprocess.run(command, capture_output=True, text=True)


def cxx_exec(root: Path, source: str, flags: tuple[str, ...] = (),
             run_args: tuple[str, ...] = ()) -> tuple[subprocess.CompletedProcess,
                                                      subprocess.CompletedProcess | None,
                                                      str]:
    """Compile and run one translation unit, returning compile, run, stderr."""
    compiler = os.environ.get("CXX") or "c++"
    tmp = tempfile.mkdtemp(prefix="rdct-cxx-run-")
    path = Path(tmp) / "probe.cpp"
    exe = Path(tmp) / "probe"
    path.write_text(source, encoding="utf-8")
    compile_result = subprocess.run(
        [compiler, "-std=c++23", f"-I{root / 'include'}", *flags, str(path), "-o", str(exe)],
        capture_output=True, text=True,
    )
    run_result = None
    if compile_result.returncode == 0:
        run_result = subprocess.run([str(exe), *run_args], capture_output=True, text=True)
    return compile_result, run_result, tmp


def cxx_cleanup(tmp: str) -> None:
    shutil.rmtree(tmp, ignore_errors=True)


def git_run(repo: Path, *args, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *[str(arg) for arg in args]],
                          capture_output=True, text=True, cwd=str(cwd or repo))


def git_repo() -> Path:
    """A scratch git repository with one configuration commit."""
    path = Path(tempfile.mkdtemp(prefix="rdct-git-"))
    for command in (
        ("git", "init", "-q", str(path)),
        ("git", "-C", str(path), "config", "user.name", "rdct"),
        ("git", "-C", str(path), "config", "user.email", "rdct@example.test"),
    ):
        subprocess.run(command, capture_output=True, text=True, check=True)
    (path / "docs").mkdir()
    return path


def git_commit(repo: Path, message: str, files: dict[str, str]) -> str:
    for rel, text in files.items():
        target = repo / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", rel],
                       capture_output=True, text=True, check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", message],
                   capture_output=True, text=True, check=True)
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()


def prose_kernel(root: Path):
    sys.path.insert(0, str(root / "tools" / "prose"))
    import prose_gate
    data = prose_gate.load_rules(root / "tools" / "prose" / "prose_rules.yaml")
    matchers = prose_gate.compile_prose_matchers(data["rules"])
    return prose_gate, data, matchers


def prose_run(root: Path, title: str, body_lines: list[str] | None = None,
              footers: list[tuple[str, str]] | None = None,
              changed_lines: int = 10, is_merge: bool = False) -> list[str]:
    """Run the eight commit rules over one synthetic commit record."""
    gate, data, _matchers = prose_kernel(root)
    record = {
        "sha": "0" * 40, "short": "0000000", "title": title,
        "body_lines": list(body_lines or []),
        "footers": list(footers or []),
        "changed_lines": changed_lines, "is_merge": is_merge,
    }
    return gate.evaluate_commit_rules(record, data)


def prose_unit_run(root: Path, text: str, lang: str = "markdown",
                   fence: bool = False) -> list[str]:
    """Run the prose rules over one unit, returning rule identifiers."""
    gate, data, matchers = prose_kernel(root)
    hits = gate.evaluate_unit(text, lang, fence, fence, data["marker"], matchers)
    return [hit[0] for hit in hits]


def clang_tidy_run(root: Path, source: str, checks: str = "-*,readability-identifier-naming"
                   ) -> subprocess.CompletedProcess:
    """Run clang-tidy over one scratch unit with the public include path."""
    with tempfile.TemporaryDirectory(prefix="rdct-tidy-") as tmp:
        path = Path(tmp) / "probe.cpp"
        path.write_text(source, encoding="utf-8")
        return subprocess.run(
            ["clang-tidy", f"--checks={checks}", str(path), "--",
             "-std=c++23", f"-I{root / 'include'}"],
            cwd=str(root), capture_output=True, text=True,
        )


def cxx_preprocess(root: Path, source: str) -> subprocess.CompletedProcess:
    """Run the preprocessor over one unit and return its tokens."""
    compiler = os.environ.get("CXX") or "c++"
    with tempfile.TemporaryDirectory(prefix="rdct-cpp-") as tmp:
        path = Path(tmp) / "probe.cpp"
        path.write_text(source, encoding="utf-8")
        return subprocess.run(
            [compiler, "-std=c++23", f"-I{root / 'include'}", "-E", str(path)],
            capture_output=True, text=True,
        )


def repo_scan_run(root: Path, pattern: str, roots: list[str] | None = None
                  ) -> subprocess.CompletedProcess:
    """Run git grep over tracked sources."""
    command = ["git", "grep", "-n", "--no-color", pattern]
    if roots:
        command += ["--", *roots]
    return subprocess.run(command, cwd=str(root), capture_output=True, text=True)


WORKFLOW = ".github/workflows/ci.yml"


def workflow_load(root: Path, rel: str = WORKFLOW) -> dict:
    """Load the real workflow file under *root* as a mapping."""
    import yaml
    path = root / rel
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a mapping")
    return data


def workflow_jobs(workflow: dict) -> dict:
    """Return the named jobs of a loaded workflow mapping."""
    jobs = workflow.get("jobs")
    return jobs if isinstance(jobs, dict) else {}


def workflow_runs(job: dict) -> list[str]:
    """Return every run text of a job, in declaration order."""
    return [str(step.get("run", "")) for step in job.get("steps") or []
            if isinstance(step, dict)]


class _WorkflowMutation:
    """A temporary root holding a mutated copy of the real workflow."""

    def __init__(self, root: Path, mutate, rel: str = WORKFLOW) -> None:
        self.root = root
        self.mutate = mutate
        self.rel = rel
        self.path: Path | None = None
        self.tmp: tempfile.TemporaryDirectory | None = None

    def __enter__(self) -> Path:
        real = (self.root / self.rel).read_text(encoding="utf-8")
        changed = self.mutate(real)
        if changed == real:
            raise ValueError("the workflow mutation changed nothing")
        self.tmp = tempfile.TemporaryDirectory(prefix="rdct-workflow-")
        path = Path(self.tmp.name) / self.rel
        path.parent.mkdir(parents=True)
        path.write_text(changed, encoding="utf-8")
        self.path = Path(self.tmp.name)
        return self.path

    def __exit__(self, *_exc) -> None:
        if self.tmp is not None:
            self.tmp.cleanup()


def workflow_mutated(root: Path, mutate, rel: str = WORKFLOW) -> _WorkflowMutation:
    """Return a context manager with the real workflow mutated in a scratch root."""
    return _WorkflowMutation(root, mutate, rel)


def ctest_show_json(binary: Path) -> str:
    """Return the real configured CTest listing as JSON text."""
    result = subprocess.run(
        ["ctest", "--test-dir", str(binary), "--show-only=json-v1"],
        capture_output=True, text=True, check=True)
    return result.stdout


def ctest_names_from_json(text: str) -> list[str]:
    """Return the sorted test names of a CTest JSON listing."""
    import json
    data = json.loads(text)
    return sorted(str(test["name"]) for test in data.get("tests", []))


def presets_load(root: Path) -> dict:
    """Load the real CMakePresets.json mapping under *root*."""
    import json
    data = json.loads((root / "CMakePresets.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("CMakePresets.json is not a mapping")
    return data


def preset_cache(presets: dict, name: str) -> dict:
    """Resolve one configure preset's cacheVariables through its inherits chain."""
    rows = {str(item.get("name")): item
            for item in presets.get("configurePresets") or []
            if isinstance(item, dict) and item.get("name")}
    seen: set[str] = set()

    def visit(current: str) -> dict:
        if current in seen or current not in rows:
            return {}
        seen.add(current)
        item = rows[current]
        parents = item.get("inherits") or []
        if isinstance(parents, str):
            parents = [parents]
        merged: dict = {}
        for parent in parents:
            merged.update(visit(str(parent)))
        merged.update(item.get("cacheVariables") or {})
        return merged

    return visit(name)
