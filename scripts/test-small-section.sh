#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOLT=${BOLT:-/root/llvm-project/build-bolt2/bin/llvm-bolt}

make_2globals() {
  local base=/tmp/s2.base
  gcc -O2 -DPAD=8 -fno-toplevel-reorder -no-pie -Wl,--emit-relocs \
    -o "$base" "$ROOT/bench/small_section_2globals.c"
  objcopy --dump-section .data=/tmp/s2.data "$base"
  for sz in 72 73; do
    cp /tmp/s2.data "/tmp/s2.$sz.data"
    truncate -s "$sz" "/tmp/s2.$sz.data"
    cp "$base" "/tmp/s2.$sz"
    objcopy --update-section ".data=/tmp/s2.$sz.data" "/tmp/s2.$sz" "/tmp/s2.$sz.bin"
  done
}

run_case() {
  local name=$1 bin=$2 sym1=$3 sym2=$4 expected=$5
  echo "== $name =="
  "$BOLT" "$bin" -instrument -o "/tmp/$name.instr" >/tmp/$name-i.log 2>&1
  "/tmp/$name.instr" >/dev/null
  "$BOLT" "$bin" -data=/tmp/prof.fdata -o "/tmp/$name.reorder" \
    -reorder-data=.data -reorder-data-code-refs >/tmp/$name-r.log 2>&1
  "$BOLT" "$bin" -data=/tmp/prof.fdata -o "/tmp/$name.align" \
    -reorder-data=.data -reorder-data-code-refs -reorder-data-cache-line-align \
    >/tmp/$name-a.log 2>&1
  echo "align exit: 0"

  local ra rb aa ab delta
  ra=$(nm -n "/tmp/$name.reorder" | awk -v s="$sym1" '$3==s{print $1; exit}')
  rb=$(nm -n "/tmp/$name.reorder" | awk -v s="$sym2" '$3==s{print $1; exit}')
  aa=$(nm -n "/tmp/$name.align" | awk -v s="$sym1" '$3==s{print $1; exit}')
  ab=$(nm -n "/tmp/$name.align" | awk -v s="$sym2" '$3==s{print $1; exit}')
  echo "reorder: $sym1=$ra $sym2=$rb"
  echo "align:   $sym1=$aa $sym2=$ab"

  delta=$((16#$ab - 16#$aa))
  echo "align delta: $delta (expected $expected)"
  test "$delta" -eq "$expected"

  R=$("/tmp/$name.reorder")
  A=$("/tmp/$name.align")
  echo "outputs: $R / $A"
  test "$R" = "$A"
}

make_2globals
run_case small72 /tmp/s2.72.bin a b 16
run_case small73 /tmp/s2.73.bin a b 64
gcc -O2 -fno-toplevel-reorder -no-pie -Wl,--emit-relocs \
  -o /tmp/s5.bin "$ROOT/bench/small_section_5globals.c"
run_case small160 /tmp/s5.bin g0 g1 16
