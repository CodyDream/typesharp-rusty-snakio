"""Expression emission for the Python backend (VibeIR -> Python).

Primitive rendering helpers live here together with the expression handler
registry. Handlers are plain module-level functions that take the shared
emitter, so new IR kinds only need one small function plus a registry entry.
"""
from __future__ import annotations

import os
import re
import sys
from typing import Any, List, Optional

try:  # normal import when the project root is on sys.path
    import vibeir
except ImportError:  # e.g. when the file is run directly
    sys.path.insert(
        0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    import vibeir

from vibeir import Expr, VType

# Names that cannot be used as Python identifiers / declarations.
_PY_KEYWORDS = {
    "False", "None", "True", "and", "as", "assert", "async", "await",
    "break", "class", "continue", "def", "del", "elif", "else", "except",
    "finally", "for", "from", "global", "if", "import", "in", "is",
    "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try",
    "while", "with", "yield", "match", "case",
}

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_BRACKET_TYPE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*\[(.+)\]$")


def _unquote(value: object) -> str:
    """Strip source-level quoting from a forward-reference type/name.

    A frontend may record ``Optional["VType"]`` or ``list["Member"]`` as a
    quoted spelling.  Quotes are a Python-specific annotation device; they
    have no meaning in VibeIR type names and would leak into other targets.
    """
    text = str(value if value is not None else "").strip()
    while len(text) >= 2 and text[0] in ("'", '"') and text[-1] == text[0]:
        text = text[1:-1].strip()
    return text


# ---------------------------------------------------------------------------
# primitive rendering helpers
# ---------------------------------------------------------------------------

def _bracket_parts(text: str) -> List[str]:
    """Split a generic argument list, respecting nested <>/[]/() groups."""
    parts: List[str] = []
    depth = 0
    part = ""
    for ch in text:
        if ch in "<[(":
            depth += 1
        elif ch in ">])":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(part.strip())
            part = ""
        else:
            part += ch
    if part.strip():
        parts.append(part.strip())
    return parts


def _parse_bracket_type(text: str) -> Optional[VType]:
    """Parse ``Outer[Inner[A, B]]`` without losing the nested argument list.

    ``vibeir.parse_type`` only tracks ``<...>`` nesting, so re-wrapping a
    bracket spelling with ``<...>`` mangles inner commas.  This helper splits
    on balanced brackets instead and keeps the wording source-faithful.
    """
    match = _BRACKET_TYPE_RE.match(text)
    if not match:
        return None
    head, inner = match.group(1).strip(), match.group(2)
    base = vibeir.parse_type(head)
    if base is None:
        return None
    args: List[VType] = []
    for piece in _bracket_parts(inner):
        sub = _parse_bracket_type(piece) or vibeir.parse_type(piece)
        if sub is not None:
            args.append(sub)
    return VType(name=base.name, original=text, args=args)


def _canonical(vtype: Optional[VType]) -> Optional[VType]:
    """Repair type names spelled with ``[...]`` instead of ``<...>``.

    Quoted forward references (``"Foo"`` / ``'Foo'``) are also unwrapped here
    so every downstream consumer sees a plain name.
    """
    if vtype is None:
        return vtype
    text = _unquote(vtype.name)
    if text != (vtype.name or "").strip():
        # A whole quoted spelling such as ``"list[int]"`` can be reparsed.
        rebuilt = _parse_bracket_type(text) or vibeir.parse_type(text)
        if rebuilt is not None:
            return rebuilt
    if vtype.args:
        return vtype
    return _parse_bracket_type(text) or vtype


def _name(name: object) -> str:
    """Keep the original name; sanitize only when invalid or reserved."""
    text = str(name if name is not None else "").strip()
    if not text:
        return "_"
    if "." in text:  # qualified name such as ``console.log`` / ``Math.PI``
        return ".".join(_name(part) for part in text.split("."))
    if _IDENT_RE.match(text) and text not in _PY_KEYWORDS:
        return text
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", text)
    if not cleaned or cleaned[0].isdigit():
        cleaned = "_" + cleaned
    if cleaned in _PY_KEYWORDS:
        cleaned += "_"
    return cleaned


def _string(value: object) -> str:
    """Double-quoted string, escaping backslash, quote and control chars."""
    text = str(value)
    text = (text.replace("\\", "\\\\")
                .replace('"', '\\"')
                .replace("\r", "\\r")
                .replace("\n", "\\n")
                .replace("\t", "\\t"))
    return '"' + text + '"'


def _literal(value: object) -> str:
    if value is None:
        return "None"
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, str):
        return _string(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_literal(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{" + ", ".join(
            "%s: %s" % (_literal(k), _literal(v)) for k, v in value.items()
        ) + "}"
    return _string(value)


def _member_name(member: object) -> str:
    """Member name from a `Member` object or its ``asdict()`` mapping."""
    if isinstance(member, dict):
        return str(member.get("name") or "")
    return str(getattr(member, "name", "") or "")


def _ir_get(node: Any, key: str, default: Any = None) -> Any:
    """Read an IR attribute from a dataclass node or an ``asdict()`` mapping."""
    if isinstance(node, dict):
        return node.get(key, default)
    return getattr(node, key, default)


def _is_decl_member(node: Any) -> bool:
    """Whether *node* is a structural ``Member`` rather than Function/Param.

    Protocol attribute members may be stored in ``TypeDecl.members``, in
    ``TypeDecl.fields`` or mixed into ``TypeDecl.methods`` depending on the
    frontend version.  ``Member`` always exposes ``is_method``/``vtype``;
    ``Function`` and ``Param`` do not (a ``Param`` has ``default`` instead).
    """
    if isinstance(node, dict):
        if "is_method" in node:
            return True
        return ("vtype" in node and "body" not in node
                and "default" not in node)
    return (hasattr(node, "is_method")
            or (hasattr(node, "vtype") and not hasattr(node, "body")
                and not hasattr(node, "default")))


def _iter_decl_members(decl: Any):
    """Yield every structural Member stored on a type declaration.

    Both the old IR (members folded into ``fields`` / ``methods``) and the
    newer IR (a dedicated ``members`` list) are supported; each node is
    yielded at most once.
    """
    seen = set()
    for container in ("fields", "members", "methods"):
        for item in (_ir_get(decl, container, None) or []):
            if not _is_decl_member(item) or id(item) in seen:
                continue
            seen.add(id(item))
            yield item


def _protocol_tables(module: Any) -> tuple:
    """Build ``(by_name, by_members)`` lookup tables for declared protocols.

    ``by_name`` maps a protocol's Python class name to its member-name set;
    ``by_members`` maps that set back to the name.  A duck ``VType`` (which may
    only carry member names, e.g. an inferred parameter) can then be annotated
    with the real protocol class instead of ``Any``.
    """
    by_name: dict = {}
    by_members: dict = {}
    for decl in getattr(module, "types", None) or []:
        if str(getattr(decl, "kind", "") or "").lower() != "protocol":
            continue
        name = _name(getattr(decl, "name", ""))
        if not name:
            continue
        names = set(
            [_name(m.name) for m in (getattr(decl, "methods", None) or [])
             if getattr(m, "name", None)]
            + [_name(f.name) for f in (getattr(decl, "fields", None) or [])
               if getattr(f, "name", None)]
        )
        # Newer frontends may carry structural attribute members in a
        # dedicated ``members`` list instead of (or alongside) ``fields``.
        names.update(_name(m) for m in
                     (_member_name(item) for item in _iter_decl_members(decl))
                     if m)
        names = frozenset(names)
        by_name.setdefault(name, names)
        if names:
            by_members.setdefault(names, name)
    return by_name, by_members


def _resolve_protocol(vtype: VType, protocols: Optional[tuple]) -> Optional[str]:
    """Protocol class name matching *vtype*, or ``None`` when unknown."""
    if not protocols:
        return None
    by_name, by_members = protocols
    name = _name(_unquote(vtype.name))
    if name and name.lower() != "any" and name in by_name:
        return name
    members = frozenset(_name(_member_name(m)) for m in vtype.members or [])
    if members:
        return by_members.get(members)
    return None


def _type(vtype: Optional[VType], protocols: Optional[tuple] = None) -> str:
    """Map a canonical VType to Python annotation syntax.

    Nominal types keep their original behaviour; ``dynamic`` becomes ``Any``
    and ``duck`` becomes the matching protocol name (or ``Any`` when no protocol
    with those members is declared).
    """
    vtype = _canonical(vtype)
    if vtype is None:
        return "Any"
    kind = str(getattr(vtype, "kind", "nominal") or "nominal").lower()
    if kind == "dynamic":
        return "Any"
    if kind == "duck":
        return _resolve_protocol(vtype, protocols) or "Any"
    name = _unquote(vtype.name or vtype.original) or "any"
    base = name.lower()
    args = [a for a in vtype.args if a is not None]

    match base:
        case "optional" | "maybe" | "nullable":
            # Quoted forward references are unwrapped recursively; the
            # ``Optional`` name is added to the typing import by the emitter.
            return "Optional[%s]" % (_type(args[0]) if args else "Any")
        case "void" | "unit" | "none" | "()":
            return "None"
        case "bool" | "boolean":
            return "bool"
        case ("int" | "integer" | "i8" | "i16" | "i32" | "i64" | "isize"
              | "uint" | "u8" | "u16" | "u32" | "u64" | "long" | "short"
              | "sbyte"):
            return "int"
        case "float" | "double" | "f32" | "f64" | "decimal" | "number":
            return "float"
        case "str" | "string" | "&str" | "char" | "char*" | "string_view":
            return "str"
        case "any" | "object" | "dynamic":
            return "Any"
        case "list" | "vec" | "array" | "slice" | "set" | "hashset":
            return "list[%s]" % (_type(args[0]) if args else "Any")
        case "dict" | "map" | "hashmap" | "dictionary":
            key = _type(args[0]) if args else "str"
            val = _type(args[1]) if len(args) > 1 else "Any"
            return "dict[%s, %s]" % (key, val)
        case _:  # custom generic type, e.g. Foo<Bar>
            if args:
                return "%s[%s]" % (name, ", ".join(_type(a) for a in args))
            return name


def _type_needs_any(vtype: Optional[VType],
                    protocols: Optional[tuple] = None) -> bool:
    vtype = _canonical(vtype)
    if vtype is None:
        return False
    kind = str(getattr(vtype, "kind", "nominal") or "nominal").lower()
    if kind == "dynamic":
        return True
    if kind == "duck":
        return _type(vtype, protocols) == "Any"
    if _unquote(vtype.name).lower() in ("any", "object", "dynamic"):
        return True
    return any(_type_needs_any(a, protocols) for a in vtype.args or [])


def _typing_names_for_type(vtype: Optional[VType], protocols: Optional[tuple] = None,
                           out: Optional[set] = None) -> set:
    """Collect typing imports implied by one VType (and its arguments)."""
    result = set() if out is None else out
    vtype = _canonical(vtype)
    if vtype is None:
        return result
    base = _unquote(vtype.name or vtype.original).lower()
    args = [a for a in vtype.args if a is not None]
    if base in ("optional", "maybe", "nullable"):
        result.add("Optional")
    # ``list[T]`` / ``dict[K, V]`` fall back to ``Any`` for missing arguments.
    if base in ("list", "vec", "array", "slice", "set", "hashset") and not args:
        result.add("Any")
    if base in ("dict", "map", "hashmap", "dictionary") and len(args) < 2:
        result.add("Any")
    if _type_needs_any(vtype, protocols):
        result.add("Any")
    for arg in vtype.args or []:
        _typing_names_for_type(arg, protocols, result)
    return result


def _annotate(em: Any, vtype: Optional[VType]) -> str:
    """``_type`` using the protocol table attached to the active emitter."""
    return _type(vtype, getattr(em, "protocols", None))


def _param_name(name: object) -> str:
    """Parameter spelling, preserving a leading ``*`` / ``**`` marker."""
    text = str(name if name is not None else "").strip()
    if text.startswith("**"):
        return "**" + _name(text[2:])
    if text.startswith("*"):
        return "*" + _name(text[1:])
    return _name(text)


def _fstring_text(text: object, delimiter: str) -> str:
    """Escape a literal f-string chunk for the chosen quote character."""
    out = str(text)
    out = out.replace("\\", "\\\\")
    out = out.replace(delimiter, "\\" + delimiter)
    out = out.replace("{", "{{").replace("}", "}}")
    out = (out.replace("\r", "\\r")
              .replace("\n", "\\n")
              .replace("\t", "\\t"))
    return out


# ---------------------------------------------------------------------------
# expression handlers
# ---------------------------------------------------------------------------

def _emit_literal(em: Any, e: Expr) -> str:
    return _literal(e.value)


def _emit_ident(em: Any, e: Expr) -> str:
    return _name(e.value)


_BOOL_OPS = {"&&": "and", "||": "or"}


def _has_typecheck(e: Optional[Expr]) -> bool:
    """Whether *e* contains a typecheck expression (below any nesting)."""
    if e is None:
        return False
    if e.kind == "typecheck":
        return True
    return any(_has_typecheck(getattr(e, attr, None))
               for attr in ("left", "right", "cond", "target"))


def _emit_binary(em: Any, e: Expr) -> str:
    # IR boolean operators use the C spelling.  Python needs ``and`` / ``or``
    # in every context (not only next to a structural check), otherwise the
    # generated source is syntactically invalid.
    op = _BOOL_OPS.get(str(e.op), str(e.op))
    return "%s %s %s" % (em.expr(e.left), op, em.expr(e.right))


def _emit_unary(em: Any, e: Expr) -> str:
    right = em.expr(e.right)
    match e.op:
        case "!" | "not":
            return "not " + right
        case _:
            return str(e.op) + right


def _call_args(em: Any, e: Expr) -> str:
    """Positional args plus ``name=value`` / ``**mapping`` from ``data``."""
    parts = [em.expr(a) for a in e.args or []]
    data = e.data or {}
    for name, value in (data.get("kwargs") or {}).items():
        parts.append("%s = %s" % (_name(name), em.expr(value)))
    for value in data.get("star_kwargs") or []:
        parts.append("**" + em.expr(value))
    # Legacy raw ``name=value`` entries in ``args`` are already emitted by
    # _emit_raw, so they keep working without any special casing here.
    return ", ".join(parts)


def _emit_call(em: Any, e: Expr) -> str:
    target = e.target
    is_print = (target is not None and target.kind == "ident"
                and str(target.value).strip() == "print")
    args = _call_args(em, e)
    if is_print:
        return "print(%s)" % args
    return "%s(%s)" % (em.expr(target), args)


def _emit_field(em: Any, e: Expr) -> str:
    return "%s.%s" % (em.expr(e.target), e.value)


def _emit_index(em: Any, e: Expr) -> str:
    idx = ", ".join(em.expr(a) for a in e.args or [])
    return "%s[%s]" % (em.expr(e.target), idx)


# Canonical type names whose ``new`` nodes are collection *literals* rather
# than ordinary constructor calls.  ``parse_type`` normalises the spelling
# (Vec/Array/Slice -> list, Map/HashMap -> dict, ...), so checking the
# canonical name covers every frontend spelling.  These must be emitted as
# native Python literals: ``list[Any](1, 2)`` is a call to a generic alias and
# raises ``TypeError`` at runtime, whereas ``[1, 2]`` is the intended value.
_LIST_TYPES = frozenset(("list",))
_DICT_TYPES = frozenset(("dict",))
_SET_TYPES = frozenset(("set", "hashset"))
_TUPLE_TYPES = frozenset(("tuple",))


def _emit_new(em: Any, e: Expr) -> str:
    vtype = _canonical(vibeir.parse_type(str(e.value)))
    args = [em.expr(a) for a in e.args or []]
    canonical = (vtype.name or "").lower() if vtype else str(e.value or "").strip().lower()
    if canonical in _LIST_TYPES:
        return "[" + ", ".join(args) + "]"
    if canonical in _DICT_TYPES:
        return "{" + ", ".join(args) + "}"
    if canonical in _SET_TYPES:
        # ``{}`` is an empty dict in Python, so an empty set needs the call.
        return "{" + ", ".join(args) + "}" if args else "set()"
    if canonical in _TUPLE_TYPES:
        # A one-element tuple needs its trailing comma to stay a tuple.
        return "(" + args[0] + ",)" if len(args) == 1 else "(" + ", ".join(args) + ")"
    cls = _type(vtype) if vtype else _name(e.value)
    return "%s(%s)" % (cls, ", ".join(args))


def _emit_cast(em: Any, e: Expr) -> str:
    return "%s  # cast: %s" % (em.expr(e.right), _annotate(em, e.vtype))


def _emit_raw(em: Any, e: Expr) -> str:
    return e.raw


def _emit_fstring(em: Any, e: Expr) -> str:
    """Rebuild a Python f-string from its neutral ``parts`` payload."""
    data = e.data or {}
    parts = data.get("parts") or []
    specs = data.get("format_specs") or {}
    rendered: List[tuple] = []  # (is_text, content)
    for idx, part in enumerate(parts):
        try:
            tag, payload = part[0], part[1]
        except (TypeError, IndexError, KeyError):
            continue
        if str(tag) == "text":
            rendered.append((True, str(payload)))
        else:  # "expr" (and any unknown tag is treated as an expression)
            inner = em.expr(payload)
            spec = specs.get(idx, specs.get(str(idx), ""))
            if spec:
                inner += ":" + str(spec)
            rendered.append((False, inner))
    # Prefer double quotes; switch to single quotes when an interpolated
    # expression itself contains a double quote (e.g. a nested f-string).
    delimiter = '"'
    for is_text, content in rendered:
        if not is_text and delimiter in content:
            delimiter = "'"
            break
    out = ["f" + delimiter]
    for is_text, content in rendered:
        if is_text:
            out.append(_fstring_text(content, delimiter))
        else:
            out.append("{" + content + "}")
    out.append(delimiter)
    return "".join(out)


def _emit_conditional(em: Any, e: Expr) -> str:
    data = e.data or {}
    then = em.expr(data.get("then"))
    other = em.expr(data.get("else"))
    return "(%s) if (%s) else (%s)" % (then, em.expr(e.cond), other)


def _comprehension_clauses(em: Any, data: dict) -> List[str]:
    """Render the ``for``/``if`` clauses of a comprehension in Python order."""
    var = _param_name(data.get("var") or "x")
    clauses = ["for %s in %s" % (var, em.expr(data.get("iter")))]
    filt = data.get("filter")
    if filt is not None:
        clauses.append("if %s" % em.expr(filt))
    for extra in data.get("generators") or []:
        if not isinstance(extra, dict):
            continue
        clauses.append("for %s in %s" % (
            _param_name(extra.get("var") or "x"), em.expr(extra.get("iter"))))
        for cond in extra.get("ifs") or []:
            clauses.append("if %s" % em.expr(cond))
    return clauses


def _emit_comprehension(em: Any, e: Expr) -> str:
    data = e.data or {}
    elt = em.expr(data.get("elt"))
    body = " ".join(_comprehension_clauses(em, data))
    if data.get("kind") == "set":
        opener, closer = "{", "}"
    elif data.get("generator"):
        opener, closer = "(", ")"
    else:  # list comprehension (default)
        opener, closer = "[", "]"
    return "%s%s %s%s" % (opener, elt, body, closer)


def _emit_lambda(em: Any, e: Expr) -> str:
    data = e.data or {}
    defaults = data.get("defaults") or {}
    pieces = []
    for raw in data.get("params") or []:
        text = _param_name(raw)
        default = defaults.get(str(raw))
        if default is None:
            default = defaults.get(_param_name(raw))
        if default is not None:
            text += " = " + em.expr(default)
        pieces.append(text)
    return "lambda %s: %s" % (", ".join(pieces), em.expr(data.get("body")))


def _factory_name(em: Any, node: Any) -> str:
    """Factory spelling carried by a ``default_factory`` builtin node."""
    if node is None:
        return ""
    if isinstance(node, dict):
        kind = str(node.get("kind") or "")
        data = node.get("data") or {}
        args = node.get("args") or []
        if kind in ("ident", "builtin", "new") and not args and not data:
            return _name(_unquote(node.get("value")))
        raw = data.get("factory") or (args[0] if args else None)
        return _factory_name(em, raw)
    if isinstance(node, Expr):
        data = node.data or {}
        if node.kind in ("ident", "builtin", "new") and not node.args and not data:
            return _name(_unquote(node.value))
        raw = data.get("factory") or (node.args[0] if node.args else None)
        if isinstance(raw, Expr) and raw.kind == "lambda":
            return em.expr(raw)
        return _factory_name(em, raw)
    return _name(_unquote(node))


def _is_factory_default(node: Any) -> bool:
    """Whether *node* is a ``default_factory`` builtin expression."""
    if isinstance(node, Expr):
        return node.kind == "builtin" and _unquote(node.value) == "default_factory"
    if isinstance(node, dict):
        return (node.get("kind") == "builtin"
                and _unquote(node.get("value")) == "default_factory")
    return False


def _emit_builtin(em: Any, e: Expr) -> str:
    """Builtins are ordinary calls in Python: ``f(args)`` / ``obj.m(args)``."""
    if _unquote(e.value) == "default_factory" and e.target is None:
        return "field(default_factory=%s)" % _factory_name(em, e)
    name = _name(e.value)
    inner = _call_args(em, e)
    if e.target is not None:
        return "%s.%s(%s)" % (em.expr(e.target), _name(e.value), inner)
    return "%s(%s)" % (name, inner)


def _as_vtype(value: object) -> Optional[VType]:
    """Accept a ``VType``, its ``asdict()`` mapping, or a type-name string."""
    if isinstance(value, VType):
        return value
    if isinstance(value, dict):
        members = []
        for raw in value.get("members") or []:
            if isinstance(raw, dict):
                members.append(vibeir.Member(name=str(raw.get("name") or "")))
            elif isinstance(raw, vibeir.Member):
                members.append(raw)
        return VType(
            name=str(value.get("name") or "any"),
            original=str(value.get("original") or ""),
            kind=str(value.get("kind") or "nominal"),
            members=members,
        )
    if isinstance(value, str):
        return vibeir.parse_type(value) or VType(value)
    return None


def _typecheck_members(data: dict) -> List[tuple]:
    """``[(name, is_method), ...]`` from a duck typecheck payload."""
    out: List[tuple] = []
    for raw in data.get("members") or []:
        name = _member_name(raw)
        if not name:
            continue
        if isinstance(raw, dict):
            is_method = bool(raw.get("is_method", False))
        else:
            is_method = bool(getattr(raw, "is_method", False))
        out.append((name, is_method))
    return out


def _duck_check(em: Any, target: str, members: List[tuple]) -> str:
    """Readable positive structural check built from ``hasattr``/``callable``."""
    checks: List[str] = []
    for name, is_method in members:
        quoted = _string(name)
        checks.append("hasattr(%s, %s)" % (target, quoted))
        if is_method:
            checks.append("callable(getattr(%s, %s))" % (target, quoted))
    if not checks:
        return "True"
    return "(" + " and ".join(checks) + ")"


def _emit_typecheck(em: Any, e: Expr) -> str:
    """Emit a native Python structural test, never IR-internal syntax."""
    data = e.data or {}
    target = em.expr(e.target)
    op = str(e.value or "hasattr").lower()
    if op == "isinstance":
        raw = data.get("type")
        vtype = _as_vtype(raw)
        if vtype is not None and str(vtype.kind).lower() in ("duck", "dynamic"):
            resolved = _annotate(em, vtype)
            if resolved != "Any":
                return "isinstance(%s, %s)" % (target, _name(resolved))
            if str(vtype.kind).lower() == "duck":
                return _duck_check(em, target, _typecheck_members(
                    raw if isinstance(raw, dict) else
                    {"members": getattr(raw, "members", None) or []}))
            return "isinstance(%s, object)" % target
        if vtype is not None:
            cls = _annotate(em, vtype)
        else:
            cls = _name(raw)
        # ``Any`` is not a usable isinstance() argument in Python.
        if cls == "Any":
            cls = "object"
        return "isinstance(%s, %s)" % (target, cls)
    if op == "duck":
        return _duck_check(em, target, _typecheck_members(data))
    # hasattr (and any unknown spelling falls back to the simplest test).
    return "hasattr(%s, %s)" % (target, _string(data.get("name") or ""))


def _fallback(em: Any, e: Expr) -> str:
    """Never crash on an unknown IR kind; keep the legacy best-effort output."""
    return _literal(e.value) if e.value is not None else str(e.raw)


EXPR_HANDLERS = {
    "literal": _emit_literal,
    "ident": _emit_ident,
    "binary": _emit_binary,
    "unary": _emit_unary,
    "call": _emit_call,
    "field": _emit_field,
    "index": _emit_index,
    "new": _emit_new,
    "cast": _emit_cast,
    "raw": _emit_raw,
    "fstring": _emit_fstring,
    "conditional": _emit_conditional,
    "comprehension": _emit_comprehension,
    "lambda": _emit_lambda,
    "builtin": _emit_builtin,
    "typecheck": _emit_typecheck,
}


class ExprMixin:
    """Expression-dispatch half of the shared emitter."""

    def expr(self, e: Optional[Expr]) -> str:
        if e is None:
            return "None"
        return EXPR_HANDLERS.get(e.kind, _fallback)(self, e)
