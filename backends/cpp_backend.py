"""C++ backend for VibeIR.

Turns a :class:`vibeir.Module` into readable C++ source.  The emitter is a
deliberately simple, source-faithful pretty printer: it preserves names,
comments, nesting and ordering, and performs no optimization or rewriting
beyond what is needed to spell the same construct in C++.

Public entry point::

    def emit(module: vibeir.Module) -> str: ...

The implementation now lives in the :mod:`backends.cpp_impl` subpackage,
split by node family (``expr``, ``stmt``, ``decl``, ``emit``).  This module is
kept as a thin re-export so existing ``cli.py`` imports keep working.
"""
from __future__ import annotations

try:  # normal import when the workspace root is on sys.path
    import vibeir
except ImportError:  # pragma: no cover - package-style import fallback
    from .. import vibeir  # type: ignore[no-redef]

# Re-export the shared helpers too, so anything that imported them from this
# module keeps working.  The actual emitters live in cpp_impl.
from .cpp_impl import (  # noqa: F401
    INDENT,
    _NEW_ALIASES,
    _OP_MAP,
    _collect_vtypes,
    _comment_group,
    _escape_string,
    _format_comment,
    _include_line,
    _inline_comment,
    _map_type,
    _op,
    _standalone_comments,
)
from .cpp_impl.emit import emit

__all__ = ["emit"]
