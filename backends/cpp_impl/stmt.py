"""Statement emitters for the C++ backend.

Statements are dispatched through :data:`STMT_HANDLERS`, a dict keyed by
``Stmt.kind``.  Unknown kinds go through :func:`_fallback` instead of raising.
The ``comment`` statement is handled by :func:`_emit_stmt` before dispatch
because it bypasses the normal before/inline/after comment grouping.

Every handler takes ``(Stmt, level, ctx)``; *ctx* carries the receiver and type
information needed by the structured expression handlers.  It defaults to
``None`` so the public entry points remain backwards compatible.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from . import (
    EmitContext,
    INDENT,
    vibeir,
    _comment_group,
    _format_comment,
    _inline_comment,
    _map_type,
    _standalone_comments,
    with_ctx,
)
from .expr import _elem_type, _emit_expr, _expr_cpp_type, _expr_has_print


# ---------------------------------------------------------------------------
# Per-kind handlers.  Each takes (Stmt, level, ctx) and returns a list of lines.
# ---------------------------------------------------------------------------

def _emit_var(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    ctx = with_ctx(ctx, level=level)
    type_name = _map_type(st.vtype, default="auto")
    qualifier = "" if getattr(st, "mutable", True) else "const "
    expected = "" if type_name == "auto" else type_name
    if not expected and ctx is not None:
        # An unannotated ``values = []`` still has an inferred element type
        # from later .append() calls; pass it to container literal emitters.
        expected = (ctx.types or {}).get(st.name, "")
    child = with_ctx(ctx, expected_type=expected)
    dynamic = bool(st.vtype is not None
                   and getattr(st.vtype, "kind", "nominal") == "dynamic")
    note = " // dynamic value (std::any, unconstrained)" if dynamic else ""
    if st.expr is not None:
        return ["%s%s%s %s = %s;%s" % (pad, qualifier, type_name, st.name,
                                        _emit_expr(st.expr, child), note)]
    return ["%s%s%s %s;%s" % (pad, qualifier, type_name, st.name, note)]


def _emit_assign(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    ctx = with_ctx(ctx, level=level)
    expected = ""
    if st.target is not None and st.target.kind == "field":
        expected = (ctx.member_types or {}).get(str(st.target.value), "")
    child = with_ctx(ctx, expected_type=expected)
    return ["%s%s = %s;" % (pad, _emit_expr(st.target, ctx),
                             _emit_expr(st.expr, child))]


def _emit_expr_stmt(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    ctx = with_ctx(ctx, level=level)
    return ["%s%s;" % (pad, _emit_expr(st.expr, ctx))]


def _emit_return(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    ctx = with_ctx(ctx, level=level)
    if st.expr is not None:
        expected = ""
        fn = ctx.function
        if fn is not None and fn.return_type is not None:
            expected = _map_type(fn.return_type)
        child = with_ctx(ctx, expected_type=expected)
        return ["%sreturn %s;" % (pad, _emit_expr(st.expr, child))]
    return ["%sreturn;" % pad]


def _emit_if(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    ctx = with_ctx(ctx, level=level)
    # Structural tests are compile-time predicates; `if constexpr` makes that
    # explicit and keeps discarded branches free of unsatisfied constraints.
    keyword = "if constexpr" if (st.cond is not None
                                 and st.cond.kind == "typecheck") else "if"
    lines = ["%s%s (%s) {" % (pad, keyword, _emit_expr(st.cond, ctx))]
    lines.extend(_emit_block(st.body, level + 1, ctx))
    lines.append("%s}" % pad)
    if st.orelse:
        lines.append("%selse {" % pad)
        lines.extend(_emit_block(st.orelse, level + 1, ctx))
        lines.append("%s}" % pad)
    return lines


def _emit_for(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    ctx = with_ctx(ctx, level=level)
    # VibeIR 'for' always carries an iterable -> range-based for in C++.
    # ``auto&&`` binds to the actual element (Python's loop variable refers to
    # the object, it does not copy it) and works for both lvalue containers
    # and temporary vector literals such as ``std::vector<int>{1, 2, 3}``.
    lines = ["%sfor (auto&& %s : %s) {" % (pad, st.name, _emit_expr(st.expr, ctx))]
    element = _elem_type(_expr_cpp_type(st.expr, ctx))
    child_types = dict(ctx.types or {})
    if element:
        child_types[st.name] = element
    child = with_ctx(ctx, types=child_types)
    lines.extend(_emit_block(st.body, level + 1, child))
    lines.append("%s}" % pad)
    return lines


def _emit_while(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    ctx = with_ctx(ctx, level=level)
    lines = ["%swhile (%s) {" % (pad, _emit_expr(st.cond, ctx))]
    lines.extend(_emit_block(st.body, level + 1, ctx))
    lines.append("%s}" % pad)
    return lines


def _emit_break(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    return ["%sbreak;" % (INDENT * level)]


def _emit_continue(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    return ["%scontinue;" % (INDENT * level)]


def _emit_block_stmt(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    lines = ["%s{" % pad]
    lines.extend(_emit_block(st.body, level + 1, ctx))
    lines.append("%s}" % pad)
    return lines


def _emit_raw(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    if _is_future_import(st.raw):
        return [pad + "// Python __future__ import omitted (no C++ equivalent)"]
    parts = (st.raw or "").split("\n")
    return [pad + p if p.strip() else p for p in parts]


# ---------------------------------------------------------------------------
# Python exception / assertion statements
#
# C++ has native exceptions, so ``try``/``raise`` map to ``try``/``catch`` and
# ``throw``.  Exception *types* are only preserved when they name a class in the
# module; Python builtin exception names become ``std::exception``.  ``finally``
# is emitted after the catch chain (C++ has no finally clause).
# ---------------------------------------------------------------------------

_FUTURE_IMPORT_RE = re.compile(
    r"^\s*(?:from\s+__future__\s+import\b|import\s+__future__\b|__future__)",
    re.IGNORECASE,
)

_PY_EXCEPTIONS = frozenset({
    "ArithmeticError", "AssertionError", "AttributeError", "BaseException",
    "Exception", "FloatingPointError", "GeneratorExit", "ImportError",
    "IndexError", "KeyError", "KeyboardInterrupt", "LookupError",
    "MemoryError", "NameError", "NotImplementedError", "OSError",
    "OverflowError", "RuntimeError", "StopIteration", "SyntaxError",
    "SystemError", "SystemExit", "TypeError", "ValueError", "ZeroDivisionError",
})

_CPP_KEYWORDS = frozenset({
    "alignas", "alignof", "and", "asm", "auto", "bool", "break", "case",
    "catch", "char", "class", "const", "constexpr", "continue", "default",
    "delete", "do", "double", "else", "enum", "explicit", "export", "extern",
    "false", "float", "for", "friend", "goto", "if", "inline", "int", "long",
    "mutable", "namespace", "new", "noexcept", "not", "nullptr", "operator",
    "or", "private", "protected", "public", "register", "return", "short",
    "signed", "sizeof", "static", "struct", "switch", "template", "this",
    "throw", "true", "try", "typedef", "typename", "union", "unsigned",
    "using", "virtual", "void", "volatile", "while",
})


def _is_future_import(text: Any) -> bool:
    """True for a Python ``__future__`` import in any common IR spelling."""
    value = " ".join(str(text or "").split())
    if not value:
        return False
    if _FUTURE_IMPORT_RE.match(value):
        return True
    compact = re.sub(r"\s+", "", value).strip(";")
    return compact.startswith("from__future__import") or compact == "__future__"


def _one_line(text: Any) -> str:
    return " ".join(str(text or "").split()).replace("*/", "* /")


def _cpp_ident(name: Any, fallback: str = "e") -> str:
    text = re.sub(r"[^A-Za-z0-9_]", "_", str(name or ""))
    if not text or text[0].isdigit() or text in _CPP_KEYWORDS:
        return fallback
    return text


def _handler_parts(handler: Any) -> tuple:
    """Extract ``(type, name, body, cond)`` from any handler shape.

    ``except`` clauses have appeared in IR as Stmt nodes, mappings and plain
    statement lists; all three are accepted defensively.
    """
    if isinstance(handler, vibeir.Stmt):
        body = getattr(handler, "body", None) or []
        typ = (getattr(handler, "type", None) or getattr(handler, "expr", None)
               or getattr(handler, "value", None))
        name = getattr(handler, "name", "") or ""
        cond = getattr(handler, "cond", None)
    elif isinstance(handler, dict):
        body = handler.get("body") or []
        typ = (handler.get("type") or handler.get("expr")
               or handler.get("value"))
        name = handler.get("name") or ""
        cond = handler.get("cond")
    elif isinstance(handler, (list, tuple)):
        body, typ, name, cond = handler, None, "", None
    else:
        body, typ, name, cond = [], None, "", None
    return typ, name, body, cond


def _exception_source(spec: Any, ctx=None) -> str:
    """Source spelling of an exception type (for an explanatory comment)."""
    if isinstance(spec, vibeir.Expr):
        node = spec
        while node.kind == "call" and node.target is not None:
            node = node.target
        if node.kind == "ident":
            return _one_line(node.value)
        if node.kind == "literal" and isinstance(node.value, str):
            return _one_line(node.value)
        if node.raw:
            return _one_line(node.raw)
        return _one_line(getattr(node, "value", "") or "exception")
    if isinstance(spec, vibeir.VType):
        return _one_line(spec.name or spec.original or "exception")
    if isinstance(spec, dict):
        return _exception_source(spec.get("type") or spec.get("expr")
                                 or spec.get("value"), ctx)
    return _one_line(spec)


def _exception_type(spec: Any, ctx=None) -> str:
    """C++ type used in a catch clause, defaulting to ``std::exception``."""
    spelling = _exception_source(spec, ctx).strip().strip("'\"")
    spelling = spelling.rsplit(".", 1)[-1]
    spelling = re.sub(r"[^A-Za-z0-9_:]", "", spelling)
    known = set(getattr(ctx, "class_names", None) or set()) if ctx else set()
    if (not spelling or spelling in _PY_EXCEPTIONS
            or spelling in _CPP_KEYWORDS or spelling not in known):
        return "std::exception"
    return spelling


def _emit_try(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    lines = [pad + "try {"]
    lines.extend(_emit_block(getattr(st, "body", None) or [], level + 1, ctx))
    lines.append(pad + "}")

    typed: List[tuple] = []
    bare: List[tuple] = []
    for handler in getattr(st, "handlers", None) or []:
        typ, name, body, cond = _handler_parts(handler)
        if typ is None:
            bare.append((name, body, cond))
        else:
            typed.append((typ, name, body, cond))

    for typ, name, body, cond in typed:
        source = _exception_source(typ, ctx)
        cpp_type = _exception_type(typ, ctx)
        var = _cpp_ident(name or "e")
        if source != cpp_type:
            lines.append("%s// except %s: mapped to %s" % (pad, source, cpp_type))
        if cond is not None:
            lines.append("%s// except condition ignored (no C++ equivalent): %s" % (
                pad, _one_line(_emit_expr(cond, with_ctx(ctx, level=level))),
            ))
        lines.append("%scatch (const %s& %s) {" % (pad, cpp_type, var))
        child = with_ctx(ctx, level=level + 1)
        if name:
            types = dict(child.types or {})
            types[var] = cpp_type
            child = with_ctx(child, types=types)
        lines.extend(_emit_block(body, level + 1, child))
        lines.append(pad + "}")

    lines.append(pad + "catch (...) {")
    if bare:
        for name, body, cond in bare:
            lines.append(pad + "    // bare except: Python exception details are not preserved")
            if cond is not None:
                lines.append("%s    // ignored condition: %s" % (
                    pad, _one_line(_emit_expr(cond, with_ctx(ctx, level=level))),
                ))
            lines.extend(_emit_block(body, level + 1, ctx))
    else:
        lines.append(pad + "    // no matching except clause")
    lines.append(pad + "}")

    lines.extend(_emit_block(getattr(st, "finalbody", None) or [], level, ctx))
    return lines


def _emit_raise(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    node = getattr(st, "expr", None)
    if node is None:
        return [pad + "throw; // bare raise: rethrow the active exception"]
    return [pad + "throw %s;" % _emit_expr(node, with_ctx(ctx, level=level))]


def _emit_assert(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    pad = INDENT * level
    cond = getattr(st, "cond", None)
    text = _emit_expr(cond, with_ctx(ctx, level=level)) if cond is not None else "true"
    message = getattr(st, "expr", None)
    note = ""
    if (isinstance(message, vibeir.Expr) and message.kind == "literal"
            and isinstance(message.value, str) and message.value):
        note = " // assert message: " + _one_line(message.value)
    return [pad + "assert(%s);%s" % (text, note)]


def _fallback(st: vibeir.Stmt, level: int, ctx=None) -> List[str]:
    """Handle an unknown statement kind without ever raising."""
    pad = INDENT * level
    if st.raw:
        return [pad + st.raw]
    return [pad + "/* unsupported statement: %s */" % st.kind]


#: Registry of statement handlers, keyed by ``Stmt.kind``.
STMT_HANDLERS: Dict[str, object] = {
    "var": _emit_var,
    "assign": _emit_assign,
    "expr": _emit_expr_stmt,
    "return": _emit_return,
    "if": _emit_if,
    "for": _emit_for,
    "while": _emit_while,
    "break": _emit_break,
    "continue": _emit_continue,
    "block": _emit_block_stmt,
    "raw": _emit_raw,
    "try": _emit_try,
    "raise": _emit_raise,
    "assert": _emit_assert,
}


# ---------------------------------------------------------------------------
# Statement dispatch, comments and blocks
# ---------------------------------------------------------------------------

def _emit_stmt_core(st: vibeir.Stmt, level: int,
                    ctx: Optional[EmitContext] = None) -> List[str]:
    handler = STMT_HANDLERS.get(st.kind, _fallback)
    return handler(st, level, ctx)  # type: ignore[operator]


def _emit_stmt(st: vibeir.Stmt, level: int,
               ctx: Optional[EmitContext] = None) -> List[str]:
    """Emit one statement (plus any attached comments) as a list of lines."""
    pad = INDENT * level

    # A comment statement is its own node - just render it in place.  It is
    # handled before the registry so its own comments are not duplicated by
    # the before/inline/after grouping below.
    if st.kind == "comment":
        if st.comments:
            return [pad + _format_comment(c) for c in st.comments]
        return [pad + _format_comment(vibeir.Comment(st.raw or ""))]

    before = _standalone_comments(st.comments, "before", level)
    inline = [
        _inline_comment(c) for c in _comment_group(st.comments, "inline")
    ]
    after = _standalone_comments(st.comments, "after", level)

    lines = list(before)
    lines.extend(_emit_stmt_core(st, level, ctx))
    if inline:
        # Attach inline comments to the last emitted line of the statement.
        if lines:
            lines[-1] = lines[-1] + " " + " ".join(inline)
        else:
            lines.append(pad + " ".join(inline))
    lines.extend(after)
    return lines


def _emit_block(stmts: List[vibeir.Stmt], level: int,
                ctx: Optional[EmitContext] = None) -> List[str]:
    lines: List[str] = []
    for st in stmts or []:
        lines.extend(_emit_stmt(st, level, ctx))
    return lines


def _iter_stmts(stmts: Any):
    """Yield every Stmt nested in *stmts*, including try handlers/finally."""
    for st in stmts or []:
        if not isinstance(st, vibeir.Stmt):
            continue
        yield st
        yield from _iter_stmts(getattr(st, "body", None))
        yield from _iter_stmts(getattr(st, "orelse", None))
        yield from _iter_stmts(getattr(st, "finalbody", None))
        for handler in getattr(st, "handlers", None) or []:
            if isinstance(handler, vibeir.Stmt):
                yield from _iter_stmts([handler])
            elif isinstance(handler, dict):
                yield from _iter_stmts(handler.get("body"))
            elif isinstance(handler, (list, tuple)):
                yield from _iter_stmts(handler)


def _stmts_have_kind(stmts: List[vibeir.Stmt], kind: str) -> bool:
    return any(getattr(st, "kind", "") == kind for st in _iter_stmts(stmts))


def _stmts_have_print(stmts: List[vibeir.Stmt]) -> bool:
    for st in _iter_stmts(stmts):
        for expr in (getattr(st, "expr", None), getattr(st, "target", None),
                     getattr(st, "cond", None)):
            if _expr_has_print(expr):
                return True
    return False


__all__ = [
    "STMT_HANDLERS", "_emit_stmt", "_emit_block", "_stmts_have_print",
    "_stmts_have_kind", "_iter_stmts",
]
