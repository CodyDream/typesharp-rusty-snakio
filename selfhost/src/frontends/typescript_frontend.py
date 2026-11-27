"""TypeScript source -> VibeIR frontend.

Thin re-export of :mod:`frontends.ts_impl`, which splits the parser by concern
(lex / expr / stmt / decl / parse).  Kept here so existing
``frontends.typescript_frontend.parse`` imports keep working unchanged.

Public entry point: ``parse(source: str) -> vibeir.Module``.
"""
from __future__ import annotations

try:  # package import (cli.py / tests)
    from .ts_impl import parse
except (ImportError, ValueError):  # direct import / script use
    from ts_impl import parse

__all__ = ["parse"]
