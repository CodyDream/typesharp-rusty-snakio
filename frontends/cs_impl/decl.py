"""C#-bound declaration helpers (shared C-style engine)."""
from __future__ import annotations

try:  # frontends package import (cli.py / tests)
    from ..rs_impl.decl import (
        _CSHARP_FN_RE,
        _CSHARP_NS_RE,
        _CSHARP_PARAM_RE,
        _CS_FIELD_RE,
        _CS_PROPERTY_RE,
        _FN_HEADER_HANDLERS,
        _IMPORT_HANDLERS,
        _NAMESPACE_HEADER_HANDLERS,
        _TYPE_HEADER_HANDLERS,
        _csharp_imports,
        _namespace_header as _namespace_header_generic,
        _parse_fn_header as _parse_fn_header_generic,
        _parse_imports as _parse_imports_generic,
        _split_params,
        _type_header as _type_header_generic,
    )
except (ImportError, ValueError):  # frontends/ on sys.path: top-level packages
    from rs_impl.decl import (
        _CSHARP_FN_RE,
        _CSHARP_NS_RE,
        _CSHARP_PARAM_RE,
        _CS_FIELD_RE,
        _CS_PROPERTY_RE,
        _FN_HEADER_HANDLERS,
        _IMPORT_HANDLERS,
        _NAMESPACE_HEADER_HANDLERS,
        _TYPE_HEADER_HANDLERS,
        _csharp_imports,
        _namespace_header as _namespace_header_generic,
        _parse_fn_header as _parse_fn_header_generic,
        _parse_imports as _parse_imports_generic,
        _split_params,
        _type_header as _type_header_generic,
    )

LANG = "csharp"


def _parse_fn_header(header: str, lang: str = LANG):
    return _parse_fn_header_generic(header, lang)


def _type_header(header: str, lang: str = LANG):
    return _type_header_generic(header, lang)


def _namespace_header(header: str, lang: str = LANG):
    return _namespace_header_generic(header, lang)


def _parse_imports(text: str, lang: str = LANG):
    return _parse_imports_generic(text, lang)


__all__ = [
    "LANG", "_CSHARP_FN_RE", "_CSHARP_NS_RE", "_CSHARP_PARAM_RE",
    "_CS_FIELD_RE", "_CS_PROPERTY_RE", "_FN_HEADER_HANDLERS",
    "_IMPORT_HANDLERS", "_NAMESPACE_HEADER_HANDLERS", "_TYPE_HEADER_HANDLERS",
    "_csharp_imports", "_namespace_header", "_parse_fn_header",
    "_parse_imports", "_split_params", "_type_header",
]
