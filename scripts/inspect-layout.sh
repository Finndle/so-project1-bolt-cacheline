#!/usr/bin/env bash
# Show function addresses/alignment for the layout microbenchmark.
set -euo pipefail

BIN="${1:?usage: inspect-layout.sh <binary> [count]}"
N="${2:-32}"

echo "== $BIN =="
nm -n "$BIN" | grep -E ' fn_[0-9]+$' | head -n "$N"
