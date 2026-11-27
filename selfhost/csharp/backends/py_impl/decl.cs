/// Declaration emission for the Python backend (VibeIR -> Python).
/// 
/// Functions, type declarations, imports and comments are grouped here; they all
/// produce lists of lines that the module assembler places with blank separators.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir.Comment;  // Python import, not a C# namespace
// using vibeir.Expr;  // Python import, not a C# namespace
// using vibeir.Function;  // Python import, not a C# namespace
// using vibeir.Import;  // Python import, not a C# namespace
// using vibeir.Param;  // Python import, not a C# namespace
// using vibeir.TypeDecl;  // Python import, not a C# namespace
// using expr._annotate;  // Python import, not a C# namespace
// using expr._ir_get;  // Python import, not a C# namespace
// using expr._is_decl_member;  // Python import, not a C# namespace
// using expr._iter_decl_members;  // Python import, not a C# namespace
// using expr._literal;  // Python import, not a C# namespace
// using expr._member_name;  // Python import, not a C# namespace
// using expr._name;  // Python import, not a C# namespace
// using expr._param_name;  // Python import, not a C# namespace
namespace decl_e6367c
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


    /// Declaration/comment rendering half of the shared emitter.
    public class DeclMixin
    {
        public List<string> comment_lines(dynamic comment, int indent)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (" " * indent);
            return ((comment.text || "").splitlines() || new List<string> { "" }).Select(line => (pad + (line.TrimEnd()) ? (("# " + line.TrimEnd())) : ("#"))).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: comment_lines");
        }
        public string comment_text(dynamic comment)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = ((comment.text || "").splitlines() || new List<string> { "" }).Select(line => line.TrimEnd()).ToList();
            return ("  # " + string.Join(" ", parts.Where(p => p).Select(p => p)));
        #endif
            throw new System.NotImplementedException("bulk build: comment_text");
        }
        /// Attach before / inline / after comments to a rendered item.
        public List<string> decorate(List<dynamic> comments, List<string> lines, int indent)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            comments = (comments || new List<dynamic>());
            List<string> @out = new List<string>();
            foreach (var c in comments)
            {
                if (c.placement == "before")
                {
                    @out.AddRange(this.comment_lines(c, indent));
                }
            }
            var start = @out.Count;
            @out.AddRange(lines);
            foreach (var c in comments)
            {
                if (c.placement == "inline")
                {
                    if (start < @out.Count)
                    {
                        @out[start] = (@out[start] + this.comment_text(c));
                    } else {
                        @out.AddRange(this.comment_lines(c, indent));
                    }
                }
            }
            foreach (var c in comments)
            {
                if (c.placement == "after")
                {
                    @out.AddRange(this.comment_lines(c, indent));
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: decorate");
        }
        public List<string> function_lines(dynamic fn, int indent, bool in_class = false)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @params = list((fn.@params || new List<dynamic>()));
            if (in_class && (@params.Count == 0 || !(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, _name(@params[0].name)))))
            {
                @params = (new List<dynamic> { dynamic("self") } + @params);  // cross-module type(s): Param
            }
            var pieces = new List<dynamic>();
            foreach (var p in @params)
            {
                var n = _param_name(p.name);
                var piece = (p.vtype) ? (("%s: %s" % (n, _annotate(this, p.vtype)))) : (n);
                if (p.@default != null)
                {
                    piece = (piece + (" = " + this.expr(p.@default)));
                }
                pieces.Add(piece);
            }
            var ret = ((fn.return_type != null)) ? ((" -> %s" % _annotate(this, fn.return_type))) : ("");
            var prefix = (fn.is_async) ? ("async ") : ("");
            var name = _name(fn.name);
            if (fn.is_constructor && (name != "__init__"))
            {
                name = "__init__";
            } else {
                if (fn.is_stringify && (name != "__str__"))
                {
                    name = "__str__";
                }
            }
            var lines = new List<bool> { ((" " * indent) + ("%sdef %s(%s)%s:" % (prefix, name, string.Join(", ", pieces), ret))) };
            lines.AddRange(this.body_lines(fn.body, (indent + 4)));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: function_lines");
        }
        /// One class-body line for a field, including its default initializer.
        public List<string> field_lines(dynamic field, int indent)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var vtype = _ir_get(field, "vtype", null);
            var annotation = (vtype) ? (_annotate(this, vtype)) : ("Any");
            var line = ((" " * indent) + ("%s: %s" % (_name(_member_name(field)), annotation)));
            var @default = _render_default(this, _ir_get(field, "default", null));
            if (@default)
            {
                line = (line + (" = " + @default));
            }
            return new List<bool> { line };
        #endif
            throw new System.NotImplementedException("bulk build: field_lines");
        }
        /// Attribute members of a Protocol, from any supported IR container.
        public List<string> protocol_attribute_lines(dynamic decl, int indent)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> lines = new List<string>();
            var seen = set();
            foreach (var field in (_ir_get(decl, "fields", null) || new List<dynamic>()))
            {
                if (_is_decl_member(field) && _ir_get(field, "is_method", false))
                {
                    continue;  // a method member stored in ``fields``
                }
                var name = _member_name(field);
                if (!name || (seen.Contains(name)))
                {
                    continue;
                }
                seen.Add(name);
                lines.AddRange(this.field_lines(field, indent));
            }
            foreach (var member in _iter_decl_members(decl))
            {
                if (_ir_get(member, "is_method", false))
                {
                    continue;
                }
                name = _member_name(member);
                if (!name || (seen.Contains(name)))
                {
                    continue;
                }
                seen.Add(name);
                lines.AddRange(this.field_lines(member, indent));
            }
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: protocol_attribute_lines");
        }
        /// One-line ``def m(...) -> T: ...`` stub for a Protocol method.
        public List<string> protocol_method_lines(dynamic fn, int indent)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pieces = new List<dynamic>();
            var @params = list((_ir_get(fn, "params", null) || new List<dynamic>()));
            if (_is_decl_member(fn) && (@params.Count == 0 || !(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, _param_name(_member_name(@params[0]))))))
            {
                // Member nodes omit the receiver; Function nodes keep it.
                @params = (new List<dynamic> { dynamic("self") } + @params);  // cross-module type(s): Param
            }
            foreach (var p in @params)
            {
                var n = _param_name(_member_name(p));
                var vt = _ir_get(p, "vtype", null);
                var piece = (vt) ? (("%s: %s" % (n, _annotate(this, vt)))) : (n);
                var @default = _ir_get(p, "default", null);
                if (@default != null)
                {
                    piece = (piece + (" = " + _render_default(this, @default)));
                }
                pieces.Add(piece);
            }
            var ret_type = _ir_get(fn, "return_type", null);
            var ret = ((ret_type != null)) ? ((" -> %s" % _annotate(this, ret_type))) : ("");
            var prefix = (_ir_get(fn, "is_async", false)) ? ("async ") : ("");
            var line = ((" " * indent) + ("%sdef %s(%s)%s: ..." % (prefix, _name(_member_name(fn)), string.Join(", ", pieces), ret)));
            return this.decorate(_ir_get(fn, "comments", null), new List<bool> { line }, indent);
        #endif
            throw new System.NotImplementedException("bulk build: protocol_method_lines");
        }
        public List<string> type_lines(dynamic decl, int indent)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (" " * indent);
            var inner = (" " * (indent + 4));
            var name = _name(_member_name(decl));
            var kind = (decl.kind || "class").ToLower();
            if (kind == "protocol")
            {
                (runtime_checkable, _) = protocol_decl_info(decl);
                var lines = new List<dynamic>();
                if (runtime_checkable)
                {
                    lines.Add((pad + "@runtime_checkable"));
                }
                lines.Add((pad + ("class %s(Protocol):" % name)));
                List<string> body = this.protocol_attribute_lines(decl, (indent + 4));
                var seen_methods = set();
                foreach (var method in (decl.methods || new List<dynamic>()))
                {
                    if (_is_decl_member(method))
                    {
                        continue;  // handled together with other dynamic nodes  // cross-module type(s): Member
                    }
                    seen_methods.Add(_member_name(method));
                    body.AddRange(this.protocol_method_lines(method, (indent + 4)));
                }
                foreach (var member in _iter_decl_members(decl))
                {
                    if (!_ir_get(member, "is_method", false))
                    {
                        continue;
                    }
                    name = _member_name(member);
                    if (seen_methods.Contains(name))
                    {
                        continue;  // the same method is already a dynamic node  // cross-module type(s): Function
                    }
                    seen_methods.Add(name);
                    body.AddRange(this.protocol_method_lines(member, (indent + 4)));
                }
                if (!body)
                {
                    body.Add((inner + "pass"));
                }
                lines.AddRange(body);
                return lines;
            }
            lines = new List<bool> { (pad + ("class %s:" % name)) };
            body = new List<dynamic>();
            // match kind:
            //     case 'enum':
            //         for i, f in enumerate(decl.fields or []):
            //             body.append(inner + '%s = %d' % (_name(_member_name(f)), i))
            //         if not body:
            //             body.append(inner + 'pass')
            //     case _:
            //         declared = set()
            //         for f in decl.fields or []:
            //             if _is_decl_member(f) and _ir_get(f, 'is_method', False):
            //                 continue
            //             fname = _member_name(f)
            //             if not fname or fname in declared:
            //                 continue
            //             declared.add(fname)
            //             body.extend(self.field_lines(f, indent + 4))
            //         for member in _iter_decl_members(decl):
            //             if _ir_get(member, 'is_method', False):
            //                 continue
            //             fname = _member_name(member)
            //             if not fname or fname in declared:
            //                 continue
            //             declared.add(fname)
            //             body.extend(self.field_lines(member, indent + 4))
            //         for method in decl.methods or []:
            //             if _is_decl_member(method):
            //                 continue
            //             body.extend(self.function_lines(method, indent + 4, in_class=True))
            //         if not body:
            //             body.append(inner + 'pass')
            lines.AddRange(body);
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: type_lines");
        }
        public List<string> import_lines(dynamic imp, int indent)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var line = _import_line(imp);
            return (line) ? (new List<string> { ((" " * indent) + line) }) : (new List<dynamic>());
        #endif
            throw new System.NotImplementedException("bulk build: import_lines");
        }
    }

    public static partial class Program
    {
        /// Return ``(runtime_checkable, visible_comments)`` for a protocol decl.
        /// 
        /// The Python frontend records ``@runtime_checkable`` and the ``Protocol``
        /// base as ordinary before-comments; the backend turns them into a real
        /// decorator/class base instead of echoing them as comments.
        public static ValueTuple<bool, List<dynamic>> protocol_decl_info(dynamic decl)  // cross-module type(s): Comment, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var runtime_checkable = Convert.ToBoolean(getattr(decl, "runtime_checkable", false));
            List<dynamic> visible = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var c in (decl.comments || new List<dynamic>()))
            {
                var text = (c.text || "").Trim();
                if (/* membership helper: text */ false)
                {
                    runtime_checkable = true;
                    continue;
                }
                if ((text == "extends Protocol") || (text.StartsWith("extends ") && (/* membership helper: text.ToLower() */ false)))
                {
                    continue;
                }
                visible.Add(c);
            }
            return (runtime_checkable, visible);
        #endif
            throw new System.NotImplementedException("bulk build: protocol_decl_info");
        }

        /// Render a ``Param.default`` as a Python expression.
        /// 
        /// Old frontends leave defaults as ``None``.  Newer ones store an ``Expr``
        /// (or its ``asdict()`` mapping); a bare Python value is accepted as a
        /// last-resort convenience so a partially converted IR still renders.
        // duck type: expr()
        public static string _render_default(dynamic em, dynamic @default)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (@default == null)
            {
                return "";
            }
            if (isinstance(@default, dynamic))  // cross-module type(s): Expr
            {
                return em.expr(@default);
            }
            if (isinstance(@default, dict) && (/* membership helper: @default */ false))
            {
                try
                {
                    return em.expr(dynamic(/* **kwargs @default */ null));  // cross-module type(s): Expr
                }
                catch (Exception e) when (e is TypeError)
                {
                    {
                    }
                }
            }
            return _literal(@default);
        #endif
            throw new System.NotImplementedException("bulk build: _render_default");
        }

        /// Render a raw dotted path, preferring ``from X import Y`` where safe.
        public static string _dotted_import_line(string path)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var plain = ("import " + path);
            if (!(path.Contains(".")) || (/* membership helper: _KNOWN_SUBMODULES */ false))
            {
                return plain;
            }
            // A path already carrying ``as ...`` (or any other whitespace) is left to
            // the existing best-effort behaviour.
            if (path.Select(ch => ch.isspace()).Any(null))
            {
                return plain;
            }
            if (path.StartsWith("collections.abc."))
            {
                (module, name) = ("collections.abc", path[/* len('collections.abc.'): */ null]);
            } else {
                (module, _, name) = path.partition(".");
                if (!(/* membership helper: _KNOWN_MODULES */ false))
                {
                    return plain;
                }
            }
            if (!name.isidentifier())
            {
                return plain;
            }
            return ("from %s import %s" % (module, name));
        #endif
            throw new System.NotImplementedException("bulk build: _dotted_import_line");
        }

        /// Best-effort normalization of an import path into a Python import.
        public static string _import_line(dynamic imp)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var path = ((imp.path || "")).ToString().Trim();
            if (path.Length == 0)
            {
                return "";
            }
            path = re.sub("^(pub\\s+)?(use|using|import|require|#include)\\s+", "", path);
            path = re.sub("^require\\s*\\(\\s*", "", path);
            path = path.Trim().Trim(";").Trim();
            if (((path.Length >= 2) && (path[0] == path[-1])) && ("\"'".Contains(path[0])))
            {
                path = path[/* 1:-1 */ null];
            }
            path = path.Trim("<>").Trim();
            path = path.Replace("::", ".").Replace("/", ".");
            var match = re.match("^from\\s+(\\S+)\\s+import\\s+(.+)$", path, re.IGNORECASE);
            if (match)
            {
                var line = ("from %s import %s" % (match.group(1), match.group(2)));
            } else {
                line = _dotted_import_line(path);
            }
            if (imp.alias)
            {
                line = (line + (" as " + _name(imp.alias)));
            }
            return line;
        #endif
            throw new System.NotImplementedException("bulk build: _import_line");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // A dotted path produced by ``from X import Y`` in the source frontend is
            // stored as ``X.Y`` in VibeIR.  For well-known modules that is almost always a
            // *name* inside the module (``typing.Protocol``, ``collections.abc.Iterable``),
            // not a submodule, so ``import typing.Protocol`` fails at runtime.  A small
            // known-module set lets us rewrite those to ``from X import Y`` without
            // touching ordinary module paths (``import os.path`` stays an ``import``).
            var _KNOWN_MODULES = frozenset(new HashSet<string> { "typing", "collections", "abc", "dataclasses", "enum", "pathlib", "os", "sys", "math", "re", "json", "unittest", "asyncio", "functools", "itertools" });
            // Dotted paths that really are modules and must keep the plain ``import`` form.
            var _KNOWN_SUBMODULES = frozenset(new HashSet<string> { "collections.abc", "os.path" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

