// SIMD-accelerated kernels (AVX / AVX2 / FMA intrinsics).
// Reference corpus for the C++ -> VibeIR -> C# translation pipeline.
// Each kernel carries a scalar tail loop so results stay correct for any n.
#include <immintrin.h>
#include <iostream>

// out[i] = a * x[i] + y[i] over doubles, 4 lanes per iteration.
void saxpy_d(const double* x, const double* y, double* out, int n, double a) {
    int i = 0;
    __m256d va = _mm256_set1_pd(a);
    for (; i + 4 <= n; i += 4) {
        __m256d vx = _mm256_loadu_pd(x + i);
        __m256d vy = _mm256_loadu_pd(y + i);
        __m256d vr = _mm256_fmadd_pd(va, vx, vy);
        _mm256_storeu_pd(out + i, vr);
    }
    for (; i < n; ++i) {
        out[i] = a * x[i] + y[i];
    }
}

// out[i] = a[i] + b[i] over floats, 8 lanes per iteration.
void vecadd_f(const float* a, const float* b, float* out, int n) {
    int i = 0;
    for (; i + 8 <= n; i += 8) {
        __m256 va = _mm256_loadu_ps(a + i);
        __m256 vb = _mm256_loadu_ps(b + i);
        _mm256_storeu_ps(out + i, _mm256_add_ps(va, vb));
    }
    for (; i < n; ++i) {
        out[i] = a[i] + b[i];
    }
}

// Lane-wise minimum of two float arrays.
void minmax_f(const float* a, const float* b, float* out, int n) {
    int i = 0;
    for (; i + 8 <= n; i += 8) {
        __m256 va = _mm256_loadu_ps(a + i);
        __m256 vb = _mm256_loadu_ps(b + i);
        _mm256_storeu_ps(out + i, _mm256_min_ps(va, vb));
    }
    for (; i < n; ++i) {
        if (a[i] < b[i]) {
            out[i] = a[i];
        } else {
            out[i] = b[i];
        }
    }
}

// Dot product over doubles: partial sums accumulate in 4 AVX lanes,
// the final horizontal reduction walks a stored lane table.
double dot_d(const double* a, const double* b, int n) {
    int i = 0;
    __m256d acc = _mm256_setzero_pd();
    for (; i + 4 <= n; i += 4) {
        __m256d va = _mm256_loadu_pd(a + i);
        __m256d vb = _mm256_loadu_pd(b + i);
        acc = _mm256_fmadd_pd(va, vb, acc);
    }
    double lanes[4] = {0.0, 0.0, 0.0, 0.0};
    _mm256_storeu_pd(lanes, acc);
    double total = 0.0;
    for (; i < n; ++i) {
        total += a[i] * b[i];
    }
    for (int k = 0; k < 4; ++k) {
        total += lanes[k];
    }
    return total;
}

int main() {
    const int N = 8;
    double x[8] = {1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0};
    double y[8] = {2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0};
    double out[8] = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
    float fa[8] = {1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f, 7.0f, 8.0f};
    float fb[8] = {10.0f, 10.0f, 10.0f, 10.0f, 10.0f, 10.0f, 10.0f, 10.0f};
    float fout[8] = {0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f};

    saxpy_d(x, y, out, N, 3.0);
    std::cout << out[0] << std::endl;
    std::cout << out[7] << std::endl;

    vecadd_f(fa, fb, fout, N);
    std::cout << fout[0] << std::endl;
    std::cout << fout[7] << std::endl;

    minmax_f(fa, fb, fout, N);
    std::cout << fout[3] << std::endl;

    std::cout << dot_d(x, y, N) << std::endl;
    return 0;
}
