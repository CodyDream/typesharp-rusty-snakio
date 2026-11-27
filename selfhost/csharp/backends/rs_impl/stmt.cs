/// Statement handling for the Rust backend.
/// 
/// Statements are dispatched through :data:`STMT_HANDLERS`, keyed by
/// ``Stmt.kind``.  :func:`_fallback` handles kinds this backend does not know yet.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using expr._after;  // Python import, not a C# namespace
// using expr._before;  // Python import, not a C# namespace
// using expr._canon;  // Python import, not a C# namespace
// using expr._comment_lines;  // Python import, not a C# namespace
// using expr._context;  // Python import, not a C# namespace
// using expr._field_target_name;  // Python import, not a C# namespace
// using expr._indent;  // Python import, not a C# namespace
// using expr._infer_expr_vtype;  // Python import, not a C# namespace
// using expr._infer_vtype;  // Python import, not a C# namespace
// using expr._inline_suffix;  // Python import, not a C# namespace
// using expr._rust_name;  // Python import, not a C# namespace
// using expr._rust_type;  // Python import, not a C# namespace
// using expr.expr;  // Python import, not a C# namespace
namespace stmt_5a3790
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
        public static string _emit_expr(object ctx, dynamic node, dynamic hint = null)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if (c == null)
            {
                return expr(ctx, node);
            }
            var previous = c.expected_vtype;
            c.expected_vtype = hint;
            try
            {
                return expr(c, node);
            }
            finally
            {
                c.expected_vtype = previous;
            }
        #endif
            throw new System.NotImplementedException("bulk build: _emit_expr");
        }

        /// Adapt a literal/boxed value to the surrounding Rust type, when known.
        public static string _coerce(object ctx, string rendered, dynamic hint, dynamic node)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if ((hint == null) || (node == null))
            {
                return rendered;
            }
            var name = _canon(hint);
            if (((name == "str") && (node.kind == "literal")) && isinstance(node.value, str))
            {
                // Rust string literals are &str, while the canonical `str` type maps
                // to an owned String.
                return (rendered + ".to_string()");
            }
            if ((name == "any") && rendered.StartsWith("Box::new(").Length == 0)
            {
                var known = _infer_vtype(ctx, node);
                if ((known == null) || ((_canon(known) != "any") && !(System.Linq.Enumerable.Contains<object>(new object[] { "dynamic", "duck" }, (getattr(known, "kind", "nominal") || "nominal")))))
                {
                    return ("Box::new(%s)" % rendered);
                }
            }
            return rendered;
        #endif
            throw new System.NotImplementedException("bulk build: _coerce");
        }

        // ---------------------------------------------------------------------------
        // Statement handlers
        // ---------------------------------------------------------------------------
        public static List<string> _var(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ind = _indent(level);
            var name = _rust_name(node.name);
            var mut = (node.mutable) ? ("mut ") : ("");
            var typ = ((node.vtype != null)) ? ((": " + _rust_type(node.vtype))) : ("");
            if (node.expr != null)
            {
                var c = _context(ctx);
                if (c != null)
                {
                    // Remember inferred local types so later expressions (notably
                    // ``println!`` format selection and return inference) know that a
                    // variable holds a Vec/HashMap rather than an unknown value.
                    c.vars[node.name] = (node.vtype || (_infer_expr_vtype(ctx, node.expr) || _infer_vtype(ctx, node.expr)));
                }
                var rendered = _emit_expr(ctx, node.expr, node.vtype);
                return new List<dynamic> { ("%slet %s%s%s = %s;%s" % (ind, mut, name, typ, _coerce(ctx, rendered, node.vtype, node.expr), suffix)) };
            }
            c = _context(ctx);
            if (c != null)
            {
                c.vars[node.name] = node.vtype;
            }
            return new List<dynamic> { ("%slet %s%s%s;%s" % (ind, mut, name, typ, suffix)) };
        #endif
            throw new System.NotImplementedException("bulk build: _var");
        }

        public static List<string> _assign(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            var hint = null;
            if (c != null)
            {
                var field_name = _field_target_name(node.target);
                if (/* membership helper: c.fields */ false)
                {
                    hint = c.fields[field_name];
                }
            }
            var rendered = _emit_expr(ctx, node.expr, hint);
            return new List<dynamic> { ("%s%s = %s;%s" % (_indent(level), expr(ctx, node.target), _coerce(ctx, rendered, hint, node.expr), suffix)) };
        #endif
            throw new System.NotImplementedException("bulk build: _assign");
        }

        public static List<string> _expr_stmt(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { ("%s%s;%s" % (_indent(level), expr(ctx, node.expr), suffix)) };
        #endif
            throw new System.NotImplementedException("bulk build: _expr_stmt");
        }

        public static List<string> _return(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ind = _indent(level);
            if (node.expr == null)
            {
                return new List<dynamic> { ("%sreturn;%s" % (ind, suffix)) };
            }
            var c = _context(ctx);
            var hint = (c) ? (getattr(c, "return_vtype", null)) : (null);
            var rendered = _emit_expr(ctx, node.expr, hint);
            return new List<dynamic> { ("%sreturn %s;%s" % (ind, _coerce(ctx, rendered, hint, node.expr), suffix)) };
        #endif
            throw new System.NotImplementedException("bulk build: _return");
        }

        public static List<string> _break(object _ctx, dynamic _node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { ("%sbreak;%s" % (_indent(level), suffix)) };
        #endif
            throw new System.NotImplementedException("bulk build: _break");
        }

        public static List<string> _continue(object _ctx, dynamic _node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { ("%scontinue;%s" % (_indent(level), suffix)) };
        #endif
            throw new System.NotImplementedException("bulk build: _continue");
        }

        public static List<string> _if(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ind = _indent(level);
            var cond = ((node.cond != null)) ? (expr(ctx, node.cond)) : ("true");
            var lines = new List<dynamic> { ("%sif %s {%s" % (ind, cond, suffix)) };
            lines.AddRange(block(ctx, node.body, (level + 1)));
            if (node.orelse)
            {
                lines.Add(("%s} else {" % ind));
                lines.AddRange(block(ctx, node.orelse, (level + 1)));
            }
            lines.Add(("%s}" % ind));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _if");
        }

        public static List<string> _for(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ind = _indent(level);
            var lines = new List<dynamic> { ("%sfor %s in %s {%s" % (ind, _rust_name(node.name), expr(ctx, node.expr), suffix)) };
            lines.AddRange(block(ctx, node.body, (level + 1)));
            lines.Add(("%s}" % ind));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _for");
        }

        public static List<string> _while(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ind = _indent(level);
            var lines = new List<dynamic> { ("%swhile %s {%s" % (ind, expr(ctx, node.cond), suffix)) };
            lines.AddRange(block(ctx, node.body, (level + 1)));
            lines.Add(("%s}" % ind));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _while");
        }

        public static List<string> _block(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ind = _indent(level);
            var lines = new List<dynamic> { ("%s{%s" % (ind, suffix)) };
            lines.AddRange(block(ctx, node.body, (level + 1)));
            lines.Add(("%s}" % ind));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _block");
        }

        public static List<string> _raw(object _ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ind = _indent(level);
            var raw_lines = (node.raw || "").splitlines();
            if (!raw_lines)
            {
                return new List<dynamic> { ("%s%s" % (ind, suffix)) };
            }
            return enumerate(raw_lines).Select(i_line => ((ind + line) + ((i == (raw_lines.Count - 1))) ? (suffix) : (""))).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _raw");
        }

        /// Last resort for an unrecognised statement kind.
        public static List<string> _fallback(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (getattr(node, "raw", "") || "")
            {
                return _raw(ctx, node, level, suffix);
            }
            return new List<dynamic> { ("%s/* unsupported statement: %s */%s" % (_indent(level), (getattr(node, "kind", "?") || "?"), suffix)) };
        #endif
            throw new System.NotImplementedException("bulk build: _fallback");
        }

        public static List<string> block(object ctx, List<dynamic> stmts, int level)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> @out = new List<string>();
            foreach (var stmt in (stmts || new List<dynamic>()))
            {
                @out.AddRange(stmt_dispatch(ctx, stmt, level));
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: block");
        }

        public static List<string> _stmt_core(object ctx, dynamic node, int level, string suffix)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var handler = STMT_HANDLERS[(getattr(node, "kind", "") || "")];
            return handler(ctx, node, level, suffix);
        #endif
            throw new System.NotImplementedException("bulk build: _stmt_core");
        }

        /// Emit one statement (comments are pure comment statements).
        public static List<string> stmt_dispatch(object ctx, dynamic node, int level)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (getattr(node, "kind", "") == "comment")
            {
                List<string> lines = new List<string>();
                foreach (var c in (node.comments || new List<dynamic>()))
                {
                    lines.AddRange(_comment_lines(c).Select(line => (_indent(level) + line)));
                }
                return lines;
            }
            lines = _before(node.comments, level);
            lines.AddRange(_stmt_core(ctx, node, level, _inline_suffix(node.comments)));
            lines.AddRange(_after(node.comments, level));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: stmt_dispatch");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // : Dispatch table keyed by ``Stmt.kind``; add a handler here to support a new kind.
            Dictionary<string, Func<object, dynamic, int, string, List<string>>> STMT_HANDLERS = new Dictionary<string, Func<object, dynamic, int, string, List<string>>> { {"var", _var}, {"assign", _assign}, {"expr", _expr_stmt}, {"return", _return}, {"break", _break}, {"continue", _continue}, {"if", _if}, {"for", _for}, {"while", _while}, {"block", _block}, {"raw", _raw} };  // cross-module type(s): Stmt
            // : Public name matching ``expr.expr``; kept as an alias for callers that dispatch
            // : statements by importing the module-level function directly.
            var stmt = stmt_dispatch;
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

