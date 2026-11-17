#!/usr/bin/env bash
# Create a BOLT-level L1i conflict layout by padding after every hot function
# so the next function starts on a 4KB boundary.
set -euo pipefail

BOLT="${BOLT:-/root/llvm-project/build-bolt/bin/llvm-bolt}"
DIR="${DIR:-/mnt/e/first_year_master/system_optimize/SO-project1/bench/generated}"
PACKED="$DIR/conflict.bolt.packed"
OUT="$DIR/conflict.bolt.pad4k-after"
ORDER="$DIR/order.txt"

SPEC="$(python3 "$DIR/../gen_pad_spec.py" "$PACKED" --after)"
echo "spec_len=${#SPEC}"

"$BOLT" "$DIR/conflict" \
  -o "$OUT" \
  -reorder-functions=user \
  -function-order="$ORDER" \
  -reorder-blocks=none \
  -align-functions=64 \
  --pad-funcs="$SPEC" \
  -dyno-stats >/tmp/bolt-pad-after.log 2>&1
tail -8 /tmp/bolt-pad-after.log

python3 "$DIR/../cache_occupancy.py" "$OUT" --hot-bytes 64
ls -lh "$OUT"
