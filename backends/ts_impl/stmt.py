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
