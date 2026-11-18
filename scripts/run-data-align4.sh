#!/usr/bin/env bash
set -euo pipefail
DIR=/mnt/e/first_year_master/system_optimize/SO-project1/bench/generated/false-sharing-data
BOLT=/root/llvm-project/build-bolt2/bin/llvm-bolt
cd "$DIR"

rm -f /tmp/prof.fdata
"$BOLT" adjacent -instrument -o adjacent.instr2 >/tmp/data-instr2.log 2>&1
./adjacent.instr2
"$BOLT" adjacent -data=/tmp/prof.fdata -o adjacent.align4 \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/data-align4.log 2>&1
"$BOLT" adjacent -data=/tmp/prof.fdata -o adjacent.align4-inplace \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  -reorder-data-inplace >/tmp/data-align4-inplace.log 2>&1

echo "--- align4"
nm -n adjacent.align4 | grep -E ' [ab]$'
echo "--- align4 inplace"
nm -n adjacent.align4-inplace | grep -E ' [ab]$'
echo "--- log"
grep -E 'reorder-data|Hot global|Total hot' /tmp/data-align4.log | tail -10
