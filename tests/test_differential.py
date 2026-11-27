"""Fast unittest wrapper around the differential semantic harness.

Runs a small, representative subset of the curated programs through every
target language and asserts that no check produces a FAIL.  SKIPs are allowed
because a machine may lack a runtime; a generated program that compiles/runs
but prints the wrong output is a FAIL and fails this test.

Standard library only.  Typical runtime is well under a minute.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import differential  # noqa: E402  (import after sys.path adjustment)


class DifferentialSemanticTests(unittest.TestCase):
    def test_fast_subset_has_no_failures(self):
        results = differential.run_suite(
            cases=differential.FAST_CASES,
            targets=differential.TARGETS,
            verbose=False,
        )
        failures = [
            "{}/{}: {}".format(result.case, result.target, result.reason)
            for result in results
            if result.status == "FAIL"
        ]
        self.assertEqual(
            [], failures,
            "generated programs must behave like the Python originals",
        )
        self.assertEqual(len(differential.FAST_CASES) * len(differential.TARGETS),
                         len(results))

    def test_canonicalize_normalizes_documentated_differences(self):
        self.assertEqual(
            differential.canonicalize("a\r\nb  \r\nTrue\r\n"),
            "a\nb\ntrue",
        )
        self.assertEqual(
            differential.canonicalize("  \nFalse\n\n"),
            "false",
        )
        # Internal whitespace is preserved: it can carry a real difference.
        self.assertEqual(differential.canonicalize("[4, 8]"), "[4, 8]")


if __name__ == "__main__":
    unittest.main()
