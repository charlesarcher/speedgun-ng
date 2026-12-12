"""Prose checks over extracted requirement text."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

BANNED = re.compile(r"\b(honest(?:ly)?|candidly|frankly|transparently|actually|basically|essentially|simply|just|very|importantly|in order to)\b", re.I)
LEADING = re.compile(r"(?:^|[.!?]\s+)(This|That|These|Those|It)\b")
EM = re.compile("[\u2014]|--+")


def check_text(label: str, text: str) -> list[str]:
    out = []
    # XI.6 exempts code spans and commands from prose findings.
    prose = re.sub(r"`[^`]*`", "", text)
    if EM.search(prose):
        out.append(f"PROSE-EM {label}: em dash or double hyphen")
    for match in LEADING.finditer(prose):
        out.append(f"PROSE-PRONOUN {label}: bare leading pronoun {match.group(1)}")
    for match in BANNED.finditer(prose):
        out.append(f"PROSE-WORD {label}: banned word {match.group(0)}")
    for sentence in re.split(r"(?<=[.!?])\s+", prose):
        if len(sentence.split()) > 25:
            out.append(f"PROSE-LONG {label}: sentence exceeds 25 words")
    return out


def errors() -> list[str]:
    out: list[str] = []
    for rec in c.all_requirements():
        rid = rec.get("id", "<missing>")
        out.extend(check_text(f"requirement {rid}", rec.get("statement", "")))
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()
    found = errors()
    if args.format == "json":
        print(json.dumps({"errors": found, "count": len(found)}, indent=2))
    else:
        for line in found:
            print(line)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
