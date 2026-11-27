"""Expression handling and shared helpers for the Rust backend.

The implementation is split by node family:

    expr.py  - expressions, names, types, comments and generic IR walking
               (the helpers here are shared by the other modules)
    stmt.py  - statements
    decl.py  - functions and type declarations
    emit.py  - module assembly and the public ``emit`` entry point

Handlers are registered in :data:`EXPR_HANDLERS` by IR kind.  An unknown kind
is routed through :func:`_fallback`, which emits raw source when available and
a comment otherwise, so adding a new IR kind can never crash the backend.
"""
from __future__ import annotations

import math
import re
from dataclasses import fields, is_dataclass
from typing import Any, Callable, Dict, List, Optional

import vibeir

_INDENT = "    "


def _indent(level: int) -> str:
    return _INDENT * max(0, level)


# ---------------------------------------------------------------------------
# Shared backend context
# ---------------------------------------------------------------------------

class Context:
    """Mutable state shared by the expression/statement/declaration emitters."""

    def __init__(self, module: Optional[vibeir.Module] = None) -> None:
        self.module = module
        self.functions: Dict[str, vibeir.Function] = {}
        self.methods: Dict[str, vibeir.Function] = {}
        self.types: Dict[str, vibeir.TypeDecl] = {}
        self.vars: Dict[str, Optional[vibeir.VType]] = {}
        self.fields: Dict[str, Optional[vibeir.VType]] = {}
        self.current_fn: Optional[vibeir.Function] = None
        self.current_type: Optional[vibeir.TypeDecl] = None
        self.expected_vtype: Optional[vibeir.VType] = None
        # Effective return type of the function currently being emitted.  It is
        # either the declared type or the conservative inference made by
        # ``decl.function``; statement emitters use it to coerce return values.
        self.return_vtype: Optional[vibeir.VType] = None
        for fn in (module.functions if module else []) or []:
            self.functions[fn.name] = fn
        for td in (module.types if module else []) or []:
            self.types[td.name] = td
            for method in td.methods or []:
                self.methods.setdefault(method.name, method)


def _context(ctx: Any) -> Optional[Context]:
    return ctx if isinstance(ctx, Context) else None


# ---------------------------------------------------------------------------
# Structural / duck typing (shared by expressions, declarations and assembly)
#
# Rust has traits, not Python structural tests.  The helpers below turn IR
# ``VType(kind="duck")`` values into either a declared protocol's trait name or
# a generated inline trait.  They never emit Python spelling.
# ---------------------------------------------------------------------------

def _as_vtype(value: Any) -> Optional[vibeir.VType]:
    """Accept a VType or its JSON/dumped mapping form."""
    if isinstance(value, vibeir.VType):
        return value
    if isinstance(value, dict):
        return vibeir.VType(
            name=str(value.get("name") or "any"),
            original=str(value.get("original") or ""),
            args=[a for a in (_as_vtype(v) for v in (value.get("args") or [])) if a],
            kind=str(value.get("kind") or "nominal"),
            members=[m for m in (_as_member(v) for v in (value.get("members") or [])) if m],
        )
    return None


def _as_param(value: Any) -> Optional[vibeir.Param]:
    if isinstance(value, vibeir.Param):
        return value
    if isinstance(value, dict):
        return vibeir.Param(
            name=str(value.get("name") or "_"), vtype=_as_vtype(value.get("vtype")),
        )
    return None


def _as_member(value: Any) -> Optional[vibeir.Member]:
    if isinstance(value, vibeir.Member):
        return value
    if isinstance(value, dict):
        return vibeir.Member(
            name=str(value.get("name") or "_"),
            is_method=bool(value.get("is_method", False)),
            params=[p for p in (_as_param(v) for v in (value.get("params") or [])) if p],
            return_type=_as_vtype(value.get("return_type")),
            vtype=_as_vtype(value.get("vtype")),
        )
    return None


def _is_duck(vtype: Optional[vibeir.VType]) -> bool:
    return vtype is not None and (vtype.kind or "nominal").lower() == "duck"


def _is_dynamic(vtype: Optional[vibeir.VType]) -> bool:
    return vtype is not None and (vtype.kind or "nominal").lower() == "dynamic"


def _duck_members(vtype: Optional[vibeir.VType]) -> List[vibeir.Member]:
    return [m for m in (_as_member(v) for v in ((vtype.members or []) if _is_duck(vtype) else [])) if m]


def _protocol_decls(ctx: Any) -> List[vibeir.TypeDecl]:
    c = _context(ctx)
    if c is None:
        return []
    return [
        td for td in (getattr(c, "types", {}) or {}).values()
        if (getattr(td, "kind", "") or "class").lower() == "protocol"
    ]


def _protocol_member_names(td: vibeir.TypeDecl) -> set:
    names = {str(m.name) for m in (td.methods or [])}
    names.update(str(f.name) for f in (td.fields or []))
    return names


def _protocol_has_attributes(td: vibeir.TypeDecl) -> bool:
    """True when a protocol declares data attributes (not just methods)."""
    return bool(td.fields or []) or any(
        getattr(m, "is_method", True) is False for m in (td.methods or [])
    )


def _match_protocol(ctx: Any, vtype: Optional[vibeir.VType]) -> Optional[vibeir.TypeDecl]:
    """Find the declared protocol a duck type refers to (name, then member set)."""
    if not _is_duck(vtype):
        return None
    decls = _protocol_decls(ctx)
    hints = {
        _rust_name(_strip_quotes(spelling))
        for spelling in (vtype.original or "", vtype.name or "")
        if spelling and _strip_quotes(spelling).lower() != "any"
    }
    for td in decls:
        if _rust_name(td.name) in hints:
            return td
    wanted = {str(m.name) for m in _duck_members(vtype)}
    if wanted:
        for td in decls:
            if _protocol_member_names(td) == wanted:
                return td
    return None


def _pascal(name: Any) -> str:
    return "".join(part[:1].upper() + part[1:] for part in _snake(name).split("_") if part)


def _attribute_member_type(ctx: Any, member: vibeir.Member) -> Optional[vibeir.VType]:
    """Resolve an attribute member's type, preferring a declared protocol field.

    Inferred duck members often carry ``dynamic`` for attributes because the
    plain field read gives no type information.  A matching protocol's annotated
    field is more precise and must be used so generated accessor signatures
    agree with the implementing struct.
    """
    vtype = member.vtype
    if vtype is None or _canon(vtype) == "any":
        for declared in _protocol_decls(ctx):
            for field in (declared.fields or []):
                if str(field.name) == str(member.name) and field.vtype is not None:
                    return field.vtype
    return vtype


def _impl_return_vtype(ctx: Any, name: Any) -> Optional[vibeir.VType]:
    """Infer a stub's return type from concrete methods/functions with that name.

    A structural member inferred from ``obj.method()`` often carries no
    ``return_type`` even though every implementation is annotated.  Rust traits
    must state their return type, so consult the signatures present in the
    module before falling back to ``()``.
    """
    c = _context(ctx)
    if c is None:
        return None
    key = str(name or "")
    for td in (getattr(c, "types", {}) or {}).values():
        for method in (td.methods or []):
            if (str(method.name) == key and method.return_type is not None
                    and _canon(method.return_type) != "void"):
                return method.return_type
    for registry in ("functions", "methods"):
        fn = (getattr(c, registry, {}) or {}).get(key)
        if fn is not None and fn.return_type is not None and _canon(fn.return_type) != "void":
            return fn.return_type
    return None


def _inline_member_signature(member: vibeir.Member, ctx: Any = None) -> str:
    """Render one trait method signature; attributes become accessor methods."""
    name = _rust_name(member.name)
    if not member.is_method:
        hint = _rust_type(_attribute_member_type(ctx, member))
        return "fn %s(&self) -> %s;" % (name, hint)
    params: List[str] = []
    for param in (member.params or []):
        hint = _rust_type(param.vtype) if param.vtype is not None else "Box<dyn std::any::Any>"
        params.append("%s: %s" % (_rust_name(param.name), hint))
    ret = member.return_type or _impl_return_vtype(ctx, member.name)
    tail = " -> %s" % _rust_type(ret) if ret is not None and _canon(ret) != "void" else " -> ()"
    receiver = ", ".join(params)
    return "fn %s(&self%s)%s;" % (name, (", " + receiver) if receiver else "", tail)


def _duck_plan(ctx: Any, fn: vibeir.Function) -> dict:
    """Generic bounds and inline traits needed by *fn* (cached, deterministic)."""
    c = _context(ctx)
    if c is None:
        return {"generics": [], "param_types": {}, "traits": []}
    cache = getattr(c, "_duck_plans", None)
    if cache is None:
        cache = {}
        c._duck_plans = cache
    key = id(fn)
    if key in cache:
        return cache[key]

    plans: dict = {"generics": [], "param_types": {}, "traits": []}
    sigs: dict = getattr(c, "_duck_trait_sigs", None)
    if sigs is None:
        sigs = {}
        c._duck_trait_sigs = sigs
    trait_members: dict = getattr(c, "_duck_trait_members", None)
    if trait_members is None:
        trait_members = {}
        c._duck_trait_members = trait_members
    used = {_rust_name(td.name) for td in (getattr(c, "types", {}) or {}).values()}
    names = ("T", "U", "V", "W", "X", "Y", "Z")

    for index, param in enumerate(fn.params or []):
        vtype = param.vtype
        if not _is_duck(vtype):
            continue
        declared = _match_protocol(c, vtype)
        if declared is not None:
            trait = _rust_name(declared.name)
        else:
            label = (vtype.original or vtype.name or "").strip()
            base = _pascal(label) if label and label.lower() != "any" else ""
            if not base:
                base = "".join(sorted(_pascal(m.name) for m in _duck_members(vtype))) or "Duck"
                if not base.endswith("Duck"):
                    base += "Duck"
            trait = base
            suffix = 2
            while trait in used:
                trait = "%s%d" % (base, suffix)
                suffix += 1
            used.add(trait)
            if trait not in sigs:
                sigs[trait] = [_inline_member_signature(m, c) for m in _duck_members(vtype)]
            if trait not in trait_members:
                trait_members[trait] = [
                    vibeir.Member(
                        name=str(m.name), is_method=bool(m.is_method),
                        params=list(m.params or []),
                        return_type=m.return_type or _impl_return_vtype(c, m.name),
                        vtype=m.vtype,
                    )
                    for m in _duck_members(vtype)
                ]
            if trait not in plans["traits"]:
                plans["traits"].append(trait)

        position = len(plans["generics"])
        generic = names[position] if position < len(names) else "T%d" % (position + 1)
        plans["generics"].append("%s: %s" % (generic, trait))
        # Borrow structural parameters: taking them by value would move the
        # caller's object and make repeated use of the same value impossible.
        plans["param_types"][index] = "&" + generic

    cache[key] = plans
    return plans


def _duck_trait_lines(ctx: Any, name: str, owner: str = "") -> List[str]:
    """Emit one generated structural trait at module level."""
    sigs: List[str] = (getattr(ctx, "_duck_trait_sigs", {}) or {}).get(name) or []
    lines: List[str] = []
    if owner:
        lines.append("// structural requirement for %s" % owner)
    lines.append("pub trait %s {" % name)
    lines.extend("    " + sig for sig in sigs)
    if not sigs:
        lines.append("    // no required members")
    lines.append("}")
    return lines


# A trait method signature produced by ``_inline_member_signature``.
_TRAIT_METHOD_RE = re.compile(
    r"^\s*fn\s+([A-Za-z_]\w*)\s*\(\s*&self\s*(?:,\s*(.*?)\s*)?\)"
    r"\s*(?:->\s*(.+?)\s*)?;\s*$",
    re.S,
)


def _duck_trait_impl_lines(ctx: Any, name: str) -> List[str]:
    """Implement a generated structural trait for every matching class.

    Rust traits are nominal, so the trait generated from a Python duck type is
    useless unless a concrete class explicitly implements it.  The signatures
    are copied verbatim from the trait declaration, then each method delegates
    to the inherent method (or field) already emitted for the class.
    """
    c = _context(ctx)
    if c is None:
        return []
    sigs: List[str] = (getattr(c, "_duck_trait_sigs", {}) or {}).get(name) or []
    if not sigs:
        return []
    required: dict = {}
    for sig in sigs:
        match = _TRAIT_METHOD_RE.match(sig)
        if match is None:
            continue
        arg_names = [
            part.split(":", 1)[0].strip()
            for part in _split_generics(match.group(2) or "")
        ]
        required[match.group(1)] = (arg_names, sig)
    if not required:
        return []

    lines: List[str] = []
    for td in (getattr(c, "types", {}) or {}).values():
        if (td.kind or "class").lower() not in ("class", "struct", "record"):
            continue
        own = {
            str(m.name): m for m in (td.methods or [])
            if getattr(m, "is_method", True)
        }
        fields = {str(f.name) for f in (td.fields or [])}
        if not all(member in own or member in fields for member in required):
            continue
        lines.append("")
        lines.append("impl %s for %s {" % (name, _rust_name(td.name)))
        for member_name, (arg_names, sig) in required.items():
            lines.append("    " + sig[:-1] + " {")
            if member_name in fields and member_name not in own:
                lines.append("        self.%s" % _rust_name(member_name))
            else:
                args = ", ".join(["self"] + [_rust_name(p) for p in arg_names])
                lines.append("        %s::%s(%s)" % (
                    _rust_name(td.name), _rust_name(member_name), args,
                ))
            lines.append("    }")
        lines.append("}")
    return lines


def _protocol_label(value: Any) -> str:
    if isinstance(value, str):
        return _strip_quotes(value).rsplit(".", 1)[-1]
    vtype = _as_vtype(value)
    if vtype is not None:
        return _strip_quotes(vtype.original or vtype.name or "").rsplit(".", 1)[-1]
    return ""


def _static_has_member(ctx: Any, target: Optional[vibeir.Expr], name: str) -> bool:
    vtype = _infer_vtype(ctx, target)
    return _is_duck(vtype) and name in {str(m.name) for m in _duck_members(vtype)}


def _static_matches_protocol(ctx: Any, target: Optional[vibeir.Expr], label: str) -> bool:
    vtype = _infer_vtype(ctx, target)
    if not _is_duck(vtype) or not label:
        return False
    hints = {
        _rust_name(_strip_quotes(spelling))
        for spelling in (vtype.original or "", vtype.name or "")
        if spelling and _strip_quotes(spelling).lower() != "any"
    }
    wanted = _rust_name(_strip_quotes(label))
    if wanted in hints:
        return True
    declared = _match_protocol(ctx, vtype)
    return declared is not None and _rust_name(declared.name) == wanted


def _duck_attribute(ctx: Any, target: Optional[vibeir.Expr], name: str) -> bool:
    """True when ``target.name`` is a structural attribute, not a struct field.

    Rust traits cannot expose fields directly; attributes on a duck receiver are
    rendered through an accessor method instead.  Both inferred duck members
    and declared protocol fields count as attributes.
    """
    vtype = _infer_vtype(ctx, target)
    for member in _duck_members(vtype):
        if str(member.name) == name and not member.is_method:
            return True
    declared = _match_protocol(ctx, vtype)
    return declared is not None and any(
        str(field.name) == name for field in (declared.fields or [])
    )


def _field_init(ctx: Any, field: vibeir.Param) -> str:
    """Initializer for a struct field: ``Param.default``/``expr`` when present."""
    default = getattr(field, "default", None)
    if default is None:
        default = getattr(field, "expr", None)
    if default is not None:
        rendered = _field_default(ctx, field)
        if (_canon(field.vtype) == "str" and getattr(default, "kind", "") == "literal"
                and isinstance(getattr(default, "value", None), str)):
            rendered += ".to_string()"
        return rendered
    return _default_init(field.vtype)


# ---------------------------------------------------------------------------
# Comments (shared by every family)
# ---------------------------------------------------------------------------

def _comment_lines(comment: vibeir.Comment) -> List[str]:
    """Render one Comment as one or more marker-bearing lines (no indentation)."""
    text = (comment.text or "").strip()
    style = (comment.style or "line").lower()
    if style == "block":
        if "\n" in text:
            out = ["/*"]
            for part in text.split("\n"):
                out.append(" * " + part.strip())
            out.append(" */")
            return out
        return ["/* " + text + " */"]
    marker = "/// " if style == "doc" else "// "
    if "\n" in text:
        return [marker + part.strip() for part in text.split("\n")]
    return [marker + text]


def _before(comments: Optional[List[vibeir.Comment]], level: int) -> List[str]:
    out: List[str] = []
    for c in comments or []:
        if c.placement == "before":
            out.extend(_indent(level) + line for line in _comment_lines(c))
    return out


def _after(comments: Optional[List[vibeir.Comment]], level: int) -> List[str]:
    out: List[str] = []
    for c in comments or []:
        if c.placement == "after":
            out.extend(_indent(level) + line for line in _comment_lines(c))
    return out


def _inline_suffix(comments: Optional[List[vibeir.Comment]]) -> str:
    chunks: List[str] = []
    for c in comments or []:
        if c.placement != "inline":
            continue
        text = " ".join(p.strip() for p in (c.text or "").splitlines())
        style = (c.style or "line").lower()
        if style == "block":
            chunks.append("/* " + text + " */")
        elif style == "doc":
            chunks.append("/// " + text)
        else:
            chunks.append("// " + text)
    return ("  " + " ".join(chunks)) if chunks else ""


# ---------------------------------------------------------------------------
# Names
# ---------------------------------------------------------------------------

_RUST_KEYWORDS = {
    "as", "async", "await", "break", "const", "continue", "crate", "do",
    "dyn", "else", "enum", "extern", "false", "final", "fn", "for", "if",
    "impl", "in", "let", "loop", "macro", "match", "mod", "move", "mut",
    "override", "priv", "pub", "ref", "return", "safe", "self", "Self",
    "static", "struct", "super", "trait", "true", "try", "type", "typeof",
    "union", "unsafe", "use", "where", "while", "yield", "gen", "raw",
}


def _snake(name: str) -> str:
    s = re.sub(r"[^0-9A-Za-z]+", "_", str(name))
    s = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", s)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    s = re.sub(r"_+", "_", s).strip("_").lower()
    if not s:
        return "_"
    if s[0].isdigit():
        s = "_" + s
    return s


def _rust_name(name: Any) -> str:
    """Keep valid original names; only repair truly invalid / keyword names."""
    n = str(name or "")
    if not n:
        return "_"
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n) and n not in _RUST_KEYWORDS:
        return n
    n = _snake(n)
    if n in _RUST_KEYWORDS or n in ("self", "Self"):
        n += "_"
    return n


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

_RUST_BUILTINS = {
    "void": "()", "unit": "()", "()": "()", "none": "()",
    "bool": "bool", "boolean": "bool",
    "int": "i32", "float": "f64",
    "str": "String", "any": "Box<dyn std::any::Any>",
    "set": "HashSet", "tuple": "",
}

_GENERIC_RE = re.compile(r"^([A-Za-z_]\w*)\[(.+)\]$", re.S)


def _split_generics(text: str) -> List[str]:
    out: List[str] = []
    depth = 0
    part = ""
    for ch in text:
        if ch in "[<(":
            depth += 1
        elif ch in "]>)":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(part.strip())
            part = ""
        else:
            part += ch
    if part.strip():
        out.append(part.strip())
    return [p for p in out if p]


def _strip_quotes(text: Any) -> str:
    """Remove Python's quoted forward-reference spelling from a type name.

    ``List['VType']`` is a perfectly normal annotation in Python source, but
    the quotes are a *source* detail: a target-language generic must always be
    spelled ``Vec<VType>`` / ``std::vector<VType>``.
    """
    value = str(text or "").strip()
    while len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1].strip()
    return value


def _generic_args(vtype: Optional[vibeir.VType]) -> List[vibeir.VType]:
    if vtype is None:
        return []
    if vtype.args:
        return list(vtype.args)
    raw = (vtype.name or vtype.original or "").strip()
    match = _GENERIC_RE.match(raw)
    if not match:
        return []
    parsed = [vibeir.parse_type(_strip_quotes(p)) for p in _split_generics(match.group(2))]
    return [p for p in parsed if p is not None]  # type: ignore[misc]


def _canon(vtype: Optional[vibeir.VType]) -> str:
    if vtype is None:
        return "any"
    raw = _strip_quotes(vtype.name or vtype.original or "any")
    base = (raw.lower().replace("std::", "").replace("system.", "")
            .replace("typing.", ""))
    canonical = vibeir._TYPE_MAP.get(base, raw)
    match = _GENERIC_RE.match(canonical)
    if match:
        head = _strip_quotes(match.group(1))
        lowered = head.lower().replace("typing.", "")
        if lowered == "optional":
            return "option"
        return vibeir._TYPE_MAP.get(lowered, head)
    if canonical.lower() == "optional":
        return "option"
    return canonical


def _rust_type(vtype: Optional[vibeir.VType]) -> str:
    if vtype is None:
        return "Box<dyn std::any::Any>"
    if _is_dynamic(vtype):
        return "Box<dyn std::any::Any> /* dynamic value */"
    if _is_duck(vtype):
        # Outside a generic parameter a structural value is a trait object.
        hint = _strip_quotes(vtype.original or vtype.name or "")
        if hint and hint.lower() != "any":
            return "Box<dyn %s>" % _rust_name(hint)
        return "Box<dyn std::any::Any> /* structural value */"
    name = _canon(vtype)
    args = _generic_args(vtype)
    if name == "option":
        inner = args[0] if args else None
        if inner is not None and _canon(inner) == "void":
            inner = None
        return "Option<%s>" % _rust_type(inner)
    if name == "list":
        return "Vec<%s>" % _rust_type(args[0] if args else None)
    if name == "dict":
        key = args[0] if len(args) > 0 else None
        val = args[1] if len(args) > 1 else None
        return "HashMap<%s, %s>" % (_rust_type(key), _rust_type(val))
    if name == "set":
        return "HashSet<%s>" % _rust_type(args[0] if args else None)
    if name == "tuple":
        if not args:
            return "()"
        return "(%s)" % ", ".join(_rust_type(a) for a in args)
    if name in _RUST_BUILTINS:
        spelling = _RUST_BUILTINS[name]
        return spelling if spelling else "()"
    if args:
        return "%s<%s>" % (name, ", ".join(_rust_type(a) for a in args))
    return name


def _void_type(vtype: Optional[vibeir.VType]) -> bool:
    return vtype is None or _canon(vtype) == "void"


def _default_init(vtype: Optional[vibeir.VType]) -> str:
    """Rust value used to initialise an otherwise unassigned field."""
    name = _canon(vtype)
    if name == "str":
        return "String::new()"
    if name == "int":
        return "0"
    if name == "float":
        return "0.0"
    if name == "bool":
        return "false"
    if name == "list":
        return "Vec::new()"
    if name == "dict":
        return "HashMap::new()"
    if name == "set":
        return "HashSet::new()"
    return "Default::default()"


def _factory_label(ctx: Any, node: vibeir.Expr) -> str:
    """Name of the container requested by ``field(default_factory=...)``.

    The improved frontend carries this as ``builtin("default_factory",
    args=[builtin("list")])``; older ones may leave a plain ``field(...)`` call
    or put the factory in ``data["kwargs"]``.  All spellings are accepted.
    """
    data = node.data or {}
    kwargs = data.get("kwargs") if isinstance(data, dict) else None
    candidates: List[Any] = []
    if isinstance(kwargs, dict):
        for key in ("default_factory", "factory"):
            if kwargs.get(key) is not None:
                candidates.append(kwargs[key])
    candidates.extend(node.args or [])
    for raw in candidates:
        label = ""
        if isinstance(raw, str):
            label = raw
        elif getattr(raw, "kind", "") == "literal" and isinstance(raw.value, str):
            label = str(raw.value)
        elif getattr(raw, "kind", "") in ("ident", "builtin"):
            label = str(raw.value or "")
        elif getattr(raw, "kind", "") == "call" and raw.target is not None:
            label = str(raw.target.value or "")
        label = _strip_quotes(label).strip().lower().rsplit(".", 1)[-1]
        if label:
            return label
    return ""


def _default_factory_expr(ctx: Any, node: vibeir.Expr) -> str:
    """Render a factory-built field default as a native Rust value.

    A Python ``field(default_factory=list)`` is a constructor call, not a value
    literal.  Emitting ``field(...)`` would leave an unresolved identifier in
    every generated struct; the native empty-container constructor is used
    instead, with the annotated field type as the element-type hint.
    """
    label = _factory_label(ctx, node)
    c = _context(ctx)
    hint = getattr(c, "expected_vtype", None) if c else None
    if label in ("list", "vec", "vector", "tuple", "array"):
        if hint is not None and _canon(hint) == "list":
            return _default_init(hint)
        return "Vec::new()"
    if label in ("dict", "map", "hashmap"):
        if hint is not None and _canon(hint) == "dict":
            return _default_init(hint)
        return "HashMap::new()"
    if label in ("set", "frozenset", "hashset"):
        if hint is not None and _canon(hint) == "set":
            return _default_init(hint)
        return "HashSet::new()"
    if label in ("str", "string"):
        return "String::new()"
    if label in ("int", "float", "bool", "bytes", "bytearray"):
        return _default_init(_vtype(label))
    if hint is not None:
        return _default_init(hint)
    return "Vec::new()"


def _field_default(ctx: Any, field: vibeir.Param) -> str:
    """Render a field default with the field's type available as a hint."""
    default = getattr(field, "default", None)
    if default is None:
        default = getattr(field, "expr", None)
    c = _context(ctx)
    saved = getattr(c, "expected_vtype", None) if c else None
    try:
        if c is not None:
            c.expected_vtype = field.vtype
        rendered = expr(ctx, default)
    finally:
        if c is not None:
            c.expected_vtype = saved
    return rendered


def _vtype(name: str, args: Optional[List[vibeir.VType]] = None) -> vibeir.VType:
    return vibeir.VType(name=name, original=name, args=list(args or []))


def _infer_vtype(ctx: Any, node: Optional[vibeir.Expr]) -> Optional[vibeir.VType]:
    """Best-effort type inference for collection and numeric operations."""
    if node is None:
        return None
    c = _context(ctx)
    if node.kind == "literal":
        value = node.value
        if isinstance(value, bool):
            return _vtype("bool")
        if isinstance(value, int):
            return _vtype("int")
        if isinstance(value, float):
            return _vtype("float")
        if isinstance(value, str):
            return _vtype("str")
        return None
    if node.kind == "ident":
        return c.vars.get(node.value) if c else None
    if node.kind == "field":
        if c and node.value in c.fields:
            return c.fields[node.value]
        return _infer_vtype(c, node.target)
    if node.kind == "new":
        if node.vtype is not None:
            return node.vtype
        container = str(node.value or "").lower()
        if container in ("list", "tuple", "set"):
            args = [_infer_vtype(c, a) or _vtype("any") for a in (node.args or [])]
            return _vtype("list", args)
        if container == "dict":
            return _vtype("dict")
        return vibeir.parse_type(container)
    if node.kind == "call":
        target = node.target
        name = target.value if target and target.kind == "ident" else (
            target.value if target and target.kind == "field" else ""
        )
        if c:
            fn = c.functions.get(name) or c.methods.get(name)
            if fn is not None:
                return fn.return_type
        if name and name[:1].isupper():
            return vibeir.parse_type(name)
    if node.kind == "builtin":
        name = str(node.value or "").lower()
        if name in ("default_factory", "field"):
            factory = _factory_label(ctx, node)
            if factory in ("list", "vec", "set", "tuple"):
                return _vtype("list")
            if factory in ("dict", "map"):
                return _vtype("dict")
            if factory in ("str", "string"):
                return _vtype("str")
            expected = getattr(c, "expected_vtype", None) if c else None
            return expected
        if name == "len":
            return _vtype("int")
        if name in ("str", "repr", "ascii"):
            return _vtype("str")
        if name in ("list", "sorted"):
            return _vtype("list")
        if node.target is not None:
            return _infer_vtype(c, node.target)
    if node.kind == "conditional" and isinstance(node.data, dict):
        return _infer_vtype(c, node.data.get("then"))
    return None


# ---------------------------------------------------------------------------
# Conservative return-type inference
#
# Python annotations are optional, so ``Function.return_type`` is frequently
# ``None`` even when the body returns a value.  Rust, however, requires the
# declared return type to agree with the body.  The helpers below infer a type
# from value-returning statements (including nested blocks) and are used only
# when no annotation is present.  They deliberately never guess a value-return
# function to be ``()``.
# ---------------------------------------------------------------------------

_BOOL_RESULT_OPS = frozenset({
    "&&", "||", "and", "or", "==", "!=", "===", "!==", "<", "<=", ">", ">=",
    "is", "is not", "in", "not in",
})


def _member_return_type(ctx: Any, vtype: Optional[vibeir.VType],
                        name: str) -> Optional[vibeir.VType]:
    """Return type of a member on a structural value.

    Frontends often leave the ``Member.return_type`` of an inferred duck member
    empty.  In that case the matching method of the declared protocol supplies
    the type, which is the most specific information available in the IR.
    """
    for member in _duck_members(vtype):
        if str(member.name) == name and member.return_type is not None:
            if _canon(member.return_type) != "void":
                return member.return_type
    declared = _match_protocol(ctx, vtype)
    if declared is not None:
        for method in (declared.methods or []):
            if (str(method.name) == name and method.return_type is not None
                    and _canon(method.return_type) != "void"):
                return method.return_type
    return None


def _infer_expr_vtype(ctx: Any, node: Optional[vibeir.Expr]) -> Optional[vibeir.VType]:
    """Infer the VType of a returned expression, or ``None`` when unknown."""
    if node is None:
        return None
    if node.kind == "typecheck":
        return _vtype("bool")
    if node.kind == "fstring":
        return _vtype("str")
    if node.kind == "binary":
        if str(node.op or "") in _BOOL_RESULT_OPS:
            return _vtype("bool")
        left = _infer_expr_vtype(ctx, node.left)
        if left is not None and _canon(left) not in ("any", "void"):
            return left
        return _infer_expr_vtype(ctx, node.right)
    if node.kind == "unary":
        if str(node.op or "") in ("not", "!"):
            return _vtype("bool")
        return _infer_expr_vtype(ctx, node.right)
    if node.kind == "call" and node.target is not None and node.target.kind == "field":
        owner = _infer_vtype(ctx, node.target.target)
        if _is_duck(owner):
            found = _member_return_type(ctx, owner, str(node.target.value or ""))
            if found is not None:
                return found
    if node.kind == "conditional" and isinstance(node.data, dict):
        return (_infer_expr_vtype(ctx, node.data.get("then"))
                or _infer_expr_vtype(ctx, node.data.get("else")))
    if node.kind == "comprehension":
        return _vtype("list")
    return _infer_vtype(ctx, node)


def _infer_return_vtype(ctx: Any, fn: vibeir.Function) -> Optional[vibeir.VType]:
    """Return the inferred return type of *fn*, or ``None`` for a void function.

    A bare ``return;`` is ignored: value returns win.  Conflicting or unknown
    value types degrade to ``any`` (``Box<dyn std::any::Any>``) so the emitted
    signature can never be ``()`` while the body returns a value.
    """
    c = _context(ctx)
    saved_vars = dict(getattr(c, "vars", {}) or {}) if c else {}
    if c is not None:
        for param in (fn.params or []):
            if str(param.name) not in ("self", "cls"):
                c.vars[str(param.name)] = param.vtype
    try:
        inferred: Optional[vibeir.VType] = None
        for stmt in _iter_stmts(fn.body):
            if c is not None:
                # Track local variables so ``return values`` resolves to the
                # collection built earlier in the function instead of ``any``.
                if stmt.kind == "var":
                    local = stmt.vtype or (
                        _infer_expr_vtype(c, stmt.expr) if stmt.expr is not None else None
                    )
                    c.vars[str(stmt.name)] = local
                    continue
                if stmt.kind == "for":
                    source = _infer_expr_vtype(c, stmt.expr)
                    args = _generic_args(source)
                    c.vars[str(stmt.name)] = args[0] if args else None
                    continue
                if (stmt.kind == "expr" and stmt.expr is not None
                        and stmt.expr.kind == "builtin"
                        and str(stmt.expr.value).lower() in ("append", "add", "push")
                        and stmt.expr.target is not None
                        and stmt.expr.target.kind == "ident"):
                    container = c.vars.get(str(stmt.expr.target.value))
                    if (container is not None and _canon(container) in ("list", "set")
                            and stmt.expr.args):
                        element = _infer_expr_vtype(c, stmt.expr.args[0])
                        if element is not None:
                            old = _generic_args(container)
                            if not old or _canon(old[0]) == "any":
                                c.vars[str(stmt.expr.target.value)] = vibeir.VType(
                                    name=container.name, original=container.original,
                                    args=[element], kind=container.kind,
                                    members=list(container.members or []),
                                )
                    continue
            if stmt.kind != "return" or stmt.expr is None:
                continue
            found = _infer_expr_vtype(c, stmt.expr) or _vtype("any")
            if inferred is None:
                inferred = found
            elif _canon(inferred) != _canon(found):
                inferred = _vtype("any")
        return inferred
    finally:
        if c is not None:
            c.vars = saved_vars


def _typecheck_owner(node: Optional[vibeir.Expr]) -> str:
    target = getattr(node, "target", None)
    if target is not None and getattr(target, "kind", "") == "ident":
        return str(target.value or "")
    return ""


def _promote_dynamic_params(ctx: Any, fn: vibeir.Function) -> None:
    """Refine a dynamic parameter used in structural tests into a duck type.

    A parameter that is only tested with ``hasattr`` / ``isinstance`` is a
    structural parameter in all but name.  Promoting it lets the Rust backend
    express the check as a generic trait bound (and emit ``true`` when the
    bound is statically known) instead of an always-false dynamic check.
    """
    c = _context(ctx)
    if c is None or bool(getattr(fn, "is_entry", False)):
        return
    for param in (fn.params or []):
        if not _is_dynamic(param.vtype):
            continue
        name = str(param.name)
        members: List[str] = []
        protocols: List[str] = []
        for stmt in _iter_stmts(fn.body):
            for root in (stmt.expr, stmt.cond, stmt.target):
                for sub in _iter_exprs(root):
                    if sub.kind != "typecheck" or _typecheck_owner(sub) != name:
                        continue
                    op = str(sub.value or "").lower()
                    data = sub.data or {}
                    if op == "hasattr":
                        member = str(data.get("name") or "")
                        if member:
                            members.append(member)
                    elif op == "duck":
                        for raw in (data.get("members") or []):
                            member_node = _as_member(raw)
                            if member_node is not None:
                                members.append(str(member_node.name))
                    elif op == "isinstance":
                        label = _protocol_label(data.get("type"))
                        if label:
                            protocols.append(label)
        if not members and not protocols:
            continue
        declared = None
        if protocols:
            wanted = _rust_name(protocols[0])
            declared = next(
                (td for td in (c.types or {}).values()
                 if (td.kind or "class").lower() == "protocol"
                 and _rust_name(td.name) == wanted),
                None,
            )
        if declared is None and members:
            # A bare ``hasattr(o, "fly")`` names no protocol, but a declared
            # protocol that requires the same member gives Rust a real trait
            # bound.  Without it the parameter would be an unconstrained
            # ``Box<dyn Any>`` and the check could never be compiled as true.
            declared = next(
                (td for td in (c.types or {}).values()
                 if (td.kind or "class").lower() == "protocol"
                 and _protocol_has_attributes(td)
                 and set(members) <= _protocol_member_names(td)),
                None,
            )
        if declared is None:
            # Without a declared protocol there is no Rust trait to bind; keep
            # the dynamic parameter rather than inventing an unimplementable one.
            continue
        duck_members = [
            vibeir.Member(
                name=str(m.name), is_method=True,
                params=[
                    vibeir.Param(name=str(p.name), vtype=p.vtype)
                    for p in (m.params or [])
                ],
                return_type=m.return_type,
            )
            for m in (declared.methods or [])
            if getattr(m, "is_method", True)
        ]
        duck_members.extend(
            vibeir.Member(name=str(f.name), is_method=False, vtype=f.vtype)
            for f in (declared.fields or [])
        )
        param.vtype = vibeir.VType(
            name="any", original=str(declared.name), args=[],
            kind="duck", members=duck_members,
        )


def _is_str_expr(ctx: Any, node: Optional[vibeir.Expr]) -> bool:
    return _canon(_infer_vtype(ctx, node)) == "str"


def _is_self(node: Optional[vibeir.Expr]) -> bool:
    return node is not None and node.kind == "ident" and str(node.value) in ("self", "cls")


def _field_target_name(node: Optional[vibeir.Expr]) -> str:
    if node is not None and node.kind == "field" and _is_self(node.target):
        return str(node.value)
    return ""


def _iter_stmts(stmts: Optional[List[vibeir.Stmt]]):
    for stmt in stmts or []:
        yield stmt
        yield from _iter_stmts(getattr(stmt, "body", None))
        yield from _iter_stmts(getattr(stmt, "orelse", None))


def _iter_exprs(node: Optional[vibeir.Expr]):
    if not isinstance(node, vibeir.Expr):
        return
    yield node
    for child in (getattr(node, "target", None), getattr(node, "left", None),
                  getattr(node, "right", None), getattr(node, "cond", None)):
        yield from _iter_exprs(child)
    for arg in (node.args or []):
        yield from _iter_exprs(arg)
    if isinstance(node.data, dict):
        for value in node.data.values():
            if isinstance(value, vibeir.Expr):
                yield from _iter_exprs(value)
            elif isinstance(value, (list, tuple)):
                for item in value:
                    if isinstance(item, (list, tuple)) and len(item) == 2:
                        yield from _iter_exprs(item[1])
                    else:
                        yield from _iter_exprs(item)


def _needs_mut_self(fn: vibeir.Function) -> bool:
    """True when the method body writes through its receiver."""
    for stmt in _iter_stmts(fn.body):
        if stmt.kind == "assign" and stmt.target is not None:
            if _field_target_name(stmt.target):
                return True
        for expr_node in _iter_exprs(stmt.expr):
            if (expr_node.kind == "builtin"
                    and expr_node.value in ("append", "extend", "insert", "remove",
                                            "pop", "clear", "sort", "reverse",
                                            "add", "discard", "update", "write")
                    and _field_target_name(expr_node.target)):
                return True
    return False


def _synthesized_fields(td: vibeir.TypeDecl) -> List[vibeir.Param]:
    """Explicit fields plus ``self.x = ...`` assignments in ``__init__``."""
    fields: List[vibeir.Param] = []
    for param in (td.fields or []):
        vtype = param.vtype
        default = getattr(param, "default", None)
        if vtype is None and default is not None:
            vtype = _infer_vtype(None, default)
        fields.append(vibeir.Param(name=param.name, vtype=vtype, default=default))
    known = {p.name for p in fields}
    ctor = next((m for m in td.methods or [] if m.is_constructor), None)

    def infer(node: Optional[vibeir.Expr],
              pmap: Dict[str, Optional[vibeir.VType]]) -> Optional[vibeir.VType]:
        if node is None:
            return None
        if node.kind == "ident":
            return pmap.get(node.value)
        inferred = _infer_vtype(None, node)
        if inferred is not None:
            return inferred
        if node.kind == "call" and node.target is not None:
            return vibeir.parse_type(str(node.target.value or ""))
        return None

    if ctor is not None:
        receiver = ctor.receiver or "self"
        pmap = {
            p.name: p.vtype for p in (ctor.params or [])
            if p.name not in (receiver, "self", "cls")
        }
        for stmt in _iter_stmts(ctor.body):
            if stmt.kind != "assign" or stmt.target is None or stmt.expr is None:
                continue
            name = _field_target_name(stmt.target)
            if not name or name in known:
                continue
            # An annotated ``self.x: Optional['T'] = None`` carries its type on
            # the statement even when the initialiser itself is just ``None``.
            annotation = getattr(stmt, "vtype", None)
            fields.append(vibeir.Param(
                name=name,
                vtype=annotation if annotation is not None else infer(stmt.expr, pmap),
            ))
            known.add(name)

    for method in td.methods or []:
        if getattr(method, "is_method", True) is False:
            continue
        receiver = method.receiver or "self"
        pmap = {
            p.name: p.vtype for p in (method.params or [])
            if p.name not in (receiver, "self", "cls")
        }
        local_vars: Dict[str, Optional[vibeir.VType]] = dict(pmap)
        for stmt in _iter_stmts(method.body):
            if stmt.kind == "var" and stmt.expr is not None:
                local_vars[stmt.name] = stmt.vtype or infer(stmt.expr, local_vars)
            expr_node = stmt.expr
            if (expr_node is None or expr_node.kind != "builtin"
                    or expr_node.value not in ("append", "add", "extend")):
                continue
            name = _field_target_name(expr_node.target)
            field = next((f for f in fields if f.name == name), None)
            if field is None or _canon(field.vtype) != "list":
                continue
            args = _generic_args(field.vtype)
            if args and _canon(args[0]) != "any":
                continue
            element = infer(expr_node.args[0] if expr_node.args else None, local_vars)
            if element is not None:
                field.vtype = _vtype("list", [element])
    return fields


# ---------------------------------------------------------------------------
# Generic IR walking (for auto-import detection)
# ---------------------------------------------------------------------------

def _collect(obj: Any, cls: type, out: List[Any]) -> None:
    if isinstance(obj, list) or isinstance(obj, tuple):
        for item in obj:
            _collect(item, cls, out)
        return
    if isinstance(obj, dict):
        for key, value in obj.items():
            _collect(key, cls, out)
            _collect(value, cls, out)
        return
    if isinstance(obj, cls):
        out.append(obj)
    if is_dataclass(obj) and not isinstance(obj, type):
        for f in fields(obj):
            _collect(getattr(obj, f.name, None), cls, out)


def _has_type(module: vibeir.Module, canonical: str) -> bool:
    found: List[vibeir.VType] = []
    _collect(module, vibeir.VType, found)
    return any(_canon(t) == canonical for t in found)


# ---------------------------------------------------------------------------
# Literals / operators
# ---------------------------------------------------------------------------

def _escape_text(value: Any, interpolation: bool = False) -> str:
    out: List[str] = []
    for ch in str(value):
        code = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif interpolation and ch == "{":
            out.append("{{")
        elif interpolation and ch == "}":
            out.append("}}")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\0":
            out.append("\\0")
        elif code < 32 or code == 127:
            out.append("\\u{%x}" % code)
        else:
            out.append(ch)
    return "".join(out)


def _rust_string(value: str) -> str:
    return '"' + _escape_text(value) + '"'


def _float_lit(value: float) -> str:
    if math.isinf(value):
        return "f64::INFINITY" if value > 0 else "f64::NEG_INFINITY"
    if math.isnan(value):
        return "f64::NAN"
    text = repr(float(value))
    if "." not in text and "e" not in text and "E" not in text:
        text += ".0"
    return text


_BINARY_OPS = {
    "and": "&&", "or": "||",
    "===": "==", "!==": "!=", "is": "==", "is not": "!=",
    "//": "/", "mod": "%",
}
_UNARY_OPS = {"not": "!", "!": "!", "~": "!"}
_PRINT_NAMES = {"print", "println", "printf", "console.log", "Console.WriteLine"}


def _is_print(expr: vibeir.Expr) -> bool:
    target = expr.target
    return (
        expr.kind == "call"
        and target is not None
        and target.kind == "ident"
        and str(target.value) in _PRINT_NAMES
    )


#: Canonical types that have ``Debug`` but no ``Display`` in Rust.
_CONTAINER_CANON = frozenset({"list", "dict", "set", "tuple"})


def _fmt_spec(ctx: Any, node: Optional[vibeir.Expr]) -> str:
    """Return the Rust format trait to use for *node* (``""`` or ``"?"``).

    ``Vec``/``HashMap``/``HashSet``/tuples and dynamic values cannot be
    formatted with ``Display``; they need ``Debug``.  Scalars and values whose
    type is unknown keep the default formatter so existing output (notably
    ``println!("Hello, World!")``) stays byte-for-byte identical.
    """
    if node is None:
        return ""
    vtype = _infer_vtype(ctx, node)
    if vtype is None:
        vtype = _infer_expr_vtype(ctx, node)
    if vtype is None:
        return ""
    kind = (getattr(vtype, "kind", "nominal") or "nominal").lower()
    if kind in ("dynamic", "duck") or _canon(vtype) in _CONTAINER_CANON or _canon(vtype) == "any":
        return "?"
    return ""


# ---------------------------------------------------------------------------
# Expression handlers
# ---------------------------------------------------------------------------

def _literal(_ctx: Any, node: vibeir.Expr) -> str:
    value = node.value
    match value:
        case None:
            return "None"
        case bool():
            return "true" if value else "false"
        case str():
            return _rust_string(value)
        case float():
            return _float_lit(value)
        case int():
            return str(value)
        case _:
            return _rust_string(str(value))


def _ident(_ctx: Any, node: vibeir.Expr) -> str:
    name = str(node.value or "")
    # Python's implicit receiver is a valid Rust method receiver.
    if name in ("self", "cls"):
        return "self"
    return _rust_name(name)


def _binary(ctx: Any, node: vibeir.Expr) -> str:
    left = expr(ctx, node.left)
    right = expr(ctx, node.right)
    if node.op == "**":
        return "(%s).pow(%s)" % (left, right)
    if node.op == "+":
        # Python's ``str + str`` concatenates; Rust's ``String + &str`` does
        # not accept two owned Strings (or a literal on the left).  format!
        # works for every combination and always yields an owned String.
        left_type = _infer_vtype(ctx, node.left) or _infer_expr_vtype(ctx, node.left)
        right_type = _infer_vtype(ctx, node.right) or _infer_expr_vtype(ctx, node.right)
        if _canon(left_type) == "str" or _canon(right_type) == "str":
            return 'format!("{}{}", %s, %s)' % (left, right)
    op = _BINARY_OPS.get(node.op, node.op)
    return "(%s %s %s)" % (left, op, right)


def _unary(ctx: Any, node: vibeir.Expr) -> str:
    op = _UNARY_OPS.get(node.op, node.op)
    inner = expr(ctx, node.right)
    if op == "!":
        inferred = _infer_vtype(ctx, node.right)
        if _canon(inferred) in ("list", "dict", "set", "tuple", "str"):
            return "%s.is_empty()" % inner
    return "%s%s" % (op, inner)


def _format_parts(ctx: Any, node: vibeir.Expr) -> tuple:
    """Return (format string, rendered argument expressions) for an f-string."""
    data = node.data or {}
    parts = data.get("parts") or []
    specs = data.get("format_specs") or {}
    chunks: List[str] = ['"']
    args: List[str] = []
    for index, part in enumerate(parts):
        kind, payload = part if isinstance(part, (tuple, list)) and len(part) == 2 else ("text", str(part))
        if kind == "text":
            chunks.append(_escape_text(payload, interpolation=True))
            continue
        debug = _fmt_spec(ctx, payload) == "?"
        spec = specs.get(index)
        if spec is None:
            spec = specs.get(str(index))
        if debug:
            placeholder = "{:?}"
        elif spec:
            spec_text = str(spec)
            if spec_text.endswith("f"):
                spec_text = spec_text[:-1]
            placeholder = "{:%s}" % _escape_text(spec_text, interpolation=True)
        else:
            placeholder = "{}"
        chunks.append(placeholder)
        args.append(expr(ctx, payload))
    chunks.append('"')
    return "".join(chunks), args


def _fstring(ctx: Any, node: vibeir.Expr) -> str:
    fmt, args = _format_parts(ctx, node)
    if not args:
        return fmt
    return "format!(%s, %s)" % (fmt, ", ".join(args))


def _print(ctx: Any, node: vibeir.Expr) -> str:
    args = node.args or []
    if not args:
        return "println!()"
    if len(args) == 1:
        first = args[0]
        if first.kind == "literal" and isinstance(first.value, str):
            text = first.value.replace("{", "{{").replace("}", "}}")
            return "println!(%s)" % _rust_string(text)
        if first.kind == "fstring":
            fmt, values = _format_parts(ctx, first)
            if values:
                return "println!(%s, %s)" % (fmt, ", ".join(values))
            return "println!(%s)" % fmt
    specs = ["{}" if _fmt_spec(ctx, a) != "?" else "{:?}" for a in args]
    placeholders = _rust_string(" ".join(specs))
    rendered = ", ".join(expr(ctx, a) for a in args)
    return "println!(%s, %s)" % (placeholders, rendered)


def _legacy_kwarg(node: Optional[vibeir.Expr]) -> Optional[tuple]:
    if node is None:
        return None
    if node.kind == "raw":
        match = re.match(r"^\s*([A-Za-z_]\w*)\s*=\s*(.+)$", node.raw or "", re.S)
        if match:
            return match.group(1), vibeir.Expr("raw", raw=match.group(2).strip())
    if (node.kind == "binary" and node.op == "=" and node.left is not None
            and node.left.kind == "ident" and node.right is not None):
        return str(node.left.value), node.right
    return None


def _split_args(node: vibeir.Expr) -> tuple:
    positional: List[vibeir.Expr] = []
    kwargs: Dict[str, vibeir.Expr] = {}
    for arg in (node.args or []):
        legacy = _legacy_kwarg(arg)
        if legacy is not None:
            kwargs[legacy[0]] = legacy[1]
        else:
            positional.append(arg)
    for name, value in ((node.data or {}).get("kwargs") or {}).items():
        kwargs[str(name)] = value
    stars = list((node.data or {}).get("star_kwargs") or [])
    return positional, kwargs, stars


def _resolve_function(ctx: Any, node: vibeir.Expr) -> Optional[vibeir.Function]:
    c = _context(ctx)
    if c is None or node.target is None:
        return None
    name = ""
    if node.target.kind in ("ident", "field"):
        name = str(node.target.value or "")
    return c.functions.get(name) or c.methods.get(name)


def _resolve_constructor(ctx: Any, name: str) -> Optional[vibeir.Function]:
    c = _context(ctx)
    td = c.types.get(name) if c else None
    if td is None:
        return None
    return next((m for m in td.methods or [] if m.is_constructor), None)


def _adapt_arg(ctx: Any, arg: vibeir.Expr, param: vibeir.Param,
               param_index: int, generic_types: dict) -> str:
    """Render one call argument so it matches the callee's Rust parameter."""
    rendered = expr(ctx, arg)
    spelling = generic_types.get(param_index)
    if spelling and spelling.startswith("&") and not rendered.startswith("&"):
        rendered = "&" + rendered
    elif (param_index not in generic_types and _is_dynamic(param.vtype)
            and _canon(_infer_vtype(ctx, arg)) != "any"
            and not rendered.startswith("Box::new(")):
        rendered = "Box::new(%s)" % rendered
    # Rust string literals are ``&str`` while the canonical `str` type is an
    # owned ``String``; Python's ``"..."`` argument needs an explicit conversion.
    if (_canon(param.vtype) == "str" and rendered.startswith('"')
            and arg.kind == "literal" and isinstance(arg.value, str)):
        rendered += ".to_string()"
    return rendered


def _render_args(ctx: Any, node: vibeir.Expr,
                 params: Optional[List[vibeir.Param]] = None,
                 receiver: str = "",
                 fn: Optional[vibeir.Function] = None) -> str:
    """Rust has no named/default arguments: map both onto the callee signature."""
    positional, kwargs, stars = _split_args(node)
    sig_params = [
        (index, p) for index, p in enumerate(params or [])
        if str(p.name) not in (receiver, "self", "cls")
    ]
    generic_types: dict = {}
    if fn is not None:
        generic_types = (_duck_plan(ctx, fn) or {}).get("param_types") or {}

    # The function registry supplies the parameter list; build the Rust
    # argument vector in declaration order, filling omissions from defaults.
    by_position: dict = {}
    for index, arg in enumerate(positional):
        if index < len(sig_params):
            param_index, param = sig_params[index]
            by_position[index] = _adapt_arg(ctx, arg, param, param_index, generic_types)
        else:
            by_position[index] = expr(ctx, arg)

    for name, value in kwargs.items():
        match = next(
            (position for position, (_index, param) in enumerate(sig_params)
             if str(param.name) == str(name)),
            None,
        )
        if match is None:
            by_position[len(by_position)] = "/* %s */ %s" % (
                _rust_name(name), expr(ctx, value),
            )
            continue
        param_index, param = sig_params[match]
        rendered = _adapt_arg(ctx, value, param, param_index, generic_types)
        by_position[match] = "/* %s */ %s" % (_rust_name(name), rendered)

    for position, (param_index, param) in enumerate(sig_params):
        if position in by_position:
            continue
        default = getattr(param, "default", None)
        if default is not None:
            by_position[position] = _adapt_arg(
                ctx, default, param, param_index, generic_types,
            )

    parts = [by_position[position] for position in sorted(by_position)]
    for star in stars:
        parts.append("/* **kwargs %s */" % expr(ctx, star))
    return ", ".join(parts)


def _call(ctx: Any, node: vibeir.Expr) -> str:
    if _is_print(node):
        return _print(ctx, node)
    # Defensive: older frontends leave ``dataclasses.field(...)`` as a plain
    # call.  It is a field *declaration* helper, never a Rust function call.
    target_name = ""
    if node.target is not None and node.target.kind in ("ident", "field"):
        target_name = str(node.target.value or "").rsplit(".", 1)[-1]
    if target_name == "field":
        factory = vibeir.Expr(
            "builtin", value="default_factory",
            args=list(node.args or []), data=dict(node.data or {}),
        )
        if _factory_label(ctx, factory) in (
                "list", "vec", "vector", "dict", "map", "hashmap", "set",
                "frozenset", "hashset", "tuple", "array", "str", "string",
                "int", "float", "bool"):
            return _default_factory_expr(ctx, factory)
    c = _context(ctx)
    if (c is not None and node.target is not None and node.target.kind == "ident"
            and str(node.target.value) in c.types):
        name = str(node.target.value)
        ctor = _resolve_constructor(ctx, name)
        if ctor is None:
            # A class without an explicit __init__ still needs a usable
            # constructor in Rust: emit a struct literal with default fields.
            fields = _synthesized_fields(c.types[name])
            init = ", ".join(
                "%s: %s" % (_rust_name(str(field.name)), _field_init(ctx, field))
                for field in fields
            )
            return "%s { %s }" % (_rust_name(name), init)
        params = ctor.params if ctor else None
        receiver = ctor.receiver if ctor else ""
        return "%s::new(%s)" % (
            _rust_name(name), _render_args(ctx, node, params, receiver, ctor),
        )
    target = expr(ctx, node.target) if node.target is not None else ""
    fn = _resolve_function(ctx, node)
    params = fn.params if fn else None
    receiver = fn.receiver if fn else ""
    return "%s(%s)" % (target, _render_args(ctx, node, params, receiver, fn))


def _field(ctx: Any, node: vibeir.Expr) -> str:
    target = expr(ctx, node.target)
    name = _rust_name(node.value)
    if _duck_attribute(ctx, node.target, str(node.value)):
        # Traits cannot declare data fields; attributes are exposed as accessor
        # methods on the structural trait and on its implementations.
        return "%s.%s()" % (target, name)
    return "%s.%s" % (target, name)


def _index(ctx: Any, node: vibeir.Expr) -> str:
    idx = ", ".join(expr(ctx, a) for a in (node.args or []))
    return "%s[%s]" % (expr(ctx, node.target), idx)


def _new(ctx: Any, node: vibeir.Expr) -> str:
    c = _context(ctx)
    container = str(node.value or "").lower()
    hint = getattr(c, "expected_vtype", None) if c else None
    args = node.args or []
    if container in ("list", "tuple", "set", "dict"):
        if not args:
            if container == "list":
                return "Vec::new()"
            if container == "dict":
                return "HashMap::new()"
            if container == "set":
                return "HashSet::new()"
            return "()"
        rendered = [expr(ctx, a) for a in args]
        if container == "list":
            return "vec![%s]" % ", ".join(rendered)
        if container == "tuple":
            return "(%s%s)" % (", ".join(rendered), "," if len(rendered) == 1 else "")
        if container == "set":
            return "vec![%s].into_iter().collect()" % ", ".join(rendered)
        entries = []
        for arg in args:
            if arg.kind == "binary" and arg.op == ":":
                entries.append("(%s, %s)" % (expr(ctx, arg.left), expr(ctx, arg.right)))
            else:
                entries.append(expr(ctx, arg))
        return "HashMap::from([%s])" % ", ".join(entries)
    rendered = [expr(ctx, a) for a in args]
    if hint is not None and _canon(hint) == container:
        # A type-hinted constructor still uses the canonical Rust spelling.
        pass
    return "%s(%s)" % (_rust_name(node.value or ""), ", ".join(rendered))


def _cast(ctx: Any, node: vibeir.Expr) -> str:
    return "(%s) as %s" % (expr(ctx, node.right), _rust_type(node.vtype))


def _conditional(ctx: Any, node: vibeir.Expr) -> str:
    data = node.data or {}
    cond = expr(ctx, node.cond) if node.cond is not None else "false"
    then = expr(ctx, data.get("then")) if data.get("then") is not None else "()"
    orelse = expr(ctx, data.get("else")) if data.get("else") is not None else "()"
    return "if %s { %s } else { %s }" % (cond, then, orelse)


def _comprehension(ctx: Any, node: vibeir.Expr) -> str:
    data = node.data or {}
    var = _rust_name(data.get("var") or "item")
    # ``iter()`` yields references; ``filter`` then hands the closure a
    # *double* reference, which Rust cannot use in arithmetic.  Cloning the
    # items up front gives closures owned values and lets a collected Vec hold
    # owned elements (as required by ``return [t for t in self.tasks ...]``).
    parts = [expr(ctx, data.get("iter")), ".iter().cloned()"]
    filter_expr = data.get("filter")
    if filter_expr is not None:
        parts.append(".filter(|%s| %s)" % (var, expr(ctx, filter_expr)))
    parts.append(".map(|%s| %s)" % (var, expr(ctx, data.get("elt"))))
    if not data.get("generator"):
        parts.append(".collect::<Vec<_>>()")
    return "".join(parts)


def _lambda(ctx: Any, node: vibeir.Expr) -> str:
    data = node.data or {}
    params = [str(p).lstrip("*") for p in (data.get("params") or [])]
    head = "|%s|" % ", ".join(_rust_name(p) for p in params)
    return "%s %s" % (head, expr(ctx, data.get("body")))


def _builtin_kw_tail(ctx: Any, node: vibeir.Expr) -> List[str]:
    data = node.data or {}
    chunks = [
        "/* %s */ %s" % (_rust_name(name), expr(ctx, value))
        for name, value in (data.get("kwargs") or {}).items()
    ]
    chunks.extend(
        "/* **kwargs %s */" % expr(ctx, star)
        for star in (data.get("star_kwargs") or [])
    )
    return chunks


def _builtin(ctx: Any, node: vibeir.Expr) -> str:
    name = str(node.value or "").lower()
    target = node.target
    args = node.args or []
    kwargs = (node.data or {}).get("kwargs") or {}
    recv = expr(ctx, target) if target is not None else None
    vals = [expr(ctx, a) for a in args]
    if name in ("default_factory", "field"):
        return _default_factory_expr(ctx, node)
    if name == "print":
        merged = vibeir.Expr("call", target=vibeir.ident("print"),
                             args=list(args), data=dict(node.data or {}))
        return _print(ctx, merged)

    def at(index: int, keyword: str = "") -> str:
        if keyword and keyword in kwargs:
            return expr(ctx, kwargs[keyword])
        return vals[index] if index < len(vals) else "()"

    if name == "len":
        return "%s.len()" % at(0)
    if name == "sum":
        if args and args[0].kind == "comprehension":
            return "%s.sum::<i32>()" % expr(ctx, args[0])
        return "%s.iter().sum::<i32>()" % at(0)
    if name == "sorted":
        source = at(0)
        key = kwargs.get("key")
        key_text = expr(ctx, key) if key is not None else (at(1) if len(vals) > 1 else None)
        if key_text and key_text.startswith("|"):
            method, arg = "sort_by_key", key_text
        else:
            method, arg = "sort_by", "|x, y| x.cmp(y)"
        reverse = kwargs.get("reverse")
        descending = reverse is not None and bool(getattr(reverse, "value", True))
        suffix = ".reverse()" if descending else ""
        return "{ let mut sorted_items = %s.clone(); sorted_items.%s(%s)%s; sorted_items }" % (
            source, method, arg, suffix,
        )
    if name == "str":
        return "(%s).to_string()" % at(0)
    if name == "int":
        if args and args[0].kind == "literal" and isinstance(args[0].value, str):
            return "(%s).parse::<i32>().unwrap_or(0)" % at(0)
        return "(%s) as i32" % at(0)
    if name == "float":
        if args and args[0].kind == "literal" and isinstance(args[0].value, str):
            return "(%s).parse::<f64>().unwrap_or(0.0)" % at(0)
        return "(%s) as f64" % at(0)
    if name == "bool":
        return "(%s) != 0" % at(0)
    if name == "abs":
        return "(%s).abs()" % at(0)
    if name == "round":
        return "(%s).round()" % at(0)
    if name == "pow":
        return "(%s).pow(%s)" % (at(0), at(1))
    if name in ("min", "max"):
        if len(vals) >= 2:
            return "(%s).%s(%s)" % (at(0), name, at(1))
        return "%s.iter().%s()" % (at(0), name)
    if name == "range":
        return "0..%s" % at(0)
    if name == "reversed":
        return "%s.iter().rev()" % at(0)
    if name in ("repr", "ascii"):
        return "format!(\"{:?}\", %s)" % at(0)
    if name in ("map", "filter", "any", "all"):
        method = {"map": "map", "filter": "filter", "any": "any", "all": "all"}[name]
        inner = at(1)
        if not inner.startswith("|"):
            inner = "|x| %s" % inner
        return "%s.iter().%s(%s)" % (at(0), method, inner)

    if recv is not None:
        mapping = {
            "extend": "extend", "insert": "insert", "remove": "remove",
            "pop": "pop", "clear": "clear", "sort": "sort",
            "reverse": "reverse", "add": "insert", "discard": "remove",
            "update": "extend", "strip": "trim", "lstrip": "trim_start",
            "rstrip": "trim_end", "lower": "to_lowercase",
            "upper": "to_uppercase", "capitalize": "to_lowercase",
            "title": "to_lowercase", "replace": "replace",
            "split": "split", "startswith": "starts_with",
            "endswith": "ends_with", "find": "find", "rfind": "rfind",
            "read": "read_to_string", "close": "close",
        }
        if name == "append":
            # Python keeps the caller's object after ``list.append(obj)``;
            # Rust's Vec::push moves it.  Clone named, owned values so a later
            # ``return obj`` (as in examples/task_manager.py) still works.
            values = []
            for arg_node, rendered in zip(args, vals):
                vtype = _infer_vtype(ctx, arg_node) or _infer_expr_vtype(ctx, arg_node)
                if (arg_node.kind == "ident" and vtype is not None
                        and _canon(vtype) not in ("int", "float", "bool", "any")
                        and not rendered.endswith(".clone()")):
                    rendered = "%s.clone()" % rendered
                values.append(rendered)
            return "%s.push(%s)" % (recv, ", ".join(values))
        if name == "join":
            return "%s.join(%s)" % (recv, at(0))
        if name == "format":
            return "format!(%s%s)" % (
                recv, (", " + ", ".join(vals)) if vals else "",
            )
        if name == "write":
            return "write!(%s%s)" % (
                recv, (", " + ", ".join(vals)) if vals else "",
            )
        if name == "get":
            return "%s.get(%s)" % (recv, at(0))
        if name == "items":
            return "%s.iter()" % recv
        if name == "keys":
            return "%s.keys()" % recv
        if name == "values":
            return "%s.values()" % recv
        if name == "count":
            return "%s.iter().count()" % recv
        if name == "copy":
            return "%s.clone()" % recv
        if name == "index":
            return "%s.iter().position(%s)" % (recv, at(0))
        if name in mapping:
            return "%s.%s(%s)" % (recv, mapping[name], ", ".join(vals + _builtin_kw_tail(ctx, node)))
        return "%s.%s(%s)" % (
            recv, _rust_name(name), ", ".join(vals + _builtin_kw_tail(ctx, node)),
        )
    return "%s(%s)" % (_rust_name(name), ", ".join(vals + _builtin_kw_tail(ctx, node)))


def _raw(_ctx: Any, node: vibeir.Expr) -> str:
    return node.raw or ""


def _typecheck(ctx: Any, node: vibeir.Expr) -> str:
    """Structural tests: Rust traits are static, so report a deterministic result.

    There is no runtime trait-membership test for a generic value; the boolean
    below reflects what the compiler already knows from the trait bound.  The
    comment records the required member/protocol names, never Python syntax.
    """
    op = (node.value or "").lower()
    data = node.data or {}
    limit = "Rust trait membership is static"
    if op == "hasattr":
        name = str(data.get("name") or "")
        if name and _static_has_member(ctx, node.target, name):
            return "true /* duck check: %s (static bound); %s */" % (name, limit)
        return "false /* duck check unavailable: %s; %s */" % (name or "?", limit)
    if op == "duck":
        names = [
            str(member.name) for member in
            (m for m in (_as_member(v) for v in (data.get("members") or [])) if m)
        ]
        if names and all(_static_has_member(ctx, node.target, name) for name in names):
            return "true /* duck check: %s (static bound); %s */" % (", ".join(names), limit)
        return "false /* duck check unavailable: %s; %s */" % (
            ", ".join(names) or "no members", limit,
        )
    if op == "isinstance":
        protocol = _protocol_label(data.get("type"))
        if protocol and _static_matches_protocol(ctx, node.target, protocol):
            return "true /* protocol check: %s (static bound); %s */" % (protocol, limit)
        return "false /* protocol check unavailable: %s; %s */" % (
            protocol or "unknown protocol", limit,
        )
    return "false /* structural check unavailable: %s; %s */" % (op or "?", limit)


def _legacy(_ctx: Any, node: vibeir.Expr) -> str:
    """Historical spelling for higher-level kinds without a dedicated rendering."""
    return node.raw or str(node.value or "")


def _fallback(_ctx: Any, node: vibeir.Expr) -> str:
    """Last resort for an unrecognised expression kind."""
    raw = getattr(node, "raw", "") or ""
    if raw:
        return raw
    return "/* unsupported expression: %s */" % (getattr(node, "kind", "?") or "?")


#: Dispatch table keyed by ``Expr.kind``; add a handler here to support a new kind.
EXPR_HANDLERS: Dict[str, Callable[[Any, vibeir.Expr], str]] = {
    "literal": _literal,
    "ident": _ident,
    "binary": _binary,
    "unary": _unary,
    "call": _call,
    "field": _field,
    "index": _index,
    "new": _new,
    "cast": _cast,
    "raw": _raw,
    "fstring": _fstring,
    "conditional": _conditional,
    "comprehension": _comprehension,
    "lambda": _lambda,
    "builtin": _builtin,
    "typecheck": _typecheck,
}


def expr(ctx: Any, node: Optional[vibeir.Expr]) -> str:
    """Emit one expression, dispatching through :data:`EXPR_HANDLERS`."""
    if node is None:
        return "()"
    handler = EXPR_HANDLERS.get(getattr(node, "kind", "") or "", _fallback)
    return handler(ctx, node)
