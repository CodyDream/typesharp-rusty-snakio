/// C++ expression tokenizer / recursive-descent parser.
/// 
/// Supports literals, identifiers, calls, indexing, fields, casts (C-style and
/// named ``*_cast<T>``), ``new`` and unary/binary operators.  Unknown spellings
/// become ``Expr("raw")`` so no source text is dropped.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
namespace expr_555557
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


    public class _ExprParser
    {
        public string text;
        public dynamic tokens;
        public int pos;
        public dynamic cast_prefix;

        public _ExprParser(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.text = text;
            this.tokens = _tokenize(text);
            this.pos = 0;
            // multi-character casts (static_cast<T>(x)) are handled by a pre-check
            this.cast_prefix = null;
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public ValueTuple<string, string> _peek(int offset = 0)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var idx = (this.pos + offset);
            return ((idx < this.tokens.Count)) ? (this.tokens[idx]) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _peek");
        }

        public string _tok()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            if (t == null)
            {
                return null;
            }
            this.pos = (this.pos + 1);
            return t[1];
        #endif
            throw new System.NotImplementedException("bulk build: _tok");
        }

        public bool _is_op(string value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            return ((t != null) && (t[1] == value));
        #endif
            throw new System.NotImplementedException("bulk build: _is_op");
        }

        public bool _take_op(string value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (this._is_op(value))
            {
                this.pos = (this.pos + 1);
                return true;
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _take_op");
        }

        public int? _match_close(int open_at, string opener, string closer)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var depth = 0;
            foreach (var j in Enumerable.Range(0, open_at))
            {
                var tok = this.tokens[j][1];
                if (tok == opener)
                {
                    depth = (depth + 1);
                } else {
                    if (tok == closer)
                    {
                        depth = (depth - 1);
                        if (depth == 0)
                        {
                            return j;
                        }
                    }
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _match_close");
        }

        public dynamic _level(dynamic sub, ValueTuple<string> ops)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var left = sub();
            while (true)
            {
                var t = this._peek();
                if ((t == null) || !(/* membership helper: ops */ false))
                {
                    return left;
                }
                var op = this._tok();
                left = vibeir.binary(left, (op || ""), sub());
            }
        #endif
            throw new System.NotImplementedException("bulk build: _level");
        }

        public dynamic parse()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!this.tokens)
            {
                return vibeir.dynamic("raw", /* raw */ this.text.Trim());  // cross-module type(s): Expr
            }
            if (this.tokens.Select(t => (t[1] == "?")).Any(null))
            {
                return vibeir.dynamic("raw", /* raw */ this.text.Trim());  // cross-module type(s): Expr
            }
            // named casts: static_cast<int>(x), reinterpret_cast<T*>(p), ...
            var c = this._named_cast();
            if (c != null)
            {
                return c;
            }
            var e = this._assignment();
            if (this.pos < this.tokens.Count)
            {
                return vibeir.dynamic("raw", /* raw */ this.text.Trim());  // cross-module type(s): Expr
            }
            return e;
        #endif
            throw new System.NotImplementedException("bulk build: parse");
        }

        public dynamic _named_cast()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            if (((t == null) || (t[0] != "ident")) || !t[1].EndsWith("_cast"))
            {
                return null;
            }
            if ((this._peek(1) == null) || (this._peek(1)[1] != "<"))
            {
                return null;
            }
            var save = this.pos;
            this.pos = (this.pos + 2);
            (depth, parts) = (1, new List<dynamic>());
            while ((this.pos < this.tokens.Count) && depth)
            {
                var tok = this._tok();
                if (tok == "<")
                {
                    depth = (depth + 1);
                } else {
                    if (tok == ">")
                    {
                        depth = (depth - 1);
                        if (depth == 0)
                        {
                            break;
                        }
                    }
                }
                if (tok != null)
                {
                    parts.Add(tok);
                }
            }
            var vtype = _convert_type(string.Join("", parts));
            if (this._take_op("("))
            {
                var inner = this._assignment();
                this._take_op(")");
                return vibeir.dynamic("cast", /* vtype */ vtype, /* right */ inner);  // cross-module type(s): Expr
            }
            this.pos = save;
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _named_cast");
        }

        public dynamic _precedence(int index)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (index >= Program._PRECEDENCE_LEVELS.Count)
            {
                return this._unary();
            }
            var sub = () => this._precedence((index + 1));
            return this._level(sub, Program._PRECEDENCE_LEVELS[index]);
        #endif
            throw new System.NotImplementedException("bulk build: _precedence");
        }

        public dynamic _assignment()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var left = this._precedence(0);
            var t = this._peek();
            if ((t != null) && (/* membership helper: _ASSIGNMENT_OPS */ false))
            {
                var op = (this._tok() || "=");
                var right = this._assignment();
                op = (op.EndsWith("=")) ? (op[/* :-1 */ null]) : (op);
                return vibeir.binary(left, op, right);
            }
            return left;
        #endif
            throw new System.NotImplementedException("bulk build: _assignment");
        }

        public dynamic _unary()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            if (t == null)
            {
                return vibeir.dynamic("raw", /* raw */ this.text.Trim());  // cross-module type(s): Expr
            }
            var op = t[1];
            if (/* membership helper: _UNARY_OPS */ false)
            {
                this.pos = (this.pos + 1);
                return vibeir.dynamic("unary", /* op */ op, /* right */ this._unary());  // cross-module type(s): Expr
            }
            if (op == "new")
            {
                this.pos = (this.pos + 1);
                List<string> type_parts = new List<string>();
                while (true)
                {
                    var nt = this._peek();
                    if ((nt == null) || (System.Linq.Enumerable.Contains<object>(new object[] { "(", ")", ",", ";", "=", "+", "-", "*", "/" }, nt[1])))
                    {
                        break;
                    }
                    type_parts.Add((this._tok() || ""));
                }
                var name = string.Join("", type_parts);
                var args = (this._take_op("(")) ? (this._call_args()) : (new List<dynamic>());
                return vibeir.dynamic("new", /* value */ name, /* args */ args);  // cross-module type(s): Expr
            }
            if (op == "sizeof")
            {
                this.pos = (this.pos + 1);
                return vibeir.dynamic("raw", /* raw */ this.text.Trim());  // cross-module type(s): Expr
            }
            // C-style cast: (int)x
            if (op == "(")
            {
                var close = this._match_close(this.pos, "(", ")");
                if ((close != null) && ((close + 1) < this.tokens.Count))
                {
                    var inner_tokens = this.tokens[/* self.pos + 1:close */ null];
                    var spelling = string.Join("", inner_tokens.Select(t => t[1]));
                    if ((inner_tokens && ((inner_tokens[0][0] == "ident") || (System.Linq.Enumerable.Contains<object>(new object[] { "*", "&" }, inner_tokens[0][1])))) && _is_type_spelling(spelling))
                    {
                        this.pos = (close + 1);
                        var vt = _convert_type(spelling);
                        return vibeir.dynamic("cast", /* vtype */ vt, /* right */ this._unary());  // cross-module type(s): Expr
                    }
                }
            }
            return this._postfix();
        #endif
            throw new System.NotImplementedException("bulk build: _unary");
        }

        public dynamic _postfix()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var e = this._primary();
            while (true)
            {
                if (this._take_op("("))
                {
                    e = vibeir.call(e, this._call_args());
                    continue;
                }
                if (this._take_op("["))
                {
                    var idx = this._assignment();
                    this._take_op("]");
                    e = vibeir.dynamic("index", /* target */ e, /* args */ new List<dynamic> { idx });  // cross-module type(s): Expr
                    continue;
                }
                if (this._is_op(".") || this._is_op("->"))
                {
                    this.pos = (this.pos + 1);
                    var name = this._tok();
                    e = vibeir.dynamic("field", /* value */ (name || ""), /* target */ e);  // cross-module type(s): Expr
                    continue;
                }
                if (this._is_op("++") || this._is_op("--"))
                {
                    var op = (this._tok() || "++");
                    e = vibeir.dynamic("unary", /* op */ ("post" + op), /* right */ e);  // cross-module type(s): Expr
                    continue;
                }
                return e;
            }
        #endif
            throw new System.NotImplementedException("bulk build: _postfix");
        }

        public List<dynamic> _call_args()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
            if (this._take_op(")"))
            {
                return args;
            }
            while (this.pos < this.tokens.Count)
            {
                args.Add(this._assignment());
                if (this._take_op(","))
                {
                    continue;
                }
                this._take_op(")");
                break;
            }
            return args;
        #endif
            throw new System.NotImplementedException("bulk build: _call_args");
        }

        public dynamic _primary()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            if (t == null)
            {
                return vibeir.dynamic("raw", /* raw */ this.text.Trim());  // cross-module type(s): Expr
            }
            (kind, value) = t;
            this.pos = (this.pos + 1);
            // match (kind, value):
            //     case ['str', _]:
            //         return vibeir.literal(_decode_literal(value))
            //     case ['char', _]:
            //         return vibeir.literal(_decode_literal(value))
            //     case ['num', _]:
            //         low = value.lower()
            //         if low in ('true', 'false'):
            //             return vibeir.literal(low == 'true')
            //         if any((ch in low for ch in '.ef')) and (not low.startswith('0x')):
            //             try:
            //                 return vibeir.literal(float(re.sub('[fFdDlLuU]$', '', value)))
            //             except ValueError:
            //                 return vibeir.Expr('raw', raw=value)
            //         try:
            //             return vibeir.literal(int(re.sub('[uUlL]+$', '', value), 0))
            //         except ValueError:
            //             return vibeir.Expr('raw', raw=value)
            //     case ['ident', _]:
            //         low = value.lower()
            //         if low in ('true', 'false'):
            //             return vibeir.literal(low == 'true')
            //         if low in ('nullptr', 'null', 'nullprt'):
            //             return vibeir.literal(None)
            //         return vibeir.ident(value)
            //     case [_, '(']:
            //         inner = self._assignment()
            //         self._take_op(')')
            //         return inner
            //     case _:
            //         return vibeir.Expr('raw', raw=value)
        #endif
            throw new System.NotImplementedException("bulk build: _primary");
        }
    }

    public static partial class Program
    {
        // original module constant _ESCAPES = new Dictionary<string, string> { {"n", "\n"}, {"t", "\t"}, {"r", "\r"}, {"0", "\0"}, {"a", "\u0007"}, {"b", "\u0008"}, {"f", "\u000c"}, {"v", "\u000b"}, {"\\", "\\"}, {"\"", "\""}, {"'", "'"}, {"?", "?"} }
        public static readonly dynamic _ESCAPES = null;
        // original module constant _PRECEDENCE_LEVELS = new object[] { ("||"), ("&&"), ("|"), ("^"), ("&"), ("==", "!="), ("<", ">", "<=", ">="), ("<<", ">>"), ("+", "-"), ("*", "/", "%") }
        public static readonly dynamic _PRECEDENCE_LEVELS = null;

        public static List<ValueTuple<string, string>> _tokenize(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<ValueTuple<string, string>> @out = new List<ValueTuple<string, string>>();
            foreach (var m in _TOKEN_RE.finditer(text))
            {
                var kind = (m.lastgroup || "");
                if (System.Linq.Enumerable.Contains<object>(new object[] { "str", "char", "num", "ident", "op", "other" }, kind))
                {
                    @out.Add((kind, m.group()));
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _tokenize");
        }

        public static string _decode_literal(string token)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var body = token[/* 1:-1 */ null];
            List<string> @out = new List<string>();
            var i = 0;
            while (i < body.Count)
            {
                if ((body[i] == "\\") && ((i + 1) < body.Count))
                {
                    @out.Add(Program._ESCAPES[body[(i + 1)]]);
                    i = (i + 2);
                } else {
                    @out.Add(body[i]);
                    i = (i + 1);
                }
            }
            return string.Join("", @out);
        #endif
            throw new System.NotImplementedException("bulk build: _decode_literal");
        }

        /// Parse a small C++ expression into VibeIR.
        public static dynamic parse_expr(string text)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new _ExprParser(text).parse();
        #endif
            throw new System.NotImplementedException("bulk build: parse_expr");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _TOKEN_RE = re.compile("\n      \\s+\n    | (?P<str>\"(?:\\\\.|[^\"\\\\])*\")\n    | (?P<char>'(?:\\\\.|[^'\\\\])*')\n    | (?P<num>0[xX][0-9a-fA-F]+[uUlL]*|(?:\\d+\\.\\d*|\\.\\d+|\\d+)(?:[eE][+-]?\\d+)?[fFdDlLuU]*)\n    | (?P<ident>[A-Za-z_]\\w*(?:::[A-Za-z_]\\w*)*)\n    | (?P<op><<=|>>=|\\+\\+|--|->|<<|>>|<=|>=|==|!=|&&|\\|\\||\\+=|-=|\\*=|/=|%=|&=|\\|=|\\^=|::|[+\\-*/%=<>!&|^~?:,.()\\[\\]])\n    | (?P<other>.)\n    ", re.X);
            var _UNARY_OPS = frozenset(new object[] { "!", "~", "-", "+", "++", "--", "*", "&" });
            var _ASSIGNMENT_OPS = frozenset(new object[] { "=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>=" });
            // -- precedence ladder --------------------------------------------------------
            // Each level delegates to the next; the table keeps the ordering explicit and
            // replaces a chain of one-line wrapper methods.
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

