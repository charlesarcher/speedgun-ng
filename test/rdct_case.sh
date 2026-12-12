#!/bin/sh
# Print RDCT-CASE lines from a POSIX shell gate. The caller prints PASS only
# after every assertion in the block, and FAIL before exit when one fails.
rdct_case_begin() { printf 'RDCT-CASE %s BEGIN\n' "$1"; }
rdct_case_pass() { printf 'RDCT-CASE %s PASS\n' "$1"; }
rdct_case_fail() { printf 'RDCT-CASE %s FAIL\n' "$1"; }
rdct_case_skip() { printf 'RDCT-CASE %s SKIP %s\n' "$1" "${2:-}"; }
