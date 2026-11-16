#!/usr/bin/env bash
# Repeated A/B timing for the generated layout microbenchmark.
# The binary reports CLOCK_MONOTONIC seconds on stdout; taskset pins it to one CPU.
set -euo pipefail

N="${1:-7}"
DIR="${DIR:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/generated}"
CPU="${CPU:-2}"

time_one() {
  taskset -c "$CPU" "$1" | tail -n 1
}

echo "run,variant,seconds"
time_one "$DIR/conflict" >/dev/null
time_one "$DIR/spread" >/dev/null

for i in $(seq 1 "$N"); do
  echo "$i,conflict,$(time_one "$DIR/conflict")"
  echo "$i,spread,$(time_one "$DIR/spread")"
done
