#!/usr/bin/env bash
# Fail when the analyzer log holds a finding on a check that .clang-tidy
# names in WarningsAsErrors.
#
# Usage: analyzer_gate.sh <findings-log> <clang-tidy-file> [label]
#
# The label prefixes each summary line; CI passes its shard name. The
# exit status is 0 when no finding names a gate check, 1 when at least
# one does, and 2 when the findings log is absent.
set -euo pipefail

findings=${1:-findings.txt}
clang_tidy=${2:-.clang-tidy}
label=${3:-analyzer}

if [[ ! -f "$findings" ]]; then
  echo "analyzer-gate: findings log not found: $findings" >&2
  exit 2
fi

gate=$(sed -nE "s/^WarningsAsErrors: '?([^']*)'?.*/\1/p" "$clang_tidy")
hits=0
for check in ${gate//,/ }; do
  hits=$((hits + $(grep -c ":${check}\$" "$findings" || true)))
done
printf '%s: %s findings\n' "$label" "$(wc -l < "$findings")"
printf '%s: %s findings on the gate checks (%s)\n' \
  "$label" "$hits" "$gate"
test "$hits" -eq 0
