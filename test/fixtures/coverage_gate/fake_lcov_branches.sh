#!/usr/bin/env bash
# A stand-in for lcov that reads DA and BRDA lines and prints the line and
# branch summary coverage_gate.sh consumes.
info="${@: -1}"
total=$(grep -c '^DA:' "$info")
hit=$(grep -E '^DA:[0-9]+,([1-9][0-9]*)$' "$info" | wc -l)
if [[ ${total} -eq 0 ]]; then
  printf 'lines.......: no data found\n'
else
  awk -v hit="${hit}" -v total="${total}" 'BEGIN { printf "lines.......: %.1f%% (%d of %d lines)\n", 100*hit/total, hit, total }'
fi
btotal=$(grep -c '^BRDA:' "$info")
bhit=$(awk -F, '/^BRDA:/ { if ($4+0 > 0) c++ } END { print c+0 }' "$info")
if [[ ${btotal} -eq 0 ]]; then
  printf 'branches....: no data found\n'
else
  awk -v hit="${bhit}" -v total="${btotal}" 'BEGIN { printf "branches....: %.1f%% (%d of %d branches)\n", 100*hit/total, hit, total }'
fi
