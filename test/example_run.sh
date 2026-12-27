#!/usr/bin/env bash
# test/example_run.sh
# Run gate for the docs examples (019 T035; FR-034, FR-035, SC-14, D-12, D-15).
#
# Usage: example_run.sh [build-dir]
#
# Every docs_ target of example/docs/ runs through its own binary with
# run with a min-time floor of 0.01 seconds. A file passes when every benchmark
# result row, no row prints FAILED, and every SKIPPED row is one the file
# is one the file declares beside its registration with an
# `// example-run: expect-skip <instance>: <message>` marker. The list flag
# gives the registered set, so a row that vanished and a benchmark that never
# ran are both visible. A declared skip that never prints is a lie about the
# example, so the pairing is checked in both directions.
#
# The run captures the two streams into files of their own: a stderr line
# a benchmark writes beside its rows lands in the stderr file alone, so a
# row still starts at column 1 of the stdout the pairing reads, and the
# stderr prints beside any failure the check names.
#
# The build directory holds the docs_ binaries. The CMake test passes it as the
# first argument; a manual run can set SG_BUILD_DIR instead. With neither, the
# gate fails and names both.
#
# Exit 0 clean, 1 on a violation.

set -uo pipefail

ROOT=$(cd "${BASH_SOURCE[0]%/*}/.." && pwd)

BUILD_DIR=${1:-${SG_BUILD_DIR:-}}
if [ -z "$BUILD_DIR" ]; then
  echo "FAIL: no build directory: pass it as the first argument or set" >&2
  echo "      SG_BUILD_DIR" >&2
  exit 1
fi

WORKDIR=$(mktemp -d)
cleanup() { rm -rf "$WORKDIR"; }
trap cleanup EXIT

check_one() {
  local source=$1 name=$2 binary="$BUILD_DIR/example/docs_$2"
  if [ ! -x "$binary" ]; then
    echo "FAIL: docs_$name has no built binary at $binary" >&2
    return 1
  fi

  local listed
  listed=$("$binary" --list 2>/dev/null)
  if [ -z "$listed" ]; then
    echo "FAIL: docs_$name lists no registered benchmark" >&2
    return 1
  fi

  local run_out run_err code output errors
  run_out=$(mktemp)
  run_err=$(mktemp)
  "$binary" --min-time=0.01 >"$run_out" 2>"$run_err"
  code=$?
  output=$(cat "$run_out")
  errors=$(cat "$run_err")
  rm -f "$run_out" "$run_err"

  # Here-strings keep an early grep -q exit from closing a pipe while
  # pipefail is set; the printf writer would otherwise see SIGPIPE.
  if grep -q 'FAILED' <<<"$output" || grep -q 'FAILED' <<<"$errors"; then
    echo "FAIL: docs_$name printed a FAILED row" >&2
    grep 'FAILED' <<<"$(printf '%s\n' "$output" "$errors")" >&2
    return 1
  fi
  if [ "$code" -ne 0 ]; then
    echo "FAIL: docs_$name exited $code" >&2
    printf '%s\n' "$errors" >&2
    return 1
  fi

  local declared_pairs printed_pairs declared printed ok=1 instance expectation
  declared_pairs=$(grep -o 'example-run: expect-skip .*' "$source" \
    | sed 's/^example-run: expect-skip //')
  printed_pairs=$(printf '%s\n' "$output" \
    | sed -n 's/^\([^ ]*\)[[:space:]]\+SKIPPED:[[:space:]]*\(.*[^[:space:]]\)[[:space:]]*$/\1: \2/p')
  declared=$(printf '%s\n' "$declared_pairs" | sed 's/: .*//')
  printed=$(printf '%s\n' "$printed_pairs" | sed 's/: .*//')

  while IFS= read -r instance; do
    [ -z "$instance" ] && continue
    if ! grep -q "^$instance" <<<"$output"; then
      echo "FAIL: docs_$name registered $instance but printed no row" >&2
      ok=0
      continue
    fi
    if grep -qxF "$instance" <<<"$printed"; then
      if ! grep -qxF "$instance" <<<"$declared"; then
        echo "FAIL: docs_$name skipped $instance without declaring it" >&2
        ok=0
      fi
    else
      if grep -qxF "$instance" <<<"$declared"; then
        echo "FAIL: docs_$name declares a skip for $instance that did not print" >&2
        ok=0
      fi
    fi
  done <<EOF
$listed
EOF

  while IFS= read -r expectation; do
    [ -z "$expectation" ] && continue
    instance=${expectation%%: *}
    if ! grep -qxF "$expectation" <<<"$printed_pairs"; then
      if grep -qxF "$instance" <<<"$printed"; then
        echo "FAIL: docs_$name printed another message for $instance" >&2
      else
        echo "FAIL: docs_$name declares a skip for $instance that did not print" >&2
      fi
      ok=0
    fi
  done <<EOF
$declared_pairs
EOF

  if [ "$ok" -ne 1 ]; then
    printf '%s\n' "$errors" >&2
    return 1
  fi
  echo "PASS: docs_$name ($(printf '%s\n' "$listed" | grep -c .) instances)"
  return 0
}

status=0
sources=("$ROOT"/example/docs/*.cpp)
index=0
running=0
for source in "${sources[@]}"; do
  name=$(basename "$source" .cpp)
  slot=$index
  (
    check_one "$source" "$name" >"$WORKDIR/$slot.out" 2>"$WORKDIR/$slot.err"
    echo $? >"$WORKDIR/$slot.rc"
  ) &
  index=$((index + 1))
  running=$((running + 1))
  if [ "$running" -ge 4 ]; then
    wait -n || true
    running=$((running - 1))
  fi
done
wait
for ((i=0; i<index; i++)); do
  cat "$WORKDIR/$i.out"
  cat "$WORKDIR/$i.err" >&2
  [ "$(cat "$WORKDIR/$i.rc")" -eq 0 ] || status=1
done

exit "$status"
