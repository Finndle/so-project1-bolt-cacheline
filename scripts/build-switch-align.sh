#!/usr/bin/env bash
# Build aligned/misaligned switch target microbenchmarks.
set -euo pipefail

ROOT="${ROOT:-/mnt/e/first_year_master/system_optimize/SO-project1}"
OUT="${OUT:-$ROOT/bench/generated/switch-align}"
mkdir -p "$OUT"

gcc -O2 -g -falign-jumps=64 -falign-labels=4 -fno-plt -no-pie \
  -Wl,--emit-relocs -o "$OUT/align64" "$ROOT/bench/switch_align.c"
gcc -O2 -g -falign-jumps=4 -falign-labels=4 -fno-plt -no-pie \
  -Wl,--emit-relocs -o "$OUT/align4" "$ROOT/bench/switch_align.c"

ls -lh "$OUT"/align64 "$OUT"/align4
