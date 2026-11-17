#!/usr/bin/env bash
# BOLT-level layout experiment:
#   packed  = BOLT default-ish function packing
#   aligned = force every function to a 4KB boundary (L1i set conflict)
set -euo pipefail

BOLT="${BOLT:-/root/llvm-project/build-bolt/bin/llvm-bolt}"
DIR="${DIR:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/generated}"
ORDER="$DIR/order.txt"
PACKED="$DIR/conflict.bolt.packed"
ALIGNED="$DIR/conflict.bolt.4k"

echo "== BOLT =="
"$BOLT" --version | head -5

echo "== packed =="
"$BOLT" "$DIR/conflict" \
  -o "$PACKED" \
  -reorder-functions=user \
  -function-order="$ORDER" \
  -reorder-blocks=none \
  -align-functions=64 \
  -dyno-stats >/tmp/bolt-packed.log 2>&1
tail -8 /tmp/bolt-packed.log

echo "== 4KB-aligned =="
"$BOLT" "$DIR/conflict" \
  -o "$ALIGNED" \
  -reorder-functions=user \
  -function-order="$ORDER" \
  -reorder-blocks=none \
  -align-functions=4096 \
  -align-functions-max-bytes=4095 \
  -dyno-stats >/tmp/bolt-aligned.log 2>&1
tail -8 /tmp/bolt-aligned.log

echo "== addresses: packed =="
python3 "$DIR/../cache_occupancy.py" "$PACKED" --hot-bytes 64

echo "== addresses: 4KB =="
python3 "$DIR/../cache_occupancy.py" "$ALIGNED" --hot-bytes 64

echo "== sizes =="
ls -lh "$PACKED" "$ALIGNED"
