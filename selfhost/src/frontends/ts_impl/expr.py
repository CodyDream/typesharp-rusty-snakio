"""TypeScript expression parsing and print normalization.

``ExprMixin`` supplies the expression half of the parser state machine.  All
expression kinds are produced through ``vibeir`` constructors; ``console.log``
(and friends) plus ``print``/``println`` normalize to ``call(ident("print"))``.
"""
from __future__ import annotations

import re
from typing import List, Optional

import vibeir
from vibeir import Expr

from .lex import _Tok, _unescape


_PRECEDENCE = {
    "=": 1, "+=": 1, "-=": 1, "*=": 1, "/=": 1, "%=": 1,
    "??": 2, "||": 3, "&&": 4,
    "==": 5, "!=": 5, "===": 5, "!==": 5,
    "<": 6, ">": 6, "<=": 6, ">=": 6, "in": 6, "instanceof": 6,
    "|": 7, "^": 8, "&": 9,
    "<<": 10, ">>": 10, ">>>": 10,
    "+": 11, "-": 11,
    "*": 12, "/": 12, "%": 12,
    "**": 13,
}

# Operator spellings that collapse onto a canonical VibeIR operator.
_OP_NORMALIZE = {"===": "==", "!==": "!=", "??": "||"}
_ASSIGN_OPS = frozenset(("=", "+=", "-=", "*=", "/=", "%=", "&&=", "||=", "??="))
_UNARY_PREFIX_OPS = frozenset(("!", "-", "+", "~", "++", "--"))
_KEYWORD_UNARY = frozenset(("new", "typeof", "void", "delete", "await"))
_FIELD_OPS = frozenset((".", "?."))
_PRINT_LOG_METHODS = frozenset(("log", "info", "warn", "error"))
_PRINT_WORDS = frozenset(("print", "println"))


# -- expression rendering registry --------------------------------------------

def _render_literal(expr: Expr) -> str:
    value = expr.value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return str(value)


_EXPR_TEXT_RENDERERS = {
    "literal": _render_literal,
    "ident": lambda e: str(e.value or ""),
    "raw": lambda e: e.raw,
    "binary": lambda e: f"{_expr_text(e.left)} {e.op} {_expr_text(e.right)}",
    "unary": lambda e: f"{e.op}{_expr_text(e.right)}",
    "field": lambda e: f"{_expr_text(e.target)}.{e.value}",
    "index": lambda e: f"{_expr_text(e.target)}[{', '.join(_expr_text(a) for a in e.args)}]",
    "call": lambda e: f"{_expr_text(e.target)}({', '.join(_expr_text(a) for a in e.args)})",
    "new": lambda e: f"new {e.value}({', '.join(_expr_text(a) for a in e.args)})",
}


def _expr_text(expr: Optional[Expr]) -> str:
    if expr is None:
        return ""
    renderer = _EXPR_TEXT_RENDERERS.get(expr.kind)
    if renderer is None:
        return expr.raw or str(expr.value or "")
    return renderer(expr)


class ExprMixin:
    """Expression methods for the composite TypeScript parser."""

    # -- expressions ----------------------------------------------------
    def _parse_expression(self, min_prec: int = 1) -> Expr:
        left = self._parse_unary()
        guard = 0
        while True:
            guard += 1
            if guard > 10000:
                break
            tok = self.peek()
            prec = _PRECEDENCE.get(tok.value, 0)
            if prec < min_prec or tok.kind == "eof":
                break
            if tok.value == "?":
                tokens = self._read_until({";", ",", ")", "]", "}"})
                left = Expr("raw", raw=self._join(tokens))
                continue
            op = self.take().value
            op = _OP_NORMALIZE.get(op, op)
            right = self._parse_expression(prec + 1)
            left = vibeir.binary(left, op, right)
        return left

    def _parse_unary(self) -> Expr:
        tok = self.peek()
        if tok.kind == "punct" and tok.value in _UNARY_PREFIX_OPS:
            op = self.take().value
            return Expr("unary", op=op, right=self._parse_unary())
        if tok.kind == "ident" and tok.value in _KEYWORD_UNARY:
            word = self.take().value
            if word == "new":
                name_parts: List[str] = []
                while self.peek().kind == "ident" or self.at("."):
                    name_parts.append(self.take().value)
                name = "".join(name_parts)
                args: List[Expr] = []
                if self.at("("):
                    self.take()
                    args = self._parse_args(")")
                return Expr("new", value=name, args=args)
            right = self._parse_unary()
            return Expr("raw", raw=f"{word} {_expr_text(right)}")
        return self._parse_postfix()

    def _parse_postfix(self) -> Expr:
        expr = self._parse_primary()
        guard = 0
        while guard < 10000:
            guard += 1
            tok = self.peek()
            if tok.value in _FIELD_OPS:
                self.take()
                name = self.take().value if self.peek().kind == "ident" else ""
                expr = Expr("field", value=name, target=expr)
            elif tok.value == "[":
                self.take()
                index = self._parse_expression()
                self.accept("]")
                expr = Expr("index", target=expr, args=[index])
            elif tok.value == "(":
                self.take()
                args = self._parse_args(")")
                expr = self._make_call(expr, args)
            elif tok.value in ("++", "--"):
                op = self.take().value
                expr = Expr("raw", raw=_expr_text(expr) + op)
            elif tok.kind == "ident" and tok.value == "as":
                self.take()
                type_text = self._join(self._read_until(
                    {";", ",", ")", "]", "}", "?", "=", "&&", "||"}))
                expr = Expr("cast", vtype=vibeir.parse_type(type_text), right=expr)
            else:
                break
        return expr

    def _parse_primary(self) -> Expr:
        tok = self.take()
        if tok.kind == "eof":
            return Expr("raw")
        match (tok.kind, tok.value):
            case ("string", _):
                return self._string_literal(tok)
            case ("number", _):
                return self._number_literal(tok)
            case ("ident", _):
                value = tok.value
                if value == "true":
                    return vibeir.literal(True)
                if value == "false":
                    return vibeir.literal(False)
                if value in ("null", "undefined"):
                    return vibeir.literal(None)
                return vibeir.ident(value)
            case (_, "("):
                inner = self._parse_expression()
                self.accept(")")
                return inner
            case (_, "["):
                return Expr("new", value="list", args=self._parse_args("]"))
            case (_, "{"):
                args: List[Expr] = []
                guard = 0
                while not self.at("}") and self.peek().kind != "eof":
                    guard += 1
                    if guard > 1000:
                        break
                    key_tok = self.take()
                    key = key_tok.value
                    if key_tok.kind == "string":
                        key = self._string_value(key_tok)
                    if self.accept(":"):
                        value_expr = self._parse_expression()
                    else:
                        value_expr = vibeir.ident(key)
                    args.append(vibeir.binary(vibeir.literal(key), ":", value_expr))
                    if not self.accept(","):
                        break
                self.accept("}")
                return Expr("new", value="dict", args=args)
            case _:
                return Expr("raw", raw=tok.value)

    def _parse_args(self, closing: str) -> List[Expr]:
        args: List[Expr] = []
        guard = 0
        while not self.at(closing) and self.peek().kind != "eof":
            guard += 1
            if guard > 10000:
                break
            before = self.pos
            if self.accept("..."):
                inner = self._parse_expression()
                args.append(Expr("raw", raw="..." + _expr_text(inner)))
            else:
                args.append(self._parse_expression())
            if self.pos == before:
                self.take()
            if not self.accept(","):
                break
        self.accept(closing)
        return args

    @staticmethod
    def _string_value(tok: _Tok) -> str:
        raw = tok.value
        quote = raw[0] if raw else '"'
        if len(raw) >= 2 and raw.endswith(quote):
            return _unescape(raw[1:-1])
        return _unescape(raw[1:])

    def _string_literal(self, tok: _Tok) -> Expr:
        raw = tok.value
        if raw.startswith("`") and "${" in raw:
            return Expr("raw", raw=raw)  # template with interpolation
        return vibeir.literal(self._string_value(tok))

    @staticmethod
    def _number_literal(tok: _Tok) -> Expr:
        text = tok.value.replace("_", "")
        try:
            if text.lower().startswith(("0x", "0b", "0o")):
                return vibeir.literal(int(text, 0))
            if any(ch in text for ch in ".eE"):
                return vibeir.literal(float(text))
            return vibeir.literal(int(text))
        except (ValueError, OverflowError):
            return Expr("raw", raw=tok.value)

    @staticmethod
    def _make_call(target: Expr, args: List[Expr]) -> Expr:
        # console.log(...) and friends normalize to the canonical print call.
        if target.kind == "field" and target.value in _PRINT_LOG_METHODS:
            owner = target.target
            if owner is not None and owner.kind == "ident" and owner.value == "console":
                return vibeir.call(vibeir.ident("print"), args)
        if target.kind == "ident" and target.value in _PRINT_WORDS:
            return vibeir.call(vibeir.ident("print"), args)
        return vibeir.call(target, args)
