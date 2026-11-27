"""TypeScript statements, blocks and keyword dispatch.

Keyword-led statements are dispatched through ``_ITEM_HANDLERS`` (keyed by the
leading identifier); modifiers, ``export`` and ``async function`` are peeled
first.  The final fallback, ``_parse_expr_or_raw`` / ``_raw_statement``, keeps
unrecognised statements as ``Stmt("raw")`` so nothing is silently dropped.
"""
from __future__ import annotations

from typing import List, Optional, Set, Tuple

import vibeir
from vibeir import Function, Import, Stmt, TypeDecl

from .expr import ExprMixin, _expr_text, _ASSIGN_OPS
from .lex import _MODIFIERS, _Tok


_VAR_WORDS = frozenset(("const", "let", "var"))
_JUMP_WORDS = frozenset(("return", "break", "continue"))
_INC_DEC_OPS = frozenset(("++", "--"))


def _item_import(self, visibility):
    return self._parse_import()


def _item_function(self, visibility):
    return self._parse_function(visibility)


def _item_class(self, visibility):
    return self._parse_class(visibility, kind="class")


def _item_interface(self, visibility):
    return self._parse_class(visibility, kind="interface")


def _item_if(self, visibility):
    return self._parse_if()


def _item_for(self, visibility):
    return self._parse_for()


def _item_while(self, visibility):
    return self._parse_while()


_ITEM_HANDLERS = {
    "import": _item_import,
    "function": _item_function,
    "class": _item_class,
    "interface": _item_interface,
    "if": _item_if,
    "for": _item_for,
    "while": _item_while,
}


class StmtMixin(ExprMixin):
    """Statement methods for the composite TypeScript parser."""

    # -- statements -----------------------------------------------------
    def _parse_var(self) -> Tuple[object, int]:
        kw = self.take().value
        mutable = kw != "const"
        if self.peek().kind != "ident":
            return self._raw_statement()
        out: List[Stmt] = []
        guard = 0
        while True:
            guard += 1
            if guard > 1000:
                break
            name_tok = self.take()
            name = name_tok.value
            if name_tok.kind != "ident":
                break
            vtype = None
            if self.accept(":"):
                vtype = vibeir.parse_type(self._join(self._read_until({",", "=", ";", ")"})))
            expr = None
            if self.accept("="):
                expr = self._parse_expression()
            self.known.add(name)
            out.append(Stmt("var", name=name, vtype=vtype, expr=expr, mutable=mutable))
            if not self.accept(","):
                break
        self.accept(";")
        return (out[0] if len(out) == 1 else out), self.prev_line()

    def _parse_jump(self) -> Tuple[Stmt, int]:
        word = self.take().value
        expr = None
        if word == "return" and not self.at(";") and not self.at("}") \
                and self.peek().kind != "eof" and self.peek().line == self.prev_line():
            expr = self._parse_expression()
        self.accept(";")
        return Stmt(word, expr=expr), self.prev_line()

    def _parse_if(self) -> Tuple[Stmt, int]:
        self.take()  # if
        cond = None
        if self.accept("("):
            cond = self._parse_expression()
            self.accept(")")
        body, end_line = self._parse_body_or_single()
        orelse: List[Stmt] = []
        if self.accept("else"):
            if self.at("if"):
                nested, nested_end = self._parse_if()
                orelse = [nested]  # type: ignore[list-item]
                end_line = nested_end
            else:
                orelse, end_line = self._parse_body_or_single()
        return Stmt("if", cond=cond, body=body, orelse=orelse), end_line

    def _parse_for(self) -> Tuple[Stmt, int]:
        self.take()  # for
        name = ""
        init_stmt: Optional[Stmt] = None
        iterable = None
        cond = None
        update = None
        self.accept("(")
        if self.peek().value in ("const", "let", "var"):
            kw = self.take().value
            name = self.take().value if self.peek().kind == "ident" else ""
            vtype = None
            if self.accept(":"):
                vtype = vibeir.parse_type(self._join(self._read_until({"of", "in", "=", ";", ")"})))
            init_expr = None
            if self.accept("="):
                init_expr = self._parse_expression()
            if name:
                self.known.add(name)
                init_stmt = Stmt("var", name=name, vtype=vtype, expr=init_expr,
                                 mutable=kw != "const")
        elif self.peek().kind == "ident":
            name = self.take().value

        if self.peek().value in ("of", "in"):
            self.take()
            iterable = self._parse_expression()
            self.accept(")")
            body, end_line = self._parse_body_or_single()
            return Stmt("for", name=name, expr=iterable, body=body), end_line

        # C-style for: represented as a while loop with init/update in the body.
        self.accept(";")
        cond = self._parse_expression()
        self.accept(";")
        update = self._parse_expression()
        self.accept(")")
        body, end_line = self._parse_body_or_single()
        if init_stmt is not None:
            body = [init_stmt] + body
        if update is not None:
            body = body + [Stmt("expr", expr=update)]
        return Stmt("while", cond=cond, body=body), end_line

    def _parse_while(self) -> Tuple[Stmt, int]:
        self.take()  # while
        cond = None
        if self.accept("("):
            cond = self._parse_expression()
            self.accept(")")
        body, end_line = self._parse_body_or_single()
        return Stmt("while", cond=cond, body=body), end_line

    def _raw_statement(self) -> Tuple[Stmt, int]:
        start_line = self.peek().line
        tokens: List[_Tok] = []
        depth = 0
        guard = 0
        while self.peek().kind != "eof":
            guard += 1
            if guard > 100000:
                break
            tok = self.peek()
            if depth == 0 and tok.value == ";":
                self.take()
                break
            if depth == 0 and tok.value == "}":
                break
            if tok.value in ("(", "[", "{"):
                depth += 1
            elif tok.value in (")", "]", "}"):
                depth = max(0, depth - 1)
            tokens.append(self.take())
        raw = self._join(tokens)
        return Stmt("raw", raw=raw), self.prev_line() if tokens else start_line

    def _parse_expr_or_raw(self) -> Tuple[object, int]:
        start = self.pos
        start_line = self.peek().line
        expr = self._parse_expression()
        tok = self.peek()
        if tok.kind == "eof" or tok.value in (";", "}") or tok.line > start_line:
            self.accept(";")
            end_line = self.prev_line()
            # Assignment statements are expressed with an '=' binary node.
            if expr.kind == "binary" and expr.op in _ASSIGN_OPS:
                op = expr.op
                right = expr.right
                if op != "=":
                    right = vibeir.binary(expr.left, op[:-1], expr.right)  # type: ignore[arg-type]
                return Stmt("assign", target=expr.left, expr=right), end_line  # type: ignore[arg-type]
            if expr.kind == "unary" and expr.op in _INC_DEC_OPS:
                return Stmt("assign", target=expr.right,
                            expr=vibeir.binary(expr.right, expr.op[:-1], vibeir.literal(1))), end_line  # type: ignore[arg-type]
            return Stmt("expr", expr=expr), end_line

        # Unparsed construct: keep the whole statement verbatim.
        self.pos = start
        return self._raw_statement()

    # -- block / item dispatch ------------------------------------------

    def _parse_block(self) -> Tuple[List[Stmt], int]:
        open_tok = self.take()  # '{'
        items = self._parse_items(stop_at_brace=True)
        close = self.accept("}") or open_tok
        return self._items_to_stmts(items), close.line

    def _parse_body_or_single(self) -> Tuple[List[Stmt], int]:
        if self.at("{"):
            return self._parse_block()
        start = self.peek().line
        item, end_line = self._parse_item()
        if isinstance(item, list):
            return self._items_to_stmts(item), end_line
        return self._items_to_stmts([item]), max(end_line, start)

    def _parse_item(self, visibility: str = "") -> Tuple[object, int]:
        tok = self.peek()
        if tok.kind == "eof":
            return Stmt("raw"), tok.line

        if tok.kind == "ident":
            word = tok.value
            if word in _MODIFIERS:
                self.take()
                new_vis = word if word in ("public", "private", "protected") else visibility
                item, end = self._parse_item(new_vis)
                if isinstance(item, Function) and new_vis:
                    item.visibility = new_vis
                if isinstance(item, TypeDecl) and new_vis:
                    item.name = item.name  # visibility has no TypeDecl slot
                return item, end
            if word == "export":
                self.take()
                self.accept("default")
                item, end = self._parse_item(visibility or "public")
                if isinstance(item, Function) and not item.visibility:
                    item.visibility = "public"
                return item, end
            if word == "async" and self.peek(1).value == "function":
                self.take()
                return self._parse_function(visibility, is_async=True)

            handler = _ITEM_HANDLERS.get(word)
            if handler is not None:
                return handler(self, visibility)
            if word in _VAR_WORDS:
                return self._parse_var()
            if word in _JUMP_WORDS:
                return self._parse_jump()

        if self.at("{"):
            body, end_line = self._parse_block()
            return Stmt("block", body=body), end_line
        if tok.kind == "punct" and tok.value in (";", "}"):
            self.take()
            return Stmt("block", body=[]), self.prev_line()

        return self._parse_expr_or_raw()
