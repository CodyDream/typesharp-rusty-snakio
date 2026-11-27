/// Python source -> VibeIR frontend.
/// 
/// Uses only the standard library (``ast`` + ``tokenize``).  The parser is
/// deliberately source-faithful: comments, original names, annotations and
/// statement structure are kept.  Constructs outside the supported subset are
/// preserved as ``raw`` statements/expressions instead of being dropped.
using System;
using System.Linq;
using System.Collections.Generic;
// using tokenize;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using vibeir.Comment;  // Python import, not a C# namespace
// using vibeir.Expr;  // Python import, not a C# namespace
// using vibeir.Function;  // Python import, not a C# namespace
// using vibeir.Import;  // Python import, not a C# namespace
// using vibeir.Module;  // Python import, not a C# namespace
// using vibeir.Param;  // Python import, not a C# namespace
// using vibeir.Stmt;  // Python import, not a C# namespace
// using vibeir.TypeDecl;  // Python import, not a C# namespace
namespace python_frontend_9ae946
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


    public class _PyParser
    {
        public string source;
        public dynamic lines;
        public Dictionary<dynamic, dynamic> standalone;
        public Dictionary<dynamic, dynamic> inline;
        public Dictionary<dynamic, dynamic> _protocols;
        public List<dynamic> _imports;

        public _PyParser(string source)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.source = source;
            this.lines = source.splitlines();
            this.standalone = new Dictionary<dynamic, dynamic>();
            this.inline = new Dictionary<dynamic, dynamic>();
            // Protocol name -> required structural members, collected before any
            // function/annotation conversion so forward references resolve.
            this._protocols = new Dictionary<dynamic, dynamic>();
            // Every Import in the source lives here (module level only).  Import
            // statements are collected in a pre-pass so that they can be hoisted
            // out of functions, classes and other nested containers.
            this._imports = new List<dynamic>();
            this._scan_comments();
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public void _scan_comments()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try
            {
                foreach (var tok in tokenize.generate_tokens(io.StringIO(this.source).readline))
                {
                    if (tok.type != tokenize.COMMENT)
                    {
                        continue;
                    }
                    var text = (tok.@string.StartsWith("#")) ? (tok.@string[/* 1: */ null].Trim()) : (tok.@string.Trim());
                    var style = (text.StartsWith("!")) ? ("doc") : ("line");
                    var line_text = ((tok.start[0] <= this.lines.Count)) ? (this.lines[(tok.start[0] - 1)]) : ("");
                    var placement = (line_text[/* :tok.start[1] */ null].Trim()) ? ("inline") : ("before");
                    var cmt = vibeir.comment(text, /* style */ style, /* placement */ placement);
                    if (placement == "inline")
                    {
                        this.inline.setdefault(tok.start[0], new List<dynamic>()).Add(cmt);
                    } else {
                        this.standalone[tok.start[0]] = cmt;
                    }
                }
            }
            catch (Exception e) when (e is (tokenize.TokenError, IndentationError, SyntaxError))
            {
                // Defensive fallback: crude line scan so comments are never lost.
                foreach (var idx_line in enumerate(this.lines, 1))
                {
                    if ((this.standalone.ContainsKey(idx)) || (this.inline.ContainsKey(idx)))
                    {
                        continue;
                    }
                    var pos = line.IndexOf("#");
                    if (pos < 0)
                    {
                        continue;
                    }
                    text = line[/* pos + 1: */ null].Trim();
                    cmt = vibeir.comment(text, /* style */ "line", /* placement */ (line[/* :pos */ null].Trim()) ? ("inline") : ("before"));
                    if (cmt.placement == "inline")
                    {
                        this.inline.setdefault(idx, new List<dynamic>()).Add(cmt);
                    } else {
                        this.standalone[idx] = cmt;
                    }
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _scan_comments");
        }

        public string _unparse(dynamic node)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return "";
            }
            try
            {
                return ast.unparse(node);
            }
            catch (Exception e) when (e is Exception)
            {
                try
                {
                    return (ast.get_source_segment(this.source, node) || "");
                }
                catch (Exception e) when (e is Exception)
                {
                    return "";
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _unparse");
        }

        // @staticmethod
        /// One Import per imported name, preserving aliases where possible.
        public static List<dynamic> _import_nodes(dynamic node)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(node, ast.dynamic))  // cross-module type(s): Import
            {
                return node.names.Select(alias => dynamic(alias.name, (alias.asname || ""))).ToList();  // cross-module type(s): Import
            }
            if (isinstance(node, ast.ImportFrom))
            {
                var module = (node.module || "");
                List<dynamic> imports = new List<dynamic>();  // cross-module type(s): Import
                foreach (var alias in node.names)
                {
                    if (alias.name == "*")
                    {
                        var path = (module || "*");
                    } else {
                        path = (module) ? ($"{module}.{alias.name}") : (alias.name);
                    }
                    imports.Add(dynamic(path, (alias.asname || "")));  // cross-module type(s): Import
                }
                return imports;
            }
            return new List<dynamic>();
        #endif
            throw new System.NotImplementedException("bulk build: _import_nodes");
        }

        /// Collect imports anywhere in *nodes*, in source order.
        public void _collect_imports(List<dynamic> nodes)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<ValueTuple<int, int, dynamic>> found = new List<ValueTuple<int, int, dynamic>>();
            foreach (var node in nodes)
            {
                foreach (var sub in ast.walk(node))
                {
                    if (isinstance(sub, (ast.dynamic, ast.ImportFrom)))  // cross-module type(s): Import
                    {
                        found.Add((getattr(sub, "lineno", 0), getattr(sub, "col_offset", 0), sub));
                    }
                }
            }
            found.Sort(/* key */ entry => (entry[0], entry[1]));
            foreach (var sub in found)
            {
                this._imports.AddRange(this._import_nodes(sub));
            }
        #endif
            throw new System.NotImplementedException("bulk build: _collect_imports");
        }

        // @staticmethod
        /// Bare protocol name from an annotation spelling (no quotes/qualifier).
        public static string _protocol_name(string spelling)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = (spelling || "").Trim().Trim("'\"");
            return name.rsplit(".", 1)[-1];
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_name");
        }

        public List<dynamic> _protocol_for(string spelling)  // cross-module type(s): Member
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = this._protocol_name(spelling);
            return this._protocols[name];
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_for");
        }

        /// Resolve a Protocol's methods/attributes into structural Members.
        /// 
        /// Both annotated attributes (``speed: int``) and plain class-level
        /// assignments (``speed = 12``) are attribute members; methods keep their
        /// (receiver-less) signature so backends can render a structural check.
        public List<dynamic> _protocol_members(dynamic node)  // cross-module type(s): Member
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> members = new List<dynamic>();  // cross-module type(s): Member
            HashSet<string> seen = set();
            // def add_attribute(name: str, vtype: Optional[vibeir.VType]) -> None:
            //     if not name or name in seen:
            //         return
            //     seen.add(name)
            //     members.append(vibeir.Member(name=name, is_method=False, vtype=vtype))
            foreach (var stmt in node.body)
            {
                if (isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)))
                {
                    var positional = (stmt.args.posonlyargs + stmt.args.args);
                    var first = 0;
                    if (positional && (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, positional[0].arg)))
                    {
                        first = 1;  // receiver is implicit in a structural signature
                    }
                    List<dynamic> @params = new List<dynamic>();  // cross-module type(s): Param
                    var defaults = stmt.args.defaults;
                    var offset = (positional.Count - defaults.Count);
                    foreach (var idx in Enumerable.Range(0, first))
                    {
                        var arg = positional[idx];
                        var @default = ((idx >= offset)) ? (defaults[(idx - offset)]) : (null);
                        @params.Add(dynamic(/* name */ arg.arg, /* vtype */ this._vtype(arg.annotation), /* default */ ((@default != null)) ? (this._convert_expr(@default)) : (null)));  // cross-module type(s): Param
                    }
                    foreach (var idx_arg in enumerate(stmt.args.kwonlyargs))
                    {
                        @default = ((idx < stmt.args.kw_defaults.Count)) ? (stmt.args.kw_defaults[idx]) : (null);
                        @params.Add(dynamic(/* name */ arg.arg, /* vtype */ this._vtype(arg.annotation), /* default */ ((@default != null)) ? (this._convert_expr(@default)) : (null)));  // cross-module type(s): Param
                    }
                    if (/* membership helper: seen */ false)
                    {
                        continue;
                    }
                    seen.Add(stmt.name);
                    members.Add(vibeir.dynamic(/* name */ stmt.name, /* is_method */ true, /* params */ @params, /* return_type */ this._vtype(stmt.returns)));  // cross-module type(s): Member
                } else {
                    if (isinstance(stmt, ast.AnnAssign) && isinstance(stmt.target, ast.Name))
                    {
                        add_attribute(stmt.target.id, this._vtype(stmt.annotation));
                    } else {
                        if (isinstance(stmt, ast.Assign))
                        {
                            foreach (var target in stmt.targets)
                            {
                                if (isinstance(target, ast.Name))
                                {
                                    add_attribute(target.id, this._infer_vtype_from_expr(stmt.value));
                                }
                            }
                        }
                    }
                }
            }
            return members;
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_members");
        }

        /// Find every ``class X(Protocol): ...`` in *nodes* (top level only).
        public void _scan_protocols(List<dynamic> nodes)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var node in nodes)
            {
                if (!isinstance(node, ast.ClassDef))
                {
                    continue;
                }
                var bases = node.bases.Select(@base => this._unparse(@base)).ToList();
                if (bases.Select(@base => (this._protocol_name(@base) == "Protocol")).Any(null))
                {
                    this._protocols[node.name] = this._protocol_members(node);
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _scan_protocols");
        }

        public void _vtype(dynamic annotation)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (annotation == null)
            {
                return null;
            }
            var spelling = this._unparse(annotation);
            var vtype = vibeir.parse_type(spelling);
            if (vtype != null)
            {
                var protocol_members = this._protocol_for(spelling);
                if (protocol_members != null)
                {
                    vtype.kind = "duck";
                    vtype.original = spelling;
                    vtype.members = list(protocol_members);
                }
            }
            return vtype;
        #endif
            throw new System.NotImplementedException("bulk build: _vtype");
        }

        // @staticmethod
        /// Best-effort type for an unannotated class-level assignment value.
        /// 
        /// Returns ``None`` for anything that cannot be classified cheaply, so
        /// callers keep the old "no type information" behaviour for exotic values.
        public static dynamic _infer_vtype_from_expr(dynamic expr)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(expr, ast.Constant))
            {
                var value = expr.value;
                if (value == null)
                {
                    return vibeir.parse_type("any");
                }
                if (isinstance(value, @bool))
                {
                    return vibeir.parse_type("bool");
                }
                if (isinstance(value, @int))
                {
                    return vibeir.parse_type("int");
                }
                if (isinstance(value, @float))
                {
                    return vibeir.parse_type("float");
                }
                if (isinstance(value, str))
                {
                    return vibeir.parse_type("str");
                }
                return null;
            }
            if (isinstance(expr, ast.UnaryOp) && isinstance(expr.op, (ast.UAdd, ast.USub)))
            {
                return _PyParser._infer_vtype_from_expr(expr.operand);
            }
            if (isinstance(expr, (ast.List, ast.Tuple, ast.Set)))
            {
                return vibeir.parse_type("list");
            }
            if (isinstance(expr, ast.Dict))
            {
                return vibeir.parse_type("dict");
            }
            if (isinstance(expr, ast.Call) && isinstance(expr.func, ast.Name))
            {
                var spelling = expr.func.id;
                if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "tuple", "set", "dict", "str", "int", "float", "bool" }, spelling))
                {
                    return vibeir.parse_type(((System.Linq.Enumerable.Contains<object>(new object[] { "tuple", "set" }, spelling))) ? ("list") : (spelling));
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _infer_vtype_from_expr");
        }

        /// Lightweight one-level duck inference for an unannotated parameter.
        public dynamic _infer_param_vtype(string name, List<dynamic> body_nodes)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            Dictionary<string, dynamic> members = new Dictionary<string, dynamic>();  // cross-module type(s): Member
            HashSet<string> methods = set();
            foreach (var stmt in body_nodes)
            {
                foreach (var sub in ast.walk(stmt))
                {
                    if (((isinstance(sub, ast.Call) && isinstance(sub.func, ast.Attribute)) && isinstance(sub.func.value, ast.Name)) && (sub.func.value.id == name))
                    {
                        // A method call wins over a plain attribute read of the name,
                        // whatever order ``ast.walk`` happens to visit them in.
                        if (!(/* membership helper: methods */ false))
                        {
                            methods.Add(sub.func.attr);
                            members[sub.func.attr] = vibeir.dynamic(/* name */ sub.func.attr, /* is_method */ true);  // cross-module type(s): Member
                        }
                    } else {
                        if ((isinstance(sub, ast.Attribute) && isinstance(sub.value, ast.Name)) && (sub.value.id == name))
                        {
                            if (!(/* membership helper: members */ false))
                            {
                                members[sub.attr] = vibeir.dynamic(/* name */ sub.attr, /* is_method */ false, /* vtype */ vibeir.dynamic_type());  // cross-module type(s): Member
                            }
                        }
                    }
                }
            }
            if (!members)
            {
                return vibeir.dynamic_type();
            }
            return vibeir.duck_type("any", list(members.Values));
        #endif
            throw new System.NotImplementedException("bulk build: _infer_param_vtype");
        }

        // @staticmethod
        public static bool _is_docstring(dynamic node)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((isinstance(node, ast.dynamic) && isinstance(node.value, ast.Constant)) && isinstance(node.value.value, str));  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: _is_docstring");
        }

        public dynamic _doc_comment(dynamic node)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = node.value.value.Trim();  // type: ignore[union-attr]
            return vibeir.comment(text, /* style */ "doc", /* placement */ "before");
        #endif
            throw new System.NotImplementedException("bulk build: _doc_comment");
        }

        // @staticmethod
        /// True for ``__name__ == "__main__"`` (either operand order).
        public static bool _is_main_test(dynamic test)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!((isinstance(test, ast.Compare) && (test.ops.Count == 1)) && isinstance(test.ops[0], ast.Eq)))
            {
                return false;
            }
            (left, right) = (test.left, test.comparators[0]);
            // def named(node: ast.AST) -> bool:
            //     return isinstance(node, ast.Name) and node.id == '__name__'
            // def main_str(node: ast.AST) -> bool:
            //     return isinstance(node, ast.Constant) and isinstance(node.value, str) and (node.value == '__main__')
            return ((named(left) && main_str(right)) || (main_str(left) && named(right)));
        #endif
            throw new System.NotImplementedException("bulk build: _is_main_test");
        }

        /// Strip module-level ``__main__`` guards.
        /// 
        /// A guard whose statements call a module-level function (e.g.
        /// ``main()``) is an entry-point marker: the callee names are returned so
        /// the caller can flag the matching ``Function`` with ``is_entry=True``,
        /// and the guard itself is dropped as before.
        /// 
        /// Any other guard body holds real executable code (``print(...)``,
        /// assignments, ...).  Those statements are hoisted into the module body
        /// instead of being discarded.  The regular module handling then wraps
        /// them in a synthetic ``Function(is_top_level=True)`` so every backend
        /// emits them at module level (or inside a real entry point for compiled
        /// targets).  Their original line numbers are retained, so
        /// ``_convert_block`` still attaches comments that were inside the guard.
        public HashSet<string> _take_main_guard(List<dynamic> body)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            HashSet<string> names = set();
            // Only genuine module-level functions can be entry points.  Builtins
            // such as ``print`` must never turn a guard into an entry marker.
            HashSet<string> user_funcs = body.Where(node => isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))).Select(node => node.name).ToList();
            List<dynamic> kept = new List<dynamic>();
            foreach (var node in body)
            {
                if (isinstance(node, ast.If) && this._is_main_test(node.test))
                {
                    var guard_body = (list(node.body) + list(node.orelse));
                    HashSet<string> callees = set();
                    foreach (var stmt in guard_body)
                    {
                        if ((isinstance(stmt, ast.dynamic) && isinstance(stmt.value, ast.Call)) && isinstance(stmt.value.func, ast.Name))  // cross-module type(s): Expr
                        {
                            callees.Add(stmt.value.func.id);
                        }
                    }
                    if (callees & user_funcs)
                    {
                        // Entry-point guard: existing behaviour -- mark the callee
                        // function as the entry point and drop the guard entirely.
                        names.UnionWith(callees);
                        continue;
                    }
                    // No user function is called: this guard is just a block of
                    // top-level executable code.  Hoist it rather than drop it.
                    kept.AddRange(guard_body);
                    continue;
                }
                kept.Add(node);
            }
            body[/* : */ null] = kept;
            return names;
        #endif
            throw new System.NotImplementedException("bulk build: _take_main_guard");
        }

        public dynamic parse()  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var mod = vibeir.dynamic(/* source_lang */ "python");  // cross-module type(s): Module
            try
            {
                var tree = ast.parse(this.source);
            }
            catch (Exception e) when (e is (SyntaxError, ValueError, TypeError))
            {
                this._fallback(mod);
                return mod;
            }
            List<dynamic> body = list(tree.body);
            // Hoist every import (including nested ones) before any statement is
            // converted, so no Import can leak into a function/type/top-level body.
            this._collect_imports(body);
            // Resolve Protocol declarations before converting functions so that
            // annotations naming a protocol become duck types everywhere.
            this._scan_protocols(body);
            // ``if __name__ == "__main__": main()`` marks an entry point.  Remove
            // the guard instead of emitting a synthetic function for it, then flag
            // the genuine main() Function below with is_entry=True.
            var entry_names = this._take_main_guard(body);
            // Module docstring -> doc comment.
            if (body && this._is_docstring(body[0]))
            {
                var doc = body.RemoveAt(0);
                mod.comments.Add(this._doc_comment(doc));
                this.standalone.RemoveAt(getattr(doc, "lineno", -1), null);
            }
            var first_line = (body) ? (body[0].lineno) : ((this.lines.Count + 1));
            // Top-of-file comments belong to the module itself.
            foreach (var line in this.standalone.OrderBy(x => x).ToList())
            {
                if (line < first_line)
                {
                    mod.comments.Add(this.standalone.RemoveAt(line));
                }
            }
            HashSet<string> known = set();
            var items = this._convert_block(body, (first_line - 1), this.lines.Count, known, allow_defs: true);
            List<dynamic> functions = new List<dynamic>();  // cross-module type(s): Function
            List<dynamic> types = new List<dynamic>();  // cross-module type(s): TypeDecl
            List<dynamic> top_stmts = new List<dynamic>();  // cross-module type(s): Stmt
            foreach (var item in items)
            {
                foreach (var sub in (isinstance(item, list)) ? (item) : (new List<dynamic> { item }))
                {
                    if (isinstance(sub, dynamic))  // cross-module type(s): Function
                    {
                        functions.Add(sub);
                    } else {
                        if (isinstance(sub, dynamic))  // cross-module type(s): TypeDecl
                        {
                            types.Add(sub);
                        } else {
                            top_stmts.Add(sub);
                        }
                    }
                }
            }
            // Imports were collected up front; they belong to the module only.
            mod.imports = list(this._imports);
            mod.functions = functions;
            mod.types = types;
            // Mark the real entry function named by the removed __main__ guard.
            if (entry_names)
            {
                foreach (var fn in functions)
                {
                    if (entry_names.Contains(fn.name))
                    {
                        fn.is_entry = true;
                    }
                }
            }
            // VibeIR's Module has no statement list: keep top-level executable code
            // in a synthetic function (and expose it through a ``body`` alias too).
            if (top_stmts)
            {
                var taken = functions.Select(f => f.name).ToList();
                var name = (!(taken.Contains("main"))) ? ("main") : ("__main__");
                while (taken.Contains(name))
                {
                    name = (name + "_");
                }
                var main = dynamic(/* name */ name, /* body */ top_stmts, /* is_top_level */ true);  // cross-module type(s): Function
                mod.functions.Add(main);
            }
            setattr(mod, "body", list(top_stmts));
            return mod;
        #endif
            throw new System.NotImplementedException("bulk build: parse");
        }

        /// Last resort when the source is not valid Python at all.
        public void _fallback(dynamic mod)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> top = new List<dynamic>();  // cross-module type(s): Stmt
            HashSet<int> used = set();
            foreach (var idx_line in enumerate(this.lines, 1))
            {
                var stripped = line.Trim();
                if (!stripped)
                {
                    continue;
                }
                if (this.standalone.ContainsKey(idx))
                {
                    top.Add(dynamic("comment", /* comments */ new List<Dictionary<dynamic, dynamic>> { this.standalone.RemoveAt(idx) }));  // cross-module type(s): Stmt
                    used.Add(idx);
                    continue;
                }
                if (this.inline.ContainsKey(idx))
                {
                    var cmts = this.inline.RemoveAt(idx);
                } else {
                    cmts = new List<dynamic>();
                }
                var stmt = dynamic("raw", /* raw */ stripped);  // cross-module type(s): Stmt
                stmt.comments.AddRange(cmts);
                top.Add(stmt);
                used.Add(idx);
            }
            foreach (var idx in this.standalone.OrderBy(x => x).ToList())
            {
                top.Add(dynamic("comment", /* comments */ new List<dynamic> { this.standalone[idx] }));  // cross-module type(s): Stmt
            }
            foreach (var idx in this.inline.OrderBy(x => x).ToList())
            {
                if (!(/* membership helper: used */ false))
                {
                    top.Add(dynamic("comment", /* comments */ this.inline[idx]));  // cross-module type(s): Stmt
                }
            }
            if (top)
            {
                mod.functions.Add(dynamic(/* name */ "main", /* body */ top));  // cross-module type(s): Function
            }
            setattr(mod, "body", top);
        #endif
            throw new System.NotImplementedException("bulk build: _fallback");
        }

        public List<object> _convert_block(List<dynamic> nodes, int start_line, int end_line, HashSet<string> known, bool allow_defs)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<object> @out = new List<object>();
            var prev = start_line;
            foreach (var node in nodes)
            {
                var line = getattr(node, "lineno", (prev + 1));
                List<dynamic> leading = new List<dynamic>();  // cross-module type(s): Comment
                foreach (var cmt_line in Enumerable.Range(0, (prev + 1)))
                {
                    var cmt = this.standalone.RemoveAt(cmt_line, null);
                    if (cmt != null)
                    {
                        leading.Add(cmt);
                    }
                }
                var item = this._convert_statement(node, known, allow_defs);
                var inline = this.inline.RemoveAt(line, new List<dynamic>());
                if (item == null)
                {
                    // Hoisted import: keep its comments, but emit no IR statement.
                    foreach (var cmt in leading)
                    {
                        @out.Add(dynamic("comment", /* comments */ new List<dynamic> { cmt }));  // cross-module type(s): Stmt
                    }
                    foreach (var cmt in inline)
                    {
                        @out.Add(dynamic("comment", /* comments */ new List<dynamic> { cmt }));  // cross-module type(s): Stmt
                    }
                } else {
                    if (isinstance(item, list))
                    {
                        foreach (var cmt in leading)
                        {
                            @out.Add(dynamic("comment", /* comments */ new List<dynamic> { cmt }));  // cross-module type(s): Stmt
                        }
                        @out.AddRange(item);
                    } else {
                        if (isinstance(item, (dynamic, dynamic)))  // cross-module type(s): Function, TypeDecl
                        {
                            item.comments = ((leading + inline) + list(item.comments));
                            @out.Add(item);
                        } else {
                            foreach (var cmt in leading)
                            {
                                @out.Add(dynamic("comment", /* comments */ new List<dynamic> { cmt }));  // cross-module type(s): Stmt
                            }
                            if (isinstance(item, dynamic))  // cross-module type(s): Stmt
                            {
                                item.comments.AddRange(inline);
                                @out.Add(item);
                            } else {
                                @out.Add(item);
                                foreach (var cmt in inline)
                                {
                                    @out.Add(dynamic("comment", /* comments */ new List<dynamic> { cmt }));  // cross-module type(s): Stmt
                                }
                            }
                        }
                    }
                }
                prev = (getattr(node, "end_lineno", null) || line);
            }
            foreach (var cmt_line in Enumerable.Range(0, (prev + 1)))
            {
                cmt = this.standalone.RemoveAt(cmt_line, null);
                if (cmt != null)
                {
                    @out.Add(dynamic("comment", /* comments */ new List<Dictionary<dynamic, dynamic>> { cmt }));  // cross-module type(s): Stmt
                }
            }
            foreach (var cmt_line in this.inline.Where(k => k <= end_line).Select(k => k).OrderBy(x => x).ToList())
            {
                if (cmt_line > prev)
                {
                    @out.Add(dynamic("comment", /* comments */ this.inline.RemoveAt(cmt_line)));  // cross-module type(s): Stmt
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _convert_block");
        }

        public object _convert_statement(dynamic node, HashSet<string> known, bool allow_defs)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)))
            {
                if (allow_defs)
                {
                    return this._convert_function(node);
                }
                return dynamic("raw", /* raw */ this._unparse(node));  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.ClassDef) && allow_defs)
            {
                return this._convert_class(node);
            }
            if (isinstance(node, ast.AnnAssign))
            {
                return this._convert_assign(node.target, node.annotation, node.value, known);
            }
            if (isinstance(node, ast.Assign))
            {
                List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Stmt
                foreach (var target in node.targets)
                {
                    @out.Add(this._convert_assign(target, null, node.value, known));
                }
                if (@out.Count == 1)
                {
                    return @out[0];
                }
                return dynamic("block", /* body */ @out);  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.AugAssign))
            {
                var op = _AUG_OPS[type(node.op)];
                var target = this._convert_expr(node.target);
                var value = this._convert_expr(node.value);
                return dynamic("assign", /* target */ target, /* expr */ vibeir.binary(target, op, value));  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.Return))
            {
                return dynamic("return", /* expr */ (node.value) ? (this._convert_expr(node.value)) : (null));  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.If))
            {
                var body = this._body(node.body, known, node.lineno, (node.end_lineno || node.lineno));
                var orelse = this._body(node.orelse, known, node.lineno, (node.end_lineno || node.lineno));
                return dynamic("if", /* cond */ this._convert_expr(node.test), /* body */ body, /* orelse */ orelse);  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.For) || isinstance(node, ast.AsyncFor))
            {
                target = this._convert_expr(node.target);
                var name = ((target.kind == "ident")) ? (target.value) : (this._unparse(node.target));
                body = this._body(node.body, known, node.lineno, (node.end_lineno || node.lineno));
                return dynamic("for", /* name */ name, /* expr */ this._convert_expr(node.iter), /* body */ body);  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.While))
            {
                body = this._body(node.body, known, node.lineno, (node.end_lineno || node.lineno));
                return dynamic("while", /* cond */ this._convert_expr(node.test), /* body */ body);  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.Break))
            {
                return dynamic("break");  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.Continue))
            {
                return dynamic("continue");  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.Pass))
            {
                return dynamic("block", /* body */ new List<dynamic>());  // cross-module type(s): Stmt
            }
            if (isinstance(node, ast.dynamic))  // cross-module type(s): Expr
            {
                return dynamic("expr", /* expr */ this._convert_expr(node.value));  // cross-module type(s): Stmt
            }
            if (isinstance(node, (ast.dynamic, ast.ImportFrom)))  // cross-module type(s): Import
            {
                // Imports are hoisted to Module.imports by _collect_imports; they
                // must never appear inside a statement body.
                return null;
            }
            // Everything else (try/with/raise/assert/global/etc.) is kept verbatim.
            return dynamic("raw", /* raw */ this._unparse(node));  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _convert_statement");
        }

        public List<dynamic> _body(List<dynamic> nodes, HashSet<string> known, int start_line, int end_line)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var items = this._convert_block(nodes, start_line, end_line, known, allow_defs: false);
            List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Stmt
            foreach (var item in items)
            {
                foreach (var sub in (isinstance(item, list)) ? (item) : (new List<dynamic> { item }))
                {
                    if (isinstance(sub, dynamic))  // cross-module type(s): Stmt
                    {
                        @out.Add(sub);
                        // type: ignore[arg-type]
                    } else {
                        if (isinstance(sub, dynamic))  // cross-module type(s): Import
                        {
                            @out.Add(dynamic("raw", /* raw */ $"import {sub.path}"));  // cross-module type(s): Stmt
                        } else {
                            @out.Add(dynamic("raw", /* raw */ this._unparse(sub)));  // cross-module type(s): Stmt
                        }
                    }
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _body");
        }

        public dynamic _convert_assign(dynamic target, dynamic annotation, dynamic value, HashSet<string> known)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var expr = ((value != null)) ? (this._convert_expr(value)) : (null);
            var vtype = this._vtype(annotation);
            if (isinstance(target, ast.Name))
            {
                var name = target.id;
                if (!(known.Contains(name)))
                {
                    known.Add(name);
                    return dynamic("var", /* name */ name, /* vtype */ vtype, /* expr */ expr);  // cross-module type(s): Stmt
                }
                return dynamic("assign", /* target */ vibeir.ident(name), /* expr */ expr);  // cross-module type(s): Stmt
            }
            return dynamic("assign", /* target */ this._convert_expr(target), /* expr */ expr);  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _convert_assign");
        }

        // duck type: args, decorator_list, body, lineno, end_lineno, name, returns
        public dynamic _convert_function(dynamic node, bool in_class = false)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> @params = new List<dynamic>();  // cross-module type(s): Param
            var positional = (node.args.posonlyargs + node.args.args);
            // ast aligns defaults to the tail of the positional parameter list.
            var first_default = (positional.Count - node.args.defaults.Count);
            foreach (var idx_arg in enumerate(positional))
            {
                var @default = ((idx >= first_default)) ? (node.args.defaults[(idx - first_default)]) : (null);
                @params.Add(dynamic(/* name */ arg.arg, /* vtype */ this._vtype(arg.annotation), /* default */ ((@default != null)) ? (this._convert_expr(@default)) : (null)));  // cross-module type(s): Param
            }
            if (node.args.vararg)
            {
                @params.Add(dynamic(/* name */ ("*" + node.args.vararg.arg), /* vtype */ this._vtype(node.args.vararg.annotation)));  // cross-module type(s): Param
            }
            foreach (var idx_arg in enumerate(node.args.kwonlyargs))
            {
                @default = ((idx < node.args.kw_defaults.Count)) ? (node.args.kw_defaults[idx]) : (null);
                @params.Add(dynamic(/* name */ arg.arg, /* vtype */ this._vtype(arg.annotation), /* default */ ((@default != null)) ? (this._convert_expr(@default)) : (null)));  // cross-module type(s): Param
            }
            if (node.args.kwarg)
            {
                @params.Add(dynamic(/* name */ ("**" + node.args.kwarg.arg), /* vtype */ this._vtype(node.args.kwarg.annotation)));  // cross-module type(s): Param
            }
            List<dynamic> comments = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var deco in node.decorator_list)
            {
                comments.Add(vibeir.comment(("@" + this._unparse(deco)), /* style */ "line", /* placement */ "before"));
            }
            List<dynamic> body_nodes = list(node.body);
            if (body_nodes && this._is_docstring(body_nodes[0]))
            {
                comments.Add(this._doc_comment(body_nodes.RemoveAt(0)));
            }
            var known = @params.Select(p => p.name.TrimStart("*")).ToList();
            var start = node.lineno;
            var body = this._body(body_nodes, known, start, (node.end_lineno || start));
            // Methods keep their implicit first parameter in ``params`` (so Python
            // output stays valid); ``receiver`` tells other backends to skip it.
            var receiver = "";
            if ((in_class && @params) && (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, @params[0].name)))
            {
                receiver = @params[0].name;
            }
            // Lightweight duck inference for unannotated, non-receiver parameters.
            // The receiver stays untouched (its member accesses describe the class,
            // not a separate structural value).
            foreach (var param in @params)
            {
                if (((param.vtype == null) && (param.name != receiver)) && !param.name.StartsWith("*"))
                {
                    param.vtype = this._infer_param_vtype(param.name, body_nodes);
                }
            }
            return dynamic(/* name */ node.name, /* params */ @params, /* return_type */ this._vtype(node.returns), /* body */ body, /* comments */ comments, /* visibility */ "", /* is_async */ isinstance(node, ast.AsyncFunctionDef), /* receiver */ receiver, /* is_constructor */ (node.name == "__init__"), /* is_stringify */ (node.name == "__str__"));  // cross-module type(s): Function
        #endif
            throw new System.NotImplementedException("bulk build: _convert_function");
        }

        public dynamic _convert_class(dynamic node)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> comments = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var deco in node.decorator_list)
            {
                comments.Add(vibeir.comment(("@" + this._unparse(deco)), /* style */ "line", /* placement */ "before"));
            }
            if (node.bases || node.keywords)
            {
                var parts = node.bases.Select(b => this._unparse(b)).ToList();
                parts = (parts + node.keywords.Select(k => this._unparse(k)).ToList());
                comments.Add(vibeir.comment(("extends " + string.Join(", ", parts)), /* style */ "line", /* placement */ "before"));
            }
            List<dynamic> body_nodes = list(node.body);
            if (body_nodes && this._is_docstring(body_nodes[0]))
            {
                comments.Add(this._doc_comment(body_nodes.RemoveAt(0)));
            }
            List<dynamic> fields = new List<dynamic>();  // cross-module type(s): Param
            Dictionary<string, dynamic> by_name = new Dictionary<string, dynamic>();  // cross-module type(s): Param
            List<dynamic> methods = new List<dynamic>();  // cross-module type(s): Function
            // def add_field(name: str, vtype: Optional[vibeir.VType], default: Optional[Expr]) -> None:
            //     """Add a class-level field, merging repeated writes to the same name."""
            //     existing = by_name.get(name)
            //     if existing is not None:
            //         if existing.vtype is None:
            //             existing.vtype = vtype
            //         if existing.default is None:
            //             existing.default = default
            //         return
            //     param = Param(name=name, vtype=vtype, default=default)
            //     by_name[name] = param
            //     fields.append(param)
            foreach (var stmt in body_nodes)
            {
                if (isinstance(stmt, (ast.dynamic, ast.ImportFrom)))  // cross-module type(s): Import
                {
                    continue;  // hoisted to dynamic.imports, never a class member  // cross-module type(s): Module
                }
                if (isinstance(stmt, ast.AnnAssign) && isinstance(stmt.target, ast.Name))
                {
                    add_field(stmt.target.id, this._vtype(stmt.annotation), ((stmt.value != null)) ? (this._convert_expr(stmt.value)) : (null));
                } else {
                    if (isinstance(stmt, ast.Assign))
                    {
                        var targets = stmt.targets.Where(t => isinstance(t, ast.Name)).Select(t => t).ToList();
                        if (targets)
                        {
                            var vtype = this._infer_vtype_from_expr(stmt.value);
                            foreach (var target in targets)
                            {
                                add_field(target.id, vtype, ((stmt.value != null)) ? (this._convert_expr(stmt.value)) : (null));
                            }
                        } else {
                            comments.Add(vibeir.comment(this._unparse(stmt), /* style */ "line", /* placement */ "after"));
                        }
                    } else {
                        if (isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)))
                        {
                            methods.Add(this._convert_function(stmt, in_class: true));
                        } else {
                            comments.Add(vibeir.comment(this._unparse(stmt), /* style */ "line", /* placement */ "after"));
                        }
                    }
                }
            }
            var kind = ((this._protocols.ContainsKey(node.name))) ? ("protocol") : ("class");
            var decl = dynamic(/* name */ node.name, /* kind */ kind, /* fields */ fields, /* methods */ methods, /* comments */ comments);  // cross-module type(s): TypeDecl
            // The structural contract is also exposed as Member nodes on the
            // declaration itself (protocols already resolved in _scan_protocols).
            // setattr keeps this working with IR models that predate a dedicated
            // ``TypeDecl.members`` field; such a dynamic attribute is ignored by
            // dataclasses.asdict, so serialization/back-compat are unaffected.
            if (kind == "protocol")
            {
                var members = list((this._protocols[node.name] || new List<dynamic>()));
                // receiver is implicit in a Member
            } else {
                members = fields.Select(f => vibeir.dynamic(/* name */ f.name, /* is_method */ false, /* vtype */ f.vtype)).ToList();  // cross-module type(s): Member
                foreach (var method in methods)
                {
                    var @params = list(method.@params);
                    if ((method.receiver && @params) && (@params[0].name == method.receiver))
                    {
                        @params = @params[/* 1: */ null];
                    }
                    members.Add(vibeir.dynamic(/* name */ method.name, /* is_method */ true, /* params */ @params, /* return_type */ method.return_type));  // cross-module type(s): Member
                }
            }
            setattr(decl, "members", members);
            return decl;
        #endif
            throw new System.NotImplementedException("bulk build: _convert_class");
        }

        // @staticmethod
        public static string _target_name(dynamic target)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(target, ast.Name))
            {
                return target.id;
            }
            return (ast.GetType().GetMethod("unparse") != null) ? (ast.unparse(target)) : ("");
        #endif
            throw new System.NotImplementedException("bulk build: _target_name");
        }

        /// Literal format-spec text, or "" when the spec itself interpolates.
        public string _format_spec_text(dynamic node)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(node, ast.JoinedStr) && node.values.Select(v => (isinstance(v, ast.Constant) && isinstance(v.value, str))).All(null))
            {
                return string.Join("", node.values.Select(v => v.value));
            }
            return "";  // never leak source/f-string syntax into data["format_specs"]
        #endif
            throw new System.NotImplementedException("bulk build: _format_spec_text");
        }

        /// An f-string replacement field, including !r/!s/!a conversion.
        public dynamic _formatted_value(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value = this._convert_expr(node.value);
            var conversion = new Dictionary<dynamic, string> { {ord("r"), "repr"}, {ord("s"), "str"}, {ord("a"), "ascii"} }[node.conversion];
            return (conversion) ? (vibeir.builtin(conversion, /* args */ new List<dynamic> { value })) : (value);  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: _formatted_value");
        }

        public dynamic _convert_fstring(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<ValueTuple<string, object>> parts = new List<ValueTuple<string, object>>();
            Dictionary<int, string> format_specs = new Dictionary<int, string>();
            foreach (var idx_piece in enumerate(node.values))
            {
                if (isinstance(piece, ast.Constant) && isinstance(piece.value, str))
                {
                    parts.Add(("text", piece.value));
                } else {
                    if (isinstance(piece, ast.FormattedValue))
                    {
                        parts.Add(("expr", this._formatted_value(piece)));
                        if (piece.format_spec != null)
                        {
                            var spec = this._format_spec_text(piece.format_spec);
                            if (spec)
                            {
                                format_specs[idx] = spec;
                            }
                        }
                    } else {
                        parts.Add(("expr", this._convert_expr(piece)));
                    }
                }
            }
            var result = vibeir.fstring(parts);
            if (format_specs)
            {
                result.data["format_specs"] = format_specs;
            }
            return result;
        #endif
            throw new System.NotImplementedException("bulk build: _convert_fstring");
        }

        // duck type: generators, elt
        public dynamic _convert_comprehension(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var generators = node.generators;
            var first = generators[0];
            List<dynamic> clauses = new List<dynamic>();  // cross-module type(s): Expr
            foreach (var clause in first.ifs)
            {
                var test = this._convert_expr(clause);
                clauses.Add((!clauses) ? (test) : (vibeir.binary(clauses[-1], "&&", test)));
            }
            Dictionary<string, object> data = new Dictionary<string, object> { {"elt", this._convert_expr(node.elt)}, {"var", this._target_name(first.target)}, {"iter", this._convert_expr(first.iter)}, {"filter", (clauses) ? (clauses[-1]) : (null)}, {"generator", isinstance(node, ast.GeneratorExp)} };
            if (isinstance(node, ast.SetComp))
            {
                data["kind"] = "set";  // optional extension; default is a list comprehension
            }
            if (generators.Count > 1)
            {
                data["generators"] = generators[/* 1: */ null].Select(gen => new Dictionary<string, dynamic> { {"var", this._target_name(gen.target)}, {"iter", this._convert_expr(gen.iter)}, {"ifs", gen.ifs.Select(test => this._convert_expr(test)).ToList()} }).ToList();
            }
            return dynamic("comprehension", /* data */ data);  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: _convert_comprehension");
        }

        public dynamic _convert_lambda(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = node.args;
            var positional = (args.posonlyargs + args.args);
            List<string> names = positional.Select(a => a.arg).ToList();
            if (args.vararg)
            {
                names.Add(("*" + args.vararg.arg));
            }
            names.AddRange(args.kwonlyargs.Select(a => a.arg));
            if (args.kwarg)
            {
                names.Add(("**" + args.kwarg.arg));
            }
            var result = vibeir.lambda_expr(names, this._convert_expr(node.body));
            Dictionary<string, dynamic> defaults = new Dictionary<string, dynamic>();  // cross-module type(s): Expr
            var first_default = (positional.Count - args.defaults.Count);
            foreach (var idx_arg in enumerate(positional))
            {
                if (idx >= first_default)
                {
                    defaults[arg.arg] = this._convert_expr(args.defaults[(idx - first_default)]);
                }
            }
            foreach (var idx_arg in enumerate(args.kwonlyargs))
            {
                if ((idx < args.kw_defaults.Count) && (args.kw_defaults[idx] != null))
                {
                    defaults[arg.arg] = this._convert_expr(args.kw_defaults[idx]);
                }
            }
            if (defaults)
            {
                result.data["defaults"] = defaults;
            }
            return result;
        #endif
            throw new System.NotImplementedException("bulk build: _convert_lambda");
        }

        public ValueTuple<List<dynamic>, Dictionary<string, dynamic>, List<dynamic>> _call_parts(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = node.args.Select(a => this._convert_expr(a)).ToList();
            Dictionary<string, dynamic> kwargs = new Dictionary<string, dynamic>();  // cross-module type(s): Expr
            List<dynamic> stars = new List<dynamic>();  // cross-module type(s): Expr
            foreach (var kw in node.keywords)
            {
                if (kw.arg == null)
                {
                    stars.Add(this._convert_expr(kw.value));
                } else {
                    kwargs[kw.arg] = this._convert_expr(kw.value);
                }
            }
            return (args, kwargs, stars);
        #endif
            throw new System.NotImplementedException("bulk build: _call_parts");
        }

        // @staticmethod
        public static dynamic _attach_call_data(dynamic expr, Dictionary<string, dynamic> kwargs, List<dynamic> stars)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (kwargs)
            {
                expr.data["kwargs"] = kwargs;
            }
            if (stars)
            {
                expr.data["star_kwargs"] = stars;
            }
            return expr;
        #endif
            throw new System.NotImplementedException("bulk build: _attach_call_data");
        }

        public dynamic _convert_expr(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return vibeir.literal(null);
            }
            if (isinstance(node, ast.Constant))
            {
                var value = node.value;
                if ((value == null) || isinstance(value, (str, @int, @float, @bool)))
                {
                    return vibeir.literal(value);
                }
                return dynamic("raw", /* raw */ this._unparse(node));  // cross-module type(s): Expr
            }
            if (isinstance(node, ast.Name))
            {
                return vibeir.ident(node.id);
            }
            if (isinstance(node, ast.BinOp))
            {
                var op = _BIN_OPS[type(node.op)];
                if (op)
                {
                    return vibeir.binary(this._convert_expr(node.left), op, this._convert_expr(node.right));
                }
                return dynamic("raw", /* raw */ this._unparse(node));  // cross-module type(s): Expr
            }
            if (isinstance(node, ast.UnaryOp))
            {
                op = _UNARY_OPS[type(node.op)];
                if (op)
                {
                    return dynamic("unary", /* op */ op, /* right */ this._convert_expr(node.operand));  // cross-module type(s): Expr
                }
                return dynamic("raw", /* raw */ this._unparse(node));  // cross-module type(s): Expr
            }
            if (isinstance(node, ast.BoolOp))
            {
                op = _BOOL_OPS[type(node.op)];
                var result = this._convert_expr(node.values[0]);
                foreach (var value in node.values[/* 1: */ null])
                {
                    result = vibeir.binary(result, op, this._convert_expr(value));
                }
                return result;
            }
            if (isinstance(node, ast.Compare))
            {
                result = this._convert_expr(node.left);
                foreach (var op_comparator in zip(node.ops, node.comparators))
                {
                    var spelling = _COMPARE_OPS[type(op)];
                    result = vibeir.binary(result, spelling, this._convert_expr(comparator));
                }
                return result;
            }
            if (isinstance(node, ast.Call))
            {
                // Structural tests become first-class typecheck expressions.  Any
                // other hasattr/isinstance spelling stays a normal call/builtin.
                if ((isinstance(node.func, ast.Name) && !node.keywords) && (node.args.Count == 2))
                {
                    if (((node.func.id == "hasattr") && isinstance(node.args[1], ast.Constant)) && isinstance(node.args[1].value, str))
                    {
                        return vibeir.typecheck("hasattr", this._convert_expr(node.args[0]), /* name */ node.args[1].value);
                    }
                    if (node.func.id == "isinstance")
                    {
                        var proto_spelling = this._unparse(node.args[1]);
                        if (this._protocol_for(proto_spelling) != null)
                        {
                            return vibeir.typecheck("isinstance", this._convert_expr(node.args[0]), /* type */ this._protocol_name(proto_spelling));
                        }
                    }
                }
                (args, kwargs, stars) = this._call_parts(node);
                // print(...) is already canonical; builtins.print / sys.stdout.write
                // spellings are normalized to the canonical print target.
                var is_print = ((isinstance(node.func, ast.Name) && (node.func.id == "print")) || (isinstance(node.func, ast.Attribute) && (node.func.attr == "print")));
                if (is_print)
                {
                    return this._attach_call_data(vibeir.call(vibeir.ident("print"), args), kwargs, stars);
                }
                Dictionary<string, object> extra = (stars) ? (new Dictionary<string, object> { {"star_kwargs", stars} }) : (new Dictionary<string, object>());
                if (isinstance(node.func, ast.Name) && (Program._BUILTIN_FUNCS.Contains(node.func.id)))
                {
                    return vibeir.builtin(node.func.id, /* args */ args, /* target */ null, /* kwargs */ kwargs /* **kwargs extra */);
                }
                if (isinstance(node.func, ast.Attribute) && (Program._BUILTIN_METHODS.Contains(node.func.attr)))
                {
                    return vibeir.builtin(node.func.attr, /* args */ args, /* target */ this._convert_expr(node.func.value), /* kwargs */ kwargs /* **kwargs extra */);
                }
                return this._attach_call_data(vibeir.call(this._convert_expr(node.func), args), kwargs, stars);
            }
            if (isinstance(node, ast.Attribute))
            {
                return dynamic("field", /* value */ node.attr, /* target */ this._convert_expr(node.value));  // cross-module type(s): Expr
            }
            if (isinstance(node, ast.Subscript))
            {
                return dynamic("index", /* target */ this._convert_expr(node.value), /* args */ new List<dynamic> { this._convert_expr(node.slice) });  // cross-module type(s): Expr
            }
            if (isinstance(node, (ast.List, ast.Tuple, ast.Set)))
            {
                var kind = new Dictionary<dynamic, string> { {ast.List, "list"}, {ast.Tuple, "tuple"}, {ast.Set, "set"} }[type(node)];
                return dynamic("new", /* value */ kind, /* args */ node.elts.Select(e => this._convert_expr(e)).ToList());  // cross-module type(s): Expr
            }
            if (isinstance(node, ast.Dict))
            {
                List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
                foreach (var key_value in zip(node.keys, node.values))
                {
                    var key_expr = (key) ? (this._convert_expr(key)) : (vibeir.literal(null));
                    args.Add(vibeir.binary(key_expr, ":", this._convert_expr(value)));
                }
                return dynamic("new", /* value */ "dict", /* args */ args);  // cross-module type(s): Expr
            }
            if (isinstance(node, ast.IfExp))
            {
                return vibeir.conditional(this._convert_expr(node.test), this._convert_expr(node.body), this._convert_expr(node.orelse));
            }
            if (isinstance(node, ast.JoinedStr))
            {
                return this._convert_fstring(node);
            }
            if (isinstance(node, ast.FormattedValue))
            {
                return this._formatted_value(node);
            }
            if (isinstance(node, (ast.ListComp, ast.GeneratorExp, ast.SetComp)))
            {
                return this._convert_comprehension(node);
            }
            if (isinstance(node, ast.Lambda))
            {
                return this._convert_lambda(node);
            }
            // Remaining exotic constructs (walrus, slices, dict comprehensions,
            // yield/await, ...) stay raw as a last-resort fallback.
            return dynamic("raw", /* raw */ this._unparse(node));  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: _convert_expr");
        }
    }

    public static partial class Program
    {
        // Python __all__ = new List<string> { "parse" } (export metadata, not a C# member)
        // original module constant _BUILTIN_FUNCS = new HashSet<string> { "len", "sum", "sorted", "str", "int", "float", "bool", "list", "dict", "set", "tuple", "abs", "min", "max", "range", "enumerate", "zip", "map", "filter", "reversed", "any", "all", "repr", "ascii", "ord", "chr", "round", "pow", "divmod", "isinstance", "type", "hash", "iter", "next", "open", "input", "super", "format", "bin", "hex", "oct", "bytes", "bytearray", "frozenset", "slice", "callable", "hasattr", "getattr", "setattr", "delattr", "vars", "dir", "id", "complex" }
        public static readonly dynamic _BUILTIN_FUNCS = null;
        // original module constant _BUILTIN_METHODS = new HashSet<string> { "append", "extend", "insert", "remove", "pop", "clear", "sort", "reverse", "count", "index", "copy", "add", "discard", "update", "get", "items", "keys", "values", "strip", "lstrip", "rstrip", "lower", "upper", "capitalize", "title", "replace", "split", "join", "startswith", "endswith", "find", "rfind", "format", "write", "read", "close" }
        public static readonly dynamic _BUILTIN_METHODS = null;

        /// Parse Python *source* into a VibeIR :class:`Module`.
        public static dynamic parse(string source)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new _PyParser(source).parse();
        #endif
            throw new System.NotImplementedException("bulk build: parse");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _BIN_OPS = new Dictionary<dynamic, string> { {ast.Add, "+"}, {ast.Sub, "-"}, {ast.Mult, "*"}, {ast.Div, "/"}, {ast.FloorDiv, "//"}, {ast.Mod, "%"}, {ast.Pow, "**"}, {ast.BitOr, "|"}, {ast.BitAnd, "&"}, {ast.BitXor, "^"}, {ast.LShift, "<<"}, {ast.RShift, ">>"}, {ast.MatMult, "@"} };
            var _UNARY_OPS = new Dictionary<dynamic, string> { {ast.UAdd, "+"}, {ast.USub, "-"}, {ast.Not, "!"}, {ast.Invert, "~"} };
            var _COMPARE_OPS = new Dictionary<dynamic, string> { {ast.Eq, "=="}, {ast.NotEq, "!="}, {ast.Lt, "<"}, {ast.LtE, "<="}, {ast.Gt, ">"}, {ast.GtE, ">="}, {ast.Is, "=="}, {ast.IsNot, "!="}, {ast.In, "in"}, {ast.NotIn, "not in"} };
            var _AUG_OPS = new Dictionary<dynamic, string> { {ast.Add, "+"}, {ast.Sub, "-"}, {ast.Mult, "*"}, {ast.Div, "/"}, {ast.FloorDiv, "//"}, {ast.Mod, "%"}, {ast.Pow, "**"}, {ast.BitOr, "|"}, {ast.BitAnd, "&"}, {ast.BitXor, "^"}, {ast.LShift, "<<"}, {ast.RShift, ">>"} };
            var _BOOL_OPS = new Dictionary<dynamic, string> { {ast.And, "&&"}, {ast.Or, "||"} };
            // Free-function builtins emitted as Expr("builtin", value=name, args=[...]).
            // ``print`` is deliberately absent: it stays the canonical call(ident("print"))
            // required by SPEC.md's print/console-output section.
            // Method-style builtins emitted as Expr("builtin", value=name, target=receiver,
            // args=[...]).  Only container/string operations with a clear cross-language
            // mapping are listed; user-defined methods are left as ordinary ``call`` nodes.
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

