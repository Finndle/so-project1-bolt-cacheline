// Eight hot writable globals updated by eight threads.
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>

#define ITER 10000000ULL

volatile uint64_t g0 = 8;
volatile uint64_t g1 = 9;
volatile uint64_t g2 = 10;
volatile uint64_t g3 = 11;
volatile uint64_t g4 = 12;
volatile uint64_t g5 = 13;
volatile uint64_t g6 = 14;
volatile uint64_t g7 = 15;
volatile char padding[8192] = {1};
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
WORKER(worker4, g4, 4)
WORKER(worker5, g5, 5)
WORKER(worker6, g6, 6)
WORKER(worker7, g7, 7)

int main(void) {
  pthread_t t[8];
  double begin, end;

  pthread_create(&t[0], NULL, worker0, NULL);
  pthread_create(&t[1], NULL, worker1, NULL);
  pthread_create(&t[2], NULL, worker2, NULL);
  pthread_create(&t[3], NULL, worker3, NULL);
  pthread_create(&t[4], NULL, worker4, NULL);
  pthread_create(&t[5], NULL, worker5, NULL);
  pthread_create(&t[6], NULL, worker6, NULL);
  pthread_create(&t[7], NULL, worker7, NULL);
  begin = now_sec();
  start_flag = 1;
  for (int i = 0; i < 8; ++i)
    pthread_join(t[i], NULL);
  end = now_sec();

  uint64_t sum = g0 + g1 + g2 + g3 + g4 + g5 + g6 + g7;
  printf("%.6f %llu\n", end - begin, (unsigned long long)sum);
  return 0;
}
