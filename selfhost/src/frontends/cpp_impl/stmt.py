"""C++ statement parsing.

``_parse_statement`` dispatches through an ordered registry of
``(matcher, handler)`` pairs keyed by statement shape (multi-statement line,
cout stream, jumps, control flow, declarations, assignments, ++/-- ...).  The
final fallback always yields ``Stmt("raw")`` (or a raw-flagged expression) so
no source line is silently dropped.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

import vibeir

from .decl import _find_assignment, _find_declarator, _parse_declarators, _split_semicolons
from .expr import parse_expr
from .lex import Seg


_RETURN_RE = re.compile(r"^return\s+(.+?);?\s*$", re.S)
_IF_RE = re.compile(r"^if\s*\((?P<cond>.*)\)\s*(?P<tail>.*)$", re.S)
_WHILE_RE = re.compile(r"^while\s*\((?P<cond>.*)\)\s*(?P<tail>.*)$", re.S)
_FOR_RE = re.compile(r"^for\s*\((?P<header>.*)\)\s*(?P<tail>.*)$", re.S)
_COUT_RE = re.compile(r"^(?:std::)?(?:cout|cerr|clog)\s*<<\s*(.*?);?\s*$", re.S)
_RANGE_FOR_RE = re.compile(
    r"^(?:(?:const|auto)\s+)?(?P<type>.+?)[\s&]+(?P<name>\w+)\s*:\s*(?P<iter>.+)$")
_RAW_KEYWORD_RE = re.compile(r"^(?:do|switch|try|catch|throw|goto|case|default)\b")
_STREAM_END_RE = re.compile(r"(?:std::)?(?:endl|flush|ends)\b")


# -- statement dispatch registry (module level) -------------------------------
# matcher(self, code, seg) -> payload | None
# handler(self, code, seg, payload) -> list[Stmt] | None

def _core(code: str) -> str:
    return code[:-1].strip() if code.endswith(";") else code


def _match_multi(self, code, seg):
    parts = [p for p in _split_semicolons(code) if p]
    return parts if len(parts) > 1 else None


def _make_multi(self, code, seg, parts):
    out: List[vibeir.Stmt] = []
    for part in parts:
        out.extend(self._parse_statement(part, Seg(part, part, seg.no)))
    return out


def _match_cout(self, code, seg):
    return self._parse_cout(code)


def _make_cout(self, code, seg, stmt):
    return [stmt]


def _match_return_void(self, code, seg):
    return code if code in ("return;", "return ;") else None


def _make_return_void(self, code, seg, payload):
    return [vibeir.Stmt("return", expr=None, raw=code)]


def _match_return(self, code, seg):
    return _RETURN_RE.match(code)


def _make_return(self, code, seg, m):
    return [vibeir.Stmt("return", expr=parse_expr(m.group(1)), raw=code)]


def _match_jump(self, code, seg):
    return code if code in ("break;", "continue;") else None


def _make_jump(self, code, seg, payload):
    return [vibeir.Stmt(code[:-1], raw=code)]


def _match_if(self, code, seg):
    return code if code.startswith("if ") else None


def _make_if(self, code, seg, payload):
    return self._parse_if(code)


def _match_while(self, code, seg):
    return code if code.startswith("while ") else None


def _make_while(self, code, seg, payload):
    return self._parse_while(code)


def _match_for(self, code, seg):
    return code if code.startswith("for ") else None


def _make_for(self, code, seg, payload):
    return self._parse_for(code)


def _match_raw_keyword(self, code, seg):
    return code if _RAW_KEYWORD_RE.match(code) else None


def _make_raw_keyword(self, code, seg, payload):
    return [vibeir.Stmt("raw", raw=code)]


def _match_declarators(self, code, seg):
    return _parse_declarators(code)


def _make_declarators(self, code, seg, decls):
    return decls


def _match_assignment(self, code, seg):
    return _find_assignment(_core(code))


def _make_assignment(self, code, seg, found):
    pos, op = found
    core = _core(code)
    lhs = parse_expr(core[:pos].strip())
    rhs = parse_expr(core[pos + len(op):].strip())
    if op != "=":
        rhs = vibeir.binary(lhs, op[:-1], rhs)
    return [vibeir.Stmt("assign", target=lhs, expr=rhs, raw=code)]


def _match_postfix_inc(self, code, seg):
    core = _core(code)
    return core if core.endswith("++") or core.endswith("--") else None


def _make_postfix_inc(self, code, seg, core):
    target_text = core[:-2].strip()
    if not target_text:
        return None
    target = parse_expr(target_text)
    delta = "+" if core.endswith("++") else "-"
    return [vibeir.Stmt("assign", target=target,
                        expr=vibeir.binary(target, delta, vibeir.literal(1)),
                        raw=code)]


def _match_prefix_inc(self, code, seg):
    core = _core(code)
    return core if core.startswith("++") or core.startswith("--") else None


def _make_prefix_inc(self, code, seg, core):
    target_text = core[2:].strip()
    if not target_text:
        return None
    target = parse_expr(target_text)
    delta = "+" if core.startswith("++") else "-"
    return [vibeir.Stmt("assign", target=target,
                        expr=vibeir.binary(target, delta, vibeir.literal(1)),
                        raw=code)]


_STATEMENT_HANDLERS = (
    ("multi", _match_multi, _make_multi),
    ("cout", _match_cout, _make_cout),
    ("return-void", _match_return_void, _make_return_void),
    ("return", _match_return, _make_return),
    ("jump", _match_jump, _make_jump),
    ("if", _match_if, _make_if),
    ("while", _match_while, _make_while),
    ("for", _match_for, _make_for),
    ("raw-keyword", _match_raw_keyword, _make_raw_keyword),
    ("declarators", _match_declarators, _make_declarators),
    ("assign", _match_assignment, _make_assignment),
    ("postfix-inc", _match_postfix_inc, _make_postfix_inc),
    ("prefix-inc", _match_prefix_inc, _make_prefix_inc),
)


def _split_stream(text: str) -> List[str]:
    """Split a cout stream on << tokens that are not inside strings/parens."""
    parts, buf = [], []
    depth, quote, esc = 0, None, False
    i = 0
    while i < len(text):
        c = text[i]
        if quote:
            buf.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'":
            quote = c
            buf.append(c)
            i += 1
            continue
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        if depth == 0 and c == "<" and i + 1 < len(text) and text[i + 1] == "<":
            parts.append("".join(buf))
            buf = []
            i += 2
            continue
        buf.append(c)
        i += 1
    parts.append("".join(buf))
    return [p for p in parts if p.strip()]


class StmtMixin:
    """Statement methods for the composite C++ parser."""

    def _body_or_single(self, tail: str) -> List[vibeir.Stmt]:
        tail = tail.strip()
        if tail:
            out: List[vibeir.Stmt] = []
            for piece in _split_semicolons(tail):
                if piece:
                    out.extend(self._parse_statement(piece, Seg(piece, piece, 0)))
            return out
        if self.i < len(self.segs) and self.segs[self.i].code.strip() == "{":
            brace_comments = list(self.segs[self.i].comments)
            self.i += 1
            inner = self.parse_items(True)
            body = [x for x in inner if isinstance(x, vibeir.Stmt)]
            if brace_comments:
                body.insert(0, vibeir.Stmt("comment", comments=brace_comments))
            return body
        if self.i < len(self.segs):
            seg = self.segs[self.i]
            code = seg.code.strip()
            if code and code != "}" and not code.startswith("else"):
                self.i += 1
                return self._parse_statement(code, seg)
        return []

    def _parse_if(self, code: str) -> List[vibeir.Stmt]:
        m = _IF_RE.match(code)
        if not m:
            return [vibeir.Stmt("raw", raw=code)]
        body = self._body_or_single(m.group("tail"))
        orelse: List[vibeir.Stmt] = []
        if self.i < len(self.segs):
            nxt = self.segs[self.i].code.strip()
            if nxt == "else" or nxt.startswith("else "):
                self.i += 1
                rest = nxt[4:].strip() if nxt.startswith("else ") else ""
                if rest.startswith("if "):
                    orelse = self._parse_if(rest)
                elif rest:
                    orelse = self._body_or_single(rest)
                else:
                    orelse = self._body_or_single("")
        return [vibeir.Stmt("if", cond=parse_expr(m.group("cond")),
                            body=body, orelse=orelse, raw=code)]

    def _parse_while(self, code: str) -> List[vibeir.Stmt]:
        m = _WHILE_RE.match(code)
        if not m:
            return [vibeir.Stmt("raw", raw=code)]
        return [vibeir.Stmt("while", cond=parse_expr(m.group("cond")),
                            body=self._body_or_single(m.group("tail")), raw=code)]

    def _parse_for(self, code: str) -> List[vibeir.Stmt]:
        m = _FOR_RE.match(code)
        if not m:
            return [vibeir.Stmt("raw", raw=code)]
        header, body = m.group("header"), self._body_or_single(m.group("tail"))

        range_for = _RANGE_FOR_RE.match(header)
        if range_for:
            return [vibeir.Stmt("for", name=range_for.group("name"),
                                expr=parse_expr(range_for.group("iter")),
                                body=body, raw=code)]

        parts = _split_semicolons(header)
        loop_var = ""
        if parts:
            init = parts[0].strip()
            dec = _find_declarator(init)
            if dec:
                loop_var = dec[1]
            else:
                im = re.match(r"^([A-Za-z_]\w*)", init)
                loop_var = im.group(1) if im else ""
        # The VibeIR `for` is iterable-shaped; keep the complete C-style header
        # verbatim in a raw expression so a backend can reproduce it faithfully.
        return [vibeir.Stmt("for", name=loop_var,
                            expr=vibeir.Expr("raw", raw=header),
                            body=body, raw=code)]

    def _parse_cout(self, code: str) -> Optional[vibeir.Stmt]:
        m = _COUT_RE.match(code)
        if not m:
            return None
        args: List[vibeir.Expr] = []
        for part in _split_stream(m.group(1)):
            part = part.strip()
            if not part or _STREAM_END_RE.fullmatch(part):
                continue
            args.append(parse_expr(part))
        return vibeir.Stmt("expr", expr=vibeir.call(vibeir.ident("print"), args),
                           raw=code)

    def _fallback_statement(self, code: str, seg: Seg) -> List[vibeir.Stmt]:
        expr_text = code[:-1].strip() if code.endswith(";") else code
        if expr_text and expr_text != "{" and expr_text != "}":
            expr = parse_expr(expr_text)
            if expr.kind == "raw":
                return [vibeir.Stmt("raw", raw=seg.raw or code)]
            return [vibeir.Stmt("expr", expr=expr, raw=code)]
        return [vibeir.Stmt("raw", raw=seg.raw or code)]

    def _parse_statement(self, code: str, seg: Seg) -> List[vibeir.Stmt]:
        code = code.strip()
        for _name, matcher, handler in _STATEMENT_HANDLERS:
            payload = matcher(self, code, seg)
            if payload is None:
                continue
            result = handler(self, code, seg, payload)
            if result is not None:
                return result
        return self._fallback_statement(code, seg)
