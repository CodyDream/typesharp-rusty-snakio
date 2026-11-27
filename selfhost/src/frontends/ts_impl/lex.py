"""TypeScript tokenizer / comment scanning.

A small hand-written scanner: whitespace, line/block comments (with style and
placement), strings (including backtick templates), numbers and identifiers.
Comments are collected separately from tokens and attached later by line.
"""
from __future__ import annotations

import re
from typing import List, Tuple


_PUNCT = [
    ">>>=", "===", "!==", ">>>", "**=", "&&=", "||=", "??=", "...", "=>",
    "==", "!=", "<=", ">=", "&&", "||", "??", "++", "--", "+=", "-=",
    "*=", "/=", "%=", "&=", "|=", "^=", "<<", ">>", "?.", "**",
]
_PUNCT.sort(key=len, reverse=True)

_MODIFIERS = {"public", "private", "protected", "static", "readonly",
               "abstract", "override", "declare"}


class _Tok:
    __slots__ = ("kind", "value", "line", "col")

    def __init__(self, kind: str, value: str, line: int, col: int) -> None:
        self.kind = kind
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"_Tok({self.kind}, {self.value!r}, {self.line})"


class _Cmt:
    __slots__ = ("text", "style", "placement", "line")

    def __init__(self, text: str, style: str, placement: str, line: int) -> None:
        self.text = text
        self.style = style
        self.placement = placement
        self.line = line


def _clean_block(raw: str) -> str:
    lines: List[str] = []
    for line in raw.split("\n"):
        piece = line.strip()
        if piece.startswith("*"):
            piece = piece[1:].strip()
        lines.append(piece)
    return "\n".join(lines).strip()


def _unescape(text: str) -> str:
    repl = {
        "\\n": "\n", "\\r": "\r", "\\t": "\t", "\\0": "\0",
        "\\b": "\b", "\\f": "\f", "\\v": "\v",
        '\\"': '"', "\\'": "'", "\\\\": "\\",
    }
    out: List[str] = []
    i = 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            pair = text[i:i + 2]
            if pair in repl:
                out.append(repl[pair])
                i += 2
                continue
            uni = re.match(r"\\u([0-9a-fA-F]{4})", text[i:])
            if uni:
                try:
                    out.append(chr(int(uni.group(1), 16)))
                    i += 6
                    continue
                except ValueError:
                    pass
        out.append(text[i])
        i += 1
    return "".join(out)


def _tokenize(source: str) -> Tuple[List[_Tok], List[_Cmt]]:
    tokens: List[_Tok] = []
    comments: List[_Cmt] = []
    n = len(source)
    i = 0
    line = 1
    line_start = 0

    def advance(text: str) -> None:
        nonlocal i, line, line_start
        for offset, ch in enumerate(text):
            if ch == "\n":
                line += 1
                line_start = i + offset + 1
        i += len(text)

    while i < n:
        ch = source[i]
        if ch == "\n":
            advance("\n")
            continue
        if ch in " \t\r\f\v":
            advance(ch)
            continue

        col = i - line_start

        if source.startswith("//", i):
            end = source.find("\n", i)
            if end < 0:
                end = n
            text = source[i + 2:end].strip()
            placement = "inline" if source[line_start:i].strip() else "before"
            comments.append(_Cmt(text, "line", placement, line))
            advance(source[i:end])
            continue

        if source.startswith("/*", i):
            close = source.find("*/", i + 2)
            end = n if close < 0 else close + 2
            raw = source[i:end]
            style = "doc" if raw.startswith("/**") else "block"
            inner = raw[2:] if raw.endswith("*/") else raw[2:]
            if inner.endswith("*/"):
                inner = inner[:-2]
            placement = "inline" if source[line_start:i].strip() else "before"
            comments.append(_Cmt(_clean_block(inner), style, placement, line))
            advance(raw)
            continue

        if ch in "\"'`":
            quote = ch
            j = i + 1
            while j < n:
                if source[j] == "\\":
                    j += 2
                    continue
                if source[j] == quote:
                    j += 1
                    break
                if source[j] == "\n" and quote != "`":
                    break
                j += 1
            raw = source[i:j]
            tokens.append(_Tok("string", raw, line, col))
            advance(raw)
            continue

        if ch.isdigit() or (ch == "." and i + 1 < n and source[i + 1].isdigit()):
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in "._"):
                j += 1
            raw = source[i:j]
            tokens.append(_Tok("number", raw, line, col))
            advance(raw)
            continue

        if ch.isalpha() or ch in "_$":
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in "_$"):
                j += 1
            raw = source[i:j]
            tokens.append(_Tok("ident", raw, line, col))
            advance(raw)
            continue

        matched = None
        for punct in _PUNCT:
            if source.startswith(punct, i):
                matched = punct
                break
        if matched is None:
            matched = ch
        tokens.append(_Tok("punct", matched, line, col))
        advance(matched)

    tokens.append(_Tok("eof", "", line, i - line_start))
    return tokens, comments
