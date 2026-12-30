#!/usr/bin/env python3
"""Check the vendored simdjson sanitizer exclusion and its recorded rationale.

Reads <root>/.github/workflows/ci.yml, <root>/CMakePresets.json,
<root>/specs/004-vendor-simdjson/spec.md, and <root>/build/sanitize when
present. The vendored target flags carry no sanitizer or coverage flag, every
Linux job names committed presets without inline sanitizer flags, the sanitize
job names ci-sanitize, and the specification records the rationale. Exit 0
clean, 1 with a finding, 2 on a usage or parse error.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SANITIZER_PRESETS = {"sanitize": "ci-sanitize", "tsan": "ci-tsan",
                     "coverage": "ci-coverage"}
PRESET = re.compile(r"--preset(?:=|\s+)([A-Za-z0-9._-]+)")
LINUX_JOB = re.compile(r"ubuntu|linux|rocky", re.I)
INSTRUMENT_FLAGS = ("-fsanitize", "--coverage")
BUILD_DIRS = {"simdjson": "_simdjson"}


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: simdjson_sanitizer_gate.py <root>", file=sys.stderr)
        return 2
    root = Path(args[0])
    findings: list[str] = []
    ci_path = root / ".github" / "workflows" / "ci.yml"
    presets_path = root / "CMakePresets.json"
    if not ci_path.is_file():
        findings.append(".github/workflows/ci.yml is missing")
    if not presets_path.is_file():
        findings.append("CMakePresets.json is missing")
    configure: dict = {}
    declared: set[str] = set()
    if presets_path.is_file():
        try:
            data = json.loads(presets_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            findings.append(f"CMakePresets.json is not valid JSON: {exc}")
            data = {}
        if isinstance(data, dict):
            configure = {preset["name"]: preset
                         for preset in data.get("configurePresets") or []
                         if isinstance(preset, dict) and preset.get("name")}
            declared = set(configure)
            for section in ("buildPresets", "testPresets"):
                declared.update(preset["name"] for preset in data.get(section) or []
                                if isinstance(preset, dict) and preset.get("name"))
    jobs: dict = {}
    workflow_text = ""
    if ci_path.is_file():
        workflow_text = ci_path.read_text(encoding="utf-8", errors="ignore")
        try:
            import yaml
            ci = yaml.safe_load(workflow_text) or {}
        except Exception as exc:
            findings.append(f".github/workflows/ci.yml is not valid YAML: {exc}")
            ci = {}
        if isinstance(ci, dict):
            jobs = ci.get("jobs") or {}

    def job_presets(job: dict) -> list[str]:
        return [match.group(1)
                for step in job.get("steps") or []
                for match in PRESET.finditer(str(step.get("run", "")))]

    linux = {name: job for name, job in jobs.items()
             if LINUX_JOB.search(str(job.get("runs-on", "")))
             or LINUX_JOB.search(str((job.get("container") or {}).get("image", "")))}
    if not jobs:
        findings.append(".github/workflows/ci.yml declares no jobs")
    if jobs:
        if not all(name in linux for name in SANITIZER_PRESETS):
            missing_jobs = [name for name in SANITIZER_PRESETS if name not in linux]
            findings.append("Linux jobs lack required sanitizer jobs: " + ", ".join(missing_jobs))
        if not configure:
            findings.append("CMakePresets.json declares no configure presets")
        if "submodules: true" not in workflow_text:
            findings.append(".github/workflows/ci.yml lacks submodules: true")
        for name, job in linux.items():
            for preset in job_presets(job):
                if preset not in declared:
                    findings.append(f"Linux job {name} names uncommitted preset {preset}")
            run_text = " ".join(str(step.get("run", "")) for step in job.get("steps") or [])
            if "-fsanitize" in run_text:
                findings.append(f"Linux job {name} carries an inline -fsanitize flag")
        for job_name, preset in SANITIZER_PRESETS.items():
            if job_name in linux and preset not in job_presets(linux[job_name]):
                findings.append(f"job {job_name} does not name {preset}")
        users = {name: set(job_presets(job)) for name, job in linux.items()}
        for preset, owner in (("ci-sanitize", "sanitize"), ("ci-tsan", "tsan")):
            for name, presets in users.items():
                if name != owner and preset in presets:
                    findings.append(f"Linux job {name} also names {preset}")
        for preset, token in (("ci-sanitize", "-fsanitize=address"),
                              ("ci-tsan", "-fsanitize=thread")):
            if preset not in configure:
                findings.append(f"CMakePresets.json lacks configure preset {preset}")
            elif token not in json.dumps(configure[preset]):
                findings.append(f"configure preset {preset} lacks {token}")
        if "ci-sanitize" in configure and not str(
                configure["ci-sanitize"].get("binaryDir", "")).endswith("build/sanitize"):
            findings.append("configure preset ci-sanitize does not use build/sanitize")

    spec = root / "specs" / "004-vendor-simdjson" / "spec.md"
    if not spec.is_file():
        findings.append("specs/004-vendor-simdjson/spec.md is missing")
    else:
        spec_text = spec.read_text(encoding="utf-8", errors="ignore").lower()
        for word in ("sanitizer", "rationale", "consistent"):
            if word not in spec_text:
                findings.append(f"specs/004-vendor-simdjson/spec.md lacks {word}")

    tree = root / "build" / "sanitize"
    present = tree.is_dir()
    for component, build_dir in BUILD_DIRS.items():
        print(f"{component} sanitize tree: {tree if present else 'absent'}")
        clean = True
        if present:
            target = tree / build_dir
            if not target.is_dir():
                findings.append(f"{component} sanitize build directory is missing")
                clean = False
            else:
                flags = sorted(target.rglob("flags.make"))
                ninja = tree / "build.ninja"
                if flags:
                    for path in flags:
                        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
                            if line.startswith(("C_FLAGS =", "CXX_FLAGS =")):
                                print(f"{component} sanitize flags: {line}")
                            if any(token in line for token in INSTRUMENT_FLAGS):
                                findings.append(f"{component} sanitize flags carry instrumentation: {line}")
                                clean = False
                elif ninja.is_file():
                    marker = f"build {build_dir}/"
                    in_block = False
                    found = False
                    for line in ninja.read_text(encoding="utf-8", errors="ignore").splitlines():
                        if line.startswith("build "):
                            in_block = line.startswith(marker)
                        elif in_block and line.startswith("  FLAGS ="):
                            found = True
                            print(f"{component} sanitize flags: {line.strip()}")
                            if any(token in line for token in INSTRUMENT_FLAGS):
                                findings.append(f"{component} sanitize flags carry instrumentation: {line.strip()}")
                                clean = False
                    if not found:
                        findings.append(f"{component} sanitize tree holds no build.ninja flags")
                        clean = False
                else:
                    findings.append(f"{component} sanitize tree holds no flags.make")
                    clean = False
        print(f"{component} sanitize tree present: {present}; clean: {clean}")
    if findings:
        print("the sanitizer exclusion gate failed: " + "; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
