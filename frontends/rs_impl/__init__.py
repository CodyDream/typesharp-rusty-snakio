"""Rust frontend implementation package.

The parsing engine is language-parameterised (it is shared in shape with the
C# frontend); this package binds it to ``LANG = "rust"``.  Concern modules:

    lex   - comment scanning and chunk splitting
    expr  - expression tokenizer / recursive-descent parser
    stmt  - simple statements and comment helpers
    decl  - function / type / import header recognition
    parse - block parser, module assembly and the public ``parse``
"""
from __future__ import annotations

from .parse import LANG, parse

__all__ = ["parse", "LANG"]
