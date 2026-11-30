"""VibeIR core model for TypeSharp Rusty++ snakio.

A high-level, source-faithful intermediate representation. No SSA, no lowering,
no aggressive optimization: comments, identifiers and structure survive.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields, is_dataclass, MISSING
import json
from typing import Any, Dict, List, Optional

LANGUAGES = ("python", "rust", "csharp", "cpp", "typescript")


@dataclass
class VType:
    """Canonical type plus its original source spelling.

    ``kind`` selects how a backend should interpret the type:
      * ``"nominal"`` -- a named type in the target language (the default);
      * ``"duck"``    -- a structural type: any value with the listed ``members``
                         is accepted (a Protocol/interface/concept);
      * ``"dynamic"`` -- unconstrained, statically unknown value.

    The first three constructor arguments keep their original meaning, so
    existing code building ``VType(name, original, args)`` stays valid.
    """
    name: str                       # canonical: void/bool/int/float/str/list/dict/any/<Custom>
    original: str = ""              # e.g. "int", "String", "&str", "List<int>"
    args: List["VType"] = field(default_factory=list)  # generic arguments
    kind: str = "nominal"           # "nominal" | "duck" | "dynamic"
    members: List["Member"] = field(default_factory=list)  # required structural members


@dataclass
class Member:
    """One required member of a duck/structural (``VType.kind == "duck"``) type.

    Methods carry ``is_method=True`` plus ``params`` and ``return_type``;
    attributes carry a plain ``vtype``.  ``Param`` is defined later in source
    order, but deferred annotations keep the forward references
    valid, and ``dataclasses.asdict`` handles the cycle-free graph.
    """
    name: str
    is_method: bool = False
    params: List["Param"] = field(default_factory=list)
    return_type: Optional[VType] = None
    vtype: Optional[VType] = None   # attribute members only


@dataclass
class Comment:
    """A first-class comment node. text is the raw comment body (no // or #)."""
    text: str
    style: str = "line"             # "line" | "block" | "doc"
    placement: str = "before"       # "before" | "inline" | "after"


@dataclass
class Expr:
    """Expression node.

    kinds:
      literal       -> value holds a python value (str/int/float/bool/None)
      ident         -> value holds the identifier name
      binary        -> left, op, right
      unary         -> op, right
      call          -> target (Expr), args (List[Expr]); keyword args in data
      field         -> target (Expr), value (field name)
      index         -> target (Expr), args (one index Expr)
      new           -> value (type name), args (constructor args)
      cast          -> vtype (cast target), right (expression)
      raw           -> raw source snippet (last-resort fallback)
      fstring       -> data["parts"]: list of ("text", str) | ("expr", Expr)
      conditional   -> cond, data["then"] (Expr), data["else"] (Expr)
      comprehension -> data["elt"], "var", "iter", "filter", "generator"
      lambda        -> data["params"] (list[str]), data["body"] (Expr)
      builtin       -> value (name), args / target, optional data["kwargs"]
      typecheck     -> value ("hasattr"|"isinstance"|"duck"), target, data (see SPEC)

    ``data`` is a language-neutral payload for the higher-level kinds above.
    See SPEC.md for the exact, normative schema of every key.  Existing kinds
    ignore ``data`` unless noted, so old frontends/backends keep working.
    """
    kind: str
    value: Any = None
    op: str = ""
    left: Optional["Expr"] = None
    right: Optional["Expr"] = None
    args: List["Expr"] = field(default_factory=list)
    target: Optional["Expr"] = None
    vtype: Optional[VType] = None
    raw: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    cond: Optional["Expr"] = None       # condition of a "conditional" expression


@dataclass
class Stmt:
    """Statement node.

    kinds:
      var      -> name, vtype, expr, mutable
      assign   -> target, expr
      expr     -> expr
      return   -> expr (may be None)
      if       -> cond, body, orelse
      for      -> name (loop var), expr (iterable), body
      while    -> cond, body
      break    -> (nothing)
      continue -> (nothing)
      comment  -> comments[0] carries the comment
      block    -> body
      raw      -> raw source line
      try      -> body, handlers, orelse, finalbody (see SPEC.md)
      raise    -> expr (may be None for a bare re-raise)
      assert   -> cond, expr (optional message)

    ``handlers`` is a plain list of dicts with exactly the keys ``type``
    (``Expr`` or ``None`` for a bare ``except``), ``name`` (``str`` or ``None``)
    and ``body`` (``List[Stmt]``).  The two fields added for exception handling
    are appended at the end so ``Stmt(kind, ...)`` construction stays backward
    compatible.  See SPEC.md for the normative schema.
    """
    kind: str
    name: str = ""
    vtype: Optional[VType] = None
    expr: Optional[Expr] = None
    target: Optional[Expr] = None
    cond: Optional[Expr] = None
    body: List["Stmt"] = field(default_factory=list)
    orelse: List["Stmt"] = field(default_factory=list)
    comments: List[Comment] = field(default_factory=list)
    raw: str = ""
    mutable: bool = True
    handlers: List[dict] = field(default_factory=list)
    finalbody: List["Stmt"] = field(default_factory=list)


@dataclass
class Param:
    """One named value: a function parameter, a field, or a module constant.

    ``default`` is the function/field default-value expression.  ``expr`` is
    the initializer of a module constant (see ``Module.constants``); it stays
    ``None`` for ordinary parameters and fields.  Adding the field at the end
    keeps ``Param(name, vtype, default)`` construction backward compatible.
    """
    name: str
    vtype: Optional[VType] = None
    default: Optional["Expr"] = None   # default-value expression, if any
    expr: Optional["Expr"] = None      # initializer (Module.constants entries)


@dataclass
class Function:
    name: str
    params: List[Param] = field(default_factory=list)
    return_type: Optional[VType] = None
    body: List[Stmt] = field(default_factory=list)
    comments: List[Comment] = field(default_factory=list)
    visibility: str = ""            # "public" | "private" | "" etc.
    is_async: bool = False
    is_top_level: bool = False      # synthetic container for source-level statements
    receiver: str = ""              # implicit receiver name ("self"/"cls") for methods
    is_constructor: bool = False    # Python __init__
    is_stringify: bool = False      # Python __str__
    is_entry: bool = False          # real main() called from the __main__ guard
    decorators: List[str] = field(default_factory=list)  # e.g. ["staticmethod"]


@dataclass
class TypeDecl:
    name: str
    kind: str = "class"             # "class" | "struct" | "enum" | "interface" | "record" | "protocol"
    fields: List[Param] = field(default_factory=list)
    methods: List[Function] = field(default_factory=list)
    comments: List[Comment] = field(default_factory=list)
    decorators: List[str] = field(default_factory=list)  # e.g. ["dataclass(frozen=True)"]


@dataclass
class Import:
    path: str
    alias: str = ""


@dataclass
class Module:
    source_lang: str = ""
    imports: List[Import] = field(default_factory=list)
    types: List[TypeDecl] = field(default_factory=list)
    functions: List[Function] = field(default_factory=list)
    comments: List[Comment] = field(default_factory=list)
    # Module-level literal bindings: Param(name, vtype, expr=<initializer>),
    # with default=None.  See SPEC.md ("Module constants").
    constants: List[Param] = field(default_factory=list)
    # Optional module name (e.g. the source file stem).  Backends may use it as
    # a namespace/module identifier when translating many modules in bulk.
    # Added at the end so existing positional construction stays valid.
    name: str = ""


# ---------------------------------------------------------------------------
# Convenience constructors (used by frontends)
# ---------------------------------------------------------------------------

def ident(name: str) -> Expr:
    return Expr("ident", value=name)


def literal(value: Any) -> Expr:
    return Expr("literal", value=value)


def call(target: Expr, args: Optional[List[Expr]] = None) -> Expr:
    return Expr("call", target=target, args=list(args or []))


def binary(left: Expr, op: str, right: Expr) -> Expr:
    return Expr("binary", op=op, left=left, right=right)


def fstring(parts: List[tuple]) -> Expr:
    """parts: [("text", str) | ("expr", Expr), ...]."""
    return Expr("fstring", data={"parts": list(parts)})


def conditional(cond: Expr, then: Expr, orelse: Expr) -> Expr:
    """Ternary/conditional expression: cond ? then : orelse."""
    return Expr("conditional", cond=cond, data={"then": then, "else": orelse})


def comprehension(elt: Expr, var: str, iter_expr: Expr,
                  filter_expr: Optional[Expr] = None,
                  generator: bool = False, **extra: Any) -> Expr:
    """List comprehension / generator expression (see SPEC.md)."""
    data: Dict[str, Any] = {
        "elt": elt, "var": var, "iter": iter_expr,
        "filter": filter_expr, "generator": bool(generator),
    }
    data.update(extra)
    return Expr("comprehension", data=data)


def lambda_expr(params: List[str], body: Expr) -> Expr:
    return Expr("lambda", data={"params": list(params), "body": body})


def builtin(name: str, args: Optional[List[Expr]] = None,
            target: Optional[Expr] = None,
            kwargs: Optional[Dict[str, Expr]] = None,
            **extra: Any) -> Expr:
    """A language-neutral builtin/container/string operation (see SPEC.md)."""
    data: Dict[str, Any] = dict(extra)
    if kwargs:
        data["kwargs"] = dict(kwargs)
    return Expr("builtin", value=name, args=list(args or []), target=target, data=data)


def duck_type(name: str, members: List[Member]) -> VType:
    """A structural type requiring *members* (see SPEC.md)."""
    return VType(name=name, original="", kind="duck", members=list(members))


def dynamic_type() -> VType:
    """An unconstrained dynamic value: ``VType(name="any", kind="dynamic")``."""
    return VType(name="any", original="", kind="dynamic")


def typecheck(op: str, target: Expr, **data: Any) -> Expr:
    """A runtime/structural test: ``hasattr``, ``isinstance`` or ``duck``.

    ``data`` is stored verbatim in ``Expr.data``; see SPEC.md for the exact
    per-operator schema.
    """
    return Expr("typecheck", value=op, target=target, data=dict(data))


def comment(text: str, style: str = "line", placement: str = "before") -> Comment:
    return Comment(text=text.strip(), style=style, placement=placement)


# ---------------------------------------------------------------------------
# Canonical type mapping
# ---------------------------------------------------------------------------

_TYPE_MAP: Dict[str, str] = {
    "void": "void", "unit": "void", "()": "void", "none": "void",
    "bool": "bool", "boolean": "bool",
    "int": "int", "integer": "int", "i8": "int", "i16": "int", "i32": "int",
    "i64": "int", "isize": "int", "long": "int", "short": "int", "sbyte": "int",
    "uint": "int", "u8": "int", "u16": "int", "u32": "int", "u64": "int",
    "float": "float", "double": "float", "f32": "float", "f64": "float",
    "decimal": "float", "number": "float",
    "str": "str", "string": "str", "&str": "str", "string_view": "str",
    "char": "str", "char*": "str", "std::string": "str", "std::string_view": "str",
    "list": "list", "vec": "list", "array": "list", "slice": "list",
    "dict": "dict", "map": "dict", "hashmap": "dict", "dictionary": "dict",
    "object": "any", "any": "any", "dynamic": "any", "object?": "any",
}


def parse_type(text: Optional[str]) -> Optional[VType]:
    """Turn a source type spelling into a canonical VType, preserving original."""
    if not text:
        return None
    raw = text.strip()
    name = raw
    args: List[VType] = []

    # generic / generic-array: List<int>, Vec<String>, Dictionary<string,int>, string[]
    if "<" in raw and raw.endswith(">"):
        head, inner = raw.split("<", 1)
        inner = inner[:-1]
        name = head.strip()
        depth = 0
        part = ""
        parts: List[str] = []
        for ch in inner:
            if ch == "<":
                depth += 1
            elif ch == ">":
                depth -= 1
            if ch == "," and depth == 0:
                parts.append(part.strip())
                part = ""
            else:
                part += ch
        if part.strip():
            parts.append(part.strip())
        args = [parse_type(p) for p in parts if p]  # type: ignore[misc]
    elif raw.endswith("[]"):
        name = "list"
        args = [parse_type(raw[:-2])]  # type: ignore[misc]

    base = name.lower().replace("std::", "").replace("system.", "")
    canonical = _TYPE_MAP.get(base, name)
    return VType(name=canonical, original=raw, args=args)


def _compact(obj: Any) -> Any:
    """Dataclass -> JSON dict that omits fields still at their declared default.

    Empty lists, ``None`` optionals, ``raw=""``, ``kind="nominal"``, ``mutable=True``
    ... are simply not mentioned, which shrinks dumps by a large factor while
    keeping every *value* (identifiers, literals, comments, raw text) intact so
    dumps stay grep-friendly.  Payload dictionaries (``Expr.data``, ``Stmt.handlers``
    entries) additionally drop ``None`` / ``False`` / ``""`` / empty list/dict
    entries: absence means the same thing as the default there.
    """
    if is_dataclass(obj) and not isinstance(obj, type):
        out: Dict[str, Any] = {}
        for f in fields(obj):
            value = getattr(obj, f.name)
            if f.default is not MISSING and value == f.default:
                continue
            if f.default_factory is not MISSING and value == f.default_factory():
                continue
            out[f.name] = _compact(value)
        return out
    if isinstance(obj, list):
        return [_compact(item) for item in obj]
    if isinstance(obj, dict):
        pruned = {}
        for key, value in obj.items():
            compact = _compact(value)
            if compact is None or compact is False or compact == "" \
                    or compact == [] or compact == {}:
                continue
            pruned[key] = compact
        return pruned
    return obj


def dump(module: Module, compact: bool = True, indent: int = 2) -> str:
    """JSON dump of VibeIR (for debugging and documentation).

    ``compact=True`` (the default) omits every field that still equals its
    declared default, so the JSON only mentions what carries information.
    ``compact=False`` emits the complete ``asdict()`` form — useful when a
    consumer expects every key to be present.
    """
    payload = _compact(module) if compact else asdict(module)
    return json.dumps(payload, indent=indent, ensure_ascii=False)
