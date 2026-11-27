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
| `vibeir.py` | IR dataclasses, type model, canonical type mapping, JSON dump |
| `frontends/*_frontend.py` | Source language -> VibeIR (`parse`) |
| `backends/*_backend.py` | VibeIR -> target language (`emit`) |
| `cli.py` | `transpile()` helper and CLI |
| `demo.py` | Python hello world translated to all five languages |
| `demo_duck.py` | Duck-typing example translated to all five languages |
| `examples/duck_typing.py` | Source example for structural typing |
| `tests/` | Hello-world and round-trip tests |

## Design rules

- Preserve comments, variable names, and structure.
- No aggressive optimization — output should be readable.
- Comments are first-class nodes with style and placement metadata.
- Types carry both a canonical form and the original source spelling.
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

## Not supported

**Go** and **Java** are deliberately out of scope (toolchains not installed). They can be
added later by implementing a frontend and backend for each.
