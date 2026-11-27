# TypeSharp Rusty++ snakio — Project Plan

## 1. What we are building

A **bidirectional, multi-language transpiler** built around a single shared intermediate
representation called **VibeIR**.

The core idea is the classic hub-and-spoke design:

```
Source language  ->  Frontend (parser)  ->  VibeIR  ->  Backend (emitter)  ->  Target language
```

Instead of writing a direct translator for every pair of languages (N x M problem), we
write one frontend and one backend per language (N + M problem). Any supported language
can then be translated into any other supported language.

**Examples:**

- `C# -> VibeIR -> Rust`
- `Rust -> VibeIR -> C#`
- `TypeScript -> VibeIR -> Python`
- `Python -> VibeIR -> C++`
- `C++ -> VibeIR -> TypeScript`
- ...and every other pair in either direction.

Write code once in the language you like, then translate it to everything else.

## 2. Project name

**TypeSharp Rusty++ snakio**

## 3. Supported languages

The first version supports these five languages:

| Language | Frontend (source -> VibeIR) | Backend (VibeIR -> target) |
| --- | --- | --- |
| Rust | yes | yes |
| C# | yes | yes |
| C++ | yes | yes |
| Python | yes | yes |
| TypeScript | yes | yes |

### Explicitly dropped (for now)

**Go** and **Java** are *not* in scope. Reason: we are lazy and do not want to install
their toolchains. This is a deliberate scope decision, not a technical limitation of
VibeIR — they can be added later by writing a Go/Java frontend and backend.

## 4. VibeIR — the special intermediate representation

VibeIR is the heart of the project. It is a **high-level, source-faithful AST**, not a
lowered/optimizing compiler IR (no SSA, no instruction scheduling, no inlining).

### 4.1 Design goals

1. **Preserve comments** — every comment in the source survives into VibeIR and is
   emitted again in the target language. Comments are first-class nodes, not trivia to
   be discarded.
2. **Preserve variable names** — identifiers are kept exactly as written; no mangling,
   no renaming, no "optimization" that destroys meaning.
3. **Preserve structure** — blocks, nesting, control-flow shape, class/struct layout,
   and function boundaries stay close to the original code.
4. **No crazy optimization** — we deliberately avoid aggressive transformations. The
   emitted code must remain **readable** and recognizable as the same program.
5. **Readable output** — generated target code should look like something a human
   wrote, not machine-generated spaghetti. Formatting hints and original structure are
   carried through the IR.

### 4.2 What VibeIR holds

- **Modules / files** — imports, top-level declarations, module comments.
- **Type declarations** — struct / class / enum / interface / record, with fields and
  methods, including access modifiers where the source has them.
- **Functions and methods** — parameters, return type, body block, doc comments.
- **Statements** — variable declarations, assignments, expression statements, `if`,
  loops (`for`, `while`), `return`, `match`/`switch`, `try`/`catch`, `break`/`continue`.
- **Expressions** — literals, identifiers, binary/unary ops, calls, field access,
  indexing, construction (`new`), casts, lambdas/closures.
- **Types** — a canonical semantic type plus the **original source spelling** so the
  backend can pick the closest target type and keep intent clear.
- **Metadata** — source language tag, original identifier names, and formatting /
  placement hints (leading, trailing, and inline comment positions).

### 4.3 Shape of a VibeIR node (conceptual)

```
Module {
  source_lang: "csharp",
  comments: [ ... ],
  imports: [ ... ],
  types: [ ... ],
  functions: [ ... ]
}

Function {
  name: "Add",
  params: [ { name: "a", type: { canonical: "i32", original: "int" } },
            { name: "b", type: { canonical: "i32", original: "int" } } ],
  return: { canonical: "i32", original: "int" },
  comments: [ leading doc comment ],
  body: Block { statements: [ ... ] }
}
```

### 4.4 Sketch: C# -> VibeIR -> Rust

**Input (C#):**
```csharp
// Adds two numbers
public int Add(int a, int b) {
    return a + b;
}
```

**VibeIR (simplified):**
```
Function "Add" {
  comment: "// Adds two numbers"
  visibility: public
  params: a:int, b:int
  return: int
  body: Return( Binary(Ident("a"), "+", Ident("b")) )
}
```

**Output (Rust):**
```rust
// Adds two numbers
pub fn add(a: i32, b: i32) -> i32 {
    a + b
}
```

The reverse path (`Rust -> VibeIR -> C#`) uses the same VibeIR nodes; only the frontend
and backend swap.

## 5. Architecture

```
src/
  vibeir/        # IR node definitions, type model, comment/metadata model
  frontends/
    rust/        # Rust source -> VibeIR
    csharp/      # C# source -> VibeIR
    cpp/         # C++ source -> VibeIR
    python/      # Python source -> VibeIR
    typescript/  # TypeScript source -> VibeIR
  backends/
    rust/        # VibeIR -> Rust
    csharp/      # VibeIR -> C#
    cpp/         # VibeIR -> C++
    python/      # VibeIR -> Python
    typescript/  # VibeIR -> TypeScript
  cli/           # `transpile --from <lang> --to <lang> <input>`
```

Public pipeline:

```
parse(lang_in) -> VibeIR -> emit(lang_out)
```

## 6. Guiding rules

- Never drop a comment, a name, or a structural boundary on purpose.
- Prefer a slightly less idiomatic but faithful translation over a clever rewrite.
- If a construct has no direct equivalent, emit the closest readable construct and keep
  a VibeIR note/marker rather than inventing complex rewrites.
- Keep the IR inspectable and human-readable (it should be easy to debug by eye).
- Round trips should be stable: `lang -> VibeIR -> lang` should be readable and close to
  the original.

## 7. Roadmap

1. **Phase 0 — VibeIR core:** define node types, type model, comment/metadata model.
2. **Phase 1 — First vertical slice:** C# frontend + Rust backend (prove `C# -> VibeIR -> Rust`).
3. **Phase 2 — Reverse slice:** Rust frontend + C# backend (prove the chain reverses).
4. **Phase 3 — Remaining frontends/backends:** C++, Python, TypeScript.
5. **Phase 4 — Readability pass:** formatting/comment placement, structural fidelity tests.
6. **Phase 5 — Round-trip tests:** every language pair, plus `lang -> IR -> lang` checks.
7. **Later (optional):** add Go and Java frontends/backends if we ever stop being lazy.

## 8. Non-goals

- Full semantic equivalence for every exotic language feature in v1.
- Aggressive optimization, minification, or code-golf output.
- Guaranteeing generated code is perfectly idiomatic in the target language.
- Go and Java support in the first release.
