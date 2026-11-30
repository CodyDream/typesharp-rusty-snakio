"""Module assembly for the C# backend and its public ``emit`` entry point."""
from __future__ import annotations

import copy
import hashlib
import re
from typing import List, Optional, Tuple

import vibeir

from . import decl as _decl
from . import expr as _expr
from . import stmt as _stmt
from .expr import (
    Context,
    _after,
    _array_elem_text,
    _before,
    _canon,
    _context,
    _cpp_canon,
    _cs_array_elem,
    _cs_name,
    _cs_type,
    _emit_with_hint,
    _has_builtin,
    _has_kind,
    _has_list_print,
    _has_op,
    _has_print,
    _has_raw_text,
    _has_simd,
    _has_type,
    _has_vtype_kind,
    _infer_vtype,
    _inline_suffix,
    _iter_stmts,
    _needs_threading,
    _vtype,
    _vtype_from_data,
    _PY_PRINT_HELPER,
)


# The Python frontend flattens ``from X import Y`` into the dotted path
# ``X.Y``.  Neither that nor a plain ``import typing`` denotes a resolvable
# C# namespace, so imports rooted in a Python stdlib module are dropped.
# Other paths are left alone: real third-party namespaces must still be
# emitted.
_PYTHON_STDLIB_MODULES = frozenset({
    "__future__",
    "abc", "argparse", "array", "ast", "asyncio", "base64", "bisect",
    "builtins", "calendar", "collections", "concurrent", "configparser",
    "contextlib", "copy", "csv", "dataclasses", "datetime", "decimal",
    "difflib", "enum", "fnmatch", "fractions", "functools", "glob",
    "hashlib", "heapq", "hmac", "html", "http", "importlib", "inspect",
    "io", "itertools", "json", "logging", "math", "multiprocessing",
    "operator", "os", "pathlib", "pickle", "platform", "pprint", "queue",
    "random", "re", "shlex", "shutil", "signal", "socket", "sqlite3",
    "statistics", "string", "subprocess", "sys", "tempfile", "threading",
    "time", "timeit", "traceback", "types", "typing", "typing_extensions",
    "unittest", "urllib", "uuid", "warnings", "weakref", "xml", "zipfile",
})


def _is_python_stdlib_import(path: str) -> bool:
    """True only for imports rooted in a known Python stdlib module."""
    text = str(getattr(path, "path", path) or "").strip()
    if not text:
        return False
    text = re.sub(r"^(pub\s+)?(use|using|import|require|#include)\s+", "", text,
                  flags=re.IGNORECASE)
    match = re.match(r"^from\s+(\S+)\s+import\s+(.+)$", text, re.IGNORECASE)
    if match:
        text = match.group(1)
    text = text.strip().strip(";").strip().strip("\"'").strip("<>").strip()
    if not text:
        return False
    root = re.split(r"[./:]", text, maxsplit=1)[0].strip().lower()
    return root in _PYTHON_STDLIB_MODULES


def _is_cs_namespace(path: str) -> bool:
    """True when *path* can be the root of a real C# namespace.

    Python ``import expr`` / ``from x import y`` spellings are *not* C#
    namespaces.  Emitting them as ``using`` directives makes the generated
    file uncompilable; they belong in a source comment instead.
    """
    text = re.sub(r"^(pub\s+)?(use|using|import|require)\s+", "",
                  str(path or "").strip(), flags=re.IGNORECASE)
    text = text.strip().strip(";").strip().strip("\"'").strip()
    root = re.split(r"[./:]", text, maxsplit=1)[0]
    return root in {"System", "Microsoft", "Newtonsoft", "NUnit", "Xunit"}


# ---------------------------------------------------------------------------
# Module namespace handling
# ---------------------------------------------------------------------------

# C# reserved words that cannot be used verbatim as identifiers.  A leading
# underscore is enough to make any of them legal (and keeps the spelling
# recognisable in generated output).
_CS_KEYWORDS = frozenset({
    "abstract", "as", "base", "bool", "break", "byte", "case", "catch",
    "char", "checked", "class", "const", "continue", "decimal", "default",
    "delegate", "do", "double", "else", "enum", "event", "explicit",
    "extern", "false", "finally", "fixed", "float", "for", "foreach",
    "goto", "if", "implicit", "in", "int", "interface", "internal", "is",
    "lock", "long", "namespace", "new", "null", "object", "operator", "out",
    "override", "params", "private", "protected", "public", "readonly",
    "ref", "return", "sbyte", "sealed", "short", "sizeof", "stackalloc",
    "static", "string", "struct", "switch", "this", "throw", "true", "try",
    "typeof", "uint", "ulong", "unchecked", "unsafe", "ushort", "using",
    "virtual", "void", "volatile", "while",
})


def _cs_identifier(text: str) -> str:
    """Turn *text* into a single valid C# identifier."""
    ident = re.sub(r"[^0-9A-Za-z_]", "_", str(text or "").strip())
    if not ident:
        ident = "_module"
    if ident[0].isdigit():
        ident = "_" + ident
    if ident in _CS_KEYWORDS:
        ident = "_" + ident
    return ident


def _cs_namespace(name: str, signature_text: str = "") -> str:
    """Build a C# namespace from a module-name hint.

    Dotted hints (``backends.cs_impl.expr``) are preserved segment by segment;
    a plain stem (``expr``) gets a short content hash so that identical file
    names in different directories never merge into one namespace in a bulk
    build.  An empty hint yields ``""`` (no namespace, legacy behaviour).

    ``signature_text`` should be the *whole* emitted file (comments and using
    directives included).  Hashing only the declarations lets two files with
    identical export lists -- e.g. several ``__init__.py`` modules -- collapse
    into one namespace and produce duplicate members.
    """
    text = str(name or "").strip()
    if not text:
        return ""
    parts = [_cs_identifier(p) for p in re.split(r"[./\\:]+", text) if p.strip()]
    if not parts:
        return ""
    ns = ".".join(parts)
    if len(parts) == 1 and signature_text:
        digest = hashlib.sha1(
            signature_text.encode("utf-8", "replace")
        ).hexdigest()[:6]
        ns = "%s_%s" % (ns, digest)
    return ns


# Names that belong to *other* generated modules (the IR data classes in
# ``vibeir`` and a handful of shared helper types).  Inside a namespace such a
# name is unresolved because its declaration lives in a different namespace.
# Rather than emitting uncompilable C# we degrade it to ``dynamic`` and keep
# the original spelling in a trailing comment.
_FOREIGN_TYPE_NAMES = frozenset({
    "Expr", "Stmt", "Function", "TypeDecl", "VType", "Comment", "Module",
    "Param", "Member", "Import", "EmitContext", "_Tok", "Seg",
    "Diagnostic", "DeclMixin", "StmtMixin", "ExprMixin", "_ExprParser",
})

_FOREIGN_HELPER = """// Cross-module constructors are replaced by a permissive factory; the
// original spelling is preserved in the trailing comment on each use.
internal static class __Foreign
{
    public static dynamic New(string name, params object[] args)
    {
        return null;
    }
}"""

_DECL_TYPE_RE = re.compile(
    r"^\s*public\s+(?:static\s+|sealed\s+|abstract\s+|partial\s+|readonly\s+)*"
    r"(?:class|interface|struct|enum|record)\s+(\w+)"
)
_STRING_LITERAL_RE = re.compile(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')')


def _local_type_names(lines: List[str]) -> set:
    """Type names declared by *lines* themselves (so they are not foreign)."""
    names = {"Program", "VibePrint"}
    for line in lines:
        m = _DECL_TYPE_RE.match(line)
        if m:
            names.add(m.group(1))
    return names


def _foreign_refs(line: str, foreign) -> Tuple[str, set]:
    """Rewrite unresolved cross-module type references in one C# line.

    Returns the rewritten line and the set of original spellings encountered.
    String literals and comments are left untouched.
    """
    if line.lstrip().startswith(("//", "///", "/*", "*")):
        return line, set()
    used = set()
    pieces = _STRING_LITERAL_RE.split(line)
    out: List[str] = []
    type_re = None
    for index, piece in enumerate(pieces):
        if index % 2:
            out.append(piece)  # a quoted string literal
            continue
        def ctor_empty(match):
            name = match.group(1)
            if name not in foreign:
                return match.group(0)
            used.add(name)
            return '__Foreign.New("%s")' % name
        piece = re.sub(r"\bnew\s+([A-Za-z_]\w*)\s*\(\s*\)", ctor_empty, piece)

        def ctor(match):
            name = match.group(1)
            if name not in foreign:
                return match.group(0)
            used.add(name)
            return '__Foreign.New("%s", ' % name
        piece = re.sub(r"\bnew\s+([A-Za-z_]\w*)\s*\(", ctor, piece)
        if type_re is None:
            type_re = re.compile(
                r"\b(?:" + "|".join(re.escape(n) for n in sorted(foreign)) + r")\b"
            ) if foreign else None
        if type_re is not None:
            piece = type_re.sub(lambda m: (used.add(m.group(0)), "dynamic")[1], piece)
        out.append(piece)
    rewritten = "".join(out)
    if used:
        rewritten += "  // cross-module type(s): " + ", ".join(sorted(used))
    return rewritten, used


def _has_stmt_kind(module: vibeir.Module, *kinds: str) -> bool:
    """True when any statement (including nested bodies) has one of *kinds*."""
    wanted = set(kinds)
    found: List[str] = []
    for fn in (getattr(module, "functions", None) or []):
        found.extend(stmt.kind for stmt in _iter_stmts(getattr(fn, "body", None)))
    for td in (getattr(module, "types", None) or []):
        for method in (getattr(td, "methods", None) or []):
            found.extend(stmt.kind for stmt in _iter_stmts(getattr(method, "body", None)))
    return any(kind in wanted for kind in found)


# ---------------------------------------------------------------------------
# Module constants and entry-point detection
# ---------------------------------------------------------------------------

_Constant = Tuple[str, Optional[vibeir.VType], vibeir.Expr, List[vibeir.Comment]]


def _constant_entries(module: vibeir.Module) -> List[_Constant]:
    """Read ``Module.constants`` defensively (Param, mapping or plain object)."""
    out: List[_Constant] = []
    for item in (getattr(module, "constants", None) or []):
        if isinstance(item, dict):
            name = item.get("name")
            vtype = _vtype_from_data(item.get("vtype")) if item.get("vtype") else None
            init = item.get("expr") or item.get("default")
            comments = list(item.get("comments") or [])
        else:
            name = getattr(item, "name", None)
            vtype = getattr(item, "vtype", None)
            init = getattr(item, "expr", None) or getattr(item, "default", None)
            comments = list(getattr(item, "comments", None) or [])
        if name is None or init is None:
            continue
        out.append((str(name), vtype, init, comments))
    return out


def _simple_literal(node: Optional[vibeir.Expr]) -> bool:
    """Only literal-only values may be hoisted out of a top-level container."""
    if not isinstance(node, vibeir.Expr):
        return False
    if node.kind == "literal":
        return True
    if node.kind == "unary" and str(node.op or "") in ("+", "-"):
        return _simple_literal(node.right)
    if node.kind == "new" and str(node.value or "").lower() in (
            "list", "tuple", "set", "dict"):
        for arg in (node.args or []):
            if (arg.kind == "binary" and arg.op == ":"):
                if not (_simple_literal(arg.left) and _simple_literal(arg.right)):
                    return False
            elif not _simple_literal(arg):
                return False
        return True
    return False


def _assigned_names(module: vibeir.Module) -> set:
    """Names written after their declaration; those stay ordinary locals."""
    names = set()
    for fn in (module.functions or []):
        for stmt in _iter_stmts(fn.body):
            if (stmt.kind == "assign" and stmt.target is not None
                    and stmt.target.kind == "ident"):
                names.add(str(stmt.target.value))
    return names


def _collect_constants(module: vibeir.Module) -> List[_Constant]:
    """Module constants, plus a fallback hoist for older IR shapes."""
    entries = _constant_entries(module)
    assigned = _assigned_names(module)
    entries = [e for e in entries if e[0] not in assigned]
    cpp = str(getattr(module, "source_lang", "") or "") == "cpp"
    if not entries or cpp:
        known = {e[0] for e in entries}
        # Older frontends keep module-level literal bindings inside a synthetic
        # top-level function that is never called (a library module).  Hoist
        # them so every generated method can see them.  For C++ sources every
        # namespace-scope variable is a real global (mutex / atomic / array /
        # typed scalar) and must become a static field workers can reference.
        for fn in (module.functions or []):
            if not getattr(fn, "is_top_level", False):
                continue
            for stmt in (fn.body or []):
                if stmt.kind == "var" and stmt.name:
                    name, init, vtype = str(stmt.name), stmt.expr, stmt.vtype
                elif (stmt.kind == "assign" and stmt.target is not None
                      and stmt.target.kind == "ident" and stmt.expr is not None):
                    name, init, vtype = str(stmt.target.value), stmt.expr, None
                else:
                    continue
                cpp_global = (
                    cpp and vtype is not None
                    and (init is None or init.kind == "new"
                         or _simple_literal(init))
                )
                if (not name or name in known or name in assigned
                        or not (_simple_literal(init) or cpp_global)):
                    continue
                entries.append((name, vtype, init, list(stmt.comments or [])))
                known.add(name)
    return entries


def _filtered_functions(module: vibeir.Module,
                        constant_names: set):
    """Drop synthetic statements that were hoisted into Program constants."""
    out = []
    orphans: List[str] = []
    for fn in (module.functions or []):
        if not constant_names or not getattr(fn, "is_top_level", False):
            out.append(fn)
            continue
        kept = []
        for stmt in (fn.body or []):
            # Hoisted constants leave the container regardless of whether they
            # carry an initialiser (C++ globals like `std::mutex g_lock;` do not).
            if stmt.kind == "var" and str(stmt.name) in constant_names:
                continue
            kept.append(stmt)
        if (not any(stmt.kind != "comment" for stmt in kept)
                and not getattr(fn, "is_entry", False)):
            # A synthetic container holding only comments/hoisted constants is
            # not a program body; keep its comments at module scope instead.
            for stmt in kept:
                if stmt.kind == "comment":
                    orphans.extend(_before(stmt.comments or [], 0))
            continue
        clone = copy.copy(fn)
        clone.body = kept
        out.append(clone)
    return out, orphans


_CLI_IMPORT_RE = re.compile(
    r"(?:^|[./])(?:argparse|sys|click|typer|cli)(?:$|[./])", re.IGNORECASE)


def _has_entry_function(functions) -> bool:
    """True only when a module defines a *real* entry function.

    A synthetic top-level container (used by the Python frontend for loose
    module-level statements) is not an entry function; only a function the
    frontend explicitly marked from a ``__main__`` guard or a genuine
    ``def main()`` qualifies.
    """
    for fn in (functions or []):
        if getattr(fn, "is_entry", False):
            return True
        if (not getattr(fn, "is_top_level", False)
                and str(getattr(fn, "name", "")) == "main"):
            return True
    return False


def _looks_like_program(module: vibeir.Module, functions, constant_names: set) -> bool:
    """True only for modules that genuinely need a C# ``Main`` entry point.

    In a bulk build an assembly can have exactly one entry point, so library
    modules must not contribute one.  Require both an entry function and a
    program signal: a CLI-style import (``argparse``/``sys``/...) or an
    explicit entry marker (``is_entry``, set from a ``__main__`` guard).
    """
    if not _has_entry_function(functions):
        return False
    for imp in (module.imports or []):
        if _CLI_IMPORT_RE.search(str(getattr(imp, "path", "") or "")):
            return True
    for fn in (functions or []):
        if getattr(fn, "is_entry", False):
            return True
    return False


def _entry_function(functions):
    """The genuine Python entry function, if there is one."""
    for fn in (functions or []):
        if getattr(fn, "is_entry", False):
            return fn
    for fn in (functions or []):
        if (not getattr(fn, "is_top_level", False)
                and str(getattr(fn, "name", "")) == "main"):
            return fn
    for fn in (functions or []):
        if (getattr(fn, "is_top_level", False)
                and str(getattr(fn, "name", "")) == "__main__"):
            return fn
    return None


def _callable_without_args(fn) -> bool:
    """Whether *fn* can be invoked from a parameterless C# ``Main``."""
    if fn is None:
        return False
    receiver = str(getattr(fn, "receiver", "") or "")
    for param in (getattr(fn, "params", None) or []):
        name = str(getattr(param, "name", "") or "")
        if name in ("self", "cls") or name == receiver:
            continue
        if getattr(param, "default", None) is None:
            return False
    return True


def _entry_wrapper(module_name: str, entry_name: str, invokable: bool) -> List[str]:
    """Render a single ``Main()`` for a namespaced program module.

    The generated body uses Python-only modules (argparse, sys, ...) which do
    not exist in C#.  The original entry function is named in a comment and
    invoked defensively so a failed call is reported instead of aborting the
    generated program.
    """
    lines = [
        "",
        "    public static void Main()",
        "    {",
        '        Console.WriteLine("VibeIR generated entry: %s");' % _cs_name(module_name),
        "        // Original Python entry: %s (a __main__ guard or a real def main)."
        % entry_name,
    ]
    if invokable:
        lines.extend([
            "        // Python-only runtime modules have no C# equivalent; a failed",
            "        // call is reported instead of terminating the process.",
            "        try",
            "        {",
            "            %s();" % _cs_name(entry_name),
            "        }",
            "        catch (Exception exc)",
            "        {",
            '            Console.WriteLine("Python runtime unavailable: " + '
            "exc.GetType().Name);",
            "        }",
        ])
    else:
        lines.append("        // Not invoked: the original function requires arguments.")
    lines.append("    }")
    return lines


def _needs_collections(module: vibeir.Module,
                       constants: List[_Constant]) -> bool:
    if _has_type(module, "list") or _has_type(module, "dict") or _has_type(module, "set"):
        return True
    for _name, vtype, init, _comments in constants:
        if vtype is not None and _canon(vtype) in ("list", "dict", "set", "tuple"):
            return True
        if (init is not None and init.kind == "new"
                and str(init.value or "").lower() in ("list", "dict", "set")):
            return True
    return False


def _literal_fallback(value) -> str:
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "double"
    if isinstance(value, str):
        return "string"
    return "object"


def _is_cpp_global(ctx: Any, vtype: Optional[vibeir.VType]) -> bool:
    """True for namespace-scope C++ variables: real globals, not Python literals."""
    c = _context(ctx)
    module = getattr(c, "module", None) if c is not None else None
    if module is None or str(getattr(module, "source_lang", "") or "") != "cpp":
        return False
    return vtype is not None


def _typed_static_decl(ctx: Any, name: str, vtype: vibeir.VType,
                       init: Optional[vibeir.Expr]) -> str:
    """Render a C++ global as a real typed static Program field.

    mutex / atomic / fixed-array globals are written by worker functions, so
    they must be mutable typed members — never `const` nor `readonly dynamic`.
    """
    canon = _cpp_canon(vtype)
    cs_name = _cs_name(name)
    if canon == "fixedarray":
        elem_vtype = (vtype.args or [None])[0] if vtype.args else None
        elem = _cs_array_elem(elem_vtype, ctx=ctx) if elem_vtype is not None else "object"
        match = re.search(r"\[(\d+)\]\s*$", str(getattr(vtype, "original", "") or ""))
        values = []
        if init is not None and init.kind == "new":
            values = [_array_elem_text(ctx, a, elem_vtype) for a in (init.args or [])]
        size = match.group(1) if match else str(len(values))
        if values:
            rhs = "new %s[%s] { %s }" % (elem, size, ", ".join(values))
        else:
            rhs = "new %s[%s]" % (elem, size)
        return "public static %s[] %s = %s;" % (elem, cs_name, rhs)
    if canon == "mutex":
        return "public static object %s = new object();" % cs_name
    if canon == "thread":
        return "public static System.Threading.Thread %s = null;" % cs_name
    if canon == "atomic":
        rhs = _expr.expr(ctx, init) if init is not None else "0"
        return "public static %s %s = %s;" % (_cs_type(vtype, ctx=ctx), cs_name, rhs)
    if init is not None:
        rhs = _emit_with_hint(ctx, init, vtype)
    else:
        rhs = {"int": "0", "long": "0", "float": "0.0", "double": "0.0",
               "bool": "false", "str": '""'}.get(canon, "null")
    return "public static %s %s = %s;" % (_cs_type(vtype, ctx=ctx), cs_name, rhs)


def _constant_lines(ctx: "_Context", constants: List[_Constant],
                    dedupe: bool = False,
                    namespaced: bool = False) -> List[str]:
    """Render module constants as static fields on the Program class."""
    lines: List[str] = []
    seen = set()
    for name, vtype, init, comments in constants:
        cs_name = _cs_name(name)
        if namespaced and name == "__all__":
            # ``__all__`` is Python package metadata, not a value any generated
            # C# method reads.  Emitting it as a static field makes otherwise
            # unrelated ``__init__.py`` modules collide in a bulk build, so keep
            # the original spelling visible in a comment instead.
            try:
                spelling = _emit_with_hint(ctx, init, vtype or _infer_vtype(ctx, init))
            except Exception:
                spelling = "<Python export list>"
            lines.append("    // Python __all__ = %s (export metadata, not a C# member)"
                         % spelling)
            continue
        if _is_cpp_global(ctx, vtype):
            # C++ namespace-scope variables are real globals: emit typed,
            # mutable static fields instead of the Python dynamic stub.
            lines.extend(_before(comments, 1))
            lines.append("    " + _typed_static_decl(ctx, name, vtype, init))
            continue
        if namespaced:
            # A bulk module's constants are Python literals with no C# consumer
            # (all generated bodies are stubs).  Keep their original spelling
            # in a comment and emit a neutral, compilable field.
            try:
                spelling = _emit_with_hint(ctx, init, vtype or _infer_vtype(ctx, init))
            except Exception:
                spelling = "<Python value>"
            lines.extend(_before(comments, 1))
            lines.append("    // original module constant %s = %s" % (name, spelling))
            lines.append("    public static readonly dynamic %s = null;" % cs_name)
            continue
        if dedupe and cs_name in seen:
            # A second binding of the same module constant would produce a
            # duplicate member in the (partial) Program class.  In a namespaced
            # bulk build keep the first and record the original spelling.
            lines.append("    // duplicate module constant '%s' omitted "
                         "(already declared in this namespace)" % name)
            continue
        seen.add(cs_name)
        lines.extend(_before(comments, 1))
        inferred = vtype or _infer_vtype(ctx, init)
        if (init.kind == "new" and str(init.value or "").lower() == "tuple"
                and len(init.args or []) > 1 and inferred is not None
                and _canon(inferred) == "tuple"):
            # A tuple literal becomes a ValueTuple with one type argument per
            # element; inference otherwise merges them into a single one.
            inferred = _vtype("tuple", [
                _infer_vtype(ctx, arg) or vibeir.dynamic_type()
                for arg in (init.args or [])
            ])
        value_text = _emit_with_hint(ctx, init, inferred)
        cs_name = _cs_name(name)
        if (init.kind == "literal" and isinstance(init.value, (bool, int, float, str))):
            type_name = _cs_type(inferred, fallback=_literal_fallback(init.value), ctx=ctx)
            lines.append("    public const %s %s = %s;" % (type_name, cs_name, value_text))
        else:
            fallback = "object" if (init.kind == "literal" and init.value is None) else "dynamic"
            type_name = _cs_type(inferred, fallback=fallback, ctx=ctx)
            lines.append("    public static readonly %s %s = %s;" % (
                type_name, cs_name, value_text))
    return lines


class _Context(Context):
    """Thin glue that exposes the node-family emitters to one another."""

    def expr(self, node):
        return _expr.expr(self, node)

    def stmt(self, node, level):
        return _stmt.stmt_dispatch(self, node, level)

    def block(self, stmts, level):
        return _stmt.block(self, stmts, level)

    def function(self, fn, level, force_static=False, declaration_only=False,
                 in_type=False):
        return _decl.function(
            self, fn, level,
            force_static=force_static, declaration_only=declaration_only,
            in_type=in_type,
        )

    def type_decl(self, td, level):
        return _decl.type_decl(self, td, level)


def emit(module: vibeir.Module) -> str:
    ctx = _Context(module)
    # Bulk drivers set Module.name from the source file stem/path.  An empty
    # name keeps the original flat output (and all existing snapshots) intact.
    module_name = str(getattr(module, "name", "") or "")
    namespaced = bool(module_name.strip())
    comments = module.comments or []
    body: List[str] = []
    body.extend(_before(comments, 0))

    # Module constants become static fields on Program so that every generated
    # method (not just the synthetic top-level container) can reference them.
    constants = _collect_constants(module)
    constant_names = {entry[0] for entry in constants}
    functions, orphan_comments = _filtered_functions(module, constant_names)
    ctx.emit_main = _looks_like_program(module, functions, constant_names)
    ctx.namespaced = namespaced
    # A namespaced program module normally reaches Main through the frontend's
    # ``__main__`` guard, which the Python frontend folds into a synthetic
    # function.  decl.function() will not turn that into Main, so emit one
    # wrapper here -- but only when this module really is a program.
    entry_fn = _entry_function(functions) if (namespaced and ctx.emit_main) else None
    if entry_fn is not None and getattr(entry_fn, "is_entry", False):
        # decl.function() already emits Main() for an explicitly flagged entry.
        entry_fn = None
    for name, vtype, init, _comments in constants:
        ctx.constants[name] = vtype or _infer_vtype(ctx, init)

    usings: List[str] = []
    seen = set()

    def add_using(path: str, alias: str = "") -> None:
        text = (path or "").strip()
        if text.startswith("using "):
            text = text[6:].strip()
        text = text.rstrip(";").strip()
        key = (text, alias)
        if not text or key in seen:
            return
        seen.add(key)
        if alias:
            usings.append("using %s = %s;" % (_expr._cs_name(alias), text))
        else:
            usings.append("using %s;" % text)

    # Reflection-based structural tests, dynamic values and Console/Math all
    # live in System (GetType().GetMethod(...) needs Type/MethodInfo names).
    needs_reflection = _has_kind(module, "typecheck")
    needs_system = (
        _has_print(module) or _has_op(module, "**")
        or _has_raw_text(module, "Console.") or _has_raw_text(module, "Math.Pow")
        or _has_builtin(module, {"abs", "round", "pow", "min", "max"})
        or needs_reflection
        or _has_vtype_kind(module, "duck") or _has_vtype_kind(module, "dynamic")
        # try/catch/finally, throw and assert all spell `Exception` from System.
        or _has_stmt_kind(module, "try", "raise", "assert")
    )
    if needs_system or entry_fn is not None:
        add_using("System")
    # LINQ powers Where/Select/OrderBy/Sum/ToList (and the Any used for `not x`).
    if (
        needs_reflection
        or _has_kind(module, "comprehension")
        or _has_builtin(module, {"sorted", "sum", "min", "max", "range",
                                 "reversed", "map", "filter", "any", "all"})
    ):
        add_using("System.Linq")
    # List<T> and Dictionary<K, V> live in System.Collections.Generic.
    if _needs_collections(module, constants):
        add_using("System.Collections.Generic")
    # AVX/AVX2/FMA intrinsics become System.Runtime.Intrinsics vector ops.
    if _has_simd(module):
        add_using("System.Runtime.Intrinsics")
        add_using("System.Runtime.Intrinsics.X86")
    # std::thread / std::atomic / std::mutex map onto System.Threading.
    if _needs_threading(module):
        add_using("System.Threading")
    python_import_notes: List[str] = []
    for imp in module.imports or []:
        if _is_python_stdlib_import(imp.path):
            continue
        if _is_cs_namespace(imp.path):
            add_using(imp.path, imp.alias)
        else:
            # A Python module name is not a C# namespace.  Keep the provenance
            # visible, but never emit it as code (CS0246 in a bulk build).
            python_import_notes.append("// using %s;  // Python import, not a C# namespace"
                                       % str(imp.path or "").strip())

    using_start = len(body)
    body.extend(usings)
    body.extend(python_import_notes)
    inline = _inline_suffix(comments)
    if inline:
        if using_start < len(body):
            body[using_start] += inline
        elif body:
            body[-1] += inline

    # Everything appended from here on is a declaration (type, Program class,
    # helper, or trailing comment).  ``using`` directives and Python-import
    # notes stay outside the module namespace.
    declarations_start = len(body)

    has_decls = bool(module.types) or bool(functions) or bool(constants)
    if body and has_decls:
        body.append("")

    # Collections passed to print() are rendered Python-style by a tiny helper;
    # it is emitted only when needed so hello-world output stays byte-identical.
    if _has_list_print(module):
        body.extend(_PY_PRINT_HELPER.splitlines())
        body.append("")

    for td in module.types or []:
        body.extend(ctx.type_decl(td, 0))
        body.append("")

    if orphan_comments:
        body.extend(orphan_comments)
        body.append("")

    program_lines = (
        _constant_lines(ctx, constants, dedupe=namespaced,
                        namespaced=namespaced) if constants else []
    )
    if functions or program_lines or entry_fn is not None:
        # C# has no top-level functions: this is the one structural addition.
        # `partial` lets many generated modules share one entry-point class in
        # a bulk build without producing duplicate `Program` declarations.
        body.extend(["public static partial class Program", "{"])
        body.extend(program_lines)
        for fn in functions:
            if program_lines or body[-1] != "{":
                body.append("")
            program_lines = []  # only the first function needs the separator
            body.extend(ctx.function(fn, 1, force_static=True))
        if entry_fn is not None:
            body.extend(_entry_wrapper(
                module_name, str(entry_fn.name),
                _callable_without_args(entry_fn),
            ))
        body.append("}")
        body.append("")

    body.extend(_after(comments, 0))

    while body and body[-1] == "":
        body.pop()
    if not body:
        return ""

    # A module name (supplied by bulk drivers as the source file stem/path)
    # isolates this module's declarations from every other generated file.
    # With no name we preserve the historical flat output byte for byte.
    # Hash the whole emitted text (comments and usings included) so that even
    # two modules with identical declarations but different provenance get
    # distinct namespaces.
    namespace = _cs_namespace(module_name, "\n".join(body))
    if namespace and len(body) > declarations_start:
        header = body[:declarations_start]
        declarations = body[declarations_start:]
        while declarations and declarations[-1] == "":
            declarations.pop()
        if declarations:
            # Types declared in this file resolve locally; anything else that
            # looks like an IR type belongs to another module's namespace.
            foreign = _FOREIGN_TYPE_NAMES - _local_type_names(declarations)
            used_all = set()
            rewritten: List[str] = []
            for line in declarations:
                new_line, used = _foreign_refs(line, foreign)
                used_all.update(used)
                rewritten.append(new_line)
            declarations = rewritten
            if used_all:
                declarations = _FOREIGN_HELPER.splitlines() + [""] + declarations
            wrapped = header + ["namespace %s" % namespace, "{"]
            wrapped.extend(("    " + line) if line else "" for line in declarations)
            wrapped.extend(["}", ""])
            body = wrapped
    return "\n".join(body) + "\n"
