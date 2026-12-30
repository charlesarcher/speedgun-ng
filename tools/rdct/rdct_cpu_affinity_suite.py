"""Run the counters suite under one and two allowed cpus.

The rdct_product_cases entry reads the result file this test writes. The
suite itself is the real taskset run required by SG-HARN-EXECUTION-354.
"""

import json
import os
import subprocess
import sys
from pathlib import Path


def main(argv=None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    root = Path(args[0]).resolve()
    build = Path(args[1]).resolve()
    cpus = sorted(os.sched_getaffinity(0))
    result = {"cpus": cpus, "masks": [], "statuses": []}
    output = build / "cpu_affinity_result.json"
    if len(cpus) < 2:
        output.write_text(json.dumps(result) + "\n", encoding="utf-8")
        print("fewer than two allowed cpus", file=sys.stderr)
        return 1
    masks = [str(cpus[0]), f"{cpus[0]},{cpus[1]}"]
    result["masks"] = masks
    code = 0
    for mask in masks:
        jobs = str(mask.count(",") + 1)
        run = subprocess.run(["taskset", "-c", mask, "ctest", "--test-dir", str(build),
                              "-j", jobs, "-R", "^counters_", "--output-on-failure"],
                             cwd=root, capture_output=True, text=True)
        result["statuses"].append(run.returncode)
        if run.returncode != 0:
            code = 1
            print(f"counters suite failed on cpus {mask}:\n{run.stdout[-800:]}", file=sys.stderr)
    output.write_text(json.dumps(result) + "\n", encoding="utf-8")
    if code != 0:
        return code
    print(f"counters suite passed on cpus {masks[0]} and {masks[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
