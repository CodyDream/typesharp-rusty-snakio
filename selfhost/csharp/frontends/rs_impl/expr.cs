/// Expression tokenizer / recursive-descent parser for the C-style frontends.
/// 
/// The tokenizer recognises strings (including Rust raw strings and C# verbatim
/// strings), chars, numbers, names and operators.  ``_ExprParser`` is shared by
/// Rust and C#; language-specific behaviour is selected through its ``lang``
/// argument.  Anything unparseable becomes ``Expr("raw")`` rather than raising.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using lex._string_end;  // Python import, not a C# namespace
// using lex._char_end;  // Python import, not a C# namespace
namespace expr_27041e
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


    // @dataclass
    public class _Tok
    {
        public string kind;
        public string value;
        public int start;
        public int end;
    }

    public class _ExprParser
    {
        public Dictionary<string, object> _ATOM_HANDLERS = default;  // original initializer: new Dictionary<string, object> { {"punct", (self, t) => this._atom_paren()}, {"str", _atom_str}, {"char", _atom_char}, {"num", _atom_num}, {"name", _atom_name} }
        public object text;
        public string lang;
        public dynamic tokens;
        public int i;

        public _ExprParser(string text, string lang = "rust")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.text = text.Trim();
            this.lang = lang;
            this.tokens = this._tokenize(this.text);
            this.i = 0;
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        // @staticmethod
        public static List<_Tok> _tokenize(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<_Tok> @out = new List<_Tok>();
            var pos = 0;
            while (pos < text.Length)
            {
                var m = _TOK_RE.match(text, pos);
                if (m == null)
                {
                    @out.Add(new _Tok("bad", text[pos], pos, (pos + 1)));
                    pos = (pos + 1);
                    continue;
                }
                var kind = m.lastgroup;
                if (kind && (kind != "ws"))
                {
                    @out.Add(new _Tok(kind, m.group(), m.start(), m.end()));
                }
                pos = m.end();
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _tokenize");
        }

        public _Tok _peek()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((this.i < this.tokens.Count)) ? (this.tokens[this.i]) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _peek");
        }

        public _Tok _take()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            if (t == null)
            {
                throw new Exception(ValueError("unexpected end of expression"));
            }
            this.i = (this.i + 1);
            return t;
        #endif
            throw new System.NotImplementedException("bulk build: _take");
        }

        public bool _accept(string value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            if ((t != null) && (t.value == value))
            {
                this.i = (this.i + 1);
                return true;
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _accept");
        }

        public dynamic parse()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try
            {
                var e = this._binary(0);
                if (this.i < this.tokens.Count)
                {
                    throw new Exception(ValueError("leftover tokens"));
                }
                if (this.lang == "csharp")
                {
                    e = this._normalize_print(e);
                }
                return e;
            }
            catch (Exception e) when (e is Exception)
            {
                return ir.dynamic("raw", /* raw */ this.text);  // cross-module type(s): Expr
            }
        #endif
            throw new System.NotImplementedException("bulk build: parse");
        }

        public dynamic _binary(int min_prec)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var left = this._unary();
            while (true)
            {
                var t = this._peek();
                if (t == null)
                {
                    break;
                }
                var op = t.value;
                var prec = Program._PREC[op];
                if ((prec == null) || (prec < min_prec))
                {
                    break;
                }
                this._take();
                if (/* membership helper: _TYPE_OPERATORS */ false)
                {
                    List<string> parts = new List<string>();
                    while (true)
                    {
                        var q = this._peek();
                        if (q == null)
                        {
                            break;
                        }
                        if ((q.kind == "name") || (/* membership helper: _TYPE_PARTS */ false))
                        {
                            parts.Add(q.value);
                            this._take();
                        } else {
                            break;
                        }
                    }
                    left = ir.dynamic("cast", /* vtype */ ir.parse_type(string.Join("", parts)), /* right */ left);  // cross-module type(s): Expr
                } else {
                    var right = this._binary((prec + 1));
                    left = ir.binary(left, op, right);
                }
            }
            return left;
        #endif
            throw new System.NotImplementedException("bulk build: _binary");
        }

        public dynamic _unary()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._peek();
            if ((t != null) && (/* membership helper: _UNARY_OPS */ false))
            {
                this._take();
                return ir.dynamic("unary", /* op */ t.value, /* right */ this._unary());  // cross-module type(s): Expr
            }
            if ((((this.lang == "csharp") && (t != null)) && (t.kind == "name")) && (t.value == "new"))
            {
                this._take();
                List<string> parts = new List<string>();
                while (true)
                {
                    var q = this._peek();
                    if (q == null)
                    {
                        break;
                    }
                    if ((q.kind == "name") || (/* membership helper: _CS_NEW_TYPE_PARTS */ false))
                    {
                        parts.Add(q.value);
                        this._take();
                    } else {
                        break;
                    }
                }
                List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
                if ((this._peek() != null) && (this._peek().value == "("))
                {
                    args = this._args();
                    // array / collection initializer
                } else {
                    if ((this._peek() != null) && (this._peek().value == "{"))
                    {
                        this._take();
                        if ((this._peek() != null) && (this._peek().value != "}"))
                        {
                            args.Add(this._binary(0));
                            while (this._accept(","))
                            {
                                if ((this._peek() != null) && (this._peek().value == "}"))
                                {
                                    break;
                                }
                                args.Add(this._binary(0));
                            }
                        }
                        if (!this._accept("}"))
                        {
                            throw new Exception(ValueError("missing }"));
                        }
                    }
                }
                return ir.dynamic("new", /* value */ string.Join("", parts), /* args */ args);  // cross-module type(s): Expr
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
            var e = this._atom();
            while (true)
            {
                var t = this._peek();
                if (t == null)
                {
                    break;
                }
                if (t.value == "(")
                {
                    e = ir.call(e, this._args());
                } else {
                    if (t.value == "[")
                    {
                        this._take();
                        var idx = this._binary(0);
                        if (!this._accept("]"))
                        {
                            throw new Exception(ValueError("missing ]"));
                        }
                        e = ir.dynamic("index", /* target */ e, /* args */ new List<dynamic> { idx });  // cross-module type(s): Expr
                    } else {
                        if (t.value == ".")
                        {
                            this._take();
                            var name = this._take();
                            if (name.kind != "name")
                            {
                                throw new Exception(ValueError("expected field name"));
                            }
                            e = ir.dynamic("field", /* target */ e, /* value */ name.value);  // cross-module type(s): Expr
                        } else {
                            if ((this.lang == "rust") && (t.value == "::"))
                            {
                                this._take();
                                name = this._take();
                                if (name.kind != "name")
                                {
                                    throw new Exception(ValueError("expected path segment"));
                                }
                                e = ir.dynamic("field", /* target */ e, /* value */ name.value);  // cross-module type(s): Expr
                            } else {
                                break;
                            }
                        }
                    }
                }
            }
            return e;
        #endif
            throw new System.NotImplementedException("bulk build: _postfix");
        }

        public dynamic _atom_paren()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (this._accept(")"))
            {
                return ir.literal(null);
            }
            var e = this._binary(0);
            if (!this._accept(")"))
            {
                throw new Exception(ValueError("missing )"));
            }
            return e;
        #endif
            throw new System.NotImplementedException("bulk build: _atom_paren");
        }

        public dynamic _atom_str(_Tok t)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ir.literal(_decode_string(t.value));
        #endif
            throw new System.NotImplementedException("bulk build: _atom_str");
        }

        public dynamic _atom_char(_Tok t)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try
            {
                return ir.literal(ast.literal_eval(t.value));
            }
            catch (Exception e) when (e is Exception)
            {
                return ir.literal(t.value[/* 1:-1 */ null]);
            }
        #endif
            throw new System.NotImplementedException("bulk build: _atom_char");
        }

        public dynamic _atom_num(_Tok t)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ir.literal(_decode_number(t.value));
        #endif
            throw new System.NotImplementedException("bulk build: _atom_num");
        }

        public dynamic _atom_name(_Tok t)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value = t.value;
            if (value == "true")
            {
                return ir.literal(true);
            }
            if (value == "false")
            {
                return ir.literal(false);
            }
            if ((this.lang == "csharp") && (value == "null"))
            {
                return ir.literal(null);
            }
            if ((this.lang == "rust") && this._accept("!"))
            {
                if ((this._peek() != null) && (this._peek().value == "["))
                {
                    this._take();
                    List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
                    if ((this._peek() != null) && (this._peek().value != "]"))
                    {
                        args.Add(this._binary(0));
                        while (this._accept(","))
                        {
                            args.Add(this._binary(0));
                        }
                    }
                    if (!this._accept("]"))
                    {
                        throw new Exception(ValueError("missing ]"));
                    }
                    return ir.call(ir.ident(value), args);
                }
                if ((this._peek() != null) && (this._peek().value == "("))
                {
                    var name = ((/* membership helper: _PRINT_MACROS */ false)) ? ("print") : (value);
                    return ir.call(ir.ident(name), this._args());
                }
                throw new Exception(ValueError("unsupported macro"));
            }
            return ir.ident(value);
        #endif
            throw new System.NotImplementedException("bulk build: _atom_name");
        }

        public dynamic _atom()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = this._take();
            if (t.value == "(")
            {
                return this._atom_paren();
            }
            var handler = this._ATOM_HANDLERS[t.kind];
            if (handler == null)
            {
                throw new Exception(ValueError(("unexpected token " + (t.value).ToString())));
            }
            return handler(this, t);
        #endif
            throw new System.NotImplementedException("bulk build: _atom");
        }

        public List<dynamic> _args()  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!this._accept("("))
            {
                throw new Exception(ValueError("expected ("));
            }
            List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
            if (this._accept(")"))
            {
                return args;
            }
            while (true)
            {
                args.Add(this._binary(0));
                if (this._accept(")"))
                {
                    break;
                }
                if (!this._accept(","))
                {
                    throw new Exception(ValueError("expected , or )"));
                }
                if (this._accept(")"))
                {
                    break;
                }
            }
            return args;
        #endif
            throw new System.NotImplementedException("bulk build: _args");
        }

        public dynamic _normalize_print(dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (e == null)
            {
                return null;
            }
            e.left = this._normalize_print(e.left);
            e.right = this._normalize_print(e.right);
            e.target = this._normalize_print(e.target);
            e.args = e.args.Select(a => this._normalize_print(a)).ToList();  // type: ignore[misc]
            if (((((e.kind == "call") && (e.target != null)) && (e.target.kind == "field")) && (/* membership helper: _PRINT_FIELD_METHODS */ false)) && this._is_console(e.target.target))
            {
                e.target = ir.ident("print");
            }
            return e;
        #endif
            throw new System.NotImplementedException("bulk build: _normalize_print");
        }

        // @staticmethod
        public static bool _is_console(dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (e == null)
            {
                return false;
            }
            if (e.kind == "ident")
            {
                return (e.value == "Console");
            }
            if (e.kind == "field")
            {
                return ((e.value == "Console") || _ExprParser._is_console(e.target));
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _is_console");
        }
    }

    public static partial class Program
    {
        // original module constant _PREC = new Dictionary<string, int> { {"..", 0}, {"..=", 0}, {"as", 0}, {"||", 1}, {"??", 1}, {"&&", 2}, {"==", 3}, {"!=", 3}, {"<", 4}, {">", 4}, {"<=", 4}, {">=", 4}, {"|", 5}, {"^", 6}, {"&", 7}, {"<<", 8}, {">>", 8}, {"+", 9}, {"-", 9}, {"*", 10}, {"/", 10}, {"%", 10} }
        public static readonly dynamic _PREC = null;

        public static string _decode_string(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try
            {
                if (text.StartsWith("@\""))
                {
                    return text[/* 2:-1 */ null].Replace("\"\"", "\"");
                }
                var m = re.match("(?:[rR][bB]?|[bB][rR])?(#+)\"", text);
                if (m && m.group(1))
                {
                    var close = ("\"" + m.group(1));
                    var start = (text.index("\"") + 1);
                    return text[/* start:text.rfind(close) */ null];
                }
                if (text.StartsWith("$\""))
                {
                    text = ("\"" + text[/* 2: */ null]);
                }
                if (text.StartsWith(("r\"", "R\"", "b\"", "B\"")))
                {
                    text = text[/* 1: */ null];
                }
                return ast.literal_eval(text);
            }
            catch (Exception e) when (e is Exception)
            {
                return ((text.Length >= 2)) ? (text[/* 1:-1 */ null]) : (text);
            }
        #endif
            throw new System.NotImplementedException("bulk build: _decode_string");
        }

        public static dynamic _decode_number(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var s = text.Replace("_", "");
            var low = s.ToLower();
            if (low.StartsWith("0x"))
            {
                return Convert.ToInt32(s);
            }
            if (low.StartsWith("0b"))
            {
                return Convert.ToInt32(s);
            }
            if (low.StartsWith("0o"))
            {
                return Convert.ToInt32(s);
            }
            if (".eE".Select(ch => (s.Contains(ch))).Any(null) || low.EndsWith(("f", "d", "m")))
            {
                try
                {
                    return Convert.ToDouble(re.sub("[fFdDmM]$", "", s));
                }
                catch (Exception e) when (e is ValueError)
                {
                    return text;
                }
            }
            try
            {
                return Convert.ToInt32(re.sub("[lLuU]+$", "", s));
            }
            catch (Exception e) when (e is ValueError)
            {
                return text;
            }
        #endif
            throw new System.NotImplementedException("bulk build: _decode_number");
        }

        /// Parse one expression, falling back to ``Expr("raw")`` on any failure.
        public static dynamic _expr(string text, string lang = "rust")  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new _ExprParser(text, lang).parse();
        #endif
            throw new System.NotImplementedException("bulk build: _expr");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try  // package import (cli.py / tests)
            {
            }
            catch (Exception e) when (e is (ImportError, ValueError))
            {
                // direct import / script use
            }
            // re-exported for downstream modules
            var _TOK_RE = re.compile("\n    (?P<ws>\\s+)\n  | (?P<str>(?:[rR][bB]?|[bB][rR])?\\#*\"(?:\\\\.|[^\"\\\\])*\"|@\"(?:[^\"]|\"\")*\"|\\$\"(?:\\\\.|[^\"\\\\])*\")\n  | (?P<char>'(?:\\\\.|[^'\\\\])')\n  | (?P<num>0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|\n            \\d[\\d_]*\\.\\d[\\d_]*(?:[eE][+-]?\\d+)?[fFdDlLmM]?|\n            \\d[\\d_]*[eE][+-]?\\d+[fFdDlLmM]?|\\d[\\d_]*[fFdDlLmM]?)\n  | (?P<name>[A-Za-z_][A-Za-z_0-9]*)\n  | (?P<op><<|>>|::|->|=>|==|!=|<=|>=|&&|\\|\\||\\+=|-=|\\*=|/=|%=|\\.\\.=|\\.\\.|\\?\\?)\n  | (?P<punct>[+\\-*/%<>=!&|^~?:\\[\\]().,{};])\n", re.X);
            // Infix operators that consume a type spelling instead of a right expression.
            var _TYPE_OPERATORS = frozenset(("as"));
            // Rust macros whose output is the canonical ``print`` call.
            var _PRINT_MACROS = frozenset(("println", "print", "eprintln", "eprint"));
            // C# ``Console.<field>`` members that mean "print".
            var _PRINT_FIELD_METHODS = frozenset(("WriteLine", "Write"));
            // Unary prefixes accepted by both languages.
            var _UNARY_OPS = frozenset(("!", "-", "+", "~", "&", "*"));
            // Token kinds accepted inside a type spelling after ``as`` / ``new``.
            var _TYPE_PARTS = frozenset(new object[] { "name", "::", "<", ">", ",", "*", "&", "?", "[", "]" });
            var _CS_NEW_TYPE_PARTS = frozenset(new object[] { "name", ".", "<", ">", ",", "?", "[", "]" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

