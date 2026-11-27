"""Duck-typing demonstration of the TypeSharp Rusty++ snakio transpiler.

Reads ``examples/duck_typing.py`` and transpiles it from Python into all five
supported target languages, printing each generated file under a clear label.

Run with:
    python demo_duck.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# Make sure the repository root is importable even when run from elsewhere.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cli import transpile  # noqa: E402  (import after sys.path adjustment)

EXAMPLE = ROOT / "examples" / "duck_typing.py"

# All five supported target languages, in a stable, readable order.
TARGET_LANGUAGES = ("python", "rust", "csharp", "cpp", "typescript")


def main() -> None:
    source = EXAMPLE.read_text(encoding="utf-8")

    print("=" * 68)
    print("TypeSharp Rusty++ snakio - duck / structural typing demo")
    print("Source: examples/duck_typing.py")
    print("=" * 68)

    emitted = []
    failed = []
    for lang in TARGET_LANGUAGES:
        try:
            code = transpile(source, "python", lang)
        except Exception as exc:  # one broken target must not hide the others
            failed.append(lang)
            print()
            print("----- {} (FAILED: {}) -----".format(lang, exc))
            continue
        emitted.append(lang)
        print()
        print("----- {} -----".format(lang))
        print()
        print(code.rstrip("\n"))
        print()

    print("=" * 68)
    print("Emitted successfully: {}".format(", ".join(emitted) or "(none)"))
    if failed:
        print("Failed: {}".format(", ".join(failed)))
    print("=" * 68)


if __name__ == "__main__":
    main()
