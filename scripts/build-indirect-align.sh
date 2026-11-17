#!/usr/bin/env bash
# Build aligned / misaligned indirect-call target microbenchmarks.
set -euo pipefail

ROOT="${ROOT:-/mnt/e/first_year_master/system_optimize/SO-project1}"
OUT="${OUT:-$ROOT/bench/generated/indirect-align}"
mkdir -p "$OUT"

for a in 64 4; do
  gcc -O2 -g -falign-functions="$a" -fno-plt -no-pie -Wl,--emit-relocs \
    -o "$OUT/align$a" "$ROOT/bench/indirect_align.c"
done

ls -lh "$OUT"/align64 "$OUT"/align4
echo "== entry addresses =="
for b in align64 align4; do
  echo "-- $b"
  nm -n "$OUT/$b" | grep -E ' fn[0-9]+$' | head -6
done
