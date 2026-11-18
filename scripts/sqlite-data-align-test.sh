#!/usr/bin/env bash
set -euo pipefail
BOLT=/root/llvm-project/build-bolt2/bin/llvm-bolt
BIN=/root/ccar/workloads/sqlite_clang_bolt
SQL=/mnt/e/first_year_master/system_optimize/SO-project1/bench/sqlite_workload.sql
OUT=/root/ccar/workloads/sqlite-data-align
mkdir -p "$OUT"

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/sqlite.data.instr >/tmp/sqlite-data-instr.log 2>&1
/tmp/sqlite.data.instr :memory: < "$SQL" >/dev/null

"$BOLT" "$BIN" -data=/tmp/prof.fdata -o "$OUT/reorder" \
  -reorder-data=.data -reorder-data-code-refs \
  -reorder-blocks=ext-tsp -reorder-functions=cdsort \
  -split-functions -split-all-cold >/tmp/sqlite-data-reorder.log 2>&1

"$BOLT" "$BIN" -data=/tmp/prof.fdata -o "$OUT/align" \
  -reorder-data=.data -reorder-data-code-refs \
  -reorder-data-cache-line-align \
  -reorder-blocks=ext-tsp -reorder-functions=cdsort \
  -split-functions -split-all-cold >/tmp/sqlite-data-align.log 2>&1

echo "== sizes =="
ls -lh "$OUT/reorder" "$OUT/align"
echo "== align log =="
grep -E 'reorder-data|Hot global|Total hot' /tmp/sqlite-data-align.log | tail -8
