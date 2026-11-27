"""Statement handling for the C# backend.

Statements are dispatched through :data:`STMT_HANDLERS`, keyed by
``Stmt.kind``.  :func:`_fallback` handles kinds this backend does not know yet.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

import vibeir

from .expr import (
    _after,
    _before,
    _comment_lines,
    _context,
    _cs_name,
    _cs_type,
    _field_target_name,
    _indent,
    _infer_vtype,
    _inline_suffix,
    _strip_outer_parens,
    expr,
)


def _emit_expr(ctx: Any, node: Optional[vibeir.Expr],
               hint: Optional[vibeir.VType] = None) -> str:
    """Emit an expression, optionally with an expected type for literals."""
    c = _context(ctx)
    if c is None:
        return expr(ctx, node)
    previous = c.expected_vtype
    c.expected_vtype = hint
    try:
        return expr(c, node)
    finally:
        c.expected_vtype = previous


# ---------------------------------------------------------------------------
# Statement handlers
# ---------------------------------------------------------------------------

def _var(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    spelling = (_cs_type(node.vtype, fallback="var", ctx=_context(ctx))
                if node.vtype is not None else "var")
    name = _cs_name(node.name)
    note = ""
    if (node.vtype is not None
            and str(getattr(node.vtype, "kind", "nominal") or "nominal").lower() == "dynamic"):
        note = " // dynamic"
    c = _context(ctx)
    if node.expr is not None:
        if c is not None and node.vtype is None:
            # Remember inferred local types so later expressions (e.g. a
            # comprehension over a list literal) can narrow their elements.
            c.vars[node.name] = _infer_vtype(c, node.expr)
        return ["%s%s %s = %s;%s%s" % (
            ind, spelling, name, _emit_expr(ctx, node.expr, node.vtype), suffix, note,
        )]
    if c is not None:
        c.vars[node.name] = node.vtype
    return ["%s%s %s;%s%s" % (ind, spelling, name, suffix, note)]


def _assign(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    c = _context(ctx)
    hint = None
    if c is not None:
        field_name = _field_target_name(node.target)
        if field_name in c.fields:
            hint = c.fields[field_name]
    return ["%s%s = %s;%s" % (
        _indent(level), expr(ctx, node.target), _emit_expr(ctx, node.expr, hint), suffix,
    )]


def _expr_stmt(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    return ["%s%s;%s" % (_indent(level), expr(ctx, node.expr), suffix)]


def _return(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    if node.expr is None:
        return ["%sreturn;%s" % (ind, suffix)]
    return ["%sreturn %s;%s" % (ind, expr(ctx, node.expr), suffix)]


def _break(_ctx: Any, _node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    return ["%sbreak;%s" % (_indent(level), suffix)]


def _continue(_ctx: Any, _node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    return ["%scontinue;%s" % (_indent(level), suffix)]


def _if(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    cond = _strip_outer_parens(expr(ctx, node.cond)) if node.cond is not None else "true"
    lines = ["%sif (%s)%s" % (ind, cond, suffix), "%s{" % ind]
    lines.extend(block(ctx, node.body, level + 1))
    if node.orelse:
        lines.append("%s} else {" % ind)
        lines.extend(block(ctx, node.orelse, level + 1))
    lines.append("%s}" % ind)
    return lines


def _for(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    lines = ["%sforeach (var %s in %s)%s" % (
        ind, _cs_name(node.name), expr(ctx, node.expr), suffix,
    ), "%s{" % ind]
    lines.extend(block(ctx, node.body, level + 1))
    lines.append("%s}" % ind)
    return lines


def _while(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    cond = _strip_outer_parens(expr(ctx, node.cond)) if node.cond is not None else "true"
    lines = ["%swhile (%s)%s" % (ind, cond, suffix), "%s{" % ind]
    lines.extend(block(ctx, node.body, level + 1))
    lines.append("%s}" % ind)
    return lines


def _block(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    lines = ["%s{%s" % (ind, suffix)]
    lines.extend(block(ctx, node.body, level + 1))
    lines.append("%s}" % ind)
    return lines


def _raw(_ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    raw_lines = (node.raw or "").splitlines()
    if not raw_lines:
        return ["%s%s" % (ind, suffix)]
    return [
        ind + line + (suffix if i == len(raw_lines) - 1 else "")
        for i, line in enumerate(raw_lines)
    ]


def _fallback(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    """Last resort for an unrecognised statement kind.

    Emit raw source verbatim when the node carries it, otherwise a C# comment
    naming the kind.  Unknown kinds are preserved rather than crashing.
    """
    if getattr(node, "raw", "") or "":
        return _raw(ctx, node, level, suffix)
    return ["%s/* unsupported statement: %s */%s" % (
        _indent(level), getattr(node, "kind", "?") or "?", suffix,
    )]


#: Dispatch table keyed by ``Stmt.kind``; add a handler here to support a new kind.
STMT_HANDLERS: Dict[str, Callable[[Any, vibeir.Stmt, int, str], List[str]]] = {
    "var": _var,
    "assign": _assign,
    "expr": _expr_stmt,
    "return": _return,
    "break": _break,
    "continue": _continue,
    "if": _if,
    "for": _for,
    "while": _while,
    "block": _block,
    "raw": _raw,
}


def block(ctx: Any, stmts: Optional[List[vibeir.Stmt]], level: int) -> List[str]:
    out: List[str] = []
    for stmt in stmts or []:
        out.extend(stmt_dispatch(ctx, stmt, level))
    return out


def _stmt_core(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    handler = STMT_HANDLERS.get(getattr(node, "kind", "") or "", _fallback)
    return handler(ctx, node, level, suffix)


def stmt_dispatch(ctx: Any, node: vibeir.Stmt, level: int) -> List[str]:
    """Emit one statement (comments are pure comment statements)."""
    if isinstance(node, vibeir.Import):
        # Some frontends nest imports in a synthetic top-level block; C#
        # usings belong at module scope, so drop them here.
        return []
    if getattr(node, "kind", "") == "comment":
        lines: List[str] = []
        for c in node.comments or []:
            lines.extend(_indent(level) + line for line in _comment_lines(c))
        return lines
    lines = _before(node.comments, level)
    lines.extend(_stmt_core(ctx, node, level, _inline_suffix(node.comments)))
    lines.extend(_after(node.comments, level))
    return lines


#: Public name matching ``expr.expr``; kept as an alias for callers that dispatch
#: statements by importing the module-level function directly.
stmt = stmt_dispatch
