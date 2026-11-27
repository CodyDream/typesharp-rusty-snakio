"""Declaration emission for the TypeScript backend (VibeIR -> TypeScript).

Functions, type declarations, imports and comments are grouped here; they all
produce lists of lines that the module assembler places with blank separators.
"""
from __future__ import annotations

import re
from typing import List

from vibeir import Comment, Expr, Function, Import, TypeDecl

from .expr import (
    Expr,
    _field_name,
    _is_decl_member,
    _is_dict_type,
    _iter_decl_members,
    _literal,
    _mget,
    _member_is_method,
    _member_name,
    _factory_name,
    _factory_literal,
    _name,
    _param_name,
    _string,
    _unquote,
)


# The Python frontend flattens ``from X import Y`` into the dotted path
# ``X.Y``.  Neither that nor a plain ``import typing`` denotes a resolvable
# TypeScript module, so imports rooted in a Python stdlib module are dropped.
# Other paths are left alone: genuine JS/TS module imports (e.g.
# ``import foo from "foo"``) must still be emitted.
_PYTHON_STDLIB_MODULES = frozenset({
    "__future__", "abc", "argparse", "array", "ast", "asyncio", "base64", "bisect",
    "builtins", "calendar", "collections", "concurrent", "configparser",
    "contextlib", "copy", "csv", "dataclasses", "datetime", "decimal",
    "difflib", "enum", "fnmatch", "fractions", "functools", "glob",
    "hashlib", "heapq", "hmac", "html", "http", "importlib", "inspect",
    "io", "itertools", "json", "logging", "math", "multiprocessing",
    "operator", "os", "pathlib", "pickle", "platform", "pprint", "queue",
    "random", "re", "shlex", "shutil", "signal", "socket", "sqlite3",
    "statistics", "string", "subprocess", "sys", "tempfile", "threading",
    "time", "timeit", "traceback", "types", "typing", "unittest",
    "urllib", "uuid", "warnings", "weakref", "xml", "zipfile",
})


def _is_factory_default(node) -> bool:
    """Whether *node* is a ``default_factory`` builtin expression."""
    if isinstance(node, Expr):
        return node.kind == "builtin" and _unquote(node.value) == "default_factory"
    if isinstance(node, dict):
        return (node.get("kind") == "builtin"
                and _unquote(node.get("value")) == "default_factory")
    return False


def _render_default(em, default) -> str:
    """Render a ``Param.default`` as a TypeScript expression."""
    if default is None:
        return ""
    if _is_factory_default(default):
        node = Expr(**default) if isinstance(default, dict) else default
        return _factory_literal(_factory_name(em, node))
    if isinstance(default, Expr):
        return em.expr(default)
    if isinstance(default, dict) and "kind" in default:
        try:
            return em.expr(Expr(**default))
        except TypeError:
            pass
    return _literal(default)


# Python decorators have no TypeScript equivalent by default.  They are kept
# as a short block comment so the information survives without ever emitting
# Python decorator syntax into a TS file.
_TS_DECORATOR_NAMES = frozenset({
    "dataclass", "runtime_checkable", "staticmethod", "classmethod",
    "property", "abstractmethod",
})
_DECO_RE = re.compile(r"^@?([A-Za-z_][A-Za-z0-9_.]*)")


def _decorator_names(node) -> List[str]:
    """Known decorator names from a node's fields or source comments."""
    out: List[str] = []
    seen = set()

    def add(raw) -> None:
        text = raw.text if isinstance(raw, Comment) else (
            raw.raw if isinstance(raw, Expr) else str(raw or ""))
        text = str(text or "").strip()
        if not text:
            return
        match = _DECO_RE.match(text.lstrip("@"))
        if match and match.group(1) in _TS_DECORATOR_NAMES and match.group(1) not in seen:
            seen.add(match.group(1))
            out.append(match.group(1))

    for raw in (_mget(node, "decorators", None) or []):
        add(raw)
    for c in (_mget(node, "comments", None) or []):
        if str(_mget(c, "placement", "")) == "before":
            add(c)
    return out


def _decorator_lines(node) -> List[str]:
    return ["/* @%s */" % name for name in _decorator_names(node)]


def _visible_comments(node, drop_protocol: bool = False) -> List[Comment]:
    """Source comments, minus Python-only decorator/base markers."""
    out: List[Comment] = []
    for c in (_mget(node, "comments", None) or []):
        if str(_mget(c, "placement", "")) == "before":
            text = str(_mget(c, "text", "") or "").strip().lstrip("@")
            if text.split("(", 1)[0].strip() in _TS_DECORATOR_NAMES:
                continue
            if drop_protocol and (
                    "protocol" in text.lower()
                    or "runtime_checkable" in text.lower()
                    or text.startswith("extends ")):
                continue
        out.append(c)
    return out


def _import_path(imp: Import) -> str:
    """Extract the raw module path from an IR import, regardless of spelling."""
    path = str(getattr(imp, "path", "") or "").strip()
    if not path:
        return ""
    path = re.sub(r"^(pub\s+)?(use|using|import|require|#include)\s+", "", path,
                  flags=re.IGNORECASE)
    path = re.sub(r"^require\s*\(\s*", "", path)
    path = path.strip().strip(";").strip()
    if len(path) >= 2 and path[0] == path[-1] and path[0] in "\"'":
        path = path[1:-1]
    path = path.strip("<>").strip()
    match = re.match(r"^from\s+(\S+)\s+import\s+(.+)$", path, re.IGNORECASE)
    if match:
        path = match.group(1)
    return path


def _is_python_stdlib_import(imp: Import) -> bool:
    """True for Python stdlib imports, which have no TypeScript equivalent."""
    path = _import_path(imp)
    if not path:
        return False
    root = re.split(r"[./:]", path, maxsplit=1)[0].strip().lower()
    return root in _PYTHON_STDLIB_MODULES


def _import_line(imp: Import) -> str:
    """Normalize an IR import into a TypeScript import statement."""
    if _is_python_stdlib_import(imp):
        return ""
    path = str(imp.path or "").strip()
    if not path:
        return ""
    path = re.sub(r"^(pub\s+)?(use|using|import|require|#include)\s+", "", path)
    path = re.sub(r"^require\s*\(\s*", "", path)
    path = path.strip().strip(";").strip()
    if len(path) >= 2 and path[0] == path[-1] and path[0] in "\"'":
        path = path[1:-1]
    path = path.strip("<>").strip()
    path = path.replace("::", "/")

    match = re.match(r"^from\s+(\S+)\s+import\s+(.+)$", path, re.IGNORECASE)
    if match:
        module_path, names = match.group(1), match.group(2).strip()
        if names == "*":
            return "import * as %s from %s;" % (
                _name(imp.alias or "namespace"), _string(module_path))
        return "import { %s } from %s;" % (names, _string(module_path))
    if imp.alias:
        return "import * as %s from %s;" % (_name(imp.alias), _string(path))
    return "import %s;" % _string(path)


class DeclMixin:
    """Declaration/comment rendering half of the shared emitter."""

    def comment_lines(self, comment: Comment, indent: int) -> List[str]:
        pad = " " * indent
        text = comment.text or ""
        parts = text.splitlines() or [""]
        style = (comment.style or "line").lower()
        match style:
            case "block" | "doc":
                opener = "/**" if style == "doc" else "/*"
                if len(parts) == 1:
                    return [pad + opener + " " + parts[0].rstrip() + " */"]
                lines = [pad + opener]
                lines.extend(pad + " * " + p.rstrip() for p in parts)
                lines.append(pad + " */")
                return lines
            case _:
                return [pad + "// " + p.rstrip() if p.rstrip() else pad + "//"
                        for p in parts]

    def comment_text(self, comment: Comment) -> str:
        parts = [(p.rstrip() or "") for p in (comment.text or "").splitlines() or [""]]
        return "  // " + " ".join(p for p in parts if p)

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

    def function_lines(self, fn, indent: int, method: bool = False,
                       signature_only: bool = False) -> List[str]:
        pad = " " * indent
        modifiers = ""
        visibility = str(_mget(fn, "visibility", "") or "")
        if method and visibility in ("public", "private", "protected"):
            modifiers = visibility + " "
        if _mget(fn, "is_async", False):
            modifiers += "async "
        params = list(_mget(fn, "params", None) or [])
        receiver = _mget(fn, "receiver", "")
        if receiver:
            # The receiver is implicit in a TS method (``this``).
            params = [p for p in params
                      if str(_mget(p, "name", "")) != str(receiver)]
        pieces = []
        for p in params:
            n = _param_name(_mget(p, "name", ""))
            vt = _mget(p, "vtype", None)
            if _is_dict_type(vt):
                getattr(self, "dict_names", set()).add(n)
            piece = "%s: %s" % (n, self.type_text(vt)) if vt else n
            default = _mget(p, "default", None)
            if default is not None:
                piece += " = " + _render_default(self, default)
            pieces.append(piece)
        name = _name(_member_name(fn))
        if _mget(fn, "is_constructor", False):
            name = "constructor"
            ret = ""  # a constructor has no return type annotation
        elif _mget(fn, "is_stringify", False):
            name = "toString"
            ret = ": string"
        else:
            rt = _mget(fn, "return_type", None)
            ret = ": %s" % self.type_text(rt) if rt is not None else ""
        keyword = "" if (method or signature_only) else "function "
        head = "%s%s%s(%s)%s" % (
            modifiers, keyword, name, ", ".join(pieces), ret)
        decorators = [" " * indent + d for d in _decorator_lines(fn)]
        if signature_only:
            return decorators + [pad + head + ";"]
        lines = decorators + [pad + head + " {"]
        old_receiver = getattr(self, "receiver", "")
        if method:
            self.receiver = receiver or ""
        lines.extend(self.body_lines(_mget(fn, "body", None) or [], indent + 4))
        self.receiver = old_receiver
        lines.append(pad + "}")
        return lines

    def _constructor_fields(self, methods: List[Function]) -> List[str]:
        """Infer class fields assigned as ``self.x = ...`` in ``__init__``."""
        found: List[str] = []
        seen = set()
        for fn in methods or []:
            if not _mget(fn, "is_constructor", False):
                continue
            param_types = {
                _param_name(_mget(p, "name", "")): (
                    self.type_text(_mget(p, "vtype", None))
                    if _mget(p, "vtype", None) else "any")
                for p in (_mget(fn, "params", None) or [])
            }
            for st in (_mget(fn, "body", None) or []):
                if st.kind != "assign" or st.target is None:
                    continue
                tgt = st.target
                if tgt.kind != "field" or tgt.target is None:
                    continue
                recv = tgt.target
                if (recv.kind != "ident"
                        or str(recv.value) not in (fn.receiver, "self", "this")):
                    continue
                name = _field_name(tgt.value)
                if name in seen:
                    continue
                typ = "any"
                if st.expr is not None and st.expr.kind == "ident":
                    typ = param_types.get(_param_name(st.expr.value), "any")
                seen.add(name)
                found.append("%s: %s;" % (name, typ))
        return found

    def type_lines(self, decl: TypeDecl, indent: int) -> List[str]:
        pad = " " * indent
        inner = " " * (indent + 4)
        name = _name(decl.name)
        kind = (decl.kind or "class").lower()

        decorators = [" " * indent + d for d in _decorator_lines(decl)]
        match kind:
            case "enum":
                lines = decorators + [pad + "enum %s {" % name]
                fields = list(decl.fields or [])
                for i, f in enumerate(fields):
                    comma = "," if i < len(fields) - 1 else ""
                    lines.append(inner + _name(f.name) + comma)
                for method in decl.methods or []:
                    lines.extend(self.function_lines(method, indent + 4, method=True))
                lines.append(pad + "}")
                return lines

        # A protocol is structurally typed in TypeScript, so it becomes a
        # native ``interface`` with signatures only (no stub bodies).
        keyword = "interface" if kind in ("interface", "protocol") else "class"
        lines = decorators + [pad + "%s %s {" % (keyword, name)]
        declared = set()
        for f in decl.fields or []:
            if _is_decl_member(f) and _member_is_method(f):
                continue  # a method member stored among the fields
            fname = _name(_member_name(f))
            if not fname or fname in declared:
                continue
            declared.add(fname)
            vt = _mget(f, "vtype", None)
            text = "%s: %s" % (fname, self.type_text(vt) if vt else "any")
            default = _render_default(self, _mget(f, "default", None))
            if keyword == "class" and default:
                text += " = " + default
            lines.append(inner + text + ";")
        for member in _iter_decl_members(decl):
            if _member_is_method(member):
                continue
            fname = _name(_member_name(member))
            if not fname or fname in declared:
                continue
            declared.add(fname)
            vt = _mget(member, "vtype", None)
            lines.append(inner + "%s: %s;" % (
                fname, self.type_text(vt) if vt else "any"))
        if keyword == "class":
            for field in self._constructor_fields(decl.methods or []):
                if field.split(":", 1)[0] not in declared:
                    lines.append(inner + field)
        declared_methods = set()
        for method in decl.methods or []:
            if _is_decl_member(method):
                continue  # handled with the other Member nodes below
            name = _member_name(method)
            declared_methods.add(name)
            if kind == "protocol" and _mget(method, "is_constructor", False):
                continue  # constructors have no place in a TS interface
            lines.extend(self.function_lines(
                method, indent + 4, method=(keyword == "class"),
                signature_only=(keyword == "interface")))
        if keyword == "interface":
            # On a concrete class, ``members`` only repeats the real methods;
            # an interface, however, may carry signatures as Members alone.
            for member in _iter_decl_members(decl):
                if not _member_is_method(member):
                    continue
                name = _member_name(member)
                if name in declared_methods:
                    continue
                declared_methods.add(name)
                if _mget(member, "is_constructor", False):
                    continue
                lines.extend(self.function_lines(
                    member, indent + 4, method=False, signature_only=True))
        lines.append(pad + "}")
        return lines

    def import_lines(self, imp: Import, indent: int) -> List[str]:
        line = _import_line(imp)
        return [" " * indent + line] if line else []
