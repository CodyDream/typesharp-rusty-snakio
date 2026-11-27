/// Module assembly for the Rust backend and its public ``emit`` entry point.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using decl;  // Python import, not a C# namespace
// using expr;  // Python import, not a C# namespace
// using stmt;  // Python import, not a C# namespace
// using expr.Context;  // Python import, not a C# namespace
// using expr._after;  // Python import, not a C# namespace
// using expr._before;  // Python import, not a C# namespace
// using expr._collect;  // Python import, not a C# namespace
// using expr._duck_plan;  // Python import, not a C# namespace
// using expr._duck_trait_impl_lines;  // Python import, not a C# namespace
// using expr._duck_trait_lines;  // Python import, not a C# namespace
// using expr._has_type;  // Python import, not a C# namespace
// using expr._infer_return_vtype;  // Python import, not a C# namespace
// using expr._inline_suffix;  // Python import, not a C# namespace
// using expr._promote_dynamic_params;  // Python import, not a C# namespace
// using expr._rust_name;  // Python import, not a C# namespace
namespace emit_26b6ac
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
        public dynamic function(dynamic fn, dynamic level, dynamic receiver = null, dynamic declaration_only = null, dynamic in_type = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _decl.function(this, fn, level, /* receiver */ receiver, /* declaration_only */ declaration_only, /* in_type */ in_type);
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
            // Refine dynamic parameters used only in structural tests before any
            // generic/trait plans are cached (``_duck_plan`` keys on function identity).
            foreach (var fn in ((module) ? (module.functions) : (new List<dynamic>()) || new List<dynamic>()))
            {
                _promote_dynamic_params(ctx, fn);
            }
            foreach (var td in ((module) ? (module.types) : (new List<dynamic>()) || new List<dynamic>()))
            {
                foreach (var method in ((td) ? (td.methods) : (new List<dynamic>()) || new List<dynamic>()))
                {
                    _promote_dynamic_params(ctx, method);
                }
            }
            // Resolve unannotated return types once, up front.  Call sites need the
            // inferred type to choose a `println!` format specifier, and generic trait
            // stubs need it to agree with their implementations.  Storing it back on
            // the function makes the whole module consistent regardless of emit order.
            // def resolve_return(fn) -> None:
            //     if fn.return_type is None and (not getattr(fn, 'is_entry', False)) and (not getattr(fn, 'is_constructor', False)):
            //         inferred = _infer_return_vtype(ctx, fn)
            //         if inferred is not None:
            //             fn.return_type = inferred
            foreach (var fn in ((module) ? (module.functions) : (new List<dynamic>()) || new List<dynamic>()))
            {
                resolve_return(fn);
            }
            foreach (var td in ((module) ? (module.types) : (new List<dynamic>()) || new List<dynamic>()))
            {
                foreach (var method in ((td) ? (td.methods) : (new List<dynamic>()) || new List<dynamic>()))
                {
                    resolve_return(method);
                }
            }
            body.AddRange(_before(comments, 0));
            List<string> imports = new List<string>();
            var seen = set();
            // def add_import(path: str, alias: str='') -> None:
            //     text = (path or '').strip()
            //     if text.startswith('use '):
            //         text = text[4:].strip()
            //     text = text.rstrip(';').strip()
            //     key = (text, alias)
            //     if not text or key in seen:
            //         return
            //     seen.add(key)
            //     if alias:
            //         imports.append('use %s as %s;' % (text, _rust_name(alias)))
            //     else:
            //         imports.append('use %s;' % text)
            // HashMap is the Rust spelling of the canonical `dict` type.  Annotated
            // types are not the only source: a plain ``{"a": 1}`` literal is a `new`
            // expression with no VType of its own.
            List<dynamic> exprs = new List<dynamic>();  // cross-module type(s): Expr
            _collect(module, vibeir.dynamic, exprs);  // cross-module type(s): Expr
            var literal_containers = exprs.Where(node => node.kind == "new").Select(node => ((node.value || "")).ToString().ToLower()).ToList();
            if (_has_type(module, "dict") || (literal_containers.Contains("dict")))
            {
                add_import("std::collections::HashMap");
            }
            if (_has_type(module, "set") || (literal_containers.Contains("set")))
            {
                add_import("std::collections::HashSet");
            }
            foreach (var imp in (module.imports || new List<dynamic>()))
            {
                if (_is_python_stdlib_import(imp.path))
                {
                    continue;
                }
                add_import(imp.path, imp.alias);
            }
            var import_start = body.Count;
            body.AddRange(imports);
            var inline = _inline_suffix(comments);
            if (inline)
            {
                if (import_start < body.Count)
                {
                    body[import_start] = (body[import_start] + inline);
                } else {
                    if (body)
                    {
                        body[-1] = (body[-1] + inline);
                    }
                }
            }
            if (body && (module.types || module.functions))
            {
                body.Add("");
            }
            var emitted_traits = set();
            // def emit_traits(fns, prefix: str='') -> None:
            //     for fn in fns:
            //         for name in _duck_plan(ctx, fn)['traits']:
            //             if name in emitted_traits:
            //                 continue
            //             emitted_traits.add(name)
            //             owner = prefix + str(getattr(fn, 'name', '') or 'function')
            //             lines = _duck_trait_lines(ctx, name, owner)
            //             if lines:
            //                 body.extend(lines)
            //                 body.extend(_duck_trait_impl_lines(ctx, name))
            //                 body.append('')
            foreach (var td in (module.types || new List<dynamic>()))
            {
                emit_traits((td.methods || new List<dynamic>()), /* prefix */ ((td.name).ToString() + "."));
                body.AddRange(ctx.type_decl(td, 0));
                body.Add("");
            }
            foreach (var fn in (module.functions || new List<dynamic>()))
            {
                emit_traits(new List<dynamic> { fn });
                body.AddRange(ctx.function(fn, 0));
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
            // Rust crate, so imports rooted in a Python stdlib module are dropped.  Other
            // paths are left alone: real third-party crates must still be emitted.
            var _PYTHON_STDLIB_MODULES = frozenset(new HashSet<string> { "abc", "argparse", "array", "ast", "asyncio", "base64", "bisect", "builtins", "calendar", "collections", "concurrent", "configparser", "contextlib", "copy", "csv", "dataclasses", "datetime", "decimal", "difflib", "enum", "fnmatch", "fractions", "functools", "glob", "hashlib", "heapq", "hmac", "html", "http", "importlib", "inspect", "io", "itertools", "json", "logging", "math", "multiprocessing", "operator", "os", "pathlib", "pickle", "platform", "pprint", "queue", "random", "re", "shlex", "shutil", "signal", "socket", "sqlite3", "statistics", "string", "subprocess", "sys", "tempfile", "threading", "time", "timeit", "traceback", "types", "typing", "typing_extensions", "unittest", "urllib", "uuid", "warnings", "weakref", "xml", "zipfile" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

