"""Shared helpers for the C++ backend's node-family emitters.

This package splits the C++ backend by node family:

* :mod:`expr`  - expression nodes and their handler registry
* :mod:`stmt`  - statement nodes and their handler registry
* :mod:`decl`  - function / type-declaration emitters
* :mod:`emit`  - module-level orchestration (the public ``emit`` entry point)

Everything in this ``__init__`` is deliberately dependency-free with respect to
the sibling modules, so the import graph stays acyclic:

    expr  <-  stmt  <-  decl  <-  emit  <-  backends.cpp_backend

Keeping the small, family-independent utilities here avoids duplicating them and
avoids creating any shared file outside the backend's own directory.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

try:  # normal import when the workspace root is on sys.path
    import vibeir
except ImportError:  # pragma: no cover - package-style import fallback
    from ... import vibeir  # type: ignore[no-redef]


INDENT = "    "


# Python/Rust/C# spelling -> C++ spelling for logical operators.
_OP_MAP = {
    "and": "&&",
    "or": "||",
    "not": "!",
    "is": "==",
    "is not": "!=",
    "eq": "==",
    "neq": "!=",
    "mod": "%",
    "xor": "^",
}

# Aliases used by ``new`` (which carries a bare type name, not a VType).
_NEW_ALIASES = {
    "void": "void",
    "bool": "bool",
    "int": "int",
    "float": "double",
    "str": "std::string",
    "list": "std::vector",
    "dict": "std::map",
    "any": "auto",
}


@dataclass
class EmitContext:
    """Small, immutable context threaded through expression emission.

    ``receiver`` is the implicit ``self``/``cls`` name of the enclosing method
    (empty at module level).  The remaining fields let the structured
    expression handlers make readable, type-aware choices without leaking any
    Python syntax into the generated C++.
    """

    receiver: str = ""
    function: Any = None                       # current vibeir.Function, if any
    class_name: str = ""                       # enclosing TypeDecl, if any
    level: int = 0                             # current indentation level
    types: Dict[str, str] = field(default_factory=dict)          # name -> C++ type
    member_types: Dict[str, str] = field(default_factory=dict)   # field -> C++ type
    functions: Dict[str, List[Any]] = field(default_factory=dict)  # name -> params
    renames: Dict[str, str] = field(default_factory=dict)        # ident renaming
    class_names: Set[str] = field(default_factory=set)           # known C++ classes
    # Classes that actually expose a generated ``to_string()`` (Python __str__).
    # Used so printing/f-string interpolation never calls a missing member.
    stringify_classes: Set[str] = field(default_factory=set)
    expected_type: str = ""                    # hint for container literals
    # Phase 2 duck typing: param name -> constrained template parameter name.
    duck_params: Dict[str, str] = field(default_factory=dict)
    # Names of TypeDecl(kind="protocol") declarations in this module.
    protocol_names: Set[str] = field(default_factory=set)
    # Explicit return types collected from declared methods/functions.  These
    # let the unannotated-return inference resolve a duck-method call (whose
    # inferred Member carries no return_type) to a concrete C++ spelling.
    # Both maps are name -> already-mapped C++ type.
    method_returns: Dict[str, str] = field(default_factory=dict)
    function_returns: Dict[str, str] = field(default_factory=dict)
    # Class name -> {member name: C++ type}, collected from every TypeDecl in
    # the module.  Lets expression typing resolve ``loop_var.field`` (e.g. the
    # ``item.count`` inside a comprehension) without inventing a type for the
    # loop variable's class.
    class_members: Dict[str, Dict[str, str]] = field(default_factory=dict)


def with_ctx(ctx: Optional[EmitContext], **changes: Any) -> EmitContext:
    """Return a copy of *ctx* with the given fields replaced.

    Passing ``None`` yields a fresh default context, which keeps every public
    helper usable on its own (and keeps the old single-argument call sites
    working unchanged).
    """
    base = ctx if isinstance(ctx, EmitContext) else EmitContext()
    return dataclasses.replace(base, **changes)


def _op(op: str) -> str:
    return _OP_MAP.get((op or "").strip(), op or "")


def _escape_string(text: str) -> str:
    """Escape a Python string into a C++ string-literal body."""
    return (
        str(text)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def _quote(text: str) -> str:
    """Render a string as a C++ double-quoted literal."""
    return '"%s"' % _escape_string(text)


def _format_comment(comment: vibeir.Comment) -> str:
    """Render a single comment with the right C++ marker."""
    text = comment.text or ""
    style = (comment.style or "line").lower()

    match style:
        case "block":
            if "\n" in text:
                body = "\n".join(" * " + line for line in text.split("\n"))
                return "/*\n" + body + "\n */"
            return "/* " + text + " */"
        case "doc":
            # A docstring can span lines; every line needs its own marker.
            return "\n".join("/// " + line for line in text.split("\n"))
        case _:
            # "line" and anything else
            return "\n".join("// " + line for line in text.split("\n"))


def _inline_comment(comment: vibeir.Comment) -> str:
    """Render a comment that sits at the end of a line of code."""
    style = (comment.style or "line").lower()
    text = comment.text or ""
    match style:
        case "block":
            return " /* " + text + " */"
        case "doc":
            return " ///< " + text
        case _:
            return " // " + text


def _comment_group(
    comments: List[vibeir.Comment], placement: str
) -> List[vibeir.Comment]:
    return [c for c in (comments or []) if (c.placement or "before") == placement]


def _standalone_comments(
    comments: List[vibeir.Comment], placement: str, level: int
) -> List[str]:
    return [
        INDENT * level + _format_comment(c)
        for c in _comment_group(comments, placement)
    ]


# ---------------------------------------------------------------------------
# Type mapping
# ---------------------------------------------------------------------------

def _split_top_level(text: str) -> List[str]:
    """Split a generic argument list on commas that are not nested."""
    parts: List[str] = []
    depth = 0
    current = ""
    for ch in text:
        if ch == "[" or ch == "<":
            depth += 1
        elif ch == "]" or ch == ">":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(current.strip())
            current = ""
        else:
            current += ch
    if current.strip():
        parts.append(current.strip())
    return parts


def _strip_quotes(text: Any) -> str:
    """Remove Python forward-reference quotes from a type spelling."""
    value = str(text or "").strip()
    while len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1].strip()
    return value


def _map_type(vtype: Optional[vibeir.VType], default: str = "auto") -> str:
    """Map a canonical VType to its C++ spelling."""
    if vtype is None:
        return default

    # Structural / unconstrained types are language-level features in C++20:
    # duck parameters become constrained template parameters and dynamic
    # values become std::any.  Neither is a nominal C++ type name.
    if getattr(vtype, "kind", "nominal") == "dynamic":
        return "std::any"
    if getattr(vtype, "kind", "nominal") == "duck":
        return "auto"

    name = _strip_quotes(vtype.name or vtype.original or "")

    # Python-style subscripts (``list[Task]``, ``dict[str, int]``) are left
    # verbatim by ``vibeir.parse_type``.  Normalise them here so they never
    # leak Python spelling into generated C++.
    if "[" in name and name.endswith("]"):
        head, inner = name.split("[", 1)
        inner = inner[:-1]
        args = _split_top_level(inner)
        mapped = [_map_type(vibeir.VType(a, a), default) for a in args]
        base = head.strip().lower().replace("typing.", "")
        if base in ("list", "sequence", "iterable", "array", "set", "frozenset", "tuple"):
            return "std::vector<%s>" % (mapped[0] if mapped else "std::string")
        if base in ("dict", "mapping"):
            key = mapped[0] if mapped else "std::string"
            val = mapped[1] if len(mapped) > 1 else "std::string"
            return "std::map<%s, %s>" % (key, val)
        if base == "optional":
            return "std::optional<%s>" % (mapped[0] if mapped else default)
        name = head.strip()

    canonical = name.lower().replace("typing.", "")

    # ``Optional[T]`` may also arrive as a VType with ``args`` instead of a
    # bracketed spelling.  Both forms map to the standard C++ wrapper.
    if canonical in ("optional", "maybe") or canonical.endswith(".optional"):
        inner = vtype.args[0] if vtype.args else vibeir.VType("any")
        if _strip_quotes(inner.name or "").lower() in ("none", "void", "nonetype"):
            inner = vibeir.VType("any")
        return "std::optional<%s>" % _map_type(inner, default="std::string")

    if canonical == "void":
        return "void"
    if canonical == "bool":
        return "bool"
    if canonical == "int":
        return "int"
    if canonical == "float":
        return "double"
    if canonical == "str":
        return "std::string"
    if canonical == "list":
        inner = vtype.args[0] if vtype.args else vibeir.VType("any")
        return "std::vector<%s>" % _map_type(inner, default="std::string")
    if canonical == "dict":
        key = vtype.args[0] if len(vtype.args) > 0 else vibeir.VType("any")
        val = vtype.args[1] if len(vtype.args) > 1 else vibeir.VType("any")
        return "std::map<%s, %s>" % (_map_type(key, default="std::string"),
                                     _map_type(val, default="std::string"))
    if canonical == "any":
        return "auto"

    # Custom / unrecognised type: preserve the name exactly as given.
    return name or default


def _collect_vtypes(obj, found: List[vibeir.VType]) -> None:
    """Walk a VibeIR tree and collect every VType it contains."""
    _collect_objs(obj, vibeir.VType, found)


def _collect_objs(obj: Any, cls: type, found: List[Any]) -> None:
    """Walk a VibeIR tree and collect every instance of *cls*.

    Used for include detection; works for dataclasses, dicts, lists and tuples
    so that structured ``Expr.data`` payloads are inspected as well.
    """
    if isinstance(obj, cls):
        found.append(obj)
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        for f in dataclasses.fields(obj):
            _collect_objs(getattr(obj, f.name, None), cls, found)
    elif isinstance(obj, dict):
        for value in obj.values():
            _collect_objs(value, cls, found)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            _collect_objs(item, cls, found)


def _include_line(path: str) -> str:
    path = (path or "").strip()
    if path.startswith("<") or path.startswith('"'):
        return "#include " + path
    return "#include <%s>" % path
