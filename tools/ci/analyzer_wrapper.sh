#!/usr/bin/env bash
# PATH launcher for the exact analyzer result cache.  Install a symlink
# named clang-tidy or cppcheck pointing at this file ahead of the real
# tools; the basename selects which tool is wrapped.
set -euo pipefail
self_dir=$(cd "$(dirname "$0")" && pwd)
script=$(readlink -f "$0")
root=$(cd "$(dirname "$script")/../.." && pwd)
tool=$(basename "$0")
clean_path=$(printf '%s' "${PATH:-}" | tr ':' '\n' | grep -vxF "$self_dir" | paste -sd: -)
real=$(PATH="$clean_path" command -v "$tool" || true)
if [ -z "$real" ]; then
  echo "analyzer wrapper: real $tool not found on PATH" >&2
  exit 127
fi
py="$root/.venv/bin/python"
if [ ! -x "$py" ]; then
  echo "run uv sync" >&2
  exit 2
fi
exec "$py" "$root/tools/ci/analyzer_cache.py" "$tool" "$real" "$@"
