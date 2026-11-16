#!/usr/bin/env bash
# Print BOLT cache metrics on the smoke workload.
set -euo pipefail

BOLT=/root/llvm-project/build-bolt/bin/llvm-bolt
WORK=/root/l6_workload
OUT=/tmp/ccar-smoke
mkdir -p "$OUT"

if [ ! -f /tmp/prof.fdata ]; then
  echo "missing /tmp/prof.fdata; run scripts/bolt-smoke.sh first" >&2
  exit 1
fi

"$BOLT" "$WORK/workloads_bolt_target" \
  "-data=/tmp/prof.fdata" \
  -o "$OUT/app.metrics" \
  -reorder-blocks=ext-tsp \
  -reorder-functions=cdsort \
  -split-functions \
  -split-all-cold \
  -print-cache-metrics
