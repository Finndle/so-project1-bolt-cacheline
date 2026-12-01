#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/e/first_year_master/system_optimize/SO-project1
cd "$ROOT"

echo "== files =="
for f in patch/0001-BOLT-data-align-prototype.patch docs/design.md docs/phase1-freeze.md \
         docker/Dockerfile docker/artifacts/llvm-bolt tests/reorder-data-cache-line-align.c; do
  test -f "$f" || { echo "MISSING $f"; exit 1; }
  echo "ok $f"
done

echo "== links =="
python3 scripts/check_links.py

echo "== hashes =="
sha256sum patch/0001-BOLT-data-align-prototype.patch docker/artifacts/llvm-bolt

echo "== tags =="
git tag -n | tail -3

echo "== docker clean-room =="
docker image inspect bolt-data-align:cleanroom >/dev/null
docker run --rm bolt-data-align:cleanroom | tail -3
