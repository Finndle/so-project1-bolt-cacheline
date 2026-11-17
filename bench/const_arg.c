/* Source-level upper bound for constant-argument specialization. */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <time.h>

#ifndef ITERS
#define ITERS 300000000ULL
#endif

volatile uint64_t g_sink;
volatile int g_mode = 1;

static double now_sec(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

__attribute__((noinline)) static uint64_t work(int mode, uint64_t x) {
  if (mode == 0)
    return x + 1;
  if (mode == 1)
    return (x ^ (x >> 7)) * 0x9e3779b97f4a7c15ULL;
  return x - 1;
}

__attribute__((noinline)) static uint64_t work1(uint64_t x) {
  return (x ^ (x >> 7)) * 0x9e3779b97f4a7c15ULL;
}

int main(void) {
  uint64_t x = 1;
  double t0 = now_sec();
  for (uint64_t i = 0; i < ITERS; ++i) {
    x = work(1, x);
    x += i;
  }
  double t1 = now_sec();

  uint64_t y = 1;
  double t2 = now_sec();
  for (uint64_t i = 0; i < ITERS; ++i) {
    y = work1(y);
    y += i;
  }
  double t3 = now_sec();

  g_sink = x ^ y;
  printf("generic=%.6f specialized=%.6f\n", t1 - t0, t3 - t2);
  return 0;
}
