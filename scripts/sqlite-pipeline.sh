#!/usr/bin/env bash
# SQLite end-to-end BOLT pipeline: baseline -> instrument -> profile -> optimize -> run.
set -euo pipefail

BOLT="${BOLT:-/root/llvm-project/build-bolt/bin/llvm-bolt}"
WORK="${WORK:-/root/ccar/workloads}"
BIN="${BIN:-$WORK/sqlite_bolt}"
OUT="${OUT:-/root/ccar/workloads/sqlite-out}"
SQL="${SQL:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/sqlite_workload.sql}"
mkdir -p "$OUT"
rm -f /tmp/prof.fdata

echo "== baseline =="
/usr/bin/time -f 'baseline wall=%e user=%U sys=%S maxrss=%MKB' \
  "$BIN" :memory: < "$SQL"

echo "== instrument =="
"$BOLT" "$BIN" -instrument -o "$OUT/sqlite.instr"

echo "== run instrumented =="
/usr/bin/time -f 'instrumented wall=%e user=%U sys=%S maxrss=%MKB' \
  "$OUT/sqlite.instr" :memory: < "$SQL"

echo "== profile =="
ls -lh /tmp/prof.fdata

echo "== optimize =="
"$BOLT" "$BIN" \
  -data=/tmp/prof.fdata \
  -o "$OUT/sqlite.opt" \
  -reorder-blocks=ext-tsp \
  -reorder-functions=cdsort \
  -split-functions \
  -split-all-cold \
  -dyno-stats

echo "== run optimized =="
/usr/bin/time -f 'optimized wall=%e user=%U sys=%S maxrss=%MKB' \
  "$OUT/sqlite.opt" :memory: < "$SQL"

echo "== sizes =="
ls -lh "$BIN" "$OUT/sqlite.opt"
