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

from typing import Dict, List, Optional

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
    parts = (st.raw or "").split("\n")
    return [pad + p if p.strip() else p for p in parts]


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


def _stmts_have_print(stmts: List[vibeir.Stmt]) -> bool:
    for st in stmts or []:
        for expr in (st.expr, st.target, st.cond):
            if _expr_has_print(expr):
                return True
        if _stmts_have_print(st.body) or _stmts_have_print(st.orelse):
            return True
    return False


__all__ = ["STMT_HANDLERS", "_emit_stmt", "_emit_block", "_stmts_have_print"]
