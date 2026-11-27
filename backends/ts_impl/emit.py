"""Module assembly for the TypeScript backend (VibeIR -> TypeScript).

The shared emitter combines the expression, statement and declaration mixins.
``emit`` is the single public entry point re-exported by
``backends.typescript_backend``.
"""
from __future__ import annotations

from typing import Any, Dict, List

from vibeir import Expr, Module, Stmt, TypeDecl

from .decl import DeclMixin, _is_python_stdlib_import, _visible_comments
from .expr import (
    ExprMixin,
    _is_decl_member,
    _is_dict_expr,
    _is_dict_type,
    _iter_decl_members,
    _literal,
    _member_is_method,
    _member_name,
    _mget,
    _name,
    build_print_types,
)
from .stmt import StmtMixin

__all__ = ["emit", "_Emitter"]


def _is_future_import(imp: Any) -> bool:
    """Defensively detect any spelling of a Python ``__future__`` import."""
    path = str(getattr(imp, "path", "") or "").strip()
    path = path.replace(" ", "").replace("'", "").replace('"', "")
    return (path == "__future__" or path.startswith("__future__.")
            or path.lower().startswith("from__future__import"))


def _protocol_members(decl: TypeDecl) -> List[Dict[str, Any]]:
    """Member names/flags of a protocol, for structural checks and annotations."""
    members: List[Dict[str, Any]] = []
    seen = set()
    for field in decl.fields or []:
        if _is_decl_member(field) and _member_is_method(field):
            continue
        name = _member_name(field)
        if name and name not in seen:
            seen.add(name)
            members.append({"name": name, "is_method": False})
    for method in decl.methods or []:
        if _is_decl_member(method):
            continue  # included with the other Member nodes below
        name = _member_name(method)
        if name and name not in seen:
            seen.add(name)
            members.append({"name": name, "is_method": True})
    for member in _iter_decl_members(decl):
        name = _member_name(member)
        if name and name not in seen:
            seen.add(name)
            members.append({
                "name": name,
                "is_method": _member_is_method(member),
            })
    return members


def _decl_comments(decl: TypeDecl) -> List[Any]:
    """Drop Python-only decorator/base spelling from a declaration."""
    return _visible_comments(
        decl, drop_protocol=(decl.kind or "class").lower() == "protocol")


def _constant_mirrors(module: Module) -> dict:
    """Top-level statements that repeat a ``Module.constants`` entry."""
    names = {_name(_mget(c, "name", "")) for c in
             (getattr(module, "constants", None) or [])}
    mirrors: dict = {}

    def walk(items) -> None:
        for st in items or []:
            if not isinstance(st, Stmt):
                continue
            name = ""
            if st.kind == "var":
                name = _name(st.name)
            elif st.kind == "assign" and isinstance(st.target, Expr):
                name = _name(st.target.value)
            if name in names:
                mirrors.setdefault(name, []).append(st)
            walk(st.body)
            walk(st.orelse)
            walk(getattr(st, "handlers", None))
            walk(getattr(st, "finalbody", None))

    for fn in module.functions or []:
        if fn.is_top_level:
            walk(fn.body)
    return mirrors


def _without_mirrors(items: List[Stmt], mirrors: dict) -> List[Stmt]:
    skip = {id(st) for group in mirrors.values() for st in group}
    return [st for st in items or [] if id(st) not in skip]


def _constant_lines(em: "_Emitter", module: Module, mirrors: dict) -> List[str]:
    """Module-level ``const`` declarations from ``Module.constants``."""
    lines: List[str] = []
    for constant in (getattr(module, "constants", None) or []):
        name = _name(_mget(constant, "name", ""))
        if not name or name == "_":
            continue
        expr = _mget(constant, "expr", None)
        if expr is None:
            expr = _mget(constant, "default", None)
        if isinstance(expr, Expr):
            text = em.expr(expr)
        elif isinstance(expr, dict) and "kind" in expr:
            try:
                text = em.expr(Expr(**expr))
            except TypeError:
                text = _literal(expr)
        else:
            text = _literal(expr)
        if (_is_dict_expr(em, expr)
                or _is_dict_type(_mget(constant, "vtype", None))):
            em.dict_names.add(name)
        comments = [c for st in mirrors.get(name, []) for c in
                    _visible_comments(st)]
        lines.extend(em.decorate(comments, ["const %s = %s;" % (name, text)], 0))
    return lines


class _Emitter(ExprMixin, StmtMixin, DeclMixin):
    """State shared by all three rendering halves (just the output lines)."""

    def __init__(self) -> None:
        self.lines: List[str] = []
        # Set while emitting a method so bare ``self`` references become
        # ``this``; class names let ordinary class calls become ``new``.
        self.receiver: str = ""
        self.class_names = set()
        # Protocol name -> required members (derived from TypeDecl.kind).
        self.protocol_members_map: Dict[str, List[Dict[str, Any]]] = {}
        # Minimal inferred types used only to render print() arguments.
        self.print_types = None
        # Names known to hold Python dicts, so ``.get`` / ``in`` can be
        # translated with Python's own-key semantics.
        self.dict_names = set()
        # Set while emitting a ``catch`` body so a bare ``raise`` rethrows.
        self.catch_var = ""

    def add(self, indent: int, text: str) -> None:
        self.lines.append((" " * indent + text) if text else "")


def emit(module: Module) -> str:
    """Render a VibeIR Module as TypeScript source text."""
    if module is None:
        return ""
    em = _Emitter()
    em.class_names = {t.name for t in module.types or []}
    em.print_types = build_print_types(module)
    em.protocol_members_map = {
        t.name: _protocol_members(t)
        for t in module.types or []
        if (t.kind or "class").lower() == "protocol"
    }
    comments = list(module.comments or [])
    mirrors = _constant_mirrors(module)
    has_code = False

    for c in comments:
        if c.placement == "before":
            em.lines.extend(em.comment_lines(c, 0))

    def push(lines: List[str]) -> None:
        nonlocal has_code
        if not lines:
            return
        if has_code:
            em.add(0, "")
        em.lines.extend(lines)
        has_code = True

    for imp in module.imports or []:
        if _is_python_stdlib_import(imp) or _is_future_import(imp):
            continue
        push(em.import_lines(imp, 0))
    # Constants are declared before types/functions so every function in the
    # generated file can read them.
    push(_constant_lines(em, module, mirrors))
    for decl in module.types or []:
        push(em.decorate(_decl_comments(decl), em.type_lines(decl, 0), 0))
    for fn in module.functions or []:
        if fn.is_top_level:
            # Synthetic container for source-level statements: emit its body
            # directly at module level (indent 0) rather than defining a
            # never-called ``function main() { ... }`` wrapper.
            child = _Emitter()
            child.receiver = em.receiver
            child.class_names = set(em.class_names)
            child.protocol_members_map = em.protocol_members_map
            child.print_types = em.print_types
            child.dict_names = set(em.dict_names)
            child.catch_var = ""
            child.stmts(_without_mirrors(fn.body, mirrors), 0)
            if child.lines:
                push(em.decorate(_visible_comments(fn), child.lines, 0))
        else:
            push(em.decorate(_visible_comments(fn), em.function_lines(fn, 0), 0))
            if fn.is_entry:
                # A genuine main() entry point becomes a top-level invocation.
                push(["%s();" % _name(fn.name)])
    for c in comments:
        if c.placement != "before":
            push(em.comment_lines(c, 0))

    out: List[str] = []
    for line in em.lines:
        if line == "" and (not out or out[-1] == ""):
            continue
        out.append(line)
    while out and out[-1] == "":
        out.pop()
    if not out:
        return ""
    return "\n".join(out) + "\n"
