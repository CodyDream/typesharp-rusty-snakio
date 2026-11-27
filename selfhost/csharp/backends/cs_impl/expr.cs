/// Expression handling and shared helpers for the C# backend.
/// 
/// The implementation is split by node family:
/// 
/// expr.py  - expressions, names, types, comments and generic IR walking
/// (the helpers here are shared by the other modules)
/// stmt.py  - statements
/// decl.py  - functions and type declarations
/// emit.py  - module assembly and the public ``emit`` entry point
/// 
/// Handlers are registered in :data:`EXPR_HANDLERS` by IR kind.  An unknown kind
/// is routed through :func:`_fallback`, which emits raw source when available and
/// a C# comment otherwise, so adding a new IR kind can never crash the backend.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
namespace expr_48e7d8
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


    // ---------------------------------------------------------------------------
    // Shared backend context
    // ---------------------------------------------------------------------------
    /// Mutable state shared by the expression/statement/declaration emitters.
    /// 
    /// ``emit()`` creates one instance per module.  Handlers tolerate ``ctx=None``
    /// so they remain usable directly (which is how older callers use them).
    public class Context
    {
        public dynamic module;  // cross-module type(s): Module
        public Dictionary<dynamic, dynamic> functions;
        public Dictionary<dynamic, dynamic> methods;
        public Dictionary<dynamic, dynamic> types;
        public Dictionary<dynamic, dynamic> vars;
        public Dictionary<dynamic, dynamic> fields;
        public dynamic current_fn;
        public dynamic current_type;
        public dynamic expected_vtype;
        public dynamic print_types;
        public dynamic protocols;

        public Context(dynamic module = null)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.module = module;
            this.functions = new Dictionary<dynamic, dynamic>();
            this.methods = new Dictionary<dynamic, dynamic>();
            this.types = new Dictionary<dynamic, dynamic>();
            this.vars = new Dictionary<dynamic, dynamic>();
            this.fields = new Dictionary<dynamic, dynamic>();
            this.current_fn = null;
            this.current_type = null;
            this.expected_vtype = null;
            this.print_types = null;
            foreach (var fn in ((module) ? (module.functions) : (new List<dynamic>()) || new List<dynamic>()))
            {
                this.functions[fn.name] = fn;
            }
            foreach (var td in ((module) ? (module.types) : (new List<dynamic>()) || new List<dynamic>()))
            {
                this.types[td.name] = td;
                foreach (var method in (td.methods || new List<dynamic>()))
                {
                    this.methods.setdefault(method.name, method);
                }
            }
            // Protocols declared by the module, used to map structural types onto
            // native C# interfaces.  ``_register_protocols`` also publishes them as
            // a module-level default for helpers called without a context.
            this.protocols = _register_protocols(module);
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }
    }

    // ---------------------------------------------------------------------------
    // Structural (duck) typing support
    // ---------------------------------------------------------------------------
    /// A protocol declaration mapped onto a native C# interface.
    public class _ProtocolInfo
    {
        public dynamic td;  // cross-module type(s): TypeDecl
        public string cs_name;
        public HashSet<string> member_names;
        public HashSet<string> method_names;
        public HashSet<string> property_names;
        public Dictionary<string, dynamic> property_types;  // cross-module type(s): VType

        public _ProtocolInfo(dynamic td, string cs_name, HashSet<string> member_names, HashSet<string> method_names, HashSet<string> property_names, Dictionary<string, dynamic> property_types)  // cross-module type(s): TypeDecl, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.td = td;
            this.cs_name = cs_name;
            this.member_names = member_names;
            this.method_names = method_names;
            this.property_names = property_names;
            this.property_types = property_types;
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }
    }

    // ---------------------------------------------------------------------------
    // Python-compatible printing of collections
    // ---------------------------------------------------------------------------
    /// Facts about which ``print`` arguments hold a collection.
    /// 
    /// The frontends leave prints untyped, so this collects assignment and return
    /// facts once per module and reuses :func:`_infer_vtype` for the node shapes
    /// that matter.  Only collection arguments get reformatted; every other print
    /// argument keeps its existing rendering.
    public class _PrintTypes
    {
        public Dictionary<dynamic, dynamic> annotations;
        public Dictionary<dynamic, dynamic> assigns;
        public Dictionary<dynamic, dynamic> returns;
        public Dictionary<dynamic, dynamic> return_types;
        public Dictionary<dynamic, dynamic> _cache;

        public _PrintTypes(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.annotations = new Dictionary<dynamic, dynamic>();
            this.assigns = new Dictionary<dynamic, dynamic>();
            this.returns = new Dictionary<dynamic, dynamic>();
            this.return_types = new Dictionary<dynamic, dynamic>();
            this._cache = new Dictionary<dynamic, dynamic>();
            this._collect(module);
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public void _collect(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (module == null)
            {
                return;
            }
            // def walk(stmts: Any, fn_name: Optional[str]=None) -> None:
            //     for stmt in stmts or []:
            //         if not isinstance(stmt, vibeir.Stmt):
            //             continue
            //         kind = stmt.kind
            //         if kind == 'var' and stmt.name:
            //             if stmt.vtype is not None:
            //                 self.annotations[str(stmt.name)] = stmt.vtype
            //             if stmt.expr is not None:
            //                 self.assigns[str(stmt.name)] = stmt.expr
            //         elif kind == 'assign' and stmt.target is not None and (stmt.target.kind == 'ident') and (stmt.expr is not None):
            //             self.assigns[str(stmt.target.value)] = stmt.expr
            //         elif kind == 'return' and fn_name and (stmt.expr is not None):
            //             self.returns.setdefault(fn_name, []).append(stmt.expr)
            //         walk(getattr(stmt, 'body', None), fn_name)
            //         walk(getattr(stmt, 'orelse', None), fn_name)
            foreach (var fn in (module.functions || new List<dynamic>()))
            {
                var name = ((fn.name || "")).ToString();
                if (fn.return_type != null)
                {
                    this.return_types[name] = fn.return_type;
                }
                foreach (var param in (fn.@params || new List<dynamic>()))
                {
                    if (param.vtype != null)
                    {
                        this.annotations[(param.name).ToString()] = param.vtype;
                    }
                }
                walk(fn.body, name);
            }
            foreach (var td in (module.types || new List<dynamic>()))
            {
                foreach (var method in (td.methods || new List<dynamic>()))
                {
                    foreach (var param in (method.@params || new List<dynamic>()))
                    {
                        if (param.vtype != null)
                        {
                            this.annotations[(param.name).ToString()] = param.vtype;
                        }
                    }
                    walk(method.body, ((method.name || "")).ToString());
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _collect");
        }

        public bool is_list(dynamic node, HashSet<int> stack = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(node, vibeir.dynamic))  // cross-module type(s): Expr
            {
                return false;
            }
            var key = id(node);
            if (this._cache.ContainsKey(key))
            {
                return this._cache[key];
            }
            var active = ((stack == null)) ? (set()) : (stack);
            if (/* membership helper: active */ false)
            {
                return false;
            }
            active.Add(key);
            try
            {
                var result = this._is_list(node, active);
                this._cache[key] = result;
                return result;
            }
            finally
            {
                active.Remove(key);
            }
        #endif
            throw new System.NotImplementedException("bulk build: is_list");
        }

        public bool _is_list(dynamic node, HashSet<int> stack)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var kind = node.kind;
            if (kind == "literal")
            {
                return isinstance(node.value, (list, tuple));
            }
            if (kind == "new")
            {
                var inferred = _infer_vtype(null, node);
                return ((inferred != null) && (System.Linq.Enumerable.Contains<object>(new object[] { "list", "set", "tuple" }, _canon(inferred))));
            }
            if (kind == "comprehension")
            {
                return !Convert.ToBoolean((node.data || new Dictionary<dynamic, dynamic>())["generator"]);
            }
            if (kind == "ident")
            {
                var name = ((node.value || "")).ToString();
                var vtype = this.annotations[name];
                if ((vtype != null) && (_canon(vtype) == "list"))
                {
                    return true;
                }
                var assigned = this.assigns[name];
                return ((assigned != null) && this.is_list(assigned, stack));
            }
            if (kind == "call")
            {
                var target = node.target;
                if ((target != null) && (System.Linq.Enumerable.Contains<object>(new object[] { "ident", "field" }, target.kind)))
                {
                    name = ((target.value || "")).ToString();
                    vtype = this.return_types[name];
                    if ((vtype != null) && (_canon(vtype) == "list"))
                    {
                        return true;
                    }
                    var returns = (this.returns[name] || new List<dynamic>());
                    if (returns)
                    {
                        return returns.Select(expr_node => this.is_list(expr_node, stack)).All(null);
                    }
                }
                return false;
            }
            if (kind == "builtin")
            {
                name = ((node.value || "")).ToString().ToLower();
                if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "sorted", "reversed" }, name))
                {
                    return true;
                }
                inferred = _infer_vtype(null, node);
                return ((inferred != null) && (_canon(inferred) == "list"));
            }
            if ((kind == "conditional") && isinstance(node.data, dict))
            {
                var left = this.is_list(node.data["then"], stack);
                var right = this.is_list(node.data["else"], stack);
                return (left && right);
            }
            if (kind == "cast")
            {
                inferred = _infer_vtype(null, node);
                return ((inferred != null) && (_canon(inferred) == "list"));
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _is_list");
        }
    }

    public static partial class Program
    {
        // original module constant _INDENT = "    "
        public static readonly dynamic _INDENT = null;
        // original module constant _CS_KEYWORDS = new HashSet<string> { "abstract", "as", "base", "bool", "break", "byte", "case", "catch", "char", "checked", "class", "const", "continue", "decimal", "default", "delegate", "do", "double", "else", "enum", "event", "explicit", "extern", "false", "finally", "fixed", "float", "for", "foreach", "goto", "if", "implicit", "in", "int", "interface", "internal", "is", "lock", "long", "namespace", "new", "null", "object", "operator", "out", "override", "params", "private", "protected", "public", "readonly", "ref", "return", "sbyte", "sealed", "short", "sizeof", "stackalloc", "static", "string", "struct", "switch", "this", "throw", "true", "try", "typeof", "uint", "ulong", "unchecked", "unsafe", "ushort", "using", "virtual", "void", "volatile", "while" }
        public static readonly dynamic _CS_KEYWORDS = null;
        // original module constant _CS_BUILTINS = new Dictionary<string, string> { {"void", "void"}, {"unit", "void"}, {"()", "void"}, {"none", "void"}, {"bool", "bool"}, {"boolean", "bool"}, {"int", "int"}, {"float", "double"}, {"str", "string"}, {"any", "object"}, {"set", "HashSet"}, {"tuple", "ValueTuple"} }
        public static readonly dynamic _CS_BUILTINS = null;
        // original module constant _PY_PRINT_HELPER = "internal static class VibePrint\n{\n    public static string Format(object value)\n    {\n        if (value == null) return \"None\";\n        if (value is string text) return \"'\" + text + \"'\";\n        if (value is bool flag) return flag ? \"true\" : \"false\";\n        if (value is System.Collections.IEnumerable items)\n        {\n            var parts = new System.Collections.Generic.List<string>();\n            foreach (var item in items) parts.Add(Format(item));\n            return \"[\" + string.Join(\", \", parts) + \"]\";\n        }\n        return value.ToString() ?? \"\";\n    }\n}"
        public static readonly dynamic _PY_PRINT_HELPER = null;
        // original module constant _BINARY_OPS = new Dictionary<string, string> { {"and", "&&"}, {"or", "||"}, {"===", "=="}, {"!==", "!="}, {"is", "=="}, {"is not", "!="}, {"//", "/"}, {"mod", "%"} }
        public static readonly dynamic _BINARY_OPS = null;
        // original module constant _UNARY_OPS = new Dictionary<string, string> { {"not", "!"}, {"!", "!"} }
        public static readonly dynamic _UNARY_OPS = null;

        public static string _indent(int level)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (Program._INDENT * Math.Max(0, level));
        #endif
            throw new System.NotImplementedException("bulk build: _indent");
        }

        public static Context _context(object ctx)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (isinstance(ctx, Context)) ? (ctx) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _context");
        }

        // ---------------------------------------------------------------------------
        // Comments (shared by every family)
        // ---------------------------------------------------------------------------
        /// Render one Comment as one or more marker-bearing lines (no indentation).
        public static List<string> _comment_lines(dynamic comment)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (comment.text || "").Trim();
            var style = (comment.style || "line").ToLower();
            if (style == "block")
            {
                if (/* membership helper: text */ false)
                {
                    var @out = new List<string> { "/*" };
                    foreach (var part in text.Split("\n"))
                    {
                        @out.Add((" * " + part.Trim()));
                    }
                    @out.Add(" */");
                    return @out;
                }
                return new List<string> { (("/* " + text) + " */") };
            }
            var marker = ((style == "doc")) ? ("/// ") : ("// ");
            if (/* membership helper: text */ false)
            {
                return text.Split("\n").Select(part => (marker + part.Trim())).ToList();
            }
            return new List<string> { (marker + text) };
        #endif
            throw new System.NotImplementedException("bulk build: _comment_lines");
        }

        public static List<string> _before(List<dynamic> comments, int level)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> @out = new List<string>();
            foreach (var c in (comments || new List<dynamic>()))
            {
                if (c.placement == "before")
                {
                    @out.AddRange(_comment_lines(c).Select(line => (_indent(level) + line)));
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _before");
        }

        public static List<string> _after(List<dynamic> comments, int level)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> @out = new List<string>();
            foreach (var c in (comments || new List<dynamic>()))
            {
                if (c.placement == "after")
                {
                    @out.AddRange(_comment_lines(c).Select(line => (_indent(level) + line)));
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _after");
        }

        public static string _inline_suffix(List<dynamic> comments)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> chunks = new List<string>();
            foreach (var c in (comments || new List<dynamic>()))
            {
                if (c.placement != "inline")
                {
                    continue;
                }
                var text = string.Join(" ", (c.text || "").splitlines().Select(p => p.Trim()));
                var style = (c.style || "line").ToLower();
                if (style == "block")
                {
                    chunks.Add((("/* " + text) + " */"));
                } else {
                    if (style == "doc")
                    {
                        chunks.Add(("/// " + text));
                    } else {
                        chunks.Add(("// " + text));
                    }
                }
            }
            return (chunks) ? (("  " + string.Join(" ", chunks))) : ("");
        #endif
            throw new System.NotImplementedException("bulk build: _inline_suffix");
        }

        public static string _cs_name(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var n = ((name || "")).ToString();
            if (n.Length == 0)
            {
                return "_";
            }
            if (re.fullmatch("[A-Za-z_][A-Za-z0-9_]*", n))
            {
                // '@' is C#'s escape hatch for keyword-as-identifier.
                return ((Program._CS_KEYWORDS.Contains(n))) ? (("@" + n)) : (n);
            }
            var cleaned = re.sub("[^0-9A-Za-z_]", "_", n);
            cleaned = re.sub("_+", "_", cleaned).Trim("_");
            if (!cleaned)
            {
                return "_";
            }
            if (cleaned[0].isdigit())
            {
                cleaned = ("_" + cleaned);
            }
            return ((Program._CS_KEYWORDS.Contains(cleaned))) ? (("@" + cleaned)) : (cleaned);
        #endif
            throw new System.NotImplementedException("bulk build: _cs_name");
        }

        /// Split ``A, B<C>`` at top-level commas (no external parser).
        public static List<string> _split_generics(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> @out = new List<string>();
            var depth = 0;
            var part = "";
            foreach (var ch in text)
            {
                if ("[<(".Contains(ch))
                {
                    depth = (depth + 1);
                } else {
                    if (("]>)".Contains(ch)))
                    {
                        depth = (depth - 1);
                    }
                }
                if ((ch == ",") && (depth == 0))
                {
                    @out.Add(part.Trim());
                    part = "";
                } else {
                    part = (part + ch);
                }
            }
            if (part.Trim())
            {
                @out.Add(part.Trim());
            }
            return @out.Where(p => p).Select(p => p).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _split_generics");
        }

        public static List<dynamic> _generic_args(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (vtype == null)
            {
                return new List<dynamic>();
            }
            if (vtype.args)
            {
                return list(vtype.args);
            }
            var raw = ((vtype.name || vtype.original) || "").Trim();
            var match = _GENERIC_RE.match(raw);
            if (!match)
            {
                return new List<dynamic>();
            }
            var parsed = _split_generics(match.group(2)).Select(p => vibeir.parse_type(p)).ToList();
            return parsed.Where(p => p != null).Select(p => p).ToList();  // type: ignore[misc]
        #endif
            throw new System.NotImplementedException("bulk build: _generic_args");
        }

        public static string _canon(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (vtype == null)
            {
                return "any";
            }
            var raw = ((vtype.name || vtype.original) || "any").Trim();
            var @base = raw.ToLower().Replace("std::", "").Replace("system.", "");
            var canonical = vibeir._TYPE_MAP[@base];
            // parse_type() only understands angle brackets; PEP 585 spellings such as
            // ``list[Task]`` arrive with their argument embedded in the name.
            var match = _GENERIC_RE.match(canonical);
            if (match)
            {
                var head = match.group(1);
                return vibeir._TYPE_MAP[head.ToLower()];
            }
            return canonical;
        #endif
            throw new System.NotImplementedException("bulk build: _canon");
        }

        /// C# interface spelling of a protocol name (``Quacker`` -> ``IQuacker``).
        public static string _interface_cs_name(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var raw = ((name || "")).ToString().Trim().Trim("'\"");
            if (raw.Length == 0)
            {
                return "IDuck";
            }
            // Respect an already-prefixed name such as ``IQuacker``; avoid producing
            // odd spellings like ``IItem`` for names starting with a lowercase letter.
            if (!(raw.StartsWith("I") && ((raw.Length == 1) || raw[1].isupper())))
            {
                raw = ("I" + raw);
            }
            return _cs_name(raw);
        #endif
            throw new System.NotImplementedException("bulk build: _interface_cs_name");
        }

        /// ``(name, vtype)`` pairs for attribute requirements of a protocol.
        /// 
        /// Protocol attributes normally arrive as ``Param`` fields; some frontends
        /// keep them among ``methods`` as ``Member(is_method=False)`` instead.
        public static List<ValueTuple<string, dynamic>> _protocol_attributes(dynamic td)  // cross-module type(s): TypeDecl, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<ValueTuple<string, dynamic>> attributes = (td.fields || new List<ValueTuple<string, dynamic>>()).Select(f => ((f.name).ToString(), f.vtype)).ToList();  // cross-module type(s): VType
            attributes.AddRange((td.methods || new List<dynamic>()).Where(m => getattr(m, "is_method", true) == false).Select(m => ((m.name).ToString(), getattr(m, "vtype", null))));
            return attributes;
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_attributes");
        }

        /// Real method declarations, excluding attribute ``Member`` entries.
        public static List<dynamic> _protocol_methods(dynamic td)  // cross-module type(s): Function, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (td.methods || new List<dynamic>()).Where(m => getattr(m, "is_method", true)).Select(m => m).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_methods");
        }

        public static List<_ProtocolInfo> _build_protocols(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<_ProtocolInfo> @out = new List<_ProtocolInfo>();
            foreach (var td in ((module) ? (module.types) : (new List<dynamic>()) || new List<dynamic>()))
            {
                if (((getattr(td, "kind", "class") || "class")).ToString().ToLower() != "protocol")
                {
                    continue;
                }
                var methods = _protocol_methods(td).Select(m => (m.name).ToString()).ToList();
                var attributes = _protocol_attributes(td);
                var properties = attributes.Select(name_vtype => name).ToList();
                var property_types = /* {name: vtype for name, vtype in attributes} */ null;
                @out.Add(new _ProtocolInfo(td: td, cs_name: _interface_cs_name(td.name), member_names: (methods | properties), method_names: methods, property_names: properties, property_types: property_types));
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _build_protocols");
        }

        public static List<_ProtocolInfo> _register_protocols(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // global _PROTOCOLS
            var _PROTOCOLS = _build_protocols(module);
            return _PROTOCOLS;
        #endif
            throw new System.NotImplementedException("bulk build: _register_protocols");
        }

        public static List<_ProtocolInfo> _protocol_registry(object ctx = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            return (((c != null) && c.GetType().GetMethod("protocols") != null)) ? (c.protocols) : (_PROTOCOLS);
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_registry");
        }

        /// Return ``(name, is_method)`` for a Member dataclass, dict or mapping.
        public static ValueTuple _member_pair(object member)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(member, vibeir.dynamic))  // cross-module type(s): Member
            {
                return (((member.name || "")).ToString(), Convert.ToBoolean(member.is_method));
            }
            if (isinstance(member, dict))
            {
                return (((member["name"] || "")).ToString(), Convert.ToBoolean(member["is_method"]));
            }
            return (((getattr(member, "name", "") || "")).ToString(), Convert.ToBoolean(getattr(member, "is_method", false)));
        #endif
            throw new System.NotImplementedException("bulk build: _member_pair");
        }

        public static List<ValueTuple> _member_pairs(object members)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var pairs = (members || new List<dynamic>()).Select(m => _member_pair(m)).ToList();
            return pairs.Where(name_is_method => name).Select(name_is_method => (name, is_method)).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _member_pairs");
        }

        public static string _duck_member_summary(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = _member_pairs(getattr(vtype, "members", null)).Select(name_is_method => (is_method) ? (("%s()" % name)) : (name)).ToList();
            return (parts) ? (string.Join(", ", parts)) : (((getattr(vtype, "name", "") || "any")).ToString());
        #endif
            throw new System.NotImplementedException("bulk build: _duck_member_summary");
        }

        /// Accept a VType, a serialized VType mapping, or a plain type name.
        public static dynamic _vtype_from_data(object payload)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(payload, vibeir.dynamic))  // cross-module type(s): VType
            {
                return payload;
            }
            if (payload == null)
            {
                return null;
            }
            if (isinstance(payload, dict))
            {
                List<dynamic> members = new List<dynamic>();  // cross-module type(s): Member
                foreach (var item in (payload["members"] || new List<dynamic>()))
                {
                    if (isinstance(item, vibeir.dynamic))  // cross-module type(s): Member
                    {
                        members.Add(item);
                    } else {
                        if (isinstance(item, dict))
                        {
                            members.Add(vibeir.dynamic(/* name */ ((item["name"] || "")).ToString(), /* is_method */ Convert.ToBoolean(item["is_method"]), /* return_type */ _vtype_from_data(item["return_type"]), /* vtype */ _vtype_from_data(item["vtype"])));  // cross-module type(s): Member
                        } else {
                            members.Add(vibeir.dynamic(/* name */ ((getattr(item, "name", "") || "")).ToString(), /* is_method */ Convert.ToBoolean(getattr(item, "is_method", false))));  // cross-module type(s): Member
                        }
                    }
                }
                return vibeir.dynamic(/* name */ ((payload["name"] || "any")).ToString(), /* original */ ((payload["original"] || "")).ToString(), /* args */ (payload["args"] || new List<dynamic>()).Select(x => _vtype_from_data(x)).Where(a => a != null).Select(a => a).ToList(), /* kind */ ((payload["kind"] || "nominal")).ToString(), /* members */ members);  // cross-module type(s): VType
            }
            return vibeir.parse_type((payload).ToString());
        #endif
            throw new System.NotImplementedException("bulk build: _vtype_from_data");
        }

        /// Find the native interface a structural type satisfies, if any.
        /// 
        /// Matching is by the protocol's name first, then by an exact match of the
        /// declared member names, so a constraint never demands members the structural
        /// type did not ask for.
        public static _ProtocolInfo _match_protocol(dynamic vtype, object ctx = null)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if ((vtype == null) || (((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower() != "duck"))
            {
                return null;
            }
            var protocols = _protocol_registry(ctx);
            if (protocols.Count == 0)
            {
                return null;
            }
            HashSet<string> spellings = set();
            foreach (var value in (getattr(vtype, "name", ""), getattr(vtype, "original", "")))
            {
                if (value)
                {
                    var text = (value).ToString().Trim().Trim("'\"").rsplit(".", 1)[-1];
                    if (text)
                    {
                        spellings.Add(text);
                    }
                }
            }
            foreach (var protocol in protocols)
            {
                var td_name = ((protocol.td.name || "")).ToString();
                var candidates = new HashSet<string> { td_name, protocol.cs_name };
                if (!(td_name.StartsWith("I") && ((td_name.Length == 1) || td_name[1].isupper())))
                {
                    candidates.Add(("I" + td_name));
                }
                if (spellings & candidates)
                {
                    return protocol;
                }
            }
            var required = _member_pairs(getattr(vtype, "members", null)).Select(name => name).ToList();
            if (required.Count == 0)
            {
                return null;
            }
            foreach (var protocol in protocols)
            {
                if (required == protocol.member_names)
                {
                    return protocol;
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _match_protocol");
        }

        /// Member names known to be properties (protocol fields / duck attributes).
        public static HashSet<string> _known_property_names(object ctx = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            HashSet<string> names = set();
            foreach (var protocol in _protocol_registry(ctx))
            {
                names = (names | protocol.property_names);
            }
            var c = _context(ctx);
            var module = ((c != null)) ? (c.module) : (null);
            List<dynamic> vtypes = new List<dynamic>();  // cross-module type(s): VType
            _collect(module, vibeir.dynamic, vtypes);  // cross-module type(s): VType
            foreach (var vtype in vtypes)
            {
                if (((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower() != "duck")
                {
                    continue;
                }
                foreach (var name_is_method in _member_pairs(getattr(vtype, "members", null)))
                {
                    if (!is_method)
                    {
                        names.Add(name);
                    }
                }
            }
            return names;
        #endif
            throw new System.NotImplementedException("bulk build: _known_property_names");
        }

        /// Reflection-based structural test (never Python ``hasattr`` spelling).
        public static string _member_check(object ctx, string target, string name, bool? is_method = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (is_method == null)
            {
                is_method = !(_known_property_names(ctx).Contains(name));
            }
            var api = (is_method) ? ("Method") : ("Property");
            return ("%s.GetType().Get%s(%s) != null" % (target, api, _cs_string(name)));
        #endif
            throw new System.NotImplementedException("bulk build: _member_check");
        }

        public static string _join_member_checks(object ctx, string target, List<ValueTuple> pairs)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var checks = pairs.Select(name_is_method => _member_check(ctx, target, name, is_method)).ToList();
            return (("(" + string.Join(" && ", checks)) + ")");
        #endif
            throw new System.NotImplementedException("bulk build: _join_member_checks");
        }

        public static bool _has_vtype_kind(dynamic module, string kind)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): VType
            _collect(module, vibeir.dynamic, found);  // cross-module type(s): VType
            return found.Select(v => (((getattr(v, "kind", "nominal") || "nominal")).ToString().ToLower() == kind)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_vtype_kind");
        }

        public static string _cs_type(dynamic vtype, string fallback = "object", object ctx = null)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (vtype == null)
            {
                return fallback;
            }
            var kind = ((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower();
            if (kind == "dynamic")
            {
                // C# has native dynamic dispatch; no helper library is required.
                return "dynamic";
            }
            if (kind == "duck")
            {
                var protocol = _match_protocol(vtype, ctx);
                // A matching protocol becomes its interface; otherwise fall back to
                // dynamic dispatch (the member names survive in a source comment).
                return ((protocol != null)) ? (protocol.cs_name) : ("dynamic");
            }
            var name = _canon(vtype);
            var args = _generic_args(vtype);
            if (name == "list")
            {
                // An element type that cannot be inferred becomes ``dynamic`` (never
                // ``object``): operators must keep working on collection elements.
                var element = (args) ? (args[0]) : (vibeir.dynamic_type());
                return ("List<%s>" % _cs_type(element, /* ctx */ ctx));
            }
            if (name == "dict")
            {
                var key = ((args.Count > 0)) ? (args[0]) : (null);
                var val = ((args.Count > 1)) ? (args[1]) : (null);
                return ("Dictionary<%s, %s>" % (_cs_type(key, "string", ctx: ctx), _cs_type(val, /* ctx */ ctx)));
            }
            if (name == "set")
            {
                return ("HashSet<%s>" % _cs_type((args) ? (args[0]) : (null), /* ctx */ ctx));
            }
            if (name == "tuple")
            {
                return (args) ? (("ValueTuple<%s>" % string.Join(", ", args.Select(a => _cs_type(a, /* ctx */ ctx))))) : ("ValueTuple");
            }
            if (Program._CS_BUILTINS.ContainsKey(name))
            {
                return Program._CS_BUILTINS[name];
            }
            if (args)
            {
                return ("%s<%s>" % (name, string.Join(", ", args.Select(a => _cs_type(a, /* ctx */ ctx)))));
            }
            return name;
        #endif
            throw new System.NotImplementedException("bulk build: _cs_type");
        }

        public static dynamic _vtype(string name, List<dynamic> args = null)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return vibeir.dynamic(/* name */ name, /* original */ name, /* args */ list((args || new List<dynamic>())));  // cross-module type(s): VType
        #endif
            throw new System.NotImplementedException("bulk build: _vtype");
        }

        /// True when *vtype* carries no usable static type information.
        public static bool _is_unknown_vtype(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (vtype == null)
            {
                return true;
            }
            if (((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower() == "dynamic")
            {
                return true;
            }
            return (System.Linq.Enumerable.Contains<object>(new object[] { "any", "void", "none" }, _canon(vtype)));
        #endif
            throw new System.NotImplementedException("bulk build: _is_unknown_vtype");
        }

        /// Merge several inferred element types into one usable C# type.
        /// 
        /// Concrete types win over unknown ones; numeric types widen to ``double``;
        /// genuinely conflicting values become ``dynamic`` so that operators such as
        /// ``+`` and ``%`` still compile instead of failing on ``object`` (CS0019).
        public static dynamic _merge_vtypes(List<dynamic> types)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            dynamic result = null;  // cross-module type(s): VType
            foreach (var vtype in types)
            {
                if ((vtype == null) || _is_unknown_vtype(vtype))
                {
                    continue;
                }
                if ((result == null) || _is_unknown_vtype(result))
                {
                    result = vtype;
                    continue;
                }
                (left, right) = (_canon(result), _canon(vtype));
                if (left == right)
                {
                    continue;
                }
                if (new HashSet<dynamic> { left, right } == new HashSet<string> { "int", "float" })
                {
                    result = _vtype("float");
                    continue;
                }
                return vibeir.dynamic_type();
            }
            return ((result != null)) ? (result) : (vibeir.dynamic_type());
        #endif
            throw new System.NotImplementedException("bulk build: _merge_vtypes");
        }

        /// Best-effort type inference used for collection operations.
        /// 
        /// The frontends leave almost every expression untyped, so this walks the few
        /// node shapes that determine a C# generic argument: literals, names, list /
        /// set / tuple / dict literals, arithmetic, comprehensions and calls.  A type
        /// that cannot be narrowed is represented as ``dynamic`` rather than ``object``
        /// so arithmetic on an element still compiles.
        public static dynamic _infer_vtype(object ctx, dynamic node, HashSet<int> _seen = null)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return null;
            }
            var c = _context(ctx);
            var seen = ((_seen == null)) ? (set()) : (_seen);
            var key = id(node);
            if (/* membership helper: seen */ false)
            {
                return null;
            }
            seen.Add(key);
            // def infer(child: Optional[vibeir.Expr]) -> Optional[vibeir.VType]:
            //     return _infer_vtype(c, child, seen)
            try
            {
                if (node.kind == "literal")
                {
                    var value = node.value;
                    if (isinstance(value, @bool))
                    {
                        return _vtype("bool");
                    }
                    if (isinstance(value, @int))
                    {
                        return _vtype("int");
                    }
                    if (isinstance(value, @float))
                    {
                        return _vtype("float");
                    }
                    if (isinstance(value, str))
                    {
                        return _vtype("str");
                    }
                    if (value == null)
                    {
                        return vibeir.dynamic_type();
                    }
                    return null;
                }
                if (node.kind == "ident")
                {
                    return (c) ? (c.vars[node.value]) : (null);
                }
                if (node.kind == "field")
                {
                    if (c && (/* membership helper: c.fields */ false))
                    {
                        return c.fields[node.value];
                    }
                    return infer(node.target);
                }
                if (node.kind == "new")
                {
                    if (node.vtype != null)
                    {
                        return node.vtype;
                    }
                    var container = ((node.value || "")).ToString().ToLower();
                    var args = (node.args || new List<dynamic>());
                    if (container == "dict")
                    {
                        List<dynamic> keys = new List<dynamic>();  // cross-module type(s): VType
                        List<dynamic> vals = new List<dynamic>();  // cross-module type(s): VType
                        foreach (var arg in args)
                        {
                            if ((arg.kind == "binary") && (arg.op == ":"))
                            {
                                keys.Add(infer(arg.left));
                                vals.Add(infer(arg.right));
                            } else {
                                keys.Add(vibeir.dynamic_type());
                                vals.Add(infer(arg));
                            }
                        }
                        return _vtype("dict", new List<dynamic> { _merge_vtypes(keys), _merge_vtypes(vals) });  // cross-module type(s): VType
                    }
                    if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "tuple", "set" }, container))
                    {
                        return _vtype(container, new List<dynamic> { _merge_vtypes(args.Select(a => infer(a)).ToList()) });  // cross-module type(s): VType
                    }
                    return vibeir.parse_type(container);
                }
                if (node.kind == "call")
                {
                    var target = node.target;
                    var name = ((target && (target.kind == "ident"))) ? (target.value) : (((target && (target.kind == "field"))) ? (target.value) : (""));
                    if (c)
                    {
                        var fn = (c.functions[name] || c.methods[name]);
                        if (fn != null)
                        {
                            return fn.return_type;
                        }
                    }
                    // A call to a type name is a constructor of that custom type.
                    if (name && name[/* :1 */ null].isupper())
                    {
                        return vibeir.parse_type(name);
                    }
                }
                if (node.kind == "builtin")
                {
                    name = ((node.value || "")).ToString().ToLower();
                    if (name == "len")
                    {
                        return _vtype("int");
                    }
                    if (System.Linq.Enumerable.Contains<object>(new object[] { "str", "repr", "ascii" }, name))
                    {
                        return _vtype("str");
                    }
                    if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "range" }, name))
                    {
                        return _vtype("list", new List<dynamic> { _vtype("int") });  // cross-module type(s): VType
                    }
                    if (name == "sum")
                    {
                        return _vtype("int");
                    }
                    if (name == "sorted")
                    {
                        var source = (node.args) ? (infer(node.args[0])) : (null);
                        var element = ((((source != null) && (_canon(source) == "list")) && source.args)) ? (source.args[0]) : (vibeir.dynamic_type());
                        return _vtype("list", new List<dynamic> { element });
                    }
                    if (node.target != null)
                    {
                        return infer(node.target);
                    }
                }
                if (node.kind == "binary")
                {
                    var op = ((node.op || "")).ToString();
                    if (System.Linq.Enumerable.Contains<object>(new object[] { "==", "!=", "===", "!==", "<", ">", "<=", ">=", "and", "or", "is", "is not", "in", "not in" }, op))
                    {
                        return _vtype("bool");
                    }
                    if (System.Linq.Enumerable.Contains<object>(new object[] { ":", "=" }, op))
                    {
                        return infer(node.right);
                    }
                    if (System.Linq.Enumerable.Contains<object>(new object[] { "+", "-", "*", "/", "//", "%", "**", "mod" }, op))
                    {
                        if (op == "**")
                        {
                            // Emitted as Math.Pow, which always returns double.
                            return _vtype("float");
                        }
                        (left, right) = (infer(node.left), infer(node.right));
                        if ((op == "+") && ((_canon(left) == "str") || (_canon(right) == "str")))
                        {
                            return _vtype("str");
                        }
                        var kinds = (left, right).Where(t => !_is_unknown_vtype(t)).Select(t => _canon(t)).ToList();
                        if (kinds <= new HashSet<string> { "int", "bool" })
                        {
                            return ((kinds.Contains("int"))) ? (_vtype("int")) : (_vtype("bool"));
                        }
                        if ((kinds <= new HashSet<string> { "int", "bool", "float" }) && (kinds.Contains("float")))
                        {
                            return _vtype("float");
                        }
                        return null;
                    }
                }
                if (node.kind == "comprehension")
                {
                    var data = (node.data || new Dictionary<dynamic, dynamic>());
                    source = infer(data["iter"]);
                    element = ((((source != null) && (_canon(source) == "list")) && source.args)) ? (source.args[0]) : (vibeir.dynamic_type());
                    var var = ((data["var"] || "")).ToString();
                    var saved = _MISSING;
                    if (c && var)
                    {
                        saved = c.vars[var];
                        c.vars[var] = element;
                    }
                    try
                    {
                        var elt = infer(data["elt"]);
                    }
                    finally
                    {
                        if ((saved != _MISSING) && c)
                        {
                            if (saved == null)
                            {
                                c.vars.RemoveAt(var, null);
                            } else {
                                c.vars[var] = saved;
                            }
                        } else {
                            if ((c && var) && (saved == _MISSING))
                            {
                                c.vars.RemoveAt(var, null);
                            }
                        }
                    }
                    return _vtype("list", new List<dynamic> { ((elt != null)) ? (elt) : (vibeir.dynamic_type()) });
                }
                if (node.kind == "fstring")
                {
                    return _vtype("str");
                }
                if (node.kind == "typecheck")
                {
                    return _vtype("bool");
                }
                if ((node.kind == "conditional") && isinstance(node.data, dict))
                {
                    return _merge_vtypes(new List<dynamic> { infer(node.data["then"]), infer(node.data["else"]) });
                }
                return null;
            }
            finally
            {
                seen.Remove(key);
            }
        #endif
            throw new System.NotImplementedException("bulk build: _infer_vtype");
        }

        public static _PrintTypes _print_types(object ctx)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if (c == null)
            {
                return new _PrintTypes(null);
            }
            if (c.print_types == null)
            {
                c.print_types = new _PrintTypes(c.module);
            }
            return c.print_types;
        #endif
            throw new System.NotImplementedException("bulk build: _print_types");
        }

        /// Whether *node* prints as a Python list and needs special formatting.
        public static bool _is_list_print_arg(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _print_types(ctx).is_list(node);
        #endif
            throw new System.NotImplementedException("bulk build: _is_list_print_arg");
        }

        public static bool _is_str_expr(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var inferred = _infer_vtype(ctx, node);
            return (_canon(inferred) == "str");
        #endif
            throw new System.NotImplementedException("bulk build: _is_str_expr");
        }

        public static bool _is_collection(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (System.Linq.Enumerable.Contains<object>(new object[] { "list", "dict", "set", "tuple" }, _canon(_infer_vtype(ctx, node))));
        #endif
            throw new System.NotImplementedException("bulk build: _is_collection");
        }

        public static bool _is_self(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (((node != null) && (node.kind == "ident")) && (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (node.value).ToString())));
        #endif
            throw new System.NotImplementedException("bulk build: _is_self");
        }

        public static string _field_target_name(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (((node != null) && (node.kind == "field")) && _is_self(node.target))
            {
                return (node.value).ToString();
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _field_target_name");
        }

        public static void _iter_stmts(List<dynamic> stmts)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var stmt in (stmts || new List<dynamic>()))
            {
                /* (yield stmt) */ null;
                /* (yield from _iter_stmts(getattr(stmt, 'body', None))) */ null;
                /* (yield from _iter_stmts(getattr(stmt, 'orelse', None))) */ null;
            }
        #endif
            throw new System.NotImplementedException("bulk build: _iter_stmts");
        }

        /// Fields declared explicitly plus those assigned in ``__init__``.
        /// 
        /// Python frontends emit no class-level fields for ``self.x = ...``; C# needs
        /// them, so infer their types from the constructor parameters and literals.
        public static List<dynamic> _synthesized_fields(dynamic td)  // cross-module type(s): Param, TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> fields = new List<dynamic>();  // cross-module type(s): Param
            foreach (var param in (td.fields || new List<dynamic>()))
            {
                var vtype = param.vtype;
                var @default = getattr(param, "default", null);
                if ((vtype == null) && (@default != null))
                {
                    vtype = _infer_vtype(null, @default);
                }
                fields.Add(vibeir.dynamic(/* name */ param.name, /* vtype */ vtype, /* default */ @default));  // cross-module type(s): Param
            }
            var known = fields.Select(p => p.name).ToList();
            var ctor = next((td.methods || new List<dynamic>()).Where(m => m.is_constructor).Select(m => m), null);
            // def infer(node: Optional[vibeir.Expr], pmap: Dict[str, Optional[vibeir.VType]]) -> Optional[vibeir.VType]:
            //     if node is None:
            //         return None
            //     if node.kind == 'ident':
            //         return pmap.get(node.value)
            //     inferred = _infer_vtype(None, node)
            //     if inferred is not None:
            //         return inferred
            //     if node.kind == 'call' and node.target is not None:
            //         return vibeir.parse_type(str(node.target.value or ''))
            //     return None
            if (ctor != null)
            {
                var receiver = (ctor.receiver || "self");
                var pmap = /* {p.name: p.vtype for p in ctor.params or [] if p.name not in (receiver, 'self', 'cls')} */ null;
                foreach (var stmt in _iter_stmts(ctor.body))
                {
                    if (((stmt.kind != "assign") || (stmt.target == null)) || (stmt.expr == null))
                    {
                        continue;
                    }
                    var name = _field_target_name(stmt.target);
                    if (name.Length == 0 || (known.Contains(name)))
                    {
                        continue;
                    }
                    vtype = infer(stmt.expr, pmap);
                    fields.Add(vibeir.dynamic(/* name */ name, /* vtype */ vtype));  // cross-module type(s): Param
                    known.Add(name);
                }
            }
            // Refine list element types from ``self.items.append(x)`` calls.
            foreach (var method in (td.methods || new List<dynamic>()))
            {
                if (getattr(method, "is_method", true) == false)
                {
                    continue;
                }
                receiver = (method.receiver || "self");
                pmap = /* {p.name: p.vtype for p in method.params or [] if p.name not in (receiver, 'self', 'cls')} */ null;
                Dictionary<string, dynamic> local_vars = dict(pmap);  // cross-module type(s): VType
                foreach (var stmt in _iter_stmts(method.body))
                {
                    if ((stmt.kind == "var") && (stmt.expr != null))
                    {
                        local_vars[stmt.name] = (stmt.vtype || infer(stmt.expr, pmap));
                    }
                    var expr_node = stmt.expr;
                    if (((expr_node == null) || (expr_node.kind != "builtin")) || !(System.Linq.Enumerable.Contains<object>(new object[] { "append", "add", "extend" }, expr_node.value)))
                    {
                        continue;
                    }
                    name = _field_target_name(expr_node.target);
                    var field = next(fields.Where(f => f.name == name).Select(f => f), null);
                    if ((field == null) || (_canon(field.vtype) != "list"))
                    {
                        continue;
                    }
                    var args = _generic_args(field.vtype);
                    if (args && (_canon(args[0]) != "any"))
                    {
                        continue;
                    }
                    var argument = (expr_node.args) ? (expr_node.args[0]) : (null);
                    var element = infer(argument, local_vars);
                    if (element != null)
                    {
                        field.vtype = _vtype("list", new List<dynamic> { element });
                    }
                }
            }
            return fields;
        #endif
            throw new System.NotImplementedException("bulk build: _synthesized_fields");
        }

        // ---------------------------------------------------------------------------
        // Generic IR walking (for auto-using detection)
        // ---------------------------------------------------------------------------
        public static void _collect(object obj, System.Type cls, List<object> @out)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(obj, list) || isinstance(obj, tuple))
            {
                foreach (var item in obj)
                {
                    _collect(item, this, @out);
                }
                return;
            }
            if (isinstance(obj, dict))
            {
                foreach (var key_value in obj)
                {
                    _collect(key, this, @out);
                    _collect(value, this, @out);
                }
                return;
            }
            if (isinstance(obj, this))
            {
                @out.Add(obj);
            }
            if (is_dataclass(obj) && !isinstance(obj, type))
            {
                foreach (var f in fields(obj))
                {
                    _collect(getattr(obj, f.name, null), this, @out);
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _collect");
        }

        public static bool _has_type(dynamic module, string canonical)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): VType
            _collect(module, vibeir.dynamic, found);  // cross-module type(s): VType
            return found.Select(t => (_canon(t) == canonical)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_type");
        }

        public static bool _has_op(dynamic module, string op)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): Expr
            _collect(module, vibeir.dynamic, found);  // cross-module type(s): Expr
            return found.Select(e => (e.op == op)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_op");
        }

        public static bool _has_kind(dynamic module, string kind)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): Expr
            _collect(module, vibeir.dynamic, found);  // cross-module type(s): Expr
            return found.Select(e => (e.kind == kind)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_kind");
        }

        public static bool _has_builtin(dynamic module, object names)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): Expr
            _collect(module, vibeir.dynamic, found);  // cross-module type(s): Expr
            var wanted = set(names);
            return found.Select(e => ((e.kind == "builtin") && (wanted.Contains((e.value).ToString())))).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_builtin");
        }

        public static bool _is_print(dynamic expr)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = expr.target;
            return ((((expr.kind == "call") && (target != null)) && (target.kind == "ident")) && (new HashSet<string> { "print", "println", "printf", "console.log", "Console.WriteLine" }.Contains((target.value).ToString())));
        #endif
            throw new System.NotImplementedException("bulk build: _is_print");
        }

        public static bool _has_print(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): Expr
            _collect(module, vibeir.dynamic, found);  // cross-module type(s): Expr
            return found.Select(e => _is_print(e)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_print");
        }

        /// True when some ``print`` argument holds a collection.
        public static bool _has_list_print(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> found = new List<dynamic>();  // cross-module type(s): Expr
            _collect(module, vibeir.dynamic, found);  // cross-module type(s): Expr
            var types = new _PrintTypes(module);
            foreach (var node in found)
            {
                var is_print = (_is_print(node) || ((node.kind == "builtin") && (((node.value || "")).ToString().ToLower() == "print")));
                if (is_print && (node.args || new List<dynamic>()).Select(arg => types.is_list(arg)).Any(null))
                {
                    return true;
                }
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _has_list_print");
        }

        public static bool _has_raw_text(dynamic module, string needle)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> found = new List<string>();
            _collect(module, str, found);
            return found.Select(text => (/* membership helper: text */ false)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_raw_text");
        }

        // ---------------------------------------------------------------------------
        // Literals / operators
        // ---------------------------------------------------------------------------
        public static string _cs_string(string value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (("\"" + _escape_text(value, interpolation: false)) + "\"");
        #endif
            throw new System.NotImplementedException("bulk build: _cs_string");
        }

        /// Escape a string body; ``interpolation`` also escapes braces.
        public static string _escape_text(object value, bool interpolation = false)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> @out = new List<string>();
            foreach (var ch in (value).ToString())
            {
                var code = ord(ch);
                if (ch == "\\")
                {
                    @out.Add("\\\\");
                } else {
                    if (ch == "\"")
                    {
                        @out.Add("\\\"");
                    } else {
                        if (interpolation && (ch == "{"))
                        {
                            @out.Add("{{");
                        } else {
                            if (interpolation && (ch == "}"))
                            {
                                @out.Add("}}");
                            } else {
                                if (ch == "\n")
                                {
                                    @out.Add("\\n");
                                } else {
                                    if (ch == "\r")
                                    {
                                        @out.Add("\\r");
                                    } else {
                                        if (ch == "\t")
                                        {
                                            @out.Add("\\t");
                                        } else {
                                            if (ch == "\0")
                                            {
                                                @out.Add("\\0");
                                            } else {
                                                if ((code < 32) || (code == 127))
                                                {
                                                    @out.Add(("\\u%04x" % code));
                                                } else {
                                                    @out.Add(ch);
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            return string.Join("", @out);
        #endif
            throw new System.NotImplementedException("bulk build: _escape_text");
        }

        public static string _float_lit(double value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (math.isinf(value))
            {
                return ((value > 0)) ? ("double.PositiveInfinity") : ("double.NegativeInfinity");
            }
            if (math.isnan(value))
            {
                return "double.NaN";
            }
            var text = (Convert.ToDouble(value)).ToString();
            if ((!(text.Contains(".")) && !(text.Contains("e"))) && !(text.Contains("E")))
            {
                text = (text + ".0");
            }
            return text;
        #endif
            throw new System.NotImplementedException("bulk build: _float_lit");
        }

        /// Drop one redundant outer pair so conditions render as `if (a > b)`.
        public static string _strip_outer_parens(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!(text.StartsWith("(") && text.EndsWith(")")))
            {
                return text;
            }
            var depth = 0;
            foreach (var index_ch in enumerate(text))
            {
                if (ch == "(")
                {
                    depth = (depth + 1);
                } else {
                    if ((ch == ")"))
                    {
                        depth = (depth - 1);
                        if ((depth == 0) && (index != (text.Length - 1)))
                        {
                            return text;
                        }
                    }
                }
            }
            return text[/* 1:-1 */ null];
        #endif
            throw new System.NotImplementedException("bulk build: _strip_outer_parens");
        }

        // ---------------------------------------------------------------------------
        // Expression handlers
        // ---------------------------------------------------------------------------
        public static string _literal(object _ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value = node.value;
            // match value:
            //     case None:
            //         return 'null'
            //     case bool():
            //         return 'true' if value else 'false'
            //     case str():
            //         return _cs_string(value)
            //     case float():
            //         return _float_lit(value)
            //     case int():
            //         return str(value)
            //     case _:
            //         return _cs_string(str(value))
        #endif
            throw new System.NotImplementedException("bulk build: _literal");
        }

        public static string _ident(object _ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((node.value || "")).ToString();
            // Python's implicit receiver becomes C#'s ``this``; no ``self.`` may leak.
            if (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, name))
            {
                return "this";
            }
            return _cs_name(name);
        #endif
            throw new System.NotImplementedException("bulk build: _ident");
        }

        public static string _binary(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var left = expr(ctx, node.left);
            var right = expr(ctx, node.right);
            if (node.op == "**")
            {
                return ("Math.Pow(%s, %s)" % (left, right));
            }
            var op = Program._BINARY_OPS[node.op];
            return ("(%s %s %s)" % (left, op, right));
        #endif
            throw new System.NotImplementedException("bulk build: _binary");
        }

        public static string _unary(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var op = Program._UNARY_OPS[node.op];
            var inner = expr(ctx, node.right);
            if ((op == "!") && _is_collection(ctx, node.right))
            {
                return ("%s.Count == 0" % inner);
            }
            if ((op == "!") && _is_str_expr(ctx, node.right))
            {
                return ("%s.Length == 0" % inner);
            }
            return ("%s%s" % (op, inner));
        #endif
            throw new System.NotImplementedException("bulk build: _unary");
        }

        public static string _print(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> parts = new List<string>();
            foreach (var arg in (node.args || new List<dynamic>()))
            {
                var text = expr(ctx, arg);
                if (_is_list_print_arg(ctx, arg))
                {
                    text = ("VibePrint.Format(%s)" % text);
                }
                parts.Add(text);
            }
            return ("Console.WriteLine(%s)" % string.Join(", ", parts));
        #endif
            throw new System.NotImplementedException("bulk build: _print");
        }

        /// Old frontends encode ``name=value`` in ``args``; accept that shape.
        public static ValueTuple _legacy_kwarg(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return null;
            }
            if (node.kind == "raw")
            {
                var match = re.match("^\\s*([A-Za-z_]\\w*)\\s*=\\s*(.+)$", (node.raw || ""), re.S);
                if (match)
                {
                    return (match.group(1), vibeir.dynamic("raw", /* raw */ match.group(2).Trim()));  // cross-module type(s): Expr
                }
            }
            if (((((node.kind == "binary") && (node.op == "=")) && (node.left != null)) && (node.left.kind == "ident")) && (node.right != null))
            {
                return ((node.left.value).ToString(), node.right);
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _legacy_kwarg");
        }

        public static ValueTuple _split_args(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> positional = new List<dynamic>();  // cross-module type(s): Expr
            Dictionary<string, dynamic> kwargs = new Dictionary<string, dynamic>();  // cross-module type(s): Expr
            foreach (var arg in (node.args || new List<dynamic>()))
            {
                var legacy = _legacy_kwarg(arg);
                if (legacy != null)
                {
                    kwargs[legacy[0]] = legacy[1];
                } else {
                    positional.Add(arg);
                }
            }
            foreach (var name_value in ((node.data || new Dictionary<dynamic, dynamic>())["kwargs"] || new Dictionary<dynamic, dynamic>()))
            {
                kwargs[(name).ToString()] = value;
            }
            var stars = list(((node.data || new Dictionary<dynamic, dynamic>())["star_kwargs"] || new List<dynamic>()));
            return (positional, kwargs, stars);
        #endif
            throw new System.NotImplementedException("bulk build: _split_args");
        }

        public static dynamic _resolve_function(object ctx, dynamic node)  // cross-module type(s): Expr, Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if ((c == null) || (node.target == null))
            {
                return null;
            }
            var name = "";
            if (System.Linq.Enumerable.Contains<object>(new object[] { "ident", "field" }, node.target.kind))
            {
                name = ((node.target.value || "")).ToString();
            }
            return (c.functions[name] || c.methods[name]);
        #endif
            throw new System.NotImplementedException("bulk build: _resolve_function");
        }

        public static dynamic _resolve_constructor(object ctx, string name)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            var td = (c) ? (c.types[name]) : (null);
            if (td == null)
            {
                return null;
            }
            return next((td.methods || new List<dynamic>()).Where(m => m.is_constructor).Select(m => m), null);
        #endif
            throw new System.NotImplementedException("bulk build: _resolve_constructor");
        }

        public static string _render_args(object ctx, dynamic node, List<dynamic> @params = null)  // cross-module type(s): Expr, Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (positional, kwargs, stars) = _split_args(node);
            var parts = positional.Select(a => expr(ctx, a)).ToList();
            var names = (@params || new List<dynamic>()).Select(p => (p.name).ToString()).ToList();
            if (names && (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, names[0])))
            {
                names = names[/* 1: */ null];
            }
            var expected = names[/* len(parts):len(parts) + len(kwargs) */ null];
            var ordered = (Convert.ToBoolean(kwargs) && (set(expected) == set(kwargs)));
            if (kwargs)
            {
                var items = list(kwargs);
                if (ordered)
                {
                    var by_name = dict(items);
                    items = (expected.Select(n => (n, by_name[n])).ToList() + items.Where(n_v => !(/* membership helper: expected */ false)).Select(n_v => (n, v)).ToList());
                    // No named-argument position is safe: keep the values and explain.
                } else {
                    parts.Add(("/* keyword arguments reordered: %s */" % string.Join(" ", items.Select(n_v => ("%s %s" % (n, expr(ctx, v)))))));
                }
                foreach (var name_value in items)
                {
                    parts.Add(("%s: %s" % (_cs_name(name), expr(ctx, value))));
                }
            }
            foreach (var star in stars)
            {
                parts.Add(("/* **kwargs %s */" % expr(ctx, star)));
            }
            return string.Join(", ", parts);
        #endif
            throw new System.NotImplementedException("bulk build: _render_args");
        }

        public static string _call(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (_is_print(node))
            {
                return _print(ctx, node);
            }
            var c = _context(ctx);
            if ((((c != null) && (node.target != null)) && (node.target.kind == "ident")) && (/* membership helper: c.types */ false))
            {
                var name = (node.target.value).ToString();
                var ctor = _resolve_constructor(ctx, name);
                var @params = (ctor) ? (ctor.@params) : (null);
                return ("new %s(%s)" % (_cs_name(name), _render_args(ctx, node, @params)));
            }
            var target = ((node.target != null)) ? (expr(ctx, node.target)) : ("");
            var fn = _resolve_function(ctx, node);
            return ("%s(%s)" % (target, _render_args(ctx, node, (fn) ? (fn.@params) : (null))));
        #endif
            throw new System.NotImplementedException("bulk build: _call");
        }

        public static string _field(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ("%s.%s" % (expr(ctx, node.target), _cs_name(node.value)));
        #endif
            throw new System.NotImplementedException("bulk build: _field");
        }

        public static string _index(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var idx = string.Join(", ", (node.args || new List<dynamic>()).Select(a => expr(ctx, a)));
            return ("%s[%s]" % (expr(ctx, node.target), idx));
        #endif
            throw new System.NotImplementedException("bulk build: _index");
        }

        public static string _new(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            var container = ((node.value || "")).ToString().ToLower();
            var hint = (c) ? (getattr(c, "expected_vtype", null)) : (null);
            var type_vtype = node.vtype;
            if ((((type_vtype == null) && (System.Linq.Enumerable.Contains<object>(new object[] { "list", "tuple", "set", "dict" }, container))) && (hint != null)) && (_canon(hint) == container))
            {
                type_vtype = hint;
            }
            if (type_vtype == null)
            {
                // The frontends rarely annotate list literals.  Infer the element type
                // from the initializer so `x % 2` in a comprehension (or `i + n` in a
                // loop) sees `int` instead of `object`.
                var inferred = _infer_vtype(ctx, node);
                if ((inferred != null) && (_canon(inferred) == container))
                {
                    type_vtype = inferred;
                }
            }
            if (type_vtype != null)
            {
                var type_name = _cs_type(type_vtype, /* ctx */ c);
            } else {
                type_name = _cs_type(vibeir.parse_type(((node.value || "object")).ToString()), /* ctx */ c);
            }
            var args = (node.args || new List<dynamic>());
            if ((container == "dict") && args)
            {
                var entries = new List<dynamic>();
                foreach (var arg in args)
                {
                    if ((arg.kind == "binary") && (arg.op == ":"))
                    {
                        entries.Add(("{%s, %s}" % (expr(ctx, arg.left), expr(ctx, arg.right))));
                    } else {
                        entries.Add(expr(ctx, arg));
                    }
                }
                return ("new %s { %s }" % (type_name, string.Join(", ", entries)));
            }
            if ((System.Linq.Enumerable.Contains<object>(new object[] { "list", "set" }, container)) && args)
            {
                return ("new %s { %s }" % (type_name, string.Join(", ", args.Select(a => expr(ctx, a)))));
            }
            if ((container == "tuple") && args)
            {
                return ("(%s)" % string.Join(", ", args.Select(a => expr(ctx, a))));
            }
            return ("new %s(%s)" % (type_name, string.Join(", ", args.Select(a => expr(ctx, a)))));
        #endif
            throw new System.NotImplementedException("bulk build: _new");
        }

        public static string _cast(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ("((%s)%s)" % (_cs_type(node.vtype), expr(ctx, node.right)));
        #endif
            throw new System.NotImplementedException("bulk build: _cast");
        }

        public static string _fstring(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var parts = (data["parts"] || new List<dynamic>());
            var specs = (data["format_specs"] || new Dictionary<dynamic, dynamic>());
            List<string> chunks = new List<string> { "$\"" };
            foreach (var index_part in enumerate(parts))
            {
                (kind, payload) = ((isinstance(part, (tuple, list)) && (part.Count == 2))) ? (part) : (("text", (part).ToString()));
                if (kind == "text")
                {
                    chunks.Add(_escape_text(payload, interpolation: true));
                    continue;
                }
                var piece = expr(ctx, payload);
                var spec = specs[index];
                if (spec == null)
                {
                    spec = specs[(index).ToString()];
                }
                if (spec)
                {
                    piece = (piece + (":" + _escape_text(spec, interpolation: true)));
                }
                chunks.Add(("{%s}" % piece));
            }
            chunks.Add("\"");
            return string.Join("", chunks);
        #endif
            throw new System.NotImplementedException("bulk build: _fstring");
        }

        public static string _conditional(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var cond = ((node.cond != null)) ? (expr(ctx, node.cond)) : ("false");
            var then = ((data["then"] != null)) ? (expr(ctx, data["then"])) : ("null");
            var orelse = ((data["else"] != null)) ? (expr(ctx, data["else"])) : ("null");
            return ("(%s) ? (%s) : (%s)" % (cond, then, orelse));
        #endif
            throw new System.NotImplementedException("bulk build: _conditional");
        }

        public static string _comprehension(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var var = _cs_name((data["var"] || "item"));
            var source = expr(ctx, data["iter"]);
            var parts = new List<string> { source };
            var filter_expr = data["filter"];
            if (filter_expr != null)
            {
                parts.Add((".Where(%s => %s)" % (var, _strip_outer_parens(expr(ctx, filter_expr)))));
            }
            parts.Add((".Select(%s => %s)" % (var, expr(ctx, data["elt"]))));
            if (!data["generator"])
            {
                parts.Add(".ToList()");
            }
            return string.Join("", parts);
        #endif
            throw new System.NotImplementedException("bulk build: _comprehension");
        }

        public static string _lambda(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var @params = (data["params"] || new List<dynamic>()).Select(p => (p).ToString().TrimStart("*")).ToList();
            if (@params.Count == 0)
            {
                var head = "()";
            } else {
                if (@params.Count == 1)
                {
                    head = _cs_name(@params[0]);
                } else {
                    head = ("(%s)" % string.Join(", ", @params.Select(p => _cs_name(p))));
                }
            }
            return ("%s => %s" % (head, expr(ctx, data["body"])));
        #endif
            throw new System.NotImplementedException("bulk build: _lambda");
        }

        public static List<string> _builtin_kw_tail(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var chunks = (data["kwargs"] || new Dictionary<dynamic, dynamic>()).Select(name_value => ("%s: %s" % (_cs_name(name), expr(ctx, value)))).ToList();
            chunks.AddRange((data["star_kwargs"] || new List<dynamic>()).Select(star => ("/* **kwargs %s */" % expr(ctx, star))));
            return chunks;
        #endif
            throw new System.NotImplementedException("bulk build: _builtin_kw_tail");
        }

        public static string _builtin(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((node.value || "")).ToString().ToLower();
            var target = node.target;
            var args = (node.args || new List<dynamic>());
            var kwargs = ((node.data || new Dictionary<dynamic, dynamic>())["kwargs"] || new Dictionary<dynamic, dynamic>());
            var recv = ((target != null)) ? (expr(ctx, target)) : (null);
            var vals = args.Select(a => expr(ctx, a)).ToList();
            if (name == "print")
            {
                var merged = vibeir.dynamic("call", /* target */ vibeir.ident("print"), /* args */ list(args), /* data */ dict((node.data || new Dictionary<dynamic, dynamic>())));  // cross-module type(s): Expr
                return _print(ctx, merged);
            }
            // def at(index: int, keyword: str='') -> str:
            //     if keyword and keyword in kwargs:
            //         return expr(ctx, kwargs[keyword])
            //     return vals[index] if index < len(vals) else 'null'
            // Free-function builtins.
            if (name == "len")
            {
                var subject = (vals) ? (vals[0]) : ("null");
                return ("%s.%s" % (subject, (_is_str_expr(ctx, (args) ? (args[0]) : (null))) ? ("Length") : ("Count")));
            }
            if (name == "sum")
            {
                if (args && (args[0].kind == "comprehension"))
                {
                    // A generator is already rendered as Where/Select; finish the sum.
                    return ("%s.Sum()" % expr(ctx, args[0]));
                }
                return ("%s.Sum()" % at(0));
            }
            if (name == "sorted")
            {
                var source = at(0);
                var key = kwargs["key"];
                var key_text = ((key != null)) ? (expr(ctx, key)) : (((vals.Count > 1)) ? (at(1)) : (null));
                if ((key_text == null) || !(key_text.Contains("=>")))
                {
                    key_text = ("x => %s" % (key_text || "x"));
                }
                var reverse = kwargs["reverse"];
                var descending = ((reverse != null) && Convert.ToBoolean(getattr(reverse, "value", true)));
                var method = (descending) ? ("OrderByDescending") : ("OrderBy");
                return ("%s.%s(%s).ToList()" % (source, method, key_text));
            }
            if (name == "str")
            {
                return ("(%s).ToString()" % at(0));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "int", "float", "bool" }, name))
            {
                return (new Dictionary<string, string> { {"int", "Convert.ToInt32"}, {"float", "Convert.ToDouble"}, {"bool", "Convert.ToBoolean"} }[name] + ("(%s)" % at(0)));
            }
            if (name == "abs")
            {
                return ("Math.Abs(%s)" % at(0));
            }
            if (name == "round")
            {
                return ("Math.Round(%s)" % at(0));
            }
            if (name == "pow")
            {
                return ("Math.Pow(%s, %s)" % (at(0), at(1)));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "min", "max" }, name))
            {
                if (vals.Count >= 2)
                {
                    return ("Math.%s(%s, %s)" % (name.ToLower(), at(0), at(1)));
                }
                return ("%s.%s()" % (at(0), name.ToLower()));
            }
            if (name == "range")
            {
                return ("Enumerable.Range(0, %s)" % at(0));
            }
            if (name == "reversed")
            {
                return ("%s.Reverse()" % at(0));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "repr", "ascii" }, name))
            {
                return ("(%s).ToString()" % at(0));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "map", "filter", "any", "all" }, name))
            {
                method = new Dictionary<string, string> { {"map", "Select"}, {"filter", "Where"}, {"any", "Any"}, {"all", "All"} }[name];
                return ("%s.%s(%s)" % (at(0), method, at(1)));
            }
            // Method-style builtins.
            if (recv != null)
            {
                var mapping = new Dictionary<string, string> { {"append", "Add"}, {"extend", "AddRange"}, {"insert", "Insert"}, {"remove", "Remove"}, {"pop", "RemoveAt"}, {"clear", "Clear"}, {"sort", "Sort"}, {"reverse", "Reverse"}, {"count", "Count"}, {"add", "Add"}, {"discard", "Remove"}, {"update", "UnionWith"}, {"keys", "Keys"}, {"values", "Values"}, {"strip", "Trim"}, {"lstrip", "TrimStart"}, {"rstrip", "TrimEnd"}, {"lower", "ToLower"}, {"upper", "ToUpper"}, {"capitalize", "ToLower"}, {"title", "ToLower"}, {"replace", "Replace"}, {"split", "Split"}, {"startswith", "StartsWith"}, {"endswith", "EndsWith"}, {"find", "IndexOf"}, {"rfind", "LastIndexOf"}, {"read", "ReadToEnd"}, {"close", "Close"} };
                if (name == "join")
                {
                    return ("string.Join(%s, %s)" % (recv, at(0)));
                }
                if (name == "format")
                {
                    return ("string.Format(%s%s)" % (recv, (vals) ? ((", " + string.Join(", ", vals))) : ("")));
                }
                if (name == "get")
                {
                    return ("%s[%s]" % (recv, at(0)));
                }
                if (name == "items")
                {
                    return recv;
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "keys", "values" }, name))
                {
                    return ("%s.%s" % (recv, ((name == "keys")) ? ("Keys") : ("Values")));
                }
                if (mapping.ContainsKey(name))
                {
                    return ("%s.%s(%s)" % (recv, mapping[name], string.Join(", ", (vals + _builtin_kw_tail(ctx, node)))));
                }
                return ("%s.%s(%s)" % (recv, _cs_name(name), string.Join(", ", (vals + _builtin_kw_tail(ctx, node)))));
            }
            return ("%s(%s)" % (_cs_name(name), string.Join(", ", (vals + _builtin_kw_tail(ctx, node)))));
        #endif
            throw new System.NotImplementedException("bulk build: _builtin");
        }

        /// Emit a structural test using C# reflection / native interfaces.
        public static string _typecheck(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var target = ((node.target != null)) ? (expr(ctx, node.target)) : ("null");
            var op = ((node.value || "")).ToString().ToLower();
            if (op == "hasattr")
            {
                var name = ((data["name"] || "")).ToString();
                if (name.Length == 0)
                {
                    return "true";
                }
                return _member_check(ctx, target, name);
            }
            if (op == "isinstance")
            {
                var payload = data["type"];
                if (isinstance(payload, vibeir.dynamic))  // cross-module type(s): VType
                {
                    var vtype = payload;
                } else {
                    if (isinstance(payload, dict))
                    {
                        vtype = _vtype_from_data(payload);
                    } else {
                        vtype = null;
                    }
                }
                if (vtype != null)
                {
                    var protocol = _match_protocol(vtype, ctx);
                    if (protocol != null)
                    {
                        return ("%s is %s" % (target, protocol.cs_name));
                    }
                    var pairs = _member_pairs(getattr(vtype, "members", null));
                    if (pairs)
                    {
                        return _join_member_checks(ctx, target, pairs);
                    }
                }
                name = "";
                if (isinstance(payload, dict))
                {
                    name = ((payload["name"] || "")).ToString();
                } else {
                    if (vtype != null)
                    {
                        name = ((getattr(vtype, "name", "") || "")).ToString();
                    } else {
                        if (payload != null)
                        {
                            name = (payload).ToString();
                        }
                    }
                }
                name = name.Trim().Trim("'\"").rsplit(".", 1)[-1];
                foreach (var protocol in _protocol_registry(ctx))
                {
                    if (System.Linq.Enumerable.Contains<object>(new object[] { ((protocol.td.name || "")).ToString(), protocol.cs_name }, name))
                    {
                        return ("%s is %s" % (target, protocol.cs_name));
                    }
                }
                if (name)
                {
                    // No interface available: a reflection type-name test keeps the
                    // structural intent without leaking Python ``isinstance`` syntax.
                    return ("%s.GetType().Name == %s" % (target, _cs_string(name)));
                }
                return "true";
            }
            if (op == "duck")
            {
                pairs = _member_pairs(data["members"]);
                if (pairs.Count == 0)
                {
                    return "true";
                }
                return _join_member_checks(ctx, target, pairs);
            }
            return ("/* unsupported typecheck: %s */" % (op || "?"));
        #endif
            throw new System.NotImplementedException("bulk build: _typecheck");
        }

        public static string _raw(object _ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (node.raw || "");
        #endif
            throw new System.NotImplementedException("bulk build: _raw");
        }

        /// Historical spelling for higher-level kinds without a dedicated rendering.
        public static string _legacy(object _ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (node.raw || ((node.value || "null")).ToString());
        #endif
            throw new System.NotImplementedException("bulk build: _legacy");
        }

        /// Last resort for an unrecognised expression kind.
        /// 
        /// Raw source wins; otherwise a C# comment keeps the node visible in the
        /// output.  Either way an unknown IR kind is emitted, never raised on.
        public static string _fallback(object _ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var raw = (getattr(node, "raw", "") || "");
            if (raw)
            {
                return raw;
            }
            return ("/* unsupported expression: %s */" % (getattr(node, "kind", "?") || "?"));
        #endif
            throw new System.NotImplementedException("bulk build: _fallback");
        }

        /// Emit one expression, dispatching through :data:`EXPR_HANDLERS`.
        public static string expr(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return "null";
            }
            var handler = EXPR_HANDLERS[(getattr(node, "kind", "") || "")];
            return handler(ctx, node);
        #endif
            throw new System.NotImplementedException("bulk build: expr");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // ---------------------------------------------------------------------------
            // Names
            // ---------------------------------------------------------------------------
            // ---------------------------------------------------------------------------
            // Types
            // ---------------------------------------------------------------------------
            var _GENERIC_RE = re.compile("^([A-Za-z_]\\w*)\\[(.+)\\]$", re.S);
            // : Protocols of the module currently being emitted (fallback for ctx-less calls).
            List<_ProtocolInfo> _PROTOCOLS = new List<_ProtocolInfo>();
            var _MISSING = @object();
            // : Helper emitted only when a collection is passed to ``print``.  It mirrors
            // : Python's rendering closely enough for the differential suite (quoted string
            // : elements, lowercase booleans, ``None``) without any external dependency.
            // : Dispatch table keyed by ``Expr.kind``; add a handler here to support a new kind.
            Dictionary<string, Func<object, dynamic, string>> EXPR_HANDLERS = new Dictionary<string, Func<object, dynamic, string>> { {"literal", _literal}, {"ident", _ident}, {"binary", _binary}, {"unary", _unary}, {"call", _call}, {"field", _field}, {"index", _index}, {"new", _new}, {"cast", _cast}, {"raw", _raw}, {"fstring", _fstring}, {"conditional", _conditional}, {"comprehension", _comprehension}, {"lambda", _lambda}, {"builtin", _builtin}, {"typecheck", _typecheck} };  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

