"""C++ module assembly and public entry point.

``_Parser`` combines the declaration and statement mixins and buckets parsed
items into imports / types / functions / comments / synthetic top-level code.
``#include`` directives are converted to ``Import`` nodes; all other
preprocessor text is retained as comments.
"""
from __future__ import annotations

from typing import List

import vibeir

from .decl import DeclMixin, _INCLUDE_RE
from .lex import Seg, _expand_braces, _merge_continuations, _scan_lines
from .stmt import StmtMixin


def _module_item_kind(item) -> str:
    if isinstance(item, vibeir.Function):
        return "function"
    if isinstance(item, vibeir.TypeDecl):
        return "type"
    if isinstance(item, vibeir.Stmt):
        if item.kind == "comment":
            return "comment"
        if item.kind == "raw":
            return "raw"
        return "top"
    return "top"


def _module_add_function(module, item):
    module.functions.append(item)


def _module_add_type(module, item):
    module.types.append(item)


def _module_add_comment(module, item):
    module.comments.extend(item.comments)


def _module_add_raw(module, item):
    # Unparsed lines and preprocessor directives are kept as comments so no
    # source information is lost.
    module.comments.append(
        vibeir.Comment(text=item.raw, style="line", placement="before"))


_MODULE_ITEM_HANDLERS = {
    "function": _module_add_function,
    "type": _module_add_type,
    "comment": _module_add_comment,
    "raw": _module_add_raw,
}


class _Parser(DeclMixin, StmtMixin):
    def __init__(self, segs: List[Seg]):
        self.segs = segs
        self.i = 0

    # -- module --------------------------------------------------------
    def parse_module(self) -> vibeir.Module:
        module = vibeir.Module(source_lang="cpp")
        top_level: List[vibeir.Stmt] = []
        for item in self.parse_items(stop_on_close=False, visibility=""):
            kind = _module_item_kind(item)
            if kind == "top":
                # Valid statements (which may carry `raw` as source metadata)
                # must never be demoted to comments.
                top_level.append(item)
            else:
                _MODULE_ITEM_HANDLERS[kind](module, item)
        if top_level:
            module.functions.append(
                vibeir.Function("main", body=top_level, comments=[],
                                is_top_level=True))
            setattr(module, "body", list(top_level))
        return module


def parse(source: str) -> vibeir.Module:
    """Parse C++ source into a VibeIR module."""
    units = _scan_lines(source or "")
    segs: List[Seg] = []
    for line in _merge_continuations(units):
        segs.extend(_expand_braces(line))
    module = _Parser(segs).parse_module()
    # #include directives become imports; other directives are preserved as
    # comments so no preprocessor information is lost.
    imports: List[vibeir.Import] = []
    kept: List[vibeir.Comment] = []
    for c in module.comments:
        m = _INCLUDE_RE.match(c.text.strip())
        if m:
            imports.append(vibeir.Import(path=m.group(1)))
        else:
            kept.append(c)
    module.imports = imports + module.imports
    module.comments = kept
    return module
