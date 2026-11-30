"""C++ declaration helpers and item parsing.

Text helpers split top-level commas/semicolons and locate declarators and
assignment operators while respecting nesting and quotes.  ``DeclMixin``
parses classes, functions and constructors; class members are classified
through a type-keyed registry.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

import vibeir

from .expr import parse_expr
from .lex import Seg
from .types import _convert_type, _is_type_spelling


# ---------------------------------------------------------------------------
# Small text helpers
# ---------------------------------------------------------------------------

def _split_top_level(text: str, sep: str = ",") -> List[str]:
    parts, buf = [], []
    depth = 0
    quote: Optional[str] = None
    esc = False
    for c in text:
        if quote:
            buf.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                quote = None
            continue
        if c in "\"'":
            quote = c
            buf.append(c)
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == sep and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(c)
    parts.append("".join(buf).strip())
    return [p for p in parts if p]


def _split_semicolons(text: str) -> List[str]:
    parts, buf = [], []
    depth, quote, esc = 0, None, False
    for c in text:
        if quote:
            buf.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                quote = None
            continue
        if c in "\"'":
            quote = c
            buf.append(c)
            continue
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        if c == ";" and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(c)
    parts.append("".join(buf).strip())
    return parts


_IDENT_RE = re.compile(r"[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*")


def _find_declarator(text: str) -> Optional[Tuple[int, str]]:
    """Find ``(offset, name)`` of the first declarator in ``TYPE name = ...``."""
    for m in _IDENT_RE.finditer(text):
        after = text[m.end():].lstrip()
        if not after:
            return m.start(), m.group()
        if after[0] in "=,([":
            # skip identifiers that are part of a template/qualified type
            before = text[:m.start()].rstrip()
            if before.endswith(("<", "::", ",")):
                continue
            return m.start(), m.group()
    return None


_ASSIGN_OPS = ("<<=", ">>=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "=")


def _find_assignment(text: str) -> Optional[Tuple[int, str]]:
    """Locate a real assignment operator, ignoring ==, !=, <=, >= and ->."""
    depth, quote, esc = 0, None, False
    i = 0
    while i < len(text):
        c = text[i]
        if quote:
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
            i += 1
            continue
        if c in "([":
            depth += 1
        elif c in ")]":
            depth = max(0, depth - 1)
        if depth == 0:
            for op in _ASSIGN_OPS:
                if not text.startswith(op, i):
                    continue
                if op == "=":
                    prev = text[i - 1] if i else ""
                    if prev in "=!<>+-*/%&|^" or text[i + 1:i + 2] == "=":
                        break
                    return i, op
                # A compound assignment (+=, <<=, ...) is a real assignment.
                return i, op
        i += 1
    return None


def _parse_declarators(code: str) -> Optional[List[vibeir.Stmt]]:
    s = code.strip()
    if not s.endswith(";"):
        return None
    s = s[:-1].strip()
    found = _find_declarator(s)
    if found is None:
        return None
    start, _ = found
    type_spelling = s[:start].strip()
    decls = s[start:].strip()
    if not _is_type_spelling(type_spelling):
        return None
    vt = _convert_type(type_spelling)
    mutable = "const" not in type_spelling
    stmts: List[vibeir.Stmt] = []
    for decl in _split_top_level(decls):
        m = re.match(r"^(?P<name>[A-Za-z_]\w*)\s*(?P<rest>.*)$", decl, re.S)
        if not m:
            continue
        name, rest = m.group("name"), m.group("rest").strip()
        array = _ARRAY_DECL_RE.match(rest)
        if array is not None:
            size = int(array.group("size"))
            init_text = (array.group("init") or "").strip()
            expr_node: Optional[vibeir.Expr] = None
            if init_text:
                inner = init_text.strip()
                if inner.startswith("{") and inner.endswith("}"):
                    inner = inner[1:-1].strip()
                    args = [parse_expr(a) for a in _split_top_level(inner)] \
                        if inner else []
                    expr_node = vibeir.Expr("new", value="fixedarray", args=args)
                else:
                    expr_node = parse_expr(inner)
            array_vt = vibeir.VType(name="fixedarray",
                                    original="%s[%d]" % (type_spelling, size),
                                    args=[vt])
            stmts.append(vibeir.Stmt("var", name=name, vtype=array_vt,
                                     expr=expr_node, mutable=mutable, raw=code))
            continue
        expr: Optional[vibeir.Expr] = None
        if rest.startswith("="):
            expr = parse_expr(rest[1:].strip())
        elif rest.startswith("(") and rest.endswith(")"):
            inner = rest[1:-1]
            args = [parse_expr(a) for a in _split_top_level(inner)]
            expr = vibeir.Expr("new", value=type_spelling.strip("*& "), args=args)
        stmts.append(vibeir.Stmt("var", name=name, vtype=vt, expr=expr,
                                 mutable=mutable, raw=code))
    return stmts or None


_PARAM_SPLIT_RE = re.compile(r"^(?P<type>.+?)[\s\*&]+(?P<name>[A-Za-z_]\w*)\s*(?:=.*)?$")

# Pointer/reference parameters (`const double* data`) must keep the star in
# the type spelling: the plain splitter would swallow it as a separator and
# the backend could no longer see that the parameter is an array in C#.
_POINTER_PARAM_RE = re.compile(
    r"^(?P<type>.+?[\*&]+)\s*(?P<name>[A-Za-z_]\w*)\s*(?:=.*)?$")

# `double lanes[4] = {0.0, 0.0}` — fixed-size C array declarator.  The size and
# element spelling travel on the VType (name "fixedarray") so backends can emit
# a real fixed-size array (`double[4]` in C#) instead of losing the size.
_ARRAY_DECL_RE = re.compile(r"^\[(?P<size>\d+)\]\s*(?:=\s*(?P<init>.+))?$", re.S)


def _parse_params(text: str) -> List[vibeir.Param]:
    text = text.strip()
    if not text or text == "void":
        return []
    out: List[vibeir.Param] = []
    for part in _split_top_level(text):
        if part in ("...", ""):
            continue
        part = re.sub(r"\s*=\s*.*$", "", part).strip()
        m = _POINTER_PARAM_RE.match(part) or _PARAM_SPLIT_RE.match(part)
        if m:
            out.append(vibeir.Param(name=m.group("name"),
                                    vtype=_convert_type(m.group("type"))))
        else:
            out.append(vibeir.Param(name="", vtype=_convert_type(part)))
    return out


_CLASS_RE = re.compile(r"^(?P<kw>class|struct)\s+(?P<name>[A-Za-z_]\w*)(?P<rest>.*)$")
_ACCESS_RE = re.compile(r"^(?P<vis>public|private|protected)\s*:\s*$")
_FUNC_RE = re.compile(
    r"^(?:(?P<mods>(?:static|virtual|inline|constexpr|extern|friend|explicit)\s+)*)"
    r"(?P<ret>[A-Za-z_][\w:<>,\s\*&]*?)\s+"
    r"(?P<name>[A-Za-z_]\w*)\s*"
    r"\((?P<params>[^()]*)\)"
    r"(?P<tail>(?:\s*const)?(?:\s*noexcept(?:\([^)]*\))?)?"
    r"(?:\s*:\s*[^ ;{]+)?\s*;?\s*)$"
)
_CTOR_RE = re.compile(
    r"^(?P<name>~?[A-Za-z_]\w*)\s*\((?P<params>[^()]*)\)\s*(?P<tail>;?\s*)$"
)
_INCLUDE_RE = re.compile(r'^\#\s*include\s*[<"]([^>"]+)[>"]')


# ---------------------------------------------------------------------------
# Class-member classification registry
# ---------------------------------------------------------------------------

def _class_item_kind(item) -> str:
    if isinstance(item, vibeir.Function):
        return "method"
    if isinstance(item, vibeir.Stmt) and item.kind == "var":
        return "field"
    if isinstance(item, vibeir.Stmt) and item.kind == "comment":
        return "comment"
    if isinstance(item, vibeir.Stmt) and item.raw:
        return "raw"
    return "none"


def _class_add_method(td, item):
    td.methods.append(item)


def _class_add_field(td, item):
    td.fields.append(vibeir.Param(name=item.name, vtype=item.vtype))


def _class_add_comment(td, item):
    td.comments.extend(item.comments)


def _class_add_raw(td, item):
    td.comments.append(vibeir.Comment(text=item.raw, style="line", placement="before"))


_CLASS_ITEM_HANDLERS = {
    "method": _class_add_method,
    "field": _class_add_field,
    "comment": _class_add_comment,
    "raw": _class_add_raw,
    "none": lambda td, item: None,
}


class DeclMixin:
    """Declaration methods for the composite C++ parser."""

    # -- generic item list ---------------------------------------------
    def parse_items(self, stop_on_close: bool, visibility: str = "",
                    in_class: bool = False, class_name: str = "") -> List[object]:
        items: List[object] = []
        pending: List[vibeir.Comment] = []

        while self.i < len(self.segs):
            seg = self.segs[self.i]
            code = seg.code.strip()

            if not code:
                pending.extend(seg.comments)
                self.i += 1
                continue

            if code == "}":
                self.i += 1
                if pending:
                    for c in pending:
                        c.placement = "after"
                    items.append(vibeir.Stmt("comment", comments=pending))
                return items

            if code == "{":
                self.i += 1
                if pending:
                    items.append(vibeir.Stmt("comment", comments=pending))
                    pending = []
                inner = self.parse_items(True, visibility, in_class, class_name)
                items.append(vibeir.Stmt(
                    "block", body=[x for x in inner if isinstance(x, vibeir.Stmt)],
                    raw="{"))
                continue

            inline = [c for c in seg.comments if c.placement == "inline"]
            leading = [c for c in seg.comments if c.placement != "inline"]
            own = pending + leading
            pending = []

            m_class = _CLASS_RE.match(code)
            if m_class:
                td = self._parse_class(m_class, own, visibility)
                td.comments.extend(inline)
                items.append(td)
                continue

            m_acc = _ACCESS_RE.match(code)
            if m_acc:
                visibility = m_acc.group("vis")
                self.i += 1
                if own:
                    items.append(vibeir.Stmt("comment", comments=own))
                if inline:
                    items.append(vibeir.Stmt("comment", comments=inline))
                continue

            fn = self._try_function(code, own + inline, visibility)
            if fn is not None:
                items.append(fn)
                continue

            if in_class and class_name:
                ctor = self._try_constructor(code, own + inline, visibility, class_name)
                if ctor is not None:
                    items.append(ctor)
                    continue

            if own:
                items.append(vibeir.Stmt("comment", comments=own))
            self.i += 1
            items.extend(self._parse_statement(code, seg))
            if inline:
                items.append(vibeir.Stmt("comment", comments=inline))

        if pending:
            for c in pending:
                c.placement = "after"
            items.append(vibeir.Stmt("comment", comments=pending))
        return items

    # -- declarations --------------------------------------------------
    def _parse_class(self, m: re.Match, comments: List[vibeir.Comment],
                     visibility: str) -> vibeir.TypeDecl:
        td = vibeir.TypeDecl(name=m.group("name"), kind=m.group("kw"),
                             comments=list(comments))
        self.i += 1
        if self.i < len(self.segs) and self.segs[self.i].code.strip() == "{":
            td.comments.extend(self.segs[self.i].comments)
            self.i += 1
            inner = self.parse_items(True, visibility, True, td.name)
            if self.i < len(self.segs) and self.segs[self.i].code.strip() == ";":
                self.i += 1
            for item in inner:
                _CLASS_ITEM_HANDLERS[_class_item_kind(item)](td, item)
        return td

    def _try_function(self, code: str, comments: List[vibeir.Comment],
                      visibility: str) -> Optional[vibeir.Function]:
        m = _FUNC_RE.match(code)
        if not m:
            return None
        has_body = (self.i + 1 < len(self.segs)
                    and self.segs[self.i + 1].code.strip() == "{")
        if not has_body and m.group("ret").lstrip().startswith("std::"):
            # `std::atomic<int> hits(0);` is a global variable definition the
            # function regex also matches; leave it to the statement parser.
            return None
        params = _parse_params(m.group("params"))
        fn = vibeir.Function(
            name=m.group("name"), params=params,
            return_type=_convert_type(m.group("ret")),
            comments=list(comments), visibility=visibility)
        # A C++ `main` is the program entry point; backends use the flag to
        # generate a real entry point (C# `Main`) instead of a dead function.
        fn.is_entry = m.group("name") == "main"
        self.i += 1
        body_items: List[object] = []
        if self.i < len(self.segs) and self.segs[self.i].code.strip() == "{":
            fn.comments.extend(self.segs[self.i].comments)
            self.i += 1
            body_items = self.parse_items(True, "", False, "")
        fn.body = [x for x in body_items if isinstance(x, vibeir.Stmt)]
        return fn

    def _try_constructor(self, code: str, comments: List[vibeir.Comment],
                         visibility: str, class_name: str) -> Optional[vibeir.Function]:
        m = _CTOR_RE.match(code)
        if not m:
            return None
        if m.group("name") not in (class_name, "~" + class_name):
            return None
        fn = vibeir.Function(name=m.group("name"), params=_parse_params(m.group("params")),
                             return_type=None, comments=list(comments),
                             visibility=visibility)
        self.i += 1
        if self.i < len(self.segs) and self.segs[self.i].code.strip() == "{":
            fn.comments.extend(self.segs[self.i].comments)
            self.i += 1
            fn.body = [x for x in self.parse_items(True, "", False, "")
                       if isinstance(x, vibeir.Stmt)]
        return fn
