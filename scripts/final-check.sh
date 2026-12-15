#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "== files =="
FILES=(
  patch/0001-BOLT-data-align-prototype.patch
  docker/Dockerfile
  docker/artifacts/llvm-bolt
  docker/bolt-data-align-slim.tar.gz
  "51290713114 葛逸涛 系统优化课程项目1设计报告.docx"
  "51290713114 葛逸涛 系统优化课程项目1设计报告.pdf"
  README.md
)
for f in "${FILES[@]}"; do
  test -f "$f" || { echo "MISSING $f"; exit 1; }
  echo "ok $f"
done

echo "== patch apply check =="
if [ -d /root/llvm-project ]; then
  EXPECTED=5bd538799a5dccc133375554b279cb5f34e772d5
  ACTUAL="$(git -C /root/llvm-project rev-parse HEAD)"
  if [ "$ACTUAL" != "$EXPECTED" ]; then
    echo "HEAD mismatch: $ACTUAL != $EXPECTED"
    exit 1
  fi
  echo "HEAD matches fixed snapshot: $EXPECTED"
  TMP="$(mktemp -d)"
  git -C /root/llvm-project worktree add --detach "$TMP" HEAD >/dev/null 2>&1
  git -C "$TMP" apply --check "$ROOT/patch/0001-BOLT-data-align-prototype.patch"
  git -C /root/llvm-project worktree remove --force "$TMP" >/dev/null 2>&1
  echo "patch applies to clean HEAD"
else
  echo "skip: /root/llvm-project not found"
fi

echo "== links =="
python3 scripts/check_links.py

echo "== hashes =="
sha256sum patch/0001-BOLT-data-align-prototype.patch docker/artifacts/llvm-bolt

echo "== docker image =="
docker load -i docker/bolt-data-align-slim.tar.gz
OUT="$(docker run --rm bolt-data-align:slimflat-final)"
echo "$OUT" | tail -3
GAIN="$(echo "$OUT" | sed -n 's/.*gain=\([-0-9.]*\)%.*/\1/p' | tail -1)"
if [ -z "$GAIN" ]; then
  echo "NO GAIN VALUE"
  exit 1
fi
awk -v g="$GAIN" 'BEGIN { if (g <= 0.0) exit 1 }'
echo "gain=${GAIN}% (>0%)"
