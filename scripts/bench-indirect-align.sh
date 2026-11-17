#!/usr/bin/env bash
# Repeated A/B for indirect-call target alignment.
set -euo pipefail

N="${1:-10}"
DIR="${DIR:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/generated/indirect-align}"
CPU="${CPU:-2}"

time_one() {
  taskset -c "$CPU" "$1" | awk '{print $1}'
}

echo "run,variant,seconds"
time_one "$DIR/align64" >/dev/null
time_one "$DIR/align4" >/dev/null

for i in $(seq 1 "$N"); do
  echo "$i,aligned,$(time_one "$DIR/align64")"
  echo "$i,misaligned,$(time_one "$DIR/align4")"
done
