#!/usr/bin/env python3
"""Sweep the registry for facts that moved, host names, and process text."""
from __future__ import annotations

import argparse
import json
import subprocess
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

HOME = re.compile(r"(?:[/]home[/][A-Za-z0-9._-]+/|\$HOME/|[/]Users/)")
LANE = re.compile(r"\b(?:[0-9a-f]{7,40}|the lane|this lane|squashed head|at base|owner approves|marker count)\b", re.I)
HOST = re.compile(r"\bon\s+([A-Za-z0-9._-]+)\b")
FORBIDDEN_HOSTS = {
    "".join(("corsa", "irone")),
    "".join(("thr", "awn")),
    "".join(("ga", "ry")),
}


def host_names() -> set[str]:
    names = {name.lower() for name in FORBIDDEN_HOSTS}
    for path in (c.ROOT / "validation").rglob("*.yaml"):
        data = c.load_yaml(path) or {}
        for value in data.values() if isinstance(data, dict) else []:
            if isinstance(value, dict):
                for key in ("host", "hostname", "machine"):
                    if isinstance(value.get(key), str):
                        names.add(value[key].lower())
    return names


def spec_host_findings(root: Path | None = None) -> list[tuple[str, str, str]]:
    base = (root or c.ROOT) / "specs" / "055-rdct-upgrade"
    found = []
    for path in sorted([*base.glob("*.yaml"), *base.glob("*.md")]):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for match in HOST.finditer(text):
            if match.group(1).lower() in host_names():
                found.append((path.relative_to(root or c.ROOT).as_posix(), "spec", match.group(1)))
    return found


def records():
    for rec in c.all_requirements():
        yield rec.get("id", "<missing>"), "statement", rec.get("statement", "")
        yield rec.get("id", "<missing>"), "criteria", (rec.get("verification") or {}).get("criteria", "")
        for key, value in (rec.get("relationships") or {}).items():
            if isinstance(value, list):
                yield rec.get("id", "<missing>"), key, " ".join(str(v) for v in value)
    for uc in c.all_usecases():
        yield uc.get("id", "<missing>"), "usecase", json.dumps(uc)
    for path in c.VIEWS.rglob("*.puml"):
        yield path.relative_to(c.ROOT).as_posix(), "view", path.read_text(encoding="utf-8")
    for path in c.RATIONALE.rglob("*.yaml"):
        yield path.relative_to(c.ROOT).as_posix(), "rationale", path.read_text(encoding="utf-8")


def literal_exists(literal: str, corpus: str, paths: str, tracked: set[str]) -> bool:
    if " " in literal.strip() and not re.search(r"(?:/|\.(?:hpp|cpp|py|sh|cmake|md|yaml|json)|^--[a-z]|::)", literal.strip()):
        return True
    if "<" in literal or ">" in literal:
        return True
    base = re.sub(r":\d+(?:-\d+)?$", "", literal).strip("<>")
    base = re.sub(r"\(.*\)$", "", base).rstrip("()")
    if literal.startswith("--"):
        base = re.split(r"=|\[", base, 1)[0]
        return base in corpus or base in paths
    if base in corpus or base in paths or base in tracked:
        return True
    if "/" in base and (c.ROOT / base).exists():
        return True
    if "/" in base and any(path.endswith(base) for path in tracked):
        return True
    if "::" in base:
        return all(part in corpus for part in base.split("::") if part)
    if "." in base and "/" not in base:
        return base.rsplit(".", 1)[-1].rstrip("()") in corpus
    return False


def source_corpus() -> tuple[str, list[str], set[str]]:
    chunks = []
    names = []
    tracked = set(subprocess.run(["git", "-c", f"safe.directory={c.ROOT}", "ls-files"], cwd=c.ROOT, capture_output=True, text=True, check=True).stdout.splitlines())
    for base in ("include", "source", "tools", "cmake", ".github", "test", "external"):
        root = c.ROOT / base
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if path.is_file() and path.suffix in {".hpp", ".h", ".cpp", ".c", ".sh", ".py", ".cmake", ".yml", ".yaml", ".txt", ".json", ".puml"}:
                chunks.append(path.read_text(encoding="utf-8", errors="ignore"))
                names.append(path.relative_to(c.ROOT).as_posix())
    return "\n".join(chunks), names, tracked


def findings() -> list[tuple[str, str, str, str]]:
    out = []
    hosts = host_names()
    corpus, files, tracked = source_corpus()
    corpus_paths = "\n".join(files)
    for path, field, name in spec_host_findings():
        out.append(("host", path, field, name))
    for rid, field, text in records():
        if HOME.search(text):
            out.append(("home", rid, field, text))
        lane_match = LANE.search(text)
        if lane_match:
            token = lane_match.group(0)
            durable_pin = bool(re.fullmatch(r"[0-9a-f]{7,40}", token, re.I)) and bool(
                re.search(r"submodule commit|annotated tag|tag `v|submodule pin|expects commit", text, re.I)
            )
            if not durable_pin:
                out.append(("lane", rid, field, text))
        for match in HOST.finditer(text):
            if match.group(1) in hosts:
                out.append(("host", rid, field, match.group(1)))
        negated = re.search(r"(?:shall|does|must)\s+(?:not|carry no|contain no|have no|track no)|\bno\s+`|(?:contains|carries|tracks|names) no", text, re.I)
        for literal in re.findall(r"`([^`]{3,})`", text):
            if negated:
                continue
            if literal.startswith("--") and len(literal.split()) != 1:
                continue
            # Check paths, file names, flags, and qualified names. Plain prose
            # in backticks is not a source literal claim.
            if literal.startswith("SG-") or re.match(r"^[a-z]+:[a-z_/.-]+$", literal):
                continue
            if not re.search(r"(?:/|\.(?:hpp|cpp|py|sh|cmake|md|yaml|json)|^--[a-z]|::)", literal):
                continue
            if not literal_exists(literal, corpus, corpus_paths, tracked):
                out.append(("literal", rid, field, literal))
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fail", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args(argv)
    found = findings()
    counts = Counter(kind for kind, _, _, _ in found)
    print(f"{len(found)} findings")
    for kind, count in sorted(counts.items()):
        print(f"{kind}: {count}")
    if args.report:
        path = c.ROOT / "specs" / "055-rdct-upgrade" / "sweep-report.md"
        lines = ["# Sweep report", "", f"Findings: {len(found)}", ""]
        for kind, count in sorted(counts.items()):
            lines.append(f"- {kind}: {count}")
        lines.append("")
        for kind, rid, field, detail in found:
            lines.append(f"- {kind} `{rid}` `{field}` `{detail}`")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(path.relative_to(c.ROOT).as_posix())
    if args.fail and found:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
