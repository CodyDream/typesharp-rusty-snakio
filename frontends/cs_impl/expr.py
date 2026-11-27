"""C#-bound expression parsing (shared C-style engine).

``Console.WriteLine`` / ``Console.Write`` normalization to ``call(print)`` is
performed by ``_ExprParser._normalize_print`` when ``lang == "csharp"``.
"""
from __future__ import annotations

try:  # frontends package import (cli.py / tests)
    from ..rs_impl.expr import (
        _PREC,
        _TOK_RE,
        _ExprParser,
        _Tok,
        _decode_number,
        _decode_string,
        _expr as _expr_generic,
    )
except (ImportError, ValueError):  # frontends/ on sys.path: top-level packages
    from rs_impl.expr import (
        _PREC,
        _TOK_RE,
        _ExprParser,
        _Tok,
        _decode_number,
        _decode_string,
        _expr as _expr_generic,
    )

LANG = "csharp"


def _expr(text: str, lang: str = LANG):
    return _expr_generic(text, lang)


__all__ = [
    "LANG", "_PREC", "_TOK_RE", "_ExprParser", "_Tok", "_decode_number",
    "_decode_string", "_expr",
]
