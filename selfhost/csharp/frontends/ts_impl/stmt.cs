/// TypeScript statements, blocks and keyword dispatch.
/// 
/// Keyword-led statements are dispatched through ``_ITEM_HANDLERS`` (keyed by the
/// leading identifier); modifiers, ``export`` and ``async function`` are peeled
/// first.  The final fallback, ``_parse_expr_or_raw`` / ``_raw_statement``, keeps
/// unrecognised statements as ``Stmt("raw")`` so nothing is silently dropped.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir.Function;  // Python import, not a C# namespace
// using vibeir.Import;  // Python import, not a C# namespace
// using vibeir.Stmt;  // Python import, not a C# namespace
// using vibeir.TypeDecl;  // Python import, not a C# namespace
// using expr.ExprMixin;  // Python import, not a C# namespace
// using expr._expr_text;  // Python import, not a C# namespace
// using expr._ASSIGN_OPS;  // Python import, not a C# namespace
// using lex._MODIFIERS;  // Python import, not a C# namespace
// using lex._Tok;  // Python import, not a C# namespace
namespace stmt_4b3ccd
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


    // extends ExprMixin
    /// Statement methods for the composite TypeScript parser.
    public class StmtMixin
    {
        public ValueTuple<object, int> _parse_var()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var kw = this.take().value;
            var mutable = (kw != "const");
            if (this.peek().kind != "ident")
            {
                return this._raw_statement();
            }
            List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Stmt
            var guard = 0;
            while (true)
            {
                guard = (guard + 1);
                if (guard > 1000)
                {
                    break;
                }
                var name_tok = this.take();
                var name = name_tok.value;
                if (name_tok.kind != "ident")
                {
                    break;
                }
                var vtype = null;
                if (this.accept(":"))
                {
                    vtype = vibeir.parse_type(this._join(this._read_until(new HashSet<string> { ",", "=", ";", ")" })));
                }
                var expr = null;
                if (this.accept("="))
                {
                    expr = this._parse_expression();
                }
                this.known.Add(name);
                @out.Add(dynamic("var", /* name */ name, /* vtype */ vtype, /* expr */ expr, /* mutable */ mutable));  // cross-module type(s): Stmt
                if (!this.accept(","))
                {
                    break;
                }
            }
            this.accept(";");
            return (((@out.Count == 1)) ? (@out[0]) : (@out), this.prev_line());
        #endif
            throw new System.NotImplementedException("bulk build: _parse_var");
        }
        public ValueTuple<dynamic, int> _parse_jump()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var word = this.take().value;
            var expr = null;
            if (((((word == "return") && !this.at(";")) && !this.at("}")) && (this.peek().kind != "eof")) && (this.peek().line == this.prev_line()))
            {
                expr = this._parse_expression();
            }
            this.accept(";");
            return (dynamic(word, /* expr */ expr), this.prev_line());  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_jump");
        }
        public ValueTuple<dynamic, int> _parse_if()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.take();  // if
            var cond = null;
            if (this.accept("("))
            {
                cond = this._parse_expression();
                this.accept(")");
            }
            (body, end_line) = this._parse_body_or_single();
            List<dynamic> orelse = new List<dynamic>();  // cross-module type(s): Stmt
            if (this.accept("else"))
            {
                if (this.at("if"))
                {
                    (nested, nested_end) = this._parse_if();
                    orelse = new List<dynamic> { nested };  // type: ignore[list-item]
                    var end_line = nested_end;
                } else {
                    (orelse, end_line) = this._parse_body_or_single();
                }
            }
            return (dynamic("if", /* cond */ cond, /* body */ body, /* orelse */ orelse), end_line);  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_if");
        }
        public ValueTuple<dynamic, int> _parse_for()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.take();  // for
            var name = "";
            dynamic init_stmt = null;  // cross-module type(s): Stmt
            var iterable = null;
            var cond = null;
            var update = null;
            this.accept("(");
            if (System.Linq.Enumerable.Contains<object>(new object[] { "const", "let", "var" }, this.peek().value))
            {
                var kw = this.take().value;
                name = ((this.peek().kind == "ident")) ? (this.take().value) : ("");
                var vtype = null;
                if (this.accept(":"))
                {
                    vtype = vibeir.parse_type(this._join(this._read_until(new HashSet<string> { "of", "in", "=", ";", ")" })));
                }
                var init_expr = null;
                if (this.accept("="))
                {
                    init_expr = this._parse_expression();
                }
                if (name)
                {
                    this.known.Add(name);
                    init_stmt = dynamic("var", /* name */ name, /* vtype */ vtype, /* expr */ init_expr, /* mutable */ (kw != "const"));  // cross-module type(s): Stmt
                }
            } else {
                if (this.peek().kind == "ident")
                {
                    name = this.take().value;
                }
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "of", "in" }, this.peek().value))
            {
                this.take();
                iterable = this._parse_expression();
                this.accept(")");
                (body, end_line) = this._parse_body_or_single();
                return (dynamic("for", /* name */ name, /* expr */ iterable, /* body */ body), end_line);  // cross-module type(s): Stmt
            }
            // C-style for: represented as a while loop with init/update in the body.
            this.accept(";");
            cond = this._parse_expression();
            this.accept(";");
            update = this._parse_expression();
            this.accept(")");
            (body, end_line) = this._parse_body_or_single();
            if (init_stmt != null)
            {
                var body = (new List<dynamic> { init_stmt } + body);
            }
            if (update != null)
            {
                body = (body + new List<dynamic> { dynamic("expr", /* expr */ update) });  // cross-module type(s): Stmt
            }
            return (dynamic("while", /* cond */ cond, /* body */ body), end_line);  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_for");
        }
        public ValueTuple<dynamic, int> _parse_while()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.take();  // while
            var cond = null;
            if (this.accept("("))
            {
                cond = this._parse_expression();
                this.accept(")");
            }
            (body, end_line) = this._parse_body_or_single();
            return (dynamic("while", /* cond */ cond, /* body */ body), end_line);  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_while");
        }
        public ValueTuple<dynamic, int> _raw_statement()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var start_line = this.peek().line;
            List<dynamic> tokens = new List<dynamic>();  // cross-module type(s): _Tok
            var depth = 0;
            var guard = 0;
            while (this.peek().kind != "eof")
            {
                guard = (guard + 1);
                if (guard > 100000)
                {
                    break;
                }
                var tok = this.peek();
                if ((depth == 0) && (tok.value == ";"))
                {
                    this.take();
                    break;
                }
                if ((depth == 0) && (tok.value == "}"))
                {
                    break;
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "(", "[", "{" }, tok.value))
                {
                    depth = (depth + 1);
                } else {
                    if ((System.Linq.Enumerable.Contains<object>(new object[] { ")", "]", "}" }, tok.value)))
                    {
                        depth = Math.Max(0, (depth - 1));
                    }
                }
                tokens.Add(this.take());
            }
            var raw = this._join(tokens);
            return (dynamic("raw", /* raw */ raw), (tokens) ? (this.prev_line()) : (start_line));  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _raw_statement");
        }
        public ValueTuple<object, int> _parse_expr_or_raw()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var start = this.pos;
            var start_line = this.peek().line;
            var expr = this._parse_expression();
            var tok = this.peek();
            if (((tok.kind == "eof") || (System.Linq.Enumerable.Contains<object>(new object[] { ";", "}" }, tok.value))) || (tok.line > start_line))
            {
                this.accept(";");
                var end_line = this.prev_line();
                // Assignment statements are expressed with an '=' binary node.
                if ((expr.kind == "binary") && (/* membership helper: _ASSIGN_OPS */ false))
                {
                    var op = expr.op;
                    var right = expr.right;
                    if (op != "=")
                    {
                        right = vibeir.binary(expr.left, op[/* :-1 */ null], expr.right);  // type: ignore[arg-type]
                    }
                    return (dynamic("assign", /* target */ expr.left, /* expr */ right), end_line);  // type: ignore[arg-type]  // cross-module type(s): Stmt
                }
                if ((expr.kind == "unary") && (/* membership helper: _INC_DEC_OPS */ false))
                {
                    return (dynamic("assign", /* target */ expr.right, /* expr */ vibeir.binary(expr.right, expr.op[/* :-1 */ null], vibeir.literal(1))), end_line);  // cross-module type(s): Stmt
                } else {
                    // type: ignore[arg-type]
                }
                return (dynamic("expr", /* expr */ expr), end_line);  // cross-module type(s): Stmt
            }
            // Unparsed construct: keep the whole statement verbatim.
            this.pos = start;
            return this._raw_statement();
        #endif
            throw new System.NotImplementedException("bulk build: _parse_expr_or_raw");
        }
        public ValueTuple<List<dynamic>, int> _parse_block()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var open_tok = this.take();  // '{'
            var items = this._parse_items(/* stop_at_brace */ true);
            var close = (this.accept("}") || open_tok);
            return (this._items_to_stmts(items), close.line);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_block");
        }
        public ValueTuple<List<dynamic>, int> _parse_body_or_single()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (this.at("{"))
            {
                return this._parse_block();
            }
            var start = this.peek().line;
            (item, end_line) = this._parse_item();
            if (isinstance(item, list))
            {
                return (this._items_to_stmts(item), end_line);
            }
            return (this._items_to_stmts(new List<dynamic> { item }), Math.Max(end_line, start));
        #endif
            throw new System.NotImplementedException("bulk build: _parse_body_or_single");
        }
        public ValueTuple<object, int> _parse_item(string visibility = "")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var tok = this.peek();
            if (tok.kind == "eof")
            {
                return (dynamic("raw"), tok.line);  // cross-module type(s): Stmt
            }
            if (tok.kind == "ident")
            {
                var word = tok.value;
                if (/* membership helper: _MODIFIERS */ false)
                {
                    this.take();
                    var new_vis = ((System.Linq.Enumerable.Contains<object>(new object[] { "public", "private", "protected" }, word))) ? (word) : (visibility);
                    (item, end) = this._parse_item(new_vis);
                    if (isinstance(item, dynamic) && new_vis)  // cross-module type(s): Function
                    {
                        item.visibility = new_vis;
                    }
                    if (isinstance(item, dynamic) && new_vis)  // cross-module type(s): TypeDecl
                    {
                        item.name = item.name;  // visibility has no dynamic slot  // cross-module type(s): TypeDecl
                    }
                    return (item, end);
                }
                if (word == "export")
                {
                    this.take();
                    this.accept("default");
                    (item, end) = this._parse_item((visibility || "public"));
                    if (isinstance(item, dynamic) && !item.visibility)  // cross-module type(s): Function
                    {
                        item.visibility = "public";
                    }
                    return (item, end);
                }
                if ((word == "async") && (this.peek(1).value == "function"))
                {
                    this.take();
                    return this._parse_function(visibility, /* is_async */ true);
                }
                var handler = _ITEM_HANDLERS[word];
                if (handler != null)
                {
                    return handler(this, visibility);
                }
                if (/* membership helper: _VAR_WORDS */ false)
                {
                    return this._parse_var();
                }
                if (/* membership helper: _JUMP_WORDS */ false)
                {
                    return this._parse_jump();
                }
            }
            if (this.at("{"))
            {
                (body, end_line) = this._parse_block();
                return (dynamic("block", /* body */ body), end_line);  // cross-module type(s): Stmt
            }
            if ((tok.kind == "punct") && (System.Linq.Enumerable.Contains<object>(new object[] { ";", "}" }, tok.value)))
            {
                this.take();
                return (dynamic("block", /* body */ new List<dynamic>()), this.prev_line());  // cross-module type(s): Stmt
            }
            return this._parse_expr_or_raw();
        #endif
            throw new System.NotImplementedException("bulk build: _parse_item");
        }
    }

    public static partial class Program
    {
        // duck type: _parse_import()
        public static dynamic _item_import(dynamic self, dynamic visibility)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_import();
        #endif
            throw new System.NotImplementedException("bulk build: _item_import");
        }

        // duck type: _parse_function()
        public static dynamic _item_function(dynamic self, dynamic visibility)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_function(visibility);
        #endif
            throw new System.NotImplementedException("bulk build: _item_function");
        }

        // duck type: _parse_class()
        public static dynamic _item_class(dynamic self, dynamic visibility)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_class(visibility, /* kind */ "class");
        #endif
            throw new System.NotImplementedException("bulk build: _item_class");
        }

        // duck type: _parse_class()
        public static dynamic _item_interface(dynamic self, dynamic visibility)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_class(visibility, /* kind */ "interface");
        #endif
            throw new System.NotImplementedException("bulk build: _item_interface");
        }

        // duck type: _parse_if()
        public static ValueTuple<dynamic, int> _item_if(dynamic self, dynamic visibility)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_if();
        #endif
            throw new System.NotImplementedException("bulk build: _item_if");
        }

        // duck type: _parse_for()
        public static ValueTuple<dynamic, int> _item_for(dynamic self, dynamic visibility)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_for();
        #endif
            throw new System.NotImplementedException("bulk build: _item_for");
        }

        // duck type: _parse_while()
        public static ValueTuple<dynamic, int> _item_while(dynamic self, dynamic visibility)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_while();
        #endif
            throw new System.NotImplementedException("bulk build: _item_while");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _VAR_WORDS = frozenset(("const", "let", "var"));
            var _JUMP_WORDS = frozenset(("return", "break", "continue"));
            var _INC_DEC_OPS = frozenset(("++", "--"));
            var _ITEM_HANDLERS = new Dictionary<string, dynamic> { {"import", _item_import}, {"function", _item_function}, {"class", _item_class}, {"interface", _item_interface}, {"if", _item_if}, {"for", _item_for}, {"while", _item_while} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

