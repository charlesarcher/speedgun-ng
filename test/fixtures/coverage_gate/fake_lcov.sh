#!/usr/bin/env bash
# A stand-in for lcov that reads the DA lines of the trace named last and
# prints the summary line coverage_gate.sh consumes.
info="${@: -1}"
total=$(grep -c '^DA:' "$info")
hit=$(grep -E '^DA:[0-9]+,([1-9][0-9]*)$' "$info" | wc -l)
if [[ ${total} -eq 0 ]]; then
  printf 'lines.......: no data found\n'
else
  awk -v hit="${hit}" -v total="${total}" 'BEGIN { printf "lines.......: %.1f%% (%d of %d lines)\n", 100*hit/total, hit, total }'
fi
printf 'branches....: no data found\n'
