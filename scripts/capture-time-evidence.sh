#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
DIR="$ROOT/bench/generated/false-sharing-data"
OUT="$ROOT/results/raw/time-evidence-2026-12-01.txt"
cd "$DIR"

{
  echo '$ cd bench/generated/false-sharing-data'
  echo '$ /usr/bin/time -f "wall=%e user=%U sys=%S" ./adjacent.reorder5'
  for i in 1 2 3 4 5; do
    /usr/bin/time -f "run$i wall=%e user=%U sys=%S" ./adjacent.reorder5
  done
  echo
  echo '$ /usr/bin/time -f "wall=%e user=%U sys=%S" ./adjacent.align4'
  for i in 1 2 3 4 5; do
    /usr/bin/time -f "run$i wall=%e user=%U sys=%S" ./adjacent.align4
  done
  echo
  echo '$ nm -n adjacent.reorder5 | grep -E " [ab]$"'
  nm -n adjacent.reorder5 | grep -E ' [ab]$'
  echo '$ nm -n adjacent.align4 | grep -E " [ab]$"'
  nm -n adjacent.align4 | grep -E ' [ab]$'
} >"$OUT" 2>&1

cat "$OUT"
