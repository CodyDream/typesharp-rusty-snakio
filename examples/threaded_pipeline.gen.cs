// Multithreaded range reduction with std::thread, std::mutex and std::atomic.
// Reference corpus for the C++ -> VibeIR -> C# translation pipeline.
// Three workers sum disjoint slices; the mutex guards the shared result
// table and the atomic counter tracks how many workers completed.
using System;
using System.Threading;
// using atomic;  // Python import, not a C# namespace
// using iostream;  // Python import, not a C# namespace
// using mutex;  // Python import, not a C# namespace
// using thread;  // Python import, not a C# namespace
namespace threaded_pipeline_ccf9a9
{

    public static partial class Program
    {
        public static double[] g_partial = new double[3] { 0.0f, 0.0f, 0.0f };
        public static object g_lock = new object();
        public static int g_done = 0;

        public static void worker(double[] data, int start, int end, int part)
        {
            double partial = 0.0;
            int i = start;
            while (i < end)
            {
                partial = (partial + data[i]);
                i = (i + 1);
            }
            Monitor.Enter(Program.g_lock);
            Program.g_partial[part] = partial;
            Monitor.Exit(Program.g_lock);
            Interlocked.Add(ref Program.g_done, (part + 1));
        }

        public static double reduce_parallel(double[] data, int n)
        {
            int third = (n / 3);
            var t0 = new System.Threading.Thread(() => worker(data, 0, third, 0));
            t0.Start();
            var t1 = new System.Threading.Thread(() => worker(data, third, (2 * third), 1));
            t1.Start();
            var t2 = new System.Threading.Thread(() => worker(data, (2 * third), n, 2));
            t2.Start();
            t0.Join();
            t1.Join();
            t2.Join();
            double total = 0.0;
            for (int k = 0; k < 3; ++k)
            {
                total = (total + Program.g_partial[k]);
            }
            return total;
        }

        public static void Main()
        {
            int N = 12;
            double[] data = new double[12] { 1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f, 7.0f, 8.0f, 9.0f, 10.0f, 11.0f, 12.0f };
            Console.WriteLine(reduce_parallel(data, N));
            Console.WriteLine(Volatile.Read(ref Program.g_done));
            return;
        }
    }
}


