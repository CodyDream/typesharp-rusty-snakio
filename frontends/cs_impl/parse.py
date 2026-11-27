"""C# module assembly.

The generic C-style block parser is shared with the Rust frontend; C# only
selects the ``csharp`` language mode (which drives ``Console.WriteLine`` ->
``print`` normalisation, C# declarations, ``using`` imports, etc.).
"""
from __future__ import annotations

try:  # package import (cli.py / tests)
    from ... import vibeir as ir
except (ImportError, ValueError):  # direct import / script use
    import vibeir as ir

try:  # frontends package import (cli.py / tests)
    from ..rs_impl.parse import parse as _parse_generic
except (ImportError, ValueError):  # frontends/ on sys.path: top-level packages
    from rs_impl.parse import parse as _parse_generic

LANG = "csharp"


def parse(source: str) -> ir.Module:
    """Parse C# *source* into a source-faithful ``vibeir.Module``."""
    return _parse_generic(source, LANG)
