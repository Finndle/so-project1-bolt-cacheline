#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOLT=${BOLT:-/root/llvm-project/build-bolt2/bin/llvm-bolt}
BIN="$ROOT/bench/generated/false-sharing-8t"
mkdir -p "$(dirname "$BIN")"
if [ ! -x "$BIN" ]; then
  gcc -O2 -pthread -fno-toplevel-reorder -no-pie -Wl,--emit-relocs \
    -o "$BIN" "$ROOT/bench/false_sharing_8threads.c"
fi

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/fs8.instr >/tmp/fs8-instr.log 2>&1
/tmp/fs8.instr >/dev/null
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs8.reorder \
  -reorder-data=.data -reorder-data-code-refs >/tmp/fs8-reorder.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs8.align \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/fs8-align.log 2>&1

echo "== align symbols =="
nm -n /tmp/fs8.align | grep -E ' g[0-7]$'
grep reorder-data /tmp/fs8-align.log || true
