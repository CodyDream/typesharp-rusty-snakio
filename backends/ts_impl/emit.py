"""Module assembly for the TypeScript backend (VibeIR -> TypeScript).

The shared emitter combines the expression, statement and declaration mixins.
``emit`` is the single public entry point re-exported by
``backends.typescript_backend``.
"""
from __future__ import annotations

from typing import Any, Dict, List

from vibeir import Module, TypeDecl

from .decl import DeclMixin, _is_python_stdlib_import
from .expr import (
    ExprMixin,
    _is_decl_member,
    _iter_decl_members,
    _member_is_method,
    _member_name,
    _name,
    build_print_types,
)
from .stmt import StmtMixin

__all__ = ["emit", "_Emitter"]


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
    """Drop Python-only Protocol spelling from a protocol declaration."""
    comments = list(decl.comments or [])
    if (decl.kind or "class").lower() == "protocol":
        comments = [c for c in comments
                    if "protocol" not in str(c.text or "").lower()
                    and "runtime_checkable" not in str(c.text or "").lower()]
    return comments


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
        if _is_python_stdlib_import(imp):
            continue
        push(em.import_lines(imp, 0))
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
            child.stmts(fn.body or [], 0)
            if child.lines:
                push(em.decorate(fn.comments, child.lines, 0))
        else:
            push(em.decorate(fn.comments, em.function_lines(fn, 0), 0))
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
