#!/usr/bin/env bash
set -euo pipefail
DIR=/mnt/e/first_year_master/system_optimize/SO-project1/bench/generated/false-sharing-data
BOLT=/root/llvm-project/build-bolt/bin/llvm-bolt
cd "$DIR"

"$BOLT" adjacent -data=/tmp/prof.fdata -o adjacent.align3 \
  -reorder-data=.data \
  -reorder-data-code-refs \
  -reorder-data-cache-line-align >/tmp/data-align3.log 2>&1

echo "--- symbols"
nm -n adjacent.align3 | grep -E ' [ab]$'
echo "--- log"
grep -E 'reorder-data|Hot global|Total hot|Memory stats' /tmp/data-align3.log | tail -15
