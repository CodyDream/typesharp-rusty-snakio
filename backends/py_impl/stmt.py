"""Statement emission for the Python backend (VibeIR -> Python).

Statements append to the shared emitter's ``lines``; each statement kind has a
small handler in ``STMT_HANDLERS`` so unsupported kinds fall back safely.
"""
from __future__ import annotations

from typing import Any, List, Optional

from vibeir import Comment, Expr, Import, Stmt

from .expr import _annotate, _name

# Keep this module importable on its own when the project root is on sys.path;
# expr.py performs the direct-execution sys.path bootstrap.


_MISSING = object()


def _get(node: Any, key: str, default: Any = None) -> Any:
    """Read an IR field from a dataclass node or an ``asdict()`` mapping."""
    if node is None:
        return default
    if isinstance(node, dict):
        return node.get(key, default)
    return getattr(node, key, default)


def _is_future_import(node: Any) -> bool:
    """Whether an import spells ``from __future__ import ...`` in any form."""
    text = str(_get(node, "path", "") or "").strip()
    text = text.replace(" ", "").replace("'", "").replace('"', "")
    return (text == "__future__" or text.startswith("__future__.")
            or text.lower().startswith("from__future__import"))


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def _handler_nodes(st: Stmt) -> List[Any]:
    """Except handlers of a ``try`` statement (field or ``data`` fallback)."""
    handlers = _get(st, "handlers", None)
    if handlers is None:
        data = _get(st, "data", None)
        if isinstance(data, dict):
            handlers = data.get("handlers")
    return _as_list(handlers)


def _handler_parts(handler: Any):
    """Return ``(type_node, as_name, guard, body)`` for an except handler.

    Handlers may be dedicated dataclasses (``type``/``name``/``body``), plain
    mappings, ``Stmt(kind="except")`` nodes (``vtype``/``expr``/``name``), or
    ``(type, name, body)`` tuples.  Unknown shapes degrade to a bare handler
    instead of raising, so older frontends keep working.
    """
    if isinstance(handler, (tuple, list)):
        values = list(handler)
        if values and all(hasattr(v, "kind") or isinstance(v, dict)
                          for v in values):
            return None, "", None, values  # a bare handler's body list
        if len(values) == 3:
            type_node, as_name, body = values
            return type_node, str(as_name or ""), None, _as_list(body)
        if len(values) == 2:
            type_node, body = values
            return type_node, "", None, _as_list(body)
        if len(values) == 1:
            return values[0], "", None, []
        return None, "", None, []

    as_name = ""
    for key in ("as", "asname", "as_name", "alias", "bind", "var", "name"):
        value = _get(handler, key, _MISSING)
        if isinstance(value, str) and value.strip():
            as_name = value.strip()
            break

    type_node = None
    for key in ("type", "exc_type", "exception_type", "exception", "exc",
                "etype", "vtype", "expr", "target", "value"):
        value = _get(handler, key, _MISSING)
        if value is not _MISSING and value is not None and value != "":
            type_node = value
            break

    guard = None
    for key in ("guard", "condition", "cond", "if", "filter", "when"):
        value = _get(handler, key, _MISSING)
        if value is not _MISSING and value is not None:
            guard = value
            break

    body_value = _get(handler, "body", _MISSING)
    if body_value is _MISSING:
        body_value = (_get(handler, "stmts", None)
                      or _get(handler, "block", None))
    # Legacy quirk: ``except ValueError as e`` mirrored as
    # ``Stmt(kind="except", name="ValueError", expr=ident("e"))``.
    if (as_name and as_name[:1].isupper()
            and hasattr(type_node, "kind")
            and str(_get(type_node, "kind", "")) == "ident"
            and str(_get(type_node, "value", "") or "")[:1].islower()):
        type_node, as_name = as_name, str(_get(type_node, "value", ""))

    body = _as_list(body_value)
    if len(body) == 1 and _get(body[0], "kind", None) == "block":
        body = _as_list(_get(body[0], "body", None))
    return type_node, as_name, guard, body


def _exc_text(em: Any, node: Any) -> str:
    """Render an exception type from an Expr/VType/string as Python source."""
    if node is None:
        return ""
    if isinstance(node, str):
        return _name(node)
    if hasattr(node, "kind") or isinstance(node, dict):
        if str(_get(node, "kind", "") or "") == "literal":
            value = _get(node, "value", None)
            if isinstance(value, (list, tuple)):
                return "(" + ", ".join(
                    _name(v) if isinstance(v, str) else em.expr(v)
                    for v in value) + ")"
        try:
            return em.expr(node)
        except Exception:
            pass
    name = str(_get(node, "name", "") or _get(node, "value", "") or "").strip()
    return _name(name) if name else ""


# ---------------------------------------------------------------------------
# statement handlers
# ---------------------------------------------------------------------------

def _emit_var(em: Any, st: Stmt, indent: int) -> None:
    name = _name(st.name)
    if st.vtype is not None:
        annotation = _annotate(em, st.vtype)
        if st.expr is not None:
            em.add(indent, "%s: %s = %s" % (
                name, annotation, em.expr(st.expr)))
        else:
            em.add(indent, "%s: %s" % (name, annotation))
    elif st.expr is not None:
        em.add(indent, "%s = %s" % (name, em.expr(st.expr)))
    else:
        em.add(indent, "%s = None" % name)


def _emit_assign(em: Any, st: Stmt, indent: int) -> None:
    rhs = em.expr(st.expr) if st.expr is not None else "None"
    em.add(indent, "%s = %s" % (em.expr(st.target), rhs))


def _emit_expr(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, em.expr(st.expr))


def _emit_return(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "return" + (
        " " + em.expr(st.expr) if st.expr is not None else ""))


def _emit_if(em: Any, st: Stmt, indent: int) -> None:
    em.lines.extend(em.if_lines(st, indent))


def _emit_for(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "for %s in %s:" % (_name(st.name), em.expr(st.expr)))
    em.lines.extend(em.body_lines(st.body, indent + 4))


def _emit_while(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "while %s:" % em.expr(st.cond))
    em.lines.extend(em.body_lines(st.body, indent + 4))


def _emit_break(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "break")


def _emit_continue(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "continue")


def _emit_comment(em: Any, st: Stmt, indent: int) -> None:
    for c in st.comments or []:
        if c.placement == "inline" and em.lines:
            em.lines[-1] += em.comment_text(c)
        else:
            em.lines.extend(em.comment_lines(c, indent))


def _emit_block(em: Any, st: Stmt, indent: int) -> None:
    for child in st.body or []:
        em.stmt(child, indent)


def _emit_raw(em: Any, st: Stmt, indent: int) -> None:
    for line in (st.raw or "").splitlines() or [""]:
        em.add(indent, line)


def _emit_try(em: Any, st: Stmt, indent: int) -> None:
    """Native ``try`` / ``except`` / ``else`` / ``finally`` emission."""
    pad = " " * indent
    body = _as_list(_get(st, "body", None))
    handlers = _handler_nodes(st)
    orelse = _as_list(_get(st, "orelse", None))
    finalbody = _get(st, "finalbody", None)
    if finalbody is None:
        data = _get(st, "data", None)
        if isinstance(data, dict):
            finalbody = data.get("finalbody")
    finalbody = _as_list(finalbody)

    lines = [pad + "try:"]
    lines.extend(em.body_lines(body, indent + 4))

    for handler in handlers:
        type_node, alias, guard, handler_body = _handler_parts(handler)
        type_text = _exc_text(em, type_node)
        head = "except"
        if guard is not None and not type_text:
            # A guard needs a bound exception to re-raise when it fails.
            type_text = "BaseException"
            alias = alias or "_vibe_exc"
        if type_text:
            head += " " + type_text
        if alias:
            head += " as " + _name(alias)
        lines.append(pad + head + ":")
        body_lines: List[str] = []
        if guard is not None:
            # Python has no ``except ... if`` syntax; test inside the handler.
            body_lines.extend([
                " " * (indent + 4) + "if not (%s):" % em.expr(guard),
                " " * (indent + 8) + "raise",
            ])
        rest = em.body_lines(handler_body, indent + 4)
        if not rest and not body_lines:
            rest = [" " * (indent + 4) + "pass"]
        lines.extend(body_lines + rest)

    if orelse:
        lines.append(pad + "else:")
        lines.extend(em.body_lines(orelse, indent + 4))
    if finalbody:
        lines.append(pad + "finally:")
        lines.extend(em.body_lines(finalbody, indent + 4))
    elif not handlers:
        # ``try:`` alone is a syntax error; keep the generated file parseable.
        lines.append(pad + "finally:")
        lines.append(" " * (indent + 4) + "pass")
    em.lines.extend(lines)


def _emit_raise(em: Any, st: Stmt, indent: int) -> None:
    exc = _get(st, "expr", None)
    if exc is None:
        exc = _get(st, "target", None)
    data = _get(st, "data", None)
    if exc is None and isinstance(data, dict):
        exc = data.get("exc") or data.get("expr")
    if exc is None:
        em.add(indent, "raise")
        return
    text = "raise " + em.expr(exc)
    cause = None
    if isinstance(data, dict):
        cause = data.get("from") or data.get("cause")
    if cause is not None:
        text += " from " + em.expr(cause)
    em.add(indent, text)


def _emit_assert(em: Any, st: Stmt, indent: int) -> None:
    data = _get(st, "data", None)
    data = data if isinstance(data, dict) else {}
    cond = _get(st, "cond", None) or data.get("cond") or data.get("test")
    expr = _get(st, "expr", None)
    if cond is None:
        cond, expr = expr, None  # older IR kept the condition in ``expr``
    message = data.get("msg") or data.get("message") or expr
    text = "assert " + (em.expr(cond) if cond is not None else "False")
    if message is not None:
        text += ", " + em.expr(message)
    em.add(indent, text)


def _fallback(em: Any, st: Stmt, indent: int) -> None:
    """Never crash on an unknown IR kind; keep the legacy best-effort output."""
    em.add(indent, "pass  # unsupported statement: %s" % st.kind)


STMT_HANDLERS = {
    "var": _emit_var,
    "assign": _emit_assign,
    "expr": _emit_expr,
    "return": _emit_return,
    "if": _emit_if,
    "for": _emit_for,
    "while": _emit_while,
    "break": _emit_break,
    "continue": _emit_continue,
    "comment": _emit_comment,
    "block": _emit_block,
    "raw": _emit_raw,
    "try": _emit_try,
    "raise": _emit_raise,
    "assert": _emit_assert,
}


class StmtMixin:
    """Statement-dispatch half of the shared emitter."""

    def body_lines(self, body: List[Stmt], indent: int) -> List[str]:
        child = self.__class__()
        # Keep the protocol table so local annotations resolve to Protocol names.
        child.protocols = getattr(self, "protocols", None)
        child.stmts(body or [], indent)
        if not child.lines:
            child.add(indent, "pass")
        return child.lines

    def if_lines(self, st: Stmt, indent: int) -> List[str]:
        pad = " " * indent
        lines = [pad + "if %s:" % self.expr(st.cond)]
        lines.extend(self.body_lines(st.body, indent + 4))
        orelse = st.orelse or []
        if (len(orelse) == 1 and orelse[0].kind == "if"
                and not orelse[0].comments):
            nested = self.if_lines(orelse[0], indent)
            if nested:
                nested[0] = nested[0].replace("if ", "elif ", 1)
            lines.extend(nested)
        elif orelse:
            lines.append(pad + "else:")
            lines.extend(self.body_lines(orelse, indent + 4))
        return lines

    def stmt(self, st: Stmt, indent: int) -> None:
        """Emit a statement, including comments attached to the node itself."""
        if isinstance(st, Import):
            # Some frontends nest Import nodes inside a `block` statement.
            # `typing.*` names are handled by the module-level combined
            # `from typing import ...` line, so skip them here.  A nested
            # `__future__` import would be a SyntaxError in generated Python,
            # so drop it here as well (module-level ones are filtered in emit).
            if (_is_future_import(st)
                    or str(st.path or "").strip() in (
                        "typing.Protocol", "typing.runtime_checkable", "typing.Any")):
                return
            self.lines.extend(self.import_lines(st, indent))
            return
        if st.kind == "comment":  # the comment node handles its own placement
            self._stmt_body(st, indent)
            return
        comments = list(st.comments or [])
        start = len(self.lines)
        for c in comments:
            if c.placement == "before":
                self.lines.extend(self.comment_lines(c, indent))
        self._stmt_body(st, indent)
        for c in comments:
            if c.placement == "inline":
                target = start if start < len(self.lines) else len(self.lines) - 1
                if target >= 0:
                    self.lines[target] += self.comment_text(c)
                else:
                    self.lines.extend(self.comment_lines(c, indent))
        for c in comments:
            if c.placement == "after":
                self.lines.extend(self.comment_lines(c, indent))

    def _stmt_body(self, st: Stmt, indent: int) -> None:
        STMT_HANDLERS.get(st.kind, _fallback)(self, st, indent)

    def stmts(self, items: List[Stmt], indent: int) -> None:
        for st in items or []:
            self.stmt(st, indent)
