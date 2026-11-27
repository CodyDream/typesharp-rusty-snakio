/// Function and type-declaration handling for the C# backend.
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using expr._after;  // Python import, not a C# namespace
// using expr._before;  // Python import, not a C# namespace
// using expr._canon;  // Python import, not a C# namespace
// using expr._context;  // Python import, not a C# namespace
// using expr._cs_name;  // Python import, not a C# namespace
// using expr._cs_type;  // Python import, not a C# namespace
// using expr._duck_member_summary;  // Python import, not a C# namespace
// using expr._infer_vtype;  // Python import, not a C# namespace
// using expr._inline_suffix;  // Python import, not a C# namespace
// using expr._indent;  // Python import, not a C# namespace
// using expr._interface_cs_name;  // Python import, not a C# namespace
// using expr._match_protocol;  // Python import, not a C# namespace
// using expr._member_pair;  // Python import, not a C# namespace
// using expr._protocol_attributes;  // Python import, not a C# namespace
// using expr._protocol_methods;  // Python import, not a C# namespace
// using expr._protocol_registry;  // Python import, not a C# namespace
// using expr._synthesized_fields;  // Python import, not a C# namespace
// using expr._vtype_from_data;  // Python import, not a C# namespace
// using expr.expr;  // Python import, not a C# namespace
// using stmt.block;  // Python import, not a C# namespace
namespace decl_cc3397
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
        /// A nominal VType used purely as an inference hint.
        public static dynamic _hint_vtype(string name)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return vibeir.dynamic(/* name */ name, /* original */ name);  // cross-module type(s): VType
        #endif
            throw new System.NotImplementedException("bulk build: _hint_vtype");
        }

        /// True for typechecks and boolean/comparison chains.
        public static bool _is_bool_expr(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(node, vibeir.dynamic))  // cross-module type(s): Expr
            {
                return false;
            }
            var kind = ((getattr(node, "kind", "") || "")).ToString();
            if (kind == "typecheck")
            {
                return true;
            }
            var op = ((getattr(node, "op", "") || "")).ToString().Trim().ToLower();
            if (kind == "unary")
            {
                return (System.Linq.Enumerable.Contains<object>(new object[] { "not", "!" }, op));
            }
            if (kind == "binary")
            {
                if (/* membership helper: _BOOL_BINARY_OPS */ false)
                {
                    return true;
                }
                if (/* membership helper: _LOGICAL_OPS */ false)
                {
                    return (_is_bool_expr(node.left) || _is_bool_expr(node.right));
                }
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _is_bool_expr");
        }

        /// Yield expressions of value-returning returns in *stmts*.
        /// 
        /// Nested if/loop/block bodies are included.  Inner function/class
        /// definitions are not: a ``return`` inside them belongs to another method.
        public static void _value_return_exprs(List<dynamic> stmts)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var stmt in (stmts || new List<dynamic>()))
            {
                if (!isinstance(stmt, vibeir.dynamic))  // cross-module type(s): Stmt
                {
                    continue;
                }
                var kind = ((getattr(stmt, "kind", "") || "")).ToString().ToLower();
                if (/* membership helper: _NESTED_DEF_KINDS */ false)
                {
                    continue;
                }
                if (((getattr(stmt, "raw", "") || "")).ToString().TrimStart().StartsWith(("def ", "async def ", "class ")))
                {
                    continue;
                }
                if ((kind == "return") && (getattr(stmt, "expr", null) != null))
                {
                    /* (yield stmt.expr) */ null;
                }
                foreach (var attr in ("body", "orelse"))
                {
                    var child = getattr(stmt, attr, null);
                    if (isinstance(child, list))
                    {
                        /* (yield from _value_return_exprs(child)) */ null;
                    }
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _value_return_exprs");
        }

        /// Void/dynamic hints must not override a concrete inferred type.
        public static bool _is_unknown_vtype(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (vtype == null)
            {
                return true;
            }
            if (((getattr(vtype, "kind", "") || "nominal")).ToString().ToLower() == "dynamic")
            {
                return true;
            }
            return (System.Linq.Enumerable.Contains<object>(new object[] { "void", "any" }, _canon(vtype)));
        #endif
            throw new System.NotImplementedException("bulk build: _is_unknown_vtype");
        }

        /// Combine several returns; concrete types win over unknown ones.
        public static dynamic _merge_inferred(dynamic first, dynamic second)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (first == null)
            {
                return second;
            }
            if (second == null)
            {
                return first;
            }
            if (_is_unknown_vtype(second))
            {
                return first;
            }
            if (_is_unknown_vtype(first))
            {
                return second;
            }
            if (_canon(first) == _canon(second))
            {
                return first;
            }
            // Conflicting concrete types cannot both satisfy C#; dynamic accepts both.
            return vibeir.dynamic_type();
        #endif
            throw new System.NotImplementedException("bulk build: _merge_inferred");
        }

        public static dynamic _member_return_type(object member)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(member, vibeir.dynamic))  // cross-module type(s): Member
            {
                return member.return_type;
            }
            if (isinstance(member, dict))
            {
                return _vtype_from_data(member["return_type"]);
            }
            return getattr(member, "return_type", null);
        #endif
            throw new System.NotImplementedException("bulk build: _member_return_type");
        }

        public static dynamic _receiver_vtype(object ctx, Dictionary<string, dynamic> local_vars, dynamic receiver)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (receiver == null)
            {
                return null;
            }
            if (((getattr(receiver, "kind", "") || "")).ToString() == "ident")
            {
                var name = ((getattr(receiver, "value", "") || "")).ToString();
                if (local_vars.ContainsKey(name))
                {
                    return local_vars[name];
                }
                var c = _context(ctx);
                return ((c != null)) ? (c.vars[name]) : (null);
            }
            return _infer_vtype(ctx, receiver);
        #endif
            throw new System.NotImplementedException("bulk build: _receiver_vtype");
        }

        /// Return type of ``receiver.method(...)`` for a duck-typed receiver.
        public static dynamic _duck_method_return(object ctx, Dictionary<string, dynamic> local_vars, dynamic node)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = getattr(node, "target", null);
            if ((target == null) || (((getattr(target, "kind", "") || "")).ToString() != "field"))
            {
                return null;
            }
            var name = ((getattr(target, "value", "") || "")).ToString();
            if (name.Length == 0)
            {
                return null;
            }
            var vtype = _receiver_vtype(ctx, local_vars, getattr(target, "target", null));
            if ((vtype == null) || (((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower() != "duck"))
            {
                return null;
            }
            // A member inferred from the call site has no return annotation; prefer it
            // when one is present, then consult the matching protocol's signature.
            foreach (var member in (getattr(vtype, "members", null) || new List<dynamic>()))
            {
                (member_name, is_method) = _member_pair(member);
                if ((member_name == name) && is_method)
                {
                    var inferred = _member_return_type(member);
                    if (inferred != null)
                    {
                        return inferred;
                    }
                }
            }
            var protocol = _match_protocol(vtype, ctx);
            if (protocol != null)
            {
                foreach (var method in (protocol.td.methods || new List<dynamic>()))
                {
                    if (((method.name).ToString() == name) && (method.return_type != null))
                    {
                        return method.return_type;
                    }
                }
            }
            var c = _context(ctx);
            if (c != null)
            {
                var method = c.methods[name];
                if ((method != null) && (method.return_type != null))
                {
                    return method.return_type;
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _duck_method_return");
        }

        public static dynamic _infer_expr_return_vtype(object ctx, Dictionary<string, dynamic> local_vars, dynamic node)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(node, vibeir.dynamic))  // cross-module type(s): Expr
            {
                return null;
            }
            var kind = ((getattr(node, "kind", "") || "")).ToString();
            if ((kind == "typecheck") || _is_bool_expr(node))
            {
                return _hint_vtype("bool");
            }
            if (getattr(node, "vtype", null) != null)
            {
                return node.vtype;
            }
            if (kind == "call")
            {
                var inferred = _duck_method_return(ctx, local_vars, node);
                return ((inferred != null)) ? (inferred) : (_infer_vtype(ctx, node));
            }
            if (kind == "literal")
            {
                var value = getattr(node, "value", null);
                if (isinstance(value, @bool))
                {
                    return _hint_vtype("bool");
                }
                if (isinstance(value, @int))
                {
                    return _hint_vtype("int");
                }
                if (isinstance(value, @float))
                {
                    return _hint_vtype("float");
                }
                if (isinstance(value, str))
                {
                    return _hint_vtype("str");
                }
                if (value == null)
                {
                    return _hint_vtype("none");
                }
                return null;
            }
            if (kind == "fstring")
            {
                return _hint_vtype("str");
            }
            if (kind == "conditional")
            {
                var data = (getattr(node, "data", null) || new Dictionary<dynamic, dynamic>());
                var then = _infer_expr_return_vtype(ctx, local_vars, data["then"]);
                var other = _infer_expr_return_vtype(ctx, local_vars, data["else"]);
                return _merge_inferred(then, other);
            }
            return _infer_vtype(ctx, node);
        #endif
            throw new System.NotImplementedException("bulk build: _infer_expr_return_vtype");
        }

        /// Infer a C# return type from unannotated value-returning statements.
        public static dynamic _infer_return_vtype(object ctx, dynamic fn)  // cross-module type(s): Function, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            Dictionary<string, dynamic> local_vars = /* {str(p.name): p.vtype for p in fn.params or [] if p.name is not None} */ null;  // cross-module type(s): VType
            dynamic inferred = null;  // cross-module type(s): VType
            foreach (var node in _value_return_exprs(fn.body))
            {
                var candidate = _infer_expr_return_vtype(ctx, local_vars, node);
                if (candidate == null)
                {
                    candidate = vibeir.dynamic_type();
                }
                inferred = _merge_inferred(inferred, candidate);
            }
            return inferred;
        #endif
            throw new System.NotImplementedException("bulk build: _infer_return_vtype");
        }

        /// Declared parameters without the implicit Python receiver.
        public static List<dynamic> _method_signature_params(dynamic fn)  // cross-module type(s): Function, Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var receiver = ((getattr(fn, "receiver", "") || "")).ToString();
            return (fn.@params || new List<dynamic>()).Where(p => !(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (p.name).ToString())) && ((p.name).ToString() != receiver)).Select(p => p).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _method_signature_params");
        }

        /// Interfaces a concrete type satisfies structurally.
        /// 
        /// Python Protocols describe intent but no inheritance; a generic method
        /// bounded by the generated C# interface can only be called with a type that
        /// actually implements it, so the emitting class must list the interface in
        /// its base list.  Only exact member-name and signature matches are accepted.
        public static List<string> _implemented_protocols(object ctx, dynamic td, List<dynamic> fields)  // cross-module type(s): Param, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var protocols = _protocol_registry(ctx);
            if (!protocols || (((getattr(td, "kind", "class") || "class")).ToString().ToLower() == "protocol"))
            {
                return new List<dynamic>();
            }
            var methods = /* {str(m.name): m for m in td.methods or []} */ null;
            var field_names = fields.Select(f => (f.name).ToString()).ToList();
            var field_types = /* {str(f.name): f.vtype for f in fields} */ null;
            List<string> @out = new List<string>();
            foreach (var protocol in protocols)
            {
                if (protocol.td == td)
                {
                    continue;
                }
                if (!(protocol.method_names <= set(methods)))
                {
                    continue;
                }
                if (!(protocol.property_names <= field_names))
                {
                    continue;
                }
                var compatible = true;
                foreach (var method in _protocol_methods(protocol.td))
                {
                    var impl = methods[(method.name).ToString()];
                    if ((/* membership helper: (impl.visibility || "").ToLower() */ false) || impl.is_constructor)
                    {
                        compatible = false;
                        break;
                    }
                    if (_method_signature_params(method).Count != _method_signature_params(impl).Count)
                    {
                        compatible = false;
                        break;
                    }
                    (want, have) = (method.return_type, impl.return_type);
                    if ((have == null) && !impl.is_stringify)
                    {
                        var have = _infer_return_vtype(ctx, impl);
                    }
                    if ((want != null) && ((have == null) || (_canon(want) != _canon(have))))
                    {
                        compatible = false;
                        break;
                    }
                }
                foreach (var name_want in protocol.property_types)
                {
                    have = field_types[name];
                    if ((want != null) && ((have == null) || (_canon(want) != _canon(have))))
                    {
                        compatible = false;
                        break;
                    }
                }
                if (compatible)
                {
                    @out.Add(protocol.cs_name);
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _implemented_protocols");
        }

        public static List<string> function(object ctx, dynamic fn, int level, bool force_static = false, bool declaration_only = false, bool in_type = false)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (fn.comments || new List<dynamic>());
            var lines = _before(comments, level);
            var ind = _indent(level);
            var visibility = (fn.visibility || "").ToLower();
            var c = _context(ctx);
            var receiver = (fn.receiver || "");
            if ((!receiver && in_type) && (fn.@params || new List<dynamic>()))
            {
                if (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (fn.@params[0].name).ToString()))
                {
                    receiver = (fn.@params[0].name).ToString();
                }
            }
            // The synthetic top-level container named "main" is the C# entry
            // point, which must be spelled exactly `public static void Main()`.
            var is_entry = (Convert.ToBoolean(fn.is_entry) || (Convert.ToBoolean(fn.is_top_level) && ((fn.name).ToString() == "main")));
            var is_ctor = (in_type && Convert.ToBoolean(fn.is_constructor));
            var is_stringify = (in_type && Convert.ToBoolean(fn.is_stringify));
            if (is_entry)
            {
                var access = "public";
            } else {
                if (is_ctor || is_stringify)
                {
                    access = "public";
                } else {
                    if (/* membership helper: visibility */ false)
                    {
                        access = "private";
                    } else {
                        if (/* membership helper: visibility */ false)
                        {
                            access = "protected";
                        } else {
                            if (/* membership helper: visibility */ false)
                            {
                                access = "internal";
                            } else {
                                access = "public";
                            }
                        }
                    }
                }
            }
            var modifiers = new List<string> { access };
            if ((is_entry || force_static) || (/* membership helper: visibility */ false))
            {
                modifiers.Add("static");
            }
            if (fn.is_async && !is_entry)
            {
                modifiers.Add("async");
            }
            if (is_stringify)
            {
                modifiers.Add("override");
            }
            if (is_entry)
            {
                var ret = "void";
                // Unannotated functions default to void in the IR; when the body
                // actually returns a value, infer a usable C# type instead.
            } else {
                if (is_ctor)
                {
                    ret = "";
                } else {
                    if (is_stringify)
                    {
                        ret = "string";
                    } else {
                        var return_vtype = fn.return_type;
                        if (return_vtype == null)
                        {
                            return_vtype = _infer_return_vtype(c, fn);
                        }
                        ret = _cs_type(return_vtype, /* fallback */ "void", /* ctx */ c);
                    }
                }
            }
            if (is_entry)
            {
                var emitted_name = "Main";
            } else {
                if (is_ctor)
                {
                    var td = (c) ? (c.current_type) : (null);
                    emitted_name = ((td != null)) ? (_cs_name(td.name)) : (_cs_name((fn.name).ToString().TrimStart("_")));
                } else {
                    if (is_stringify)
                    {
                        emitted_name = "ToString";
                    } else {
                        emitted_name = _cs_name(fn.name);
                    }
                }
            }
            List<string> @params = new List<string>();
            List<string> type_params = new List<string>();
            List<string> constraints = new List<string>();
            List<string> duck_notes = new List<string>();
            foreach (var p in (fn.@params || new List<dynamic>()))
            {
                if (receiver && ((p.name).ToString() == receiver))
                {
                    continue;
                }
                if ((System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (p.name).ToString())) && in_type)
                {
                    continue;
                }
                var vtype = p.vtype;
                var kind = ((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower();
                var spelling_type = _cs_type(vtype, /* ctx */ c);
                if ((kind == "duck") && !is_entry)
                {
                    var protocol = _match_protocol(vtype, c);
                    if (protocol != null)
                    {
                        // Native structural form: a generic method bounded by the
                        // interface generated from the matching protocol.
                        var index = type_params.Count;
                        var tparam = ((index == 0)) ? ("T") : (("T%d" % (index + 1)));
                        type_params.Add(tparam);
                        constraints.Add(("where %s : %s" % (tparam, protocol.cs_name)));
                        spelling_type = tparam;
                    } else {
                        duck_notes.Add(("// duck type: %s" % _duck_member_summary(vtype)));
                    }
                }
                var spelling = ("%s %s" % (spelling_type, _cs_name(p.name)));
                if (p.@default != null)
                {
                    spelling = (spelling + (" = " + expr(ctx, p.@default)));
                }
                @params.Add(spelling);
            }
            lines.AddRange(duck_notes.Select(note => (ind + note)));
            var head = string.Join(" ", modifiers);
            var type_suffix = (type_params) ? (("<%s>" % string.Join(", ", type_params))) : ("");
            var tail = (constraints) ? ((" " + string.Join(" ", constraints))) : ("");
            var signature = ("%s%s %s%s%s(%s)%s" % (ind, head, (ret) ? ((ret + " ")) : (""), emitted_name, type_suffix, string.Join(", ", @params), tail));
            if (declaration_only)
            {
                lines.Add(((signature + ";") + _inline_suffix(comments)));
            } else {
                lines.Add((signature + _inline_suffix(comments)));
                lines.Add(("%s{" % ind));
                var saved_fn = (c) ? (getattr(c, "current_fn", null)) : (null);
                var saved_vars = (c) ? (dict((getattr(c, "vars", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()))) : (new Dictionary<dynamic, dynamic>());
                if (c != null)
                {
                    c.current_fn = fn;
                    foreach (var p in (fn.@params || new List<dynamic>()))
                    {
                        if ((p.name != receiver) && !(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (p.name).ToString())))
                        {
                            c.vars[(p.name).ToString()] = p.vtype;
                        }
                    }
                }
                lines.AddRange(block(ctx, fn.body, (level + 1)));
                if (c != null)
                {
                    c.current_fn = saved_fn;
                    c.vars = saved_vars;
                }
                lines.Add(("%s}" % ind));
            }
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: function");
        }

        public static List<string> _enum_decl(dynamic td, int level)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (td.comments || new List<dynamic>());
            var ind = _indent(level);
            var lines = _before(comments, level);
            lines.Add(("%spublic enum %s%s" % (ind, _cs_name(td.name), _inline_suffix(comments))));
            lines.Add(("%s{" % ind));
            foreach (var field in (td.fields || new List<dynamic>()))
            {
                lines.Add(("%s    %s," % (ind, _cs_name(field.name))));
            }
            lines.Add(("%s}" % ind));
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _enum_decl");
        }

        public static List<string> _interface_decl(object ctx, dynamic td, int level)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (td.comments || new List<dynamic>());
            var ind = _indent(level);
            var lines = _before(comments, level);
            lines.Add(("%spublic interface %s%s" % (ind, _cs_name(td.name), _inline_suffix(comments))));
            lines.Add(("%s{" % ind));
            foreach (var name_vtype in _protocol_attributes(td))
            {
                lines.Add(("%s    %s %s { get; set; }" % (ind, _cs_type(vtype, /* ctx */ _context(ctx)), _cs_name(name))));
            }
            foreach (var method in _protocol_methods(td))
            {
                lines.AddRange(function(ctx, method, (level + 1), /* declaration_only */ true));
            }
            lines.Add(("%s}" % ind));
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _interface_decl");
        }

        /// Render a structural ``protocol`` as a native C# interface.
        /// 
        /// Only signatures are emitted: method bodies and Python-only decorator/base
        /// comments are deliberately dropped.
        public static List<string> _protocol_decl(object ctx, dynamic td, int level)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (td.comments || new List<dynamic>()).Where(c => ((c.text || "")).ToString().Trim().StartsWith("@").Length == 0 && !(((c.text || "")).ToString().Trim().ToLower().StartsWith("extends ") && (((c.text || "")).ToString().ToLower().Contains("protocol")))).Select(c => c).ToList();
            var ind = _indent(level);
            var lines = _before(comments, level);
            lines.Add(("%spublic interface %s%s" % (ind, _interface_cs_name(td.name), _inline_suffix(comments))));
            lines.Add(("%s{" % ind));
            var c = _context(ctx);
            var saved_type = (c) ? (getattr(c, "current_type", null)) : (null);
            var saved_fields = (c) ? (dict((getattr(c, "fields", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()))) : (new Dictionary<dynamic, dynamic>());
            if (c != null)
            {
                c.current_type = td;
                c.fields = /* {str(f.name): f.vtype for f in td.fields or []} */ null;
            }
            // Annotated attributes become interface properties (accessors, no bodies).
            foreach (var name_vtype in _protocol_attributes(td))
            {
                lines.Add(("%s    %s %s { get; set; }" % (ind, _cs_type(vtype, /* ctx */ c), _cs_name(name))));
            }
            var member_indent = _indent((level + 1));
            foreach (var method in _protocol_methods(td))
            {
                var rendered = function(ctx, method, (level + 1), /* declaration_only */ true, /* in_type */ true);
                // Interface members are public by definition; older C# compilers do
                // not accept an explicit access modifier here.
                lines.AddRange(rendered.Select(line => (line.StartsWith((member_indent + "public "))) ? ((member_indent + line[/* len(member_indent) + len('public '): */ null])) : (line)));
            }
            if (c != null)
            {
                c.current_type = saved_type;
                c.fields = saved_fields;
            }
            lines.Add(("%s}" % ind));
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_decl");
        }

        public static List<string> _class_decl(object ctx, dynamic td, int level, string keyword)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (td.comments || new List<dynamic>());
            var ind = _indent(level);
            var lines = _before(comments, level);
            var fields = _synthesized_fields(td);
            var interfaces = _implemented_protocols(ctx, td, fields);
            var base_suffix = (interfaces) ? ((" : " + string.Join(", ", interfaces))) : ("");
            lines.Add(("%spublic %s %s%s%s" % (ind, keyword, _cs_name(td.name), base_suffix, _inline_suffix(comments))));
            lines.Add(("%s{" % ind));
            // A C# field cannot implement an interface property: members required by
            // an implemented protocol must be emitted as properties.  Other fields
            // keep their original rendering, with a `Param.default` initializer when
            // the frontend supplies one.
            var registry = /* {info.cs_name: info for info in _protocol_registry(ctx)} */ null;
            Dictionary<string, object> property_types = new Dictionary<string, object>();
            foreach (var @interface in interfaces)
            {
                var info = registry[@interface];
                if (info != null)
                {
                    property_types.UnionWith(info.property_types);
                }
            }
            foreach (var field in fields)
            {
                var spelling_type = _cs_type(field.vtype, /* ctx */ _context(ctx));
                var name = _cs_name(field.name);
                var @default = getattr(field, "default", null);
                if (/* membership helper: property_types */ false)
                {
                    // The implementing member's type must match the interface exactly,
                    // even when the concrete field was inferred more specifically.
                    var declared = property_types[(field.name).ToString()];
                    if (declared != null)
                    {
                        spelling_type = _cs_type(declared, /* ctx */ _context(ctx));
                    }
                    var initializer = ((@default != null)) ? ((" = " + expr(ctx, @default))) : ("");
                    // A property's accessor block already terminates the declaration;
                    // a trailing `;` here is CS1597.  Only an auto-property initializer
                    // (a plain field default moved onto the property) needs its own `;`.
                    var suffix = (initializer) ? ((initializer + ";")) : ("");
                    lines.Add(("%s    public %s %s { get; set; }%s" % (ind, spelling_type, name, suffix)));
                } else {
                    if (@default != null)
                    {
                        lines.Add(("%s    public %s %s = %s;" % (ind, spelling_type, name, expr(ctx, @default))));
                    } else {
                        lines.Add(("%s    public %s %s;" % (ind, spelling_type, name)));
                    }
                }
            }
            var c = _context(ctx);
            var saved_type = (c) ? (getattr(c, "current_type", null)) : (null);
            var saved_fields = (c) ? (dict((getattr(c, "fields", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()))) : (new Dictionary<dynamic, dynamic>());
            if (c != null)
            {
                c.current_type = td;
                c.fields = /* {str(p.name): p.vtype for p in fields} */ null;
            }
            foreach (var method in _protocol_methods(td))
            {
                if (fields)
                {
                    lines.Add("");
                }
                var @static = (/* membership helper: (method.visibility || "").ToLower() */ false);
                lines.AddRange(function(ctx, method, (level + 1), /* force_static */ @static, /* in_type */ true));
            }
            if (c != null)
            {
                c.current_type = saved_type;
                c.fields = saved_fields;
            }
            lines.Add(("%s}" % ind));
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _class_decl");
        }

        public static List<string> type_decl(object ctx, dynamic td, int level)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var kind = (td.kind || "class").ToLower();
            // match kind:
            //     case 'enum':
            //         return _enum_decl(td, level)
            //     case 'interface':
            //         return _interface_decl(ctx, td, level)
            //     case 'protocol':
            //         return _protocol_decl(ctx, td, level)
            //     case 'record':
            //         return _class_decl(ctx, td, level, 'record')
            //     case 'struct':
            //         return _class_decl(ctx, td, level, 'struct')
            //     case _:
            //         return _class_decl(ctx, td, level, 'class')
        #endif
            throw new System.NotImplementedException("bulk build: type_decl");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // ---------------------------------------------------------------------------
            // Conservative return-type inference
            // ---------------------------------------------------------------------------
            // Python frontends cannot always fill in ``Function.return_type``: an
            // unannotated function has none, and a duck receiver's inferred members have no
            // ``Member.return_type`` either.  C# still needs a real return type whenever the
            // body contains ``return <expr>;`` -- defaulting those methods to ``void``
            // produces code that cannot compile.  The inference below only runs when the IR
            // carries no annotation, and it never turns a genuinely void function into a
            // value-returning one.
            var _BOOL_BINARY_OPS = frozenset(new HashSet<string> { "and", "or", "&&", "||", "==", "!=", "===", "!==", "is", "is not", "in", "not in", "<", ">", "<=", ">=" });
            var _LOGICAL_OPS = frozenset(new HashSet<string> { "and", "or", "&&", "||" });
            var _NESTED_DEF_KINDS = frozenset(new HashSet<string> { "function", "funcdef", "def", "method", "class", "classdef" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

