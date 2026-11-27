# Architecture, in plain English

This transpiler turns source code from one language into VibeIR (a shared,
source-faithful tree of `Module` / `Function` / `Stmt` / `Expr` nodes), then
turns VibeIR back into another language. Frontends parse; backends emit.
`vibeir.py` is the contract both sides agree on.

The IR keeps growing — new expression kinds like `fstring`, `conditional`,
`comprehension`, `lambda` and `builtin` get added as we support more Python.
That growth is the main scaling problem. Here are the four patterns we use to
handle it, and when to reach for each one.

---

## 1. Handler registry

A registry is just a dictionary from a *key* to a function that handles it.
`ir_visitor.Visitor` looks up the key and calls the function. No node class has
to know anything about the visitor.

```python
from ir_visitor import Visitor
import vibeir

v = Visitor()

@v.register("Expr")            # broad: every Expr kind
def any_expr(node):
    return f"<{node.kind}>"

@v.register("Expr:literal")    # specific: overrides the broad one
def literal(node):
    return repr(node.value)

v.visit(vibeir.literal(42))    # "'42'"
```

The lookup order is `Expr:literal` → `Expr` → `literal`. That means you can
write one handler for a whole family and override only the special cases.
The `Expr:kind` form matters: `Expr.kind == "raw"` and `Stmt.kind == "raw"`
both exist, and the family prefix keeps them apart.

If no key matches, `Visitor.fallback` is called. Override it (or pass
`fallback=...`) when you want a default behaviour such as "render raw source"
or "count this and keep walking". The default raises, which is good during
development because a forgotten kind is loud, not silent.

**Use it when:** several tools need different behaviour over the same nodes
(a backend, a linter, a stats collector), the IR changes often, or you cannot
edit `vibeir.py`. This is our default. It is why `ir_visitor.py` works with the
current dataclasses untouched — we deliberately did *not* add an `accept()`
method to every node: that would put visitor knowledge inside the shared IR,
spread boilerplate across nine dataclasses, and make every new kind require
editing the data model plus every visitor.

---

## 2. `match` statements

For a self-contained emitter that handles a handful of kinds and does not need
to be extended by other code, Python's `match` (3.10+) is wonderfully readable.

```python
def emit_expr(e):
    match e.kind:
        case "literal":
            return repr(e.value)
        case "ident":
            return e.value
        case "binary":
            return f"{emit_expr(e.left)} {e.op} {emit_expr(e.right)}"
        case "builtin" if e.target is None:
            return f"{e.value}({', '.join(map(emit_expr, e.args))})"
        case _:
            raise NotImplementedError(f"cannot emit {e.kind}")
```

Guards (`if e.target is None`) and patterns that unpack `data` keep related
logic in one place. It is fast to write and trivial to review.

**Use it when:** the set of cases is small and stable, the logic belongs to one
function, and nobody else needs to plug in new cases. Avoid it for a long-lived
backend where kinds are added every week — a 400-line `match` with three
near-identical copies in different backends is exactly what the registry
pattern prevents.

---

## 3. Per-family modules

Once there are several frontends and backends, one giant file per side stops
scaling. We split by *language family* instead:

```text
frontends/  python_frontend.py, typescript_frontend.py, rust_frontend.py, ...
backends/   python_backend.py,  typescript_backend.py,  rust_backend.py,  ...
```

Every frontend exposes `parse(source) -> Module`; every backend exposes
`emit(module) -> str`. `cli.py` just picks the two files by language code and
glues them together:

```python
code = backend.emit(frontend.parse(source))
```

Shared helpers go in `vibeir.py` (constructors like `builtin()` and
`comprehension()`), not in a copy in every backend. A backend may still have a
small private dispatch table for builtin *names* (`len` → `.Count`, `append` →
`.push`) — that is another, tiny registry.

**Use it when:** behavior varies by target language and you want to add a new
language by adding one file. The interface stays fixed, so nothing else has to
change. Don't split by node kind (one file per `Expr.kind`) — that scatters a
single expression across a dozen files and makes the flow impossible to follow.

---

## 4. IR-schema codegen

`vibeir.py` is the source of truth, but writing the *same* list of node kinds in
a registry, a test matrix and a stub file by hand invites drift. `ir_codegen.py`
reads the dataclasses with `dataclasses.fields` and writes
`generated_ir_stubs.py`:

```python
# ir_codegen.py (idea)
import vibeir
from dataclasses import fields

for f in fields(vibeir.Expr):
    print(f.name, f.type)  # 'kind', 'value', 'op', ... -> schema snapshot
```

The generated module contains a schema snapshot, the sorted kind tuples, a
registry skeleton, and one clearly marked TODO function per kind:

```python
# generated_ir_stubs.py (generated)
# TODO: implement the Expr kind 'comprehension'.
def handle_expr_comprehension(node: vibeir.Expr) -> Any:
    raise NotImplementedError("TODO: handle Expr kind 'comprehension'")
```

It is deterministic (sorted keys, no timestamps) and rerunnable with
`python ir_codegen.py`. New kinds are picked up from the hardcoded SPEC.md list,
the `kinds:` docstring block in `vibeir.py`, and literal `Expr("newkind", ...)`
calls — so extra kinds or extra dataclass fields added by another agent do not
break generation. Unknown kinds still land in `Visitor.fallback` at runtime.

Generated files are a starting point, not a place to write real logic: edit
`ir_codegen.py` if the *shape* of the scaffold should change, and put real
handlers in your visitor or backend.

**Use it when:** a list must stay in sync with the IR schema, or you need a
complete checklist of kinds to fill in. Don't generate business logic —
generation is best at mechanical, repetitive structure.

---

## Which one should I use?

| Situation | Pattern |
| --- | --- |
| Several tools over the same nodes; IR keeps changing | Handler registry |
| Small, local, closed set of cases | `match` statement |
| New input/output language | Per-family module |
| A list that must mirror `vibeir.py` exactly | IR-schema codegen |

They combine well: a backend lives in its own file (pattern 3), uses a
registry for expression kinds (pattern 1), uses `match` for a closed subproblem
like map canonical type names (pattern 2), and starts from generated stubs when
a batch of new kinds arrives (pattern 4).

---

## Worked example: adding duck typing

Duck (structural) typing is a good illustration of why the IR is a plain tree of
dataclasses and why dispatch goes through a handler registry. Supporting it did
not mean rewriting every parser or changing the shape of the whole program:

- A protocol declaration is just a `TypeDecl` with a new `kind` value,
  `"protocol"`. The existing dataclass did not need new fields — its `methods`
  already hold the protocol's stub methods.
- An inferred parameter type is a filled-in `VType(kind="duck", members=[...])`.
  `members` holds small `Member` records, and calls or field accesses on such a
  receiver stay ordinary `call`/`field` nodes. No new expression kind was
  needed for them.
- `hasattr` and `isinstance` become one new expression kind, `typecheck`, whose
  `value` says which test it is and whose `data` carries the details.

The Python frontend sets those fields while walking the AST it already knows
how to read; it does not change the dataclasses. On the output side each backend
just adds handlers for the new keys — `TypeDecl:protocol`, `Expr:typecheck`,
and the `duck`/`dynamic` type kinds — and emits its own native form: a
TypeScript `interface`, a Rust `trait`, a C# `interface` with a `where`
constraint, a C++ `concept` with `requires`, or plain Python
`Protocol`/`hasattr`. Because the registry falls back from `Expr:typecheck` to
`Expr`, an emitter can handle the whole family at once and override only the
special cases.

The payoff: one new expression kind and a couple of new `kind` values, handled
by adding a few small functions. No visitor interface, no node class, and no
other language's frontend had to be rewritten. That is the scaling argument for
patterns 1 and 3 in one concrete example.
