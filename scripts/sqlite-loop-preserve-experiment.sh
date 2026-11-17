#!/usr/bin/env bash
# Compare default split vs split-preserve-hot-loops on SQLite(clang).
set -euo pipefail

BOLT="${BOLT:-/root/llvm-project/build-bolt/bin/llvm-bolt}"
BIN="${BIN:-/root/ccar/workloads/sqlite_clang_bolt}"
PROFILE="${PROFILE:-/tmp/prof.fdata}"
OUT="${OUT:-/root/ccar/workloads/sqlite-loop-exp}"
mkdir -p "$OUT"

echo "== default split =="
"$BOLT" "$BIN" -data="$PROFILE" -o "$OUT/default" \
  -reorder-blocks=ext-tsp \
  -reorder-functions=cdsort \
  -split-functions \
  -split-all-cold \
  -dyno-stats >/tmp/loop-default.log 2>&1
grep -E 'splitting separates|BOLT-INFO: [0-9]+ Functions' /tmp/loop-default.log | tail -5

echo "== preserve hot loops =="
"$BOLT" "$BIN" -data="$PROFILE" -o "$OUT/preserve" \
  -reorder-blocks=ext-tsp \
  -reorder-functions=cdsort \
  -split-functions \
  -split-all-cold \
  -split-preserve-hot-loops \
  -dyno-stats >/tmp/loop-preserve.log 2>&1
grep -E 'splitting separates|BOLT-INFO: [0-9]+ Functions' /tmp/loop-preserve.log | tail -5

ls -lh "$OUT/default" "$OUT/preserve"
