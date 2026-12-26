"""Build the thread-sanitized recorder test in a scratch tree.

The rdct_product_cases entry requires this binary in a normal or address/UB
sanitized lane. The TSan lane already carries build/tsan/test/counters_recorder_test
and does not run this test.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main(argv=None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    root = Path(args[0]).resolve()
    build_root = Path(args[1]).resolve()
    scratch = build_root / "tsan-scratch"
    binary = scratch / "test" / "counters_recorder_test"
    if binary.is_file() and os.access(binary, os.X_OK):
        print(f"built {binary}")
        return 0
    with tempfile.TemporaryDirectory(prefix="rdct-tsan-cap-") as cap:
        source = Path(cap) / "cap.cpp"
        source.write_text("int main() { return 0; }\n", encoding="utf-8")
        probe = subprocess.run(
            [os.environ.get("CXX", "c++"), "-fsanitize=thread", str(source),
             "-o", str(Path(cap) / "cap")], capture_output=True, text=True)
        if probe.returncode != 0:
            print("thread sanitizer runtime absent; scratch build skipped")
            return 0
    configure = subprocess.run(
        ["cmake", "--preset=ci-tsan", "-B", str(scratch)],
        cwd=root, capture_output=True, text=True)
    if configure.returncode != 0:
        print(configure.stdout + configure.stderr)
        return configure.returncode
    build = subprocess.run(
        ["cmake", "--build", str(scratch), "--target", "counters_recorder_test",
         "--parallel", str(min(4, os.cpu_count() or 2))],
        cwd=root, capture_output=True, text=True)
    if build.returncode != 0:
        print(build.stdout + build.stderr)
        return build.returncode
    binary = scratch / "test" / "counters_recorder_test"
    if not binary.is_file():
        print(f"missing {binary}", file=sys.stderr)
        return 1
    print(f"built {binary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
