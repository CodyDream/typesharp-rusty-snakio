"""Rust backend for VibeIR.

Public interface:
    emit(module: vibeir.Module) -> str

The emitter is deliberately source-faithful: it preserves names, comments and
structure, emits readable 4-space-indented Rust, and performs no optimisation.

Implementation is split by IR node family in :mod:`backends.rs_impl`; this
module is a thin re-export so existing ``backends.rust_backend.emit`` imports
(such as the one in ``cli.py``) keep working.
"""
from __future__ import annotations

from .rs_impl.emit import emit

__all__ = ["emit"]
