#!/usr/bin/env bash
set -euo pipefail
DIR="${DIR:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/generated/false-sharing-data}"
N="${1:-20}"
echo "run,variant,seconds"
for i in $(seq 1 "$N"); do
  echo "$i,adjacent,$("$DIR/adjacent" | awk '{print $1}')"
  echo "$i,aligned,$("$DIR/aligned" | awk '{print $1}')"
done
