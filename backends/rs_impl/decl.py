"""Function and type-declaration handling for the Rust backend."""
from __future__ import annotations

import re
from typing import Any, List, Optional

import vibeir

from .expr import (
    _after,
    _before,
    _canon,
    _comment_lines,
    _context,
    _default_init,
    _duck_plan,
    _escape_text,
    _field_init,
    _field_target_name,
    _format_parts,
    _impl_return_vtype,
    _indent,
    _infer_expr_vtype,
    _infer_return_vtype,
    _infer_vtype,
    _inline_suffix,
    _iter_stmts,
    _needs_mut_self,
    _rust_name,
    _rust_type,
    _synthesized_fields,
    _void_type,
    expr,
)
from .stmt import block


def _function_receiver(fn: vibeir.Function, in_type: bool) -> str:
    receiver = fn.receiver or ""
    if not receiver and in_type and (fn.params or []):
        if str(fn.params[0].name) in ("self", "cls"):
            receiver = str(fn.params[0].name)
    return receiver


# ---------------------------------------------------------------------------
# Decorators (Phase 2 IR extension)
#
# A decorator is source-level metadata, not a Rust attribute.  It is rendered
# as a short comment so the information survives without leaking Python
# ``@name(...)`` syntax into generated code.  Legacy frontends already store
# decorators as comments; those are recognised and never emitted twice.
# ---------------------------------------------------------------------------

_DECORATOR_NOTES = {
    "runtime_checkable": "runtime-checkable",
    "abstractmethod": "abstract method",
    "property": "property accessor",
    "setter": "property setter",
    "final": "final",
}


def _decorator_name(dec: Any) -> str:
    if isinstance(dec, str):
        raw = dec
    elif isinstance(dec, dict):
        raw = str(dec.get("name") or dec.get("value") or dec.get("text") or "")
    else:
        raw = str(
            getattr(dec, "name", None) or getattr(dec, "value", None)
            or getattr(dec, "text", None) or getattr(dec, "raw", None) or ""
        )
    raw = raw.strip().lstrip("@").strip()
    raw = re.split(r"[\s(\[{]", raw, maxsplit=1)[0].strip()
    return raw.rsplit(".", 1)[-1].strip()


def _decorator_lines(comments: Any, decorators: Any, level: int) -> List[str]:
    seen = set()
    for cmt in comments or []:
        text = str(getattr(cmt, "text", cmt) or "").strip()
        if text.startswith("@"):
            seen.add(_decorator_name(text))
    lines: List[str] = []
    for dec in decorators or []:
        name = _decorator_name(dec)
        if not name or name in seen:
            continue
        seen.add(name)
        note = _DECORATOR_NOTES.get(name, "@" + name)
        lines.append("%s// %s" % (_indent(level), note))
    return lines


def function(
    ctx: Any,
    fn: vibeir.Function,
    level: int,
    receiver: bool = False,
    declaration_only: bool = False,
    in_type: bool = False,
    force_unit_return: bool = False,
    trait_item: bool = False,
) -> List[str]:
    comments = fn.comments or []
    lines = _before(comments, level)
    lines.extend(_decorator_lines(comments, getattr(fn, "decorators", None), level))
    ind = _indent(level)
    visibility = (fn.visibility or "").lower()
    # Trait method declarations carry no visibility qualifier in Rust.
    prefix = "" if (trait_item or "private" in visibility) else "pub "
    if fn.is_async and not trait_item:
        prefix += "async "

    recv_name = _function_receiver(fn, in_type)
    plan = _duck_plan(ctx, fn)
    is_entry = bool(fn.is_entry) or (bool(fn.is_top_level) and str(fn.name) == "main")
    is_ctor = in_type and bool(fn.is_constructor)

    # A missing annotation must not turn a value-returning Python function into
    # a Rust function returning ``()``.  Infer only for emitted bodies: main(),
    # constructors and trait declarations keep their declared shape.
    return_vtype = fn.return_type
    if (fn.return_type is None and not declaration_only
            and not is_entry and not is_ctor):
        return_vtype = _infer_return_vtype(ctx, fn)
    if declaration_only and return_vtype is None:
        # Trait/protocol stubs have no body to infer from; their concrete
        # implementations are the next best source of return-type information.
        return_vtype = _impl_return_vtype(ctx, fn.name)

    if is_entry:
        emitted_name = "main"
        tail = ""
    elif is_ctor:
        emitted_name = "new"
        tail = " -> Self"
    else:
        emitted_name = _rust_name(fn.name)
        if declaration_only and force_unit_return and _void_type(fn.return_type):
            # Protocol method signatures always state their return type.
            tail = " -> ()"
        elif return_vtype is not None and _canon(return_vtype) != "void":
            tail = " -> " + _rust_type(return_vtype)
        else:
            tail = ""

    params: List[str] = []
    if receiver and not is_ctor and not is_entry:
        params.append("&mut self" if _needs_mut_self(fn) else "&self")
    for index, param in enumerate(fn.params or []):
        if recv_name and str(param.name) == recv_name:
            continue
        if str(param.name) in ("self", "cls") and in_type:
            continue
        generic = plan["param_types"].get(index)
        spelling = "%s: %s" % (
            _rust_name(param.name),
            generic if generic else _rust_type(param.vtype),
        )
        if param.default is not None:
            # Rust has no default arguments; keep the expression visible.
            spelling += " /* default: %s */" % expr(ctx, param.default)
        params.append(spelling)

    generics = ("<%s>" % ", ".join(plan["generics"])) if plan["generics"] else ""
    parts = [prefix, "fn ", emitted_name, generics, "(", ", ".join(params), ")", tail]
    tail_marker = ";" if declaration_only else " {" + _inline_suffix(comments)
    lines.append(ind + "".join(parts) + tail_marker)

    if not declaration_only:
        c = _context(ctx)
        saved_fn = getattr(c, "current_fn", None) if c else None
        saved_vars = dict(getattr(c, "vars", {}) or {}) if c else {}
        saved_return = getattr(c, "return_vtype", None) if c else None
        if c is not None:
            c.current_fn = fn
            c.return_vtype = return_vtype
            for param in (fn.params or []):
                if param.name != recv_name and str(param.name) not in ("self", "cls"):
                    c.vars[str(param.name)] = param.vtype
        if is_ctor and in_type:
            td = c.current_type if c else None
            init = _constructor_init(ctx, td, fn, ind)
            body_lines = []
            for stmt in fn.body or []:
                if (stmt.kind == "assign" and stmt.target is not None
                        and _field_target_name(stmt.target)):
                    continue
                body_lines.extend(block(ctx, [stmt], level + 1))
            lines.extend(body_lines)
            lines.append("%s    %s" % (ind, init))
        else:
            lines.extend(block(ctx, fn.body, level + 1))
        if c is not None:
            c.current_fn = saved_fn
            c.return_vtype = saved_return
            c.vars = saved_vars
        lines.append(ind + "}")
    lines.extend(_after(comments, level))
    return lines


def _constructor_init(ctx: Any, td: Optional[vibeir.TypeDecl],
                      fn: vibeir.Function, ind: str) -> str:
    fields = _synthesized_fields(td) if td is not None else []
    assigned: dict = {}
    for stmt in _iter_stmts(fn.body):
        if stmt.kind != "assign" or stmt.target is None or stmt.expr is None:
            continue
        name = _field_target_name(stmt.target)
        if not name:
            continue
        if stmt.expr.kind == "ident" and str(stmt.expr.value) == name:
            assigned[name] = _rust_name(name)
        else:
            c = _context(ctx)
            saved = getattr(c, "expected_vtype", None) if c else None
            field = next((f for f in fields if str(f.name) == name), None)
            try:
                if c is not None and field is not None:
                    c.expected_vtype = field.vtype
                rendered = expr(ctx, stmt.expr)
            finally:
                if c is not None:
                    c.expected_vtype = saved
            assigned[name] = "%s: %s" % (_rust_name(name), rendered)
    pieces = []
    for field in fields:
        name = str(field.name)
        if name in assigned:
            pieces.append(assigned[name])
        else:
            pieces.append("%s: %s" % (_rust_name(name), _field_init(ctx, field)))
    return "Self { %s }" % ", ".join(pieces)


def _concat_operands(ctx: Any, node: Optional[vibeir.Expr]) -> Optional[List[vibeir.Expr]]:
    """Split a Python string-concatenation chain into its operands."""
    if node is None:
        return None
    if node.kind == "binary" and node.op == "+":
        left = _concat_operands(ctx, node.left)
        right = _concat_operands(ctx, node.right)
        if left is not None and right is not None:
            return left + right
        return None
    vtype = _infer_vtype(ctx, node) or _infer_expr_vtype(ctx, node)
    return [node] if _canon(vtype) == "str" else None


def _display_write(ctx: Any, node: Optional[vibeir.Expr]) -> str:
    """Render a Python string expression as one ``write!(f, ...)`` call.

    Literal pieces become format-string text and computed pieces become format
    arguments.  This keeps the generated ``Display`` impl a single, valid
    write instead of formatting a value twice (``write!(f, "{}", format!(...))``).
    """
    if node is None:
        return 'write!(f, "")'
    if node.kind == "fstring":
        fmt, values = _format_parts(ctx, node)
        if values:
            return "write!(f, %s, %s)" % (fmt, ", ".join(values))
        return "write!(f, %s)" % fmt
    operands = _concat_operands(ctx, node)
    if operands is not None:
        chunks = ['"']
        args: List[str] = []
        for operand in operands:
            if operand.kind == "literal" and isinstance(operand.value, str):
                chunks.append(_escape_text(operand.value, interpolation=True))
            else:
                chunks.append("{}")
                args.append(expr(ctx, operand))
        chunks.append('"')
        fmt = "".join(chunks)
        if args:
            return "write!(f, %s, %s)" % (fmt, ", ".join(args))
        return "write!(f, %s)" % fmt
    return 'write!(f, "{}", %s)' % expr(ctx, node)


def _display_stmts(ctx: Any, stmts: Optional[List[vibeir.Stmt]],
                   level: int) -> List[str]:
    """Emit a ``__str__`` body, turning value returns into ``write!`` calls."""
    out: List[str] = []
    ind = _indent(level)
    for stmt in stmts or []:
        if stmt.kind == "comment":
            for comment in (stmt.comments or []):
                out.extend(ind + line for line in _comment_lines(comment))
            continue
        if stmt.kind == "return":
            out.append(ind + (_display_write(ctx, stmt.expr) + ";"
                              if stmt.expr is not None else "return;"))
            continue
        if stmt.kind == "if":
            out.append("%sif %s {" % (ind, expr(ctx, stmt.cond) if stmt.cond else "true"))
            out.extend(_display_stmts(ctx, stmt.body, level + 1))
            if stmt.orelse:
                out.append("%s} else {" % ind)
                out.extend(_display_stmts(ctx, stmt.orelse, level + 1))
            out.append("%s}" % ind)
            continue
        if stmt.kind == "for":
            out.append("%sfor %s in %s {" % (
                ind, _rust_name(stmt.name), expr(ctx, stmt.expr),
            ))
            out.extend(_display_stmts(ctx, stmt.body, level + 1))
            out.append("%s}" % ind)
            continue
        if stmt.kind == "while":
            out.append("%swhile %s {" % (ind, expr(ctx, stmt.cond)))
            out.extend(_display_stmts(ctx, stmt.body, level + 1))
            out.append("%s}" % ind)
            continue
        if stmt.kind == "block":
            out.append("%s{" % ind)
            out.extend(_display_stmts(ctx, stmt.body, level + 1))
            out.append("%s}" % ind)
            continue
        out.extend(block(ctx, [stmt], level))
    return out


def _display_impl(ctx: Any, method: vibeir.Function, td: vibeir.TypeDecl,
                  level: int) -> List[str]:
    """Implement ``std::fmt::Display`` for a Python ``__str__`` method."""
    comments = method.comments or []
    ind = _indent(level)
    lines = _before(comments, level)
    lines.append("%simpl std::fmt::Display for %s {" % (ind, _rust_name(td.name)))
    lines.append("%s    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {%s" % (
        ind, _inline_suffix(comments),
    ))

    c = _context(ctx)
    saved_fn = getattr(c, "current_fn", None) if c else None
    saved_vars = dict(getattr(c, "vars", {}) or {}) if c else {}
    if c is not None:
        c.current_fn = method
        for param in (method.params or []):
            if str(param.name) not in ("self", "cls"):
                c.vars[str(param.name)] = param.vtype

    lines.extend(_display_stmts(ctx, method.body, level + 2))
    # ``write!`` itself returns fmt::Result; an explicit Ok(()) makes the
    # function valid for bodies with multiple (or no) returns.
    lines.append("%s        Ok(())" % ind)

    if c is not None:
        c.current_fn = saved_fn
        c.vars = saved_vars
    lines.append("%s    }" % ind)
    lines.append("%s}" % ind)
    lines.extend(_after(comments, level))
    return lines


def _protocol_attributes(td: vibeir.TypeDecl) -> List[tuple]:
    """``(name, vtype)`` pairs for every attribute requirement of *td*."""
    attributes = [
        (str(f.name), f.vtype) for f in (td.fields or [])
    ]
    # Some frontends keep structural attributes among ``methods`` as
    # ``Member(is_method=False)`` rather than in ``fields``.
    attributes.extend(
        (str(m.name), getattr(m, "vtype", None))
        for m in (td.methods or [])
        if getattr(m, "is_method", True) is False
    )
    return attributes


def _interface_decl(ctx: Any, td: vibeir.TypeDecl, level: int,
                    protocol: bool = False) -> List[str]:
    comments = td.comments or []
    source_comments = comments
    if protocol:
        # The Python spelling is a source detail; Rust spells it "trait".
        def rust_comment(text: str) -> str:
            text = re.sub(r"@runtime_checkable\b", "runtime-checkable", text)
            return re.sub(r"\bProtocol\b", "trait", text)

        comments = [
            vibeir.Comment(rust_comment(c.text), c.style, c.placement)
            for c in comments
        ]
    ind = _indent(level)
    lines = _before(comments, level)
    lines.extend(_decorator_lines(source_comments, getattr(td, "decorators", None), level))
    lines.append("%spub trait %s {%s" % (
        ind, _rust_name(td.name), _inline_suffix(comments),
    ))
    if protocol:
        # Traits cannot declare data fields, so attribute requirements become
        # accessor methods.  Implementations delegate them to their fields.
        for name, vtype in _protocol_attributes(td):
            lines.append("%s    fn %s(&self) -> %s;" % (
                ind, _rust_name(name), _rust_type(vtype),
            ))
    for method in td.methods or []:
        if getattr(method, "is_method", True) is False:
            continue  # attribute member spelled as a Member, not a Function
        has_self = bool(method.receiver) or (
            bool(method.params) and str(method.params[0].name) in ("self", "cls")
        )
        lines.extend(function(
            ctx, method, level + 1,
            receiver=has_self, declaration_only=True,
            force_unit_return=protocol, trait_item=protocol,
        ))
    lines.append("%s}" % ind)
    lines.extend(_after(comments, level))
    return lines


def _enum_decl(ctx: Any, td: vibeir.TypeDecl, level: int) -> List[str]:
    comments = td.comments or []
    ind = _indent(level)
    lines = _before(comments, level)
    lines.extend(_decorator_lines(comments, getattr(td, "decorators", None), level))
    lines.append("%spub enum %s {%s" % (
        ind, _rust_name(td.name), _inline_suffix(comments),
    ))
    for field in td.fields or []:
        vname = _rust_name(field.name)
        if field.vtype is None:
            lines.append("%s    %s," % (ind, vname))
        else:
            lines.append("%s    %s(%s)," % (ind, vname, _rust_type(field.vtype)))
    lines.append("%s}" % ind)
    lines.extend(_methods(ctx, td, level, ind, _rust_name(td.name)))
    lines.extend(_after(comments, level))
    return lines


def _methods(
    ctx: Any,
    td: vibeir.TypeDecl,
    level: int,
    ind: str,
    name: str,
) -> List[str]:
    if not td.methods:
        return []
    lines = ["", "%simpl %s {" % (ind, name)]
    for method in td.methods:
        if getattr(method, "is_method", True) is False or method.is_stringify:
            continue
        visibility = (method.visibility or "").lower()
        static = "static" in visibility
        recv_name = _function_receiver(method, True)
        has_self = bool(recv_name) or (
            bool(method.params) and str(method.params[0].name) in ("self", "cls")
        )
        receiver = (not static) and has_self
        lines.extend(function(ctx, method, level + 1, receiver=receiver, in_type=True))
    lines.append("%s}" % ind)
    for method in td.methods:
        if method.is_stringify:
            lines.append("")
            lines.extend(_display_impl(ctx, method, td, level))
    return lines


def _protocol_impls(ctx: Any, td: vibeir.TypeDecl) -> List[str]:
    """Emit ``impl Protocol for Type`` for a class that satisfies a protocol.

    Rust traits are nominal, so a Python class that happens to provide the
    protocol's members must state the implementation explicitly.  The trait
    methods simply delegate to the inherent methods already emitted for the
    class; inherent methods take precedence, so this cannot recurse.
    """
    c = _context(ctx)
    if c is None or (td.kind or "class").lower() != "class":
        return []
    own = {
        str(m.name): m for m in (td.methods or [])
        if getattr(m, "is_method", True)
    }
    own_fields = {str(f.name): f for f in _synthesized_fields(td)}
    lines: List[str] = []
    for protocol in (c.types or {}).values():
        if protocol is td or (protocol.kind or "").lower() != "protocol":
            continue
        required = [
            str(m.name) for m in (protocol.methods or [])
            if getattr(m, "is_method", True)
        ]
        attributes = _protocol_attributes(protocol)
        if (not required and not attributes):
            continue
        if any(name not in own for name in required):
            continue
        if any(name not in own_fields for name, _vtype in attributes):
            continue
        lines.append("")
        lines.append("impl %s for %s {" % (
            _rust_name(protocol.name), _rust_name(td.name),
        ))
        for name in required:
            method = own[name]
            params = [
                p for p in (method.params or [])
                if str(p.name) not in (method.receiver or "", "self", "cls")
            ]
            declared = ", ".join(
                "%s: %s" % (_rust_name(p.name), _rust_type(p.vtype))
                for p in params
            )
            ret = method.return_type or _impl_return_vtype(ctx, name)
            ret_text = (
                _rust_type(ret) if ret is not None and _canon(ret) != "void"
                else "()"
            )
            passed = ", ".join(_rust_name(p.name) for p in params)
            lines.append("    fn %s(&self%s) -> %s {" % (
                _rust_name(name), (", " + declared) if declared else "", ret_text,
            ))
            lines.append("        %s::%s(self%s)" % (
                _rust_name(td.name), _rust_name(name),
                (", " + passed) if passed else "",
            ))
            lines.append("    }")
        for name, vtype in attributes:
            hint = vtype if vtype is not None else own_fields[name].vtype
            lines.append("    fn %s(&self) -> %s {" % (
                _rust_name(name), _rust_type(hint),
            ))
            lines.append("        self.%s" % _rust_name(name))
            lines.append("    }")
        lines.append("}")
    return lines


def _struct_decl(ctx: Any, td: vibeir.TypeDecl, level: int) -> List[str]:
    comments = td.comments or []
    ind = _indent(level)
    name = _rust_name(td.name)
    lines = _before(comments, level)
    lines.extend(_decorator_lines(comments, getattr(td, "decorators", None), level))
    lines.append("%s#[derive(Clone, Debug)]" % ind)
    lines.append("%spub struct %s {%s" % (ind, name, _inline_suffix(comments)))
    fields = _synthesized_fields(td)
    for field in fields:
        lines.append("%s    pub %s: %s," % (
            ind, _rust_name(field.name), _rust_type(field.vtype),
        ))
    lines.append("%s}" % ind)
    c = _context(ctx)
    saved_fields = dict(getattr(c, "fields", {}) or {}) if c else {}
    saved_type = getattr(c, "current_type", None) if c else None
    if c is not None:
        c.fields = {str(p.name): p.vtype for p in fields}
        c.current_type = td
    lines.extend(_methods(ctx, td, level, ind, name))
    lines.extend(_protocol_impls(ctx, td))
    if c is not None:
        c.fields = saved_fields
        c.current_type = saved_type
    lines.extend(_after(comments, level))
    return lines


def type_decl(ctx: Any, td: vibeir.TypeDecl, level: int) -> List[str]:
    kind = (td.kind or "class").lower()
    match kind:
        case "interface":
            return _interface_decl(ctx, td, level)
        case "protocol":
            return _interface_decl(ctx, td, level, protocol=True)
        case "enum":
            return _enum_decl(ctx, td, level)
        case _:
            # class / struct / record -> Rust struct with a following impl block
            return _struct_decl(ctx, td, level)
