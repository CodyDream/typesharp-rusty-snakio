/// TypeScript module assembly and parser state.
/// 
/// The parser state (tokens, cursor, comments) lives in the composite
/// ``_TSParser`` class; methods are supplied by the ``StmtMixin`` / ``DeclMixin``
/// mixins (which in turn include ``ExprMixin``).  Collected items are bucketed by
/// type through registries, with comment statements folded into the module or the
/// synthetic top-level function as appropriate.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir.Comment;  // Python import, not a C# namespace
// using vibeir.Function;  // Python import, not a C# namespace
// using vibeir.Import;  // Python import, not a C# namespace
// using vibeir.Module;  // Python import, not a C# namespace
// using vibeir.Stmt;  // Python import, not a C# namespace
// using vibeir.TypeDecl;  // Python import, not a C# namespace
// using lex._Tok;  // Python import, not a C# namespace
// using lex._tokenize;  // Python import, not a C# namespace
// using stmt.StmtMixin;  // Python import, not a C# namespace
// using decl.DeclMixin;  // Python import, not a C# namespace
namespace parse_65e910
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


    // extends StmtMixin, DeclMixin
    public class _TSParser
    {
        public string source;
        public int pos;
        public HashSet<dynamic> used;
        public HashSet<dynamic> known;
        public List<dynamic> module_comments;

        public _TSParser(string source)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.source = source;
            (this.tokens, this.comments) = _tokenize(source);
            this.pos = 0;
            this.used = set();
            this.known = set();
            this.module_comments = new List<dynamic>();
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public dynamic peek(int ahead = 0)  // cross-module type(s): _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var idx = Math.Min((this.pos + ahead), (this.tokens.Count - 1));
            return this.tokens[idx];
        #endif
            throw new System.NotImplementedException("bulk build: peek");
        }

        public bool at(string value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((this.peek().value == value) && (this.peek().kind != "eof"));
        #endif
            throw new System.NotImplementedException("bulk build: at");
        }

        public dynamic take()  // cross-module type(s): _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var tok = this.peek();
            if (this.pos < (this.tokens.Count - 1))
            {
                this.pos = (this.pos + 1);
            }
            return tok;
        #endif
            throw new System.NotImplementedException("bulk build: take");
        }

        public dynamic accept(string value)  // cross-module type(s): _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (this.at(value))
            {
                return this.take();
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: accept");
        }

        public dynamic expect(string value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this.accept(value);
        #endif
            throw new System.NotImplementedException("bulk build: expect");
        }

        public int prev_line()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return this.tokens[Math.Max(0, (this.pos - 1))].line;
        #endif
            throw new System.NotImplementedException("bulk build: prev_line");
        }

        public List<dynamic> _leading(int before_line)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var idx_cmt in enumerate(this.comments))
            {
                if (!(this.used.Contains(idx)) && (cmt.line < before_line))
                {
                    this.used.Add(idx);
                    found.Add(vibeir.comment(cmt.text, cmt.style, cmt.placement));
                }
            }
            return found;
        #endif
            throw new System.NotImplementedException("bulk build: _leading");
        }

        public List<dynamic> _inline(int start_line, int end_line)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var idx_cmt in enumerate(this.comments))
            {
                if (!(this.used.Contains(idx)) && ((start_line <= cmt.line) <= end_line))
                {
                    this.used.Add(idx);
                    found.Add(vibeir.comment(cmt.text, cmt.style, cmt.placement));
                }
            }
            return found;
        #endif
            throw new System.NotImplementedException("bulk build: _inline");
        }

        public List<dynamic> _leftover_comments()  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return enumerate(this.comments).Where(idx_cmt => !(this.used.Contains(idx))).Select(idx_cmt => vibeir.comment(cmt.text, cmt.style, cmt.placement)).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _leftover_comments");
        }

        // @staticmethod
        public static string _join(List<dynamic> tokens)  // cross-module type(s): _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @out = "";
            foreach (var tok in tokens)
            {
                var val = tok.value;
                if (@out.Length == 0)
                {
                    @out = val;
                } else {
                    if (System.Linq.Enumerable.Contains<object>(new object[] { ",", ";", ")", "]", "}", ">", ".", "?", "(", "[" }, val))
                    {
                        @out = (@out + val);
                    } else {
                        if (System.Linq.Enumerable.Contains<object>(new object[] { "<", ".", "(", "[", "?" }, @out[-1]))
                        {
                            @out = (@out + val);
                        } else {
                            @out = (@out + (" " + val));
                        }
                    }
                }
            }
            return @out.Trim();
        #endif
            throw new System.NotImplementedException("bulk build: _join");
        }

        public List<dynamic> _read_until(HashSet<string> delims)  // cross-module type(s): _Tok
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> collected = new List<dynamic>();  // cross-module type(s): _Tok
            var depth = 0;
            while (this.peek().kind != "eof")
            {
                var tok = this.peek();
                if ((depth == 0) && (delims.Contains(tok.value)))
                {
                    break;
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "(", "[", "{" }, tok.value))
                {
                    depth = (depth + 1);
                } else {
                    if ((System.Linq.Enumerable.Contains<object>(new object[] { ")", "]", "}" }, tok.value)))
                    {
                        if (depth == 0)
                        {
                            break;
                        }
                        depth = (depth - 1);
                    }
                }
                collected.Add(this.take());
            }
            return collected;
        #endif
            throw new System.NotImplementedException("bulk build: _read_until");
        }

        public List<dynamic> _items_to_stmts(List<object> items)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Stmt
            foreach (var item in items)
            {
                var convert = _ITEM_AS_STMT[type(item)];
                if (convert == null)
                {
                    // Nothing is silently dropped: keep an unknown item verbatim.
                    @out.Add(dynamic("raw", /* raw */ (item).ToString()));  // cross-module type(s): Stmt
                } else {
                    @out.Add(convert(item));
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _items_to_stmts");
        }

        public dynamic parse()  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var items = this._parse_items(stop_at_brace: false);
            var mod = dynamic(/* source_lang */ "typescript");  // cross-module type(s): Module
            List<dynamic> imports = new List<dynamic>();  // cross-module type(s): Import
            List<dynamic> functions = new List<dynamic>();  // cross-module type(s): Function
            List<dynamic> types = new List<dynamic>();  // cross-module type(s): TypeDecl
            List<dynamic> top_stmts = new List<dynamic>();  // cross-module type(s): Stmt
            var buckets = new Dictionary<string, dynamic> { {"imports", imports}, {"functions", functions}, {"types", types} };
            foreach (var item in items)
            {
                var target = top_stmts;
                foreach (var item_type_bucket_name in _MODULE_BUCKETS)
                {
                    if (isinstance(item, item_type))
                    {
                        target = buckets[bucket_name];
                        break;
                    }
                }
                target.Add(item);
            }
            var leftover = this._leftover_comments();
            if (leftover)
            {
                if (top_stmts)
                {
                    var comments_stmts = leftover.Select(c => dynamic("comment", /* comments */ new List<dynamic> { c })).ToList();  // cross-module type(s): Stmt
                    top_stmts.AddRange(comments_stmts);
                } else {
                    this.module_comments.AddRange(leftover);
                }
            }
            mod.imports = imports;
            mod.functions = functions;
            mod.types = types;
            mod.comments = this.module_comments;
            if (top_stmts)
            {
                var taken = functions.Select(f => f.name).ToList();
                var name = (!(taken.Contains("main"))) ? ("main") : ("__main__");
                while (taken.Contains(name))
                {
                    name = (name + "_");
                }
                functions.Add(dynamic(/* name */ name, /* body */ top_stmts, /* is_top_level */ true));  // cross-module type(s): Function
            }
            setattr(mod, "body", list(top_stmts));
            return mod;
        #endif
            throw new System.NotImplementedException("bulk build: parse");
        }

        public List<object> _parse_items(bool stop_at_brace)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<object> @out = new List<object>();
            var guard = 0;
            while (this.peek().kind != "eof")
            {
                guard = (guard + 1);
                if (guard > 100000)  // defensive: never loop forever
                {
                    break;
                }
                if (stop_at_brace && this.at("}"))
                {
                    break;
                }
                if (this.at(";"))
                {
                    this.take();
                    continue;
                }
                var start_line = this.peek().line;
                var leading = this._leading(start_line);
                var before = this.pos;
                var extra_start = this.module_comments.Count;
                (item, end_line) = this._parse_item();
                if (this.pos == before)  // paranoia: force progress
                {
                    this.take();
                }
                var inline = this._inline(start_line, end_line);
                var extra = this.module_comments[/* extra_start: */ null];
                // del self.module_comments[extra_start:]
                _ITEM_COLLECTORS[_classify_collected(item)](this, @out, item, leading, extra, inline);
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _parse_items");
        }
    }

    public static partial class Program
    {
        // -- item-to-statement conversion registry ------------------------------------
        public static dynamic _stmt_as_stmt(dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return item;
        #endif
            throw new System.NotImplementedException("bulk build: _stmt_as_stmt");
        }

        // duck type: path
        public static dynamic _import_as_stmt(dynamic item)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return dynamic("raw", /* raw */ ("import " + item.path));  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _import_as_stmt");
        }

        // duck type: name
        public static dynamic _function_as_stmt(dynamic item)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return dynamic("raw", /* raw */ $"function {item.name}() {{ ... }}");  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _function_as_stmt");
        }

        // duck type: kind, name
        public static dynamic _type_as_stmt(dynamic item)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return dynamic("raw", /* raw */ $"{item.kind} {item.name} {{ ... }}");  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _type_as_stmt");
        }

        // -- collected-item comment attachment registry -------------------------------
        public static string _classify_collected(dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(item, list))
            {
                return "list";
            }
            if (isinstance(item, (dynamic, dynamic)))  // cross-module type(s): Function, TypeDecl
            {
                return "decl";
            }
            if (isinstance(item, dynamic))  // cross-module type(s): Import
            {
                return "import";
            }
            return "stmt";
        #endif
            throw new System.NotImplementedException("bulk build: _classify_collected");
        }

        // duck type: append(), extend()
        public static void _collect_list(dynamic self, dynamic @out, dynamic item, dynamic leading, dynamic extra, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var cmt in ((leading + extra) + inline))
            {
                @out.Add(dynamic("comment", /* comments */ new List<dynamic> { cmt }));  // cross-module type(s): Stmt
            }
            @out.AddRange(item);
        #endif
            throw new System.NotImplementedException("bulk build: _collect_list");
        }

        // duck type: append()
        // duck type: comments
        public static void _collect_decl(dynamic self, dynamic @out, dynamic item, dynamic leading, dynamic extra, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            item.comments = (((leading + inline) + extra) + list(item.comments));
            @out.Add(item);
        #endif
            throw new System.NotImplementedException("bulk build: _collect_decl");
        }

        // duck type: module_comments
        // duck type: append()
        public static void _collect_import(dynamic self, dynamic @out, dynamic item, dynamic leading, dynamic extra, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.module_comments.AddRange(((leading + extra) + inline));
            @out.Add(item);
        #endif
            throw new System.NotImplementedException("bulk build: _collect_import");
        }

        // duck type: append()
        // duck type: comments
        public static void _collect_stmt(dynamic self, dynamic @out, dynamic item, dynamic leading, dynamic extra, dynamic inline)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var cmt in leading)
            {
                @out.Add(dynamic("comment", /* comments */ new List<dynamic> { cmt }));  // cross-module type(s): Stmt
            }
            item.comments.AddRange(inline);
            @out.Add(item);
        #endif
            throw new System.NotImplementedException("bulk build: _collect_stmt");
        }

        /// Parse TypeScript *source* into a VibeIR :class:`Module`.
        public static dynamic parse(string source)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new _TSParser(source).parse();
        #endif
            throw new System.NotImplementedException("bulk build: parse");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _ITEM_AS_STMT = new Dictionary<dynamic, dynamic> { {dynamic, _stmt_as_stmt}, {dynamic, _import_as_stmt}, {dynamic, _function_as_stmt}, {dynamic, _type_as_stmt} };  // cross-module type(s): Function, Import, Stmt, TypeDecl
            // -- module bucketing registry -------------------------------------------------
            var _MODULE_BUCKETS = ((dynamic, "imports"), (dynamic, "functions"), (dynamic, "types"));  // cross-module type(s): Function, Import, TypeDecl
            var _ITEM_COLLECTORS = new Dictionary<string, dynamic> { {"list", _collect_list}, {"decl", _collect_decl}, {"import", _collect_import}, {"stmt", _collect_stmt} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

