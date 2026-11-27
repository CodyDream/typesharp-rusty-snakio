# Self-hosting experiment (isolated)

This directory is an **isolated experiment**: an attempt to use the VibeIR
transpiler on its own Python source code. Nothing here is part of the live
project — the original transpiler at the repository root is untouched.

## Layout

- `src/` — a clean copy of the transpiler core only:
  - `vibeir.py`, `cli.py`, `diagnostics.py`
  - all `frontends/**/*.py` and `backends/**/*.py`
  - `examples/`, `tests/`, `runtimes/`, docs, demo/stress/differential
    scripts, `__pycache__` and `.git` are deliberately excluded.
- `csharp/` — machine-generated C# output from transpiling every `.py` file
  in `src/` with the **original** (root-level) transpiler via
  `cli.transpile(source, "python", "csharp")`. Generated for observation only;
  it is not expected to compile.
- `REPORT.md` — factual results of the copy verification and the bulk
  transpile (counts, failure categories, generated excerpt).

The generated C# is a diagnostic artifact: it shows how far the current Python
frontend and C# backend can get on real, nontrivial Python input. No backend or
frontend fixes were attempted as part of this experiment.
