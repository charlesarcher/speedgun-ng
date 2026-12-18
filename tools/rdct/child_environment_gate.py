#!/usr/bin/env python3
"""Check the child launch passes an explicit environment array through execve.

Reads <root>/test/source/harness_cli_sources_test.cpp, extracts the runChild
body, and requires the environment array built from the rows to reach execve.
The body must not call setenv, putenv, or clearenv: comments are stripped
first - string-aware, so a // inside a string literal is string content and
cannot truncate the line - then the name plus optional whitespace before the
open parenthesis is the call, so neither a space nor a comment camouflages a
planted call.
Exit 0 clean, 1 with a finding, 2 on a usage error.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SOURCE = "test/source/harness_cli_sources_test.cpp"
FORBIDDEN = re.compile(r"\b(setenv|putenv|clearenv)\s*\(")


def _strip_comments(text: str) -> str:
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ("'", '"'):
            quote = ch
            out.append(ch)
            i += 1
            while i < n:
                if text[i] == "\\":
                    out.append(text[i:i + 2])
                    i += 2
                    continue
                out.append(text[i])
                i += 1
                if text[i - 1] == quote:
                    break
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            out.append(" ")
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _run_child_body(text: str) -> str | None:
    start = text.find("auto runChild(")
    if start < 0:
        return None
    brace = text.find("{", start)
    if brace < 0:
        return None
    depth = 0
    for index in range(brace, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    return None


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: child_environment_gate.py <root>", file=sys.stderr)
        return 2
    source = Path(args[0]) / SOURCE
    if not source.is_file():
        print(f"the child-launch source is missing: {source}")
        return 1
    raw = _run_child_body(source.read_text(encoding="utf-8"))
    if raw is None:
        print("the child-launch path runChild stands nowhere")
        return 1
    body = _strip_comments(raw)
    findings: list[str] = []
    if "execve(" not in body or "envp.data()" not in body:
        findings.append("the child launch passes no environment array through execve")
    if "rows" not in body or "envp" not in body:
        findings.append("the child launch does not build its environment array from its rows")
    seen: set[str] = set()
    for match in FORBIDDEN.finditer(body):
        name = match.group(1)
        if name in seen:
            continue
        seen.add(name)
        line = next((item.strip() for item in body.splitlines() if name in item), name)
        findings.append(f"the child launch calls {name}(: {line}")
    if findings:
        print("; ".join(findings))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
