#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOLT=${BOLT:-/root/llvm-project/build-bolt2/bin/llvm-bolt}
SRC="$ROOT/bench/false_sharing_4threads.c"
LONG=/tmp/fs4_long.c
BIN="$ROOT/bench/generated/false-sharing-4t-long"
mkdir -p "$(dirname "$BIN")"

sed 's/#define ITER 25000000ULL/#define ITER 100000000ULL/' "$SRC" >"$LONG"
gcc -O2 -pthread -fno-toplevel-reorder -no-pie -Wl,--emit-relocs -o "$BIN" "$LONG"
rm -f /tmp/prof.fdata
"$BOLT" "$BIN" -instrument -o /tmp/fs4l.instr >/tmp/fs4l-instr.log 2>&1
/tmp/fs4l.instr >/dev/null
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs4l.reorder \
  -reorder-data=.data -reorder-data-code-refs >/tmp/fs4l-reorder.log 2>&1
"$BOLT" "$BIN" -data=/tmp/prof.fdata -o /tmp/fs4l.align \
  -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
  >/tmp/fs4l-align.log 2>&1
for i in 1 2 3 4 5; do
  r=$(/tmp/fs4l.reorder | awk '{print $1}')
  a=$(/tmp/fs4l.align | awk '{print $1}')
  echo "run$i reorder=$r align=$a"
done
