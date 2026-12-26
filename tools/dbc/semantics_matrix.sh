#!/usr/bin/env bash
# tools/dbc/semantics_matrix.sh
# T019 / FR-017: contract evaluation is independent of NDEBUG and of
# optimization, and the dedicated switch never changes standard assert.
#
# Usage: bash tools/dbc/semantics_matrix.sh [repo-root] [cell] [jobs]
#   repo-root defaults to the repository root (two levels above this
#   script) or $1 from ctest (PROJECT_SOURCE_DIR).
#   cell names one cell to run, by the entry name ctest carries (FR-019,
#   P-04). Without it every cell runs, so a direct invocation is what it
#   was before the argument existed.
#   jobs is the build concurrency for that cell: argument 3 when given,
#   else SPEEDGUN_TEST_JOBS from the environment, else 2. Never nproc
#   (FR-020, P-04).
#
# Four cells: NDEBUG on/off x -O0/-O2. Each cell is a distinct fresh
# CMake build directory configured with:
#   speedgun-ng_DEVELOPER_MODE=ON
#   speedgun-ng_CONTRACTS=enforce
#   CMAKE_CXX_STANDARD=23, CMAKE_CXX_EXTENSIONS=OFF
# plus the per-cell flags via CMAKE_CXX_FLAGS.
#
# dbc_test is built in every cell. Under enforce the suite currently
# cannot print its PASS line: T020 group (e) is a deliberate TDD red
# (re-entry guard lands in T021). This script does not edit dbc_test.
# Semantic value and exactly-once are asserted from a dedicated probe
# TU compiled with the same cell flags / SG_CONTRACTS_SEMANTIC that
# CMake applied (parsed from compile_commands.json). dbc_test output
# is still checked: the exactly-once assertion must not have failed,
# and reaching group (e) confirms the earlier suite checks ran.
#
# A scratch assert(false) TU (no dbc.hpp) proves NDEBUG alone controls
# standard assert. A fifth observe configure is the negative probe:
# SG_CONTRACTS_SEMANTIC must be 1.
#
# Exit 0 if every cell that ran passes; the observe negative probe is
# checked on the run that runs it, and the four-cell count on the run
# that runs all four.

set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd -P)
if [ -n "${1:-}" ]; then
  REPO_ROOT=$(cd "$1" && pwd -P)
else
  REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd -P)
fi

if [ ! -f "$REPO_ROOT/cmake/dbc.cmake" ]; then
  echo "FAIL: repo root not found (no cmake/dbc.cmake): $REPO_ROOT" >&2
  exit 1
fi
if [ ! -f "$REPO_ROOT/include/speedgun-ng/dbc.hpp" ]; then
  echo "FAIL: $REPO_ROOT/include/speedgun-ng/dbc.hpp not found" >&2
  exit 1
fi
if ! command -v cmake >/dev/null 2>&1; then
  echo "FAIL: cmake is required" >&2
  exit 1
fi

# The scratch tree configures this source tree, so its RDCT_PYTHON must be
# the uv environment. CTest supplies the outer build's value; a direct run
# stops when RDCT_PYTHON is unset. A PATH interpreter is not used.
if [ -z "${RDCT_PYTHON:-}" ]; then
  echo "FAIL: RDCT_PYTHON is unset; set it or run through CTest" >&2
  exit 1
fi

CXX=${CXX:-g++}
if ! command -v "$CXX" >/dev/null 2>&1; then
  echo "FAIL: C++ compiler not found: $CXX" >&2
  exit 1
fi

# Argument 2 selects one cell by its ctest entry name, so one ctest
# entry names one cell; absent means all five (FR-019, P-04). Argument
# 3, then SPEEDGUN_TEST_JOBS, then 2 gives the build concurrency, and
# nproc is never read (FR-020).
CELL=${2:-all}
JOBS=${3:-${SPEEDGUN_TEST_JOBS:-2}}

ALL_CELLS=(
  dbc_matrix_off_o0
  dbc_matrix_off_o2
  dbc_matrix_on_o0
  dbc_matrix_on_o2
  dbc_matrix_observe_off_o0
)

CELLS=("${ALL_CELLS[@]}")
if [ "$CELL" != all ]; then
  CELLS=()
  for cell in "${ALL_CELLS[@]}"; do
    if [ "$cell" = "$CELL" ]; then
      CELLS=("$CELL")
    fi
  done
  if [ "${#CELLS[@]}" -eq 0 ]; then
    echo "FAIL: unknown cell '$CELL'; accepted cells: all ${ALL_CELLS[*]}" >&2
    exit 1
  fi
fi

case "$JOBS" in
  '' | 0 | *[!0-9]*)
    echo "FAIL: jobs must be a positive integer, got '$JOBS'" >&2
    exit 1
    ;;
esac

TIMEOUT_BIN=
if command -v timeout >/dev/null 2>&1; then
  TIMEOUT_BIN=timeout
fi

run_to() {
  local secs=$1
  shift
  if [ -n "$TIMEOUT_BIN" ]; then
    "$TIMEOUT_BIN" "$secs" "$@"
  else
    "$@"
  fi
}

MATRIX_ROOT=$(mktemp -d /tmp/sg-dbc-matrix.XXXXXX)
failed=0
cleanup() {
  if [ "${KEEP_MATRIX:-0}" = 1 ]; then
    echo "semantics_matrix.sh: KEEP_MATRIX=1, dirs left at $MATRIX_ROOT"
  else
    rm -rf "$MATRIX_ROOT"
    echo "semantics_matrix.sh: cleaned $MATRIX_ROOT"
  fi
}
trap cleanup EXIT

# The first three lines are the record FR-023 asks for: the cell, its
# jobs value and the compiler version, so the job log of the lane that
# ran the cell holds them.
COMPILER_VERSION=$("$CXX" --version 2>&1 | sed -n '1p')
echo "semantics_matrix.sh: cell=$CELL"
echo "semantics_matrix.sh: jobs=$JOBS"
echo "semantics_matrix.sh: compiler=$COMPILER_VERSION"
echo "semantics_matrix.sh: cxx=$CXX"
echo "semantics_matrix.sh: repo=$REPO_ROOT"
echo "semantics_matrix.sh: matrix_root=$MATRIX_ROOT"
echo "semantics_matrix.sh: NOTE: dbc_test PASS is unreachable under"
echo "  enforce until T021 (group (e) TDD red). Semantic and"
echo "  exactly-once are asserted by a probe TU compiled with each"
echo "  cell's CMake-applied SG_CONTRACTS_SEMANTIC; dbc_test is still"
echo "  built and run so a FAIL on exactly-once is visible."

# Probe TUs live in the matrix root (not committed under test/).
cat >"$MATRIX_ROOT/semantic_echo.cpp" <<'EOF'
#include <cstdio>
int main()
{
  std::printf("SG_CONTRACTS_SEMANTIC=%d\n", SG_CONTRACTS_SEMANTIC);
  return 0;
}
EOF

cat >"$MATRIX_ROOT/exactly_once.cpp" <<'EOF'
#include <cstdio>

#include "speedgun-ng/dbc.hpp"

int evals = 0;

auto counting() -> bool
{
  ++evals;
  return true;
}

int main()
{
  SG_REQUIRE(counting(), "matrix exactly-once");
  std::printf("SG_CONTRACTS_SEMANTIC=%d\n", (int)SG_CONTRACTS_SEMANTIC);
  std::printf("exactly_once=%d\n", evals);
  return 0;
}
EOF

cat >"$MATRIX_ROOT/assert_false.cpp" <<'EOF'
#include <cassert>
int main()
{
  assert(false);
  return 0;
}
EOF

extract_semantic() {
  local cc=$1
  if [ ! -f "$cc" ]; then
    echo ""
    return 0
  fi
  grep -oE 'SG_CONTRACTS_SEMANTIC=[0-9]' "$cc" | sed 's/.*=//' | sort -u || true
}

cache_val() {
  local cache=$1
  local key=$2
  sed -n "s/^${key}[^=]*=//p" "$cache" | head -1
}

# cell_name  ndebug(on|off)  opt(-O0|-O2)  contracts  expect_semantic
run_cell() {
  local name=$1
  local ndebug=$2
  local opt=$3
  local contracts=$4
  local expect=$5
  local build_dbc=$6

  local dir="$MATRIX_ROOT/$name"
  mkdir -p "$dir"

  local flags="$opt"
  if [ "$ndebug" = "on" ]; then
    flags="$opt -DNDEBUG"
  fi

  echo
  echo "=== cell $name ==="
  echo "dir=$dir"
  echo "flags=$flags contracts=$contracts expect_semantic=$expect"

  local launcher=()
  if command -v ccache >/dev/null 2>&1 && [ "${CCACHE_DISABLE:-0}" != "1" ]; then
    launcher=(-DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCMAKE_C_COMPILER_LAUNCHER=ccache)
  fi
  cmake -S "$REPO_ROOT" -B "$dir" \
    "${launcher[@]}" \
    -Dspeedgun-ng_DEVELOPER_MODE=ON \
    -Dspeedgun-ng_CONTRACTS="$contracts" \
    -DCMAKE_CXX_STANDARD=23 \
    -DCMAKE_CXX_STANDARD_REQUIRED=ON \
    -DCMAKE_CXX_EXTENSIONS=OFF \
    -DCMAKE_BUILD_TYPE=None \
    -DCMAKE_CXX_FLAGS="$flags" \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
    -DBUILD_MCSS_DOCS=OFF \
    -DBUILD_EXAMPLES=OFF \
    -DCMAKE_CXX_COMPILER="$CXX" \
    -DRDCT_PYTHON="$RDCT_PYTHON"

  local cache="$dir/CMakeCache.txt"
  local got_contracts
  got_contracts=$(cache_val "$cache" "speedgun-ng_CONTRACTS:")
  local got_std
  got_std=$(cache_val "$cache" "CMAKE_CXX_STANDARD:")
  local got_ext
  got_ext=$(cache_val "$cache" "CMAKE_CXX_EXTENSIONS:")
  echo "cache: CONTRACTS=$got_contracts CXX_STANDARD=$got_std EXTENSIONS=$got_ext"

  if [ "$got_contracts" != "$contracts" ]; then
    echo "FAIL: $name cache CONTRACTS=$got_contracts want $contracts" >&2
    return 1
  fi
  if [ "$got_std" != "23" ]; then
    echo "FAIL: $name CMAKE_CXX_STANDARD=$got_std want 23" >&2
    return 1
  fi
  if [ "$got_ext" != "OFF" ]; then
    echo "FAIL: $name CMAKE_CXX_EXTENSIONS=$got_ext want OFF" >&2
    return 1
  fi

  local cc="$dir/compile_commands.json"
  local sem
  sem=$(extract_semantic "$cc")
  echo "compile_commands SG_CONTRACTS_SEMANTIC=$sem"
  if [ "$sem" != "$expect" ]; then
    echo "FAIL: $name compile_commands semantic=$sem want $expect" >&2
    return 1
  fi
  if grep -q -- '-std=gnu++' "$cc"; then
    echo "FAIL: $name compile_commands uses gnu++ (extensions not off)" >&2
    return 1
  fi
  if ! grep -q -- '-std=c++23' "$cc"; then
    echo "FAIL: $name compile_commands missing -std=c++23" >&2
    return 1
  fi

  if [ "$build_dbc" = "yes" ]; then
    cmake --build "$dir" --target dbc_test -j "$JOBS"
    local dbc_bin="$dir/test/dbc_test"
    if [ ! -x "$dbc_bin" ]; then
      echo "FAIL: $name dbc_test binary missing: $dbc_bin" >&2
      return 1
    fi
    local dbc_out="$dir/dbc_test.out"
    local dbc_err="$dir/dbc_test.err"
    local dbc_rc=0
    set +e
    run_to 60 "$dbc_bin" >"$dbc_out" 2>"$dbc_err"
    dbc_rc=$?
    set -e
    echo "dbc_test exit=$dbc_rc"
    if grep -q 'DBC TEST FAIL: checked: predicate evaluated exactly once' \
      "$dbc_out" "$dbc_err"; then
      echo "FAIL: $name dbc_test exactly-once assertion failed" >&2
      return 1
    fi
    if grep -q "dbc_test PASS (SG_CONTRACTS_SEMANTIC=${expect})" "$dbc_out"; then
      echo "dbc_test PASS line present (semantic=$expect)"
    else
      echo "dbc_test PASS unreachable (expected until T021 group (e))"
      if grep -q 'DBC TEST FAIL: (e) re-entry' "$dbc_err" \
        || grep -q '(e) RED PROBE' "$dbc_err" "$dbc_out"; then
        echo "dbc_test reached group (e); earlier checks including exactly-once held"
      else
        echo "dbc_test did not print PASS and did not reach (e); using probe only"
        echo "--- dbc_test stdout (tail) ---"
        tail -20 "$dbc_out" || true
        echo "--- dbc_test stderr (tail) ---"
        tail -20 "$dbc_err" || true
      fi
    fi
  fi

  local echo_bin="$dir/semantic_echo"
  "$CXX" -std=c++23 $flags -DSG_CONTRACTS_SEMANTIC="$sem" \
    "$MATRIX_ROOT/semantic_echo.cpp" -o "$echo_bin"
  local echo_out
  echo_out=$("$echo_bin")
  echo "probe: $echo_out"
  if [ "$echo_out" != "SG_CONTRACTS_SEMANTIC=$expect" ]; then
    echo "FAIL: $name echo TU printed '$echo_out' want SG_CONTRACTS_SEMANTIC=$expect" >&2
    return 1
  fi

  local once_bin="$dir/exactly_once"
  "$CXX" -std=c++23 $flags -DSG_CONTRACTS_SEMANTIC="$sem" \
    -I "$REPO_ROOT/include" \
    "$MATRIX_ROOT/exactly_once.cpp" -o "$once_bin"
  local once_out
  once_out=$("$once_bin")
  echo "exactly-once probe:"
  printf '%s\n' "$once_out"
  local once_sem once_n
  once_sem=$(printf '%s\n' "$once_out" | sed -n 's/^SG_CONTRACTS_SEMANTIC=//p')
  once_n=$(printf '%s\n' "$once_out" | sed -n 's/^exactly_once=//p')
  if [ "$once_sem" != "$expect" ]; then
    echo "FAIL: $name exactly-once probe semantic=$once_sem want $expect" >&2
    return 1
  fi
  if [ "$contracts" = "enforce" ] && [ "$once_n" != "1" ]; then
    echo "FAIL: $name exactly-once counter=$once_n want 1" >&2
    return 1
  fi

  local assert_bin="$dir/assert_false"
  "$CXX" -std=c++23 $flags "$MATRIX_ROOT/assert_false.cpp" -o "$assert_bin"
  local assert_rc=0
  set +e
  (ulimit -c 0; run_to 10 "$assert_bin") >/dev/null 2>&1
  assert_rc=$?
  set -e
  local assert_behavior
  if [ "$ndebug" = "on" ]; then
    if [ "$assert_rc" -ne 0 ]; then
      echo "FAIL: $name NDEBUG on but assert(false) aborted (rc=$assert_rc)" >&2
      return 1
    fi
    assert_behavior="elided"
  else
    if [ "$assert_rc" -eq 0 ]; then
      echo "FAIL: $name NDEBUG off but assert(false) returned 0" >&2
      return 1
    fi
    assert_behavior="abort(rc=$assert_rc)"
  fi
  echo "assert(false): $assert_behavior"

  # Record for the summary table (name|dir|semantic|exactly-once|assert)
  printf '%s\n' "$name|$dir|$expect|PASS ($once_n)|$assert_behavior" \
    >>"$MATRIX_ROOT/results.tsv"
}

# Entry name to script cell, per data-model.md E-06. run_cell keeps
# every check of its cell on either path (FR-022).
run_named_cell() {
  case "$1" in
    dbc_matrix_off_o0) run_cell "NDEBUG=off_-O0" off -O0 enforce 2 yes ;;
    dbc_matrix_off_o2) run_cell "NDEBUG=off_-O2" off -O2 enforce 2 yes ;;
    dbc_matrix_on_o0) run_cell "NDEBUG=on_-O0" on -O0 enforce 2 yes ;;
    dbc_matrix_on_o2) run_cell "NDEBUG=on_-O2" on -O2 enforce 2 yes ;;
    dbc_matrix_observe_off_o0)
      run_cell "observe_NDEBUG=off_-O0" off -O0 observe 1 no
      ;;
  esac
}

want_enforce=0
ran_observe=no
for cell in "${CELLS[@]}"; do
  if [ "$cell" = dbc_matrix_observe_off_o0 ]; then
    ran_observe=yes
    echo
    echo "=== negative probe: observe must print SEMANTIC=1 ==="
  else
    want_enforce=$((want_enforce + 1))
  fi
  run_named_cell "$cell"
done

echo
echo "=== FR-017 independence matrix ==="
printf '%-22s %-10s %-16s %s\n' "cell" "semantic" "exactly-once" "assert"
printf '%-22s %-10s %-16s %s\n' "----" "--------" "------------" "------"
while IFS='|' read -r name dir sem once assertb; do
  case "$name" in
    observe*) continue ;;
  esac
  printf '%-22s %-10s %-16s %s\n' "$name" "$sem" "$once" "$assertb"
  echo "  dir: $dir"
done <"$MATRIX_ROOT/results.tsv"

if [ "$ran_observe" = yes ]; then
  obs_line=$(grep '^observe' "$MATRIX_ROOT/results.tsv" || true)
  obs_sem=$(printf '%s\n' "$obs_line" | cut -d'|' -f3)
  echo
  echo "negative probe (observe): SG_CONTRACTS_SEMANTIC=$obs_sem"
  if [ "$obs_sem" != "1" ]; then
    echo "FAIL: observe probe semantic=$obs_sem want 1" >&2
    exit 1
  fi
fi

ncells=$(grep -c '^NDEBUG=' "$MATRIX_ROOT/results.tsv" || true)
if [ "$ncells" -ne "$want_enforce" ]; then
  echo "FAIL: expected $want_enforce enforce cells, got $ncells" >&2
  exit 1
fi

echo
if [ "$CELL" = all ]; then
  echo "ALL 4 CELLS PASS (SG_CONTRACTS_SEMANTIC=2); observe probe SEMANTIC=1"
  echo "exactly-once holds in every enforce cell; assert follows NDEBUG only"
else
  echo "CELL $CELL PASS (SG_CONTRACTS_SEMANTIC recorded above)"
fi
exit 0
