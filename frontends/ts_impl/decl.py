"""TypeScript declarations: imports, functions and classes.

``DeclMixin`` supplies declaration parsing.  Class members are classified
through a small type-keyed registry so methods, fields and comments all survive
with their original visibility and type spellings (via ``vibeir.parse_type``).
"""
from __future__ import annotations

from typing import List, Optional, Tuple

import vibeir
from vibeir import Comment, Function, Import, Param, Stmt, TypeDecl

from .expr import ExprMixin, _expr_text
from .lex import _MODIFIERS


def _member_kind(item) -> str:
    if isinstance(item, Function):
        return "method"
    if isinstance(item, Stmt) and item.kind == "var":
        return "field"
    if isinstance(item, list):
        return "list"
    return "comment"


def _absorb_subitem(item, fields, methods, comments) -> None:
    """Fold one item of a multi-item class member into the type declaration."""
    match item:
        case Function():
            methods.append(item)
        case Stmt() if item.kind == "var":
            fields.append(Param(name=item.name, vtype=item.vtype))
        case Stmt():
            comments.extend(item.comments)


_CLASS_MEMBER_HANDLERS = {
    "method": lambda item, fields, methods, comments, leading, inline:
        methods.append(_with_comments(item, leading + inline)),
    "field": lambda item, fields, methods, comments, leading, inline: (
        _with_comments(item, leading + inline),
        fields.append(Param(name=item.name, vtype=item.vtype)),
        comments.extend(item.comments),
    ),
    "list": lambda item, fields, methods, comments, leading, inline: (
        comments.extend(leading + inline),
        [_absorb_subitem(sub, fields, methods, comments) for sub in item],
    ),
    "comment": lambda item, fields, methods, comments, leading, inline:
        comments.extend(leading + inline),
}


def _with_comments(item, comments) -> Function:
    item.comments = list(comments) + list(item.comments)
    return item


class DeclMixin:
    """Declaration methods for the composite TypeScript parser."""

    # -- declarations ---------------------------------------------------
    def _parse_import(self) -> Tuple[Import, int]:
        self.take()  # import
        tokens = self._read_until({";", "}"})
        self.accept(";")
        text = self._join(tokens)
        path = text
        for tok in tokens:
            if tok.kind == "string":
                path = self._string_value(tok)
                break
        alias = ""
        values = [t.value for t in tokens]
        if "as" in values:
            idx = values.index("as")
            if idx + 1 < len(values):
                alias = values[idx + 1]
        elif values and values[0] not in ("string", "{", "*"):
            alias = values[0]
        if "{" in values and "}" in values and path:
            names = values[values.index("{") + 1:values.index("}")]
            if names:
                self.module_comments.append(
                    vibeir.comment("imported: " + ", ".join(names), "line", "inline"))
        return Import(path=path, alias=alias), self.prev_line()

    def _parse_function(self, visibility: str, is_async: bool = False,
                        name: Optional[str] = None) -> Tuple[Function, int]:
        if name is None:
            self.take()  # function
            name = self.take().value if self.peek().kind == "ident" else ""
        # optional type parameter list <T, U>
        if self.accept("<"):
            depth = 1
            while depth > 0 and self.peek().kind != "eof":
                t = self.take()
                if t.value == "<":
                    depth += 1
                elif t.value == ">":
                    depth -= 1

        params: List[Param] = []
        extra_comments: List[Comment] = []
        if self.accept("("):
            guard = 0
            while not self.at(")") and self.peek().kind != "eof":
                guard += 1
                if guard > 1000:
                    break
                if self.accept(","):
                    continue
                if self.accept("..."):
                    extra_comments.append(vibeir.comment("rest parameter", "line", "inline"))
                if self.peek().kind != "ident":
                    tokens = self._read_until({",", ")"})
                    extra_comments.append(vibeir.comment(self._join(tokens), "line", "inline"))
                    continue
                name_tok = self.take()
                self.accept("?")  # optional marker
                vtype = None
                if self.accept(":"):
                    vtype = vibeir.parse_type(self._join(self._read_until({",", ")", "="})))
                if self.accept("="):
                    default = self._join(self._read_until({",", ")"}))
                    extra_comments.append(
                        vibeir.comment(f"{name_tok.value} = {default} (default)", "line", "inline"))
                params.append(Param(name=name_tok.value, vtype=vtype))
            self.accept(")")

        return_type = None
        if self.accept(":"):
            return_type = vibeir.parse_type(self._join(self._read_until({"{"})))

        body: List[Stmt] = []
        end_line = self.prev_line()
        if self.at("{"):
            body, end_line = self._parse_block()

        fn = Function(name=name, params=params, return_type=return_type,
                      body=body, comments=extra_comments,
                      visibility=visibility, is_async=is_async)
        return fn, end_line

    def _parse_method(self, visibility: str) -> Tuple[Function, int]:
        name = self.take().value
        return self._parse_function(visibility, name=name)

    def _parse_field(self) -> Tuple[Stmt, int]:
        name_tok = self.take()
        self.accept("?")
        vtype = None
        if self.accept(":"):
            vtype = vibeir.parse_type(self._join(self._read_until({";", "=", "}"})))
        expr = None
        if self.accept("="):
            expr = self._parse_expression()
        self.accept(";")
        return Stmt("var", name=name_tok.value, vtype=vtype, expr=expr), self.prev_line()

    def _parse_class_items(self) -> Tuple[List[Param], List[Function],
                                          List[Comment], int]:
        open_tok = self.take()  # '{'
        fields: List[Param] = []
        methods: List[Function] = []
        comments: List[Comment] = []
        guard = 0
        while not self.at("}") and self.peek().kind != "eof":
            guard += 1
            if guard > 100000:
                break
            if self.at(";"):
                self.take()
                continue
            start_line = self.peek().line
            leading = self._leading(start_line)
            visibility = ""
            while self.peek().kind == "ident" and self.peek().value in _MODIFIERS:
                modifier = self.take().value
                if modifier in ("public", "private", "protected"):
                    visibility = modifier

            before = self.pos
            if self.peek().kind == "ident" and self.peek(1).value == "(":
                item, end_line = self._parse_method(visibility)
            elif self.peek().kind == "ident":
                item, end_line = self._parse_field()
            else:
                item, end_line = self._parse_item(visibility)
            if self.pos == before:
                self.take()
            inline = self._inline(start_line, end_line)

            _CLASS_MEMBER_HANDLERS[_member_kind(item)](
                item, fields, methods, comments, leading, inline)
        close = self.accept("}") or open_tok
        return fields, methods, comments, close.line

    def _parse_class(self, visibility: str, kind: str) -> Tuple[TypeDecl, int]:
        self.take()  # class / interface
        name = self.take().value if self.peek().kind == "ident" else ""
        comments: List[Comment] = []
        for keyword in ("extends", "implements"):
            if self.accept(keyword):
                text = self._join(self._read_until({"{"}))
                if text:
                    comments.append(vibeir.comment(f"{keyword} {text}", "line", "before"))

        fields: List[Param] = []
        methods: List[Function] = []
        end_line = self.prev_line()
        if self.at("{"):
            fields, methods, member_comments, end_line = self._parse_class_items()
            comments.extend(member_comments)
        for method in methods:
            if not method.visibility:
                method.visibility = visibility
        decl = TypeDecl(name=name, kind=kind, fields=fields, methods=methods,
                        comments=comments)
        return decl, end_line
