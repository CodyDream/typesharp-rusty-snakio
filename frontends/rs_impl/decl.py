"""Declaration recognition for the C-style frontends.

Function/type/namespace headers and import spellings are keyed by language in
small handler registries.  All type spellings go through ``vibeir.parse_type``
so the canonical type plus its original spelling survive intact.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

try:  # package import (cli.py / tests)
    from ... import vibeir as ir
except (ImportError, ValueError):  # direct import / script use
    import vibeir as ir


def _split_params(text: str) -> List[str]:
    parts: List[str] = []
    depth = 0
    cur = ""
    for ch in text:
        if ch in '<([':
            depth += 1
        elif ch in '>)]':
            depth = max(0, depth - 1)
        if ch == ',' and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


_RUST_FN_RE = re.compile(
    r'^(?P<vis>(?:pub(?:\([^)]*\))?\s+)?)(?:async\s+)?fn\s+'
    r'(?P<name>[A-Za-z_]\w*)(?:<[^>]*>)?\s*\((?P<params>.*)\)'
    r'\s*(?:->\s*(?P<ret>.+))?$', re.S)

_CSHARP_FN_RE = re.compile(
    r'^(?P<mods>(?:(?:public|private|protected|internal|static|virtual|override|abstract|'
    r'sealed|async|extern|partial|unsafe|new|readonly)\s+)*)'
    r'(?:(?P<ret>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:<[^()]*>)?(?:\[\])?(?:\?)?)\s+)?'
    r'(?P<name>[A-Za-z_]\w*)(?:<[^>]*>)?\s*\((?P<params>.*)\)$', re.S)

_VISIBILITY_WORDS = ("public", "private", "protected", "internal")
_CSHARP_PARAM_MODS_RE = re.compile(r'^(?:ref|out|in|params|this)\s+')
_CSHARP_PARAM_RE = re.compile(
    r'^(?P<type>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:<[^>]*>)?(?:\[\])?(?:\?)?)\s+'
    r'(?P<name>[A-Za-z_]\w*)$')

_CSHARP_TYPE_RE = re.compile(
    r'^(?P<mods>(?:(?:public|private|protected|internal|abstract|sealed|static|partial|new)\s+)*)'
    r'(?P<kind>class|struct|interface|record|enum)\s+(?P<name>[A-Za-z_]\w*)'
    r'(?:\s*:\s*[^{]+)?$')
_RUST_TYPE_RE = re.compile(
    r'^(?P<mods>(?:pub(?:\([^)]*\))?\s+)?)(?P<kind>struct|enum|trait|union)\s+'
    r'(?P<name>[A-Za-z_]\w*)(?:<[^>]*>)?(?:\s*:\s*[^{]+)?$')
_RUST_TYPE_KIND = {"enum": "enum", "trait": "trait", "struct": "struct", "union": "struct"}
_CSHARP_NS_RE = re.compile(r'^namespace\s+([\w.]+)$')
_RUST_NS_RE = re.compile(r'^mod\s+([A-Za-z_]\w*)$')

_CS_PROPERTY_RE = re.compile(
    r'^(?P<mods>(?:(?:public|private|protected|internal|static|virtual|override|abstract|'
    r'sealed|extern|partial|new|readonly)\s+)*)'
    r'(?P<type>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:<[^>]*>)?(?:\[\])?(?:\?)?)'
    r'\s+(?P<name>[A-Za-z_]\w*)$')

_CS_FIELD_RE = re.compile(
    r'^(?P<mods>(?:(?:public|private|protected|internal|static|readonly|const|volatile|'
    r'unsafe|extern|partial|new|abstract|sealed|virtual|override)\s+)*)'
    r'(?P<type>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:<[^;=]+>)?(?:\[\])?(?:\?)?)'
    r'\s+(?P<name>[A-Za-z_]\w*)\s*(?:=\s*(?P<expr>.*))?$', re.S)


def _rust_params(text: str) -> List[ir.Param]:
    out: List[ir.Param] = []
    for part in _split_params(text):
        p = re.sub(r'^(?:mut|ref)\s+', '', part.strip())
        if ':' not in p:
            continue
        name, typ = p.split(':', 1)
        out.append(ir.Param(name.strip(), ir.parse_type(typ.strip())))
    return out


# -- function headers ---------------------------------------------------------

def _fn_header_rust(header: str, lang: str) -> Optional[ir.Function]:
    m = _RUST_FN_RE.match(header.strip())
    if not m:
        return None
    return ir.Function(
        name=m.group("name"),
        params=_rust_params(m.group("params")),
        return_type=ir.parse_type(m.group("ret")) if m.group("ret") else None,
        visibility="public" if m.group("vis").strip() else "",
        is_async="async" in header[:m.start("name")],
    )


def _fn_header_csharp(header: str, lang: str) -> Optional[ir.Function]:
    m = _CSHARP_FN_RE.match(header.strip())
    if not m:
        return None
    mods = m.group("mods").split()
    vis = next((x for x in _VISIBILITY_WORDS if x in mods), "")
    params: List[ir.Param] = []
    for part in _split_params(m.group("params")):
        p = _CSHARP_PARAM_MODS_RE.sub('', part.strip())
        p = p.split('=', 1)[0].strip()
        pm = _CSHARP_PARAM_RE.match(p)
        if pm:
            params.append(ir.Param(pm.group("name"), ir.parse_type(pm.group("type"))))
        else:
            params.append(ir.Param(p, None))
    fn = ir.Function(
        name=m.group("name"), params=params,
        return_type=ir.parse_type(m.group("ret")) if m.group("ret") else None,
        visibility=vis, is_async="async" in mods)
    extra = [x for x in mods
             if x not in ("public", "private", "protected", "internal", "async")]
    if extra:
        fn.comments.append(ir.Comment(" ".join(extra), "line", "inline"))
    return fn


# Unknown languages deliberately fall through to the C# form, mirroring the
# original `if lang == "rust": ... else: ...` control flow.
_FN_HEADER_HANDLERS = {"rust": _fn_header_rust}


def _parse_fn_header(header: str, lang: str = "rust") -> Optional[ir.Function]:
    handler = _FN_HEADER_HANDLERS.get(lang, _fn_header_csharp)
    return handler(header, lang)


# -- type / namespace headers --------------------------------------------------

def _type_header_csharp(header: str, lang: str):
    m = _CSHARP_TYPE_RE.match(header.strip())
    if not m:
        return None
    return m.group("kind"), m.group("name"), m.group("mods").strip()


def _type_header_rust(header: str, lang: str):
    m = _RUST_TYPE_RE.match(header.strip())
    if not m:
        return None
    return (_RUST_TYPE_KIND[m.group("kind")], m.group("name"), m.group("mods").strip())


_TYPE_HEADER_HANDLERS = {"csharp": _type_header_csharp}


def _type_header(header: str, lang: str = "rust") -> Optional[Tuple[str, str, str]]:
    """Return ``(kind, name, modifiers)`` for a type header, or None."""
    handler = _TYPE_HEADER_HANDLERS.get(lang, _type_header_rust)
    return handler(header, lang)


def _namespace_header_csharp(header: str, lang: str) -> Optional[str]:
    m = _CSHARP_NS_RE.match(header.strip())
    return "namespace " + m.group(1) if m else None


def _namespace_header_rust(header: str, lang: str) -> Optional[str]:
    m = _RUST_NS_RE.match(header.strip())
    return "mod " + m.group(1) if m else None


_NAMESPACE_HEADER_HANDLERS = {"csharp": _namespace_header_csharp}


def _namespace_header(header: str, lang: str = "rust") -> Optional[str]:
    handler = _NAMESPACE_HEADER_HANDLERS.get(lang, _namespace_header_rust)
    return handler(header, lang)


# -- imports ------------------------------------------------------------------

def _rust_imports(text: str) -> List[ir.Import]:
    s = re.sub(r'^use\s+', '', text.strip()).rstrip(';').strip()
    alias = ""
    m = re.search(r'\s+as\s+([A-Za-z_]\w*)$', s)
    if m:
        alias = m.group(1)
        s = s[:m.start()].strip()
    if '::{' in s and s.endswith('}'):
        head, inner = s.split('::{', 1)
        parts = [p.strip() for p in inner[:-1].split(',') if p.strip()]
        return [ir.Import(head.strip() + '::' + p, alias) for p in parts]
    if s.endswith('::*'):
        return [ir.Import(s)]
    return [ir.Import(s, alias)]


def _csharp_imports(text: str) -> List[ir.Import]:
    s = re.sub(r'^using\s+', '', text.strip()).rstrip(';').strip()
    if s.startswith('static '):
        s = s[len('static '):].strip()
    m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', s)
    if m:
        return [ir.Import(m.group(2).strip(), m.group(1))]
    return [ir.Import(s)]


_IMPORT_HANDLERS = {"rust": _rust_imports, "csharp": _csharp_imports}


def _parse_imports(text: str, lang: str = "rust") -> List[ir.Import]:
    handler = _IMPORT_HANDLERS.get(lang, _rust_imports)
    return handler(text)
