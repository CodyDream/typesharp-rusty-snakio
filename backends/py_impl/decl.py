"""Declaration emission for the Python backend (VibeIR -> Python).

Functions, type declarations, imports and comments are grouped here; they all
produce lists of lines that the module assembler places with blank separators.
"""
from __future__ import annotations

import re
from typing import Any, List, Tuple

from vibeir import Comment, Expr, Function, Import, Param, TypeDecl

from .expr import (
    _annotate,
    _factory_name,
    _ir_get,
    _is_decl_member,
    _is_factory_default,
    _iter_decl_members,
    _literal,
    _member_name,
    _name,
    _param_name,
    _unquote,
)


# Decorators that have a faithful Python spelling.  They may arrive as real
# ``decorators`` entries (newer IR) or as source before-comments (older IR);
# unknown comments stay comments and are never upgraded blindly.
_DECORATORS = frozenset({
    "dataclass", "runtime_checkable", "staticmethod", "classmethod",
    "property", "abstractmethod",
})
_DECO_RE = re.compile(r"^@?([A-Za-z_][A-Za-z0-9_.]*)")


def _decorator_name(text: object) -> str:
    match = _DECO_RE.match(str(text if text is not None else "").strip())
    return match.group(1) if match else ""


def _decorator_texts(node: Any) -> List[str]:
    """Known decorator lines (including ``@``) declared on an IR node."""
    out: List[str] = []
    seen = set()

    def add(raw: object) -> None:
        text = raw if isinstance(raw, str) else ""
        if not text:
            return
        text = text.strip()
        if not text.startswith("@"):
            text = "@" + text
        name = _decorator_name(text)
        if name in _DECORATORS and name not in seen:
            seen.add(name)
            out.append(text)

    for raw in (_ir_get(node, "decorators", None) or []):
        if isinstance(raw, Comment):
            add(raw.text)
        elif isinstance(raw, Expr):
            add(raw.raw or str(raw.value or ""))
        else:
            add(raw)
    for c in (_ir_get(node, "comments", None) or []):
        if _ir_get(c, "placement", "") == "before":
            add(_unquote(_ir_get(c, "text", "")))
    return out


def _visible_comments(node: Any, drop_protocol: bool = False) -> List[Comment]:
    """Comments to echo, without the decorators already rendered as syntax."""
    out: List[Comment] = []
    for c in (_ir_get(node, "comments", None) or []):
        if _ir_get(c, "placement", "") == "before":
            text = (_unquote(_ir_get(c, "text", "")) or "").strip()
            if _decorator_name(text) in _DECORATORS:
                continue
            if drop_protocol and (
                    text == "extends Protocol" or (
                        text.startswith("extends ") and "protocol" in text.lower())):
                continue
        out.append(c)
    return out


def protocol_decl_info(decl: TypeDecl) -> Tuple[bool, List[Comment]]:
    """Return ``(runtime_checkable, visible_comments)`` for a protocol decl.

    The Python frontend records ``@runtime_checkable`` and the ``Protocol``
    base as ordinary before-comments; the backend turns them into a real
    decorator/class base instead of echoing them as comments.
    """
    runtime_checkable = bool(getattr(decl, "runtime_checkable", False))
    if any("runtime_checkable" in d for d in _decorator_texts(decl)):
        runtime_checkable = True
    return runtime_checkable, _visible_comments(decl, drop_protocol=True)


def _factory_render(em: Any, node: Any, is_dataclass: bool) -> str:
    """Render a ``default_factory`` default in a class field."""
    expr = Expr(**node) if isinstance(node, dict) else node
    factory = _factory_name(em, expr)
    if is_dataclass:
        return "field(default_factory=%s)" % factory
    plain = {
        "list": "[]", "vec": "[]", "array": "[]", "slice": "[]",
        "set": "set()", "hashset": "set()", "dict": "{}",
        "map": "{}", "hashmap": "{}", "tuple": "()",
    }
    return plain.get(factory.lower(), factory + "()")


def _render_default(em, default) -> str:
    """Render a ``Param.default`` as a Python expression.

    Old frontends leave defaults as ``None``.  Newer ones store an ``Expr``
    (or its ``asdict()`` mapping); a bare Python value is accepted as a
    last-resort convenience so a partially converted IR still renders.
    """
    if default is None:
        return ""
    if _is_factory_default(default):
        return _factory_render(self, default, False)
    if isinstance(default, Expr):
        return em.expr(default)
    if isinstance(default, dict) and "kind" in default:
        try:
            return em.expr(Expr(**default))
        except TypeError:
            pass
    return _literal(default)


# A dotted path produced by ``from X import Y`` in the source frontend is
# stored as ``X.Y`` in VibeIR.  For well-known modules that is almost always a
# *name* inside the module (``typing.Protocol``, ``collections.abc.Iterable``),
# not a submodule, so ``import typing.Protocol`` fails at runtime.  A small
# known-module set lets us rewrite those to ``from X import Y`` without
# touching ordinary module paths (``import os.path`` stays an ``import``).
_KNOWN_MODULES = frozenset({
    "__future__", "typing", "collections", "abc", "dataclasses", "enum", "pathlib",
    "os", "sys", "math", "re", "json", "unittest", "asyncio",
    "functools", "itertools",
})
# Dotted paths that really are modules and must keep the plain ``import`` form.
_KNOWN_SUBMODULES = frozenset({"collections.abc", "os.path"})


def _dotted_import_line(path: str) -> str:
    """Render a raw dotted path, preferring ``from X import Y`` where safe."""
    plain = "import " + path
    if "." not in path or path in _KNOWN_SUBMODULES:
        return plain
    # A path already carrying ``as ...`` (or any other whitespace) is left to
    # the existing best-effort behaviour.
    if any(ch.isspace() for ch in path):
        return plain
    if path.startswith("collections.abc."):
        module, name = "collections.abc", path[len("collections.abc."):]
    else:
        module, _, name = path.partition(".")
        if module not in _KNOWN_MODULES:
            return plain
    if not name.isidentifier():
        return plain
    return "from %s import %s" % (module, name)


def _import_line(imp: Import) -> str:
    """Best-effort normalization of an import path into a Python import."""
    path = str(imp.path or "").strip()
    if not path:
        return ""
    path = re.sub(r"^(pub\s+)?(use|using|import|require|#include)\s+", "", path)
    path = re.sub(r"^require\s*\(\s*", "", path)
    path = path.strip().strip(";").strip()
    if len(path) >= 2 and path[0] == path[-1] and path[0] in "\"'":
        path = path[1:-1]
    path = path.strip("<>").strip()
    path = path.replace("::", ".").replace("/", ".")

    match = re.match(r"^from\s+(\S+)\s+import\s+(.+)$", path, re.IGNORECASE)
    if match:
        line = "from %s import %s" % (match.group(1), match.group(2))
    else:
        line = _dotted_import_line(path)
    if imp.alias:
        line += " as " + _name(imp.alias)
    return line


class DeclMixin:
    """Declaration/comment rendering half of the shared emitter."""

    def comment_lines(self, comment: Comment, indent: int) -> List[str]:
        pad = " " * indent
        return [pad + ("# " + line.rstrip() if line.rstrip() else "#")
                for line in ((comment.text or "").splitlines() or [""])]

    def comment_text(self, comment: Comment) -> str:
        parts = [line.rstrip() for line in (comment.text or "").splitlines() or [""]]
        return "  # " + " ".join(p for p in parts if p)

    def decorate(self, comments: List[Comment], lines: List[str],
                 indent: int) -> List[str]:
        """Attach before / inline / after comments to a rendered item."""
        comments = comments or []
        out: List[str] = []
        for c in comments:
            if c.placement == "before":
                out.extend(self.comment_lines(c, indent))
        start = len(out)
        out.extend(lines)
        for c in comments:
            if c.placement == "inline":
                if start < len(out):
                    out[start] += self.comment_text(c)
                else:
                    out.extend(self.comment_lines(c, indent))
        for c in comments:
            if c.placement == "after":
                out.extend(self.comment_lines(c, indent))
        return out

    def function_lines(self, fn: Function, indent: int,
                       in_class: bool = False) -> List[str]:
        params = list(fn.params or [])
        if in_class and (not params
                         or _name(params[0].name) not in ("self", "cls")):
            params = [Param("self")] + params
        pieces = []
        for p in params:
            n = _param_name(p.name)
            piece = "%s: %s" % (n, _annotate(self, p.vtype)) if p.vtype else n
            if p.default is not None:
                piece += " = " + self.expr(p.default)
            pieces.append(piece)
        ret = (" -> %s" % _annotate(self, fn.return_type)
               if fn.return_type is not None else "")
        prefix = "async " if fn.is_async else ""
        name = _name(fn.name)
        if fn.is_constructor and name != "__init__":
            name = "__init__"
        elif fn.is_stringify and name != "__str__":
            name = "__str__"
        lines = [" " * indent + deco for deco in _decorator_texts(fn)]
        lines.append(" " * indent + "%sdef %s(%s)%s:" % (
            prefix, name, ", ".join(pieces), ret))
        lines.extend(self.body_lines(fn.body, indent + 4))
        return lines

    def field_lines(self, field, indent: int, is_dataclass: bool = False) -> List[str]:
        """One class-body line for a field, including its default initializer."""
        vtype = _ir_get(field, "vtype", None)
        annotation = _annotate(self, vtype) if vtype else "Any"
        line = " " * indent + "%s: %s" % (_name(_member_name(field)), annotation)
        default_node = _ir_get(field, "default", None)
        if _is_factory_default(default_node):
            default = _factory_render(self, default_node, is_dataclass)
        else:
            default = _render_default(self, default_node)
        if default:
            line += " = " + default
        return [line]

    def protocol_attribute_lines(self, decl: TypeDecl, indent: int) -> List[str]:
        """Attribute members of a Protocol, from any supported IR container."""
        lines: List[str] = []
        seen = set()
        for field in (_ir_get(decl, "fields", None) or []):
            if _is_decl_member(field) and _ir_get(field, "is_method", False):
                continue  # a method member stored in ``fields``
            name = _member_name(field)
            if not name or name in seen:
                continue
            seen.add(name)
            lines.extend(self.field_lines(field, indent))
        for member in _iter_decl_members(decl):
            if _ir_get(member, "is_method", False):
                continue
            name = _member_name(member)
            if not name or name in seen:
                continue
            seen.add(name)
            lines.extend(self.field_lines(member, indent))
        return lines

    def protocol_method_lines(self, fn, indent: int) -> List[str]:
        """One-line ``def m(...) -> T: ...`` stub for a Protocol method."""
        pieces = []
        params = list(_ir_get(fn, "params", None) or [])
        if _is_decl_member(fn) and (
                not params
                or _param_name(_member_name(params[0])) not in ("self", "cls")):
            # Member nodes omit the receiver; Function nodes keep it.
            params = [Param("self")] + params
        for p in params:
            n = _param_name(_member_name(p))
            vt = _ir_get(p, "vtype", None)
            piece = "%s: %s" % (n, _annotate(self, vt)) if vt else n
            default = _ir_get(p, "default", None)
            if default is not None:
                piece += " = " + _render_default(self, default)
            pieces.append(piece)
        ret_type = _ir_get(fn, "return_type", None)
        ret = (" -> %s" % _annotate(self, ret_type)
               if ret_type is not None else "")
        prefix = "async " if _ir_get(fn, "is_async", False) else ""
        line = " " * indent + "%sdef %s(%s)%s: ..." % (
            prefix, _name(_member_name(fn)), ", ".join(pieces), ret)
        return self.decorate(_visible_comments(fn), [line], indent)

    def type_lines(self, decl: TypeDecl, indent: int) -> List[str]:
        pad = " " * indent
        inner = " " * (indent + 4)
        name = _name(_member_name(decl))
        kind = (decl.kind or "class").lower()
        decorators = _decorator_texts(decl)
        if kind == "protocol":
            runtime_checkable, _ = protocol_decl_info(decl)
            if (runtime_checkable
                    and not any("runtime_checkable" in d for d in decorators)):
                decorators.insert(0, "@runtime_checkable")
            lines = [" " * indent + d for d in decorators]
            lines.append(pad + "class %s(Protocol):" % name)
            body: List[str] = self.protocol_attribute_lines(decl, indent + 4)
            seen_methods = set()
            for method in decl.methods or []:
                if _is_decl_member(method):
                    continue  # handled together with other Member nodes
                seen_methods.add(_member_name(method))
                body.extend(self.protocol_method_lines(method, indent + 4))
            for member in _iter_decl_members(decl):
                if not _ir_get(member, "is_method", False):
                    continue
                name = _member_name(member)
                if name in seen_methods:
                    continue  # the same method is already a Function node
                seen_methods.add(name)
                body.extend(self.protocol_method_lines(member, indent + 4))
            if not body:
                body.append(inner + "pass")
            lines.extend(body)
            return lines
        is_dataclass = any("dataclass" in d for d in decorators)
        lines = [" " * indent + d for d in decorators]
        lines.append(pad + "class %s:" % name)
        body: List[str] = []
        match kind:
            case "enum":
                for i, f in enumerate(decl.fields or []):
                    body.append(inner + "%s = %d" % (_name(_member_name(f)), i))
                if not body:
                    body.append(inner + "pass")
            case _:
                declared = set()
                for f in decl.fields or []:
                    if _is_decl_member(f) and _ir_get(f, "is_method", False):
                        continue
                    fname = _member_name(f)
                    if not fname or fname in declared:
                        continue
                    declared.add(fname)
                    body.extend(self.field_lines(f, indent + 4, is_dataclass))
                for member in _iter_decl_members(decl):
                    if _ir_get(member, "is_method", False):
                        continue
                    fname = _member_name(member)
                    if not fname or fname in declared:
                        continue
                    declared.add(fname)
                    body.extend(self.field_lines(member, indent + 4, is_dataclass))
                for method in decl.methods or []:
                    if _is_decl_member(method):
                        continue  # structural metadata, not a Python method
                    body.extend(self.function_lines(method, indent + 4, in_class=True))
                if not body:
                    body.append(inner + "pass")
        lines.extend(body)
        return lines

    def import_lines(self, imp: Import, indent: int) -> List[str]:
        line = _import_line(imp)
        return [" " * indent + line] if line else []
