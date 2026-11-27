/// Function and type-declaration handling for the Rust backend.
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using expr._after;  // Python import, not a C# namespace
// using expr._before;  // Python import, not a C# namespace
// using expr._canon;  // Python import, not a C# namespace
// using expr._comment_lines;  // Python import, not a C# namespace
// using expr._context;  // Python import, not a C# namespace
// using expr._default_init;  // Python import, not a C# namespace
// using expr._duck_plan;  // Python import, not a C# namespace
// using expr._escape_text;  // Python import, not a C# namespace
// using expr._field_init;  // Python import, not a C# namespace
// using expr._field_target_name;  // Python import, not a C# namespace
// using expr._format_parts;  // Python import, not a C# namespace
// using expr._impl_return_vtype;  // Python import, not a C# namespace
// using expr._indent;  // Python import, not a C# namespace
// using expr._infer_expr_vtype;  // Python import, not a C# namespace
// using expr._infer_return_vtype;  // Python import, not a C# namespace
// using expr._infer_vtype;  // Python import, not a C# namespace
// using expr._inline_suffix;  // Python import, not a C# namespace
// using expr._iter_stmts;  // Python import, not a C# namespace
// using expr._needs_mut_self;  // Python import, not a C# namespace
// using expr._rust_name;  // Python import, not a C# namespace
// using expr._rust_type;  // Python import, not a C# namespace
// using expr._synthesized_fields;  // Python import, not a C# namespace
// using expr._void_type;  // Python import, not a C# namespace
// using expr.expr;  // Python import, not a C# namespace
// using stmt.block;  // Python import, not a C# namespace
namespace decl_e49c2b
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
        public static string _function_receiver(dynamic fn, bool in_type)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var receiver = (fn.receiver || "");
            if ((!receiver && in_type) && (fn.@params || new List<dynamic>()))
            {
                if (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (fn.@params[0].name).ToString()))
                {
                    receiver = (fn.@params[0].name).ToString();
                }
            }
            return receiver;
        #endif
            throw new System.NotImplementedException("bulk build: _function_receiver");
        }

        public static List<string> function(object ctx, dynamic fn, int level, bool receiver = false, bool declaration_only = false, bool in_type = false, bool force_unit_return = false, bool trait_item = false)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (fn.comments || new List<dynamic>());
            var lines = _before(comments, level);
            var ind = _indent(level);
            var visibility = (fn.visibility || "").ToLower();
            // Trait method declarations carry no visibility qualifier in Rust.
            var prefix = ((trait_item || (/* membership helper: visibility */ false))) ? ("") : ("pub ");
            if (fn.is_async && !trait_item)
            {
                prefix = (prefix + "async ");
            }
            var recv_name = _function_receiver(fn, in_type);
            var plan = _duck_plan(ctx, fn);
            var is_entry = (Convert.ToBoolean(fn.is_entry) || (Convert.ToBoolean(fn.is_top_level) && ((fn.name).ToString() == "main")));
            var is_ctor = (in_type && Convert.ToBoolean(fn.is_constructor));
            // A missing annotation must not turn a value-returning Python function into
            // a Rust function returning ``()``.  Infer only for emitted bodies: main(),
            // constructors and trait declarations keep their declared shape.
            var return_vtype = fn.return_type;
            if ((((fn.return_type == null) && !declaration_only) && !is_entry) && !is_ctor)
            {
                return_vtype = _infer_return_vtype(ctx, fn);
            }
            if (declaration_only && (return_vtype == null))
            {
                // Trait/protocol stubs have no body to infer from; their concrete
                // implementations are the next best source of return-type information.
                return_vtype = _impl_return_vtype(ctx, fn.name);
            }
            if (is_entry)
            {
                var emitted_name = "main";
                var tail = "";
                // Protocol method signatures always state their return type.
            } else {
                if (is_ctor)
                {
                    emitted_name = "new";
                    tail = " -> Self";
                } else {
                    emitted_name = _rust_name(fn.name);
                    if ((declaration_only && force_unit_return) && _void_type(fn.return_type))
                    {
                        tail = " -> ()";
                    } else {
                        if ((return_vtype != null) && (_canon(return_vtype) != "void"))
                        {
                            tail = (" -> " + _rust_type(return_vtype));
                        } else {
                            tail = "";
                        }
                    }
                }
            }
            List<string> @params = new List<string>();
            if ((receiver && !is_ctor) && !is_entry)
            {
                @params.Add((_needs_mut_self(fn)) ? ("&mut self") : ("&self"));
            }
            foreach (var index_param in enumerate((fn.@params || new List<dynamic>())))
            {
                if (recv_name && ((param.name).ToString() == recv_name))
                {
                    continue;
                }
                if ((System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (param.name).ToString())) && in_type)
                {
                    continue;
                }
                var generic = plan["param_types"][index];
                var spelling = ("%s: %s" % (_rust_name(param.name), (generic) ? (generic) : (_rust_type(param.vtype))));
                if (param.@default != null)
                {
                    // Rust has no default arguments; keep the expression visible.
                    spelling = (spelling + (" /* default: %s */" % expr(ctx, param.@default)));
                }
                @params.Add(spelling);
            }
            var generics = (plan["generics"]) ? (("<%s>" % string.Join(", ", plan["generics"]))) : ("");
            var parts = new List<string> { prefix, "fn ", emitted_name, generics, "(", string.Join(", ", @params), ")", tail };
            var tail_marker = (declaration_only) ? (";") : ((" {" + _inline_suffix(comments)));
            lines.Add(((ind + string.Join("", parts)) + tail_marker));
            if (!declaration_only)
            {
                var c = _context(ctx);
                var saved_fn = (c) ? (getattr(c, "current_fn", null)) : (null);
                var saved_vars = (c) ? (dict((getattr(c, "vars", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()))) : (new Dictionary<dynamic, dynamic>());
                var saved_return = (c) ? (getattr(c, "return_vtype", null)) : (null);
                if (c != null)
                {
                    c.current_fn = fn;
                    c.return_vtype = return_vtype;
                    foreach (var param in (fn.@params || new List<dynamic>()))
                    {
                        if ((param.name != recv_name) && !(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (param.name).ToString())))
                        {
                            c.vars[(param.name).ToString()] = param.vtype;
                        }
                    }
                }
                if (is_ctor && in_type)
                {
                    var td = (c) ? (c.current_type) : (null);
                    var init = _constructor_init(ctx, td, fn, ind);
                    var body_lines = new List<dynamic>();
                    foreach (var stmt in (fn.body || new List<dynamic>()))
                    {
                        if (((stmt.kind == "assign") && (stmt.target != null)) && _field_target_name(stmt.target))
                        {
                            continue;
                        }
                        body_lines.AddRange(block(ctx, new List<dynamic> { stmt }, (level + 1)));
                    }
                    lines.AddRange(body_lines);
                    lines.Add(("%s    %s" % (ind, init)));
                } else {
                    lines.AddRange(block(ctx, fn.body, (level + 1)));
                }
                if (c != null)
                {
                    c.current_fn = saved_fn;
                    c.return_vtype = saved_return;
                    c.vars = saved_vars;
                }
                lines.Add((ind + "}"));
            }
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: function");
        }

        public static string _constructor_init(object ctx, dynamic td, dynamic fn, string ind)  // cross-module type(s): Function, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var fields = ((td != null)) ? (_synthesized_fields(td)) : (new List<dynamic>());
            Dictionary<string, object> assigned = new Dictionary<string, object>();
            foreach (var stmt in _iter_stmts(fn.body))
            {
                if (((stmt.kind != "assign") || (stmt.target == null)) || (stmt.expr == null))
                {
                    continue;
                }
                var name = _field_target_name(stmt.target);
                if (!name)
                {
                    continue;
                }
                if ((stmt.expr.kind == "ident") && ((stmt.expr.value).ToString() == name))
                {
                    assigned[name] = _rust_name(name);
                } else {
                    assigned[name] = ("%s: %s" % (_rust_name(name), expr(ctx, stmt.expr)));
                }
            }
            var pieces = new List<dynamic>();
            foreach (var field in fields)
            {
                name = (field.name).ToString();
                if (/* membership helper: assigned */ false)
                {
                    pieces.Add(assigned[name]);
                } else {
                    pieces.Add(("%s: %s" % (_rust_name(name), _field_init(ctx, field))));
                }
            }
            return ("Self { %s }" % string.Join(", ", pieces));
        #endif
            throw new System.NotImplementedException("bulk build: _constructor_init");
        }

        /// Split a Python string-concatenation chain into its operands.
        public static List<dynamic> _concat_operands(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return null;
            }
            if ((node.kind == "binary") && (node.op == "+"))
            {
                var left = _concat_operands(ctx, node.left);
                var right = _concat_operands(ctx, node.right);
                if ((left != null) && (right != null))
                {
                    return (left + right);
                }
                return null;
            }
            var vtype = (_infer_vtype(ctx, node) || _infer_expr_vtype(ctx, node));
            return ((_canon(vtype) == "str")) ? (new List<dynamic> { node }) : (null);  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: _concat_operands");
        }

        /// Render a Python string expression as one ``write!(f, ...)`` call.
        /// 
        /// Literal pieces become format-string text and computed pieces become format
        /// arguments.  This keeps the generated ``Display`` impl a single, valid
        /// write instead of formatting a value twice (``write!(f, "{}", format!(...))``).
        public static string _display_write(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return "write!(f, \"\")";
            }
            if (node.kind == "fstring")
            {
                (fmt, values) = _format_parts(ctx, node);
                if (values)
                {
                    return ("write!(f, %s, %s)" % (fmt, string.Join(", ", values)));
                }
                return ("write!(f, %s)" % fmt);
            }
            var operands = _concat_operands(ctx, node);
            if (operands != null)
            {
                var chunks = new List<string> { "\"" };
                List<string> args = new List<string>();
                foreach (var operand in operands)
                {
                    if ((operand.kind == "literal") && isinstance(operand.value, str))
                    {
                        chunks.Add(_escape_text(operand.value, /* interpolation */ true));
                    } else {
                        chunks.Add("{}");
                        args.Add(expr(ctx, operand));
                    }
                }
                chunks.Add("\"");
                var fmt = string.Join("", chunks);
                if (args)
                {
                    return ("write!(f, %s, %s)" % (fmt, string.Join(", ", args)));
                }
                return ("write!(f, %s)" % fmt);
            }
            return ("write!(f, \"{}\", %s)" % expr(ctx, node));
        #endif
            throw new System.NotImplementedException("bulk build: _display_write");
        }

        /// Emit a ``__str__`` body, turning value returns into ``write!`` calls.
        public static List<string> _display_stmts(object ctx, List<dynamic> stmts, int level)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> @out = new List<string>();
            var ind = _indent(level);
            foreach (var stmt in (stmts || new List<dynamic>()))
            {
                if (stmt.kind == "comment")
                {
                    foreach (var comment in (stmt.comments || new List<dynamic>()))
                    {
                        @out.AddRange(_comment_lines(comment).Select(line => (ind + line)));
                    }
                    continue;
                }
                if (stmt.kind == "return")
                {
                    @out.Add((ind + ((stmt.expr != null)) ? ((_display_write(ctx, stmt.expr) + ";")) : ("return;")));
                    continue;
                }
                if (stmt.kind == "if")
                {
                    @out.Add(("%sif %s {" % (ind, (stmt.cond) ? (expr(ctx, stmt.cond)) : ("true"))));
                    @out.AddRange(_display_stmts(ctx, stmt.body, (level + 1)));
                    if (stmt.orelse)
                    {
                        @out.Add(("%s} else {" % ind));
                        @out.AddRange(_display_stmts(ctx, stmt.orelse, (level + 1)));
                    }
                    @out.Add(("%s}" % ind));
                    continue;
                }
                if (stmt.kind == "for")
                {
                    @out.Add(("%sfor %s in %s {" % (ind, _rust_name(stmt.name), expr(ctx, stmt.expr))));
                    @out.AddRange(_display_stmts(ctx, stmt.body, (level + 1)));
                    @out.Add(("%s}" % ind));
                    continue;
                }
                if (stmt.kind == "while")
                {
                    @out.Add(("%swhile %s {" % (ind, expr(ctx, stmt.cond))));
                    @out.AddRange(_display_stmts(ctx, stmt.body, (level + 1)));
                    @out.Add(("%s}" % ind));
                    continue;
                }
                if (stmt.kind == "block")
                {
                    @out.Add(("%s{" % ind));
                    @out.AddRange(_display_stmts(ctx, stmt.body, (level + 1)));
                    @out.Add(("%s}" % ind));
                    continue;
                }
                @out.AddRange(block(ctx, new List<dynamic> { stmt }, level));
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _display_stmts");
        }

        /// Implement ``std::fmt::Display`` for a Python ``__str__`` method.
        public static List<string> _display_impl(object ctx, dynamic method, dynamic td, int level)  // cross-module type(s): Function, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (method.comments || new List<dynamic>());
            var ind = _indent(level);
            var lines = _before(comments, level);
            lines.Add(("%simpl std::fmt::Display for %s {" % (ind, _rust_name(td.name))));
            lines.Add(("%s    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {%s" % (ind, _inline_suffix(comments))));
            var c = _context(ctx);
            var saved_fn = (c) ? (getattr(c, "current_fn", null)) : (null);
            var saved_vars = (c) ? (dict((getattr(c, "vars", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()))) : (new Dictionary<dynamic, dynamic>());
            if (c != null)
            {
                c.current_fn = method;
                foreach (var param in (method.@params || new List<dynamic>()))
                {
                    if (!(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (param.name).ToString())))
                    {
                        c.vars[(param.name).ToString()] = param.vtype;
                    }
                }
            }
            lines.AddRange(_display_stmts(ctx, method.body, (level + 2)));
            // ``write!`` itself returns fmt::Result; an explicit Ok(()) makes the
            // function valid for bodies with multiple (or no) returns.
            lines.Add(("%s        Ok(())" % ind));
            if (c != null)
            {
                c.current_fn = saved_fn;
                c.vars = saved_vars;
            }
            lines.Add(("%s    }" % ind));
            lines.Add(("%s}" % ind));
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _display_impl");
        }

        /// ``(name, vtype)`` pairs for every attribute requirement of *td*.
        public static List<ValueTuple> _protocol_attributes(dynamic td)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var attributes = (td.fields || new List<dynamic>()).Select(f => ((f.name).ToString(), f.vtype)).ToList();
            // Some frontends keep structural attributes among ``methods`` as
            // ``Member(is_method=False)`` rather than in ``fields``.
            attributes.AddRange((td.methods || new List<dynamic>()).Where(m => getattr(m, "is_method", true) == false).Select(m => ((m.name).ToString(), getattr(m, "vtype", null))));
            return attributes;
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_attributes");
        }

        public static List<string> _interface_decl(object ctx, dynamic td, int level, bool protocol = false)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (td.comments || new List<dynamic>());
            if (protocol)
            {
                // The Python spelling is a source detail; Rust spells it "trait".
                // def rust_comment(text: str) -> str:
                //     text = re.sub('@runtime_checkable\\b', 'runtime-checkable', text)
                //     return re.sub('\\bProtocol\\b', 'trait', text)
                comments = comments.Select(c => vibeir.dynamic(rust_comment(c.text), c.style, c.placement)).ToList();  // cross-module type(s): Comment
            }
            var ind = _indent(level);
            var lines = _before(comments, level);
            lines.Add(("%spub trait %s {%s" % (ind, _rust_name(td.name), _inline_suffix(comments))));
            if (protocol)
            {
                // Traits cannot declare data fields, so attribute requirements become
                // accessor methods.  Implementations delegate them to their fields.
                foreach (var name_vtype in _protocol_attributes(td))
                {
                    lines.Add(("%s    fn %s(&self) -> %s;" % (ind, _rust_name(name), _rust_type(vtype))));
                }
            }
            foreach (var method in (td.methods || new List<dynamic>()))
            {
                if (getattr(method, "is_method", true) == false)
                {
                    continue;  // attribute member spelled as a dynamic, not a dynamic  // cross-module type(s): Function, Member
                }
                var has_self = (Convert.ToBoolean(method.receiver) || (Convert.ToBoolean(method.@params) && (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (method.@params[0].name).ToString()))));
                lines.AddRange(function(ctx, method, (level + 1), /* receiver */ has_self, /* declaration_only */ true, /* force_unit_return */ protocol, /* trait_item */ protocol));
            }
            lines.Add(("%s}" % ind));
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _interface_decl");
        }

        public static List<string> _enum_decl(object ctx, dynamic td, int level)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (td.comments || new List<dynamic>());
            var ind = _indent(level);
            var lines = _before(comments, level);
            lines.Add(("%spub enum %s {%s" % (ind, _rust_name(td.name), _inline_suffix(comments))));
            foreach (var field in (td.fields || new List<dynamic>()))
            {
                var vname = _rust_name(field.name);
                if (field.vtype == null)
                {
                    lines.Add(("%s    %s," % (ind, vname)));
                } else {
                    lines.Add(("%s    %s(%s)," % (ind, vname, _rust_type(field.vtype))));
                }
            }
            lines.Add(("%s}" % ind));
            lines.AddRange(_methods(ctx, td, level, ind, _rust_name(td.name)));
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _enum_decl");
        }

        public static List<string> _methods(object ctx, dynamic td, int level, string ind, string name)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!td.methods)
            {
                return new List<dynamic>();
            }
            var lines = new List<string> { "", ("%simpl %s {" % (ind, name)) };
            foreach (var method in td.methods)
            {
                if ((getattr(method, "is_method", true) == false) || method.is_stringify)
                {
                    continue;
                }
                var visibility = (method.visibility || "").ToLower();
                var @static = (/* membership helper: visibility */ false);
                var recv_name = _function_receiver(method, true);
                var has_self = (Convert.ToBoolean(recv_name) || (Convert.ToBoolean(method.@params) && (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (method.@params[0].name).ToString()))));
                var receiver = (!@static && has_self);
                lines.AddRange(function(ctx, method, (level + 1), /* receiver */ receiver, /* in_type */ true));
            }
            lines.Add(("%s}" % ind));
            foreach (var method in td.methods)
            {
                if (method.is_stringify)
                {
                    lines.Add("");
                    lines.AddRange(_display_impl(ctx, method, td, level));
                }
            }
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _methods");
        }

        /// Emit ``impl Protocol for Type`` for a class that satisfies a protocol.
        /// 
        /// Rust traits are nominal, so a Python class that happens to provide the
        /// protocol's members must state the implementation explicitly.  The trait
        /// methods simply delegate to the inherent methods already emitted for the
        /// class; inherent methods take precedence, so this cannot recurse.
        public static List<string> _protocol_impls(object ctx, dynamic td)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if ((c == null) || ((td.kind || "class").ToLower() != "class"))
            {
                return new List<dynamic>();
            }
            var own = /* {str(m.name): m for m in td.methods or [] if getattr(m, 'is_method', True)} */ null;
            var own_fields = /* {str(f.name): f for f in _synthesized_fields(td)} */ null;
            List<string> lines = new List<string>();
            foreach (var protocol in (c.types || new Dictionary<dynamic, dynamic>()).Values)
            {
                if ((protocol == td) || ((protocol.kind || "").ToLower() != "protocol"))
                {
                    continue;
                }
                var required = (protocol.methods || new List<dynamic>()).Where(m => getattr(m, "is_method", true)).Select(m => (m.name).ToString()).ToList();
                var attributes = _protocol_attributes(protocol);
                if (required.Count == 0 && attributes.Count == 0)
                {
                    continue;
                }
                if (required.Select(name => !(/* membership helper: own */ false)).Any(null))
                {
                    continue;
                }
                if (attributes.Select(name_vtype => !(/* membership helper: own_fields */ false)).Any(null))
                {
                    continue;
                }
                lines.Add("");
                lines.Add(("impl %s for %s {" % (_rust_name(protocol.name), _rust_name(td.name))));
                foreach (var name in required)
                {
                    var method = own[name];
                    var @params = (method.@params || new List<dynamic>()).Where(p => !(System.Linq.Enumerable.Contains<object>(new object[] { (method.receiver || ""), "self", "cls" }, (p.name).ToString()))).Select(p => p).ToList();
                    var declared = string.Join(", ", @params.Select(p => ("%s: %s" % (_rust_name(p.name), _rust_type(p.vtype)))));
                    var ret = (method.return_type || _impl_return_vtype(ctx, name));
                    var ret_text = (((ret != null) && (_canon(ret) != "void"))) ? (_rust_type(ret)) : ("()");
                    var passed = string.Join(", ", @params.Select(p => _rust_name(p.name)));
                    lines.Add(("    fn %s(&self%s) -> %s {" % (_rust_name(name), (declared) ? ((", " + declared)) : (""), ret_text)));
                    lines.Add(("        %s::%s(self%s)" % (_rust_name(td.name), _rust_name(name), (passed) ? ((", " + passed)) : (""))));
                    lines.Add("    }");
                }
                foreach (var name_vtype in attributes)
                {
                    var hint = ((vtype != null)) ? (vtype) : (own_fields[name].vtype);
                    lines.Add(("    fn %s(&self) -> %s {" % (_rust_name(name), _rust_type(hint))));
                    lines.Add(("        self.%s" % _rust_name(name)));
                    lines.Add("    }");
                }
                lines.Add("}");
            }
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_impls");
        }

        public static List<string> _struct_decl(object ctx, dynamic td, int level)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = (td.comments || new List<dynamic>());
            var ind = _indent(level);
            var name = _rust_name(td.name);
            var lines = _before(comments, level);
            lines.Add(("%s#[derive(Clone, Debug)]" % ind));
            lines.Add(("%spub struct %s {%s" % (ind, name, _inline_suffix(comments))));
            var fields = _synthesized_fields(td);
            foreach (var field in fields)
            {
                lines.Add(("%s    pub %s: %s," % (ind, _rust_name(field.name), _rust_type(field.vtype))));
            }
            lines.Add(("%s}" % ind));
            var c = _context(ctx);
            var saved_fields = (c) ? (dict((getattr(c, "fields", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()))) : (new Dictionary<dynamic, dynamic>());
            var saved_type = (c) ? (getattr(c, "current_type", null)) : (null);
            if (c != null)
            {
                c.fields = /* {str(p.name): p.vtype for p in fields} */ null;
                c.current_type = td;
            }
            lines.AddRange(_methods(ctx, td, level, ind, name));
            lines.AddRange(_protocol_impls(ctx, td));
            if (c != null)
            {
                c.fields = saved_fields;
                c.current_type = saved_type;
            }
            lines.AddRange(_after(comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _struct_decl");
        }

        public static List<string> type_decl(object ctx, dynamic td, int level)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var kind = (td.kind || "class").ToLower();
            // match kind:
            //     case 'interface':
            //         return _interface_decl(ctx, td, level)
            //     case 'protocol':
            //         return _interface_decl(ctx, td, level, protocol=True)
            //     case 'enum':
            //         return _enum_decl(ctx, td, level)
            //     case _:
            //         return _struct_decl(ctx, td, level)
        #endif
            throw new System.NotImplementedException("bulk build: type_decl");
        }
    }
}

