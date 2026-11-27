"""TypeScript frontend implementation package.

The parser state lives in one composite class; its methods are grouped by
concern into mixins:

    lex   - tokenizer, token/comment records, string unescaping
    expr  - expression parsing and print-call normalisation
    stmt  - statements, blocks and the keyword dispatch registry
    decl  - imports, functions and classes
    parse - module assembly and the public ``parse``
"""
from __future__ import annotations

from .parse import parse

__all__ = ["parse"]
