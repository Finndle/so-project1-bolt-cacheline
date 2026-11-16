#!/usr/bin/env bash
# End-to-end BOLT smoke test using the existing l6_workload.
# Run: wsl.exe -d Ubuntu-22.04 -- bash /mnt/e/.../scripts/bolt-smoke.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/wsl-env.sh"

WORK="${1:-/root/l6_workload}"
OUT="${2:-/tmp/ccar-smoke}"
mkdir -p "$OUT"
rm -f /tmp/prof.fdata "$OUT"/*

echo "== BOLT =="
bolt_check
echo "work=$WORK out=$OUT"
echo

echo "== baseline =="
"$WORK/workloads_bolt_target" compute 300
echo

echo "== instrument =="
"$BOLT" "$WORK/workloads_bolt_target" -instrument -o "$OUT/app.instr"
echo

echo "== run instrumented =="
"$OUT/app.instr" compute 300
echo

echo "== profile =="
ls -l /tmp/prof.fdata
echo

echo "== optimize =="
"$BOLT" "$WORK/workloads_bolt_target" \
  -data=/tmp/prof.fdata \
  -o "$OUT/app.opt" \
  -reorder-blocks=ext-tsp \
  -reorder-functions=cdsort \
  -split-functions \
  -split-all-cold \
  -dyno-stats
echo

echo "== run optimized =="
"$OUT/app.opt" compute 300
echo

echo "== outputs =="
ls -lh "$OUT"
