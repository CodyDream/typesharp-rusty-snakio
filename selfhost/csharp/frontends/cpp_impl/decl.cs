/// C++ declaration helpers and item parsing.
/// 
/// Text helpers split top-level commas/semicolons and locate declarators and
/// assignment operators while respecting nesting and quotes.  ``DeclMixin``
/// parses classes, functions and constructors; class members are classified
/// through a type-keyed registry.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using expr.parse_expr;  // Python import, not a C# namespace
// using lex.Seg;  // Python import, not a C# namespace
namespace decl_72a6a8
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


    /// Declaration methods for the composite C++ parser.
    public class DeclMixin
    {
        public List<object> parse_items(bool stop_on_close, string visibility = "", bool in_class = false, string class_name = "")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<object> items = new List<object>();
            List<dynamic> pending = new List<dynamic>();  // cross-module type(s): Comment
            while (this.i < this.segs.Count)
            {
                var seg = this.segs[this.i];
                var code = seg.code.Trim();
                if (!code)
                {
                    pending.AddRange(seg.comments);
                    this.i = (this.i + 1);
                    continue;
                }
                if (code == "}")
                {
                    this.i = (this.i + 1);
                    if (pending)
                    {
                        foreach (var c in pending)
                        {
                            c.placement = "after";
                        }
                        items.Add(vibeir.dynamic("comment", /* comments */ pending));  // cross-module type(s): Stmt
                    }
                    return items;
                }
                if (code == "{")
                {
                    this.i = (this.i + 1);
                    if (pending)
                    {
                        items.Add(vibeir.dynamic("comment", /* comments */ pending));  // cross-module type(s): Stmt
                        pending = new List<dynamic>();
                    }
                    var inner = this.parse_items(true, visibility, in_class, class_name);
                    items.Add(vibeir.dynamic("block", /* body */ inner.Where(x => isinstance(x, vibeir.dynamic)).Select(x => x).ToList(), /* raw */ "{"));  // cross-module type(s): Stmt
                    continue;
                }
                var inline = seg.comments.Where(c => c.placement == "inline").Select(c => c).ToList();
                var leading = seg.comments.Where(c => c.placement != "inline").Select(c => c).ToList();
                var own = (pending + leading);
                pending = new List<dynamic>();
                var m_class = _CLASS_RE.match(code);
                if (m_class)
                {
                    var td = this._parse_class(m_class, own, visibility);
                    td.comments.AddRange(inline);
                    items.Add(td);
                    continue;
                }
                var m_acc = _ACCESS_RE.match(code);
                if (m_acc)
                {
                    visibility = m_acc.group("vis");
                    this.i = (this.i + 1);
                    if (own)
                    {
                        items.Add(vibeir.dynamic("comment", /* comments */ own));  // cross-module type(s): Stmt
                    }
                    if (inline)
                    {
                        items.Add(vibeir.dynamic("comment", /* comments */ inline));  // cross-module type(s): Stmt
                    }
                    continue;
                }
                var fn = this._try_function(code, (own + inline), visibility);
                if (fn != null)
                {
                    items.Add(fn);
                    continue;
                }
                if (in_class && class_name)
                {
                    var ctor = this._try_constructor(code, (own + inline), visibility, class_name);
                    if (ctor != null)
                    {
                        items.Add(ctor);
                        continue;
                    }
                }
                if (own)
                {
                    items.Add(vibeir.dynamic("comment", /* comments */ own));  // cross-module type(s): Stmt
                }
                this.i = (this.i + 1);
                items.AddRange(this._parse_statement(code, seg));
                if (inline)
                {
                    items.Add(vibeir.dynamic("comment", /* comments */ inline));  // cross-module type(s): Stmt
                }
            }
            if (pending)
            {
                foreach (var c in pending)
                {
                    c.placement = "after";
                }
                items.Add(vibeir.dynamic("comment", /* comments */ pending));  // cross-module type(s): Stmt
            }
            return items;
        #endif
            throw new System.NotImplementedException("bulk build: parse_items");
        }
        public dynamic _parse_class(dynamic m, List<dynamic> comments, string visibility)  // cross-module type(s): Comment, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var td = vibeir.dynamic(/* name */ m.group("name"), /* kind */ m.group("kw"), /* comments */ list(comments));  // cross-module type(s): TypeDecl
            this.i = (this.i + 1);
            if ((this.i < this.segs.Count) && (this.segs[this.i].code.Trim() == "{"))
            {
                td.comments.AddRange(this.segs[this.i].comments);
                this.i = (this.i + 1);
                var inner = this.parse_items(true, visibility, true, td.name);
                if ((this.i < this.segs.Count) && (this.segs[this.i].code.Trim() == ";"))
                {
                    this.i = (this.i + 1);
                }
                foreach (var item in inner)
                {
                    _CLASS_ITEM_HANDLERS[_class_item_kind(item)](td, item);
                }
            }
            return td;
        #endif
            throw new System.NotImplementedException("bulk build: _parse_class");
        }
        public dynamic _try_function(string code, List<dynamic> comments, string visibility)  // cross-module type(s): Comment, Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _FUNC_RE.match(code);
            if (!m)
            {
                return null;
            }
            var @params = _parse_params(m.group("params"));
            var fn = vibeir.dynamic(/* name */ m.group("name"), /* params */ @params, /* return_type */ _convert_type(m.group("ret")), /* comments */ list(comments), /* visibility */ visibility);  // cross-module type(s): Function
            this.i = (this.i + 1);
            List<object> body_items = new List<object>();
            if ((this.i < this.segs.Count) && (this.segs[this.i].code.Trim() == "{"))
            {
                fn.comments.AddRange(this.segs[this.i].comments);
                this.i = (this.i + 1);
                body_items = this.parse_items(true, "", false, "");
            }
            fn.body = body_items.Where(x => isinstance(x, vibeir.dynamic)).Select(x => x).ToList();  // cross-module type(s): Stmt
            return fn;
        #endif
            throw new System.NotImplementedException("bulk build: _try_function");
        }
        public dynamic _try_constructor(string code, List<dynamic> comments, string visibility, string class_name)  // cross-module type(s): Comment, Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _CTOR_RE.match(code);
            if (!m)
            {
                return null;
            }
            if (!(System.Linq.Enumerable.Contains<object>(new object[] { class_name, ("~" + class_name) }, m.group("name"))))
            {
                return null;
            }
            var fn = vibeir.dynamic(/* name */ m.group("name"), /* params */ _parse_params(m.group("params")), /* return_type */ null, /* comments */ list(comments), /* visibility */ visibility);  // cross-module type(s): Function
            this.i = (this.i + 1);
            if ((this.i < this.segs.Count) && (this.segs[this.i].code.Trim() == "{"))
            {
                fn.comments.AddRange(this.segs[this.i].comments);
                this.i = (this.i + 1);
                fn.body = this.parse_items(true, "", false, "").Where(x => isinstance(x, vibeir.dynamic)).Select(x => x).ToList();  // cross-module type(s): Stmt
            }
            return fn;
        #endif
            throw new System.NotImplementedException("bulk build: _try_constructor");
        }
    }

    public static partial class Program
    {
        // original module constant _ASSIGN_OPS = new object[] { "<<=", ">>=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "=" }
        public static readonly dynamic _ASSIGN_OPS = null;

        // ---------------------------------------------------------------------------
        // Small text helpers
        // ---------------------------------------------------------------------------
        public static List<string> _split_top_level(string text, string sep = ",")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (parts, buf) = (new List<dynamic>(), new List<dynamic>());
            var depth = 0;
            string quote = null;
            var esc = false;
            foreach (var c in text)
            {
                if (quote)
                {
                    buf.Add(c);
                    if (esc)
                    {
                        esc = false;
                    } else {
                        if (c == "\\")
                        {
                            esc = true;
                        } else {
                            if (c == quote)
                            {
                                quote = null;
                            }
                        }
                    }
                    continue;
                }
                if ("\"'".Contains(c))
                {
                    quote = c;
                    buf.Add(c);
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
                if ((c == sep) && (depth == 0))
                {
                    parts.Add(string.Join("", buf).Trim());
                    var buf = new List<dynamic>();
                } else {
                    buf.Add(c);
                }
            }
            parts.Add(string.Join("", buf).Trim());
            return parts.Where(p => p).Select(p => p).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _split_top_level");
        }

        public static List<string> _split_semicolons(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (parts, buf) = (new List<dynamic>(), new List<dynamic>());
            (depth, quote, esc) = (0, null, false);
            foreach (var c in text)
            {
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
                    continue;
                }
                if ("\"'".Contains(c))
                {
                    quote = c;
                    buf.Add(c);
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
                if ((c == ";") && (depth == 0))
                {
                    parts.Add(string.Join("", buf).Trim());
                    var buf = new List<dynamic>();
                } else {
                    buf.Add(c);
                }
            }
            parts.Add(string.Join("", buf).Trim());
            return parts;
        #endif
            throw new System.NotImplementedException("bulk build: _split_semicolons");
        }

        /// Find ``(offset, name)`` of the first declarator in ``TYPE name = ...``.
        public static ValueTuple<int, string> _find_declarator(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var m in _IDENT_RE.finditer(text))
            {
                var after = text[/* m.end(): */ null].TrimStart();
                if (!after)
                {
                    return (m.start(), m.group());
                }
                if ("=,([".Contains(after[0]))
                {
                    // skip identifiers that are part of a template/qualified type
                    var before = text[/* :m.start() */ null].TrimEnd();
                    if (before.EndsWith(("<", "::", ",")))
                    {
                        continue;
                    }
                    return (m.start(), m.group());
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _find_declarator");
        }

        /// Locate a real assignment operator, ignoring ==, !=, <=, >= and ->.
        public static ValueTuple<int, string> _find_assignment(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (depth, quote, esc) = (0, null, false);
            var i = 0;
            while (i < text.Length)
            {
                var c = text[i];
                if (quote)
                {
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
                    i = (i + 1);
                    continue;
                }
                if ("([".Contains(c))
                {
                    depth = (depth + 1);
                } else {
                    if ((")]".Contains(c)))
                    {
                        var depth = Math.Max(0, (depth - 1));
                    }
                }
                if (depth == 0)
                {
                    foreach (var op in Program._ASSIGN_OPS)
                    {
                        if (text.StartsWith(op, i).Length == 0)
                        {
                            continue;
                        }
                        if (op == "=")
                        {
                            var prev = (i) ? (text[(i - 1)]) : ("");
                            if (("=!<>+-*/%&|^".Contains(prev)) || (text[/* i + 1:i + 2 */ null] == "="))
                            {
                                break;
                            }
                            return (i, op);
                        }
                    }
                }
                i = (i + 1);
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _find_assignment");
        }

        public static List<dynamic> _parse_declarators(string code)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var s = code.Trim();
            if (s.EndsWith(";").Length == 0)
            {
                return null;
            }
            s = s[/* :-1 */ null].Trim();
            var found = _find_declarator(s);
            if (found == null)
            {
                return null;
            }
            (start, _) = found;
            var type_spelling = s[/* :start */ null].Trim();
            var decls = s[/* start: */ null].Trim();
            if (!_is_type_spelling(type_spelling))
            {
                return null;
            }
            var vt = _convert_type(type_spelling);
            var mutable = !(/* membership helper: type_spelling */ false);
            List<dynamic> stmts = new List<dynamic>();  // cross-module type(s): Stmt
            foreach (var decl in _split_top_level(decls))
            {
                var m = re.match("^(?P<name>[A-Za-z_]\\w*)\\s*(?P<rest>.*)$", decl, re.S);
                if (!m)
                {
                    continue;
                }
                (name, rest) = (m.group("name"), m.group("rest").Trim());
                dynamic expr = null;  // cross-module type(s): Expr
                if (rest.StartsWith("="))
                {
                    expr = parse_expr(rest[/* 1: */ null].Trim());
                } else {
                    if (rest.StartsWith("(") && rest.EndsWith(")"))
                    {
                        var inner = rest[/* 1:-1 */ null];
                        var args = _split_top_level(inner).Select(a => parse_expr(a)).ToList();
                        expr = vibeir.dynamic("new", /* value */ type_spelling.Trim("*& "), /* args */ args);  // cross-module type(s): Expr
                    }
                }
                stmts.Add(vibeir.dynamic("var", /* name */ name, /* vtype */ vt, /* expr */ expr, /* mutable */ mutable, /* raw */ code));  // cross-module type(s): Stmt
            }
            return (stmts || null);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_declarators");
        }

        public static List<dynamic> _parse_params(string text)  // cross-module type(s): Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            text = text.Trim();
            if (text.Length == 0 || (text == "void"))
            {
                return new List<dynamic>();
            }
            List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Param
            foreach (var part in _split_top_level(text))
            {
                if (System.Linq.Enumerable.Contains<object>(new object[] { "...", "" }, part))
                {
                    continue;
                }
                var part = re.sub("\\s*=\\s*.*$", "", part).Trim();
                var m = _PARAM_SPLIT_RE.match(part);
                if (m)
                {
                    @out.Add(vibeir.dynamic(/* name */ m.group("name"), /* vtype */ _convert_type(m.group("type"))));  // cross-module type(s): Param
                } else {
                    @out.Add(vibeir.dynamic(/* name */ "", /* vtype */ _convert_type(part)));  // cross-module type(s): Param
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _parse_params");
        }

        // ---------------------------------------------------------------------------
        // Class-member classification registry
        // ---------------------------------------------------------------------------
        // duck type: kind, raw
        public static string _class_item_kind(dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(item, vibeir.dynamic))  // cross-module type(s): Function
            {
                return "method";
            }
            if (isinstance(item, vibeir.dynamic) && (item.kind == "var"))  // cross-module type(s): Stmt
            {
                return "field";
            }
            if (isinstance(item, vibeir.dynamic) && (item.kind == "comment"))  // cross-module type(s): Stmt
            {
                return "comment";
            }
            if (isinstance(item, vibeir.dynamic) && item.raw)  // cross-module type(s): Stmt
            {
                return "raw";
            }
            return "none";
        #endif
            throw new System.NotImplementedException("bulk build: _class_item_kind");
        }

        // duck type: methods
        public static void _class_add_method(dynamic td, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            td.methods.Add(item);
        #endif
            throw new System.NotImplementedException("bulk build: _class_add_method");
        }

        // duck type: fields
        // duck type: name, vtype
        public static void _class_add_field(dynamic td, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            td.fields.Add(vibeir.dynamic(/* name */ item.name, /* vtype */ item.vtype));  // cross-module type(s): Param
        #endif
            throw new System.NotImplementedException("bulk build: _class_add_field");
        }

        // duck type: comments
        // duck type: comments
        public static void _class_add_comment(dynamic td, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            td.comments.AddRange(item.comments);
        #endif
            throw new System.NotImplementedException("bulk build: _class_add_comment");
        }

        // duck type: comments
        // duck type: raw
        public static void _class_add_raw(dynamic td, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            td.comments.Add(vibeir.dynamic(/* text */ item.raw, /* style */ "line", /* placement */ "before"));  // cross-module type(s): Comment
        #endif
            throw new System.NotImplementedException("bulk build: _class_add_raw");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _IDENT_RE = re.compile("[A-Za-z_]\\w*(?:::[A-Za-z_]\\w*)*");
            var _PARAM_SPLIT_RE = re.compile("^(?P<type>.+?)[\\s\\*&]+(?P<name>[A-Za-z_]\\w*)\\s*(?:=.*)?$");
            var _CLASS_RE = re.compile("^(?P<kw>class|struct)\\s+(?P<name>[A-Za-z_]\\w*)(?P<rest>.*)$");
            var _ACCESS_RE = re.compile("^(?P<vis>public|private|protected)\\s*:\\s*$");
            var _FUNC_RE = re.compile("^(?:(?P<mods>(?:static|virtual|inline|constexpr|extern|friend|explicit)\\s+)*)(?P<ret>[A-Za-z_][\\w:<>,\\s\\*&]*?)\\s+(?P<name>[A-Za-z_]\\w*)\\s*\\((?P<params>[^()]*)\\)(?P<tail>(?:\\s*const)?(?:\\s*noexcept(?:\\([^)]*\\))?)?(?:\\s*:\\s*[^ ;{]+)?\\s*;?\\s*)$");
            var _CTOR_RE = re.compile("^(?P<name>~?[A-Za-z_]\\w*)\\s*\\((?P<params>[^()]*)\\)\\s*(?P<tail>;?\\s*)$");
            var _INCLUDE_RE = re.compile("^\\#\\s*include\\s*[<\"]([^>\"]+)[>\"]");
            var _CLASS_ITEM_HANDLERS = new Dictionary<string, dynamic> { {"method", _class_add_method}, {"field", _class_add_field}, {"comment", _class_add_comment}, {"raw", _class_add_raw}, {"none", (td, item) => null} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

