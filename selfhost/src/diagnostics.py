"""Small, dependency-free helpers for readable one-line diagnostics.

The CLI must never print a traceback for an expected failure (bad input file,
unknown language, syntax error in source, ...).  This module turns an
exception into a compact ``path:line:col: message`` string using only public
attributes of the exception -- no traceback extraction, no ``traceback``
module, no source-file re-reading.

Public API:
    format_exception(exc, *, path=None, source=None) -> str
    format_diagnostics(items) -> str
    Diagnostic  -- optional structured representation with a nice __str__
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

__all__ = ["Diagnostic", "format_exception", "format_diagnostics"]

# These exceptions already say what went wrong in their message; repeating the
# class name would only add noise.
_SELF_DESCRIBING = frozenset({"SyntaxError", "IndentationError", "TabError"})
# OS errors carry "[Errno N] ..." which is more specific than the class name.
_ERRNO_PREFIX = "[errno"


def _message(exc: BaseException) -> str:
    """Return a single-line message for *exc* (empty messages use the class name)."""
    message = " ".join(str(exc).split())
    return message or type(exc).__name__


def _include_class_name(exc: BaseException, message: str) -> bool:
    """Decide whether the class name actually adds information to *message*.

    It is omitted for syntax-style errors (the location plus message is
    enough), for messages that already repeat the class name, and for errno
    messages.  For unexpected exceptions the class name is the only hint
    about what kind of failure occurred, so it is kept.
    """
    name = type(exc).__name__
    if message == name:
        return False
    if name in _SELF_DESCRIBING:
        return False
    if name.lower() in message.lower():
        return False
    if message.lower().startswith(_ERRNO_PREFIX):
        return False
    return True


def _location(exc: BaseException) -> Optional[str]:
    """Return ``line:col`` when the exception carries a position, else None."""
    line = getattr(exc, "lineno", None)
    col = getattr(exc, "offset", None)
    if line is None and col is None:
        return None
    return "{}:{}".format(
        line if isinstance(line, int) else "?",
        col if isinstance(col, int) else "?",
    )


def _snippet(exc: BaseException, source: Optional[str]) -> Optional[str]:
    """Return a short offending-line snippet, if one is available."""
    text = getattr(exc, "text", None) or source
    if not text:
        return None
    if not isinstance(text, str):
        text = str(text)
    if source and not getattr(exc, "text", None):
        # ``source`` may be a whole file: pick the reported line when possible.
        line = getattr(exc, "lineno", None)
        lines = source.splitlines()
        if isinstance(line, int) and 1 <= line <= len(lines):
            text = lines[line - 1]
    text = " ".join(text.split())
    if not text:
        return None
    if len(text) > 60:
        text = text[:57] + "..."
    return text


def _parts(
    exc: BaseException, path: Optional[str], source: Optional[str]
) -> tuple[Optional[str], Optional[str], Optional[str], str]:
    """Compute (path, line, col, message) used by both public helpers."""
    message = _message(exc)
    if _include_class_name(exc, message):
        message = "{}: {}".format(type(exc).__name__, message)
    snippet = _snippet(exc, source)
    if snippet:
        message += " (near: {!r})".format(snippet)
    line = getattr(exc, "lineno", None)
    col = getattr(exc, "offset", None)
    return (
        str(path) if path else None,
        str(line) if isinstance(line, int) else None,
        str(col) if isinstance(col, int) else None,
        message,
    )


def format_exception(
    exc: BaseException,
    *,
    path: Optional[str] = None,
    source: Optional[str] = None,
) -> str:
    """Format *exc* as a single readable diagnostic line.

    With a position (e.g. ``SyntaxError.lineno``/``offset``) the result is
    ``path:line:col: message``; without one it is ``path: message``, or just
    ``message`` when no ``path`` is given.  The exception class name is
    included only when it helps identify an otherwise opaque failure.
    ``source`` (optionally the whole source text) may add a short
    ``(near: '...')`` hint.  No traceback or stack frame is ever emitted.
    """
    path_str, line, col, message = _parts(exc, path, source)
    head = ":".join(part for part in (path_str, line, col) if part is not None)
    return "{}: {}".format(head, message) if head else message


def format_diagnostics(items: Iterable[object]) -> str:
    """Join already-formatted diagnostics into one line per item.

    ``None`` and blank entries are dropped; other objects are converted with
    :func:`str`, so both strings and :class:`Diagnostic` instances work.
    Returns an empty string when there is nothing to show.
    """
    lines = []
    for item in items:
        if item is None:
            continue
        text = str(item).strip()
        if text:
            lines.append(text)
    return "\n".join(lines)


@dataclass(frozen=True)
class Diagnostic:
    """A structured diagnostic: optional path/position plus a message."""

    path: Optional[str] = None
    line: Optional[int] = None
    col: Optional[int] = None
    message: str = ""

    def __str__(self) -> str:
        """Render as ``path:line:col: message`` (skipping missing fields)."""
        position = None
        if self.line is not None or self.col is not None:
            position = "{}:{}".format(
                self.line if self.line is not None else "?",
                self.col if self.col is not None else "?",
            )
        head = ":".join(
            part for part in (self.path, position) if part is not None and part != ""
        )
        return "{}: {}".format(head, self.message) if head else self.message

    @classmethod
    def from_exception(
        cls, exc: BaseException, *, path: Optional[str] = None, source: Optional[str] = None
    ) -> "Diagnostic":
        """Build a Diagnostic from *exc* using the same rules as format_exception."""
        path_str, line, col, message = _parts(exc, path, source)
        return cls(
            path=path_str,
            line=int(line) if line is not None else None,
            col=int(col) if col is not None else None,
            message=message,
        )


if __name__ == "__main__":
    # Tiny demo: two common CLI failures, formatted without any traceback.
    try:
        compile("x = (", "<demo>", "exec")
    except SyntaxError as exc:  # pragma: no cover - demonstration only
        print(format_exception(exc, path="demo.py", source="x = (\n"))
    print(
        format_exception(
            FileNotFoundError("[Errno 2] No such file or directory: 'nope.py'"),
            path="cli.py",
        )
    )
    print(format_diagnostics([Diagnostic("demo.py", 1, 5, "invalid syntax")]))
