/// Function and type-declaration emitters for the C++ backend.
using System;
using System.Linq;
using System.Collections.Generic;
// using EmitContext;  // Python import, not a C# namespace
// using INDENT;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using _comment_group;  // Python import, not a C# namespace
// using _inline_comment;  // Python import, not a C# namespace
// using _map_type;  // Python import, not a C# namespace
// using _NEW_ALIASES;  // Python import, not a C# namespace
// using _standalone_comments;  // Python import, not a C# namespace
// using with_ctx;  // Python import, not a C# namespace
// using duck._decl_members;  // Python import, not a C# namespace
// using duck._is_decl_member;  // Python import, not a C# namespace
// using duck._is_duck;  // Python import, not a C# namespace
// using duck._is_dynamic;  // Python import, not a C# namespace
// using duck._iter_decl_members;  // Python import, not a C# namespace
// using duck._m_get;  // Python import, not a C# namespace
// using duck._member_names;  // Python import, not a C# namespace
// using duck._protocol_name;  // Python import, not a C# namespace
// using duck._requires_expr_inline;  // Python import, not a C# namespace
// using duck._requires_lines;  // Python import, not a C# namespace
// using duck._template_param_name;  // Python import, not a C# namespace
// using expr._elem_type;  // Python import, not a C# namespace
// using expr._emit_expr;  // Python import, not a C# namespace
// using expr._expr_cpp_type;  // Python import, not a C# namespace
// using infer._infer_return_type;  // Python import, not a C# namespace
// using stmt._emit_block;  // Python import, not a C# namespace
namespace decl_41ee26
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
        // Python __all__ = new List<string> { "_emit_function", "_emit_type" } (export metadata, not a C# member)

        // ---------------------------------------------------------------------------
        // Member/type inference helpers (Python has no declared instance fields)
        // ---------------------------------------------------------------------------
        /// Yield every statement nested inside *stmts*.
        public static System.Collections.Generic.IEnumerable<dynamic> _all_stmts(List<dynamic> stmts)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var st in (stmts || new List<dynamic>()))
            {
                /* (yield st) */ null;
                /* (yield from _all_stmts(st.body)) */ null;
                /* (yield from _all_stmts(st.orelse)) */ null;
            }
        #endif
            throw new System.NotImplementedException("bulk build: _all_stmts");
        }

        public static bool _receiver_field(dynamic expr, string receiver)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return Convert.ToBoolean((((((expr != null) && (expr.kind == "field")) && (expr.target != null)) && (expr.target.kind == "ident")) && ((expr.target.value).ToString() == receiver)));
        #endif
            throw new System.NotImplementedException("bulk build: _receiver_field");
        }

        /// Infer a C++ type for *expr* from local declarations and params.
        public static string _expr_type(dynamic expr, Dictionary<string, string> locals_, Dictionary<string, string> @params, Dictionary<string, string> members)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(expr, vibeir.dynamic))  // cross-module type(s): Expr
            {
                return "";
            }
            var kind = expr.kind;
            if (kind == "literal")
            {
                var value = expr.value;
                if (isinstance(value, @bool))
                {
                    return "bool";
                }
                if (isinstance(value, str))
                {
                    return "std::string";
                }
                if (isinstance(value, @int))
                {
                    return "int";
                }
                if (isinstance(value, @float))
                {
                    return "double";
                }
                return "";
            }
            if (kind == "ident")
            {
                var name = ((expr.value || "")).ToString();
                return (locals_[name] || @params[name]);
            }
            if (kind == "field")
            {
                if (_receiver_field(expr, locals_["__receiver__"]))
                {
                    return members[(expr.value).ToString()];
                }
                return "";
            }
            if (kind == "new")
            {
                value = ((expr.value || "")).ToString();
                if (value == "list")
                {
                    var elem = "";
                    if (expr.args)
                    {
                        elem = _expr_type(expr.args[0], locals_, @params, members);
                    }
                    return ("std::vector<%s>" % (elem || "std::string"));
                }
                if (value == "dict")
                {
                    return "std::map<std::string, std::string>";
                }
                return _NEW_ALIASES[value.ToLower()];
            }
            if (kind == "fstring")
            {
                return "std::string";
            }
            if (kind == "call")
            {
                // ``Task(title, priority)`` is emitted as a plain call; a Capitalised
                // callee is the class being constructed, so use its name as the type.
                var target = expr.target;
                if ((target != null) && (target.kind == "ident"))
                {
                    name = ((target.value || "")).ToString();
                    if (name[/* :1 */ null].isupper())
                    {
                        return name;
                    }
                }
                return "";
            }
            if (kind == "builtin")
            {
                name = ((expr.value || "")).ToString();
                if (System.Linq.Enumerable.Contains<object>(new object[] { "str", "repr", "ascii", "format" }, name))
                {
                    return "std::string";
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "len", "int", "bool" }, name))
                {
                    return "int";
                }
                if (name == "float")
                {
                    return "double";
                }
                if (name == "sum")
                {
                    return "int";
                }
            }
            if (kind == "conditional")
            {
                return _expr_type(expr.data["then"], locals_, @params, members);
            }
            if (kind == "binary")
            {
                var left = _expr_type(expr.left, locals_, @params, members);
                var right = _expr_type(expr.right, locals_, @params, members);
                return ((left || right) || "");
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _expr_type");
        }

        /// Infer an empty local list's element type from later ``.append()`` calls.
        /// 
        /// Python's ``values = []`` carries no element type.  A later
        /// ``values.append(i + n)`` does, so use it when choosing the C++
        /// ``std::vector<T>`` element type (otherwise the vector silently becomes
        /// ``std::vector<std::string>`` and the pushed integers fail to compile).
        public static string _local_append_elem_type(string name, List<dynamic> stmts, Dictionary<string, string> locals_, Dictionary<string, string> @params, Dictionary<string, string> members)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var st in _all_stmts(stmts))
            {
                if (((st.kind != "expr") || (st.expr == null)) || (st.expr.kind != "builtin"))
                {
                    continue;
                }
                var call = st.expr;
                if ((((call.value || "")).ToString() != "append") || !call.args)
                {
                    continue;
                }
                var target = call.target;
                if (((target == null) || (target.kind != "ident")) || (((target.value || "")).ToString() != name))
                {
                    continue;
                }
                var found = _expr_type(call.args[0], locals_, @params, members);
                if (found)
                {
                    return found;
                }
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _local_append_elem_type");
        }

        /// Collect parameter/local-variable C++ types for one function.
        public static Dictionary<string, string> _local_types(dynamic fn, Dictionary<string, string> members = null)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            members = (members || new Dictionary<dynamic, dynamic>());
            Dictionary<string, string> types = new Dictionary<string, string>();
            Dictionary<string, string> @params = new Dictionary<string, string>();
            foreach (var p in (fn.@params || new List<dynamic>()))
            {
                if (p.vtype != null)
                {
                    var mapped = _map_type(p.vtype, /* default */ "");
                    if (mapped && (mapped != "auto"))
                    {
                        @params[p.name] = mapped;
                        types[p.name] = mapped;
                    }
                }
            }
            types["__receiver__"] = (fn.receiver || "self");
            // Register loop variables first so an empty list's later
            // ``.append(loop_var + ...)`` can be typed against them.
            foreach (var st in _all_stmts(fn.body))
            {
                if (st.kind == "for")
                {
                    var element = _elem_type(_expr_type(st.expr, types, @params, members));
                    if (element)
                    {
                        types[st.name] = element;
                    }
                }
            }
            foreach (var st in _all_stmts(fn.body))
            {
                if (st.kind == "var")
                {
                    if (st.vtype != null)
                    {
                        mapped = _map_type(st.vtype, /* default */ "");
                        if (mapped && (mapped != "auto"))
                        {
                            types[st.name] = mapped;
                            continue;
                        }
                    }
                    if ((st.expr != null) && !(/* membership helper: types */ false))
                    {
                        var inferred = _expr_type(st.expr, types, @params, members);
                        var empty_list = (((getattr(st.expr, "kind", "") == "new") && (((getattr(st.expr, "value", "") || "")).ToString().ToLower() == "list")) && !(getattr(st.expr, "args", null) || new List<dynamic>()));
                        if (empty_list)
                        {
                            // _expr_type() defaults an empty list to vector<string>;
                            // a later .append() is a much better element-type hint.
                            var elem = _local_append_elem_type(st.name, fn.body, types, @params, members);
                            if (elem)
                            {
                                inferred = ("std::vector<%s>" % elem);
                            }
                        }
                        if (inferred)
                        {
                            types[st.name] = inferred;
                        }
                    }
                }
            }
            return types;
        #endif
            throw new System.NotImplementedException("bulk build: _local_types");
        }

        /// Find the element type of a list field from ``.append(...)`` usage.
        public static string _append_elem_type(dynamic td, string field_name, string receiver, Dictionary<string, string> members)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var method in (td.methods || new List<dynamic>()))
            {
                var recv = (method.receiver || receiver);
                var locals_ = _local_types(method, members);
                var @params = /* {p.name: _map_type(p.vtype, default='') for p in method.params or [] if p.vtype is not None} */ null;
                foreach (var st in _all_stmts(method.body))
                {
                    var call = st.expr;
                    if (((st.kind != "expr") || (call == null)) || (call.kind != "builtin"))
                    {
                        continue;
                    }
                    if ((call.value != "append") || !call.args)
                    {
                        continue;
                    }
                    if (_receiver_field(call.target, recv) && ((call.target.value).ToString() == field_name))
                    {
                        var found = _expr_type(call.args[0], locals_, @params, members);
                        if (found)
                        {
                            return found;
                        }
                    }
                }
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _append_elem_type");
        }

        /// Infer instance-field types from class annotations and __init__.
        public static Dictionary<string, string> _infer_member_types(dynamic td)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            Dictionary<string, string> members = new Dictionary<string, string>();
            foreach (var f in (td.fields || new List<dynamic>()))
            {
                var fname = ((_m_get(f, "name", "") || "")).ToString();
                if (fname.Length == 0)
                {
                    continue;
                }
                var vt = _m_get(f, "vtype", null);
                var @default = _m_get(f, "default", null);
                if (vt != null)
                {
                    var mapped = _map_type(vt, /* default */ "");
                    if (mapped && (mapped != "auto"))
                    {
                        members[fname] = mapped;
                    }
                    // A class-level value may arrive without an annotation; its
                    // initializer still determines the emitted member type.
                } else {
                    if (@default != null)
                    {
                        var inferred = _expr_cpp_type(@default);
                        if (inferred && (inferred != "auto"))
                        {
                            members[fname] = inferred;
                        }
                    }
                }
            }
            foreach (var method in (td.methods || new List<dynamic>()))
            {
                if (!method.is_constructor)
                {
                    continue;
                }
                var receiver = (method.receiver || "self");
                var @params = /* {p.name: _map_type(p.vtype, default='') for p in method.params or [] if p.vtype is not None} */ null;
                var locals_ = _local_types(method, members);
                foreach (var st in _all_stmts(method.body))
                {
                    if ((st.kind != "assign") || !_receiver_field(st.target, receiver))
                    {
                        continue;
                    }
                    var name = (st.target.value).ToString();
                    inferred = "";
                    if (st.expr != null)
                    {
                        if ((st.expr.kind == "new") && (((st.expr.value || "")).ToString() == "list"))
                        {
                            var elem = "";
                            if (st.expr.args)
                            {
                                elem = _expr_type(st.expr.args[0], locals_, @params, members);
                            }
                            if (elem.Length == 0)
                            {
                                elem = _append_elem_type(td, name, receiver, members);
                            }
                            inferred = ("std::vector<%s>" % (elem || "std::string"));
                        } else {
                            inferred = _expr_type(st.expr, locals_, @params, members);
                        }
                    }
                    if (inferred)
                    {
                        members[name] = inferred;
                    }
                }
            }
            return members;
        #endif
            throw new System.NotImplementedException("bulk build: _infer_member_types");
        }

        // ---------------------------------------------------------------------------
        // Function emission
        // ---------------------------------------------------------------------------
        // duck type: member_types, class_name
        public static List<string> _emit_function(dynamic fn, int level = 0, dynamic ctx = null, string class_name = "")  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            // The synthetic top-level container named "main" and a genuine is_entry
            // function are the program entry point: C++ needs `int main()` returning a
            // status code.  Other (including void) functions are left untouched.
            var is_entry = (Convert.ToBoolean(fn.is_entry) || (fn.is_top_level && ((fn.name).ToString() == "main")));
            var member_types = ((ctx && ctx.member_types)) ? (ctx.member_types) : (new Dictionary<dynamic, dynamic>());
            var receiver = (getattr(fn, "receiver", "") || "");
            var known_protocols = (ctx) ? ((getattr(ctx, "protocol_names", null) || set())) : (set());
            // A duck-typed parameter becomes a constrained template parameter.  A
            // known protocol uses its generated C++20 concept; an inferred structural
            // type (name "any") uses an inline requires-expression over its members.
            List<string> template_entries = new List<string>();
            List<string> duck_constraints = new List<string>();
            Dictionary<string, string> duck_params = new Dictionary<string, string>();
            foreach (var p in (fn.@params || new List<dynamic>()))
            {
                if (receiver && ((p.name).ToString() == receiver))
                {
                    continue;
                }
                if (!_is_duck(p.vtype))
                {
                    continue;
                }
                var tname = _template_param_name(duck_params.Count);
                duck_params[(p.name).ToString()] = tname;
                var concept = _protocol_name(p.vtype.name);
                if (concept && ((known_protocols.Contains(concept)) || known_protocols.Count == 0))
                {
                    template_entries.Add(("%s %s" % (concept, tname)));
                } else {
                    template_entries.Add(("typename %s" % tname));
                    duck_constraints.Add(_requires_expr_inline((getattr(p.vtype, "members", null) || new List<dynamic>()), tname));
                }
            }
            var local_types = _local_types(fn, member_types);
            var fn_ctx = with_ctx(ctx, /* receiver */ receiver, /* function */ fn, /* class_name */ (class_name || (ctx) ? (ctx.class_name) : ("")), /* level */ (level + 1), /* types */ local_types, /* member_types */ member_types, /* expected_type */ "", /* duck_params */ duck_params);
            // The lightweight _expr_type() inference used by _local_types() does not
            // understand comprehensions, sorted(), dict literals or min()/max().
            // Type those locals with the full expression helper so downstream member
            // access (``item.count``), indexing (``counts[0]``) and f-string
            // interpolation know the real element type instead of silently using auto.
            foreach (var st in _all_stmts(fn.body))
            {
                if (((st.kind == "var") && (st.expr != null)) && !(local_types.ContainsKey(st.name)))
                {
                    var inferred = _expr_cpp_type(st.expr, fn_ctx);
                    if (inferred && (inferred != "auto"))
                    {
                        local_types[st.name] = inferred;
                    }
                }
            }
            List<string> @params = new List<string>();
            foreach (var p in (fn.@params || new List<dynamic>()))
            {
                if (receiver && ((p.name).ToString() == receiver))
                {
                    continue;  // methods skip the implicit first parameter
                }
                var param_name = (p.name).ToString();
                if (/* membership helper: duck_params */ false)
                {
                    var text = ("%s %s" % (duck_params[param_name], p.name));
                } else {
                    text = ("%s %s" % (_map_type(p.vtype), p.name));
                }
                if (p.@default != null)
                {
                    text = (text + (" = %s" % _emit_expr(p.@default, fn_ctx)));
                }
                @params.Add(text);
            }
            var param_text = string.Join(", ", @params);
            var dynamic_params = (fn.@params || new List<dynamic>()).Where(p => _is_dynamic(p.vtype) && ((p.name).ToString() != receiver)).Select(p => (p.name).ToString()).ToList();
            // An unannotated function must not silently become ``void`` when its body
            // actually returns a value.  Inference is deliberately conservative and is
            // never applied to declared return types (including a genuine ``void``) or
            // to the synthetic ``int main()`` handled above.
            var inferred_return = (fn.return_type == null);
            var needs_auto_note = false;
            if (inferred_return)
            {
                (ret, needs_auto_note) = _infer_return_type(fn, fn_ctx);
            } else {
                var ret = _map_type(fn.return_type, /* default */ "void");
            }
            if (is_entry)
            {
                var header = ("%sint main(%s) {" % (pad, param_text));
            } else {
                if (fn.is_constructor && class_name)
                {
                    header = ("%s%s(%s) {" % (pad, class_name, param_text));
                } else {
                    if (fn.is_stringify)
                    {
                        header = ("%sstd::string to_string() const {" % pad);
                    } else {
                        header = ("%s%s %s(%s) {" % (pad, ret, fn.name, param_text));
                    }
                }
            }
            var inline = _comment_group(fn.comments, "inline").Select(c => _inline_comment(c)).ToList();
            if (inline)
            {
                header = (header + (" " + string.Join(" ", inline)));
            }
            var body_lines = _emit_block(fn.body, (level + 1), fn_ctx);
            if (is_entry)
            {
                var last = (fn.body) ? (fn.body[-1]) : (null);
                var has_trailing_return = (((last != null) && (last.kind == "return")) && (last.expr != null));
                if (!has_trailing_return)
                {
                    body_lines.Add(("%sreturn 0;" % (INDENT * (level + 1))));
                }
            }
            var lines = _standalone_comments(fn.comments, "before", level);
            if ((((inferred_return && needs_auto_note) && !is_entry) && !fn.is_constructor) && !fn.is_stringify)
            {
                lines.Add(("%s// return type inferred as auto (expression type unknown)" % pad));
            }
            if (template_entries)
            {
                lines.Add(("%stemplate<%s>" % (pad, string.Join(", ", template_entries))));
                if (duck_constraints)
                {
                    lines.Add(("%srequires %s" % (pad, string.Join(" && ", duck_constraints))));
                }
            }
            foreach (var name in dynamic_params)
            {
                lines.Add(("%s// %s: dynamic value (std::any, unconstrained)" % (pad, name)));
            }
            if (_is_dynamic(fn.return_type))
            {
                lines.Add(("%s// return: dynamic value (std::any, unconstrained)" % pad));
            }
            lines.Add(header);
            lines.AddRange(body_lines);
            lines.Add(("%s}" % pad));
            lines.AddRange(_standalone_comments(fn.comments, "after", level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_function");
        }

        // ---------------------------------------------------------------------------
        // Type declaration emission
        // ---------------------------------------------------------------------------
        public static List<string> _emit_type(dynamic td, int level = 0, dynamic ctx = null)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            var inner = (INDENT * (level + 1));
            var lines = _standalone_comments(td.comments, "before", level);
            var inline = _comment_group(td.comments, "inline").Select(c => _inline_comment(c)).ToList();
            if (td.kind == "enum")
            {
                var header = ("%senum %s {" % (pad, td.name));
                if (inline)
                {
                    header = (header + (" " + string.Join(" ", inline)));
                }
                lines.Add(header);
                var fields = (td.fields || new List<dynamic>());
                foreach (var i_f in enumerate(fields))
                {
                    var comma = ((i < (fields.Count - 1))) ? (",") : ("");
                    lines.Add(("%s%s%s" % (inner, f.name, comma)));
                }
                lines.Add(("%s};" % pad));
                lines.AddRange(_standalone_comments(td.comments, "after", level));
                return lines;
            }
            if (td.kind == "protocol")
            {
                // A protocol is a structural contract, not a class: emit a C++20
                // concept whose requires-expression lists the required members.
                var concept_lines = _requires_lines(_decl_members(td), pad, "T", "t", /* prefix */ ("concept %s = " % td.name));
                if (inline)
                {
                    concept_lines[0] = (concept_lines[0] + (" " + string.Join(" ", inline)));
                }
                lines.Add(("%stemplate<typename T>" % pad));
                lines.AddRange(concept_lines);
                lines.AddRange(_standalone_comments(td.comments, "after", level));
                return lines;
            }
            var keyword = ((System.Linq.Enumerable.Contains<object>(new object[] { "struct", "record" }, td.kind))) ? ("struct") : ("class");
            // Python has no visibility modifiers: expose the members so generated
            // classes are usable from main().
            var default_visibility = "public";
            header = ("%s%s %s {" % (pad, keyword, td.name));
            if (inline)
            {
                header = (header + (" " + string.Join(" ", inline)));
            }
            lines.Add(header);
            var member_types = _infer_member_types(td);
            var type_ctx = with_ctx(ctx, /* class_name */ td.name, /* member_types */ member_types);
            var current_visibility = null;
            // def ensure_visibility(vis: str) -> None:
            //     nonlocal current_visibility
            //     if vis != current_visibility:
            //         lines.append('%s%s:' % (inner, vis))
            //         current_visibility = vis
            var member_pad = (inner + INDENT);
            // def initializer(field, mapped: str) -> str:
            //     """Native ``= value`` clause for a class-level field default."""
            //     default = _m_get(field, 'default', None)
            //     if default is None:
            //         return ''
            //     child = with_ctx(type_ctx, level=level + 2, expected_type=mapped)
            //     text = _emit_expr(default, child)
            //     return ' = ' + text if text else ''
            var declared = set();
            foreach (var f in (td.fields || new List<dynamic>()))
            {
                if (_is_decl_member(f) && _m_get(f, "is_method", false))
                {
                    continue;
                }
                var fname = ((_m_get(f, "name", "") || "")).ToString();
                if (fname.Length == 0 || (declared.Contains(fname)))
                {
                    continue;
                }
                var vis = ((_m_get(f, "visibility", null) || default_visibility)).ToString();
                ensure_visibility(vis);
                var vt = _m_get(f, "vtype", null);
                var mapped = ((vt != null)) ? (_map_type(vt, /* default */ "")) : ("");
                var value = initializer(f, mapped);
                if (_is_duck(vt))
                {
                    // No nominal type exists for an inferred structural contract.
                    var names = _member_names((_m_get(vt, "members", null) || new List<dynamic>()));
                    var note = (names) ? ((" // duck field: " + string.Join(", ", names))) : (" // duck field");
                    lines.Add(("%sstd::any %s%s;%s" % (member_pad, fname, value, note)));
                } else {
                    if (_is_dynamic(vt))
                    {
                        lines.Add(("%sstd::any %s%s; // dynamic value (unconstrained)" % (member_pad, fname, value)));
                    } else {
                        lines.Add(("%s%s %s%s;" % (member_pad, (mapped || "std::string"), fname, value)));
                    }
                }
                declared.Add(fname);
            }
            foreach (var member in _iter_decl_members(td))
            {
                if (_m_get(member, "is_method", false))
                {
                    continue;
                }
                fname = ((_m_get(member, "name", "") || "")).ToString();
                if (fname.Length == 0 || (declared.Contains(fname)))
                {
                    continue;
                }
                ensure_visibility(default_visibility);
                vt = _m_get(member, "vtype", null);
                mapped = ((vt != null)) ? (_map_type(vt, /* default */ "")) : ("");
                lines.Add(("%s%s %s%s;" % (member_pad, (mapped || "std::string"), fname, initializer(member, mapped))));
                declared.Add(fname);
            }
            foreach (var name_mapped in member_types)
            {
                if (declared.Contains(name))
                {
                    continue;
                }
                ensure_visibility(default_visibility);
                lines.Add(("%s%s %s;" % (member_pad, mapped, name)));
                declared.Add(name);
            }
            foreach (var method in (td.methods || new List<dynamic>()))
            {
                if (_is_decl_member(method))
                {
                    continue;  // structural metadata, not an emitted C++ method
                }
                vis = ((_m_get(method, "visibility", null) || default_visibility)).ToString();
                ensure_visibility(vis);
                lines.AddRange(_emit_function(method, (level + 2), type_ctx, td.name));
            }
            lines.Add(("%s};" % pad));
            lines.AddRange(_standalone_comments(td.comments, "after", level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_type");
        }
    }
}

