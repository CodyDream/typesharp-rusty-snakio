/// Statement emitters for the C++ backend.
/// 
/// Statements are dispatched through :data:`STMT_HANDLERS`, a dict keyed by
/// ``Stmt.kind``.  Unknown kinds go through :func:`_fallback` instead of raising.
/// The ``comment`` statement is handled by :func:`_emit_stmt` before dispatch
/// because it bypasses the normal before/inline/after comment grouping.
/// 
/// Every handler takes ``(Stmt, level, ctx)``; *ctx* carries the receiver and type
/// information needed by the structured expression handlers.  It defaults to
/// ``None`` so the public entry points remain backwards compatible.
using System;
using System.Linq;
using System.Collections.Generic;
// using EmitContext;  // Python import, not a C# namespace
// using INDENT;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using _comment_group;  // Python import, not a C# namespace
// using _format_comment;  // Python import, not a C# namespace
// using _inline_comment;  // Python import, not a C# namespace
// using _map_type;  // Python import, not a C# namespace
// using _standalone_comments;  // Python import, not a C# namespace
// using with_ctx;  // Python import, not a C# namespace
// using expr._elem_type;  // Python import, not a C# namespace
// using expr._emit_expr;  // Python import, not a C# namespace
// using expr._expr_cpp_type;  // Python import, not a C# namespace
// using expr._expr_has_print;  // Python import, not a C# namespace
namespace stmt_b74c97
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
        // Python __all__ = new List<string> { "STMT_HANDLERS", "_emit_stmt", "_emit_block", "_stmts_have_print" } (export metadata, not a C# member)

        // ---------------------------------------------------------------------------
        // Per-kind handlers.  Each takes (Stmt, level, ctx) and returns a list of lines.
        // ---------------------------------------------------------------------------
        // duck type: types
        public static List<string> _emit_var(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            ctx = with_ctx(ctx, /* level */ level);
            var type_name = _map_type(st.vtype, /* default */ "auto");
            var qualifier = (getattr(st, "mutable", true)) ? ("") : ("const ");
            var expected = ((type_name == "auto")) ? ("") : (type_name);
            if (expected.Length == 0 && (ctx != null))
            {
                // An unannotated ``values = []`` still has an inferred element type
                // from later .append() calls; pass it to container literal emitters.
                expected = (ctx.types || new Dictionary<dynamic, dynamic>())[st.name];
            }
            var child = with_ctx(ctx, /* expected_type */ expected);
            var dynamic = Convert.ToBoolean(((st.vtype != null) && (getattr(st.vtype, "kind", "nominal") == "dynamic")));
            var note = (dynamic) ? (" // dynamic value (std::any, unconstrained)") : ("");
            if (st.expr != null)
            {
                return new List<dynamic> { ("%s%s%s %s = %s;%s" % (pad, qualifier, type_name, st.name, _emit_expr(st.expr, child), note)) };
            }
            return new List<dynamic> { ("%s%s%s %s;%s" % (pad, qualifier, type_name, st.name, note)) };
        #endif
            throw new System.NotImplementedException("bulk build: _emit_var");
        }

        // duck type: member_types
        public static List<string> _emit_assign(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            ctx = with_ctx(ctx, /* level */ level);
            var expected = "";
            if ((st.target != null) && (st.target.kind == "field"))
            {
                expected = (ctx.member_types || new Dictionary<dynamic, dynamic>())[(st.target.value).ToString()];
            }
            var child = with_ctx(ctx, /* expected_type */ expected);
            return new List<dynamic> { ("%s%s = %s;" % (pad, _emit_expr(st.target, ctx), _emit_expr(st.expr, child))) };
        #endif
            throw new System.NotImplementedException("bulk build: _emit_assign");
        }

        public static List<string> _emit_expr_stmt(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            ctx = with_ctx(ctx, /* level */ level);
            return new List<dynamic> { ("%s%s;" % (pad, _emit_expr(st.expr, ctx))) };
        #endif
            throw new System.NotImplementedException("bulk build: _emit_expr_stmt");
        }

        // duck type: function
        public static List<string> _emit_return(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            ctx = with_ctx(ctx, /* level */ level);
            if (st.expr != null)
            {
                var expected = "";
                var fn = ctx.function;
                if ((fn != null) && (fn.return_type != null))
                {
                    expected = _map_type(fn.return_type);
                }
                var child = with_ctx(ctx, /* expected_type */ expected);
                return new List<dynamic> { ("%sreturn %s;" % (pad, _emit_expr(st.expr, child))) };
            }
            return new List<dynamic> { ("%sreturn;" % pad) };
        #endif
            throw new System.NotImplementedException("bulk build: _emit_return");
        }

        public static List<string> _emit_if(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            ctx = with_ctx(ctx, /* level */ level);
            // Structural tests are compile-time predicates; `if constexpr` makes that
            // explicit and keeps discarded branches free of unsatisfied constraints.
            var keyword = (((st.cond != null) && (st.cond.kind == "typecheck"))) ? ("if constexpr") : ("if");
            var lines = new List<dynamic> { ("%s%s (%s) {" % (pad, keyword, _emit_expr(st.cond, ctx))) };
            lines.AddRange(_emit_block(st.body, (level + 1), ctx));
            lines.Add(("%s}" % pad));
            if (st.orelse)
            {
                lines.Add(("%selse {" % pad));
                lines.AddRange(_emit_block(st.orelse, (level + 1), ctx));
                lines.Add(("%s}" % pad));
            }
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_if");
        }

        // duck type: types
        public static List<string> _emit_for(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            ctx = with_ctx(ctx, /* level */ level);
            // VibeIR 'for' always carries an iterable -> range-based for in C++.
            // ``auto&&`` binds to the actual element (Python's loop variable refers to
            // the object, it does not copy it) and works for both lvalue containers
            // and temporary vector literals such as ``std::vector<int>{1, 2, 3}``.
            var lines = new List<dynamic> { ("%sfor (auto&& %s : %s) {" % (pad, st.name, _emit_expr(st.expr, ctx))) };
            var element = _elem_type(_expr_cpp_type(st.expr, ctx));
            var child_types = dict((ctx.types || new Dictionary<dynamic, dynamic>()));
            if (element)
            {
                child_types[st.name] = element;
            }
            var child = with_ctx(ctx, /* types */ child_types);
            lines.AddRange(_emit_block(st.body, (level + 1), child));
            lines.Add(("%s}" % pad));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_for");
        }

        public static List<string> _emit_while(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            ctx = with_ctx(ctx, /* level */ level);
            var lines = new List<dynamic> { ("%swhile (%s) {" % (pad, _emit_expr(st.cond, ctx))) };
            lines.AddRange(_emit_block(st.body, (level + 1), ctx));
            lines.Add(("%s}" % pad));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_while");
        }

        public static List<string> _emit_break(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { ("%sbreak;" % (INDENT * level)) };
        #endif
            throw new System.NotImplementedException("bulk build: _emit_break");
        }

        public static List<string> _emit_continue(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { ("%scontinue;" % (INDENT * level)) };
        #endif
            throw new System.NotImplementedException("bulk build: _emit_continue");
        }

        public static List<string> _emit_block_stmt(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            var lines = new List<dynamic> { ("%s{" % pad) };
            lines.AddRange(_emit_block(st.body, (level + 1), ctx));
            lines.Add(("%s}" % pad));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_block_stmt");
        }

        public static List<string> _emit_raw(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            var parts = (st.raw || "").Split("\n");
            return parts.Select(p => (p.Trim()) ? ((pad + p)) : (p)).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _emit_raw");
        }

        /// Handle an unknown statement kind without ever raising.
        public static List<string> _fallback(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            if (st.raw)
            {
                return new List<dynamic> { (pad + st.raw) };
            }
            return new List<int> { (pad + ("/* unsupported statement: %s */" % st.kind)) };
        #endif
            throw new System.NotImplementedException("bulk build: _fallback");
        }

        // ---------------------------------------------------------------------------
        // Statement dispatch, comments and blocks
        // ---------------------------------------------------------------------------
        public static List<string> _emit_stmt_core(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): EmitContext, Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var handler = STMT_HANDLERS[st.kind];
            return handler(st, level, ctx);  // type: ignore[operator]
        #endif
            throw new System.NotImplementedException("bulk build: _emit_stmt_core");
        }

        /// Emit one statement (plus any attached comments) as a list of lines.
        public static List<string> _emit_stmt(dynamic st, int level, dynamic ctx = null)  // cross-module type(s): EmitContext, Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (INDENT * level);
            // A comment statement is its own node - just render it in place.  It is
            // handled before the registry so its own comments are not duplicated by
            // the before/inline/after grouping below.
            if (st.kind == "comment")
            {
                if (st.comments)
                {
                    return st.comments.Select(c => (pad + _format_comment(c))).ToList();
                }
                return new List<int> { (pad + _format_comment(vibeir.dynamic((st.raw || "")))) };  // cross-module type(s): Comment
            }
            var before = _standalone_comments(st.comments, "before", level);
            var inline = _comment_group(st.comments, "inline").Select(c => _inline_comment(c)).ToList();
            var after = _standalone_comments(st.comments, "after", level);
            var lines = list(before);
            lines.AddRange(_emit_stmt_core(st, level, ctx));
            if (inline)
            {
                // Attach inline comments to the last emitted line of the statement.
                if (lines)
                {
                    lines[-1] = ((lines[-1] + " ") + string.Join(" ", inline));
                } else {
                    lines.Add((pad + string.Join(" ", inline)));
                }
            }
            lines.AddRange(after);
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_stmt");
        }

        public static List<string> _emit_block(List<dynamic> stmts, int level, dynamic ctx = null)  // cross-module type(s): EmitContext, Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> lines = new List<string>();
            foreach (var st in (stmts || new List<dynamic>()))
            {
                lines.AddRange(_emit_stmt(st, level, ctx));
            }
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_block");
        }

        public static bool _stmts_have_print(List<dynamic> stmts)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var st in (stmts || new List<dynamic>()))
            {
                foreach (var expr in (st.expr, st.target, st.cond))
                {
                    if (_expr_has_print(expr))
                    {
                        return true;
                    }
                }
                if (_stmts_have_print(st.body) || _stmts_have_print(st.orelse))
                {
                    return true;
                }
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _stmts_have_print");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // : Registry of statement handlers, keyed by ``Stmt.kind``.
            Dictionary<string, object> STMT_HANDLERS = new Dictionary<string, object> { {"var", _emit_var}, {"assign", _emit_assign}, {"expr", _emit_expr_stmt}, {"return", _emit_return}, {"if", _emit_if}, {"for", _emit_for}, {"while", _emit_while}, {"break", _emit_break}, {"continue", _emit_continue}, {"block", _emit_block_stmt}, {"raw", _emit_raw} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

