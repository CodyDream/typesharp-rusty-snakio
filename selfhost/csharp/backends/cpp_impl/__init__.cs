/// Shared helpers for the C++ backend's node-family emitters.
/// 
/// This package splits the C++ backend by node family:
/// 
/// * :mod:`expr`  - expression nodes and their handler registry
/// * :mod:`stmt`  - statement nodes and their handler registry
/// * :mod:`decl`  - function / type-declaration emitters
/// * :mod:`emit`  - module-level orchestration (the public ``emit`` entry point)
/// 
/// Everything in this ``__init__`` is deliberately dependency-free with respect to
/// the sibling modules, so the import graph stays acyclic:
/// 
/// expr  <-  stmt  <-  decl  <-  emit  <-  backends.cpp_backend
/// 
/// Keeping the small, family-independent utilities here avoids duplicating them and
/// avoids creating any shared file outside the backend's own directory.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
namespace __init___d515db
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
    /// Small, immutable context threaded through expression emission.
    /// 
    /// ``receiver`` is the implicit ``self``/``cls`` name of the enclosing method
    /// (empty at module level).  The remaining fields let the structured
    /// expression handlers make readable, type-aware choices without leaking any
    /// Python syntax into the generated C++.
    public class EmitContext
    {
        public string receiver = default;  // original initializer: ""
        public object function = default;  // original initializer: null
        public string class_name = default;  // original initializer: ""
        public int level = default;  // original initializer: 0
        public Dictionary<string, string> types { get; set; } = default;  // original initializer: new Dictionary<string, string>()
        public Dictionary<string, string> member_types { get; set; } = default;  // original initializer: new Dictionary<string, string>()
        public Dictionary<string, List<object>> functions { get; set; } = default;  // original initializer: new Dictionary<string, List<object>>()
        public Dictionary<string, string> renames { get; set; } = default;  // original initializer: new Dictionary<string, string>()
        public HashSet<string> class_names { get; set; } = default;  // original initializer: new HashSet<string>()
        public HashSet<string> stringify_classes { get; set; } = default;  // original initializer: new HashSet<string>()
        public string expected_type = default;  // original initializer: ""
        public Dictionary<string, string> duck_params { get; set; } = default;  // original initializer: new Dictionary<string, string>()
        public HashSet<string> protocol_names { get; set; } = default;  // original initializer: new HashSet<string>()
        public Dictionary<string, string> method_returns { get; set; } = default;  // original initializer: new Dictionary<string, string>()
        public Dictionary<string, string> function_returns { get; set; } = default;  // original initializer: new Dictionary<string, string>()
        public Dictionary<string, Dictionary<string, string>> class_members { get; set; } = default;  // original initializer: new Dictionary<string, Dictionary<string, string>>()
    }

    public static partial class Program
    {
        // original module constant INDENT = "    "
        public static readonly dynamic INDENT = null;
        // original module constant _OP_MAP = new Dictionary<string, string> { {"and", "&&"}, {"or", "||"}, {"not", "!"}, {"is", "=="}, {"is not", "!="}, {"eq", "=="}, {"neq", "!="}, {"mod", "%"}, {"xor", "^"} }
        public static readonly dynamic _OP_MAP = null;
        // original module constant _NEW_ALIASES = new Dictionary<string, string> { {"void", "void"}, {"bool", "bool"}, {"int", "int"}, {"float", "double"}, {"str", "std::string"}, {"list", "std::vector"}, {"dict", "std::map"}, {"any", "auto"} }
        public static readonly dynamic _NEW_ALIASES = null;

        /// Return a copy of *ctx* with the given fields replaced.
        /// 
        /// Passing ``None`` yields a fresh default context, which keeps every public
        /// helper usable on its own (and keeps the old single-argument call sites
        /// working unchanged).
        public static EmitContext with_ctx(EmitContext ctx, object changes)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @base = (isinstance(ctx, EmitContext)) ? (ctx) : (new EmitContext());
            return dataclasses.Replace(@base /* **kwargs changes */);
        #endif
            throw new System.NotImplementedException("bulk build: with_ctx");
        }

        public static string _op(string op)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return Program._OP_MAP[(op || "").Trim()];
        #endif
            throw new System.NotImplementedException("bulk build: _op");
        }

        /// Escape a Python string into a C++ string-literal body.
        public static string _escape_string(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (text).ToString().Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\r", "\\r").Replace("\t", "\\t");
        #endif
            throw new System.NotImplementedException("bulk build: _escape_string");
        }

        /// Render a string as a C++ double-quoted literal.
        public static string _quote(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ("\"%s\"" % _escape_string(text));
        #endif
            throw new System.NotImplementedException("bulk build: _quote");
        }

        /// Render a single comment with the right C++ marker.
        public static string _format_comment(dynamic comment)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (comment.text || "");
            var style = (comment.style || "line").ToLower();
            // match style:
            //     case 'block':
            //         if '\n' in text:
            //             body = '\n'.join((' * ' + line for line in text.split('\n')))
            //             return '/*\n' + body + '\n */'
            //         return '/* ' + text + ' */'
            //     case 'doc':
            //         return '\n'.join(('/// ' + line for line in text.split('\n')))
            //     case _:
            //         return '\n'.join(('// ' + line for line in text.split('\n')))
        #endif
            throw new System.NotImplementedException("bulk build: _format_comment");
        }

        /// Render a comment that sits at the end of a line of code.
        public static string _inline_comment(dynamic comment)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var style = (comment.style || "line").ToLower();
            var text = (comment.text || "");
            // match style:
            //     case 'block':
            //         return ' /* ' + text + ' */'
            //     case 'doc':
            //         return ' ///< ' + text
            //     case _:
            //         return ' // ' + text
        #endif
            throw new System.NotImplementedException("bulk build: _inline_comment");
        }

        public static List<dynamic> _comment_group(List<dynamic> comments, string placement)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (comments || new List<dynamic>()).Where(c => (c.placement || "before") == placement).Select(c => c).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _comment_group");
        }

        public static List<string> _standalone_comments(List<dynamic> comments, string placement, int level)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _comment_group(comments, placement).Select(c => ((Program.INDENT * level) + _format_comment(c))).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _standalone_comments");
        }

        // ---------------------------------------------------------------------------
        // Type mapping
        // ---------------------------------------------------------------------------
        /// Split a generic argument list on commas that are not nested.
        public static List<string> _split_top_level(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> parts = new List<string>();
            var depth = 0;
            var current = "";
            foreach (var ch in text)
            {
                if ((ch == "[") || (ch == "<"))
                {
                    depth = (depth + 1);
                } else {
                    if ((ch == "]") || (ch == ">"))
                    {
                        depth = (depth - 1);
                    }
                }
                if ((ch == ",") && (depth == 0))
                {
                    parts.Add(current.Trim());
                    current = "";
                } else {
                    current = (current + ch);
                }
            }
            if (current.Trim())
            {
                parts.Add(current.Trim());
            }
            return parts;
        #endif
            throw new System.NotImplementedException("bulk build: _split_top_level");
        }

        /// Map a canonical VType to its C++ spelling.
        public static string _map_type(dynamic vtype, string @default = "auto")  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (vtype == null)
            {
                return @default;
            }
            // Structural / unconstrained types are language-level features in C++20:
            // duck parameters become constrained template parameters and dynamic
            // values become std::any.  Neither is a nominal C++ type name.
            if (getattr(vtype, "kind", "nominal") == "dynamic")
            {
                return "std::any";
            }
            if (getattr(vtype, "kind", "nominal") == "duck")
            {
                return "auto";
            }
            var name = (vtype.name || "").Trim();
            // Python-style subscripts (``list[Task]``, ``dict[str, int]``) are left
            // verbatim by ``vibeir.parse_type``.  Normalise them here so they never
            // leak Python spelling into generated C++.
            if ((/* membership helper: name */ false) && name.EndsWith("]"))
            {
                (head, inner) = name.Split("[", 1);
                var inner = inner[/* :-1 */ null];
                var args = _split_top_level(inner);
                var mapped = args.Select(a => _map_type(vibeir.dynamic(a, a), @default)).ToList();  // cross-module type(s): VType
                var @base = head.Trim().ToLower().Replace("typing.", "");
                if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "sequence", "iterable", "array", "set", "frozenset", "tuple" }, @base))
                {
                    return ("std::vector<%s>" % (mapped) ? (mapped[0]) : ("std::string"));
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "dict", "mapping" }, @base))
                {
                    var key = (mapped) ? (mapped[0]) : ("std::string");
                    var val = ((mapped.Count > 1)) ? (mapped[1]) : ("std::string");
                    return ("std::map<%s, %s>" % (key, val));
                }
                if (@base == "optional")
                {
                    return (mapped) ? (mapped[0]) : (@default);
                }
                name = head.Trim();
            }
            var canonical = name.ToLower();
            if (canonical == "void")
            {
                return "void";
            }
            if (canonical == "bool")
            {
                return "bool";
            }
            if (canonical == "int")
            {
                return "int";
            }
            if (canonical == "float")
            {
                return "double";
            }
            if (canonical == "str")
            {
                return "std::string";
            }
            if (canonical == "list")
            {
                inner = (vtype.args) ? (vtype.args[0]) : (vibeir.dynamic("any"));  // cross-module type(s): VType
                return ("std::vector<%s>" % _map_type(inner, @default: "std::string"));
            }
            if (canonical == "dict")
            {
                key = ((vtype.args.Count > 0)) ? (vtype.args[0]) : (vibeir.dynamic("any"));  // cross-module type(s): VType
                val = ((vtype.args.Count > 1)) ? (vtype.args[1]) : (vibeir.dynamic("any"));  // cross-module type(s): VType
                return ("std::map<%s, %s>" % (_map_type(key, @default: "std::string"), _map_type(val, @default: "std::string")));
            }
            if (canonical == "any")
            {
                return "auto";
            }
            // Custom / unrecognised type: preserve the name exactly as given.
            return (name || @default);
        #endif
            throw new System.NotImplementedException("bulk build: _map_type");
        }

        /// Walk a VibeIR tree and collect every VType it contains.
        public static void _collect_vtypes(dynamic obj, List<dynamic> found)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            _collect_objs(obj, vibeir.dynamic, found);  // cross-module type(s): VType
        #endif
            throw new System.NotImplementedException("bulk build: _collect_vtypes");
        }

        /// Walk a VibeIR tree and collect every instance of *cls*.
        /// 
        /// Used for include detection; works for dataclasses, dicts, lists and tuples
        /// so that structured ``Expr.data`` payloads are inspected as well.
        public static void _collect_objs(object obj, System.Type cls, List<object> found)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(obj, this))
            {
                found.Add(obj);
            }
            if (dataclasses.is_dataclass(obj) && !isinstance(obj, type))
            {
                foreach (var f in dataclasses.fields(obj))
                {
                    _collect_objs(getattr(obj, f.name, null), this, found);
                }
            } else {
                if (isinstance(obj, dict))
                {
                    foreach (var value in obj.Values)
                    {
                        _collect_objs(value, this, found);
                    }
                } else {
                    if (isinstance(obj, (list, tuple)))
                    {
                        foreach (var item in obj)
                        {
                            _collect_objs(item, this, found);
                        }
                    }
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _collect_objs");
        }

        public static string _include_line(string path)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            path = (path || "").Trim();
            if (path.StartsWith("<") || path.StartsWith("\""))
            {
                return ("#include " + path);
            }
            return ("#include <%s>" % path);
        #endif
            throw new System.NotImplementedException("bulk build: _include_line");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try  // normal import when the workspace root is on sys.path
            {
            }
            catch (Exception e) when (e is ImportError)
            {
                // type: ignore[no-redef]
                // pragma: no cover - package-style import fallback
            }
            // Python/Rust/C# spelling -> C++ spelling for logical operators.
            // Aliases used by ``new`` (which carries a bare type name, not a VType).
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

