"""Statement handling for the C# backend.

Statements are dispatched through :data:`STMT_HANDLERS`, keyed by
``Stmt.kind``.  :func:`_fallback` handles kinds this backend does not know yet.
"""
from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional

import vibeir

from .expr import (
    _after,
    _array_elem_text,
    _before,
    _comment_lines,
    _context,
    _cs_array_elem,
    _cs_name,
    _cs_type,
    _cpp_canon,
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
    c = _context(ctx)
    vtype = node.vtype
    vcanon = _cpp_canon(vtype) if vtype is not None else ""
    name = _cs_name(node.name)
    # C++ `std::thread t(worker, args...)` starts the thread on construction;
    # C# needs an explicit Start() call, so emit the declaration plus Start.
    if vcanon == "thread" and node.expr is not None:
        if c is not None:
            c.vars[node.name] = vtype
        return ["%svar %s = %s;%s" % (
            ind, name, _emit_expr(ctx, node.expr, vtype), suffix,
        ), "%s%s.Start();%s" % (ind, name, suffix)]
    # Fixed-size C arrays keep their size: double a[4] -> double[] a = new double[4].
    if vcanon == "fixedarray":
        elem_vtype = (vtype.args or [None])[0] if vtype.args else None
        elem = _cs_array_elem(elem_vtype, ctx=c) if elem_vtype is not None else "object"
        size = ""
        match = re.search(r"\[(\d+)\]\s*$", str(getattr(vtype, "original", "") or ""))
        if match:
            size = match.group(1)
        values = ""
        if node.expr is not None and node.expr.kind == "new":
            if not size:
                size = str(len(node.expr.args or []))
            if node.expr.args:
                values = " { %s }" % ", ".join(
                    _array_elem_text(ctx, a, elem_vtype) for a in node.expr.args)
        rhs = "new %s[%s]%s" % (elem, size or "0", values)
        if c is not None:
            c.vars[node.name] = vtype
        return ["%s%s[] %s = %s;%s" % (ind, elem, name, rhs, suffix)]
    spelling = (_cs_type(node.vtype, fallback="var", ctx=_context(ctx))
                if node.vtype is not None else "var")
    if vcanon.startswith("__m"):
        # Intrinsic vectors must adopt the element width of the arrays they
        # load from; `var` lets the compiler infer it from the assignment.
        spelling = "var"
    note = ""
    if (node.vtype is not None
            and str(getattr(node.vtype, "kind", "nominal") or "nominal").lower() == "dynamic"):
        note = " // dynamic"
    if node.expr is not None:
        if c is not None and node.vtype is None:
            # Remember inferred local types so later expressions (e.g. a
            # comprehension over a list literal) can narrow their elements.
            c.vars[node.name] = _infer_vtype(c, node.expr)
        elif c is not None:
            c.vars[node.name] = node.vtype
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
    c = _context(ctx)
    value = getattr(node, "expr", None)
    if (c is not None and getattr(c, "current_fn", None) is not None
            and getattr(c.current_fn, "is_entry", False)
            and value is not None and value.kind == "literal"
            and isinstance(value.value, int)
            and not isinstance(value.value, bool)):
        # C++ `main` returns an exit code; the generated C# `void Main`
        # cannot, so a plain (zero) return becomes `return;`.
        return ["%sreturn;%s" % (ind, suffix)]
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


# C++ integer/float type spellings that differ from C# in a for-init clause.
_CS_FOR_TYPE_MAP = [
    ("unsigned long long", "ulong"), ("unsigned long", "uint"),
    ("unsigned int", "uint"), ("unsigned short", "ushort"),
    ("unsigned char", "byte"), ("signed char", "sbyte"),
    ("long long", "long"), ("unsigned", "uint"), ("signed", "int"),
    ("size_t", "long"), ("ssize_t", "long"), ("uint64_t", "ulong"),
    ("int64_t", "long"), ("uint32_t", "uint"), ("int32_t", "int"),
    ("uint16_t", "ushort"), ("int16_t", "short"), ("uint8_t", "byte"),
    ("int8_t", "sbyte"), ("auto", "var"), ("short", "short"),
    ("long", "long"), ("char", "char"), ("bool", "bool"),
    ("int", "int"), ("double", "double"), ("float", "float"),
]


def _translate_for_init(text: str) -> str:
    """Map a C-style for-init (`int i = 0`) to its C# spelling."""
    t = text.strip()
    if not t:
        return ""
    for cpp, cs in _CS_FOR_TYPE_MAP:
        t = re.sub(r"\b%s\b" % re.escape(cpp), cs, t)
    return t


def _split_for_header(header: str) -> List[str]:
    """Split a C-style for header on top-level semicolons."""
    parts, buf = [], []
    depth = 0
    for ch in header:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == ";" and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def _cstyle_for(ctx: Any, node: vibeir.Stmt, header: str,
                level: int, suffix: str) -> List[str]:
    """Render a C-style for header (`int i = 0; i < n; ++i`) as C# for."""
    ind = _indent(level)
    parts = [p.strip() for p in _split_for_header(header)]
    while len(parts) < 3:
        parts.append("")
    init, cond, update = parts[0], parts[1], parts[2]
    loop_var = ""
    m = re.match(r"^(?:[\w:]+\s+)*([A-Za-z_]\w*)\s*(?:=|,|\[|$)", init)
    if m:
        loop_var = m.group(1)
    c = _context(ctx)
    saved = c.vars.get(loop_var, _MISSING) if (c is not None and loop_var) else _MISSING
    if c is not None and loop_var:
        c.vars[loop_var] = None
    try:
        lines = ["%sfor (%s; %s; %s)%s" % (
            ind, _translate_for_init(init), cond, update, suffix,
        ), "%s{" % ind]
        lines.extend(block(ctx, node.body, level + 1))
    finally:
        if c is not None and loop_var:
            if saved is _MISSING:
                c.vars.pop(loop_var, None)
            else:
                c.vars[loop_var] = saved
    lines.append("%s}" % ind)
    return lines


def _for(ctx: Any, node: vibeir.Stmt, level: int, suffix: str) -> List[str]:
    ind = _indent(level)
    raw_header = ""
    if node.expr is not None and getattr(node.expr, "kind", "") == "raw":
        raw_header = str(getattr(node.expr, "raw", "") or "").strip()
    # The C++ frontend keeps a complete C-style header verbatim in a raw
    # expression; translate it into a real C# for statement.
    if raw_header.count(";") >= 2:
        return _cstyle_for(ctx, node, raw_header, level, suffix)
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
