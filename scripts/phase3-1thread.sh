#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOLT=${BOLT:-/root/llvm-project/build-bolt2/bin/llvm-bolt}
SRC="$ROOT/bench/false_sharing_1thread.c"
BIN=/tmp/fs1.base
rm -f "$BIN" /tmp/fs1.* /tmp/prof.fdata
gcc -O2 -pthread -fno-toplevel-reorder -no-pie -Wl,--emit-relocs -o "$BIN" "$SRC"
"$BOLT" "$BIN" -instrument -o /tmp/fs1.instr >/tmp/fs1-instr.log 2>&1
/tmp/fs1.instr >/dev/null
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs1.reorder \
  -reorder-data=.data -reorder-data-code-refs >/tmp/fs1-reorder.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs1.align \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/fs1-align.log 2>&1
for i in $(seq 1 100); do
  r=$(/tmp/fs1.reorder 2>&1 >/dev/null | sed -n 's/^wall=//p')
  a=$(/tmp/fs1.align 2>&1 >/dev/null | sed -n 's/^wall=//p')
  echo "$i,$r,$a"
done
echo "addresses:"
nm -n /tmp/fs1.reorder | grep -E ' [ab]$' || true
nm -n /tmp/fs1.align | grep -E ' [ab]$' || true
