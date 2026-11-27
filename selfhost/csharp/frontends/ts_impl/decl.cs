/// TypeScript declarations: imports, functions and classes.
/// 
/// ``DeclMixin`` supplies declaration parsing.  Class members are classified
/// through a small type-keyed registry so methods, fields and comments all survive
/// with their original visibility and type spellings (via ``vibeir.parse_type``).
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir.Comment;  // Python import, not a C# namespace
// using vibeir.Function;  // Python import, not a C# namespace
// using vibeir.Import;  // Python import, not a C# namespace
// using vibeir.Param;  // Python import, not a C# namespace
// using vibeir.Stmt;  // Python import, not a C# namespace
// using vibeir.TypeDecl;  // Python import, not a C# namespace
// using expr.ExprMixin;  // Python import, not a C# namespace
// using expr._expr_text;  // Python import, not a C# namespace
// using lex._MODIFIERS;  // Python import, not a C# namespace
namespace decl_c73e97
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


    /// Declaration methods for the composite TypeScript parser.
    public class DeclMixin
    {
        public ValueTuple<dynamic, int> _parse_import()  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.take();  // import
            var tokens = this._read_until(new HashSet<string> { ";", "}" });
            this.accept(";");
            var text = this._join(tokens);
            var path = text;
            foreach (var tok in tokens)
            {
                if (tok.kind == "string")
                {
                    path = this._string_value(tok);
                    break;
                }
            }
            var alias = "";
            var values = tokens.Select(t => t.value).ToList();
            if (values.Contains("as"))
            {
                var idx = values.index("as");
                if ((idx + 1) < values.Count)
                {
                    alias = values[(idx + 1)];
                }
            } else {
                if (values && !(System.Linq.Enumerable.Contains<object>(new object[] { "string", "{", "*" }, values[0])))
                {
                    alias = values[0];
                }
            }
            if (((values.Contains("{")) && (values.Contains("}"))) && path)
            {
                var names = values[/* values.index('{') + 1:values.index('}') */ null];
                if (names)
                {
                    this.module_comments.Add(vibeir.comment(("imported: " + string.Join(", ", names)), "line", "inline"));
                }
            }
            return (dynamic(/* path */ path, /* alias */ alias), this.prev_line());  // cross-module type(s): Import
        #endif
            throw new System.NotImplementedException("bulk build: _parse_import");
        }
        public ValueTuple<dynamic, int> _parse_function(string visibility, bool is_async = false, string name = null)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (name == null)
            {
                this.take();  // function
                name = ((this.peek().kind == "ident")) ? (this.take().value) : ("");
            }
            // optional type parameter list <T, U>
            if (this.accept("<"))
            {
                var depth = 1;
                while ((depth > 0) && (this.peek().kind != "eof"))
                {
                    var t = this.take();
                    if (t.value == "<")
                    {
                        depth = (depth + 1);
                    } else {
                        if (t.value == ">")
                        {
                            depth = (depth - 1);
                        }
                    }
                }
            }
            List<dynamic> @params = new List<dynamic>();  // cross-module type(s): Param
            List<dynamic> extra_comments = new List<dynamic>();  // cross-module type(s): Comment
            if (this.accept("("))
            {
                var guard = 0;
                while ((!this.at(")") && (this.peek().kind != "eof")))
                {
                    guard = (guard + 1);
                    if (guard > 1000)
                    {
                        break;
                    }
                    if (this.accept(","))
                    {
                        continue;
                    }
                    if (this.accept("..."))
                    {
                        extra_comments.Add(vibeir.comment("rest parameter", "line", "inline"));
                    }
                    if (this.peek().kind != "ident")
                    {
                        var tokens = this._read_until(new HashSet<string> { ",", ")" });
                        extra_comments.Add(vibeir.comment(this._join(tokens), "line", "inline"));
                        continue;
                    }
                    var name_tok = this.take();
                    this.accept("?");  // optional marker
                    var vtype = null;
                    if (this.accept(":"))
                    {
                        vtype = vibeir.parse_type(this._join(this._read_until(new HashSet<string> { ",", ")", "=" })));
                    }
                    if (this.accept("="))
                    {
                        var @default = this._join(this._read_until(new HashSet<string> { ",", ")" }));
                        extra_comments.Add(vibeir.comment($"{name_tok.value} = {@default} (default)", "line", "inline"));
                    }
                    @params.Add(dynamic(/* name */ name_tok.value, /* vtype */ vtype));  // cross-module type(s): Param
                }
                this.accept(")");
            }
            var return_type = null;
            if (this.accept(":"))
            {
                return_type = vibeir.parse_type(this._join(this._read_until(new HashSet<string> { "{" })));
            }
            List<dynamic> body = new List<dynamic>();  // cross-module type(s): Stmt
            var end_line = this.prev_line();
            if (this.at("{"))
            {
                (body, end_line) = this._parse_block();
            }
            var fn = dynamic(/* name */ name, /* params */ @params, /* return_type */ return_type, /* body */ body, /* comments */ extra_comments, /* visibility */ visibility, /* is_async */ is_async);  // cross-module type(s): Function
            return (fn, end_line);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_function");
        }
        public ValueTuple<dynamic, int> _parse_method(string visibility)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = this.take().value;
            return this._parse_function(visibility, /* name */ name);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_method");
        }
        public ValueTuple<dynamic, int> _parse_field()  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name_tok = this.take();
            this.accept("?");
            var vtype = null;
            if (this.accept(":"))
            {
                vtype = vibeir.parse_type(this._join(this._read_until(new HashSet<string> { ";", "=", "}" })));
            }
            var expr = null;
            if (this.accept("="))
            {
                expr = this._parse_expression();
            }
            this.accept(";");
            return (dynamic("var", /* name */ name_tok.value, /* vtype */ vtype, /* expr */ expr), this.prev_line());  // cross-module type(s): Stmt
        #endif
            throw new System.NotImplementedException("bulk build: _parse_field");
        }
        public ValueTuple<List<dynamic>, List<dynamic>, List<dynamic>, int> _parse_class_items()  // cross-module type(s): Comment, Function, Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var open_tok = this.take();  // '{'
            List<dynamic> fields = new List<dynamic>();  // cross-module type(s): Param
            List<dynamic> methods = new List<dynamic>();  // cross-module type(s): Function
            List<dynamic> comments = new List<dynamic>();  // cross-module type(s): Comment
            var guard = 0;
            while (!this.at("}") && (this.peek().kind != "eof"))
            {
                guard = (guard + 1);
                if (guard > 100000)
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
                var visibility = "";
                while ((this.peek().kind == "ident") && (/* membership helper: _MODIFIERS */ false))
                {
                    var modifier = this.take().value;
                    if (System.Linq.Enumerable.Contains<object>(new object[] { "public", "private", "protected" }, modifier))
                    {
                        visibility = modifier;
                    }
                }
                var before = this.pos;
                if ((this.peek().kind == "ident") && (this.peek(1).value == "("))
                {
                    (item, end_line) = this._parse_method(visibility);
                } else {
                    if (this.peek().kind == "ident")
                    {
                        (item, end_line) = this._parse_field();
                    } else {
                        (item, end_line) = this._parse_item(visibility);
                    }
                }
                if (this.pos == before)
                {
                    this.take();
                }
                var inline = this._inline(start_line, end_line);
                _CLASS_MEMBER_HANDLERS[_member_kind(item)](item, fields, methods, comments, leading, inline);
            }
            var close = (this.accept("}") || open_tok);
            return (fields, methods, comments, close.line);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_class_items");
        }
        public ValueTuple<dynamic, int> _parse_class(string visibility, string kind)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.take();  // class / interface
            var name = ((this.peek().kind == "ident")) ? (this.take().value) : ("");
            List<dynamic> comments = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var keyword in ("extends", "implements"))
            {
                if (this.accept(keyword))
                {
                    var text = this._join(this._read_until(new HashSet<string> { "{" }));
                    if (text)
                    {
                        comments.Add(vibeir.comment($"{keyword} {text}", "line", "before"));
                    }
                }
            }
            List<dynamic> fields = new List<dynamic>();  // cross-module type(s): Param
            List<dynamic> methods = new List<dynamic>();  // cross-module type(s): Function
            var end_line = this.prev_line();
            if (this.at("{"))
            {
                (fields, methods, member_comments, end_line) = this._parse_class_items();
                comments.AddRange(member_comments);
            }
            foreach (var method in methods)
            {
                if (!method.visibility)
                {
                    method.visibility = visibility;
                }
            }
            var decl = dynamic(/* name */ name, /* kind */ kind, /* fields */ fields, /* methods */ methods, /* comments */ comments);  // cross-module type(s): TypeDecl
            return (decl, end_line);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_class");
        }
    }

    public static partial class Program
    {
        // duck type: kind
        public static string _member_kind(dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(item, dynamic))  // cross-module type(s): Function
            {
                return "method";
            }
            if (isinstance(item, dynamic) && (item.kind == "var"))  // cross-module type(s): Stmt
            {
                return "field";
            }
            if (isinstance(item, list))
            {
                return "list";
            }
            return "comment";
        #endif
            throw new System.NotImplementedException("bulk build: _member_kind");
        }

        /// Fold one item of a multi-item class member into the type declaration.
        // duck type: kind, comments, name, vtype
        // duck type: append()
        // duck type: append()
        // duck type: extend()
        public static void _absorb_subitem(dynamic item, dynamic fields, dynamic methods, dynamic comments)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // match item:
            //     case Function():
            //         methods.append(item)
            //     case Stmt() if item.kind == 'var':
            //         fields.append(Param(name=item.name, vtype=item.vtype))
            //     case Stmt():
            //         comments.extend(item.comments)
        #endif
            throw new System.NotImplementedException("bulk build: _absorb_subitem");
        }

        // duck type: comments
        public static dynamic _with_comments(dynamic item, dynamic comments)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            item.comments = (list(comments) + list(item.comments));
            return item;
        #endif
            throw new System.NotImplementedException("bulk build: _with_comments");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _CLASS_MEMBER_HANDLERS = new Dictionary<string, dynamic> { {"method", (item, fields, methods, comments, leading, inline) => methods.Add(_with_comments(item, (leading + inline)))}, {"field", (item, fields, methods, comments, leading, inline) => (_with_comments(item, (leading + inline)), fields.Add(dynamic(/* name */ item.name, /* vtype */ item.vtype)), comments.AddRange(item.comments))}, {"list", (item, fields, methods, comments, leading, inline) => (comments.AddRange((leading + inline)), item.Select(sub => _absorb_subitem(sub, fields, methods, comments)).ToList())}, {"comment", (item, fields, methods, comments, leading, inline) => comments.AddRange((leading + inline))} };  // cross-module type(s): Param
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

