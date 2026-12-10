#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <time.h>

#define ITER 50000000ULL

volatile unsigned long long a = 1;
volatile unsigned long long b = 2;
volatile char padding[4096] = {1};

static double now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

__attribute__((noinline)) static void hot_a(void) {
    for (uint64_t i = 0; i < ITER; ++i) a += i;
}

__attribute__((noinline)) static void hot_b(void) {
    for (uint64_t i = 0; i < ITER; ++i) b += i;
}

int main(void) {
    double t0 = now_sec();
    hot_a();
    hot_b();
    double t1 = now_sec();
    printf("%llu %llu\n", (unsigned long long)a, (unsigned long long)b);
    fprintf(stderr, "wall=%.9f\n", t1 - t0);
    return 0;
}
