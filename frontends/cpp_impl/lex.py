"""C++ comment / line scanning.

Physical lines are stripped of comments while retaining the original text,
then logical continuation lines are merged and braces are expanded into their
own segments so block parsing is depth driven.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

import vibeir


@dataclass
class Seg:
    """One logical code segment (comments already extracted)."""
    code: str
    raw: str
    no: int
    comments: List[vibeir.Comment] = field(default_factory=list)


def _clean_block(text: str) -> str:
    out = []
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("*"):
            s = s[1:].strip()
        out.append(s)
    return "\n".join(out)


def _make_comment(text: str, style: str, placement: str) -> vibeir.Comment:
    t = text.strip()
    if t.startswith("///") or t.startswith("//!"):
        style, t = "doc", t[3:].strip()
    elif t.startswith("//"):
        t = t[2:].strip()
    elif t.startswith("/**"):
        style = "doc"
        t = t[3:]
        if t.endswith("*/"):
            t = t[:-2]
        t = _clean_block(t)
    elif t.startswith("/*"):
        style = "block" if style != "doc" else "doc"
        t = t[2:]
        if t.endswith("*/"):
            t = t[:-2]
        t = _clean_block(t)
    return vibeir.Comment(text=t.strip(), style=style, placement=placement)


def _scan_lines(source: str) -> List[Seg]:
    """Strip comments from every physical line and remember them separately."""
    units: List[Seg] = []
    in_block = False
    block_buf: List[str] = []
    block_style = "block"

    for no, line in enumerate(source.splitlines(), 1):
        chars: List[str] = []
        comments: List[vibeir.Comment] = []
        i, n = 0, len(line)
        in_str = in_char = esc = False

        while i < n:
            c = line[i]
            if in_block:
                if c == "*" and i + 1 < n and line[i + 1] == "/":
                    block_buf.append("*/")
                    comments.append(
                        _make_comment("".join(block_buf), block_style,
                                      "inline" if "".join(chars).strip() else "before")
                    )
                    block_buf, in_block = [], False
                    i += 2
                else:
                    block_buf.append(c)
                    i += 1
                continue
            if in_str:
                chars.append(c)
                if esc:
                    esc = False
                elif c == "\\":
                    esc = True
                elif c == '"':
                    in_str = False
                i += 1
                continue
            if in_char:
                chars.append(c)
                if esc:
                    esc = False
                elif c == "\\":
                    esc = True
                elif c == "'":
                    in_char = False
                i += 1
                continue
            if c == '"':
                in_str = True
                chars.append(c)
                i += 1
                continue
            if c == "'":
                in_char = True
                chars.append(c)
                i += 1
                continue
            if c == "/" and i + 1 < n and line[i + 1] == "/":
                body = line[i + 2:]
                style = "doc" if body.startswith(("/", "!")) else "line"
                comments.append(
                    _make_comment("//" + body, style,
                                  "inline" if "".join(chars).strip() else "before")
                )
                break
            if c == "/" and i + 1 < n and line[i + 1] == "*":
                block_style = "doc" if (i + 2 < n and line[i + 2] == "*") else "block"
                block_buf = ["/**"] if block_style == "doc" else ["/*"]
                i += 3 if block_style == "doc" else 2
                in_block = True
                continue
            chars.append(c)
            i += 1

        if in_block:
            block_buf.append("\n")
        units.append(Seg("".join(chars).strip(), line, no, comments))

    if in_block:
        units.append(Seg("", "", len(source.splitlines()) + 1,
                         [_make_comment("".join(block_buf), block_style, "before")]))
    return units


def _needs_continuation(code: str) -> bool:
    s = code.strip()
    if not s:
        return False
    if s.endswith("\\"):
        return True
    depth, in_str, in_char, esc = 0, False, False, False
    for c in s:
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if in_char:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == "'":
                in_char = False
            continue
        if c == '"':
            in_str = True
        elif c == "'":
            in_char = True
        elif c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
    if depth > 0:
        return True
    # NB: a trailing ':' is deliberately *not* treated as a continuation: it
    # usually terminates a class access specifier (`public:`) or a label.
    return bool(re.search(
        r"(?:\+|-|\*|/|%|=|,|&&|\|\||==|!=|<=|>=|<<|>>|&|\||\^|\?)$", s))


def _merge_continuations(units: List[Seg]) -> List[Seg]:
    merged: List[Seg] = []
    cur: Seg | None = None
    for u in units:
        if cur is None:
            if u.code:
                cur = Seg(u.code, u.raw, u.no, list(u.comments))
            else:
                merged.append(Seg("", u.raw, u.no, list(u.comments)))
            continue
        if _needs_continuation(cur.code):
            cur.code = cur.code + " " + u.code if u.code else cur.code
            cur.raw += "\n" + u.raw
            cur.comments.extend(u.comments)
            continue
        merged.append(cur)
        if u.code:
            cur = Seg(u.code, u.raw, u.no, list(u.comments))
        else:
            merged.append(Seg("", u.raw, u.no, list(u.comments)))
            cur = None
    if cur is not None:
        merged.append(cur)
    return merged


def _protect_init_braces(code: str):
    """Mask ``= { ... }`` initializer groups so brace expansion keeps them.

    Brace expansion turns every ``{`` / ``}`` into its own segment — correct
    for blocks, but an array declaration such as ``double a[4] = {1.0, 2.0}``
    must stay ONE statement.  Braces that directly follow ``=`` are replaced
    by placeholder characters; ``unmask`` restores them afterwards.
    Returns ``(masked_code, unmask)``.
    """
    out: List[str] = []
    i, n = 0, len(code)
    in_str = in_char = esc = False
    prev = ""
    while i < n:
        c = code[i]
        if in_str or in_char:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif in_str and c == '"':
                in_str, prev = False, '"'
            elif in_char and c == "'":
                in_char, prev = False, "'"
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if c == "'":
            in_char = True
            out.append(c)
            i += 1
            continue
        if c == "{" and prev == "=":
            # An initializer group: mask every brace up to the matching close.
            depth, j, buf = 0, i, []
            while j < n:
                cj = code[j]
                if cj in ('"', "'"):
                    q = cj
                    buf.append(cj)
                    j += 1
                    while j < n:
                        buf.append(code[j])
                        if code[j] == "\\":
                            j += 2
                            continue
                        if code[j] == q:
                            break
                        j += 1
                    j += 1
                    continue
                if cj == "{":
                    depth += 1
                    buf.append("\x01")
                elif cj == "}":
                    depth -= 1
                    buf.append("\x02")
                    if depth == 0:
                        j += 1
                        break
                else:
                    buf.append(cj)
                j += 1
            out.append("".join(buf))
            i = j
            prev = "}"
            continue
        out.append(c)
        if not c.isspace():
            prev = c
        i += 1

    def unmask(text: str) -> str:
        return text.replace("\x01", "{").replace("\x02", "}")

    return "".join(out), unmask


def _expand_braces(line: Seg) -> List[Seg]:
    """Turn braces into their own segments so block parsing is depth driven."""
    code = line.code
    if not code:
        return [Seg("", line.raw, line.no, list(line.comments))]
    code, unmask = _protect_init_braces(code)

    pieces: List[tuple[str, str]] = []
    buf: List[str] = []
    in_str = in_char = esc = False
    for c in code:
        if in_str:
            buf.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if in_char:
            buf.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == "'":
                in_char = False
            continue
        if c == '"':
            in_str = True
            buf.append(c)
            continue
        if c == "'":
            in_char = True
            buf.append(c)
            continue
        if c in "{}":
            head = "".join(buf).strip()
            if head:
                pieces.append(("code", head))
            pieces.append(("brace", c))
            buf = []
            continue
        buf.append(c)
    tail = "".join(buf).strip()
    if tail:
        pieces.append(("code", tail))
    if not pieces:
        return [Seg("", line.raw, line.no, list(line.comments))]

    result: List[Seg] = []
    for idx, (_, text) in enumerate(pieces):
        comments = list(line.comments) if idx == len(pieces) - 1 else []
        if text == ";":  # stray semicolon after a class / block
            continue
        restored = unmask(text)
        result.append(Seg(restored, restored, line.no, comments))
    if not result:
        result.append(Seg("", line.raw, line.no, list(line.comments)))
    # keep comments alive even if the semicolon was the only last segment
    if result and result[-1].comments != line.comments and line.comments:
        for c in line.comments:
            if c not in result[-1].comments:
                result[-1].comments.append(c)
    return result
