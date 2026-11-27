"""Command line interface and public transpile() helper for VibeIR.

Usage:
    python cli.py --from python --to rust input_file
    python cli.py --from python --to rust --dump-ir input_file
    echo 'print("Hello")' | python cli.py --from python --to rust -
    python cli.py --from python --to rust --input-dir src --output-dir out

Frontends and backends are imported lazily so that this module can be imported
before all of the language modules have been written.
"""
from __future__ import annotations

import argparse
import importlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional, Sequence, Set, Tuple

import vibeir


# Batch mode maps a language code to the source suffixes that belong to it.
# The first suffix is also the target suffix used when writing generated files.
SOURCE_SUFFIXES = {
    "python": (".py",),
    "rust": (".rs",),
    "csharp": (".cs",),
    "cpp": (".cpp", ".cc", ".cxx"),
    "typescript": (".ts",),
}

_FORMAT_TIMEOUT = 20  # seconds; a formatter must never hang the translation


def _check_language(lang: str, role: str) -> str:
    """Validate a language code against vibeir.LANGUAGES."""
    if lang not in vibeir.LANGUAGES:
        raise ValueError(
            "unknown {} language {!r}; expected one of: {}".format(
                role, lang, ", ".join(vibeir.LANGUAGES)
            )
        )
    return lang


def _frontend(lang: str):
    """Import and return the frontend module for ``lang`` (lazily)."""
    _check_language(lang, "source")
    return importlib.import_module("frontends.{}_frontend".format(lang))


def _backend(lang: str):
    """Import and return the backend module for ``lang`` (lazily)."""
    _check_language(lang, "target")
    return importlib.import_module("backends.{}_backend".format(lang))


def transpile_with_module(
    source: str, from_lang: str, to_lang: str, *, module_name: str = ""
) -> Tuple[str, vibeir.Module]:
    """Translate ``source`` and return both the emitted code and its VibeIR.

    Kept as a separate helper so the CLI can dump the IR with ``vibeir.dump``.
    ``module_name`` is stored on the parsed module so backends can use it as a
    namespace/module identifier for bulk builds.  It is keyword-only to keep
    the original positional API intact.
    """
    # Validate both codes before importing anything, so a bad target code is
    # reported even when no frontend/backend modules are available yet.
    _check_language(from_lang, "source")
    _check_language(to_lang, "target")
    frontend = _frontend(from_lang)
    backend = _backend(to_lang)

    parse = getattr(frontend, "parse", None)
    emit = getattr(backend, "emit", None)
    if not callable(parse):
        raise RuntimeError(
            "frontends.{}_frontend does not expose a callable parse()".format(from_lang)
        )
    if not callable(emit):
        raise RuntimeError(
            "backends.{}_backend does not expose a callable emit()".format(to_lang)
        )

    module = parse(source)
    if not isinstance(module, vibeir.Module):
        raise TypeError(
            "frontends.{}_frontend.parse() returned {}, expected vibeir.Module".format(
                from_lang, type(module).__name__
            )
        )
    module.name = module_name
    return emit(module), module


def transpile(source: str, from_lang: str, to_lang: str, *, module_name: str = "") -> str:
    """Translate source code from one language to another via VibeIR.

    ``module_name`` is keyword-only and defaults to ``""``; it is forwarded to
    the parsed module so backends may derive a per-module namespace/identifier.
    """
    return transpile_with_module(
        source, from_lang, to_lang, module_name=module_name
    )[0]


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------


def _format_exception(exc: BaseException, path: Optional[str] = None) -> str:
    """Render an exception for the CLI, using diagnostics.py when available.

    The diagnostics helper is imported lazily: it is owned by another module
    and may not exist yet.  Callers accept both ``format_exception(exc)`` and
    variants that take a path, so a missing helper only degrades the message,
    never the exit status.
    """
    formatter = None
    try:
        from diagnostics import format_exception as formatter  # type: ignore
    except ImportError:
        formatter = None

    if formatter is not None and callable(formatter):
        # Prefer the location-aware form (``path`` is keyword-only in the
        # current helper), then fall back to the simplest possible signature.
        attempts = []
        if path is not None:
            attempts.append(lambda: formatter(exc, path=path))  # type: ignore[operator]
            attempts.append(lambda: formatter(exc, path))  # type: ignore[operator]
        attempts.append(lambda: formatter(exc))  # type: ignore[operator]
        for attempt in attempts:
            try:
                text = attempt()
            except TypeError:
                continue  # incompatible signature, try the next one
            except Exception:
                break     # formatter itself is broken; fall back
            if isinstance(text, str) and text.strip():
                return text.rstrip()

    return str(exc) or type(exc).__name__


# ---------------------------------------------------------------------------
# Optional external formatters (best effort only)
# ---------------------------------------------------------------------------


def _warn(message: str, warned: Optional[Set[str]] = None) -> None:
    """Print a single-line warning; optionally de-duplicate repeated ones."""
    line = "warning: " + " ".join(str(message).split())
    if warned is not None:
        if line in warned:
            return
        warned.add(line)
    print(line, file=sys.stderr)


def _run_formatter(cmd, code: str, temp_suffix: Optional[str] = None) -> Optional[str]:
    """Run ``cmd`` and return its stdout, or None if it is unavailable/fails.

    With ``temp_suffix`` the code is written to a temporary file whose path is
    appended to ``cmd`` (clang-format); otherwise the code is piped to the
    formatter's stdin (rustfmt / deno fmt / prettier).
    """
    try:
        if temp_suffix:
            with tempfile.TemporaryDirectory() as tmpdir:
                src = os.path.join(tmpdir, "input" + temp_suffix)
                with open(src, "w", encoding="utf-8") as handle:
                    handle.write(code)
                proc = subprocess.run(
                    cmd + [src],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=_FORMAT_TIMEOUT,
                )
        else:
            proc = subprocess.run(
                cmd,
                input=code,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=_FORMAT_TIMEOUT,
            )
    except (OSError, subprocess.SubprocessError):
        return None

    if proc.returncode != 0:
        return None
    out = proc.stdout or ""
    return out if out.strip() else None


def _format_code(code: str, lang: str, warned: Optional[Set[str]] = None) -> str:
    """Try to format emitted code; always return usable (possibly raw) code."""
    if lang == "rust":
        if shutil.which("rustfmt") is None:
            _warn("rustfmt not found; leaving Rust output unformatted", warned)
            return code
        # rustfmt reads stdin when given no files; this avoids the filename
        # header that "--emit stdout <file>" prepends to its output.
        formatted = _run_formatter(["rustfmt"], code)
        if formatted is None:
            _warn("rustfmt failed; leaving Rust output unformatted", warned)
            return code
        return formatted

    if lang == "typescript":
        if shutil.which("deno"):
            formatted = _run_formatter(["deno", "fmt", "--ext", "ts", "-"], code)
            if formatted is not None:
                return formatted
        if shutil.which("npx"):
            # --no-install guarantees we never download prettier.
            formatted = _run_formatter(
                ["npx", "--no-install", "prettier", "--stdin-filepath", "input.ts"],
                code,
            )
            if formatted is not None:
                return formatted
        _warn(
            "no usable TypeScript formatter (deno fmt / npx prettier); "
            "leaving output unformatted",
            warned,
        )
        return code

    if lang == "cpp":
        if shutil.which("clang-format") is None:
            _warn("clang-format not found; leaving C++ output unformatted", warned)
            return code
        formatted = _run_formatter(["clang-format"], code, ".cpp")
        if formatted is None:
            _warn("clang-format failed; leaving C++ output unformatted", warned)
            return code
        return formatted

    _warn(
        "no formatter configured for {}; leaving output unformatted".format(lang),
        warned,
    )
    return code


# ---------------------------------------------------------------------------
# Argument parsing and CLI flows
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="Translate source code between languages using VibeIR.",
    )
    parser.add_argument(
        "--from",
        dest="from_lang",
        required=True,
        choices=vibeir.LANGUAGES,
        metavar="LANG",
        help="source language: {}".format(", ".join(vibeir.LANGUAGES)),
    )
    parser.add_argument(
        "--to",
        dest="to_lang",
        required=True,
        choices=vibeir.LANGUAGES,
        metavar="LANG",
        help="target language: {}".format(", ".join(vibeir.LANGUAGES)),
    )
    parser.add_argument(
        "--dump-ir",
        dest="dump_ir",
        action="store_true",
        help="print the VibeIR JSON dump to stderr",
    )
    parser.add_argument(
        "--input-dir",
        help="translate every matching source file in this directory",
    )
    parser.add_argument(
        "--output-dir",
        help="destination directory for batch mode (used with --input-dir)",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="include subdirectories when scanning --input-dir",
    )
    parser.add_argument(
        "--format",
        dest="do_format",
        action="store_true",
        help="run an external formatter on generated code when one is available",
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        help="path to the source file (omit or use '-' to read from stdin)",
    )
    return parser


def _run_batch(args: argparse.Namespace, warned: Set[str]) -> int:
    """Translate all matching files in --input-dir into --output-dir."""
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    if not input_dir.is_dir():
        print("input directory does not exist: {}".format(input_dir), file=sys.stderr)
        return 1

    suffixes = set(SOURCE_SUFFIXES[args.from_lang])
    target_suffix = SOURCE_SUFFIXES[args.to_lang][0]
    try:
        candidates = input_dir.rglob("*") if args.recursive else input_dir.iterdir()
        files = sorted(
            p for p in candidates
            if p.is_file() and p.suffix.lower() in suffixes
        )
    except OSError as exc:
        print(_format_exception(exc, str(input_dir)), file=sys.stderr)
        return 1

    translated = 0
    failed = 0
    for path in files:
        rel = path.relative_to(input_dir)
        out_path = output_dir / rel.with_suffix(target_suffix)
        try:
            source = path.read_text(encoding="utf-8")
            code, module = transpile_with_module(
                source, args.from_lang, args.to_lang, module_name=path.stem
            )
            if args.dump_ir:
                print(vibeir.dump(module), file=sys.stderr)
            if args.do_format:
                code = _format_code(code, args.to_lang, warned)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            with open(out_path, "w", encoding="utf-8") as handle:
                handle.write(code)
        except Exception as exc:  # one bad file must not stop the batch
            failed += 1
            print(_format_exception(exc, str(path)), file=sys.stderr)
        else:
            translated += 1

    print("{} translated, {} failed".format(translated, failed), file=sys.stderr)
    return 1 if failed else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if (args.input_dir is None) != (args.output_dir is None):
        parser.error("--input-dir and --output-dir must be given together")

    warned: Set[str] = set()
    if args.input_dir is not None:
        return _run_batch(args, warned)

    use_stdin = args.input_file is None or args.input_file == "-"
    label = "<stdin>" if use_stdin else args.input_file
    if use_stdin:
        try:
            source = sys.stdin.read()
        except OSError as exc:
            print(_format_exception(exc, label), file=sys.stderr)
            return 1
    else:
        try:
            with open(args.input_file, "r", encoding="utf-8") as handle:
                source = handle.read()
        except OSError as exc:
            print(_format_exception(exc, args.input_file), file=sys.stderr)
            return 1

    # stdin has no file identity, so leave the module name empty; a real file
    # contributes its stem as the module identifier.
    module_name = "" if use_stdin else Path(args.input_file).stem
    try:
        code, module = transpile_with_module(
            source, args.from_lang, args.to_lang, module_name=module_name
        )
    except Exception as exc:  # keep CLI failures readable instead of a traceback
        print(_format_exception(exc, label), file=sys.stderr)
        return 1

    if args.dump_ir:
        print(vibeir.dump(module), file=sys.stderr)
    if args.do_format:
        code = _format_code(code, args.to_lang, warned)
    print(code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
