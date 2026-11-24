// Four hot writable globals updated by four threads.
// Without cache-line separation all four share one line; with BOLT alignment
// each global gets its own cache line.
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>

#define ITER 25000000ULL

volatile uint64_t g0 = 4;
volatile uint64_t g1 = 1;
volatile uint64_t g2 = 2;
volatile uint64_t g3 = 3;
volatile char padding[4096] = {1};
volatile int start_flag = 0;

static double now_sec(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return ts.tv_sec + ts.tv_nsec * 1e-9;
}

static void pin_cpu(int cpu) {
  cpu_set_t set;
  CPU_ZERO(&set);
  CPU_SET(cpu, &set);
  pthread_setaffinity_np(pthread_self(), sizeof(set), &set);
}

#define WORKER(NAME, GLOBAL, CPU)                                             \
  static void *NAME(void *arg) {                                              \
    (void)arg;                                                                \
    pin_cpu(CPU);                                                             \
    while (!start_flag)                                                       \
      ;                                                                       \
    for (uint64_t i = 0; i < ITER; ++i)                                       \
      GLOBAL++;                                                               \
    return NULL;                                                              \
  }

WORKER(worker0, g0, 0)
WORKER(worker1, g1, 1)
WORKER(worker2, g2, 2)
WORKER(worker3, g3, 3)

int main(void) {
  pthread_t t0, t1, t2, t3;
  double begin, end;

  pthread_create(&t0, NULL, worker0, NULL);
  pthread_create(&t1, NULL, worker1, NULL);
  pthread_create(&t2, NULL, worker2, NULL);
  pthread_create(&t3, NULL, worker3, NULL);
  begin = now_sec();
  start_flag = 1;
  pthread_join(t0, NULL);
  pthread_join(t1, NULL);
  pthread_join(t2, NULL);
  pthread_join(t3, NULL);
  end = now_sec();

  uint64_t sum = g0 + g1 + g2 + g3;
  printf("%.6f %llu\n", end - begin, (unsigned long long)sum);
  return 0;
}
