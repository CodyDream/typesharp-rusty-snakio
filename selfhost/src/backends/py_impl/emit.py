"""Module assembly for the Python backend (VibeIR -> Python).

The shared emitter combines the expression, statement and declaration mixins.
``emit`` is the single public entry point re-exported by
``backends.python_backend``.
"""
from __future__ import annotations

import re
from typing import List, Optional

from vibeir import Comment, Expr, Function, Import, Module, Stmt

from .decl import DeclMixin, protocol_decl_info
from .expr import (
    ExprMixin,
    _ir_get,
    _iter_decl_members,
    _name,
    _protocol_tables,
    _type_needs_any,
)
from .stmt import StmtMixin

__all__ = ["emit", "_Emitter"]


def _nested_import_paths(module: Module) -> List[str]:
    """Import paths tucked inside statement bodies (a frontend quirk)."""
    paths: List[str] = []

    def walk(items: List) -> None:
        for item in items or []:
            if isinstance(item, Import):
                paths.append(str(item.path or "").strip())
            if isinstance(item, Stmt):
                walk(item.body)
                walk(item.orelse)

    walk(module.imports)
    for f in module.functions or []:
        walk(f.body)
    for t in module.types or []:
        for m in t.methods or []:
            # A protocol's ``methods`` may hold Member nodes (no body).
            walk(getattr(m, "body", None) or [])
    return paths


def _needs_any(module: Module, protocols: Optional[tuple]) -> bool:
    """Whether any emitted annotation will mention ``Any``."""
    def expr(e: Optional[Expr]) -> bool:
        if e is None:
            return False
        # ``new list`` / ``new dict`` render as ``list[Any]()`` / ``dict[str, Any]()``.
        if e.kind == "new" and str(e.value or "").lower() in (
                "list", "vec", "array", "slice", "set", "hashset",
                "dict", "map", "hashmap", "dictionary"):
            return True
        return (_type_needs_any(e.vtype, protocols)
                or expr(e.left) or expr(e.right) or expr(e.target)
                or any(expr(a) for a in e.args or []))

    def stmts(items: List[Stmt]) -> bool:
        for s in items or []:
            if (_type_needs_any(s.vtype, protocols) or expr(s.expr)
                    or expr(s.target) or expr(s.cond)
                    or stmts(s.body) or stmts(s.orelse)):
                return True
        return False

    def fn(f: Function) -> bool:
        # ``Function`` nodes carry body/params; structural ``Member`` nodes
        # mixed into ``methods`` only carry a signature.
        return (_type_needs_any(_ir_get(f, "return_type", None), protocols)
                or any(_type_needs_any(_ir_get(p, "vtype", None), protocols)
                       for p in (_ir_get(f, "params", None) or []))
                or stmts(_ir_get(f, "body", None) or []))

    return (any(fn(f) for f in module.functions or [])
            or any(fn(m) for t in module.types or [] for m in t.methods or [])
            or any(_type_needs_any(_ir_get(f, "vtype", None), protocols)
                   for t in module.types or [] for f in t.fields or [])
            or any(_type_needs_any(_ir_get(m, "vtype", None), protocols)
                   for t in module.types or [] for m in _iter_decl_members(t)))


_FROM_IMPORT_RE = re.compile(r"^from\s+(\S+)\s+import\s+(.+?)\s*$")


def _dedupe_from_imports(lines: List[str]) -> List[str]:
    """Fold module-level ``from M import ...`` lines that share a module.

    A module's names are collected in first-seen order; repeated names (and
    whole repeated lines, e.g. a source-level ``from typing import Protocol``
    next to the synthesized combined typing import) drop out.  Anything that
    is not a plain from-import at indent 0 is passed through untouched, and a
    module with a single duplicate-free line keeps that line byte-for-byte,
    including its surrounding blank-line layout.
    """
    out: List[str] = []
    first: dict = {}  # module -> index of that module's line in ``out``
    for line in lines:
        if line != line.strip() or "#" in line:
            out.append(line)
            continue
        match = _FROM_IMPORT_RE.match(line)
        if not match:
            out.append(line)
            continue
        module, raw = match.group(1), match.group(2)
        entries = [e.strip() for e in raw.split(",") if e.strip()]
        if not entries:
            out.append(line)
            continue
        unique = list(dict.fromkeys(entries))

        if module not in first:
            first[module] = len(out)
            out.append(line if unique == entries else
                       "from %s import %s" % (module, ", ".join(unique)))
            continue

        idx = first[module]
        prior = _FROM_IMPORT_RE.match(out[idx])
        merged = [e.strip() for e in prior.group(2).split(",") if e.strip()] if prior else []
        changed = False
        for entry in unique:
            if entry not in merged:
                merged.append(entry)
                changed = True
        if changed:
            out[idx] = "from %s import %s" % (module, ", ".join(merged))
        # The extra line was separated from the earlier one by a blank line;
        # remove that separator along with it.
        if out and out[-1] == "":
            out.pop()
    return out


class _Emitter(ExprMixin, StmtMixin, DeclMixin):
    """State shared by all three rendering halves (just the output lines)."""

    def __init__(self) -> None:
        self.lines: List[str] = []
        self.protocols: Optional[tuple] = None

    def add(self, indent: int, text: str) -> None:
        self.lines.append((" " * indent + text) if text else "")


def emit(module: Module) -> str:
    """Render a VibeIR Module as Python source text."""
    if module is None:
        return ""
    em = _Emitter()
    em.protocols = _protocol_tables(module)
    comments = list(module.comments or [])
    has_code = False

    for c in comments:
        if c.placement == "before":
            em.lines.extend(em.comment_lines(c, 0))

    # Combine all typing names into one native import line.  The plain
    # ``from typing import Any`` path stays byte-identical for old IR.
    paths = set(_nested_import_paths(module))
    paths.update(str(i.path or "").strip() for i in module.imports or [])
    protocols = [t for t in module.types or []
                 if str(getattr(t, "kind", "") or "").lower() == "protocol"]
    needs_protocol = bool(protocols) or "typing.Protocol" in paths
    needs_runtime = ("typing.runtime_checkable" in paths
                     or any(protocol_decl_info(t)[0] for t in protocols))
    typing_names: List[str] = []
    if needs_protocol:
        typing_names.append("Protocol")
    if needs_runtime:
        typing_names.append("runtime_checkable")
    if _needs_any(module, em.protocols):
        typing_names.append("Any")
    if typing_names:
        em.add(0, "from typing import " + ", ".join(typing_names))
        has_code = True

    def push(lines: List[str]) -> None:
        nonlocal has_code
        if not lines:
            return
        if has_code:
            em.add(0, "")
        em.lines.extend(lines)
        has_code = True

    for imp in module.imports or []:
        push(em.import_lines(imp, 0))
    for decl in module.types or []:
        if str(getattr(decl, "kind", "") or "").lower() == "protocol":
            # Decorator/base comments are rendered as real Python syntax by
            # type_lines(); don't echo them a second time.
            _, visible = protocol_decl_info(decl)
            push(em.decorate(visible, em.type_lines(decl, 0), 0))
        else:
            push(em.decorate(decl.comments, em.type_lines(decl, 0), 0))
    for fn in module.functions or []:
        if fn.is_top_level:
            # Synthetic container for source-level statements: emit its body
            # directly at module level (indent 0) rather than defining a
            # never-called ``def main(): ...`` wrapper.
            child = _Emitter()
            child.protocols = em.protocols
            child.stmts(fn.body or [], 0)
            if child.lines:
                push(em.decorate(fn.comments, child.lines, 0))
        else:
            push(em.decorate(fn.comments, em.function_lines(fn, 0), 0))
            if fn.is_entry:
                # The frontend removed the source-level ``__main__`` guard and
                # marked the real entry function; restore an equivalent guard
                # so the generated program actually runs.
                push(['if __name__ == "__main__":', "    %s()" % _name(fn.name)])
    for c in comments:
        if c.placement != "before":
            push(em.comment_lines(c, 0))

    # Collapse redundant ``from ... import ...`` lines, then remove trailing
    # blank lines and allow at most one blank separator.
    em.lines = _dedupe_from_imports(em.lines)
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
