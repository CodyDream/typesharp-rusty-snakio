// Parallel SIMD dot product: std::thread workers each run an AVX2 FMA
// kernel over a disjoint slice, results land in a shared table and an
// atomic counter tracks completion.  This file exercises the SIMD and
// threading paths of the pipeline in one program.
using System;
using System.Runtime.Intrinsics;
using System.Runtime.Intrinsics.X86;
using System.Threading;
// using atomic;  // Python import, not a C# namespace
// using immintrin.h;  // Python import, not a C# namespace
// using iostream;  // Python import, not a C# namespace
// using thread;  // Python import, not a C# namespace
namespace simd_threaded_mix_887b52
{

    public static partial class Program
    {
        public static double[] g_slots = new double[3] { 0.0f, 0.0f, 0.0f };
        public static int g_ready = 0;

        // AVX2 FMA dot product over [start, end); scalar tail keeps any remainder.
        public static double partial_dot(double[] a, double[] b, int start, int end)
        {
            int i = start;
            var acc = Vector256<double>.Zero;
            for (; i + 4 <= end; i += 4)
            {
                var va = Vector256.LoadUnsafe(ref a[0], (nuint)(i));
                var vb = Vector256.LoadUnsafe(ref b[0], (nuint)(i));
                acc = System.Runtime.Intrinsics.X86.Fma.MultiplyAdd(va, vb, acc);
            }
            double[] lanes = new double[4] { 0.0f, 0.0f, 0.0f, 0.0f };
            Vector256.StoreUnsafe(acc, ref lanes[0]);
            double tail = 0.0;
            for (; i < end; ++i)
            {
                tail = (tail + (a[i] * b[i]));
            }
            for (int k = 0; k < 4; ++k)
            {
                tail = (tail + lanes[k]);
            }
            return tail;
        }

        public static void dot_worker(double[] a, double[] b, int start, int end, int part)
        {
            Program.g_slots[part] = partial_dot(a, b, start, end);
            Interlocked.Add(ref Program.g_ready, 1);
        }

        public static void Main()
        {
            int N = 16;
            double[] a = new double[16] { 1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f, 7.0f, 8.0f, 9.0f, 10.0f, 11.0f, 12.0f, 13.0f, 14.0f, 15.0f, 16.0f };
            double[] b = new double[16] { 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f };
            int chunk = (N / 3);
            var t0 = new System.Threading.Thread(() => dot_worker(a, b, 0, chunk, 0));
            t0.Start();
            var t1 = new System.Threading.Thread(() => dot_worker(a, b, chunk, (2 * chunk), 1));
            t1.Start();
            var t2 = new System.Threading.Thread(() => dot_worker(a, b, (2 * chunk), N, 2));
            t2.Start();
            t0.Join();
            t1.Join();
            t2.Join();
            double total = ((Program.g_slots[0] + Program.g_slots[1]) + Program.g_slots[2]);
            Console.WriteLine(total);
            Console.WriteLine(Volatile.Read(ref Program.g_ready));
            return;
        }
    }
}


