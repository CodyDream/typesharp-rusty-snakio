/// Declaration emission for the TypeScript backend (VibeIR -> TypeScript).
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
// using vibeir.TypeDecl;  // Python import, not a C# namespace
// using expr.Expr;  // Python import, not a C# namespace
// using expr._field_name;  // Python import, not a C# namespace
// using expr._is_decl_member;  // Python import, not a C# namespace
// using expr._is_dict_type;  // Python import, not a C# namespace
// using expr._iter_decl_members;  // Python import, not a C# namespace
// using expr._literal;  // Python import, not a C# namespace
// using expr._mget;  // Python import, not a C# namespace
// using expr._member_is_method;  // Python import, not a C# namespace
// using expr._member_name;  // Python import, not a C# namespace
// using expr._name;  // Python import, not a C# namespace
// using expr._param_name;  // Python import, not a C# namespace
// using expr._string;  // Python import, not a C# namespace
namespace decl_51960e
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
            var text = (comment.text || "");
            var parts = (text.splitlines() || new List<string> { "" });
            var style = (comment.style || "line").ToLower();
            // match style:
            //     case 'block' | 'doc':
            //         opener = '/**' if style == 'doc' else '/*'
            //         if len(parts) == 1:
            //             return [pad + opener + ' ' + parts[0].rstrip() + ' */']
            //         lines = [pad + opener]
            //         lines.extend((pad + ' * ' + p.rstrip() for p in parts))
            //         lines.append(pad + ' */')
            //         return lines
            //     case _:
            //         return [pad + '// ' + p.rstrip() if p.rstrip() else pad + '//' for p in parts]
        #endif
            throw new System.NotImplementedException("bulk build: comment_lines");
        }
        public string comment_text(dynamic comment)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = ((comment.text || "").splitlines() || new List<string> { "" }).Select(p => (p.TrimEnd() || "")).ToList();
            return ("  // " + string.Join(" ", parts.Where(p => p).Select(p => p)));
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
        public List<string> function_lines(dynamic fn, int indent, bool method = false, bool signature_only = false)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (" " * indent);
            var modifiers = "";
            var visibility = ((_mget(fn, "visibility", "") || "")).ToString();
            if (method && (System.Linq.Enumerable.Contains<object>(new object[] { "public", "private", "protected" }, visibility)))
            {
                modifiers = (visibility + " ");
            }
            if (_mget(fn, "is_async", false))
            {
                modifiers = (modifiers + "async ");
            }
            var @params = list((_mget(fn, "params", null) || new List<dynamic>()));
            var receiver = _mget(fn, "receiver", "");
            if (receiver)
            {
                // The receiver is implicit in a TS method (``this``).
                @params = @params.Where(p => (_mget(p, "name", "")).ToString() != (receiver).ToString()).Select(p => p).ToList();
            }
            var pieces = new List<dynamic>();
            foreach (var p in @params)
            {
                var n = _param_name(_mget(p, "name", ""));
                var vt = _mget(p, "vtype", null);
                if (_is_dict_type(vt))
                {
                    getattr(this, "dict_names", set()).Add(n);
                }
                var piece = (vt) ? (("%s: %s" % (n, this.type_text(vt)))) : (n);
                var @default = _mget(p, "default", null);
                if (@default != null)
                {
                    piece = (piece + (" = " + _render_default(this, @default)));
                }
                pieces.Add(piece);
            }
            var name = _name(_member_name(fn));
            if (_mget(fn, "is_constructor", false))
            {
                name = "constructor";
                var ret = "";  // a constructor has no return type annotation
            } else {
                if (_mget(fn, "is_stringify", false))
                {
                    name = "toString";
                    ret = ": string";
                } else {
                    var rt = _mget(fn, "return_type", null);
                    ret = ((rt != null)) ? ((": %s" % this.type_text(rt))) : ("");
                }
            }
            var keyword = ((method || signature_only)) ? ("") : ("function ");
            var head = ("%s%s%s(%s)%s" % (modifiers, keyword, name, string.Join(", ", pieces), ret));
            if (signature_only)
            {
                return new List<string> { ((pad + head) + ";") };
            }
            var lines = new List<string> { ((pad + head) + " {") };
            var old_receiver = getattr(this, "receiver", "");
            if (method)
            {
                this.receiver = (receiver || "");
            }
            lines.AddRange(this.body_lines((_mget(fn, "body", null) || new List<dynamic>()), (indent + 4)));
            this.receiver = old_receiver;
            lines.Add((pad + "}"));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: function_lines");
        }
        /// Infer class fields assigned as ``self.x = ...`` in ``__init__``.
        public List<string> _constructor_fields(List<dynamic> methods)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> found = new List<string>();
            var seen = set();
            foreach (var fn in (methods || new List<dynamic>()))
            {
                if (!_mget(fn, "is_constructor", false))
                {
                    continue;
                }
                var param_types = /* {_param_name(_mget(p, 'name', '')): self.type_text(_mget(p, 'vtype', None)) if _mget(p, 'vtype', None) else 'any' for p in _mget(fn, 'params', None) or []} */ null;
                foreach (var st in (_mget(fn, "body", null) || new List<dynamic>()))
                {
                    if ((st.kind != "assign") || (st.target == null))
                    {
                        continue;
                    }
                    var tgt = st.target;
                    if ((tgt.kind != "field") || (tgt.target == null))
                    {
                        continue;
                    }
                    var recv = tgt.target;
                    if ((recv.kind != "ident") || !(System.Linq.Enumerable.Contains<object>(new object[] { fn.receiver, "self", "this" }, (recv.value).ToString())))
                    {
                        continue;
                    }
                    var name = _field_name(tgt.value);
                    if (seen.Contains(name))
                    {
                        continue;
                    }
                    var typ = "any";
                    if ((st.expr != null) && (st.expr.kind == "ident"))
                    {
                        typ = param_types[_param_name(st.expr.value)];
                    }
                    seen.Add(name);
                    found.Add(("%s: %s;" % (name, typ)));
                }
            }
            return found;
        #endif
            throw new System.NotImplementedException("bulk build: _constructor_fields");
        }
        public List<string> type_lines(dynamic decl, int indent)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pad = (" " * indent);
            var inner = (" " * (indent + 4));
            var name = _name(decl.name);
            var kind = (decl.kind || "class").ToLower();
            // match kind:
            //     case 'enum':
            //         lines = [pad + 'enum %s {' % name]
            //         fields = list(decl.fields or [])
            //         for i, f in enumerate(fields):
            //             comma = ',' if i < len(fields) - 1 else ''
            //             lines.append(inner + _name(f.name) + comma)
            //         for method in decl.methods or []:
            //             lines.extend(self.function_lines(method, indent + 4, method=True))
            //         lines.append(pad + '}')
            //         return lines
            // A protocol is structurally typed in TypeScript, so it becomes a
            // native ``interface`` with signatures only (no stub bodies).
            var keyword = ((System.Linq.Enumerable.Contains<object>(new object[] { "interface", "protocol" }, kind))) ? ("interface") : ("class");
            var lines = new List<bool> { (pad + ("%s %s {" % (keyword, name))) };
            var declared = set();
            foreach (var f in (decl.fields || new List<dynamic>()))
            {
                if (_is_decl_member(f) && _member_is_method(f))
                {
                    continue;  // a method member stored among the fields
                }
                var fname = _name(_member_name(f));
                if (!fname || (declared.Contains(fname)))
                {
                    continue;
                }
                declared.Add(fname);
                var vt = _mget(f, "vtype", null);
                var text = ("%s: %s" % (fname, (vt) ? (this.type_text(vt)) : ("any")));
                var @default = _render_default(this, _mget(f, "default", null));
                if ((keyword == "class") && @default)
                {
                    text = (text + (" = " + @default));
                }
                lines.Add(((inner + text) + ";"));
            }
            foreach (var member in _iter_decl_members(decl))
            {
                if (_member_is_method(member))
                {
                    continue;
                }
                fname = _name(_member_name(member));
                if (!fname || (declared.Contains(fname)))
                {
                    continue;
                }
                declared.Add(fname);
                vt = _mget(member, "vtype", null);
                lines.Add((inner + ("%s: %s;" % (fname, (vt) ? (this.type_text(vt)) : ("any")))));
            }
            if (keyword == "class")
            {
                foreach (var field in this._constructor_fields((decl.methods || new List<dynamic>())))
                {
                    if (!(declared.Contains(field.Split(":", 1)[0])))
                    {
                        lines.Add((inner + field));
                    }
                }
            }
            var declared_methods = set();
            foreach (var method in (decl.methods || new List<dynamic>()))
            {
                if (_is_decl_member(method))
                {
                    continue;  // handled with the other dynamic nodes below  // cross-module type(s): Member
                }
                name = _member_name(method);
                declared_methods.Add(name);
                if ((kind == "protocol") && _mget(method, "is_constructor", false))
                {
                    continue;  // constructors have no place in a TS interface
                }
                lines.AddRange(this.function_lines(method, (indent + 4), method: (keyword == "class"), signature_only: (keyword == "interface")));
            }
            if (keyword == "interface")
            {
                // On a concrete class, ``members`` only repeats the real methods;
                // an interface, however, may carry signatures as Members alone.
                foreach (var member in _iter_decl_members(decl))
                {
                    if (!_member_is_method(member))
                    {
                        continue;
                    }
                    name = _member_name(member);
                    if (declared_methods.Contains(name))
                    {
                        continue;
                    }
                    declared_methods.Add(name);
                    if (_mget(member, "is_constructor", false))
                    {
                        continue;
                    }
                    lines.AddRange(this.function_lines(member, (indent + 4), method: false, signature_only: true));
                }
            }
            lines.Add((pad + "}"));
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
        /// Render a ``Param.default`` as a TypeScript expression.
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

        /// Extract the raw module path from an IR import, regardless of spelling.
        public static string _import_path(dynamic imp)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var path = ((getattr(imp, "path", "") || "")).ToString().Trim();
            if (path.Length == 0)
            {
                return "";
            }
            path = re.sub("^(pub\\s+)?(use|using|import|require|#include)\\s+", "", path, /* flags */ re.IGNORECASE);
            path = re.sub("^require\\s*\\(\\s*", "", path);
            path = path.Trim().Trim(";").Trim();
            if (((path.Length >= 2) && (path[0] == path[-1])) && ("\"'".Contains(path[0])))
            {
                path = path[/* 1:-1 */ null];
            }
            path = path.Trim("<>").Trim();
            var match = re.match("^from\\s+(\\S+)\\s+import\\s+(.+)$", path, re.IGNORECASE);
            if (match)
            {
                path = match.group(1);
            }
            return path;
        #endif
            throw new System.NotImplementedException("bulk build: _import_path");
        }

        /// True for Python stdlib imports, which have no TypeScript equivalent.
        public static bool _is_python_stdlib_import(dynamic imp)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var path = _import_path(imp);
            if (path.Length == 0)
            {
                return false;
            }
            var root = re.Split("[./:]", path, /* maxsplit */ 1)[0].Trim().ToLower();
            return (/* membership helper: _PYTHON_STDLIB_MODULES */ false);
        #endif
            throw new System.NotImplementedException("bulk build: _is_python_stdlib_import");
        }

        /// Normalize an IR import into a TypeScript import statement.
        public static string _import_line(dynamic imp)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (_is_python_stdlib_import(imp))
            {
                return "";
            }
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
            path = path.Replace("::", "/");
            var match = re.match("^from\\s+(\\S+)\\s+import\\s+(.+)$", path, re.IGNORECASE);
            if (match)
            {
                (module_path, names) = (match.group(1), match.group(2).Trim());
                if (names == "*")
                {
                    return ("import * as %s from %s;" % (_name((imp.alias || "namespace")), _string(module_path)));
                }
                return ("import { %s } from %s;" % (names, _string(module_path)));
            }
            if (imp.alias)
            {
                return ("import * as %s from %s;" % (_name(imp.alias), _string(path)));
            }
            return ("import %s;" % _string(path));
        #endif
            throw new System.NotImplementedException("bulk build: _import_line");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // The Python frontend flattens ``from X import Y`` into the dotted path
            // ``X.Y``.  Neither that nor a plain ``import typing`` denotes a resolvable
            // TypeScript module, so imports rooted in a Python stdlib module are dropped.
            // Other paths are left alone: genuine JS/TS module imports (e.g.
            // ``import foo from "foo"``) must still be emitted.
            var _PYTHON_STDLIB_MODULES = frozenset(new HashSet<string> { "abc", "argparse", "array", "ast", "asyncio", "base64", "bisect", "builtins", "calendar", "collections", "concurrent", "configparser", "contextlib", "copy", "csv", "dataclasses", "datetime", "decimal", "difflib", "enum", "fnmatch", "fractions", "functools", "glob", "hashlib", "heapq", "hmac", "html", "http", "importlib", "inspect", "io", "itertools", "json", "logging", "math", "multiprocessing", "operator", "os", "pathlib", "pickle", "platform", "pprint", "queue", "random", "re", "shlex", "shutil", "signal", "socket", "sqlite3", "statistics", "string", "subprocess", "sys", "tempfile", "threading", "time", "timeit", "traceback", "types", "typing", "unittest", "urllib", "uuid", "warnings", "weakref", "xml", "zipfile" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

