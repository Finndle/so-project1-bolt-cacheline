#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOLT=${BOLT:-/root/llvm-project/build-bolt2/bin/llvm-bolt}
BIN="$ROOT/bench/generated/false-sharing-4t"
mkdir -p "$(dirname "$BIN")"
if [ ! -x "$BIN" ]; then
  gcc -O2 -pthread -fno-toplevel-reorder -no-pie -Wl,--emit-relocs \
    -o "$BIN" "$ROOT/bench/false_sharing_4threads.c"
fi

rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/fs4.instr >/tmp/fs4-instr.log 2>&1
/tmp/fs4.instr >/dev/null
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs4.reorder \
  -reorder-data=.data -reorder-data-code-refs >/tmp/fs4-reorder.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs4.align \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/fs4-align.log 2>&1

echo "== align symbols =="
nm -n /tmp/fs4.align | grep -E ' g[0-3]$'
grep reorder-data /tmp/fs4-align.log || true
