#include <stdio.h>
#include <stdint.h>

volatile unsigned long long g0 = 1, g1 = 2, g2 = 3, g3 = 4, g4 = 5;
volatile char tail[64] = {1};

int main(void) {
    unsigned long long s = 0;
    for (uint64_t i = 0; i < 1000000; i++) {
        g0 += i;
        g1 += i;
        g2 += i;
        g3 += i;
        g4 += i;
    }
    s = g0 + g1 + g2 + g3 + g4;
    printf("%llu\n", (unsigned long long)s);
    return 0;
}
