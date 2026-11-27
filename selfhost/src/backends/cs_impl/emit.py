"""Module assembly for the C# backend and its public ``emit`` entry point."""
from __future__ import annotations

import re
from typing import List

import vibeir

from . import decl as _decl
from . import expr as _expr
from . import stmt as _stmt
from .expr import (
    Context,
    _after,
    _before,
    _has_builtin,
    _has_kind,
    _has_list_print,
    _has_op,
    _has_print,
    _has_raw_text,
    _has_type,
    _has_vtype_kind,
    _inline_suffix,
    _PY_PRINT_HELPER,
)


# The Python frontend flattens ``from X import Y`` into the dotted path
# ``X.Y``.  Neither that nor a plain ``import typing`` denotes a resolvable
# C# namespace, so imports rooted in a Python stdlib module are dropped.
# Other paths are left alone: real third-party namespaces must still be
# emitted.
_PYTHON_STDLIB_MODULES = frozenset({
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
    comments = module.comments or []
    body: List[str] = []
    body.extend(_before(comments, 0))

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
    )
    if needs_system:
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
    if _has_type(module, "list") or _has_type(module, "dict") or _has_type(module, "set"):
        add_using("System.Collections.Generic")
    for imp in module.imports or []:
        if _is_python_stdlib_import(imp.path):
            continue
        add_using(imp.path, imp.alias)

    using_start = len(body)
    body.extend(usings)
    inline = _inline_suffix(comments)
    if inline:
        if using_start < len(body):
            body[using_start] += inline
        elif body:
            body[-1] += inline

    has_decls = bool(module.types) or bool(module.functions)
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

    if module.functions:
        # C# has no top-level functions: this is the one structural addition.
        body.extend(["public class Program", "{"])
        for index, fn in enumerate(module.functions):
            if index:
                body.append("")
            body.extend(ctx.function(fn, 1, force_static=True))
        body.append("}")
        body.append("")

    body.extend(_after(comments, 0))

    while body and body[-1] == "":
        body.pop()
    if not body:
        return ""
    return "\n".join(body) + "\n"
