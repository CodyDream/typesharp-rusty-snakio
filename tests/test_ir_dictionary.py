"""IR dictionary + compact dump: the docs must match the pipeline exactly.

The dictionary database (``ir_dictionary.py``) is proven three ways here:
type spellings by running real transpiles, kind coverage by reading each
backend's handler registry, and the committed ``IR_DICTIONARY.md`` by
regenerating it and comparing byte-for-byte.  The compact ``vibeir.dump()``
form is proven lossless via ``load(dump(module)) == module``.
"""
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import ir_dictionary  # noqa: E402
import vibeir  # noqa: E402
from frontends.cpp_impl.parse import parse as parse_cpp  # noqa: E402
from frontends.python_frontend import parse as parse_py  # noqa: E402

EXAMPLES = REPO / "examples"


def _parse_example(path: str, parser):
    with open(EXAMPLES / path, encoding="utf-8") as handle:
        return parser(handle.read())


class TypeTableTests(unittest.TestCase):
    """TYPE_TABLE must be reproduced by the real pipeline, not just asserted."""

    def test_type_table_is_proven_by_transpile(self):
        failures = ir_dictionary.prove_types()
        self.assertEqual(failures, [],
                         "dictionary type spellings drifted from the pipeline:\n"
                         + "\n".join(failures))


class KindCoverageTests(unittest.TestCase):
    """Kind documentation must agree with the backends' live registries."""

    def test_documented_kinds_match_vibeir_contract(self):
        self.assertEqual(set(ir_dictionary.EXPR_KIND_DESCRIPTIONS),
                         set(vibeir.EXPR_KINDS))
        self.assertEqual(set(ir_dictionary.STMT_KIND_DESCRIPTIONS),
                         set(vibeir.STMT_KINDS))

    def test_registry_kinds_are_documented(self):
        coverage = ir_dictionary.backend_kind_coverage()
        self.assertTrue(coverage["expr"] and coverage["stmt"])
        for family, descriptions in (("expr", ir_dictionary.EXPR_KIND_DESCRIPTIONS),
                                     ("stmt", ir_dictionary.STMT_KIND_DESCRIPTIONS)):
            for kind in coverage[family]:
                self.assertIn(kind, descriptions,
                              "backend registry kind %r is undocumented" % kind)

    def test_every_backend_appears_in_coverage(self):
        coverage = ir_dictionary.backend_kind_coverage()
        for family in ("expr", "stmt"):
            seen = {lang for langs in coverage[family].values() for lang in langs}
            self.assertEqual(seen, set(vibeir.LANGUAGES))


class SimdTableTests(unittest.TestCase):
    """SIMD rows must mirror the live frontend table and C# emitters."""

    def test_row_count_matches_frontend_table(self):
        from frontends.cpp_impl.simd import _SIMD_INTRINSICS
        rows = ir_dictionary.simd_table()
        self.assertEqual(len(rows), len(_SIMD_INTRINSICS))

    def test_every_row_has_a_csharp_emission(self):
        for row in ir_dictionary.simd_table():
            self.assertNotIn("unsupported", row["csharp"], row)

    def test_fma_row_maps_to_hardware_class(self):
        rows = {r["intrinsic"]: r for r in ir_dictionary.simd_table()}
        self.assertEqual(rows["_mm256_fmadd_pd"]["csharp"],
                         "Fma.MultiplyAdd(a, b, c)")
        self.assertEqual(rows["_mm256_loadu_pd"]["ir"],
                         'builtin("simd_loadu", data={elem: double, bits: 256})')


class ThreadingTableTests(unittest.TestCase):
    """Threading rows must be visible in the real generated snapshots."""

    def test_rows_appear_in_generated_snapshots(self):
        for filename, tokens in ir_dictionary.THREADING_SNAPSHOT_TOKENS.items():
            code = (EXAMPLES / filename).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, code,
                              "%s missing from %s" % (token, filename))


class CompactDumpTests(unittest.TestCase):
    """The compact dump must be small, JSON-valid, and losslessly loadable."""

    def _roundtrip(self, path, parser):
        module = _parse_example(path, parser)
        compact = vibeir.dump(module)
        full = vibeir.dump(module, compact=False)
        self.assertEqual(vibeir.load(compact), module, path)
        self.assertEqual(vibeir.load(full), module, path)
        self.assertLess(len(compact), 0.4 * len(full), path)
        parsed = json.loads(compact)
        self.assertIn("functions", parsed)
        return compact

    def test_python_example_roundtrip(self):
        compact = self._roundtrip("duck_typing.py", parse_py)
        # Values survive compacting: dumps stay grep-friendly.
        self.assertIn("quack", compact)
        self.assertIn("hasattr", compact)

    def test_cpp_corpus_roundtrip(self):
        compact = self._roundtrip("simd_kernels.cpp", parse_cpp)
        self.assertIn("saxpy_d", compact)
        self.assertIn("simd_loadu", compact)

    def test_threaded_corpus_roundtrip(self):
        compact = self._roundtrip("threaded_pipeline.cpp", parse_cpp)
        self.assertIn("std::thread", compact)
        self.assertIn("fetch_add", compact)


class DictionaryDocTests(unittest.TestCase):
    """IR_DICTIONARY.md must be exactly what ir_dictionary generates."""

    def test_committed_document_is_current(self):
        committed = (REPO / "IR_DICTIONARY.md").read_text(encoding="utf-8")
        self.assertEqual(ir_dictionary.generate_markdown(), committed)


if __name__ == "__main__":
    unittest.main()
