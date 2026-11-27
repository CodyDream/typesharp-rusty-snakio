"""Expression emitters for the C++ backend.

Expressions are dispatched through :data:`EXPR_HANDLERS`, a dict keyed by
``Expr.kind``.  Adding a new kind means adding one handler here; unknown kinds
are routed to :func:`_fallback` and can never raise a ``KeyError``.

Every handler takes ``(expr, ctx)`` where *ctx* is an :class:`EmitContext`
carrying the enclosing method's receiver, types and indentation.  The second
argument always has a default so older single-argument call sites keep working.
"""
from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional

from . import (
    EmitContext,
    INDENT,
    vibeir,
    _NEW_ALIASES,
    _map_type,
    _op,
    _quote,
    _split_top_level,
    _strip_quotes,
    with_ctx,
)
from .duck import (
    _duck_template_param,
    _ensure_vtype,
    _m_get,
    _members_from_type,
    _protocol_name,
    _requires_expr_inline,
)


# ---------------------------------------------------------------------------
# Generic IR walking (used for include detection and print recognition)
# ---------------------------------------------------------------------------

def _iter_exprs(obj) -> Iterator[vibeir.Expr]:
    """Yield every :class:`Expr` nested inside *obj* (including ``data``)."""
    if isinstance(obj, vibeir.Expr):
        yield obj
        for child in (obj.left, obj.right, obj.target, obj.cond):
            if child is not None:
                yield from _iter_exprs(child)
        for arg in obj.args or []:
            yield from _iter_exprs(arg)
        for value in (obj.data or {}).values():
            yield from _iter_exprs(value)
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from _iter_exprs(value)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            yield from _iter_exprs(item)


# ---------------------------------------------------------------------------
# Recognising print() calls
# ---------------------------------------------------------------------------

def _is_print(expr: Optional[vibeir.Expr]) -> bool:
    return bool(
        expr
        and expr.kind == "call"
        and expr.target is not None
        and expr.target.kind == "ident"
        and expr.target.value == "print"
    )


def _stringify_classes(ctx: Optional[EmitContext]) -> set:
    """Class names known to expose a generated ``to_string()`` member."""
    if ctx is None:
        return set()
    known = getattr(ctx, "stringify_classes", None)
    if known:
        return set(known)
    # Older/standalone contexts may only carry the full class-name table.
    # Fall back to it so direct helper calls keep their previous behaviour.
    return set(getattr(ctx, "class_names", None) or ())


def _print_arg(expr: vibeir.Expr, ctx: Optional[EmitContext] = None) -> str:
    """Render one print() argument so it streams in a Python-like form.

    Integers, strings and containers stream natively (``std::vector`` gets a
    Python-style ``[a, b]`` operator<< injected at file top by
    :mod:`backends.cpp_impl.emit`).  Class instances with a Python ``__str__``
    expose a ``to_string()`` member, which is used here just like in f-strings.
    """
    text = _emit_expr(expr, ctx)
    cpp_type = _expr_cpp_type(expr, ctx)
    if cpp_type and cpp_type in _stringify_classes(ctx):
        text = "%s.to_string()" % text
    # A conditional's ``?:`` binds more loosely than ``<<``; without grouping
    # the whole expression, ``cout << cond ? a : b << endl`` is parsed as
    # ``(cout << cond) ? a : (b << endl)`` and fails to compile.
    if expr.kind == "conditional":
        text = "(%s)" % text
    return text


def _print_expr(expr: vibeir.Expr, ctx: Optional[EmitContext] = None) -> str:
    """Render ``call(ident('print'), args)`` as a cout insertion chain."""
    parts = ["std::cout"]
    for arg in expr.args or []:
        parts.append(_print_arg(arg, ctx))
    parts.append("std::endl")
    return " << ".join(parts)


# ---------------------------------------------------------------------------
# Small context / type helpers
# ---------------------------------------------------------------------------

def _is_receiver(expr: Optional[vibeir.Expr], ctx: Optional[EmitContext]) -> bool:
    """True when *expr* is the implicit receiver (``self``/``cls``) identifier."""
    return bool(
        ctx
        and ctx.receiver
        and expr is not None
        and expr.kind == "ident"
        and str(expr.value) == ctx.receiver
    )


def _renamed(name, ctx: Optional[EmitContext]) -> str:
    text = str(name or "")
    if not ctx:
        return text
    return (ctx.renames or {}).get(text, text)


def _elem_type(text: str) -> str:
    """Return ``T`` for a ``std::vector<T>`` spelling (empty when not one)."""
    value = (text or "").strip()
    prefix = "std::vector<"
    if value.startswith(prefix) and value.endswith(">"):
        return value[len(prefix):-1].strip()
    return ""


def _map_kv_types(text: str):
    """Return ``(key, value)`` for a ``std::map<K, V>`` spelling.

    Both entries are empty when *text* is not a std::map.  ``_split_top_level``
    keeps nested spellings such as ``std::map<std::string, std::vector<int>>``
    intact.
    """
    value = (text or "").strip()
    prefix = "std::map<"
    if not (value.startswith(prefix) and value.endswith(">")):
        return "", ""
    args = _split_top_level(value[len(prefix):-1])
    if not args:
        return "", ""
    return args[0], (args[1] if len(args) > 1 else "")


def _dict_types(expr: vibeir.Expr, ctx: Optional[EmitContext] = None):
    """Pick C++ key/value types for a Python dict literal.

    The types come from the literal's entries first, falling back to an
    ``expected_type`` hint (e.g. an annotated variable) and finally to
    ``std::string`` for both, which keeps bare/empty dicts valid C++.
    """
    key_type = ""
    val_type = ""
    for entry in expr.args or []:
        if (isinstance(entry, vibeir.Expr) and entry.kind == "binary"
                and str(entry.op or "").strip() == ":"):
            if not key_type:
                key_type = _expr_cpp_type(entry.left, ctx)
            if not val_type:
                val_type = _expr_cpp_type(entry.right, ctx)
        if key_type and val_type:
            break
    expected = ctx.expected_type if isinstance(ctx, EmitContext) else ""
    expected_key, expected_val = _map_kv_types(expected)
    return (key_type or expected_key or "std::string",
            val_type or expected_val or "std::string")


def _literal_cpp_type(value) -> str:
    # bool must be checked before int (bool is a subclass of int in Python).
    match value:
        case bool():
            return "bool"
        case str():
            return "std::string"
        case int():
            return "int"
        case float():
            return "double"
        case _:
            return ""


def _factory_label(expr: vibeir.Expr, ctx: Optional[EmitContext] = None) -> str:
    """Container named by ``field(default_factory=...)`` in any IR spelling."""
    data = expr.data or {}
    kwargs = data.get("kwargs") if isinstance(data, dict) else None
    candidates: List[Any] = []
    if isinstance(kwargs, dict):
        for key in ("default_factory", "factory"):
            if kwargs.get(key) is not None:
                candidates.append(kwargs[key])
    candidates.extend(expr.args or [])
    for raw in candidates:
        label = ""
        if isinstance(raw, str):
            label = raw
        elif isinstance(raw, vibeir.Expr):
            if raw.kind in ("ident", "builtin") or (
                    raw.kind == "literal" and isinstance(raw.value, str)):
                label = str(raw.value or "")
            elif raw.kind == "call" and raw.target is not None:
                label = str(raw.target.value or "")
        label = _strip_quotes(label).strip().lower().rsplit(".", 1)[-1]
        if label:
            return label
    return ""


def _default_factory_expr(expr: vibeir.Expr,
                          ctx: Optional[EmitContext] = None) -> str:
    """Render a factory-built field default as a native C++ value."""
    label = _factory_label(expr, ctx)
    expected = ctx.expected_type if isinstance(ctx, EmitContext) else ""
    if label in ("list", "vec", "vector", "tuple", "array"):
        if expected.startswith("std::vector<"):
            return "%s{}" % expected
        return "std::vector<std::string>{}"
    if label in ("set", "frozenset", "hashset"):
        if expected.startswith("std::set<"):
            return "%s{}" % expected
        return "std::set<std::string>{}"
    if label in ("dict", "map", "hashmap"):
        if expected.startswith("std::map<"):
            return "%s{}" % expected
        return "std::map<std::string, std::string>{}"
    if label in ("str", "string"):
        return "std::string{}"
    if label == "int":
        return "0"
    if label == "float":
        return "0.0"
    if label == "bool":
        return "false"
    if expected and expected != "auto":
        return "%s{}" % expected
    return "std::vector<std::string>{}"


def _expr_cpp_type(expr: Optional[vibeir.Expr],
                   ctx: Optional[EmitContext] = None) -> str:
    """Best-effort C++ type of an expression, used to choose stringification."""
    if not isinstance(expr, vibeir.Expr):
        return ""
    kind = expr.kind
    if kind == "literal":
        return _literal_cpp_type(expr.value)
    if kind == "ident":
        name = _renamed(expr.value, ctx)
        return (ctx.types or {}).get(name, "") if ctx else ""
    if kind == "field":
        if _is_receiver(expr.target, ctx):
            return (ctx.member_types or {}).get(str(expr.value), "") if ctx else ""
        # ``f.speed`` on a duck-typed parameter: the required Member carries
        # the attribute's type, which keeps stringification and container
        # choices correct without inventing a nominal type for the duck.
        if ctx is not None and ctx.function is not None and expr.target is not None:
            owner = str(expr.target.value or "")
            for param in (getattr(ctx.function, "params", None) or []):
                if str(getattr(param, "name", "")) != owner:
                    continue
                vtype = getattr(param, "vtype", None)
                if getattr(vtype, "kind", "nominal") != "duck":
                    continue
                for member in (getattr(vtype, "members", None) or []):
                    if str(_m_get(member, "name", "")) != str(expr.value):
                        continue
                    if _m_get(member, "is_method", False):
                        rt = _ensure_vtype(_m_get(member, "return_type", None))
                        return _map_type(rt, default="") if rt is not None else ""
                    at = _ensure_vtype(_m_get(member, "vtype", None))
                    return _map_type(at, default="") if at is not None else ""
        # A loop variable (or any local) whose C++ type is a generated class:
        # resolve ``item.count`` against that class's inferred member types.
        # This is what lets comprehensions over ``std::vector<Book>`` build a
        # ``std::vector<int>`` when the element expression is ``item.count``.
        if (ctx is not None and expr.target is not None
                and expr.target.kind == "ident"):
            owner = (ctx.types or {}).get(str(expr.target.value), "")
            members = (ctx.class_members or {}).get(owner) or {}
            mapped = members.get(str(expr.value), "")
            if mapped:
                return mapped
        return ""
    if kind == "fstring":
        return "std::string"
    if kind == "builtin":
        name = str(expr.value or "")
        if name in ("default_factory", "field"):
            factory = _factory_label(expr, ctx)
            expected = ctx.expected_type if ctx else ""
            if factory in ("list", "vec", "vector", "tuple", "array"):
                if expected.startswith("std::vector<"):
                    return expected
                return "std::vector<std::string>"
            if factory in ("set", "frozenset", "hashset"):
                if expected.startswith("std::set<"):
                    return expected
                return "std::set<std::string>"
            if factory in ("dict", "map", "hashmap"):
                if expected.startswith("std::map<"):
                    return expected
                return "std::map<std::string, std::string>"
            if factory in ("str", "string"):
                return "std::string"
            return expected if expected and expected != "auto" else ""
        if name in ("str", "repr", "ascii", "format"):
            return "std::string"
        if name in ("len", "int", "bool"):
            return "int"
        if name == "float":
            return "double"
        if name == "sum":
            return "int"
        if name in ("min", "max") and (expr.args or []):
            # min(a, b) / min_element both produce the element type, which is
            # needed to wrap the result in std::to_string inside f-strings.
            for arg in expr.args:
                mapped = _expr_cpp_type(arg, ctx)
                if mapped and mapped != "auto":
                    return mapped
            return ""
        if name == "sorted" and (expr.args or []):
            return _expr_cpp_type(expr.args[0], ctx)
    if kind == "index":
        owner = _expr_cpp_type(expr.target, ctx)
        elem = _elem_type(owner)
        if elem:
            return elem
        _key, mapped = _map_kv_types(owner)
        if mapped:
            return mapped
        if owner == "std::string":
            return "char"
        return ""
    if kind == "conditional":
        return _expr_cpp_type(expr.data.get("then"), ctx)
    if kind == "comprehension":
        if expr.data.get("generator"):
            return "int"
        return "std::vector<%s>" % _comprehension_elem_type(expr, ctx)
    if kind == "new":
        value = str(expr.value or "")
        if value == "list":
            return "std::vector<%s>" % _vector_elem_type(ctx, expr, expr.args or [])
        if value == "dict":
            key, val = _dict_types(expr, ctx)
            return "std::map<%s, %s>" % (key, val)
        return _NEW_ALIASES.get(value.lower(), value)
    if kind == "binary":
        if expr.op == ":":
            return ""  # dict entry, not a typed expression
        return _expr_cpp_type(expr.left, ctx)
    return ""


def _expr_is_string(expr: Optional[vibeir.Expr], ctx: Optional[EmitContext]) -> bool:
    return _expr_cpp_type(expr, ctx) == "std::string"


def _expr_is_numeric(expr: Optional[vibeir.Expr], ctx: Optional[EmitContext]) -> bool:
    return _expr_cpp_type(expr, ctx) in (
        "int", "double", "float", "bool", "long", "short", "unsigned int",
    )


def _stringify_expr(expr: Optional[vibeir.Expr],
                    ctx: Optional[EmitContext] = None) -> str:
    """Render one f-string piece as a C++ string-concatenable fragment."""
    if expr is None:
        return 'std::string("")'
    if expr.kind == "literal" and isinstance(expr.value, str):
        return _quote(expr.value)
    kind_type = _expr_cpp_type(expr, ctx)
    text = _emit_expr(expr, ctx)
    if kind_type == "std::string":
        return "std::string(%s)" % text
    if _expr_is_numeric(expr, ctx):
        return "std::to_string(%s)" % text
    if kind_type and kind_type in _stringify_classes(ctx):
        return "%s.to_string()" % text
    return text


def _vector_elem_type(ctx: Optional[EmitContext], expr: vibeir.Expr,
                      args: List[vibeir.Expr]) -> str:
    """Pick an element type for a ``new list`` / list comprehension."""
    expected = ctx.expected_type if ctx else ""
    elem = _elem_type(expected)
    if elem:
        return elem
    for arg in args or []:
        item = _expr_cpp_type(arg, ctx)
        if item and item != "auto":
            return item
    return "std::string"


def _comprehension_elem_type(expr: vibeir.Expr,
                             ctx: Optional[EmitContext] = None) -> str:
    """Element type used for a list comprehension's ``std::vector<T>``.

    Prefer the type of the produced element (``elt``) over the type of the
    source container: ``[item.count for item in catalogue]`` must build a
    ``std::vector<int>``, not a ``std::vector<Book>``.  The comprehension's
    loop variable is temporarily typed from the source container so that
    member accesses such as ``item.count`` resolve against the generated
    class's inferred member types.
    """
    data = expr.data or {}
    fn = ctx.function if ctx else None
    if fn is not None and fn.return_type is not None:
        elem = _elem_type(_map_type(fn.return_type))
        if elem:
            return elem

    iter_elem = _elem_type(_expr_cpp_type(data.get("iter"), ctx))
    elt = data.get("elt")
    if isinstance(ctx, EmitContext) and elt is not None:
        child_types = dict(ctx.types or {})
        var = str(data.get("var") or "")
        if var and iter_elem:
            child_types[var] = iter_elem
        child = with_ctx(ctx, types=child_types)
        elt_type = _expr_cpp_type(elt, child)
        if elt_type and elt_type != "auto":
            return elt_type
    if iter_elem:
        return iter_elem
    elem = _expr_cpp_type(elt, ctx)
    return elem or "auto"


# ---------------------------------------------------------------------------
# Per-kind handlers.  Each takes an Expr and returns the emitted source text.
# ---------------------------------------------------------------------------

def _emit_literal(expr: vibeir.Expr, ctx=None) -> str:
    value = expr.value
    match value:
        case bool():
            return "true" if value else "false"
        case None:
            expected = ctx.expected_type if isinstance(ctx, EmitContext) else ""
            if expected.startswith("std::optional<"):
                return "std::nullopt"
            return "nullptr"
        case str():
            return _quote(value)
        case float():
            return repr(value)
        case int():
            return str(value)
        case _:
            return str(value)


def _emit_ident(expr: vibeir.Expr, ctx=None) -> str:
    name = str(expr.value or "")
    if _is_receiver(expr, ctx):
        return "this"
    return _renamed(name, ctx)


def _emit_binary(expr: vibeir.Expr, ctx=None) -> str:
    op = str(expr.op or "").strip()
    left = _emit_expr(expr.left, ctx)
    right = _emit_expr(expr.right, ctx)
    if op in ("in", "not in"):
        # Python membership -> an explicit C++ search.  ``std::map`` has no
        # operator/algorithm overload for ``in``, so use find(); vectors and
        # strings use std::find().  ``not in`` simply negates the test.
        container_type = _expr_cpp_type(expr.right, ctx)
        if container_type.startswith("std::map<"):
            found = "(%s).find(%s) != (%s).end()" % (right, left, right)
        else:
            found = ("std::find((%s).begin(), (%s).end(), %s) != (%s).end()"
                     % (right, right, left, right))
        return "!(%s)" % found if op == "not in" else found
    return "%s %s %s" % (left, _op(op), right)


def _emit_unary(expr: vibeir.Expr, ctx=None) -> str:
    op = _op(expr.op)
    right = _emit_expr(expr.right, ctx)
    # Python's ``not container`` means "is empty" in C++.
    if op == "!" and _expr_cpp_type(expr.right, ctx).startswith((
            "std::vector<", "std::map<", "std::string")):
        return "(%s).empty()" % right
    # Prefix operators cover the supported subset (!, -, +, ~, ++, --).
    return op + right


def _call_arg_text(expr: vibeir.Expr, ctx=None) -> str:
    """Render call arguments, mapping keyword values positionally.

    C++ has no named arguments.  When the callee's parameters are known (from
    a function/constructor collected into ``ctx.functions``), keyword values
    are placed at the matching parameter position.  Anything left over is
    emitted positionally with a short block-comment recording the names.  A
    Python ``name=`` spelling is never emitted.
    """
    positional = list(expr.args or [])
    kwargs = dict(expr.data.get("kwargs") or {})
    stars = list(expr.data.get("star_kwargs") or [])
    ordered = list(positional)

    params = []
    target = expr.target
    if target is not None:
        if target.kind == "ident":
            params = list((ctx.functions or {}).get(str(target.value), []) if ctx else [])
        elif target.kind == "field":
            params = list((ctx.functions or {}).get(str(target.value), []) if ctx else [])
    if params:
        names = [str(p.name).lstrip("*") for p in params
                 if str(p.name) not in ("self", "cls")]
        for name in names:
            if name in kwargs and len(ordered) < len(names):
                ordered.append(kwargs.pop(name))

    ordered.extend(kwargs.values())
    parts = [_emit_expr(arg, ctx) for arg in ordered]
    parts.extend(_emit_expr(star, ctx) for star in stars)

    notes = []
    if kwargs:
        notes.append("kwargs: " + ", ".join(str(k) for k in kwargs))
    if stars:
        notes.append("star_kwargs")
    if notes:
        parts.append("/* " + "; ".join(notes) + " */")
    return ", ".join(parts)


def _emit_call(expr: vibeir.Expr, ctx=None) -> str:
    if _is_print(expr):
        return _print_expr(expr, ctx)
    # Defensive: older frontends keep ``dataclasses.field(...)`` as a call.
    # It declares a field default and has no C++ counterpart of that name.
    if (expr.target is not None and expr.target.kind in ("ident", "field")
            and str(expr.target.value or "").rsplit(".", 1)[-1] == "field"):
        factory = vibeir.Expr(
            "builtin", value="default_factory",
            args=list(expr.args or []), data=dict(expr.data or {}),
        )
        if _factory_label(factory, ctx) in (
                "list", "vec", "vector", "dict", "map", "hashmap", "set",
                "frozenset", "hashset", "tuple", "array", "str", "string",
                "int", "float", "bool"):
            return _default_factory_expr(factory, ctx)
    target = _emit_expr(expr.target, ctx)
    return "%s(%s)" % (target, _call_arg_text(expr, ctx))


def _emit_field(expr: vibeir.Expr, ctx=None) -> str:
    name = str(expr.value or "")
    if _is_receiver(expr.target, ctx):
        return "this->%s" % name
    return "%s.%s" % (_emit_expr(expr.target, ctx), name)


def _emit_index(expr: vibeir.Expr, ctx=None) -> str:
    idx = _emit_expr(expr.args[0], ctx) if expr.args else ""
    return "%s[%s]" % (_emit_expr(expr.target, ctx), idx)


def _emit_new(expr: vibeir.Expr, ctx=None) -> str:
    type_name = str(expr.value or "")
    args = expr.args or []
    rendered_args = ", ".join(_emit_expr(a, ctx) for a in args)
    if type_name == "list":
        elem = _vector_elem_type(ctx, expr, args)
        if not args:
            return "std::vector<%s>{}" % elem
        return "std::vector<%s>{%s}" % (elem, rendered_args)
    if type_name == "dict":
        # A Python dict literal is a sequence of ``key: value`` entries (the
        # frontend models each one as binary(':')).  std::map has no Python
        # constructor, so build it from an initializer_list of pairs instead.
        # Empty dicts become ``std::map<K, V>{}``; types come from the literal
        # itself, an annotated-variable hint, or a std::string fallback.
        key_type, val_type = _dict_types(expr, ctx)
        entries = []
        for entry in args:
            if (isinstance(entry, vibeir.Expr) and entry.kind == "binary"
                    and str(entry.op or "").strip() == ":"):
                entries.append("{%s, %s}" % (_emit_expr(entry.left, ctx),
                                             _emit_expr(entry.right, ctx)))
            else:
                entries.append(_emit_expr(entry, ctx))
        return "std::map<%s, %s>{%s}" % (
            key_type, val_type, ", ".join(entries))
    type_name = _NEW_ALIASES.get(type_name.lower(), type_name)
    return "%s(%s)" % (type_name, rendered_args)


def _emit_cast(expr: vibeir.Expr, ctx=None) -> str:
    target = _map_type(expr.vtype)
    return "static_cast<%s>(%s)" % (target, _emit_expr(expr.right, ctx))


def _emit_raw(expr: vibeir.Expr, ctx=None) -> str:
    return expr.raw or ""


# ---------------------------------------------------------------------------
# Structured high-level expressions (Phase 1 contract)
# ---------------------------------------------------------------------------

def _emit_fstring(expr: vibeir.Expr, ctx=None) -> str:
    """Render an f-string as readable ``std::string`` concatenation."""
    pieces: List[str] = []
    for part in expr.data.get("parts") or []:
        try:
            marker, value = part[0], part[1]
        except (TypeError, IndexError, KeyError):
            continue
        if marker == "text":
            pieces.append("std::string(%s)" % _quote(str(value)))
        else:
            pieces.append(_stringify_expr(value, ctx))
    if not pieces:
        return 'std::string("")'
    return " + ".join(pieces)


def _emit_conditional(expr: vibeir.Expr, ctx=None) -> str:
    then = _emit_expr(expr.data.get("then"), ctx)
    other = _emit_expr(expr.data.get("else"), ctx)
    return "(%s) ? (%s) : (%s)" % (_emit_expr(expr.cond, ctx), then, other)


def _emit_lambda(expr: vibeir.Expr, ctx=None) -> str:
    params = [str(p).lstrip("*") for p in (expr.data.get("params") or [])]
    body = _emit_expr(expr.data.get("body"), ctx)
    args = ", ".join("auto %s" % name for name in params)
    return "[](%s) { return %s; }" % (args, body)


def _emit_comprehension(expr: vibeir.Expr, ctx=None) -> str:
    """Emit an immediately-invoked lambda with a readable for loop.

    A list comprehension builds a ``std::vector<T>``; a generator expression
    (as passed to ``sum``) accumulates into an ``int`` instead.
    """
    data = expr.data or {}
    var = _renamed(data.get("var") or "__item", ctx)
    source = _emit_expr(data.get("iter"), ctx)
    element = _emit_expr(data.get("elt"), ctx)
    condition = data.get("filter")
    base = ctx.level if ctx else 0
    i1 = INDENT * (base + 1)
    i2 = INDENT * (base + 2)
    i3 = INDENT * (base + 3)

    lines = ["([](auto&& __range) {"]
    if data.get("generator"):
        lines.append("%sint __total = 0;" % i1)
        lines.append("%sfor (auto&& %s : __range) {" % (i1, var))
        if condition is not None:
            lines.append("%sif (%s) {" % (i2, _emit_expr(condition, ctx)))
            lines.append("%s__total += %s;" % (i3, element))
            lines.append("%s}" % i2)
        else:
            lines.append("%s__total += %s;" % (i2, element))
        lines.append("%s}" % i1)
        lines.append("%sreturn __total;" % i1)
    else:
        elem_type = _comprehension_elem_type(expr, ctx)
        if elem_type == "auto":
            elem_type = "std::string"
        lines.append("%sstd::vector<%s> __result;" % (i1, elem_type))
        lines.append("%sfor (auto&& %s : __range) {" % (i1, var))
        if condition is not None:
            lines.append("%sif (%s) {" % (i2, _emit_expr(condition, ctx)))
            lines.append("%s__result.push_back(%s);" % (i3, element))
            lines.append("%s}" % i2)
        else:
            lines.append("%s__result.push_back(%s);" % (i2, element))
        lines.append("%s}" % i1)
        lines.append("%sreturn __result;" % i1)
    lines.append("%s})(%s)" % (INDENT * base, source))
    return "\n".join(lines)


def _emit_sum(expr: vibeir.Expr, ctx=None) -> str:
    args = expr.args or []
    if len(args) == 1 and args[0].kind == "comprehension":
        return _emit_comprehension(args[0], ctx)
    if not args:
        return "0"
    source = _emit_expr(args[0], ctx)
    return "std::accumulate((%s).begin(), (%s).end(), 0)" % (source, source)


def _emit_sorted(expr: vibeir.Expr, ctx=None) -> str:
    """Copy the container and sort it, using the ``key`` lambda if present."""
    args = expr.args or []
    if not args:
        return "std::vector<int>{}"
    source_expr = args[0]
    source = _emit_expr(source_expr, ctx)
    kwargs = expr.data.get("kwargs") or {}
    key = kwargs.get("key")
    vec_type = _expr_cpp_type(source_expr, ctx) or "std::vector<std::string>"
    elem_type = _elem_type(vec_type) or "std::string"

    comparator = ""
    if key is not None and key.kind == "lambda":
        params = [str(p).lstrip("*") for p in (key.data.get("params") or [])]
        param = params[0] if params else "__x"
        body = key.data.get("body")
        left_ctx = with_ctx(ctx, renames={param: "__a"})
        right_ctx = with_ctx(ctx, renames={param: "__b"})
        left = _emit_expr(body, left_ctx)
        right = _emit_expr(body, right_ctx)
        comparator = (
            "[](const %s& __a, const %s& __b) { return %s < %s; }"
            % (elem_type, elem_type, left, right)
        )

    base = ctx.level if ctx else 0
    i1 = INDENT * (base + 1)
    lines = ["([](%s __source) {" % vec_type]
    lines.append("%s%s result = __source;" % (i1, vec_type))
    if comparator:
        lines.append("%sstd::sort(result.begin(), result.end(), %s);" % (i1, comparator))
    else:
        lines.append("%sstd::sort(result.begin(), result.end());" % (i1))
    lines.append("%sreturn result;" % i1)
    lines.append("%s})(%s)" % (INDENT * base, source))
    return "\n".join(lines)


def _emit_minmax(expr: vibeir.Expr, ctx=None) -> str:
    """Map Python ``min``/``max`` to ``std::min``/``std::max``.

    Two (or more) positional values become a std::min/std::max call.  A single
    iterable is handled with the matching ``*_element`` algorithm so that
    ``min(values)`` stays readable and needs no extra helper injection.
    """
    fn = "std::min" if str(expr.value or "") == "min" else "std::max"
    args = expr.args or []
    if not args:
        return "0"
    if len(args) == 1:
        source = _emit_expr(args[0], ctx)
        container = _expr_cpp_type(args[0], ctx)
        if (container.startswith("std::vector<")
                or container.startswith("std::map<")
                or container == "std::string"):
            # Bind the iterable once: emitting ``source`` into both begin()
            # and end() would create two distinct temporaries for a literal
            # such as ``min([7, 4, 6])`` and compare iterators from different
            # ranges (undefined behaviour / MSVC debug assertion).
            return ("([](auto&& __range) { return *%s_element("
                    "__range.begin(), __range.end()); })(%s)" % (fn, source))
        return source
    rendered = ", ".join(_emit_expr(arg, ctx) for arg in args)
    if len(args) == 2:
        return "%s(%s)" % (fn, rendered)
    return "%s({%s})" % (fn, rendered)


def _emit_dict_get(target_expr: Optional[vibeir.Expr], args, ctx=None) -> str:
    """Render ``mapping.get(key[, default])`` without a Python dict at runtime."""
    text = _emit_expr(target_expr, ctx)
    if not args:
        return text
    key = _emit_expr(args[0], ctx)
    _key_type, val_type = _map_kv_types(_expr_cpp_type(target_expr, ctx))
    if len(args) > 1:
        default = _emit_expr(args[1], ctx)
    else:
        default = "%s{}" % (val_type or "std::string")
    return ("((%s).find(%s) != (%s).end() ? (%s).at(%s) : (%s))"
            % (text, key, text, text, key, default))


def _emit_builtin(expr: vibeir.Expr, ctx=None) -> str:
    """Map Python builtins / container methods to their C++ equivalents."""
    name = str(expr.value or "")
    args = expr.args or []
    target = expr.target

    if name in ("default_factory", "field"):
        return _default_factory_expr(expr, ctx)
    if name == "len":
        source = args[0] if args else target
        return "(%s).size()" % _emit_expr(source, ctx)
    if name == "sum":
        return _emit_sum(expr, ctx)
    if name == "sorted":
        return _emit_sorted(expr, ctx)
    if name in ("min", "max"):
        return _emit_minmax(expr, ctx)
    if name in ("str", "repr", "ascii"):
        if not args:
            return 'std::string("")'
        if name == "str":
            value = args[0]
            if _expr_is_numeric(value, ctx):
                return "std::to_string(%s)" % _emit_expr(value, ctx)
            return "std::string(%s)" % _emit_expr(value, ctx)
        return _stringify_expr(args[0], ctx)
    if name == "int":
        return "static_cast<int>(%s)" % (_emit_expr(args[0], ctx) if args else "0")
    if name == "float":
        return "static_cast<double>(%s)" % (_emit_expr(args[0], ctx) if args else "0.0")
    if name == "bool":
        return "static_cast<bool>(%s)" % (_emit_expr(args[0], ctx) if args else "false")

    rendered = _call_arg_text(expr, ctx)
    if target is not None:
        text = _emit_expr(target, ctx)
        if name == "append" and args:
            return "%s.push_back(%s)" % (text, _emit_expr(args[0], ctx))
        if name == "extend" and args:
            item = _emit_expr(args[0], ctx)
            return "%s.insert(%s.end(), (%s).begin(), (%s).end())" % (
                text, text, item, item)
        if name == "clear":
            return "%s.clear()" % text
        if name == "pop":
            return "%s.pop_back()" % text
        if name == "sort":
            return "std::sort(%s.begin(), %s.end())" % (text, text)
        if name == "reverse":
            return "std::reverse(%s.begin(), %s.end())" % (text, text)
        if name == "count" and args:
            return "std::count(%s.begin(), %s.end(), %s)" % (
                text, text, _emit_expr(args[0], ctx))
        if name == "get":
            return _emit_dict_get(target, args, ctx)
        return "%s.%s(%s)" % (text, name, rendered) if rendered else "%s.%s()" % (text, name)
    return "%s(%s)" % (name, rendered) if rendered else "%s()" % name


def _emit_typecheck(expr: vibeir.Expr, ctx=None) -> str:
    """Render a structural test as a C++20 requires/concept expression.

    Only a bare identifier bound to a duck-typed template parameter can be
    checked with ``requires(T t)``.  Every other target gets either a concept
    check over ``decltype(...)`` or an explicit "unavailable" comment; Python
    builtin spellings are never emitted.
    """
    op = str(expr.value or "").strip().lower()
    target = expr.target
    target_text = _emit_expr(target, ctx)
    data = expr.data or {}
    template_param = _duck_template_param(target, ctx)

    if op == "hasattr":
        name = str(data.get("name", "") or "")
        if template_param and name:
            return "requires(%s t) { t.%s; }" % (template_param, name)
        return "false /* duck check unavailable: hasattr(%s) */" % (name or "member")

    if op == "isinstance":
        payload = data.get("type")
        protocol = _protocol_name(payload)
        known = (getattr(ctx, "protocol_names", None) or set()) if ctx else set()
        members = _members_from_type(payload)
        if protocol and (not known or protocol in known or not members):
            return "%s<decltype(%s)>" % (protocol, target_text)
        if members:
            type_expr = template_param or "decltype(%s)" % target_text
            return _requires_expr_inline(members, type_expr)
        return "false /* duck check unavailable: isinstance(%s) */" % (
            protocol or "type")

    if op == "duck":
        members = list(data.get("members") or [])
        if not members:
            return "true /* duck check: no members required */"
        type_expr = template_param or "decltype(%s)" % target_text
        return _requires_expr_inline(members, type_expr)

    return "false /* unsupported typecheck: %s */" % op


def _fallback(expr: vibeir.Expr, ctx=None) -> str:
    """Handle an unknown expression kind without ever raising.

    Prefer the node's raw snippet, then any value it carries, and finally emit
    a comment so the construct is visible instead of silently disappearing.
    """
    snippet = expr.raw or str(expr.value or "")
    return snippet or "/* unsupported expression: %s */" % expr.kind


#: Registry of expression handlers, keyed by ``Expr.kind``.
EXPR_HANDLERS: Dict[str, object] = {
    "literal": _emit_literal,
    "ident": _emit_ident,
    "binary": _emit_binary,
    "unary": _emit_unary,
    "call": _emit_call,
    "field": _emit_field,
    "index": _emit_index,
    "new": _emit_new,
    "cast": _emit_cast,
    "raw": _emit_raw,
    "fstring": _emit_fstring,
    "conditional": _emit_conditional,
    "comprehension": _emit_comprehension,
    "lambda": _emit_lambda,
    "builtin": _emit_builtin,
    "typecheck": _emit_typecheck,
}


def _emit_expr(expr: Optional[vibeir.Expr],
               ctx: Optional[EmitContext] = None) -> str:
    """Emit one expression, dispatching through :data:`EXPR_HANDLERS`."""
    if expr is None:
        return ""
    handler = EXPR_HANDLERS.get(expr.kind, _fallback)
    return handler(expr, ctx)  # type: ignore[operator]


# ---------------------------------------------------------------------------
# Print detection (used for <iostream> injection at module level)
# ---------------------------------------------------------------------------

def _expr_has_print(expr: Optional[vibeir.Expr]) -> bool:
    return any(_is_print(node) for node in _iter_exprs(expr))


__all__ = [
    "EXPR_HANDLERS", "_emit_expr", "_expr_has_print", "_is_print",
    "_iter_exprs", "_expr_cpp_type", "_elem_type", "_is_receiver",
]
