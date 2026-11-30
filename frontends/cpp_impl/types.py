"""C++ type spelling conversion.

Pointer/reference suffixes and cv-qualifiers are stripped for the canonical
name but retained in ``VType.original`` so a C++ backend can put them back.
Every conversion ultimately goes through ``vibeir.parse_type``.
"""
from __future__ import annotations

import re
from typing import Optional

import vibeir


def _convert_type(text: Optional[str]) -> Optional[vibeir.VType]:
    if not text:
        return None
    raw = re.sub(r"\s+", " ", text.strip())
    core = raw
    core = re.sub(r"\bconst\s*$", "", core).strip()
    core = re.sub(r"\bvolatile\s*$", "", core).strip()
    core = re.sub(r"[\*&]+$", "", core).strip()
    core = re.sub(r"^(?:const|volatile)\s+", "", core).strip()
    if not core:
        core = raw
    vt = vibeir.parse_type(core)
    if vt is None:
        return None
    return vibeir.VType(name=vt.name, original=raw, args=vt.args)


_TYPE_START_RE = re.compile(
    r"^(?:const|volatile|static|extern|register|mutable|constexpr|inline|"
    r"unsigned|signed|short|long|void|bool|char|wchar_t|int|float|double|auto)\b"
)
_CUSTOM_TYPE_RE = re.compile(
    r"^(?:[A-Z][A-Za-z0-9_]*|__m\d+\w*|std::[A-Za-z_]\w*)(?:\s*<.*>)?[\*&]*$")


def _is_type_spelling(text: str) -> bool:
    t = text.strip()
    if not t:
        return False
    if _TYPE_START_RE.match(t):
        return True
    if _CUSTOM_TYPE_RE.match(t):
        return True
    return False
