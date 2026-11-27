"""C# backend implementation, split by IR node family.

    expr.py  - expressions and shared helpers
    stmt.py  - statements
    decl.py  - functions and type declarations
    emit.py  - module assembly / public emit()

Only ``emit`` is part of the backend's public interface; ``cli.py`` imports
``backends.csharp_backend.emit``, which re-exports the function defined here.
"""
from __future__ import annotations

from .emit import emit

__all__ = ["emit"]
