// SIMD-accelerated kernels (AVX / AVX2 / FMA intrinsics).
// Reference corpus for the C++ -> VibeIR -> C# translation pipeline.
// Each kernel carries a scalar tail loop so results stay correct for any n.
using System;
using System.Runtime.Intrinsics;
using System.Runtime.Intrinsics.X86;
// using immintrin.h;  // Python import, not a C# namespace
// using iostream;  // Python import, not a C# namespace
namespace simd_kernels_a4490d
{

    public static partial class Program
    {
        // out[i] = a * x[i] + y[i] over doubles, 4 lanes per iteration.
        public static void saxpy_d(double[] x, double[] y, double[] @out, int n, double a)
        {
            int i = 0;
            var va = Vector256.Create(a);
            for (; i + 4 <= n; i += 4)
            {
                var vx = Vector256.LoadUnsafe(ref x[0], (nuint)(i));
                var vy = Vector256.LoadUnsafe(ref y[0], (nuint)(i));
                var vr = System.Runtime.Intrinsics.X86.Fma.MultiplyAdd(va, vx, vy);
                Vector256.StoreUnsafe(vr, ref @out[0], (nuint)(i));
            }
            for (; i < n; ++i)
            {
                @out[i] = ((a * x[i]) + y[i]);
            }
        }

        // out[i] = a[i] + b[i] over floats, 8 lanes per iteration.
        public static void vecadd_f(float[] a, float[] b, float[] @out, int n)
        {
            int i = 0;
            for (; i + 8 <= n; i += 8)
            {
                var va = Vector256.LoadUnsafe(ref a[0], (nuint)(i));
                var vb = Vector256.LoadUnsafe(ref b[0], (nuint)(i));
                Vector256.StoreUnsafe(Vector256.Add(va, vb), ref @out[0], (nuint)(i));
            }
            for (; i < n; ++i)
            {
                @out[i] = (a[i] + b[i]);
            }
        }

        // Lane-wise minimum of two float arrays.
        public static void minmax_f(float[] a, float[] b, float[] @out, int n)
        {
            int i = 0;
            for (; i + 8 <= n; i += 8)
            {
                var va = Vector256.LoadUnsafe(ref a[0], (nuint)(i));
                var vb = Vector256.LoadUnsafe(ref b[0], (nuint)(i));
                Vector256.StoreUnsafe(Vector256.Min(va, vb), ref @out[0], (nuint)(i));
            }
            for (; i < n; ++i)
            {
                if (a[i] < b[i])
                {
                    @out[i] = a[i];
                } else {
                    @out[i] = b[i];
                }
            }
        }

        // Dot product over doubles: partial sums accumulate in 4 AVX lanes,
        // the final horizontal reduction walks a stored lane table.
        public static double dot_d(double[] a, double[] b, int n)
        {
            int i = 0;
            var acc = Vector256<double>.Zero;
            for (; i + 4 <= n; i += 4)
            {
                var va = Vector256.LoadUnsafe(ref a[0], (nuint)(i));
                var vb = Vector256.LoadUnsafe(ref b[0], (nuint)(i));
                acc = System.Runtime.Intrinsics.X86.Fma.MultiplyAdd(va, vb, acc);
            }
            double[] lanes = new double[4] { 0.0f, 0.0f, 0.0f, 0.0f };
            Vector256.StoreUnsafe(acc, ref lanes[0]);
            double total = 0.0;
            for (; i < n; ++i)
            {
                total = (total + (a[i] * b[i]));
            }
            for (int k = 0; k < 4; ++k)
            {
                total = (total + lanes[k]);
            }
            return total;
        }

        public static void Main()
        {
            int N = 8;
            double[] x = new double[8] { 1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f, 7.0f, 8.0f };
            double[] y = new double[8] { 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f, 2.0f };
            double[] @out = new double[8] { 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f };
            float[] fa = new float[8] { 1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f, 7.0f, 8.0f };
            float[] fb = new float[8] { 10.0f, 10.0f, 10.0f, 10.0f, 10.0f, 10.0f, 10.0f, 10.0f };
            float[] fout = new float[8] { 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f };
            saxpy_d(x, y, @out, N, 3.0);
            Console.WriteLine(@out[0]);
            Console.WriteLine(@out[7]);
            vecadd_f(fa, fb, fout, N);
            Console.WriteLine(fout[0]);
            Console.WriteLine(fout[7]);
            minmax_f(fa, fb, fout, N);
            Console.WriteLine(fout[3]);
            Console.WriteLine(dot_d(x, y, N));
            return;
        }
    }
}


