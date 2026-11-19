// RUN: %clang %cflags -fPIC -pie -O3 -nostdlib -Wl,-q %s -o %t.exe
// RUN: llvm-bolt %t.exe -o %t.bolt -reorder-data=.data \
// RUN:   -data %S/Inputs/reorder-data-cache-line-align.fdata \
// RUN:   -reorder-data-cache-line-align
// RUN: llvm-readelf -sW %t.bolt | FileCheck %s
// CHECK: {{0*401000}} {{.*}} hot1
// CHECK: {{0*401040}} {{.*}} hot2

volatile int cold1 = 1;
volatile int hot1 = 2;
volatile int hot2 = 3;
volatile char pad[4096] = {1};

void _start(void) {
  hot1++;
  hot2++;
  for (;;) {
  }
}
