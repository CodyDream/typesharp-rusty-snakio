"""TypeScript module assembly and parser state.

The parser state (tokens, cursor, comments) lives in the composite
``_TSParser`` class; methods are supplied by the ``StmtMixin`` / ``DeclMixin``
mixins (which in turn include ``ExprMixin``).  Collected items are bucketed by
type through registries, with comment statements folded into the module or the
synthetic top-level function as appropriate.
"""
from __future__ import annotations

from typing import List, Set, Tuple

import vibeir
from vibeir import Comment, Function, Import, Module, Stmt, TypeDecl

from .lex import _Tok, _tokenize
from .stmt import StmtMixin
from .decl import DeclMixin


# -- item-to-statement conversion registry ------------------------------------

def _stmt_as_stmt(item):
    return item


def _import_as_stmt(item):
    return Stmt("raw", raw="import " + item.path)


def _function_as_stmt(item):
    return Stmt("raw", raw=f"function {item.name}() {{ ... }}")


def _type_as_stmt(item):
    return Stmt("raw", raw=f"{item.kind} {item.name} {{ ... }}")


_ITEM_AS_STMT = {
    Stmt: _stmt_as_stmt,
    Import: _import_as_stmt,
    Function: _function_as_stmt,
    TypeDecl: _type_as_stmt,
}


# -- module bucketing registry -------------------------------------------------

_MODULE_BUCKETS = (
    (Import, "imports"),
    (Function, "functions"),
    (TypeDecl, "types"),
)


# -- collected-item comment attachment registry -------------------------------

def _classify_collected(item) -> str:
    if isinstance(item, list):
        return "list"
    if isinstance(item, (Function, TypeDecl)):
        return "decl"
    if isinstance(item, Import):
        return "import"
    return "stmt"


def _collect_list(self, out, item, leading, extra, inline):
    for cmt in leading + extra + inline:
        out.append(Stmt("comment", comments=[cmt]))
    out.extend(item)


def _collect_decl(self, out, item, leading, extra, inline):
    item.comments = leading + inline + extra + list(item.comments)
    out.append(item)


def _collect_import(self, out, item, leading, extra, inline):
    self.module_comments.extend(leading + extra + inline)
    out.append(item)


def _collect_stmt(self, out, item, leading, extra, inline):
    for cmt in leading:
        out.append(Stmt("comment", comments=[cmt]))
    item.comments.extend(inline)
    out.append(item)


_ITEM_COLLECTORS = {
    "list": _collect_list,
    "decl": _collect_decl,
    "import": _collect_import,
    "stmt": _collect_stmt,
}


class _TSParser(StmtMixin, DeclMixin):
    def __init__(self, source: str) -> None:
        self.source = source
        self.tokens, self.comments = _tokenize(source)
        self.pos = 0
        self.used: Set[int] = set()
        self.known: Set[str] = set()
        self.module_comments: List[Comment] = []

    # -- token helpers -------------------------------------------------
    def peek(self, ahead: int = 0) -> _Tok:
        idx = min(self.pos + ahead, len(self.tokens) - 1)
        return self.tokens[idx]

    def at(self, value: str) -> bool:
        return self.peek().value == value and self.peek().kind != "eof"

    def take(self) -> _Tok:
        tok = self.peek()
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def accept(self, value: str):
        if self.at(value):
            return self.take()
        return None

    def expect(self, value: str):
        return self.accept(value)

    def prev_line(self) -> int:
        return self.tokens[max(0, self.pos - 1)].line

    # -- comment helpers -----------------------------------------------
    def _leading(self, before_line: int) -> List[Comment]:
        found: List[Comment] = []
        for idx, cmt in enumerate(self.comments):
            if idx not in self.used and cmt.line < before_line:
                self.used.add(idx)
                found.append(vibeir.comment(cmt.text, cmt.style, cmt.placement))
        return found

    def _inline(self, start_line: int, end_line: int) -> List[Comment]:
        found: List[Comment] = []
        for idx, cmt in enumerate(self.comments):
            if idx not in self.used and start_line <= cmt.line <= end_line:
                self.used.add(idx)
                found.append(vibeir.comment(cmt.text, cmt.style, cmt.placement))
        return found

    def _leftover_comments(self) -> List[Comment]:
        return [vibeir.comment(cmt.text, cmt.style, cmt.placement)
                for idx, cmt in enumerate(self.comments) if idx not in self.used]

    # -- generic helpers ------------------------------------------------
    @staticmethod
    def _join(tokens: List[_Tok]) -> str:
        out = ""
        for tok in tokens:
            val = tok.value
            if not out:
                out = val
            elif val in (",", ";", ")", "]", "}", ">", ".", "?", "(", "["):
                out += val
            elif out[-1] in ("<", ".", "(", "[", "?"):
                out += val
            else:
                out += " " + val
        return out.strip()

    def _read_until(self, delims: Set[str]) -> List[_Tok]:
        collected: List[_Tok] = []
        depth = 0
        while self.peek().kind != "eof":
            tok = self.peek()
            if depth == 0 and tok.value in delims:
                break
            if tok.value in ("(", "[", "{"):
                depth += 1
            elif tok.value in (")", "]", "}"):
                if depth == 0:
                    break
                depth -= 1
            collected.append(self.take())
        return collected

    def _items_to_stmts(self, items: List[object]) -> List[Stmt]:
        out: List[Stmt] = []
        for item in items:
            convert = _ITEM_AS_STMT.get(type(item))
            if convert is None:
                # Nothing is silently dropped: keep an unknown item verbatim.
                out.append(Stmt("raw", raw=repr(item)))
            else:
                out.append(convert(item))
        return out

    # -- module ---------------------------------------------------------
    def parse(self) -> Module:
        items = self._parse_items(stop_at_brace=False)
        mod = Module(source_lang="typescript")
        imports: List[Import] = []
        functions: List[Function] = []
        types: List[TypeDecl] = []
        top_stmts: List[Stmt] = []
        buckets = {"imports": imports, "functions": functions, "types": types}
        for item in items:
            target = top_stmts
            for item_type, bucket_name in _MODULE_BUCKETS:
                if isinstance(item, item_type):
                    target = buckets[bucket_name]
                    break
            target.append(item)

        leftover = self._leftover_comments()
        if leftover:
            if top_stmts:
                comments_stmts = [Stmt("comment", comments=[c]) for c in leftover]
                top_stmts.extend(comments_stmts)
            else:
                self.module_comments.extend(leftover)

        mod.imports = imports
        mod.functions = functions
        mod.types = types
        mod.comments = self.module_comments

        if top_stmts:
            taken = {f.name for f in functions}
            name = "main" if "main" not in taken else "__main__"
            while name in taken:
                name += "_"
            functions.append(Function(name=name, body=top_stmts, is_top_level=True))
        setattr(mod, "body", list(top_stmts))
        return mod

    # -- statement lists / blocks --------------------------------------
    def _parse_items(self, stop_at_brace: bool) -> List[object]:
        out: List[object] = []
        guard = 0
        while self.peek().kind != "eof":
            guard += 1
            if guard > 100000:  # defensive: never loop forever
                break
            if stop_at_brace and self.at("}"):
                break
            if self.at(";"):
                self.take()
                continue
            start_line = self.peek().line
            leading = self._leading(start_line)
            before = self.pos
            extra_start = len(self.module_comments)
            item, end_line = self._parse_item()
            if self.pos == before:  # paranoia: force progress
                self.take()
            inline = self._inline(start_line, end_line)
            extra = self.module_comments[extra_start:]
            del self.module_comments[extra_start:]

            _ITEM_COLLECTORS[_classify_collected(item)](
                self, out, item, leading, extra, inline)
        return out


def parse(source: str) -> Module:
    """Parse TypeScript *source* into a VibeIR :class:`Module`."""
    return _TSParser(source).parse()
