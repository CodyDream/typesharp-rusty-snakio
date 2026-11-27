/// Helpers for C++20 structural (duck) typing.
/// 
/// This module holds the small pieces shared by the declaration and expression
/// emitters: reading ``Member`` payloads (which may arrive as dataclasses *or* as
/// ``asdict()`` mappings), rendering requires-expressions and resolving protocol
/// names.  It deliberately imports only from :mod:`backends.cpp_impl` so the
/// sibling import graph stays acyclic.
using System;
using System.Linq;
using System.Collections.Generic;
// using INDENT;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using _map_type;  // Python import, not a C# namespace
namespace duck_f02370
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
        // Python __all__ = new List<string> { "_decl_members", "_duck_template_param", "_ensure_vtype", "_is_decl_member", "_is_duck", "_is_dynamic", "_iter_decl_members", "_m_get", "_member_names", "_member_reqs", "_members_from_type", "_protocol_name", "_requires_expr_inline", "_requires_lines", "_template_param_name" } (export metadata, not a C# member)

        // ---------------------------------------------------------------------------
        // Reading structural payloads (Member / VType may be dataclasses or dicts)
        // ---------------------------------------------------------------------------
        /// Read a field from a dataclass or an ``asdict()`` mapping.
        public static object _m_get(object obj, string key, object @default = null)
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
            throw new System.NotImplementedException("bulk build: _m_get");
        }

        /// Normalise a VType (or a serialized mapping) into a VType object.
        public static dynamic _ensure_vtype(object value)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (value == null)
            {
                return null;
            }
            if (isinstance(value, vibeir.dynamic))  // cross-module type(s): VType
            {
                return value;
            }
            if (isinstance(value, dict))
            {
                var args = (value["args"] || new List<dynamic>()).Select(a => _ensure_vtype(a)).ToList();
                return vibeir.dynamic(/* name */ ((value["name"] || "")).ToString(), /* original */ ((value["original"] || "")).ToString(), /* args */ args.Where(a => a != null).Select(a => a).ToList(), /* kind */ ((value["kind"] || "nominal")).ToString(), /* members */ list((value["members"] || new List<dynamic>())));  // cross-module type(s): VType
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _ensure_vtype");
        }

        public static bool _is_duck(object vtype)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_m_get(vtype, "kind", "nominal") == "duck");
        #endif
            throw new System.NotImplementedException("bulk build: _is_duck");
        }

        public static bool _is_dynamic(object vtype)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_m_get(vtype, "kind", "nominal") == "dynamic");
        #endif
            throw new System.NotImplementedException("bulk build: _is_dynamic");
        }

        /// Return a named protocol from a string/VType payload, else ``""``.
        /// 
        /// Inferred structural types are named ``"any"``; those are anonymous and
        /// must be expressed with an inline requires-expression instead.
        public static string _protocol_name(object value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(value, str))
            {
                var name = value.Trim().Trim("'\"");
                name = name.rsplit(".", 1)[-1];
                return ((System.Linq.Enumerable.Contains<object>(new object[] { "", "any" }, name.ToLower()))) ? ("") : (name);
            }
            var vtype = _ensure_vtype(value);
            if ((vtype != null) && _is_duck(vtype))
            {
                name = (vtype.name || "").Trim();
                return ((!name || (name.ToLower() == "any"))) ? ("") : (name);
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_name");
        }

        /// Required members carried by a serialized/duck VType payload.
        public static List<object> _members_from_type(object value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(value, str))
            {
                return new List<dynamic>();
            }
            var vtype = _ensure_vtype(value);
            if ((vtype == null) || !_is_duck(vtype))
            {
                return new List<dynamic>();
            }
            return list((vtype.members || new List<dynamic>()));
        #endif
            throw new System.NotImplementedException("bulk build: _members_from_type");
        }

        /// Whether *node* is a structural ``Member`` rather than Function/Param.
        /// 
        /// ``Member`` carries ``is_method``/``vtype``; ``Function`` has a ``body``
        /// and ``Param`` has a ``default``.  This keeps the concept requirements
        /// correct whichever IR container the frontend uses for protocol members.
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
                foreach (var item in (_m_get(decl, container, null) || new List<dynamic>()))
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

        /// Turn a protocol declaration's fields/methods/members into Member dicts.
        public static List<object> _decl_members(dynamic td)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<object> members = new List<object>();
            var seen = set();
            foreach (var f in (td.fields || new List<dynamic>()))
            {
                if (_is_decl_member(f) && _m_get(f, "is_method", false))
                {
                    continue;  // a method member stored among the fields
                }
                var name = ((_m_get(f, "name", "") || "")).ToString();
                if (name.Length == 0 || (seen.Contains(name)))
                {
                    continue;
                }
                seen.Add(name);
                members.Add(new Dictionary<string, dynamic> { {"name", name}, {"is_method", false}, {"vtype", _m_get(f, "vtype", null)} });
            }
            foreach (var m in (td.methods || new List<dynamic>()))
            {
                if (_is_decl_member(m))
                {
                    continue;  // handled together with the other dynamic nodes  // cross-module type(s): Member
                }
                name = ((_m_get(m, "name", "") || "")).ToString();
                if (name.Length == 0 || (seen.Contains(name)))
                {
                    continue;
                }
                seen.Add(name);
                members.Add(new Dictionary<string, dynamic> { {"name", name}, {"is_method", true}, {"params", (_m_get(m, "params", null) || new List<dynamic>())}, {"return_type", _m_get(m, "return_type", null)} });
            }
            foreach (var m in _iter_decl_members(td))
            {
                name = ((_m_get(m, "name", "") || "")).ToString();
                if (name.Length == 0 || (seen.Contains(name)))
                {
                    continue;
                }
                seen.Add(name);
                if (_m_get(m, "is_method", false))
                {
                    members.Add(new Dictionary<string, dynamic> { {"name", name}, {"is_method", true}, {"params", (_m_get(m, "params", null) || new List<dynamic>())}, {"return_type", _m_get(m, "return_type", null)} });
                } else {
                    members.Add(new Dictionary<string, dynamic> { {"name", name}, {"is_method", false}, {"vtype", _m_get(m, "vtype", null)} });
                }
            }
            return members;
        #endif
            throw new System.NotImplementedException("bulk build: _decl_members");
        }

        public static List<string> _member_names(List<object> members)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> names = new List<string>();
            foreach (var m in (members || new List<dynamic>()))
            {
                var name = ((_m_get(m, "name", "") || "")).ToString();
                if (name && !(/* membership helper: names */ false))
                {
                    names.Add(name);
                }
            }
            return names;
        #endif
            throw new System.NotImplementedException("bulk build: _member_names");
        }

        // ---------------------------------------------------------------------------
        // requires-expression rendering
        // ---------------------------------------------------------------------------
        /// A ``std::convertible_to<...>`` return constraint when it is known.
        public static string _constraint_for(object vtype)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var vt = _ensure_vtype(vtype);
            if (vt == null)
            {
                return "";
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "duck", "dynamic" }, vt.kind))
            {
                return "";
            }
            var mapped = _map_type(vt);
            if (System.Linq.Enumerable.Contains<object>(new object[] { "", "auto", "void" }, mapped))
            {
                return "";
            }
            return ("std::convertible_to<%s>" % mapped);
        #endif
            throw new System.NotImplementedException("bulk build: _constraint_for");
        }

        /// Render one Member as a C++ requires-expression requirement.
        public static string _member_requirement(object member, string var = "t")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((_m_get(member, "name", "") || "")).ToString();
            if (name.Length == 0)
            {
                return "";
            }
            var is_method = Convert.ToBoolean(_m_get(member, "is_method", false));
            var expr = (is_method) ? (("%s.%s()" % (var, name))) : (("%s.%s" % (var, name)));
            var payload = (is_method) ? (_m_get(member, "return_type")) : (_m_get(member, "vtype"));
            var constraint = _constraint_for(payload);
            if (constraint)
            {
                return ("{ %s } -> %s;" % (expr, constraint));
            }
            // Unknown signature/type: a plain simple requirement is still a valid and
            // useful structural check (no Python spelling is emitted).
            return ("%s;" % expr);
        #endif
            throw new System.NotImplementedException("bulk build: _member_requirement");
        }

        public static List<string> _member_reqs(List<object> members, string var = "t")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> reqs = new List<string>();
            foreach (var m in (members || new List<dynamic>()))
            {
                var req = _member_requirement(m, var);
                if (req && !(/* membership helper: reqs */ false))
                {
                    reqs.Add(req);
                }
            }
            return reqs;
        #endif
            throw new System.NotImplementedException("bulk build: _member_reqs");
        }

        /// One-line ``requires(T t) { ... }`` usable as a boolean expression.
        public static string _requires_expr_inline(List<object> members, string type_expr = "T", string var = "t")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var reqs = _member_reqs(members, var);
            var body = (reqs) ? (string.Join(" ", reqs)) : ("true;");
            return ("requires(%s %s) { %s }" % (type_expr, var, body));
        #endif
            throw new System.NotImplementedException("bulk build: _requires_expr_inline");
        }

        /// Multi-line requires-expression, e.g. for a concept definition.
        public static List<string> _requires_lines(List<object> members, string pad, string type_expr = "T", string var = "t", string prefix = "")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var lines = new List<dynamic> { ("%s%srequires(%s %s) {" % (pad, prefix, type_expr, var)) };
            var reqs = _member_reqs(members, var);
            if (reqs)
            {
                lines.AddRange(reqs.Select(req => ("%s%s" % ((pad + INDENT), req))));
            } else {
                lines.Add(("%s// no required members" % (pad + INDENT)));
                lines.Add(("%strue;" % (pad + INDENT)));
            }
            lines.Add(("%s};" % pad));
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _requires_lines");
        }

        /// T, U, V, ... for constrained template parameters.
        public static string _template_param_name(int index)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var names = ("T", "U", "V", "W", "X", "Y", "Z");
            if ((0 <= index) < names.Count)
            {
                return names[index];
            }
            return ("T%d" % (index + 1));
        #endif
            throw new System.NotImplementedException("bulk build: _template_param_name");
        }

        /// Template parameter name for a typecheck target, or ``""``.
        /// 
        /// Only a bare identifier bound to a duck-typed function parameter can be
        /// tested with ``requires(T t)``; anything else has no template parameter at
        /// hand and must fall back to a source comment.
        public static string _duck_template_param(object target, object ctx)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if ((ctx == null) || (target == null))
            {
                return "";
            }
            if (getattr(target, "kind", "") != "ident")
            {
                return "";
            }
            var name = ((getattr(target, "value", "") || "")).ToString();
            return (getattr(ctx, "duck_params", null) || new Dictionary<dynamic, dynamic>())[name];
        #endif
            throw new System.NotImplementedException("bulk build: _duck_template_param");
        }
    }
}

