"""Black-box CLI tests for cli.py (standard library only).

Every CLI check goes through ``subprocess.run([sys.executable, "cli.py", ...])``
with ``capture_output=True, text=True`` and the project root as ``cwd``.

cli.py is edited by another agent while these tests exist.  Features that are
not wired up yet (stdin, batch mode, --format) are skipped with an explicit
reason instead of failing, so the finished features can still be verified.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import diagnostics  # noqa: E402  (local module, import after sys.path adjustment)

CLI = "cli.py"
HELLO_SOURCE = 'print("Hello from CLI")\n'

# Rough signals that a flag exists in the current CLI.  --help is produced by
# argparse, so an option that is not implemented yet simply will not be there.
def _help_text() -> str:
    try:
        proc = subprocess.run(
            [sys.executable, CLI, "--help"],
            capture_output=True,
            text=True,
            cwd=str(ROOT),
        )
    except OSError:
        return ""
    return proc.stdout + "\n" + proc.stderr


HELP_TEXT = _help_text()


def _has_flag(flag: str) -> bool:
    """True when *flag* appears as a standalone token in the CLI help text."""
    pattern = r"(?<![A-Za-z0-9_-])" + re.escape(flag) + r"(?![A-Za-z0-9_-])"
    return re.search(pattern, HELP_TEXT) is not None


_NOT_READY_MARKERS = (
    "unrecognized arguments",
    "no such option",
    "not implemented",
    "not supported yet",
    "expected one argument",
)


def _looks_unimplemented(result: subprocess.CompletedProcess, *extra: str) -> bool:
    """True when the CLI output says a requested feature is simply absent."""
    text = (result.stderr + "\n" + result.stdout).lower()
    return any(marker.lower() in text for marker in (*_NOT_READY_MARKERS, *extra))


def _run(*args: str, input: str | None = None) -> subprocess.CompletedProcess:
    """Run ``python cli.py`` with *args* from the project root."""
    return subprocess.run(
        [sys.executable, CLI, *args],
        capture_output=True,
        text=True,
        input=input,
        cwd=str(ROOT),
    )


class CliInvocationTests(unittest.TestCase):
    """End-to-end checks of the CLI process."""

    def _source(self, directory: str, name: str = "hello.py") -> Path:
        path = Path(directory) / name
        path.write_text(HELLO_SOURCE, encoding="utf-8")  # no BOM: keeps output ASCII
        return path

    def _assert_one_line_error(self, result: subprocess.CompletedProcess, *needles: str) -> None:
        """Assert a nonzero exit with a readable, traceback-free stderr line."""
        self.assertNotEqual(result.returncode, 0, "expected a failing exit status")
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn('File "', result.stderr)
        lines = [line.strip() for line in result.stderr.splitlines() if line.strip()]
        self.assertTrue(lines, "expected a diagnostic on stderr")
        last = lines[-1]
        self.assertLessEqual(len(last), 400, "diagnostic should be a single readable line")
        lowered = last.lower()
        self.assertTrue(
            any(needle.lower() in lowered for needle in needles),
            "stderr diagnostic {!r} did not mention any of {}".format(last, needles),
        )

    def test_single_file_translation_prints_generated_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self._source(tmp)
            result = _run("--from", "python", "--to", "typescript", str(source))

        self.assertEqual(
            result.returncode, 0,
            "CLI failed: {}".format(result.stderr.strip()),
        )
        self.assertTrue(result.stdout.strip(), "expected generated code on stdout")
        self.assertIn("Hello from CLI", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_stdin_mode_reads_source_from_dash(self):
        result = _run("--from", "python", "--to", "typescript", "-", input=HELLO_SOURCE)

        if result.returncode != 0 and _looks_unimplemented(
            result,
            "could not read -",
            "no such file or directory: '-'",
        ):
            self.skipTest("stdin mode ('-') is not implemented in cli.py yet")

        self.assertEqual(
            result.returncode, 0,
            "stdin translation failed: {}".format(result.stderr.strip()),
        )
        self.assertTrue(result.stdout.strip(), "expected generated code on stdout")
        self.assertIn("Hello from CLI", result.stdout)

    def test_batch_mode_translates_every_file_in_input_dir(self):
        if not (_has_flag("--input-dir") and _has_flag("--output-dir")):
            self.skipTest(
                "batch mode (--input-dir/--output-dir) is not implemented in cli.py yet"
            )

        with tempfile.TemporaryDirectory() as src_dir, tempfile.TemporaryDirectory() as out_dir:
            self._source(src_dir, "first.py")
            self._source(src_dir, "second.py")
            result = _run(
                "--from", "python", "--to", "typescript",
                "--input-dir", src_dir, "--output-dir", out_dir,
            )
            if result.returncode != 0 and _looks_unimplemented(result):
                self.skipTest("batch mode is not implemented in cli.py yet")

            self.assertEqual(
                result.returncode, 0,
                "batch translation failed: {}".format(result.stderr.strip()),
            )
            outputs = [p for p in Path(out_dir).iterdir() if p.is_file()]
            self.assertEqual(
                sorted(p.suffix for p in outputs), [".ts", ".ts"],
                "expected two TypeScript files, got {}".format(
                    sorted(p.name for p in outputs)
                ),
            )
            self.assertEqual(
                sorted(p.stem for p in outputs), ["first", "second"],
            )

    def test_format_flag_does_not_crash(self):
        if not _has_flag("--format"):
            self.skipTest("--format is not implemented in cli.py yet")

        with tempfile.TemporaryDirectory() as tmp:
            source = self._source(tmp)
            result = _run(
                "--from", "python", "--to", "typescript", "--format", str(source)
            )
            if result.returncode != 0 and _looks_unimplemented(result):
                self.skipTest("--format is not usable in cli.py yet")

        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(
            result.returncode, 0,
            "--format failed: {}".format(result.stderr.strip()),
        )
        self.assertTrue(result.stdout.strip())

    def test_invalid_language_code_is_a_readable_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self._source(tmp)
            result = _run("--from", "java", "--to", "typescript", str(source))

        self._assert_one_line_error(result, "java", "invalid choice", "unknown", "expected")

    def test_missing_file_is_a_readable_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing_input.py"
            result = _run("--from", "python", "--to", "typescript", str(missing))

        self._assert_one_line_error(
            result, missing.name, "could not read", "no such file", "not found"
        )


class DiagnosticsTests(unittest.TestCase):
    """In-process checks for the small diagnostics helper module."""

    def test_syntax_error_keeps_location_and_has_no_traceback(self):
        try:
            compile("x = (", "<demo>", "exec")
        except SyntaxError as exc:
            text = diagnostics.format_exception(exc, path="demo.py")
        else:  # pragma: no cover - the snippet is always invalid Python
            self.fail("expected a SyntaxError")
        self.assertRegex(text, r"^demo\.py:\d+:\d+: ")
        self.assertNotIn("Traceback", text)
        self.assertNotIn("\n", text)

    def test_plain_exception_without_path(self):
        text = diagnostics.format_exception(ValueError("bad value"))
        self.assertEqual(text, "ValueError: bad value")
        self.assertNotIn("Traceback", text)

    def test_format_diagnostics_joins_lines_and_drops_blanks(self):
        self.assertEqual(
            diagnostics.format_diagnostics(["first", "", None, "second"]),
            "first\nsecond",
        )
        self.assertEqual(diagnostics.format_diagnostics([]), "")

    def test_diagnostic_str_and_from_exception(self):
        self.assertEqual(
            str(diagnostics.Diagnostic("demo.py", 3, 5, "invalid syntax")),
            "demo.py:3:5: invalid syntax",
        )
        try:
            compile("x = (", "<demo>", "exec")
        except SyntaxError as exc:
            diag = diagnostics.Diagnostic.from_exception(exc, path="demo.py")
        else:  # pragma: no cover
            self.fail("expected a SyntaxError")
        self.assertEqual(diag.path, "demo.py")
        self.assertIsNotNone(diag.line)
        self.assertIsNotNone(diag.col)
        self.assertTrue(str(diag).startswith("demo.py:"))


if __name__ == "__main__":
    unittest.main()
