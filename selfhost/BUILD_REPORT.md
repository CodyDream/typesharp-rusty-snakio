# Phase C build report — generated C# self-host attempt

## Setup (all writes confined to temp dirs + this report)

- SDK: `dotnet 8.0.301` (already installed; no installs/downloads).
- Temp project: `%TEMP%\opencode\selfhost-build`, created with `dotnet new console` (restore succeeded offline).
- Template `Program.cs` removed. All **65** `selfhost/csharp/**/*.cs` files copied into the project root, renamed by relative path (e.g. `backends__cpp_impl__expr.cs`) to avoid filename collisions; all types remain in the global namespace.
- No existing source/test/docs files were modified.

## Build result

- `dotnet build <temp> --no-restore -v:q` → **exit code 1**.
- Summary line: `0 Warning(s), 7869 Error(s)`. The log contains every diagnostic twice (15,738 lines); **7,869 unique errors**.
- **2,255 distinct (file, line) error positions** in **55 of 65 files**. The 10 files with no errors are tiny `__init__` re-export modules (`backends__{cpp,cs,py,rs,ts}_impl__init__.cs`, `frontends__{cpp,cs,rs,ts}_impl__init__.cs` plus `backends__csharp_backend.cs`, `backends__rust_backend.cs`).
- Crucial caveat: parsing fails so early that the compiler **never reaches name binding**. There are **zero** `CS0103`, `CS0246`, `CS0234`, `CS0111`, `CS0101` diagnostics. Missing Python names and duplicate declarations are therefore counted by static inspection, not by compiler errors.

### Top compiler error codes (unique diagnostics)

| Code | Count | Meaning |
|---|---:|---|
| CS1002 | 2,220 | `;` expected |
| CS1513 | 1,343 | `}` expected |
| CS1026 | 842 | `)` expected |
| CS1012 | 505 | Too many characters in character literal (e.g. `'VType'`) |
| CS1003 | 679 | Syntax error (`,` / `(` / `]` / `in` / `switch` expected) |
| CS0839 | 330 | Argument missing (e.g. `field(/* ... */, default_factory: list)`) |
| CS0106 | 316 | `public` modifier invalid for this item (Python `def` inside Main) |
| CS1525 | 263+ | Invalid expression term `in`, `:`, `else`, `&&`, … |
| CS1022 | 168 | Type/namespace definition or EOF expected |
| CS8124 / CS8641 | 168 / 83 | Tuple must contain ≥2 elements / `else` cannot start a statement |

## Error categories (source occurrences + representative compiler output)

| Category | Source occurrences | Compiler diagnostics actually emitted |
|---|---:|---|
| Python module imports emitted as `using` | 488 lines in 63 files (220 distinct "namespaces"); 63× `using __future__.annotations;` | 0 (deferred by parse failure) |
| Invalid quoted generics (`List<'VType'>`) | 11 occurrences, all in `vibeir.cs` | 12 error positions (CS1031/CS1012/CS0839) |
| `field(...)` / `default_factory` / dataclass helpers | 47 `field(` lines (13 files), 32 `default_factory:` (4 files), 7 `asdict(` | 33 error positions (mostly CS0839) |
| Unresolved Python stdlib names (`argparse`, `ast`, `os`, `json`, `typing`, `importlib`, `getattr`, `callable`, `isinstance`, …) | 146 module-qualified refs in 14 files; 25 `Optional[...]`/`Dict[...]`/`Any` annotations | 55 error positions; **no CS0103** because name binding never runs |
| Duplicate/conflicting declarations | 106 type declarations total: **`Program` declared 63 times**; `DeclMixin`/`StmtMixin` ×4, `_Tok`/`Context`/`_Emitter` ×2 each | 0 (CS0101 never reached) |
| Other raw-Python syntax dumped into C# | 324 `if/def/for/try/...:` block lines (40 files), 29 `def` lines, 24 `import/from` lines, 532 `and/or/not` lines, 495 `None/True/False`, 123 `->` | bulk of the 7,869 errors |

Representative examples (file:line from the generated sources):

1. **Python imports as `using`** — `vibeir.cs:7` `using __future__.annotations;`; `backends/cpp_backend.cs:15–29` `using vibeir.Import;`, `using cpp_impl._OP_MAP;`; `cli.cs:14` `using formatter = diagnostics.format_exception;`. An isolated probe containing only `using __future__.annotations;` does produce `CS0246: The type or namespace name '__future__' could not be found`, confirming these are genuinely invalid C#; in the full project the parse errors mask it.
2. **Quoted generics** — `vibeir.cs:24` `public List<'VType'> args = field(/* keyword arguments reordered: default_factory list */, default_factory: list);` → `CS1031: Type expected` + `CS1012: Too many characters in character literal` at col 17, `CS0839: Argument missing` at col 94. Same at `vibeir.cs:85` (`List<'Expr'> args`) and `vibeir.cs:129` (`Optional<'Expr'> @default`).
3. **Dataclass helpers** — `backends/cpp_impl/__init__.cs:41` `public Set<string> stringify_classes = field(/* ... */, default_factory: set);` → `CS0839` at col 104; analogous `CS0839` at `vibeir.cs:89` (`default_factory: dict`) and `vibeir.cs:118`. The `default_factory: list` Python keyword syntax has no C# equivalent.
4. **Stdlib/Python runtime names** — `frontends/python_frontend.cs:87` `return ast.get_source_segment(self.source, node) or ''` → `CS1002`, `CS1011: Empty character literal`; `frontends/python_frontend.cs:1167` `if (isinstance(node.func, ast.Attribute) && (node.func.attr in _BUILTIN_METHODS))` → `CS1026`, `CS1525: Invalid expression term 'in'`; `cli.cs:32/53/64` `importlib.import_module(...)`, `getattr(...)`, `isinstance(...)`; `cli.cs:232–247` `argparse.ArgumentParser(..., prog: "cli.py", ...)`.
5. **Duplicate declarations** — every module is wrapped as `public class Program { public static void Main() ... }` (63 copies); `DeclMixin` appears in 4 files, `StmtMixin` in 4, `_ExprParser`, `_Tok`, `_Context`, `Context`, `_Emitter` twice each. If parsing ever succeeded, this would be a wall of CS0101/CS0117 errors.
6. **Other syntax** — `backends/cpp_backend.cs:35` `try:` → `CS1514: { expected` / `CS1513: } expected`; `backends/cpp_impl/decl.cs:582` `def ensure_visibility(vis: str) -> None:` → `CS1001: Identifier expected` + `CS1026`; `backends/cs_impl/expr.cs:1915` Python comprehensions/comparisons → `CS1525: Invalid expression term '>'` and cascading `CS1031`.

## Minimal fix probe (temp copy only, ~2 minutes)

Applied the two mechanically fixable top categories to the temp files:

- Removed 595 `using` lines (all non-`using System;` forms; note the broad pattern also removed `using System.Linq;` / `using System.Collections.Generic;`).
- Replaced all 11 `<'Name'>` quoted generics with `<Name>`.

Rebuild: **still exit code 1**, `7847 Error(s)` — only **22 fewer errors (−0.3%)**. `CS1012` fell from 505 to 494; no new CS0246/CS0103 appeared (parse errors still dominate). The dominant raw-Python body (`try:`, `def`, `in`, `and/or`, `raise`, f-strings) is untouched, so this confirms the problem is structural, not a handful of fixable tokens.

## Verdict

**The generated C# does not compile; self-hosting does not work.** Because the build fails, no executable exists and no CLI invocation can be run or compared against the Python original (`python cli.py --from python --to rust ...`). The artifacts are useful diagnostics: they show that the Python frontend/C# backend transpile Python *expressions* into mostly valid C# fragments, but leave Python statement syntax, imports, dataclass helpers, stdlib references and module structure untranslated. The `README.md` in this directory already described the output as "not expected to compile"; these measurements confirm it quantitatively.
