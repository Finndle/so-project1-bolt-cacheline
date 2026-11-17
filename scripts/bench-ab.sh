#!/usr/bin/env bash
set -euo pipefail
A="${1:?usage: bench-ab.sh A B [N]}"
B="${2:?usage: bench-ab.sh A B [N]}"
N="${3:-20}"
echo "run,a,b"
for i in $(seq 1 "$N"); do
  echo "$i,$("$A" | awk '{print $1}'),$("$B" | awk '{print $1}')"
done
