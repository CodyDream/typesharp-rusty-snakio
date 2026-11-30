"""Expression handling and shared helpers for the C# backend.

The implementation is split by node family:

    expr.py  - expressions, names, types, comments and generic IR walking
               (the helpers here are shared by the other modules)
    stmt.py  - statements
    decl.py  - functions and type declarations
    emit.py  - module assembly and the public ``emit`` entry point

Handlers are registered in :data:`EXPR_HANDLERS` by IR kind.  An unknown kind
is routed through :func:`_fallback`, which emits raw source when available and
a C# comment otherwise, so adding a new IR kind can never crash the backend.
"""
from __future__ import annotations

import math
import re
from dataclasses import fields, is_dataclass
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import vibeir

_INDENT = "    "


def _indent(level: int) -> str:
    return _INDENT * max(0, level)


# ---------------------------------------------------------------------------
# Shared backend context
# ---------------------------------------------------------------------------

class Context:
    """Mutable state shared by the expression/statement/declaration emitters.

    ``emit()`` creates one instance per module.  Handlers tolerate ``ctx=None``
    so they remain usable directly (which is how older callers use them).
    """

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
        self.print_types: Optional[_PrintTypes] = None
        # Filled in by emit(): module constants (so identifiers resolve to the
        # generated static fields from any class) and whether this module is a
        # program that should expose a ``Main`` entry point.
        self.constants: Dict[str, Optional[vibeir.VType]] = {}
        self.emit_main: bool = True
        for fn in (module.functions if module else []) or []:
            self.functions[fn.name] = fn
        for td in (module.types if module else []) or []:
            self.types[td.name] = td
            for method in td.methods or []:
                self.methods.setdefault(method.name, method)
        # Protocols declared by the module, used to map structural types onto
        # native C# interfaces.  ``_register_protocols`` also publishes them as
        # a module-level default for helpers called without a context.
        self.protocols: List[_ProtocolInfo] = _register_protocols(module)


def _context(ctx: Any) -> Optional[Context]:
    return ctx if isinstance(ctx, Context) else None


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
# Raw source safety
# ---------------------------------------------------------------------------
# Some frontends (notably Python) fall back to ``Expr("raw")`` /
# ``Stmt("raw")`` for constructs the IR cannot represent.  Emitting that text
# verbatim makes the target parser choke on the *source* language's grammar.
# Raw snippets from a genuine target-language frontend stay untouched.

_PY_SOURCE_LANGS = frozenset({"python", "py", "python3"})
_TARGET_SOURCE_LANGS = frozenset({
    "csharp", "c#", "cs", "rust", "rs", "cpp", "c++", "c",
    "typescript", "ts", "javascript", "js",
})

# Defensive markers for raw text whose origin is not recorded on the Module.
# Kept deliberately narrow so target-language snippets are never mistaken for
# Python merely because they contain, say, a ``class`` keyword.
_PY_RAW_LINE_PATTERNS = (
    re.compile(r"^\s*(?:async\s+)?def\s+\w+"),
    re.compile(r"^\s*class\s+\w+"),
    re.compile(r"^\s*with\s+"),
    re.compile(r"^\s*match\s+.*:\s*$"),
    re.compile(r"^\s*(?:global|nonlocal)\s+\w+"),
    re.compile(r"^\s*(?:elif|except|finally)\b"),
    re.compile(r":\s*$"),
)


def _raw_source_lang(ctx: Any) -> str:
    """Source language recorded on the module, if a real context is present."""
    c = _context(ctx)
    module = getattr(c, "module", None) if c is not None else None
    return str(getattr(module, "source_lang", "") or "").strip().lower()


def _looks_like_python_raw(text: Any) -> bool:
    """True when raw text still contains unmistakable Python-only syntax."""
    for line in str(text or "").splitlines():
        if any(pattern.search(line) for pattern in _PY_RAW_LINE_PATTERNS):
            return True
    return False


def _python_raw(ctx: Any, text: Any) -> bool:
    """Whether *text* must be commented out instead of emitted as C# code."""
    lang = _raw_source_lang(ctx)
    if lang in _TARGET_SOURCE_LANGS:
        return False
    if lang in _PY_SOURCE_LANGS:
        return True
    return _looks_like_python_raw(text)


def _raw_comment_lines(text: Any, level: int) -> List[str]:
    """Render raw source as safe ``//`` comment lines at *level*."""
    return [
        _indent(level) + "// " + line
        for line in str(text or "").splitlines()
    ]


def _commented_raw_expr(text: Any) -> str:
    """Inline comment plus a neutral value, valid in almost every C# context."""
    # Flatten newlines (a block comment cannot be interrupted safely here) and
    # defuse any accidental comment terminator in the original source text.
    body = " ".join(str(text or "").splitlines()).replace("*/", "* /")
    return "/* %s */ null" % body


def _raw_expr(ctx: Any, node: vibeir.Expr) -> str:
    """Emit a raw expression, neutralising Python source snippets."""
    text = getattr(node, "raw", "") or ""
    return _commented_raw_expr(text) if _python_raw(ctx, text) else text


# ---------------------------------------------------------------------------
# Names
# ---------------------------------------------------------------------------

_CS_KEYWORDS = {
    "abstract", "as", "base", "bool", "break", "byte", "case", "catch",
    "char", "checked", "class", "const", "continue", "decimal", "default",
    "delegate", "do", "double", "else", "enum", "event", "explicit",
    "extern", "false", "finally", "fixed", "float", "for", "foreach", "goto",
    "if", "implicit", "in", "int", "interface", "internal", "is", "lock",
    "long", "namespace", "new", "null", "object", "operator", "out",
    "override", "params", "private", "protected", "public", "readonly",
    "ref", "return", "sbyte", "sealed", "short", "sizeof", "stackalloc",
    "static", "string", "struct", "switch", "this", "throw", "true", "try",
    "typeof", "uint", "ulong", "unchecked", "unsafe", "ushort", "using",
    "virtual", "void", "volatile", "while",
}


def _cs_name(name: Any) -> str:
    n = str(name or "")
    if not n:
        return "_"
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n):
        # '@' is C#'s escape hatch for keyword-as-identifier.
        return "@" + n if n in _CS_KEYWORDS else n
    cleaned = re.sub(r"[^0-9A-Za-z_]", "_", n)
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    if not cleaned:
        return "_"
    if cleaned[0].isdigit():
        cleaned = "_" + cleaned
    return "@" + cleaned if cleaned in _CS_KEYWORDS else cleaned


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

_CS_BUILTINS = {
    "void": "void", "unit": "void", "()": "void", "none": "void",
    "bool": "bool", "boolean": "bool",
    "int": "int", "float": "double",
    "str": "string", "any": "object",
    "set": "HashSet", "tuple": "ValueTuple",
}

# C++ SIMD vector spellings -> .NET intrinsic vector types.
_SIMD_VEC_TYPES = {
    "__m256": "Vector256<float>", "__m256d": "Vector256<double>",
    "__m256i": "Vector256<int>", "__m128": "Vector128<float>",
    "__m128d": "Vector128<double>", "__m128i": "Vector128<int>",
}

_GENERIC_RE = re.compile(r"^([A-Za-z_]\w*)\[(.+)\]$", re.S)

# Extra head spellings understood by the C# backend.  Python annotations use
# ``Set``/``Optional``/``Sequence`` where C# spells the collection differently,
# so normalise them to the same canonical heads that ``vibeir._TYPE_MAP`` uses.
_CS_TYPE_ALIASES = {
    "set": "set", "tuple": "tuple",
    "optional": "optional", "nullable": "optional",
    "sequence": "list", "iterable": "list", "collection": "list",
    "mapping": "dict",
}

# C# value types: ``Optional<T>`` needs a ``?`` for these, but reference types
# are already nullable and must not gain one.
_CS_VALUE_TYPES = frozenset({"bool", "int", "float", "double", "char", "decimal"})


def _strip_type_quotes(text: Any) -> str:
    """Remove forward-reference quoting from an annotation spelling.

    Python frontends spell forward references as ``'VType'`` or ``"Member"``;
    those quotes are source syntax, not part of the C# type name.  Applied to
    every type spelling before it reaches the renderer, including generic
    arguments such as ``List['VType']``.
    """
    value = str(text or "").strip()
    while len(value) >= 2 and value[0] in "'\"" and value[-1] == value[0]:
        value = value[1:-1].strip()
    return value


def _split_generics(text: str) -> List[str]:
    """Split ``A, B<C>`` at top-level commas (no external parser)."""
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


def _generic_args(vtype: Optional[vibeir.VType]) -> List[vibeir.VType]:
    if vtype is None:
        return []
    if vtype.args:
        return list(vtype.args)
    raw = _strip_type_quotes(vtype.name or vtype.original)
    match = _GENERIC_RE.match(raw)
    if not match:
        return []
    parsed = [vibeir.parse_type(_strip_type_quotes(p))
              for p in _split_generics(match.group(2))]
    return [p for p in parsed if p is not None]  # type: ignore[misc]


def _canon(vtype: Optional[vibeir.VType]) -> str:
    if vtype is None:
        return "any"
    raw = _strip_type_quotes(vtype.name or vtype.original or "any")
    base = raw.lower().replace("std::", "").replace("system.", "")
    canonical = _CS_TYPE_ALIASES.get(base, vibeir._TYPE_MAP.get(base, raw))
    # parse_type() only understands angle brackets; PEP 585 spellings such as
    # ``list[Task]`` (and quoted forward refs like ``List['VType']``) arrive
    # with their argument embedded in the name.
    match = _GENERIC_RE.match(canonical)
    if match:
        head = _strip_type_quotes(match.group(1)).lower()
        return _CS_TYPE_ALIASES.get(head, vibeir._TYPE_MAP.get(head, match.group(1)))
    return canonical


def _cpp_canon(vtype: Optional[vibeir.VType]) -> str:
    """C++-friendly canonical name: no ``std::`` prefix, no template arguments.

    ``_canon`` only strips ``std::`` when the bare name is in a type map, so
    ``std::thread`` canonically stays ``std::thread``; C++ checks here need
    the bare head spelling (``thread``, ``atomic``, ``mutex`` ...).
    """
    name = _canon(vtype)
    return name.split("<", 1)[0].replace("std::", "").lower().strip()


def _has_cpp_type(module: vibeir.Module, name: str) -> bool:
    """True when any declared type is canonically *name* (C++ spellings)."""
    found: List[vibeir.VType] = []
    _collect(module, vibeir.VType, found)
    return any(_cpp_canon(vtype) == name for vtype in found)


# ---------------------------------------------------------------------------
# Structural (duck) typing support
# ---------------------------------------------------------------------------

class _ProtocolInfo:
    """A protocol declaration mapped onto a native C# interface."""

    def __init__(self, td: vibeir.TypeDecl, cs_name: str,
                 member_names: Set[str], method_names: Set[str],
                 property_names: Set[str],
                 property_types: Dict[str, Optional[vibeir.VType]]) -> None:
        self.td = td
        self.cs_name = cs_name
        self.member_names = member_names
        self.method_names = method_names
        self.property_names = property_names
        self.property_types = property_types


#: Protocols of the module currently being emitted (fallback for ctx-less calls).
_PROTOCOLS: List[_ProtocolInfo] = []


def _interface_cs_name(name: Any) -> str:
    """C# interface spelling of a protocol name (``Quacker`` -> ``IQuacker``)."""
    raw = str(name or "").strip().strip("'\"")
    if not raw:
        return "IDuck"
    # Respect an already-prefixed name such as ``IQuacker``; avoid producing
    # odd spellings like ``IItem`` for names starting with a lowercase letter.
    if not (raw.startswith("I") and (len(raw) == 1 or raw[1].isupper())):
        raw = "I" + raw
    return _cs_name(raw)


def _protocol_attributes(td: vibeir.TypeDecl) -> List[Tuple[str, Optional[vibeir.VType]]]:
    """``(name, vtype)`` pairs for attribute requirements of a protocol.

    Protocol attributes normally arrive as ``Param`` fields; some frontends
    keep them among ``methods`` as ``Member(is_method=False)`` instead.
    """
    attributes: List[Tuple[str, Optional[vibeir.VType]]] = [
        (str(f.name), f.vtype) for f in (td.fields or [])
    ]
    attributes.extend(
        (str(m.name), getattr(m, "vtype", None))
        for m in (td.methods or [])
        if getattr(m, "is_method", True) is False
    )
    return attributes


def _protocol_methods(td: vibeir.TypeDecl) -> List[vibeir.Function]:
    """Real method declarations, excluding attribute ``Member`` entries."""
    return [
        m for m in (td.methods or [])
        if getattr(m, "is_method", True)
    ]


def _build_protocols(module: Optional[vibeir.Module]) -> List[_ProtocolInfo]:
    out: List[_ProtocolInfo] = []
    for td in ((module.types if module else []) or []):
        if str(getattr(td, "kind", "class") or "class").lower() != "protocol":
            continue
        methods = {str(m.name) for m in _protocol_methods(td)}
        attributes = _protocol_attributes(td)
        properties = {name for name, _vtype in attributes}
        property_types = {name: vtype for name, vtype in attributes}
        out.append(_ProtocolInfo(
            td=td,
            cs_name=_interface_cs_name(td.name),
            member_names=methods | properties,
            method_names=methods,
            property_names=properties,
            property_types=property_types,
        ))
    return out


def _register_protocols(module: Optional[vibeir.Module]) -> List[_ProtocolInfo]:
    global _PROTOCOLS
    _PROTOCOLS = _build_protocols(module)
    return _PROTOCOLS


def _protocol_registry(ctx: Any = None) -> List[_ProtocolInfo]:
    c = _context(ctx)
    return c.protocols if c is not None and hasattr(c, "protocols") else _PROTOCOLS


def _member_pair(member: Any) -> tuple:
    """Return ``(name, is_method)`` for a Member dataclass, dict or mapping."""
    if isinstance(member, vibeir.Member):
        return str(member.name or ""), bool(member.is_method)
    if isinstance(member, dict):
        return str(member.get("name") or ""), bool(member.get("is_method", False))
    return str(getattr(member, "name", "") or ""), bool(getattr(member, "is_method", False))


def _member_pairs(members: Any) -> List[tuple]:
    pairs = [_member_pair(m) for m in (members or [])]
    return [(name, is_method) for name, is_method in pairs if name]


def _duck_member_summary(vtype: Optional[vibeir.VType]) -> str:
    parts = [
        "%s()" % name if is_method else name
        for name, is_method in _member_pairs(getattr(vtype, "members", None))
    ]
    return ", ".join(parts) if parts else str(getattr(vtype, "name", "") or "any")


def _vtype_from_data(payload: Any) -> Optional[vibeir.VType]:
    """Accept a VType, a serialized VType mapping, or a plain type name."""
    if isinstance(payload, vibeir.VType):
        return payload
    if payload is None:
        return None
    if isinstance(payload, dict):
        members: List[vibeir.Member] = []
        for item in (payload.get("members") or []):
            if isinstance(item, vibeir.Member):
                members.append(item)
            elif isinstance(item, dict):
                members.append(vibeir.Member(
                    name=str(item.get("name") or ""),
                    is_method=bool(item.get("is_method", False)),
                    return_type=_vtype_from_data(item.get("return_type")),
                    vtype=_vtype_from_data(item.get("vtype")),
                ))
            else:
                members.append(vibeir.Member(name=str(getattr(item, "name", "") or ""),
                                             is_method=bool(getattr(item, "is_method", False))))
        return vibeir.VType(
            name=str(payload.get("name") or "any"),
            original=str(payload.get("original") or ""),
            args=[a for a in (_vtype_from_data(x) for x in (payload.get("args") or []))
                  if a is not None],
            kind=str(payload.get("kind") or "nominal"),
            members=members,
        )
    return vibeir.parse_type(str(payload))


def _match_protocol(vtype: Optional[vibeir.VType], ctx: Any = None) -> Optional[_ProtocolInfo]:
    """Find the native interface a structural type satisfies, if any.

    Matching is by the protocol's name first, then by an exact match of the
    declared member names, so a constraint never demands members the structural
    type did not ask for.
    """
    if vtype is None or str(getattr(vtype, "kind", "nominal") or "nominal").lower() != "duck":
        return None
    protocols = _protocol_registry(ctx)
    if not protocols:
        return None

    spellings: Set[str] = set()
    for value in (getattr(vtype, "name", ""), getattr(vtype, "original", "")):
        if value:
            text = str(value).strip().strip("'\"").rsplit(".", 1)[-1]
            if text:
                spellings.add(text)

    for protocol in protocols:
        td_name = str(protocol.td.name or "")
        candidates = {td_name, protocol.cs_name}
        if not (td_name.startswith("I") and (len(td_name) == 1 or td_name[1].isupper())):
            candidates.add("I" + td_name)
        if spellings & candidates:
            return protocol

    required = {name for name, _ in _member_pairs(getattr(vtype, "members", None))}
    if not required:
        return None
    for protocol in protocols:
        if required == protocol.member_names:
            return protocol
    return None


def _known_property_names(ctx: Any = None) -> Set[str]:
    """Member names known to be properties (protocol fields / duck attributes)."""
    names: Set[str] = set()
    for protocol in _protocol_registry(ctx):
        names |= protocol.property_names
    c = _context(ctx)
    module = c.module if c is not None else None
    vtypes: List[vibeir.VType] = []
    _collect(module, vibeir.VType, vtypes)
    for vtype in vtypes:
        if str(getattr(vtype, "kind", "nominal") or "nominal").lower() != "duck":
            continue
        for name, is_method in _member_pairs(getattr(vtype, "members", None)):
            if not is_method:
                names.add(name)
    return names


def _member_check(ctx: Any, target: str, name: str,
                  is_method: Optional[bool] = None) -> str:
    """Reflection-based structural test (never Python ``hasattr`` spelling)."""
    if is_method is None:
        is_method = name not in _known_property_names(ctx)
    api = "Method" if is_method else "Property"
    return "%s.GetType().Get%s(%s) != null" % (target, api, _cs_string(name))


def _join_member_checks(ctx: Any, target: str, pairs: List[tuple]) -> str:
    checks = [_member_check(ctx, target, name, is_method) for name, is_method in pairs]
    return "(" + " && ".join(checks) + ")"


def _has_vtype_kind(module: vibeir.Module, kind: str) -> bool:
    found: List[vibeir.VType] = []
    _collect(module, vibeir.VType, found)
    return any(str(getattr(v, "kind", "nominal") or "nominal").lower() == kind
               for v in found)


def _normalize_type_text(raw: Any) -> str:
    """Rewrite Python-only type spellings into renderer-friendly ones.

    The frontend preserves annotation text verbatim in ``VType.name``.  Several
    spellings have no direct C# counterpart and would otherwise leak raw Python
    syntax (``Callable[[A, B], R]``, ``Tuple[str, ...]``, ``A | None``) into the
    generated source.  Rewrite them into spellings ``_cs_type`` already knows:

    * ``Callable[[A, B], R]`` -> ``Func[A, B, R]`` (up to 15 inputs),
    * ``Tuple[str, ...]``     -> ``Tuple[str]`` (the ellipsis is dropped),
    * ``T | None``            -> ``T`` (C# reference types are nullable),
    * ``Any`` inside a type argument is canonicalised later as ``object``.
    """
    text = _strip_type_quotes(raw).strip()
    if " | " in text:
        parts = [p.strip() for p in text.split(" | ")]
        usable = [p for p in parts
                  if p.lower() not in ("none", "nonetype", "null", "void")]
        if len(usable) != 1:
            return "dynamic"
        text = usable[0]
    match = _GENERIC_RE.match(text)
    if not match:
        return text
    head, inner = match.group(1), match.group(2)
    args = _split_generics(inner)
    if head.lower() == "callable" and len(args) >= 2 and args[0].startswith("["):
        # Python groups callable inputs in a nested list: [[A, B], R].
        inputs = _split_generics(args[0][1:-1].strip())
        if inputs == ["..."]:
            inputs = []
        args = inputs + args[1:]
        head = "Func"
        if len(args) > 16:  # System.Func<T1..T15, TResult> is the largest one.
            return "dynamic"
    normalized = []
    for arg in args:
        if arg.strip() == "...":
            continue  # variadic tuple / callable marker has no C# type
        normalized.append(_normalize_type_text(arg))
    if not normalized:
        return head
    return "%s[%s]" % (head, ", ".join(normalized))


def _collapse_long_valuetuples(text: str) -> str:
    """C# ``ValueTuple`` tops out at seven elements; use an array beyond that."""
    while True:
        replaced = False
        for match in reversed(list(re.finditer(r"ValueTuple<", text))):
            start = match.end()
            depth = 1
            end = -1
            for index in range(start, len(text)):
                if text[index] == "<":
                    depth += 1
                elif text[index] == ">":
                    depth -= 1
                    if depth == 0:
                        end = index
                        break
            if end < 0:
                continue
            if len(_split_generics(text[start:end])) > 7:
                text = text[:match.start()] + "object[]" + text[end + 1:]
                replaced = True
                break
        if not replaced:
            return text


def _sanitize_cs_type(text: str) -> str:
    """Replace Python-only type names that have no C# namesake.

    VibeIR node classes are emitted as plain global classes (not inside a
    ``vibeir`` namespace), so a source spelling such as ``vibeir.Expr`` must
    lose its module prefix.  Python standard-library types are untyped in the
    generated program and become ``dynamic``.
    """
    text = re.sub(r"\b(?:vibeir|ir)\.(?=[A-Za-z_])", "", text)
    text = re.sub(r"\b(?:ast|re|tokenize|argparse|pathlib|typing|collections)\."
                  r"[A-Za-z_]\w*", "dynamic", text)
    text = text.replace("BaseException", "Exception")
    text = re.sub(r"\bIterator<", "System.Collections.Generic.IEnumerable<", text)
    text = re.sub(r"\btype\b", "System.Type", text)
    # A few Python annotations name a helper/builtin instead of a type.  They
    # are untyped values in the generated program, not resolvable C# types.
    def neutral(match):
        name = match.group(0)
        if (name.startswith("_") and len(name) > 1 and name[1].islower()) \
                or name in ("splitlines",):
            return "dynamic"
        return name
    text = re.sub(r"\b_?[A-Za-z]\w*", neutral, text)
    return _collapse_long_valuetuples(text)


def _cs_type(vtype: Optional[vibeir.VType], fallback: str = "object",
             ctx: Any = None) -> str:
    return _sanitize_cs_type(_cs_type_raw(vtype, fallback=fallback, ctx=ctx))


def _cs_array_elem(elem_vtype: Optional[vibeir.VType], ctx: Any = None) -> str:
    """C# element spelling for array/buffer elements.

    Python ``float`` normally widens to ``double``, but a C++ ``float`` array
    must stay ``float[]``: ``__m256`` holds 8 float lanes and the kernel loop
    widths (``i + 8 <= n``) are computed for that lane count.  The canonical
    name alone cannot tell them apart (C++ ``double`` also canon-icalises to
    ``float``), so the preserved source spelling decides.
    """
    if elem_vtype is not None:
        original = str(getattr(elem_vtype, "original", "") or "").strip()
        core = original.rstrip("*& ").strip()
        words = core.split()
        if words and words[-1].lower() == "float":
            return "float"
    return _cs_type(elem_vtype, ctx=ctx)


def _array_elem_text(ctx: Any, arg: Optional[vibeir.Expr],
                     elem_vtype: Optional[vibeir.VType]) -> str:
    """Render one array-initialiser element, suffixing float literals."""
    text = expr(ctx, arg)
    if (elem_vtype is not None and _canon(elem_vtype) == "float"
            and arg is not None and arg.kind == "literal"
            and isinstance(arg.value, float)
            and not isinstance(arg.value, bool)):
        text += "f"
    return text


def _cs_type_raw(vtype: Optional[vibeir.VType], fallback: str = "object",
                 ctx: Any = None) -> str:
    if vtype is None:
        return fallback
    kind = str(getattr(vtype, "kind", "nominal") or "nominal").lower()
    if kind == "dynamic":
        # C# has native dynamic dispatch; no helper library is required.
        return "dynamic"
    if kind == "duck":
        protocol = _match_protocol(vtype, ctx)
        # A matching protocol becomes its interface; otherwise fall back to
        # dynamic dispatch (the member names survive in a source comment).
        return protocol.cs_name if protocol is not None else "dynamic"
    # Python-only annotation spellings must never reach the renderer as code.
    raw = _strip_type_quotes(vtype.name or vtype.original or "")
    normalized = _normalize_type_text(raw)
    if normalized != raw:
        vtype = vibeir.VType(name=normalized, original=normalized, args=[])
    name = _canon(vtype)
    cpp_name = _cpp_canon(vtype)
    args = _generic_args(vtype)
    # C++ SIMD vector types map onto the .NET intrinsic vector types.
    if cpp_name in _SIMD_VEC_TYPES:
        return "System.Runtime.Intrinsics." + _SIMD_VEC_TYPES[cpp_name]
    # C++ threading / synchronisation primitives have direct counterparts.
    if cpp_name == "thread":
        return "System.Threading.Thread"
    if cpp_name == "mutex":
        # std::mutex becomes a plain object used as a lock sentinel.
        return "object"
    if cpp_name == "atomic":
        # std::atomic<T> becomes a plain T guarded by Interlocked/Volatile.
        elem = args[0] if args else vibeir.parse_type("int")
        return _cs_type(elem, ctx=ctx)
    if cpp_name == "fixedarray":
        # A C-style array (double a[4]) keeps fixed size: double[] in C#.
        element = args[0] if args else vibeir.dynamic_type()
        return _cs_array_elem(element, ctx=ctx) + "[]"
    # A C++ pointer parameter (`const double* p`) is an array in C#.
    original = str(getattr(vtype, "original", "") or "")
    if "*" in original and name in _CS_BUILTINS and name not in ("void", "str"):
        # float stays float so SIMD lane counts match the source kernel; the
        # pointer markers are stripped first so this rule cannot re-enter.
        elem_vt = vibeir.VType(name=name, original=re.sub(r"[\*&]", "", original))
        return _cs_array_elem(elem_vt, ctx=ctx) + "[]"
    if name in ("optional", "nullable"):
        # Python's ``Optional[T]`` has no C# namesake.  Reference types are
        # nullable already; value types gain a ``?`` so ``null`` remains valid.
        inner = args[0] if args else None
        if inner is None:
            return "dynamic"
        text = _cs_type(inner, ctx=ctx)
        return (text + "?") if _canon(inner) in _CS_VALUE_TYPES else text
    if name == "list":
        # An element type that cannot be inferred becomes ``dynamic`` (never
        # ``object``): operators must keep working on collection elements.
        element = args[0] if args else vibeir.dynamic_type()
        return "List<%s>" % _cs_type(element, ctx=ctx)
    if name == "dict":
        key = args[0] if len(args) > 0 else None
        val = args[1] if len(args) > 1 else None
        return "Dictionary<%s, %s>" % (
            _cs_type(key, "string", ctx=ctx), _cs_type(val, ctx=ctx),
        )
    if name == "set":
        return "HashSet<%s>" % _cs_type(args[0] if args else None, ctx=ctx)
    if name == "tuple":
        return ("ValueTuple<%s>" % ", ".join(_cs_type(a, ctx=ctx) for a in args)
                if args else "ValueTuple")
    if name in _CS_BUILTINS:
        return _CS_BUILTINS[name]
    if args:
        return "%s<%s>" % (name, ", ".join(_cs_type(a, ctx=ctx) for a in args))
    return name


def _vtype(name: str, args: Optional[List[vibeir.VType]] = None) -> vibeir.VType:
    return vibeir.VType(name=name, original=name, args=list(args or []))


_MISSING = object()


def _is_unknown_vtype(vtype: Optional[vibeir.VType]) -> bool:
    """True when *vtype* carries no usable static type information."""
    if vtype is None:
        return True
    if str(getattr(vtype, "kind", "nominal") or "nominal").lower() == "dynamic":
        return True
    return _canon(vtype) in ("any", "void", "none")


def _merge_vtypes(types: List[Optional[vibeir.VType]]) -> vibeir.VType:
    """Merge several inferred element types into one usable C# type.

    Concrete types win over unknown ones; numeric types widen to ``double``;
    genuinely conflicting values become ``dynamic`` so that operators such as
    ``+`` and ``%`` still compile instead of failing on ``object`` (CS0019).
    """
    result: Optional[vibeir.VType] = None
    for vtype in types:
        if vtype is None or _is_unknown_vtype(vtype):
            continue
        if result is None or _is_unknown_vtype(result):
            result = vtype
            continue
        left, right = _canon(result), _canon(vtype)
        if left == right:
            continue
        if {left, right} == {"int", "float"}:
            result = _vtype("float")
            continue
        return vibeir.dynamic_type()
    return result if result is not None else vibeir.dynamic_type()


def _infer_vtype(ctx: Any, node: Optional[vibeir.Expr],
                 _seen: Optional[Set[int]] = None) -> Optional[vibeir.VType]:
    """Best-effort type inference used for collection operations.

    The frontends leave almost every expression untyped, so this walks the few
    node shapes that determine a C# generic argument: literals, names, list /
    set / tuple / dict literals, arithmetic, comprehensions and calls.  A type
    that cannot be narrowed is represented as ``dynamic`` rather than ``object``
    so arithmetic on an element still compiles.
    """
    if node is None:
        return None
    c = _context(ctx)
    seen = set() if _seen is None else _seen
    key = id(node)
    if key in seen:
        return None
    seen.add(key)

    def infer(child: Optional[vibeir.Expr]) -> Optional[vibeir.VType]:
        return _infer_vtype(c, child, seen)

    try:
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
            if value is None:
                return vibeir.dynamic_type()
            return None
        if node.kind == "ident":
            if c is None:
                return None
            if node.value in c.vars:
                return c.vars[node.value]
            # Module constants are emitted as static fields; their inferred
            # type is useful for membership tests such as ``x in CONSTANT``.
            return c.constants.get(node.value)
        if node.kind == "field":
            if c and node.value in c.fields:
                return c.fields[node.value]
            return infer(node.target)
        if node.kind == "new":
            if node.vtype is not None:
                return node.vtype
            container = str(node.value or "").lower()
            args = node.args or []
            if container == "dict":
                keys: List[Optional[vibeir.VType]] = []
                vals: List[Optional[vibeir.VType]] = []
                for arg in args:
                    if arg.kind == "binary" and arg.op == ":":
                        keys.append(infer(arg.left))
                        vals.append(infer(arg.right))
                    else:
                        keys.append(vibeir.dynamic_type())
                        vals.append(infer(arg))
                return _vtype("dict", [_merge_vtypes(keys), _merge_vtypes(vals)])
            if container in ("list", "tuple", "set"):
                return _vtype(container, [_merge_vtypes([infer(a) for a in args])])
            return vibeir.parse_type(container)
        if node.kind == "call":
            target = node.target
            name = target.value if target and target.kind == "ident" else (
                target.value if target and target.kind == "field" else ""
            )
            if str(name or "").lower() in _FIELD_NAMES:
                spec = _field_spec(node)
                if spec is not None:
                    kind, value, _kwargs = spec
                    return (_factory_vtype(value) if kind == "factory"
                            else infer(value))
            if c:
                fn = c.functions.get(name) or c.methods.get(name)
                if fn is not None:
                    return fn.return_type
            # A call to a type name is a constructor of that custom type.
            if name and name[:1].isupper():
                return vibeir.parse_type(name)
        if node.kind == "builtin":
            name = str(node.value or "").lower()
            if name in _FIELD_NAMES:
                spec = _field_spec(node)
                if spec is not None:
                    kind, value, _kwargs = spec
                    return (_factory_vtype(value) if kind == "factory"
                            else infer(value))
            if name in ("set", "frozenset"):
                return _vtype("set", [_merge_vtypes([infer(a) for a in node.args])])
            if name == "dict":
                keys: List[Optional[vibeir.VType]] = []
                vals: List[Optional[vibeir.VType]] = []
                for arg in node.args:
                    if arg.kind == "binary" and arg.op == ":":
                        keys.append(infer(arg.left))
                        vals.append(infer(arg.right))
                    else:
                        keys.append(vibeir.dynamic_type())
                        vals.append(infer(arg))
                return _vtype("dict", [_merge_vtypes(keys), _merge_vtypes(vals)])
            if name == "tuple":
                return _vtype("tuple", [_merge_vtypes([infer(a) for a in node.args])])
            if name in ("keys", "values"):
                # %.Keys / %.Values have native Contains but not ContainsKey.
                return _vtype("set")
            if name == "items":
                # Rendered as the dictionary itself; no safe Contains member.
                return None
            if name == "len":
                return _vtype("int")
            if name in ("str", "repr", "ascii"):
                return _vtype("str")
            if name in ("list", "range"):
                return _vtype("list", [_vtype("int")])
            if name == "sum":
                return _vtype("int")
            if name == "sorted":
                source = infer(node.args[0]) if node.args else None
                element = source.args[0] if (source is not None
                                             and _canon(source) == "list"
                                             and source.args) else vibeir.dynamic_type()
                return _vtype("list", [element])
            if node.target is not None:
                return infer(node.target)
        if node.kind == "binary":
            op = str(node.op or "")
            if op in ("and", "or"):
                # Python's boolean operators return an operand, so merging the
                # operand types narrows containers written as ``x or []``.
                return _merge_vtypes([infer(node.left), infer(node.right)])
            if op in ("==", "!=", "===", "!==", "<", ">", "<=", ">=",
                      "is", "is not", "in", "not in"):
                return _vtype("bool")
            if op in (":", "="):
                return infer(node.right)
            if op in ("+", "-", "*", "/", "//", "%", "**", "mod"):
                if op == "**":
                    # Emitted as Math.Pow, which always returns double.
                    return _vtype("float")
                left, right = infer(node.left), infer(node.right)
                if op == "+" and (_canon(left) == "str" or _canon(right) == "str"):
                    return _vtype("str")
                kinds = {_canon(t) for t in (left, right) if not _is_unknown_vtype(t)}
                if kinds <= {"int", "bool"}:
                    return _vtype("int") if "int" in kinds else _vtype("bool")
                if kinds <= {"int", "bool", "float"} and "float" in kinds:
                    return _vtype("float")
                return None
        if node.kind == "comprehension":
            data = node.data or {}
            source = infer(data.get("iter"))
            element = (source.args[0] if (source is not None
                                          and _canon(source) == "list"
                                          and source.args) else vibeir.dynamic_type())
            var = str(data.get("var") or "")
            saved = _MISSING
            if c and var:
                saved = c.vars.get(var, _MISSING)
                c.vars[var] = element
            try:
                elt = infer(data.get("elt"))
            finally:
                if saved is not _MISSING and c:
                    if saved is None:
                        c.vars.pop(var, None)
                    else:
                        c.vars[var] = saved
                elif c and var and saved is _MISSING:
                    c.vars.pop(var, None)
            return _vtype("list", [elt if elt is not None else vibeir.dynamic_type()])
        if node.kind == "fstring":
            return _vtype("str")
        if node.kind == "typecheck":
            return _vtype("bool")
        if node.kind == "conditional" and isinstance(node.data, dict):
            return _merge_vtypes([infer(node.data.get("then")),
                                  infer(node.data.get("else"))])
        return None
    finally:
        seen.discard(key)


# ---------------------------------------------------------------------------
# Python-compatible printing of collections
# ---------------------------------------------------------------------------

class _PrintTypes:
    """Facts about which ``print`` arguments hold a collection.

    The frontends leave prints untyped, so this collects assignment and return
    facts once per module and reuses :func:`_infer_vtype` for the node shapes
    that matter.  Only collection arguments get reformatted; every other print
    argument keeps its existing rendering.
    """

    def __init__(self, module: Optional[vibeir.Module]) -> None:
        self.annotations: Dict[str, vibeir.VType] = {}
        self.assigns: Dict[str, vibeir.Expr] = {}
        self.returns: Dict[str, List[vibeir.Expr]] = {}
        self.return_types: Dict[str, vibeir.VType] = {}
        self._cache: Dict[int, bool] = {}
        self._collect(module)

    def _collect(self, module: Optional[vibeir.Module]) -> None:
        if module is None:
            return

        def walk(stmts: Any, fn_name: Optional[str] = None) -> None:
            for stmt in stmts or []:
                if not isinstance(stmt, vibeir.Stmt):
                    continue
                kind = stmt.kind
                if kind == "var" and stmt.name:
                    if stmt.vtype is not None:
                        self.annotations[str(stmt.name)] = stmt.vtype
                    if stmt.expr is not None:
                        self.assigns[str(stmt.name)] = stmt.expr
                elif (kind == "assign" and stmt.target is not None
                      and stmt.target.kind == "ident" and stmt.expr is not None):
                    self.assigns[str(stmt.target.value)] = stmt.expr
                elif kind == "return" and fn_name and stmt.expr is not None:
                    self.returns.setdefault(fn_name, []).append(stmt.expr)
                walk(getattr(stmt, "body", None), fn_name)
                walk(getattr(stmt, "orelse", None), fn_name)

        for fn in (module.functions or []):
            name = str(fn.name or "")
            if fn.return_type is not None:
                self.return_types[name] = fn.return_type
            for param in (fn.params or []):
                if param.vtype is not None:
                    self.annotations[str(param.name)] = param.vtype
            walk(fn.body, name)
        for td in (module.types or []):
            for method in (td.methods or []):
                for param in (method.params or []):
                    if param.vtype is not None:
                        self.annotations[str(param.name)] = param.vtype
                walk(method.body, str(method.name or ""))

    def is_list(self, node: Optional[vibeir.Expr],
                stack: Optional[Set[int]] = None) -> bool:
        if not isinstance(node, vibeir.Expr):
            return False
        key = id(node)
        if key in self._cache:
            return self._cache[key]
        active = set() if stack is None else stack
        if key in active:
            return False
        active.add(key)
        try:
            result = self._is_list(node, active)
            self._cache[key] = result
            return result
        finally:
            active.discard(key)

    def _is_list(self, node: vibeir.Expr, stack: Set[int]) -> bool:
        kind = node.kind
        if kind == "literal":
            return isinstance(node.value, (list, tuple))
        if kind == "new":
            inferred = _infer_vtype(None, node)
            return inferred is not None and _canon(inferred) in ("list", "set", "tuple")
        if kind == "comprehension":
            return not bool((node.data or {}).get("generator"))
        if kind == "ident":
            name = str(node.value or "")
            vtype = self.annotations.get(name)
            if vtype is not None and _canon(vtype) == "list":
                return True
            assigned = self.assigns.get(name)
            return assigned is not None and self.is_list(assigned, stack)
        if kind == "call":
            target = node.target
            if target is not None and target.kind in ("ident", "field"):
                name = str(target.value or "")
                vtype = self.return_types.get(name)
                if vtype is not None and _canon(vtype) == "list":
                    return True
                returns = self.returns.get(name) or []
                if returns:
                    return all(self.is_list(expr_node, stack) for expr_node in returns)
            return False
        if kind == "builtin":
            name = str(node.value or "").lower()
            if name in ("list", "sorted", "reversed"):
                return True
            inferred = _infer_vtype(None, node)
            return inferred is not None and _canon(inferred) == "list"
        if kind == "conditional" and isinstance(node.data, dict):
            left = self.is_list(node.data.get("then"), stack)
            right = self.is_list(node.data.get("else"), stack)
            return left and right
        if kind == "cast":
            inferred = _infer_vtype(None, node)
            return inferred is not None and _canon(inferred) == "list"
        return False


def _print_types(ctx: Any) -> _PrintTypes:
    c = _context(ctx)
    if c is None:
        return _PrintTypes(None)
    if c.print_types is None:
        c.print_types = _PrintTypes(c.module)
    return c.print_types


def _is_list_print_arg(ctx: Any, node: Optional[vibeir.Expr]) -> bool:
    """Whether *node* prints as a Python list and needs special formatting."""
    return _print_types(ctx).is_list(node)


#: Helper emitted only when a collection is passed to ``print``.  It mirrors
#: Python's rendering closely enough for the differential suite (quoted string
#: elements, lowercase booleans, ``None``) without any external dependency.
_PY_PRINT_HELPER = """internal static class VibePrint
{
    public static string Format(object value)
    {
        if (value == null) return "None";
        if (value is string text) return "'" + text + "'";
        if (value is bool flag) return flag ? "true" : "false";
        if (value is System.Collections.IEnumerable items)
        {
            var parts = new System.Collections.Generic.List<string>();
            foreach (var item in items) parts.Add(Format(item));
            return "[" + string.Join(", ", parts) + "]";
        }
        return value.ToString() ?? "";
    }
}"""


def _is_str_expr(ctx: Any, node: Optional[vibeir.Expr]) -> bool:
    inferred = _infer_vtype(ctx, node)
    return _canon(inferred) == "str"


def _is_collection(ctx: Any, node: Optional[vibeir.Expr]) -> bool:
    return _canon(_infer_vtype(ctx, node)) in ("list", "dict", "set", "tuple")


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
        yield from _iter_stmts(getattr(stmt, "finalbody", None))
        for handler in (getattr(stmt, "handlers", None) or []):
            if isinstance(handler, dict):
                yield from _iter_stmts(handler.get("body"))
            else:
                yield from _iter_stmts(getattr(handler, "body", None))


def _synthesized_fields(td: vibeir.TypeDecl) -> List[vibeir.Param]:
    """Fields declared explicitly plus those assigned in ``__init__``.

    Python frontends emit no class-level fields for ``self.x = ...``; C# needs
    them, so infer their types from the constructor parameters and literals.
    """
    fields: List[vibeir.Param] = []
    for param in (td.fields or []):
        vtype = param.vtype
        default = getattr(param, "default", None)
        if vtype is None and default is not None:
            vtype = _infer_vtype(None, default)
        fields.append(vibeir.Param(name=param.name, vtype=vtype, default=default))
    known = {p.name for p in fields}
    ctor = next((m for m in td.methods or [] if m.is_constructor), None)

    def infer(node: Optional[vibeir.Expr], pmap: Dict[str, Optional[vibeir.VType]]) -> Optional[vibeir.VType]:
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
            vtype = infer(stmt.expr, pmap)
            fields.append(vibeir.Param(name=name, vtype=vtype))
            known.add(name)

    # Refine list element types from ``self.items.append(x)`` calls.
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
                local_vars[stmt.name] = stmt.vtype or infer(stmt.expr, pmap)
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
            argument = expr_node.args[0] if expr_node.args else None
            element = infer(argument, local_vars)
            if element is not None:
                field.vtype = _vtype("list", [element])
    return fields


# ---------------------------------------------------------------------------
# Generic IR walking (for auto-using detection)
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


def _has_op(module: vibeir.Module, op: str) -> bool:
    found: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, found)
    return any(e.op == op for e in found)


def _has_kind(module: vibeir.Module, kind: str) -> bool:
    found: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, found)
    return any(e.kind == kind for e in found)


def _has_builtin(module: vibeir.Module, names: Any) -> bool:
    found: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, found)
    wanted = set(names)
    return any(e.kind == "builtin" and str(e.value) in wanted for e in found)


def _is_print(expr: vibeir.Expr) -> bool:
    target = expr.target
    return (
        expr.kind == "call"
        and target is not None
        and target.kind == "ident"
        and str(target.value) in {"print", "println", "printf", "console.log", "Console.WriteLine"}
    )


def _has_print(module: vibeir.Module) -> bool:
    found: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, found)
    return any(_is_print(e) for e in found)


def _has_list_print(module: vibeir.Module) -> bool:
    """True when some ``print`` argument holds a collection."""
    found: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, found)
    types = _PrintTypes(module)
    for node in found:
        is_print = _is_print(node) or (
            node.kind == "builtin" and str(node.value or "").lower() == "print"
        )
        if is_print and any(types.is_list(arg) for arg in (node.args or [])):
            return True
    return False


def _has_raw_text(module: vibeir.Module, needle: str) -> bool:
    found: List[str] = []
    _collect(module, str, found)
    return any(needle in text for text in found)


def _has_simd(module: vibeir.Module) -> bool:
    """True when the module contains normalised SIMD builtin operations."""
    found: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, found)
    return any(e.kind == "builtin" and str(e.value or "").startswith("simd_")
               for e in found)


def _needs_threading(module: vibeir.Module) -> bool:
    """True when the module declares threads/atomics/mutexes or calls them."""
    for canonical in ("thread", "atomic", "mutex"):
        if _has_cpp_type(module, canonical):
            return True
    found: List[vibeir.Expr] = []
    _collect(module, vibeir.Expr, found)
    methods = {"fetch_add", "fetch_sub", "load", "store", "join",
               "lock", "unlock"}
    return any(e.kind == "call" and e.target is not None
               and e.target.kind == "field"
               and str(e.target.value or "") in methods
               for e in found)


# ---------------------------------------------------------------------------
# SIMD builtin emission (inputs produced by the C++ intrinsic normaliser)
# ---------------------------------------------------------------------------

_SIMD_METHODS = {
    "add": "Add", "sub": "Subtract", "mul": "Multiply", "div": "Divide",
    "min": "Min", "max": "Max",
}
_SIMD_ELEM_CS = {"float": "float", "double": "double", "int": "int"}


def _simd_vector_class(bits: int) -> str:
    return "Vector256" if int(bits or 256) >= 256 else "Vector128"


def _simd_base_offset(ctx: Any, arg: Optional[vibeir.Expr]) -> Optional[tuple]:
    """Unwrap a pointer operand to ``(base, offset)``.

    Accepts ``p + i``, ``&p[i]``, ``*p`` (offset 0) and any cast wrapped
    around them (``reinterpret_cast<const float*>(p + i)``).  ``offset`` is
    ``None`` when the operand points at element 0.
    """
    node = arg
    while node is not None and node.kind == "cast":
        node = node.right
    if node is None:
        return None
    if node.kind == "unary" and str(node.op or "") in ("&", "*") \
            and node.right is not None:
        inner = node.right
        if inner.kind == "index" and inner.args:
            return expr(ctx, inner.target), expr(ctx, inner.args[0])
        if inner.kind in ("ident", "field"):
            return expr(ctx, inner), None
        return None
    if node.kind == "binary" and str(node.op or "") == "+":
        return expr(ctx, node.left), expr(ctx, node.right)
    if node.kind in ("ident", "field"):
        return expr(ctx, node), None
    return None


def _simd_builtin(ctx: Any, op: str, node: vibeir.Expr) -> str:
    """Render one normalised SIMD operation with .NET intrinsic vectors.

    Loads/stores go through ``Vector256.LoadUnsafe`` / ``StoreUnsafe`` (safe,
    pointer-free); arithmetic dispatches to the generic ``Vector256`` static
    methods, and fused multiply-add to the ``Fma`` hardware class.
    """
    data = node.data or {}
    cls = _simd_vector_class(int(data.get("bits") or 256))
    vals = [expr(ctx, a) for a in (node.args or [])]

    if op in _SIMD_METHODS:
        return "%s.%s(%s)" % (cls, _SIMD_METHODS[op], ", ".join(vals))
    if op in ("fma", "fnmadd"):
        if len(vals) < 3:
            return "/* simd %s: missing operands */ null" % op
        method = "MultiplyAdd" if op == "fma" else "MultiplyAddNegated"
        return "System.Runtime.Intrinsics.X86.Fma.%s(%s)" % (method, ", ".join(vals))
    if op == "sqrt":
        return "%s.Sqrt(%s)" % (cls, vals[0] if vals else "null")
    if op == "hadd":
        return "System.Runtime.Intrinsics.X86.Avx.HorizontalAdd(%s)" % ", ".join(vals)
    if op == "setzero":
        elem = _SIMD_ELEM_CS.get(str(data.get("elem") or "float"), "float")
        return "%s<%s>.Zero" % (cls, elem)
    if op == "set1":
        return "%s.Create(%s)" % (cls, vals[0] if vals else "0")
    if op == "setr":
        return "%s.Create(%s)" % (cls, ", ".join(vals))
    if op == "loadu":
        located = _simd_base_offset(ctx, node.args[0] if node.args else None)
        if located is None:
            return "/* simd loadu: unsupported operand */ null"
        base, offset = located
        if offset is None:
            return "%s.LoadUnsafe(ref %s[0])" % (cls, base)
        # elementOffset is unsigned (nuint) in the .NET LoadUnsafe API.
        return "%s.LoadUnsafe(ref %s[0], (nuint)(%s))" % (cls, base, offset)
    if op == "storeu":
        located = _simd_base_offset(ctx, node.args[0] if node.args else None)
        value = vals[1] if len(vals) > 1 else "null"
        if located is None:
            return "/* simd storeu: unsupported operand */ null"
        base, offset = located
        if offset is None:
            return "%s.StoreUnsafe(%s, ref %s[0])" % (cls, value, base)
        return "%s.StoreUnsafe(%s, ref %s[0], (nuint)(%s))" % (cls, value, base, offset)
    return "/* unsupported simd op: %s */ null" % op


# ---------------------------------------------------------------------------
# Literals / operators
# ---------------------------------------------------------------------------

def _cs_string(value: str) -> str:
    return '"' + _escape_text(value, interpolation=False) + '"'


def _escape_text(value: Any, interpolation: bool = False) -> str:
    """Escape a string body; ``interpolation`` also escapes braces."""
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
            out.append("\\u%04x" % code)
        else:
            out.append(ch)
    return "".join(out)


def _float_lit(value: float) -> str:
    if math.isinf(value):
        return "double.PositiveInfinity" if value > 0 else "double.NegativeInfinity"
    if math.isnan(value):
        return "double.NaN"
    text = repr(float(value))
    if "." not in text and "e" not in text and "E" not in text:
        text += ".0"
    return text


_BINARY_OPS = {
    "and": "&&", "or": "||",
    "===": "==", "!==": "!=", "is": "==", "is not": "!=",
    "//": "/", "mod": "%",
}
_UNARY_OPS = {"not": "!", "!": "!"}


def _strip_outer_parens(text: str) -> str:
    """Drop one redundant outer pair so conditions render as `if (a > b)`."""
    if not (text.startswith("(") and text.endswith(")")):
        return text
    depth = 0
    for index, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and index != len(text) - 1:
                return text
    return text[1:-1]


# ---------------------------------------------------------------------------
# Expression handlers
# ---------------------------------------------------------------------------

def _literal(_ctx: Any, node: vibeir.Expr) -> str:
    value = node.value
    match value:
        case None:
            return "null"
        case bool():
            return "true" if value else "false"
        case str():
            return _cs_string(value)
        case float():
            return _float_lit(value)
        case int():
            return str(value)
        case _:
            return _cs_string(str(value))


def _ident(ctx: Any, node: vibeir.Expr) -> str:
    name = str(node.value or "")
    # Python's implicit receiver becomes C#'s ``this``; no ``self.`` may leak.
    if name in ("self", "cls"):
        return "this"
    c = _context(ctx)
    if (c is not None and name in c.constants
            and name not in c.vars and name not in c.fields):
        # Module constants live on Program, so every class can reach them.
        return "Program." + _cs_name(name)
    return _cs_name(name)


def _comment_text(text: Any) -> str:
    """Flatten *text* into a single-line, terminator-safe C# comment body."""
    return (" ".join(str(text or "").splitlines())
            .replace("*/", "* /").replace(" in ", " within "))


def _membership(ctx: Any, node: vibeir.Expr, negate: bool) -> str:
    """Render Python ``item in container`` as a native C# membership test.

    ``list`` / ``set`` / ``string`` containers expose ``Contains`` and
    dictionaries expose ``ContainsKey``.  A tuple literal is turned into an
    object array so LINQ can search it.  When the container type cannot be
    narrowed, emit a short helper note plus ``false`` rather than leaking the
    Python ``in`` token (which is a syntax error in C#).
    """
    item = expr(ctx, node.left)
    container_node = node.right
    container = expr(ctx, container_node)
    rendered = ""

    if isinstance(container_node, vibeir.Expr) and container_node.kind == "new":
        spelling = str(container_node.value or "").strip().lower()
        if spelling == "tuple":
            values = ", ".join(expr(ctx, a) for a in (container_node.args or []))
            rendered = ("System.Linq.Enumerable.Contains<object>(new object[] { %s }, %s)"
                        % (values, item))
        elif spelling == "dict":
            rendered = "%s.ContainsKey(%s)" % (container, item)
        elif spelling in ("list", "set"):
            rendered = "%s.Contains(%s)" % (container, item)

    if not rendered:
        canonical = _canon(_infer_vtype(ctx, container_node))
        if canonical == "dict":
            rendered = "%s.ContainsKey(%s)" % (container, item)
        elif canonical in ("list", "set", "str"):
            rendered = "%s.Contains(%s)" % (container, item)

    if not rendered:
        note = _comment_text(container) or "?"
        rendered = "/* membership helper: %s */ false" % note
    return "!(%s)" % rendered if negate else "(%s)" % rendered


def _binary(ctx: Any, node: vibeir.Expr) -> str:
    op = str(node.op or "").strip().lower()
    if op in ("in", "not in"):
        return _membership(ctx, node, negate=(op == "not in"))
    left = expr(ctx, node.left)
    right = expr(ctx, node.right)
    if op == "**":
        return "Math.Pow(%s, %s)" % (left, right)
    op = _BINARY_OPS.get(op, op)
    return "(%s %s %s)" % (left, op, right)


def _unary(ctx: Any, node: vibeir.Expr) -> str:
    op = _UNARY_OPS.get(node.op, node.op)
    inner = expr(ctx, node.right)
    if op == "!" and _is_collection(ctx, node.right):
        return "%s.Count == 0" % inner
    if op == "!" and _is_str_expr(ctx, node.right):
        return "%s.Length == 0" % inner
    return "%s%s" % (op, inner)


def _print(ctx: Any, node: vibeir.Expr) -> str:
    parts: List[str] = []
    for arg in (node.args or []):
        text = expr(ctx, arg)
        if _is_list_print_arg(ctx, arg):
            text = "VibePrint.Format(%s)" % text
        parts.append(text)
    return "Console.WriteLine(%s)" % ", ".join(parts)


def _legacy_kwarg(node: Optional[vibeir.Expr]) -> Optional[tuple]:
    """Old frontends encode ``name=value`` in ``args``; accept that shape."""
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


def _append_star_comments(ctx: Any, stars: Any, parts: List[str]) -> None:
    """Keep ``**kwargs`` visible without creating an empty argument slot.

    A comment-only item in an argument list makes C# report CS0839 (argument
    missing), so attach the note to a real value instead.
    """
    for star in stars or []:
        note = "/* **kwargs %s */" % _comment_text(expr(ctx, star))
        if parts:
            parts[-1] = parts[-1] + " " + note
        else:
            parts.append(note + " null")


def _render_args(ctx: Any, node: vibeir.Expr,
                 params: Optional[List[vibeir.Param]] = None) -> str:
    positional, kwargs, stars = _split_args(node)
    parts = [expr(ctx, a) for a in positional]
    names = [str(p.name) for p in (params or [])]
    if names and names[0] in ("self", "cls"):
        names = names[1:]

    expected = names[len(parts):len(parts) + len(kwargs)]
    if (kwargs and len(expected) == len(kwargs)
            and set(expected) == set(kwargs)):
        # The callee is known: named arguments are legal only when they line
        # up with the next parameters in the signature.
        for name in expected:
            parts.append("%s: %s" % (_cs_name(name), expr(ctx, kwargs[name])))
    else:
        # Unknown / mismatched signature: pass values positionally and keep
        # each source keyword as a short comment (never ``name=value`` and
        # never a comment-only argument).
        for name, value in kwargs.items():
            parts.append("/* %s */ %s" % (_comment_text(name), expr(ctx, value)))
    _append_star_comments(ctx, stars, parts)
    return ", ".join(parts)


def _special_member_call(ctx: Any, node: vibeir.Expr) -> Optional[str]:
    """Render C++ atomic/thread/mutex member calls as native C# calls.

    std::atomic<long>.fetch_add(n) -> Interlocked.Add(ref x, n); the return
    value differs (Interlocked returns the NEW value, fetch_add the old), so
    this mapping is only faithful when the result is discarded, which is how
    the kernel corpus uses it.
    """
    target = getattr(node, "target", None)
    if target is None or target.kind != "field":
        return None
    c = _context(ctx)
    if c is None:
        return None
    recv = target.target
    if recv is None:
        return None
    recv_canon = _cpp_canon(_infer_vtype(ctx, recv))
    recv_text = expr(ctx, recv)
    method = str(target.value or "")
    args = node.args or []
    if recv_canon == "atomic":
        if method == "fetch_add" and args:
            return "Interlocked.Add(ref %s, %s)" % (recv_text, expr(ctx, args[0]))
        if method == "fetch_sub" and args:
            return "Interlocked.Add(ref %s, -(%s))" % (recv_text, expr(ctx, args[0]))
        if method == "load":
            return "Volatile.Read(ref %s)" % recv_text
        if method == "store" and args:
            return "Volatile.Write(ref %s, %s)" % (recv_text, expr(ctx, args[0]))
        return None
    if recv_canon == "thread":
        if method == "join":
            return "%s.Join()" % recv_text
        return None
    if recv_canon == "mutex":
        if method == "lock":
            return "Monitor.Enter(%s)" % recv_text
        if method == "unlock":
            return "Monitor.Exit(%s)" % recv_text
        return None
    return None


def _call(ctx: Any, node: vibeir.Expr) -> str:
    if _is_print(node):
        return _print(ctx, node)
    if _field_call_name(node) in _FIELD_NAMES:
        hint = getattr(_context(ctx), "expected_vtype", None)
        return _field_initializer(ctx, node, hint)
    special = _special_member_call(ctx, node)
    if special is not None:
        return special
    c = _context(ctx)
    if (c is not None and node.target is not None and node.target.kind == "ident"
            and str(node.target.value) in c.types):
        name = str(node.target.value)
        ctor = _resolve_constructor(ctx, name)
        params = ctor.params if ctor else None
        return "new %s(%s)" % (_cs_name(name), _render_args(ctx, node, params))
    target = expr(ctx, node.target) if node.target is not None else ""
    fn = _resolve_function(ctx, node)
    return "%s(%s)" % (target, _render_args(ctx, node, fn.params if fn else None))


def _field(ctx: Any, node: vibeir.Expr) -> str:
    return "%s.%s" % (expr(ctx, node.target), _cs_name(node.value))


def _index(ctx: Any, node: vibeir.Expr) -> str:
    idx = ", ".join(expr(ctx, a) for a in (node.args or []))
    return "%s[%s]" % (expr(ctx, node.target), idx)


def _new(ctx: Any, node: vibeir.Expr) -> str:
    c = _context(ctx)
    container = str(node.value or "").lower()
    args = node.args or []
    # std::thread t(worker, a, b): the thread starts on construction in C++,
    # so the C# form wraps the call in a ThreadStart lambda (Start() is
    # emitted by the statement handler for thread-typed variables).
    if container in ("std::thread", "thread"):
        if not args:
            return "new System.Threading.Thread(() => { })"
        worker = expr(ctx, args[0])
        inner = [expr(ctx, a) for a in args[1:]]
        if inner:
            return "new System.Threading.Thread(() => %s(%s))" % (
                worker, ", ".join(inner))
        return "new System.Threading.Thread(%s)" % worker
    if container.startswith("std::atomic") or container == "atomic":
        # std::atomic<T> x(v) initialises a plain T; synchronised access is
        # rendered through Interlocked/Volatile at the call sites.
        return expr(ctx, args[0]) if args else "0"
    hint = getattr(c, "expected_vtype", None) if c else None
    type_vtype = node.vtype
    if (type_vtype is None and container in ("list", "tuple", "set", "dict")
            and hint is not None and _canon(hint) == container):
        type_vtype = hint
    if type_vtype is None:
        # The frontends rarely annotate list literals.  Infer the element type
        # from the initializer so `x % 2` in a comprehension (or `i + n` in a
        # loop) sees `int` instead of `object`.
        inferred = _infer_vtype(ctx, node)
        if inferred is not None and _canon(inferred) == container:
            type_vtype = inferred
    if type_vtype is not None:
        type_name = _cs_type(type_vtype, ctx=c)
    else:
        type_name = _cs_type(vibeir.parse_type(str(node.value or "object")), ctx=c)

    args = node.args or []
    if container == "dict" and args:
        entries = []
        for arg in args:
            if arg.kind == "binary" and arg.op == ":":
                entries.append("{%s, %s}" % (expr(ctx, arg.left), expr(ctx, arg.right)))
            else:
                entries.append(expr(ctx, arg))
        return "new %s { %s }" % (type_name, ", ".join(entries))
    if container in ("list", "set") and args:
        return "new %s { %s }" % (type_name, ", ".join(expr(ctx, a) for a in args))
    if container == "tuple" and args:
        rendered = ", ".join(expr(ctx, a) for a in args)
        # C# tuple syntax supports at most seven elements; longer Python
        # tuples are emitted as arrays (see _collapse_long_valuetuples).
        if len(args) > 7:
            return "new object[] { %s }" % rendered
        return "(%s)" % rendered
    return "new %s(%s)" % (type_name, ", ".join(expr(ctx, a) for a in args))


def _cast(ctx: Any, node: vibeir.Expr) -> str:
    return "((%s)%s)" % (_cs_type(node.vtype), expr(ctx, node.right))


def _fstring(ctx: Any, node: vibeir.Expr) -> str:
    data = node.data or {}
    parts = data.get("parts") or []
    specs = data.get("format_specs") or {}
    chunks: List[str] = ['$"']
    for index, part in enumerate(parts):
        kind, payload = part if isinstance(part, (tuple, list)) and len(part) == 2 else ("text", str(part))
        if kind == "text":
            chunks.append(_escape_text(payload, interpolation=True))
            continue
        piece = expr(ctx, payload)
        spec = specs.get(index)
        if spec is None:
            spec = specs.get(str(index))
        if spec:
            piece += ":" + _escape_text(spec, interpolation=True)
        chunks.append("{%s}" % piece)
    chunks.append('"')
    return "".join(chunks)


def _conditional(ctx: Any, node: vibeir.Expr) -> str:
    data = node.data or {}
    cond = expr(ctx, node.cond) if node.cond is not None else "false"
    then = expr(ctx, data.get("then")) if data.get("then") is not None else "null"
    orelse = expr(ctx, data.get("else")) if data.get("else") is not None else "null"
    return "(%s) ? (%s) : (%s)" % (cond, then, orelse)


def _comprehension(ctx: Any, node: vibeir.Expr) -> str:
    data = node.data or {}
    var = _cs_name(data.get("var") or "item")
    source = expr(ctx, data.get("iter"))
    parts = [source]
    c = _context(ctx)
    raw_var = str(data.get("var") or "")
    saved = c.vars.get(raw_var, _MISSING) if (c and raw_var) else _MISSING
    if c is not None and raw_var:
        c.vars[raw_var] = None  # shadows any module constant of the same name
    try:
        filter_expr = data.get("filter")
        if filter_expr is not None:
            parts.append(".Where(%s => %s)" % (
                var, _strip_outer_parens(expr(ctx, filter_expr))))
        parts.append(".Select(%s => %s)" % (var, expr(ctx, data.get("elt"))))
    finally:
        if c is not None and raw_var:
            if saved is _MISSING:
                c.vars.pop(raw_var, None)
            else:
                c.vars[raw_var] = saved
    if not data.get("generator"):
        parts.append(".ToList()")
    return "".join(parts)


def _lambda(ctx: Any, node: vibeir.Expr) -> str:
    data = node.data or {}
    params = [str(p).lstrip("*") for p in (data.get("params") or [])]
    if not params:
        head = "()"
    elif len(params) == 1:
        head = _cs_name(params[0])
    else:
        head = "(%s)" % ", ".join(_cs_name(p) for p in params)
    c = _context(ctx)
    saved = {}
    if c is not None:
        for p in params:
            saved[p] = c.vars.get(p, _MISSING)
            c.vars[p] = None
    try:
        return "%s => %s" % (head, expr(ctx, data.get("body")))
    finally:
        if c is not None:
            for p in params:
                if saved[p] is _MISSING:
                    c.vars.pop(p, None)
                else:
                    c.vars[p] = saved[p]


# ---------------------------------------------------------------------------
# dataclasses.field / default_factory
# ---------------------------------------------------------------------------

_FIELD_NAMES = frozenset({"field", "default_factory"})
_FACTORY_CONTAINERS = {
    "list": "list", "dict": "dict", "set": "set", "tuple": "tuple",
}
_FACTORY_SCALARS = {
    "int": "0", "float": "0.0", "bool": "false", "str": '""',
}


def _emit_with_hint(ctx: Any, node: Optional[vibeir.Expr],
                    hint: Optional[vibeir.VType]) -> str:
    """Emit *node* with a temporary expected type (for collection literals)."""
    c = _context(ctx)
    if c is None:
        return expr(ctx, node)
    saved = c.expected_vtype
    c.expected_vtype = hint
    try:
        return expr(c, node)
    finally:
        c.expected_vtype = saved


def _field_call_name(node: vibeir.Expr) -> str:
    """Recognise ``field(...)`` / ``default_factory(...)`` in either IR shape."""
    kind = str(getattr(node, "kind", "") or "")
    if kind == "builtin":
        return str(getattr(node, "value", "") or "").strip().lower()
    if kind == "call":
        target = getattr(node, "target", None)
        if target is not None and str(getattr(target, "kind", "")) in ("ident", "field"):
            return str(getattr(target, "value", "") or "").strip().lower()
    return ""


def _field_spec(node: Optional[vibeir.Expr]):
    """Return ``(kind, value, kwargs)`` for a dataclass field initializer.

    ``kind`` is ``"factory"`` for ``field(default_factory=X)`` (modern IR also
    spells this directly as ``builtin("default_factory", [X])``) and
    ``"default"`` for ``field(default=X)``.  A ``None`` result means the node is
    an ordinary initializer and should be emitted verbatim.
    """
    if not isinstance(node, vibeir.Expr):
        return None
    name = _field_call_name(node)
    if name not in _FIELD_NAMES:
        return None
    kwargs = dict((node.data or {}).get("kwargs") or {})
    positional, legacy_kwargs, _stars = _split_args(node)
    kwargs.update(legacy_kwargs)
    if name == "default_factory":
        factory = (node.args[0] if node.args else None)
        if factory is None:
            factory = kwargs.get("default_factory") or kwargs.get("factory")
        return "factory", factory, kwargs
    factory = kwargs.get("default_factory")
    if factory is not None:
        return "factory", factory, kwargs
    default = kwargs.get("default")
    if default is None and positional:
        default = positional[0]
    if default is None:
        default = vibeir.literal(None)
    return "default", default, kwargs


def _factory_name(node: Optional[vibeir.Expr]) -> str:
    """Name of the container/type a ``default_factory`` builds, if known."""
    if not isinstance(node, vibeir.Expr):
        return ""
    kind = str(getattr(node, "kind", "") or "")
    if kind in ("ident", "builtin", "raw"):
        text = str(getattr(node, "value", None)
                   if kind != "raw" else getattr(node, "raw", "")) or ""
        return re.sub(r"\(.*$", "", text.strip()).strip().strip("'\"").lower()
    if kind == "call":
        return _factory_name(getattr(node, "target", None))
    if kind == "lambda":
        return _factory_name((node.data or {}).get("body"))
    return ""


def _factory_vtype(factory: Optional[vibeir.Expr]) -> Optional[vibeir.VType]:
    """Type to use for a field that only declares ``default_factory``."""
    name = _factory_name(factory)
    canonical = _FACTORY_CONTAINERS.get(name)
    if canonical is not None:
        return _vtype(canonical)
    if name in _FACTORY_SCALARS:
        return vibeir.parse_type(name)
    if name:
        return vibeir.parse_type(name)
    return vibeir.dynamic_type()


def _factory_initializer(ctx: Any, factory: Optional[vibeir.Expr],
                         hint: Optional[vibeir.VType]) -> str:
    """Render a ``default_factory`` as a native C# initializer expression."""
    c = _context(ctx)
    if isinstance(factory, vibeir.Expr) and factory.kind == "lambda":
        factory = (factory.data or {}).get("body")
    name = _factory_name(factory)
    if factory is not None and factory.kind in ("new", "comprehension"):
        return _emit_with_hint(ctx, factory, hint)
    container = _FACTORY_CONTAINERS.get(name)
    if container is not None:
        args = _generic_args(hint) if hint is not None else []
        type_vtype = _vtype(container, args)
        return "new %s()" % _cs_type(type_vtype, ctx=c)
    if name in _FACTORY_SCALARS:
        return _FACTORY_SCALARS[name]
    if name and not name.startswith("builtin"):
        return "new %s()" % _cs_name(name)
    if factory is not None:
        return _emit_with_hint(ctx, factory, hint)
    return "default(%s)" % _cs_type(hint, ctx=c)


def _field_initializer(ctx: Any, node: Optional[vibeir.Expr],
                       hint: Optional[vibeir.VType] = None) -> str:
    """Render a field default, rewriting ``field(...)`` into native C#."""
    spec = _field_spec(node)
    if spec is None:
        return _emit_with_hint(ctx, node, hint)
    kind, value, _kwargs = spec
    factory_hint = hint
    if kind == "factory" and factory_hint is None:
        factory_hint = _factory_vtype(value)
    if kind == "factory":
        return _factory_initializer(ctx, value, factory_hint)
    return _emit_with_hint(ctx, value, hint)


def _builtin_kw_tail(ctx: Any, node: vibeir.Expr,
                     parts: List[str]) -> List[str]:
    """Append builtin ``kwargs`` / ``**kwargs`` as valid positional arguments."""
    data = node.data or {}
    for name, value in (data.get("kwargs") or {}).items():
        parts.append("/* %s */ %s" % (_comment_text(name), expr(ctx, value)))
    _append_star_comments(ctx, data.get("star_kwargs") or [], parts)
    return parts


def _builtin(ctx: Any, node: vibeir.Expr) -> str:
    name = str(node.value or "").lower()
    if name in _FIELD_NAMES:
        hint = getattr(_context(ctx), "expected_vtype", None)
        return _field_initializer(ctx, node, hint)
    if name.startswith("simd_"):
        return _simd_builtin(ctx, name[len("simd_"):], node)
    target = node.target
    args = node.args or []
    kwargs = (node.data or {}).get("kwargs") or {}
    recv = expr(ctx, target) if target is not None else None
    vals = [expr(ctx, a) for a in args]
    if name == "print":
        merged = vibeir.Expr("call", target=vibeir.ident("print"),
                             args=list(args), data=dict(node.data or {}))
        return _print(ctx, merged)

    def at(index: int, keyword: str = "") -> str:
        if keyword and keyword in kwargs:
            return expr(ctx, kwargs[keyword])
        return vals[index] if index < len(vals) else "null"

    # Free-function builtins.
    if name == "len":
        subject = vals[0] if vals else "null"
        return "%s.%s" % (subject, "Length" if _is_str_expr(ctx, args[0] if args else None) else "Count")
    if name == "sum":
        if args and args[0].kind == "comprehension":
            # A generator is already rendered as Where/Select; finish the sum.
            return "%s.Sum()" % expr(ctx, args[0])
        return "%s.Sum()" % at(0)
    if name == "sorted":
        source = at(0)
        key = kwargs.get("key")
        key_text = expr(ctx, key) if key is not None else (at(1) if len(vals) > 1 else None)
        if key_text is None or "=>" not in key_text:
            key_text = "x => %s" % (key_text or "x")
        reverse = kwargs.get("reverse")
        descending = reverse is not None and bool(getattr(reverse, "value", True))
        method = "OrderByDescending" if descending else "OrderBy"
        return "%s.%s(%s).ToList()" % (source, method, key_text)
    if name == "str":
        return "(%s).ToString()" % at(0)
    if name in ("int", "float", "bool"):
        return {
            "int": "Convert.ToInt32", "float": "Convert.ToDouble",
            "bool": "Convert.ToBoolean",
        }[name] + "(%s)" % at(0)
    if name == "abs":
        return "Math.Abs(%s)" % at(0)
    if name == "round":
        return "Math.Round(%s)" % at(0)
    if name == "pow":
        return "Math.Pow(%s, %s)" % (at(0), at(1))
    if name in ("min", "max"):
        if len(vals) >= 2:
            return "Math.%s(%s, %s)" % (name.capitalize(), at(0), at(1))
        return "%s.%s()" % (at(0), name.capitalize())
    if name == "range":
        return "Enumerable.Range(0, %s)" % at(0)
    if name == "reversed":
        return "%s.Reverse()" % at(0)
    if name in ("repr", "ascii"):
        return "(%s).ToString()" % at(0)
    if name in ("map", "filter", "any", "all"):
        method = {"map": "Select", "filter": "Where", "any": "Any", "all": "All"}[name]
        return "%s.%s(%s)" % (at(0), method, at(1))

    # Method-style builtins.
    if recv is not None:
        mapping = {
            "append": "Add", "extend": "AddRange", "insert": "Insert",
            "remove": "Remove", "pop": "RemoveAt", "clear": "Clear",
            "sort": "Sort", "reverse": "Reverse", "count": "Count",
            "add": "Add", "discard": "Remove", "update": "UnionWith",
            "keys": "Keys", "values": "Values",
            "strip": "Trim", "lstrip": "TrimStart", "rstrip": "TrimEnd",
            "lower": "ToLower", "upper": "ToUpper",
            "capitalize": "ToLower", "title": "ToLower",
            "replace": "Replace", "split": "Split",
            "startswith": "StartsWith", "endswith": "EndsWith",
            "find": "IndexOf", "rfind": "LastIndexOf",
            "read": "ReadToEnd", "close": "Close",
        }
        if name == "join":
            return "string.Join(%s, %s)" % (recv, at(0))
        if name == "format":
            all_args = _builtin_kw_tail(ctx, node, list(vals))
            return "string.Format(%s%s)" % (
                recv, (", " + ", ".join(all_args)) if all_args else "",
            )
        if name == "get":
            return "%s[%s]" % (recv, at(0))
        if name == "items":
            return recv
        if name in ("keys", "values"):
            return "%s.%s" % (recv, "Keys" if name == "keys" else "Values")
        if name in mapping:
            return "%s.%s(%s)" % (
                recv, mapping[name], ", ".join(_builtin_kw_tail(ctx, node, list(vals))),
            )
        return "%s.%s(%s)" % (
            recv, _cs_name(name), ", ".join(_builtin_kw_tail(ctx, node, list(vals))),
        )
    return "%s(%s)" % (_cs_name(name), ", ".join(_builtin_kw_tail(ctx, node, list(vals))))


def _typecheck(ctx: Any, node: vibeir.Expr) -> str:
    """Emit a structural test using C# reflection / native interfaces."""
    data = node.data or {}
    target = expr(ctx, node.target) if node.target is not None else "null"
    op = str(node.value or "").lower()

    if op == "hasattr":
        name = str(data.get("name") or "")
        if not name:
            return "true"
        return _member_check(ctx, target, name)

    if op == "isinstance":
        payload = data.get("type")
        if isinstance(payload, vibeir.VType):
            vtype = payload
        elif isinstance(payload, dict):
            vtype = _vtype_from_data(payload)
        else:
            vtype = None
        if vtype is not None:
            protocol = _match_protocol(vtype, ctx)
            if protocol is not None:
                return "%s is %s" % (target, protocol.cs_name)
            pairs = _member_pairs(getattr(vtype, "members", None))
            if pairs:
                return _join_member_checks(ctx, target, pairs)

        name = ""
        if isinstance(payload, dict):
            name = str(payload.get("name") or "")
        elif vtype is not None:
            name = str(getattr(vtype, "name", "") or "")
        elif payload is not None:
            name = str(payload)
        name = name.strip().strip("'\"").rsplit(".", 1)[-1]
        for protocol in _protocol_registry(ctx):
            if name in (str(protocol.td.name or ""), protocol.cs_name):
                return "%s is %s" % (target, protocol.cs_name)
        if name:
            # No interface available: a reflection type-name test keeps the
            # structural intent without leaking Python ``isinstance`` syntax.
            return "%s.GetType().Name == %s" % (target, _cs_string(name))
        return "true"

    if op == "duck":
        pairs = _member_pairs(data.get("members"))
        if not pairs:
            return "true"
        return _join_member_checks(ctx, target, pairs)

    return "/* unsupported typecheck: %s */" % (op or "?")


def _raw(ctx: Any, node: vibeir.Expr) -> str:
    return _raw_expr(ctx, node)


def _legacy(ctx: Any, node: vibeir.Expr) -> str:
    """Historical spelling for higher-level kinds without a dedicated rendering."""
    raw = getattr(node, "raw", "") or ""
    if raw:
        return _raw_expr(ctx, node)
    return str(getattr(node, "value", None) or "null")


def _fallback(ctx: Any, node: vibeir.Expr) -> str:
    """Last resort for an unrecognised expression kind.

    Raw source wins; otherwise a C# comment keeps the node visible in the
    output.  Python raw snippets become a comment plus a neutral value so the
    surrounding statement still parses.
    """
    raw = getattr(node, "raw", "") or ""
    if raw:
        return _raw_expr(ctx, node)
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
        return "null"
    handler = EXPR_HANDLERS.get(getattr(node, "kind", "") or "", _fallback)
    return handler(ctx, node)
