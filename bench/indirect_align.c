/* Indirect-call target alignment microbenchmark.
 *
 * Compile twice:
 *   gcc -O2 -falign-functions=64 ...
 *   gcc -O2 -falign-functions=4  ...
 * The only intended difference is function entry alignment.
 */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <time.h>

#ifndef ITERS
#define ITERS 200000000ULL
#endif

volatile uint64_t g_sink;

static inline uint64_t rnd(uint64_t *s) {
  uint64_t x = *s;
  x ^= x << 13;
  x ^= x >> 7;
  x ^= x << 17;
  return *s = x;
}

#define DEF_FN(i)                                                        \
  __attribute__((noinline)) uint64_t fn##i(uint64_t x) {                 \
    x ^= (uint64_t)(i) * 0x9e3779b97f4a7c15ULL;                          \
    x *= 0xbf58476d1ce4e5b9ULL + (i);                                    \
    x ^= x >> 31;                                                        \
    return x;                                                            \
  }

DEF_FN(0)  DEF_FN(1)  DEF_FN(2)  DEF_FN(3)  DEF_FN(4)  DEF_FN(5)
DEF_FN(6)  DEF_FN(7)  DEF_FN(8)  DEF_FN(9)  DEF_FN(10) DEF_FN(11)
DEF_FN(12) DEF_FN(13) DEF_FN(14) DEF_FN(15) DEF_FN(16) DEF_FN(17)
DEF_FN(18) DEF_FN(19) DEF_FN(20) DEF_FN(21) DEF_FN(22) DEF_FN(23)
DEF_FN(24) DEF_FN(25) DEF_FN(26) DEF_FN(27) DEF_FN(28) DEF_FN(29)
DEF_FN(30) DEF_FN(31)

typedef uint64_t (*fn_t)(uint64_t);

static fn_t table[32] = {
    fn0,  fn1,  fn2,  fn3,  fn4,  fn5,  fn6,  fn7,
    fn8,  fn9,  fn10, fn11, fn12, fn13, fn14, fn15,
    fn16, fn17, fn18, fn19, fn20, fn21, fn22, fn23,
    fn24, fn25, fn26, fn27, fn28, fn29, fn30, fn31,
};

static double now_sec(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

int main(void) {
  uint64_t state = 0x123456789abcdef0ULL;
  uint64_t acc = 1;
  double t0 = now_sec();
  for (uint64_t i = 0; i < ITERS; ++i) {
    uint64_t r = rnd(&state);
    acc ^= table[r & 31](acc);
  }
  double t1 = now_sec();
  g_sink = acc;
  printf("%.6f %llu\n", t1 - t0, (unsigned long long)g_sink);
  return 0;
}
