"""Expression tokenizer / recursive-descent parser for the C-style frontends.

The tokenizer recognises strings (including Rust raw strings and C# verbatim
strings), chars, numbers, names and operators.  ``_ExprParser`` is shared by
Rust and C#; language-specific behaviour is selected through its ``lang``
argument.  Anything unparseable becomes ``Expr("raw")`` rather than raising.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from typing import List, Optional

try:  # package import (cli.py / tests)
    from ... import vibeir as ir
except (ImportError, ValueError):  # direct import / script use
    import vibeir as ir

from .lex import _string_end, _char_end  # re-exported for downstream modules


@dataclass
class _Tok:
    kind: str
    value: str
    start: int
    end: int


_TOK_RE = re.compile(r'''
    (?P<ws>\s+)
  | (?P<str>(?:[rR][bB]?|[bB][rR])?\#*"(?:\\.|[^"\\])*"|@"(?:[^"]|"")*"|\$"(?:\\.|[^"\\])*")
  | (?P<char>'(?:\\.|[^'\\])')
  | (?P<num>0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|
            \d[\d_]*\.\d[\d_]*(?:[eE][+-]?\d+)?[fFdDlLmM]?|
            \d[\d_]*[eE][+-]?\d+[fFdDlLmM]?|\d[\d_]*[fFdDlLmM]?)
  | (?P<name>[A-Za-z_][A-Za-z_0-9]*)
  | (?P<op><<|>>|::|->|=>|==|!=|<=|>=|&&|\|\||\+=|-=|\*=|/=|%=|\.\.=|\.\.|\?\?)
  | (?P<punct>[+\-*/%<>=!&|^~?:\[\]().,{};])
''', re.X)

_PREC = {
    "..": 0, "..=": 0, "as": 0,
    "||": 1, "??": 1,
    "&&": 2,
    "==": 3, "!=": 3,
    "<": 4, ">": 4, "<=": 4, ">=": 4,
    "|": 5, "^": 6, "&": 7,
    "<<": 8, ">>": 8,
    "+": 9, "-": 9,
    "*": 10, "/": 10, "%": 10,
}

# Infix operators that consume a type spelling instead of a right expression.
_TYPE_OPERATORS = frozenset(("as",))
# Rust macros whose output is the canonical ``print`` call.
_PRINT_MACROS = frozenset(("println", "print", "eprintln", "eprint"))
# C# ``Console.<field>`` members that mean "print".
_PRINT_FIELD_METHODS = frozenset(("WriteLine", "Write"))
# Unary prefixes accepted by both languages.
_UNARY_OPS = frozenset(("!", "-", "+", "~", "&", "*"))
# Token kinds accepted inside a type spelling after ``as`` / ``new``.
_TYPE_PARTS = frozenset(("name", "::", "<", ">", ",", "*", "&", "?", "[", "]"))
_CS_NEW_TYPE_PARTS = frozenset(("name", ".", "<", ">", ",", "?", "[", "]"))


def _decode_string(text: str) -> str:
    try:
        if text.startswith('@"'):
            return text[2:-1].replace('""', '"')
        m = re.match(r'(?:[rR][bB]?|[bB][rR])?(#+)"', text)
        if m and m.group(1):
            close = '"' + m.group(1)
            start = text.index('"') + 1
            return text[start:text.rfind(close)]
        if text.startswith('$"'):
            text = '"' + text[2:]
        if text.startswith(('r"', 'R"', 'b"', 'B"')):
            text = text[1:]
        return ast.literal_eval(text)
    except Exception:
        return text[1:-1] if len(text) >= 2 else text


def _decode_number(text: str):
    s = text.replace('_', '')
    low = s.lower()
    if low.startswith('0x'):
        return int(s, 16)
    if low.startswith('0b'):
        return int(s, 2)
    if low.startswith('0o'):
        return int(s, 8)
    if any(ch in s for ch in '.eE') or low.endswith(('f', 'd', 'm')):
        try:
            return float(re.sub(r'[fFdDmM]$', '', s))
        except ValueError:
            return text
    try:
        return int(re.sub(r'[lLuU]+$', '', s))
    except ValueError:
        return text


class _ExprParser:
    def __init__(self, text: str, lang: str = "rust"):
        self.text = text.strip()
        self.lang = lang
        self.tokens = self._tokenize(self.text)
        self.i = 0

    @staticmethod
    def _tokenize(text: str) -> List[_Tok]:
        out: List[_Tok] = []
        pos = 0
        while pos < len(text):
            m = _TOK_RE.match(text, pos)
            if m is None:
                out.append(_Tok("bad", text[pos], pos, pos + 1))
                pos += 1
                continue
            kind = m.lastgroup
            if kind and kind != "ws":
                out.append(_Tok(kind, m.group(), m.start(), m.end()))
            pos = m.end()
        return out

    def _peek(self) -> Optional[_Tok]:
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def _take(self) -> _Tok:
        t = self._peek()
        if t is None:
            raise ValueError("unexpected end of expression")
        self.i += 1
        return t

    def _accept(self, value: str) -> bool:
        t = self._peek()
        if t is not None and t.value == value:
            self.i += 1
            return True
        return False

    def parse(self) -> ir.Expr:
        try:
            e = self._binary(0)
            if self.i < len(self.tokens):
                raise ValueError("leftover tokens")
            if self.lang == "csharp":
                e = self._normalize_print(e)
            return e
        except Exception:
            return ir.Expr("raw", raw=self.text)

    def _binary(self, min_prec: int) -> ir.Expr:
        left = self._unary()
        while True:
            t = self._peek()
            if t is None:
                break
            op = t.value
            prec = _PREC.get(op)
            if prec is None or prec < min_prec:
                break
            self._take()
            if op in _TYPE_OPERATORS:
                parts: List[str] = []
                while True:
                    q = self._peek()
                    if q is None:
                        break
                    if q.kind == "name" or q.value in _TYPE_PARTS:
                        parts.append(q.value)
                        self._take()
                    else:
                        break
                left = ir.Expr("cast", vtype=ir.parse_type("".join(parts)), right=left)
            else:
                right = self._binary(prec + 1)
                left = ir.binary(left, op, right)
        return left

    def _unary(self) -> ir.Expr:
        t = self._peek()
        if t is not None and t.value in _UNARY_OPS:
            self._take()
            return ir.Expr("unary", op=t.value, right=self._unary())
        if self.lang == "csharp" and t is not None and t.kind == "name" and t.value == "new":
            self._take()
            parts: List[str] = []
            while True:
                q = self._peek()
                if q is None:
                    break
                if q.kind == "name" or q.value in _CS_NEW_TYPE_PARTS:
                    parts.append(q.value)
                    self._take()
                else:
                    break
            args: List[ir.Expr] = []
            if self._peek() is not None and self._peek().value == "(":
                args = self._args()
            elif self._peek() is not None and self._peek().value == "{":
                # array / collection initializer
                self._take()
                if self._peek() is not None and self._peek().value != "}":
                    args.append(self._binary(0))
                    while self._accept(","):
                        if self._peek() is not None and self._peek().value == "}":
                            break
                        args.append(self._binary(0))
                if not self._accept("}"):
                    raise ValueError("missing }")
            return ir.Expr("new", value="".join(parts), args=args)
        return self._postfix()

    def _postfix(self) -> ir.Expr:
        e = self._atom()
        while True:
            t = self._peek()
            if t is None:
                break
            if t.value == "(":
                e = ir.call(e, self._args())
            elif t.value == "[":
                self._take()
                idx = self._binary(0)
                if not self._accept("]"):
                    raise ValueError("missing ]")
                e = ir.Expr("index", target=e, args=[idx])
            elif t.value == ".":
                self._take()
                name = self._take()
                if name.kind != "name":
                    raise ValueError("expected field name")
                e = ir.Expr("field", target=e, value=name.value)
            elif self.lang == "rust" and t.value == "::":
                self._take()
                name = self._take()
                if name.kind != "name":
                    raise ValueError("expected path segment")
                e = ir.Expr("field", target=e, value=name.value)
            else:
                break
        return e

    # -- atoms: registry keyed by token kind --------------------------------

    def _atom_paren(self) -> ir.Expr:
        if self._accept(")"):
            return ir.literal(None)
        e = self._binary(0)
        if not self._accept(")"):
            raise ValueError("missing )")
        return e

    def _atom_str(self, t: _Tok) -> ir.Expr:
        return ir.literal(_decode_string(t.value))

    def _atom_char(self, t: _Tok) -> ir.Expr:
        try:
            return ir.literal(ast.literal_eval(t.value))
        except Exception:
            return ir.literal(t.value[1:-1])

    def _atom_num(self, t: _Tok) -> ir.Expr:
        return ir.literal(_decode_number(t.value))

    def _atom_name(self, t: _Tok) -> ir.Expr:
        value = t.value
        if value == "true":
            return ir.literal(True)
        if value == "false":
            return ir.literal(False)
        if self.lang == "csharp" and value == "null":
            return ir.literal(None)
        if self.lang == "rust" and self._accept("!"):
            if self._peek() is not None and self._peek().value == "[":
                self._take()
                args: List[ir.Expr] = []
                if self._peek() is not None and self._peek().value != "]":
                    args.append(self._binary(0))
                    while self._accept(","):
                        args.append(self._binary(0))
                if not self._accept("]"):
                    raise ValueError("missing ]")
                return ir.call(ir.ident(value), args)
            if self._peek() is not None and self._peek().value == "(":
                name = "print" if value in _PRINT_MACROS else value
                return ir.call(ir.ident(name), self._args())
            raise ValueError("unsupported macro")
        return ir.ident(value)

    # Handlers receive ``(parser, token)``; the ``("`` case is checked first in
    # ``_atom`` so lookups stay keyed by token kind.
    _ATOM_HANDLERS = {
        "punct": lambda self, t: self._atom_paren(),
        "str": _atom_str,
        "char": _atom_char,
        "num": _atom_num,
        "name": _atom_name,
    }

    def _atom(self) -> ir.Expr:
        t = self._take()
        if t.value == "(":
            return self._atom_paren()
        handler = self._ATOM_HANDLERS.get(t.kind)
        if handler is None:
            raise ValueError("unexpected token " + repr(t.value))
        return handler(self, t)

    def _args(self) -> List[ir.Expr]:
        if not self._accept("("):
            raise ValueError("expected (")
        args: List[ir.Expr] = []
        if self._accept(")"):
            return args
        while True:
            args.append(self._binary(0))
            if self._accept(")"):
                break
            if not self._accept(","):
                raise ValueError("expected , or )")
            if self._accept(")"):
                break
        return args

    # -- C# print normalization ------------------------------------------------

    def _normalize_print(self, e: Optional[ir.Expr]) -> Optional[ir.Expr]:
        if e is None:
            return None
        e.left = self._normalize_print(e.left)
        e.right = self._normalize_print(e.right)
        e.target = self._normalize_print(e.target)
        e.args = [self._normalize_print(a) for a in e.args]  # type: ignore[misc]
        if (e.kind == "call" and e.target is not None and e.target.kind == "field"
                and e.target.value in _PRINT_FIELD_METHODS
                and self._is_console(e.target.target)):
            e.target = ir.ident("print")
        return e

    @staticmethod
    def _is_console(e: Optional[ir.Expr]) -> bool:
        if e is None:
            return False
        if e.kind == "ident":
            return e.value == "Console"
        if e.kind == "field":
            return e.value == "Console" or _ExprParser._is_console(e.target)
        return False


def _expr(text: str, lang: str = "rust") -> ir.Expr:
    """Parse one expression, falling back to ``Expr("raw")`` on any failure."""
    return _ExprParser(text, lang).parse()
