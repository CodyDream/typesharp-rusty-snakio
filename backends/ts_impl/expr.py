"""Expression emission for the TypeScript backend (VibeIR -> TypeScript).

Primitive rendering helpers live here together with the expression handler
registry. Handlers are plain module-level functions that take the shared
emitter, so new IR kinds only need one small function plus a registry entry.
"""
from __future__ import annotations

import os
import re
import sys
from typing import Any, Dict, List, Optional

try:  # normal import when the project root is on sys.path
    import vibeir
except ImportError:  # e.g. when the file is run directly
    sys.path.insert(
        0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    import vibeir

from vibeir import Expr, VType

# Strict / reserved words that cannot be used as TS identifiers.
_TS_KEYWORDS = {
    "break", "case", "catch", "class", "const", "continue", "debugger",
    "default", "delete", "do", "else", "enum", "export", "extends", "false",
    "finally", "for", "function", "if", "import", "in", "instanceof",
    "interface", "implements", "let", "new", "null", "package", "private",
    "protected", "public", "return", "static", "super", "switch",
    "throw", "true", "try", "typeof", "var", "void", "while", "with",
    "yield", "await",
}

_IDENT_RE = re.compile(r"^[A-Za-z_$][A-Za-z0-9_$]*$")
_BRACKET_TYPE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*\[(.+)\]$")


def _unquote(value: object) -> str:
    """Strip Python forward-reference quotes from a type/name spelling."""
    text = str(value if value is not None else "").strip()
    while len(text) >= 2 and text[0] in ("'", '"') and text[-1] == text[0]:
        text = text[1:-1].strip()
    return text


# Operators that differ between the IR / Python-like sources and TypeScript.
_OP_MAP = {
    "and": "&&",
    "or": "||",
    "is": "===",
    "is not": "!==",
}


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
    """Parse ``Outer[Inner[A, B]]`` without losing the nested argument list."""
    match = _BRACKET_TYPE_RE.match(text)
    if not match:
        return None
    base = vibeir.parse_type(match.group(1).strip())
    if base is None:
        return None
    args: List[VType] = []
    for piece in _bracket_parts(match.group(2)):
        sub = _parse_bracket_type(piece) or vibeir.parse_type(piece)
        if sub is not None:
            args.append(sub)
    return VType(name=base.name, original=text, args=args)


def _canonical(vtype: Optional[VType]) -> Optional[VType]:
    """Repair type names spelled with ``[...]`` instead of ``<...>``.

    Quoted forward references (``Optional["Foo"]`` / ``list["Foo"]``) are
    unwrapped so no Python-only quoting leaks into TypeScript annotations.
    """
    if vtype is None:
        return vtype
    text = _unquote(vtype.name)
    if text != (vtype.name or "").strip():
        rebuilt = _parse_bracket_type(text) or vibeir.parse_type(text)
        if rebuilt is not None:
            return rebuilt
    if vtype.args:
        return vtype
    return _parse_bracket_type(text) or vtype


def _name(name: object) -> str:
    """Keep the original name; convert to camelCase only when invalid in TS."""
    text = str(name if name is not None else "").strip()
    if not text:
        return "_"
    if "." in text:  # qualified name, e.g. ``console.log`` / ``Math.PI``
        return ".".join(_name(part) for part in text.split("."))
    if _IDENT_RE.match(text) and text not in _TS_KEYWORDS:
        return text
    parts = [p for p in re.split(r"[^A-Za-z0-9]+", text) if p]
    if not parts:
        return "_"
    result = parts[0][0].lower() + parts[0][1:]
    for part in parts[1:]:
        result += part[0].upper() + part[1:]
    if result[0].isdigit():
        result = "_" + result
    if result in _TS_KEYWORDS:
        result += "_"
    return result


def _field_name(name: object) -> str:
    """Property names may be reserved words in TS, so only fix invalid chars."""
    text = str(name if name is not None else "").strip()
    if _IDENT_RE.match(text):
        return text  # ``obj.class`` is legal TypeScript
    return _name(text)


def _string(value: object) -> str:
    text = str(value)
    text = (text.replace("\\", "\\\\")
                .replace('"', '\\"')
                .replace("\r", "\\r")
                .replace("\n", "\\n")
                .replace("\t", "\\t"))
    return '"' + text + '"'


def _literal(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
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


def _mget(obj: Any, key: str, default: Any = None) -> Any:
    """Read a field from either a dataclass IR node or a plain JSON dict."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


# ---------------------------------------------------------------------------
# Python dict support
# ---------------------------------------------------------------------------
# A Python dict is rendered as a plain JS object literal.  That keeps ordinary
# ``d[key]`` indexing (``obj[key]``) and ``key in d`` working verbatim, and it
# matches the ``Record<K, V>`` spelling already used by ``_type``.  Only the
# Python-specific operations (``.get`` and the strict ``in`` test) need a small
# translation, and they are limited to expressions known to hold a dict.

def _is_dict_constructor(value: object) -> bool:
    return str(value if value is not None else "").strip().lower() == "dict"


def _is_dict_new(e: Any) -> bool:
    """Whether *e* is the frontend's ``Expr('new', value='dict', args=...)``."""
    return (isinstance(e, Expr) and e.kind == "new"
            and _is_dict_constructor(e.value))


def _is_dict_type(vtype: Optional[VType]) -> bool:
    """Whether a type annotation denotes a Python dict / mapping."""
    vtype = _canonical(vtype)
    if vtype is None:
        return False
    return (str(getattr(vtype, "name", "") or "").strip().lower()
            in ("dict", "map", "hashmap", "dictionary"))


def _is_dict_expr(em: Any, e: Any) -> bool:
    """Best-effort check that an expression evaluates to a Python dict."""
    if _is_dict_new(e):
        return True
    if isinstance(e, Expr):
        if e.kind == "builtin" and e.target is None and _is_dict_constructor(e.value):
            return True
        if e.kind == "ident":
            return str(e.value) in (getattr(em, "dict_names", None) or set())
        if e.kind == "cast":
            return _is_dict_type(e.vtype)
    return False


def _dict_key(em: Any, key: Any) -> str:
    """Render a dict-literal key as a JS object property key."""
    if (isinstance(key, Expr) and key.kind == "literal"
            and isinstance(key.value, str)):
        return _literal(key.value)
    # Numbers, booleans, None and computed keys all become computed property
    # names, which JS coerces to strings exactly like ``d[key]`` indexing does.
    return "[%s]" % (em.expr(key) if key is not None else "null")


def _emit_dict_literal(em: Any, e: Expr) -> str:
    """Render ``Expr('new', value='dict')`` as a valid TS object literal."""
    parts: List[str] = []
    for arg in e.args or []:
        if isinstance(arg, Expr) and arg.kind == "binary" and arg.op == ":":
            key, value = arg.left, arg.right
            if (isinstance(key, Expr) and key.kind == "literal"
                    and key.value is None and _is_dict_expr(em, value)):
                # ``{**other}``: copy the other mapping into this one.  A real
                # ``None`` key also arrives as literal(None), but its value is
                # not a mapping, so it takes the computed-key path below.
                parts.append("...%s" % _safe_target(
                    em.expr(value) if value is not None else "{}"))
                continue
            parts.append("%s: %s" % (
                _dict_key(em, key), em.expr(value) if value is not None else "null"))
        else:
            # Unexpected shape; keep a best-effort, syntactically valid entry.
            parts.append("...%s" % _safe_target(em.expr(arg)))
    return "{" + ", ".join(parts) + "}"


def _emit_dict_get(em: Any, e: Expr) -> str:
    """Python ``d.get(key[, default])`` with Python's own-key semantics."""
    args = list(e.args or [])
    target = _safe_target(em.expr(e.target))
    key = em.expr(args[0]) if args else "null"
    default = em.expr(args[1]) if len(args) > 1 else "null"
    return ("(Object.prototype.hasOwnProperty.call(%s, %s) ? %s[%s] : %s)"
            % (target, key, target, key, default))


def _emit_dict_contains(em: Any, e: Expr, negate: bool) -> str:
    """Python ``key in d`` / ``key not in d`` (own keys only)."""
    target = _safe_target(em.expr(e.right))
    key = em.expr(e.left)
    test = "Object.prototype.hasOwnProperty.call(%s, %s)" % (target, key)
    return ("!" + test) if negate else test


def _member_name(member: Any) -> str:
    return str(_mget(member, "name", "") or "").strip()


def _member_is_method(member: Any) -> bool:
    return bool(_mget(member, "is_method", False))


def _is_decl_member(node: Any) -> bool:
    """Whether *node* is a structural ``Member`` rather than Function/Param.

    ``Member`` carries ``is_method``/``vtype``; a ``Function`` has ``body``
    while a ``Param`` has ``default``.  This lets the backend accept protocol
    attribute members whether the frontend puts them in ``members``, folds
    them into ``fields`` or mixes them into ``methods``.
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
    """Yield each structural Member stored anywhere on a TypeDecl, once."""
    seen = set()
    for container in ("fields", "members", "methods"):
        for item in (_mget(decl, container, None) or []):
            if not _is_decl_member(item) or id(item) in seen:
                continue
            seen.add(id(item))
            yield item


# Only a bare identifier (or a dotted chain of them) can be reused verbatim as
# the receiver of ``in`` / ``as any`` checks; anything else needs parentheses.
_ATOMIC_RE = re.compile(r"^[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*$")


def _safe_target(text: str) -> str:
    return text if _ATOMIC_RE.match(text) else "(%s)" % text


def _member_signature(member: Any, protocols: Optional[Dict[str, List[Any]]]) -> str:
    """Render one structural ``Member`` as a TS interface member signature."""
    name = _field_name(_member_name(member)) or "_"
    if not _member_is_method(member):
        vt = _mget(member, "vtype", None)
        return "%s: %s;" % (name, _type(vt, protocols) if vt is not None else "any")
    params = []
    for param in (_mget(member, "params", None) or []):
        pname = _param_name(_mget(param, "name", "arg"))
        pvt = _mget(param, "vtype", None)
        params.append("%s: %s" % (
            pname, _type(pvt, protocols) if pvt is not None else "any"))
    ret = _mget(member, "return_type", None)
    return "%s(%s): %s;" % (
        name, ", ".join(params), _type(ret, protocols) if ret is not None else "any")


def _member_key(member: Any) -> tuple:
    return (_member_name(member), _member_is_method(member))


def _members_match(members: List[Any], proto_members: List[Any]) -> bool:
    """True when every required member is present in the protocol signature."""
    available = {_member_key(m) for m in (proto_members or [])}
    required = [_member_key(m) for m in (members or [])]
    return bool(required) and all(key in available for key in required)


def _protocol_for_members(members: List[Any],
                          protocols: Optional[Dict[str, List[Any]]]) -> str:
    """Find a protocol whose required members are exactly *members*."""
    wanted = {_member_key(m) for m in (members or [])}
    if not wanted or not protocols:
        return ""
    for name, proto_members in protocols.items():
        if {_member_key(m) for m in (proto_members or [])} == wanted:
            return name
    return ""


def _type(vtype: Optional[VType],
          protocols: Optional[Dict[str, List[Any]]] = None) -> str:
    """Map a canonical VType to TypeScript syntax."""
    vtype = _canonical(vtype)
    if vtype is None:
        return "any"
    kind = (getattr(vtype, "kind", "nominal") or "nominal").lower()
    if kind == "dynamic":
        return "any"
    if kind == "duck":
        members = list(getattr(vtype, "members", None) or [])
        if not members:
            return "any"
        name = _unquote(vtype.name)
        proto = (protocols or {}).get(name)
        if proto is not None and _members_match(members, proto):
            return _name(name)
        if name.lower() in ("", "any", "dynamic"):
            matched = _protocol_for_members(members, protocols)
            if matched:
                return _name(matched)
        return "{%s}" % " ".join(
            _member_signature(m, protocols) for m in members)

    name = _unquote(vtype.name or vtype.original) or "any"
    base = name.lower()
    args = [a for a in vtype.args if a is not None]

    match base:
        case "optional" | "maybe" | "nullable":
            return "%s | null" % (_type(args[0], protocols) if args else "any")
        case "void" | "unit" | "none" | "()":
            return "void"
        case "bool" | "boolean":
            return "boolean"
        case ("int" | "integer" | "i8" | "i16" | "i32" | "i64" | "isize"
              | "uint" | "u8" | "u16" | "u32" | "u64" | "long" | "short"
              | "sbyte" | "float" | "double" | "f32" | "f64" | "decimal"
              | "number"):
            return "number"
        case "str" | "string" | "&str" | "char" | "char*" | "string_view":
            return "string"
        case "any" | "object" | "dynamic":
            return "any"
        case "list" | "vec" | "array" | "slice" | "set" | "hashset":
            return "%s[]" % (_type(args[0], protocols) if args else "any")
        case "dict" | "map" | "hashmap" | "dictionary":
            key = _type(args[0], protocols) if args else "string"
            val = _type(args[1], protocols) if len(args) > 1 else (
                _type(args[0], protocols) if args else "any")
            return "Record<%s, %s>" % (key, val)
        case _:  # custom generic type: Foo<Bar>
            if args:
                return "%s<%s>" % (
                    name, ", ".join(_type(a, protocols) for a in args))
            return name


def _constructor(vtype: Optional[VType], fallback: object) -> str:
    """Type expression used after ``new``."""
    vtype = _canonical(vtype)
    if vtype is None:
        return _name(fallback)
    name = _unquote(vtype.name or vtype.original)
    base = name.lower()
    args = [a for a in vtype.args if a is not None]
    generic = "<%s>" % ", ".join(_type(a) for a in args) if args else ""
    match base:
        case "list" | "vec" | "array" | "slice" | "set" | "hashset":
            return "Array" + generic
        case "dict" | "map" | "hashmap" | "dictionary":
            return "Map" + generic
        case "str" | "string" | "&str" | "char" | "char*":
            return "String"
        case "bool" | "boolean":
            return "Boolean"
        case "int" | "float" | "number" | "integer":
            return "Number"
        case _:
            if args:
                return name + generic
            return name if name else _name(fallback)


def _template_text(text: object) -> str:
    """Escape a literal chunk for inclusion in a JS template literal."""
    out = str(text)
    out = out.replace("\\", "\\\\")
    out = out.replace("`", "\\`")
    out = out.replace("${", "\\${")
    out = (out.replace("\r", "\\r")
              .replace("\n", "\\n")
              .replace("\t", "\\t"))
    return out


def _param_name(name: object) -> str:
    """Parameter spelling; Python ``*args`` becomes a TS rest parameter."""
    text = str(name if name is not None else "").strip()
    if text.startswith("**") or text.startswith("*"):
        return "..." + _name(text.lstrip("*"))
    return _name(text)


def _call_args(em: Any, e: Expr) -> str:
    """Positional args plus keyword values rendered without ``name=`` syntax.

    TypeScript has no named-argument call syntax.  Keyword values are emitted
    positionally with a short ``/* name */`` comment so nothing is lost and no
    Python keyword-argument syntax leaks into the output.
    """
    parts = [em.expr(a) for a in e.args or []]
    data = e.data or {}
    for name, value in (data.get("kwargs") or {}).items():
        parts.append("%s /* %s */" % (em.expr(value), _name(name)))
    for value in data.get("star_kwargs") or []:
        parts.append("..." + em.expr(value))
    return ", ".join(parts)


# ---------------------------------------------------------------------------
# print() rendering
# ---------------------------------------------------------------------------
# Python's ``print(x)`` and JS's ``console.log(x)`` disagree on two common
# values: arrays are shown with spaces inside the brackets, and objects use
# their custom ``__str__`` in Python.  Requests around this are deliberately
# narrow: literals, numbers and strings keep their existing byte-identical
# rendering; only values inferred to be arrays or class instances get a
# Python-style conversion.

_LIST_TYPE_NAMES = frozenset(
    ("list", "vec", "array", "slice", "set", "hashset", "tuple"))


def _name_is_list(text: object) -> bool:
    """Whether a source type spelling denotes an array-like value."""
    raw = str(text if text is not None else "").strip().lower()
    return (raw in _LIST_TYPE_NAMES or raw.endswith("[]")
            or raw.startswith("list<") or raw.startswith("array<")
            or raw.startswith("vec<"))


def _print_kind_of_type(vtype: Optional[VType], class_names) -> Optional[str]:
    """Map an IR type to the only two kinds print() needs to special-case."""
    vtype = _canonical(vtype)
    if vtype is None:
        return None
    if str(getattr(vtype, "kind", "") or "").lower() == "duck":
        return None
    raw = _unquote(vtype.name or vtype.original)
    if _name_is_list(raw):
        return "list"
    base = raw.lower().replace("std::", "").split("<")[0]
    if base in _LIST_TYPE_NAMES or base.endswith("[]"):
        return "list"
    if raw in class_names or base in {str(c).lower() for c in class_names}:
        return "class"
    return None


class PrintTypes:
    """Minimal type inference used only by ``print`` argument rendering.

    The IR emitted by the frontends leaves most expressions untyped, so this
    collects the few facts that matter for output formatting: which names hold
    arrays, which hold class instances, and what functions return.  Unknowns
    are simply reported as ``None`` and keep the legacy rendering.
    """

    def __init__(self, class_names=()):
        self.class_names = {str(name) for name in class_names if name}
        self.assigns: Dict[str, Any] = {}
        self.annotations: Dict[str, Any] = {}
        self.returns: Dict[str, List[Any]] = {}
        self.return_types: Dict[str, Any] = {}
        self._cache: Dict[int, Optional[str]] = {}

    def kind(self, e: Any, stack: Optional[set] = None) -> Optional[str]:
        if e is None:
            return None
        key = id(e)
        if key in self._cache:
            return self._cache[key]
        active = set(stack or ())
        if key in active:
            return None  # cycle in the inferred facts; stay conservative
        active.add(key)
        result = self._kind(e, active)
        self._cache[key] = result
        return result

    def _kind(self, e: Any, stack: set) -> Optional[str]:
        kind = getattr(e, "kind", None)
        if kind == "literal":
            return "list" if isinstance(_mget(e, "value", None), (list, tuple)) else None
        if kind == "ident":
            name = str(_mget(e, "value", None) or "")
            annotated = self.annotations.get(name)
            if annotated is not None:
                found = _print_kind_of_type(annotated, self.class_names)
                if found:
                    return found
            if name in self.assigns:
                return self.kind(self.assigns[name], stack)
            return None
        if kind == "new":
            found = _print_kind_of_type(_mget(e, "vtype", None), self.class_names)
            if found:
                return found
            name = str(_mget(e, "value", None) or "")
            if _name_is_list(name):
                return "list"
            if name in self.class_names:
                return "class"
            return None
        if kind == "builtin":
            found = _print_kind_of_type(_mget(e, "vtype", None), self.class_names)
            if found:
                return found
            if str(_mget(e, "value", None) or "").lower() in ("list", "sorted"):
                return "list"
            return None
        if kind == "call":
            found = _print_kind_of_type(_mget(e, "vtype", None), self.class_names)
            if found:
                return found
            target = _mget(e, "target", None)
            if isinstance(target, Expr) and getattr(target, "kind", None) == "ident":
                name = str(_mget(target, "value", None) or "")
                if name in self.class_names:
                    return "class"  # constructor call
                known = {self.kind(r, stack) for r in self.returns.get(name, [])}
                known.discard(None)
                if len(known) == 1:
                    return next(iter(known))
                annotated = self.return_types.get(name)
                if annotated is not None:
                    return _print_kind_of_type(annotated, self.class_names)
            return None
        if kind == "comprehension":
            return None if (e.data or {}).get("generator") else "list"
        if kind == "conditional":
            then_kind = self.kind((e.data or {}).get("then"), stack)
            else_kind = self.kind((e.data or {}).get("else"), stack)
            return then_kind if then_kind and then_kind == else_kind else None
        if kind == "cast":
            return _print_kind_of_type(_mget(e, "vtype", None), self.class_names)
        return None


def build_print_types(module: Any) -> PrintTypes:
    """Collect the small set of facts needed to render print() arguments."""
    types = getattr(module, "types", None) or []
    ctx = PrintTypes([_mget(t, "name", "") for t in types])

    def collect(body: Any, fn_name: Optional[str] = None) -> None:
        for st in body or []:
            skind = _mget(st, "kind", None)
            if skind == "var":
                name = str(_mget(st, "name", "") or "")
                if name:
                    vtype = _mget(st, "vtype", None)
                    if vtype is not None:
                        ctx.annotations[name] = vtype
                    if _mget(st, "expr", None) is not None:
                        ctx.assigns[name] = _mget(st, "expr")
            elif skind == "assign":
                target = _mget(st, "target", None)
                if isinstance(target, Expr) and getattr(target, "kind", None) == "ident":
                    name = str(_mget(target, "value", None) or "")
                    if name:
                        ctx.assigns[name] = _mget(st, "expr", None)
            elif skind == "return" and fn_name and _mget(st, "expr", None) is not None:
                ctx.returns.setdefault(fn_name, []).append(_mget(st, "expr"))
            for key in ("body", "orelse", "finalbody", "handlers"):
                nested = _mget(st, key, None)
                if not nested:
                    continue
                if key == "handlers":
                    for handler in (nested if isinstance(nested, (list, tuple))
                                    else [nested]):
                        handler_body = _mget(handler, "body", None)
                        if handler_body:
                            collect(handler_body, fn_name)
                else:
                    collect(nested, fn_name)
            data = _mget(st, "data", None)
            if isinstance(data, dict):
                for key in ("body", "orelse", "finalbody", "handlers"):
                    nested = data.get(key)
                    if nested:
                        collect(nested, fn_name)

    for fn in getattr(module, "functions", None) or []:
        name = str(_mget(fn, "name", "") or "")
        rtype = _mget(fn, "return_type", None)
        if name and rtype is not None:
            ctx.return_types[name] = rtype
        for param in _mget(fn, "params", None) or []:
            pname = str(_mget(param, "name", "") or "")
            vtype = _mget(param, "vtype", None)
            if pname and vtype is not None:
                ctx.annotations[pname] = vtype
        collect(_mget(fn, "body", None), name)
    for decl in types:
        for method in _mget(decl, "methods", None) or []:
            for param in _mget(method, "params", None) or []:
                pname = str(_mget(param, "name", "") or "")
                vtype = _mget(param, "vtype", None)
                if pname and vtype is not None:
                    ctx.annotations[pname] = vtype
            collect(_mget(method, "body", None), None)
    return ctx


def _emit_print_args(em: Any, args: List[Expr]) -> str:
    """Render print arguments with Python-compatible array/object formatting."""
    ctx = getattr(em, "print_types", None)
    parts: List[str] = []
    for arg in args or []:
        text = em.expr(arg)
        found = ctx.kind(arg) if ctx is not None else None
        if found == "list":
            parts.append('"[" + %s.join(", ") + "]"' % _safe_target(text))
        elif found == "class":
            parts.append("String(%s)" % text)
        else:
            parts.append(text)
    # Python's print() separates positional arguments with a single space,
    # which is also what console.log() does for multiple arguments.
    return ", ".join(parts)


def _print_args(em: Any, e: Expr) -> str:
    """Print call arguments; keep the legacy kwargs passthrough untouched."""
    data = e.data or {}
    if data.get("kwargs") or data.get("star_kwargs"):
        return _call_args(em, e)
    return _emit_print_args(em, list(e.args or []))


def _comp_chain(em: Any, data: dict, reduce: bool = False) -> str:
    """Render a comprehension as ``iter.filter(...).map(...)`` (optionally reduce)."""
    var = _name(data.get("var") or "x")
    node = em.expr(data.get("iter"))
    filt = data.get("filter")
    if filt is not None:
        node += ".filter(%s => %s)" % (var, em.expr(filt))
    elt = em.expr(data.get("elt"))
    node += ".map(%s => %s)" % (var, elt)
    if reduce:
        node += ".reduce((a, b) => a + b, 0)"
    return node


def _emit_with_ident_override(em: Any, e: Expr, name: object,
                              replacement: str) -> str:
    """Emit *e* with one identifier replaced (used for sort key comparators)."""
    old = getattr(em, "_ident_override", None)
    cur = dict(old or {})
    cur[str(name)] = replacement
    em._ident_override = cur
    try:
        return em.expr(e)
    finally:
        em._ident_override = old


def _interp_expr(em: Any, e: Expr) -> str:
    """An f-string replacement field; conversions without a TS equivalent fade away."""
    if (isinstance(e, Expr) and e.kind == "builtin" and e.target is None
            and e.value in ("repr", "ascii") and len(e.args or []) == 1):
        return em.expr(e.args[0])
    return em.expr(e)


# ---------------------------------------------------------------------------
# expression handlers
# ---------------------------------------------------------------------------

def _emit_literal(em: Any, e: Expr) -> str:
    return _literal(e.value)


def _emit_ident(em: Any, e: Expr) -> str:
    name = str(e.value) if e.value is not None else ""
    override = getattr(em, "_ident_override", None) or {}
    if name in override:
        return override[name]
    receiver = getattr(em, "receiver", "")
    if receiver and name == receiver:
        return "this"
    return _name(e.value)


def _emit_binary(em: Any, e: Expr) -> str:
    op = e.op
    if op in ("in", "not in") and _is_dict_expr(em, e.right):
        return _emit_dict_contains(em, e, negate=(op == "not in"))
    left = em.expr(e.left)
    right = em.expr(e.right)
    match op:
        case "//":  # no floor-division operator in TS
            return "Math.floor(%s / %s)" % (left, right)
        case _:
            return "%s %s %s" % (left, _OP_MAP.get(op, op), right)


def _emit_unary(em: Any, e: Expr) -> str:
    right = em.expr(e.right)
    op = e.op
    match op:
        case "not" | "!" | "is not":
            return "!" + right
        case "await" | "async":
            return op + " " + right
        case _:
            return str(op) + right


def _emit_call(em: Any, e: Expr) -> str:
    target = e.target
    is_print = (target is not None and target.kind == "ident"
                and str(target.value).strip() == "print")
    if is_print:
        return "console.log(%s)" % _print_args(em, e)
    args = _call_args(em, e)
    if (target is not None and target.kind == "ident"
            and str(target.value) in getattr(em, "class_names", ())):
        return "new %s(%s)" % (_name(target.value), args)
    if (target is not None and target.kind == "ident"
            and str(target.value).strip() in ("min", "max")):
        # Handles IR from other frontends that keeps min/max as plain calls.
        return "Math.%s(%s)" % (str(target.value).strip(), args)
    return "%s(%s)" % (em.expr(target), args)


def _emit_field(em: Any, e: Expr) -> str:
    return "%s.%s" % (em.expr(e.target), _field_name(e.value))


def _emit_index(em: Any, e: Expr) -> str:
    idx = ", ".join(em.expr(a) for a in e.args or [])
    return "%s[%s]" % (em.expr(e.target), idx)


def _emit_new(em: Any, e: Expr) -> str:
    if _is_dict_new(e):
        return _emit_dict_literal(em, e)
    vtype = vibeir.parse_type(str(e.value))
    cls = _constructor(vtype, e.value)
    args = ", ".join(em.expr(a) for a in e.args or [])
    return "new %s(%s)" % (cls, args)


def _emit_cast(em: Any, e: Expr) -> str:
    return "(%s as %s)" % (em.expr(e.right), em.type_text(e.vtype))


def _emit_raw(em: Any, e: Expr) -> str:
    return e.raw


def _emit_fstring(em: Any, e: Expr) -> str:
    """Render as a JS template literal, escaping text and interpolating exprs."""
    parts = (e.data or {}).get("parts") or []
    out = ["`"]
    for part in parts:
        try:
            tag, payload = part[0], part[1]
        except (TypeError, IndexError, KeyError):
            continue
        if str(tag) == "text":
            out.append(_template_text(payload))
        else:
            out.append("${" + _interp_expr(em, payload) + "}")
    out.append("`")
    return "".join(out)


def _emit_conditional(em: Any, e: Expr) -> str:
    data = e.data or {}
    return "(%s) ? (%s) : (%s)" % (
        em.expr(e.cond), em.expr(data.get("then")), em.expr(data.get("else")))


def _emit_comprehension(em: Any, e: Expr) -> str:
    return _comp_chain(em, e.data or {}, reduce=False)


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
    return "(%s) => %s" % (", ".join(pieces), em.expr(data.get("body")))


# Method-style builtins with a direct TypeScript spelling.  Anything not
# listed falls back to ``receiver.name(args)``.
_BUILTIN_METHOD_MAP = {
    "append": "push",
    "extend": "push",
    "strip": "trim",
    "lstrip": "trimStart",
    "rstrip": "trimEnd",
    "lower": "toLowerCase",
    "upper": "toUpperCase",
    "startswith": "startsWith",
    "endswith": "endsWith",
    "items": "entries",
}


def _emit_sorted(em: Any, e: Expr) -> str:
    args = list(e.args or [])
    if not args:
        return "[]"
    arr = em.expr(args[0])
    key = ((e.data or {}).get("kwargs") or {}).get("key")
    if isinstance(key, Expr) and key.kind == "lambda":
        kdata = key.data or {}
        params = kdata.get("params") or []
        param = params[0] if params else "x"
        body = kdata.get("body")
        left = _emit_with_ident_override(em, body, param, "a")
        right = _emit_with_ident_override(em, body, param, "b")
        return "%s.sort((a, b) => %s - %s)" % (arr, left, right)
    return "%s.sort()" % arr


def _emit_sum(em: Any, e: Expr) -> str:
    args = list(e.args or [])
    if not args:
        return "0"
    arg = args[0]
    if isinstance(arg, Expr) and arg.kind == "comprehension":
        return _comp_chain(em, arg.data or {}, reduce=True)
    return "%s.reduce((a, b) => a + b, 0)" % em.expr(arg)


def _emit_minmax(em: Any, e: Expr, func: str) -> str:
    """Python ``min`` / ``max`` -> ``Math.min`` / ``Math.max``.

    A single iterable argument is spread (arrays and generator/list
    comprehensions alike); a ``key=`` function is applied through a ``reduce``
    so the original element, not its key, is returned.
    """
    args = list(e.args or [])
    kwargs = (e.data or {}).get("kwargs") or {}
    key = kwargs.get("key")
    default = kwargs.get("default")
    cmp_op = "<" if func == "Math.min" else ">"
    if len(args) == 1:
        arg = args[0]
        if isinstance(arg, Expr) and arg.kind == "comprehension":
            text = _comp_chain(em, arg.data or {})
        else:
            text = em.expr(arg)
        left = right = kfun = None
        if isinstance(key, Expr) and key.kind == "lambda":
            kdata = key.data or {}
            params = kdata.get("params") or []
            param = params[0] if params else "x"
            body = kdata.get("body")
            left = _emit_with_ident_override(em, body, param, "a")
            right = _emit_with_ident_override(em, body, param, "b")
        elif key is not None:
            kfun = _safe_target(em.expr(key))

        def reduce_over(array_text: str) -> str:
            if left is not None:
                return ("%s.reduce((a, b) => (%s) %s (%s) ? a : b)"
                        % (array_text, left, cmp_op, right))
            if kfun is not None:
                return ("%s.reduce((a, b) => %s(a) %s %s(b) ? a : b)"
                        % (array_text, kfun, cmp_op, kfun))
            return "%s(...%s)" % (func, array_text)

        if default is not None:
            # ``min(items, default=d)``: evaluate the iterable only once.
            return ("((__vibe_items) => __vibe_items.length ? (%s) : %s)(%s)"
                    % (reduce_over("__vibe_items"), em.expr(default),
                       _safe_target(text)))
        return reduce_over(_safe_target(text))
    return "%s(%s)" % (func, ", ".join(em.expr(a) for a in args))


def _factory_name(em: Any, node: Any) -> str:
    """Factory spelling carried by a ``default_factory`` builtin node."""
    if node is None:
        return ""
    if isinstance(node, dict):
        kind = str(node.get("kind") or "")
        data, args = node.get("data") or {}, node.get("args") or []
        if kind in ("ident", "builtin", "new") and not args and not data:
            return _unquote(node.get("value"))
        return _factory_name(em, data.get("factory") or (args[0] if args else None))
    data, args = _mget(node, "data", None) or {}, _mget(node, "args", None) or []
    if getattr(node, "kind", "") in ("ident", "builtin", "new") and not args and not data:
        return _unquote(_mget(node, "value", ""))
    raw = data.get("factory") or (args[0] if args else None)
    if isinstance(raw, Expr) and raw.kind == "lambda":
        return em.expr(raw)
    return _factory_name(em, raw)


def _factory_literal(factory: str) -> str:
    """TS empty-collection literal for a ``default_factory`` spelling."""
    name = _unquote(factory).lower()
    if name in ("dict", "map", "hashmap", "dictionary", "object"):
        return "{}"
    return "[]"


def _emit_builtin(em: Any, e: Expr) -> str:
    name = str(e.value or "")
    if name == "default_factory" and e.target is None:
        return _factory_literal(_factory_name(em, e))
    if e.target is not None:
        if name == "get" and _is_dict_expr(em, e.target):
            return _emit_dict_get(em, e)
        method = _BUILTIN_METHOD_MAP.get(name, _field_name(name))
        return "%s.%s(%s)" % (em.expr(e.target), method, _call_args(em, e))
    args = list(e.args or [])
    if name == "dict":
        kwargs = (e.data or {}).get("kwargs") or {}
        if not args and not kwargs:
            return "{}"
        pieces = ["%s: %s" % (_string(k), em.expr(v)) for k, v in kwargs.items()]
        if args:
            pieces.insert(0, "...%s" % _safe_target(em.expr(args[0])))
        return "{" + ", ".join(pieces) + "}"
    if name == "min":
        return _emit_minmax(em, e, "Math.min")
    if name == "max":
        return _emit_minmax(em, e, "Math.max")
    if name == "print":
        return "console.log(%s)" % _print_args(em, e)
    if name == "len":
        if args and _is_dict_expr(em, args[0]):
            return "Object.keys(%s).length" % _safe_target(em.expr(args[0]))
        return "(%s).length" % (em.expr(args[0]) if args else "[]")
    if name == "sum":
        return _emit_sum(em, e)
    if name == "sorted":
        return _emit_sorted(em, e)
    if name == "str":
        return "String(%s)" % ", ".join(em.expr(a) for a in args)
    if name in ("repr", "ascii"):
        return em.expr(args[0]) if args else "null"
    return "%s(%s)" % (_name(name), _call_args(em, e))


def _structural_check(target: str, members: List[Any]) -> str:
    """Combine ``in`` / ``typeof`` tests for every required structural member."""
    checks: List[str] = []
    for member in members or []:
        name = _member_name(member)
        if not name:
            continue
        checks.append("%s in %s" % (_string(name), _safe_target(target)))
        if _member_is_method(member):
            checks.append("typeof %s.%s === %s" % (
                "(%s as any)" % _safe_target(target),
                _field_name(name), _string("function")))
    if not checks:
        return ""
    return "(" + " && ".join(checks) + ")"


def _typecheck_members(em: Any, e: Expr) -> List[Any]:
    """Resolve the members required by an ``isinstance`` / ``duck`` test."""
    data = e.data or {}
    if str(e.value or "").strip().lower() == "duck":
        return list(data.get("members") or [])
    ref = data.get("type")
    if isinstance(ref, str):
        protocols = getattr(em, "protocol_members_map", None) or {}
        return list(protocols.get(ref) or [])
    # A VType dict (after JSON round-trip) or a live VType instance.
    return list(_mget(ref, "members", None) or [])


def _emit_typecheck(em: Any, e: Expr) -> str:
    """Emit a structural test without leaking Python ``hasattr``/``isinstance``."""
    op = str(e.value or "").strip().lower()
    data = e.data or {}
    if e.target is None:
        return "false"
    target = em.expr(e.target)

    if op == "hasattr":
        name = str(data.get("name") or "").strip()
        return "%s in %s" % (_string(name), _safe_target(target)) if name else "false"

    check = _structural_check(target, _typecheck_members(em, e))
    if check:
        return check

    # No member information: fall back to a valid, readable object check.
    safe = _safe_target(target)
    if op == "isinstance":
        ref = data.get("type")
        ref_name = (_unquote(ref) if isinstance(ref, str)
                    else _unquote(_mget(ref, "name", "")))
        if ref_name and _name(ref_name) in getattr(em, "class_names", ()):
            return "(%s instanceof %s)" % (safe, _name(ref_name))
        if ref_name:
            return "(%s !== null && typeof %s === %s) /* structural check for %s */" % (
                target, safe, _string("object"), _name(ref_name))
    return "(%s !== null && typeof %s === %s)" % (
        target, safe, _string("object"))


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

    def type_text(self, vtype: Optional[VType]) -> str:
        """Type annotation text, aware of protocols declared in this module."""
        return _type(vtype, getattr(self, "protocol_members_map", None) or {})

    def expr(self, e: Optional[Expr]) -> str:
        if e is None:
            return "null"
        return EXPR_HANDLERS.get(e.kind, _fallback)(self, e)
