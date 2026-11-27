# Self-host transpile failure analysis (read-only)

Context: `selfhost/csharp/` holds 65 generated .cs files (21,326 lines). `RECHECK.md`:
build exit 1, 7,810 unique CS errors, top codes CS1002 2219, CS1513 1343,
CS1026 842, CS1003 771, CS1525 634 (all consistent with unclosed/raw syntax).
No rebuild was run; findings are from a direct regex scan of the generated files.
Comment/docstring lines (`///`, `//`) were excluded from raw-pattern counts because
they are legitimately converted C# comments.

## 1. Raw-Python pattern scan (matching code lines)

| Pattern | Count |
|---|---|
| line ends with `:` | 434 |
| `and` / `or` / `not` | 222 |
| `None` / `True` / `False` | 129 |
| `class ` | 114 (108 are valid `public class` decls; only 6 raw) |
| `__future__` | 64 |
| `is` / `is not` | 58 |
| `try` / `except` | 56 |
| `self.` | 45 |
| Python `import` / `from` | 43 |
| `def ` | 30 |
| `raise` / `lambda` / `with` / `f"` / listcomp / `assert` | 17 / 11 / 10 / 5 / 3 / 1 |

Top 5 files by raw-pattern **density** (matches / total lines):

1. `frontends/cs_impl/parse.cs` — 12 / 32 = 0.375
2. `backends/python_backend.cs` — 8 / 23 = 0.348
3. `backends/typescript_backend.cs` — 8 / 23 = 0.348
4. `frontends/cpp_frontend.cs` — 7 / 23 = 0.304
5. `frontends/typescript_frontend.cs` — 7 / 23 = 0.304

Density is dominated by tiny files; by **absolute** count the hotspots are
`backends/cs_impl/expr.cs` (191), `backends/rs_impl/expr.cs` (103),
`backends/ts_impl/expr.cs` (97), `frontends/python_frontend.cs` (69), `cli.cs` (61).
All are files with heavy expression logic — the main source of raw expressions.

## 2. Top 3 real raw patterns — examples and Python origin

(`class` is discounted: it almost entirely matches valid generated C# declarations.)

### #1 Trailing `:` (434) — raw compound statements
Generated:
- `try:` and `except ImportError:` — `backends/cpp_backend.cs`
- `match style:` / `case 'block':` — `backends/cpp_impl/__init__.cs`

Origin: `selfhost/src/backends/cpp_backend.py:20` `except ImportError:`;
`selfhost/src/backends/cpp_impl/__init__.py:136` `match style:`. Python `Try`,
`Match`, nested `if`/`for` bodies are not IR kinds, so the frontend stores the
`ast.unparse` text as `Stmt("raw", raw=...)` (`frontends/python_frontend.py:553,599`).

### #2 `and` / `or` / `not` (222) — raw boolean/comprehension expressions
Generated:
- `if ((st.expr != null) && (st.name not in types))` — `backends/cpp_impl/decl.cs`
- `var @params = {p.name: _map_type(p.vtype, default='') for p in method.params or [] if p.vtype is not None};` — same file

Origin: `selfhost/src/backends/cpp_impl/decl.py:202` has the identical dict
comprehension with `or []` and `is not None`; `not in` is a Python `Compare`.
`BoolOp`/`Compare`/comprehensions become `Expr("raw", raw=...)`
(`frontends/python_frontend.py:890,900,906,999`). Note `||` was substituted for
`or` in some places, showing partial operator rewriting — but the raw text still
contains Python `%`-formatting, `not in`, and single-quoted strings.

### #3 `None` / `True` / `False` (129) — raw constants/annotations
Generated:
- `def ensure_visibility(vis: str) -> None:` — `backends/cpp_impl/decl.cs`
- `default = _m_get(field, 'default', None)` — same file

Origin: `selfhost/src/backends/cpp_impl/decl.py:448,458`. Python `None`,
annotations and default-argument sentinels are not mapped, so the whole statement
is kept raw. Same mechanism: `Expr("raw")` / `Stmt("raw")` + raw passthrough.

## 3. Leading root cause

The dominant cause is the **frontend `raw` fallback combined with the backend raw
passthrough**. The Python frontend, when it cannot map an AST node, emits
`Stmt("raw", raw=self._unparse(node))` / `Expr("raw", raw=...)` with verbatim Python
(`frontends/python_frontend.py:553,599,890,900,906,999,1108`). The C# backend then
emits that text unchanged: `public static string _raw(...) { return (node.raw || ""); }`
(`selfhost/csharp/backends/cs_impl/expr.cs:1864-1867`), and its statement `_raw` /
`_fallback` do the same (`backends/cs_impl/stmt.py:165-190`; dispatch entries
`"raw"` at `expr.py:1754`, `stmt.py:190`). There is no translation step for the raw
payload, so every unsupported construct lands directly in C#, producing CS1002 /
CS1513 / CS1026. A smaller, separate issue is import handling: `from __future__
import annotations` becomes `using __future__.annotations;` (64 lines).

## 4. Ranked next features

1. **Lower boolean/constant expressions** — map `and/or/not`→`&&/||/!`,
   `None`→`null`, `True/False`→`true/false`, `is not`→`!=`, `not in`→`!Contains`.
   Impact: ~409 raw lines; lowest effort, highest immediate error reduction.
2. **Lower `try`/`except` and `match`/`case` statements** to C# `try`/`catch` and
   `switch`/`if`. Impact: ~56 lines plus a good share of the 434 trailing-`:` lines.
   Medium effort; needs a defined C# semantic for Python-only constructs.
3. **Normalize imports** — drop `from __future__ import annotations`, map stdlib
   imports to `using`/qualified names, stop emitting `using __future__.annotations;`.
   Impact: ~107 lines; low effort, removes many bogus `using` errors.
4. **Add IR/renderers for comprehensions, f-strings and lambdas** — dict/list
   comprehensions→LINQ, f-strings→`$"..."`, lambda→`x => ...`. Impact: ~33 lines but
   concentrated in the highest-density expression files. Medium effort.
5. **Replace verbatim raw passthrough with a recursive raw-body translator** that
   re-parses and lowers raw statement bodies instead of emitting them as text.
   Impact: addresses the bulk of remaining trailing-`:`, `def`, `self.`, `raise`,
   `with` lines. **MAJOR REDESIGN** — effectively a second Python→C# translation pass.
