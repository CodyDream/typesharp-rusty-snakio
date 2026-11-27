"""TypeScript backend: VibeIR -> TypeScript source.

Implements the ``emit(module: vibeir.Module) -> str`` contract from SPEC.md.
Implementation lives in ``backends.ts_impl``; this module is a thin re-export
so existing imports (e.g. ``cli.py``) keep working.
"""
from __future__ import annotations

import os
import sys

try:  # normal import when the package is on sys.path
    from .ts_impl.emit import emit
except ImportError:  # e.g. when the file is run directly
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from backends.ts_impl.emit import emit

__all__ = ["emit"]
