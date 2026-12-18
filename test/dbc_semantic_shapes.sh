#!/usr/bin/env bash
# Contract-semantic shape gate (055 B3): compiles scratch probes against the
# public contract header under each evaluation semantic and asserts the
# behavior each foundation contract record states. Every assertion prints an
# RDCT-CASE line.
#
# Usage: dbc_semantic_shapes.sh <source-root>
set -u

# Case tokens (rdct_deciding reads these literals):
# "dbc_semantic_shapes::contracts.ignore_predicate_unread"
# "dbc_semantic_shapes::contracts.ignore_no_abort"
# "dbc_semantic_shapes::contracts.ignore_always_on"
# "dbc_semantic_shapes::contracts.always_on_every_configuration"
# "dbc_semantic_shapes::contracts.quick_enforce_kills"
# "dbc_semantic_shapes::contracts.observe_continues"
# "dbc_semantic_shapes::contracts.default_enforce"
# "dbc_semantic_shapes::contracts.assert_independent_of_switch"

ROOT=${1:-.}
INC="$ROOT/include"
CXX=${CXX:-c++}
WORK=$(mktemp -d /tmp/sg-dbc-semantic.XXXXXX)
trap 'rm -rf "$WORK"' EXIT
failures=0

case_begin() { printf 'RDCT-CASE dbc_semantic_shapes::%s BEGIN\n' "$1"; }
case_end() {
  if [ "$2" = 0 ]; then
    printf 'RDCT-CASE dbc_semantic_shapes::%s PASS\n' "$1"
  else
    printf 'RDCT-CASE dbc_semantic_shapes::%s FAIL\n' "$1"
    failures=$((failures + 1))
  fi
}

compile() {
  local src=$1
  local out=$2
  shift 2
  "$CXX" -std=c++23 -I "$INC" "$@" "$src" -o "$out" 2>"$WORK/err.txt" || {
    echo "compile failed: $src" >&2
    cat "$WORK/err.txt" >&2
    return 1
  }
}

# 012: ignore evaluates no semantic-gated predicate.
cat >"$WORK/ignore_predicate.cpp" <<'CPP'
#include <speedgun-ng/dbc.hpp>
int evaluations = 0;
auto counting() -> bool { ++evaluations; return true; }
auto main() -> int { SG_REQUIRE(counting(), "ignore probe"); return evaluations; }
CPP
case_begin contracts.ignore_predicate_unread
if compile "$WORK/ignore_predicate.cpp" "$WORK/ignore_predicate" -DSG_CONTRACTS_SEMANTIC=0; then
  "$WORK/ignore_predicate"; rc=$?
  [ "$rc" = 0 ]; ok=$?
else ok=1; fi
case_end contracts.ignore_predicate_unread $ok

# 018: ignore emits no executable code for a gated site.
cat >"$WORK/ignore_no_abort.cpp" <<'CPP'
#include <cstdio>
#include <speedgun-ng/dbc.hpp>
auto main() -> int {
  SG_REQUIRE(false, "ignore gated");
  std::puts("continued");
  return 0;
}
CPP
case_begin contracts.ignore_no_abort
if compile "$WORK/ignore_no_abort.cpp" "$WORK/ignore_no_abort" -DSG_CONTRACTS_SEMANTIC=0; then
  out=$("$WORK/ignore_no_abort"); rc=$?
  [ "$rc" = 0 ] && [ "$out" = continued ]; ok=$?
else ok=1; fi
case_end contracts.ignore_no_abort $ok

# 018.1: the gated site is elided, and the always-on site stays active.
cat >"$WORK/ignore_always_on.cpp" <<'CPP'
#include <cstdio>
#include <speedgun-ng/dbc.hpp>
auto main() -> int {
  SG_REQUIRE(false, "ignore gated");
  std::puts("gated-passed");
  std::fflush(stdout);
  SG_REQUIRE_ALWAYS(false, "always-on");
  return 0;
}
CPP
case_begin contracts.ignore_always_on
if compile "$WORK/ignore_always_on.cpp" "$WORK/ignore_always_on" -DSG_CONTRACTS_SEMANTIC=0; then
  out=$("$WORK/ignore_always_on" 2>/dev/null); rc=$?
  [ "$rc" != 0 ] && [ "$out" = gated-passed ]; ok=$?
else ok=1; fi
case_end contracts.ignore_always_on $ok

# 036: always-on is enforced in every configuration.
cat >"$WORK/always_on.cpp" <<'CPP'
#include <speedgun-ng/dbc.hpp>
auto main() -> int { SG_REQUIRE_ALWAYS(false, "always-on"); return 0; }
CPP
case_begin contracts.always_on_every_configuration
ok=0
for semantic in 0 2 3; do
  if compile "$WORK/always_on.cpp" "$WORK/always_on_$semantic" "-DSG_CONTRACTS_SEMANTIC=$semantic"; then
    ( ulimit -c 0; "$WORK/always_on_$semantic" ) >/dev/null 2>&1
    rc=$?
    [ "$rc" = 0 ] && ok=1
  else ok=1; fi
done
case_end contracts.always_on_every_configuration $ok

# 013: quick_enforce terminates without invoking the observer.
cat >"$WORK/quick_enforce.cpp" <<'CPP'
#include <speedgun-ng/dbc.hpp>
auto main() -> int {
  sg::dbc::setObserver([](sg::dbc::ViolationRecord const&) {});
  SG_REQUIRE(false, "quick");
  return 0;
}
CPP
case_begin contracts.quick_enforce_kills
if compile "$WORK/quick_enforce.cpp" "$WORK/quick_enforce" -DSG_CONTRACTS_SEMANTIC=3; then
  ( ulimit -c 0; "$WORK/quick_enforce" ) >/dev/null 2>&1
  rc=$?
  [ "$rc" != 0 ]; ok=$?
else ok=1; fi
case_end contracts.quick_enforce_kills $ok

# 015: observe invokes the observer and continues.
cat >"$WORK/observe.cpp" <<'CPP'
#include <cstdio>
#include <speedgun-ng/dbc.hpp>
auto main() -> int {
  int seen = 0;
  sg::dbc::setObserver([&seen](sg::dbc::ViolationRecord const& r) {
    seen = static_cast<int>(r.kind == sg::dbc::Kind::PRECONDITION) + 1;
  });
  SG_REQUIRE(false, "observe");
  std::puts("continued");
  return seen == 2 ? 0 : 1;
}
CPP
case_begin contracts.observe_continues
if compile "$WORK/observe.cpp" "$WORK/observe" -DSG_CONTRACTS_SEMANTIC=1; then
  out=$("$WORK/observe"); rc=$?
  [ "$rc" = 0 ] && [ "$out" = continued ]; ok=$?
else ok=1; fi
case_end contracts.observe_continues $ok

# 016: the default semantic is enforce.
cat >"$WORK/default_semantic.cpp" <<'CPP'
#include <speedgun-ng/dbc.hpp>
auto main() -> int { return SG_CONTRACTS_SEMANTIC == 2 ? 0 : 1; }
CPP
case_begin contracts.default_enforce
if compile "$WORK/default_semantic.cpp" "$WORK/default_semantic"; then
  "$WORK/default_semantic"; ok=$?
else ok=1; fi
case_end contracts.default_enforce $ok

# 017.3: the contract switch does not change standard assert behavior.
cat >"$WORK/assert_switch.cpp" <<'CPP'
#include <cassert>
auto main() -> int { assert(false); return 0; }
CPP
case_begin contracts.assert_independent_of_switch
if compile "$WORK/assert_switch.cpp" "$WORK/assert_switch" -DSG_CONTRACTS_SEMANTIC=1; then
  ( ulimit -c 0; "$WORK/assert_switch" ) >/dev/null 2>&1
  rc=$?
  [ "$rc" != 0 ]; ok=$?
else ok=1; fi
case_end contracts.assert_independent_of_switch $ok

if [ "$failures" = 0 ]; then
  echo "dbc_semantic_shapes: every case passed"
  exit 0
fi
echo "dbc_semantic_shapes: $failures case(s) failed" >&2
exit 1
