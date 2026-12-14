#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/results/rerun"
for sz in 64 128 256; do
  bash "$ROOT/scripts/bench-ab.sh" /tmp/cl.reorder "/tmp/cl.$sz" 20 \
    > "$ROOT/results/rerun/cacheline-$sz.csv" 2>&1
done
