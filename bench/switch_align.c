/* Switch/jump-table target alignment microbenchmark. */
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

#define CASE(i) \
  case i:       \
    acc += (uint64_t)(i) * 0x9e3779b97f4a7c15ULL; \
    acc ^= acc >> 17; \
    break;

static inline uint64_t dispatch(unsigned x, uint64_t acc) {
  switch (x) {
    CASE(0)  CASE(1)  CASE(2)  CASE(3)  CASE(4)  CASE(5)  CASE(6)  CASE(7)
    CASE(8)  CASE(9)  CASE(10) CASE(11) CASE(12) CASE(13) CASE(14) CASE(15)
    CASE(16) CASE(17) CASE(18) CASE(19) CASE(20) CASE(21) CASE(22) CASE(23)
    CASE(24) CASE(25) CASE(26) CASE(27) CASE(28) CASE(29) CASE(30) CASE(31)
    default:
      acc ^= 0xdeadbeefULL;
      break;
  }
  return acc;
}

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
    acc = dispatch((unsigned)(r & 31), acc);
  }
  double t1 = now_sec();
  g_sink = acc;
  printf("%.6f %llu\n", t1 - t0, (unsigned long long)g_sink);
  return 0;
}
