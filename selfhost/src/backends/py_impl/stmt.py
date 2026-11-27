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
            # `from typing import ...` line, so skip them here.
            if str(st.path or "").strip() not in (
                    "typing.Protocol", "typing.runtime_checkable", "typing.Any"):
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
