"""Compile and run generated C++ with the toolchains installed on this machine.

Public API::

    ok, stdout, reason = run_cpp(source, timeout=60)

``ok`` is True only when the program compiled *and* ran with exit code 0.
``stdout`` is the program's captured stdout (empty on failure).
``reason`` is "" on success, otherwise a short, human-readable explanation.

Compiler strategy (no downloads, no installs):

1. Find ``vcvars64.bat`` under ``C:\\Program Files\\Microsoft Visual Studio``
   (including the ``18\\Community`` / ``18\\BuildTools`` layouts and older
   version/edition combinations) and compile with MSVC ``cl.exe``.
2. If that is unavailable or fails, fall back to
   ``C:\\Program Files\\LLVM\\bin\\clang-cl.exe``.  When a vcvars script was
   found it is sourced first so ``clang-cl`` can see the MSVC headers and
   libraries.  Plain ``clang++`` is deliberately NOT used: the installed LLVM
   build cannot consume the installed MSVC STL headers (STL1000).

All build artifacts live in a temporary directory which is removed on exit.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Optional, Tuple

VS_ROOTS: Tuple[Path, ...] = (
    Path(r"C:\Program Files\Microsoft Visual Studio"),
    Path(r"C:\Program Files (x86)\Microsoft Visual Studio"),
)
CLANG_CL = Path(r"C:\Program Files\LLVM\bin\clang-cl.exe")
EXE_SUFFIX = ".exe" if os.name == "nt" else ""


@lru_cache(maxsize=1)
def find_vcvars64() -> Optional[Path]:
    """Return the first ``vcvars64.bat`` found, or None.

    Known layouts (VS 18/17/16, Community/Professional/Enterprise/BuildTools)
    are checked first; a recursive walk of the Visual Studio root follows.
    """
    for root in VS_ROOTS:
        if not root.is_dir():
            continue
        for version in ("18", "17", "16"):
            for edition in (
                "Community",
                "BuildTools",
                "Professional",
                "Enterprise",
                "Preview",
                "CommunityPreview",
            ):
                candidate = (
                    root
                    / version
                    / edition
                    / "VC"
                    / "Auxiliary"
                    / "Build"
                    / "vcvars64.bat"
                )
                if candidate.is_file():
                    return candidate
        for dirpath, _dirnames, filenames in os.walk(root):
            if "vcvars64.bat" in filenames:
                return Path(dirpath) / "vcvars64.bat"
    return None


def _diagnostics(result: subprocess.CompletedProcess) -> str:
    """Combine compiler stdout/stderr into one compact diagnostic string."""
    parts = [
        (result.stdout or "").strip(),
        (result.stderr or "").strip(),
    ]
    return "\n".join(part for part in parts if part).strip()[:2000]


# Diagnostics that point at the toolchain / SDK rather than at generated code.
# A non-environmental cl.exe error is authoritative: trying the clang-cl
# fallback afterwards would append its own STL1000 noise and could make a real
# generated-code compile error look like an environment skip.
ENVIRONMENTAL_HINTS: Tuple[str, ...] = (
    "stl1000",
    "unexpected compiler version",
    "expected clang",
    "cannot open include file",
    "windows sdk",
    "fatal error lnk",
    "lnk1104",
    "'cl' is not recognized",
    "cl.exe not found",
    "not recognized as an internal or external command",
)


def _looks_environmental(details: str) -> bool:
    lowered = details.lower()
    return any(hint in lowered for hint in ENVIRONMENTAL_HINTS)


def _compile(command: str, cwd: str, timeout: int) -> Tuple[bool, str]:
    """Run a ``cmd /c`` compile command, returning (ok, diagnostics)."""
    try:
        # shell=True on Windows runs the string via ``cmd /c`` without adding
        # another layer of quoting around already quoted batch-file paths.
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        return False, "compile timed out after {}s: {}".format(timeout, command)
    except OSError as exc:
        return False, "could not start compiler: {}: {}".format(command, exc)
    return result.returncode == 0, _diagnostics(result)


def _execute(executable: Path, cwd: str, timeout: int) -> Tuple[bool, str, str]:
    """Run a compiled executable, returning the public (ok, stdout, reason)."""
    try:
        result = subprocess.run(
            [str(executable)],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        partial = exc.stdout or ""
        if isinstance(partial, bytes):
            partial = partial.decode("utf-8", "replace")
        return False, partial, "C++ program timed out after {}s".format(timeout)
    except OSError as exc:
        return False, "", "could not start C++ executable: {}".format(exc)

    stdout = result.stdout or ""
    if result.returncode != 0:
        details = _diagnostics(result)
        return False, stdout, "C++ program exited with {}: {}".format(
            result.returncode, details or "no diagnostics"
        )
    return True, stdout, ""


def run_cpp(source: str, timeout: int = 60) -> tuple[bool, str, str]:
    """Compile and execute ``source`` as C++.

    Returns ``(ok, stdout, reason)``.  On failure ``stdout`` is empty unless
    the program started but exited non-zero; ``reason`` then explains whether
    the toolchain was unavailable, compilation failed, or the run failed.
    """
    if not isinstance(source, str):
        raise TypeError("run_cpp expects source as str, got {}".format(type(source).__name__))

    with tempfile.TemporaryDirectory(prefix="vibeir_cpp_") as tmp:
        source_path = os.path.join(tmp, "program.cpp")
        executable = os.path.join(tmp, "program" + EXE_SUFFIX)
        with open(source_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(source)

        vcvars = find_vcvars64()
        failures = []

        # 1) MSVC cl.exe, with the environment configured by vcvars64.bat.
        if vcvars is not None:
            command = (
                'call "{}" >nul && cl /EHsc /nologo /std:c++20 "{}" /Fe:"{}"'
            ).format(vcvars, source_path, executable)
            ok, details = _compile(command, tmp, timeout)
            if ok:
                return _execute(Path(executable), tmp, timeout)
            failures.append("cl.exe: {}".format(details or "no diagnostics"))
            if not _looks_environmental(details):
                # Real error in the generated source: do not let fallback
                # toolchain noise turn this into a misleading SKIP.
                return False, "", failures[-1]
        else:
            failures.append(
                "toolchain unavailable: vcvars64.bat not found under {}".format(
                    ", ".join(str(path) for path in VS_ROOTS)
                )
            )

        # 2) clang-cl.exe, using MSVC headers/libs when vcvars is available.
        if CLANG_CL.is_file():
            prefix = 'call "{}" >nul && '.format(vcvars) if vcvars is not None else ""
            command = '{}"{}" /EHsc /nologo /std:c++20 "{}" /Fe:"{}"'.format(
                prefix, CLANG_CL, source_path, executable
            )
            ok, details = _compile(command, tmp, timeout)
            if ok:
                return _execute(Path(executable), tmp, timeout)
            failures.append("clang-cl.exe: {}".format(details or "no diagnostics"))
        elif vcvars is None:
            # No compiler was available at all -- this is an environment issue.
            failures.append(
                "toolchain unavailable: clang-cl.exe not found at {}".format(CLANG_CL)
            )
        else:
            # cl.exe was present and produced a real diagnostic; do not label
            # the missing optional fallback as a toolchain failure, or a real
            # generated-code error would be mistaken for a SKIP.
            failures.append("clang-cl fallback not available at {}".format(CLANG_CL))

        return False, "", "C++ compile failed; " + " | ".join(failures)
