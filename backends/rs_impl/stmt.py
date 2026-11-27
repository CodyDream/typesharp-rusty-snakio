"""Statement handling for the Rust backend.

Statements are dispatched through :data:`STMT_HANDLERS`, keyed by
``Stmt.kind``.  :func:`_fallback` handles kinds this backend does not know yet.
"""
from __future__ import annotations

import re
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
    _rust_string,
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
    if _is_future_import(node.raw):
        return [ind + "// Python __future__ import omitted (no Rust equivalent)" + suffix]
    raw_lines = (node.raw or "").splitlines()
    if not raw_lines:
        return ["%s%s" % (ind, suffix)]
    return [
        ind + line + (suffix if i == len(raw_lines) - 1 else "")
        for i, line in enumerate(raw_lines)
    ]


# ---------------------------------------------------------------------------
# Python exception / assertion statements
#
# Rust has no exceptions, so ``try``/``except`` is lowered to a closure that
# returns ``Result`` and ``raise``/``assert`` are rendered with Rust's panic
# machinery.  These are deliberately readable approximations, not a faithful
# model of Python exception semantics.
# ---------------------------------------------------------------------------

_FUTURE_IMPORT_RE = re.compile(
    r"^\s*(?:from\s+__future__\s+import\b|import\s+__future__\b|__future__)"
)


def _is_future_import(text: Any) -> bool:
    """True for a Python ``__future__`` import in any common IR spelling."""
    value = " ".join(str(text or "").split())
    if not value:
        return False
    if _FUTURE_IMPORT_RE.match(value):
        return True
    compact = re.sub(r"\s+", "", value).strip(";")
    return compact.startswith("from__future__import") or compact == "__future__"


def _comment_text(value: Any) -> str:
    """Flatten arbitrary IR text into one safe single-line Rust comment body."""
    return " ".join(str(value or "").split()).replace("*/", "* /")


def _expr_comment(ctx: Any, node: Optional[vibeir.Expr]) -> str:
    if node is None:
        return "raise"
    try:
        rendered = expr(ctx, node)
    except Exception:
        rendered = str(getattr(node, "raw", "") or getattr(node, "value", "") or "raise")
    return _comment_text(rendered) or "raise"


def _exception_message(ctx: Any, node: Optional[vibeir.Expr]) -> str:
    """Build a short, printable message for a Python exception expression."""
    if not isinstance(node, vibeir.Expr):
        return "Python exception"
    if node.kind == "literal":
        return str(node.value) if node.value is not None else "None"
    if node.kind == "ident":
        return str(node.value or "Python exception")
    if node.kind == "call" and node.target is not None:
        name = _exception_message(ctx, node.target)
        args = [_exception_message(ctx, arg) for arg in (node.args or [])]
        return "%s(%s)" % (name, ", ".join(args))
    if node.raw:
        return _comment_text(node.raw)
    return _exception_message(ctx, node.target) if node.target is not None else "Python exception"


def _error_expr(ctx: Any, node: Optional[vibeir.Expr]) -> str:
    """An expression usable as ``Box<dyn std::error::Error>`` in a Result."""
    message = _rust_string(_exception_message(ctx, node)[:200])
    # The explicit cast keeps the boxed io::Error coercible to the closure's
    # Box<dyn Error> result even when inference sees other Err paths first.
    return ("Box::new(std::io::Error::new(std::io::ErrorKind::Other, %s)) "
            "as Box<dyn std::error::Error>") % message


def _handler_parts(handler: Any) -> tuple:
    """Extract ``(type, name, body, cond)`` from any handler shape.

    Frontends have represented ``except`` clauses as Stmt nodes, mappings and
    plain statement lists; accept all three so new IR layouts cannot crash the
    backend.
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


def _try(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    lines = [
        ind + "// Python try/except lowered to a Result-returning closure;",
        ind + "// Rust has no exceptions, so exception types are not preserved.",
        ind + "let result: Result<(), Box<dyn std::error::Error>> = (|| {%s" % suffix,
    ]
    c = _context(ctx)
    saved = bool(getattr(c, "_rust_result_closure", False)) if c else False
    if c is not None:
        c._rust_result_closure = True
    try:
        lines.extend(block(ctx, getattr(node, "body", None), level + 1))
    finally:
        if c is not None:
            c._rust_result_closure = saved
    lines.append(ind + "    Ok(())")
    lines.append(ind + "})();")
    lines.append(ind + "match result {")
    lines.append(ind + "    Ok(_) => {%s" % suffix)
    lines.extend(block(ctx, getattr(node, "orelse", None), level + 2))
    lines.append(ind + "    }")
    lines.append(ind + "    Err(e) => {")
    handlers = getattr(node, "handlers", None) or []
    if not handlers:
        lines.append(ind + "        // no except clauses: the error is ignored")
    else:
        lines.append(ind + "        // Python except clauses run in source order; Rust cannot match their types.")
        for handler in handlers:
            typ, name, body, _cond = _handler_parts(handler)
            if typ is not None:
                lines.append(ind + "        // except %s:" % _comment_text(_expr_comment(ctx, typ)))
            else:
                lines.append(ind + "        // except:")
            if _cond is not None:
                lines.append(ind + "        // except condition ignored: %s" % (
                    _comment_text(_expr_comment(ctx, _cond)),
                ))
            if name and str(name) not in ("e", "_"):
                lines.append("%slet %s = &e;" % (ind + "        ", _rust_name(name)))
            lines.extend(block(ctx, body, level + 2))
    lines.append(ind + "    }")
    lines.append(ind + "}")
    lines.extend(block(ctx, getattr(node, "finalbody", None), level))
    return lines


def _raise(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    source = _expr_comment(ctx, getattr(node, "expr", None))
    c = _context(ctx)
    in_closure = bool(getattr(c, "_rust_result_closure", False)) if c else False
    message = _exception_message(ctx, getattr(node, "expr", None))[:200]
    if in_closure:
        lines = [ind + "// raise %s -> Err(...); Python exception types are not preserved." % source]
        lines.append("%sreturn Err(%s);%s" % (ind, _error_expr(ctx, getattr(node, "expr", None)), suffix))
    else:
        lines = [ind + "// raise %s -> panic!; Python has exceptions, Rust does not." % source]
        lines.append("%spanic!(\"{}\", %s);%s" % (ind, _rust_string(message), suffix))
    return lines


def _assert(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    cond = getattr(node, "cond", None)
    text = expr(ctx, cond) if cond is not None else "true"
    message = getattr(node, "expr", None)
    if (isinstance(message, vibeir.Expr) and message.kind == "literal"
            and isinstance(message.value, str)):
        return ["%sassert!(%s, %s);%s" % (
            ind, text, _rust_string(message.value), suffix,
        )]
    return ["%sassert!(%s);%s" % (ind, text, suffix)]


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
    "try": _try,
    "raise": _raise,
    "assert": _assert,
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
