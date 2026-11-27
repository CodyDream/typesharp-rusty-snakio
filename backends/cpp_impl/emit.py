"""Module-level emitter for the C++ backend.

This is the only module that knows about :class:`vibeir.Module`; it collects
includes, renders file comments, and delegates each declaration to
:mod:`backends.cpp_impl.decl`.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from . import (
    EmitContext,
    vibeir,
    _collect_objs,
    _collect_vtypes,
    _format_comment,
    _include_line,
    _map_type,
    _strip_quotes,
)
from .decl import _emit_function, _emit_type, _infer_member_types
from .expr import (
    _dict_types,
    _emit_expr,
    _expr_cpp_type,
    _factory_label,
    _is_print,
)
from .stmt import _stmts_have_kind, _stmts_have_print


# Python-style stream insertion for std::vector.  Injected only when a module
# actually uses a vector *and* prints something, so hello-world output stays
# byte-for-byte unchanged.  ``std::cout << values`` then renders as
# ``[1, 2, 3]`` instead of failing to compile (there is no standard operator<<
# for std::vector).  The loop is a plain range-for so nested vectors and any
# element type with a working operator<< are handled too.
_VECTOR_PRINT_HELPER = [
    "// Python-style rendering of std::vector values, e.g. [1, 2, 3].",
    "template <typename T>",
    "std::ostream& operator<<(std::ostream& os, const std::vector<T>& values) {",
    "    os << \"[\";",
    "    bool first = true;",
    "    for (const auto& value : values) {",
    "        if (!first) os << \", \";",
    "        first = false;",
    "        os << value;",
    "    }",
    "    os << \"]\";",
    "    return os;",
    "}",
]


# Top-level names of Python standard-library modules that are never valid C++
# include paths.  The Python frontend records ``from typing import Protocol``
# as the import path ``typing.Protocol``; passing that straight to
# ``_include_line`` would emit an invalid ``#include <typing.Protocol>``.
#
# This list is deliberately limited to well-known, Python-only roots.  Names
# that are also real C++ headers (``string``, ``random``, ``queue``, ``cmath``,
# ``locale``, ...) are intentionally absent so genuine C++/third-party includes
# keep flowing through unchanged.
_PY_STDLIB_ROOTS = frozenset({
    "__future__",
    "abc",
    "argparse",
    "ast",
    "asyncio",
    "base64",
    "bisect",
    "builtins",
    "calendar",
    "collections",
    "contextlib",
    "copy",
    "csv",
    "dataclasses",
    "datetime",
    "decimal",
    "difflib",
    "email",
    "enum",
    "fnmatch",
    "fractions",
    "functools",
    "gc",
    "getopt",
    "getpass",
    "glob",
    "gzip",
    "hashlib",
    "heapq",
    "hmac",
    "html",
    "http",
    "importlib",
    "inspect",
    "io",
    "ipaddress",
    "itertools",
    "json",
    "logging",
    "math",
    "operator",
    "os",
    "pathlib",
    "pickle",
    "platform",
    "pprint",
    "re",
    "shutil",
    "signal",
    "socket",
    "sqlite3",
    "statistics",
    "subprocess",
    "sys",
    "tempfile",
    "textwrap",
    "threading",
    "time",
    "traceback",
    "typing",
    "typing_extensions",
    "unittest",
    "urllib",
    "uuid",
    "warnings",
    "weakref",
    "xml",
    "zipfile",
    "zlib",
})


def _field_value(obj, key, default=None):
    """Read an IR attribute from a dataclass node or a mapping."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _is_future_import(path: Any) -> bool:
    """True for ``from __future__ import ...`` in any IR spelling.

    The Python frontend may flatten ``from X import Y`` to ``X.Y``, drop all
    spaces, or leave the original statement in a raw node.  None of those
    spellings is a valid C++ header.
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
    """Return True when *path* is rooted in a Python standard-library module.

    Only plain import paths are considered.  Paths that already carry explicit
    C++ delimiters (``<...>`` or ``"..."``) are left for ``_include_line`` and
    are never treated as Python imports.
    """
    if _is_future_import(path):
        return True
    text = (path or "").strip()
    if not text or text[0] in '<"':
        return False
    root = text.split(".", 1)[0].strip().lower()
    return root in _PY_STDLIB_ROOTS


# ---------------------------------------------------------------------------
# Module-level constants (Phase 2 IR extension)
#
# Compile-time values become file-scope ``constexpr``/``const`` items visible
# from every class and function.  Runtime-only values are restored as the first
# statements of main() instead, because a file-scope initialiser cannot call a
# function that has not been emitted yet.
# ---------------------------------------------------------------------------

def _const_value(param):
    value = getattr(param, "expr", None)
    if value is None:
        value = getattr(param, "default", None)
    return value if isinstance(value, vibeir.Expr) else None


def _const_type(node: Optional[vibeir.Expr], known: dict) -> str:
    """C++ type of a compile-time constant expression, or "" when unavailable."""
    if not isinstance(node, vibeir.Expr):
        return ""
    kind = node.kind
    if kind == "literal":
        value = node.value
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, int):
            return "int"
        if isinstance(value, float):
            return "double"
        if isinstance(value, str):
            return "std::string"
        return ""
    if kind == "ident":
        return known.get(str(node.value), "")
    if kind in ("binary", "unary"):
        op = str(getattr(node, "op", "") or "")
        if op in ("==", "!=", "===", "!==", "<", "<=", ">", ">=", "and", "or",
                  "not", "in", "not in", "is", "is not"):
            return "bool"
        found = _expr_cpp_type(node)
        return found if found and found != "auto" else ""
    if kind == "conditional":
        data = node.data or {}
        then_type = _const_type(data.get("then"), known)
        other_type = _const_type(data.get("else"), known)
        if then_type and then_type == other_type and _const_type(node.cond, known):
            return then_type
        return ""
    if kind == "new":
        container = str(node.value or "").lower()
        if container in ("list", "tuple", "set"):
            parts = [_const_type(a, known) or "std::string" for a in (node.args or [])]
            element = parts[0] if parts else "std::string"
            if container == "set":
                return "std::set<%s>" % element
            return "std::vector<%s>" % element
        if container == "dict":
            key, val = _dict_types(node)
            return "std::map<%s, %s>" % (key, val)
    return ""


def _is_entry_function(fn) -> bool:
    return bool(getattr(fn, "is_entry", False)) or (
        bool(getattr(fn, "is_top_level", False)) and str(getattr(fn, "name", "")) == "main"
    )


def emit(module: vibeir.Module) -> str:
    """Emit C++ source for a VibeIR module."""
    includes: List[str] = []
    seen_includes = set()

    def add_include(path: str) -> None:
        line = _include_line(path)
        if line not in seen_includes:
            seen_includes.add(line)
            includes.append(line)

    for imp in module.imports or []:
        # Python stdlib imports (e.g. ``typing.Protocol``) are not C++ headers.
        if _is_python_stdlib_import(imp.path):
            continue
        add_include(imp.path)

    # Collect all types used anywhere in the module so the matching standard
    # headers can be provided.  This never duplicates an explicit import.
    vtypes: List[vibeir.VType] = []
    _collect_vtypes(module, vtypes)
    canonical = {(vt.name or "").lower() for vt in vtypes}
    if "str" in canonical:
        add_include("string")
    if "list" in canonical:
        add_include("vector")
    if "dict" in canonical:
        add_include("map")
    if "set" in canonical:
        add_include("set")
    # Subscripted annotations (``list[int]``, ``Optional[str]``, ...) are not
    # simple canonical names, so inspect the mapped C++ spelling as well.
    mapped_vtypes = {_map_type(vt, default="") for vt in vtypes}
    if any(text.startswith("std::vector<") for text in mapped_vtypes):
        add_include("vector")
    if any(text.startswith("std::map<") for text in mapped_vtypes):
        add_include("map")
    if any(text.startswith("std::set<") for text in mapped_vtypes):
        add_include("set")
    if any("std::string" in text or text.startswith("std::optional<")
           for text in mapped_vtypes):
        add_include("string")
    if any(
            _strip_quotes(vt.name or "").lower().replace("typing.", "") == "optional"
            or "optional[" in _strip_quotes(vt.original or "").lower()
            for vt in vtypes):
        add_include("optional")

    # The structured expressions need a few more standard headers.  Inspect
    # every Expr (including nested Expr.data payloads) so they are injected
    # even when no VType annotation happens to mention them.
    exprs: List[vibeir.Expr] = []
    _collect_objs(module, vibeir.Expr, exprs)
    if any(e.kind == "fstring" or
           (e.kind == "builtin" and e.value in ("str", "repr", "ascii", "format"))
           for e in exprs):
        add_include("string")
    if any(e.kind == "comprehension" for e in exprs):
        add_include("vector")
    factory_labels = {
        _factory_label(e) for e in exprs
        if e.kind == "builtin"
        and str(e.value or "").lower() in ("default_factory", "field")
    }
    if factory_labels & {"list", "vec", "vector", "tuple", "array"}:
        add_include("vector")
    if factory_labels & {"dict", "map", "hashmap"}:
        add_include("map")
    if factory_labels & {"set", "frozenset", "hashset"}:
        add_include("set")
    if factory_labels & {"str", "string"}:
        add_include("string")
    # A list/dict literal is a ``new`` expression, not a VType annotation and
    # not a comprehension.  Without this check a bare ``[1, 2, 3]`` (for-loop
    # iterable, empty local list, ...) emits std::vector<> with no <vector>,
    # which MSVC reports as C2039 / C3531 / C2143.
    if any(e.kind == "new" and str(e.value or "").lower() == "list"
           for e in exprs):
        add_include("vector")
    if any(e.kind == "new" and str(e.value or "").lower() == "dict"
           for e in exprs):
        add_include("map")
    if (any(e.kind == "builtin" and e.value in
            ("sorted", "sort", "remove", "reverse", "count", "index", "find",
             "min", "max") for e in exprs)
            or any(e.kind == "binary" and str(e.op or "").strip() in ("in", "not in")
                   for e in exprs)):
        add_include("algorithm")
    if any(e.kind == "builtin" and e.value == "sum" for e in exprs):
        add_include("numeric")
    if any(_is_print(e) for e in exprs):
        add_include("iostream")

    # Phase 2 structural typing: concepts use std::convertible_to and dynamic
    # values use std::any.  Both are language/library features, not imports.
    uses_concepts = (
        any(td.kind == "protocol" for td in module.types or [])
        or any(vt.kind == "duck" for vt in vtypes)
        or any(e.kind == "typecheck" for e in exprs)
    )
    if uses_concepts:
        add_include("concepts")
    uses_any = (
        any(vt.kind == "dynamic" for vt in vtypes)
        or any(
            getattr(_field_value(f, "vtype"), "kind", "nominal") == "duck"
            for td in module.types or [] for f in td.fields or []
        )
    )
    if uses_any:
        add_include("any")

    # Every print() becomes std::cout, so <iostream> must be available.  Keep
    # the statement-level check as a defensive fallback for older frontends.
    has_print = any(_stmts_have_print(fn.body or []) for fn in module.functions or [])
    if not has_print:
        has_print = any(
            _stmts_have_print(getattr(m, "body", None) or [])
            for td in module.types or []
            for m in td.methods or []
        )
    if has_print:
        add_include("iostream")

    # Python-style exception/assert statements need their standard headers.
    # Scan every body (including try handlers and finally) so nested uses are
    # covered without requiring the frontend to declare them as imports.
    has_assert = any(
        _stmts_have_kind(fn.body or [], "assert") for fn in module.functions or []
    ) or any(
        _stmts_have_kind(getattr(td, "body", None) or [], "assert")
        or any(_stmts_have_kind(getattr(m, "body", None) or [], "assert")
               for m in td.methods or [])
        for td in module.types or []
    )
    has_try = any(
        _stmts_have_kind(fn.body or [], "try") for fn in module.functions or []
    ) or any(
        _stmts_have_kind(getattr(td, "body", None) or [], "try")
        or any(_stmts_have_kind(getattr(m, "body", None) or [], "try")
               for m in td.methods or [])
        for td in module.types or []
    )
    if has_assert:
        add_include("cassert")
    if has_try:
        add_include("exception")

    # A module that builds vectors and prints needs the stream helper below.
    uses_vector = "#include <vector>" in seen_includes
    needs_vector_print = uses_vector and has_print

    # Classes with a Python __str__ get a generated to_string() member; record
    # them so print()/f-strings never try to stream a bare class object.
    stringify_classes = {
        td.name for td in module.types or []
        if any(getattr(m, "is_stringify", False) for m in td.methods or [])
    }

    # Module-wide name tables used for positional keyword-argument mapping.
    functions: Dict[str, list] = {}
    method_returns: Dict[str, str] = {}
    function_returns: Dict[str, str] = {}

    def remember_return(target: Dict[str, str], name: str,
                        vtype: Optional[vibeir.VType]) -> None:
        """Record an explicit return type, once per name (canonical spelling)."""
        if name in target or vtype is None:
            return
        mapped = _map_type(vtype, default="")
        if mapped and mapped != "auto":
            target[name] = mapped

    for fn in module.functions or []:
        functions.setdefault(fn.name, fn.params)
        remember_return(function_returns, fn.name, getattr(fn, "return_type", None))
    for td in module.types or []:
        for method in td.methods or []:
            name = str(_field_value(method, "name", "") or "")
            if not name:
                continue
            params = _field_value(method, "params", None) or []
            functions.setdefault(name, params)
            if _field_value(method, "is_constructor", False):
                functions.setdefault(td.name, params)
            remember_return(method_returns, name,
                            _field_value(method, "return_type", None))

    # Inferred class member types make ``item.count`` typeable inside
    # comprehensions and loops over user-defined classes.
    class_members = {
        td.name: _infer_member_types(td)
        for td in module.types or [] if td.kind != "protocol"
    }

    root_ctx = EmitContext(
        functions=functions,
        class_names={td.name for td in module.types or []},
        protocol_names={td.name for td in module.types or []
                        if td.kind == "protocol"},
        stringify_classes=stringify_classes,
        method_returns=method_returns,
        function_returns=function_returns,
        class_members=class_members,
    )

    lines: List[str] = []

    # File-level comments first.
    for c in module.comments or []:
        lines.append(_format_comment(c))
    if module.comments:
        lines.append("")

    for inc in includes:
        lines.append(inc)
    if includes:
        lines.append("")

    if needs_vector_print:
        lines.extend(_VECTOR_PRINT_HELPER)
        lines.append("")

    # Module-level constants.  Python frontends mirror them as top-level
    # ``var`` statements for older backends; those copies are suppressed below
    # so the file-scope item is the single definition.
    constants = list(getattr(module, "constants", None) or [])
    const_lines: List[str] = []
    deferred: List[Any] = []
    known_const_types: Dict[str, str] = {}
    emitted_const_names: set = set()
    for param in constants:
        name = str(getattr(param, "name", "") or "")
        if not name:
            continue
        value = _const_value(param)
        if value is None:
            continue
        declared = getattr(param, "vtype", None)
        source_type = _const_type(value, known_const_types)
        if not source_type:
            deferred.append(param)
            if declared is not None:
                root_ctx.types[name] = _map_type(declared)
            continue
        type_text = source_type
        if declared is not None:
            annotated = _map_type(declared)
            if annotated and annotated != "auto":
                type_text = annotated
        keyword = (
            "constexpr" if value.kind == "literal"
            and type_text in ("bool", "int", "double", "float") else "const"
        )
        const_lines.append("%s %s %s = %s;" % (
            keyword, type_text, name, _emit_expr(value, None),
        ))
        known_const_types[name] = type_text
        root_ctx.types[name] = type_text
        emitted_const_names.add(name)
    if const_lines:
        lines.extend(const_lines)
        lines.append("")

    for td in module.types or []:
        lines.extend(_emit_type(td, ctx=root_ctx))
        lines.append("")

    for fn in module.functions or []:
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
            fn_lines = _emit_function(fn, ctx=root_ctx)
        finally:
            fn.body = saved_body
        if deferred and _is_entry_function(fn):
            existing = {
                str(getattr(stmt, "name", ""))
                for stmt in (saved_body or [])
                if getattr(stmt, "kind", "") == "var"
            }
            inserts = [
                "    auto %s = %s;" % (str(getattr(param, "name", "") or ""),
                                      _emit_expr(_const_value(param), root_ctx))
                for param in deferred
                if str(getattr(param, "name", "") or "") not in existing
                and _const_value(param) is not None
            ]
            if inserts:
                position = next(
                    (i for i, line in enumerate(fn_lines)
                     if re.match(r"^\s*int main\s*\(", line)),
                    None,
                )
                if position is not None:
                    fn_lines[position + 1:position + 1] = inserts
        lines.extend(fn_lines)
        lines.append("")

    while lines and lines[-1] == "":
        lines.pop()

    return "\n".join(lines) + "\n"


__all__ = ["emit"]
