/// Simple statements and comment helpers for the C-style frontends.
/// 
/// ``_parse_simple`` recognises one physical statement (jumps, returns, variable
/// declarations, ++/--, assignments and plain expressions) through an ordered
/// registry of ``(matcher, handler)`` pairs.  The final handler doubles as the
/// fallback: an unrecognised expression becomes ``Stmt("raw", raw=line)`` so no
/// source text is silently dropped.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using expr._expr;  // Python import, not a C# namespace
// using lex._string_end;  // Python import, not a C# namespace
// using lex._char_end;  // Python import, not a C# namespace
namespace stmt_cbbcc0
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
        public static ValueTuple<string, string, string> _split_assignment(string body)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var n = body.Length;
            var depth = 0;
            var i = 0;
            while (i < n)
            {
                var c = body[i];
                var se = _string_end(body, i);
                if ((se != null) && ("\"rRbB@$".Contains(c)))
                {
                    i = se;
                    continue;
                }
                var ce = _char_end(body, i);
                if (ce != null)
                {
                    i = ce;
                    continue;
                }
                if ("([".Contains(c))
                {
                    depth = (depth + 1);
                } else {
                    if ((")]".Contains(c)))
                    {
                        depth = Math.Max(0, (depth - 1));
                    } else {
                        if ((depth == 0) && (c == "="))
                        {
                            var prev = (i) ? (body[(i - 1)]) : ("");
                            var nxt = (((i + 1) < n)) ? (body[(i + 1)]) : ("");
                            if ((nxt == ">") || (("=!<>=".Contains(prev)) && (nxt == "=")))
                            {
                                i = (i + 1);
                                continue;
                            }
                            if ("+-*/%&|^".Contains(prev))
                            {
                                return (body[/* :i - 1 */ null].Trim(), prev, body[/* i + 1: */ null].Trim());
                            }
                            return (body[/* :i */ null].Trim(), "=", body[/* i + 1: */ null].Trim());
                        }
                    }
                }
                i = (i + 1);
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _split_assignment");
        }

        // -- registry handlers --------------------------------------------------------
        // matcher(body, lang) -> payload | None;  handler(body, text, payload, lang)
        // -> list[Stmt].  Order is significant: control flow precedes declarations,
        // which precede operators, which precede a plain expression.
        public static void _match_jump(string body, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((/* membership helper: _JUMP_WORDS */ false)) ? (body) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _match_jump");
        }

        public static List<dynamic> _make_jump(dynamic body, dynamic text, dynamic payload, dynamic lang)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new List<dynamic> { ir.dynamic(payload) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_jump");
        }

        public static dynamic _match_return(string body, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _RETURN_RE.match(body);
        #endif
            throw new System.NotImplementedException("bulk build: _match_return");
        }

        // duck type: group()
        public static List<dynamic> _make_return(dynamic body, dynamic text, dynamic m, dynamic lang)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var rest = m.group(1).Trim();
            return new List<dynamic> { ir.dynamic("return", /* expr */ (rest) ? (_expr(rest, lang)) : (null)) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_return");
        }

        public static dynamic _match_var(string body, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var regex = ((lang == "rust")) ? (_RUST_VAR_RE) : (_CS_DECL_RE);
            return regex.match(body);
        #endif
            throw new System.NotImplementedException("bulk build: _match_var");
        }

        // duck type: group()
        public static List<dynamic> _make_var(dynamic body, dynamic text, dynamic m, dynamic lang)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (lang == "rust")
            {
                return new List<dynamic> { ir.dynamic("var", /* name */ m.group("name"), /* vtype */ (m.group("type")) ? (ir.parse_type(m.group("type"))) : (null), /* expr */ (m.group("expr")) ? (_expr(m.group("expr"), lang)) : (null), /* mutable */ Convert.ToBoolean(m.group("mut"))) };  // cross-module type(s): Stmt
            }
            return new List<dynamic> { ir.dynamic("var", /* name */ m.group("name"), /* vtype */ ir.parse_type(m.group("type")), /* expr */ (m.group("expr")) ? (_expr(m.group("expr"), lang)) : (null), /* mutable */ true) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_var");
        }

        public static dynamic _match_inc(string body, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _INC_RE.match(body);
        #endif
            throw new System.NotImplementedException("bulk build: _match_inc");
        }

        // duck type: group()
        public static List<dynamic> _make_inc(dynamic body, dynamic text, dynamic m, dynamic lang)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = _expr(m.group(1), lang);
            return new List<dynamic> { ir.dynamic("assign", /* target */ target, /* expr */ ir.binary(target, "+", ir.literal(1))) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_inc");
        }

        public static dynamic _match_dec(string body, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _DEC_RE.match(body);
        #endif
            throw new System.NotImplementedException("bulk build: _match_dec");
        }

        // duck type: group()
        public static List<dynamic> _make_dec(dynamic body, dynamic text, dynamic m, dynamic lang)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = _expr(m.group(1), lang);
            return new List<dynamic> { ir.dynamic("assign", /* target */ target, /* expr */ ir.binary(target, "-", ir.literal(1))) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_dec");
        }

        public static ValueTuple<string, string, string> _match_assign(string body, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _split_assignment(body);
        #endif
            throw new System.NotImplementedException("bulk build: _match_assign");
        }

        public static List<dynamic> _make_assign(dynamic body, dynamic text, dynamic asg, dynamic lang)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (target_text, op, rhs_text) = asg;
            var target = _expr(target_text, lang);
            var rhs = _expr(rhs_text, lang);
            if (op != "=")
            {
                rhs = ir.binary(target, op, rhs);
            }
            return new List<dynamic> { ir.dynamic("assign", /* target */ target, /* expr */ rhs) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_assign");
        }

        public static List<dynamic> _parse_simple(string text, string lang = "rust")  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var body = text.Trim();
            if (body.EndsWith(";"))
            {
                body = body[/* :-1 */ null].TrimEnd();
            }
            if (body.Length == 0)
            {
                return new List<dynamic>();
            }
            foreach (var name_matcher_handler in _SIMPLE_STATEMENT_HANDLERS)
            {
                var payload = matcher(body, lang);
                if (payload)
                {
                    return handler(body, text, payload, lang);
                }
            }
            // Fallback: never drop an unrecognised statement.
            var e = _expr(body, lang);
            if (e.kind == "raw")
            {
                return new List<dynamic> { ir.dynamic("raw", /* raw */ text) };  // cross-module type(s): Stmt
            }
            return new List<dynamic> { ir.dynamic("expr", /* expr */ e) };  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_simple");
        }

        public static dynamic _comment_stmt(dynamic c)  // cross-module type(s): Comment, Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ir.dynamic("comment", /* comments */ new List<dynamic> { c });  // cross-module type(s): Comment, Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _comment_stmt");
        }

        public static void _fold_stmt_to_module_comments(dynamic stmt, dynamic module)  // cross-module type(s): Module, Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (stmt.kind == "comment")
            {
                module.comments.AddRange(stmt.comments);
            } else {
                module.comments.Add(ir.dynamic((stmt.raw || stmt.kind), "line", "before"));  // cross-module type(s): Comment
            }
        #endif
            throw new System.NotImplementedException("bulk build: _fold_stmt_to_module_comments");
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
            var _CS_DECL_RE = re.compile("^(?:(?:public|private|protected|internal|static|readonly|const|volatile|unsafe|new|extern|partial)\\s+)*(?P<type>[A-Za-z_]\\w*(?:\\.[A-Za-z_]\\w*)*(?:<[^;=]+>)?(?:\\[\\])?(?:\\?)?)\\s+(?P<name>[A-Za-z_]\\w*)\\s*(?:=\\s*(?P<expr>.*))?$", re.S);
            var _RUST_VAR_RE = re.compile("^(?:let|const)\\s+(?P<mut>mut\\s+)?(?P<name>[A-Za-z_]\\w*)\\s*(?::\\s*(?P<type>[^=]+?))?\\s*(?:=\\s*(?P<expr>.*))?$", re.S);
            var _RETURN_RE = re.compile("^return\\b\\s*(.*)$", re.S);
            var _INC_RE = re.compile("^(.+?)\\+\\+$", re.S);
            var _DEC_RE = re.compile("^(.+?)--$", re.S);
            var _JUMP_WORDS = frozenset(("break", "continue"));
            var _SIMPLE_STATEMENT_HANDLERS = (("jump", _match_jump, _make_jump), ("return", _match_return, _make_return), ("var", _match_var, _make_var), ("increment", _match_inc, _make_inc), ("decrement", _match_dec, _make_dec), ("assign", _match_assign, _make_assign));
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

