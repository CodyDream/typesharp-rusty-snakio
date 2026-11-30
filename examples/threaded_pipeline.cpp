// Multithreaded range reduction with std::thread, std::mutex and std::atomic.
// Reference corpus for the C++ -> VibeIR -> C# translation pipeline.
// Three workers sum disjoint slices; the mutex guards the shared result
// table and the atomic counter tracks how many workers completed.
#include <atomic>
#include <iostream>
#include <mutex>
#include <thread>

double g_partial[3] = {0.0, 0.0, 0.0};
std::mutex g_lock;
std::atomic<int> g_done(0);

void worker(const double* data, int start, int end, int part) {
    double partial = 0.0;
    int i = start;
    while (i < end) {
        partial += data[i];
        ++i;
    }
    g_lock.lock();
    g_partial[part] = partial;
    g_lock.unlock();
    g_done.fetch_add(part + 1);
}

double reduce_parallel(const double* data, int n) {
    int third = n / 3;
    std::thread t0(worker, data, 0, third, 0);
    std::thread t1(worker, data, third, 2 * third, 1);
    std::thread t2(worker, data, 2 * third, n, 2);
    t0.join();
    t1.join();
    t2.join();
    double total = 0.0;
    for (int k = 0; k < 3; ++k) {
        total += g_partial[k];
    }
    return total;
}

int main() {
    const int N = 12;
    double data[12] = {1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0};
    std::cout << reduce_parallel(data, N) << std::endl;
    std::cout << g_done.load() << std::endl;
    return 0;
}
