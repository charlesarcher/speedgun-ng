#!/usr/bin/env python3
"""Coverage gate: the decided share of the ctest run log (055 C2).

Coverage is measured from the JUnit file the test job writes. With no run
file there is no coverage claim, so the gate fails.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c


def default_junit() -> Path:
    return Path(os.environ.get("RDCT_BUILD_DIR", str(c.ROOT / "build"))) / "ctest-junit.xml"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require", type=int, default=100)
    parser.add_argument("--junit", default=None)
    args = parser.parse_args(argv)
    if args.require > 100:
        print("refuse: --require must be at most 100", file=sys.stderr)
        return 2
    junit = Path(args.junit) if args.junit else default_junit()
    if not junit.exists():
        print(f"rdct coverage: no run file {junit}; run ctest with --output-junit", file=sys.stderr)
        return 1
    import rdct_verify_run
    return rdct_verify_run.main(["--junit", str(junit), "--require", str(args.require)])


if __name__ == "__main__":
    raise SystemExit(main())
