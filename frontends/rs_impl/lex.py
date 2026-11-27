"""Lexing / comment scanning for the C-style frontends (Rust, C#).

Blanks out comments while preserving offsets, collects first-class comment
records with style/placement, and splits code into ``;`` / ``{`` / ``}``
chunks.  Purely mechanical: offsets are kept so comments can be reattached to
the statement that follows or shares a line with them.
"""
from __future__ import annotations

import bisect
import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

try:  # package import (cli.py / tests)
    from ... import vibeir as ir
except (ImportError, ValueError):  # direct import / script use
    import vibeir as ir


@dataclass
class _CommentRec:
    start: int
    end: int
    line: int
    comment: ir.Comment


@dataclass
class _Chunk:
    """A piece of code terminated by ';', '{' or '}' at top bracket depth."""
    text: str
    start: int
    end: int
    line_start: int
    line_end: int
    before: List[ir.Comment] = field(default_factory=list)
    inline: List[ir.Comment] = field(default_factory=list)


def _string_end(s: str, i: int) -> Optional[int]:
    """Index just past a string literal starting at *i*, or None."""
    n = len(s)
    # Rust raw strings: r#"..."#, br##"..."##
    m = re.match(r'(?:[rR][bB]?|[bB][rR])?(#+)"', s[i:])
    if m and m.group(1):
        close = '"' + m.group(1)
        j = s.find(close, i + m.end())
        return None if j < 0 else j + len(close)
    # C# style verbatim string (harmless here)
    if s.startswith('@"', i):
        j = i + 2
        while j < n:
            if s[j] == '"':
                if j + 1 < n and s[j + 1] == '"':
                    j += 2
                    continue
                return j + 1
            j += 1
        return None
    m = re.match(r'(?:[rR][bB]?|[bB][rR]|[@$])?"', s[i:])
    if not m:
        return None
    j = i + m.end()
    while j < n:
        if s[j] == '\\':
            j += 2
            continue
        if s[j] == '"':
            return j + 1
        if s[j] == '\n':
            return j
        j += 1
    return None


def _char_end(s: str, i: int) -> Optional[int]:
    """Index just past a character literal; None for Rust lifetimes like 'a."""
    if s[i] != "'":
        return None
    j = i + 1
    if j >= len(s):
        return None
    if s[j] == '\\':
        j += 2
    else:
        j += 1
    if j < len(s) and s[j] == "'":
        return j + 1
    return None


def _line_index(text: str):
    newlines = [m.start() for m in re.finditer('\n', text)]

    def line_at(pos: int) -> int:
        return bisect.bisect_right(newlines, pos) + 1

    return line_at


# Comment introducers keyed by the delimiter found by the scanner.  The value
# selects how the raw body is trimmed and what ``style`` the Comment receives.
_COMMENT_OPENERS = {
    "//": "line",
    "///": "doc",
    "/*": "block",
    "/**": "doc",
}


def _strip_comments(source: str) -> Tuple[str, List[_CommentRec]]:
    """Blank out comments (preserving offsets/newlines) and collect them."""
    clean = list(source)
    recs: List[_CommentRec] = []
    n = len(source)
    line_at = _line_index(source)
    i = 0
    while i < n:
        c = source[i]
        se = _string_end(source, i)
        if se is not None and c in '"rRbB@$':
            i = se
            continue
        ce = _char_end(source, i)
        if ce is not None:
            i = ce
            continue

        if c == '/' and i + 1 < n and source[i + 1] == '/':
            j = source.find('\n', i)
            if j < 0:
                j = n
            line_start = source.rfind('\n', 0, i) + 1
            inline = bool(source[line_start:i].strip())
            style = _COMMENT_OPENERS["///"] if source.startswith('///', i) \
                else _COMMENT_OPENERS["//"]
            raw = source[i + (3 if style == "doc" else 2):j]
            recs.append(_CommentRec(
                i, j, line_at(i),
                ir.Comment(raw.strip(), style, "inline" if inline else "before")))
            for k in range(i, j):
                clean[k] = ' '
            i = j
            continue

        if c == '/' and i + 1 < n and source[i + 1] == '*':
            j = source.find('*/', i + 2)
            if j < 0:
                j = n - 2
            end = min(n, j + 2)
            line_start = source.rfind('\n', 0, i) + 1
            inline = bool(source[line_start:i].strip())
            style = _COMMENT_OPENERS["/**"] if source.startswith('/**', i) \
                else _COMMENT_OPENERS["/*"]
            block = source[i:end]
            lines = block.split('\n')
            for k, ln in enumerate(lines):
                t = ln.strip()
                if k == 0:
                    t = t[2:].lstrip('*').strip()
                if k == len(lines) - 1 and t.endswith('*/'):
                    t = t[:-2].strip()
                elif k > 0:
                    t = t.lstrip('*').strip()
                if t:
                    recs.append(_CommentRec(
                        i, i + len(block), line_at(i) + k,
                        ir.Comment(t, style, "inline" if (inline and k == 0) else "before")))
            for k in range(i, end):
                if clean[k] != '\n':
                    clean[k] = ' '
            i = end
            continue
        i += 1
    return ''.join(clean), recs


def _make_chunks(clean: str) -> List[_Chunk]:
    n = len(clean)
    line_at = _line_index(clean)
    chunks: List[_Chunk] = []
    start = 0
    depth = 0
    i = 0
    while i < n:
        c = clean[i]
        se = _string_end(clean, i)
        if se is not None and c in '"rRbB@$':
            i = se
            continue
        ce = _char_end(clean, i)
        if ce is not None:
            i = ce
            continue
        if c in '([':
            depth += 1
        elif c in ')]':
            depth = max(0, depth - 1)
        elif depth == 0 and c in ';{}':
            text = clean[start:i + 1].strip()
            if text:
                first = start + (len(clean[start:i + 1]) - len(clean[start:i + 1].lstrip()))
                chunks.append(_Chunk(text, first, i + 1, line_at(first), line_at(i)))
            start = i + 1
        i += 1
    tail = clean[start:].strip()
    if tail:
        first = start + (len(clean[start:]) - len(clean[start:].lstrip()))
        chunks.append(_Chunk(tail, first, n, line_at(first), line_at(max(0, n - 1))))
    return chunks


def _attach_comments(chunks: List[_Chunk], recs: List[_CommentRec]) -> List[ir.Comment]:
    """Attach comment records to chunks; return those with no home (trailing)."""
    trailing: List[ir.Comment] = []
    for rec in recs:
        c = rec.comment
        placed = False
        if c.placement == "inline":
            cands = [ch for ch in chunks
                     if ch.line_start <= rec.line <= ch.line_end and ch.end <= rec.start]
            if cands:
                cands[-1].inline.append(c)
                placed = True
        if not placed:
            target = next((ch for ch in chunks if ch.start >= rec.end), None)
            if target is not None:
                target.before.append(c)
            else:
                trailing.append(c)
    return trailing
