"""C#-bound lexing helpers (shared C-style engine)."""
from __future__ import annotations

try:  # frontends package import (cli.py / tests)
    from ..rs_impl.lex import (
        _COMMENT_OPENERS,
        _CommentRec,
        _Chunk,
        _attach_comments,
        _char_end,
        _line_index,
        _make_chunks,
        _string_end,
        _strip_comments,
    )
except (ImportError, ValueError):  # frontends/ on sys.path: top-level packages
    from rs_impl.lex import (
        _COMMENT_OPENERS,
        _CommentRec,
        _Chunk,
        _attach_comments,
        _char_end,
        _line_index,
        _make_chunks,
        _string_end,
        _strip_comments,
    )

LANG = "csharp"

__all__ = [
    "LANG", "_COMMENT_OPENERS", "_CommentRec", "_Chunk", "_attach_comments",
    "_char_end", "_line_index", "_make_chunks", "_string_end", "_strip_comments",
]
