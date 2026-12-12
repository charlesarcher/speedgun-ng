#!/usr/bin/env python3
"""Static foundation gate: constitution, platform, naming, and prose-doc facts.

Every case asserts one fact the foundation requirements state and prints an
RDCT-CASE line. Exit 0 when every case passes, 1 otherwise.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

CASE_MANIFEST = [
    "foundation_gate::naming_version_facts",
    "foundation_gate::naming_constitution_rules",
    "foundation_gate::naming_constitution_amendment",
    "foundation_gate::naming_constitution_authority",
    "foundation_gate::naming_exception_list",
    "foundation_gate::naming_rename_map",
    "foundation_gate::naming_suppressions",
    "foundation_gate::naming_stale_docs",
    "foundation_gate::platform_hard_gate_linux",
    "foundation_gate::platform_supported_definition",
    "foundation_gate::platform_release_preset",
    "foundation_gate::platform_open_deferrals",
    "foundation_gate::platform_amendment_lineage",
    "foundation_gate::platform_supersession",
    "foundation_gate::platform_merged_specs",
    "foundation_gate::platform_port_onramp",
    "foundation_gate::platform_presets_absent",
    "foundation_gate::platform_presets_valid",
    "foundation_gate::platform_ci_linux_only",
    "foundation_gate::platform_docs_platform",
    "foundation_gate::platform_docs_bootstrap",
    "foundation_gate::platform_autotools_diagnostics",
    "foundation_gate::platform_agents_presets",
    "foundation_gate::platform_no_support_claim",
    "foundation_gate::prose_local_command",
    "foundation_gate::prose_ci_job",
    "foundation_gate::prose_no_runtime_dependency",
    "foundation_gate::prose_constitution_amendment",
]

CASES: list[tuple[str, object]] = []


def case(fn):
    CASES.append((fn.__name__, fn))
    return fn


class Gate:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.failures = 0

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def lines(self, rel: str) -> list[str]:
        return self.read(rel).splitlines()

    def check(self, ok: bool, what: str) -> None:
        if not ok:
            self.failures += 1
            print(f"  assertion failed: {what}")


def _section(text: str, start: str, end: str) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i + len(start))
    return text[i : j if j >= 0 else len(text)]


@case
def naming_version_facts(g: Gate) -> None:
    text = g.read("CMakeLists.txt")
    g.check(re.search(r"VERSION\s+0\.36\.0", text) is not None, "project version 0.36.0")
    g.check(re.search(r"SOVERSION\s+9", text) is not None, "harness SOVERSION 9")


@case
def naming_constitution_rules(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    missing = [f"N-{n}" for n in range(1, 13) if f"N-{n} " not in text and f"N-{n}." not in text]
    g.check(not missing, f"constitution carries N-1..N-12, missing {missing}")


@case
def naming_constitution_amendment(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    g.check("Sync Impact Report (2.14.0" in text, "2.14.0 naming impact report")
    g.check("| 2.14.0 |" in text, "2.14.0 lineage row")


@case
def naming_constitution_authority(g: Gate) -> None:
    const = g.read(".specify/memory/constitution.md")
    tidy = g.read(".clang-tidy")
    g.check("N-1 Types take PascalCase" in const, "constitution N-1")
    g.check("N-2 Functions take camelBack" in const, "constitution N-2")
    for key, value in (
        ("ClassCase", "CamelCase"),
        ("FunctionCase", "camelBack"),
        ("MethodCase", "camelBack"),
    ):
        g.check(
            re.search(rf"key: 'readability-identifier-naming\.{key}'\s*\n\s*value: '{value}'", tidy)
            is not None,
            f".clang-tidy {key}={value}",
        )


@case
def naming_exception_list(g: Gate) -> None:
    text = re.sub(r"\s+", " ", g.read(".specify/memory/constitution.md"))
    g.check("No exception exists outside this list" in text, "closed exception sentence")
    g.check("Standard container and range protocol" in text, "protocol exception family")
    g.check("`empty`" in text, "empty protocol spelling")


@case
def naming_rename_map(g: Gate) -> None:
    spec = g.read("specs/014-identifier-naming-camelcase/rename-map.md")
    docs = g.read("docs/pages/identifier-rename-map.md")
    for name, text in (("spec", spec), ("docs", docs)):
        g.check("| Commit | Scope |" in text, f"{name} map carries commit table")
        g.check("`f7591cc`" in text, f"{name} map carries an entry")


@case
def naming_suppressions(g: Gate) -> None:
    retired = [g.root / "include/speedgun-ng/dbc.hpp"]
    retired.extend(sorted((g.root / "test/compile-fail").glob("*.cpp")))
    hits = []
    for path in retired:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "readability-identifier-naming" in line and "NOLINT" in line:
                hits.append(f"{path.relative_to(g.root)}:{n}")
    g.check(not hits, f"the retired naming suppressions are absent: {hits[:3]}")


@case
def naming_stale_docs(g: Gate) -> None:
    docs = g.read("docs/pages/counters-overhead.md")
    spec = g.read("specs/013-counters-defect-followup/spec.md")
    checklist = g.read("specs/013-counters-defect-followup/checklists/requirements.md")
    g.check("pmu_probe_fast" not in docs, "docs drop the removed function name")
    g.check("hand-kept ABI number" in re.sub(r"\s+", " ", spec), "spec correction landed")
    g.check("hand-kept ABI number" in re.sub(r"\s+", " ", checklist), "checklist correction landed")
    g.check("major position" not in spec, "stale major-position claim gone")


@case
def platform_hard_gate_linux(g: Gate) -> None:
    text = _section(g.read(".specify/memory/constitution.md"), "### VIII.", "### IX.")
    g.check("Linux is the supported platform" in text, "VIII names Linux supported")
    g.check("macOS and Windows are unsupported" in text, "VIII names the unsupported pair")
    g.check("macOS and Windows are supported" not in text, "VIII does not claim the pair")


@case
def platform_supported_definition(g: Gate) -> None:
    text = _section(g.read(".specify/memory/constitution.md"), "## Additional Constraints", "## Governance")
    g.check("Linux on GCC and Clang" in text, "definition names Linux toolchains")
    g.check("is the supported platform" in text, "definition names the supported platform")
    g.check("macOS and Windows" in text and "unsupported" in text, "definition names unsupported pair")


@case
def platform_release_preset(g: Gate) -> None:
    text = _section(g.read(".specify/memory/constitution.md"), "### IX.", "### X.")
    g.check("cmake --preset=ci-ubuntu" in text, "IX names ci-ubuntu")
    g.check("ci-macos" not in text and "ci-windows" not in text, "IX names no unsupported preset")


@case
def platform_open_deferrals(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    block = _section(text, "Open deferrals, binding until a spec lands them:", "-->")
    g.check(bool(block), "Open deferrals block present")
    g.check("macOS" not in block, "Open deferrals block carries no macOS entry")


@case
def platform_amendment_lineage(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    row = [line for line in text.splitlines() if line.startswith("| 2.11.0 |")]
    g.check(len(row) == 1, "one 2.11.0 lineage row")
    g.check(bool(row) and "supported platform narrowed to Linux" in row[0], "row carries the rationale")


@case
def platform_supersession(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    g.check("This report supersedes the effect of two earlier reports" in text, "supersession sentence")
    g.check("Amendment 2.7.0" in text and "amendment 2.8.0" in text, "both earlier amendments named")


@case
def platform_merged_specs(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    report = _section(text, "Sync Impact Report (2.11.0", "The on-ramp")
    for rel in (
        "specs/003-vendor-hwloc",
        "specs/004-vendor-simdjson",
        "specs/005-vendor-hdrhistogram",
        "specs/006-vendor-yaml-cpp",
        "specs/009-vendor-quill",
    ):
        g.check(rel in report, f"2.11.0 report names {rel}")


@case
def platform_port_onramp(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    g.check("The on-ramp for a future port" in text, "on-ramp sentence")
    for preset in (
        "flags-appleclang",
        "flags-msvc",
        "ci-darwin",
        "ci-win64",
        "ci-macos",
        "ci-windows",
    ):
        g.check(preset in text, f"on-ramp lists {preset}")


@case
def platform_presets_absent(g: Gate) -> None:
    result = subprocess.run(["cmake", "--list-presets=all"], cwd=str(g.root),
                            capture_output=True, text=True)
    names = re.findall(r'^\s+"([^"]+)"$', result.stdout, re.M)
    forbidden = re.compile(r"(?i)macos|windows|xcode|visual studio|appleclang|msvc|darwin|win64|mingw|msys")
    hits = [name for name in names if forbidden.search(name)]
    g.check(result.returncode == 0, f"cmake lists the presets: {result.stderr[:200]}")
    g.check(bool(names), "the preset list holds names")
    g.check(not hits, f"no forbidden preset name: {hits}")


@case
def platform_presets_valid(g: Gate) -> None:
    listed = subprocess.run(["cmake", "--list-presets=all"], cwd=g.root, capture_output=True, text=True)
    g.check(listed.returncode == 0, f"cmake lists every preset: {listed.stderr[:200]}")
    data = json.loads(g.read("CMakePresets.json"))
    for key in ("configurePresets", "buildPresets", "testPresets", "packagePresets"):
        names = {item.get("name") for item in data.get(key, [])}
        for item in data.get(key, []):
            parents = item.get("inherits", [])
            if isinstance(parents, str):
                parents = [parents]
            for parent in parents:
                g.check(parent in names, f"{key} {item.get('name')} inherits {parent}")


@case
def platform_ci_linux_only(g: Gate) -> None:
    workflow = g.root / ".github/workflows/ci.yml"
    probe = """
import sys, yaml
data = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
runners = set()
for job in (data.get("jobs") or {}).values():
    value = job.get("runs-on")
    if isinstance(value, str):
        runners.add(value)
    elif isinstance(value, list):
        runners.update(str(item) for item in value)
if not runners or not all("ubuntu" in item for item in runners):
    raise SystemExit(1)
"""
    result = subprocess.run([sys.executable, "-c", probe, str(workflow)], capture_output=True, text=True)
    g.check(result.returncode == 0, f"the workflow declares only Ubuntu runners: {result.stderr[:200]}")
    text = g.read(".github/workflows/ci.yml")
    g.check("macos-" not in text and "windows-" not in text, "CI names no unsupported runner")


@case
def platform_docs_platform(g: Gate) -> None:
    text = g.read("docs/pages/building.md")
    g.check("Linux is the supported platform" in text, "building doc names Linux supported")
    g.check("macOS and Windows are unsupported" in text, "building doc names the unsupported pair")
    g.check("no build" in text, "building doc says no build is offered")


@case
def platform_docs_bootstrap(g: Gate) -> None:
    text = g.read("docs/pages/building.md")
    g.check("Debian-family" in text and "apt-get install" in text, "Debian instructions")
    g.check("RPM-family" in text and "dnf install" in text, "RPM instructions")
    g.check("brew install" not in text, "no macOS package manager")


@case
def platform_autotools_diagnostics(g: Gate) -> None:
    text = g.read("cmake/import_autotools_submodule.cmake")
    g.check("Supported set: Linux" in text, "abort names Linux alone")
    g.check("Linux and macOS" not in text, "old pair wording gone")
    g.check("Debian-family" in text and "RPM-family" in text, "package families carried")
    g.check("brew install" not in text, "no macOS package manager")


@case
def platform_agents_presets(g: Gate) -> None:
    text = g.read("AGENTS.md")
    g.check("ci-ubuntu" in text and "ci-rocky" in text, "AGENTS names Linux presets")
    g.check("ci-macos" not in text and "ci-windows" not in text and "ci-darwin" not in text, "AGENTS names no unsupported preset")


@case
def platform_no_support_claim(g: Gate) -> None:
    roots = [
        "README.md",
        "AGENTS.md",
        "CMakeLists.txt",
        "CMakePresets.json",
        ".codespellrc",
        ".github/workflows",
        "cmake",
        "tools",
        "test",
        "example",
        "docs",
        "include",
        "source",
    ]
    claim = re.compile(r"(?i)\b(macos|windows)\b[^.\n]{0,40}\b(is|are)\s+(fully\s+)?supported\b")
    hits = []
    for rel in roots:
        path = g.root / rel
        if path.is_file():
            files = [path]
        else:
            files = [p for p in path.rglob("*") if p.is_file()]
        for file in files:
            if "/prose-gate-fixture/" in str(file) or file.name == "foundation_gate.py":
                continue
            try:
                text = file.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for m in claim.finditer(text):
                hits.append(f"{file.relative_to(g.root)}: {m.group(0)}")
    g.check(not hits, f"no positive support claim: {hits[:3]}")


@case
def prose_local_command(g: Gate) -> None:
    g.check((g.root / "cmake/prose_lint.cmake").is_file(), "prose_lint.cmake exists")
    text = g.read("cmake/prose_lint.cmake")
    g.check("tools/prose/prose_gate.py" in text, "prose_lint invokes the gate")
    docs = g.read("docs/pages/building.md")
    g.check("prose_gate.py --check all" in docs, "building doc names the local command")


@case
def prose_ci_job(g: Gate) -> None:
    text = g.read(".github/workflows/ci.yml")
    job = _section(text, "  prose-lint:", "  docs:")
    g.check(bool(job), "prose-lint job present")
    g.check("cmake/prose_lint.cmake" in job, "job runs the gate")
    triggers = text.split("jobs:", 1)[0]
    g.check("pull_request" in triggers and "push" in triggers, "job runs on PR and push")


@case
def prose_no_runtime_dependency(g: Gate) -> None:
    probe = (
        "import sys; sys.path.insert(0, str(sys.argv[1])); "
        "import prose_gate; print('imported')"
    )
    result = subprocess.run(
        [sys.executable, "-c", probe, str(g.root / "tools/prose")],
        cwd=g.root, capture_output=True, text=True,
    )
    g.check(result.returncode == 0 and "imported" in result.stdout,
            f"the prose gate imports under the standing interpreter: {result.stderr[:200]}")
    text = g.read("tools/prose/prose_gate.py")
    imports = sorted(set(re.findall(r"^(?:from|import)\s+([A-Za-z_][\w.]*)", text, re.M)))
    allowed = {
        "__future__",
        "argparse",
        "os",
        "re",
        "subprocess",
        "sys",
        "pathlib",
        "typing",
        "yaml",
        "collections",
        "dataclasses",
        "difflib",
        "json",
    }
    extra = [name for name in imports if name.split(".")[0] not in allowed]
    g.check(not extra, f"gate imports only stdlib and PyYAML: {extra}")


@case
def prose_constitution_amendment(g: Gate) -> None:
    text = g.read(".specify/memory/constitution.md")
    g.check("prose-lint" in text, "constitution names prose-lint")
    xi = _section(text, "### XI.", "## Refactoring")
    g.check("prose-lint" in xi, "Principle XI names the delivered check")
    viii = _section(text, "### VIII.", "### IX.")
    g.check("prose-lint" in viii, "Principle VIII gate list names the check")


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    gate = Gate(root)
    failed_any = False
    for name, fn in CASES:
        print(f"RDCT-CASE foundation_gate::{name} BEGIN")
        before = gate.failures
        try:
            fn(gate)
        except Exception as exc:  # noqa: BLE001
            gate.failures += 1
            print(f"  exception: {exc}")
        if gate.failures == before:
            print(f"RDCT-CASE foundation_gate::{name} PASS")
        else:
            failed_any = True
            print(f"RDCT-CASE foundation_gate::{name} FAIL")
    print(f"foundation_gate: {len(CASES)} cases, {gate.failures} assertion failures")
    return 1 if failed_any else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
