/// Expression emission for the TypeScript backend (VibeIR -> TypeScript).
/// 
/// Primitive rendering helpers live here together with the expression handler
/// registry. Handlers are plain module-level functions that take the shared
/// emitter, so new IR kinds only need one small function plus a registry entry.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using vibeir.Expr;  // Python import, not a C# namespace
// using vibeir.VType;  // Python import, not a C# namespace
namespace expr_0079ca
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


    /// Minimal type inference used only by ``print`` argument rendering.
    /// 
    /// The IR emitted by the frontends leaves most expressions untyped, so this
    /// collects the few facts that matter for output formatting: which names hold
    /// arrays, which hold class instances, and what functions return.  Unknowns
    /// are simply reported as ``None`` and keep the legacy rendering.
    public class PrintTypes
    {
        public List<string> class_names;
        public Dictionary<dynamic, dynamic> assigns;
        public Dictionary<dynamic, dynamic> annotations;
        public Dictionary<dynamic, dynamic> returns;
        public Dictionary<dynamic, dynamic> return_types;
        public Dictionary<dynamic, dynamic> _cache;

        public PrintTypes(dynamic class_names = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.class_names = class_names.Where(name => name).Select(name => (name).ToString()).ToList();
            this.assigns = new Dictionary<dynamic, dynamic>();
            this.annotations = new Dictionary<dynamic, dynamic>();
            this.returns = new Dictionary<dynamic, dynamic>();
            this.return_types = new Dictionary<dynamic, dynamic>();
            this._cache = new Dictionary<dynamic, dynamic>();
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public string kind(object e, HashSet<object> stack = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (e == null)
            {
                return null;
            }
            var key = id(e);
            if (this._cache.ContainsKey(key))
            {
                return this._cache[key];
            }
            var active = set((stack || new ValueTuple<dynamic>()));
            if (active.Contains(key))
            {
                return null;  // cycle in the inferred facts; stay conservative
            }
            active.Add(key);
            var result = this._kind(e, active);
            this._cache[key] = result;
            return result;
        #endif
            throw new System.NotImplementedException("bulk build: kind");
        }

        public string _kind(object e, HashSet<object> stack)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var kind = getattr(e, "kind", null);
            if (kind == "literal")
            {
                return (isinstance(_mget(e, "value", null), (list, tuple))) ? ("list") : (null);
            }
            if (kind == "ident")
            {
                var name = ((_mget(e, "value", null) || "")).ToString();
                var annotated = this.annotations[name];
                if (annotated != null)
                {
                    var found = _print_kind_of_type(annotated, this.class_names);
                    if (found)
                    {
                        return found;
                    }
                }
                if (this.assigns.ContainsKey(name))
                {
                    return this.kind(this.assigns[name], stack);
                }
                return null;
            }
            if (kind == "new")
            {
                found = _print_kind_of_type(_mget(e, "vtype", null), this.class_names);
                if (found)
                {
                    return found;
                }
                name = ((_mget(e, "value", null) || "")).ToString();
                if (_name_is_list(name))
                {
                    return "list";
                }
                if (this.class_names.Contains(name))
                {
                    return "class";
                }
                return null;
            }
            if (kind == "builtin")
            {
                found = _print_kind_of_type(_mget(e, "vtype", null), this.class_names);
                if (found)
                {
                    return found;
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "sorted" }, ((_mget(e, "value", null) || "")).ToString().ToLower()))
                {
                    return "list";
                }
                return null;
            }
            if (kind == "call")
            {
                found = _print_kind_of_type(_mget(e, "vtype", null), this.class_names);
                if (found)
                {
                    return found;
                }
                var target = _mget(e, "target", null);
                if (isinstance(target, dynamic) && (getattr(target, "kind", null) == "ident"))  // cross-module type(s): Expr
                {
                    name = ((_mget(target, "value", null) || "")).ToString();
                    if (this.class_names.Contains(name))
                    {
                        return "class";  // constructor call
                    }
                    var known = this.returns[name].Select(r => this.kind(r, stack)).ToList();
                    known.Remove(null);
                    if (known.Count == 1)
                    {
                        return next(iter(known));
                    }
                    annotated = this.return_types[name];
                    if (annotated != null)
                    {
                        return _print_kind_of_type(annotated, this.class_names);
                    }
                }
                return null;
            }
            if (kind == "comprehension")
            {
                return ((e.data || new Dictionary<dynamic, dynamic>())["generator"]) ? (null) : ("list");
            }
            if (kind == "conditional")
            {
                var then_kind = this.kind((e.data || new Dictionary<dynamic, dynamic>())["then"], stack);
                var else_kind = this.kind((e.data || new Dictionary<dynamic, dynamic>())["else"], stack);
                return ((then_kind && (then_kind == else_kind))) ? (then_kind) : (null);
            }
            if (kind == "cast")
            {
                return _print_kind_of_type(_mget(e, "vtype", null), this.class_names);
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _kind");
        }
    }

    /// Expression-dispatch half of the shared emitter.
    public class ExprMixin
    {
        /// Type annotation text, aware of protocols declared in this module.
        public string type_text(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _type(vtype, (getattr(this, "protocol_members_map", null) || new Dictionary<dynamic, dynamic>()));
        #endif
            throw new System.NotImplementedException("bulk build: type_text");
        }
        public string expr(dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (e == null)
            {
                return "null";
            }
            return EXPR_HANDLERS[e.kind](this, e);
        #endif
            throw new System.NotImplementedException("bulk build: expr");
        }
    }

    public static partial class Program
    {
        // original module constant _TS_KEYWORDS = new HashSet<string> { "break", "case", "catch", "class", "const", "continue", "debugger", "default", "delete", "do", "else", "enum", "export", "extends", "false", "finally", "for", "function", "if", "import", "in", "instanceof", "interface", "implements", "let", "new", "null", "package", "private", "protected", "public", "return", "static", "super", "switch", "throw", "true", "try", "typeof", "var", "void", "while", "with", "yield", "await" }
        public static readonly dynamic _TS_KEYWORDS = null;
        // original module constant _OP_MAP = new Dictionary<string, string> { {"and", "&&"}, {"or", "||"}, {"is", "==="}, {"is not", "!=="} }
        public static readonly dynamic _OP_MAP = null;
        // original module constant _BUILTIN_METHOD_MAP = new Dictionary<string, string> { {"append", "push"}, {"extend", "push"}, {"strip", "trim"}, {"lstrip", "trimStart"}, {"rstrip", "trimEnd"}, {"lower", "toLowerCase"}, {"upper", "toUpperCase"}, {"startswith", "startsWith"}, {"endswith", "endsWith"}, {"items", "entries"} }
        public static readonly dynamic _BUILTIN_METHOD_MAP = null;

        // ---------------------------------------------------------------------------
        // primitive rendering helpers
        // ---------------------------------------------------------------------------
        /// Repair type names spelled with ``[...]`` instead of ``<...>``.
        public static dynamic _canonical(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if ((vtype == null) || vtype.args)
            {
                return vtype;
            }
            var match = _BRACKET_TYPE_RE.match((vtype.name || "").Trim());
            if (match)
            {
                return (vibeir.parse_type(("%s<%s>" % (match.group(1), match.group(2)))) || vtype);
            }
            return vtype;
        #endif
            throw new System.NotImplementedException("bulk build: _canonical");
        }

        /// Keep the original name; convert to camelCase only when invalid in TS.
        public static string _name(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (((name != null)) ? (name) : ("")).ToString().Trim();
            if (text.Length == 0)
            {
                return "_";
            }
            if (text.Contains("."))  // qualified name, e.g. ``console.log`` / ``Math.PI``
            {
                return string.Join(".", text.Split(".").Select(part => _name(part)));
            }
            if (_IDENT_RE.match(text) && !(Program._TS_KEYWORDS.Contains(text)))
            {
                return text;
            }
            var parts = re.Split("[^A-Za-z0-9]+", text).Where(p => p).Select(p => p).ToList();
            if (parts.Count == 0)
            {
                return "_";
            }
            var result = (parts[0][0].ToLower() + parts[0][/* 1: */ null]);
            foreach (var part in parts[/* 1: */ null])
            {
                result = (result + (part[0].ToUpper() + part[/* 1: */ null]));
            }
            if (result[0].isdigit())
            {
                result = ("_" + result);
            }
            if (Program._TS_KEYWORDS.Contains(result))
            {
                result = (result + "_");
            }
            return result;
        #endif
            throw new System.NotImplementedException("bulk build: _name");
        }

        /// Property names may be reserved words in TS, so only fix invalid chars.
        public static string _field_name(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (((name != null)) ? (name) : ("")).ToString().Trim();
            if (_IDENT_RE.match(text))
            {
                return text;  // ``obj.class`` is legal TypeScript
            }
            return _name(text);
        #endif
            throw new System.NotImplementedException("bulk build: _field_name");
        }

        public static string _string(object value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (value).ToString();
            text = text.Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\r", "\\r").Replace("\n", "\\n").Replace("\t", "\\t");
            return (("\"" + text) + "\"");
        #endif
            throw new System.NotImplementedException("bulk build: _string");
        }

        public static string _literal(object value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (value == null)
            {
                return "null";
            }
            if (isinstance(value, @bool))
            {
                return (value) ? ("true") : ("false");
            }
            if (isinstance(value, str))
            {
                return _string(value);
            }
            if (isinstance(value, @int))
            {
                return (value).ToString();
            }
            if (isinstance(value, @float))
            {
                return (value).ToString();
            }
            if (isinstance(value, (list, tuple)))
            {
                return (("[" + string.Join(", ", value.Select(v => _literal(v)))) + "]");
            }
            if (isinstance(value, dict))
            {
                return (("{" + string.Join(", ", value.Select(k_v => ("%s: %s" % (_literal(k), _literal(v)))))) + "}");
            }
            return _string(value);
        #endif
            throw new System.NotImplementedException("bulk build: _literal");
        }

        /// Read a field from either a dataclass IR node or a plain JSON dict.
        public static object _mget(object obj, string key, object @default = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(obj, dict))
            {
                return obj[key];
            }
            return getattr(obj, key, @default);
        #endif
            throw new System.NotImplementedException("bulk build: _mget");
        }

        // ---------------------------------------------------------------------------
        // Python dict support
        // ---------------------------------------------------------------------------
        // A Python dict is rendered as a plain JS object literal.  That keeps ordinary
        // ``d[key]`` indexing (``obj[key]``) and ``key in d`` working verbatim, and it
        // matches the ``Record<K, V>`` spelling already used by ``_type``.  Only the
        // Python-specific operations (``.get`` and the strict ``in`` test) need a small
        // translation, and they are limited to expressions known to hold a dict.
        public static bool _is_dict_constructor(object value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((((value != null)) ? (value) : ("")).ToString().Trim().ToLower() == "dict");
        #endif
            throw new System.NotImplementedException("bulk build: _is_dict_constructor");
        }

        /// Whether *e* is the frontend's ``Expr('new', value='dict', args=...)``.
        public static bool _is_dict_new(object e)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((isinstance(e, dynamic) && (e.kind == "new")) && _is_dict_constructor(e.value));  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: _is_dict_new");
        }

        /// Whether a type annotation denotes a Python dict / mapping.
        public static bool _is_dict_type(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            vtype = _canonical(vtype);
            if (vtype == null)
            {
                return false;
            }
            return (System.Linq.Enumerable.Contains<object>(new object[] { "dict", "map", "hashmap", "dictionary" }, ((getattr(vtype, "name", "") || "")).ToString().Trim().ToLower()));
        #endif
            throw new System.NotImplementedException("bulk build: _is_dict_type");
        }

        /// Best-effort check that an expression evaluates to a Python dict.
        public static bool _is_dict_expr(object em, object e)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (_is_dict_new(e))
            {
                return true;
            }
            if (isinstance(e, dynamic))  // cross-module type(s): Expr
            {
                if (((e.kind == "builtin") && (e.target == null)) && _is_dict_constructor(e.value))
                {
                    return true;
                }
                if (e.kind == "ident")
                {
                    return (/* membership helper: (getattr(em, "dict_names", null) || set()) */ false);
                }
                if (e.kind == "cast")
                {
                    return _is_dict_type(e.vtype);
                }
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _is_dict_expr");
        }

        /// Render a dict-literal key as a JS object property key.
        public static string _dict_key(object em, object key)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if ((isinstance(key, dynamic) && (key.kind == "literal")) && isinstance(key.value, str))  // cross-module type(s): Expr
            {
                return _literal(key.value);
            }
            // Numbers, booleans, None and computed keys all become computed property
            // names, which JS coerces to strings exactly like ``d[key]`` indexing does.
            return ("[%s]" % ((key != null)) ? (em.expr(key)) : ("null"));
        #endif
            throw new System.NotImplementedException("bulk build: _dict_key");
        }

        /// Render ``Expr('new', value='dict')`` as a valid TS object literal.
        public static string _emit_dict_literal(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> parts = new List<string>();
            foreach (var arg in (e.args || new List<dynamic>()))
            {
                if ((isinstance(arg, dynamic) && (arg.kind == "binary")) && (arg.op == ":"))  // cross-module type(s): Expr
                {
                    (key, value) = (arg.left, arg.right);
                    if (((isinstance(key, dynamic) && (key.kind == "literal")) && (key.value == null)) && _is_dict_expr(em, value))  // cross-module type(s): Expr
                    {
                        // ``{**other}``: copy the other mapping into this one.  A real
                        // ``None`` key also arrives as literal(None), but its value is
                        // not a mapping, so it takes the computed-key path below.
                        parts.Add(("...%s" % _safe_target(((value != null)) ? (em.expr(value)) : ("{}"))));
                        continue;
                    }
                    parts.Add(("%s: %s" % (_dict_key(em, key), ((value != null)) ? (em.expr(value)) : ("null"))));
                    // Unexpected shape; keep a best-effort, syntactically valid entry.
                } else {
                    parts.Add(("...%s" % _safe_target(em.expr(arg))));
                }
            }
            return (("{" + string.Join(", ", parts)) + "}");
        #endif
            throw new System.NotImplementedException("bulk build: _emit_dict_literal");
        }

        /// Python ``d.get(key[, default])`` with Python's own-key semantics.
        public static string _emit_dict_get(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = list((e.args || new List<dynamic>()));
            var target = _safe_target(em.expr(e.target));
            var key = (args) ? (em.expr(args[0])) : ("null");
            var @default = ((args.Count > 1)) ? (em.expr(args[1])) : ("null");
            return ("(Object.prototype.hasOwnProperty.call(%s, %s) ? %s[%s] : %s)" % (target, key, target, key, @default));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_dict_get");
        }

        /// Python ``key in d`` / ``key not in d`` (own keys only).
        public static string _emit_dict_contains(object em, dynamic e, bool negate)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = _safe_target(em.expr(e.right));
            var key = em.expr(e.left);
            var test = ("Object.prototype.hasOwnProperty.call(%s, %s)" % (target, key));
            return (negate) ? (("!" + test)) : (test);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_dict_contains");
        }

        public static string _member_name(object member)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((_mget(member, "name", "") || "")).ToString().Trim();
        #endif
            throw new System.NotImplementedException("bulk build: _member_name");
        }

        public static bool _member_is_method(object member)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return Convert.ToBoolean(_mget(member, "is_method", false));
        #endif
            throw new System.NotImplementedException("bulk build: _member_is_method");
        }

        /// Whether *node* is a structural ``Member`` rather than Function/Param.
        /// 
        /// ``Member`` carries ``is_method``/``vtype``; a ``Function`` has ``body``
        /// while a ``Param`` has ``default``.  This lets the backend accept protocol
        /// attribute members whether the frontend puts them in ``members``, folds
        /// them into ``fields`` or mixes them into ``methods``.
        public static bool _is_decl_member(object node)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(node, dict))
            {
                if (/* membership helper: node */ false)
                {
                    return true;
                }
                return (((/* membership helper: node */ false) && !(/* membership helper: node */ false)) && !(/* membership helper: node */ false));
            }
            return (node.GetType().GetMethod("is_method") != null || ((node.GetType().GetMethod("vtype") != null && !node.GetType().GetMethod("body") != null) && !node.GetType().GetMethod("default") != null));
        #endif
            throw new System.NotImplementedException("bulk build: _is_decl_member");
        }

        /// Yield each structural Member stored anywhere on a TypeDecl, once.
        public static void _iter_decl_members(object decl)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var seen = set();
            foreach (var container in ("fields", "members", "methods"))
            {
                foreach (var item in (_mget(decl, container, null) || new List<dynamic>()))
                {
                    if (!_is_decl_member(item) || (seen.Contains(id(item))))
                    {
                        continue;
                    }
                    seen.Add(id(item));
                    /* (yield item) */ null;
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _iter_decl_members");
        }

        public static string _safe_target(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_ATOMIC_RE.match(text)) ? (text) : (("(%s)" % text));
        #endif
            throw new System.NotImplementedException("bulk build: _safe_target");
        }

        /// Render one structural ``Member`` as a TS interface member signature.
        public static string _member_signature(object member, Dictionary<string, List<object>> protocols)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = (_field_name(_member_name(member)) || "_");
            if (!_member_is_method(member))
            {
                var vt = _mget(member, "vtype", null);
                return ("%s: %s;" % (name, ((vt != null)) ? (_type(vt, protocols)) : ("any")));
            }
            var @params = new List<dynamic>();
            foreach (var param in (_mget(member, "params", null) || new List<dynamic>()))
            {
                var pname = _param_name(_mget(param, "name", "arg"));
                var pvt = _mget(param, "vtype", null);
                @params.Add(("%s: %s" % (pname, ((pvt != null)) ? (_type(pvt, protocols)) : ("any"))));
            }
            var ret = _mget(member, "return_type", null);
            return ("%s(%s): %s;" % (name, string.Join(", ", @params), ((ret != null)) ? (_type(ret, protocols)) : ("any")));
        #endif
            throw new System.NotImplementedException("bulk build: _member_signature");
        }

        public static ValueTuple _member_key(object member)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_member_name(member), _member_is_method(member));
        #endif
            throw new System.NotImplementedException("bulk build: _member_key");
        }

        /// True when every required member is present in the protocol signature.
        public static bool _members_match(List<object> members, List<object> proto_members)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var available = (proto_members || new List<dynamic>()).Select(m => _member_key(m)).ToList();
            var required = (members || new List<dynamic>()).Select(m => _member_key(m)).ToList();
            return (Convert.ToBoolean(required) && required.Select(key => (available.Contains(key))).All(null));
        #endif
            throw new System.NotImplementedException("bulk build: _members_match");
        }

        /// Find a protocol whose required members are exactly *members*.
        public static string _protocol_for_members(List<object> members, Dictionary<string, List<object>> protocols)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var wanted = (members || new List<dynamic>()).Select(m => _member_key(m)).ToList();
            if (wanted.Count == 0 || !protocols)
            {
                return "";
            }
            foreach (var name_proto_members in protocols)
            {
                if ((proto_members || new List<dynamic>()).Select(m => _member_key(m)).ToList() == wanted)
                {
                    return name;
                }
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_for_members");
        }

        /// Map a canonical VType to TypeScript syntax.
        public static string _type(dynamic vtype, Dictionary<string, List<object>> protocols = null)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            vtype = _canonical(vtype);
            if (vtype == null)
            {
                return "any";
            }
            var kind = (getattr(vtype, "kind", "nominal") || "nominal").ToLower();
            if (kind == "dynamic")
            {
                return "any";
            }
            if (kind == "duck")
            {
                var members = list((getattr(vtype, "members", null) || new List<dynamic>()));
                if (members.Count == 0)
                {
                    return "any";
                }
                var name = (vtype.name || "").Trim();
                var proto = (protocols || new Dictionary<dynamic, dynamic>())[name];
                if ((proto != null) && _members_match(members, proto))
                {
                    return _name(name);
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "", "any", "dynamic" }, name.ToLower()))
                {
                    var matched = _protocol_for_members(members, protocols);
                    if (matched)
                    {
                        return _name(matched);
                    }
                }
                return ("{%s}" % string.Join(" ", members.Select(m => _member_signature(m, protocols))));
            }
            name = ((vtype.name || vtype.original) || "any").Trim();
            var @base = name.ToLower();
            var args = vtype.args.Where(a => a != null).Select(a => a).ToList();
            // match base:
            //     case 'void' | 'unit' | 'none' | '()':
            //         return 'void'
            //     case 'bool' | 'boolean':
            //         return 'boolean'
            //     case 'int' | 'integer' | 'i8' | 'i16' | 'i32' | 'i64' | 'isize' | 'uint' | 'u8' | 'u16' | 'u32' | 'u64' | 'long' | 'short' | 'sbyte' | 'float' | 'double' | 'f32' | 'f64' | 'decimal' | 'number':
            //         return 'number'
            //     case 'str' | 'string' | '&str' | 'char' | 'char*' | 'string_view':
            //         return 'string'
            //     case 'any' | 'object' | 'dynamic':
            //         return 'any'
            //     case 'list' | 'vec' | 'array' | 'slice' | 'set' | 'hashset':
            //         return '%s[]' % (_type(args[0], protocols) if args else 'any')
            //     case 'dict' | 'map' | 'hashmap' | 'dictionary':
            //         key = _type(args[0], protocols) if args else 'string'
            //         val = _type(args[1], protocols) if len(args) > 1 else _type(args[0], protocols) if args else 'any'
            //         return 'Record<%s, %s>' % (key, val)
            //     case _:
            //         if args:
            //             return '%s<%s>' % (name, ', '.join((_type(a, protocols) for a in args)))
            //         return name
        #endif
            throw new System.NotImplementedException("bulk build: _type");
        }

        /// Type expression used after ``new``.
        public static string _constructor(dynamic vtype, object fallback)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            vtype = _canonical(vtype);
            if (vtype == null)
            {
                return _name(fallback);
            }
            var name = ((vtype.name || vtype.original) || "").Trim();
            var @base = name.ToLower();
            var args = vtype.args.Where(a => a != null).Select(a => a).ToList();
            var generic = (args) ? (("<%s>" % string.Join(", ", args.Select(a => _type(a))))) : ("");
            // match base:
            //     case 'list' | 'vec' | 'array' | 'slice' | 'set' | 'hashset':
            //         return 'Array' + generic
            //     case 'dict' | 'map' | 'hashmap' | 'dictionary':
            //         return 'Map' + generic
            //     case 'str' | 'string' | '&str' | 'char' | 'char*':
            //         return 'String'
            //     case 'bool' | 'boolean':
            //         return 'Boolean'
            //     case 'int' | 'float' | 'number' | 'integer':
            //         return 'Number'
            //     case _:
            //         if args:
            //             return name + generic
            //         return name if name else _name(fallback)
        #endif
            throw new System.NotImplementedException("bulk build: _constructor");
        }

        /// Escape a literal chunk for inclusion in a JS template literal.
        public static string _template_text(object text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @out = (text).ToString();
            @out = @out.Replace("\\", "\\\\");
            @out = @out.Replace("`", "\\`");
            @out = @out.Replace("${", "\\${");
            @out = @out.Replace("\r", "\\r").Replace("\n", "\\n").Replace("\t", "\\t");
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _template_text");
        }

        /// Parameter spelling; Python ``*args`` becomes a TS rest parameter.
        public static string _param_name(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (((name != null)) ? (name) : ("")).ToString().Trim();
            if (text.StartsWith("**") || text.StartsWith("*"))
            {
                return ("..." + _name(text.TrimStart("*")));
            }
            return _name(text);
        #endif
            throw new System.NotImplementedException("bulk build: _param_name");
        }

        /// Positional args plus keyword values rendered without ``name=`` syntax.
        /// 
        /// TypeScript has no named-argument call syntax.  Keyword values are emitted
        /// positionally with a short ``/* name */`` comment so nothing is lost and no
        /// Python keyword-argument syntax leaks into the output.
        public static string _call_args(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = (e.args || new List<dynamic>()).Select(a => em.expr(a)).ToList();
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            foreach (var name_value in (data["kwargs"] || new Dictionary<dynamic, dynamic>()))
            {
                parts.Add(("%s /* %s */" % (em.expr(value), _name(name))));
            }
            foreach (var value in (data["star_kwargs"] || new List<dynamic>()))
            {
                parts.Add(("..." + em.expr(value)));
            }
            return string.Join(", ", parts);
        #endif
            throw new System.NotImplementedException("bulk build: _call_args");
        }

        /// Whether a source type spelling denotes an array-like value.
        public static bool _name_is_list(object text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var raw = (((text != null)) ? (text) : ("")).ToString().Trim().ToLower();
            return (((((/* membership helper: _LIST_TYPE_NAMES */ false) || raw.EndsWith("[]")) || raw.StartsWith("list<")) || raw.StartsWith("array<")) || raw.StartsWith("vec<"));
        #endif
            throw new System.NotImplementedException("bulk build: _name_is_list");
        }

        /// Map an IR type to the only two kinds print() needs to special-case.
        public static string _print_kind_of_type(dynamic vtype, dynamic class_names)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            vtype = _canonical(vtype);
            if (vtype == null)
            {
                return null;
            }
            if (((getattr(vtype, "kind", "") || "")).ToString().ToLower() == "duck")
            {
                return null;
            }
            var raw = (((vtype.name || vtype.original) || "")).ToString().Trim();
            if (_name_is_list(raw))
            {
                return "list";
            }
            var @base = raw.ToLower().Replace("std::", "").Split("<")[0];
            if ((/* membership helper: _LIST_TYPE_NAMES */ false) || @base.EndsWith("[]"))
            {
                return "list";
            }
            if ((/* membership helper: class_names */ false) || (class_names.Select(c => (c).ToString().ToLower()).ToList().Contains(@base)))
            {
                return "class";
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _print_kind_of_type");
        }

        /// Collect the small set of facts needed to render print() arguments.
        public static PrintTypes build_print_types(object module)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var types = (getattr(module, "types", null) || new List<dynamic>());
            var ctx = new PrintTypes(types.Select(t => _mget(t, "name", "")).ToList());
            // def collect(body: Any, fn_name: Optional[str]=None) -> None:
            //     for st in body or []:
            //         skind = _mget(st, 'kind', None)
            //         if skind == 'var':
            //             name = str(_mget(st, 'name', '') or '')
            //             if name:
            //                 vtype = _mget(st, 'vtype', None)
            //                 if vtype is not None:
            //                     ctx.annotations[name] = vtype
            //                 if _mget(st, 'expr', None) is not None:
            //                     ctx.assigns[name] = _mget(st, 'expr')
            //         elif skind == 'assign':
            //             target = _mget(st, 'target', None)
            //             if isinstance(target, Expr) and getattr(target, 'kind', None) == 'ident':
            //                 name = str(_mget(target, 'value', None) or '')
            //                 if name:
            //                     ctx.assigns[name] = _mget(st, 'expr', None)
            //         elif skind == 'return' and fn_name and (_mget(st, 'expr', None) is not None):
            //             ctx.returns.setdefault(fn_name, []).append(_mget(st, 'expr'))
            //         for key in ('body', 'orelse'):
            //             nested = _mget(st, key, None)
            //             if nested:
            //                 collect(nested, fn_name)
            foreach (var fn in (getattr(module, "functions", null) || new List<dynamic>()))
            {
                var name = ((_mget(fn, "name", "") || "")).ToString();
                var rtype = _mget(fn, "return_type", null);
                if (name && (rtype != null))
                {
                    ctx.return_types[name] = rtype;
                }
                foreach (var param in (_mget(fn, "params", null) || new List<dynamic>()))
                {
                    var pname = ((_mget(param, "name", "") || "")).ToString();
                    var vtype = _mget(param, "vtype", null);
                    if (pname && (vtype != null))
                    {
                        ctx.annotations[pname] = vtype;
                    }
                }
                collect(_mget(fn, "body", null), name);
            }
            foreach (var decl in types)
            {
                foreach (var method in (_mget(decl, "methods", null) || new List<dynamic>()))
                {
                    foreach (var param in (_mget(method, "params", null) || new List<dynamic>()))
                    {
                        pname = ((_mget(param, "name", "") || "")).ToString();
                        vtype = _mget(param, "vtype", null);
                        if (pname && (vtype != null))
                        {
                            ctx.annotations[pname] = vtype;
                        }
                    }
                    collect(_mget(method, "body", null), null);
                }
            }
            return ctx;
        #endif
            throw new System.NotImplementedException("bulk build: build_print_types");
        }

        /// Render print arguments with Python-compatible array/object formatting.
        public static string _emit_print_args(object em, List<dynamic> args)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var ctx = getattr(em, "print_types", null);
            List<string> parts = new List<string>();
            foreach (var arg in (args || new List<dynamic>()))
            {
                var text = em.expr(arg);
                var found = ((ctx != null)) ? (ctx.kind(arg)) : (null);
                if (found == "list")
                {
                    parts.Add(("\"[\" + %s.join(\", \") + \"]\"" % _safe_target(text)));
                } else {
                    if (found == "class")
                    {
                        parts.Add(("String(%s)" % text));
                    } else {
                        parts.Add(text);
                    }
                }
            }
            // Python's print() separates positional arguments with a single space,
            // which is also what console.log() does for multiple arguments.
            return string.Join(", ", parts);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_print_args");
        }

        /// Print call arguments; keep the legacy kwargs passthrough untouched.
        public static string _print_args(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            if (data["kwargs"] || data["star_kwargs"])
            {
                return _call_args(em, e);
            }
            return _emit_print_args(em, list((e.args || new List<dynamic>())));
        #endif
            throw new System.NotImplementedException("bulk build: _print_args");
        }

        /// Render a comprehension as ``iter.filter(...).map(...)`` (optionally reduce).
        public static string _comp_chain(object em, Dictionary<string, object> data, bool reduce = false)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var var = _name((data["var"] || "x"));
            var node = em.expr(data["iter"]);
            var filt = data["filter"];
            if (filt != null)
            {
                node = (node + (".filter(%s => %s)" % (var, em.expr(filt))));
            }
            var elt = em.expr(data["elt"]);
            node = (node + (".map(%s => %s)" % (var, elt)));
            if (reduce)
            {
                node = (node + ".reduce((a, b) => a + b, 0)");
            }
            return node;
        #endif
            throw new System.NotImplementedException("bulk build: _comp_chain");
        }

        /// Emit *e* with one identifier replaced (used for sort key comparators).
        public static string _emit_with_ident_override(object em, dynamic e, object name, string replacement)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var old = getattr(em, "_ident_override", null);
            var cur = dict((old || new Dictionary<dynamic, dynamic>()));
            cur[(name).ToString()] = replacement;
            em._ident_override = cur;
            try
            {
                return em.expr(e);
            }
            finally
            {
                em._ident_override = old;
            }
        #endif
            throw new System.NotImplementedException("bulk build: _emit_with_ident_override");
        }

        /// An f-string replacement field; conversions without a TS equivalent fade away.
        public static string _interp_expr(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if ((((isinstance(e, dynamic) && (e.kind == "builtin")) && (e.target == null)) && (System.Linq.Enumerable.Contains<object>(new object[] { "repr", "ascii" }, e.value))) && ((e.args || new List<dynamic>()).Count == 1))  // cross-module type(s): Expr
            {
                return em.expr(e.args[0]);
            }
            return em.expr(e);
        #endif
            throw new System.NotImplementedException("bulk build: _interp_expr");
        }

        // ---------------------------------------------------------------------------
        // expression handlers
        // ---------------------------------------------------------------------------
        public static string _emit_literal(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _literal(e.value);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_literal");
        }

        public static string _emit_ident(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((e.value != null)) ? ((e.value).ToString()) : ("");
            var @override = (getattr(em, "_ident_override", null) || new Dictionary<dynamic, dynamic>());
            if (/* membership helper: @override */ false)
            {
                return @override[name];
            }
            var receiver = getattr(em, "receiver", "");
            if (receiver && (name == receiver))
            {
                return "this";
            }
            return _name(e.value);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_ident");
        }

        public static string _emit_binary(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var op = e.op;
            if ((System.Linq.Enumerable.Contains<object>(new object[] { "in", "not in" }, op)) && _is_dict_expr(em, e.right))
            {
                return _emit_dict_contains(em, e, negate: (op == "not in"));
            }
            var left = em.expr(e.left);
            var right = em.expr(e.right);
            // match op:
            //     case '//':
            //         return 'Math.floor(%s / %s)' % (left, right)
            //     case _:
            //         return '%s %s %s' % (left, _OP_MAP.get(op, op), right)
        #endif
            throw new System.NotImplementedException("bulk build: _emit_binary");
        }

        public static string _emit_unary(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var right = em.expr(e.right);
            var op = e.op;
            // match op:
            //     case 'not' | '!' | 'is not':
            //         return '!' + right
            //     case 'await' | 'async':
            //         return op + ' ' + right
            //     case _:
            //         return str(op) + right
        #endif
            throw new System.NotImplementedException("bulk build: _emit_unary");
        }

        public static string _emit_call(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = e.target;
            var is_print = (((target != null) && (target.kind == "ident")) && ((target.value).ToString().Trim() == "print"));
            if (is_print)
            {
                return ("console.log(%s)" % _print_args(em, e));
            }
            var args = _call_args(em, e);
            if (((target != null) && (target.kind == "ident")) && (/* membership helper: getattr(em, "class_names", new ValueTuple<dynamic>()) */ false))
            {
                return ("new %s(%s)" % (_name(target.value), args));
            }
            if (((target != null) && (target.kind == "ident")) && (System.Linq.Enumerable.Contains<object>(new object[] { "min", "max" }, (target.value).ToString().Trim())))
            {
                // Handles IR from other frontends that keeps min/max as plain calls.
                return ("Math.%s(%s)" % ((target.value).ToString().Trim(), args));
            }
            return ("%s(%s)" % (em.expr(target), args));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_call");
        }

        public static string _emit_field(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ("%s.%s" % (em.expr(e.target), _field_name(e.value)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_field");
        }

        public static string _emit_index(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var idx = string.Join(", ", (e.args || new List<dynamic>()).Select(a => em.expr(a)));
            return ("%s[%s]" % (em.expr(e.target), idx));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_index");
        }

        public static string _emit_new(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (_is_dict_new(e))
            {
                return _emit_dict_literal(em, e);
            }
            var vtype = vibeir.parse_type((e.value).ToString());
            var cls = _constructor(vtype, e.value);
            var args = string.Join(", ", (e.args || new List<dynamic>()).Select(a => em.expr(a)));
            return ("new %s(%s)" % (this, args));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_new");
        }

        public static string _emit_cast(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ("(%s as %s)" % (em.expr(e.right), em.type_text(e.vtype)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_cast");
        }

        public static string _emit_raw(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return e.raw;
        #endif
            throw new System.NotImplementedException("bulk build: _emit_raw");
        }

        /// Render as a JS template literal, escaping text and interpolating exprs.
        public static string _emit_fstring(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = ((e.data || new Dictionary<dynamic, dynamic>())["parts"] || new List<dynamic>());
            var @out = new List<string> { "`" };
            foreach (var part in parts)
            {
                try
                {
                    (tag, payload) = (part[0], part[1]);
                }
                catch (Exception e) when (e is (TypeError, IndexError, KeyError))
                {
                    continue;
                }
                if ((tag).ToString() == "text")
                {
                    @out.Add(_template_text(payload));
                } else {
                    @out.Add((("${" + _interp_expr(em, payload)) + "}"));
                }
            }
            @out.Add("`");
            return string.Join("", @out);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_fstring");
        }

        public static string _emit_conditional(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            return ("(%s) ? (%s) : (%s)" % (em.expr(e.cond), em.expr(data["then"]), em.expr(data["else"])));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_conditional");
        }

        public static string _emit_comprehension(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _comp_chain(em, (e.data || new Dictionary<dynamic, dynamic>()), reduce: false);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_comprehension");
        }

        public static string _emit_lambda(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            var defaults = (data["defaults"] || new Dictionary<dynamic, dynamic>());
            var pieces = new List<dynamic>();
            foreach (var raw in (data["params"] || new List<dynamic>()))
            {
                var text = _param_name(raw);
                var @default = defaults[(raw).ToString()];
                if (@default == null)
                {
                    @default = defaults[_param_name(raw)];
                }
                if (@default != null)
                {
                    text = (text + (" = " + em.expr(@default)));
                }
                pieces.Add(text);
            }
            return ("(%s) => %s" % (string.Join(", ", pieces), em.expr(data["body"])));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_lambda");
        }

        public static string _emit_sorted(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = list((e.args || new List<dynamic>()));
            if (args.Count == 0)
            {
                return "[]";
            }
            var arr = em.expr(args[0]);
            var key = ((e.data || new Dictionary<dynamic, dynamic>())["kwargs"] || new Dictionary<dynamic, dynamic>())["key"];
            if (isinstance(key, dynamic) && (key.kind == "lambda"))  // cross-module type(s): Expr
            {
                var kdata = (key.data || new Dictionary<dynamic, dynamic>());
                var @params = (kdata["params"] || new List<dynamic>());
                var param = (@params) ? (@params[0]) : ("x");
                var body = kdata["body"];
                var left = _emit_with_ident_override(em, body, param, "a");
                var right = _emit_with_ident_override(em, body, param, "b");
                return ("%s.sort((a, b) => %s - %s)" % (arr, left, right));
            }
            return ("%s.sort()" % arr);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_sorted");
        }

        public static string _emit_sum(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = list((e.args || new List<dynamic>()));
            if (args.Count == 0)
            {
                return "0";
            }
            var arg = args[0];
            if (isinstance(arg, dynamic) && (arg.kind == "comprehension"))  // cross-module type(s): Expr
            {
                return _comp_chain(em, (arg.data || new Dictionary<dynamic, dynamic>()), reduce: true);
            }
            return ("%s.reduce((a, b) => a + b, 0)" % em.expr(arg));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_sum");
        }

        /// Python ``min`` / ``max`` -> ``Math.min`` / ``Math.max``.
        /// 
        /// A single iterable argument is spread (arrays and generator/list
        /// comprehensions alike); a ``key=`` function is applied through a ``reduce``
        /// so the original element, not its key, is returned.
        public static string _emit_minmax(object em, dynamic e, string func)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = list((e.args || new List<dynamic>()));
            var kwargs = ((e.data || new Dictionary<dynamic, dynamic>())["kwargs"] || new Dictionary<dynamic, dynamic>());
            var key = kwargs["key"];
            var @default = kwargs["default"];
            var cmp_op = ((func == "Math.min")) ? ("<") : (">");
            if (args.Count == 1)
            {
                var arg = args[0];
                if (isinstance(arg, dynamic) && (arg.kind == "comprehension"))  // cross-module type(s): Expr
                {
                    var text = _comp_chain(em, (arg.data || new Dictionary<dynamic, dynamic>()));
                } else {
                    text = em.expr(arg);
                }
                {
                    var left = null;
                    var right = null;
                    var kfun = null;
                }
                if (isinstance(key, dynamic) && (key.kind == "lambda"))  // cross-module type(s): Expr
                {
                    var kdata = (key.data || new Dictionary<dynamic, dynamic>());
                    var @params = (kdata["params"] || new List<dynamic>());
                    var param = (@params) ? (@params[0]) : ("x");
                    var body = kdata["body"];
                    left = _emit_with_ident_override(em, body, param, "a");
                    right = _emit_with_ident_override(em, body, param, "b");
                } else {
                    if (key != null)
                    {
                        kfun = _safe_target(em.expr(key));
                    }
                }
                // def reduce_over(array_text: str) -> str:
                //     if left is not None:
                //         return '%s.reduce((a, b) => (%s) %s (%s) ? a : b)' % (array_text, left, cmp_op, right)
                //     if kfun is not None:
                //         return '%s.reduce((a, b) => %s(a) %s %s(b) ? a : b)' % (array_text, kfun, cmp_op, kfun)
                //     return '%s(...%s)' % (func, array_text)
                if (@default != null)
                {
                    // ``min(items, default=d)``: evaluate the iterable only once.
                    return ("((__vibe_items) => __vibe_items.length ? (%s) : %s)(%s)" % (reduce_over("__vibe_items"), em.expr(@default), _safe_target(text)));
                }
                return reduce_over(_safe_target(text));
            }
            return ("%s(%s)" % (func, string.Join(", ", args.Select(a => em.expr(a)))));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_minmax");
        }

        public static string _emit_builtin(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((e.value || "")).ToString();
            if (e.target != null)
            {
                if ((name == "get") && _is_dict_expr(em, e.target))
                {
                    return _emit_dict_get(em, e);
                }
                var method = Program._BUILTIN_METHOD_MAP[name];
                return ("%s.%s(%s)" % (em.expr(e.target), method, _call_args(em, e)));
            }
            var args = list((e.args || new List<dynamic>()));
            if (name == "dict")
            {
                var kwargs = ((e.data || new Dictionary<dynamic, dynamic>())["kwargs"] || new Dictionary<dynamic, dynamic>());
                if (args.Count == 0 && !kwargs)
                {
                    return "{}";
                }
                var pieces = kwargs.Select(k_v => ("%s: %s" % (_string(k), em.expr(v)))).ToList();
                if (args)
                {
                    pieces.Insert(0, ("...%s" % _safe_target(em.expr(args[0]))));
                }
                return (("{" + string.Join(", ", pieces)) + "}");
            }
            if (name == "min")
            {
                return _emit_minmax(em, e, "Math.min");
            }
            if (name == "max")
            {
                return _emit_minmax(em, e, "Math.max");
            }
            if (name == "print")
            {
                return ("console.log(%s)" % _print_args(em, e));
            }
            if (name == "len")
            {
                if (args && _is_dict_expr(em, args[0]))
                {
                    return ("Object.keys(%s).length" % _safe_target(em.expr(args[0])));
                }
                return ("(%s).length" % (args) ? (em.expr(args[0])) : ("[]"));
            }
            if (name == "sum")
            {
                return _emit_sum(em, e);
            }
            if (name == "sorted")
            {
                return _emit_sorted(em, e);
            }
            if (name == "str")
            {
                return ("String(%s)" % string.Join(", ", args.Select(a => em.expr(a))));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "repr", "ascii" }, name))
            {
                return (args) ? (em.expr(args[0])) : ("null");
            }
            return ("%s(%s)" % (_name(name), _call_args(em, e)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_builtin");
        }

        /// Combine ``in`` / ``typeof`` tests for every required structural member.
        public static string _structural_check(string target, List<object> members)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> checks = new List<string>();
            foreach (var member in (members || new List<dynamic>()))
            {
                var name = _member_name(member);
                if (name.Length == 0)
                {
                    continue;
                }
                checks.Add(("%s in %s" % (_string(name), _safe_target(target))));
                if (_member_is_method(member))
                {
                    checks.Add(("typeof %s.%s === %s" % (("(%s as any)" % _safe_target(target)), _field_name(name), _string("function"))));
                }
            }
            if (!checks)
            {
                return "";
            }
            return (("(" + string.Join(" && ", checks)) + ")");
        #endif
            throw new System.NotImplementedException("bulk build: _structural_check");
        }

        /// Resolve the members required by an ``isinstance`` / ``duck`` test.
        public static List<object> _typecheck_members(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            if (((e.value || "")).ToString().Trim().ToLower() == "duck")
            {
                return list((data["members"] || new List<dynamic>()));
            }
            var @ref = data["type"];
            if (isinstance(@ref, str))
            {
                var protocols = (getattr(em, "protocol_members_map", null) || new Dictionary<dynamic, dynamic>());
                return list((protocols[@ref] || new List<dynamic>()));
            }
            // A VType dict (after JSON round-trip) or a live VType instance.
            return list((_mget(@ref, "members", null) || new List<dynamic>()));
        #endif
            throw new System.NotImplementedException("bulk build: _typecheck_members");
        }

        /// Emit a structural test without leaking Python ``hasattr``/``isinstance``.
        public static string _emit_typecheck(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var op = ((e.value || "")).ToString().Trim().ToLower();
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            if (e.target == null)
            {
                return "false";
            }
            var target = em.expr(e.target);
            if (op == "hasattr")
            {
                var name = ((data["name"] || "")).ToString().Trim();
                return (name) ? (("%s in %s" % (_string(name), _safe_target(target)))) : ("false");
            }
            var check = _structural_check(target, _typecheck_members(em, e));
            if (check)
            {
                return check;
            }
            // No member information: fall back to a valid, readable object check.
            var safe = _safe_target(target);
            if (op == "isinstance")
            {
                var @ref = data["type"];
                var ref_name = (isinstance(@ref, str)) ? (@ref) : (((_mget(@ref, "name", "") || "")).ToString());
                if (ref_name && (/* membership helper: getattr(em, "class_names", new ValueTuple<dynamic>()) */ false))
                {
                    return ("(%s instanceof %s)" % (safe, _name(ref_name)));
                }
                if (ref_name)
                {
                    return ("(%s !== null && typeof %s === %s) /* structural check for %s */" % (target, safe, _string("object"), _name(ref_name)));
                }
            }
            return ("(%s !== null && typeof %s === %s)" % (target, safe, _string("object")));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_typecheck");
        }

        /// Never crash on an unknown IR kind; keep the legacy best-effort output.
        public static string _fallback(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((e.value != null)) ? (_literal(e.value)) : ((e.raw).ToString());
        #endif
            throw new System.NotImplementedException("bulk build: _fallback");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try  // normal import when the project root is on sys.path
            {
            }
            catch (Exception e) when (e is ImportError)
            {
                sys.path.Insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));  // e.g. when the file is run directly
            }
            // Strict / reserved words that cannot be used as TS identifiers.
            var _IDENT_RE = re.compile("^[A-Za-z_$][A-Za-z0-9_$]*$");
            var _BRACKET_TYPE_RE = re.compile("^([A-Za-z_][A-Za-z0-9_]*)\\s*\\[(.+)\\]$");
            // Operators that differ between the IR / Python-like sources and TypeScript.
            // Only a bare identifier (or a dotted chain of them) can be reused verbatim as
            // the receiver of ``in`` / ``as any`` checks; anything else needs parentheses.
            var _ATOMIC_RE = re.compile("^[A-Za-z_$][A-Za-z0-9_$]*(?:\\.[A-Za-z_$][A-Za-z0-9_$]*)*$");
            // ---------------------------------------------------------------------------
            // print() rendering
            // ---------------------------------------------------------------------------
            // Python's ``print(x)`` and JS's ``console.log(x)`` disagree on two common
            // values: arrays are shown with spaces inside the brackets, and objects use
            // their custom ``__str__`` in Python.  Requests around this are deliberately
            // narrow: literals, numbers and strings keep their existing byte-identical
            // rendering; only values inferred to be arrays or class instances get a
            // Python-style conversion.
            var _LIST_TYPE_NAMES = frozenset(("list", "vec", "array", "slice", "set", "hashset", "tuple"));
            // Method-style builtins with a direct TypeScript spelling.  Anything not
            // listed falls back to ``receiver.name(args)``.
            var EXPR_HANDLERS = new Dictionary<string, dynamic> { {"literal", _emit_literal}, {"ident", _emit_ident}, {"binary", _emit_binary}, {"unary", _emit_unary}, {"call", _emit_call}, {"field", _emit_field}, {"index", _emit_index}, {"new", _emit_new}, {"cast", _emit_cast}, {"raw", _emit_raw}, {"fstring", _emit_fstring}, {"conditional", _emit_conditional}, {"comprehension", _emit_comprehension}, {"lambda", _emit_lambda}, {"builtin", _emit_builtin}, {"typecheck", _emit_typecheck} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

