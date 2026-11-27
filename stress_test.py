#!/usr/bin/env python3
"""Stress-test the VibeIR transpiler with generated, readable Python programs.

Every sample is translated from Python into every language in ``vibeir.LANGUAGES``
and then translated back to Python.  Along the way we check that the original
identifiers and comment/string words survive in each generated output.

The script is self-contained: standard library only, no downloads, no files
written at runtime.  ``cli.transpile`` is the only transpiler entry point used.

Usage:
    python stress_test.py
    python stress_test.py --verbose
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from typing import List, Tuple

import cli
import vibeir


# ---------------------------------------------------------------------------
# Hand-written sample library.  Every source is valid Python 3 and deliberately
# small enough to read at a glance, while still exercising real structure.
# ``required`` holds identifier / comment / literal words that must survive
# every translation step (checked case-insensitively, since some targets may
# normalize casing).
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Sample:
    name: str
    source: str
    required: Tuple[str, ...]


SAMPLES: Tuple[Sample, ...] = (
    Sample(
        name="greeting",
        source=(
            "# greeting program for a friendly name\n"
            "name = \"Ada\"\n"
            "print(\"Hello, \" + name)\n"
        ),
        required=("greeting", "friendly", "name", "Ada", "Hello"),
    ),
    Sample(
        name="add_function",
        source=(
            "# add two integers with a documented helper\n"
            "def add(a: int, b: int) -> int:\n"
            "    \"\"\"add returns the sum of a and b.\"\"\"\n"
            "    return a + b\n"
        ),
        required=("add", "documented", "helper", "sum"),
    ),
    Sample(
        name="counter_class",
        source=(
            "# counter keeps a running total\n"
            "class Counter:\n"
            "    \"\"\"A simple counter with a label.\"\"\"\n"
            "\n"
            "    def __init__(self, label: str):\n"
            "        self.label = label\n"
            "        self.total = 0\n"
            "\n"
            "    def bump(self, amount: int) -> int:\n"
            "        # increase total by amount\n"
            "        self.total = self.total + amount\n"
            "        return self.total\n"
        ),
        required=("Counter", "running", "label", "total", "bump", "increase"),
    ),
    Sample(
        name="verdict_chain",
        source=(
            "# classify a temperature reading\n"
            "temperature = 21\n"
            "if temperature > 30:\n"
            "    verdict = \"hot\"\n"
            "elif temperature > 10:\n"
            "    verdict = \"mild\"\n"
            "else:\n"
            "    verdict = \"cold\"\n"
            "print(verdict)\n"
        ),
        required=("classify", "temperature", "reading", "verdict", "hot", "mild", "cold"),
    ),
    Sample(
        name="loop_control",
        source=(
            "# iterate over a list then count down\n"
            "numbers = [1, 2, 3]\n"
            "total = 0\n"
            "for value in numbers:\n"
            "    total = total + value\n"
            "counter = 5\n"
            "while counter > 0:\n"
            "    counter = counter - 1\n"
            "    if counter == 2:\n"
            "        continue\n"
            "    if counter == 1:\n"
            "        break\n"
            "print(total)\n"
        ),
        required=("iterate", "numbers", "total", "value", "counter"),
    ),
    Sample(
        name="expression_mix",
        source=(
            "# mixed arithmetic with booleans and floats\n"
            "enabled = True\n"
            "ratio = 1.5\n"
            "values = [2.0, 4.0]\n"
            "score = (ratio + values[0]) * 2\n"
            "message = \"score=\" + str(score)\n"
            "print(message)\n"
            "if enabled and score > 3.0:\n"
            "    print(\"ok\")\n"
        ),
        required=("arithmetic", "booleans", "floats", "enabled", "ratio", "values", "score", "message"),
    ),
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


@dataclass
class ChainResult:
    """Result of one sample -> target -> python translation chain."""

    sample: str
    target: str
    forward: str                 # "OK", "FAIL" or "SKIP"
    backward: str                # "OK", "FAIL" or "SKIP"
    kept: int                    # required tokens found in generated output
    expected: int                # required tokens x 2 outputs
    reasons: List[str]

    @property
    def passed(self) -> bool:
        return (
            self.forward == "OK"
            and self.backward == "OK"
            and self.kept == self.expected
        )


def _translate(source: str, from_lang: str, to_lang: str) -> str:
    """Call the public transpile() helper and sanity-check its result."""
    code = cli.transpile(source, from_lang, to_lang)
    if not isinstance(code, str):
        raise TypeError(
            "cli.transpile returned {}, expected str".format(type(code).__name__)
        )
    return code


def _preservation(output: str, required: Tuple[str, ...]) -> Tuple[int, List[str]]:
    """Return (number of preserved tokens, list of missing tokens)."""
    folded = output.casefold()
    missing = [token for token in required if token.casefold() not in folded]
    return len(required) - len(missing), missing


def _short_error(exc: BaseException) -> str:
    """Readable one-line, length-capped failure description."""
    text = "{}: {}".format(type(exc).__name__, exc)
    return " ".join(text.split())[:120]


def _indent(text: str, prefix: str = "    ") -> str:
    return "\n".join(prefix + line for line in text.splitlines())


def _print_code(label: str, code: str) -> None:
    print("  [{}]".format(label))
    print(_indent(code) if code.strip() else "    <empty output>")


def run_chain(sample: Sample, target: str, verbose: bool) -> ChainResult:
    """Translate one sample to ``target`` and back, collecting all failures."""
    reasons: List[str] = []
    expected = 2 * len(sample.required)
    kept = 0

    if verbose:
        print("=== {} -> {} ===".format(sample.name, target))
        print(_indent(sample.source, prefix="  | "))

    forward_code: str | None = None
    try:
        forward_code = _translate(sample.source, "python", target)
        forward = "OK"
    except Exception as exc:  # collect failures instead of aborting
        forward = "FAIL"
        reasons.append("python->{}: {}".format(target, _short_error(exc)))

    if forward_code is not None:
        found, missing = _preservation(forward_code, sample.required)
        kept += found
        if missing:
            reasons.append("{} missing {}".format(target, ",".join(missing)))
        if verbose:
            _print_code("python -> {}".format(target), forward_code)

    backward_code: str | None = None
    if forward_code is None:
        backward = "SKIP"
    else:
        try:
            backward_code = _translate(forward_code, target, "python")
            backward = "OK"
        except Exception as exc:  # collect failures instead of aborting
            backward = "FAIL"
            reasons.append("{}->python: {}".format(target, _short_error(exc)))

        if backward_code is not None:
            found, missing = _preservation(backward_code, sample.required)
            kept += found
            if missing:
                reasons.append("python(back) missing {}".format(",".join(missing)))
            if verbose:
                _print_code("{} -> python".format(target), backward_code)

    return ChainResult(
        sample=sample.name,
        target=target,
        forward=forward,
        backward=backward,
        kept=kept,
        expected=expected,
        reasons=reasons,
    )


def _clip(text: str, width: int) -> str:
    """Left-justify a cell, marking truncated reason text with an ellipsis."""
    if len(text) <= width:
        return text.ljust(width)
    return text[: max(width - 3, 0)] + "..."


def _render_table(results: List[ChainResult]) -> None:
    """Print the sample x language summary table."""
    headers = ("Sample", "Target", "Fwd", "Back", "Tokens", "Result", "Reason")
    rows = []
    for result in results:
        rows.append(
            (
                result.sample,
                result.target,
                result.forward,
                result.backward,
                "{}/{}".format(result.kept, result.expected),
                "PASS" if result.passed else "FAIL",
                "; ".join(result.reasons) if result.reasons else "-",
            )
        )

    widths = [len(head) for head in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))
    widths[-1] = min(widths[-1], 68)  # keep the table readable

    def format_row(cells: Tuple[str, ...]) -> str:
        return "  ".join(
            _clip(cell, width) if index == len(cells) - 1 else cell.ljust(width)
            for index, (cell, width) in enumerate(zip(cells, widths))
        )

    print(format_row(headers))
    print(format_row(tuple("-" * width for width in widths)))
    for row in rows:
        print(format_row(row))


def _print_totals(results: List[ChainResult]) -> bool:
    """Print aggregate counts and return True when everything passed."""
    passed = sum(1 for result in results if result.passed)
    failed = len(results) - passed
    kept = sum(result.kept for result in results)
    expected = sum(result.expected for result in results)
    ratio = (100.0 * kept / expected) if expected else 100.0

    print()
    print(
        "Totals: {} chains | {} PASS | {} FAIL | {} translations | "
        "tokens preserved {}/{} ({:.1f}%)".format(
            len(results),
            passed,
            failed,
            sum(1 for result in results if result.forward == "OK")
            + sum(1 for result in results if result.backward == "OK"),
            kept,
            expected,
            ratio,
        )
    )
    print("Result: {}".format("ALL PASS" if failed == 0 else "FAIL"))
    return failed == 0


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="stress_test.py",
        description=(
            "Stress-test the transpiler: generate Python samples, translate "
            "python -> every language -> python, and verify preservation."
        ),
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="print the generated code for each translation",
    )
    args = parser.parse_args(argv)

    languages = tuple(vibeir.LANGUAGES)
    results: List[ChainResult] = []
    for sample in SAMPLES:
        for target in languages:
            results.append(run_chain(sample, target, args.verbose))

    if results:
        print()
        _render_table(results)
    ok = _print_totals(results)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
