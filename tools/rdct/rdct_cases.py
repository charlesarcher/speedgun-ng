#!/usr/bin/env python3
"""Read a ctest JUnit file and list RDCT-CASE lines."""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET

CASE = re.compile(r"^RDCT-CASE ([a-z0-9_]+)::([a-z0-9_]+(?:\.[a-z0-9_]+)*) (BEGIN|PASS|FAIL|SKIP)(?: (.*))?$")


def read(path: str) -> list[dict]:
    tree = ET.parse(path)
    out = []
    for case in tree.iter("testcase"):
        test = case.get("name", "")
        out_text = "".join((case.find("system-out").text or "") if case.find("system-out") is not None else "")
        for line in out_text.splitlines():
            match = CASE.match(line.strip())
            if match:
                out.append({"test": match.group(1), "case": match.group(2), "state": match.group(3), "reason": match.group(4) or ""})
        if case.find("failure") is not None or case.find("error") is not None:
            out.append({"test": test, "case": "", "state": "FAILED", "reason": "ctest failure"})
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--junit", required=True)
    parser.add_argument("--format", choices=["json", "text"], default="text")
    args = parser.parse_args(argv)
    rows = read(args.junit)
    if args.format == "json":
        print(json.dumps(rows, indent=2))
    else:
        for row in rows:
            print(f"{row['test']}::{row['case']} {row['state']} {row['reason']}".rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
