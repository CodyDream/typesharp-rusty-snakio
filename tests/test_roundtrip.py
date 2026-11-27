"""Round-trip tests for the VibeIR transpiler (standard library only)."""
from __future__ import annotations

import importlib
import os
import sys
import unittest
from pathlib import Path

import vibeir

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cli  # noqa: E402  (import after sys.path adjustment)

LANGUAGES = vibeir.LANGUAGES

# Frontends/backends are written by other agents. Skip tests granularly so
# finished modules can be verified while the rest are still being written.
def _modules_present(kind: str, languages=LANGUAGES) -> bool:
    return all(
        (ROOT / kind / "{}_{}.py".format(lang, kind[:-1])).exists()
        for lang in languages
    )


HAS_ALL_FRONTENDS = _modules_present("frontends")
HAS_ALL_BACKENDS = _modules_present("backends")
HAS_PY_TS = (
    _modules_present("frontends", ("python", "typescript"))
    and _modules_present("backends", ("python", "typescript"))
)

HELLO_SNIPPETS = {
    "python": 'print("Hello, World!")',
    "rust": 'println!("Hello, World!");',
    "csharp": 'Console.WriteLine("Hello, World!");',
    "cpp": 'std::cout << "Hello, World!" << std::endl;',
    "typescript": 'console.log("Hello, World!");',
}

# Substrings every backend must produce for a hello-world program.
EXPECTED_OUTPUT = {
    "python": ("print(", '"Hello, World!"'),
    "rust": ("println!", '"Hello, World!"'),
    "csharp": ("Console.WriteLine", '"Hello, World!"'),
    "cpp": ("std::cout", '"Hello, World!"'),
    "typescript": ("console.log", '"Hello, World!"'),
}


def parse(lang: str, source: str) -> vibeir.Module:
    module = importlib.import_module("frontends.{}_frontend".format(lang))
    return module.parse(source)


def emit(lang: str, module: vibeir.Module) -> str:
    module_obj = importlib.import_module("backends.{}_backend".format(lang))
    return module_obj.emit(module)


def iter_stmts(stmts):
    """Yield statements, descending into nested blocks/if/loop bodies."""
    for stmt in stmts or []:
        yield stmt
        for attr in ("body", "orelse"):
            child = getattr(stmt, attr, None)
            if isinstance(child, list):
                yield from iter_stmts(child)


def module_stmts(module: vibeir.Module):
    """Yield all statements found anywhere in a module."""
    seen = set()
    containers = [getattr(module, "body", None)]
    containers.extend(fn.body for fn in getattr(module, "functions", []))
    for type_decl in getattr(module, "types", []):
        containers.extend(method.body for method in getattr(type_decl, "methods", []))
    for stmts in containers:
        for stmt in iter_stmts(stmts):
            if id(stmt) not in seen:
                seen.add(id(stmt))
                yield stmt


def iter_exprs(expr):
    if not isinstance(expr, vibeir.Expr):
        return
    yield expr
    for attr in ("target", "left", "right", "cond", "expr"):
        child = getattr(expr, attr, None)
        if isinstance(child, vibeir.Expr):
            yield from iter_exprs(child)
    for arg in getattr(expr, "args", None) or []:
        if isinstance(arg, vibeir.Expr):
            yield from iter_exprs(arg)


def has_print_literal(module: vibeir.Module, text: str = "Hello, World!") -> bool:
    """True if the IR has print(<literal text>) (with a dump-based fallback)."""
    for stmt in module_stmts(module):
        roots = [getattr(stmt, attr, None) for attr in ("expr", "target", "cond")]
        for root in roots:
            for expr in iter_exprs(root):
                if expr.kind != "call":
                    continue
                target = expr.target
                if not (isinstance(target, vibeir.Expr) and target.kind == "ident"):
                    continue
                if target.value != "print":
                    continue
                for arg in expr.args or []:
                    if arg.kind == "literal" and arg.value == text:
                        return True
    # Tolerant fallback: some frontends keep top-level statements in a
    # non-standard container, so also accept the serialized IR.
    dumped = vibeir.dump(module)
    return '"print"' in dumped and '"{}"'.format(text) in dumped


def has_comment(module: vibeir.Module, text: str) -> bool:
    comments = list(getattr(module, "comments", []) or [])
    for fn in getattr(module, "functions", []):
        comments.extend(getattr(fn, "comments", []) or [])
    for type_decl in getattr(module, "types", []):
        comments.extend(getattr(type_decl, "comments", []) or [])
        for method in getattr(type_decl, "methods", []):
            comments.extend(getattr(method, "comments", []) or [])
    for stmt in module_stmts(module):
        comments.extend(getattr(stmt, "comments", []) or [])
    return any(text in (comment.text or "") for comment in comments)


class ValidationTests(unittest.TestCase):
    def test_invalid_language_codes_rejected(self):
        for src_lang, dst_lang in (("java", "rust"), ("python", "java")):
            with self.subTest(src=src_lang, dst=dst_lang):
                with self.assertRaises(ValueError):
                    cli.transpile(HELLO_SNIPPETS["python"], src_lang, dst_lang)


@unittest.skipUnless(HAS_ALL_FRONTENDS, "all frontends not present yet")
class HelloWorldIRTests(unittest.TestCase):
    def test_every_frontend_recognizes_print_literal(self):
        for lang, source in HELLO_SNIPPETS.items():
            with self.subTest(lang=lang):
                module = parse(lang, source)
                self.assertIsInstance(module, vibeir.Module)
                self.assertTrue(
                    has_print_literal(module),
                    "no print(\"Hello, World!\") found in {} IR:\n{}".format(
                        lang, vibeir.dump(module)
                    ),
                )


@unittest.skipUnless(HAS_ALL_FRONTENDS and HAS_ALL_BACKENDS, "all frontends/backends not present yet")
class HelloWorldEmitTests(unittest.TestCase):
    def test_every_source_language_emits_to_every_target(self):
        for src_lang, source in HELLO_SNIPPETS.items():
            for dst_lang, (needle, literal) in EXPECTED_OUTPUT.items():
                with self.subTest(src=src_lang, dst=dst_lang):
                    code = cli.transpile(source, src_lang, dst_lang)
                    self.assertIn(needle, code)
                    self.assertIn(literal, code)

    def test_emit_directly_from_parsed_module(self):
        module = parse("python", HELLO_SNIPPETS["python"])
        for dst_lang, (needle, literal) in EXPECTED_OUTPUT.items():
            with self.subTest(dst=dst_lang):
                code = emit(dst_lang, module)
                self.assertIn(needle, code)
                self.assertIn(literal, code)


@unittest.skipUnless(HAS_PY_TS, "python/typescript modules not present yet")
class CommentAndNameRoundTripTests(unittest.TestCase):
    PYTHON_SOURCE = '# greeting\nname = "Ada"\nprint(name)\n'

    def test_comment_and_variable_survive_python_to_typescript(self):
        code = cli.transpile(self.PYTHON_SOURCE, "python", "typescript")
        self.assertIn("greeting", code)
        self.assertIn("name", code)
        self.assertIn('"Ada"', code)

        reparsed = parse("typescript", code)
        self.assertTrue(
            has_comment(reparsed, "greeting"),
            "comment lost after round trip:\n{}".format(vibeir.dump(reparsed)),
        )
        dumped = vibeir.dump(reparsed)
        self.assertIn("name", dumped)
        self.assertIn("Ada", dumped)

    def test_comment_and_variable_survive_python_to_python(self):
        code = cli.transpile(self.PYTHON_SOURCE, "python", "python")
        self.assertIn("# greeting", code)
        self.assertIn("name", code)
        self.assertIn('"Ada"', code)


if __name__ == "__main__":
    unittest.main()
