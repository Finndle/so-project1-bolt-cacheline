#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
OUT="$ROOT/results/raw/time-evidence-8thread-2026-12-01.txt"
REORDER=/tmp/fs8.reorder
ALIGN=/tmp/fs8.align
TMP=/tmp/fs8-evidence.csv

{
  echo '$ for i in $(seq 1 10); do'
  echo '>   r=$(/tmp/fs8.reorder | awk "{print \$1}")'
  echo '>   a=$(/tmp/fs8.align   | awk "{print \$1}")'
  echo '>   echo "run$i reorder=$r align=$a"'
  echo '> done'
  echo "run,reorder,align" >"$TMP"
  for i in $(seq 1 10); do
    r=$("$REORDER" | awk '{print $1}')
    a=$("$ALIGN" | awk '{print $1}')
    echo "run$i reorder=$r align=$a"
    echo "$i,$r,$a" >>"$TMP"
  done

  echo
  echo '$ python3 - <<EOF  # median / gain'
  python3 - "$TMP" <<'PY'
import csv, statistics, sys
rows = list(csv.DictReader(open(sys.argv[1])))
r = [float(x['reorder']) for x in rows]
a = [float(x['align']) for x in rows]
mr, ma = statistics.median(r), statistics.median(a)
print(f"n={len(r)}")
print(f"reorder median={mr:.6f}s mean={statistics.mean(r):.6f}s")
print(f"align   median={ma:.6f}s mean={statistics.mean(a):.6f}s")
print(f"median gain={(mr-ma)/mr*100:.2f}%")
PY
  echo 'EOF'

  echo
  echo '$ nm -n /tmp/fs8.reorder | grep -E " g[0-7]$"'
  nm -n "$REORDER" | grep -E ' g[0-7]$'
  echo '$ nm -n /tmp/fs8.align | grep -E " g[0-7]$"'
  nm -n "$ALIGN" | grep -E ' g[0-7]$'
} >"$OUT" 2>&1

cat "$OUT"
