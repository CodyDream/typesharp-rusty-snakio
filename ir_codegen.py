"""Generate ``generated_ir_stubs.py`` from the VibeIR dataclasses.

This script is deliberately small and standard-library-only.  It imports
``vibeir`` (it never edits it) and uses :func:`dataclasses.fields` to take a
snapshot of the IR schema.  It then writes a deterministic, rerunnable stub
module: one clearly-marked TODO handler per ``Expr.kind`` / ``Stmt.kind``, a
handler-registry skeleton, and a small ``Visitor`` scaffold.

Run it from any directory::

    python ir_codegen.py

The kind list is a union of three sources so new kinds are picked up without
touching this file:

1. the canonical lists below (copied from SPEC.md),
2. the ``kinds:`` block in ``vibeir.Expr`` / ``vibeir.Stmt`` docstrings,
3. literal kind strings used in ``vibeir.py`` (e.g. ``Expr("newkind", ...)``).

Extra dataclass fields and extra kinds are therefore tolerated gracefully;
unknown kinds still work through ``ir_visitor.Visitor.fallback``.
"""
from __future__ import annotations

import inspect
import re
from dataclasses import MISSING, fields, is_dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import vibeir

OUTPUT_NAME = "generated_ir_stubs.py"

# The dataclasses we snapshot, in a fixed order (keeps output deterministic).
SCHEMA_CLASSES: Tuple[str, ...] = (
    "Expr",
    "Stmt",
    "Function",
    "TypeDecl",
    "Module",
    "Param",
    "Comment",
    "VType",
    "Import",
)

# Normative minimum kinds from SPEC.md.  Docstring/source discovery below adds
# anything else the Phase 1 agent introduces while this generator is running.
HARDCODED_EXPR_KINDS: Tuple[str, ...] = (
    "literal",
    "ident",
    "binary",
    "unary",
    "call",
    "field",
    "index",
    "new",
    "cast",
    "raw",
    "fstring",
    "conditional",
    "comprehension",
    "lambda",
    "builtin",
)

HARDCODED_STMT_KINDS: Tuple[str, ...] = (
    "var",
    "assign",
    "expr",
    "return",
    "if",
    "for",
    "while",
    "break",
    "continue",
    "comment",
    "block",
    "raw",
)

_KIND_LINE_RE = re.compile(r"^([A-Za-z_]\w*)\s*->")
_SOURCE_KIND_TEMPLATES = (
    r"\b%s\(\s*['\"]([A-Za-z_]\w*)['\"]",            # Expr("newkind", ...)
    r"\b%s\(\s*kind\s*=\s*['\"]([A-Za-z_]\w*)['\"]",  # Expr(kind="newkind", ...)
)


def _type_name(annotation: object) -> str:
    """Render a dataclass field annotation as a short, stable string."""
    if isinstance(annotation, str):
        return annotation  # ``from __future__ import annotations`` gives strings
    return getattr(annotation, "__name__", str(annotation))


def schema_snapshot() -> Dict[str, Dict[str, str]]:
    """Read field names/types straight from ``vibeir`` via dataclasses.fields."""
    snapshot: Dict[str, Dict[str, str]] = {}
    for class_name in SCHEMA_CLASSES:
        cls = getattr(vibeir, class_name)
        if not is_dataclass(cls):
            raise TypeError(f"vibeir.{class_name} is no longer a dataclass")
        snapshot[class_name] = {
            f.name: _type_name(f.type) for f in fields(cls)
        }
    return snapshot


def fields_with_defaults() -> Dict[str, List[str]]:
    """Fields that have a default value or a default_factory."""
    result: Dict[str, List[str]] = {}
    for class_name in SCHEMA_CLASSES:
        cls = getattr(vibeir, class_name)
        result[class_name] = [
            f.name for f in fields(cls)
            if f.default is not MISSING or f.default_factory is not MISSING
        ]
    return result


def _docstring_kinds(cls: type) -> List[str]:
    """Pull ``kind -> ...`` entries out of a ``kinds:`` docstring block."""
    doc = inspect.getdoc(cls) or ""
    found: List[str] = []
    in_kinds = False
    for line in doc.splitlines():
        text = line.strip()
        if not in_kinds:
            if text.lower().startswith("kinds:"):
                in_kinds = True
            continue
        if not text:
            break
        match = _KIND_LINE_RE.match(text)
        if match:
            found.append(match.group(1))
    return found


def _source_kinds(class_name: str) -> List[str]:
    """Find ``Class("kind", ...)`` literals in vibeir.py (extra safety net)."""
    try:
        source = inspect.getsource(vibeir)
    except (OSError, TypeError):  # e.g. frozen/compiled module
        return []
    found: List[str] = []
    for template in _SOURCE_KIND_TEMPLATES:
        found.extend(re.findall(template % class_name, source))
    return found


def collect_kinds(cls: type, hardcoded: Sequence[str]) -> Tuple[str, ...]:
    """Union + sort all known kinds, with duplicates removed (deterministic)."""
    kinds = set(hardcoded)
    kinds.update(_docstring_kinds(cls))
    kinds.update(_source_kinds(cls.__name__))
    return tuple(sorted(kinds))


def _stub_name(family: str, kind: str, used: set) -> str:
    clean = re.sub(r"\W+", "_", kind).strip("_") or "unknown"
    name = f"handle_{family}_{clean}"
    suffix = 2
    while name in used:
        name = f"handle_{family}_{clean}_{suffix}"
        suffix += 1
    used.add(name)
    return name


def _dict_lines(title: str, mapping: Dict[str, Dict[str, str]]) -> List[str]:
    lines = [f"{title}: Dict[str, Dict[str, str]] = {{"]
    for class_name, field_map in mapping.items():
        lines.append(f"    {class_name!r}: {{")
        for field_name, type_text in field_map.items():
            lines.append(f"        {field_name!r}: {type_text!r},")
        lines.append("    },")
    lines.append("}")
    return lines


def render(schema: Dict[str, Dict[str, str]],
           defaults: Dict[str, List[str]],
           expr_kinds: Sequence[str],
           stmt_kinds: Sequence[str]) -> str:
    """Build the complete generated module as text."""
    lines: List[str] = []
    add = lines.append

    add('"""AUTO-GENERATED by ir_codegen.py — DO NOT EDIT BY HAND.')
    add("")
    add("Regenerate with:  python ir_codegen.py")
    add("")
    add("This is a scaffold: each handler below is a TODO stub that raises")
    add("NotImplementedError.  The reusable, production visitor lives in")
    add("ir_visitor.py; wire real handlers into its registry there.")
    add("")
    add("Extra kinds/fields discovered in vibeir.py are included automatically.")
    add('"""')
    add("from __future__ import annotations")
    add("")
    add("from typing import Any, Callable, Dict, List, Tuple")
    add("")
    add("import vibeir")
    add("")
    add("Handler = Callable[..., Any]")
    add("")
    add("# ---------------------------------------------------------------------------")
    add("# IR schema snapshot — read from vibeir via dataclasses.fields()")
    add("# ---------------------------------------------------------------------------")
    lines.extend(_dict_lines("SCHEMA", schema))
    add("")
    add("FIELDS_WITH_DEFAULTS: Dict[str, List[str]] = {")
    for class_name, field_names in defaults.items():
        rendered = ", ".join(repr(n) for n in field_names)
        add(f"    {class_name!r}: [{rendered}],")
    add("}")
    add("")
    add("# ---------------------------------------------------------------------------")
    add("# Known node kinds (hardcoded from SPEC.md + discovered from vibeir.py)")
    add("# ---------------------------------------------------------------------------")
    add("EXPR_KINDS: Tuple[str, ...] = (")
    for kind in expr_kinds:
        add(f"    {kind!r},")
    add(")")
    add("")
    add("STMT_KINDS: Tuple[str, ...] = (")
    for kind in stmt_kinds:
        add(f"    {kind!r},")
    add(")")
    add("")
    add("# ---------------------------------------------------------------------------")
    add("# Handler-registry skeleton")
    add("# ---------------------------------------------------------------------------")
    add("EXPR_HANDLERS: Dict[str, Handler] = {}")
    add("STMT_HANDLERS: Dict[str, Handler] = {}")
    add("# Family-qualified keys avoid collisions such as Expr:raw vs Stmt:raw.")
    add("HANDLERS: Dict[str, Handler] = {}")
    add("")
    add("")
    add("def register(kind: str, handler: Handler) -> Handler:")
    add('    """Register a handler under a (possibly family-qualified) key."""')
    add("    HANDLERS[kind] = handler")
    add("    return handler")
    add("")
    add("")
    add("def register_expr(kind: str, handler: Handler) -> Handler:")
    add('    """Convenience: register and echo back an Expr handler."""')
    add("    EXPR_HANDLERS[kind] = handler")
    add('    HANDLERS["Expr:" + kind] = handler')
    add("    return handler")
    add("")
    add("")
    add("def register_stmt(kind: str, handler: Handler) -> Handler:")
    add('    """Convenience: register and echo back a Stmt handler."""')
    add("    STMT_HANDLERS[kind] = handler")
    add('    HANDLERS["Stmt:" + kind] = handler')
    add("    return handler")
    add("")

    for family, class_name, kinds in (
        ("expr", "Expr", expr_kinds),
        ("stmt", "Stmt", stmt_kinds),
    ):
        add("# " + "-" * 75)
        add(f"# TODO stubs — one per {class_name}.kind")
        add("# " + "-" * 75)
        used: set = set()
        names: Dict[str, str] = {}
        for kind in kinds:
            fn_name = _stub_name(family, kind, used)
            names[kind] = fn_name
            add("")
            add(f"# TODO: implement the {class_name} kind {kind!r}.")
            add(f"def {fn_name}(node: vibeir.{class_name}) -> Any:")
            add(f'    """Placeholder for {class_name}(kind={kind!r}).')
            add("")
            add("    Replace this body (or register a real handler) when the kind is")
            add("    implemented.  See ARCHITECTURE.md -> 'Handler registry'.")
            add('    """')
            add(f'    raise NotImplementedError("TODO: handle {class_name} kind {kind!r}")')
        add("")
        add(f"# Populate the registry with the stubs above; swap in real handlers as")
        add(f"# each TODO is completed.")
        add(f"_{family.upper()}_STUBS: Dict[str, Handler] = {{")
        for kind in kinds:
            add(f"    {kind!r}: {names[kind]},")
        add("}")
        add("")
        add(f"for _kind, _handler in _{family.upper()}_STUBS.items():")
        add(f"    register_{family}(_kind, _handler)")
        add("")

    add("")
    add("# ---------------------------------------------------------------------------")
    add("# Visitor base skeleton (a scaffold; the real one is in ir_visitor.py)")
    add("# ---------------------------------------------------------------------------")
    add("class Visitor:")
    add('    """Minimal scaffold showing the registry-dispatch pattern.')
    add("")
    add("    Prefer ``from ir_visitor import Visitor`` for actual traversal work;")
    add("    this class exists so generated_ir_stubs.py stands on its own.")
    add('    """')
    add("")
    add("    def __init__(self) -> None:")
    add("        self.handlers: Dict[str, Handler] = dict(HANDLERS)")
    add("")
    add("    def register(self, key: str, handler: Handler) -> Handler:")
    add("        self.handlers[key] = handler")
    add("        return handler")
    add("")
    add("    def fallback(self, node: Any, *args: Any, **kwargs: Any) -> Any:")
    add("        kind = getattr(node, 'kind', '')")
    add("        raise NotImplementedError(")
    add("            f\"No handler for {type(node).__name__} (kind={kind!r})\"")
    add("        )")
    add("")
    add("    def visit(self, node: Any, *args: Any, **kwargs: Any) -> Any:")
    add("        cls = type(node).__name__")
    add("        kind = getattr(node, 'kind', '')")
    add("        for key in (f'{cls}:{kind}', cls, kind):")
    add("            handler = self.handlers.get(key)")
    add("            if handler is not None:")
    add("                return handler(node, *args, **kwargs)")
    add("        return self.fallback(node, *args, **kwargs)")
    add("")
    return "\n".join(lines)


def main() -> None:
    schema = schema_snapshot()
    defaults = fields_with_defaults()
    expr_kinds = collect_kinds(vibeir.Expr, HARDCODED_EXPR_KINDS)
    stmt_kinds = collect_kinds(vibeir.Stmt, HARDCODED_STMT_KINDS)
    text = render(schema, defaults, expr_kinds, stmt_kinds)

    output = Path(__file__).with_name(OUTPUT_NAME)
    # Explicit newline keeps output byte-identical on every platform.
    with output.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)

    print(
        f"wrote {output.name}: {len(text.splitlines())} lines, "
        f"{len(expr_kinds)} Expr kinds, {len(stmt_kinds)} Stmt kinds, "
        f"{len(schema)} dataclasses"
    )


if __name__ == "__main__":
    main()
