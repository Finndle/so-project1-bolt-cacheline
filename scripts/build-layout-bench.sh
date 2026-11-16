#!/usr/bin/env bash
# Build the synthetic layout benchmark.
# Default: 32 one-cache-line hot functions, enough repetitions for ~0.1-0.5s.
set -euo pipefail

ROOT="${ROOT:-/mnt/e/first_year_master/system_optimize/SO-project1}"
OUT="$ROOT/bench/generated"
REPS="${REPS:-2000000}"

python3 "$ROOT/bench/gen_layout_bench.py" \
  --out "$OUT" \
  --n 32 \
  --hot-iters 1 \
  --hot-body 8 \
  --reps "$REPS"

cd "$OUT"
gcc -O2 -g -fno-plt -no-pie -Wl,--emit-relocs -o conflict conflict.S main.c
gcc -O2 -g -fno-plt -no-pie -Wl,--emit-relocs -o spread spread.S main.c

echo "== occupancy =="
python3 "$ROOT/bench/cache_occupancy.py" conflict --hot-bytes 64
python3 "$ROOT/bench/cache_occupancy.py" spread --hot-bytes 64

echo "== sizes =="
ls -lh conflict spread
