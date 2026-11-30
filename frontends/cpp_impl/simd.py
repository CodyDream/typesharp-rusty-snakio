"""SIMD intrinsic normalisation for the C++ frontend.

x86 intrinsics (``_mm256_add_ps`` and friends) are rewritten into
``builtin("simd_<op>")`` expressions so backends can map them onto their own
native vector APIs (for example ``Vector256.Add`` in C#) instead of leaking
C-specific spellings into the IR.  The original intrinsic name, element type
and vector width travel in ``data``::

    builtin("simd_add", [a, b], intrinsic="_mm256_add_ps", elem="float", bits=256)

The table covers the 256-bit arithmetic / load / store / broadcast family the
kernel corpus exercises; any other spelling keeps its parsed ``call`` shape.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import vibeir


#: suffix -> canonical element type, for the 256-bit family
_ELEM_BY_SUFFIX: Tuple[Tuple[str, str], ...] = (
    ("_ps", "float"), ("_pd", "double"), ("_epi32", "int"), ("_si256", "int"),
)

_SIMD_INTRINSICS: Dict[str, Tuple[str, str, int]] = {}
for _op in ("add", "sub", "mul", "div", "min", "max"):
    for _suffix, _elem in _ELEM_BY_SUFFIX[:3]:
        _SIMD_INTRINSICS["_mm256_" + _op + _suffix] = (_op, _elem, 256)
for _suffix, _elem in (("_ps", "float"), ("_pd", "double")):
    _SIMD_INTRINSICS["_mm256_fmadd" + _suffix] = ("fma", _elem, 256)
    _SIMD_INTRINSICS["_mm256_fnmadd" + _suffix] = ("fnmadd", _elem, 256)
    _SIMD_INTRINSICS["_mm256_sqrt" + _suffix] = ("sqrt", _elem, 256)
    _SIMD_INTRINSICS["_mm256_hadd" + _suffix] = ("hadd", _elem, 256)
for _suffix, _elem in _ELEM_BY_SUFFIX:
    _SIMD_INTRINSICS["_mm256_setzero" + _suffix] = ("setzero", _elem, 256)
    _SIMD_INTRINSICS["_mm256_set1" + _suffix] = ("set1", _elem, 256)
    _SIMD_INTRINSICS["_mm256_setr" + _suffix] = ("setr", _elem, 256)
    _SIMD_INTRINSICS["_mm256_loadu" + _suffix] = ("loadu", _elem, 256)
    _SIMD_INTRINSICS["_mm256_storeu" + _suffix] = ("storeu", _elem, 256)

#: Expr child fields the normaliser must walk.
_CHILD_FIELDS = ("left", "right", "target", "cond")


def _normalize(node: vibeir.Expr) -> vibeir.Expr:
    if not isinstance(node, vibeir.Expr):
        return node
    if node.kind == "call" and node.target is not None \
            and node.target.kind == "ident":
        intrinsic = str(node.target.value or "")
        spec = _SIMD_INTRINSICS.get(intrinsic)
        if spec is not None:
            op, elem, bits = spec
            # Normalise the arguments too: intrinsics nest, e.g. a load or
            # add inside a store's operand list.
            args = [_normalize(a) for a in (node.args or [])]
            return vibeir.builtin("simd_" + op, args,
                                  intrinsic=intrinsic, elem=elem, bits=bits)
    for field_name in _CHILD_FIELDS:
        child = getattr(node, field_name, None)
        if isinstance(child, vibeir.Expr):
            setattr(node, field_name, _normalize(child))
    node.args = [_normalize(arg) for arg in (node.args or [])]
    data = getattr(node, "data", None)
    if isinstance(data, dict):
        for key, value in list(data.items()):
            if isinstance(value, vibeir.Expr):
                data[key] = _normalize(value)
            elif isinstance(value, list):
                data[key] = [_normalize(v) if isinstance(v, vibeir.Expr) else v
                             for v in value]
    return node


def normalize_simd(node: vibeir.Expr) -> vibeir.Expr:
    """Rewrite known x86 intrinsics into ``simd_*`` builtins (in place)."""
    return _normalize(node)
