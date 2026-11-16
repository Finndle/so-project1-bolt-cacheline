#!/usr/bin/env bash
# Read-only probe of the WSL BOLT environment.
# Run from Windows: wsl.exe -d Ubuntu-22.04 -- bash /mnt/e/first_year_master/system_optimize/SO-project1/scripts/wsl-probe.sh

set -u

BOLT=/root/llvm-project/build-bolt/bin/llvm-bolt
SRC=/root/llvm-project
BUILD=/root/llvm-project/build-bolt

echo "== identity =="
id
echo "pwd=$(pwd)"
echo "date=$(date -Is)"
echo

echo "== llvm-bolt =="
command -v llvm-bolt || true
if [ -x "$BOLT" ]; then
  "$BOLT" --version | head -12
else
  echo "MISSING: $BOLT"
fi
echo

echo "== source git =="
if [ -d "$SRC/.git" ]; then
  cd "$SRC" || exit 0
  echo "HEAD=$(git rev-parse HEAD)"
  git log -1 --date=iso --format='commit=%H%nauthor_date=%ad%nsubject=%s'
  echo "branch=$(git branch --show-current)"
  echo "--- status (first 30) ---"
  git status --short | head -30
  echo "--- describe ---"
  git describe --always --dirty 2>/dev/null || true
else
  echo "MISSING git repo: $SRC"
fi
echo

echo "== build cache =="
if [ -f "$BUILD/CMakeCache.txt" ]; then
  grep -E '^(CMAKE_BUILD_TYPE|LLVM_ENABLE_ASSERTIONS|LLVM_ENABLE_PROJECTS|LLVM_TARGETS_TO_BUILD|CMAKE_CXX_COMPILER|LLVM_USE_LINKER|LLVM_ENABLE_LTO):' "$BUILD/CMakeCache.txt" || true
  echo "build_dir_size=$(du -sh "$BUILD" 2>/dev/null | awk '{print $1}')"
else
  echo "MISSING CMakeCache: $BUILD"
fi
echo

echo "== tools =="
for t in git cmake ninja clang clang++ perf llvm-bolt perf2bolt hyperfine taskset; do
  p=$(command -v "$t" 2>/dev/null || true)
  if [ -n "$p" ]; then
    printf '%-12s %s\n' "$t" "$p"
  else
    printf '%-12s MISSING\n' "$t"
  fi
done
echo

echo "== perf permission =="
cat /proc/sys/kernel/perf_event_paranoid 2>/dev/null || true
if command -v perf >/dev/null 2>&1; then
  perf stat -e cycles true >/dev/null 2>&1 && echo "perf stat: OK" || echo "perf stat: FAILED"
else
  echo "perf: not installed"
fi
echo

echo "== cache topology =="
lscpu | grep -E 'Model name|Socket|Core|Thread|L1i|L1d|L2|L3|NUMA' || true
echo

echo "== workloads / prior work =="
ls -la /root/bolt_test 2>/dev/null | head -20
echo "---"
ls -la /root/l6_workload 2>/dev/null | head -20
echo

echo "== cache-related BOLT options =="
if [ -x "$BOLT" ]; then
  "$BOLT" --help-hidden > /tmp/bolt-help.txt 2>/dev/null || true
  grep -i -E 'cache|conflict|reorder|align' /tmp/bolt-help.txt | head -100 || true
fi
echo

echo "== source keyword scan =="
if [ -d "$SRC/bolt" ]; then
  echo "--- rg L1i/cache conflict ---"
  if command -v rg >/dev/null 2>&1; then
    rg -n -i 'L1i|L1-i|set conflict|cache conflict|cache coloring' "$SRC/bolt" | head -80 || true
  else
    grep -RIni -E 'L1i|L1-i|set conflict|cache conflict|cache coloring' "$SRC/bolt" | head -80 || true
  fi
  echo "--- git log -S L1i ---"
  cd "$SRC" || exit 0
  git log --oneline -S 'L1i' -- bolt/ | head -20 || true
  echo "--- git log -S cache conflict ---"
  git log --oneline -S 'cache conflict' -- bolt/ | head -20 || true
  echo "--- files with CacheMetrics ---"
  grep -RIn 'CacheMetrics' "$SRC/bolt/lib" "$SRC/bolt/include" | head -40 || true
fi

echo
echo "== done =="
