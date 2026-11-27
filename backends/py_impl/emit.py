"""Module assembly for the Python backend (VibeIR -> Python).

The shared emitter combines the expression, statement and declaration mixins.
``emit`` is the single public entry point re-exported by
``backends.python_backend``.
"""
from __future__ import annotations

import dataclasses as _dc
import re
from typing import Any, List, Optional

from vibeir import Comment, Expr, Function, Import, Module, Stmt, TypeDecl, VType

from .decl import (
    DeclMixin,
    _decorator_texts,
    _visible_comments,
    protocol_decl_info,
)
from .expr import (
    ExprMixin,
    _ir_get,
    _iter_decl_members,
    _literal,
    _name,
    _protocol_tables,
    _type_needs_any,
    _typing_names_for_type,
    _unquote,
)
from .stmt import StmtMixin

__all__ = ["emit", "_Emitter"]


def _is_future_import(imp: Any) -> bool:
    """Whether an import is ``from __future__ import ...`` in any spelling."""
    raw = (imp.get("path", "") if isinstance(imp, dict)
           else getattr(imp, "path", "")) or ""
    path = str(raw).strip().replace(" ", "").replace("'", "").replace('"', "")
    if path == "__future__" or path.startswith("__future__."):
        return True
    return bool(re.match(r"^from__future__import", path, re.IGNORECASE))


def _nested_import_paths(module: Module) -> List[str]:
    """Import paths tucked inside statement bodies (a frontend quirk)."""
    paths: List[str] = []

    def walk(items: List) -> None:
        for item in items or []:
            if isinstance(item, Import):
                if not _is_future_import(item):
                    paths.append(str(item.path or "").strip())
            if isinstance(item, Stmt):
                walk(item.body)
                walk(item.orelse)
                walk(getattr(item, "handlers", None))
                walk(getattr(item, "finalbody", None))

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
    def expr(e: Any) -> bool:
        if e is None:
            return False
        # ``new list`` / ``new dict`` render as ``list[Any]()`` / ``dict[str, Any]()``.
        if (str(_ir_get(e, "kind", "") or "") == "new"
                and str(_ir_get(e, "value", "") or "").lower() in (
                    "list", "vec", "array", "slice", "set", "hashset",
                    "dict", "map", "hashmap", "dictionary")):
            return True
        return (_type_needs_any(_ir_get(e, "vtype", None), protocols)
                or expr(_ir_get(e, "left", None))
                or expr(_ir_get(e, "right", None))
                or expr(_ir_get(e, "target", None))
                or expr(_ir_get(e, "cond", None))
                or any(expr(a) for a in (_ir_get(e, "args", None) or [])))

    def stmts(items: List[Any]) -> bool:
        for s in items or []:
            if not isinstance(s, (Stmt, dict)):
                continue  # e.g. an Import node nested in a statement body
            if isinstance(s, dict) and "kind" not in s:
                continue
            if (_type_needs_any(_ir_get(s, "vtype", None), protocols)
                    or expr(_ir_get(s, "expr", None))
                    or expr(_ir_get(s, "target", None))
                    or expr(_ir_get(s, "cond", None))
                    or expr(_ir_get(s, "type", None))
                    or expr(_ir_get(s, "guard", None))
                    or stmts(_ir_get(s, "body", None) or [])
                    or stmts(_ir_get(s, "orelse", None) or [])
                    or stmts(_ir_get(s, "handlers", None) or [])
                    or stmts(_ir_get(s, "finalbody", None) or [])):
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


def _walk_ir(node, seen=None):
    """Yield every IR node reachable from *node* (dataclasses, dicts, lists)."""
    seen = set() if seen is None else seen
    if node is None or isinstance(node, (str, bytes, int, float, bool)):
        return
    if id(node) in seen:
        return
    seen.add(id(node))
    if isinstance(node, VType):
        yield node
        for value in (node.args or []) + (node.members or []):
            yield from _walk_ir(value, seen)
        return
    if isinstance(node, Expr):
        yield node
        for value in (node.target, node.left, node.right, node.cond, node.vtype):
            yield from _walk_ir(value, seen)
        for value in (node.args or []) + list((node.data or {}).values()):
            yield from _walk_ir(value, seen)
        return
    if isinstance(node, Stmt):
        for value in (node.vtype, node.expr, node.target, node.cond,
                      getattr(node, "finalbody", None)):
            yield from _walk_ir(value, seen)
        for value in ((node.body or []) + (node.orelse or [])
                      + (getattr(node, "handlers", None) or [])
                      + (node.comments or [])):
            yield from _walk_ir(value, seen)
        data = getattr(node, "data", None)
        if isinstance(data, dict):
            for key in ("handlers", "finalbody", "orelse"):
                yield from _walk_ir(data.get(key), seen)
        return
    if isinstance(node, (list, tuple, set)):
        for value in node:
            yield from _walk_ir(value, seen)
        return
    if isinstance(node, dict):
        for value in node.values():
            yield from _walk_ir(value, seen)
        return
    if _dc.is_dataclass(node):
        yield node  # TypeDecl/Function nodes carry decorators
        for f in _dc.fields(node):
            yield from _walk_ir(getattr(node, f.name, None), seen)


def _module_import_names(module: Module, protocols: Optional[tuple]):
    """Typing / dataclasses names needed by the *whole* module."""
    typing: set = set()
    dataclasses: set = set()
    collection_types = (
        "list", "vec", "array", "slice", "set", "hashset",
        "dict", "map", "hashmap", "dictionary",
    )
    for node in _walk_ir(module):
        if isinstance(node, VType):
            _typing_names_for_type(node, protocols, typing)
        elif isinstance(node, Expr):
            if (node.kind == "new"
                    and str(node.value or "").strip().lower() in collection_types):
                typing.add("Any")
            if (node.kind == "builtin"
                    and _unquote(node.value) == "default_factory"):
                dataclasses.add("field")
        if isinstance(node, (TypeDecl, Function)):
            for deco in _decorator_texts(node):
                if "runtime_checkable" in deco:
                    typing.add("runtime_checkable")
                if "dataclass" in deco:
                    dataclasses.add("dataclass")
            # Unannotated dataclass fields are rendered as ``field: Any``.
            if isinstance(node, TypeDecl) and any(
                    "dataclass" in d for d in _decorator_texts(node)):
                if any(_ir_get(f, "vtype", None) is None
                       for f in (node.fields or [])):
                    typing.add("Any")
    return typing, dataclasses


def _constant_mirrors(module: Module) -> dict:
    """Top-level ``var`` statements that repeat a ``Module.constants`` entry.

    The Python frontend mirrors constants into the synthetic top-level body so
    that older backends still see them.  Emitting both copies would redeclare
    the name, so the early assignment owns the comments and the late mirror is
    suppressed.
    """
    names = {_name(_ir_get(c, "name", "")) for c in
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
    """Module-level assignments from ``Module.constants`` (newer IR)."""
    lines: List[str] = []
    for constant in (getattr(module, "constants", None) or []):
        name = _name(_ir_get(constant, "name", ""))
        if not name or name == "_":
            continue
        expr = _ir_get(constant, "expr", None)
        if expr is None:
            expr = _ir_get(constant, "default", None)
        if isinstance(expr, Expr):
            text = em.expr(expr)
        elif isinstance(expr, dict) and "kind" in expr:
            try:
                text = em.expr(Expr(**expr))
            except TypeError:
                text = _literal(expr)
        else:
            text = _literal(expr)
        comments = [c for st in mirrors.get(name, []) for c in
                    _visible_comments(st)]
        lines.extend(em.decorate(comments, ["%s = %s" % (name, text)], 0))
    return lines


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

    # ``__future__`` directives are not part of the IR import contract any
    # more.  Drop them defensively: a stray one nested in a statement body
    # would make the generated Python fail to parse.
    regular_imports = [imp for imp in (module.imports or [])
                       if not _is_future_import(imp)]

    # Combine all typing names into one native import line.  The plain
    # ``from typing import Any`` path stays byte-identical for old IR.
    paths = set(_nested_import_paths(module))
    paths.update(str(i.path or "").strip() for i in module.imports or [])
    protocols = [t for t in module.types or []
                 if str(getattr(t, "kind", "") or "").lower() == "protocol"]
    needs_protocol = bool(protocols) or "typing.Protocol" in paths
    needs_runtime = ("typing.runtime_checkable" in paths
                     or any(protocol_decl_info(t)[0] for t in protocols))
    typing_needed, dataclass_needed = _module_import_names(module, em.protocols)
    typing_names: List[str] = []
    if needs_protocol:
        typing_names.append("Protocol")
    if needs_runtime or "runtime_checkable" in typing_needed:
        typing_names.append("runtime_checkable")
    if "Optional" in typing_needed:
        typing_names.append("Optional")
    if "Any" in typing_needed or _needs_any(module, em.protocols):
        typing_names.append("Any")
    push(["from typing import " + ", ".join(typing_names)] if typing_names else [])
    dataclass_names = sorted(dataclass_needed)
    if dataclass_names:
        push(["from dataclasses import " + ", ".join(dataclass_names)])

    for imp in regular_imports:
        push(em.import_lines(imp, 0))
    # Module constants are defined before any function so every function body
    # can read them at call time (and the generated file stays importable).
    push(_constant_lines(em, module, mirrors))
    for decl in module.types or []:
        is_protocol = str(getattr(decl, "kind", "") or "").lower() == "protocol"
        # Decorator/base comments are rendered as real Python syntax by
        # type_lines(); don't echo them a second time.
        push(em.decorate(_visible_comments(decl, drop_protocol=is_protocol),
                         em.type_lines(decl, 0), 0))
    for fn in module.functions or []:
        if fn.is_top_level:
            # Synthetic container for source-level statements: emit its body
            # directly at module level (indent 0) rather than defining a
            # never-called ``def main(): ...`` wrapper.
            child = _Emitter()
            child.protocols = em.protocols
            child.stmts(_without_mirrors(fn.body, mirrors), 0)
            if child.lines:
                push(em.decorate(_visible_comments(fn), child.lines, 0))
        else:
            push(em.decorate(_visible_comments(fn), em.function_lines(fn, 0), 0))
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
