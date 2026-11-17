#!/usr/bin/env bash
# Compare BOLT split-functions vs no-split on SQLite(clang).
set -euo pipefail

BOLT="${BOLT:-/root/llvm-project/build-bolt/bin/llvm-bolt}"
BIN="${BIN:-/root/ccar/workloads/sqlite_clang_bolt}"
PROFILE="${PROFILE:-/tmp/prof.fdata}"
OUT="${OUT:-/root/ccar/workloads/sqlite-split-exp}"
mkdir -p "$OUT"

if [ ! -f "$PROFILE" ]; then
  echo "missing profile: $PROFILE" >&2
  exit 1
fi

echo "== split =="
"$BOLT" "$BIN" -data="$PROFILE" -o "$OUT/split" \
  -reorder-blocks=ext-tsp \
  -reorder-functions=cdsort \
  -split-functions \
  -split-all-cold \
  -dyno-stats >/tmp/sqlite-split.log 2>&1
tail -5 /tmp/sqlite-split.log

echo "== no-split =="
"$BOLT" "$BIN" -data="$PROFILE" -o "$OUT/nosplit" \
  -reorder-blocks=ext-tsp \
  -reorder-functions=cdsort \
  -split-functions=false \
  -dyno-stats >/tmp/sqlite-nosplit.log 2>&1
tail -5 /tmp/sqlite-nosplit.log

ls -lh "$OUT/split" "$OUT/nosplit"
