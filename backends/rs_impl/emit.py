"""Module assembly for the Rust backend and its public ``emit`` entry point."""
from __future__ import annotations

import re
from typing import Any, List, Optional

import vibeir

from . import decl as _decl
from . import expr as _expr
from . import stmt as _stmt
from .expr import (
    Context,
    _after,
    _before,
    _collect,
    _duck_plan,
    _duck_trait_impl_lines,
    _duck_trait_lines,
    _has_type,
    _infer_expr_vtype,
    _infer_return_vtype,
    _infer_vtype,
    _inline_suffix,
    _promote_dynamic_params,
    _rust_name,
    _rust_type,
    _strip_quotes,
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
    "__future__",
})


def _is_future_import(path: Any) -> bool:
    """True for ``from __future__ import ...`` in any IR spelling.

    The frontend may flatten ``from X import Y`` to ``X.Y``, drop the spaces
    entirely, or keep the Python statement verbatim in a raw node.  All of
    those spellings are Python-only and must never reach generated Rust.
    """
    value = " ".join(str(getattr(path, "path", path) or path or "").split())
    if not value:
        return False
    if re.match(r"^from\s+__future__\s+import\b|^import\s+__future__\b|^__future__",
                value, re.IGNORECASE):
        return True
    compact = re.sub(r"\s+", "", value).strip(";")
    return compact.startswith("from__future__import") or compact == "__future__"


def _is_python_stdlib_import(path: str) -> bool:
    """True only for imports rooted in a known Python stdlib module."""
    if _is_future_import(path):
        return True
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


# ---------------------------------------------------------------------------
# Module-level constants (Phase 2 IR extension)
#
# A module-level Python assignment becomes a Param on ``Module.constants``.
# Compile-time values are emitted as Rust ``const`` items so every function and
# method can refer to them by name.  Values that need a runtime constructor
# (class instances, comprehensions, ...) are instead restored as the first
# bindings of the entry function: a Rust ``const`` cannot call a constructor.
# ---------------------------------------------------------------------------

def _const_value(param) -> Optional[vibeir.Expr]:
    value = getattr(param, "expr", None)
    if value is None:
        value = getattr(param, "default", None)
    return value if isinstance(value, vibeir.Expr) else None


def _const_expr(node: Optional[vibeir.Expr], known: dict) -> Optional[str]:
    """Return the Rust type of a compile-time constant expression, if any."""
    if not isinstance(node, vibeir.Expr):
        return None
    kind = node.kind
    if kind == "literal":
        value = node.value
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, int):
            return "i32"
        if isinstance(value, float):
            return "f64"
        if isinstance(value, str):
            return "&str"
        return None
    if kind == "ident":
        return known.get(str(node.value))
    if kind in ("binary", "unary"):
        # ``format!`` (used for string concatenation) is not a const fn.
        if kind == "binary" and str(node.op) == "+":
            return None
        vtype = _infer_expr_vtype(None, node)
        if vtype is None:
            return None
        canon = _infer_expr_vtype(None, node)
        if canon is not None and str(getattr(node.op or "", "")) in (
                "==", "!=", "===", "!==", "<", "<=", ">", ">=", "and", "or",
                "in", "not in", "is", "is not"):
            return "bool"
        inferred = _infer_vtype(None, node) or vtype
        return _rust_type(inferred)
    if kind == "conditional":
        data = node.data or {}
        then_type = _const_expr(data.get("then"), known)
        other_type = _const_expr(data.get("else"), known)
        if then_type is None or then_type != other_type:
            return None
        if _const_expr(node.cond, known) is None:
            return None
        return then_type
    if kind == "new":
        container = str(node.value or "").lower()
        if container in ("list", "tuple"):
            parts = [_const_expr(a, known) for a in (node.args or [])]
            if any(part is None for part in parts):
                return None
            if container == "tuple":
                return "(%s%s)" % (", ".join(parts), "," if len(parts) == 1 else "")
            return "[%s; %d]" % (parts[0] if parts else "i32", len(parts))
        return None
    return None


def _const_source(ctx: Any, node: vibeir.Expr) -> str:
    if node.kind == "new" and str(node.value or "").lower() in ("list", "tuple"):
        parts = [_const_source(ctx, a) for a in (node.args or [])]
        if str(node.value).lower() == "tuple":
            return "(%s%s)" % (", ".join(parts), "," if len(parts) == 1 else "")
        return "[%s]" % ", ".join(parts)
    return _expr_source(ctx, node)


def _expr_source(ctx: Any, node: vibeir.Expr) -> str:
    return ctx.expr(node) if hasattr(ctx, "expr") else ""


def _is_entry_function(fn) -> bool:
    return bool(getattr(fn, "is_entry", False)) or (
        bool(getattr(fn, "is_top_level", False)) and str(getattr(fn, "name", "")) == "main"
    )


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

    # Resolve unannotated return types once, up front.  Call sites need the
    # inferred type to choose a `println!` format specifier, and generic trait
    # stubs need it to agree with their implementations.  Storing it back on
    # the function makes the whole module consistent regardless of emit order.
    def resolve_return(fn) -> None:
        if fn.return_type is None and not getattr(fn, "is_entry", False) \
                and not getattr(fn, "is_constructor", False):
            inferred = _infer_return_vtype(ctx, fn)
            if inferred is not None:
                fn.return_type = inferred

    for fn in (module.functions if module else []) or []:
        resolve_return(fn)
    for td in (module.types if module else []) or []:
        for method in (td.methods if td else []) or []:
            resolve_return(method)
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

    # HashMap is the Rust spelling of the canonical `dict` type.  Annotated
    # types are not the only source: a plain ``{"a": 1}`` literal is a `new`
    # expression with no VType of its own.
    exprs: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, exprs)
    literal_containers = {
        str(node.value or "").lower()
        for node in exprs
        if node.kind == "new"
    }
    if _has_type(module, "dict") or "dict" in literal_containers:
        add_import("std::collections::HashMap")
    if _has_type(module, "set") or "set" in literal_containers:
        add_import("std::collections::HashSet")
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

    # Module-level constants: compile-time values become genuine Rust ``const``
    # items (visible from every method); runtime-only values are put back at the
    # start of the entry function where they were originally evaluated.
    constants = list(getattr(module, "constants", None) or [])
    const_lines: List[str] = []
    deferred: List[Any] = []
    known_const_types: dict = {}
    emitted_const_names: set = set()
    for param in constants:
        name = str(getattr(param, "name", "") or "")
        emitted_name = _rust_name(name)
        value = _const_value(param)
        if value is None:
            continue
        declared = getattr(param, "vtype", None)
        hint = declared or _infer_vtype(ctx, value) or _infer_expr_vtype(ctx, value)
        if hint is not None:
            ctx.vars[name] = hint
        type_text = _const_expr(value, known_const_types)
        if type_text is None:
            deferred.append(param)
            continue
        item = "const %s: %s = %s;" % (
            emitted_name, type_text, _const_source(ctx, value),
        )
        const_lines.append(item)
        known_const_types[emitted_name] = type_text
        emitted_const_names.add(name)
    if const_lines:
        body.extend(const_lines)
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
                    body.extend(_duck_trait_impl_lines(ctx, name))
                    body.append("")

    for td in module.types or []:
        emit_traits(td.methods or [], prefix=str(td.name) + ".")
        body.extend(ctx.type_decl(td, 0))
        body.append("")
    for fn in module.functions or []:
        emit_traits([fn])
        # Python frontends mirror module constants as top-level ``var``
        # statements for older backends.  The real const item supersedes them.
        saved_body = fn.body
        if emitted_const_names and any(
                getattr(stmt, "kind", "") == "var"
                and str(getattr(stmt, "name", "")) in emitted_const_names
                for stmt in (fn.body or [])):
            fn.body = [
                stmt for stmt in (fn.body or [])
                if not (getattr(stmt, "kind", "") == "var"
                        and str(getattr(stmt, "name", "")) in emitted_const_names)
            ]
        try:
            fn_lines = ctx.function(fn, 0)
        finally:
            fn.body = saved_body
        if deferred and _is_entry_function(fn):
            existing = {
                str(getattr(stmt, "name", ""))
                for stmt in (fn.body or [])
                if getattr(stmt, "kind", "") == "var"
            }
            inserts: List[str] = []
            for param in deferred:
                name = str(getattr(param, "name", "") or "")
                value = _const_value(param)
                if not name or name in existing or value is None:
                    continue
                inserts.append("    let mut %s = %s;" % (
                    _rust_name(name), _expr_source(ctx, value),
                ))
            if inserts:
                position = next(
                    (i for i, line in enumerate(fn_lines)
                     if re.match(r"^\s*(pub\s+)?fn main\s*\(", line)),
                    None,
                )
                if position is not None:
                    fn_lines[position + 1:position + 1] = inserts
        body.extend(fn_lines)
        body.append("")
    body.extend(_after(comments, 0))

    while body and body[-1] == "":
        body.pop()
    if not body:
        return ""
    return "\n".join(body) + "\n"
