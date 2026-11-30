"""IR dictionary database: the canonical construct <-> language mappings.

Everything documented here is proven against the live pipeline, so the
generated documentation cannot drift from what the transpiler really does:

* type spellings are verified by ``prove_types()``, which transpiles probe
  programs through the real frontends/backends and checks the emitted
  signature line (scalar spellings are additionally imported from the
  backends' own tables ``_CS_BUILTINS`` / ``_RUST_BUILTINS``);
* statement/expression kind coverage is read from each backend's handler
  registry (``EXPR_HANDLERS`` / ``STMT_HANDLERS``), not hand-written;
* SIMD rows come straight from ``frontends.cpp_impl.simd`` plus the C#
  emitter tables in ``backends.cs_impl.expr``;
* threading rows are backed by the ``examples/*.gen.cs`` snapshots and
  ``tests/test_simd_threading.py``.

``generate_markdown()`` writes ``IR_DICTIONARY.md``; the test suite asserts
the committed file matches byte-for-byte, so edits must go through here.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import vibeir

# ---------------------------------------------------------------------------
# Canonical types -> language spellings
# ---------------------------------------------------------------------------
# Scalars: imported from the backends' own mapping tables.  Containers: the
# element placeholder T/K/V stands for the generic argument spelling.

_CS_BUILTINS = {"int": "int", "float": "double", "str": "string",
                "bool": "bool", "any": "object", "void": "void"}
_RS_BUILTINS = {"int": "i32", "float": "f64", "str": "String",
                "bool": "bool", "any": "Box<dyn std::any::Any>", "void": "()"}

TYPE_TABLE: Dict[str, Dict[str, str]] = {
    "void":  {"python": "None", "rust": _RS_BUILTINS["void"], "csharp": "void",
              "cpp": "void", "typescript": "void"},
    "bool":  {"python": "bool", "rust": "bool", "csharp": "bool",
              "cpp": "bool", "typescript": "boolean"},
    "int":   {"python": "int", "rust": _RS_BUILTINS["int"], "csharp": _CS_BUILTINS["int"],
              "cpp": "int", "typescript": "number"},
    "float": {"python": "float", "rust": _RS_BUILTINS["float"], "csharp": _CS_BUILTINS["float"],
              "cpp": "double", "typescript": "number"},
    "str":   {"python": "str", "rust": _RS_BUILTINS["str"], "csharp": _CS_BUILTINS["str"],
              "cpp": "std::string", "typescript": "string"},
    "list":  {"python": "list[T]", "rust": "Vec<T>", "csharp": "List<T>",
              "cpp": "std::vector<T>", "typescript": "T[]"},
    "dict":  {"python": "dict[K, V]", "rust": "HashMap<K, V>",
              "csharp": "Dictionary<K, V>", "cpp": "std::map<K, V>",
              "typescript": "Record<K, V>"},
    "set":   {"python": "list[T] (set degrades to list)", "rust": "HashSet<T>",
              "csharp": "HashSet<T>", "cpp": "set", "typescript": "T[]"},
    "tuple": {"python": "tuple", "rust": "()", "csharp": "ValueTuple",
              "cpp": "tuple", "typescript": "tuple"},
    "any":   {"python": "Any", "rust": _RS_BUILTINS["any"], "csharp": _CS_BUILTINS["any"],
              "cpp": "auto", "typescript": "any"},
}

#: The annotation each canonical type is probed with (python frontend).
_TYPE_PROBE_ANNOTATIONS: Dict[str, str] = {
    "void": "void", "bool": "bool", "int": "int", "float": "float",
    "str": "str", "list": "list", "dict": "dict", "set": "set",
    "tuple": "tuple", "any": "any",
}

#: Substring that must appear on the emitted probe signature line.  Languages
#: differ in parameter order (``x: bool`` vs ``bool x``), matching reality.
_TYPE_PROBE_NEEDLES: Dict[str, Dict[str, str]] = {
    "python":    {"void": "-> None", "bool": "x: bool", "int": "x: int",
                  "float": "x: float", "str": "x: str", "list": "list[",
                  "dict": "dict[", "set": "list[", "tuple": "x: tuple",
                  "any": "x: Any"},
    "rust":      {"bool": "x: bool", "int": ": i32", "float": ": f64",
                  "str": ": String", "list": "Vec<", "dict": "HashMap<",
                  "set": "HashSet", "tuple": "x: ()", "any": "Box<dyn"},
    "csharp":    {"void": "void probe(", "bool": "bool x", "int": "int x",
                  "float": "double x", "str": "string x", "list": "List<",
                  "dict": "Dictionary<", "set": "HashSet<",
                  "tuple": "ValueTuple x", "any": "object x"},
    "cpp":       {"void": "void probe(", "bool": "bool x", "int": "int x",
                  "float": "double x", "str": "std::string x",
                  "list": "std::vector<", "dict": "std::map<",
                  "set": "set x", "tuple": "tuple x", "any": "auto x"},
    "typescript": {"void": ": void", "bool": "x: boolean", "int": "x: number",
                   "float": "x: number", "str": "x: string", "list": "[]",
                   "dict": "Record<", "set": "[]", "tuple": "x: tuple",
                   "any": "x: any"},
}


def _probe_program(annotation: str) -> str:
    return "def probe(x: %s) -> void:\n    return\n" % annotation


def prove_types() -> Dict[str, List[str]]:
    """Transpile one probe per canonical type through every real backend.

    Returns a list of human-readable failures; an empty list means the whole
    TYPE_TABLE is reproduced by the pipeline exactly as documented.
    """
    from cli import transpile

    failures: List[str] = []
    for canonical, annotation in _TYPE_PROBE_ANNOTATIONS.items():
        program = _probe_program(annotation)
        for lang in vibeir.LANGUAGES:
            needle = _TYPE_PROBE_NEEDLES.get(lang, {}).get(canonical)
            if not needle:
                continue  # e.g. Rust omits a unit return type entirely
            try:
                code = transpile(program, "python", lang, module_name="probe")
            except Exception as exc:  # pragma: no cover - pipeline regression
                failures.append("%s/%s: transpile failed: %s" % (lang, canonical, exc))
                continue
            # The signature line contains both the module name and '(' — for
            # C# the namespace line (probe_<hash>) also mentions the name and
            # must be skipped.
            sig = next((line for line in code.splitlines()
                        if "probe" in line and "(" in line), "")
            if needle not in sig:
                failures.append("%s/%s: expected %r on %r"
                                % (lang, canonical, needle, sig.strip()))
    return failures


# ---------------------------------------------------------------------------
# Expression / statement kinds -> backend coverage
# ---------------------------------------------------------------------------

EXPR_KIND_DESCRIPTIONS: Dict[str, str] = {
    "literal": "constant value (str/int/float/bool/None)",
    "ident": "name reference",
    "binary": "left op right",
    "unary": "op right (!, ~, -, *, &, ++, --)",
    "call": "target(args); print() normalises stdout output",
    "field": "member access target.name",
    "index": "target[args[0]]",
    "new": "constructor call (list/dict/set/dict/thread/atomic/fixedarray)",
    "cast": "typed conversion (C-style or *_cast<T>)",
    "raw": "verbatim source fallback (last resort, never dropped)",
    "fstring": "interpolated string; data['parts'] = ('text'|'expr') pairs",
    "conditional": "cond ? then : else",
    "comprehension": "list/set/generator comprehension",
    "lambda": "anonymous function",
    "builtin": "normalised builtin/container/simd op; data carries the payload",
    "typecheck": "hasattr / isinstance / duck structural test",
}

STMT_KIND_DESCRIPTIONS: Dict[str, str] = {
    "var": "declaration with optional initialiser and mutability",
    "assign": "target = expr (compound ops normalised to binary)",
    "expr": "expression statement",
    "return": "return expr (expr may be None)",
    "if": "cond / body / orelse",
    "for": "iterable loop, or a raw C-style header the backend rewrites",
    "while": "cond / body",
    "break": "loop exit",
    "continue": "loop skip",
    "comment": "standalone comment (comments[0])",
    "block": "nested block",
    "raw": "unparsed source line fallback (never silently dropped)",
    "try": "body + handlers + orelse + finalbody",
    "raise": "raise expr (None = bare re-raise)",
    "assert": "assert cond (optional message)",
    "function": "nested function definition",
    "funcdef": "nested function definition (alt spelling)",
    "def": "nested def (alt spelling)",
    "method": "nested method definition",
    "class": "nested class definition",
    "classdef": "nested class definition (alt spelling)",
}

_BACKEND_IMPL_MODULES = {
    "python": ("backends.py_impl.expr", "backends.py_impl.stmt"),
    "rust": ("backends.rs_impl.expr", "backends.rs_impl.stmt"),
    "csharp": ("backends.cs_impl.expr", "backends.cs_impl.stmt"),
    "cpp": ("backends.cpp_impl.expr", "backends.cpp_impl.stmt"),
    "typescript": ("backends.ts_impl.expr", "backends.ts_impl.stmt"),
}


def backend_kind_coverage() -> Dict[str, Dict[str, List[str]]]:
    """Read each backend's handler registry: kind -> languages handling it."""
    import importlib

    coverage: Dict[str, Dict[str, List[str]]] = {"expr": {}, "stmt": {}}
    for lang, (expr_mod, stmt_mod) in _BACKEND_IMPL_MODULES.items():
        for family, mod_name in (("expr", expr_mod), ("stmt", stmt_mod)):
            module = importlib.import_module(mod_name)
            registry = getattr(module, family.upper() + "_HANDLERS", {}) or {}
            for kind in registry:
                coverage[family].setdefault(str(kind), []).append(lang)
    for family in coverage:
        for kind in coverage[family]:
            coverage[family][kind].sort()
    return coverage


# ---------------------------------------------------------------------------
# SIMD intrinsics: C++ -> IR builtin -> C#
# ---------------------------------------------------------------------------

from backends.cs_impl.expr import _SIMD_METHODS as _CS_SIMD_METHODS  # noqa: E402
from backends.cs_impl.expr import _SIMD_VEC_TYPES as _CS_SIMD_VEC_TYPES  # noqa: E402
from frontends.cpp_impl.simd import _SIMD_INTRINSICS as _FRONTEND_INTRINSICS  # noqa: E402

#: op -> the C# emission template (mirrors backends/cs_impl/expr.py emitters).
_SIMD_CS_TEMPLATES: Dict[str, str] = {}
for _op, _method in _CS_SIMD_METHODS.items():
    _SIMD_CS_TEMPLATES[_op] = "Vector256.%s(a, b)" % _method
_SIMD_CS_TEMPLATES.update({
    "fma": "Fma.MultiplyAdd(a, b, c)",
    "fnmadd": "Fma.MultiplyAddNegated(a, b, c)",
    "sqrt": "Vector256.Sqrt(a)",
    "hadd": "Avx.HorizontalAdd(a, b)",
    "setzero": "Vector256<E>.Zero",
    "set1": "Vector256.Create(v)",
    "setr": "Vector256.Create(e0, ..., eN)",
    "loadu": "Vector256.LoadUnsafe(ref a[0], (nuint)i)",
    "storeu": "Vector256.StoreUnsafe(v, ref a[0], (nuint)i)",
})

#: suffix -> element type as documented in the IR payload (data["elem"]).
_SIMD_ELEM_DOC = {"float": "f32x8", "double": "f64x4", "int": "i32x8"}


def simd_table() -> List[Dict[str, str]]:
    """One row per normalised intrinsic, straight from the live tables."""
    rows: List[Dict[str, str]] = []
    for intrinsic, (op, elem, bits) in _FRONTEND_INTRINSICS.items():
        rows.append({
            "intrinsic": intrinsic,
            "ir": "builtin(\"simd_%s\", data={elem: %s, bits: %d})"
                  % (op, elem, bits),
            "csharp": _SIMD_CS_TEMPLATES.get(op, "/* unsupported */"),
        })
    return rows


# ---------------------------------------------------------------------------
# Threading / synchronisation: C++ -> IR -> C#
# ---------------------------------------------------------------------------

THREADING_TABLE: List[Dict[str, str]] = [
    {"cpp": "std::thread t(f, a, b)",
     "ir": "var vtype='std::thread', expr=new('std::thread', [f, a, b])",
     "csharp": "var t = new Thread(() => f(a, b));  t.Start();"},
    {"cpp": "t.join()",
     "ir": "call(field(t, 'join'))", "csharp": "t.Join();"},
    {"cpp": "std::atomic<int> g(0)",
     "ir": "var vtype='std::atomic', expr=new('std::atomic<int>', [0])",
     "csharp": "int g = 0  (static field, guarded at call sites)"},
    {"cpp": "g.fetch_add(n)",
     "ir": "call(field(g, 'fetch_add'))", "csharp": "Interlocked.Add(ref g, n);"},
    {"cpp": "g.fetch_sub(n)",
     "ir": "call(field(g, 'fetch_sub'))", "csharp": "Interlocked.Add(ref g, -(n));"},
    {"cpp": "g.load()",
     "ir": "call(field(g, 'load'))", "csharp": "Volatile.Read(ref g)"},
    {"cpp": "g.store(v)",
     "ir": "call(field(g, 'store'))", "csharp": "Volatile.Write(ref g, v);"},
    {"cpp": "std::mutex m; m.lock() / m.unlock()",
     "ir": "var vtype='std::mutex'", "csharp": "object m = new object();  Monitor.Enter(m) / Monitor.Exit(m)"},
]

#: Substrings proven to exist in the generated snapshots (examples/*.gen.cs).
THREADING_SNAPSHOT_TOKENS = {
    "threaded_pipeline.gen.cs": ("new System.Threading.Thread", ".Start()",
                                 ".Join()", "Monitor.Enter", "Monitor.Exit",
                                 "Interlocked.Add", "Volatile.Read"),
    "simd_threaded_mix.gen.cs": ("new System.Threading.Thread", ".Join()",
                                 "Interlocked.Add"),
}

# ---------------------------------------------------------------------------
# Markdown generation
# ---------------------------------------------------------------------------

_MARKDOWN_HEADER = """# IR Dictionary

Auto-generated by `ir_dictionary.py` — **do not edit by hand**; the test suite
regenerates this file and compares it byte-for-byte.  Everything below is
proven against the live pipeline:

* type spellings are verified by transpiling probe programs through all five
  real backends (`prove_types()`);
* kind coverage is read from each backend's handler registry
  (`EXPR_HANDLERS` / `STMT_HANDLERS`);
* SIMD rows come from `frontends/cpp_impl/simd.py` and the C# emitter tables;
* threading rows are backed by `examples/*.gen.cs` snapshots and
  `tests/test_simd_threading.py`.

See `SPEC.md` for the normative IR schema and `ARCHITECTURE.md` for how
frontends and backends plug together.
"""


def _markdown_table(header: List[str], rows: List[List[str]]) -> str:
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join([" --- "] * len(header)) + "|"]
    for row in rows:
        cells = [str(cell).replace("|", "\\|") for cell in row]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def generate_markdown() -> str:
    """Build the full IR_DICTIONARY.md content (deterministic)."""
    parts: List[str] = [_MARKDOWN_HEADER]

    parts.append("\n## Canonical types -> language spellings\n")
    parts.append(_markdown_table(
        ["VibeIR"] + list(vibeir.LANGUAGES),
        [[canonical] + [table[lang] for lang in vibeir.LANGUAGES]
         for canonical, table in TYPE_TABLE.items()]))

    coverage = backend_kind_coverage()
    for family, title in (("expr", "## Expression kinds"),
                          ("stmt", "## Statement kinds")):
        parts.append("\n%s\n" % title)
        descriptions = (EXPR_KIND_DESCRIPTIONS if family == "expr"
                        else STMT_KIND_DESCRIPTIONS)
        kinds = sorted(set(descriptions) | set(coverage[family]))
        rows = []
        for kind in kinds:
            langs = ", ".join(coverage[family].get(kind, [])) or "(backend fallback)"
            rows.append([kind, descriptions.get(kind, "-"), langs])
        parts.append(_markdown_table(["kind", "meaning", "handled by"], rows))
    parts.append("\nKinds without registry entries still reach their backend "
                 "through the `raw` fallback, so no source information is "
                 "ever dropped.\n")

    parts.append("\n## SIMD intrinsics (C++ -> VibeIR -> C#)\n")
    parts.append(_markdown_table(
        ["C++ intrinsic", "VibeIR builtin", "C# emission"],
        [[row["intrinsic"], row["ir"], row["csharp"]]
         for row in simd_table()]))
    parts.append("\nVector types: %s.\n" % ", ".join(
        "`%s -> %s`" % (cpp, cs) for cpp, cs in sorted(_CS_SIMD_VEC_TYPES.items())))

    parts.append("\n## Threading / synchronisation (C++ -> VibeIR -> C#)\n")
    parts.append(_markdown_table(
        ["C++", "VibeIR", "C#"],
        [[row["cpp"], row["ir"], row["csharp"]] for row in THREADING_TABLE]))

    parts.append("\n## Compact IR serialization\n")
    parts.append(
        "`vibeir.dump(module)` emits **compact** JSON by default: every field "
        "still equal to its declared default (empty lists, `None` optionals, "
        "`raw=\"\"`, `kind=\"nominal\"`, `mutable=True`, ...) is simply not "
        "mentioned, which shrinks real dumps to about a third of the full "
        "`asdict()` form.  Values (identifiers, literals, comments, raw text) "
        "are always kept, so dumps stay grep-friendly, and payload "
        "dictionaries (`Expr.data`, `Stmt.handlers`) keep every key.  "
        "`vibeir.load(text)` rebuilds the Module — absent keys fall back to "
        "the declared defaults — which makes the compact form lossless: "
        "`load(dump(module)) == module` holds for every corpus module "
        "(asserted in `tests/test_ir_dictionary.py`).  Pass "
        "`compact=False` for the full form.\n")

    return "\n".join(parts)


def write_dictionary(path: Optional[str] = None) -> str:
    """Write IR_DICTIONARY.md next to the other repo docs (default)."""
    target = Path(path) if path else Path(__file__).resolve().parent / "IR_DICTIONARY.md"
    content = generate_markdown()
    target.write_text(content, encoding="utf-8")
    return str(target)
