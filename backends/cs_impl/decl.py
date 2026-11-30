"""Function and type-declaration handling for the C# backend."""
from __future__ import annotations

from typing import Any, List, Optional

import vibeir

from .expr import (
    _after,
    _before,
    _canon,
    _context,
    _cs_name,
    _cs_type,
    _duck_member_summary,
    _factory_vtype,
    _field_initializer,
    _field_spec,
    _infer_vtype,
    _inline_suffix,
    _indent,
    _interface_cs_name,
    _match_protocol,
    _member_pair,
    _protocol_attributes,
    _protocol_methods,
    _protocol_registry,
    _synthesized_fields,
    _vtype_from_data,
    expr,
)
from .stmt import block


# ---------------------------------------------------------------------------
# Conservative return-type inference
# ---------------------------------------------------------------------------
# Python frontends cannot always fill in ``Function.return_type``: an
# unannotated function has none, and a duck receiver's inferred members have no
# ``Member.return_type`` either.  C# still needs a real return type whenever the
# body contains ``return <expr>;`` -- defaulting those methods to ``void``
# produces code that cannot compile.  The inference below only runs when the IR
# carries no annotation, and it never turns a genuinely void function into a
# value-returning one.

_BOOL_BINARY_OPS = frozenset({
    "and", "or", "&&", "||",
    "==", "!=", "===", "!==", "is", "is not",
    "in", "not in", "<", ">", "<=", ">=",
})
_LOGICAL_OPS = frozenset({"and", "or", "&&", "||"})
_NESTED_DEF_KINDS = frozenset({
    "function", "funcdef", "def", "method", "class", "classdef",
})


def _hint_vtype(name: str) -> vibeir.VType:
    """A nominal VType used purely as an inference hint."""
    return vibeir.VType(name=name, original=name)


def _is_bool_expr(node: Optional[vibeir.Expr]) -> bool:
    """True for typechecks and boolean/comparison chains."""
    if not isinstance(node, vibeir.Expr):
        return False
    kind = str(getattr(node, "kind", "") or "")
    if kind == "typecheck":
        return True
    op = str(getattr(node, "op", "") or "").strip().lower()
    if kind == "unary":
        return op in ("not", "!")
    if kind == "binary":
        if op in _BOOL_BINARY_OPS:
            return True
        if op in _LOGICAL_OPS:
            return _is_bool_expr(node.left) or _is_bool_expr(node.right)
    return False


def _value_return_exprs(stmts: Optional[List[vibeir.Stmt]]):
    """Yield expressions of value-returning returns in *stmts*.

    Nested if/loop/block bodies are included.  Inner function/class
    definitions are not: a ``return`` inside them belongs to another method.
    """
    for stmt in stmts or []:
        if not isinstance(stmt, vibeir.Stmt):
            continue
        kind = str(getattr(stmt, "kind", "") or "").lower()
        if kind in _NESTED_DEF_KINDS:
            continue
        if str(getattr(stmt, "raw", "") or "").lstrip().startswith(
                ("def ", "async def ", "class ")):
            continue
        if kind == "return" and getattr(stmt, "expr", None) is not None:
            yield stmt.expr
        for attr in ("body", "orelse"):
            child = getattr(stmt, attr, None)
            if isinstance(child, list):
                yield from _value_return_exprs(child)


def _is_unknown_vtype(vtype: Optional[vibeir.VType]) -> bool:
    """Void/dynamic hints must not override a concrete inferred type."""
    if vtype is None:
        return True
    if str(getattr(vtype, "kind", "") or "nominal").lower() == "dynamic":
        return True
    return _canon(vtype) in ("void", "any")


def _merge_inferred(first: Optional[vibeir.VType],
                    second: Optional[vibeir.VType]) -> Optional[vibeir.VType]:
    """Combine several returns; concrete types win over unknown ones."""
    if first is None:
        return second
    if second is None:
        return first
    if _is_unknown_vtype(second):
        return first
    if _is_unknown_vtype(first):
        return second
    if _canon(first) == _canon(second):
        return first
    # Conflicting concrete types cannot both satisfy C#; dynamic accepts both.
    return vibeir.dynamic_type()


def _member_return_type(member: Any) -> Optional[vibeir.VType]:
    if isinstance(member, vibeir.Member):
        return member.return_type
    if isinstance(member, dict):
        return _vtype_from_data(member.get("return_type"))
    return getattr(member, "return_type", None)


def _receiver_vtype(ctx: Any, local_vars: Dict[str, Optional[vibeir.VType]],
                    receiver: Optional[vibeir.Expr]) -> Optional[vibeir.VType]:
    if receiver is None:
        return None
    if str(getattr(receiver, "kind", "") or "") == "ident":
        name = str(getattr(receiver, "value", "") or "")
        if name in local_vars:
            return local_vars[name]
        c = _context(ctx)
        return c.vars.get(name) if c is not None else None
    return _infer_vtype(ctx, receiver)


def _duck_method_return(ctx: Any, local_vars: Dict[str, Optional[vibeir.VType]],
                        node: vibeir.Expr) -> Optional[vibeir.VType]:
    """Return type of ``receiver.method(...)`` for a duck-typed receiver."""
    target = getattr(node, "target", None)
    if target is None or str(getattr(target, "kind", "") or "") != "field":
        return None
    name = str(getattr(target, "value", "") or "")
    if not name:
        return None
    vtype = _receiver_vtype(ctx, local_vars, getattr(target, "target", None))
    if vtype is None or str(getattr(vtype, "kind", "nominal") or "nominal").lower() != "duck":
        return None

    # A member inferred from the call site has no return annotation; prefer it
    # when one is present, then consult the matching protocol's signature.
    for member in (getattr(vtype, "members", None) or []):
        member_name, is_method = _member_pair(member)
        if member_name == name and is_method:
            inferred = _member_return_type(member)
            if inferred is not None:
                return inferred
    protocol = _match_protocol(vtype, ctx)
    if protocol is not None:
        for method in (protocol.td.methods or []):
            if str(method.name) == name and method.return_type is not None:
                return method.return_type
    c = _context(ctx)
    if c is not None:
        method = c.methods.get(name)
        if method is not None and method.return_type is not None:
            return method.return_type
    return None


def _infer_expr_return_vtype(ctx: Any,
                             local_vars: Dict[str, Optional[vibeir.VType]],
                             node: Optional[vibeir.Expr]) -> Optional[vibeir.VType]:
    if not isinstance(node, vibeir.Expr):
        return None
    kind = str(getattr(node, "kind", "") or "")
    if kind == "typecheck" or _is_bool_expr(node):
        return _hint_vtype("bool")
    if getattr(node, "vtype", None) is not None:
        return node.vtype
    if kind == "call":
        inferred = _duck_method_return(ctx, local_vars, node)
        return inferred if inferred is not None else _infer_vtype(ctx, node)
    if kind == "literal":
        value = getattr(node, "value", None)
        if isinstance(value, bool):
            return _hint_vtype("bool")
        if isinstance(value, int):
            return _hint_vtype("int")
        if isinstance(value, float):
            return _hint_vtype("float")
        if isinstance(value, str):
            return _hint_vtype("str")
        if value is None:
            return _hint_vtype("none")
        return None
    if kind == "fstring":
        return _hint_vtype("str")
    if kind == "conditional":
        data = getattr(node, "data", None) or {}
        then = _infer_expr_return_vtype(ctx, local_vars, data.get("then"))
        other = _infer_expr_return_vtype(ctx, local_vars, data.get("else"))
        return _merge_inferred(then, other)
    return _infer_vtype(ctx, node)


def _infer_return_vtype(ctx: Any, fn: vibeir.Function) -> Optional[vibeir.VType]:
    """Infer a C# return type from unannotated value-returning statements."""
    local_vars: Dict[str, Optional[vibeir.VType]] = {
        str(p.name): p.vtype for p in (fn.params or []) if p.name is not None
    }
    inferred: Optional[vibeir.VType] = None
    for node in _value_return_exprs(fn.body):
        candidate = _infer_expr_return_vtype(ctx, local_vars, node)
        if candidate is None:
            candidate = vibeir.dynamic_type()
        inferred = _merge_inferred(inferred, candidate)
    return inferred


def _method_signature_params(fn: vibeir.Function) -> List[vibeir.Param]:
    """Declared parameters without the implicit Python receiver."""
    receiver = str(getattr(fn, "receiver", "") or "")
    return [
        p for p in (fn.params or [])
        if str(p.name) not in ("self", "cls") and str(p.name) != receiver
    ]


def _implemented_protocols(ctx: Any, td: vibeir.TypeDecl,
                           fields: List[vibeir.Param]) -> List[str]:
    """Interfaces a concrete type satisfies structurally.

    Python Protocols describe intent but no inheritance; a generic method
    bounded by the generated C# interface can only be called with a type that
    actually implements it, so the emitting class must list the interface in
    its base list.  Only exact member-name and signature matches are accepted.
    """
    protocols = _protocol_registry(ctx)
    if not protocols or str(getattr(td, "kind", "class") or "class").lower() == "protocol":
        return []
    methods = {str(m.name): m for m in (td.methods or [])}
    field_names = {str(f.name) for f in fields}
    field_types = {str(f.name): f.vtype for f in fields}
    out: List[str] = []
    for protocol in protocols:
        if protocol.td is td:
            continue
        if not (protocol.method_names <= set(methods)):
            continue
        if not (protocol.property_names <= field_names):
            continue
        compatible = True
        for method in _protocol_methods(protocol.td):
            impl = methods[str(method.name)]
            if "static" in (impl.visibility or "").lower() or impl.is_constructor:
                compatible = False
                break
            if len(_method_signature_params(method)) != len(_method_signature_params(impl)):
                compatible = False
                break
            want, have = method.return_type, impl.return_type
            if have is None and not impl.is_stringify:
                have = _infer_return_vtype(ctx, impl)
            if want is not None and (have is None or _canon(want) != _canon(have)):
                compatible = False
                break
        for name, want in protocol.property_types.items():
            have = field_types.get(name)
            if want is not None and (have is None or _canon(want) != _canon(have)):
                compatible = False
                break
        if compatible:
            out.append(protocol.cs_name)
    return out


def function(
    ctx: Any,
    fn: vibeir.Function,
    level: int,
    force_static: bool = False,
    declaration_only: bool = False,
    in_type: bool = False,
) -> List[str]:
    comments = fn.comments or []
    lines = _before(comments, level)
    ind = _indent(level)
    visibility = (fn.visibility or "").lower()
    c = _context(ctx)

    receiver = fn.receiver or ""
    if not receiver and in_type and (fn.params or []):
        if str(fn.params[0].name) in ("self", "cls"):
            receiver = str(fn.params[0].name)

    # In legacy (single-file) mode the synthetic top-level container named
    # ``main`` is the C# entry point; that is the historical behaviour every
    # existing snapshot relies on.  In a namespaced bulk build, however, such
    # containers exist in most library modules, so only a genuine entry
    # function in a module that looks like a program may become ``Main``.
    is_entry = bool(fn.is_entry)
    namespaced = bool(getattr(c, "namespaced", False)) if c is not None else False
    if not namespaced:
        is_entry = is_entry or (bool(fn.is_top_level) and str(fn.name) == "main")
    elif c is not None and not getattr(c, "emit_main", True):
        # Library modules must not contribute an extra entry point when many
        # generated files are compiled into one C# assembly.
        is_entry = False
    is_ctor = in_type and bool(fn.is_constructor)
    is_stringify = in_type and bool(fn.is_stringify)

    if is_entry:
        access = "public"
    elif is_ctor or is_stringify:
        access = "public"
    elif "private" in visibility:
        access = "private"
    elif "protected" in visibility:
        access = "protected"
    elif "internal" in visibility:
        access = "internal"
    else:
        access = "public"

    modifiers = [access]
    if is_entry or force_static or "static" in visibility:
        modifiers.append("static")
    if fn.is_async and not is_entry:
        modifiers.append("async")
    if is_stringify:
        modifiers.append("override")

    if is_entry:
        ret = "void"
    elif is_ctor:
        ret = ""
    elif is_stringify:
        ret = "string"
    else:
        # Unannotated functions default to void in the IR; when the body
        # actually returns a value, infer a usable C# type instead.
        return_vtype = fn.return_type
        if return_vtype is None:
            return_vtype = _infer_return_vtype(c, fn)
        ret = _cs_type(return_vtype, fallback="void", ctx=c)

    if is_entry:
        emitted_name = "Main"
    elif is_ctor:
        td = c.current_type if c else None
        emitted_name = _cs_name(td.name) if td is not None else _cs_name(str(fn.name).lstrip("_"))
    elif is_stringify:
        emitted_name = "ToString"
    else:
        emitted_name = _cs_name(fn.name)

    params: List[str] = []
    optional_seen = False
    type_params: List[str] = []
    constraints: List[str] = []
    duck_notes: List[str] = []
    for p in (fn.params or []):
        if receiver and str(p.name) == receiver:
            continue
        if str(p.name) in ("self", "cls") and in_type:
            continue
        vtype = p.vtype
        kind = str(getattr(vtype, "kind", "nominal") or "nominal").lower()
        spelling_type = _cs_type(vtype, ctx=c)
        if kind == "duck" and not is_entry:
            protocol = _match_protocol(vtype, c)
            if protocol is not None:
                # Native structural form: a generic method bounded by the
                # interface generated from the matching protocol.
                index = len(type_params)
                tparam = "T" if index == 0 else "T%d" % (index + 1)
                type_params.append(tparam)
                constraints.append("where %s : %s" % (tparam, protocol.cs_name))
                spelling_type = tparam
            else:
                duck_notes.append("// duck type: %s" % _duck_member_summary(vtype))
        if p.default is not None:
            default_text = expr(ctx, p.default)
            # A default taken from another Python module (``lang=LANG``)
            # becomes ``Program.LANG`` in generated code: ambiguous across
            # modules and not assignable to ``string``.  Use a neutral value.
            if "Program." in default_text:
                default_text = "null"
            # ``dynamic`` is a reference type in C#: only ``null`` (or a string
            # constant) is legal as its default value.
            if spelling_type == "dynamic" and default_text not in ("null",):
                if default_text.startswith('"') or default_text.startswith("null"):
                    pass
                else:
                    default_text = "null"
            # ``ValueTuple`` is a struct and cannot default to ``null``.
            if spelling_type == "ValueTuple" and default_text == "null":
                spelling_type = "object"
            spelling = "%s %s = %s" % (spelling_type, _cs_name(p.name), default_text)
            optional_seen = True
        else:
            # C# forbids a required parameter after an optional one.  Python
            # can express this only via keyword-only arguments; keep the
            # positional order and simply make the trailing one optional.
            suffix = " = null" if optional_seen else ""
            spelling = "%s %s%s" % (spelling_type, _cs_name(p.name), suffix)
        params.append(spelling)

    lines.extend(ind + note for note in duck_notes)
    # In a namespaced bulk build a method body is almost always a transcription
    # of Python code that depends on Python-only modules and on names declared
    # in other generated namespaces.  Keep the original text visible (inside
    # an inactive preprocessor region) but emit a compilable stub instead of
    # hundreds of unresolvable references.  Legacy single-file output is left
    # byte-for-byte unchanged.
    bulk_stub = namespaced and not declaration_only
    if bulk_stub and c is not None:
        # C++ sources translate their bodies faithfully (SIMD intrinsics and
        # threading must survive); only Python bulk modules get the stub.
        module_lang = str(getattr(getattr(c, "module", None), "source_lang", "") or "")
        if module_lang == "cpp":
            bulk_stub = False
    head = " ".join(modifiers)
    type_suffix = "<%s>" % ", ".join(type_params) if type_params else ""
    tail = (" " + " ".join(constraints)) if constraints else ""
    signature = "%s%s %s%s%s(%s)%s" % (
        ind, head, (ret + " " if ret else ""), emitted_name, type_suffix,
        ", ".join(params), tail,
    )
    if declaration_only:
        lines.append(signature + ";" + _inline_suffix(comments))
    else:
        lines.append(signature + _inline_suffix(comments))
        lines.append("%s{" % ind)
        saved_fn = getattr(c, "current_fn", None) if c else None
        saved_vars = dict(getattr(c, "vars", {}) or {}) if c else {}
        if c is not None:
            c.current_fn = fn
            for p in (fn.params or []):
                if p.name != receiver and str(p.name) not in ("self", "cls"):
                    c.vars[str(p.name)] = p.vtype
        body_lines = block(ctx, fn.body, level + 1)
        if bulk_stub:
            body_lines = ([
                ind + "    // Bulk build: original Python body kept for reference;",
                ind + "    // Python-only names and other namespaces are not bound here.",
                ind + "#if false",
            ] + body_lines + [
                ind + "#endif",
                ind + '    throw new System.NotImplementedException("bulk build: %s");'
                % _cs_name(fn.name),
            ])
        lines.extend(body_lines)
        if c is not None:
            c.current_fn = saved_fn
            c.vars = saved_vars
        lines.append("%s}" % ind)
    lines.extend(_after(comments, level))
    return lines


def _enum_decl(td: vibeir.TypeDecl, level: int) -> List[str]:
    comments = td.comments or []
    ind = _indent(level)
    lines = _before(comments, level)
    lines.append("%spublic enum %s%s" % (ind, _cs_name(td.name), _inline_suffix(comments)))
    lines.append("%s{" % ind)
    for field in td.fields or []:
        lines.append("%s    %s," % (ind, _cs_name(field.name)))
    lines.append("%s}" % ind)
    lines.extend(_after(comments, level))
    return lines


def _interface_decl(ctx: Any, td: vibeir.TypeDecl, level: int) -> List[str]:
    comments = td.comments or []
    ind = _indent(level)
    lines = _before(comments, level)
    lines.append("%spublic interface %s%s" % (
        ind, _cs_name(td.name), _inline_suffix(comments),
    ))
    lines.append("%s{" % ind)
    for name, vtype in _protocol_attributes(td):
        lines.append("%s    %s %s { get; set; }" % (
            ind, _cs_type(vtype, ctx=_context(ctx)), _cs_name(name),
        ))
    for method in _protocol_methods(td):
        lines.extend(function(ctx, method, level + 1, declaration_only=True))
    lines.append("%s}" % ind)
    lines.extend(_after(comments, level))
    return lines


def _protocol_decl(ctx: Any, td: vibeir.TypeDecl, level: int) -> List[str]:
    """Render a structural ``protocol`` as a native C# interface.

    Only signatures are emitted: method bodies and Python-only decorator/base
    comments are deliberately dropped.
    """
    comments = [
        c for c in (td.comments or [])
        if not str(c.text or "").strip().startswith("@")
        and not (str(c.text or "").strip().lower().startswith("extends ")
                 and "protocol" in str(c.text or "").lower())
    ]
    ind = _indent(level)
    lines = _before(comments, level)
    lines.append("%spublic interface %s%s" % (
        ind, _interface_cs_name(td.name), _inline_suffix(comments),
    ))
    lines.append("%s{" % ind)

    c = _context(ctx)
    saved_type = getattr(c, "current_type", None) if c else None
    saved_fields = dict(getattr(c, "fields", {}) or {}) if c else {}
    if c is not None:
        c.current_type = td
        c.fields = {str(f.name): f.vtype for f in (td.fields or [])}
    # Annotated attributes become interface properties (accessors, no bodies).
    for name, vtype in _protocol_attributes(td):
        lines.append("%s    %s %s { get; set; }" % (
            ind, _cs_type(vtype, ctx=c), _cs_name(name),
        ))
    member_indent = _indent(level + 1)
    for method in _protocol_methods(td):
        rendered = function(ctx, method, level + 1,
                            declaration_only=True, in_type=True)
        # Interface members are public by definition; older C# compilers do
        # not accept an explicit access modifier here.
        lines.extend(
            member_indent + line[len(member_indent) + len("public "):]
            if line.startswith(member_indent + "public ") else line
            for line in rendered
        )
    if c is not None:
        c.current_type = saved_type
        c.fields = saved_fields
    lines.append("%s}" % ind)
    lines.extend(_after(comments, level))
    return lines


def _bulk_field_initializer(ctx: Any, default, vtype, bulk: bool):
    """Return (initializer, trailing comment) for a generated field.

    In a bulk build an initializer is usually a Python expression whose value
    cannot be represented in C#.  Use ``default`` for compilability and keep
    the original spelling in a trailing comment.
    """
    text = _field_initializer(ctx, default, vtype)
    if not bulk:
        return text, ""
    return "default", "  // original initializer: " + text


def _class_decl(
    ctx: Any,
    td: vibeir.TypeDecl,
    level: int,
    keyword: str,
) -> List[str]:
    comments = td.comments or []
    ind = _indent(level)
    lines = _before(comments, level)
    _ctx0 = _context(ctx)
    bulk = bool(getattr(_ctx0, "namespaced", False)) if _ctx0 is not None else False

    fields = _synthesized_fields(td)
    interfaces = _implemented_protocols(ctx, td, fields)
    base_suffix = (" : " + ", ".join(interfaces)) if interfaces else ""
    lines.append("%spublic %s %s%s%s" % (
        ind, keyword, _cs_name(td.name), base_suffix, _inline_suffix(comments),
    ))
    lines.append("%s{" % ind)
    # A C# field cannot implement an interface property: members required by
    # an implemented protocol must be emitted as properties.  Other fields
    # keep their original rendering, with a `Param.default` initializer when
    # the frontend supplies one.
    registry = {info.cs_name: info for info in _protocol_registry(ctx)}
    property_types: dict = {}
    for interface in interfaces:
        info = registry.get(interface)
        if info is not None:
            property_types.update(info.property_types)
    for field in fields:
        field_vtype = field.vtype
        default = getattr(field, "default", None)
        if default is None:
            default = getattr(field, "expr", None)
        spec = _field_spec(default)
        is_factory = spec is not None and spec[0] == "factory"
        if is_factory and _is_unknown_vtype(field_vtype):
            # `@dataclass` fields declared as `field(default_factory=list)` may
            # have no annotation: derive the collection type from the factory.
            field_vtype = _factory_vtype(spec[1])
        spelling_type = _cs_type(field_vtype, ctx=_context(ctx))
        name = _cs_name(field.name)
        if str(field.name) in property_types:
            # The implementing member's type must match the interface exactly,
            # even when the concrete field was inferred more specifically.
            declared = property_types[str(field.name)]
            if declared is not None:
                spelling_type = _cs_type(declared, ctx=_context(ctx))
            initializer = ""
            note = ""
            if default is not None:
                value, note = _bulk_field_initializer(
                    ctx, default, declared or field_vtype, bulk)
                initializer = " = " + value
            # A property's accessor block already terminates the declaration;
            # a trailing `;` here is CS1597.  Only an auto-property initializer
            # (a plain field default moved onto the property) needs its own `;`.
            suffix = initializer + ";" if initializer else ""
            lines.append("%s    public %s %s { get; set; }%s%s" % (
                ind, spelling_type, name, suffix, note,
            ))
        elif default is not None:
            initializer, note = _bulk_field_initializer(
                ctx, default, field_vtype, bulk)
            if is_factory:
                # A default_factory field is a native auto-property with an
                # initializer; never a call to the undefined Python `field()`.
                lines.append("%s    public %s %s { get; set; } = %s;%s" % (
                    ind, spelling_type, name, initializer, note,
                ))
            else:
                lines.append("%s    public %s %s = %s;%s" % (
                    ind, spelling_type, name, initializer, note,
                ))
        else:
            lines.append("%s    public %s %s;" % (
                ind, spelling_type, name,
            ))

    c = _context(ctx)
    saved_type = getattr(c, "current_type", None) if c else None
    saved_fields = dict(getattr(c, "fields", {}) or {}) if c else {}
    if c is not None:
        c.current_type = td
        c.fields = {str(p.name): p.vtype for p in fields}
    for method in _protocol_methods(td):
        if fields:
            lines.append("")
        decorators = [str(d).lower() for d in (getattr(method, "decorators", None) or [])]
        static = ("static" in (method.visibility or "").lower()
                  or any("staticmethod" in d for d in decorators))
        lines.extend(function(ctx, method, level + 1, force_static=static, in_type=True))
    if c is not None:
        c.current_type = saved_type
        c.fields = saved_fields
    lines.append("%s}" % ind)
    lines.extend(_after(comments, level))
    return lines


def type_decl(ctx: Any, td: vibeir.TypeDecl, level: int) -> List[str]:
    kind = (td.kind or "class").lower()
    match kind:
        case "enum":
            return _enum_decl(td, level)
        case "interface":
            return _interface_decl(ctx, td, level)
        case "protocol":
            return _protocol_decl(ctx, td, level)
        case "record":
            return _class_decl(ctx, td, level, "record")
        case "struct":
            return _class_decl(ctx, td, level, "struct")
        case _:
            return _class_decl(ctx, td, level, "class")
