#!/usr/bin/env bash
set -euo pipefail
cd /mnt/e/first_year_master/system_optimize/SO-project1/bench/generated/false-sharing-data
clear
printf '\033]0;BOLT 2-thread time evidence\007'
echo "BOLT 2-thread /usr/bin/time  |  $(date '+%Y-%m-%d %H:%M:%S')"
echo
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
echo "screenshot window will stay open for 60s"
sleep 60
