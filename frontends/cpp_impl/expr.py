"""C++ expression tokenizer / recursive-descent parser.

Supports literals, identifiers, calls, indexing, fields, casts (C-style and
named ``*_cast<T>``), ``new`` and unary/binary operators.  Unknown spellings
become ``Expr("raw")`` so no source text is dropped.
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

import vibeir

from . import simd
from .types import _convert_type, _is_type_spelling


_TOKEN_RE = re.compile(
    r"""
      \s+
    | (?P<str>"(?:\\.|[^"\\])*")
    | (?P<char>'(?:\\.|[^'\\])*')
    | (?P<num>0[xX][0-9a-fA-F]+[uUlL]*|(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?[fFdDlLuU]*)
    | (?P<ident>[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*)
    | (?P<op><<=|>>=|\+\+|--|->|<<|>>|<=|>=|==|!=|&&|\|\||\+=|-=|\*=|/=|%=|&=|\|=|\^=|::|[+\-*/%=<>!&|^~?:,.()\[\]])
    | (?P<other>.)
    """, re.X)


def _tokenize(text: str) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for m in _TOKEN_RE.finditer(text):
        kind = m.lastgroup or ""
        if kind in ("str", "char", "num", "ident", "op", "other"):
            out.append((kind, m.group()))
    return out


_ESCAPES: Dict[str, str] = {
    "n": "\n", "t": "\t", "r": "\r", "0": "\0", "a": "\a", "b": "\b",
    "f": "\f", "v": "\v", "\\": "\\", '"': '"', "'": "'", "?": "?",
}


def _decode_literal(token: str) -> str:
    body = token[1:-1]
    out: List[str] = []
    i = 0
    while i < len(body):
        if body[i] == "\\" and i + 1 < len(body):
            out.append(_ESCAPES.get(body[i + 1], body[i + 1]))
            i += 2
        else:
            out.append(body[i])
            i += 1
    return "".join(out)


_UNARY_OPS = frozenset(("!", "~", "-", "+", "++", "--", "*", "&"))
_ASSIGNMENT_OPS = frozenset(("=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>="))


# -- precedence ladder --------------------------------------------------------
# Each level delegates to the next; the table keeps the ordering explicit and
# replaces a chain of one-line wrapper methods.
_PRECEDENCE_LEVELS = (
    ("||",), ("&&",), ("|",), ("^",), ("&",),
    ("==", "!="), ("<", ">", "<=", ">="), ("<<", ">>"),
    ("+", "-"), ("*", "/", "%"),
)


class _ExprParser:
    def __init__(self, text: str):
        self.text = text
        self.tokens = _tokenize(text)
        self.pos = 0
        # multi-character casts (static_cast<T>(x)) are handled by a pre-check
        self.cast_prefix: Optional[Tuple[str, int]] = None

    # -- token helpers -------------------------------------------------
    def _peek(self, offset: int = 0) -> Optional[Tuple[str, str]]:
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else None

    def _tok(self) -> Optional[str]:
        t = self._peek()
        if t is None:
            return None
        self.pos += 1
        return t[1]

    def _is_op(self, value: str) -> bool:
        t = self._peek()
        return t is not None and t[1] == value

    def _take_op(self, value: str) -> bool:
        if self._is_op(value):
            self.pos += 1
            return True
        return False

    def _match_close(self, open_at: int, opener: str, closer: str) -> Optional[int]:
        depth = 0
        for j in range(open_at, len(self.tokens)):
            tok = self.tokens[j][1]
            if tok == opener:
                depth += 1
            elif tok == closer:
                depth -= 1
                if depth == 0:
                    return j
        return None

    def _level(self, sub, ops: Tuple[str, ...]) -> vibeir.Expr:
        left = sub()
        while True:
            t = self._peek()
            if t is None or t[1] not in ops:
                return left
            op = self._tok()
            left = vibeir.binary(left, op or "", sub())

    # -- entry ---------------------------------------------------------
    def parse(self) -> vibeir.Expr:
        if not self.tokens:
            return vibeir.Expr("raw", raw=self.text.strip())
        if any(t[1] == "?" for t in self.tokens):
            return vibeir.Expr("raw", raw=self.text.strip())
        # named casts: static_cast<int>(x), reinterpret_cast<T*>(p), ...
        c = self._named_cast()
        if c is not None:
            return c
        e = self._assignment()
        if self.pos < len(self.tokens):
            return vibeir.Expr("raw", raw=self.text.strip())
        return e

    def _named_cast(self) -> Optional[vibeir.Expr]:
        t = self._peek()
        if t is None or t[0] != "ident" or not t[1].endswith("_cast"):
            return None
        if self._peek(1) is None or self._peek(1)[1] != "<":
            return None
        save = self.pos
        self.pos += 2
        depth, parts = 1, []
        while self.pos < len(self.tokens) and depth:
            tok = self._tok()
            if tok == "<":
                depth += 1
            elif tok == ">":
                depth -= 1
                if depth == 0:
                    break
            if tok is not None:
                parts.append(tok)
        vtype = _convert_type("".join(parts))
        if self._take_op("("):
            inner = self._assignment()
            self._take_op(")")
            return vibeir.Expr("cast", vtype=vtype, right=inner)
        self.pos = save
        return None

    # The ladder is built from _PRECEDENCE_LEVELS: the last level calls
    # _unary(), and each earlier level calls the one below it.
    def _precedence(self, index: int) -> vibeir.Expr:
        if index >= len(_PRECEDENCE_LEVELS):
            return self._unary()
        sub = lambda: self._precedence(index + 1)
        return self._level(sub, _PRECEDENCE_LEVELS[index])

    def _assignment(self) -> vibeir.Expr:
        left = self._precedence(0)
        t = self._peek()
        if t is not None and t[1] in _ASSIGNMENT_OPS:
            op = self._tok() or "="
            right = self._assignment()
            op = op[:-1] if op.endswith("=") else op
            return vibeir.binary(left, op, right)
        return left

    def _unary(self) -> vibeir.Expr:
        t = self._peek()
        if t is None:
            return vibeir.Expr("raw", raw=self.text.strip())
        op = t[1]
        if op in _UNARY_OPS:
            self.pos += 1
            return vibeir.Expr("unary", op=op, right=self._unary())
        if op == "new":
            self.pos += 1
            type_parts: List[str] = []
            while True:
                nt = self._peek()
                if nt is None or nt[1] in ("(", ")", ",", ";", "=", "+", "-", "*", "/"):
                    break
                type_parts.append(self._tok() or "")
            name = "".join(type_parts)
            args = self._call_args() if self._take_op("(") else []
            return vibeir.Expr("new", value=name, args=args)
        if op == "sizeof":
            self.pos += 1
            return vibeir.Expr("raw", raw=self.text.strip())
        # C-style cast: (int)x
        if op == "(":
            close = self._match_close(self.pos, "(", ")")
            if close is not None and close + 1 < len(self.tokens):
                inner_tokens = self.tokens[self.pos + 1:close]
                spelling = "".join(t[1] for t in inner_tokens)
                if inner_tokens and (
                    inner_tokens[0][0] == "ident"
                    or inner_tokens[0][1] in ("*", "&")
                ) and _is_type_spelling(spelling):
                    self.pos = close + 1
                    vt = _convert_type(spelling)
                    return vibeir.Expr("cast", vtype=vt, right=self._unary())
        return self._postfix()

    def _postfix(self) -> vibeir.Expr:
        e = self._primary()
        while True:
            if self._take_op("("):
                e = vibeir.call(e, self._call_args())
                continue
            if self._take_op("["):
                idx = self._assignment()
                self._take_op("]")
                e = vibeir.Expr("index", target=e, args=[idx])
                continue
            if self._is_op(".") or self._is_op("->"):
                self.pos += 1
                name = self._tok()
                e = vibeir.Expr("field", value=name or "", target=e)
                continue
            if self._is_op("++") or self._is_op("--"):
                op = self._tok() or "++"
                e = vibeir.Expr("unary", op="post" + op, right=e)
                continue
            return e

    def _call_args(self) -> List[vibeir.Expr]:
        args: List[vibeir.Expr] = []
        if self._take_op(")"):
            return args
        while self.pos < len(self.tokens):
            args.append(self._assignment())
            if self._take_op(","):
                continue
            self._take_op(")")
            break
        return args

    def _primary(self) -> vibeir.Expr:
        t = self._peek()
        if t is None:
            return vibeir.Expr("raw", raw=self.text.strip())
        kind, value = t
        self.pos += 1
        match (kind, value):
            case ("str", _):
                return vibeir.literal(_decode_literal(value))
            case ("char", _):
                return vibeir.literal(_decode_literal(value))
            case ("num", _):
                low = value.lower()
                if low in ("true", "false"):
                    return vibeir.literal(low == "true")
                if any(ch in low for ch in ".ef") and not low.startswith("0x"):
                    try:
                        return vibeir.literal(float(re.sub(r"[fFdDlLuU]$", "", value)))
                    except ValueError:
                        return vibeir.Expr("raw", raw=value)
                try:
                    return vibeir.literal(int(re.sub(r"[uUlL]+$", "", value), 0))
                except ValueError:
                    return vibeir.Expr("raw", raw=value)
            case ("ident", _):
                low = value.lower()
                if low in ("true", "false"):
                    return vibeir.literal(low == "true")
                if low in ("nullptr", "null", "nullprt"):
                    return vibeir.literal(None)
                return vibeir.ident(value)
            case (_, "("):
                inner = self._assignment()
                self._take_op(")")
                return inner
            case _:
                return vibeir.Expr("raw", raw=value)


def parse_expr(text: str) -> vibeir.Expr:
    """Parse a small C++ expression into VibeIR."""
    return simd.normalize_simd(_ExprParser(text).parse())
