/// Block parsing and module assembly for the C-style frontends.
/// 
/// ``_parse_block`` is the mutually-recursive core shared with type-member
/// parsing.  Header recognition goes through an ordered registry of
/// ``(kind, predicate, handler)`` entries; the final fallback keeps an unknown
/// header as ``Stmt("raw")`` plus a nested ``Stmt("block")`` so nothing is lost.
/// The public ``parse`` returns a ``vibeir.Module`` with genuine functions marked
/// ``is_top_level=False`` and a synthetic container for top-level code marked
/// ``is_top_level=True``.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using lex._strip_comments;  // Python import, not a C# namespace
// using lex._make_chunks;  // Python import, not a C# namespace
// using lex._attach_comments;  // Python import, not a C# namespace
// using expr._expr;  // Python import, not a C# namespace
// using stmt._parse_simple;  // Python import, not a C# namespace
// using stmt._comment_stmt;  // Python import, not a C# namespace
// using stmt._fold_stmt_to_module_comments;  // Python import, not a C# namespace
// using decl._split_params;  // Python import, not a C# namespace
// using decl._parse_fn_header;  // Python import, not a C# namespace
// using decl._type_header;  // Python import, not a C# namespace
// using decl._namespace_header;  // Python import, not a C# namespace
// using decl._parse_imports;  // Python import, not a C# namespace
// using decl._CS_PROPERTY_RE;  // Python import, not a C# namespace
// using decl._CS_FIELD_RE;  // Python import, not a C# namespace
namespace parse_7b3714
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
        // original module constant LANG = "rust"
        public static readonly dynamic LANG = null;

        // ---------------------------------------------------------------------------
        // Control-flow statement constructors
        // ---------------------------------------------------------------------------
        // duck type: strip()
        public static ValueTuple<List<dynamic>> _make_if(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var rest = re.sub("^else\\s+if\\b", "if", header.Trim());
            rest = re.sub("^if\\b", "", rest).Trim();
            var stmt = ir.dynamic("if", /* cond */ _expr(rest, lang));  // cross-module type(s): Stmt
            (body, idx) = _parse_block(chunks, idx, ctx, module, td, lang);
            stmt.body = ((prefix || new List<dynamic>()) + body);
            if ((idx < chunks.Count) && re.match("^else\\b", chunks[idx].text.Trim()))
            {
                var ech = chunks[idx].text.Trim();
                var eprefix = chunks[idx].inline.Select(c => _comment_stmt(c)).ToList();
                var ehdr = (ech.EndsWith("{")) ? (ech[/* :-1 */ null].Trim()) : (ech);
                if (ehdr == "else")
                {
                    idx = (idx + 1);
                    (orelse, idx) = _parse_block(chunks, idx, ctx, module, td, lang);
                    stmt.orelse = (eprefix + orelse);
                } else {
                    if (re.match("^else\\s+if\\b", ehdr))
                    {
                        idx = (idx + 1);
                        (nested, idx) = _make_if(chunks, idx, ehdr, ctx, module, td, lang, eprefix);
                        stmt.orelse = nested;
                    } else {
                        idx = (idx + 1);
                        stmt.orelse = (eprefix + _parse_simple(ehdr, lang));
                    }
                }
            }
            return (new List<dynamic> { stmt }, idx);  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_if");
        }

        // duck type: strip()
        public static ValueTuple<List<dynamic>> _make_while(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var rest = re.sub("^while\\b", "", header.Trim()).Trim();
            var stmt = ir.dynamic("while", /* cond */ (rest) ? (_expr(rest, lang)) : (ir.literal(true)));  // cross-module type(s): Stmt
            (body, idx) = _parse_block(chunks, idx, ctx, module, td, lang);
            stmt.body = ((prefix || new List<dynamic>()) + body);
            return (new List<dynamic> { stmt }, idx);  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _make_while");
        }

        // duck type: strip()
        public static ValueTuple<List<dynamic>> _make_for(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (lang == "rust")
            {
                var m = re.match("^for\\s+(.+?)\\s+in\\s+(.+)$", header.Trim(), re.S);
                if (m)
                {
                    var name = re.sub("^(?:mut|&)\\s*", "", m.group(1).Trim()).Trim("()");
                    var stmt = ir.dynamic("for", /* name */ name, /* expr */ _expr(m.group(2), lang));  // cross-module type(s): Stmt
                    (body, idx) = _parse_block(chunks, idx, ctx, module, td, lang);
                    stmt.body = ((prefix || new List<dynamic>()) + body);
                    return (new List<dynamic> { stmt }, idx);  // cross-module type(s): Stmt
                }
            } else {
                m = re.match("^foreach\\s*\\(\\s*(?:[\\w.<>\\[\\],?]+\\s+)?([A-Za-z_]\\w*)\\s+in\\s+(.+)\\)$", header.Trim(), re.S);
                if (m)
                {
                    stmt = ir.dynamic("for", /* name */ m.group(1), /* expr */ _expr(m.group(2), lang));  // cross-module type(s): Stmt
                    (body, idx) = _parse_block(chunks, idx, ctx, module, td, lang);
                    stmt.body = ((prefix || new List<dynamic>()) + body);
                    return (new List<dynamic> { stmt }, idx);  // cross-module type(s): Stmt
                }
                m = re.match("^for\\s*\\((.*)\\)$", header.Trim(), re.S);
                if (m)
                {
                    var inner = m.group(1);
                    var bits = new List<dynamic>();
                    var depth = 0;
                    var cur = "";
                    foreach (var ch in inner)
                    {
                        if ("([".Contains(ch))
                        {
                            depth = (depth + 1);
                        } else {
                            if ((")]".Contains(ch)))
                            {
                                depth = Math.Max(0, (depth - 1));
                            }
                        }
                        if ((ch == ";") && (depth == 0))
                        {
                            bits.Add(cur.Trim());
                            cur = "";
                        } else {
                            cur = (cur + ch);
                        }
                    }
                    bits.Add(cur.Trim());
                    while (bits.Count < 3)
                    {
                        bits.Add("");
                    }
                    var init = (bits[0]) ? (_parse_simple((bits[0] + ";"), lang)) : (new List<dynamic>());
                    var cond = (bits[1]) ? (_expr(bits[1], lang)) : (ir.literal(true));
                    var inc = (bits[2]) ? (_parse_simple((bits[2] + ";"), lang)) : (new List<dynamic>());
                    (body, idx) = _parse_block(chunks, idx, ctx, module, td, lang);
                    stmt = ir.dynamic("while", /* cond */ cond, /* body */ (((prefix || new List<dynamic>()) + body) + inc), /* comments */ new List<dynamic> { ir.dynamic(header.Trim(), "line", "inline") });  // cross-module type(s): Comment, Stmt
                    return ((init + new List<dynamic> { stmt }), idx);  // cross-module type(s): Stmt
                }
            }
            return (null, idx);
        #endif
            throw new System.NotImplementedException("bulk build: _make_for");
        }

        // ---------------------------------------------------------------------------
        // Header dispatch registry
        // ---------------------------------------------------------------------------
        // handler(chunks, idx, header, ctx, module, td, lang, prefix, before, inline)
        // -> (stmts, idx) | None
        public static dynamic _handle_if(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _make_if(chunks, idx, header, ctx, module, td, lang, prefix);
        #endif
            throw new System.NotImplementedException("bulk build: _handle_if");
        }

        public static dynamic _handle_while(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _make_while(chunks, idx, header, ctx, module, td, lang, prefix);
        #endif
            throw new System.NotImplementedException("bulk build: _handle_while");
        }

        public static dynamic _handle_loop(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _make_while(chunks, idx, "while true", ctx, module, td, lang, prefix);
        #endif
            throw new System.NotImplementedException("bulk build: _handle_loop");
        }

        public static ValueTuple<dynamic> _handle_for(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (@new, idx) = _make_for(chunks, idx, header, ctx, module, td, lang, prefix);
            return ((@new != null)) ? ((@new, idx)) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _handle_for");
        }

        // duck type: functions
        // duck type: methods
        public static ValueTuple<List<dynamic>> _handle_fn(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var fn = _parse_fn_header(header, lang);
            if (fn == null)
            {
                return null;
            }
            fn.comments.AddRange((before + list(inline)));
            (body, idx) = _parse_block(chunks, idx, "function", module, td, lang);
            fn.body = body;
            if ((ctx == "class") && (td != null))
            {
                td.methods.Add(fn);
            } else {
                module.functions.Add(fn);
            }
            return (new List<dynamic>(), idx);
        #endif
            throw new System.NotImplementedException("bulk build: _handle_fn");
        }

        // duck type: types
        public static ValueTuple<List<dynamic>> _handle_type(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var tinfo = _type_header(header, lang);
            if (tinfo == null)
            {
                return null;
            }
            (kind, name, mods) = tinfo;
            var ntd = ir.dynamic(/* name */ name, /* kind */ kind);  // cross-module type(s): TypeDecl
            if (mods)
            {
                ntd.comments.Add(ir.dynamic(mods, "line", "inline"));  // cross-module type(s): Comment
            }
            ntd.comments.AddRange((before + list(inline)));
            idx = _parse_members(chunks, idx, ntd, module, lang);
            module.types.Add(ntd);
            return (new List<dynamic>(), idx);
        #endif
            throw new System.NotImplementedException("bulk build: _handle_type");
        }

        // duck type: comments
        public static ValueTuple<List<dynamic>> _handle_namespace(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ns = _namespace_header(header, lang);
            if (ns == null)
            {
                return null;
            }
            module.comments.AddRange((before + list(inline)));
            module.comments.Add(ir.dynamic(ns, "line", "before"));  // cross-module type(s): Comment
            (body, idx) = _parse_block(chunks, idx, "namespace", module, null, lang);
            foreach (var s in body)
            {
                _fold_stmt_to_module_comments(s, module);
            }
            return (new List<dynamic>(), idx);
        #endif
            throw new System.NotImplementedException("bulk build: _handle_namespace");
        }

        public static dynamic _dispatch_header(dynamic chunks, dynamic idx, dynamic header, dynamic ctx, dynamic module, dynamic td, dynamic lang, dynamic prefix, dynamic before, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var kind_matches_handler in _HEADER_HANDLERS)
            {
                if (!matches(header, lang))
                {
                    continue;
                }
                var result = handler(chunks, idx, header, ctx, module, td, lang, prefix, before, inline);
                if (result != null)
                {
                    return result;
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _dispatch_header");
        }

        // ---------------------------------------------------------------------------
        // Block parser
        // ---------------------------------------------------------------------------
        // duck type: imports, comments
        public static ValueTuple<int> _parse_block(dynamic chunks, dynamic idx, dynamic ctx, dynamic module, dynamic td = null, dynamic lang = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> stmts = new List<dynamic>();  // cross-module type(s): Stmt
            var n = chunks.Count;
            while (idx < n)
            {
                var ch = chunks[idx];
                var text = ch.text.Trim();
                var before = list(ch.before);
                var before_stmts = before.Select(c => _comment_stmt(c)).ToList();
                var prefix = ch.inline.Select(c => _comment_stmt(c)).ToList();
                if (text.StartsWith("}"))
                {
                    stmts.AddRange(before_stmts);
                    return (stmts, (idx + 1));
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "module", "namespace" }, ctx))
                {
                    if ((lang == "rust") && re.match("^use\\b", text))
                    {
                        // The chunk scanner splits at '}', so re-join a `use a::{b, c};`
                        // statement from the chunks it produced.
                        var full = text;
                        var j = (idx + 1);
                        while ((j < n) && !full.TrimEnd().EndsWith(";"))
                        {
                            full = (full + chunks[j].text);
                            j = (j + 1);
                        }
                        module.imports.AddRange(_parse_imports(full, lang));
                        module.comments.AddRange((before + list(ch.inline)));
                        idx = j;
                        continue;
                    }
                    if ((lang == "csharp") && re.match("^using\\b", text))
                    {
                        module.imports.AddRange(_parse_imports(text, lang));
                        module.comments.AddRange((before + list(ch.inline)));
                        idx = (idx + 1);
                        continue;
                    }
                }
                if (text.EndsWith("{"))
                {
                    var header = text[/* :-1 */ null].Trim();
                    idx = (idx + 1);  // body parsing starts at the chunk after the header
                    var result = _dispatch_header(chunks, idx, header, ctx, module, td, lang, (before_stmts + prefix), before, list(ch.inline));
                    if (result != null)
                    {
                        (@new, idx) = result;
                        stmts.AddRange(@new);
                        continue;
                    }
                    // Fallback: keep the unrecognised header verbatim, parse its body.
                    stmts.AddRange((before_stmts + prefix));
                    stmts.Add(ir.dynamic("raw", /* raw */ header));  // cross-module type(s): Stmt
                    (body, idx) = _parse_block(chunks, idx, "block", module, td, lang);
                    stmts.Add(ir.dynamic("block", /* body */ body));  // cross-module type(s): Stmt
                    continue;
                }
                stmts.AddRange(before_stmts);
                stmts.AddRange(_parse_simple(text, lang));
                stmts.AddRange(prefix);
                idx = (idx + 1);
            }
            return (stmts, idx);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_block");
        }

        // ---------------------------------------------------------------------------
        // Type members
        // ---------------------------------------------------------------------------
        // duck type: methods
        // duck type: inline
        public static void _member_method(dynamic chunks, dynamic idx, dynamic header, dynamic text, dynamic td, dynamic module, dynamic lang, dynamic ch)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var fn = _parse_fn_header(header, lang);
            if (fn == null)
            {
                return null;
            }
            fn.comments.AddRange(ch.inline);
            (body, idx) = _parse_block(chunks, idx, "function", module, td, lang);
            fn.body = body;
            td.methods.Add(fn);
            return idx;
        #endif
            throw new System.NotImplementedException("bulk build: _member_method");
        }

        // duck type: types
        // duck type: inline
        public static void _member_nested_type(dynamic chunks, dynamic idx, dynamic header, dynamic text, dynamic td, dynamic module, dynamic lang, dynamic ch)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var tinfo = _type_header(header, lang);
            if (tinfo == null)
            {
                return null;
            }
            (kind, name, mods) = tinfo;
            var ntd = ir.dynamic(/* name */ name, /* kind */ kind);  // cross-module type(s): TypeDecl
            if (mods)
            {
                ntd.comments.Add(ir.dynamic(mods, "line", "inline"));  // cross-module type(s): Comment
            }
            ntd.comments.AddRange(ch.inline);
            idx = _parse_members(chunks, idx, ntd, module, lang);
            module.types.Add(ntd);
            return idx;
        #endif
            throw new System.NotImplementedException("bulk build: _member_nested_type");
        }

        // duck type: fields, comments
        public static void _member_cs_property(dynamic chunks, dynamic idx, dynamic header, dynamic text, dynamic td, dynamic module, dynamic lang, dynamic ch)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pm = _CS_PROPERTY_RE.match(header);
            if (!pm)
            {
                return null;
            }
            var n = chunks.Count;
            td.fields.Add(ir.dynamic(pm.group("name"), ir.parse_type(pm.group("type"))));  // cross-module type(s): Param
            List<string> accessors = new List<string>();
            var depth = 1;
            var j = idx;
            while ((j < n) && (depth > 0))
            {
                var piece = chunks[j].text.Trim();
                if (piece.StartsWith("}"))
                {
                    depth = (depth - 1);
                } else {
                    if (piece.EndsWith("{"))
                    {
                        depth = (depth + 1);
                    }
                }
                if (depth > 0)
                {
                    accessors.Add(piece);
                }
                j = (j + 1);
            }
            var original = (((header + " { ") + string.Join(" ", accessors)) + " }");
            td.comments.Add(ir.dynamic(original, "line", "inline"));  // cross-module type(s): Comment
            if ((j < n) && chunks[j].text.Trim().StartsWith("="))
            {
                original = (original + (" " + chunks[j].text.Trim()));
                td.comments.Add(ir.dynamic(chunks[j].text.Trim(), "line", "inline"));  // cross-module type(s): Comment
                j = (j + 1);
            }
            return j;
        #endif
            throw new System.NotImplementedException("bulk build: _member_cs_property");
        }

        // duck type: endswith()
        // duck type: fields
        public static dynamic _member_rust_fields(dynamic chunks, dynamic idx, dynamic header, dynamic text, dynamic td, dynamic module, dynamic lang, dynamic ch)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var part in _split_params((text.EndsWith("}")) ? (text[/* :-1 */ null]) : (text)))
            {
                var p = re.sub("^(?:pub(?:\\([^)]*\\))?\\s+)?", "", part.Trim());
                if (/* membership helper: p */ false)
                {
                    (fname, ftype) = p.Split(":", 1);
                    td.fields.Add(ir.dynamic(fname.Trim(), ir.parse_type(ftype.Trim())));  // cross-module type(s): Param
                } else {
                    if (p)
                    {
                        td.fields.Add(ir.dynamic(p, null));  // cross-module type(s): Param
                    }
                }
            }
            return idx;
        #endif
            throw new System.NotImplementedException("bulk build: _member_rust_fields");
        }

        public static int _parse_members(dynamic chunks, dynamic idx, dynamic td, dynamic module, dynamic lang = null)  // cross-module type(s): Module, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var n = chunks.Count;
            while (idx < n)
            {
                var ch = chunks[idx];
                var text = ch.text.Trim();
                td.comments.AddRange(ch.before);
                if (text.StartsWith("}"))
                {
                    return (idx + 1);
                }
                if (text.EndsWith("{"))
                {
                    var header = text[/* :-1 */ null].Trim();
                    idx = (idx + 1);  // body parsing starts after the header chunk
                    foreach (var kind_matches_handler in _MEMBER_BLOCK_HANDLERS)
                    {
                        if (!matches(header, text, lang, td))
                        {
                            continue;
                        }
                        var new_idx = handler(chunks, idx, header, text, td, module, lang, ch);
                        if (new_idx != null)
                        {
                            idx = new_idx;
                            break;
                        }
                        // Unknown member block: consume it, keep the original text.
                    }
                    continue;
                }
                // A simple member is either a C# field or verbatim text in a comment.
                var fm = ((lang == "csharp")) ? (_CS_FIELD_RE.match(text)) : (null);
                if (fm)
                {
                    td.fields.Add(ir.dynamic(fm.group("name"), ir.parse_type(fm.group("type"))));  // cross-module type(s): Param
                    td.comments.Add(ir.dynamic(text, "line", "inline"));  // cross-module type(s): Comment
                } else {
                    td.comments.Add(ir.dynamic(text, "line", "before"));  // cross-module type(s): Comment
                }
                idx = (idx + 1);
            }
            return idx;
        #endif
            throw new System.NotImplementedException("bulk build: _parse_members");
        }

        // ---------------------------------------------------------------------------
        // Public API
        // ---------------------------------------------------------------------------
        /// Parse *source* into a source-faithful ``vibeir.Module``.
        public static dynamic parse(string source, string lang = null)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var module = ir.dynamic(/* source_lang */ lang);  // cross-module type(s): Module
            try
            {
                (clean, recs) = _strip_comments((source || ""));
                var chunks = _make_chunks(clean);
                var trailing = _attach_comments(chunks, recs);
                (body, _) = _parse_block(chunks, 0, "module", module, null, lang);
                foreach (var c in trailing)
                {
                    module.comments.Add(c);
                }
                // Module has no statement list: keep top-level code in a synthetic
                // function and expose the same list through a ``body`` alias.
                if (body)
                {
                    var taken = module.functions.Select(f => f.name).ToList();
                    var name = (!(taken.Contains("main"))) ? ("main") : ("__main__");
                    while (taken.Contains(name))
                    {
                        name = (name + "_");
                    }
                    module.functions.Add(ir.dynamic(/* name */ name, /* body */ list(body), /* is_top_level */ true));  // cross-module type(s): Function
                    setattr(module, "body", list(body));
                }
            }
            catch (Exception e) when (e is Exception)
            {
                // Last-ditch preservation: never lose source text.
                module.comments.Add(ir.dynamic((source || ""), "line", "before"));  // cross-module type(s): Comment
            }
            return module;
        #endif
            throw new System.NotImplementedException("bulk build: parse");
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
            var _HEADER_HANDLERS = (("if", (h, l) => Convert.ToBoolean(re.match("^if\\b", h)), _handle_if), ("while", (h, l) => Convert.ToBoolean(re.match("^while\\b", h)), _handle_while), ("loop", (h, l) => ((l == "rust") && (h.Trim() == "loop")), _handle_loop), ("for", (h, l) => Convert.ToBoolean(re.match("^(?:for|foreach)\\b", h)), _handle_for), ("fn", (h, l) => (_parse_fn_header(h, l) != null), _handle_fn), ("type", (h, l) => (_type_header(h, l) != null), _handle_type), ("namespace", (h, l) => (_namespace_header(h, l) != null), _handle_namespace));
            var _MEMBER_BLOCK_HANDLERS = (("method", (h, t, l, td) => (_parse_fn_header(h, l) != null), _member_method), ("nested-type", (h, t, l, td) => (_type_header(h, l) != null), _member_nested_type), ("cs-property", (h, t, l, td) => ((l == "csharp") && (_CS_PROPERTY_RE.match(h) != null)), _member_cs_property), ("rust-fields", (h, t, l, td) => ((l == "rust") && (System.Linq.Enumerable.Contains<object>(new object[] { "struct", "enum" }, td.kind))), _member_rust_fields));
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

