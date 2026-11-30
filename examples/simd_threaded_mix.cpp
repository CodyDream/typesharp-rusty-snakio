// Parallel SIMD dot product: std::thread workers each run an AVX2 FMA
// kernel over a disjoint slice, results land in a shared table and an
// atomic counter tracks completion.  This file exercises the SIMD and
// threading paths of the pipeline in one program.
#include <atomic>
#include <immintrin.h>
#include <iostream>
#include <thread>

double g_slots[3] = {0.0, 0.0, 0.0};
std::atomic<int> g_ready(0);

// AVX2 FMA dot product over [start, end); scalar tail keeps any remainder.
double partial_dot(const double* a, const double* b, int start, int end) {
    int i = start;
    __m256d acc = _mm256_setzero_pd();
    for (; i + 4 <= end; i += 4) {
        __m256d va = _mm256_loadu_pd(a + i);
        __m256d vb = _mm256_loadu_pd(b + i);
        acc = _mm256_fmadd_pd(va, vb, acc);
    }
    double lanes[4] = {0.0, 0.0, 0.0, 0.0};
    _mm256_storeu_pd(lanes, acc);
    double tail = 0.0;
    for (; i < end; ++i) {
        tail += a[i] * b[i];
    }
    for (int k = 0; k < 4; ++k) {
        tail += lanes[k];
    }
    return tail;
}

void dot_worker(const double* a, const double* b, int start, int end, int part) {
    g_slots[part] = partial_dot(a, b, start, end);
    g_ready.fetch_add(1);
}

int main() {
    const int N = 16;
    double a[16] = {1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0,
                    9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0};
    double b[16] = {2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0,
                    2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0};
    int chunk = N / 3;
    std::thread t0(dot_worker, a, b, 0, chunk, 0);
    std::thread t1(dot_worker, a, b, chunk, 2 * chunk, 1);
    std::thread t2(dot_worker, a, b, 2 * chunk, N, 2);
    t0.join();
    t1.join();
    t2.join();
    double total = g_slots[0] + g_slots[1] + g_slots[2];
    std::cout << total << std::endl;
    std::cout << g_ready.load() << std::endl;
    return 0;
}
