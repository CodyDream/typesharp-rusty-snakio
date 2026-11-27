"""Statement emission for the TypeScript backend (VibeIR -> TypeScript).

Statements append to the shared emitter's ``lines``; each statement kind has a
small handler in ``STMT_HANDLERS`` so unsupported kinds fall back safely.
"""
from __future__ import annotations

from typing import Any, List

from vibeir import Stmt

from .expr import _is_dict_expr, _is_dict_type, _name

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

    Accepts dedicated handler dataclasses, mappings, ``Stmt(kind="except")``
    nodes and ``(type, name, body)`` tuples so new and older frontends both
    render something sensible.
    """
    if isinstance(handler, (tuple, list)):
        values = list(handler)
        if values and all(hasattr(v, "kind") or isinstance(v, dict)
                          for v in values):
            return None, "", None, values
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
    """Render an exception type as a TypeScript expression (class name)."""
    if node is None:
        return ""
    if isinstance(node, str):
        return _name(node)
    if hasattr(node, "kind") or isinstance(node, dict):
        if str(_get(node, "kind", "") or "") == "literal":
            value = _get(node, "value", None)
            if isinstance(value, (list, tuple)):
                return " || ".join(
                    em.expr(v) if not isinstance(v, str) else _name(v)
                    for v in value)
        try:
            return em.expr(node)
        except Exception:
            pass
    name = str(_get(node, "name", "") or _get(node, "value", "") or "").strip()
    return _name(name) if name else ""


# ---------------------------------------------------------------------------
# statement handlers
# ---------------------------------------------------------------------------

def _remember_dict(em: Any, name: object, expr: Any, vtype: Any = None) -> None:
    """Track a name that now holds a dict for later ``.get`` / ``in`` rendering."""
    text = str(name if name is not None else "").strip()
    if not text:
        return
    names = getattr(em, "dict_names", None)
    if names is None:
        names = em.dict_names = set()
    if _is_dict_expr(em, expr) or _is_dict_type(vtype):
        names.add(text)


def _emit_var(em: Any, st: Stmt, indent: int) -> None:
    name = _name(st.name)
    keyword = "const" if not st.mutable else "let"
    if st.expr is None:  # const requires an initializer
        keyword = "let"
    annotation = (": " + em.type_text(st.vtype)) if st.vtype is not None else ""
    _remember_dict(em, st.name, st.expr, st.vtype)
    if st.expr is not None:
        em.add(indent, "%s %s%s = %s;" % (
            keyword, name, annotation, em.expr(st.expr)))
    else:
        em.add(indent, "%s %s%s;" % (keyword, name, annotation))


def _emit_assign(em: Any, st: Stmt, indent: int) -> None:
    target = st.target
    if target is not None and getattr(target, "kind", None) == "ident":
        _remember_dict(em, target.value, st.expr)
    rhs = em.expr(st.expr) if st.expr is not None else "null"
    em.add(indent, "%s = %s;" % (em.expr(target), rhs))


def _emit_expr(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "%s;" % em.expr(st.expr))


def _emit_return(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "return" + (
        " " + em.expr(st.expr) if st.expr is not None else "") + ";")


def _emit_if(em: Any, st: Stmt, indent: int) -> None:
    em.lines.extend(em.if_lines(st, indent))


def _emit_for(em: Any, st: Stmt, indent: int) -> None:
    if st.name:
        head = "for (const %s of %s)" % (
            _name(st.name), em.expr(st.expr))
    else:
        head = "for (;;)"
    lines = [" " * indent + head + " {"]
    lines.extend(em.body_lines(st.body, indent + 4))
    lines.append(" " * indent + "}")
    em.lines.extend(lines)


def _emit_while(em: Any, st: Stmt, indent: int) -> None:
    lines = [" " * indent + "while (%s) {" % em.expr(st.cond)]
    lines.extend(em.body_lines(st.body, indent + 4))
    lines.append(" " * indent + "}")
    em.lines.extend(lines)


def _emit_break(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "break;")


def _emit_continue(em: Any, st: Stmt, indent: int) -> None:
    em.add(indent, "continue;")


def _emit_comment(em: Any, st: Stmt, indent: int) -> None:
    for c in st.comments or []:
        if c.placement == "inline" and em.lines:
            em.lines[-1] += em.comment_text(c)
        else:
            em.lines.extend(em.comment_lines(c, indent))


def _emit_block(em: Any, st: Stmt, indent: int) -> None:
    if not any(isinstance(child, Stmt) for child in (st.body or [])):
        return  # nothing renderable (e.g. a block holding only imports)
    em.lines.extend(em.braced_body(st.body, indent))


def _emit_raw(em: Any, st: Stmt, indent: int) -> None:
    for line in (st.raw or "").splitlines() or [""]:
        em.add(indent, line)


def _handler_chain_lines(em: Any, handlers: List[Any], indent: int) -> List[str]:
    """Render the body of ``catch (e)`` as an if/else-if instanceof chain."""
    pad = " " * indent
    typed = []
    bare = None
    for handler in handlers:
        type_node, alias, guard, body = _handler_parts(handler)
        text = _exc_text(em, type_node)
        if not text:
            bare = (alias, guard, body)
        else:
            typed.append((text, alias, guard, body))

    lines: List[str] = []
    for index, (text, alias, guard, body) in enumerate(typed):
        cond = "e instanceof %s" % text
        if guard is not None:
            cond += " && (%s)" % em.expr(guard)
        keyword = "if" if index == 0 else "else if"
        lines.append(pad + "%s (%s) {" % (keyword, cond))
        if alias and alias != "e":
            lines.append(" " * (indent + 4) + "const %s = e;" % _name(alias))
        lines.extend(em.body_lines(body, indent + 4))
        lines.append(pad + "}")

    if bare is not None:
        alias, guard, body = bare
        inner: List[str] = []
        if alias and alias != "e":
            inner.append(" " * (indent + 4) + "const %s = e;" % _name(alias))
        if guard is not None:
            inner.append(" " * (indent + 4) + "if (%s) {" % em.expr(guard))
            inner.extend(em.body_lines(body, indent + 8))
            inner.append(" " * (indent + 4) + "}")
            inner.append(" " * (indent + 4) + "else {")
            inner.append(" " * (indent + 8) + "throw e;")
            inner.append(" " * (indent + 4) + "}")
        else:
            inner.extend(em.body_lines(body, indent + (4 if typed else 0)))
        if typed:
            lines.append(pad + "else {")
            lines.extend(inner)
            lines.append(pad + "}")
        else:
            lines.extend(inner)
    elif typed:
        lines.append(pad + "else {")
        lines.append(" " * (indent + 4) + "throw e;")
        lines.append(pad + "}")

    if not lines:
        lines.append(pad + "throw e;")
    return lines


def _emit_try(em: Any, st: Stmt, indent: int) -> None:
    """``try`` / ``catch (e)`` / optional ``finally`` and Python-style ``else``."""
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

    def core(shift: int) -> List[str]:
        p = " " * (indent + shift)
        lines = [p + "try {"]
        lines.extend(em.body_lines(body, indent + shift + 4))
        lines.append(p + "}")
        lines.append(p + "catch (e) {")
        saved = getattr(em, "catch_var", "")
        em.catch_var = "e"
        try:
            lines.extend(_handler_chain_lines(em, handlers, indent + shift + 4))
        finally:
            em.catch_var = saved
        lines.append(p + "}")
        return lines

    if finalbody and orelse:
        # JS/TS requires ``finally`` directly after ``catch``; wrapping the
        # inner try/catch plus the ``else`` block in an outer try preserves
        # Python's ordering and keeps the exception out of the inner handlers.
        lines = [pad + "try {"]
        lines.extend(core(4))
        lines.extend(em.body_lines(orelse, indent + 4))
        lines.append(pad + "}")
        lines.append(pad + "finally {")
        lines.extend(em.body_lines(finalbody, indent + 4))
        lines.append(pad + "}")
        em.lines.extend(lines)
        return

    lines = core(0)
    if finalbody:
        lines.append(pad + "finally {")
        lines.extend(em.body_lines(finalbody, indent + 4))
        lines.append(pad + "}")
    em.lines.extend(lines)
    if orelse:
        em.lines.extend(em.body_lines(orelse, indent))


def _emit_raise(em: Any, st: Stmt, indent: int) -> None:
    exc = _get(st, "expr", None)
    if exc is None:
        exc = _get(st, "target", None)
    data = _get(st, "data", None)
    if exc is None and isinstance(data, dict):
        exc = data.get("exc") or data.get("expr")
    if exc is None:
        catch_var = getattr(em, "catch_var", "")
        em.add(indent, "throw %s;" % (catch_var if catch_var else "new Error()"))
        return
    em.add(indent, "throw %s;" % em.expr(exc))


def _emit_assert(em: Any, st: Stmt, indent: int) -> None:
    data = _get(st, "data", None)
    data = data if isinstance(data, dict) else {}
    cond = _get(st, "cond", None) or data.get("cond") or data.get("test")
    if cond is None:
        cond = _get(st, "expr", None) or data.get("expr")
    text = em.expr(cond) if cond is not None else "false"
    em.add(indent, 'if (!(%s)) throw new Error("assertion failed");' % text)


def _fallback(em: Any, st: Stmt, indent: int) -> None:
    """Never crash on an unknown IR kind; keep the legacy best-effort output."""
    em.add(indent, "// unsupported statement: %s" % st.kind)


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
        # Method bodies must still know their receiver (``self`` -> ``this``)
        # and the set of class names (so class calls become ``new``).
        child.receiver = getattr(self, "receiver", "")
        child.class_names = getattr(self, "class_names", set())
        child.protocol_members_map = getattr(self, "protocol_members_map", {})
        child.print_types = getattr(self, "print_types", None)
        child.dict_names = set(getattr(self, "dict_names", ()))
        child.catch_var = getattr(self, "catch_var", "")
        child.stmts(body or [], indent)
        # A dict assigned in a nested block is still a dict afterwards.
        getattr(self, "dict_names", set()).update(child.dict_names)
        return child.lines

    def braced_body(self, body: List[Stmt], indent: int) -> List[str]:
        lines = [" " * indent + "{"]
        lines.extend(self.body_lines(body, indent + 4))
        lines.append(" " * indent + "}")
        return lines

    def if_lines(self, st: Stmt, indent: int) -> List[str]:
        pad = " " * indent
        lines = [pad + "if (%s) {" % self.expr(st.cond)]
        lines.extend(self.body_lines(st.body, indent + 4))
        orelse = st.orelse or []
        if (len(orelse) == 1 and orelse[0].kind == "if"
                and not orelse[0].comments):
            nested = self.if_lines(orelse[0], indent)
            if nested:
                nested[0] = pad + "} else " + nested[0][len(pad):]
            lines.extend(nested)
        elif orelse:
            lines.append(pad + "} else {")
            lines.extend(self.body_lines(orelse, indent + 4))
            lines.append(pad + "}")
        else:
            lines.append(pad + "}")
        return lines

    def stmt(self, st: Stmt, indent: int) -> None:
        """Emit a statement, including comments attached to the node itself."""
        if not isinstance(st, Stmt):
            # Frontends may leave Import nodes inside a statement block; they
            # belong at module level and have no TS meaning here.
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
