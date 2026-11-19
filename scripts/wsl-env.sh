#!/usr/bin/env bash
# Source this file inside WSL: source scripts/wsl-env.sh
# Pins the local BOLT build used for the course project.

export LLVM_SRC="${LLVM_SRC:-/root/llvm-project}"
export BOLT_BUILD="${BOLT_BUILD:-$LLVM_SRC/build-bolt2}"
export BOLT="${BOLT:-$BOLT_BUILD/bin/llvm-bolt}"
export PERF2BOLT="${PERF2BOLT:-$BOLT_BUILD/bin/perf2bolt}"

if [ -d "$BOLT_BUILD/bin" ]; then
  export PATH="$BOLT_BUILD/bin:$PATH"
fi

bolt_version() {
  "$BOLT" --version | head -8
}

bolt_check() {
  if [ ! -x "$BOLT" ]; then
    echo "ERROR: llvm-bolt not found at $BOLT" >&2
    return 1
  fi
  bolt_version
}
