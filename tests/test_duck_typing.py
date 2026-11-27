"""Duck-typing example and dedicated tests (standard library only).

The assertions are deliberately tolerant: they look for characteristic
substrings in each emitted language rather than comparing whole files.  A
target whose duck support has not landed yet fails its own subtest with a
clear message; no other module is modified to make a test pass.
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

import vibeir

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cli  # noqa: E402  (import after sys.path adjustment)
from frontends import python_frontend  # noqa: E402

EXAMPLE = ROOT / "examples" / "duck_typing.py"
TARGETS = ("python", "typescript", "rust", "csharp", "cpp")

# Any ONE of these substrings counts as a native structural construct.
STRUCTURAL_NEEDLES = {
    "python": ("Protocol", "hasattr", "isinstance"),
    "typescript": ("interface", " in "),
    "rust": ("trait",),
    "csharp": ("interface", "where T"),
    "cpp": ("concept", "requires"),
}

# Patterns that must never appear in a non-Python backend's output.
PYTHON_LEAKS = (
    ("f-string prefix", re.compile(r"(?<![A-Za-z0-9_'\"])f['\"]")),
    ("lambda task:", re.compile(r"\blambda\s+task\s*:")),
    ("Python comprehension",
     re.compile(r"\[[^\]\n]*\bfor\b[^\]\n]*\bin\b[^\]\n]*\]")),
)


def iter_stmts(stmts):
    """Yield statements, descending into nested blocks/if/loop bodies."""
    for stmt in stmts or []:
        yield stmt
        for attr in ("body", "orelse"):
            child = getattr(stmt, attr, None)
            if isinstance(child, list):
                yield from iter_stmts(child)


def module_stmts(module):
    """Yield every statement reachable from a module."""
    containers = [getattr(module, "body", None)]
    containers.extend(fn.body for fn in getattr(module, "functions", []))
    for decl in getattr(module, "types", []):
        containers.extend(method.body for method in getattr(decl, "methods", []))
    for stmts in containers:
        yield from iter_stmts(stmts)


def iter_exprs(expr):
    """Yield an expression and all of its nested children."""
    if not isinstance(expr, vibeir.Expr):
        return
    yield expr
    for attr in ("target", "left", "right", "cond", "expr"):
        child = getattr(expr, attr, None)
        if isinstance(child, vibeir.Expr):
            yield from iter_exprs(child)
    for arg in getattr(expr, "args", None) or []:
        yield from iter_exprs(arg)
    data = getattr(expr, "data", None)
    if isinstance(data, dict):
        for value in data.values():
            if isinstance(value, vibeir.Expr):
                yield from iter_exprs(value)
            elif isinstance(value, dict):
                for nested in value.values():
                    yield from iter_exprs(nested)
            elif isinstance(value, (list, tuple)):
                for item in value:
                    yield from iter_exprs(item)


def module_exprs(module):
    """Yield every expression stored in a statement of *module*."""
    for stmt in module_stmts(module):
        for attr in ("expr", "target", "cond"):
            yield from iter_exprs(getattr(stmt, attr, None))


class DuckExampleIRTests(unittest.TestCase):
    """The Python frontend must model duck typing structurally in the IR."""

    @classmethod
    def setUpClass(cls):
        cls.source = EXAMPLE.read_text(encoding="utf-8")
        cls.module = python_frontend.parse(cls.source)

    def test_protocol_type_decl_exists(self):
        protocols = [decl for decl in self.module.types
                     if decl.name == "Quacker"
                     and getattr(decl, "kind", "") == "protocol"]
        self.assertTrue(
            protocols,
            "expected TypeDecl(kind='protocol', name='Quacker'); IR:\n"
            + vibeir.dump(self.module),
        )

    def test_make_it_quack_x_is_inferred_duck_with_quack_member(self):
        fn = next((f for f in self.module.functions
                   if f.name == "make_it_quack"), None)
        self.assertIsNotNone(
            fn,
            "make_it_quack() missing from IR:\n" + vibeir.dump(self.module),
        )
        param = next((p for p in fn.params if p.name == "x"), None)
        self.assertIsNotNone(param, "parameter x missing from make_it_quack()")
        vtype = getattr(param, "vtype", None)
        self.assertIsNotNone(vtype, "parameter x has no inferred vtype")
        self.assertEqual(
            getattr(vtype, "kind", ""), "duck",
            "x.vtype.kind should be 'duck', got {!r}".format(
                getattr(vtype, "kind", None)),
        )
        members = list(getattr(vtype, "members", None) or [])
        self.assertTrue(
            any(getattr(member, "name", "") == "quack" for member in members),
            "duck type for x has no 'quack' member: {!r}".format(members),
        )

    def test_at_least_two_typecheck_exprs(self):
        checks = [expr for expr in module_exprs(self.module)
                  if expr.kind == "typecheck"]
        self.assertGreaterEqual(
            len(checks), 2,
            "expected >= 2 typecheck Expr nodes (hasattr + isinstance), "
            "found {}:\n{}".format(len(checks), vibeir.dump(self.module)),
        )
        ops = {str(getattr(expr, "value", "")) for expr in checks}
        self.assertTrue(
            {"hasattr", "isinstance"}.issubset(ops),
            "expected both hasattr and isinstance typechecks, got {!r}".format(ops),
        )

    def test_ir_dump_is_json_parseable(self):
        dumped = vibeir.dump(self.module)
        parsed = json.loads(dumped)  # raises on malformed JSON
        self.assertIsInstance(parsed, dict)
        self.assertIn("types", parsed)
        self.assertIn("functions", parsed)


class DuckExampleTranspileTests(unittest.TestCase):
    """Each backend should express the structural constructs natively."""

    @classmethod
    def setUpClass(cls):
        cls.source = EXAMPLE.read_text(encoding="utf-8")

    def _transpile(self, target):
        try:
            code = cli.transpile(self.source, "python", target)
        except Exception as exc:
            self.fail(
                "transpilation to {} failed (duck support may not have "
                "landed yet): {!r}".format(target, exc)
            )
        if not isinstance(code, str) or not code.strip():
            self.fail("transpilation to {} produced no code".format(target))
        return code

    def test_structural_constructs_in_every_target(self):
        for target in TARGETS:
            with self.subTest(target=target):
                code = self._transpile(target)
                needles = STRUCTURAL_NEEDLES[target]
                self.assertTrue(
                    any(needle in code for needle in needles),
                    "{} output contains none of {!r}:\n{}".format(
                        target, needles, code[:4000]
                    ),
                )

    def test_no_python_syntax_leaks_into_non_python_targets(self):
        for target in TARGETS:
            if target == "python":
                continue
            with self.subTest(target=target):
                code = self._transpile(target)
                for label, pattern in PYTHON_LEAKS:
                    match = pattern.search(code)
                    self.assertIsNone(
                        match,
                        "{} output leaks Python syntax ({}): {!r}\n{}".format(
                            target, label,
                            match.group(0) if match else "",
                            code[:4000],
                        ),
                    )


if __name__ == "__main__":
    unittest.main()
