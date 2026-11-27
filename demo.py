"""Hello-world demonstration of the TypeSharp Rusty++ snakio transpiler.

Run with:  python demo.py
"""
from __future__ import annotations

from cli import transpile

# Python source used as the single input for every translation.
HELLO_WORLD = 'print("Hello, World!")'

# All five supported target languages, in a stable, readable order.
TARGET_LANGUAGES = ("python", "rust", "csharp", "cpp", "typescript")


def main() -> None:
    print("=" * 60)
    print("TypeSharp Rusty++ snakio - hello world demo")
    print("Source (python):")
    print(HELLO_WORLD)
    print("=" * 60)

    for lang in TARGET_LANGUAGES:
        print()
        print("----- {} -----".format(lang))
        print()
        print(transpile(HELLO_WORLD, "python", lang))
        print()


if __name__ == "__main__":
    main()
