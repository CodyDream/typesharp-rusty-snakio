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
    _python_raw,
    _raw_comment_lines,
    _strip_outer_parens,
    expr,
)


_MISSING = object()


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
    loop_var = str(node.name or "")
    lines = ["%sforeach (var %s in %s)%s" % (
        ind, _cs_name(loop_var), expr(ctx, node.expr), suffix,
    ), "%s{" % ind]
    c = _context(ctx)
    saved = c.vars.get(loop_var, _MISSING) if c is not None else _MISSING
    if c is not None:
        c.vars[loop_var] = None
    try:
        lines.extend(block(ctx, node.body, level + 1))
    finally:
        if c is not None:
            if saved is _MISSING:
                c.vars.pop(loop_var, None)
            else:
                c.vars[loop_var] = saved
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


def _handler_parts(handler: Any):
    """Read one ``except`` clause from either a mapping or an object.

    The canonical shape is
    ``{"type": Expr | None, "name": str | None, "body": [Stmt, ...]}``;
    older/alternative IRs may use a Stmt node with ``kind == "except"``.
    """
    if isinstance(handler, dict):
        typ = handler.get("type")
        name = handler.get("name")
        body = handler.get("body")
    else:
        typ = getattr(handler, "type", None)
        if typ is None and (getattr(handler, "kind", "") or "") == "except":
            typ = getattr(handler, "expr", None)
        name = getattr(handler, "name", None)
        body = getattr(handler, "body", None)
    return typ, name, list(body or [])


def _handler_type(ctx: Any, typ: Any) -> str:
    """Render an ``except`` type as a C# type expression."""
    if isinstance(typ, vibeir.VType):
        return _cs_type(typ, fallback="Exception", ctx=_context(ctx))
    if isinstance(typ, vibeir.Expr):
        if typ.kind == "ident" and "." in str(typ.value or ""):
            # Qualified names (e.g. ``System.Exception``) are type spellings,
            # not identifiers to sanitise into a single C# name.
            return str(typ.value).strip()
        return expr(ctx, typ)
    return str(typ or "").strip() or "Exception"


def _try(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    body = list(getattr(node, "body", None) or [])
    orelse = list(getattr(node, "orelse", None) or [])
    finalbody = list(getattr(node, "finalbody", None) or [])
    handlers = list(getattr(node, "handlers", None) or [])

    if not handlers and not finalbody:
        # C# requires a try to have at least one catch or a finally clause.
        # Degenerate IR therefore becomes an ordinary scoped block.
        lines = ["%s{%s" % (ind, suffix)]
        lines.extend(block(ctx, body + orelse, level + 1))
        lines.append("%s}" % ind)
        return lines

    # Python runs `else` only when the try body completed without raising.
    # Appending it to the try block keeps that behaviour for the common case
    # (an exception in the try body jumps straight to a catch, skipping else).
    lines = ["%stry%s" % (ind, suffix), "%s{" % ind]
    lines.extend(block(ctx, body + orelse, level + 1))
    lines.append("%s}" % ind)

    for handler in handlers:
        typ, name, handler_body = _handler_parts(handler)
        var = _cs_name(name) if name else "e"
        if typ is None:
            # Bare `except:` catches everything.
            lines.append("%scatch (Exception %s)" % (ind, var))
        else:
            # Exception filters keep Python's type-based dispatch readable
            # without depending on C# exception class hierarchies.
            lines.append("%scatch (Exception %s) when (%s is %s)" % (
                ind, var, var, _handler_type(ctx, typ),
            ))
        lines.append("%s{" % ind)
        lines.extend(block(ctx, handler_body, level + 1))
        lines.append("%s}" % ind)

    if finalbody:
        lines.append("%sfinally" % ind)
        lines.append("%s{" % ind)
        lines.extend(block(ctx, finalbody, level + 1))
        lines.append("%s}" % ind)
    return lines


def _raise(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    value = getattr(node, "expr", None)
    if value is None:
        return ["%sthrow;%s" % (ind, suffix)]
    return ["%sthrow new Exception(%s);%s" % (
        ind, _emit_expr(ctx, value), suffix,
    )]


def _assert(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    cond = getattr(node, "cond", None)
    message = getattr(node, "expr", None)
    if cond is None:
        # Some IR shapes store the condition in `expr` instead.
        cond, message = message, None
    cond_text = _strip_outer_parens(expr(ctx, cond)) if cond is not None else "false"
    msg_text = '"assertion failed"' if message is None else expr(ctx, message)
    return ["%sif (!(%s)) throw new Exception(%s);%s" % (
        ind, cond_text, msg_text, suffix,
    )]


def _raw(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    text = node.raw or ""
    if _python_raw(ctx, text):
        # Preserve the original source for readability, but never let Python
        # syntax reach the C# parser.
        lines = _raw_comment_lines(text, level)
        if not lines:
            return ["%s%s" % (ind, suffix)]
        if suffix:
            lines[-1] += suffix
        return lines
    raw_lines = text.splitlines()
    if not raw_lines:
        return ["%s%s" % (ind, suffix)]
    return [
        ind + line + (suffix if i == len(raw_lines) - 1 else "")
        for i, line in enumerate(raw_lines)
    ]


def _fallback(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    """Last resort for an unrecognised statement kind.

    Emit raw source through :func:`_raw` when present (so Python text is
    commented out), otherwise a C# comment naming the kind.  Unknown kinds
    are preserved rather than crashing.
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
    "try": _try,
    "raise": _raise,
    "assert": _assert,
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
