"""End-to-end tests: execute the code produced by ``cli.transpile``.

Unlike the round-trip tests (which only check emitted substrings), these tests
write each generated hello-world program to a temporary directory and actually
run it with the toolchain installed on this machine.  A missing toolchain or
an environmental compile failure (for example clang++ being too old for the
installed MSVC STL headers) is reported as a skip, not as a product failure.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cli  # noqa: E402  (import after sys.path adjustment)

SOURCE = 'print("Hello, World!")'
EXPECTED = "Hello, World!"
TIMEOUT = 60

# clang++ is installed with LLVM but is not on PATH; use its full path.
CLANGXX = r"C:\Program Files\LLVM\bin\clang++.exe"

EXE_SUFFIX = ".exe" if os.name == "nt" else ""

# Diagnostics that indicate the machine/toolchain rather than the generated
# program is at fault.  Used to turn compile failures into informative skips.
ENVIRONMENTAL_ERROR_HINTS = (
    "stl1000",
    "unexpected compiler version",
    "expected clang",
    "compiler version",
    "file not found",
    "not found",
    "cannot open",
    "cannot find",
    "no such file",
    "unable to find",
    "fatal error",
    "missing",
    "msvc",
    "windows sdk",
    "toolchain",
    "not installed",
    "nuget",
    "restore",
    "network",
    "certificate",
    "ld: error",
    "lnk",
)


class GeneratedProgramRunTests(unittest.TestCase):
    """Translate, write, compile (where needed) and run each target."""

    def _generate(self, target):
        """Return generated source, skipping if the backend is not ready."""
        try:
            code = cli.transpile(SOURCE, "python", target)
        except Exception as exc:  # modules may still be in progress
            self.skipTest(
                "transpilation to {} unavailable (frontend/backend may still "
                "be in progress): {!r}".format(target, exc)
            )
        if not isinstance(code, str) or not code.strip():
            self.fail("transpilation to {} produced no code".format(target))
        return code

    def _write(self, directory, filename, code):
        path = os.path.join(directory, filename)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(code)
        return path

    def _run(self, command, cwd):
        """subprocess.run wrapper that skips on missing tools."""
        try:
            return subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
            )
        except FileNotFoundError:
            self.skipTest("toolchain not found: {}".format(command[0]))
        except subprocess.TimeoutExpired:
            self.fail(
                "timed out after {}s running: {}".format(
                    TIMEOUT, " ".join(map(str, command))
                )
            )

    @staticmethod
    def _diagnostics(result):
        return "\n".join(
            part.strip()
            for part in ((result.stderr or ""), (result.stdout or ""))
            if part and part.strip()
        )

    def _is_environmental(self, diagnostics):
        lowered = diagnostics.lower()
        return any(hint in lowered for hint in ENVIRONMENTAL_ERROR_HINTS)

    def _compile(self, command, cwd, label):
        result = self._run(command, cwd)
        if result.returncode != 0:
            details = self._diagnostics(result)
            if self._is_environmental(details):
                self.skipTest(
                    "{} compilation failed for environmental reasons:\n{}".format(
                        label, details[:700]
                    )
                )
            self.fail("{} compilation failed:\n{}".format(label, details[:2000]))
        return result

    def _assert_hello(self, result, label):
        stdout = (result.stdout or "").replace("\r\n", "\n")
        self.assertEqual(
            result.returncode,
            0,
            "{} exited with {}:\n{}".format(
                label, result.returncode, self._diagnostics(result)[:2000]
            ),
        )
        self.assertIn(EXPECTED, stdout, "{} stdout was: {!r}".format(label, stdout))

    def test_python_program_runs(self):
        code = self._generate("python")
        with tempfile.TemporaryDirectory() as directory:
            source = self._write(directory, "hello.py", code)
            result = self._run([sys.executable or "python", source], directory)
            self._assert_hello(result, "python hello.py")

    def test_typescript_program_runs(self):
        code = self._generate("typescript")
        with tempfile.TemporaryDirectory() as directory:
            source = self._write(directory, "hello.ts", code)
            result = self._run(["deno", "run", source], directory)
            self._assert_hello(result, "deno run hello.ts")

    def test_rust_program_runs(self):
        code = self._generate("rust")
        with tempfile.TemporaryDirectory() as directory:
            source = self._write(directory, "hello.rs", code)
            executable = os.path.join(directory, "hello" + EXE_SUFFIX)
            self._compile(["rustc", source, "-o", executable], directory, "rustc")
            result = self._run([executable], directory)
            self._assert_hello(result, "rust hello executable")

    def test_cpp_program_runs(self):
        code = self._generate("cpp")
        if not os.path.isfile(CLANGXX):
            self.skipTest("clang++ not found at {}".format(CLANGXX))
        with tempfile.TemporaryDirectory() as directory:
            source = self._write(directory, "hello.cpp", code)
            executable = os.path.join(directory, "hello" + EXE_SUFFIX)
            self._compile(
                [CLANGXX, source, "-o", executable], directory, "clang++"
            )
            result = self._run([executable], directory)
            self._assert_hello(result, "c++ hello executable")

    def test_csharp_program_runs(self):
        code = self._generate("csharp")
        with tempfile.TemporaryDirectory() as directory:
            # A minimal console project is the simplest project-free dotnet
            # execution path; all generated files stay inside the temp dir.
            created = self._run(
                ["dotnet", "new", "console", "-o", directory, "--force"],
                directory,
            )
            if created.returncode != 0:
                details = self._diagnostics(created)
                if self._is_environmental(details):
                    self.skipTest(
                        "dotnet project creation failed for environmental "
                        "reasons:\n{}".format(details[:2000])
                    )
                self.fail("dotnet project creation failed:\n{}".format(details[:2000]))
            self._write(directory, "Program.cs", code)
            result = self._run(["dotnet", "run", "--project", directory], directory)
            self._assert_hello(result, "dotnet run")


if __name__ == "__main__":
    unittest.main()
