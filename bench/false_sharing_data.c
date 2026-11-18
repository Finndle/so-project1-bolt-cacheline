/* False-sharing benchmark with initialized globals in .data. */
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>

#ifndef ITERS
#define ITERS 50000000ULL
#endif

#ifdef ALIGNED
#define ALIGN __attribute__((aligned(64)))
#else
#define ALIGN
#endif

volatile uint64_t a ALIGN = 1;
volatile uint64_t b ALIGN = 2;
volatile uint64_t c = 3;
volatile char padding[4096] = {1};
volatile int start_flag = 0;

static double now_sec(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

static void pin_cpu(int cpu) {
  cpu_set_t set;
  CPU_ZERO(&set);
  CPU_SET(cpu, &set);
  pthread_setaffinity_np(pthread_self(), sizeof(set), &set);
}

static void *worker_a(void *arg) {
  (void)arg;
  pin_cpu(0);
  while (!start_flag)
    ;
  for (uint64_t i = 0; i < ITERS; ++i) a += i;
  return NULL;
}

static void *worker_b(void *arg) {
  (void)arg;
  pin_cpu(4);
  while (!start_flag)
    ;
  for (uint64_t i = 0; i < ITERS; ++i) b += i;
  return NULL;
}

int main(void) {
  pthread_t ta, tb;
  double t0 = now_sec();
  pthread_create(&ta, NULL, worker_a, NULL);
  pthread_create(&tb, NULL, worker_b, NULL);
  start_flag = 1;
  pthread_join(ta, NULL);
  pthread_join(tb, NULL);
  double t1 = now_sec();
  printf("%.6f %llu %llu\n", t1 - t0, (unsigned long long)a,
         (unsigned long long)b);
  return 0;
}
