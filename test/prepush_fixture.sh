#!/bin/sh
set -u
cd "$(dirname "$0")/.."
set +e
bash tools/ci/prepush.sh --unknown-option >/dev/null 2>&1
status=$?
set -e
[ "$status" -eq 2 ]
