# TypeSharp Rusty++ snakio

A bidirectional, VibeIR-based transpiler supporting **Rust, C#, C++, Python, and TypeScript**.

See `PLAN.md` for the design and `SPEC.md` for the exact VibeIR contract.

## Pipeline

```
source language -> frontend -> VibeIR -> backend -> target language
```

Any of the five languages can be the source and any can be the target.

## Usage

```powershell
# Translate a file
python cli.py --from python --to rust hello.py

# Show the intermediate VibeIR as JSON (printed to stderr)
python cli.py --from python --to rust --dump-ir hello.py

# Hello world in every language
python demo.py

# Duck / structural typing: transpile the example to all five languages
python demo_duck.py

# Run the original Python duck-typing example
python examples/duck_typing.py

# Tests
python -m unittest discover -s tests -v
```

Programmatic API:

```python
from cli import transpile

rust_code = transpile('print("Hello, World!")', "python", "rust")
```

## Layout

| Path | Purpose |
| --- | --- |
| `vibeir.py` | IR dataclasses, type model, canonical type mapping, compact JSON `dump()`/`load()` |
| `ir_dictionary.py` | Dictionary database of IR↔language mappings, proven against the live pipeline; generates `IR_DICTIONARY.md` |
| `IR_DICTIONARY.md` | Generated mapping tables: types, kinds + backend coverage, SIMD intrinsics, threading |
| `frontends/*_frontend.py` | Source language -> VibeIR (`parse`) |
| `backends/*_backend.py` | VibeIR -> target language (`emit`) |
| `cli.py` | `transpile()` helper and CLI |
| `demo.py` | Python hello world translated to all five languages |
| `demo_duck.py` | Duck-typing example translated to all five languages |
| `examples/duck_typing.py` | Source example for structural typing |
| `examples/simd_*.cpp`, `threaded_pipeline.cpp` | SIMD/threading reference corpus (`.expected.txt` outputs, `.gen.cs` snapshots) |
| `tests/` | Hello-world, round-trip, and SIMD/threading tests |

## Design rules

- Preserve comments, variable names, and structure.
- No aggressive optimization — output should be readable.
- Comments are first-class nodes with style and placement metadata.
- Types carry both a canonical form and the original source spelling.
- `vibeir.dump(module)` emits **compact JSON**: fields still at their declared
  default (empty lists, `None` optionals, `raw=""`, ...) are simply not
  mentioned, shrinking real dumps to ~33% of the full form while keeping every
  value. `vibeir.load(text)` rebuilds the Module with defaults, so the form is
  lossless: `load(dump(module)) == module` (asserted in tests).
- `print`-style output calls are normalized to a single VibeIR `call(ident("print"), args)`
  and emitted as `println!`, `Console.WriteLine`, `std::cout << ...`, `console.log`, or `print`.

## Duck / structural typing

VibeIR models structural ("duck") typing without leaking Python syntax into the
IR. The Python frontend recognizes these constructs:

- `typing.Protocol` (optionally `@runtime_checkable`) becomes
  `TypeDecl(kind="protocol")`; each method/annotated attribute is also recorded
  as a structural `Member`.
- An unannotated parameter that is only used as `x.quack()` / `x.quack` gets an
  inferred `VType(kind="duck", members=[...])` (`name="any"` when inferred), so
  any value exposing all required members is accepted.
- `hasattr(o, "quack")` and `isinstance(o, Quacker)` become
  `Expr(kind="typecheck")`, with the operator in `value` and an
  operator-specific payload in `data`.

Backends emit each language's native structural form:

| VibeIR construct | Python | TypeScript | Rust | C# | C++ |
| --- | --- | --- | --- | --- | --- |
| `TypeDecl(kind="protocol")` | `class Foo(Protocol)` | `interface Foo` | `trait Foo` | `interface IFoo` | `concept Foo` / `requires` |
| `VType(kind="duck")` parameter | `Foo` / `Any` | `T extends Foo` | `T: Foo` | `where T : IFoo` | `requires Foo<T>` |
| `typecheck("hasattr", ...)` | `hasattr(o, "name")` | `"name" in o` | bound / `Any` check | `o is IFoo` | `requires` check |
| `typecheck("isinstance", ...)` | `isinstance(o, Foo)` | type guard | trait bound | `o is IFoo` | `requires` check |

See `SPEC.md` ("Duck / structural typing") for the exact IR schema. Try it:

```powershell
python demo_duck.py                 # transpile the example to all five languages
python examples/duck_typing.py      # run the original Python example
python -m unittest discover -s tests -v
```

## SIMD / multithreaded C++ → C# corpus

The C++ frontend normalises x86 intrinsics into `simd_*` builtins, and the C#
backend emits native .NET equivalents, so performance kernels survive the
pipeline with real vector and threading APIs.  The reference corpus lives in
`examples/`: `simd_kernels.cpp` (AVX/AVX2/FMA), `threaded_pipeline.cpp`
(`std::thread` / `std::mutex` / `std::atomic`), and `simd_threaded_mix.cpp`
(threads each running an FMA kernel).  Each has a `.expected.txt` reference
output and a `.gen.cs` snapshot; `tests/test_simd_threading.py` checks the IR
structure and — when `g++` and `dotnet` are installed — compares the actual
program output of both sides.

| C++ | VibeIR | C# |
| --- | --- | --- |
| `_mm256_add_ps`, `_mm256_fmadd_pd`, ... | `builtin("simd_add"/"simd_fma", ..., data={bits, elem})` | `Vector256.Add`, `Fma.MultiplyAdd` |
| `_mm256_loadu_ps(a + i)` / `_mm256_storeu_ps` | `builtin("simd_loadu"/"simd_storeu")` | `Vector256.LoadUnsafe(ref a[0], (nuint)i)` / `Vector256.StoreUnsafe` |
| `__m256` / `__m256d` | `VType("__m256"/"__m256d")` | `Vector256<float>` / `Vector256<double>` |
| `std::thread t(f, args...)` + `t.join()` | `var(vtype="std::thread")`, call `join` | `new Thread(() => f(args))` + `Start()` / `Join()` |
| `std::atomic<int>` `.fetch_add(n)` / `.load()` | calls on `VType("std::atomic")` | `Interlocked.Add(ref x, n)` / `Volatile.Read(ref x)` |
| `std::mutex` `.lock()` / `.unlock()` | calls on `VType("std::mutex")` | `Monitor.Enter(x)` / `Monitor.Exit(x)` |
| `double a[4] = {0.0, 0.0}` | `var(vtype="fixedarray")` | `double[] a = new double[4] { 0.0, 0.0 }` |
| `int main()` | `Function(is_entry=True)` | `public static void Main()` |

Notes: `fetch_add` maps to `Interlocked.Add`, which returns the *new* value
while `fetch_add` returns the old one — faithful when the result is discarded,
which is how the corpus uses it.  C++ `float` arrays stay `float[]` in C# so
`__m256` keeps its 8 lanes (a double would halve them).

## Not supported

**Go** and **Java** are deliberately out of scope (toolchains not installed). They can be
added later by implementing a frontend and backend for each.
