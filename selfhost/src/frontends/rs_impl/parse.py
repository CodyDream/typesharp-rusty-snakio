"""Block parsing and module assembly for the C-style frontends.

``_parse_block`` is the mutually-recursive core shared with type-member
parsing.  Header recognition goes through an ordered registry of
``(kind, predicate, handler)`` entries; the final fallback keeps an unknown
header as ``Stmt("raw")`` plus a nested ``Stmt("block")`` so nothing is lost.
The public ``parse`` returns a ``vibeir.Module`` with genuine functions marked
``is_top_level=False`` and a synthetic container for top-level code marked
``is_top_level=True``.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

try:  # package import (cli.py / tests)
    from ... import vibeir as ir
except (ImportError, ValueError):  # direct import / script use
    import vibeir as ir

from .lex import _strip_comments, _make_chunks, _attach_comments
from .expr import _expr
from .stmt import _parse_simple, _comment_stmt, _fold_stmt_to_module_comments
from .decl import (
    _split_params, _parse_fn_header, _type_header, _namespace_header,
    _parse_imports, _CS_PROPERTY_RE, _CS_FIELD_RE,
)

LANG = "rust"


# ---------------------------------------------------------------------------
# Control-flow statement constructors
# ---------------------------------------------------------------------------

def _make_if(chunks, idx, header, ctx, module, td, lang, prefix=None):
    rest = re.sub(r'^else\s+if\b', 'if', header.strip())
    rest = re.sub(r'^if\b', '', rest).strip()
    stmt = ir.Stmt("if", cond=_expr(rest, lang))
    body, idx = _parse_block(chunks, idx, ctx, module, td, lang)
    stmt.body = (prefix or []) + body
    if idx < len(chunks) and re.match(r'^else\b', chunks[idx].text.strip()):
        ech = chunks[idx].text.strip()
        eprefix = [_comment_stmt(c) for c in chunks[idx].inline]
        ehdr = ech[:-1].strip() if ech.endswith('{') else ech
        if ehdr == "else":
            idx += 1
            orelse, idx = _parse_block(chunks, idx, ctx, module, td, lang)
            stmt.orelse = eprefix + orelse
        elif re.match(r'^else\s+if\b', ehdr):
            idx += 1
            nested, idx = _make_if(chunks, idx, ehdr, ctx, module, td, lang, eprefix)
            stmt.orelse = nested
        else:
            idx += 1
            stmt.orelse = eprefix + _parse_simple(ehdr, lang)
    return [stmt], idx


def _make_while(chunks, idx, header, ctx, module, td, lang, prefix=None):
    rest = re.sub(r'^while\b', '', header.strip()).strip()
    stmt = ir.Stmt("while", cond=_expr(rest, lang) if rest else ir.literal(True))
    body, idx = _parse_block(chunks, idx, ctx, module, td, lang)
    stmt.body = (prefix or []) + body
    return [stmt], idx


def _make_for(chunks, idx, header, ctx, module, td, lang, prefix=None):
    if lang == "rust":
        m = re.match(r'^for\s+(.+?)\s+in\s+(.+)$', header.strip(), re.S)
        if m:
            name = re.sub(r'^(?:mut|&)\s*', '', m.group(1).strip()).strip('()')
            stmt = ir.Stmt("for", name=name, expr=_expr(m.group(2), lang))
            body, idx = _parse_block(chunks, idx, ctx, module, td, lang)
            stmt.body = (prefix or []) + body
            return [stmt], idx
    else:
        m = re.match(r'^foreach\s*\(\s*(?:[\w.<>\[\],?]+\s+)?([A-Za-z_]\w*)\s+in\s+(.+)\)$',
                     header.strip(), re.S)
        if m:
            stmt = ir.Stmt("for", name=m.group(1), expr=_expr(m.group(2), lang))
            body, idx = _parse_block(chunks, idx, ctx, module, td, lang)
            stmt.body = (prefix or []) + body
            return [stmt], idx
        m = re.match(r'^for\s*\((.*)\)$', header.strip(), re.S)
        if m:
            inner = m.group(1)
            bits = []
            depth = 0
            cur = ""
            for ch in inner:
                if ch in '([':
                    depth += 1
                elif ch in ')]':
                    depth = max(0, depth - 1)
                if ch == ';' and depth == 0:
                    bits.append(cur.strip())
                    cur = ""
                else:
                    cur += ch
            bits.append(cur.strip())
            while len(bits) < 3:
                bits.append("")
            init = _parse_simple(bits[0] + ';', lang) if bits[0] else []
            cond = _expr(bits[1], lang) if bits[1] else ir.literal(True)
            inc = _parse_simple(bits[2] + ';', lang) if bits[2] else []
            body, idx = _parse_block(chunks, idx, ctx, module, td, lang)
            stmt = ir.Stmt("while", cond=cond, body=(prefix or []) + body + inc,
                           comments=[ir.Comment(header.strip(), "line", "inline")])
            return init + [stmt], idx
    return None, idx


# ---------------------------------------------------------------------------
# Header dispatch registry
# ---------------------------------------------------------------------------
# handler(chunks, idx, header, ctx, module, td, lang, prefix, before, inline)
#     -> (stmts, idx) | None

def _handle_if(chunks, idx, header, ctx, module, td, lang, prefix, before, inline):
    return _make_if(chunks, idx, header, ctx, module, td, lang, prefix)


def _handle_while(chunks, idx, header, ctx, module, td, lang, prefix, before, inline):
    return _make_while(chunks, idx, header, ctx, module, td, lang, prefix)


def _handle_loop(chunks, idx, header, ctx, module, td, lang, prefix, before, inline):
    return _make_while(chunks, idx, "while true", ctx, module, td, lang, prefix)


def _handle_for(chunks, idx, header, ctx, module, td, lang, prefix, before, inline):
    new, idx = _make_for(chunks, idx, header, ctx, module, td, lang, prefix)
    return (new, idx) if new is not None else None


def _handle_fn(chunks, idx, header, ctx, module, td, lang, prefix, before, inline):
    fn = _parse_fn_header(header, lang)
    if fn is None:
        return None
    fn.comments.extend(before + list(inline))
    body, idx = _parse_block(chunks, idx, "function", module, td, lang)
    fn.body = body
    if ctx == "class" and td is not None:
        td.methods.append(fn)
    else:
        module.functions.append(fn)
    return [], idx


def _handle_type(chunks, idx, header, ctx, module, td, lang, prefix, before, inline):
    tinfo = _type_header(header, lang)
    if tinfo is None:
        return None
    kind, name, mods = tinfo
    ntd = ir.TypeDecl(name=name, kind=kind)
    if mods:
        ntd.comments.append(ir.Comment(mods, "line", "inline"))
    ntd.comments.extend(before + list(inline))
    idx = _parse_members(chunks, idx, ntd, module, lang)
    module.types.append(ntd)
    return [], idx


def _handle_namespace(chunks, idx, header, ctx, module, td, lang, prefix, before, inline):
    ns = _namespace_header(header, lang)
    if ns is None:
        return None
    module.comments.extend(before + list(inline))
    module.comments.append(ir.Comment(ns, "line", "before"))
    body, idx = _parse_block(chunks, idx, "namespace", module, None, lang)
    for s in body:
        _fold_stmt_to_module_comments(s, module)
    return [], idx


_HEADER_HANDLERS = (
    ("if", lambda h, l: bool(re.match(r'^if\b', h)), _handle_if),
    ("while", lambda h, l: bool(re.match(r'^while\b', h)), _handle_while),
    ("loop", lambda h, l: l == "rust" and h.strip() == "loop", _handle_loop),
    ("for", lambda h, l: bool(re.match(r'^(?:for|foreach)\b', h)), _handle_for),
    ("fn", lambda h, l: _parse_fn_header(h, l) is not None, _handle_fn),
    ("type", lambda h, l: _type_header(h, l) is not None, _handle_type),
    ("namespace", lambda h, l: _namespace_header(h, l) is not None, _handle_namespace),
)


def _dispatch_header(chunks, idx, header, ctx, module, td, lang,
                     prefix, before, inline):
    for _kind, matches, handler in _HEADER_HANDLERS:
        if not matches(header, lang):
            continue
        result = handler(chunks, idx, header, ctx, module, td, lang,
                         prefix, before, inline)
        if result is not None:
            return result
    return None


# ---------------------------------------------------------------------------
# Block parser
# ---------------------------------------------------------------------------

def _parse_block(chunks, idx, ctx, module, td=None, lang=LANG):
    stmts: List[ir.Stmt] = []
    n = len(chunks)
    while idx < n:
        ch = chunks[idx]
        text = ch.text.strip()
        before = list(ch.before)
        before_stmts = [_comment_stmt(c) for c in before]
        prefix = [_comment_stmt(c) for c in ch.inline]

        if text.startswith('}'):
            stmts.extend(before_stmts)
            return stmts, idx + 1

        if ctx in ("module", "namespace"):
            if lang == "rust" and re.match(r'^use\b', text):
                # The chunk scanner splits at '}', so re-join a `use a::{b, c};`
                # statement from the chunks it produced.
                full = text
                j = idx + 1
                while j < n and not full.rstrip().endswith(';'):
                    full += chunks[j].text
                    j += 1
                module.imports.extend(_parse_imports(full, lang))
                module.comments.extend(before + list(ch.inline))
                idx = j
                continue
            if lang == "csharp" and re.match(r'^using\b', text):
                module.imports.extend(_parse_imports(text, lang))
                module.comments.extend(before + list(ch.inline))
                idx += 1
                continue

        if text.endswith('{'):
            header = text[:-1].strip()
            idx += 1  # body parsing starts at the chunk after the header

            result = _dispatch_header(
                chunks, idx, header, ctx, module, td, lang,
                before_stmts + prefix, before, list(ch.inline))
            if result is not None:
                new, idx = result
                stmts.extend(new)
                continue

            # Fallback: keep the unrecognised header verbatim, parse its body.
            stmts.extend(before_stmts + prefix)
            stmts.append(ir.Stmt("raw", raw=header))
            body, idx = _parse_block(chunks, idx, "block", module, td, lang)
            stmts.append(ir.Stmt("block", body=body))
            continue

        stmts.extend(before_stmts)
        stmts.extend(_parse_simple(text, lang))
        stmts.extend(prefix)
        idx += 1

    return stmts, idx


# ---------------------------------------------------------------------------
# Type members
# ---------------------------------------------------------------------------

def _member_method(chunks, idx, header, text, td, module, lang, ch):
    fn = _parse_fn_header(header, lang)
    if fn is None:
        return None
    fn.comments.extend(ch.inline)
    body, idx = _parse_block(chunks, idx, "function", module, td, lang)
    fn.body = body
    td.methods.append(fn)
    return idx


def _member_nested_type(chunks, idx, header, text, td, module, lang, ch):
    tinfo = _type_header(header, lang)
    if tinfo is None:
        return None
    kind, name, mods = tinfo
    ntd = ir.TypeDecl(name=name, kind=kind)
    if mods:
        ntd.comments.append(ir.Comment(mods, "line", "inline"))
    ntd.comments.extend(ch.inline)
    idx = _parse_members(chunks, idx, ntd, module, lang)
    module.types.append(ntd)
    return idx


def _member_cs_property(chunks, idx, header, text, td, module, lang, ch):
    pm = _CS_PROPERTY_RE.match(header)
    if not pm:
        return None
    n = len(chunks)
    td.fields.append(ir.Param(pm.group("name"), ir.parse_type(pm.group("type"))))
    accessors: List[str] = []
    depth = 1
    j = idx
    while j < n and depth > 0:
        piece = chunks[j].text.strip()
        if piece.startswith('}'):
            depth -= 1
        elif piece.endswith('{'):
            depth += 1
        if depth > 0:
            accessors.append(piece)
        j += 1
    original = header + " { " + " ".join(accessors) + " }"
    td.comments.append(ir.Comment(original, "line", "inline"))
    if j < n and chunks[j].text.strip().startswith('='):
        original += " " + chunks[j].text.strip()
        td.comments.append(ir.Comment(chunks[j].text.strip(), "line", "inline"))
        j += 1
    return j


def _member_rust_fields(chunks, idx, header, text, td, module, lang, ch):
    for part in _split_params(text[:-1] if text.endswith('}') else text):
        p = re.sub(r'^(?:pub(?:\([^)]*\))?\s+)?', '', part.strip())
        if ':' in p:
            fname, ftype = p.split(':', 1)
            td.fields.append(ir.Param(fname.strip(), ir.parse_type(ftype.strip())))
        elif p:
            td.fields.append(ir.Param(p, None))
    return idx


_MEMBER_BLOCK_HANDLERS = (
    ("method", lambda h, t, l, td: _parse_fn_header(h, l) is not None, _member_method),
    ("nested-type", lambda h, t, l, td: _type_header(h, l) is not None, _member_nested_type),
    ("cs-property", lambda h, t, l, td: l == "csharp" and _CS_PROPERTY_RE.match(h) is not None,
     _member_cs_property),
    ("rust-fields", lambda h, t, l, td: l == "rust" and td.kind in ("struct", "enum"),
     _member_rust_fields),
)


def _parse_members(chunks, idx, td: ir.TypeDecl, module: ir.Module, lang=LANG):
    n = len(chunks)
    while idx < n:
        ch = chunks[idx]
        text = ch.text.strip()
        td.comments.extend(ch.before)
        if text.startswith('}'):
            return idx + 1

        if text.endswith('{'):
            header = text[:-1].strip()
            idx += 1  # body parsing starts after the header chunk
            for _kind, matches, handler in _MEMBER_BLOCK_HANDLERS:
                if not matches(header, text, lang, td):
                    continue
                new_idx = handler(chunks, idx, header, text, td, module, lang, ch)
                if new_idx is not None:
                    idx = new_idx
                    break
            else:
                # Unknown member block: consume it, keep the original text.
                body, idx = _parse_block(chunks, idx, "block", module, td, lang)
                td.comments.append(ir.Comment(header, "line", "before"))
                for s in body:
                    if s.kind == "raw":
                        td.comments.append(ir.Comment(s.raw, "line", "before"))
            continue

        # A simple member is either a C# field or verbatim text in a comment.
        fm = _CS_FIELD_RE.match(text) if lang == "csharp" else None
        if fm:
            td.fields.append(ir.Param(fm.group("name"), ir.parse_type(fm.group("type"))))
            td.comments.append(ir.Comment(text, "line", "inline"))
        else:
            td.comments.append(ir.Comment(text, "line", "before"))
        idx += 1
    return idx


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse(source: str, lang: str = LANG) -> ir.Module:
    """Parse *source* into a source-faithful ``vibeir.Module``."""
    module = ir.Module(source_lang=lang)
    try:
        clean, recs = _strip_comments(source or "")
        chunks = _make_chunks(clean)
        trailing = _attach_comments(chunks, recs)
        body, _ = _parse_block(chunks, 0, "module", module, None, lang)
        for c in trailing:
            module.comments.append(c)
        # Module has no statement list: keep top-level code in a synthetic
        # function and expose the same list through a ``body`` alias.
        if body:
            taken = {f.name for f in module.functions}
            name = "main" if "main" not in taken else "__main__"
            while name in taken:
                name += "_"
            module.functions.append(ir.Function(name=name, body=list(body), is_top_level=True))
            setattr(module, "body", list(body))
    except Exception:
        # Last-ditch preservation: never lose source text.
        module.comments.append(ir.Comment(source or "", "line", "before"))
    return module
