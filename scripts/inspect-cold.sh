#!/usr/bin/env bash
# Inspect cold sections/symbols in a BOLT output binary.
set -u
B="${1:-/root/ccar/workloads/sqlite-clang-out/sqlite.opt}"

echo "== sections =="
readelf -S "$B" | grep -E 'text|bolt' | head -30
echo
echo "== cold symbols (first 30) =="
nm -n -S "$B" | grep -i cold | head -30
echo
echo "== cold symbol count =="
nm -n -S "$B" | grep -ci cold
