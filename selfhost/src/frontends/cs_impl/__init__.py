"""C# frontend implementation package.

C# and Rust share one language-parameterised C-style parsing engine, which
lives in :mod:`frontends.rs_impl`.  This package binds it to ``LANG =
"csharp"`` and mirrors the concern-module layout for discoverability:

    lex / expr / stmt / decl - C#-bound re-exports of the shared helpers
    parse                    - module assembly / public ``parse``
"""
from __future__ import annotations

from .parse import LANG, parse

__all__ = ["parse", "LANG"]
