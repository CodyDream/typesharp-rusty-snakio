# Self-hosting experiment — factual report

Only `selfhost/` was created/modified. `git status --short` shows `?? selfhost/`
and nothing else. No installs, no driver files written into the project, no
`__pycache__` left inside `selfhost/src`.

## Phase A — isolated copy

- `selfhost/src/` contains exactly 67 `.py` files:
  - root: `vibeir.py`, `cli.py`, `diagnostics.py` (3)
  - `frontends/**/*.py` (31), `backends/**/*.py` (33)
  - `examples/`, `tests/`, `runtimes/`, docs, demo/stress/differential scripts,
    `__pycache__` and `.git` excluded.
- `selfhost/README.md` written.

### Copy verification — PASS

Command run in both directories (input via stdin):

```
# a comment
print("Hello from selfhost test")
```

```
python cli.py --from python --to rust
```

| run | exit | stdout | stderr |
|---|---|---|---|
| project root | 0 | `// a comment\n\npub fn main() {\n    println!("Hello from selfhost test");\n}\n\n` | empty |
| `selfhost/src` | 0 | identical | empty |

Return code, stdout and stderr were byte-identical → **PASS**.

## Phase B — bulk transpile of the copy to C#

Driver fed via stdin (`python -`) from the project root; asserted
`cli.__file__` == root `cli.py`, so the ORIGINAL transpiler was used:
`cli.transpile(source, "python", "csharp")` for each file. Output mirrored into
`selfhost/csharp/<relative path>.cs`.

### Summary by directory (count, OK, FAIL)

| directory | total | OK | FAIL |
|---|---:|---:|---:|
| frontends | 31 | 30 | 1 |
| backends | 33 | 32 | 1 |
| root | 3 | 3 | 0 |
| **ALL** | **67** | **65** | **2** |

OK = emitted non-empty `.cs`; FAIL = exception, or empty/whitespace output.
No exceptions were raised. 65 `.cs` files written, 869,878 bytes total.

### Top 5 distinct error messages

| count | message |
|---:|---|
| 2 | `EmptyOutput: emitted .cs was empty/whitespace` |

Only 1 distinct error message. Both failures are the 0-byte files
`frontends/__init__.py` and `backends/__init__.py` (source size 0 bytes).

### Per-file records

```
FAIL  backends/__init__.py                     (empty output)
OK    backends/cpp_backend.py
OK    backends/cpp_impl/__init__.py
OK    backends/cpp_impl/decl.py
OK    backends/cpp_impl/duck.py
OK    backends/cpp_impl/emit.py
OK    backends/cpp_impl/expr.py
OK    backends/cpp_impl/infer.py
OK    backends/cpp_impl/stmt.py
OK    backends/cs_impl/__init__.py
OK    backends/cs_impl/decl.py
OK    backends/cs_impl/emit.py
OK    backends/cs_impl/expr.py
OK    backends/cs_impl/stmt.py
OK    backends/csharp_backend.py
OK    backends/py_impl/__init__.py
OK    backends/py_impl/decl.py
OK    backends/py_impl/emit.py
OK    backends/py_impl/expr.py
OK    backends/py_impl/stmt.py
OK    backends/python_backend.py
OK    backends/rs_impl/__init__.py
OK    backends/rs_impl/decl.py
OK    backends/rs_impl/emit.py
OK    backends/rs_impl/expr.py
OK    backends/rs_impl/stmt.py
OK    backends/rust_backend.py
OK    backends/ts_impl/__init__.py
OK    backends/ts_impl/decl.py
OK    backends/ts_impl/emit.py
OK    backends/ts_impl/expr.py
OK    backends/ts_impl/stmt.py
OK    backends/typescript_backend.py
OK    cli.py
OK    diagnostics.py
FAIL  frontends/__init__.py                     (empty output)
OK    frontends/cpp_frontend.py
OK    frontends/cpp_impl/__init__.py
OK    frontends/cpp_impl/decl.py
OK    frontends/cpp_impl/expr.py
OK    frontends/cpp_impl/lex.py
OK    frontends/cpp_impl/parse.py
OK    frontends/cpp_impl/stmt.py
OK    frontends/cpp_impl/types.py
OK    frontends/cs_impl/__init__.py
OK    frontends/cs_impl/decl.py
OK    frontends/cs_impl/expr.py
OK    frontends/cs_impl/lex.py
OK    frontends/cs_impl/parse.py
OK    frontends/cs_impl/stmt.py
OK    frontends/csharp_frontend.py
OK    frontends/python_frontend.py
OK    frontends/rs_impl/__init__.py
OK    frontends/rs_impl/decl.py
OK    frontends/rs_impl/expr.py
OK    frontends/rs_impl/lex.py
OK    frontends/rs_impl/parse.py
OK    frontends/rs_impl/stmt.py
OK    frontends/rust_frontend.py
OK    frontends/ts_impl/__init__.py
OK    frontends/ts_impl/decl.py
OK    frontends/ts_impl/expr.py
OK    frontends/ts_impl/lex.py
OK    frontends/ts_impl/parse.py
OK    frontends/ts_impl/stmt.py
OK    frontends/typescript_frontend.py
OK    vibeir.py
```

Generated `.cs` size range: 128 bytes (`backends/py_impl/__init__.cs`) to
94,517 bytes (`backends/rs_impl/expr.cs`).

## Representative file: `selfhost/src/vibeir.py` → `selfhost/csharp/vibeir.cs`

Saved explicitly via `cli.transpile(...)`: 15,461 bytes, 333 lines. First 40
lines:

```
 1: /// VibeIR core model for TypeSharp Rusty++ snakio.
 2: /// 
 3: /// A high-level, source-faithful intermediate representation. No SSA, no lowering,
 4: /// no aggressive optimization: comments, identifiers and structure survive.
 5: using System.Linq;
 6: using System.Collections.Generic;
 7: using __future__.annotations;
 8: 
 9: // @dataclass
10: /// Canonical type plus its original source spelling.
11: /// 
12: /// ``kind`` selects how a backend should interpret the type:
13: /// * ``"nominal"`` -- a named type in the target language (the default);
14: /// * ``"duck"``    -- a structural type: any value with the listed ``members``
15: /// is accepted (a Protocol/interface/concept);
16: /// * ``"dynamic"`` -- unconstrained, statically unknown value.
17: /// 
18: /// The first three constructor arguments keep their original meaning, so
19: /// existing code building ``VType(name, original, args)`` stays valid.
20: public class VType
21: {
22:     public string name;
23:     public string original = "";
24:     public List<'VType'> args = field(/* keyword arguments reordered: default_factory list */, default_factory: list);
25:     public string kind = "nominal";
26:     public List<'Member'> members = field(/* keyword arguments reordered: default_factory list */, default_factory: list);
27: }
28: 
29: // @dataclass
30: /// One required member of a duck/structural (``VType.kind == "duck"``) type.
31: /// 
32: /// Methods carry ``is_method=True`` plus ``params`` and ``return_type``;
33: /// attributes carry a plain ``vtype``.  ``Param`` is defined later in source
34: /// order, but deferred annotations keep the forward references
35: /// valid, and ``dataclasses.asdict`` handles the cycle-free graph.
36: public class Member
37: {
38:     public string name;
39:     public bool is_method = false;
40:     public List<'Param'> @params = field(/* keyword arguments reordered: default_factory list */, default_factory: list);
```

No attempt was made to fix backends or to make the generated C# compile.
