#!/usr/bin/env bash
# Inspect available clang binaries for BOLT workload suitability.
set -u

for c in /root/llvm-install-debug/bin/clang /usr/bin/clang /usr/bin/clang-14; do
  if [ ! -x "$c" ]; then
    continue
  fi
  echo "=== $c"
  ls -lh "$c"
  "$c" --version | head -3
  file "$c"
  echo "--- relevant sections ---"
  readelf -S "$c" 2>/dev/null | grep -E '\.rela\.text|\.rela\.dyn|\.text' | head -8
  echo
done
