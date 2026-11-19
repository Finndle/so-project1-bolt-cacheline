#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
BOLT=/root/llvm-project/build-bolt2/bin/llvm-bolt
BIN="$ROOT/bench/generated/false-sharing-data/adjacent"

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/eval.instr >/tmp/eval-instr.log 2>&1
/tmp/eval.instr >/dev/null

"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/eval.base >/tmp/eval-base.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/eval.reorder \
  -reorder-data=.data -reorder-data-code-refs >/tmp/eval-reorder.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/eval.align \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/eval-align.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/eval.alignonly \
  -reorder-data=.data -reorder-data-cache-line-align >/tmp/eval-alignonly.log 2>&1

for f in base reorder align alignonly; do
  echo "-- $f"
  nm -n "/tmp/eval.$f" | grep -E ' [ab]$'
  grep -E 'reorder-data' "/tmp/eval-$f.log" 2>/dev/null || true
done
