"""Helpers for C++20 structural (duck) typing.

This module holds the small pieces shared by the declaration and expression
emitters: reading ``Member`` payloads (which may arrive as dataclasses *or* as
``asdict()`` mappings), rendering requires-expressions and resolving protocol
names.  It deliberately imports only from :mod:`backends.cpp_impl` so the
sibling import graph stays acyclic.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from . import (
    INDENT,
    vibeir,
    _map_type,
)


# ---------------------------------------------------------------------------
# Reading structural payloads (Member / VType may be dataclasses or dicts)
# ---------------------------------------------------------------------------

def _m_get(obj: Any, key: str, default: Any = None) -> Any:
    """Read a field from a dataclass or an ``asdict()`` mapping."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _ensure_vtype(value: Any) -> Optional[vibeir.VType]:
    """Normalise a VType (or a serialized mapping) into a VType object."""
    if value is None:
        return None
    if isinstance(value, vibeir.VType):
        return value
    if isinstance(value, dict):
        args = [_ensure_vtype(a) for a in (value.get("args") or [])]
        return vibeir.VType(
            name=str(value.get("name") or ""),
            original=str(value.get("original") or ""),
            args=[a for a in args if a is not None],
            kind=str(value.get("kind") or "nominal"),
            members=list(value.get("members") or []),
        )
    return None


def _is_duck(vtype: Any) -> bool:
    return _m_get(vtype, "kind", "nominal") == "duck"


def _is_dynamic(vtype: Any) -> bool:
    return _m_get(vtype, "kind", "nominal") == "dynamic"


def _protocol_name(value: Any) -> str:
    """Return a named protocol from a string/VType payload, else ``""``.

    Inferred structural types are named ``"any"``; those are anonymous and
    must be expressed with an inline requires-expression instead.
    """
    if isinstance(value, str):
        name = value.strip().strip("'\"")
        name = name.rsplit(".", 1)[-1]
        return "" if name.lower() in ("", "any") else name
    vtype = _ensure_vtype(value)
    if vtype is not None and _is_duck(vtype):
        name = (vtype.name or "").strip()
        return "" if not name or name.lower() == "any" else name
    return ""


def _members_from_type(value: Any) -> List[Any]:
    """Required members carried by a serialized/duck VType payload."""
    if isinstance(value, str):
        return []
    vtype = _ensure_vtype(value)
    if vtype is None or not _is_duck(vtype):
        return []
    return list(vtype.members or [])


def _is_decl_member(node: Any) -> bool:
    """Whether *node* is a structural ``Member`` rather than Function/Param.

    ``Member`` carries ``is_method``/``vtype``; ``Function`` has a ``body``
    and ``Param`` has a ``default``.  This keeps the concept requirements
    correct whichever IR container the frontend uses for protocol members.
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
        for item in (_m_get(decl, container, None) or []):
            if not _is_decl_member(item) or id(item) in seen:
                continue
            seen.add(id(item))
            yield item


def _decl_members(td: vibeir.TypeDecl) -> List[Any]:
    """Turn a protocol declaration's fields/methods/members into Member dicts."""
    members: List[Any] = []
    seen = set()
    for f in td.fields or []:
        if _is_decl_member(f) and _m_get(f, "is_method", False):
            continue  # a method member stored among the fields
        name = str(_m_get(f, "name", "") or "")
        if not name or name in seen:
            continue
        seen.add(name)
        members.append({"name": name, "is_method": False,
                        "vtype": _m_get(f, "vtype", None)})
    for m in td.methods or []:
        if _is_decl_member(m):
            continue  # handled together with the other Member nodes
        name = str(_m_get(m, "name", "") or "")
        if not name or name in seen:
            continue
        seen.add(name)
        members.append({
            "name": name,
            "is_method": True,
            "params": _m_get(m, "params", None) or [],
            "return_type": _m_get(m, "return_type", None),
        })
    for m in _iter_decl_members(td):
        name = str(_m_get(m, "name", "") or "")
        if not name or name in seen:
            continue
        seen.add(name)
        if _m_get(m, "is_method", False):
            members.append({
                "name": name,
                "is_method": True,
                "params": _m_get(m, "params", None) or [],
                "return_type": _m_get(m, "return_type", None),
            })
        else:
            members.append({"name": name, "is_method": False,
                            "vtype": _m_get(m, "vtype", None)})
    return members


def _member_names(members: List[Any]) -> List[str]:
    names: List[str] = []
    for m in members or []:
        name = str(_m_get(m, "name", "") or "")
        if name and name not in names:
            names.append(name)
    return names


# ---------------------------------------------------------------------------
# requires-expression rendering
# ---------------------------------------------------------------------------

def _constraint_for(vtype: Any) -> str:
    """A ``std::convertible_to<...>`` return constraint when it is known."""
    vt = _ensure_vtype(vtype)
    if vt is None:
        return ""
    if vt.kind in ("duck", "dynamic"):
        return ""
    mapped = _map_type(vt)
    if mapped in ("", "auto", "void"):
        return ""
    return "std::convertible_to<%s>" % mapped


def _member_requirement(member: Any, var: str = "t") -> str:
    """Render one Member as a C++ requires-expression requirement."""
    name = str(_m_get(member, "name", "") or "")
    if not name:
        return ""
    is_method = bool(_m_get(member, "is_method", False))
    expr = "%s.%s()" % (var, name) if is_method else "%s.%s" % (var, name)
    payload = _m_get(member, "return_type") if is_method else _m_get(member, "vtype")
    constraint = _constraint_for(payload)
    if constraint:
        return "{ %s } -> %s;" % (expr, constraint)
    # Unknown signature/type: a plain simple requirement is still a valid and
    # useful structural check (no Python spelling is emitted).
    return "%s;" % expr


def _member_reqs(members: List[Any], var: str = "t") -> List[str]:
    reqs: List[str] = []
    for m in members or []:
        req = _member_requirement(m, var)
        if req and req not in reqs:
            reqs.append(req)
    return reqs


def _requires_expr_inline(members: List[Any], type_expr: str = "T",
                          var: str = "t") -> str:
    """One-line ``requires(T t) { ... }`` usable as a boolean expression."""
    reqs = _member_reqs(members, var)
    body = " ".join(reqs) if reqs else "true;"
    return "requires(%s %s) { %s }" % (type_expr, var, body)


def _requires_lines(members: List[Any], pad: str, type_expr: str = "T",
                    var: str = "t", prefix: str = "") -> List[str]:
    """Multi-line requires-expression, e.g. for a concept definition."""
    lines = ["%s%srequires(%s %s) {" % (pad, prefix, type_expr, var)]
    reqs = _member_reqs(members, var)
    if reqs:
        lines.extend("%s%s" % (pad + INDENT, req) for req in reqs)
    else:
        lines.append("%s// no required members" % (pad + INDENT))
        lines.append("%strue;" % (pad + INDENT))
    lines.append("%s};" % pad)
    return lines


def _template_param_name(index: int) -> str:
    """T, U, V, ... for constrained template parameters."""
    names = ("T", "U", "V", "W", "X", "Y", "Z")
    if 0 <= index < len(names):
        return names[index]
    return "T%d" % (index + 1)


def _duck_template_param(target: Any, ctx: Any) -> str:
    """Template parameter name for a typecheck target, or ``""``.

    Only a bare identifier bound to a duck-typed function parameter can be
    tested with ``requires(T t)``; anything else has no template parameter at
    hand and must fall back to a source comment.
    """
    if ctx is None or target is None:
        return ""
    if getattr(target, "kind", "") != "ident":
        return ""
    name = str(getattr(target, "value", "") or "")
    return (getattr(ctx, "duck_params", None) or {}).get(name, "")


__all__ = [
    "_decl_members", "_duck_template_param", "_ensure_vtype", "_is_decl_member",
    "_is_duck", "_is_dynamic", "_iter_decl_members", "_m_get",
    "_member_names", "_member_reqs", "_members_from_type",
    "_protocol_name", "_requires_expr_inline", "_requires_lines",
    "_template_param_name",
]
