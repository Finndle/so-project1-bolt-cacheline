#!/usr/bin/env bash
set -euo pipefail
OUT=${1:-/mnt/e/first_year_master/system_optimize/SO-project1/results/raw/false-sharing-matrix-2026-11-19.csv}
echo "run,base,reorder,align,alignonly" > "$OUT"
for i in $(seq 1 30); do
  b=$(/tmp/eval.base | awk '{print $1}')
  r=$(/tmp/eval.reorder | awk '{print $1}')
  a=$(/tmp/eval.align | awk '{print $1}')
  o=$(/tmp/eval.alignonly | awk '{print $1}')
  echo "$i,$b,$r,$a,$o" | tee -a "$OUT"
done
