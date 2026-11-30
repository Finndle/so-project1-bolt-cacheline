#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
BOLT=/root/llvm-project/build-bolt2/bin/llvm-bolt
BIN="$ROOT/bench/generated/false-sharing-bss"

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/bss.instr >/tmp/bss-instr.log 2>&1
/tmp/bss.instr >/dev/null
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/bss.reorder \
  -reorder-data=.bss -reorder-data-code-refs >/tmp/bss-reorder.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/bss.align \
  -reorder-data=.bss -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/bss-align.log 2>&1

echo "== align symbols =="
nm -n /tmp/bss.align | grep -E ' g[0-3]$' || true
grep -E 'reorder-data|ERROR' /tmp/bss-align.log | tail -5 || true
