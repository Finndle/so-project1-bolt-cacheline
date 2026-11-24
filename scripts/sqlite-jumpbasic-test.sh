#!/usr/bin/env bash
set -euo pipefail
BOLT=/root/llvm-project/build-bolt2/bin/llvm-bolt
BIN=/root/ccar/workloads/sqlite_clang_bolt
SQL=/mnt/e/first_year_master/system_optimize/SO-project1/bench/sqlite_workload.sql

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/sqlite.instr2 >/tmp/sqlite-instr2.log 2>&1
/tmp/sqlite.instr2 :memory: < "$SQL" >/dev/null

"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/sqlite.reorder2 \
  -reorder-data=.data -reorder-data-code-refs -jump-tables=basic \
  >/tmp/sqlite-reorder2.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/sqlite.align2 \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  -jump-tables=basic >/tmp/sqlite-align2.log 2>&1

echo "== logs =="
grep -E "reorder-data|jump table" /tmp/sqlite-align2.log | tail -5 || true
