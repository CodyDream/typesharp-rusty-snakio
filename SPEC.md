# VibeIR contract — TypeSharp Rusty++ snakio

All agents must build against this exact contract. Read `vibeir.py` for the dataclasses.

Language codes (strings): `python`, `rust`, `csharp`, `cpp`, `typescript`.

## Required module interfaces

Every frontend file exposes:

```python
def parse(source: str) -> Module:
    ...
```

Every backend file exposes:

```python
def emit(module: Module) -> str:
    ...
```

`cli.py` exposes:

```python
def transpile(source: str, from_lang: str, to_lang: str, *, module_name: str = "") -> str: ...
def transpile_with_module(
    source: str, from_lang: str, to_lang: str, *, module_name: str = ""
) -> Tuple[str, Module]: ...
```

`module_name` is keyword-only and optional (default `""`), so all existing
positional calls keep working. When parsing succeeds, `cli` assigns the given
value to `module.name`. The CLI derives it from the input file stem in
single-file and batch modes (`Path(path).stem`); stdin mode leaves it empty.

## Module name (bulk builds)

`Module.name: str = ""` is the last field of the dataclass (added at the end so
existing positional construction stays compatible). It carries an optional
module identifier, normally the source file stem of the translated unit.

Backends **may** use `module.name` as a namespace / module identifier when
translating many modules in bulk (for example, to emit a distinct C#
`namespace`, a Rust `mod`, a C++ `namespace`, or a TypeScript `module` per input
file). Backends that ignore it keep producing byte-identical output for single
modules; an empty string means "no name was supplied".

## Node kinds to support (minimum)

Expression kinds (`vibeir.Expr.kind`):
- `literal` — `value` is a Python str/int/float/bool/None
- `ident` — `value` is the identifier name
- `binary` — `left`, `op`, `right` (comparison operators include `is` / `is not`, see below)
- `unary` — `op`, `right`
- `call` — `target` (Expr), `args` (list of Expr)
- `field` — `target` (Expr), `value` (field name)
- `index` — `target` (Expr), `args` (one index Expr)
- `new` — `value` (type name), `args`
- `cast` — `vtype`, `right`
- `raw` — `raw` source snippet
- `fstring` — `data["parts"]` (see below)
- `conditional` — `cond`, `data["then"]`, `data["else"]` (see below)
- `comprehension` — `data["elt"]`, `data["var"]`, `data["iter"]`, `data["filter"]`, `data["generator"]` (see below)
- `lambda` — `data["params"]`, `data["body"]` (see below)
- `builtin` — `value` (builtin name), `args` / `target`, `data["kwargs"]` (see below)
- `typecheck` — `value` (test kind), `target`, `data` (see "Duck / structural typing")

`Expr` fields (all optional except `kind`): `value`, `op`, `left`, `right`, `args`, `target`,
`vtype`, `raw`, `data`, `cond`. **`cond` on `Expr` is the condition of a `conditional`
expression; it is distinct from `Stmt.cond` used by `if`/`while`.**

Statement kinds (`vibeir.Stmt.kind`):
- `var` — `name`, `vtype`, `expr`, `mutable`
- `assign` — `target`, `expr`
- `expr` — `expr`
- `return` — `expr` (may be None)
- `if` — `cond`, `body`, `orelse`
- `for` — `name`, `expr` (iterable), `body`
- `while` — `cond`, `body`
- `break`, `continue`
- `comment` — `comments[0]`
- `block` — `body`
- `raw` — `raw`
- `try` — `body`, `handlers`, `orelse`, `finalbody` (see "Structured statements" below)
- `raise` — `expr` (may be `None` for a bare re-raise)
- `assert` — `cond`, `expr` (optional message)

`Stmt` fields (all optional except `kind`): `name`, `vtype`, `expr`, `target`,
`cond`, `body`, `orelse`, `comments`, `raw`, `mutable`, `handlers`, `finalbody`.
`handlers` and `finalbody` are appended at the end of the dataclass, so
`Stmt(kind, ...)` construction from older frontends stays valid.

Comments: `vibeir.Comment(text, style, placement)`; `text` has NO comment marker.
Frontends must strip markers (`#`, `//`, `/* */`, `///`).
Backends must emit the correct marker for the target language, preserving `placement`.

Comparison / identity operators: the Python frontend emits the source spelling in
`Expr.op`: `==`, `!=`, `<`, `<=`, `>`, `>=`, `in`, `not in`, `is`, `is not`.
In particular `x is y` and `x is not y` are **not** rewritten to `==` / `!=` in
the IR; they are ordinary `binary` nodes with `op="is"` / `op="is not"`.
Backends map them to the target's identity/equality spelling where available.
Boolean `and` / `or` / `not` are unchanged: `binary(..., "&&"|"||", ...)` and
`unary(op="!", ...)`. No new `raw` nodes are introduced for any of these.

Types: `vibeir.VType(name, original, args, kind="nominal", members=[])`. Canonical names:
`void`, `bool`, `int`, `float`, `str`, `list`, `dict`, `any`, or a custom name.
Use `vibeir.parse_type(spelling)` in frontends; backends map canonical names to target syntax.
The first three constructor arguments are unchanged, so old frontend/backend code
constructing `VType(name, original, args)` remains valid. `kind` and `members`
carry the structural typing information documented below (all existing types are
`kind="nominal"` with no members, so old IR is unaffected).

`TypeDecl.kind` additionally accepts `"protocol"` for structural declarations
(Python `typing.Protocol`, optionally `@runtime_checkable`).

## Structured high-level expressions

New in Phase 1: `Expr.data: dict` is a **language-neutral payload** (plain `dict`) used by
the structured kinds below. Its values are only `Expr`, `str`, `int`, `bool`, `None`,
`list`, `tuple`, and nested `dict` — never `ast` nodes and never raw source snippets
(except the intentional `text` pieces of an f-string and the optional `format_specs`).
All old kinds ignore `data`, so existing frontends/backends remain valid. Convenience
constructors live in `vibeir.py`: `fstring`, `conditional`, `comprehension`, `lambda_expr`,
`builtin`.

### `fstring` (interpolated string)

```
Expr(
    kind = "fstring",
    data = {
        "parts": [ ("text", str) | ("expr", Expr), ... ],
        # optional:
        "format_specs": { int_part_index: str, ... },
    },
)
```

- `data["parts"]` is an **ordered** list. Each element is a 2-tuple:
  - `("text", s)` — a literal chunk `s` (may be empty; may contain newlines/quotes).
  - `("expr", e)` — an interpolated expression `e` (any `Expr` kind, including
    `builtin`, `field`, `conditional`, `comprehension`).
- In the live IR these are Python **tuples**; after `asdict()`/`vibeir.dump()`/JSON they
  appear as 2-element **lists**. Backends reading dumped IR should accept both.
- `data["format_specs"]` is optional: it maps the **part index** to the **literal**
  format-spec text (e.g. `".2f"`) for f-string fields that have one. Specs that contain
  their own interpolation are omitted (never stored as source/f-string text). Backends
  may ignore this key when the target language has no equivalent, but must still render
  the interpolated expression.
- `!r` / `!s` / `!a` conversions are NOT separate markers: the frontend encodes them as
  `Expr("builtin", value="repr"|"str"|"ascii", args=[<field expr>])` inside the
  `("expr", ...)` tuple. Backends that do not support a conversion may render the inner
  expression normally.
- Backends must emit a target-language interpolated string / concatenation where every
  text piece is emitted literally (with correct escaping) and every expr piece is
  emitted via `emit_expr`. **No Python `f"..."`, braces, or `!r` syntax may leak.**

Example: `f"{status} {self.title} (Priority: {self.priority})"` → parts:
`("expr", ident("status"))`, `("text", " ")`, `("expr", field(title, ident("self")))`,
`("text", " (Priority: ")`, `("expr", field(priority, ident("self")))`, `("text", ")")`.

### `conditional` (ternary / `a if c else b`)

```
Expr(
    kind = "conditional",
    cond = Expr,               # the test
    data = { "then": Expr, "else": Expr },
)
```

**Decision (normative): the else-branch is `data["else"]`, NOT `right` and NOT
`orelse`.** The `right` field stays reserved for `binary`/`unary` operands. Both
branches are always present and are always `Expr`.

Backends render their language's conditional form, e.g. Rust/C#/C++/TypeScript
`(<cond>) ? (<then>) : (<else>)`, Python `(<then>) if (<cond>) else (<else>)`.
Do not emit Python `if`/`else` keywords into non-Python output.

Example: `"[x]" if self.completed else "[ ]"` →
`Expr("conditional", cond=field("completed", ident("self")),
data={"then": literal("[x]"), "else": literal("[ ]")})`.

### `comprehension` (list comprehension / generator expression)

```
Expr(
    kind = "comprehension",
    data = {
        "elt":       Expr,      # element/result expression
        "var":       str,       # loop variable name
        "iter":      Expr,      # iterable expression
        "filter":    Expr | None,   # combined if-condition, or None
        "generator": bool,      # True for a generator expression, False for list comp
        # optional extensions:
        "kind":      "set",     # only for Python set comprehensions; absent = list
        "generators": [ {"var": str, "iter": Expr, "ifs": [Expr, ...]}, ... ],
    },
)
```

- `data["generator"]` is always present. `True` means generator expression
  (`(x for x in xs)`), `False` means list comprehension (`[x for x in xs]`).
- `data["filter"]` is `None` when there is no `if` clause. Multiple `if` clauses are
  combined into one `Expr` with chained `binary(..., "&&", ...)`.
- `data["generators"]` is optional and only present for comprehensions with more than
  one `for` clause; it lists the *additional* generators in source order. Backends that
  only support one generator may ignore this key (render the primary one).
- `data["elt"]` is the element expression; for a generator passed to `sum(...)` it is
  typically `literal(1)`.

Example: `[task for task in self.tasks if not task.completed]` →
`elt=ident("task")`, `var="task"`, `iter=field("tasks", ident("self"))`,
`filter=unary("!", field("completed", ident("task")))`, `generator=False`.
`sum(1 for task in self.tasks if task.completed)` is the same shape with
`elt=literal(1)`, `filter=field("completed", ident("task"))`, `generator=True`.

Backends should emit an equivalent comprehension/iterator/filter in the target language
(e.g. Rust `iter().filter(...).map(...).collect()`, C# LINQ, C++ ranges/`push_back` loop,
TS `.filter(...).map(...)`, Python `[...]` / `(...)`). **No Python `for ... in ... if ...`
syntax may leak into non-Python output.**

### `lambda` (anonymous function)

```
Expr(
    kind = "lambda",
    data = {
        "params": [str, ...],   # parameter names, in order
        "body":   Expr,         # single expression body
        # optional:
        "defaults": { str: Expr },   # param name -> default value
    },
)
```

- `data["params"]` contains plain names; `*name` / `**name` are prefixed with `*` / `**`
  when present (same convention as `Param.name` in functions).
- `data["defaults"]` is optional and only present when the lambda has defaults.
- Backends emit their native closure/arrow/lambda form. The body is a single expression.
  **No Python `lambda x: ...` syntax may leak into non-Python output.**

Example: `key=lambda task: task.priority` →
`Expr("lambda", data={"params": ["task"], "body": field("priority", ident("task"))})`.

### `builtin` (builtin function / container / string operation)

```
Expr(
    kind = "builtin",
    value = "<name>",       # builtin name, see catalog
    target = Expr | None,   # receiver for method-style builtins; None otherwise
    args   = [Expr, ...],   # positional arguments
    data   = { "kwargs": {str: Expr}, "star_kwargs": [Expr, ...] },  # optional
)
```

`value` is always a plain name string, never source text. Backends map it to the
target language's equivalent call. If a backend does not recognize a name, emit a normal
call to that name (do **not** print any Python syntax).

Two shapes:

1. **Free-function builtins**: `target` is `None`; arguments are in `args`.
   Names emitted by the Python frontend (exact set):
   `len`, `sum`, `sorted`, `str`, `int`, `float`, `bool`, `list`, `dict`, `set`, `tuple`,
   `abs`, `min`, `max`, `range`, `enumerate`, `zip`, `map`, `filter`, `reversed`, `any`,
   `all`, `repr`, `ascii`, `ord`, `chr`, `round`, `pow`, `divmod`, `isinstance`, `type`,
   `hash`, `iter`, `next`, `open`, `input`, `super`, `format`, `bin`, `hex`, `oct`,
   `bytes`, `bytearray`, `frozenset`, `slice`, `callable`, `hasattr`, `getattr`,
   `setattr`, `delattr`, `vars`, `dir`, `id`, `complex`.
   Example: `len(self.tasks)` → `builtin(value="len", target=None,
   args=[field("tasks", ident("self"))])`.
   `sorted(tasks, key=lambda ...)` → `builtin(value="sorted", args=[ident("tasks")],
   data={"kwargs": {"key": Expr("lambda", ...)}})`.

2. **Method-style builtins**: `target` is the **receiver expression**; `args` are the
   arguments. Names emitted by the Python frontend (exact set):
   `append`, `extend`, `insert`, `remove`, `pop`, `clear`, `sort`, `reverse`, `count`,
   `index`, `copy`, `add`, `discard`, `update`, `get`, `items`, `keys`, `values`,
   `strip`, `lstrip`, `rstrip`, `lower`, `upper`, `capitalize`, `title`, `replace`,
   `split`, `join`, `startswith`, `endswith`, `find`, `rfind`, `format`, `write`,
   `read`, `close`.
   Example: `self.tasks.append(new_task)` → `builtin(value="append",
   target=field("tasks", ident("self")), args=[ident("new_task")])`.

Keyword arguments (for `call` **and** `builtin`):
- `data["kwargs"]`: `dict[str, Expr]`, mapping keyword name to its value expression.
- `data["star_kwargs"]`: optional `list[Expr]` for `**mapping` unpacking.
- Positional args stay in `args`. These keys are omitted when empty.
- Example: `manager.add_task("Buy groceries", priority=2)` →
  `call(target=field("add_task", ident("manager")), args=[literal("Buy groceries")],
  data={"kwargs": {"priority": literal(2)}})`.
- Backends that do not support named arguments must still emit the value expressions
  (e.g. positionally or as a comment) rather than dropping them or leaking `name=`.

### Duck / structural typing (Phase 1)

This is a **language-neutral** model of structural typing: no Python syntax is
stored in the IR and no backend may emit Python syntax into another language.

#### `VType` extensions (normative schema)

```
VType(
    name:    str,                     # canonical name; "any" for inferred ducks
    original: str = "",               # source spelling, when known
    args:    List[VType] = [],        # unchanged generic arguments
    kind:    str = "nominal",         # "nominal" | "duck" | "dynamic"
    members: List[Member] = [],       # required members when kind == "duck"
)
```

- `kind="nominal"`: the default; a named type in the target language. Old IR is
  always nominal.
- `kind="duck"`: any value exposing **all** `members` is acceptable. `name` is a
  descriptive hint (a Protocol name, or `"any"` for an inferred parameter duck);
  it is **not** a nominal requirement.
- `kind="dynamic"`: a completely unconstrained value. `VType(name="any",
  original="", kind="dynamic")` is the canonical dynamic value; use
  `vibeir.dynamic_type()`.
- Helpers: `vibeir.duck_type(name, members)` and `vibeir.dynamic_type()`.

`Member` (a required structural member of a duck type):

```
Member(
    name:        str,                 # member name, no receiver prefix
    is_method:   bool = False,        # True for a method, False for an attribute
    params:      List[Param] = [],    # method parameters (receiver omitted)
    return_type: VType | None = None, # method return type (None = unspecified)
    vtype:       VType | None = None, # attribute type (None = unspecified)
)
```

Method members use `is_method`, `params` and `return_type`; attribute members
use `vtype`. Both forms are JSON-safe through `asdict()`/`vibeir.dump()`.

#### Protocol declarations

A Python `class Foo(Protocol):` (with or without `@runtime_checkable`) becomes
`TypeDecl(name="Foo", kind="protocol", methods=[Function, ...])`. Methods are
kept as ordinary `Function` nodes (their bodies are stubs, typically `...`).
Each method/annotated attribute also becomes a `Member` on every `VType` that
refers to that protocol. Members of protocols in scope are attached to the
corresponding annotation: an annotation spelling that names a known protocol
yields `VType(name="Foo", original="Foo", kind="duck", members=[...])`; an
unknown/out-of-scope name stays nominal with its original spelling.

#### Inferred parameter ducks

Unannotated, non-receiver function parameters get lightweight one-level
inference: scan the function body for `x.member()` (method member) and
`x.member` (attribute member) on the **bare** parameter `x`. Members are
deduplicated by name; a method call wins over a plain attribute read. When at
least one member is found, set `Param.vtype = duck_type("any", members)` with
`original=""`. When none is found, set `Param.vtype = dynamic_type()`. Nested
accesses such as `x.y.z` or calls on `x.y` are intentionally not inferred.

#### `typecheck` expression (normative schema)

```
Expr(
    kind = "typecheck",
    value = "hasattr" | "isinstance" | "duck",   # the operator name
    target = Expr,                                # the value being tested
    data = {...},                                  # operator-specific payload
)
```

There is deliberately **no** `value2` field; `data` alone carries the payload.
Exact per-operator schemas:

| `value` | `data` | Meaning |
| --- | --- | --- |
| `"hasattr"` | `{"name": str}` | `target` has an attribute/member named `name`. |
| `"isinstance"` | `{"type": str \| VType}` | `target` satisfies a known protocol type. `type` is the protocol name string when the frontend knows it, or a full `VType` dict for a structural type. |
| `"duck"` | `{"members": [Member-as-dict, ...]}` | Positive structural check: `target` exposes all listed members. |

Convenience constructor: `vibeir.typecheck(op, target, **data)`, e.g.
`vibeir.typecheck("hasattr", ident("o"), name="quack")`. A `VType` placed in
`data` is serialized to a plain dict by `asdict()`, so dumped IR stays JSON-safe
(and backends should accept either a string or a mapping for `data["type"]`).

#### Backend mapping (SHOULD)

Backends should emit the target language's native structural form when one
exists:

| Construct | TypeScript | Rust | C# | C++ | Python |
| --- | --- | --- | --- | --- | --- |
| `TypeDecl(kind="protocol")` | `interface Foo { ... }` | `trait Foo { ... }` | `interface IFoo { ... }` | concept or `struct Foo` with `requires` | `class Foo(Protocol): ...` |
| `VType(kind="duck")` parameter | `T extends Foo` / `T extends { ... }` | `T: Foo` | `where T : IFoo` | `template<class T> requires Foo<T>` | `Foo` / `Any` |
| `VType(kind="dynamic")` | `any` / `unknown` | `Box<dyn Any>` | `dynamic` | `std::any` | `Any` |
| `typecheck("hasattr", ...)` | `"name" in obj` | compile-time bound or `Any` check | `obj is IFoo` | concept/`requires` check | `hasattr(obj, "name")` |
| `typecheck("isinstance", ...)` | type guard | trait bound / `Any` check | `obj is IFoo` | `requires` / `std::any_cast` | `isinstance(obj, Foo)` |
| `typecheck("duck", ...)` | structural type test | trait bound check | interface check | `requires` expression | `isinstance`/`hasattr` checks |

**If a target language has no native structural form**, emit its dynamic type
(`any`, `dynamic`, `std::any`, ...) plus a clear source comment describing the
required `Member` names — never Python syntax (no `Protocol`, `Any`, `hasattr`,
`isinstance`, or `...`-stub spelling leaked into a non-Python target). Calls and
field accesses on a duck-typed receiver remain ordinary `call`/`field` nodes;
the structural information lives on the `VType`, so no new expression kind is
needed for them.

### Backward compatibility notes for backends

- Old frontends may still place keyword arguments in `args` as
  `Expr("raw", raw="name=value")`. Backends should keep tolerating that shape.
- `raw` expressions/statements are still valid; keep the existing fallback. The Phase 1
  Python frontend emits **zero** `raw` nodes for `examples/task_manager.py`.
- Every old `Expr` now serializes with `"data": {}` and `"cond": null`; ignore them for
  old kinds.

## Structured statements: try / raise / assert

The Python frontend converts exception handling and assertions into structured
`Stmt` nodes instead of dropping them into `Stmt("raw", ...)`.  Normative schema
(only existing `Expr`/`Stmt` fields plus the two new `Stmt` fields `handlers`
and `finalbody` are used):

```
Stmt(kind="try", body=[Stmt, ...], handlers=[
        {"type": Expr | None, "name": str | None, "body": [Stmt, ...]},
        ...
     ], orelse=[Stmt, ...], finalbody=[Stmt, ...])

Stmt(kind="raise", expr=Expr | None)

Stmt(kind="assert", cond=Expr, expr=Expr | None)
```

Details:

- `try.body` is the guarded block.  `handlers` is a **list of plain dicts** in
  source order, one per `except` clause.  Each dict has exactly three keys:
  - `type`: the converted exception-type expression (`Expr`), or `None` for a
    bare `except:`.  A tuple type (`except (A, B):`) is an ordinary expression.
  - `name`: the bound name (`str`) for `except E as e`, otherwise `None`.
  - `body`: the converted `List[Stmt]` of that handler, recursively converted
    (nested `try`/`raise`/`assert` inside it become structured nodes too).
- `orelse` is the `else:` block (`[]` when absent) and `finalbody` is the
  `finally:` block (`[]` when absent).  A `try` with no handlers at all is a
  `try`/`finally` form.
- `raise` with no expression (bare re-raise inside an `except` body) has
  `expr=None`.  `raise E` / `raise E(...)` store the converted exception
  expression in `expr`.
  Optional extension: `raise E from cause` puts the converted `cause` expression
  in `expr.data["cause"]` (an existing `Expr.data` payload, not a new field).
- `assert cond` has `expr=None`; `assert cond, message` stores the converted
  message in `expr`.
- Comments are preserved on the enclosing statements and inside every clause
  body, including comments on `except`/`else`/`finally` header lines.
- `except*` (`ast.TryStar`), `with`, and other constructs outside this schema
  still use `Stmt("raw", raw=...)` as the last-resort fallback.

### Python-only imports

`from __future__ import annotations` (and any other `from __future__ import ...`)
is a Python interpreter directive, not a runnable import.  The Python frontend
does **not** emit an `Import` node for it (and no `Stmt`, since imports are
hoisted).  Backends should keep their existing stdlib-import filtering as a
safety net, but no `__future__` import reaches the IR at all.

## Functions, methods, and entry points

`Param(name, vtype, default, expr)`:
- `default: Optional[Expr]` is the default value expression, `None` when absent.
  Example: `def __init__(self, title: str, priority: int = 1)` → param `priority` has
  `default=Expr("literal", value=1)`. Backends emit their native default-argument syntax
  and recursively emit the default expression.
- `expr: Optional[Expr] = None` holds the initializer of a **module constant** (see
  "Module constants" below). It is `None` for ordinary parameters and type fields.
  The field was added at the end of the dataclass, so `Param(name, vtype, default)`
  construction remains valid.

`Function` has the existing fields plus:
- `receiver: str = ""` — implicit receiver name (`"self"` or `"cls"`) for methods. The
  receiver is **still present as the first entry of `params`** so Python output stays
  valid; backends for Rust/C#/C++/TypeScript should skip emitting a parameter whose name
  equals `fn.receiver` and emit the function as a method/impl member instead.
- `is_constructor: bool = False` — `True` for Python `__init__`; emit a constructor in
  the target language (Rust `fn new(...) -> Self`, C#/C++/TS constructor, Python
  `__init__`).
- `is_stringify: bool = False` — `True` for Python `__str__`; emit the target language's
  string-conversion member (`Display`/`toString()`/`std::string operator`/`__str__`).
- `is_entry: bool = False` — `True` for the genuine `main()` function called from the
  module-level `if __name__ == "__main__":` guard. Emit it as the real program entry
  point (e.g. Rust `fn main()`, C# `Main`, C++ `main`, TS top-level call, Python `main()`).
- `is_top_level: bool = False` — unchanged: a synthetic container holding other
  module-level executable statements. Backends keep flattening its body at module level
  (do not define a wrapper function for it).
- `decorators: List[str] = []` — decorator spellings **without** the leading `@`, in
  source order (see "Decorators" below).

**`__main__` guard rule (normative):** when the Python frontend sees a module-level
`if __name__ == "__main__": main()` it does **not** emit a synthetic `__main__` function
containing the guard. It removes the guard and sets `is_entry=True` on the real
`Function` named by the call. Backends must never synthesize a guard function from IR.

## Module constants

`Module.constants: List[Param]` (default `[]`) records module-level bindings whose
right-hand side is a literal or a literal-only container (`List`/`Tuple`/`Set`/`Dict`
whose elements are themselves simple literals): e.g. `PI = 3.14159`,
`NAMES = ["a", "b"]`, `TABLE = {"a": 1}`. Each entry has:

```
Param(
    name = "<identifier>",
    vtype = VType | None,   # from an annotation such as `PI: float = 3.14159`
    expr  = Expr,           # the initializer, converted by the frontend
    default = None,         # constants never use the parameter default slot
)
```

- Both `x = <literal>` and `x: T = <literal>` qualify; the annotated form keeps its
  `vtype`. Computed values (calls, comprehensions, arithmetic on names, function
  calls such as `field(...)`, etc.) are **not** constants and stay ordinary statements.
- A name that is written more than once anywhere in the module (for example an
  accumulator updated in a loop, `n = 0` followed by `n = n + 1`) is a **variable**,
  not a constant: it stays an ordinary top-level statement. Backends may render
  constants as immutable items (`const`/`readonly`), so marking a mutated binding
  as a constant would make generated programs fail to compile.
- Repeated module-level writes to the same name contribute only the first binding.
- **Backward compatibility (normative for the current tree):** the Python frontend
  mirrors every constant into the synthetic `Function(is_top_level=True)` statement
  body (and the `module.body` alias) as `Stmt("var", name=..., ...)`, because backends
  that predate `Module.constants` read module-level code only from `functions`. This
  keeps existing generated programs running unchanged — e.g. `examples/tinylib.py`'s
  `PI = 3.14159` still executes identically in every target. A backend gaining native
  `Module.constants` support must avoid emitting a binding twice: skip a mirrored
  `var` whose `name` also appears in `Module.constants`.

## Decorators

`Function.decorators: List[str]` and `TypeDecl.decorators: List[str]` (both default
`[]`) hold decorator spellings without the leading `@`, exactly as written in source:
`"dataclass"`, `"dataclass(frozen=True)"`, `"runtime_checkable"`, `"staticmethod"`,
or any custom name. Argument text (e.g. `frozen=True`) is preserved verbatim.

- The legacy `Comment(text="@...", placement="before")` entries are still emitted,
  since current backends render decorators from comments. New readers should prefer
  the `decorators` lists.
- `@runtime_checkable` handling is unchanged: `class X(Protocol)` (with or without
  that decorator) is still a `TypeDecl(kind="protocol")` whose annotations become
  duck-typed `VType`s with `Member`s.

### Dataclass fields and `field(...)`

For a `TypeDecl` carrying a `dataclass` decorator, annotated assignments become
fields (`TypeDecl.fields: List[Param]`) with their defaults:

- `x: int = 3` → `Param(name="x", vtype=int, default=Expr("literal", value=3))`.
- `x: str = field(default="hi")` → the `field(...)` wrapper is removed; the field's
  `default` is just `Expr("literal", value="hi")`.
- `items: list = field(default_factory=list)` (also `dict`, `set`, `tuple`, ...) →

```
default = Expr(
    kind = "builtin",
    value = "default_factory",
    args  = [ Expr(kind="ident" | "builtin", value="list") ],
)
```

  The factory argument is an `ident` for a bare name or a `builtin` expression when
  the name is a known builtin constructor (`list`, `dict`, `set`, ...); it is never
  raw source text. `field()` without `default` or `default_factory` contributes no
  default (`default=None`). Non-dataclass classes keep the previous assignment
  handling, so existing IR is unaffected.

## Special-case: print / console output

Hello-world demonstration relies on output calls being recognized and mapped:

| Source | VibeIR expression |
| --- | --- |
| `print("Hello, World!")` (Python) | `call(ident("print"), [literal("Hello, World!")])` |
| `println!("Hello, World!")` (Rust) | `call(ident("print"), [literal("Hello, World!")])` |
| `Console.WriteLine("Hello, World!")` (C#) | same |
| `std::cout << "Hello, World!" << std::endl` (C++) | same |
| `console.log("Hello, World!")` (TypeScript) | same |

Frontends MUST normalize all of these to `print(...)` in VibeIR.

**`print` is the one builtin that is NOT a `builtin` node.** It is represented as
`call(ident("print"), args)` as shown above (with keyword args in `data["kwargs"]`).
Backends MUST keep handling that shape; they may additionally accept
`builtin(value="print", ...)` for robustness, but frontends must not emit it.

Backends MUST emit the target language's equivalent when they see `call(ident("print"), args)`:
- Python: `print(arg, ...)`
- Rust: `println!(...)` — for a single string literal use `println!("text")`; for other args use `println!("{}", arg)` per arg (or a single format string with `{}` placeholders)
- C#: `Console.WriteLine(arg, ...)`
- C++: `std::cout << arg << ... << std::endl;` (string literal prints as-is)
- TypeScript: `console.log(arg, ...)`

An `fstring` passed to `print` must be rendered as the target's interpolation/concatenation
form, not as a Python f-string literal.

## Literal rendering rules

- String literals: render with double quotes in every backend, escaping `\`, `"`, newline.
- `True`/`False` in Python source -> `literal(True)` / `literal(False)`; emitters use the
  target language's spelling (`true`/`false` except Python `True`/`False`).
- `None`/`null`/`()` -> `literal(None)`; emit `None` (Python), `None` (Rust Option),
  `null` (C#/C++/TypeScript).

## Style / readability rules

- Preserve original variable and function names (do NOT rename; only adjust casing for
  Rust/TS when clearly necessary — prefer keeping the name if it is valid).
- Preserve comments and their placement (before an item, inline, after).
- Keep structure (blocks, nesting, functions/types) intact.
- No optimization, no inlining, no minification. Readable output is the priority.
- Emit 4-space indentation (Python and all brace languages).
- Backends should produce code that compiles/runs for the supported subset.
- **Never emit raw Python syntax (`f"..."`, `lambda x:`, `x if c else y`,
  `[e for v in xs if c]`, `name=...`, `self.` where inappropriate) into a non-Python
  target.** Use the structured kinds above instead.

## File ownership (do not touch other files)

- `frontends/python_frontend.py` (Phase 1 agent)
- `frontends/typescript_frontend.py`
- `frontends/rust_frontend.py`, `frontends/csharp_frontend.py`
- `frontends/cpp_frontend.py`
- `backends/python_backend.py`, `backends/typescript_backend.py`
- `backends/rust_backend.py`, `backends/csharp_backend.py`
- `backends/cpp_backend.py`
- `cli.py`, `demo.py`, `tests/*`

`vibeir.py` and `SPEC.md` are shared contract files, maintained by the Phase 1 agent;
they were extended in Phase 1 with the structured node kinds documented above. Other
agents must not modify them; code against this contract.
No external dependencies. Standard library only. Do not install anything.
