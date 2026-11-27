/// Module assembly for the C# backend and its public ``emit`` entry point.
using System;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using decl;  // Python import, not a C# namespace
// using expr;  // Python import, not a C# namespace
// using stmt;  // Python import, not a C# namespace
// using expr.Context;  // Python import, not a C# namespace
// using expr._after;  // Python import, not a C# namespace
// using expr._before;  // Python import, not a C# namespace
// using expr._has_builtin;  // Python import, not a C# namespace
// using expr._has_kind;  // Python import, not a C# namespace
// using expr._has_list_print;  // Python import, not a C# namespace
// using expr._has_op;  // Python import, not a C# namespace
// using expr._has_print;  // Python import, not a C# namespace
// using expr._has_raw_text;  // Python import, not a C# namespace
// using expr._has_type;  // Python import, not a C# namespace
// using expr._has_vtype_kind;  // Python import, not a C# namespace
// using expr._inline_suffix;  // Python import, not a C# namespace
// using expr._PY_PRINT_HELPER;  // Python import, not a C# namespace
namespace emit_df1e87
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


    // extends Context
    /// Thin glue that exposes the node-family emitters to one another.
    public class _Context
    {
        public dynamic expr(dynamic node)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _expr.expr(this, node);
        #endif
            throw new System.NotImplementedException("bulk build: expr");
        }
        public dynamic stmt(dynamic node, dynamic level)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _stmt.stmt_dispatch(this, node, level);
        #endif
            throw new System.NotImplementedException("bulk build: stmt");
        }
        public dynamic block(dynamic stmts, dynamic level)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _stmt.block(this, stmts, level);
        #endif
            throw new System.NotImplementedException("bulk build: block");
        }
        public dynamic function(dynamic fn, dynamic level, dynamic force_static = null, dynamic declaration_only = null, dynamic in_type = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _decl.function(this, fn, level, /* force_static */ force_static, /* declaration_only */ declaration_only, /* in_type */ in_type);
        #endif
            throw new System.NotImplementedException("bulk build: function");
        }
        public dynamic type_decl(dynamic td, dynamic level)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _decl.type_decl(this, td, level);
        #endif
            throw new System.NotImplementedException("bulk build: type_decl");
        }
    }

    public static partial class Program
    {
        /// True only for imports rooted in a known Python stdlib module.
        public static bool _is_python_stdlib_import(string path)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = ((getattr(path, "path", path) || "")).ToString().Trim();
            if (text.Length == 0)
            {
                return false;
            }
            text = re.sub("^(pub\\s+)?(use|using|import|require|#include)\\s+", "", text, /* flags */ re.IGNORECASE);
            var match = re.match("^from\\s+(\\S+)\\s+import\\s+(.+)$", text, re.IGNORECASE);
            if (match)
            {
                text = match.group(1);
            }
            text = text.Trim().Trim(";").Trim().Trim("\"'").Trim("<>").Trim();
            if (text.Length == 0)
            {
                return false;
            }
            var root = re.Split("[./:]", text, /* maxsplit */ 1)[0].Trim().ToLower();
            return (/* membership helper: _PYTHON_STDLIB_MODULES */ false);
        #endif
            throw new System.NotImplementedException("bulk build: _is_python_stdlib_import");
        }

        public static string emit(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ctx = new _Context(module);
            var comments = (module.comments || new List<dynamic>());
            List<string> body = new List<string>();
            body.AddRange(_before(comments, 0));
            List<string> usings = new List<string>();
            var seen = set();
            // def add_using(path: str, alias: str='') -> None:
            //     text = (path or '').strip()
            //     if text.startswith('using '):
            //         text = text[6:].strip()
            //     text = text.rstrip(';').strip()
            //     key = (text, alias)
            //     if not text or key in seen:
            //         return
            //     seen.add(key)
            //     if alias:
            //         usings.append('using %s = %s;' % (_expr._cs_name(alias), text))
            //     else:
            //         usings.append('using %s;' % text)
            // Reflection-based structural tests, dynamic values and Console/Math all
            // live in System (GetType().GetMethod(...) needs Type/MethodInfo names).
            var needs_reflection = _has_kind(module, "typecheck");
            var needs_system = (((((((_has_print(module) || _has_op(module, "**")) || _has_raw_text(module, "Console.")) || _has_raw_text(module, "Math.Pow")) || _has_builtin(module, new HashSet<string> { "abs", "round", "pow", "min", "max" })) || needs_reflection) || _has_vtype_kind(module, "duck")) || _has_vtype_kind(module, "dynamic"));
            if (needs_system)
            {
                add_using("System");
            }
            // LINQ powers Where/Select/OrderBy/Sum/ToList (and the Any used for `not x`).
            if ((needs_reflection || _has_kind(module, "comprehension")) || _has_builtin(module, new HashSet<string> { "sorted", "sum", "min", "max", "range", "reversed", "map", "filter", "any", "all" }))
            {
                add_using("System.Linq");
            }
            // List<T> and Dictionary<K, V> live in System.Collections.Generic.
            if ((_has_type(module, "list") || _has_type(module, "dict")) || _has_type(module, "set"))
            {
                add_using("System.Collections.Generic");
            }
            foreach (var imp in (module.imports || new List<dynamic>()))
            {
                if (_is_python_stdlib_import(imp.path))
                {
                    continue;
                }
                add_using(imp.path, imp.alias);
            }
            var using_start = body.Count;
            body.AddRange(usings);
            var inline = _inline_suffix(comments);
            if (inline)
            {
                if (using_start < body.Count)
                {
                    body[using_start] = (body[using_start] + inline);
                } else {
                    if (body)
                    {
                        body[-1] = (body[-1] + inline);
                    }
                }
            }
            var has_decls = (Convert.ToBoolean(module.types) || Convert.ToBoolean(module.functions));
            if (body && has_decls)
            {
                body.Add("");
            }
            // Collections passed to print() are rendered Python-style by a tiny helper;
            // it is emitted only when needed so hello-world output stays byte-identical.
            if (_has_list_print(module))
            {
                body.AddRange(_PY_PRINT_HELPER.splitlines());
                body.Add("");
            }
            foreach (var td in (module.types || new List<dynamic>()))
            {
                body.AddRange(ctx.type_decl(td, 0));
                body.Add("");
            }
            if (module.functions)
            {
                // C# has no top-level functions: this is the one structural addition.
                body.AddRange(new List<string> { "public class Program", "{" });
                foreach (var index_fn in enumerate(module.functions))
                {
                    if (index)
                    {
                        body.Add("");
                    }
                    body.AddRange(ctx.function(fn, 1, force_static: true));
                }
                body.Add("}");
                body.Add("");
            }
            body.AddRange(_after(comments, 0));
            while (body && (body[-1] == ""))
            {
                body.RemoveAt();
            }
            if (!body)
            {
                return "";
            }
            return (string.Join("\n", body) + "\n");
        #endif
            throw new System.NotImplementedException("bulk build: emit");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // The Python frontend flattens ``from X import Y`` into the dotted path
            // ``X.Y``.  Neither that nor a plain ``import typing`` denotes a resolvable
            // C# namespace, so imports rooted in a Python stdlib module are dropped.
            // Other paths are left alone: real third-party namespaces must still be
            // emitted.
            var _PYTHON_STDLIB_MODULES = frozenset(new HashSet<string> { "abc", "argparse", "array", "ast", "asyncio", "base64", "bisect", "builtins", "calendar", "collections", "concurrent", "configparser", "contextlib", "copy", "csv", "dataclasses", "datetime", "decimal", "difflib", "enum", "fnmatch", "fractions", "functools", "glob", "hashlib", "heapq", "hmac", "html", "http", "importlib", "inspect", "io", "itertools", "json", "logging", "math", "multiprocessing", "operator", "os", "pathlib", "pickle", "platform", "pprint", "queue", "random", "re", "shlex", "shutil", "signal", "socket", "sqlite3", "statistics", "string", "subprocess", "sys", "tempfile", "threading", "time", "timeit", "traceback", "types", "typing", "typing_extensions", "unittest", "urllib", "uuid", "warnings", "weakref", "xml", "zipfile" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

