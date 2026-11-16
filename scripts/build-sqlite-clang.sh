#!/usr/bin/env bash
# Build SQLite with the LLVM-internal clang, keeping relocations for BOLT.
set -euo pipefail

CC="${CC:-/root/llvm-install-debug/bin/clang}"
SRC="${SRC:-/root/ccar/workloads/sqlite-amalgamation-3540100}"
OUT="${OUT:-/root/ccar/workloads/sqlite_clang_bolt}"

if [ ! -x "$CC" ]; then
  echo "missing clang: $CC" >&2
  exit 1
fi

"$CC" --version | head -3
"$CC" -O2 -g \
  -fno-plt \
  -fuse-ld=lld -no-pie -Wl,--emit-relocs \
  -o "$OUT" \
  "$SRC/sqlite3.c" "$SRC/shell.c" \
  -ldl -lpthread -lm

ls -lh "$OUT"
file "$OUT"
readelf -S "$OUT" | grep -E '\.rela\.text|\.text' | head -5
