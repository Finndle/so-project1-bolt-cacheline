#!/usr/bin/env bash
# Build a Release + assertions BOLT for performance experiments.
# Usage: bash scripts/build-bolt-release.sh [build_dir]
set -euo pipefail

SRC="${LLVM_SRC:-/root/llvm-project}"
BUILD="${1:-$SRC/build-bolt-release}"
JOBS="${JOBS:-6}"

if [ ! -d "$SRC/llvm" ]; then
  echo "ERROR: LLVM source not found at $SRC" >&2
  exit 1
fi

echo "== configure =="
cmake -G Ninja -S "$SRC/llvm" -B "$BUILD" \
  -DCMAKE_BUILD_TYPE=Release \
  -DLLVM_ENABLE_ASSERTIONS=ON \
  -DLLVM_ENABLE_PROJECTS=bolt \
  -DLLVM_TARGETS_TO_BUILD=X86 \
  -DLLVM_ENABLE_TERMINFO=OFF \
  -DCMAKE_C_COMPILER=/root/llvm-install-debug/bin/clang \
  -DCMAKE_CXX_COMPILER=/root/llvm-install-debug/bin/clang++ \
  -DLLVM_USE_LINKER=lld

echo "== build (-j$JOBS) =="
time ninja -C "$BUILD" -j"$JOBS" bolt

echo "== done =="
"$BUILD/bin/llvm-bolt" --version | head -8
du -sh "$BUILD"
