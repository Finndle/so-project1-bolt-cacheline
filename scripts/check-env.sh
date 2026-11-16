#!/usr/bin/env bash
# CCAR project environment check (Linux / Docker)
# Usage: bash scripts/check-env.sh

set -u

echo "== CCAR environment check =="
echo "Time: $(date '+%Y-%m-%d %H:%M:%S %z')"
echo "Host: $(hostname)"
echo "Kernel: $(uname -a)"
echo

echo "== OS =="
if [ -f /etc/os-release ]; then
  . /etc/os-release
  echo "${PRETTY_NAME:-unknown}"
fi
echo

echo "== Tools =="
missing_required=0
check_tool() {
  local name="$1"
  local required="$2"
  if command -v "$name" >/dev/null 2>&1; then
    printf '[OK]   %-12s %s\n' "$name" "$(command -v "$name")"
  else
    if [ "$required" = "required" ]; then
      printf '[FAIL] %-12s missing\n' "$name"
      missing_required=1
    else
      printf '[WARN] %-12s missing\n' "$name"
    fi
  fi
}
check_tool git required
check_tool cmake required
check_tool ninja required
check_tool clang required
check_tool clang++ required
check_tool perf optional
check_tool llvm-bolt optional
check_tool docker optional
check_tool hyperfine optional
check_tool python3 optional
echo

echo "== Versions =="
command -v git   >/dev/null 2>&1 && git --version
command -v cmake >/dev/null 2>&1 && cmake --version | head -1
command -v ninja >/dev/null 2>&1 && ninja --version
command -v clang >/dev/null 2>&1 && clang --version | head -1
command -v perf  >/dev/null 2>&1 && perf --version
command -v llvm-bolt >/dev/null 2>&1 && llvm-bolt --version | head -3
echo

echo "== CPU / cache / memory =="
if command -v lscpu >/dev/null 2>&1; then
  lscpu | grep -E 'Model name|Socket|Core|Thread|L1i|L1d|L2|L3|NUMA' || true
fi
echo "Memory: $(free -h 2>/dev/null | awk '/^Mem:/{print $2}' || echo unknown)"
echo "Disk:"
df -h . 2>/dev/null || true
echo

echo "== perf permissions =="
if [ -r /proc/sys/kernel/perf_event_paranoid ]; then
  echo "perf_event_paranoid=$(cat /proc/sys/kernel/perf_event_paranoid)"
  echo "Note: <=1 is usually needed for user-space sampling; -1 for all events."
else
  echo "perf_event_paranoid: not readable"
fi
if command -v perf >/dev/null 2>&1; then
  if perf stat -e cycles true >/dev/null 2>&1; then
    echo "[OK] perf stat works"
  else
    echo "[WARN] perf stat failed (container permissions?)"
  fi
fi
echo

echo "== Project =="
if [ -d .git ]; then
  echo "[OK] git repo"
  git status --short
  git log -1 --oneline 2>/dev/null || true
else
  echo "[WARN] not a git repo"
fi
echo

if [ "$missing_required" -ne 0 ]; then
  echo "RESULT: FAIL, missing required tools."
  exit 1
fi

echo "RESULT: basic checks done."
