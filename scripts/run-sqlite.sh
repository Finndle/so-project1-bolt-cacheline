#!/usr/bin/env bash
# Run the SQLite workload with wall-clock timing.
set -euo pipefail

BIN="${1:-/root/ccar/workloads/sqlite_bolt}"
SQL="${2:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/sqlite_workload.sql}"

if [ ! -x "$BIN" ]; then
  echo "missing executable: $BIN" >&2
  exit 1
fi

/usr/bin/time -f 'wall=%e user=%U sys=%S maxrss=%MKB' \
  "$BIN" :memory: < "$SQL"
