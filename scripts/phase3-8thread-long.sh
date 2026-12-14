#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOLT=${BOLT:-/root/llvm-project/build-bolt2/bin/llvm-bolt}
SRC="$ROOT/bench/false_sharing_8threads.c"
LONG=/tmp/fs8_long.c
BIN="$ROOT/bench/generated/false-sharing-8t-long"
mkdir -p "$(dirname "$BIN")"

sed 's/#define ITER 10000000ULL/#define ITER 100000000ULL/' "$SRC" >"$LONG"
gcc -O2 -pthread -fno-toplevel-reorder -no-pie -Wl,--emit-relocs -o "$BIN" "$LONG"

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/fs8l.instr >/tmp/fs8l-instr.log 2>&1
/tmp/fs8l.instr >/dev/null
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs8l.reorder \
  -reorder-data=.data -reorder-data-code-refs >/tmp/fs8l-reorder.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs8l.align \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/fs8l-align.log 2>&1

nm -n /tmp/fs8l.align | grep -E ' g[0-7]$' | head -2
