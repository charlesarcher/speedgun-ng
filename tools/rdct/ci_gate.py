#!/usr/bin/env python3
"""Check the vendored CI workflow rules.

usage: ci_gate.py <rule> <root>

rules:
  ci-jobs        every checkout step fetches submodules and every job that
                 builds declares a checkout step
  ci-exclusions  the ci-submodules rule, the clang-tidy external header
                 filter in CMakePresets.json, --no-external in
                 cmake/coverage.cmake, the cppcheck clear in every
                 compiling vendored bracket, and the codespell external
                 skip
  ci-submodules  every checkout step fetches submodules and the workflow
                 declares a lint or analysis job

Exit 0 clean, 1 with a finding, 2 on a usage or parse error.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

WORKFLOW = Path(".github/workflows/ci.yml")
PRESETS = Path("CMakePresets.json")
COVERAGE = Path("cmake/coverage.cmake")
PROJECT = Path("CMakeLists.txt")
CODESPELL = Path(".codespellrc")
HEADER_FILTER = "--exclude-header-filter=^${sourceDir}/external/"
COVERAGE_FLAG = "--no-external"
# Each compiling vendored bracket clears the analyzer launcher of its
# language in function scope before it consumes the tree, so cppcheck
# never reaches vendored sources. quill compiles no target and carries
# no bracket clear.
CPPCHECK_BRACKETS = (
    ("import_simdjson", "CMAKE_CXX_CPPCHECK"),
    ("import_yaml_cpp", "CMAKE_CXX_CPPCHECK"),
    ("import_hdrhistogram", "CMAKE_C_CPPCHECK"),
    ("import_zlib", "CMAKE_C_CPPCHECK"),
)
BUILD_COMMANDS = ("cmake --build", "cmake --preset")
ANALYSIS = re.compile(r"lint|analysis|tidy|cppcheck", re.I)
SYMBOL_AUDIT = re.compile(r"nm\s+-D\s+--defined-only")
SHARED_OBJECT = "libspeedgun-ng.so"
SHARED_BUILD = "BUILD_SHARED_LIBS=ON"
SYMBOL_COMPONENTS = {
    "hwloc": re.compile(r"grep\s+-i\s+hwloc"),
    "simdjson": re.compile(r"grep\s+-i\s+simdjson"),
    "hdrhistogram": re.compile(r"grep\s+-i\s+hdr"),
    "zlib": re.compile(r"zlib|libz"),
    "yaml_cpp": re.compile(r"yaml", re.I),
    "quill": re.compile(r"5quill|8fmtquill"),
}


class GateError(Exception):
    """The workflow or one of its companion files cannot be read."""


def load_workflow(root: Path) -> dict:
    path = root / WORKFLOW
    if not path.is_file():
        raise GateError(f"{path} is missing")
    import yaml

    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    jobs = data.get("jobs") if isinstance(data, dict) else None
    if not isinstance(jobs, dict) or not jobs:
        raise GateError(f"{path} declares no jobs")
    return jobs


def checkout_steps(jobs: dict) -> list[tuple[str, int, dict]]:
    found = []
    for name, job in jobs.items():
        for index, step in enumerate(job.get("steps") or []):
            if str(step.get("uses", "")).startswith("actions/checkout"):
                found.append((str(name), index, step))
    return found


def fetched(step: dict) -> bool:
    value = (step.get("with") or {}).get("submodules")
    return value in (True, "true", "recursive")


def builds(job: dict) -> bool:
    return any(command in str(step.get("run", ""))
               for step in job.get("steps") or []
               for command in BUILD_COMMANDS)


def report_checkouts(root: Path) -> list[str]:
    jobs = load_workflow(root)
    return [f"job {name} step {index}: submodules={((step.get('with') or {}).get('submodules'))!r}"
            for name, index, step in checkout_steps(jobs)]


def checkout_findings(jobs: dict) -> list[str]:
    steps = checkout_steps(jobs)
    if not steps:
        return ["the workflow declares no actions/checkout step"]
    return [f"job {name} step {index} fetches no submodules"
            for name, index, step in steps
            if not fetched(step) and name != "docs"]


def declares_checkout(job: dict) -> bool:
    return any(str(step.get("uses", "")).startswith("actions/checkout")
               for step in job.get("steps") or [])


def ci_jobs(root: Path) -> list[str]:
    jobs = load_workflow(root)
    findings = checkout_findings(jobs)
    findings += [f"job {name} builds and declares no checkout step"
                 for name, job in jobs.items()
                 if builds(job) and not declares_checkout(job)]
    return findings


def analysis_jobs(jobs: dict) -> list[str]:
    return [str(name) for name, job in jobs.items()
            if ANALYSIS.search(str(name))
            or any(ANALYSIS.search(str(step.get("run", "")))
                   for step in job.get("steps") or [])]


def ci_submodules(root: Path) -> list[str]:
    jobs = load_workflow(root)
    findings = checkout_findings(jobs)
    if not analysis_jobs(jobs):
        findings.append("the workflow declares no lint or analysis job")
    return findings


def function_text(text: str, name: str) -> str:
    """The body of one CMake function, or an empty string."""
    start = text.find("function(" + name + ")")
    if start < 0:
        return ""
    end = text.find("endfunction()", start)
    return text[start:end] if end > start else ""


def clears_before(body: str, variable: str) -> bool:
    """The bracket clears the variable before it consumes the tree."""
    clear = body.find('set(' + variable + ' "")')
    consume = body.find("add_subdirectory(")
    return clear >= 0 and consume >= 0 and clear < consume


def cppcheck_findings(root: Path) -> list[str]:
    path = root / PROJECT
    if not path.is_file():
        return [f"{PROJECT} is missing"]
    text = path.read_text(encoding="utf-8", errors="ignore")
    findings = []
    for function, variable in CPPCHECK_BRACKETS:
        body = function_text(text, function)
        if not body:
            findings.append(f"{PROJECT} declares no {function} bracket")
        elif not clears_before(body, variable):
            findings.append(f"{function} clears no {variable} before the vendored tree")
    return findings


def codespell_entries(root: Path) -> list[str] | None:
    path = root / CODESPELL
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if stripped.startswith("skip") and "=" in stripped:
            return [item.strip() for item in stripped.split("=", 1)[1].split(",")
                    if item.strip()]
    return []


def codespell_findings(root: Path) -> list[str]:
    entries = codespell_entries(root)
    if entries is None:
        return [f"{CODESPELL} is missing"]
    if not any(entry.startswith("*") and "external" in entry for entry in entries):
        return [f"{CODESPELL} skips no external path"]
    return []


def ci_exclusions(root: Path) -> list[str]:
    findings = ci_submodules(root)
    presets = root / PRESETS
    coverage = root / COVERAGE
    if not presets.is_file() or HEADER_FILTER not in presets.read_text(
            encoding="utf-8", errors="ignore"):
        findings.append(f"{PRESETS} keeps no external clang-tidy header filter")
    if not coverage.is_file() or COVERAGE_FLAG not in coverage.read_text(
            encoding="utf-8", errors="ignore"):
        findings.append(f"{COVERAGE} passes no {COVERAGE_FLAG}")
    findings += cppcheck_findings(root)
    findings += codespell_findings(root)
    return findings


def report_exclusions(root: Path) -> list[str]:
    lines = report_checkouts(root)
    presets = root / PRESETS
    coverage = root / COVERAGE
    path = root / PROJECT
    text = path.read_text(encoding="utf-8", errors="ignore") if path.is_file() else ""
    lines.append(f"{PRESETS} external header filter: "
                 + str(presets.is_file()
                       and HEADER_FILTER in presets.read_text(
                           encoding="utf-8", errors="ignore")))
    lines.append(f"{COVERAGE} {COVERAGE_FLAG}: "
                 + str(coverage.is_file()
                       and COVERAGE_FLAG in coverage.read_text(
                           encoding="utf-8", errors="ignore")))
    for function, variable in CPPCHECK_BRACKETS:
        lines.append(f"{function} {variable} clear: "
                     + str(clears_before(function_text(text, function), variable)))
    lines.append(f"{CODESPELL} skip: " + ", ".join(codespell_entries(root) or []))
    return lines


def symbol_steps(jobs: dict) -> list[tuple[str, int, str]]:
    """Every workflow step that reads the installed shared object with nm."""
    found = []
    for name, job in jobs.items():
        for index, step in enumerate(job.get("steps") or []):
            run = str(step.get("run", ""))
            if SYMBOL_AUDIT.search(run) and SHARED_OBJECT in run:
                found.append((str(name), index, run))
    return found


def report_symbols(root: Path) -> list[str]:
    lines = []
    for name, index, run in symbol_steps(load_workflow(root)):
        matched = sorted(component for component, pattern in SYMBOL_COMPONENTS.items()
                         if pattern.search(run))
        lines.append(f"job {name} step {index}: nm dynamic symbol audit "
                     f"({', '.join(matched) or 'no component'})")
    return lines


def ci_symbols(root: Path) -> list[str]:
    jobs = load_workflow(root)
    audits = symbol_steps(jobs)
    if not audits:
        return [f"no nm -D --defined-only audit reads an installed {SHARED_OBJECT}"]
    findings = [f"job {name} audits {SHARED_OBJECT} but builds no shared library"
                for name in sorted({name for name, _index, _run in audits})
                if SHARED_BUILD not in " ".join(
                    str(step.get("run", "")) for step in jobs[name].get("steps") or [])]
    for component, pattern in SYMBOL_COMPONENTS.items():
        if not any(pattern.search(run) for _name, _index, run in audits):
            findings.append(f"no nm dynamic symbol audit names {component}")
    return findings


RULES = {
    "ci-jobs": (ci_jobs, report_checkouts),
    "ci-exclusions": (ci_exclusions, report_exclusions),
    "ci-submodules": (ci_submodules, report_checkouts),
    "ci-symbols": (ci_symbols, report_symbols),
}


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 2 or args[0] not in RULES:
        print(f"usage: ci_gate.py {{{', '.join(RULES)}}} <root>", file=sys.stderr)
        return 2
    rule, root = args[0], Path(args[1])
    check, report = RULES[rule]
    try:
        findings = check(root)
        for line in report(root):
            print(line)
    except GateError as error:
        print(f"ci_gate: {error}", file=sys.stderr)
        return 2
    for line in findings:
        print(line)
    print(f"{rule}: {'PASS' if not findings else 'FAIL'}")
    return 0 if not findings else 1


if __name__ == "__main__":
    raise SystemExit(main())
