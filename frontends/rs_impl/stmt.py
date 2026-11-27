"""Simple statements and comment helpers for the C-style frontends.

``_parse_simple`` recognises one physical statement (jumps, returns, variable
declarations, ++/--, assignments and plain expressions) through an ordered
registry of ``(matcher, handler)`` pairs.  The final handler doubles as the
fallback: an unrecognised expression becomes ``Stmt("raw", raw=line)`` so no
source text is silently dropped.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

try:  # package import (cli.py / tests)
    from ... import vibeir as ir
except (ImportError, ValueError):  # direct import / script use
    import vibeir as ir

from .expr import _expr
from .lex import _string_end, _char_end


_CS_DECL_RE = re.compile(
    r'^(?:(?:public|private|protected|internal|static|readonly|const|volatile|unsafe|new|extern|partial)\s+)*'
    r'(?P<type>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:<[^;=]+>)?(?:\[\])?(?:\?)?)'
    r'\s+(?P<name>[A-Za-z_]\w*)\s*(?:=\s*(?P<expr>.*))?$', re.S)

_RUST_VAR_RE = re.compile(
    r'^(?:let|const)\s+(?P<mut>mut\s+)?(?P<name>[A-Za-z_]\w*)\s*'
    r'(?::\s*(?P<type>[^=]+?))?\s*(?:=\s*(?P<expr>.*))?$', re.S)

_RETURN_RE = re.compile(r'^return\b\s*(.*)$', re.S)
_INC_RE = re.compile(r'^(.+?)\+\+$', re.S)
_DEC_RE = re.compile(r'^(.+?)--$', re.S)

_JUMP_WORDS = frozenset(("break", "continue"))


def _split_assignment(body: str) -> Optional[Tuple[str, str, str]]:
    n = len(body)
    depth = 0
    i = 0
    while i < n:
        c = body[i]
        se = _string_end(body, i)
        if se is not None and c in '"rRbB@$':
            i = se
            continue
        ce = _char_end(body, i)
        if ce is not None:
            i = ce
            continue
        if c in '([':
            depth += 1
        elif c in ')]':
            depth = max(0, depth - 1)
        elif depth == 0 and c == '=':
            prev = body[i - 1] if i else ''
            nxt = body[i + 1] if i + 1 < n else ''
            if nxt == '>' or (prev in '=!<>=' and nxt == '='):
                i += 1
                continue
            if prev in '+-*/%&|^':
                return body[:i - 1].strip(), prev, body[i + 1:].strip()
            return body[:i].strip(), '=', body[i + 1:].strip()
        i += 1
    return None


# -- registry handlers --------------------------------------------------------
# matcher(body, lang) -> payload | None;  handler(body, text, payload, lang)
# -> list[Stmt].  Order is significant: control flow precedes declarations,
# which precede operators, which precede a plain expression.

def _match_jump(body: str, lang: str):
    return body if body in _JUMP_WORDS else None


def _make_jump(body, text, payload, lang) -> List[ir.Stmt]:
    return [ir.Stmt(payload)]


def _match_return(body: str, lang: str):
    return _RETURN_RE.match(body)


def _make_return(body, text, m, lang) -> List[ir.Stmt]:
    rest = m.group(1).strip()
    return [ir.Stmt("return", expr=_expr(rest, lang) if rest else None)]


def _match_var(body: str, lang: str):
    regex = _RUST_VAR_RE if lang == "rust" else _CS_DECL_RE
    return regex.match(body)


def _make_var(body, text, m, lang) -> List[ir.Stmt]:
    if lang == "rust":
        return [ir.Stmt(
            "var", name=m.group("name"),
            vtype=ir.parse_type(m.group("type")) if m.group("type") else None,
            expr=_expr(m.group("expr"), lang) if m.group("expr") else None,
            mutable=bool(m.group("mut")))]
    return [ir.Stmt(
        "var", name=m.group("name"), vtype=ir.parse_type(m.group("type")),
        expr=_expr(m.group("expr"), lang) if m.group("expr") else None,
        mutable=True)]


def _match_inc(body: str, lang: str):
    return _INC_RE.match(body)


def _make_inc(body, text, m, lang) -> List[ir.Stmt]:
    target = _expr(m.group(1), lang)
    return [ir.Stmt("assign", target=target,
                    expr=ir.binary(target, "+", ir.literal(1)))]


def _match_dec(body: str, lang: str):
    return _DEC_RE.match(body)


def _make_dec(body, text, m, lang) -> List[ir.Stmt]:
    target = _expr(m.group(1), lang)
    return [ir.Stmt("assign", target=target,
                    expr=ir.binary(target, "-", ir.literal(1)))]


def _match_assign(body: str, lang: str):
    return _split_assignment(body)


def _make_assign(body, text, asg, lang) -> List[ir.Stmt]:
    target_text, op, rhs_text = asg
    target = _expr(target_text, lang)
    rhs = _expr(rhs_text, lang)
    if op != "=":
        rhs = ir.binary(target, op, rhs)
    return [ir.Stmt("assign", target=target, expr=rhs)]


_SIMPLE_STATEMENT_HANDLERS = (
    ("jump", _match_jump, _make_jump),
    ("return", _match_return, _make_return),
    ("var", _match_var, _make_var),
    ("increment", _match_inc, _make_inc),
    ("decrement", _match_dec, _make_dec),
    ("assign", _match_assign, _make_assign),
)


def _parse_simple(text: str, lang: str = "rust") -> List[ir.Stmt]:
    body = text.strip()
    if body.endswith(';'):
        body = body[:-1].rstrip()
    if not body:
        return []
    for _name, matcher, handler in _SIMPLE_STATEMENT_HANDLERS:
        payload = matcher(body, lang)
        if payload:
            return handler(body, text, payload, lang)
    # Fallback: never drop an unrecognised statement.
    e = _expr(body, lang)
    if e.kind == "raw":
        return [ir.Stmt("raw", raw=text)]
    return [ir.Stmt("expr", expr=e)]


def _comment_stmt(c: ir.Comment) -> ir.Stmt:
    return ir.Stmt("comment", comments=[c])


def _fold_stmt_to_module_comments(stmt: ir.Stmt, module: ir.Module) -> None:
    if stmt.kind == "comment":
        module.comments.extend(stmt.comments)
    else:
        module.comments.append(ir.Comment(stmt.raw or stmt.kind, "line", "before"))
