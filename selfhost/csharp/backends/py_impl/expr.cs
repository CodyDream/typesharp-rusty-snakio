/// Expression emission for the Python backend (VibeIR -> Python).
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
namespace expr_e32074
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


    /// Expression-dispatch half of the shared emitter.
    public class ExprMixin
    {
        public string expr(dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (e == null)
            {
                return "None";
            }
            return EXPR_HANDLERS[e.kind](this, e);
        #endif
            throw new System.NotImplementedException("bulk build: expr");
        }
    }

    public static partial class Program
    {
        // original module constant _PY_KEYWORDS = new HashSet<string> { "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class", "continue", "def", "del", "elif", "else", "except", "finally", "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try", "while", "with", "yield", "match", "case" }
        public static readonly dynamic _PY_KEYWORDS = null;
        // original module constant _BOOL_OPS = new Dictionary<string, string> { {"&&", "and"}, {"||", "or"} }
        public static readonly dynamic _BOOL_OPS = null;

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

        /// Keep the original name; sanitize only when invalid or reserved.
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
            if (text.Contains("."))  // qualified name such as ``console.log`` / ``Math.PI``
            {
                return string.Join(".", text.Split(".").Select(part => _name(part)));
            }
            if (_IDENT_RE.match(text) && !(Program._PY_KEYWORDS.Contains(text)))
            {
                return text;
            }
            var cleaned = re.sub("[^A-Za-z0-9_]", "_", text);
            if (!cleaned || cleaned[0].isdigit())
            {
                cleaned = ("_" + cleaned);
            }
            if (Program._PY_KEYWORDS.Contains(cleaned))
            {
                cleaned = (cleaned + "_");
            }
            return cleaned;
        #endif
            throw new System.NotImplementedException("bulk build: _name");
        }

        /// Double-quoted string, escaping backslash, quote and control chars.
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
                return "None";
            }
            if (isinstance(value, @bool))
            {
                return (value) ? ("True") : ("False");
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

        /// Member name from a `Member` object or its ``asdict()`` mapping.
        public static string _member_name(object member)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(member, dict))
            {
                return ((member["name"] || "")).ToString();
            }
            return ((getattr(member, "name", "") || "")).ToString();
        #endif
            throw new System.NotImplementedException("bulk build: _member_name");
        }

        /// Read an IR attribute from a dataclass node or an ``asdict()`` mapping.
        public static object _ir_get(object node, string key, object @default = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(node, dict))
            {
                return node[key];
            }
            return getattr(node, key, @default);
        #endif
            throw new System.NotImplementedException("bulk build: _ir_get");
        }

        /// Whether *node* is a structural ``Member`` rather than Function/Param.
        /// 
        /// Protocol attribute members may be stored in ``TypeDecl.members``, in
        /// ``TypeDecl.fields`` or mixed into ``TypeDecl.methods`` depending on the
        /// frontend version.  ``Member`` always exposes ``is_method``/``vtype``;
        /// ``Function`` and ``Param`` do not (a ``Param`` has ``default`` instead).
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

        /// Yield every structural Member stored on a type declaration.
        /// 
        /// Both the old IR (members folded into ``fields`` / ``methods``) and the
        /// newer IR (a dedicated ``members`` list) are supported; each node is
        /// yielded at most once.
        public static void _iter_decl_members(object decl)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var seen = set();
            foreach (var container in ("fields", "members", "methods"))
            {
                foreach (var item in (_ir_get(decl, container, null) || new List<dynamic>()))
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

        /// Build ``(by_name, by_members)`` lookup tables for declared protocols.
        /// 
        /// ``by_name`` maps a protocol's Python class name to its member-name set;
        /// ``by_members`` maps that set back to the name.  A duck ``VType`` (which may
        /// only carry member names, e.g. an inferred parameter) can then be annotated
        /// with the real protocol class instead of ``Any``.
        public static ValueTuple _protocol_tables(object module)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            Dictionary<string, object> by_name = new Dictionary<string, object>();
            Dictionary<string, object> by_members = new Dictionary<string, object>();
            foreach (var decl in (getattr(module, "types", null) || new List<dynamic>()))
            {
                if (((getattr(decl, "kind", "") || "")).ToString().ToLower() != "protocol")
                {
                    continue;
                }
                var name = _name(getattr(decl, "name", ""));
                if (name.Length == 0)
                {
                    continue;
                }
                var names = set(((getattr(decl, "methods", null) || new List<dynamic>()).Where(m => getattr(m, "name", null)).Select(m => _name(m.name)).ToList() + (getattr(decl, "fields", null) || new List<dynamic>()).Where(f => getattr(f, "name", null)).Select(f => _name(f.name)).ToList()));
                // Newer frontends may carry structural attribute members in a
                // dedicated ``members`` list instead of (or alongside) ``fields``.
                names.UnionWith(_iter_decl_members(decl).Select(item => _member_name(item)).Where(m => m).Select(m => _name(m)));
                names = frozenset(names);
                by_name.setdefault(name, names);
                if (names)
                {
                    by_members.setdefault(names, name);
                }
            }
            return (by_name, by_members);
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_tables");
        }

        /// Protocol class name matching *vtype*, or ``None`` when unknown.
        public static string _resolve_protocol(dynamic vtype, ValueTuple protocols)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!protocols)
            {
                return null;
            }
            (by_name, by_members) = protocols;
            var name = _name(vtype.name);
            if ((name && (name.ToLower() != "any")) && (/* membership helper: by_name */ false))
            {
                return name;
            }
            var members = frozenset((vtype.members || new List<dynamic>()).Select(m => _name(_member_name(m))));
            if (members)
            {
                return by_members[members];
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _resolve_protocol");
        }

        /// Map a canonical VType to Python annotation syntax.
        /// 
        /// Nominal types keep their original behaviour; ``dynamic`` becomes ``Any``
        /// and ``duck`` becomes the matching protocol name (or ``Any`` when no protocol
        /// with those members is declared).
        public static string _type(dynamic vtype, object protocols = null)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            vtype = _canonical(vtype);
            if (vtype == null)
            {
                return "Any";
            }
            var kind = ((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower();
            if (kind == "dynamic")
            {
                return "Any";
            }
            if (kind == "duck")
            {
                return (_resolve_protocol(vtype, protocols) || "Any");
            }
            var name = ((vtype.name || vtype.original) || "any").Trim();
            var @base = name.ToLower();
            var args = vtype.args.Where(a => a != null).Select(a => a).ToList();
            // match base:
            //     case 'void' | 'unit' | 'none' | '()':
            //         return 'None'
            //     case 'bool' | 'boolean':
            //         return 'bool'
            //     case 'int' | 'integer' | 'i8' | 'i16' | 'i32' | 'i64' | 'isize' | 'uint' | 'u8' | 'u16' | 'u32' | 'u64' | 'long' | 'short' | 'sbyte':
            //         return 'int'
            //     case 'float' | 'double' | 'f32' | 'f64' | 'decimal' | 'number':
            //         return 'float'
            //     case 'str' | 'string' | '&str' | 'char' | 'char*' | 'string_view':
            //         return 'str'
            //     case 'any' | 'object' | 'dynamic':
            //         return 'Any'
            //     case 'list' | 'vec' | 'array' | 'slice' | 'set' | 'hashset':
            //         return 'list[%s]' % (_type(args[0]) if args else 'Any')
            //     case 'dict' | 'map' | 'hashmap' | 'dictionary':
            //         key = _type(args[0]) if args else 'str'
            //         val = _type(args[1]) if len(args) > 1 else 'Any'
            //         return 'dict[%s, %s]' % (key, val)
            //     case _:
            //         if args:
            //             return '%s[%s]' % (name, ', '.join((_type(a) for a in args)))
            //         return name
        #endif
            throw new System.NotImplementedException("bulk build: _type");
        }

        public static bool _type_needs_any(dynamic vtype, object protocols = null)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            vtype = _canonical(vtype);
            if (vtype == null)
            {
                return false;
            }
            var kind = ((getattr(vtype, "kind", "nominal") || "nominal")).ToString().ToLower();
            if (kind == "dynamic")
            {
                return true;
            }
            if (kind == "duck")
            {
                return (_type(vtype, protocols) == "Any");
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "any", "object", "dynamic" }, (vtype.name || "").ToLower()))
            {
                return true;
            }
            return (vtype.args || new List<dynamic>()).Select(a => _type_needs_any(a, protocols)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _type_needs_any");
        }

        /// ``_type`` using the protocol table attached to the active emitter.
        public static string _annotate(object em, dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _type(vtype, getattr(em, "protocols", null));
        #endif
            throw new System.NotImplementedException("bulk build: _annotate");
        }

        /// Parameter spelling, preserving a leading ``*`` / ``**`` marker.
        public static string _param_name(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (((name != null)) ? (name) : ("")).ToString().Trim();
            if (text.StartsWith("**"))
            {
                return ("**" + _name(text[/* 2: */ null]));
            }
            if (text.StartsWith("*"))
            {
                return ("*" + _name(text[/* 1: */ null]));
            }
            return _name(text);
        #endif
            throw new System.NotImplementedException("bulk build: _param_name");
        }

        /// Escape a literal f-string chunk for the chosen quote character.
        public static string _fstring_text(object text, string delimiter)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @out = (text).ToString();
            @out = @out.Replace("\\", "\\\\");
            @out = @out.Replace(delimiter, ("\\" + delimiter));
            @out = @out.Replace("{", "{{").Replace("}", "}}");
            @out = @out.Replace("\r", "\\r").Replace("\n", "\\n").Replace("\t", "\\t");
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _fstring_text");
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
            return _name(e.value);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_ident");
        }

        /// Whether *e* contains a typecheck expression (below any nesting).
        public static bool _has_typecheck(dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (e == null)
            {
                return false;
            }
            if (e.kind == "typecheck")
            {
                return true;
            }
            return ("left", "right", "cond", "target").Select(attr => _has_typecheck(getattr(e, attr, null))).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _has_typecheck");
        }

        public static string _emit_binary(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // Structural tests are emitted as native Python, so a boolean operator
            // combined with one must also use Python's spelling or the result cannot
            // be parsed.  Other programs keep the legacy byte-for-byte output.
            var op = (e.op).ToString();
            if ((Program._BOOL_OPS.ContainsKey(op)) && (_has_typecheck(e.left) || _has_typecheck(e.right)))
            {
                op = Program._BOOL_OPS[op];
            }
            return ("%s %s %s" % (em.expr(e.left), op, em.expr(e.right)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_binary");
        }

        public static string _emit_unary(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var right = em.expr(e.right);
            // match e.op:
            //     case '!' | 'not':
            //         return 'not ' + right
            //     case _:
            //         return str(e.op) + right
        #endif
            throw new System.NotImplementedException("bulk build: _emit_unary");
        }

        /// Positional args plus ``name=value`` / ``**mapping`` from ``data``.
        public static string _call_args(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = (e.args || new List<dynamic>()).Select(a => em.expr(a)).ToList();
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            foreach (var name_value in (data["kwargs"] || new Dictionary<dynamic, dynamic>()))
            {
                parts.Add(("%s = %s" % (_name(name), em.expr(value))));
            }
            foreach (var value in (data["star_kwargs"] || new List<dynamic>()))
            {
                parts.Add(("**" + em.expr(value)));
            }
            // Legacy raw ``name=value`` entries in ``args`` are already emitted by
            // _emit_raw, so they keep working without any special casing here.
            return string.Join(", ", parts);
        #endif
            throw new System.NotImplementedException("bulk build: _call_args");
        }

        public static string _emit_call(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = e.target;
            var is_print = (((target != null) && (target.kind == "ident")) && ((target.value).ToString().Trim() == "print"));
            var args = _call_args(em, e);
            if (is_print)
            {
                return ("print(%s)" % args);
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
            return ("%s.%s" % (em.expr(e.target), e.value));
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
            var vtype = _canonical(vibeir.parse_type((e.value).ToString()));
            var args = (e.args || new List<dynamic>()).Select(a => em.expr(a)).ToList();
            var canonical = (vtype) ? ((vtype.name || "").ToLower()) : (((e.value || "")).ToString().Trim().ToLower());
            if (/* membership helper: _LIST_TYPES */ false)
            {
                return (("[" + string.Join(", ", args)) + "]");
            }
            if (/* membership helper: _DICT_TYPES */ false)
            {
                return (("{" + string.Join(", ", args)) + "}");
            }
            if (/* membership helper: _SET_TYPES */ false)
            {
                // ``{}`` is an empty dict in Python, so an empty set needs the call.
                return (args) ? ((("{" + string.Join(", ", args)) + "}")) : ("set()");
            }
            if (/* membership helper: _TUPLE_TYPES */ false)
            {
                // A one-element tuple needs its trailing comma to stay a tuple.
                return ((args.Count == 1)) ? ((("(" + args[0]) + ",)")) : ((("(" + string.Join(", ", args)) + ")"));
            }
            var cls = (vtype) ? (_type(vtype)) : (_name(e.value));
            return ("%s(%s)" % (this, string.Join(", ", args)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_new");
        }

        public static string _emit_cast(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ("%s  # cast: %s" % (em.expr(e.right), _annotate(em, e.vtype)));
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

        /// Rebuild a Python f-string from its neutral ``parts`` payload.
        public static string _emit_fstring(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            var parts = (data["parts"] || new List<dynamic>());
            var specs = (data["format_specs"] || new Dictionary<dynamic, dynamic>());
            List<ValueTuple> rendered = new List<ValueTuple>();  // (is_text, content)
            foreach (var idx_part in enumerate(parts))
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
                    rendered.Add((true, (payload).ToString()));
                    // "expr" (and any unknown tag is treated as an expression)
                } else {
                    var inner = em.expr(payload);
                    var spec = specs[idx];
                    if (spec)
                    {
                        inner = (inner + (":" + (spec).ToString()));
                    }
                    rendered.Add((false, inner));
                }
            }
            // Prefer double quotes; switch to single quotes when an interpolated
            // expression itself contains a double quote (e.g. a nested f-string).
            var delimiter = "\"";
            foreach (var is_text_content in rendered)
            {
                if (!is_text && (/* membership helper: content */ false))
                {
                    delimiter = "'";
                    break;
                }
            }
            var @out = new List<string> { ("f" + delimiter) };
            foreach (var is_text_content in rendered)
            {
                if (is_text)
                {
                    @out.Add(_fstring_text(content, delimiter));
                } else {
                    @out.Add((("{" + content) + "}"));
                }
            }
            @out.Add(delimiter);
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
            var then = em.expr(data["then"]);
            var other = em.expr(data["else"]);
            return ("(%s) if (%s) else (%s)" % (then, em.expr(e.cond), other));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_conditional");
        }

        /// Render the ``for``/``if`` clauses of a comprehension in Python order.
        public static List<string> _comprehension_clauses(object em, Dictionary<string, object> data)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var var = _param_name((data["var"] || "x"));
            var clauses = new List<dynamic> { ("for %s in %s" % (var, em.expr(data["iter"]))) };
            var filt = data["filter"];
            if (filt != null)
            {
                clauses.Add(("if %s" % em.expr(filt)));
            }
            foreach (var extra in (data["generators"] || new List<dynamic>()))
            {
                if (!isinstance(extra, dict))
                {
                    continue;
                }
                clauses.Add(("for %s in %s" % (_param_name((extra["var"] || "x")), em.expr(extra["iter"]))));
                foreach (var cond in (extra["ifs"] || new List<dynamic>()))
                {
                    clauses.Add(("if %s" % em.expr(cond)));
                }
            }
            return clauses;
        #endif
            throw new System.NotImplementedException("bulk build: _comprehension_clauses");
        }

        public static string _emit_comprehension(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            var elt = em.expr(data["elt"]);
            var body = string.Join(" ", _comprehension_clauses(em, data));
            if (data["kind"] == "set")
            {
                (opener, closer) = ("{", "}");
                // list comprehension (default)
            } else {
                if (data["generator"])
                {
                    (opener, closer) = ("(", ")");
                } else {
                    (opener, closer) = ("[", "]");
                }
            }
            return ("%s%s %s%s" % (opener, elt, body, closer));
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
            return ("lambda %s: %s" % (string.Join(", ", pieces), em.expr(data["body"])));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_lambda");
        }

        /// Builtins are ordinary calls in Python: ``f(args)`` / ``obj.m(args)``.
        public static string _emit_builtin(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = _name(e.value);
            var inner = _call_args(em, e);
            if (e.target != null)
            {
                return ("%s.%s(%s)" % (em.expr(e.target), _name(e.value), inner));
            }
            return ("%s(%s)" % (name, inner));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_builtin");
        }

        /// Accept a ``VType``, its ``asdict()`` mapping, or a type-name string.
        public static dynamic _as_vtype(object value)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(value, dynamic))  // cross-module type(s): VType
            {
                return value;
            }
            if (isinstance(value, dict))
            {
                var members = new List<dynamic>();
                foreach (var raw in (value["members"] || new List<dynamic>()))
                {
                    if (isinstance(raw, dict))
                    {
                        members.Add(vibeir.dynamic(/* name */ ((raw["name"] || "")).ToString()));  // cross-module type(s): Member
                    } else {
                        if (isinstance(raw, vibeir.dynamic))  // cross-module type(s): Member
                        {
                            members.Add(raw);
                        }
                    }
                }
                return dynamic(/* name */ ((value["name"] || "any")).ToString(), /* original */ ((value["original"] || "")).ToString(), /* kind */ ((value["kind"] || "nominal")).ToString(), /* members */ members);  // cross-module type(s): VType
            }
            if (isinstance(value, str))
            {
                return (vibeir.parse_type(value) || dynamic(value));  // cross-module type(s): VType
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _as_vtype");
        }

        /// ``[(name, is_method), ...]`` from a duck typecheck payload.
        public static List<ValueTuple> _typecheck_members(Dictionary<string, object> data)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<ValueTuple> @out = new List<ValueTuple>();
            foreach (var raw in (data["members"] || new List<dynamic>()))
            {
                var name = _member_name(raw);
                if (name.Length == 0)
                {
                    continue;
                }
                if (isinstance(raw, dict))
                {
                    var is_method = Convert.ToBoolean(raw["is_method"]);
                } else {
                    is_method = Convert.ToBoolean(getattr(raw, "is_method", false));
                }
                @out.Add((name, is_method));
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _typecheck_members");
        }

        /// Readable positive structural check built from ``hasattr``/``callable``.
        public static string _duck_check(object em, string target, List<ValueTuple> members)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> checks = new List<string>();
            foreach (var name_is_method in members)
            {
                var quoted = _string(name);
                checks.Add(("hasattr(%s, %s)" % (target, quoted)));
                if (is_method)
                {
                    checks.Add(("callable(getattr(%s, %s))" % (target, quoted)));
                }
            }
            if (!checks)
            {
                return "True";
            }
            return (("(" + string.Join(" and ", checks)) + ")");
        #endif
            throw new System.NotImplementedException("bulk build: _duck_check");
        }

        /// Emit a native Python structural test, never IR-internal syntax.
        public static string _emit_typecheck(object em, dynamic e)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (e.data || new Dictionary<dynamic, dynamic>());
            var target = em.expr(e.target);
            var op = ((e.value || "hasattr")).ToString().ToLower();
            if (op == "isinstance")
            {
                var raw = data["type"];
                var vtype = _as_vtype(raw);
                if ((vtype != null) && (System.Linq.Enumerable.Contains<object>(new object[] { "duck", "dynamic" }, (vtype.kind).ToString().ToLower())))
                {
                    var resolved = _annotate(em, vtype);
                    if (resolved != "Any")
                    {
                        return ("isinstance(%s, %s)" % (target, _name(resolved)));
                    }
                    if ((vtype.kind).ToString().ToLower() == "duck")
                    {
                        return _duck_check(em, target, _typecheck_members((isinstance(raw, dict)) ? (raw) : (new Dictionary<string, dynamic> { {"members", (getattr(raw, "members", null) || new List<dynamic>())} })));
                    }
                    return ("isinstance(%s, object)" % target);
                }
                if (vtype != null)
                {
                    var cls = _annotate(em, vtype);
                } else {
                    this = _name(raw);
                }
                // ``Any`` is not a usable isinstance() argument in Python.
                if (this == "Any")
                {
                    this = "object";
                }
                return ("isinstance(%s, %s)" % (target, this));
            }
            if (op == "duck")
            {
                return _duck_check(em, target, _typecheck_members(data));
            }
            // hasattr (and any unknown spelling falls back to the simplest test).
            return ("hasattr(%s, %s)" % (target, _string((data["name"] || ""))));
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
            // Names that cannot be used as Python identifiers / declarations.
            var _IDENT_RE = re.compile("^[A-Za-z_][A-Za-z0-9_]*$");
            var _BRACKET_TYPE_RE = re.compile("^([A-Za-z_][A-Za-z0-9_]*)\\s*\\[(.+)\\]$");
            // Canonical type names whose ``new`` nodes are collection *literals* rather
            // than ordinary constructor calls.  ``parse_type`` normalises the spelling
            // (Vec/Array/Slice -> list, Map/HashMap -> dict, ...), so checking the
            // canonical name covers every frontend spelling.  These must be emitted as
            // native Python literals: ``list[Any](1, 2)`` is a call to a generic alias and
            // raises ``TypeError`` at runtime, whereas ``[1, 2]`` is the intended value.
            var _LIST_TYPES = frozenset(("list"));
            var _DICT_TYPES = frozenset(("dict"));
            var _SET_TYPES = frozenset(("set", "hashset"));
            var _TUPLE_TYPES = frozenset(("tuple"));
            var EXPR_HANDLERS = new Dictionary<string, dynamic> { {"literal", _emit_literal}, {"ident", _emit_ident}, {"binary", _emit_binary}, {"unary", _emit_unary}, {"call", _emit_call}, {"field", _emit_field}, {"index", _emit_index}, {"new", _emit_new}, {"cast", _emit_cast}, {"raw", _emit_raw}, {"fstring", _emit_fstring}, {"conditional", _emit_conditional}, {"comprehension", _emit_comprehension}, {"lambda", _emit_lambda}, {"builtin", _emit_builtin}, {"typecheck", _emit_typecheck} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

