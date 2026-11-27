"""Rust -> VibeIR frontend.

Thin re-export of :mod:`frontends.rs_impl`, which contains the full
language-parameterised C-style parser split by concern (lex, expr, stmt, decl,
parse).  Kept here so existing ``frontends.rust_frontend.parse`` imports keep
working unchanged.

Public entry point: ``parse(source: str) -> vibeir.Module``.
"""
from __future__ import annotations

try:  # package import (cli.py / tests)
    from .rs_impl import LANG, parse
except (ImportError, ValueError):  # direct import / script use
    from rs_impl import LANG, parse

__all__ = ["parse", "LANG"]
