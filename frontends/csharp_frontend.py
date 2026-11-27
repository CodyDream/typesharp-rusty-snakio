"""C# -> VibeIR frontend.

Thin re-export of :mod:`frontends.cs_impl`, which binds the shared
language-parameterised C-style parser (in :mod:`frontends.rs_impl`) to C#.
Kept here so existing ``frontends.csharp_frontend.parse`` imports keep working
unchanged.

Public entry point: ``parse(source: str) -> vibeir.Module``.
"""
from __future__ import annotations

try:  # package import (cli.py / tests)
    from .cs_impl import LANG, parse
except (ImportError, ValueError):  # direct import / script use
    from cs_impl import LANG, parse

__all__ = ["parse", "LANG"]
