"""Module-level emitter for the C++ backend.

This is the only module that knows about :class:`vibeir.Module`; it collects
includes, renders file comments, and delegates each declaration to
:mod:`backends.cpp_impl.decl`.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from . import (
    EmitContext,
    vibeir,
    _collect_objs,
    _collect_vtypes,
    _format_comment,
    _include_line,
    _map_type,
)
from .decl import _emit_function, _emit_type, _infer_member_types
from .expr import _is_print
from .stmt import _stmts_have_print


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


def _is_python_stdlib_import(path: str) -> bool:
    """Return True when *path* is rooted in a Python standard-library module.

    Only plain import paths are considered.  Paths that already carry explicit
    C++ delimiters (``<...>`` or ``"..."``) are left for ``_include_line`` and
    are never treated as Python imports.
    """
    text = (path or "").strip()
    if not text or text[0] in '<"':
        return False
    root = text.split(".", 1)[0].strip().lower()
    return root in _PY_STDLIB_ROOTS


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

    for td in module.types or []:
        lines.extend(_emit_type(td, ctx=root_ctx))
        lines.append("")

    for fn in module.functions or []:
        lines.extend(_emit_function(fn, ctx=root_ctx))
        lines.append("")

    while lines and lines[-1] == "":
        lines.pop()

    return "\n".join(lines) + "\n"


__all__ = ["emit"]
