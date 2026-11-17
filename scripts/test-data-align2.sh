#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
DIR="$ROOT/bench/generated/false-sharing-data"
BOLT=/root/llvm-project/build-bolt/bin/llvm-bolt
mkdir -p "$DIR"

gcc -O2 -pthread -fno-toplevel-reorder -no-pie -Wl,--emit-relocs \
  -o "$DIR/adjacent" "$ROOT/bench/false_sharing_data.c"
cd "$DIR"
echo "--- native symbols"
nm -n adjacent | grep -E ' [ab]$'

rm -f /tmp/prof.fdata
"$BOLT" adjacent -instrument -o adjacent.instr >/tmp/data-instr.log 2>&1
./adjacent.instr
"$BOLT" adjacent -data=/tmp/prof.fdata -o adjacent.reorder \
  -reorder-data=.data >/tmp/data-reorder.log 2>&1
"$BOLT" adjacent -data=/tmp/prof.fdata -o adjacent.align \
  -reorder-data=.data -reorder-data-cache-line-align >/tmp/data-align.log 2>&1

echo "--- reorder"
nm -n adjacent.reorder | grep -E ' [ab]$'
echo "--- align"
nm -n adjacent.align | grep -E ' [ab]$'
echo "--- log"
grep -E 'reorder-data|Hot global|Total hot|Memory stats' /tmp/data-align.log | tail -12
