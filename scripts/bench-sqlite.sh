#!/usr/bin/env bash
# Repeated A/B timing for SQLite baseline vs BOLT-optimized.
# Usage: bash scripts/bench-sqlite.sh [iterations]
set -euo pipefail

N="${1:-7}"
BASE="${BASE:-/root/ccar/workloads/sqlite_bolt}"
OPT="${OPT:-/root/ccar/workloads/sqlite-out/sqlite.opt}"
SQL="${SQL:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/sqlite_workload.sql}"

for bin in "$BASE" "$OPT"; do
  [ -x "$bin" ] || { echo "missing executable: $bin" >&2; exit 1; }
done

time_one() {
  local bin="$1"
  /usr/bin/time -f '%e' "$bin" :memory: < "$SQL" 2>&1 >/dev/null
}

echo "run,bin,seconds"
# Warmup
time_one "$BASE" >/dev/null
time_one "$OPT" >/dev/null

for i in $(seq 1 "$N"); do
  echo "$i,baseline,$(time_one "$BASE")"
  echo "$i,optimized,$(time_one "$OPT")"
done
