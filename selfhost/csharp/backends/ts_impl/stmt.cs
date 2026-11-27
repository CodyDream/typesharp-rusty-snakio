/// Statement emission for the TypeScript backend (VibeIR -> TypeScript).
/// 
/// Statements append to the shared emitter's ``lines``; each statement kind has a
/// small handler in ``STMT_HANDLERS`` so unsupported kinds fall back safely.
using System.Linq;
using System.Collections.Generic;
// using vibeir.Stmt;  // Python import, not a C# namespace
// using expr._is_dict_expr;  // Python import, not a C# namespace
// using expr._is_dict_type;  // Python import, not a C# namespace
// using expr._name;  // Python import, not a C# namespace
namespace stmt_03436e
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


    /// Statement-dispatch half of the shared emitter.
    public class StmtMixin
    {
        public List<string> body_lines(List<dynamic> body, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var child = this.__class__();
            // Method bodies must still know their receiver (``self`` -> ``this``)
            // and the set of class names (so class calls become ``new``).
            child.receiver = getattr(this, "receiver", "");
            child.class_names = getattr(this, "class_names", set());
            child.protocol_members_map = getattr(this, "protocol_members_map", new Dictionary<dynamic, dynamic>());
            child.print_types = getattr(this, "print_types", null);
            child.dict_names = set(getattr(this, "dict_names", new ValueTuple<dynamic>()));
            child.stmts((body || new List<dynamic>()), indent);
            // A dict assigned in a nested block is still a dict afterwards.
            getattr(this, "dict_names", set()).UnionWith(child.dict_names);
            return child.lines;
        #endif
            throw new System.NotImplementedException("bulk build: body_lines");
        }
        public List<string> braced_body(List<dynamic> body, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var lines = new List<string> { ((" " * indent) + "{") };
            lines.AddRange(this.body_lines(body, (indent + 4)));
            lines.Add(((" " * indent) + "}"));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: braced_body");
        }
        public List<string> if_lines(dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (" " * indent);
            var lines = new List<bool> { (pad + ("if (%s) {" % this.expr(st.cond))) };
            lines.AddRange(this.body_lines(st.body, (indent + 4)));
            var orelse = (st.orelse || new List<dynamic>());
            if (((orelse.Count == 1) && (orelse[0].kind == "if")) && !orelse[0].comments)
            {
                var nested = this.if_lines(orelse[0], indent);
                if (nested)
                {
                    nested[0] = ((pad + "} else ") + nested[0][/* len(pad): */ null]);
                }
                lines.AddRange(nested);
            } else {
                if (orelse)
                {
                    lines.Add((pad + "} else {"));
                    lines.AddRange(this.body_lines(orelse, (indent + 4)));
                    lines.Add((pad + "}"));
                } else {
                    lines.Add((pad + "}"));
                }
            }
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: if_lines");
        }
        /// Emit a statement, including comments attached to the node itself.
        public void stmt(dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(st, dynamic))  // cross-module type(s): Stmt
            {
                // Frontends may leave Import nodes inside a statement block; they
                // belong at module level and have no TS meaning here.
                return;
            }
            if (st.kind == "comment")  // the comment node handles its own placement
            {
                this._stmt_body(st, indent);
                return;
            }
            var comments = list((st.comments || new List<dynamic>()));
            var start = this.lines.Count;
            foreach (var c in comments)
            {
                if (c.placement == "before")
                {
                    this.lines.AddRange(this.comment_lines(c, indent));
                }
            }
            this._stmt_body(st, indent);
            foreach (var c in comments)
            {
                if (c.placement == "inline")
                {
                    var target = ((start < this.lines.Count)) ? (start) : ((this.lines.Count - 1));
                    if (target >= 0)
                    {
                        this.lines[target] = (this.lines[target] + this.comment_text(c));
                    } else {
                        this.lines.AddRange(this.comment_lines(c, indent));
                    }
                }
            }
            foreach (var c in comments)
            {
                if (c.placement == "after")
                {
                    this.lines.AddRange(this.comment_lines(c, indent));
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: stmt");
        }
        public void _stmt_body(dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            STMT_HANDLERS[st.kind](this, st, indent);
        #endif
            throw new System.NotImplementedException("bulk build: _stmt_body");
        }
        public void stmts(List<dynamic> items, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var st in (items || new List<dynamic>()))
            {
                this.stmt(st, indent);
            }
        #endif
            throw new System.NotImplementedException("bulk build: stmts");
        }
    }

    public static partial class Program
    {
        // Keep this module importable on its own when the project root is on sys.path;
        // expr.py performs the direct-execution sys.path bootstrap.
        // ---------------------------------------------------------------------------
        // statement handlers
        // ---------------------------------------------------------------------------
        /// Track a name that now holds a dict for later ``.get`` / ``in`` rendering.
        public static void _remember_dict(object em, object name, object expr, object vtype = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (((name != null)) ? (name) : ("")).ToString().Trim();
            if (text.Length == 0)
            {
                return;
            }
            var names = getattr(em, "dict_names", null);
            if (names == null)
            {
                {
                    names = set();
                    em.dict_names = set();
                }
            }
            if (_is_dict_expr(em, expr) || _is_dict_type(vtype))
            {
                names.Add(text);
            }
        #endif
            throw new System.NotImplementedException("bulk build: _remember_dict");
        }

        public static void _emit_var(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = _name(st.name);
            var keyword = (!st.mutable) ? ("const") : ("let");
            if (st.expr == null)  // const requires an initializer
            {
                keyword = "let";
            }
            var annotation = ((st.vtype != null)) ? ((": " + em.type_text(st.vtype))) : ("");
            _remember_dict(em, st.name, st.expr, st.vtype);
            if (st.expr != null)
            {
                em.Add(indent, ("%s %s%s = %s;" % (keyword, name, annotation, em.expr(st.expr))));
            } else {
                em.Add(indent, ("%s %s%s;" % (keyword, name, annotation)));
            }
        #endif
            throw new System.NotImplementedException("bulk build: _emit_var");
        }

        public static void _emit_assign(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = st.target;
            if ((target != null) && (getattr(target, "kind", null) == "ident"))
            {
                _remember_dict(em, target.value, st.expr);
            }
            var rhs = ((st.expr != null)) ? (em.expr(st.expr)) : ("null");
            em.Add(indent, ("%s = %s;" % (em.expr(target), rhs)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_assign");
        }

        public static void _emit_expr(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            em.Add(indent, ("%s;" % em.expr(st.expr)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_expr");
        }

        public static void _emit_return(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            em.Add(indent, (("return" + ((st.expr != null)) ? ((" " + em.expr(st.expr))) : ("")) + ";"));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_return");
        }

        public static void _emit_if(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            em.lines.AddRange(em.if_lines(st, indent));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_if");
        }

        public static void _emit_for(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (st.name)
            {
                var head = ("for (const %s of %s)" % (_name(st.name), em.expr(st.expr)));
            } else {
                head = "for (;;)";
            }
            var lines = new List<string> { (((" " * indent) + head) + " {") };
            lines.AddRange(em.body_lines(st.body, (indent + 4)));
            lines.Add(((" " * indent) + "}"));
            em.lines.AddRange(lines);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_for");
        }

        public static void _emit_while(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var lines = new List<bool> { ((" " * indent) + ("while (%s) {" % em.expr(st.cond))) };
            lines.AddRange(em.body_lines(st.body, (indent + 4)));
            lines.Add(((" " * indent) + "}"));
            em.lines.AddRange(lines);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_while");
        }

        public static void _emit_break(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            em.Add(indent, "break;");
        #endif
            throw new System.NotImplementedException("bulk build: _emit_break");
        }

        public static void _emit_continue(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            em.Add(indent, "continue;");
        #endif
            throw new System.NotImplementedException("bulk build: _emit_continue");
        }

        public static void _emit_comment(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var c in (st.comments || new List<dynamic>()))
            {
                if ((c.placement == "inline") && em.lines)
                {
                    em.lines[-1] = (em.lines[-1] + em.comment_text(c));
                } else {
                    em.lines.AddRange(em.comment_lines(c, indent));
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _emit_comment");
        }

        public static void _emit_block(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!(st.body || new List<dynamic>()).Select(child => isinstance(child, dynamic)).Any(null))  // cross-module type(s): Stmt
            {
                return;  // nothing renderable (e.g. a block holding only imports)
            }
            em.lines.AddRange(em.braced_body(st.body, indent));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_block");
        }

        public static void _emit_raw(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var line in ((st.raw || "").splitlines() || new List<string> { "" }))
            {
                em.Add(indent, line);
            }
        #endif
            throw new System.NotImplementedException("bulk build: _emit_raw");
        }

        /// Never crash on an unknown IR kind; keep the legacy best-effort output.
        public static void _fallback(object em, dynamic st, int indent)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            em.Add(indent, ("// unsupported statement: %s" % st.kind));
        #endif
            throw new System.NotImplementedException("bulk build: _fallback");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var STMT_HANDLERS = new Dictionary<string, dynamic> { {"var", _emit_var}, {"assign", _emit_assign}, {"expr", _emit_expr}, {"return", _emit_return}, {"if", _emit_if}, {"for", _emit_for}, {"while", _emit_while}, {"break", _emit_break}, {"continue", _emit_continue}, {"comment", _emit_comment}, {"block", _emit_block}, {"raw", _emit_raw} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

