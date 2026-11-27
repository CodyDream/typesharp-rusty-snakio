/// TypeScript expression parsing and print normalization.
/// 
/// ``ExprMixin`` supplies the expression half of the parser state machine.  All
/// expression kinds are produced through ``vibeir`` constructors; ``console.log``
/// (and friends) plus ``print``/``println`` normalize to ``call(ident("print"))``.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir.Expr;  // Python import, not a C# namespace
// using lex._Tok;  // Python import, not a C# namespace
// using lex._unescape;  // Python import, not a C# namespace
namespace expr_9f7282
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


    /// Expression methods for the composite TypeScript parser.
    public class ExprMixin
    {
        public dynamic _parse_expression(int min_prec = 1)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var left = this._parse_unary();
            var guard = 0;
            while (true)
            {
                guard = (guard + 1);
                if (guard > 10000)
                {
                    break;
                }
                var tok = this.peek();
                var prec = Program._PRECEDENCE[tok.value];
                if ((prec < min_prec) || (tok.kind == "eof"))
                {
                    break;
                }
                if (tok.value == "?")
                {
                    var tokens = this._read_until(new HashSet<string> { ";", ",", ")", "]", "}" });
                    left = dynamic("raw", /* raw */ this._join(tokens));  // cross-module type(s): Expr
                    continue;
                }
                var op = this.take().value;
                op = Program._OP_NORMALIZE[op];
                var right = this._parse_expression((prec + 1));
                left = vibeir.binary(left, op, right);
            }
            return left;
        #endif
            throw new System.NotImplementedException("bulk build: _parse_expression");
        }
        public dynamic _parse_unary()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var tok = this.peek();
            if ((tok.kind == "punct") && (/* membership helper: _UNARY_PREFIX_OPS */ false))
            {
                var op = this.take().value;
                return dynamic("unary", /* op */ op, /* right */ this._parse_unary());  // cross-module type(s): Expr
            }
            if ((tok.kind == "ident") && (/* membership helper: _KEYWORD_UNARY */ false))
            {
                var word = this.take().value;
                if (word == "new")
                {
                    List<string> name_parts = new List<string>();
                    while ((this.peek().kind == "ident") || this.at("."))
                    {
                        name_parts.Add(this.take().value);
                    }
                    var name = string.Join("", name_parts);
                    List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
                    if (this.at("("))
                    {
                        this.take();
                        args = this._parse_args(")");
                    }
                    return dynamic("new", /* value */ name, /* args */ args);  // cross-module type(s): Expr
                }
                var right = this._parse_unary();
                return dynamic("raw", /* raw */ $"{word} {_expr_text(right)}");  // cross-module type(s): Expr
            }
            return this._parse_postfix();
        #endif
            throw new System.NotImplementedException("bulk build: _parse_unary");
        }
        public dynamic _parse_postfix()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var expr = this._parse_primary();
            var guard = 0;
            while (guard < 10000)
            {
                guard = (guard + 1);
                var tok = this.peek();
                if (/* membership helper: _FIELD_OPS */ false)
                {
                    this.take();
                    var name = ((this.peek().kind == "ident")) ? (this.take().value) : ("");
                    expr = dynamic("field", /* value */ name, /* target */ expr);  // cross-module type(s): Expr
                } else {
                    if (tok.value == "[")
                    {
                        this.take();
                        var index = this._parse_expression();
                        this.accept("]");
                        expr = dynamic("index", /* target */ expr, /* args */ new List<dynamic> { index });  // cross-module type(s): Expr
                    } else {
                        if (tok.value == "(")
                        {
                            this.take();
                            var args = this._parse_args(")");
                            expr = this._make_call(expr, args);
                        } else {
                            if (System.Linq.Enumerable.Contains<object>(new object[] { "++", "--" }, tok.value))
                            {
                                var op = this.take().value;
                                expr = dynamic("raw", /* raw */ (_expr_text(expr) + op));  // cross-module type(s): Expr
                            } else {
                                if ((tok.kind == "ident") && (tok.value == "as"))
                                {
                                    this.take();
                                    var type_text = this._join(this._read_until(new HashSet<string> { ";", ",", ")", "]", "}", "?", "=", "&&", "||" }));
                                    expr = dynamic("cast", /* vtype */ vibeir.parse_type(type_text), /* right */ expr);  // cross-module type(s): Expr
                                } else {
                                    break;
                                }
                            }
                        }
                    }
                }
            }
            return expr;
        #endif
            throw new System.NotImplementedException("bulk build: _parse_postfix");
        }
        public dynamic _parse_primary()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var tok = this.take();
            if (tok.kind == "eof")
            {
                return dynamic("raw");  // cross-module type(s): Expr
            }
            // match (tok.kind, tok.value):
            //     case ['string', _]:
            //         return self._string_literal(tok)
            //     case ['number', _]:
            //         return self._number_literal(tok)
            //     case ['ident', _]:
            //         value = tok.value
            //         if value == 'true':
            //             return vibeir.literal(True)
            //         if value == 'false':
            //             return vibeir.literal(False)
            //         if value in ('null', 'undefined'):
            //             return vibeir.literal(None)
            //         return vibeir.ident(value)
            //     case [_, '(']:
            //         inner = self._parse_expression()
            //         self.accept(')')
            //         return inner
            //     case [_, '[']:
            //         return Expr('new', value='list', args=self._parse_args(']'))
            //     case [_, '{']:
            //         args: List[Expr] = []
            //         guard = 0
            //         while not self.at('}') and self.peek().kind != 'eof':
            //             guard += 1
            //             if guard > 1000:
            //                 break
            //             key_tok = self.take()
            //             key = key_tok.value
            //             if key_tok.kind == 'string':
            //                 key = self._string_value(key_tok)
            //             if self.accept(':'):
            //                 value_expr = self._parse_expression()
            //             else:
            //                 value_expr = vibeir.ident(key)
            //             args.append(vibeir.binary(vibeir.literal(key), ':', value_expr))
            //             if not self.accept(','):
            //                 break
            //         self.accept('}')
            //         return Expr('new', value='dict', args=args)
            //     case _:
            //         return Expr('raw', raw=tok.value)
        #endif
            throw new System.NotImplementedException("bulk build: _parse_primary");
        }
        public List<dynamic> _parse_args(string closing)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
            var guard = 0;
            while (!this.at(closing) && (this.peek().kind != "eof"))
            {
                guard = (guard + 1);
                if (guard > 10000)
                {
                    break;
                }
                var before = this.pos;
                if (this.accept("..."))
                {
                    var inner = this._parse_expression();
                    args.Add(dynamic("raw", /* raw */ ("..." + _expr_text(inner))));  // cross-module type(s): Expr
                } else {
                    args.Add(this._parse_expression());
                }
                if (this.pos == before)
                {
                    this.take();
                }
                if (!this.accept(","))
                {
                    break;
                }
            }
            this.accept(closing);
            return args;
        #endif
            throw new System.NotImplementedException("bulk build: _parse_args");
        }
        // @staticmethod
        public static string _string_value(dynamic tok)  // cross-module type(s): _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var raw = tok.value;
            var quote = (raw) ? (raw[0]) : ("\"");
            if ((raw.Count >= 2) && raw.EndsWith(quote))
            {
                return _unescape(raw[/* 1:-1 */ null]);
            }
            return _unescape(raw[/* 1: */ null]);
        #endif
            throw new System.NotImplementedException("bulk build: _string_value");
        }
        public dynamic _string_literal(dynamic tok)  // cross-module type(s): Expr, _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var raw = tok.value;
            if (raw.StartsWith("`") && (/* membership helper: raw */ false))
            {
                return dynamic("raw", /* raw */ raw);  // template with interpolation  // cross-module type(s): Expr
            }
            return vibeir.literal(this._string_value(tok));
        #endif
            throw new System.NotImplementedException("bulk build: _string_literal");
        }
        // @staticmethod
        public static dynamic _number_literal(dynamic tok)  // cross-module type(s): Expr, _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = tok.value.Replace("_", "");
            try
            {
                if (text.ToLower().StartsWith(("0x", "0b", "0o")))
                {
                    return vibeir.literal(Convert.ToInt32(text));
                }
                if (".eE".Select(ch => (/* membership helper: text */ false)).Any(null))
                {
                    return vibeir.literal(Convert.ToDouble(text));
                }
                return vibeir.literal(Convert.ToInt32(text));
            }
            catch (Exception e) when (e is (ValueError, OverflowError))
            {
                return dynamic("raw", /* raw */ tok.value);  // cross-module type(s): Expr
            }
        #endif
            throw new System.NotImplementedException("bulk build: _number_literal");
        }
        // @staticmethod
        public static dynamic _make_call(dynamic target, List<dynamic> args)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // console.log(...) and friends normalize to the canonical print call.
            if ((target.kind == "field") && (/* membership helper: _PRINT_LOG_METHODS */ false))
            {
                var owner = target.target;
                if (((owner != null) && (owner.kind == "ident")) && (owner.value == "console"))
                {
                    return vibeir.call(vibeir.ident("print"), args);
                }
            }
            if ((target.kind == "ident") && (/* membership helper: _PRINT_WORDS */ false))
            {
                return vibeir.call(vibeir.ident("print"), args);
            }
            return vibeir.call(target, args);
        #endif
            throw new System.NotImplementedException("bulk build: _make_call");
        }
    }

    public static partial class Program
    {
        // original module constant _PRECEDENCE = new Dictionary<string, int> { {"=", 1}, {"+=", 1}, {"-=", 1}, {"*=", 1}, {"/=", 1}, {"%=", 1}, {"??", 2}, {"||", 3}, {"&&", 4}, {"==", 5}, {"!=", 5}, {"===", 5}, {"!==", 5}, {"<", 6}, {">", 6}, {"<=", 6}, {">=", 6}, {"in", 6}, {"instanceof", 6}, {"|", 7}, {"^", 8}, {"&", 9}, {"<<", 10}, {">>", 10}, {">>>", 10}, {"+", 11}, {"-", 11}, {"*", 12}, {"/", 12}, {"%", 12}, {"**", 13} }
        public static readonly dynamic _PRECEDENCE = null;
        // original module constant _OP_NORMALIZE = new Dictionary<string, string> { {"===", "=="}, {"!==", "!="}, {"??", "||"} }
        public static readonly dynamic _OP_NORMALIZE = null;

        // -- expression rendering registry --------------------------------------------
        public static string _render_literal(dynamic expr)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value = expr.value;
            if (value == null)
            {
                return "null";
            }
            if (isinstance(value, @bool))
            {
                return (value) ? ("true") : ("false");
            }
            if (isinstance(value, str))
            {
                return (("\"" + value.Replace("\\", "\\\\").Replace("\"", "\\\"")) + "\"");
            }
            return (value).ToString();
        #endif
            throw new System.NotImplementedException("bulk build: _render_literal");
        }

        public static string _expr_text(dynamic expr)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (expr == null)
            {
                return "";
            }
            var renderer = _EXPR_TEXT_RENDERERS[expr.kind];
            if (renderer == null)
            {
                return (expr.raw || ((expr.value || "")).ToString());
            }
            return renderer(expr);
        #endif
            throw new System.NotImplementedException("bulk build: _expr_text");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // Operator spellings that collapse onto a canonical VibeIR operator.
            var _ASSIGN_OPS = frozenset(new object[] { "=", "+=", "-=", "*=", "/=", "%=", "&&=", "||=", "??=" });
            var _UNARY_PREFIX_OPS = frozenset(("!", "-", "+", "~", "++", "--"));
            var _KEYWORD_UNARY = frozenset(("new", "typeof", "void", "delete", "await"));
            var _FIELD_OPS = frozenset((".", "?."));
            var _PRINT_LOG_METHODS = frozenset(("log", "info", "warn", "error"));
            var _PRINT_WORDS = frozenset(("print", "println"));
            var _EXPR_TEXT_RENDERERS = new Dictionary<string, dynamic> { {"literal", _render_literal}, {"ident", e => ((e.value || "")).ToString()}, {"raw", e => e.raw}, {"binary", e => $"{_expr_text(e.left)} {e.op} {_expr_text(e.right)}"}, {"unary", e => $"{e.op}{_expr_text(e.right)}"}, {"field", e => $"{_expr_text(e.target)}.{e.value}"}, {"index", e => $"{_expr_text(e.target)}[{string.Join(", ", e.args.Select(a => _expr_text(a)))}]"}, {"call", e => $"{_expr_text(e.target)}({string.Join(", ", e.args.Select(a => _expr_text(a)))})"}, {"new", e => $"new {e.value}({string.Join(", ", e.args.Select(a => _expr_text(a)))})"} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

