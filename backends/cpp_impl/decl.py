"""Function and type-declaration emitters for the C++ backend."""
from __future__ import annotations

import re
from typing import Any, Dict, Iterator, List, Optional

from . import (
    EmitContext,
    INDENT,
    vibeir,
    _comment_group,
    _inline_comment,
    _map_type,
    _NEW_ALIASES,
    _standalone_comments,
    with_ctx,
)
from .duck import (
    _decl_members,
    _is_decl_member,
    _is_duck,
    _is_dynamic,
    _iter_decl_members,
    _m_get,
    _member_names,
    _protocol_name,
    _requires_expr_inline,
    _requires_lines,
    _template_param_name,
)
from .expr import _elem_type, _emit_expr, _expr_cpp_type
from .infer import _infer_return_type
from .stmt import _emit_block


# ---------------------------------------------------------------------------
# Decorators (Phase 2 IR extension)
#
# Decorators are source-level metadata.  They are emitted as short C++ comments
# so the information survives without leaking Python ``@name(...)`` syntax.
# Legacy frontends store decorators as ordinary comments; those are recognised
# here and never emitted twice.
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
        lines.append(INDENT * level + "// " + note)
    return lines


# ---------------------------------------------------------------------------
# Member/type inference helpers (Python has no declared instance fields)
# ---------------------------------------------------------------------------

def _all_stmts(stmts: List[vibeir.Stmt]) -> Iterator[vibeir.Stmt]:
    """Yield every statement nested inside *stmts*."""
    for st in stmts or []:
        yield st
        yield from _all_stmts(st.body)
        yield from _all_stmts(st.orelse)


def _receiver_field(expr: Optional[vibeir.Expr], receiver: str) -> bool:
    return bool(
        expr is not None
        and expr.kind == "field"
        and expr.target is not None
        and expr.target.kind == "ident"
        and str(expr.target.value) == receiver
    )


def _expr_type(expr: Optional[vibeir.Expr], locals_: Dict[str, str],
               params: Dict[str, str], members: Dict[str, str]) -> str:
    """Infer a C++ type for *expr* from local declarations and params."""
    if not isinstance(expr, vibeir.Expr):
        return ""
    kind = expr.kind
    if kind == "literal":
        value = expr.value
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, str):
            return "std::string"
        if isinstance(value, int):
            return "int"
        if isinstance(value, float):
            return "double"
        return ""
    if kind == "ident":
        name = str(expr.value or "")
        return locals_.get(name, "") or params.get(name, "")
    if kind == "field":
        if _receiver_field(expr, locals_.get("__receiver__", "self")):
            return members.get(str(expr.value), "")
        return ""
    if kind == "new":
        value = str(expr.value or "")
        if value == "list":
            elem = ""
            if expr.args:
                elem = _expr_type(expr.args[0], locals_, params, members)
            return "std::vector<%s>" % (elem or "std::string")
        if value == "dict":
            return "std::map<std::string, std::string>"
        return _NEW_ALIASES.get(value.lower(), value)
    if kind == "fstring":
        return "std::string"
    if kind == "call":
        # ``Task(title, priority)`` is emitted as a plain call; a Capitalised
        # callee is the class being constructed, so use its name as the type.
        target = expr.target
        if target is not None and target.kind == "ident":
            name = str(target.value or "")
            if name[:1].isupper():
                return name
        return ""
    if kind == "builtin":
        name = str(expr.value or "")
        if name in ("str", "repr", "ascii", "format"):
            return "std::string"
        if name in ("len", "int", "bool"):
            return "int"
        if name == "float":
            return "double"
        if name == "sum":
            return "int"
    if kind == "conditional":
        return _expr_type(expr.data.get("then"), locals_, params, members)
    if kind == "binary":
        left = _expr_type(expr.left, locals_, params, members)
        right = _expr_type(expr.right, locals_, params, members)
        return left or right or ""
    return ""


def _local_append_elem_type(name: str, stmts: List[vibeir.Stmt],
                            locals_: Dict[str, str], params: Dict[str, str],
                            members: Dict[str, str]) -> str:
    """Infer an empty local list's element type from later ``.append()`` calls.

    Python's ``values = []`` carries no element type.  A later
    ``values.append(i + n)`` does, so use it when choosing the C++
    ``std::vector<T>`` element type (otherwise the vector silently becomes
    ``std::vector<std::string>`` and the pushed integers fail to compile).
    """
    for st in _all_stmts(stmts):
        if st.kind != "expr" or st.expr is None or st.expr.kind != "builtin":
            continue
        call = st.expr
        if str(call.value or "") != "append" or not call.args:
            continue
        target = call.target
        if (target is None or target.kind != "ident"
                or str(target.value or "") != name):
            continue
        found = _expr_type(call.args[0], locals_, params, members)
        if found:
            return found
    return ""


def _local_types(fn: vibeir.Function, members: Optional[Dict[str, str]] = None,
                 ctx: Any = None) -> Dict[str, str]:
    """Collect parameter/local-variable C++ types for one function."""
    members = members or {}
    # Seed with module-level constant types so identifiers resolved at file
    # scope keep their C++ spelling inside functions and methods.
    types: Dict[str, str] = dict(getattr(ctx, "types", None) or {}) if ctx else {}
    params: Dict[str, str] = {}
    for p in fn.params or []:
        if p.vtype is not None:
            mapped = _map_type(p.vtype, default="")
            if mapped and mapped != "auto":
                params[p.name] = mapped
                types[p.name] = mapped
    types["__receiver__"] = fn.receiver or "self"

    # Register loop variables first so an empty list's later
    # ``.append(loop_var + ...)`` can be typed against them.
    for st in _all_stmts(fn.body):
        if st.kind == "for":
            element = _elem_type(_expr_type(st.expr, types, params, members))
            if element:
                types[st.name] = element

    for st in _all_stmts(fn.body):
        if st.kind == "var":
            if st.vtype is not None:
                mapped = _map_type(st.vtype, default="")
                if mapped and mapped != "auto":
                    types[st.name] = mapped
                    continue
            if st.expr is not None and st.name not in types:
                inferred = _expr_type(st.expr, types, params, members)
                empty_list = (
                    getattr(st.expr, "kind", "") == "new"
                    and str(getattr(st.expr, "value", "") or "").lower() == "list"
                    and not (getattr(st.expr, "args", None) or [])
                )
                if empty_list:
                    # _expr_type() defaults an empty list to vector<string>;
                    # a later .append() is a much better element-type hint.
                    elem = _local_append_elem_type(
                        st.name, fn.body, types, params, members)
                    if elem:
                        inferred = "std::vector<%s>" % elem
                if inferred:
                    types[st.name] = inferred
    return types


def _append_elem_type(td: vibeir.TypeDecl, field_name: str, receiver: str,
                      members: Dict[str, str]) -> str:
    """Find the element type of a list field from ``.append(...)`` usage."""
    for method in td.methods or []:
        recv = method.receiver or receiver
        locals_ = _local_types(method, members)
        params = {p.name: _map_type(p.vtype, default="")
                  for p in method.params or [] if p.vtype is not None}
        for st in _all_stmts(method.body):
            call = st.expr
            if st.kind != "expr" or call is None or call.kind != "builtin":
                continue
            if call.value != "append" or not call.args:
                continue
            if _receiver_field(call.target, recv) and str(call.target.value) == field_name:
                found = _expr_type(call.args[0], locals_, params, members)
                if found:
                    return found
    return ""


def _infer_member_types(td: vibeir.TypeDecl) -> Dict[str, str]:
    """Infer instance-field types from class annotations and __init__."""
    members: Dict[str, str] = {}
    for f in td.fields or []:
        fname = str(_m_get(f, "name", "") or "")
        if not fname:
            continue
        vt = _m_get(f, "vtype", None)
        default = _m_get(f, "default", None)
        if vt is not None:
            mapped = _map_type(vt, default="")
            if mapped and mapped != "auto":
                members[fname] = mapped
        elif default is not None:
            # A class-level value may arrive without an annotation; its
            # initializer still determines the emitted member type.
            inferred = _expr_cpp_type(default)
            if inferred and inferred != "auto":
                members[fname] = inferred

    for method in td.methods or []:
        if not method.is_constructor:
            continue
        receiver = method.receiver or "self"
        params = {p.name: _map_type(p.vtype, default="")
                  for p in method.params or [] if p.vtype is not None}
        locals_ = _local_types(method, members)
        for st in _all_stmts(method.body):
            if st.kind != "assign" or not _receiver_field(st.target, receiver):
                continue
            name = str(st.target.value)
            inferred = ""
            annotation = getattr(st, "vtype", None)
            if annotation is not None:
                mapped = _map_type(annotation, default="")
                if mapped and mapped != "auto":
                    inferred = mapped
            if not inferred and st.expr is not None:
                if st.expr.kind == "new" and str(st.expr.value or "") == "list":
                    elem = ""
                    if st.expr.args:
                        elem = _expr_type(st.expr.args[0], locals_, params, members)
                    if not elem:
                        elem = _append_elem_type(td, name, receiver, members)
                    inferred = "std::vector<%s>" % (elem or "std::string")
                else:
                    inferred = _expr_type(st.expr, locals_, params, members)
            if inferred:
                members[name] = inferred
    return members


# ---------------------------------------------------------------------------
# Function emission
# ---------------------------------------------------------------------------

def _emit_function(fn: vibeir.Function, level: int = 0, ctx=None,
                   class_name: str = "") -> List[str]:
    pad = INDENT * level
    # The synthetic top-level container named "main" and a genuine is_entry
    # function are the program entry point: C++ needs `int main()` returning a
    # status code.  Other (including void) functions are left untouched.
    is_entry = bool(fn.is_entry) or (fn.is_top_level and str(fn.name) == "main")

    member_types = (ctx.member_types if ctx and ctx.member_types else {})
    receiver = getattr(fn, "receiver", "") or ""
    known_protocols = (getattr(ctx, "protocol_names", None) or set()) if ctx else set()

    # A duck-typed parameter becomes a constrained template parameter.  A
    # known protocol uses its generated C++20 concept; an inferred structural
    # type (name "any") uses an inline requires-expression over its members.
    template_entries: List[str] = []
    duck_constraints: List[str] = []
    duck_params: Dict[str, str] = {}
    for p in fn.params or []:
        if receiver and str(p.name) == receiver:
            continue
        if not _is_duck(p.vtype):
            continue
        tname = _template_param_name(len(duck_params))
        duck_params[str(p.name)] = tname
        concept = _protocol_name(p.vtype.name)
        if concept and (concept in known_protocols or not known_protocols):
            template_entries.append("%s %s" % (concept, tname))
        else:
            template_entries.append("typename %s" % tname)
            duck_constraints.append(
                _requires_expr_inline(getattr(p.vtype, "members", None) or [], tname)
            )

    local_types = _local_types(fn, member_types, ctx=ctx)
    fn_ctx = with_ctx(
        ctx,
        receiver=receiver,
        function=fn,
        class_name=class_name or (ctx.class_name if ctx else ""),
        level=level + 1,
        types=local_types,
        member_types=member_types,
        expected_type="",
        duck_params=duck_params,
    )
    # The lightweight _expr_type() inference used by _local_types() does not
    # understand comprehensions, sorted(), dict literals or min()/max().
    # Type those locals with the full expression helper so downstream member
    # access (``item.count``), indexing (``counts[0]``) and f-string
    # interpolation know the real element type instead of silently using auto.
    for st in _all_stmts(fn.body):
        if (st.kind == "var" and st.expr is not None
                and st.name not in local_types):
            inferred = _expr_cpp_type(st.expr, fn_ctx)
            if inferred and inferred != "auto":
                local_types[st.name] = inferred

    params: List[str] = []
    for p in fn.params or []:
        if receiver and str(p.name) == receiver:
            continue  # methods skip the implicit first parameter
        param_name = str(p.name)
        if param_name in duck_params:
            text = "%s %s" % (duck_params[param_name], p.name)
        else:
            text = "%s %s" % (_map_type(p.vtype), p.name)
        if p.default is not None:
            text += " = %s" % _emit_expr(p.default, fn_ctx)
        params.append(text)
    param_text = ", ".join(params)

    dynamic_params = [
        str(p.name) for p in fn.params or []
        if _is_dynamic(p.vtype) and str(p.name) != receiver
    ]

    # An unannotated function must not silently become ``void`` when its body
    # actually returns a value.  Inference is deliberately conservative and is
    # never applied to declared return types (including a genuine ``void``) or
    # to the synthetic ``int main()`` handled above.
    inferred_return = fn.return_type is None
    needs_auto_note = False
    if inferred_return:
        ret, needs_auto_note = _infer_return_type(fn, fn_ctx)
    else:
        ret = _map_type(fn.return_type, default="void")

    if is_entry:
        header = "%sint main(%s) {" % (pad, param_text)
    elif fn.is_constructor and class_name:
        header = "%s%s(%s) {" % (pad, class_name, param_text)
    elif fn.is_stringify:
        header = "%sstd::string to_string() const {" % pad
    else:
        header = "%s%s %s(%s) {" % (pad, ret, fn.name, param_text)

    inline = [_inline_comment(c) for c in _comment_group(fn.comments, "inline")]
    if inline:
        header += " " + " ".join(inline)

    body_lines = _emit_block(fn.body, level + 1, fn_ctx)
    if is_entry:
        last = fn.body[-1] if fn.body else None
        has_trailing_return = (
            last is not None and last.kind == "return" and last.expr is not None
        )
        if not has_trailing_return:
            body_lines.append("%sreturn 0;" % (INDENT * (level + 1)))

    lines = _standalone_comments(fn.comments, "before", level)
    lines.extend(_decorator_lines(fn.comments, getattr(fn, "decorators", None), level))
    if (inferred_return and needs_auto_note
            and not is_entry and not fn.is_constructor and not fn.is_stringify):
        lines.append("%s// return type inferred as auto (expression type unknown)" % pad)
    if template_entries:
        lines.append("%stemplate<%s>" % (pad, ", ".join(template_entries)))
        if duck_constraints:
            lines.append("%srequires %s" % (pad, " && ".join(duck_constraints)))
    for name in dynamic_params:
        lines.append("%s// %s: dynamic value (std::any, unconstrained)" % (pad, name))
    if _is_dynamic(fn.return_type):
        lines.append("%s// return: dynamic value (std::any, unconstrained)" % pad)
    lines.append(header)
    lines.extend(body_lines)
    lines.append("%s}" % pad)
    lines.extend(_standalone_comments(fn.comments, "after", level))
    return lines


# ---------------------------------------------------------------------------
# Type declaration emission
# ---------------------------------------------------------------------------

def _emit_type(td: vibeir.TypeDecl, level: int = 0, ctx=None) -> List[str]:
    pad = INDENT * level
    inner = INDENT * (level + 1)

    lines = _standalone_comments(td.comments, "before", level)
    lines.extend(_decorator_lines(td.comments, getattr(td, "decorators", None), level))
    inline = [_inline_comment(c) for c in _comment_group(td.comments, "inline")]

    if td.kind == "enum":
        header = "%senum %s {" % (pad, td.name)
        if inline:
            header += " " + " ".join(inline)
        lines.append(header)
        fields = td.fields or []
        for i, f in enumerate(fields):
            comma = "," if i < len(fields) - 1 else ""
            lines.append("%s%s%s" % (inner, f.name, comma))
        lines.append("%s};" % pad)
        lines.extend(_standalone_comments(td.comments, "after", level))
        return lines

    if td.kind == "protocol":
        # A protocol is a structural contract, not a class: emit a C++20
        # concept whose requires-expression lists the required members.
        concept_lines = _requires_lines(
            _decl_members(td), pad, "T", "t",
            prefix="concept %s = " % td.name,
        )
        if inline:
            concept_lines[0] += " " + " ".join(inline)
        lines.append("%stemplate<typename T>" % pad)
        lines.extend(concept_lines)
        lines.extend(_standalone_comments(td.comments, "after", level))
        return lines

    keyword = "struct" if td.kind in ("struct", "record") else "class"
    # Python has no visibility modifiers: expose the members so generated
    # classes are usable from main().
    default_visibility = "public"

    header = "%s%s %s {" % (pad, keyword, td.name)
    if inline:
        header += " " + " ".join(inline)
    lines.append(header)

    member_types = _infer_member_types(td)
    type_ctx = with_ctx(ctx, class_name=td.name, member_types=member_types)
    current_visibility = None

    def ensure_visibility(vis: str) -> None:
        nonlocal current_visibility
        if vis != current_visibility:
            lines.append("%s%s:" % (inner, vis))
            current_visibility = vis

    member_pad = inner + INDENT

    def initializer(field, mapped: str) -> str:
        """Native ``= value`` clause for a class-level field default."""
        default = _m_get(field, "default", None)
        if default is None:
            return ""
        child = with_ctx(type_ctx, level=level + 2, expected_type=mapped)
        text = _emit_expr(default, child)
        return " = " + text if text else ""

    declared = set()
    for f in td.fields or []:
        if _is_decl_member(f) and _m_get(f, "is_method", False):
            continue
        fname = str(_m_get(f, "name", "") or "")
        if not fname or fname in declared:
            continue
        vis = str(_m_get(f, "visibility", None) or default_visibility)
        ensure_visibility(vis)
        vt = _m_get(f, "vtype", None)
        mapped = _map_type(vt, default="") if vt is not None else ""
        value = initializer(f, mapped)
        if _is_duck(vt):
            # No nominal type exists for an inferred structural contract.
            names = _member_names(_m_get(vt, "members", None) or [])
            note = " // duck field: " + ", ".join(names) if names else " // duck field"
            lines.append("%sstd::any %s%s;%s" % (member_pad, fname, value, note))
        elif _is_dynamic(vt):
            lines.append("%sstd::any %s%s; // dynamic value (unconstrained)" % (
                member_pad, fname, value))
        else:
            lines.append("%s%s %s%s;" % (
                member_pad, mapped or "std::string", fname, value))
        declared.add(fname)
    for member in _iter_decl_members(td):
        if _m_get(member, "is_method", False):
            continue
        fname = str(_m_get(member, "name", "") or "")
        if not fname or fname in declared:
            continue
        ensure_visibility(default_visibility)
        vt = _m_get(member, "vtype", None)
        mapped = _map_type(vt, default="") if vt is not None else ""
        lines.append("%s%s %s%s;" % (
            member_pad, mapped or "std::string", fname,
            initializer(member, mapped)))
        declared.add(fname)
    for name, mapped in member_types.items():
        if name in declared:
            continue
        ensure_visibility(default_visibility)
        lines.append("%s%s %s;" % (member_pad, mapped, name))
        declared.add(name)

    for method in td.methods or []:
        if _is_decl_member(method):
            continue  # structural metadata, not an emitted C++ method
        vis = str(_m_get(method, "visibility", None) or default_visibility)
        ensure_visibility(vis)
        lines.extend(_emit_function(method, level + 2, type_ctx, td.name))

    lines.append("%s};" % pad)
    lines.extend(_standalone_comments(td.comments, "after", level))
    return lines


__all__ = ["_emit_function", "_emit_type"]
