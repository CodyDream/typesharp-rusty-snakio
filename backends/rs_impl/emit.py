"""Module assembly for the Rust backend and its public ``emit`` entry point."""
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
    _duck_plan,
    _duck_trait_lines,
    _has_type,
    _inline_suffix,
    _promote_dynamic_params,
    _rust_name,
)


# The Python frontend flattens ``from X import Y`` into the dotted path
# ``X.Y``.  Neither that nor a plain ``import typing`` denotes a resolvable
# Rust crate, so imports rooted in a Python stdlib module are dropped.  Other
# paths are left alone: real third-party crates must still be emitted.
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

    def function(self, fn, level, receiver=False, declaration_only=False,
                 in_type=False):
        return _decl.function(
            self, fn, level,
            receiver=receiver, declaration_only=declaration_only,
            in_type=in_type,
        )

    def type_decl(self, td, level):
        return _decl.type_decl(self, td, level)


def emit(module: vibeir.Module) -> str:
    ctx = _Context(module)
    comments = module.comments or []
    body: List[str] = []

    # Refine dynamic parameters used only in structural tests before any
    # generic/trait plans are cached (``_duck_plan`` keys on function identity).
    for fn in (module.functions if module else []) or []:
        _promote_dynamic_params(ctx, fn)
    for td in (module.types if module else []) or []:
        for method in (td.methods if td else []) or []:
            _promote_dynamic_params(ctx, method)
    body.extend(_before(comments, 0))

    imports: List[str] = []
    seen = set()

    def add_import(path: str, alias: str = "") -> None:
        text = (path or "").strip()
        if text.startswith("use "):
            text = text[4:].strip()
        text = text.rstrip(";").strip()
        key = (text, alias)
        if not text or key in seen:
            return
        seen.add(key)
        if alias:
            imports.append("use %s as %s;" % (text, _rust_name(alias)))
        else:
            imports.append("use %s;" % text)

    # HashMap is the Rust spelling of the canonical `dict` type.
    if _has_type(module, "dict"):
        add_import("std::collections::HashMap")
    for imp in module.imports or []:
        if _is_python_stdlib_import(imp.path):
            continue
        add_import(imp.path, imp.alias)

    import_start = len(body)
    body.extend(imports)
    inline = _inline_suffix(comments)
    if inline:
        if import_start < len(body):
            body[import_start] += inline
        elif body:
            body[-1] += inline

    if body and (module.types or module.functions):
        body.append("")

    emitted_traits = set()

    def emit_traits(fns, prefix: str = "") -> None:
        for fn in fns:
            for name in _duck_plan(ctx, fn)["traits"]:
                if name in emitted_traits:
                    continue
                emitted_traits.add(name)
                owner = prefix + str(getattr(fn, "name", "") or "function")
                lines = _duck_trait_lines(ctx, name, owner)
                if lines:
                    body.extend(lines)
                    body.append("")

    for td in module.types or []:
        emit_traits(td.methods or [], prefix=str(td.name) + ".")
        body.extend(ctx.type_decl(td, 0))
        body.append("")
    for fn in module.functions or []:
        emit_traits([fn])
        body.extend(ctx.function(fn, 0))
        body.append("")
    body.extend(_after(comments, 0))

    while body and body[-1] == "":
        body.pop()
    if not body:
        return ""
    return "\n".join(body) + "\n"
