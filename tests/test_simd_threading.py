"""SIMD + threading corpus: C++ -> VibeIR -> C# must stay faithful.

The three kernel examples exercise the heavier-weight C++ path: AVX2/FMA
intrinsics (normalised to ``simd_*`` builtins), std::thread / std::mutex /
std::atomic, and fixed-size C arrays.  Structural tests always run; when the
native toolchains exist on this machine, the C++ reference and the generated
C# program are both executed and their stdout compared.
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import vibeir  # noqa: E402
from cli import transpile  # noqa: E402
from frontends.cpp_impl.parse import parse  # noqa: E402

EXAMPLES = REPO / "examples"
CORPUS = ["simd_kernels", "threaded_pipeline", "simd_threaded_mix"]
CXXFLAGS = ["-O2", "-mavx2", "-mfma", "-std=c++17"]


def _collect_nodes(obj, out):
    """Flatten every IR dataclass node reachable from *obj*."""
    if isinstance(obj, list):
        for item in obj:
            _collect_nodes(item, out)
        return
    if hasattr(obj, "__dataclass_fields__"):
        out.append(obj)
        for f in obj.__dataclass_fields__:
            _collect_nodes(getattr(obj, f), out)


def _cpp_source(name: str) -> str:
    return (EXAMPLES / (name + ".cpp")).read_text(encoding="utf-8")


def _gpp():
    return shutil.which("g++")


def _dotnet():
    found = shutil.which("dotnet")
    if found:
        return found
    local = Path("/home/z/my-project/tools/dotnet/dotnet")
    return str(local) if local.exists() else None


class CorpusParseTests(unittest.TestCase):
    """Every corpus statement must survive parsing as structured IR."""

    def test_corpus_has_no_raw_statements(self):
        for name in CORPUS:
            with self.subTest(example=name):
                module = parse(_cpp_source(name))
                nodes = []
                _collect_nodes(module, nodes)
                raws = [s.raw for s in nodes
                        if isinstance(s, vibeir.Stmt) and s.kind == "raw"]
                self.assertEqual(raws, [])

    def test_simd_intrinsics_become_builtins(self):
        module = parse(_cpp_source("simd_kernels"))
        nodes = []
        _collect_nodes(module, nodes)
        builtins = {str(e.value) for e in nodes
                    if isinstance(e, vibeir.Expr) and e.kind == "builtin"}
        for op in ("simd_loadu", "simd_storeu", "simd_add", "simd_min",
                   "simd_fma", "simd_setzero", "simd_set1"):
            self.assertIn(op, builtins)

    def test_threading_types_are_typed(self):
        module = parse(_cpp_source("threaded_pipeline"))
        nodes = []
        _collect_nodes(module, nodes)
        spellings = {str(v.name) for v in nodes if isinstance(v, vibeir.VType)}
        for spelling in ("std::thread", "std::mutex", "std::atomic", "fixedarray"):
            self.assertIn(spelling, spellings)

    def test_main_is_entry_point(self):
        for name in CORPUS:
            with self.subTest(example=name):
                module = parse(_cpp_source(name))
                mains = [f for f in module.functions
                         if f.name == "main" and not f.is_top_level]
                self.assertTrue(mains and mains[0].is_entry)


class CorpusEmitTests(unittest.TestCase):
    """The generated C# must use native vector / threading APIs."""

    def _generated(self, name: str) -> str:
        return transpile(_cpp_source(name), "cpp", "csharp", module_name=name)

    def test_simd_emits_intrinsic_vectors(self):
        code = self._generated("simd_kernels")
        for token in ("System.Runtime.Intrinsics", "Vector256.LoadUnsafe",
                      "Vector256.StoreUnsafe", "Vector256.Add",
                      "Vector256.Min", "Fma.MultiplyAdd"):
            self.assertIn(token, code)

    def test_float_arrays_keep_lane_width(self):
        code = self._generated("simd_kernels")
        # __m256 has 8 float lanes: the float path must stay float, not double.
        self.assertIn("float[] fa", code)
        self.assertIn("new float[8] { 1.0f", code)

    def test_pointer_params_become_arrays(self):
        code = self._generated("simd_kernels")
        self.assertIn("double[] x", code)
        self.assertIn("float[] a", code)

    def test_threading_emits_native_threading(self):
        code = self._generated("threaded_pipeline")
        for token in ("new System.Threading.Thread", ".Start()", ".Join()",
                      "Interlocked.Add", "Volatile.Read",
                      "Monitor.Enter", "Monitor.Exit"):
            self.assertIn(token, code)

    def test_cstyle_for_is_translated(self):
        code = self._generated("simd_threaded_mix")
        self.assertIn("for (; i + 4 <= end; i += 4)", code)
        self.assertIn("for (int k = 0; k < 4; ++k)", code)

    def test_mix_emits_both_domains(self):
        code = self._generated("simd_threaded_mix")
        self.assertIn("Vector256.LoadUnsafe", code)
        self.assertIn("Fma.MultiplyAdd", code)
        self.assertIn("Interlocked.Add", code)


class GeneratedRunTests(unittest.TestCase):
    """Compile-and-run both sides when the native toolchains are present."""

    def _run_cpp(self, name: str, gpp: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / name
            proc = subprocess.run(
                [gpp, *CXXFLAGS, "-o", str(exe),
                 str(EXAMPLES / (name + ".cpp"))],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1000])
            proc = subprocess.run([str(exe)], capture_output=True, text=True,
                                  timeout=60)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1000])
            return proc.stdout

    def _run_csharp(self, code: str, dotnet: str) -> str:
        csproj = (
            '<Project Sdk="Microsoft.NET.Sdk">\n'
            "  <PropertyGroup>\n"
            "    <OutputType>Exe</OutputType>\n"
            "    <TargetFramework>net8.0</TargetFramework>\n"
            "    <Nullable>disable</Nullable>\n"
            "    <ImplicitUsings>enable</ImplicitUsings>\n"
            "    <InvariantGlobalization>true</InvariantGlobalization>\n"
            "  </PropertyGroup>\n"
            "</Project>\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "gen.cs").write_text(code, encoding="utf-8")
            (project / "gen.csproj").write_text(csproj, encoding="utf-8")
            proc = subprocess.run(
                [dotnet, "run", "-c", "Release", "--project", str(project)],
                capture_output=True, text=True, timeout=300, cwd=str(project))
            self.assertEqual(proc.returncode, 0,
                             (proc.stdout + proc.stderr)[:3000])
            return proc.stdout

    def test_cpp_reference_matches_expected_output(self):
        gpp = _gpp()
        if not gpp:
            self.skipTest("g++ not found")
        for name in CORPUS:
            with self.subTest(example=name):
                actual = self._run_cpp(name, gpp)
                expected = (EXAMPLES / (name + ".expected.txt")).read_text(
                    encoding="utf-8")
                self.assertEqual(actual.strip(), expected.strip())

    def test_csharp_pipeline_matches_cpp_output(self):
        gpp, dotnet = _gpp(), _dotnet()
        if not gpp or not dotnet:
            self.skipTest("g++ / dotnet not found")
        for name in CORPUS:
            with self.subTest(example=name):
                reference = self._run_cpp(name, gpp)
                code = transpile(_cpp_source(name), "cpp", "csharp",
                                 module_name=name)
                actual = self._run_csharp(code, dotnet)
                self.assertEqual(actual.split(), reference.split())


if __name__ == "__main__":
    unittest.main()
