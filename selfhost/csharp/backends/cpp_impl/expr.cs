/// Expression emitters for the C++ backend.
/// 
/// Expressions are dispatched through :data:`EXPR_HANDLERS`, a dict keyed by
/// ``Expr.kind``.  Adding a new kind means adding one handler here; unknown kinds
/// are routed to :func:`_fallback` and can never raise a ``KeyError``.
/// 
/// Every handler takes ``(expr, ctx)`` where *ctx* is an :class:`EmitContext`
/// carrying the enclosing method's receiver, types and indentation.  The second
/// argument always has a default so older single-argument call sites keep working.
using System;
using System.Linq;
using System.Collections.Generic;
// using EmitContext;  // Python import, not a C# namespace
// using INDENT;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using _NEW_ALIASES;  // Python import, not a C# namespace
// using _map_type;  // Python import, not a C# namespace
// using _op;  // Python import, not a C# namespace
// using _quote;  // Python import, not a C# namespace
// using _split_top_level;  // Python import, not a C# namespace
// using with_ctx;  // Python import, not a C# namespace
// using duck._duck_template_param;  // Python import, not a C# namespace
// using duck._ensure_vtype;  // Python import, not a C# namespace
// using duck._m_get;  // Python import, not a C# namespace
// using duck._members_from_type;  // Python import, not a C# namespace
// using duck._protocol_name;  // Python import, not a C# namespace
// using duck._requires_expr_inline;  // Python import, not a C# namespace
namespace expr_4e19a3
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
        // Python __all__ = new List<string> { "EXPR_HANDLERS", "_emit_expr", "_expr_has_print", "_is_print", "_iter_exprs", "_expr_cpp_type", "_elem_type", "_is_receiver" } (export metadata, not a C# member)

        // ---------------------------------------------------------------------------
        // Generic IR walking (used for include detection and print recognition)
        // ---------------------------------------------------------------------------
        /// Yield every :class:`Expr` nested inside *obj* (including ``data``).
        // duck type: left, right, target, cond, args, values(), data
        public static System.Collections.Generic.IEnumerable<dynamic> _iter_exprs(dynamic obj)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(obj, vibeir.dynamic))  // cross-module type(s): Expr
            {
                /* (yield obj) */ null;
                foreach (var child in (obj.left, obj.right, obj.target, obj.cond))
                {
                    if (child != null)
                    {
                        /* (yield from _iter_exprs(child)) */ null;
                    }
                }
                foreach (var arg in (obj.args || new List<dynamic>()))
                {
                    /* (yield from _iter_exprs(arg)) */ null;
                }
                foreach (var value in (obj.data || new Dictionary<dynamic, dynamic>()).Values)
                {
                    /* (yield from _iter_exprs(value)) */ null;
                }
            } else {
                if (isinstance(obj, dict))
                {
                    foreach (var value in obj.Values)
                    {
                        /* (yield from _iter_exprs(value)) */ null;
                    }
                } else {
                    if (isinstance(obj, (list, tuple)))
                    {
                        foreach (var item in obj)
                        {
                            /* (yield from _iter_exprs(item)) */ null;
                        }
                    }
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _iter_exprs");
        }

        // ---------------------------------------------------------------------------
        // Recognising print() calls
        // ---------------------------------------------------------------------------
        public static bool _is_print(dynamic expr)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return Convert.ToBoolean(((((expr && (expr.kind == "call")) && (expr.target != null)) && (expr.target.kind == "ident")) && (expr.target.value == "print")));
        #endif
            throw new System.NotImplementedException("bulk build: _is_print");
        }

        /// Class names known to expose a generated ``to_string()`` member.
        public static HashSet<object> _stringify_classes(dynamic ctx)  // cross-module type(s): EmitContext
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (ctx == null)
            {
                return set();
            }
            var known = getattr(ctx, "stringify_classes", null);
            if (known)
            {
                return set(known);
            }
            // Older/standalone contexts may only carry the full class-name table.
            // Fall back to it so direct helper calls keep their previous behaviour.
            return set((getattr(ctx, "class_names", null) || new ValueTuple<dynamic>()));
        #endif
            throw new System.NotImplementedException("bulk build: _stringify_classes");
        }

        /// Render one print() argument so it streams in a Python-like form.
        /// 
        /// Integers, strings and containers stream natively (``std::vector`` gets a
        /// Python-style ``[a, b]`` operator<< injected at file top by
        /// :mod:`backends.cpp_impl.emit`).  Class instances with a Python ``__str__``
        /// expose a ``to_string()`` member, which is used here just like in f-strings.
        public static string _print_arg(dynamic expr, dynamic ctx = null)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = _emit_expr(expr, ctx);
            var cpp_type = _expr_cpp_type(expr, ctx);
            if (cpp_type && (_stringify_classes(ctx).Contains(cpp_type)))
            {
                text = ("%s.to_string()" % text);
            }
            // A conditional's ``?:`` binds more loosely than ``<<``; without grouping
            // the whole expression, ``cout << cond ? a : b << endl`` is parsed as
            // ``(cout << cond) ? a : (b << endl)`` and fails to compile.
            if (expr.kind == "conditional")
            {
                text = ("(%s)" % text);
            }
            return text;
        #endif
            throw new System.NotImplementedException("bulk build: _print_arg");
        }

        /// Render ``call(ident('print'), args)`` as a cout insertion chain.
        public static string _print_expr(dynamic expr, dynamic ctx = null)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parts = new List<string> { "std::cout" };
            foreach (var arg in (expr.args || new List<dynamic>()))
            {
                parts.Add(_print_arg(arg, ctx));
            }
            parts.Add("std::endl");
            return string.Join(" << ", parts);
        #endif
            throw new System.NotImplementedException("bulk build: _print_expr");
        }

        // ---------------------------------------------------------------------------
        // Small context / type helpers
        // ---------------------------------------------------------------------------
        /// True when *expr* is the implicit receiver (``self``/``cls``) identifier.
        public static bool _is_receiver(dynamic expr, dynamic ctx)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return Convert.ToBoolean(((((ctx && ctx.receiver) && (expr != null)) && (expr.kind == "ident")) && ((expr.value).ToString() == ctx.receiver)));
        #endif
            throw new System.NotImplementedException("bulk build: _is_receiver");
        }

        public static string _renamed(dynamic name, dynamic ctx)  // cross-module type(s): EmitContext
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = ((name || "")).ToString();
            if (!ctx)
            {
                return text;
            }
            return (ctx.renames || new Dictionary<dynamic, dynamic>())[text];
        #endif
            throw new System.NotImplementedException("bulk build: _renamed");
        }

        /// Return ``T`` for a ``std::vector<T>`` spelling (empty when not one).
        public static string _elem_type(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value = (text || "").Trim();
            var prefix = "std::vector<";
            if (value.StartsWith(prefix) && value.EndsWith(">"))
            {
                return value[/* len(prefix):-1 */ null].Trim();
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _elem_type");
        }

        /// Return ``(key, value)`` for a ``std::map<K, V>`` spelling.
        /// 
        /// Both entries are empty when *text* is not a std::map.  ``_split_top_level``
        /// keeps nested spellings such as ``std::map<std::string, std::vector<int>>``
        /// intact.
        public static ValueTuple<string> _map_kv_types(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value = (text || "").Trim();
            var prefix = "std::map<";
            if (!(value.StartsWith(prefix) && value.EndsWith(">")))
            {
                return ("", "");
            }
            var args = _split_top_level(value[/* len(prefix):-1 */ null]);
            if (!args)
            {
                return ("", "");
            }
            return (args[0], ((args.Count > 1)) ? (args[1]) : (""));
        #endif
            throw new System.NotImplementedException("bulk build: _map_kv_types");
        }

        /// Pick C++ key/value types for a Python dict literal.
        /// 
        /// The types come from the literal's entries first, falling back to an
        /// ``expected_type`` hint (e.g. an annotated variable) and finally to
        /// ``std::string`` for both, which keeps bare/empty dicts valid C++.
        public static ValueTuple<dynamic> _dict_types(dynamic expr, dynamic ctx = null)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var key_type = "";
            var val_type = "";
            foreach (var entry in (expr.args || new List<dynamic>()))
            {
                if ((isinstance(entry, vibeir.dynamic) && (entry.kind == "binary")) && (((entry.op || "")).ToString().Trim() == ":"))  // cross-module type(s): Expr
                {
                    if (key_type.Length == 0)
                    {
                        key_type = _expr_cpp_type(entry.left, ctx);
                    }
                    if (val_type.Length == 0)
                    {
                        val_type = _expr_cpp_type(entry.right, ctx);
                    }
                }
                if (key_type && val_type)
                {
                    break;
                }
            }
            var expected = (isinstance(ctx, dynamic)) ? (ctx.expected_type) : ("");  // cross-module type(s): EmitContext
            (expected_key, expected_val) = _map_kv_types(expected);
            return (((key_type || expected_key) || "std::string"), ((val_type || expected_val) || "std::string"));
        #endif
            throw new System.NotImplementedException("bulk build: _dict_types");
        }

        public static string _literal_cpp_type(dynamic value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // bool must be checked before int (bool is a subclass of int in Python).
            // match value:
            //     case bool():
            //         return 'bool'
            //     case str():
            //         return 'std::string'
            //     case int():
            //         return 'int'
            //     case float():
            //         return 'double'
            //     case _:
            //         return ''
        #endif
            throw new System.NotImplementedException("bulk build: _literal_cpp_type");
        }

        /// Best-effort C++ type of an expression, used to choose stringification.
        public static string _expr_cpp_type(dynamic expr, dynamic ctx = null)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(expr, vibeir.dynamic))  // cross-module type(s): Expr
            {
                return "";
            }
            var kind = expr.kind;
            if (kind == "literal")
            {
                return _literal_cpp_type(expr.value);
            }
            if (kind == "ident")
            {
                var name = _renamed(expr.value, ctx);
                return (ctx) ? ((ctx.types || new Dictionary<dynamic, dynamic>())[name]) : ("");
            }
            if (kind == "field")
            {
                if (_is_receiver(expr.target, ctx))
                {
                    return (ctx) ? ((ctx.member_types || new Dictionary<dynamic, dynamic>())[(expr.value).ToString()]) : ("");
                }
                // ``f.speed`` on a duck-typed parameter: the required Member carries
                // the attribute's type, which keeps stringification and container
                // choices correct without inventing a nominal type for the duck.
                if (((ctx != null) && (ctx.function != null)) && (expr.target != null))
                {
                    var owner = ((expr.target.value || "")).ToString();
                    foreach (var param in (getattr(ctx.function, "params", null) || new List<dynamic>()))
                    {
                        if ((getattr(param, "name", "")).ToString() != owner)
                        {
                            continue;
                        }
                        var vtype = getattr(param, "vtype", null);
                        if (getattr(vtype, "kind", "nominal") != "duck")
                        {
                            continue;
                        }
                        foreach (var member in (getattr(vtype, "members", null) || new List<dynamic>()))
                        {
                            if ((_m_get(member, "name", "")).ToString() != (expr.value).ToString())
                            {
                                continue;
                            }
                            if (_m_get(member, "is_method", false))
                            {
                                var rt = _ensure_vtype(_m_get(member, "return_type", null));
                                return ((rt != null)) ? (_map_type(rt, /* default */ "")) : ("");
                            }
                            var at = _ensure_vtype(_m_get(member, "vtype", null));
                            return ((at != null)) ? (_map_type(at, /* default */ "")) : ("");
                        }
                    }
                }
                // A loop variable (or any local) whose C++ type is a generated class:
                // resolve ``item.count`` against that class's inferred member types.
                // This is what lets comprehensions over ``std::vector<Book>`` build a
                // ``std::vector<int>`` when the element expression is ``item.count``.
                if (((ctx != null) && (expr.target != null)) && (expr.target.kind == "ident"))
                {
                    owner = (ctx.types || new Dictionary<dynamic, dynamic>())[(expr.target.value).ToString()];
                    var members = ((ctx.class_members || new Dictionary<dynamic, dynamic>())[owner] || new Dictionary<dynamic, dynamic>());
                    var mapped = members[(expr.value).ToString()];
                    if (mapped)
                    {
                        return mapped;
                    }
                }
                return "";
            }
            if (kind == "fstring")
            {
                return "std::string";
            }
            if (kind == "builtin")
            {
                name = ((expr.value || "")).ToString();
                if (System.Linq.Enumerable.Contains<object>(new object[] { "str", "repr", "ascii", "format" }, name))
                {
                    return "std::string";
                }
                if (System.Linq.Enumerable.Contains<object>(new object[] { "len", "int", "bool" }, name))
                {
                    return "int";
                }
                if (name == "float")
                {
                    return "double";
                }
                if (name == "sum")
                {
                    return "int";
                }
                if ((System.Linq.Enumerable.Contains<object>(new object[] { "min", "max" }, name)) && (expr.args || new List<dynamic>()))
                {
                    // min(a, b) / min_element both produce the element type, which is
                    // needed to wrap the result in std::to_string inside f-strings.
                    foreach (var arg in expr.args)
                    {
                        mapped = _expr_cpp_type(arg, ctx);
                        if (mapped && (mapped != "auto"))
                        {
                            return mapped;
                        }
                    }
                    return "";
                }
                if ((name == "sorted") && (expr.args || new List<dynamic>()))
                {
                    return _expr_cpp_type(expr.args[0], ctx);
                }
            }
            if (kind == "index")
            {
                owner = _expr_cpp_type(expr.target, ctx);
                var elem = _elem_type(owner);
                if (elem)
                {
                    return elem;
                }
                (_key, mapped) = _map_kv_types(owner);
                if (mapped)
                {
                    return mapped;
                }
                if (owner == "std::string")
                {
                    return "char";
                }
                return "";
            }
            if (kind == "conditional")
            {
                return _expr_cpp_type(expr.data["then"], ctx);
            }
            if (kind == "comprehension")
            {
                if (expr.data["generator"])
                {
                    return "int";
                }
                return ("std::vector<%s>" % _comprehension_elem_type(expr, ctx));
            }
            if (kind == "new")
            {
                var value = ((expr.value || "")).ToString();
                if (value == "list")
                {
                    return ("std::vector<%s>" % _vector_elem_type(ctx, expr, (expr.args || new List<dynamic>())));
                }
                if (value == "dict")
                {
                    (key, val) = _dict_types(expr, ctx);
                    return ("std::map<%s, %s>" % (key, val));
                }
                return _NEW_ALIASES[value.ToLower()];
            }
            if (kind == "binary")
            {
                if (expr.op == ":")
                {
                    return "";  // dict entry, not a typed expression
                }
                return _expr_cpp_type(expr.left, ctx);
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _expr_cpp_type");
        }

        public static bool _expr_is_string(dynamic expr, dynamic ctx)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_expr_cpp_type(expr, ctx) == "std::string");
        #endif
            throw new System.NotImplementedException("bulk build: _expr_is_string");
        }

        public static bool _expr_is_numeric(dynamic expr, dynamic ctx)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (System.Linq.Enumerable.Contains<object>(new object[] { "int", "double", "float", "bool", "long", "short", "unsigned int" }, _expr_cpp_type(expr, ctx)));
        #endif
            throw new System.NotImplementedException("bulk build: _expr_is_numeric");
        }

        /// Render one f-string piece as a C++ string-concatenable fragment.
        public static string _stringify_expr(dynamic expr, dynamic ctx = null)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (expr == null)
            {
                return "std::string(\"\")";
            }
            if ((expr.kind == "literal") && isinstance(expr.value, str))
            {
                return _quote(expr.value);
            }
            var kind_type = _expr_cpp_type(expr, ctx);
            var text = _emit_expr(expr, ctx);
            if (kind_type == "std::string")
            {
                return ("std::string(%s)" % text);
            }
            if (_expr_is_numeric(expr, ctx))
            {
                return ("std::to_string(%s)" % text);
            }
            if (kind_type && (_stringify_classes(ctx).Contains(kind_type)))
            {
                return ("%s.to_string()" % text);
            }
            return text;
        #endif
            throw new System.NotImplementedException("bulk build: _stringify_expr");
        }

        /// Pick an element type for a ``new list`` / list comprehension.
        public static string _vector_elem_type(dynamic ctx, dynamic expr, List<dynamic> args)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var expected = (ctx) ? (ctx.expected_type) : ("");
            var elem = _elem_type(expected);
            if (elem)
            {
                return elem;
            }
            foreach (var arg in (args || new List<dynamic>()))
            {
                var item = _expr_cpp_type(arg, ctx);
                if (item && (item != "auto"))
                {
                    return item;
                }
            }
            return "std::string";
        #endif
            throw new System.NotImplementedException("bulk build: _vector_elem_type");
        }

        /// Element type used for a list comprehension's ``std::vector<T>``.
        /// 
        /// Prefer the type of the produced element (``elt``) over the type of the
        /// source container: ``[item.count for item in catalogue]`` must build a
        /// ``std::vector<int>``, not a ``std::vector<Book>``.  The comprehension's
        /// loop variable is temporarily typed from the source container so that
        /// member accesses such as ``item.count`` resolve against the generated
        /// class's inferred member types.
        public static string _comprehension_elem_type(dynamic expr, dynamic ctx = null)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (expr.data || new Dictionary<dynamic, dynamic>());
            var fn = (ctx) ? (ctx.function) : (null);
            if ((fn != null) && (fn.return_type != null))
            {
                var elem = _elem_type(_map_type(fn.return_type));
                if (elem)
                {
                    return elem;
                }
            }
            var iter_elem = _elem_type(_expr_cpp_type(data["iter"], ctx));
            var elt = data["elt"];
            if (isinstance(ctx, dynamic) && (elt != null))  // cross-module type(s): EmitContext
            {
                var child_types = dict((ctx.types || new Dictionary<dynamic, dynamic>()));
                var var = ((data["var"] || "")).ToString();
                if (var && iter_elem)
                {
                    child_types[var] = iter_elem;
                }
                var child = with_ctx(ctx, /* types */ child_types);
                var elt_type = _expr_cpp_type(elt, child);
                if (elt_type && (elt_type != "auto"))
                {
                    return elt_type;
                }
            }
            if (iter_elem)
            {
                return iter_elem;
            }
            elem = _expr_cpp_type(elt, ctx);
            return (elem || "auto");
        #endif
            throw new System.NotImplementedException("bulk build: _comprehension_elem_type");
        }

        // ---------------------------------------------------------------------------
        // Per-kind handlers.  Each takes an Expr and returns the emitted source text.
        // ---------------------------------------------------------------------------
        public static string _emit_literal(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value = expr.value;
            // match value:
            //     case bool():
            //         return 'true' if value else 'false'
            //     case None:
            //         return 'nullptr'
            //     case str():
            //         return _quote(value)
            //     case float():
            //         return repr(value)
            //     case int():
            //         return str(value)
            //     case _:
            //         return str(value)
        #endif
            throw new System.NotImplementedException("bulk build: _emit_literal");
        }

        public static string _emit_ident(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((expr.value || "")).ToString();
            if (_is_receiver(expr, ctx))
            {
                return "this";
            }
            return _renamed(name, ctx);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_ident");
        }

        public static string _emit_binary(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var op = ((expr.op || "")).ToString().Trim();
            var left = _emit_expr(expr.left, ctx);
            var right = _emit_expr(expr.right, ctx);
            if (System.Linq.Enumerable.Contains<object>(new object[] { "in", "not in" }, op))
            {
                // Python membership -> an explicit C++ search.  ``std::map`` has no
                // operator/algorithm overload for ``in``, so use find(); vectors and
                // strings use std::find().  ``not in`` simply negates the test.
                var container_type = _expr_cpp_type(expr.right, ctx);
                if (container_type.StartsWith("std::map<"))
                {
                    var found = ("(%s).find(%s) != (%s).end()" % (right, left, right));
                } else {
                    found = ("std::find((%s).begin(), (%s).end(), %s) != (%s).end()" % (right, right, left, right));
                }
                return ((op == "not in")) ? (("!(%s)" % found)) : (found);
            }
            return ("%s %s %s" % (left, _op(op), right));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_binary");
        }

        public static string _emit_unary(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var op = _op(expr.op);
            var right = _emit_expr(expr.right, ctx);
            // Python's ``not container`` means "is empty" in C++.
            if ((op == "!") && _expr_cpp_type(expr.right, ctx).StartsWith(("std::vector<", "std::map<", "std::string")))
            {
                return ("(%s).empty()" % right);
            }
            // Prefix operators cover the supported subset (!, -, +, ~, ++, --).
            return (op + right);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_unary");
        }

        /// Render call arguments, mapping keyword values positionally.
        /// 
        /// C++ has no named arguments.  When the callee's parameters are known (from
        /// a function/constructor collected into ``ctx.functions``), keyword values
        /// are placed at the matching parameter position.  Anything left over is
        /// emitted positionally with a short block-comment recording the names.  A
        /// Python ``name=`` spelling is never emitted.
        // duck type: functions
        public static string _call_arg_text(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var positional = list((expr.args || new List<dynamic>()));
            var kwargs = dict((expr.data["kwargs"] || new Dictionary<dynamic, dynamic>()));
            var stars = list((expr.data["star_kwargs"] || new List<dynamic>()));
            var ordered = list(positional);
            var @params = new List<dynamic>();
            var target = expr.target;
            if (target != null)
            {
                if (target.kind == "ident")
                {
                    @params = list((ctx) ? ((ctx.functions || new Dictionary<dynamic, dynamic>())[(target.value).ToString()]) : (new List<dynamic>()));
                } else {
                    if (target.kind == "field")
                    {
                        @params = list((ctx) ? ((ctx.functions || new Dictionary<dynamic, dynamic>())[(target.value).ToString()]) : (new List<dynamic>()));
                    }
                }
            }
            if (@params)
            {
                var names = @params.Where(p => !(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (p.name).ToString()))).Select(p => (p.name).ToString().TrimStart("*")).ToList();
                foreach (var name in names)
                {
                    if ((kwargs.ContainsKey(name)) && (ordered.Count < names.Count))
                    {
                        ordered.Add(kwargs.RemoveAt(name));
                    }
                }
            }
            ordered.AddRange(kwargs.Values);
            var parts = ordered.Select(arg => _emit_expr(arg, ctx)).ToList();
            parts.AddRange(stars.Select(star => _emit_expr(star, ctx)));
            var notes = new List<dynamic>();
            if (kwargs)
            {
                notes.Add(("kwargs: " + string.Join(", ", kwargs.Select(k => (k).ToString()))));
            }
            if (stars)
            {
                notes.Add("star_kwargs");
            }
            if (notes)
            {
                parts.Add((("/* " + string.Join("; ", notes)) + " */"));
            }
            return string.Join(", ", parts);
        #endif
            throw new System.NotImplementedException("bulk build: _call_arg_text");
        }

        public static string _emit_call(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (_is_print(expr))
            {
                return _print_expr(expr, ctx);
            }
            var target = _emit_expr(expr.target, ctx);
            return ("%s(%s)" % (target, _call_arg_text(expr, ctx)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_call");
        }

        public static string _emit_field(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((expr.value || "")).ToString();
            if (_is_receiver(expr.target, ctx))
            {
                return ("this->%s" % name);
            }
            return ("%s.%s" % (_emit_expr(expr.target, ctx), name));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_field");
        }

        public static string _emit_index(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var idx = (expr.args) ? (_emit_expr(expr.args[0], ctx)) : ("");
            return ("%s[%s]" % (_emit_expr(expr.target, ctx), idx));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_index");
        }

        public static string _emit_new(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var type_name = ((expr.value || "")).ToString();
            var args = (expr.args || new List<dynamic>());
            var rendered_args = string.Join(", ", args.Select(a => _emit_expr(a, ctx)));
            if (type_name == "list")
            {
                var elem = _vector_elem_type(ctx, expr, args);
                if (!args)
                {
                    return ("std::vector<%s>{}" % elem);
                }
                return ("std::vector<%s>{%s}" % (elem, rendered_args));
            }
            if (type_name == "dict")
            {
                // A Python dict literal is a sequence of ``key: value`` entries (the
                // frontend models each one as binary(':')).  std::map has no Python
                // constructor, so build it from an initializer_list of pairs instead.
                // Empty dicts become ``std::map<K, V>{}``; types come from the literal
                // itself, an annotated-variable hint, or a std::string fallback.
                (key_type, val_type) = _dict_types(expr, ctx);
                var entries = new List<dynamic>();
                foreach (var entry in args)
                {
                    if ((isinstance(entry, vibeir.dynamic) && (entry.kind == "binary")) && (((entry.op || "")).ToString().Trim() == ":"))  // cross-module type(s): Expr
                    {
                        entries.Add(("{%s, %s}" % (_emit_expr(entry.left, ctx), _emit_expr(entry.right, ctx))));
                    } else {
                        entries.Add(_emit_expr(entry, ctx));
                    }
                }
                return ("std::map<%s, %s>{%s}" % (key_type, val_type, string.Join(", ", entries)));
            }
            type_name = _NEW_ALIASES[type_name.ToLower()];
            return ("%s(%s)" % (type_name, rendered_args));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_new");
        }

        public static string _emit_cast(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = _map_type(expr.vtype);
            return ("static_cast<%s>(%s)" % (target, _emit_expr(expr.right, ctx)));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_cast");
        }

        public static string _emit_raw(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (expr.raw || "");
        #endif
            throw new System.NotImplementedException("bulk build: _emit_raw");
        }

        // ---------------------------------------------------------------------------
        // Structured high-level expressions (Phase 1 contract)
        // ---------------------------------------------------------------------------
        /// Render an f-string as readable ``std::string`` concatenation.
        public static string _emit_fstring(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> pieces = new List<string>();
            foreach (var part in (expr.data["parts"] || new List<dynamic>()))
            {
                try
                {
                    (marker, value) = (part[0], part[1]);
                }
                catch (Exception e) when (e is (TypeError, IndexError, KeyError))
                {
                    continue;
                }
                if (marker == "text")
                {
                    pieces.Add(("std::string(%s)" % _quote((value).ToString())));
                } else {
                    pieces.Add(_stringify_expr(value, ctx));
                }
            }
            if (!pieces)
            {
                return "std::string(\"\")";
            }
            return string.Join(" + ", pieces);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_fstring");
        }

        public static string _emit_conditional(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var then = _emit_expr(expr.data["then"], ctx);
            var other = _emit_expr(expr.data["else"], ctx);
            return ("(%s) ? (%s) : (%s)" % (_emit_expr(expr.cond, ctx), then, other));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_conditional");
        }

        public static string _emit_lambda(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @params = (expr.data["params"] || new List<dynamic>()).Select(p => (p).ToString().TrimStart("*")).ToList();
            var body = _emit_expr(expr.data["body"], ctx);
            var args = string.Join(", ", @params.Select(name => ("auto %s" % name)));
            return ("[](%s) { return %s; }" % (args, body));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_lambda");
        }

        /// Emit an immediately-invoked lambda with a readable for loop.
        /// 
        /// A list comprehension builds a ``std::vector<T>``; a generator expression
        /// (as passed to ``sum``) accumulates into an ``int`` instead.
        // duck type: level
        public static string _emit_comprehension(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (expr.data || new Dictionary<dynamic, dynamic>());
            var var = _renamed((data["var"] || "__item"), ctx);
            var source = _emit_expr(data["iter"], ctx);
            var element = _emit_expr(data["elt"], ctx);
            var condition = data["filter"];
            var @base = (ctx) ? (ctx.level) : (0);
            var i1 = (INDENT * (@base + 1));
            var i2 = (INDENT * (@base + 2));
            var i3 = (INDENT * (@base + 3));
            var lines = new List<string> { "([](auto&& __range) {" };
            if (data["generator"])
            {
                lines.Add(("%sint __total = 0;" % i1));
                lines.Add(("%sfor (auto&& %s : __range) {" % (i1, var)));
                if (condition != null)
                {
                    lines.Add(("%sif (%s) {" % (i2, _emit_expr(condition, ctx))));
                    lines.Add(("%s__total += %s;" % (i3, element)));
                    lines.Add(("%s}" % i2));
                } else {
                    lines.Add(("%s__total += %s;" % (i2, element)));
                }
                lines.Add(("%s}" % i1));
                lines.Add(("%sreturn __total;" % i1));
            } else {
                var elem_type = _comprehension_elem_type(expr, ctx);
                if (elem_type == "auto")
                {
                    elem_type = "std::string";
                }
                lines.Add(("%sstd::vector<%s> __result;" % (i1, elem_type)));
                lines.Add(("%sfor (auto&& %s : __range) {" % (i1, var)));
                if (condition != null)
                {
                    lines.Add(("%sif (%s) {" % (i2, _emit_expr(condition, ctx))));
                    lines.Add(("%s__result.push_back(%s);" % (i3, element)));
                    lines.Add(("%s}" % i2));
                } else {
                    lines.Add(("%s__result.push_back(%s);" % (i2, element)));
                }
                lines.Add(("%s}" % i1));
                lines.Add(("%sreturn __result;" % i1));
            }
            lines.Add(("%s})(%s)" % ((INDENT * @base), source)));
            return string.Join("\n", lines);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_comprehension");
        }

        public static string _emit_sum(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = (expr.args || new List<dynamic>());
            if ((args.Count == 1) && (args[0].kind == "comprehension"))
            {
                return _emit_comprehension(args[0], ctx);
            }
            if (!args)
            {
                return "0";
            }
            var source = _emit_expr(args[0], ctx);
            return ("std::accumulate((%s).begin(), (%s).end(), 0)" % (source, source));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_sum");
        }

        /// Copy the container and sort it, using the ``key`` lambda if present.
        // duck type: level
        public static string _emit_sorted(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = (expr.args || new List<dynamic>());
            if (!args)
            {
                return "std::vector<int>{}";
            }
            var source_expr = args[0];
            var source = _emit_expr(source_expr, ctx);
            var kwargs = (expr.data["kwargs"] || new Dictionary<dynamic, dynamic>());
            var key = kwargs["key"];
            var vec_type = (_expr_cpp_type(source_expr, ctx) || "std::vector<std::string>");
            var elem_type = (_elem_type(vec_type) || "std::string");
            var comparator = "";
            if ((key != null) && (key.kind == "lambda"))
            {
                var @params = (key.data["params"] || new List<dynamic>()).Select(p => (p).ToString().TrimStart("*")).ToList();
                var param = (@params) ? (@params[0]) : ("__x");
                var body = key.data["body"];
                var left_ctx = with_ctx(ctx, /* renames */ new Dictionary<string, string> { {param, "__a"} });
                var right_ctx = with_ctx(ctx, /* renames */ new Dictionary<string, string> { {param, "__b"} });
                var left = _emit_expr(body, left_ctx);
                var right = _emit_expr(body, right_ctx);
                comparator = ("[](const %s& __a, const %s& __b) { return %s < %s; }" % (elem_type, elem_type, left, right));
            }
            var @base = (ctx) ? (ctx.level) : (0);
            var i1 = (INDENT * (@base + 1));
            var lines = new List<dynamic> { ("([](%s __source) {" % vec_type) };
            lines.Add(("%s%s result = __source;" % (i1, vec_type)));
            if (comparator)
            {
                lines.Add(("%sstd::sort(result.begin(), result.end(), %s);" % (i1, comparator)));
            } else {
                lines.Add(("%sstd::sort(result.begin(), result.end());" % i1));
            }
            lines.Add(("%sreturn result;" % i1));
            lines.Add(("%s})(%s)" % ((INDENT * @base), source)));
            return string.Join("\n", lines);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_sorted");
        }

        /// Map Python ``min``/``max`` to ``std::min``/``std::max``.
        /// 
        /// Two (or more) positional values become a std::min/std::max call.  A single
        /// iterable is handled with the matching ``*_element`` algorithm so that
        /// ``min(values)`` stays readable and needs no extra helper injection.
        public static string _emit_minmax(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var fn = ((((expr.value || "")).ToString() == "min")) ? ("std::min") : ("std::max");
            var args = (expr.args || new List<dynamic>());
            if (!args)
            {
                return "0";
            }
            if (args.Count == 1)
            {
                var source = _emit_expr(args[0], ctx);
                var container = _expr_cpp_type(args[0], ctx);
                if ((container.StartsWith("std::vector<") || container.StartsWith("std::map<")) || (container == "std::string"))
                {
                    // Bind the iterable once: emitting ``source`` into both begin()
                    // and end() would create two distinct temporaries for a literal
                    // such as ``min([7, 4, 6])`` and compare iterators from different
                    // ranges (undefined behaviour / MSVC debug assertion).
                    return ("([](auto&& __range) { return *%s_element(__range.begin(), __range.end()); })(%s)" % (fn, source));
                }
                return source;
            }
            var rendered = string.Join(", ", args.Select(arg => _emit_expr(arg, ctx)));
            if (args.Count == 2)
            {
                return ("%s(%s)" % (fn, rendered));
            }
            return ("%s({%s})" % (fn, rendered));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_minmax");
        }

        /// Render ``mapping.get(key[, default])`` without a Python dict at runtime.
        public static string _emit_dict_get(dynamic target_expr, dynamic args, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = _emit_expr(target_expr, ctx);
            if (!args)
            {
                return text;
            }
            var key = _emit_expr(args[0], ctx);
            (_key_type, val_type) = _map_kv_types(_expr_cpp_type(target_expr, ctx));
            if (args.Count > 1)
            {
                var @default = _emit_expr(args[1], ctx);
            } else {
                @default = ("%s{}" % (val_type || "std::string"));
            }
            return ("((%s).find(%s) != (%s).end() ? (%s).at(%s) : (%s))" % (text, key, text, text, key, @default));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_dict_get");
        }

        /// Map Python builtins / container methods to their C++ equivalents.
        public static string _emit_builtin(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((expr.value || "")).ToString();
            var args = (expr.args || new List<dynamic>());
            var target = expr.target;
            if (name == "len")
            {
                var source = (args) ? (args[0]) : (target);
                return ("(%s).size()" % _emit_expr(source, ctx));
            }
            if (name == "sum")
            {
                return _emit_sum(expr, ctx);
            }
            if (name == "sorted")
            {
                return _emit_sorted(expr, ctx);
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "min", "max" }, name))
            {
                return _emit_minmax(expr, ctx);
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "str", "repr", "ascii" }, name))
            {
                if (!args)
                {
                    return "std::string(\"\")";
                }
                if (name == "str")
                {
                    var value = args[0];
                    if (_expr_is_numeric(value, ctx))
                    {
                        return ("std::to_string(%s)" % _emit_expr(value, ctx));
                    }
                    return ("std::string(%s)" % _emit_expr(value, ctx));
                }
                return _stringify_expr(args[0], ctx);
            }
            if (name == "int")
            {
                return ("static_cast<int>(%s)" % (args) ? (_emit_expr(args[0], ctx)) : ("0"));
            }
            if (name == "float")
            {
                return ("static_cast<double>(%s)" % (args) ? (_emit_expr(args[0], ctx)) : ("0.0"));
            }
            if (name == "bool")
            {
                return ("static_cast<bool>(%s)" % (args) ? (_emit_expr(args[0], ctx)) : ("false"));
            }
            var rendered = _call_arg_text(expr, ctx);
            if (target != null)
            {
                var text = _emit_expr(target, ctx);
                if ((name == "append") && args)
                {
                    return ("%s.push_back(%s)" % (text, _emit_expr(args[0], ctx)));
                }
                if ((name == "extend") && args)
                {
                    var item = _emit_expr(args[0], ctx);
                    return ("%s.insert(%s.end(), (%s).begin(), (%s).end())" % (text, text, item, item));
                }
                if (name == "clear")
                {
                    return ("%s.clear()" % text);
                }
                if (name == "pop")
                {
                    return ("%s.pop_back()" % text);
                }
                if (name == "sort")
                {
                    return ("std::sort(%s.begin(), %s.end())" % (text, text));
                }
                if (name == "reverse")
                {
                    return ("std::reverse(%s.begin(), %s.end())" % (text, text));
                }
                if ((name == "count") && args)
                {
                    return ("std::count(%s.begin(), %s.end(), %s)" % (text, text, _emit_expr(args[0], ctx)));
                }
                if (name == "get")
                {
                    return _emit_dict_get(target, args, ctx);
                }
                return (rendered) ? (("%s.%s(%s)" % (text, name, rendered))) : (("%s.%s()" % (text, name)));
            }
            return (rendered) ? (("%s(%s)" % (name, rendered))) : (("%s()" % name));
        #endif
            throw new System.NotImplementedException("bulk build: _emit_builtin");
        }

        /// Render a structural test as a C++20 requires/concept expression.
        /// 
        /// Only a bare identifier bound to a duck-typed template parameter can be
        /// checked with ``requires(T t)``.  Every other target gets either a concept
        /// check over ``decltype(...)`` or an explicit "unavailable" comment; Python
        /// builtin spellings are never emitted.
        public static string _emit_typecheck(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var op = ((expr.value || "")).ToString().Trim().ToLower();
            var target = expr.target;
            var target_text = _emit_expr(target, ctx);
            var data = (expr.data || new Dictionary<dynamic, dynamic>());
            var template_param = _duck_template_param(target, ctx);
            if (op == "hasattr")
            {
                var name = ((data["name"] || "")).ToString();
                if (template_param && name)
                {
                    return ("requires(%s t) { t.%s; }" % (template_param, name));
                }
                return ("false /* duck check unavailable: hasattr(%s) */" % (name || "member"));
            }
            if (op == "isinstance")
            {
                var payload = data["type"];
                var protocol = _protocol_name(payload);
                var known = (ctx) ? ((getattr(ctx, "protocol_names", null) || set())) : (set());
                var members = _members_from_type(payload);
                if (protocol && ((known.Count == 0 || (known.Contains(protocol))) || !members))
                {
                    return ("%s<decltype(%s)>" % (protocol, target_text));
                }
                if (members)
                {
                    var type_expr = (template_param || ("decltype(%s)" % target_text));
                    return _requires_expr_inline(members, type_expr);
                }
                return ("false /* duck check unavailable: isinstance(%s) */" % (protocol || "type"));
            }
            if (op == "duck")
            {
                members = list((data["members"] || new List<dynamic>()));
                if (!members)
                {
                    return "true /* duck check: no members required */";
                }
                type_expr = (template_param || ("decltype(%s)" % target_text));
                return _requires_expr_inline(members, type_expr);
            }
            return ("false /* unsupported typecheck: %s */" % op);
        #endif
            throw new System.NotImplementedException("bulk build: _emit_typecheck");
        }

        /// Handle an unknown expression kind without ever raising.
        /// 
        /// Prefer the node's raw snippet, then any value it carries, and finally emit
        /// a comment so the construct is visible instead of silently disappearing.
        public static string _fallback(dynamic expr, dynamic ctx = null)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var snippet = (expr.raw || ((expr.value || "")).ToString());
            return (snippet || ("/* unsupported expression: %s */" % expr.kind));
        #endif
            throw new System.NotImplementedException("bulk build: _fallback");
        }

        /// Emit one expression, dispatching through :data:`EXPR_HANDLERS`.
        public static string _emit_expr(dynamic expr, dynamic ctx = null)  // cross-module type(s): EmitContext, Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (expr == null)
            {
                return "";
            }
            var handler = EXPR_HANDLERS[expr.kind];
            return handler(expr, ctx);  // type: ignore[operator]
        #endif
            throw new System.NotImplementedException("bulk build: _emit_expr");
        }

        // ---------------------------------------------------------------------------
        // Print detection (used for <iostream> injection at module level)
        // ---------------------------------------------------------------------------
        public static bool _expr_has_print(dynamic expr)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return _iter_exprs(expr).Select(node => _is_print(node)).Any(null);
        #endif
            throw new System.NotImplementedException("bulk build: _expr_has_print");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // : Registry of expression handlers, keyed by ``Expr.kind``.
            Dictionary<string, object> EXPR_HANDLERS = new Dictionary<string, object> { {"literal", _emit_literal}, {"ident", _emit_ident}, {"binary", _emit_binary}, {"unary", _emit_unary}, {"call", _emit_call}, {"field", _emit_field}, {"index", _emit_index}, {"new", _emit_new}, {"cast", _emit_cast}, {"raw", _emit_raw}, {"fstring", _emit_fstring}, {"conditional", _emit_conditional}, {"comprehension", _emit_comprehension}, {"lambda", _emit_lambda}, {"builtin", _emit_builtin}, {"typecheck", _emit_typecheck} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

