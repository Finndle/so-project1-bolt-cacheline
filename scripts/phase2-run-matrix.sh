#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT=${1:-"$ROOT/results/rerun/false-sharing-matrix.csv"}
mkdir -p "$(dirname "$OUT")"
echo "run,base,reorder,align,alignonly" > "$OUT"
for i in $(seq 1 30); do
  b=$(/tmp/eval.base | awk '{print $1}')
  r=$(/tmp/eval.reorder | awk '{print $1}')
  a=$(/tmp/eval.align | awk '{print $1}')
  o=$(/tmp/eval.alignonly | awk '{print $1}')
  echo "$i,$b,$r,$a,$o" | tee -a "$OUT"
done
