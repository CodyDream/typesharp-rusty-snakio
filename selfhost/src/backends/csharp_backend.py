"""C# backend for VibeIR.

Public interface:
    emit(module: vibeir.Module) -> str

The emitter is deliberately source-faithful: it preserves names, comments and
structure, emits readable 4-space-indented C#, and performs no optimisation.

Implementation is split by IR node family in :mod:`backends.cs_impl`; this
module is a thin re-export so existing ``backends.csharp_backend.emit`` imports
(such as the one in ``cli.py``) keep working.
"""
from __future__ import annotations

from .cs_impl.emit import emit

__all__ = ["emit"]
