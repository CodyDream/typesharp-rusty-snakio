/// Module-level emitter for the C++ backend.
/// 
/// This is the only module that knows about :class:`vibeir.Module`; it collects
/// includes, renders file comments, and delegates each declaration to
/// :mod:`backends.cpp_impl.decl`.
using System;
using System.Linq;
using System.Collections.Generic;
// using EmitContext;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using _collect_objs;  // Python import, not a C# namespace
// using _collect_vtypes;  // Python import, not a C# namespace
// using _format_comment;  // Python import, not a C# namespace
// using _include_line;  // Python import, not a C# namespace
// using _map_type;  // Python import, not a C# namespace
// using decl._emit_function;  // Python import, not a C# namespace
// using decl._emit_type;  // Python import, not a C# namespace
// using decl._infer_member_types;  // Python import, not a C# namespace
// using expr._is_print;  // Python import, not a C# namespace
// using stmt._stmts_have_print;  // Python import, not a C# namespace
namespace emit_c9f771
{
    // Cross-module constructors are replaced by a permissive factory; the
    // original spelling is preserved in the trailing comment on each use.
    internal static class __Foreign
    {
        public static dynamic New(string name, params object[] args)
        {
            return null;
        }
    }


    public static partial class Program
    {
        // original module constant _VECTOR_PRINT_HELPER = new List<string> { "// Python-style rendering of std::vector values, e.g. [1, 2, 3].", "template <typename T>", "std::ostream& operator<<(std::ostream& os, const std::vector<T>& values) {", "    os << \"[\";", "    bool first = true;", "    for (const auto& value : values) {", "        if (!first) os << \", \";", "        first = false;", "        os << value;", "    }", "    os << \"]\";", "    return os;", "}" }
        public static readonly dynamic _VECTOR_PRINT_HELPER = null;
        // Python __all__ = new List<string> { "emit" } (export metadata, not a C# member)

        /// Read an IR attribute from a dataclass node or a mapping.
        // duck type: get()
        public static dynamic _field_value(dynamic obj, dynamic key, dynamic @default = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(obj, dict))
            {
                return obj[key];
            }
            return getattr(obj, key, @default);
        #endif
            throw new System.NotImplementedException("bulk build: _field_value");
        }

        /// Return True when *path* is rooted in a Python standard-library module.
        /// 
        /// Only plain import paths are considered.  Paths that already carry explicit
        /// C++ delimiters (``<...>`` or ``"..."``) are left for ``_include_line`` and
        /// are never treated as Python imports.
        public static bool _is_python_stdlib_import(string path)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (path || "").Trim();
            if (!text || ("<\"".Contains(text[0])))
            {
                return false;
            }
            var root = text.Split(".", 1)[0].Trim().ToLower();
            return (/* membership helper: _PY_STDLIB_ROOTS */ false);
        #endif
            throw new System.NotImplementedException("bulk build: _is_python_stdlib_import");
        }

        /// Emit C++ source for a VibeIR module.
        public static string emit(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> includes = new List<string>();
            var seen_includes = set();
            // def add_include(path: str) -> None:
            //     line = _include_line(path)
            //     if line not in seen_includes:
            //         seen_includes.add(line)
            //         includes.append(line)
            foreach (var imp in (module.imports || new List<dynamic>()))
            {
                // Python stdlib imports (e.g. ``typing.Protocol``) are not C++ headers.
                if (_is_python_stdlib_import(imp.path))
                {
                    continue;
                }
                add_include(imp.path);
            }
            // Collect all types used anywhere in the module so the matching standard
            // headers can be provided.  This never duplicates an explicit import.
            List<dynamic> vtypes = new List<dynamic>();  // cross-module type(s): VType
            _collect_vtypes(module, vtypes);
            var canonical = vtypes.Select(vt => (vt.name || "").ToLower()).ToList();
            if (canonical.Contains("str"))
            {
                add_include("string");
            }
            if (canonical.Contains("list"))
            {
                add_include("vector");
            }
            if (canonical.Contains("dict"))
            {
                add_include("map");
            }
            // The structured expressions need a few more standard headers.  Inspect
            // every Expr (including nested Expr.data payloads) so they are injected
            // even when no VType annotation happens to mention them.
            List<dynamic> exprs = new List<dynamic>();  // cross-module type(s): Expr
            _collect_objs(module, vibeir.dynamic, exprs);  // cross-module type(s): Expr
            if (exprs.Select(e => ((e.kind == "fstring") || ((e.kind == "builtin") && (System.Linq.Enumerable.Contains<object>(new object[] { "str", "repr", "ascii", "format" }, e.value))))).Any(null))
            {
                add_include("string");
            }
            if (exprs.Select(e => (e.kind == "comprehension")).Any(null))
            {
                add_include("vector");
            }
            // A list/dict literal is a ``new`` expression, not a VType annotation and
            // not a comprehension.  Without this check a bare ``[1, 2, 3]`` (for-loop
            // iterable, empty local list, ...) emits std::vector<> with no <vector>,
            // which MSVC reports as C2039 / C3531 / C2143.
            if (exprs.Select(e => ((e.kind == "new") && (((e.value || "")).ToString().ToLower() == "list"))).Any(null))
            {
                add_include("vector");
            }
            if (exprs.Select(e => ((e.kind == "new") && (((e.value || "")).ToString().ToLower() == "dict"))).Any(null))
            {
                add_include("map");
            }
            if (exprs.Select(e => ((e.kind == "builtin") && (System.Linq.Enumerable.Contains<object>(new object[] { "sorted", "sort", "remove", "reverse", "count", "index", "find", "min", "max" }, e.value)))).Any(null) || exprs.Select(e => ((e.kind == "binary") && (System.Linq.Enumerable.Contains<object>(new object[] { "in", "not in" }, ((e.op || "")).ToString().Trim())))).Any(null))
            {
                add_include("algorithm");
            }
            if (exprs.Select(e => ((e.kind == "builtin") && (e.value == "sum"))).Any(null))
            {
                add_include("numeric");
            }
            if (exprs.Select(e => _is_print(e)).Any(null))
            {
                add_include("iostream");
            }
            // Phase 2 structural typing: concepts use std::convertible_to and dynamic
            // values use std::any.  Both are language/library features, not imports.
            var uses_concepts = (((module.types || new List<dynamic>()).Select(td => (td.kind == "protocol")).Any(null) || vtypes.Select(vt => (vt.kind == "duck")).Any(null)) || exprs.Select(e => (e.kind == "typecheck")).Any(null));
            if (uses_concepts)
            {
                add_include("concepts");
            }
            var uses_any = (vtypes.Select(vt => (vt.kind == "dynamic")).Any(null) || (module.types || new List<dynamic>()).Select(td => (getattr(_field_value(f, "vtype"), "kind", "nominal") == "duck")).Any(null));
            if (uses_any)
            {
                add_include("any");
            }
            // Every print() becomes std::cout, so <iostream> must be available.  Keep
            // the statement-level check as a defensive fallback for older frontends.
            var has_print = (module.functions || new List<dynamic>()).Select(fn => _stmts_have_print((fn.body || new List<dynamic>()))).Any(null);
            if (!has_print)
            {
                has_print = (module.types || new List<dynamic>()).Select(td => _stmts_have_print((getattr(m, "body", null) || new List<dynamic>()))).Any(null);
            }
            if (has_print)
            {
                add_include("iostream");
            }
            // A module that builds vectors and prints needs the stream helper below.
            var uses_vector = (seen_includes.Contains("#include <vector>"));
            var needs_vector_print = (uses_vector && has_print);
            // Classes with a Python __str__ get a generated to_string() member; record
            // them so print()/f-strings never try to stream a bare class object.
            var stringify_classes = (module.types || new List<dynamic>()).Where(td => (td.methods || new List<dynamic>()).Select(m => getattr(m, "is_stringify", false)).Any(null)).Select(td => td.name).ToList();
            // Module-wide name tables used for positional keyword-argument mapping.
            Dictionary<string, List<dynamic>> functions = new Dictionary<string, List<dynamic>>();
            Dictionary<string, string> method_returns = new Dictionary<string, string>();
            Dictionary<string, string> function_returns = new Dictionary<string, string>();
            // def remember_return(target: Dict[str, str], name: str, vtype: Optional[vibeir.VType]) -> None:
            //     """Record an explicit return type, once per name (canonical spelling)."""
            //     if name in target or vtype is None:
            //         return
            //     mapped = _map_type(vtype, default='')
            //     if mapped and mapped != 'auto':
            //         target[name] = mapped
            foreach (var fn in (module.functions || new List<dynamic>()))
            {
                functions.setdefault(fn.name, fn.@params);
                remember_return(function_returns, fn.name, getattr(fn, "return_type", null));
            }
            foreach (var td in (module.types || new List<dynamic>()))
            {
                foreach (var method in (td.methods || new List<dynamic>()))
                {
                    var name = ((_field_value(method, "name", "") || "")).ToString();
                    if (name.Length == 0)
                    {
                        continue;
                    }
                    var @params = (_field_value(method, "params", null) || new List<dynamic>());
                    functions.setdefault(name, @params);
                    if (_field_value(method, "is_constructor", false))
                    {
                        functions.setdefault(td.name, @params);
                    }
                    remember_return(method_returns, name, _field_value(method, "return_type", null));
                }
            }
            // Inferred class member types make ``item.count`` typeable inside
            // comprehensions and loops over user-defined classes.
            var class_members = /* {td.name: _infer_member_types(td) for td in module.types or [] if td.kind != 'protocol'} */ null;
            var root_ctx = dynamic(/* functions */ functions, /* class_names */ (module.types || new List<dynamic>()).Select(td => td.name).ToList(), /* protocol_names */ (module.types || new List<dynamic>()).Where(td => td.kind == "protocol").Select(td => td.name).ToList(), /* stringify_classes */ stringify_classes, /* method_returns */ method_returns, /* function_returns */ function_returns, /* class_members */ class_members);  // cross-module type(s): EmitContext
            List<string> lines = new List<string>();
            // File-level comments first.
            foreach (var c in (module.comments || new List<dynamic>()))
            {
                lines.Add(_format_comment(c));
            }
            if (module.comments)
            {
                lines.Add("");
            }
            foreach (var inc in includes)
            {
                lines.Add(inc);
            }
            if (includes)
            {
                lines.Add("");
            }
            if (needs_vector_print)
            {
                lines.AddRange(Program._VECTOR_PRINT_HELPER);
                lines.Add("");
            }
            foreach (var td in (module.types || new List<dynamic>()))
            {
                lines.AddRange(_emit_type(td, /* ctx */ root_ctx));
                lines.Add("");
            }
            foreach (var fn in (module.functions || new List<dynamic>()))
            {
                lines.AddRange(_emit_function(fn, /* ctx */ root_ctx));
                lines.Add("");
            }
            while (lines && (lines[-1] == ""))
            {
                lines.RemoveAt();
            }
            return (string.Join("\n", lines) + "\n");
        #endif
            throw new System.NotImplementedException("bulk build: emit");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // Python-style stream insertion for std::vector.  Injected only when a module
            // actually uses a vector *and* prints something, so hello-world output stays
            // byte-for-byte unchanged.  ``std::cout << values`` then renders as
            // ``[1, 2, 3]`` instead of failing to compile (there is no standard operator<<
            // for std::vector).  The loop is a plain range-for so nested vectors and any
            // element type with a working operator<< are handled too.
            // Top-level names of Python standard-library modules that are never valid C++
            // include paths.  The Python frontend records ``from typing import Protocol``
            // as the import path ``typing.Protocol``; passing that straight to
            // ``_include_line`` would emit an invalid ``#include <typing.Protocol>``.
            // 
            // This list is deliberately limited to well-known, Python-only roots.  Names
            // that are also real C++ headers (``string``, ``random``, ``queue``, ``cmath``,
            // ``locale``, ...) are intentionally absent so genuine C++/third-party includes
            // keep flowing through unchanged.
            var _PY_STDLIB_ROOTS = frozenset(new HashSet<string> { "__future__", "abc", "argparse", "ast", "asyncio", "base64", "bisect", "builtins", "calendar", "collections", "contextlib", "copy", "csv", "dataclasses", "datetime", "decimal", "difflib", "email", "enum", "fnmatch", "fractions", "functools", "gc", "getopt", "getpass", "glob", "gzip", "hashlib", "heapq", "hmac", "html", "http", "importlib", "inspect", "io", "ipaddress", "itertools", "json", "logging", "math", "operator", "os", "pathlib", "pickle", "platform", "pprint", "re", "shutil", "signal", "socket", "sqlite3", "statistics", "subprocess", "sys", "tempfile", "textwrap", "threading", "time", "traceback", "typing", "typing_extensions", "unittest", "urllib", "uuid", "warnings", "weakref", "xml", "zipfile", "zlib" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

