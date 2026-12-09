#!/usr/bin/env bash
set -euo pipefail

cd /work
mkdir -p out

echo "== llvm-bolt =="
llvm-bolt --version | head -6

echo "== build workload =="
if [ -x /work/adjacent ]; then
  cp /work/adjacent out/adjacent
else
  gcc -O2 -pthread -fno-toplevel-reorder -no-pie -Wl,--emit-relocs \
    -o out/adjacent bench/false_sharing_data.c
fi

echo "== profile =="
rm -f /tmp/prof.fdata
llvm-bolt out/adjacent -instrument -o out/adjacent.instr
out/adjacent.instr >/dev/null

echo "== layouts =="
llvm-bolt out/adjacent -data=/tmp/prof.fdata -o out/reorder \
  -reorder-data=.data -reorder-data-code-refs
llvm-bolt out/adjacent -data=/tmp/prof.fdata -o out/align \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align

echo "== data symbols =="
echo "-- reorder"
nm -n out/reorder | grep -E ' [ab]$'
echo "-- align"
nm -n out/align | grep -E ' [ab]$'

echo "== correctness =="
r_out=$(out/reorder | cut -d' ' -f2-)
a_out=$(out/align | cut -d' ' -f2-)
echo "reorder values: $r_out"
echo "align values:   $a_out"
test "$r_out" = "$a_out"

echo "== A/B (20 runs) =="
echo "run,reorder,align" > out/result.csv
for i in $(seq 1 20); do
  r=$(out/reorder | awk '{print $1}')
  a=$(out/align | awk '{print $1}')
  echo "$i,$r,$a" | tee -a out/result.csv
done

python3 - <<'PY'
import csv, statistics
rows = list(csv.DictReader(open('/work/out/result.csv')))
r = [float(x['reorder']) for x in rows]
a = [float(x['align']) for x in rows]
mr, ma = statistics.median(r), statistics.median(a)
print(f"median reorder={mr:.6f}s align={ma:.6f}s gain={(mr-ma)/mr*100:.2f}%")
PY
