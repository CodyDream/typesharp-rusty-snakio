/// C++ statement parsing.
/// 
/// ``_parse_statement`` dispatches through an ordered registry of
/// ``(matcher, handler)`` pairs keyed by statement shape (multi-statement line,
/// cout stream, jumps, control flow, declarations, assignments, ++/-- ...).  The
/// final fallback always yields ``Stmt("raw")`` (or a raw-flagged expression) so
/// no source line is silently dropped.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using decl._find_assignment;  // Python import, not a C# namespace
// using decl._find_declarator;  // Python import, not a C# namespace
// using decl._parse_declarators;  // Python import, not a C# namespace
// using decl._split_semicolons;  // Python import, not a C# namespace
// using expr.parse_expr;  // Python import, not a C# namespace
// using lex.Seg;  // Python import, not a C# namespace
namespace stmt_f7d570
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


    /// Statement methods for the composite C++ parser.
    public class StmtMixin
    {
        public List<dynamic> _body_or_single(string tail)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            tail = tail.Trim();
            if (tail)
            {
                List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Stmt
                foreach (var piece in _split_semicolons(tail))
                {
                    if (piece)
                    {
                        @out.AddRange(this._parse_statement(piece, dynamic(piece, piece, 0)));  // cross-module type(s): Seg
                    }
                }
                return @out;
            }
            if ((this.i < this.segs.Count) && (this.segs[this.i].code.Trim() == "{"))
            {
                var brace_comments = list(this.segs[this.i].comments);
                this.i = (this.i + 1);
                var inner = this.parse_items(true);
                var body = inner.Where(x => isinstance(x, vibeir.dynamic)).Select(x => x).ToList();  // cross-module type(s): Stmt
                if (brace_comments)
                {
                    body.Insert(0, vibeir.dynamic("comment", /* comments */ brace_comments));  // cross-module type(s): Stmt
                }
                return body;
            }
            if (this.i < this.segs.Count)
            {
                var seg = this.segs[this.i];
                var code = seg.code.Trim();
                if ((code && (code != "}")) && !code.StartsWith("else"))
                {
                    this.i = (this.i + 1);
                    return this._parse_statement(code, seg);
                }
            }
            return new List<dynamic>();
        #endif
            throw new System.NotImplementedException("bulk build: _body_or_single");
        }
        public List<dynamic> _parse_if(string code)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _IF_RE.match(code);
            if (!m)
            {
                return new List<dynamic> { vibeir.dynamic("raw", /* raw */ code) };  // cross-module type(s): Stmt
            }
            var body = this._body_or_single(m.group("tail"));
            List<dynamic> orelse = new List<dynamic>();  // cross-module type(s): Stmt
            if (this.i < this.segs.Count)
            {
                var nxt = this.segs[this.i].code.Trim();
                if ((nxt == "else") || nxt.StartsWith("else "))
                {
                    this.i = (this.i + 1);
                    var rest = (nxt.StartsWith("else ")) ? (nxt[/* 4: */ null].Trim()) : ("");
                    if (rest.StartsWith("if "))
                    {
                        orelse = this._parse_if(rest);
                    } else {
                        if (rest)
                        {
                            orelse = this._body_or_single(rest);
                        } else {
                            orelse = this._body_or_single("");
                        }
                    }
                }
            }
            return new List<dynamic> { vibeir.dynamic("if", /* cond */ parse_expr(m.group("cond")), /* body */ body, /* orelse */ orelse, /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_if");
        }
        public List<dynamic> _parse_while(string code)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _WHILE_RE.match(code);
            if (!m)
            {
                return new List<dynamic> { vibeir.dynamic("raw", /* raw */ code) };  // cross-module type(s): Stmt
            }
            return new List<dynamic> { vibeir.dynamic("while", /* cond */ parse_expr(m.group("cond")), /* body */ this._body_or_single(m.group("tail")), /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_while");
        }
        public List<dynamic> _parse_for(string code)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _FOR_RE.match(code);
            if (!m)
            {
                return new List<dynamic> { vibeir.dynamic("raw", /* raw */ code) };  // cross-module type(s): Stmt
            }
            (header, body) = (m.group("header"), this._body_or_single(m.group("tail")));
            var range_for = _RANGE_FOR_RE.match(header);
            if (range_for)
            {
                return new List<dynamic> { vibeir.dynamic("for", /* name */ range_for.group("name"), /* expr */ parse_expr(range_for.group("iter")), /* body */ body, /* raw */ code) };  // cross-module type(s): Stmt
            }
            var parts = _split_semicolons(header);
            var loop_var = "";
            if (parts)
            {
                var init = parts[0].Trim();
                var dec = _find_declarator(init);
                if (dec)
                {
                    loop_var = dec[1];
                } else {
                    var im = re.match("^([A-Za-z_]\\w*)", init);
                    loop_var = (im) ? (im.group(1)) : ("");
                }
            }
            // The VibeIR `for` is iterable-shaped; keep the complete C-style header
            // verbatim in a raw expression so a backend can reproduce it faithfully.
            return new List<dynamic> { vibeir.dynamic("for", /* name */ loop_var, /* expr */ vibeir.dynamic("raw", /* raw */ header), /* body */ body, /* raw */ code) };  // cross-module type(s): Expr, Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_for");
        }
        public dynamic _parse_cout(string code)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _COUT_RE.match(code);
            if (!m)
            {
                return null;
            }
            List<dynamic> args = new List<dynamic>();  // cross-module type(s): Expr
            foreach (var part in _split_stream(m.group(1)))
            {
                var part = part.Trim();
                if (!part || _STREAM_END_RE.fullmatch(part))
                {
                    continue;
                }
                args.Add(parse_expr(part));
            }
            return vibeir.dynamic("expr", /* expr */ vibeir.call(vibeir.ident("print"), args), /* raw */ code);  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_cout");
        }
        public List<dynamic> _fallback_statement(string code, dynamic seg)  // cross-module type(s): Seg, Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var expr_text = (code.EndsWith(";")) ? (code[/* :-1 */ null].Trim()) : (code);
            if ((expr_text && (expr_text != "{")) && (expr_text != "}"))
            {
                var expr = parse_expr(expr_text);
                if (expr.kind == "raw")
                {
                    return new List<dynamic> { vibeir.dynamic("raw", /* raw */ (seg.raw || code)) };  // cross-module type(s): Stmt
                }
                return new List<dynamic> { vibeir.dynamic("expr", /* expr */ expr, /* raw */ code) };  // cross-module type(s): Stmt
            }
            return new List<dynamic> { vibeir.dynamic("raw", /* raw */ (seg.raw || code)) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _fallback_statement");
        }
        public List<dynamic> _parse_statement(string code, dynamic seg)  // cross-module type(s): Seg, Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            code = code.Trim();
            foreach (var name_matcher_handler in _STATEMENT_HANDLERS)
            {
                var payload = matcher(this, code, seg);
                if (payload == null)
                {
                    continue;
                }
                var result = handler(this, code, seg, payload);
                if (result != null)
                {
                    return result;
                }
            }
            return this._fallback_statement(code, seg);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_statement");
        }
    }

    public static partial class Program
    {
        // -- statement dispatch registry (module level) -------------------------------
        // matcher(self, code, seg) -> payload | None
        // handler(self, code, seg, payload) -> list[Stmt] | None
        public static string _core(string code)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (code.EndsWith(";")) ? (code[/* :-1 */ null].Trim()) : (code);
        #endif
            throw new System.NotImplementedException("bulk build: _core");
        }

        public static void _match_multi(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = _split_semicolons(code).Where(p => p).Select(p => p).ToList();
            return ((parts.Count > 1)) ? (parts) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_multi");
        }

        // duck type: _parse_statement()
        // duck type: no
        public static dynamic _make_multi(dynamic self, dynamic code, dynamic seg, dynamic parts)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Stmt
            foreach (var part in parts)
            {
                @out.AddRange(this._parse_statement(part, dynamic(part, part, seg.no)));  // cross-module type(s): Seg
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _make_multi");
        }

        // duck type: _parse_cout()
        public static dynamic _match_cout(dynamic self, dynamic code, dynamic seg)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_cout(code);
        #endif
            throw new System.NotImplementedException("bulk build: _match_cout");
        }

        public static List<dynamic> _make_cout(dynamic self, dynamic code, dynamic seg, dynamic stmt)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { stmt };
        #endif
            throw new System.NotImplementedException("bulk build: _make_cout");
        }

        public static void _match_return_void(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((System.Linq.Enumerable.Contains<object>(new object[] { "return;", "return ;" }, code))) ? (code) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_return_void");
        }

        public static List<dynamic> _make_return_void(dynamic self, dynamic code, dynamic seg, dynamic payload)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { vibeir.dynamic("return", /* expr */ null, /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_return_void");
        }

        public static dynamic _match_return(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _RETURN_RE.match(code);
        #endif
            throw new System.NotImplementedException("bulk build: _match_return");
        }

        // duck type: group()
        public static List<dynamic> _make_return(dynamic self, dynamic code, dynamic seg, dynamic m)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { vibeir.dynamic("return", /* expr */ parse_expr(m.group(1)), /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_return");
        }

        public static void _match_jump(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((System.Linq.Enumerable.Contains<object>(new object[] { "break;", "continue;" }, code))) ? (code) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_jump");
        }

        public static List<dynamic> _make_jump(dynamic self, dynamic code, dynamic seg, dynamic payload)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { vibeir.dynamic(code[/* :-1 */ null], /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_jump");
        }

        // duck type: startswith()
        public static void _match_if(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (code.StartsWith("if ")) ? (code) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_if");
        }

        // duck type: _parse_if()
        public static List<dynamic> _make_if(dynamic self, dynamic code, dynamic seg, dynamic payload)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_if(code);
        #endif
            throw new System.NotImplementedException("bulk build: _make_if");
        }

        // duck type: startswith()
        public static void _match_while(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (code.StartsWith("while ")) ? (code) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_while");
        }

        // duck type: _parse_while()
        public static List<dynamic> _make_while(dynamic self, dynamic code, dynamic seg, dynamic payload)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_while(code);
        #endif
            throw new System.NotImplementedException("bulk build: _make_while");
        }

        // duck type: startswith()
        public static void _match_for(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (code.StartsWith("for ")) ? (code) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_for");
        }

        // duck type: _parse_for()
        public static List<dynamic> _make_for(dynamic self, dynamic code, dynamic seg, dynamic payload)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this._parse_for(code);
        #endif
            throw new System.NotImplementedException("bulk build: _make_for");
        }

        public static void _match_raw_keyword(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_RAW_KEYWORD_RE.match(code)) ? (code) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_raw_keyword");
        }

        public static List<dynamic> _make_raw_keyword(dynamic self, dynamic code, dynamic seg, dynamic payload)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { vibeir.dynamic("raw", /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_raw_keyword");
        }

        public static dynamic _match_declarators(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _parse_declarators(code);
        #endif
            throw new System.NotImplementedException("bulk build: _match_declarators");
        }

        public static dynamic _make_declarators(dynamic self, dynamic code, dynamic seg, dynamic decls)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return decls;
        #endif
            throw new System.NotImplementedException("bulk build: _make_declarators");
        }

        public static dynamic _match_assignment(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _find_assignment(_core(code));
        #endif
            throw new System.NotImplementedException("bulk build: _match_assignment");
        }

        public static List<dynamic> _make_assignment(dynamic self, dynamic code, dynamic seg, dynamic found)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (pos, op) = found;
            var core = _core(code);
            var lhs = parse_expr(core[/* :pos */ null].Trim());
            var rhs = parse_expr(core[/* pos + len(op): */ null].Trim());
            if (op != "=")
            {
                rhs = vibeir.binary(lhs, op[/* :-1 */ null], rhs);
            }
            return new List<dynamic> { vibeir.dynamic("assign", /* target */ lhs, /* expr */ rhs, /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_assignment");
        }

        public static void _match_postfix_inc(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var core = _core(code);
            return ((core.EndsWith("++") || core.EndsWith("--"))) ? (core) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_postfix_inc");
        }

        // duck type: endswith()
        public static List<dynamic> _make_postfix_inc(dynamic self, dynamic code, dynamic seg, dynamic core)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target_text = core[/* :-2 */ null].Trim();
            if (!target_text)
            {
                return null;
            }
            var target = parse_expr(target_text);
            var delta = (core.EndsWith("++")) ? ("+") : ("-");
            return new List<dynamic> { vibeir.dynamic("assign", /* target */ target, /* expr */ vibeir.binary(target, delta, vibeir.literal(1)), /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_postfix_inc");
        }

        public static void _match_prefix_inc(dynamic self, dynamic code, dynamic seg)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var core = _core(code);
            return ((core.StartsWith("++") || core.StartsWith("--"))) ? (core) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_prefix_inc");
        }

        // duck type: startswith()
        public static List<dynamic> _make_prefix_inc(dynamic self, dynamic code, dynamic seg, dynamic core)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target_text = core[/* 2: */ null].Trim();
            if (!target_text)
            {
                return null;
            }
            var target = parse_expr(target_text);
            var delta = (core.StartsWith("++")) ? ("+") : ("-");
            return new List<dynamic> { vibeir.dynamic("assign", /* target */ target, /* expr */ vibeir.binary(target, delta, vibeir.literal(1)), /* raw */ code) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_prefix_inc");
        }

        /// Split a cout stream on << tokens that are not inside strings/parens.
        public static List<string> _split_stream(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (parts, buf) = (new List<dynamic>(), new List<dynamic>());
            (depth, quote, esc) = (0, null, false);
            var i = 0;
            while (i < text.Length)
            {
                var c = text[i];
                if (quote)
                {
                    buf.Add(c);
                    if (esc)
                    {
                        var esc = false;
                    } else {
                        if (c == "\\")
                        {
                            esc = true;
                        } else {
                            if (c == quote)
                            {
                                var quote = null;
                            }
                        }
                    }
                    i = (i + 1);
                    continue;
                }
                if ("\"'".Contains(c))
                {
                    quote = c;
                    buf.Add(c);
                    i = (i + 1);
                    continue;
                }
                if ("([".Contains(c))
                {
                    depth = (depth + 1);
                } else {
                    if ((")]".Contains(c)))
                    {
                        depth = (depth - 1);
                    }
                }
                if ((((depth == 0) && (c == "<")) && ((i + 1) < text.Length)) && (text[(i + 1)] == "<"))
                {
                    parts.Add(string.Join("", buf));
                    var buf = new List<dynamic>();
                    i = (i + 2);
                    continue;
                }
                buf.Add(c);
                i = (i + 1);
            }
            parts.Add(string.Join("", buf));
            return parts.Where(p => p.Trim()).Select(p => p).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _split_stream");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _RETURN_RE = re.compile("^return\\s+(.+?);?\\s*$", re.S);
            var _IF_RE = re.compile("^if\\s*\\((?P<cond>.*)\\)\\s*(?P<tail>.*)$", re.S);
            var _WHILE_RE = re.compile("^while\\s*\\((?P<cond>.*)\\)\\s*(?P<tail>.*)$", re.S);
            var _FOR_RE = re.compile("^for\\s*\\((?P<header>.*)\\)\\s*(?P<tail>.*)$", re.S);
            var _COUT_RE = re.compile("^(?:std::)?(?:cout|cerr|clog)\\s*<<\\s*(.*?);?\\s*$", re.S);
            var _RANGE_FOR_RE = re.compile("^(?:(?:const|auto)\\s+)?(?P<type>.+?)[\\s&]+(?P<name>\\w+)\\s*:\\s*(?P<iter>.+)$");
            var _RAW_KEYWORD_RE = re.compile("^(?:do|switch|try|catch|throw|goto|case|default)\\b");
            var _STREAM_END_RE = re.compile("(?:std::)?(?:endl|flush|ends)\\b");
            var _STATEMENT_HANDLERS = new object[] { ("multi", _match_multi, _make_multi), ("cout", _match_cout, _make_cout), ("return-void", _match_return_void, _make_return_void), ("return", _match_return, _make_return), ("jump", _match_jump, _make_jump), ("if", _match_if, _make_if), ("while", _match_while, _make_while), ("for", _match_for, _make_for), ("raw-keyword", _match_raw_keyword, _make_raw_keyword), ("declarators", _match_declarators, _make_declarators), ("assign", _match_assignment, _make_assignment), ("postfix-inc", _match_postfix_inc, _make_postfix_inc), ("prefix-inc", _match_prefix_inc, _make_prefix_inc) };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

