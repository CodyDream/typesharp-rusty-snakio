"""C++ frontend implementation package.

Split by concern:

    types - C++ type spelling -> ``vibeir.VType`` conversion
    lex   - comment/line scanning, continuation merging, brace expansion
    expr  - expression tokenizer / recursive-descent parser
    decl  - text helpers, declaration regexes and the item parser mixin
    stmt  - statement parser mixin
    parse - module assembly and the public ``parse``
"""
from __future__ import annotations

from .parse import parse

__all__ = ["parse"]
