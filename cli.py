"""Command line interface and public transpile() helper for VibeIR.

Usage:
    python cli.py --from python --to rust input_file
    python cli.py --from python --to rust --dump-ir input_file

Frontends and backends are imported lazily so that this module can be imported
before all of the language modules have been written.
"""
from __future__ import annotations

import argparse
import importlib
import sys
from typing import Optional, Sequence, Tuple

import vibeir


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


def transpile_with_module(source: str, from_lang: str, to_lang: str) -> Tuple[str, vibeir.Module]:
    """Translate ``source`` and return both the emitted code and its VibeIR.

    Kept as a separate helper so the CLI can dump the IR with ``vibeir.dump``.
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
    return emit(module), module


def transpile(source: str, from_lang: str, to_lang: str) -> str:
    """Translate source code from one language to another via VibeIR."""
    return transpile_with_module(source, from_lang, to_lang)[0]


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
    parser.add_argument("input_file", help="path to the source file")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        with open(args.input_file, "r", encoding="utf-8") as handle:
            source = handle.read()
    except OSError as exc:
        print("cli.py: could not read {}: {}".format(args.input_file, exc), file=sys.stderr)
        return 1

    try:
        code, module = transpile_with_module(source, args.from_lang, args.to_lang)
    except Exception as exc:  # keep CLI failures readable instead of a traceback
        print("cli.py: transpilation failed: {}".format(exc), file=sys.stderr)
        return 1

    if args.dump_ir:
        print(vibeir.dump(module), file=sys.stderr)
    print(code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
