"""Python source -> VibeIR frontend.

Uses only the standard library (``ast`` + ``tokenize``).  The parser is
deliberately source-faithful: comments, original names, annotations and
statement structure are kept.  Constructs outside the supported subset are
preserved as ``raw`` statements/expressions instead of being dropped.
"""
from __future__ import annotations

import ast
import io
import tokenize
from typing import Dict, List, Optional, Set, Tuple

import vibeir
from vibeir import Comment, Expr, Function, Import, Module, Param, Stmt, TypeDecl

__all__ = ["parse"]


_BIN_OPS = {
    ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/",
    ast.FloorDiv: "//", ast.Mod: "%", ast.Pow: "**",
    ast.BitOr: "|", ast.BitAnd: "&", ast.BitXor: "^",
    ast.LShift: "<<", ast.RShift: ">>", ast.MatMult: "@",
}

_UNARY_OPS = {ast.UAdd: "+", ast.USub: "-", ast.Not: "!", ast.Invert: "~"}

_COMPARE_OPS = {
    ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
    ast.Gt: ">", ast.GtE: ">=", ast.Is: "is", ast.IsNot: "is not",
    ast.In: "in", ast.NotIn: "not in",
}

_AUG_OPS = {
    ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/",
    ast.FloorDiv: "//", ast.Mod: "%", ast.Pow: "**",
    ast.BitOr: "|", ast.BitAnd: "&", ast.BitXor: "^",
    ast.LShift: "<<", ast.RShift: ">>",
}

_BOOL_OPS = {ast.And: "&&", ast.Or: "||"}

# Free-function builtins emitted as Expr("builtin", value=name, args=[...]).
# ``print`` is deliberately absent: it stays the canonical call(ident("print"))
# required by SPEC.md's print/console-output section.
_BUILTIN_FUNCS: Set[str] = {
    "len", "sum", "sorted", "str", "int", "float", "bool", "list", "dict",
    "set", "tuple", "abs", "min", "max", "range", "enumerate", "zip", "map",
    "filter", "reversed", "any", "all", "repr", "ascii", "ord", "chr",
    "round", "pow", "divmod", "isinstance", "type", "hash", "iter", "next",
    "open", "input", "super", "format", "bin", "hex", "oct", "bytes",
    "bytearray", "frozenset", "slice", "callable", "hasattr", "getattr",
    "setattr", "delattr", "vars", "dir", "id", "complex",
}

# Method-style builtins emitted as Expr("builtin", value=name, target=receiver,
# args=[...]).  Only container/string operations with a clear cross-language
# mapping are listed; user-defined methods are left as ordinary ``call`` nodes.
_BUILTIN_METHODS: Set[str] = {
    "append", "extend", "insert", "remove", "pop", "clear", "sort", "reverse",
    "count", "index", "copy", "add", "discard", "update", "get", "items",
    "keys", "values", "strip", "lstrip", "rstrip", "lower", "upper",
    "capitalize", "title", "replace", "split", "join", "startswith",
    "endswith", "find", "rfind", "format", "write", "read", "close",
}


def parse(source: str) -> vibeir.Module:
    """Parse Python *source* into a VibeIR :class:`Module`."""
    return _PyParser(source).parse()


class _PyParser:
    def __init__(self, source: str) -> None:
        self.source = source
        self.lines = source.splitlines()
        self.standalone: Dict[int, Comment] = {}
        self.inline: Dict[int, List[Comment]] = {}
        # Protocol name -> required structural members, collected before any
        # function/annotation conversion so forward references resolve.
        self._protocols: Dict[str, List[vibeir.Member]] = {}
        # Every Import in the source lives here (module level only).  Import
        # statements are collected in a pre-pass so that they can be hoisted
        # out of functions, classes and other nested containers.
        self._imports: List[Import] = []
        self._scan_comments()

    # ------------------------------------------------------------------
    # comment harvesting
    # ------------------------------------------------------------------
    def _scan_comments(self) -> None:
        try:
            for tok in tokenize.generate_tokens(io.StringIO(self.source).readline):
                if tok.type != tokenize.COMMENT:
                    continue
                text = tok.string[1:].strip() if tok.string.startswith("#") else tok.string.strip()
                style = "doc" if text.startswith("!") else "line"
                line_text = self.lines[tok.start[0] - 1] if tok.start[0] <= len(self.lines) else ""
                placement = "inline" if line_text[: tok.start[1]].strip() else "before"
                cmt = vibeir.comment(text, style=style, placement=placement)
                if placement == "inline":
                    self.inline.setdefault(tok.start[0], []).append(cmt)
                else:
                    self.standalone[tok.start[0]] = cmt
        except (tokenize.TokenError, IndentationError, SyntaxError):
            # Defensive fallback: crude line scan so comments are never lost.
            for idx, line in enumerate(self.lines, 1):
                if idx in self.standalone or idx in self.inline:
                    continue
                pos = line.find("#")
                if pos < 0:
                    continue
                text = line[pos + 1:].strip()
                cmt = vibeir.comment(text, style="line",
                                     placement="inline" if line[:pos].strip() else "before")
                if cmt.placement == "inline":
                    self.inline.setdefault(idx, []).append(cmt)
                else:
                    self.standalone[idx] = cmt

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------
    def _unparse(self, node: Optional[ast.AST]) -> str:
        if node is None:
            return ""
        try:
            return ast.unparse(node)
        except Exception:
            try:
                return ast.get_source_segment(self.source, node) or ""
            except Exception:
                return ""

    # ------------------------------------------------------------------
    # imports (always hoisted to Module.imports)
    # ------------------------------------------------------------------
    @staticmethod
    def _import_nodes(node: ast.AST) -> List[Import]:
        """One Import per imported name, preserving aliases where possible.

        ``from __future__ import ...`` is a Python-only compiler directive, not
        a runtime import: it must never become an ``Import`` node (backends
        cannot resolve a ``__future__`` module in a target language).
        """
        if isinstance(node, ast.Import):
            return [Import(alias.name, alias.asname or "") for alias in node.names]
        if isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if module == "__future__":
                return []
            imports: List[Import] = []
            for alias in node.names:
                if alias.name == "*":
                    path = module or "*"
                else:
                    path = f"{module}.{alias.name}" if module else alias.name
                imports.append(Import(path, alias.asname or ""))
            return imports
        return []

    def _collect_imports(self, nodes: List[ast.stmt]) -> None:
        """Collect imports anywhere in *nodes*, in source order."""
        found: List[Tuple[int, int, ast.AST]] = []
        for node in nodes:
            for sub in ast.walk(node):
                if isinstance(sub, (ast.Import, ast.ImportFrom)):
                    found.append((getattr(sub, "lineno", 0),
                                  getattr(sub, "col_offset", 0), sub))
        found.sort(key=lambda entry: (entry[0], entry[1]))
        for _, _, sub in found:
            self._imports.extend(self._import_nodes(sub))

    # ------------------------------------------------------------------
    # protocols / structural typing
    # ------------------------------------------------------------------
    @staticmethod
    def _protocol_name(spelling: str) -> str:
        """Bare protocol name from an annotation spelling (no quotes/qualifier)."""
        name = (spelling or "").strip().strip("'\"")
        return name.rsplit(".", 1)[-1]

    def _protocol_for(self, spelling: str) -> Optional[List[vibeir.Member]]:
        name = self._protocol_name(spelling)
        return self._protocols.get(name)

    def _protocol_members(self, node: ast.ClassDef) -> List[vibeir.Member]:
        """Resolve a Protocol's methods/attributes into structural Members.

        Both annotated attributes (``speed: int``) and plain class-level
        assignments (``speed = 12``) are attribute members; methods keep their
        (receiver-less) signature so backends can render a structural check.
        """
        members: List[vibeir.Member] = []
        seen: Set[str] = set()

        def add_attribute(name: str, vtype: Optional[vibeir.VType]) -> None:
            if not name or name in seen:
                return
            seen.add(name)
            members.append(vibeir.Member(
                name=name, is_method=False, vtype=vtype,
            ))

        for stmt in node.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                positional = stmt.args.posonlyargs + stmt.args.args
                first = 0
                if positional and positional[0].arg in ("self", "cls"):
                    first = 1  # receiver is implicit in a structural signature
                params: List[Param] = []
                defaults = stmt.args.defaults
                offset = len(positional) - len(defaults)
                for idx in range(first, len(positional)):
                    arg = positional[idx]
                    default = defaults[idx - offset] if idx >= offset else None
                    params.append(Param(
                        name=arg.arg, vtype=self._vtype(arg.annotation),
                        default=self._convert_expr(default) if default is not None else None,
                    ))
                for idx, arg in enumerate(stmt.args.kwonlyargs):
                    default = (stmt.args.kw_defaults[idx]
                               if idx < len(stmt.args.kw_defaults) else None)
                    params.append(Param(
                        name=arg.arg, vtype=self._vtype(arg.annotation),
                        default=self._convert_expr(default) if default is not None else None,
                    ))
                if stmt.name in seen:
                    continue
                seen.add(stmt.name)
                members.append(vibeir.Member(
                    name=stmt.name, is_method=True, params=params,
                    return_type=self._vtype(stmt.returns),
                ))
            elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                add_attribute(stmt.target.id, self._vtype(stmt.annotation))
            elif isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        add_attribute(target.id, self._infer_vtype_from_expr(stmt.value))
        return members

    def _scan_protocols(self, nodes: List[ast.stmt]) -> None:
        """Find every ``class X(Protocol): ...`` in *nodes* (top level only)."""
        for node in nodes:
            if not isinstance(node, ast.ClassDef):
                continue
            bases = {self._unparse(base) for base in node.bases}
            if any(self._protocol_name(base) == "Protocol" for base in bases):
                self._protocols[node.name] = self._protocol_members(node)

    def _vtype(self, annotation: Optional[ast.AST]):
        if annotation is None:
            return None
        spelling = self._unparse(annotation)
        vtype = vibeir.parse_type(spelling)
        if vtype is not None:
            protocol_members = self._protocol_for(spelling)
            if protocol_members is not None:
                vtype.kind = "duck"
                vtype.original = spelling
                vtype.members = list(protocol_members)
        return vtype

    @staticmethod
    def _infer_vtype_from_expr(expr: Optional[ast.AST]) -> Optional[vibeir.VType]:
        """Best-effort type for an unannotated class-level assignment value.

        Returns ``None`` for anything that cannot be classified cheaply, so
        callers keep the old "no type information" behaviour for exotic values.
        """
        if isinstance(expr, ast.Constant):
            value = expr.value
            if value is None:
                return vibeir.parse_type("any")
            if isinstance(value, bool):
                return vibeir.parse_type("bool")
            if isinstance(value, int):
                return vibeir.parse_type("int")
            if isinstance(value, float):
                return vibeir.parse_type("float")
            if isinstance(value, str):
                return vibeir.parse_type("str")
            return None
        if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, (ast.UAdd, ast.USub)):
            return _PyParser._infer_vtype_from_expr(expr.operand)
        if isinstance(expr, (ast.List, ast.Tuple, ast.Set)):
            return vibeir.parse_type("list")
        if isinstance(expr, ast.Dict):
            return vibeir.parse_type("dict")
        if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name):
            spelling = expr.func.id
            if spelling in ("list", "tuple", "set", "dict", "str", "int",
                            "float", "bool"):
                return vibeir.parse_type(
                    "list" if spelling in ("tuple", "set") else spelling)
        return None

    @classmethod
    def _is_simple_literal(cls, node: Optional[ast.AST]) -> bool:
        """Whether *node* is a literal or a literal-only list/tuple/set/dict.

        Used solely to decide if a module-level assignment can be recorded as
        a ``Module.constants`` entry.  Comprehensions, calls and other computed
        values are deliberately excluded.
        """
        if isinstance(node, ast.Constant):
            return isinstance(node.value, (str, int, float, bool, type(None)))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            return (isinstance(node.operand, ast.Constant)
                    and isinstance(node.operand.value, (int, float)))
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            return all(cls._is_simple_literal(elt) for elt in node.elts)
        if isinstance(node, ast.Dict):
            return (all(cls._is_simple_literal(key) for key in node.keys if key is not None)
                    and all(cls._is_simple_literal(value) for value in node.values))
        return False

    @staticmethod
    def _constant_parts(node: ast.stmt):
        """Return (target, annotation, value) for a simple module assignment."""
        if isinstance(node, ast.Assign):
            if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                return node.targets[0], None, node.value
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.value is not None:
                return node.target, node.annotation, node.value
        return None, None, None

    def _decorator_names(self, node) -> List[str]:
        """Decorator spellings without the leading ``@`` (source-faithful)."""
        return [self._unparse(deco) for deco in getattr(node, "decorator_list", [])]

    @staticmethod
    def _is_dataclass(decorators: List[str]) -> bool:
        for spelling in decorators:
            head = spelling.split("(", 1)[0].strip().rsplit(".", 1)[-1]
            if head == "dataclass":
                return True
        return False

    def _dataclass_default(self, node: Optional[ast.AST]) -> Optional[Expr]:
        """Field initializer for a ``@dataclass`` annotated assignment.

        ``field(default=x)`` maps to the expression ``x``.  ``field(default_factory=x)``
        maps to ``Expr("builtin", value="default_factory", args=[<x>])`` where
        ``<x>`` is an ``ident``/``builtin`` expression naming the factory.
        """
        if node is None:
            return None
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "field"):
            return self._convert_expr(node)
        factory: Optional[Expr] = None
        default: Optional[Expr] = None
        for kw in node.keywords:
            if kw.arg == "default_factory":
                value = self._convert_expr(kw.value)
                if (value.kind == "ident" and isinstance(value.value, str)
                        and value.value in _BUILTIN_FUNCS):
                    value = vibeir.builtin(value.value)
                factory = vibeir.builtin("default_factory", args=[value])
            elif kw.arg == "default":
                default = self._convert_expr(kw.value)
        return factory if factory is not None else default

    def _infer_param_vtype(self, name: str, body_nodes: List[ast.stmt]) -> vibeir.VType:
        """Lightweight one-level duck inference for an unannotated parameter."""
        members: Dict[str, vibeir.Member] = {}
        methods: Set[str] = set()
        for stmt in body_nodes:
            for sub in ast.walk(stmt):
                if (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
                        and isinstance(sub.func.value, ast.Name)
                        and sub.func.value.id == name):
                    # A method call wins over a plain attribute read of the name,
                    # whatever order ``ast.walk`` happens to visit them in.
                    if sub.func.attr not in methods:
                        methods.add(sub.func.attr)
                        members[sub.func.attr] = vibeir.Member(
                            name=sub.func.attr, is_method=True,
                        )
                elif (isinstance(sub, ast.Attribute)
                      and isinstance(sub.value, ast.Name) and sub.value.id == name):
                    if sub.attr not in members:
                        members[sub.attr] = vibeir.Member(
                            name=sub.attr, is_method=False,
                            vtype=vibeir.dynamic_type(),
                        )
        if not members:
            return vibeir.dynamic_type()
        return vibeir.duck_type("any", list(members.values()))

    @staticmethod
    def _is_docstring(node: Optional[ast.stmt]) -> bool:
        return (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str))

    def _doc_comment(self, node: ast.stmt) -> Comment:
        text = node.value.value.strip()  # type: ignore[union-attr]
        return vibeir.comment(text, style="doc", placement="before")

    @staticmethod
    def _is_main_test(test: ast.AST) -> bool:
        """True for ``__name__ == "__main__"`` (either operand order)."""
        if not (isinstance(test, ast.Compare) and len(test.ops) == 1
                and isinstance(test.ops[0], ast.Eq)):
            return False
        left, right = test.left, test.comparators[0]
        def named(node: ast.AST) -> bool:
            return isinstance(node, ast.Name) and node.id == "__name__"
        def main_str(node: ast.AST) -> bool:
            return (isinstance(node, ast.Constant)
                    and isinstance(node.value, str) and node.value == "__main__")
        return (named(left) and main_str(right)) or (main_str(left) and named(right))

    def _take_main_guard(self, body: List[ast.stmt]) -> Set[str]:
        """Strip module-level ``__main__`` guards.

        A guard whose statements call a module-level function (e.g.
        ``main()``) is an entry-point marker: the callee names are returned so
        the caller can flag the matching ``Function`` with ``is_entry=True``,
        and the guard itself is dropped as before.

        Any other guard body holds real executable code (``print(...)``,
        assignments, ...).  Those statements are hoisted into the module body
        instead of being discarded.  The regular module handling then wraps
        them in a synthetic ``Function(is_top_level=True)`` so every backend
        emits them at module level (or inside a real entry point for compiled
        targets).  Their original line numbers are retained, so
        ``_convert_block`` still attaches comments that were inside the guard.
        """
        names: Set[str] = set()
        # Only genuine module-level functions can be entry points.  Builtins
        # such as ``print`` must never turn a guard into an entry marker.
        user_funcs: Set[str] = {
            node.name for node in body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }

        kept: List[ast.stmt] = []
        for node in body:
            if isinstance(node, ast.If) and self._is_main_test(node.test):
                guard_body = list(node.body) + list(node.orelse)
                callees: Set[str] = set()
                for stmt in guard_body:
                    if (isinstance(stmt, ast.Expr)
                            and isinstance(stmt.value, ast.Call)
                            and isinstance(stmt.value.func, ast.Name)):
                        callees.add(stmt.value.func.id)
                if callees & user_funcs:
                    # Entry-point guard: existing behaviour -- mark the callee
                    # function as the entry point and drop the guard entirely.
                    names.update(callees)
                    continue
                # No user function is called: this guard is just a block of
                # top-level executable code.  Hoist it rather than drop it.
                kept.extend(guard_body)
                continue
            kept.append(node)
        body[:] = kept
        return names

    # ------------------------------------------------------------------
    # module
    # ------------------------------------------------------------------
    def parse(self) -> vibeir.Module:
        mod = vibeir.Module(source_lang="python")
        try:
            tree = ast.parse(self.source)
        except (SyntaxError, ValueError, TypeError):
            self._fallback(mod)
            return mod

        body: List[ast.stmt] = list(tree.body)

        # Hoist every import (including nested ones) before any statement is
        # converted, so no Import can leak into a function/type/top-level body.
        self._collect_imports(body)

        # Resolve Protocol declarations before converting functions so that
        # annotations naming a protocol become duck types everywhere.
        self._scan_protocols(body)

        # ``if __name__ == "__main__": main()`` marks an entry point.  Remove
        # the guard instead of emitting a synthetic function for it, then flag
        # the genuine main() Function below with is_entry=True.
        entry_names = self._take_main_guard(body)

        # Module-level literal bindings are first-class constants.  A name that
        # is written more than once (e.g. an accumulator updated in a loop) is
        # a variable, not a constant: backends may render constants as
        # immutable items, so classifying it as one would break the program.
        write_counts: Dict[str, int] = {}
        for sub in ast.walk(tree):
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                write_counts[sub.id] = write_counts.get(sub.id, 0) + 1

        # Constants are also mirrored as top-level ``var`` statements below so
        # that backends which predate ``Module.constants`` still emit (and
        # execute) them.
        constants: List[Param] = []
        constant_names: Set[str] = set()
        for node in body:
            target, annotation, value = self._constant_parts(node)
            if target is None or value is None:
                continue
            if (target.id in constant_names
                    or write_counts.get(target.id, 0) != 1
                    or not self._is_simple_literal(value)):
                continue
            constant_names.add(target.id)
            constants.append(Param(
                name=target.id,
                vtype=self._vtype(annotation),
                expr=self._convert_expr(value),
            ))
        mod.constants = constants

        # Module docstring -> doc comment.
        if body and self._is_docstring(body[0]):
            doc = body.pop(0)
            mod.comments.append(self._doc_comment(doc))
            self.standalone.pop(getattr(doc, "lineno", -1), None)

        first_line = body[0].lineno if body else len(self.lines) + 1
        # Top-of-file comments belong to the module itself.
        for line in sorted(self.standalone):
            if line < first_line:
                mod.comments.append(self.standalone.pop(line))

        known: Set[str] = set()
        items = self._convert_block(body, first_line - 1, len(self.lines), known,
                                    allow_defs=True)

        functions: List[Function] = []
        types: List[TypeDecl] = []
        top_stmts: List[Stmt] = []
        for item in items:
            for sub in (item if isinstance(item, list) else [item]):
                if isinstance(sub, Function):
                    functions.append(sub)
                elif isinstance(sub, TypeDecl):
                    types.append(sub)
                else:
                    top_stmts.append(sub)

        # Imports were collected up front; they belong to the module only.
        mod.imports = list(self._imports)
        mod.functions = functions
        mod.types = types

        # Mark the real entry function named by the removed __main__ guard.
        if entry_names:
            for fn in functions:
                if fn.name in entry_names:
                    fn.is_entry = True

        # VibeIR's Module has no statement list: keep top-level executable code
        # in a synthetic function (and expose it through a ``body`` alias too).
        if top_stmts:
            taken = {f.name for f in functions}
            name = "main" if "main" not in taken else "__main__"
            while name in taken:
                name += "_"
            main = Function(name=name, body=top_stmts, is_top_level=True)
            mod.functions.append(main)
        setattr(mod, "body", list(top_stmts))
        return mod

    def _fallback(self, mod: vibeir.Module) -> None:
        """Last resort when the source is not valid Python at all."""
        top: List[Stmt] = []
        used: Set[int] = set()
        for idx, line in enumerate(self.lines, 1):
            stripped = line.strip()
            if not stripped:
                continue
            if idx in self.standalone:
                top.append(Stmt("comment", comments=[self.standalone.pop(idx)]))
                used.add(idx)
                continue
            if idx in self.inline:
                cmts = self.inline.pop(idx)
            else:
                cmts = []
            stmt = Stmt("raw", raw=stripped)
            stmt.comments.extend(cmts)
            top.append(stmt)
            used.add(idx)
        for idx in sorted(self.standalone):
            top.append(Stmt("comment", comments=[self.standalone[idx]]))
        for idx in sorted(self.inline):
            if idx not in used:
                top.append(Stmt("comment", comments=self.inline[idx]))
        if top:
            mod.functions.append(Function(name="main", body=top))
        setattr(mod, "body", top)

    # ------------------------------------------------------------------
    # statements
    # ------------------------------------------------------------------
    def _convert_block(self, nodes: List[ast.stmt], start_line: int, end_line: int,
                       known: Set[str], allow_defs: bool) -> List[object]:
        out: List[object] = []
        prev = start_line
        for node in nodes:
            line = getattr(node, "lineno", prev + 1)
            leading: List[Comment] = []
            for cmt_line in range(prev + 1, line):
                cmt = self.standalone.pop(cmt_line, None)
                if cmt is not None:
                    leading.append(cmt)

            item = self._convert_statement(node, known, allow_defs)
            inline = self.inline.pop(line, [])
            if item is None:
                # Hoisted import: keep its comments, but emit no IR statement.
                for cmt in leading:
                    out.append(Stmt("comment", comments=[cmt]))
                for cmt in inline:
                    out.append(Stmt("comment", comments=[cmt]))
            elif isinstance(item, list):
                for cmt in leading:
                    out.append(Stmt("comment", comments=[cmt]))
                out.extend(item)
            elif isinstance(item, (Function, TypeDecl)):
                item.comments = leading + inline + list(item.comments)
                out.append(item)
            else:
                for cmt in leading:
                    out.append(Stmt("comment", comments=[cmt]))
                if isinstance(item, Stmt):
                    item.comments.extend(inline)
                    out.append(item)
                else:
                    out.append(item)
                    for cmt in inline:
                        out.append(Stmt("comment", comments=[cmt]))
            prev = getattr(node, "end_lineno", None) or line

        for cmt_line in range(prev + 1, end_line + 1):
            cmt = self.standalone.pop(cmt_line, None)
            if cmt is not None:
                out.append(Stmt("comment", comments=[cmt]))
        for cmt_line in sorted(k for k in self.inline if k <= end_line):
            if cmt_line > prev:
                out.append(Stmt("comment", comments=self.inline.pop(cmt_line)))
        return out

    def _convert_statement(self, node: ast.stmt, known: Set[str],
                           allow_defs: bool) -> object:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if allow_defs:
                return self._convert_function(node)
            return Stmt("raw", raw=self._unparse(node))
        if isinstance(node, ast.ClassDef) and allow_defs:
            return self._convert_class(node)

        if isinstance(node, ast.AnnAssign):
            return self._convert_assign(node.target, node.annotation, node.value, known)
        if isinstance(node, ast.Assign):
            out: List[Stmt] = []
            for target in node.targets:
                out.append(self._convert_assign(target, None, node.value, known))
            if len(out) == 1:
                return out[0]
            return Stmt("block", body=out)
        if isinstance(node, ast.AugAssign):
            op = _AUG_OPS.get(type(node.op), self._unparse(node.op))
            target = self._convert_expr(node.target)
            value = self._convert_expr(node.value)
            return Stmt("assign", target=target, expr=vibeir.binary(target, op, value))
        if isinstance(node, ast.Return):
            return Stmt("return", expr=self._convert_expr(node.value) if node.value else None)
        if isinstance(node, ast.If):
            body = self._body(node.body, known, node.lineno, node.end_lineno or node.lineno)
            orelse = self._body(node.orelse, known, node.lineno, node.end_lineno or node.lineno)
            return Stmt("if", cond=self._convert_expr(node.test), body=body, orelse=orelse)
        if isinstance(node, ast.For) or isinstance(node, ast.AsyncFor):
            target = self._convert_expr(node.target)
            name = target.value if target.kind == "ident" else self._unparse(node.target)
            body = self._body(node.body, known, node.lineno, node.end_lineno or node.lineno)
            return Stmt("for", name=name, expr=self._convert_expr(node.iter), body=body)
        if isinstance(node, ast.While):
            body = self._body(node.body, known, node.lineno, node.end_lineno or node.lineno)
            return Stmt("while", cond=self._convert_expr(node.test), body=body)
        if isinstance(node, ast.Break):
            return Stmt("break")
        if isinstance(node, ast.Continue):
            return Stmt("continue")
        if isinstance(node, ast.Pass):
            return Stmt("block", body=[])
        if isinstance(node, ast.Expr):
            return Stmt("expr", expr=self._convert_expr(node.value))
        if isinstance(node, ast.Try):
            return self._convert_try(node, known)
        if isinstance(node, ast.Raise):
            expr = self._convert_expr(node.exc) if node.exc is not None else None
            if expr is not None and node.cause is not None:
                # ``raise E from cause``: keep the cause in the existing
                # language-neutral Expr.data payload (no new IR field).
                expr.data["cause"] = self._convert_expr(node.cause)
            return Stmt("raise", expr=expr)
        if isinstance(node, ast.Assert):
            return Stmt("assert", cond=self._convert_expr(node.test),
                        expr=(self._convert_expr(node.msg)
                              if node.msg is not None else None))
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            # Imports are hoisted to Module.imports by _collect_imports; they
            # must never appear inside a statement body.
            return None

        # Everything else (with/global/except*/etc.) is kept verbatim.
        return Stmt("raw", raw=self._unparse(node))

    def _body(self, nodes: List[ast.stmt], known: Set[str], start_line: int,
              end_line: int) -> List[Stmt]:
        items = self._convert_block(nodes, start_line, end_line, known, allow_defs=False)
        out: List[Stmt] = []
        for item in items:
            for sub in (item if isinstance(item, list) else [item]):
                if isinstance(sub, Stmt):
                    out.append(sub)
                elif isinstance(sub, Import):
                    out.append(Stmt("raw", raw=f"import {sub.path}"))
                else:
                    out.append(Stmt("raw", raw=self._unparse(sub)))  # type: ignore[arg-type]
        return out

    # ------------------------------------------------------------------
    # structured exception handling / assertions
    # ------------------------------------------------------------------
    @staticmethod
    def _last_stmt_line(nodes: List[ast.stmt], fallback: int) -> int:
        """Last source line occupied by *nodes* (or *fallback* when empty)."""
        if not nodes:
            return fallback
        return max(getattr(n, "end_lineno", None) or getattr(n, "lineno", fallback)
                   for n in nodes)

    @staticmethod
    def _add_clause_comments(body: List[Stmt],
                             comments: List[Comment]) -> List[Stmt]:
        """Attach comments from an ``except``/``else``/``finally`` header line."""
        if not comments:
            return body
        if body:
            body[0].comments.extend(comments)
            return body
        return [Stmt("comment", comments=[cmt]) for cmt in comments]

    def _clause_header_line(self, node: ast.Try, keyword: str,
                            body: List[ast.stmt]) -> int:
        """Source line of an ``else:`` / ``finally:`` clause header, or 0."""
        if not body:
            return 0
        first = getattr(body[0], "lineno", node.lineno)
        for lineno in range(first - 1, node.lineno, -1):
            if lineno < 1 or lineno > len(self.lines):
                continue
            text = self.lines[lineno - 1]
            indent = len(text) - len(text.lstrip())
            if (text.lstrip().startswith(keyword + ":")
                    and indent == node.col_offset):
                return lineno
        return 0

    def _convert_try(self, node: ast.Try, known: Set[str]) -> Stmt:
        """Convert ``try`` / ``except`` / ``else`` / ``finally`` to structured IR.

        Clause boundaries are derived from the last statement of each clause so
        that comments between clauses become leading comments of the following
        clause instead of being swallowed by the guarded body.
        """
        start = node.lineno                 # the ``try:`` line
        prev_end = start

        body = self._body(
            node.body, known, prev_end, self._last_stmt_line(node.body, prev_end))
        prev_end = self._last_stmt_line(node.body, prev_end)

        handlers: List[dict] = []
        for handler in node.handlers:
            handler_body = self._body(
                handler.body, known, prev_end,
                self._last_stmt_line(handler.body, prev_end))
            header_line = getattr(handler, "lineno", start)
            handler_body = self._add_clause_comments(
                handler_body, self.inline.pop(header_line, []))
            prev_end = self._last_stmt_line(handler.body, prev_end)
            handlers.append({
                "type": (self._convert_expr(handler.type)
                         if handler.type is not None else None),
                "name": handler.name,
                "body": handler_body,
            })

        orelse: List[Stmt] = []
        if node.orelse:
            orelse = self._body(
                node.orelse, known, prev_end,
                self._last_stmt_line(node.orelse, prev_end))
            prev_end = self._last_stmt_line(node.orelse, prev_end)
            header_line = self._clause_header_line(node, "else", node.orelse)
            if header_line:
                orelse = self._add_clause_comments(
                    orelse, self.inline.pop(header_line, []))

        finalbody: List[Stmt] = []
        if node.finalbody:
            finalbody = self._body(
                node.finalbody, known, prev_end,
                self._last_stmt_line(node.finalbody, prev_end))
            header_line = self._clause_header_line(node, "finally", node.finalbody)
            if header_line:
                finalbody = self._add_clause_comments(
                    finalbody, self.inline.pop(header_line, []))

        return Stmt("try", body=body, handlers=handlers,
                    orelse=orelse, finalbody=finalbody)

    def _convert_assign(self, target: ast.AST, annotation: Optional[ast.AST],
                        value: Optional[ast.AST], known: Set[str]) -> Stmt:
        expr = self._convert_expr(value) if value is not None else None
        vtype = self._vtype(annotation)
        if isinstance(target, ast.Name):
            name = target.id
            if name not in known:
                known.add(name)
                return Stmt("var", name=name, vtype=vtype, expr=expr)
            return Stmt("assign", target=vibeir.ident(name), expr=expr)
        return Stmt("assign", target=self._convert_expr(target), expr=expr)

    def _convert_function(self, node, in_class: bool = False) -> Function:
        params: List[Param] = []
        positional = node.args.posonlyargs + node.args.args
        # ast aligns defaults to the tail of the positional parameter list.
        first_default = len(positional) - len(node.args.defaults)
        for idx, arg in enumerate(positional):
            default = node.args.defaults[idx - first_default] if idx >= first_default else None
            params.append(Param(
                name=arg.arg,
                vtype=self._vtype(arg.annotation),
                default=self._convert_expr(default) if default is not None else None,
            ))
        if node.args.vararg:
            params.append(Param(name="*" + node.args.vararg.arg,
                                vtype=self._vtype(node.args.vararg.annotation)))
        for idx, arg in enumerate(node.args.kwonlyargs):
            default = node.args.kw_defaults[idx] if idx < len(node.args.kw_defaults) else None
            params.append(Param(
                name=arg.arg,
                vtype=self._vtype(arg.annotation),
                default=self._convert_expr(default) if default is not None else None,
            ))
        if node.args.kwarg:
            params.append(Param(name="**" + node.args.kwarg.arg,
                                vtype=self._vtype(node.args.kwarg.annotation)))

        decorators = self._decorator_names(node)
        comments: List[Comment] = []
        for spelling in decorators:
            # Keep the legacy comment spelling: backends render decorators
            # from comments, so removing it would change generated output.
            comments.append(vibeir.comment("@" + spelling, style="line",
                                           placement="before"))

        body_nodes: List[ast.stmt] = list(node.body)
        if body_nodes and self._is_docstring(body_nodes[0]):
            comments.append(self._doc_comment(body_nodes.pop(0)))

        known = {p.name.lstrip("*") for p in params}
        start = node.lineno
        body = self._body(body_nodes, known, start, node.end_lineno or start)
        # Methods keep their implicit first parameter in ``params`` (so Python
        # output stays valid); ``receiver`` tells other backends to skip it.
        receiver = ""
        if in_class and params and params[0].name in ("self", "cls"):
            receiver = params[0].name
        # Lightweight duck inference for unannotated, non-receiver parameters.
        # The receiver stays untouched (its member accesses describe the class,
        # not a separate structural value).
        for param in params:
            if (param.vtype is None and param.name != receiver
                    and not param.name.startswith("*")):
                param.vtype = self._infer_param_vtype(param.name, body_nodes)
        return Function(
            name=node.name,
            params=params,
            return_type=self._vtype(node.returns),
            body=body,
            comments=comments,
            visibility="",
            is_async=isinstance(node, ast.AsyncFunctionDef),
            receiver=receiver,
            is_constructor=node.name == "__init__",
            is_stringify=node.name == "__str__",
            decorators=decorators,
        )

    def _convert_class(self, node: ast.ClassDef) -> TypeDecl:
        decorators = self._decorator_names(node)
        is_dataclass = self._is_dataclass(decorators)
        comments: List[Comment] = []
        for spelling in decorators:
            # Backends currently render decorators from these comments.
            comments.append(vibeir.comment("@" + spelling, style="line",
                                           placement="before"))
        if node.bases or node.keywords:
            parts = [self._unparse(b) for b in node.bases]
            parts += [self._unparse(k) for k in node.keywords]
            comments.append(vibeir.comment("extends " + ", ".join(parts),
                                           style="line", placement="before"))

        body_nodes: List[ast.stmt] = list(node.body)
        if body_nodes and self._is_docstring(body_nodes[0]):
            comments.append(self._doc_comment(body_nodes.pop(0)))

        fields: List[Param] = []
        by_name: Dict[str, Param] = {}
        methods: List[Function] = []

        def add_field(name: str, vtype: Optional[vibeir.VType],
                      default: Optional[Expr]) -> None:
            """Add a class-level field, merging repeated writes to the same name."""
            existing = by_name.get(name)
            if existing is not None:
                if existing.vtype is None:
                    existing.vtype = vtype
                if existing.default is None:
                    existing.default = default
                return
            param = Param(name=name, vtype=vtype, default=default)
            by_name[name] = param
            fields.append(param)

        for stmt in body_nodes:
            if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                continue  # hoisted to Module.imports, never a class member
            if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                default = (self._dataclass_default(stmt.value) if is_dataclass
                           else self._convert_expr(stmt.value)
                           if stmt.value is not None else None)
                add_field(stmt.target.id, self._vtype(stmt.annotation), default)
            elif isinstance(stmt, ast.Assign):
                targets = [t for t in stmt.targets if isinstance(t, ast.Name)]
                if targets:
                    vtype = self._infer_vtype_from_expr(stmt.value)
                    for target in targets:
                        default = (self._dataclass_default(stmt.value) if is_dataclass
                                   else self._convert_expr(stmt.value)
                                   if stmt.value is not None else None)
                        add_field(target.id, vtype, default)
                else:
                    comments.append(vibeir.comment(self._unparse(stmt), style="line",
                                                   placement="after"))
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.append(self._convert_function(stmt, in_class=True))
            else:
                comments.append(vibeir.comment(self._unparse(stmt), style="line",
                                               placement="after"))

        kind = "protocol" if node.name in self._protocols else "class"
        decl = TypeDecl(name=node.name, kind=kind, fields=fields,
                        methods=methods, comments=comments,
                        decorators=decorators)

        # The structural contract is also exposed as Member nodes on the
        # declaration itself (protocols already resolved in _scan_protocols).
        # setattr keeps this working with IR models that predate a dedicated
        # ``TypeDecl.members`` field; such a dynamic attribute is ignored by
        # dataclasses.asdict, so serialization/back-compat are unaffected.
        if kind == "protocol":
            members = list(self._protocols.get(node.name) or [])
        else:
            members = [vibeir.Member(name=f.name, is_method=False, vtype=f.vtype)
                       for f in fields]
            for method in methods:
                params = list(method.params)
                if method.receiver and params and params[0].name == method.receiver:
                    params = params[1:]  # receiver is implicit in a Member
                members.append(vibeir.Member(
                    name=method.name, is_method=True, params=params,
                    return_type=method.return_type,
                ))
        setattr(decl, "members", members)
        return decl

    # ------------------------------------------------------------------
    # expressions
    # ------------------------------------------------------------------
    @staticmethod
    def _target_name(target: ast.AST) -> str:
        if isinstance(target, ast.Name):
            return target.id
        return ast.unparse(target) if hasattr(ast, "unparse") else ""

    def _format_spec_text(self, node: Optional[ast.AST]) -> str:
        """Literal format-spec text, or "" when the spec itself interpolates."""
        if (isinstance(node, ast.JoinedStr)
                and all(isinstance(v, ast.Constant) and isinstance(v.value, str)
                        for v in node.values)):
            return "".join(v.value for v in node.values)
        return ""  # never leak source/f-string syntax into data["format_specs"]

    def _formatted_value(self, node: ast.FormattedValue) -> Expr:
        """An f-string replacement field, including !r/!s/!a conversion."""
        value = self._convert_expr(node.value)
        conversion = {ord("r"): "repr", ord("s"): "str", ord("a"): "ascii"}.get(
            node.conversion)
        return vibeir.builtin(conversion, args=[value]) if conversion else value

    def _convert_fstring(self, node: ast.JoinedStr) -> Expr:
        parts: List[Tuple[str, object]] = []
        format_specs: Dict[int, str] = {}
        for idx, piece in enumerate(node.values):
            if isinstance(piece, ast.Constant) and isinstance(piece.value, str):
                parts.append(("text", piece.value))
            elif isinstance(piece, ast.FormattedValue):
                parts.append(("expr", self._formatted_value(piece)))
                if piece.format_spec is not None:
                    spec = self._format_spec_text(piece.format_spec)
                    if spec:
                        format_specs[idx] = spec
            else:
                parts.append(("expr", self._convert_expr(piece)))
        result = vibeir.fstring(parts)
        if format_specs:
            result.data["format_specs"] = format_specs
        return result

    def _convert_comprehension(self, node) -> Expr:
        generators = node.generators
        first = generators[0]
        clauses: List[Expr] = []
        for clause in first.ifs:
            test = self._convert_expr(clause)
            clauses.append(test if not clauses else vibeir.binary(clauses[-1], "&&", test))
        data: Dict[str, object] = {
            "elt": self._convert_expr(node.elt),
            "var": self._target_name(first.target),
            "iter": self._convert_expr(first.iter),
            "filter": clauses[-1] if clauses else None,
            "generator": isinstance(node, ast.GeneratorExp),
        }
        if isinstance(node, ast.SetComp):
            data["kind"] = "set"  # optional extension; default is a list comprehension
        if len(generators) > 1:
            data["generators"] = [
                {
                    "var": self._target_name(gen.target),
                    "iter": self._convert_expr(gen.iter),
                    "ifs": [self._convert_expr(test) for test in gen.ifs],
                }
                for gen in generators[1:]
            ]
        return Expr("comprehension", data=data)

    def _convert_lambda(self, node: ast.Lambda) -> Expr:
        args = node.args
        positional = args.posonlyargs + args.args
        names: List[str] = [a.arg for a in positional]
        if args.vararg:
            names.append("*" + args.vararg.arg)
        names.extend(a.arg for a in args.kwonlyargs)
        if args.kwarg:
            names.append("**" + args.kwarg.arg)
        result = vibeir.lambda_expr(names, self._convert_expr(node.body))
        defaults: Dict[str, Expr] = {}
        first_default = len(positional) - len(args.defaults)
        for idx, arg in enumerate(positional):
            if idx >= first_default:
                defaults[arg.arg] = self._convert_expr(args.defaults[idx - first_default])
        for idx, arg in enumerate(args.kwonlyargs):
            if idx < len(args.kw_defaults) and args.kw_defaults[idx] is not None:
                defaults[arg.arg] = self._convert_expr(args.kw_defaults[idx])
        if defaults:
            result.data["defaults"] = defaults
        return result

    def _call_parts(self, node: ast.Call) -> Tuple[List[Expr], Dict[str, Expr], List[Expr]]:
        args = [self._convert_expr(a) for a in node.args]
        kwargs: Dict[str, Expr] = {}
        stars: List[Expr] = []
        for kw in node.keywords:
            if kw.arg is None:
                stars.append(self._convert_expr(kw.value))
            else:
                kwargs[kw.arg] = self._convert_expr(kw.value)
        return args, kwargs, stars

    @staticmethod
    def _attach_call_data(expr: Expr, kwargs: Dict[str, Expr], stars: List[Expr]) -> Expr:
        if kwargs:
            expr.data["kwargs"] = kwargs
        if stars:
            expr.data["star_kwargs"] = stars
        return expr

    def _convert_expr(self, node: Optional[ast.AST]) -> Expr:
        if node is None:
            return vibeir.literal(None)

        if isinstance(node, ast.Constant):
            value = node.value
            if value is None or isinstance(value, (str, int, float, bool)):
                return vibeir.literal(value)
            return Expr("raw", raw=self._unparse(node))

        if isinstance(node, ast.Name):
            return vibeir.ident(node.id)

        if isinstance(node, ast.BinOp):
            op = _BIN_OPS.get(type(node.op))
            if op:
                return vibeir.binary(self._convert_expr(node.left), op,
                                     self._convert_expr(node.right))
            return Expr("raw", raw=self._unparse(node))

        if isinstance(node, ast.UnaryOp):
            op = _UNARY_OPS.get(type(node.op))
            if op:
                return Expr("unary", op=op, right=self._convert_expr(node.operand))
            return Expr("raw", raw=self._unparse(node))

        if isinstance(node, ast.BoolOp):
            op = _BOOL_OPS.get(type(node.op), "&&")
            result = self._convert_expr(node.values[0])
            for value in node.values[1:]:
                result = vibeir.binary(result, op, self._convert_expr(value))
            return result

        if isinstance(node, ast.Compare):
            result = self._convert_expr(node.left)
            for op, comparator in zip(node.ops, node.comparators):
                spelling = _COMPARE_OPS.get(type(op), self._unparse(op))
                result = vibeir.binary(result, spelling, self._convert_expr(comparator))
            return result

        if isinstance(node, ast.Call):
            # Structural tests become first-class typecheck expressions.  Any
            # other hasattr/isinstance spelling stays a normal call/builtin.
            if (isinstance(node.func, ast.Name) and not node.keywords
                    and len(node.args) == 2):
                if (node.func.id == "hasattr"
                        and isinstance(node.args[1], ast.Constant)
                        and isinstance(node.args[1].value, str)):
                    return vibeir.typecheck(
                        "hasattr", self._convert_expr(node.args[0]),
                        name=node.args[1].value,
                    )
                if node.func.id == "isinstance":
                    proto_spelling = self._unparse(node.args[1])
                    if self._protocol_for(proto_spelling) is not None:
                        return vibeir.typecheck(
                            "isinstance", self._convert_expr(node.args[0]),
                            type=self._protocol_name(proto_spelling),
                        )
            args, kwargs, stars = self._call_parts(node)
            # print(...) is already canonical; builtins.print / sys.stdout.write
            # spellings are normalized to the canonical print target.
            is_print = ((isinstance(node.func, ast.Name) and node.func.id == "print")
                        or (isinstance(node.func, ast.Attribute)
                            and node.func.attr == "print"))
            if is_print:
                return self._attach_call_data(
                    vibeir.call(vibeir.ident("print"), args), kwargs, stars)
            extra: Dict[str, object] = {"star_kwargs": stars} if stars else {}
            if isinstance(node.func, ast.Name) and node.func.id in _BUILTIN_FUNCS:
                return vibeir.builtin(node.func.id, args=args, target=None,
                                      kwargs=kwargs, **extra)
            if (isinstance(node.func, ast.Attribute)
                    and node.func.attr in _BUILTIN_METHODS):
                return vibeir.builtin(
                    node.func.attr, args=args,
                    target=self._convert_expr(node.func.value),
                    kwargs=kwargs, **extra)
            return self._attach_call_data(
                vibeir.call(self._convert_expr(node.func), args), kwargs, stars)

        if isinstance(node, ast.Attribute):
            return Expr("field", value=node.attr, target=self._convert_expr(node.value))

        if isinstance(node, ast.Subscript):
            return Expr("index", target=self._convert_expr(node.value),
                        args=[self._convert_expr(node.slice)])

        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            kind = {ast.List: "list", ast.Tuple: "tuple", ast.Set: "set"}[type(node)]
            return Expr("new", value=kind,
                        args=[self._convert_expr(e) for e in node.elts])

        if isinstance(node, ast.Dict):
            args: List[Expr] = []
            for key, value in zip(node.keys, node.values):
                key_expr = self._convert_expr(key) if key else vibeir.literal(None)
                args.append(vibeir.binary(key_expr, ":", self._convert_expr(value)))
            return Expr("new", value="dict", args=args)

        if isinstance(node, ast.IfExp):
            return vibeir.conditional(
                self._convert_expr(node.test),
                self._convert_expr(node.body),
                self._convert_expr(node.orelse),
            )
        if isinstance(node, ast.JoinedStr):
            return self._convert_fstring(node)
        if isinstance(node, ast.FormattedValue):
            return self._formatted_value(node)
        if isinstance(node, (ast.ListComp, ast.GeneratorExp, ast.SetComp)):
            return self._convert_comprehension(node)
        if isinstance(node, ast.Lambda):
            return self._convert_lambda(node)

        # Remaining exotic constructs (walrus, slices, dict comprehensions,
        # yield/await, ...) stay raw as a last-resort fallback.
        return Expr("raw", raw=self._unparse(node))
