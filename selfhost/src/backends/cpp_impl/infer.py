"""Conservative return-type inference for functions without annotations.

Python functions frequently omit ``-> Type``.  The C++ backend must still emit
a valid return type: the IR leaves ``Function.return_type`` as ``None`` and a
naive ``_map_type(None, default="void")`` would produce invalid C++ such as
``void make_it_quack(T x) { return x.quack(); }``.

This module deliberately infers *only* from what is certainly known:

* value-returning ``return`` statements anywhere in the body (including
  nested ``if``/loop blocks),
* boolean/comparison expressions and structural ``typecheck`` expressions,
* duck-method calls whose ``Member.return_type`` (or a declared protocol
  method's return type) is available,
* literals, f-strings and the existing best-effort expression type helper.

Anything else becomes ``auto`` (valid C++14+), never ``void``.  Explicitly
declared return types (including a genuine ``void``) and the synthetic
``int main()`` are not touched -- callers only invoke this helper when
``fn.return_type is None`` and the function is not a special entry point.
"""
from __future__ import annotations

from typing import Iterator, List, Optional, Tuple

from . import (
    EmitContext,
    vibeir,
    _map_type,
)
from .duck import _ensure_vtype, _is_duck, _m_get
from .expr import _expr_cpp_type, _literal_cpp_type


# Operators whose result is always a boolean in the emitted C++.
_BOOL_OPS = frozenset({
    "==", "!=", "<", "<=", ">", ">=",
    "&&", "||",
    "and", "or", "not",
    "is", "is not", "in", "not in",
    "eq", "neq", "lt", "le", "gt", "ge",
})

# Builtins that produce a boolean value.
_BOOL_BUILTINS = frozenset({"bool", "hasattr", "isinstance", "all", "any"})


def _walk_stmts(stmts: List[vibeir.Stmt]) -> Iterator[vibeir.Stmt]:
    """Yield every statement, descending into nested if/loop/block bodies."""
    for st in stmts or []:
        yield st
        yield from _walk_stmts(getattr(st, "body", None) or [])
        yield from _walk_stmts(getattr(st, "orelse", None) or [])


def _is_bool_expr(expr: vibeir.Expr) -> bool:
    """True when *expr* is certainly a boolean/comparison expression."""
    kind = getattr(expr, "kind", "")
    if kind == "typecheck":
        return True
    if kind == "binary":
        return (getattr(expr, "op", "") or "").strip() in _BOOL_OPS
    if kind == "unary":
        return (getattr(expr, "op", "") or "").strip() in ("not", "!")
    if kind == "builtin":
        return str(getattr(expr, "value", "") or "") in _BOOL_BUILTINS
    if kind == "call":
        target = getattr(expr, "target", None)
        return bool(
            target is not None
            and getattr(target, "kind", "") == "ident"
            and str(getattr(target, "value", "") or "") in _BOOL_BUILTINS
        )
    return False


def _call_return_type(expr: vibeir.Expr, fn: vibeir.Function,
                      ctx: Optional[EmitContext]) -> str:
    """Resolve a call's C++ return type from a duck member or a declaration."""
    target = getattr(expr, "target", None)
    if target is None:
        return ""

    if getattr(target, "kind", "") == "field":
        name = str(getattr(target, "value", "") or "")
        receiver = getattr(target, "target", None)

        # (1) Duck-typed parameter: ``x.quack()`` where ``x`` has an inferred
        # structural VType carrying Member(name="quack", return_type=...).
        if (name and isinstance(receiver, vibeir.Expr)
                and getattr(receiver, "kind", "") == "ident"):
            receiver_name = str(getattr(receiver, "value", "") or "")
            for param in fn.params or []:
                if str(getattr(param, "name", "")) != receiver_name:
                    continue
                vtype = _ensure_vtype(getattr(param, "vtype", None))
                if vtype is None or not _is_duck(vtype):
                    continue
                for member in (getattr(vtype, "members", None) or []):
                    if str(_m_get(member, "name", "") or "") != name:
                        continue
                    rt = _ensure_vtype(_m_get(member, "return_type", None))
                    mapped = _map_type(rt, default="") if rt is not None else ""
                    if mapped:
                        return mapped

        # (2) The frontend's inferred duck Member often has no return_type at
        # all.  Fall back to a declared method with the same name (e.g. the
        # ``quack() -> str`` in a Quacker protocol or concrete class).
        if ctx is not None and name:
            mapped = (getattr(ctx, "method_returns", None) or {}).get(name, "")
            if mapped:
                return mapped

    elif getattr(target, "kind", "") == "ident":
        name = str(getattr(target, "value", "") or "")
        if ctx is not None and name:
            mapped = (getattr(ctx, "function_returns", None) or {}).get(name, "")
            if mapped:
                return mapped

    return ""


def _return_expr_type(expr: Optional[vibeir.Expr], fn: vibeir.Function,
                      ctx: Optional[EmitContext]) -> Tuple[str, bool]:
    """Return ``(cpp_type, needs_auto_note)`` for a value-returning expression."""
    if not isinstance(expr, vibeir.Expr):
        return "auto", True

    if _is_bool_expr(expr):
        return "bool", False

    kind = getattr(expr, "kind", "")
    if kind == "literal":
        mapped = _literal_cpp_type(getattr(expr, "value", None))
        return (mapped, False) if mapped else ("auto", True)
    if kind == "fstring":
        return "std::string", False
    if kind == "call":
        mapped = _call_return_type(expr, fn, ctx)
        if mapped:
            return mapped, False

    # Reuse the backend's existing best-effort typing for identifiers,
    # fields, container literals, arithmetic binaries and comprehensions.
    mapped = _expr_cpp_type(expr, ctx)
    if mapped and mapped != "auto":
        return mapped, False
    return "auto", True


def _infer_return_type(fn: vibeir.Function,
                       ctx: Optional[EmitContext] = None) -> Tuple[str, bool]:
    """Conservatively infer the C++ return type of an unannotated function.

    Returns ``(cpp_type, needs_auto_note)``.  ``cpp_type`` is ``void`` only
    when there are no value-returning ``return`` statements.  Mixed or unknown
    expression types yield ``auto`` (with ``needs_auto_note`` set so the
    emitter can record why), never an invalid ``void``.
    """
    value_returns = [
        st for st in _walk_stmts(getattr(fn, "body", None) or [])
        if getattr(st, "kind", "") == "return" and getattr(st, "expr", None) is not None
    ]
    if not value_returns:
        return "void", False

    inferred: List[str] = []
    needs_note = False
    for st in value_returns:
        mapped, unknown = _return_expr_type(st.expr, fn, ctx)
        inferred.append(mapped or "auto")
        needs_note = needs_note or unknown

    distinct: List[str] = []
    for mapped in inferred:
        if mapped not in distinct:
            distinct.append(mapped)
    if len(distinct) == 1:
        return distinct[0], needs_note

    # Conflicting return expressions: C++ cannot pick one spelling, but
    # ``auto`` lets the compiler deduce per return statement.
    return "auto", True


__all__ = ["_infer_return_type"]
