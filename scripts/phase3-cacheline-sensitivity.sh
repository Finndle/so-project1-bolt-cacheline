#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
BOLT=/root/llvm-project/build-bolt2/bin/llvm-bolt
BIN="$ROOT/bench/generated/false-sharing-data/adjacent"

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/cl.instr >/tmp/cl-instr.log 2>&1
/tmp/cl.instr >/dev/null

"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/cl.reorder \
  -reorder-data=.data -reorder-data-code-refs >/tmp/cl-reorder.log 2>&1
for sz in 64 128 256; do
  "$BOLT" "$BIN" -data=/tmp/prof.fdata -o "/tmp/cl.$sz" \
    -reorder-data=.data -reorder-data-code-refs \
    -reorder-data-cache-line-align -reorder-data-cache-line-size="$sz" \
    >"/tmp/cl-$sz.log" 2>&1
  echo "-- $sz"
  nm -n "/tmp/cl.$sz" | grep -E ' [ab]$'
done
