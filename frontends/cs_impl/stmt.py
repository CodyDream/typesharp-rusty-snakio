"""C#-bound simple statements (shared C-style engine)."""
from __future__ import annotations

try:  # frontends package import (cli.py / tests)
    from ..rs_impl.stmt import (
        _CS_DECL_RE,
        _SIMPLE_STATEMENT_HANDLERS,
        _comment_stmt,
        _fold_stmt_to_module_comments,
        _parse_simple as _parse_simple_generic,
        _split_assignment,
    )
except (ImportError, ValueError):  # frontends/ on sys.path: top-level packages
    from rs_impl.stmt import (
        _CS_DECL_RE,
        _SIMPLE_STATEMENT_HANDLERS,
        _comment_stmt,
        _fold_stmt_to_module_comments,
        _parse_simple as _parse_simple_generic,
        _split_assignment,
    )

LANG = "csharp"


def _parse_simple(text: str, lang: str = LANG):
    return _parse_simple_generic(text, lang)


__all__ = [
    "LANG", "_CS_DECL_RE", "_SIMPLE_STATEMENT_HANDLERS", "_comment_stmt",
    "_fold_stmt_to_module_comments", "_parse_simple", "_split_assignment",
]
