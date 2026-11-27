"""Statement handling for the Rust backend.

Statements are dispatched through :data:`STMT_HANDLERS`, keyed by
``Stmt.kind``.  :func:`_fallback` handles kinds this backend does not know yet.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

import vibeir

from .expr import (
    _after,
    _before,
    _canon,
    _comment_lines,
    _context,
    _field_target_name,
    _indent,
    _infer_expr_vtype,
    _infer_vtype,
    _inline_suffix,
    _rust_name,
    _rust_type,
    expr,
)


def _emit_expr(ctx: Any, node: Optional[vibeir.Expr],
               hint: Optional[vibeir.VType] = None) -> str:
    c = _context(ctx)
    if c is None:
        return expr(ctx, node)
    previous = c.expected_vtype
    c.expected_vtype = hint
    try:
        return expr(c, node)
    finally:
        c.expected_vtype = previous


def _coerce(ctx: Any, rendered: str, hint: Optional[vibeir.VType],
            node: Optional[vibeir.Expr]) -> str:
    """Adapt a literal/boxed value to the surrounding Rust type, when known."""
    if hint is None or node is None:
        return rendered
    name = _canon(hint)
    if name == "str" and node.kind == "literal" and isinstance(node.value, str):
        # Rust string literals are &str, while the canonical `str` type maps
        # to an owned String.
        return rendered + ".to_string()"
    if name == "any" and not rendered.startswith("Box::new("):
        known = _infer_vtype(ctx, node)
        if known is None or (
                _canon(known) != "any"
                and (getattr(known, "kind", "nominal") or "nominal")
                not in ("dynamic", "duck")):
            return "Box::new(%s)" % rendered
    return rendered


# ---------------------------------------------------------------------------
# Statement handlers
# ---------------------------------------------------------------------------

def _var(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    name = _rust_name(node.name)
    mut = "mut " if node.mutable else ""
    typ = ": " + _rust_type(node.vtype) if node.vtype is not None else ""
    if node.expr is not None:
        c = _context(ctx)
        if c is not None:
            # Remember inferred local types so later expressions (notably
            # ``println!`` format selection and return inference) know that a
            # variable holds a Vec/HashMap rather than an unknown value.
            c.vars[node.name] = node.vtype or (
                _infer_expr_vtype(ctx, node.expr) or _infer_vtype(ctx, node.expr)
            )
        rendered = _emit_expr(ctx, node.expr, node.vtype)
        return ["%slet %s%s%s = %s;%s" % (
            ind, mut, name, typ, _coerce(ctx, rendered, node.vtype, node.expr), suffix,
        )]
    c = _context(ctx)
    if c is not None:
        c.vars[node.name] = node.vtype
    return ["%slet %s%s%s;%s" % (ind, mut, name, typ, suffix)]


def _assign(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    c = _context(ctx)
    hint = None
    if c is not None:
        field_name = _field_target_name(node.target)
        if field_name in c.fields:
            hint = c.fields[field_name]
    rendered = _emit_expr(ctx, node.expr, hint)
    return ["%s%s = %s;%s" % (
        _indent(level), expr(ctx, node.target),
        _coerce(ctx, rendered, hint, node.expr), suffix,
    )]


def _expr_stmt(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    return ["%s%s;%s" % (_indent(level), expr(ctx, node.expr), suffix)]


def _return(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    if node.expr is None:
        return ["%sreturn;%s" % (ind, suffix)]
    c = _context(ctx)
    hint = getattr(c, "return_vtype", None) if c else None
    rendered = _emit_expr(ctx, node.expr, hint)
    return ["%sreturn %s;%s" % (
        ind, _coerce(ctx, rendered, hint, node.expr), suffix,
    )]


def _break(_ctx: Any, _node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    return ["%sbreak;%s" % (_indent(level), suffix)]


def _continue(_ctx: Any, _node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    return ["%scontinue;%s" % (_indent(level), suffix)]


def _if(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    cond = expr(ctx, node.cond) if node.cond is not None else "true"
    lines = ["%sif %s {%s" % (ind, cond, suffix)]
    lines.extend(block(ctx, node.body, level + 1))
    if node.orelse:
        lines.append("%s} else {" % ind)
        lines.extend(block(ctx, node.orelse, level + 1))
    lines.append("%s}" % ind)
    return lines


def _for(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    lines = ["%sfor %s in %s {%s" % (
        ind, _rust_name(node.name), expr(ctx, node.expr), suffix,
    )]
    lines.extend(block(ctx, node.body, level + 1))
    lines.append("%s}" % ind)
    return lines


def _while(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    lines = ["%swhile %s {%s" % (
        ind, expr(ctx, node.cond), suffix,
    )]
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
    """Last resort for an unrecognised statement kind."""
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
