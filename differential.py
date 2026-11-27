#!/usr/bin/env python3
"""Differential semantic tests for the VibeIR transpiler.

The question this harness answers is not "does the generated code compile?" but
"does the generated program print the same thing as the original Python?".

For every curated Python program the harness:

1. runs the original with CPython to obtain the expected stdout;
2. calls ``cli.transpile(source, "python", target)`` for each target;
3. writes the generated code into a throw-away directory and executes it with
   the installed runtime (python / deno / rustc / dotnet / MSVC cl or clang-cl);
4. compares ``canonicalize(actual)`` with ``canonicalize(expected)``.

Only differences in stdout decide PASS vs FAIL.  A missing runtime or an
environmental toolchain/compile failure is reported as SKIP with an explicit
reason; a program that compiles and runs but prints something different is
always reported as FAIL.  No backends are modified and nothing is downloaded
or installed.

Usage::

    python differential.py --verbose
    python differential.py --only cpp
    python differential.py --only python --only typescript

The module is also a library: ``run_suite(cases=..., targets=...)`` returns a
list of :class:`Result` objects, which is what the unittest wrapper uses.
"""
from __future__ import annotations

import argparse
import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cli  # noqa: E402  (import after sys.path adjustment)
from runtimes.cpp_runner import run_cpp  # noqa: E402

TARGETS: Tuple[str, ...] = ("python", "typescript", "rust", "csharp", "cpp")
TIMEOUT = 60


# ---------------------------------------------------------------------------
# Curated programs: small, deterministic, standard-library-only.  They are
# deliberately chosen to print text/numbers rather than raw Python booleans or
# language-specific container representations where that is avoidable.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Case:
    name: str
    source: str


CASES: Tuple[Case, ...] = (
    Case("hello", 'print("Hello, World!")\n'),
    Case(
        "arithmetic",
        "a = 7\n"
        "b = 3\n"
        "print(a + b)\n"
        "print(a * b - 2)\n"
        "print(a % b)\n",
    ),
    Case(
        "fstring_interpolation",
        'name = "Ada"\n'
        "age = 36\n"
        'print(f"{name} is {age}")\n',
    ),
    Case(
        "conditional_expression",
        "score = 7\n"
        'label = "high" if score > 5 else "low"\n'
        "print(label)\n",
    ),
    Case(
        "if_elif_else",
        "temperature = 21\n"
        "if temperature > 30:\n"
        '    print("hot")\n'
        "elif temperature > 10:\n"
        '    print("mild")\n'
        "else:\n"
        '    print("cold")\n',
    ),
    Case(
        "for_loop",
        "for n in [1, 2, 3]:\n"
        "    print(n)\n",
    ),
    Case(
        "while_with_break",
        "n = 0\n"
        "total = 0\n"
        "while n < 10:\n"
        "    n = n + 1\n"
        "    if n == 4:\n"
        "        break\n"
        "    total = total + n\n"
        "print(total)\n",
    ),
    Case(
        "function_default_arg",
        'def greet(name: str, greeting: str = "Hi") -> str:\n'
        '    return greeting + " " + name\n'
        "\n"
        'print(greet("Ada"))\n'
        'print(greet("Bob", "Hey"))\n',
    ),
    Case(
        "list_comprehension",
        "values = [1, 2, 3, 4, 5]\n"
        "evens = [x * 2 for x in values if x % 2 == 0]\n"
        "print(evens)\n",
    ),
    Case(
        "class_method_and_str",
        "class Counter:\n"
        "    def __init__(self, start: int):\n"
        "        self.value = start\n"
        "\n"
        "    def bump(self, amount: int) -> int:\n"
        "        self.value = self.value + amount\n"
        "        return self.value\n"
        "\n"
        "    def __str__(self) -> str:\n"
        '        return "Counter(" + str(self.value) + ")"\n'
        "\n"
        "c = Counter(5)\n"
        "print(c.bump(3))\n"
        "print(c)\n",
    ),
    Case(
        "duck_protocol_method",
        "class Duck:\n"
        "    def speak(self) -> str:\n"
        '        return "quack"\n'
        "\n"
        "class Dog:\n"
        "    def speak(self) -> str:\n"
        '        return "woof"\n'
        "\n"
        "def call_speak(animal) -> str:\n"
        "    return animal.speak()\n"
        "\n"
        "print(call_speak(Duck()))\n"
        "print(call_speak(Dog()))\n",
    ),
    Case(
        "nested_returns",
        "def pick(n: int) -> str:\n"
        "    if n > 10:\n"
        "        if n % 2 == 0:\n"
        '            return "even-big"\n'
        '        return "odd-big"\n'
        '    return "small"\n'
        "\n"
        "print(pick(12))\n"
        "print(pick(7))\n",
    ),
    Case(
        "boolean_in_condition",
        "flag = 3 < 5\n"
        "if flag:\n"
        '    print("yes")\n'
        "else:\n"
        '    print("no")\n',
    ),
    Case(
        "nested_data_returns",
        "def build(n: int):\n"
        "    values = []\n"
        "    for i in [1, 2, 3]:\n"
        "        values.append(i + n)\n"
        "    return values\n"
        "\n"
        "print(build(10))\n",
    ),
    Case(
        "advanced bookstore",
        '"""Advanced bookstore report: structural typing with many VibeIR features."""\n'
        "\n"
        "from typing import Protocol\n"
        "from typing import runtime_checkable\n"
        "\n"
        "\n"
        "@runtime_checkable\n"
        "class Reportable(Protocol):\n"
        '    """Anything with a count attribute and a summary() method."""\n'
        "\n"
        "    count: int\n"
        "\n"
        "    def summary(self) -> str: ...\n"
        "\n"
        "\n"
        "class Book:\n"
        '    """One catalogue title."""\n'
        "\n"
        "    def __init__(self, title: str, copies: int = 1) -> None:\n"
        "        self.title = title\n"
        "        self.count = copies\n"
        "\n"
        "    def summary(self) -> str:\n"
        '        tag = "many" if self.count > 1 else "one"\n'
        '        return f"{self.title}: {tag} ({self.count})"\n'
        "\n"
        "    def __str__(self) -> str:\n"
        '        return f"Book({self.title})"\n'
        "\n"
        "\n"
        "class Bundle:\n"
        '    """A named pack of titles on one shelf."""\n'
        "\n"
        "    def __init__(self, name: str, shelf: str, copies: int = 1) -> None:\n"
        "        self.name = name\n"
        "        self.shelf = shelf\n"
        "        self.count = copies\n"
        "\n"
        "    def summary(self) -> str:\n"
        '        return f"{self.name}/{self.shelf}"\n'
        "\n"
        "    def __str__(self) -> str:\n"
        '        return f"Bundle({self.name})"\n'
        "\n"
        "\n"
        "def describe(item: Reportable) -> str:\n"
        "    # Duck typing: only count and summary() are required.\n"
        '    return f"{item.summary()} ({item.count})"\n'
        "\n"
        "\n"
        "def grade(count: int) -> str:\n"
        "    if count >= 3:\n"
        '        return "high"\n'
        "    elif count == 2:\n"
        '        return "medium"\n'
        "    else:\n"
        '        return "low"\n'
        "\n"
        "\n"
        "def main() -> None:\n"
        '    catalogue = [Book("Dune"), Book("Neuromancer", 2)]\n'
        '    titles = ["Dune", "Neuromancer"]  # list literal used as a lookup\n'
        '    prices = {"Dune": 12, "Neuromancer": 10}  # dict literal lookup table\n'
        "    counts = [item.count for item in catalogue if item.count > 0]\n"
        "    ranked = sorted(catalogue, key=lambda item: item.count)\n"
        "    total = sum(counts)\n"
        '    bundle = Bundle("Favorites", "SciFi", 3)\n'
        '    print(f"Report: {len(catalogue)} items, {total} copies")\n'
        "    for item in ranked:\n"
        '        print(f"{grade(item.count)}: {describe(item)} x{item.count * 2}")\n'
        "    print(describe(bundle))\n"
        '    print(f"range={min(counts[0], counts[1])}..{max(counts[0], counts[1])} titles={len(titles)}")\n'
        "\n"
        "\n"
        'if __name__ == "__main__":\n'
        "    main()\n",
    ),
    Case(
        "tinylib",
        '''"""tinylib: tiny geometry shapes plus aggregate statistics over them."""

from typing import Protocol
from typing import runtime_checkable

# Public constant: a convenient shared value for library callers.
PI = 3.14159


@runtime_checkable
class Measurable(Protocol):
    """Any object that exposes a length and can compute an area."""

    length: float

    def area(self) -> float: ...


# Every shape stores a name and a length in its constructor.
class Rectangle:
    """An axis-aligned rectangle with a default height."""

    length: float

    def __init__(self, name: str, width: float, height: float = 2.0) -> None:
        self.name = name
        self.width = width
        self.height = height
        self.length = width + width + height + height  # perimeter

    def area(self) -> float:
        # Area is simply width times height.
        return self.width * self.height

    def __str__(self) -> str:
        return f"Rectangle({self.name})"


class Circle:
    """A circle described by its radius."""

    length: float

    def __init__(self, name: str, radius: float = 1.0) -> None:
        self.name = name
        self.radius = radius
        self.length = radius * 6.28318  # circumference: 2 * PI * radius

    def area(self) -> float:
        return 3.14159 * self.radius * self.radius

    def __str__(self) -> str:
        return f"Circle({self.name})"


# ---- aggregate library functions -----------------------------------------


def total_area(shapes: list[Rectangle]) -> float:
    # Accumulate the area of every shape in the collection.
    total = 0.0
    for shape in shapes:  # a plain loop stays readable in every target
        total = total + shape.area()
    return total


def largest_by_area(shapes: list[Rectangle]) -> Rectangle:
    # Keep the shape with the greatest area.
    winner = Rectangle("", 0.0, 0.0)  # neutral starting value
    for shape in shapes:  # a simple scan works in every language
        if shape.area() > winner.area():
            winner = shape
    return winner


def describe(shapes: list[Rectangle]) -> str:
    """Return a short, deterministic human-readable summary."""
    # Only string fields are interpolated, so output is identical everywhere.
    names = [shape.name for shape in shapes]
    flags = sorted([1 for shape in shapes if shape.area() > 5.0], key=lambda flag: 0)
    count = sum(1 for shape in shapes if shape.area() > 5.0)  # integer sum
    size = "large" if count > 1 else "small"  # conditional expression
    winner = largest_by_area(shapes)
    return f"{size}: {names[0]} + {names[1]} -> {winner.name} ({len(flags)})"


def main() -> None:
    shapes = [Rectangle("rect", 3.0), Rectangle("wide", 4.0), Rectangle("sq", 1.0, 1.0)]
    print(describe(shapes))


if __name__ == "__main__":
    main()
''',
    ),
)

# A fast, representative subset used by tests/test_differential.py.
FAST_CASES: Tuple[Case, ...] = (CASES[0], CASES[1], CASES[2], CASES[4])


# ---------------------------------------------------------------------------
# Normalization / diagnostics
# ---------------------------------------------------------------------------


def canonicalize(text: str) -> str:
    """Return a normalized form of captured stdout for comparison.

    Documented transformations, applied in this order:

    * CRLF and lone CR line endings become LF (Windows vs. Unix runtimes);
    * the tokens ``True`` / ``False`` become ``true`` / ``false`` (Python
      prints capitalized booleans, the other languages do not);
    * trailing spaces and tabs are removed from each line;
    * leading and trailing blank lines are removed.

    Whitespace *inside* a line, punctuation, quoting and container formatting
    are intentionally preserved: collapsing those would hide real semantic
    differences between the generated programs.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\bTrue\b", "true", text)
    text = re.sub(r"\bFalse\b", "false", text)
    lines = [line.rstrip(" \t") for line in text.split("\n")]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


# Diagnostics that indicate the machine / toolchain rather than the generated
# program.  Used exclusively to decide SKIP vs FAIL, never to compare stdout.
ENVIRONMENTAL_HINTS: Tuple[str, ...] = (
    "toolchain unavailable",
    "not found at",
    "not found under",
    "not found on path",
    "not installed",
    "stl1000",
    "unexpected compiler version",
    "expected clang",
    "windows sdk",
    "link.exe not found",
    "cannot open include file",
    "fatal error lnk",
    "lnk1104",
    "nuget",
    "restore failed",
    "certificate",
    "network",
)


def is_environmental(reason: str) -> bool:
    """True when ``reason`` describes a missing/broken toolchain, not code."""
    lowered = reason.lower()
    return any(hint in lowered for hint in ENVIRONMENTAL_HINTS)


def _short(text: str, limit: int = 120) -> str:
    """One-line, length-capped description suitable for a table cell."""
    return " ".join(str(text).split())[:limit]


@dataclass
class Result:
    case: str
    target: str
    status: str  # PASS / FAIL / SKIP
    reason: str
    generated: str = ""
    expected: str = ""
    actual: str = ""

    @property
    def is_semantic_mismatch(self) -> bool:
        return self.status == "FAIL" and "stdout mismatch" in self.reason


class ExecutionError(Exception):
    """Raised by runtime adapters when generated code could not be executed."""

    def __init__(self, reason: str, environmental: bool = False):
        super().__init__(reason)
        self.reason = reason
        self.environmental = environmental


# ---------------------------------------------------------------------------
# Runtime adapters.  Each returns the program's stdout or raises ExecutionError.
# ---------------------------------------------------------------------------


def _write(path: Path, code: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(code)


def _subprocess(command: Sequence[str], cwd: Path, timeout: int = TIMEOUT,
                env: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            list(command),
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=env,
        )
    except FileNotFoundError:
        raise ExecutionError(
            "runtime unavailable: {} not found on PATH".format(command[0]),
            environmental=True,
        )
    except subprocess.TimeoutExpired:
        raise ExecutionError(
            "timeout after {}s running {}".format(timeout, " ".join(command))
        )
    except OSError as exc:
        raise ExecutionError(
            "could not start {}: {}".format(command[0], exc), environmental=True
        )


def _diagnostics(result: subprocess.CompletedProcess) -> str:
    return _short(
        "\n".join(
            part.strip()
            for part in ((result.stderr or ""), (result.stdout or ""))
            if part and part.strip()
        ),
        700,
    )


def _run_python(code: str, directory: Path, timeout: int) -> str:
    source = directory / "program.py"
    _write(source, code)
    result = _subprocess([sys.executable, str(source)], directory, timeout)
    if result.returncode != 0:
        raise ExecutionError("python program exited {}: {}".format(
            result.returncode, _diagnostics(result)))
    return result.stdout or ""


def _run_typescript(code: str, directory: Path, timeout: int) -> str:
    if shutil.which("deno") is None:
        raise ExecutionError("runtime unavailable: deno not found on PATH",
                             environmental=True)
    source = directory / "program.ts"
    _write(source, code)
    result = _subprocess(["deno", "run", str(source)], directory, timeout)
    if result.returncode != 0:
        details = _diagnostics(result)
        raise ExecutionError(
            "deno compilation/runtime failed: {}".format(details),
            environmental=is_environmental(details),
        )
    return result.stdout or ""


def _run_rust(code: str, directory: Path, timeout: int) -> str:
    if shutil.which("rustc") is None:
        raise ExecutionError("runtime unavailable: rustc not found on PATH",
                             environmental=True)
    source = directory / "program.rs"
    executable = directory / ("program.exe" if os.name == "nt" else "program")
    _write(source, code)
    compiled = _subprocess(["rustc", str(source), "-o", str(executable)],
                           directory, timeout)
    if compiled.returncode != 0:
        details = _diagnostics(compiled)
        raise ExecutionError("rustc compile failed: {}".format(details),
                             environmental=is_environmental(details))
    result = _subprocess([str(executable)], directory, timeout)
    if result.returncode != 0:
        raise ExecutionError("rust program exited {}: {}".format(
            result.returncode, _diagnostics(result)))
    return result.stdout or ""


def _run_csharp(code: str, directory: Path, timeout: int) -> str:
    if shutil.which("dotnet") is None:
        raise ExecutionError("runtime unavailable: dotnet not found on PATH",
                             environmental=True)
    env = os.environ.copy()
    env.update({
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_NOLOGO": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
    })
    created = _subprocess(
        ["dotnet", "new", "console", "-o", str(directory), "--force"],
        directory, timeout, env,
    )
    if created.returncode != 0:
        raise ExecutionError(
            "dotnet project creation failed: {}".format(_diagnostics(created)),
            environmental=True,
        )
    project = next(directory.glob("*.csproj"), None)
    if project is None:
        raise ExecutionError("dotnet project creation produced no .csproj",
                             environmental=True)
    _write(directory / "Program.cs", code)
    output = directory / "build"
    built = _subprocess(
        ["dotnet", "build", str(project), "-c", "Release", "-o", str(output),
         "--nologo", "-v", "q"],
        directory, timeout, env,
    )
    if built.returncode != 0:
        details = _diagnostics(built)
        raise ExecutionError(
            "csharp compile failed: {}".format(details),
            environmental=is_environmental(details),
        )
    assembly = output / (project.stem + ".dll")
    if not assembly.is_file():
        raise ExecutionError("dotnet build produced no {}".format(assembly.name),
                             environmental=True)
    result = _subprocess(["dotnet", str(assembly)], directory, timeout, env)
    if result.returncode != 0:
        raise ExecutionError("csharp program exited {}: {}".format(
            result.returncode, _diagnostics(result)))
    return result.stdout or ""


def _run_cpp(code: str, _directory: Path, timeout: int) -> str:
    # run_cpp owns its own temporary directory, so the caller's directory is
    # deliberately unused here.
    ok, stdout, reason = run_cpp(code, timeout=timeout)
    if not ok:
        raise ExecutionError(reason, environmental=is_environmental(reason))
    return stdout


RUNNERS = {
    "python": _run_python,
    "typescript": _run_typescript,
    "rust": _run_rust,
    "csharp": _run_csharp,
    "cpp": _run_cpp,
}


# ---------------------------------------------------------------------------
# Core differential logic
# ---------------------------------------------------------------------------


def _diff(expected: str, actual: str) -> str:
    lines = list(difflib.unified_diff(
        expected.splitlines(), actual.splitlines(),
        fromfile="python (expected)", tofile="generated (actual)", lineterm="",
    ))
    return "\n".join(lines)


def run_case(case: Case, target: str, verbose: bool = False,
             timeout: int = TIMEOUT) -> Result:
    """Run one Python program and one generated target; return its Result."""
    with tempfile.TemporaryDirectory(prefix="vibeir_diff_") as tmp:
        directory = Path(tmp)
        try:
            expected_raw = _run_python(case.source, directory, timeout)
        except ExecutionError as exc:
            return Result(case.name, target, "FAIL",
                          "original Python failed: " + exc.reason)
        expected = canonicalize(expected_raw)

    try:
        generated = cli.transpile(case.source, "python", target)
    except Exception as exc:  # transpilation errors are product failures
        return Result(case.name, target, "FAIL",
                      "transpile error: {}".format(_short(repr(exc), 400)))
    if not isinstance(generated, str) or not generated.strip():
        return Result(case.name, target, "FAIL", "transpile produced empty code",
                      generated or "", expected)

    if verbose:
        print("  [{} -> {}] generated code:".format(case.name, target))
        print("\n".join("    | " + line for line in generated.splitlines()))

    with tempfile.TemporaryDirectory(prefix="vibeir_diff_") as tmp:
        try:
            actual_raw = RUNNERS[target](generated, Path(tmp), timeout)
        except ExecutionError as exc:
            status = "SKIP" if exc.environmental else "FAIL"
            return Result(case.name, target, status, exc.reason, generated,
                          expected)

    actual = canonicalize(actual_raw)
    if verbose:
        print("    expected stdout: {!r}".format(expected))
        print("    actual stdout:   {!r}".format(actual))
        if expected != actual:
            print(_diff(expected, actual))

    if expected == actual:
        return Result(case.name, target, "PASS", "", generated, expected, actual)
    return Result(
        case.name, target, "FAIL",
        "stdout mismatch: expected {!r}, got {!r}".format(expected, actual),
        generated, expected, actual,
    )


def run_suite(cases: Optional[Iterable[Case]] = None,
              targets: Optional[Iterable[str]] = None,
              verbose: bool = False,
              timeout: int = TIMEOUT) -> List[Result]:
    """Run ``cases`` x ``targets`` and return all results."""
    selected_cases = tuple(CASES if cases is None else cases)
    selected_targets = tuple(TARGETS if targets is None else targets)
    unknown = [lang for lang in selected_targets if lang not in TARGETS]
    if unknown:
        raise ValueError("unknown target language(s): {}".format(", ".join(unknown)))

    results: List[Result] = []
    for case in selected_cases:
        for target in selected_targets:
            results.append(run_case(case, target, verbose=verbose, timeout=timeout))
    return results


def counts_by_language(results: Sequence[Result],
                       targets: Iterable[str] = TARGETS) -> Dict[str, Dict[str, int]]:
    """Return per-language PASS/FAIL/SKIP counts."""
    totals = {
        lang: {"PASS": 0, "FAIL": 0, "SKIP": 0}
        for lang in targets
    }
    for result in results:
        if result.target in totals and result.status in totals[result.target]:
            totals[result.target][result.status] += 1
    return totals


def print_summary(results: Sequence[Result], targets: Sequence[str],
                  case_names: Sequence[str]) -> None:
    """Print the case x language table, detailed reasons, and totals."""
    by_key = {(result.case, result.target): result for result in results}
    name_width = max([10] + [len(name) for name in case_names])
    cell_width = 26
    header = " " * name_width + " " + " ".join(
        "{:<{}}".format(lang, cell_width) for lang in targets
    )
    print()
    print(header)
    for name in case_names:
        cells = []
        for lang in targets:
            result = by_key.get((name, lang))
            if result is None:
                cells.append("-")
            elif result.status == "PASS":
                cells.append("PASS")
            else:
                cells.append("{}({})".format(
                    result.status, _short(result.reason, 30)))
        print("{:<{}} ".format(name, name_width) + " ".join(
            "{:<{}}".format(cell, cell_width) for cell in cells
        ))

    failed = [result for result in results if result.status == "FAIL"]
    skipped = [result for result in results if result.status == "SKIP"]
    if failed:
        print("\nFAIL details:")
        for result in failed:
            print("  {}/{}: {}".format(result.case, result.target,
                                       _short(result.reason, 400)))
    if skipped:
        print("\nSKIP details:")
        for result in skipped:
            print("  {}/{}: {}".format(result.case, result.target,
                                       _short(result.reason, 400)))

    mismatches = [result for result in results if result.is_semantic_mismatch]
    if mismatches:
        print("\nSemantic mismatches (compiled and ran, stdout differed):")
        for result in mismatches:
            print("  {}/{}: expected {!r}, got {!r}".format(
                result.case, result.target, result.expected, result.actual))

    totals = counts_by_language(results, targets)
    print("\nPer-language totals:")
    for lang in targets:
        counts = totals[lang]
        print("  {:<12} {} PASS / {} FAIL / {} SKIP".format(
            lang, counts["PASS"], counts["FAIL"], counts["SKIP"]))
    print("Overall: {} PASS / {} FAIL / {} SKIP".format(
        sum(1 for result in results if result.status == "PASS"),
        len(failed), len(skipped)))


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Differential semantic tests: generated code vs Python stdout.",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="show generated code and stdout diffs for every case/target",
    )
    parser.add_argument(
        "--only", action="append", choices=TARGETS, metavar="LANG",
        help="run only the given target language (repeatable)",
    )
    args = parser.parse_args(argv)

    targets = tuple(args.only) if args.only else TARGETS
    results = run_suite(targets=targets, verbose=args.verbose)
    print_summary(results, targets, [case.name for case in CASES])
    return 1 if any(result.status == "FAIL" for result in results) else 0


if __name__ == "__main__":
    sys.exit(main())
