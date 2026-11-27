#!/usr/bin/env python3
"""Repeatable self-host verification for the VibeIR transpiler.

Regenerates ``selfhost/csharp/`` from ``selfhost/src/`` using the ORIGINAL
(root-level) ``cli.transpile()``, optionally compiles the generated C# in a
throwaway ``dotnet new console`` project, and writes a short report both to
stdout and to ``selfhost/RECHECK.md``.

Standard library only.  No installs/downloads.  Every persistent write stays
inside ``selfhost/``; build artifacts live in a ``tempfile.TemporaryDirectory``.

Usage:
    python selfhost/recheck.py                 # transpile + build
    python selfhost/recheck.py --no-build      # transpile only
    python selfhost/recheck.py --only frontend # quick iteration (substring)
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

# Never leave __pycache__ in the project root (all persistent writes must stay
# inside selfhost/).  This must be set before importing the project's modules.
sys.dont_write_bytecode = True

SELFHOST = Path(__file__).resolve().parent
ROOT = SELFHOST.parent
SRC = SELFHOST / "src"
OUT = SELFHOST / "csharp"
REPORT = SELFHOST / "RECHECK.md"

# Make absolutely sure the mirrored selfhost/src/cli.py can never be imported
# instead of the live one at the repository root.
sys.path[:] = [p for p in sys.path if not p or Path(p).resolve() != SRC]
sys.path.insert(0, str(ROOT))

import cli  # noqa: E402  (root cli.py, not selfhost/src/cli.py)

if Path(cli.__file__).resolve() != ROOT / "cli.py":
    raise SystemExit("refusing to run: imported the wrong cli module: " + cli.__file__)


def source_files(only):
    """Return (source, relative path) pairs for every .py under selfhost/src."""
    files = []
    for path in SRC.rglob("*"):
        if not path.is_file() or path.suffix.lower() != ".py":
            continue
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(SRC).as_posix()
        if only and only.lower() not in rel.lower():
            continue
        files.append((path, rel))
    return sorted(files, key=lambda item: item[1])


def transpile_all(files):
    """Call the original cli.transpile() for each file and write mirrored .cs.

    Returns (records, generated) where each record is a dict describing the
    per-file OK/FAIL result and ``generated`` holds (cs_path, rel_path) pairs
    for the files actually written this run.
    """
    records = []
    generated = []
    total_bytes = 0

    for path, rel in files:
        record = {"rel": rel, "status": "FAIL", "bytes": 0, "error": ""}
        try:
            source = path.read_bytes().decode("utf-8")
            code = cli.transpile(
                source, "python", "csharp", module_name=path.stem
            )
            if not isinstance(code, str) or not code.strip():
                record["error"] = "empty output"
            else:
                data = code.encode("utf-8")
                target = OUT / Path(rel).with_suffix(".cs")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                record["status"] = "OK"
                record["bytes"] = len(data)
                total_bytes += len(data)
                generated.append((target, Path(rel).with_suffix(".cs").as_posix()))
        except Exception as exc:  # one bad file must not stop the sweep
            record["error"] = "{}: {}".format(type(exc).__name__, exc)
            record["error"] = " ".join(record["error"].split())[:200]

        # Drop stale output for a file that no longer transpiles successfully.
        if record["status"] == "FAIL":
            stale = OUT / Path(rel).with_suffix(".cs")
            try:
                stale.unlink()
            except FileNotFoundError:
                pass

        records.append(record)

    return records, generated, total_bytes


def build(generated):
    """Build generated C# in a temp console project; return build statistics."""
    stats = {
        "exit": None,
        "errors": 0,
        "codes": [],
        "note": "",
        "files": len(generated),
    }
    if shutil.which("dotnet") is None:
        stats["note"] = "dotnet not found"
        return stats

    try:
        with tempfile.TemporaryDirectory(prefix="selfhost-recheck-") as tmp:
            project = Path(tmp) / "project"
            create = subprocess.run(
                ["dotnet", "new", "console", "-o", str(project)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            if create.returncode != 0:
                stats["note"] = "`dotnet new console` failed"
                return stats

            template = project / "Program.cs"
            if template.exists():
                template.unlink()

            # Mirror paths inside the project so identically named modules
            # (expr.cs, stmt.cs, ...) do not collide.
            for source, rel in generated:
                target = project / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)

            proc = subprocess.run(
                ["dotnet", "build", str(project), "--no-restore", "-v:q"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            stats["exit"] = proc.returncode
            output = proc.stdout or ""
    except (OSError, subprocess.SubprocessError) as exc:
        stats["note"] = "build error: {}".format(exc)
        return stats

    # The compiler prints each diagnostic more than once; count unique lines.
    error_lines = {
        line.strip()
        for line in output.splitlines()
        if ": error CS" in line
    }
    stats["errors"] = len(error_lines)
    codes = Counter()
    for line in error_lines:
        codes.update(re.findall(r"error\s+(CS\d+)", line))
    stats["codes"] = codes.most_common(10)
    return stats


def make_report(records, total_bytes, build_stats, only):
    ok = sum(1 for r in records if r["status"] == "OK")
    fail = len(records) - ok
    failures = [r for r in records if r["status"] == "FAIL"]

    lines = [
        "# Self-host recheck",
        "",
        "- Transpiler: original root `cli.py`",
        "- Sources: `selfhost/src` - {} .py file(s){}".format(
            len(records), " (filter: {!r})".format(only) if only else ""
        ),
        "- Transpiled: {} (OK {}, FAIL {})".format(len(records), ok, fail),
        "- Generated C#: {} file(s), {} bytes".format(ok, total_bytes),
        "- Failures:",
    ]
    if failures:
        for r in failures:
            lines.append("  - `{}` - {}".format(r["rel"], r["error"] or "no detail"))
    else:
        lines.append("  - none")

    b = build_stats
    if b["note"]:
        lines.append("- Build: not run ({})".format(b["note"]))
    elif b["exit"] is None:
        lines.append("- Build: not run")
    else:
        lines.append(
            "- Build: exit code {} ({} generated .cs copied)".format(
                b["exit"], b["files"]
            )
        )
    lines.append("- Total CS errors (unique): {}".format(b["errors"]))
    if b["codes"]:
        lines.append(
            "- Top error codes: {}".format(
                ", ".join("{}: {}".format(code, count) for code, count in b["codes"])
            )
        )
    else:
        lines.append("- Top error codes: none")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-build", action="store_true", help="skip the dotnet build step"
    )
    parser.add_argument(
        "--only", metavar="SUBSTRING", help="only transpile sources whose path matches"
    )
    args = parser.parse_args(argv)

    if not SRC.is_dir():
        parser.error("missing source directory: " + str(SRC))

    files = source_files(args.only)
    records, generated, total_bytes = transpile_all(files)
    stats = build(generated) if not args.no_build else {
        "exit": None, "errors": 0, "codes": [], "note": "--no-build", "files": 0,
    }

    report = make_report(records, total_bytes, stats, args.only)
    sys.stdout.write(report)
    REPORT.write_text(report, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
