"""C++ -> VibeIR frontend.

Thin re-export of :mod:`frontends.cpp_impl`, which splits the parser by
concern (types / lex / expr / decl / stmt / parse).  Kept here so existing
``frontends.cpp_frontend.parse`` imports keep working unchanged.

Public entry point: ``parse(source: str) -> vibeir.Module``.
"""
from __future__ import annotations

try:  # package import (cli.py / tests)
    from .cpp_impl import parse
except (ImportError, ValueError):  # direct import / script use
    from cpp_impl import parse

__all__ = ["parse"]
