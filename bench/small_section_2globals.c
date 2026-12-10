#include <stdio.h>
#include <stdint.h>

#ifndef PAD
#define PAD 56
#endif

volatile unsigned long long a = 1, b = 2;
volatile char tail[PAD] = {1};

__attribute__((noinline)) static void hot_a(void) {
    for (uint64_t i = 0; i < 1000000; ++i)
        a += i;
}

__attribute__((noinline)) static void hot_b(void) {
    for (uint64_t i = 0; i < 1000000; ++i)
        b += i;
}

int main(void) {
    hot_a();
    hot_b();
    printf("%llu %llu\n", (unsigned long long)a, (unsigned long long)b);
    return 0;
}
