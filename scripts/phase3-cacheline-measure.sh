#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
for sz in 64 128 256; do
  bash "$ROOT/scripts/bench-ab.sh" /tmp/cl.reorder "/tmp/cl.$sz" 20 \
    > "$ROOT/results/raw/cacheline-$sz-2026-11-24.csv" 2>&1
done
