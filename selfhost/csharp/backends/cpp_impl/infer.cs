/// Conservative return-type inference for functions without annotations.
/// 
/// Python functions frequently omit ``-> Type``.  The C++ backend must still emit
/// a valid return type: the IR leaves ``Function.return_type`` as ``None`` and a
/// naive ``_map_type(None, default="void")`` would produce invalid C++ such as
/// ``void make_it_quack(T x) { return x.quack(); }``.
/// 
/// This module deliberately infers *only* from what is certainly known:
/// 
/// * value-returning ``return`` statements anywhere in the body (including
/// nested ``if``/loop blocks),
/// * boolean/comparison expressions and structural ``typecheck`` expressions,
/// * duck-method calls whose ``Member.return_type`` (or a declared protocol
/// method's return type) is available,
/// * literals, f-strings and the existing best-effort expression type helper.
/// 
/// Anything else becomes ``auto`` (valid C++14+), never ``void``.  Explicitly
/// declared return types (including a genuine ``void``) and the synthetic
/// ``int main()`` are not touched -- callers only invoke this helper when
/// ``fn.return_type is None`` and the function is not a special entry point.
using System.Linq;
using System.Collections.Generic;
// using EmitContext;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
// using _map_type;  // Python import, not a C# namespace
// using duck._ensure_vtype;  // Python import, not a C# namespace
// using duck._is_duck;  // Python import, not a C# namespace
// using duck._m_get;  // Python import, not a C# namespace
// using expr._expr_cpp_type;  // Python import, not a C# namespace
// using expr._literal_cpp_type;  // Python import, not a C# namespace
namespace infer_c071af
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
        // Python __all__ = new List<string> { "_infer_return_type" } (export metadata, not a C# member)

        /// Yield every statement, descending into nested if/loop/block bodies.
        public static System.Collections.Generic.IEnumerable<dynamic> _walk_stmts(List<dynamic> stmts)  // cross-module type(s): Stmt
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var st in (stmts || new List<dynamic>()))
            {
                /* (yield st) */ null;
                /* (yield from _walk_stmts(getattr(st, 'body', None) or [])) */ null;
                /* (yield from _walk_stmts(getattr(st, 'orelse', None) or [])) */ null;
            }
        #endif
            throw new System.NotImplementedException("bulk build: _walk_stmts");
        }

        /// True when *expr* is certainly a boolean/comparison expression.
        public static bool _is_bool_expr(dynamic expr)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var kind = getattr(expr, "kind", "");
            if (kind == "typecheck")
            {
                return true;
            }
            if (kind == "binary")
            {
                return (/* membership helper: _BOOL_OPS */ false);
            }
            if (kind == "unary")
            {
                return (System.Linq.Enumerable.Contains<object>(new object[] { "not", "!" }, (getattr(expr, "op", "") || "").Trim()));
            }
            if (kind == "builtin")
            {
                return (/* membership helper: _BOOL_BUILTINS */ false);
            }
            if (kind == "call")
            {
                var target = getattr(expr, "target", null);
                return Convert.ToBoolean((((target != null) && (getattr(target, "kind", "") == "ident")) && (/* membership helper: _BOOL_BUILTINS */ false)));
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _is_bool_expr");
        }

        /// Resolve a call's C++ return type from a duck member or a declaration.
        public static string _call_return_type(dynamic expr, dynamic fn, dynamic ctx)  // cross-module type(s): EmitContext, Expr, Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = getattr(expr, "target", null);
            if (target == null)
            {
                return "";
            }
            if (getattr(target, "kind", "") == "field")
            {
                var name = ((getattr(target, "value", "") || "")).ToString();
                var receiver = getattr(target, "target", null);
                // (1) Duck-typed parameter: ``x.quack()`` where ``x`` has an inferred
                // structural VType carrying Member(name="quack", return_type=...).
                if ((name && isinstance(receiver, vibeir.dynamic)) && (getattr(receiver, "kind", "") == "ident"))  // cross-module type(s): Expr
                {
                    var receiver_name = ((getattr(receiver, "value", "") || "")).ToString();
                    foreach (var param in (fn.@params || new List<dynamic>()))
                    {
                        if ((getattr(param, "name", "")).ToString() != receiver_name)
                        {
                            continue;
                        }
                        var vtype = _ensure_vtype(getattr(param, "vtype", null));
                        if ((vtype == null) || !_is_duck(vtype))
                        {
                            continue;
                        }
                        foreach (var member in (getattr(vtype, "members", null) || new List<dynamic>()))
                        {
                            if (((_m_get(member, "name", "") || "")).ToString() != name)
                            {
                                continue;
                            }
                            var rt = _ensure_vtype(_m_get(member, "return_type", null));
                            var mapped = ((rt != null)) ? (_map_type(rt, /* default */ "")) : ("");
                            if (mapped)
                            {
                                return mapped;
                            }
                        }
                    }
                }
                // (2) The frontend's inferred duck Member often has no return_type at
                // all.  Fall back to a declared method with the same name (e.g. the
                // ``quack() -> str`` in a Quacker protocol or concrete class).
                if ((ctx != null) && name)
                {
                    mapped = (getattr(ctx, "method_returns", null) || new Dictionary<dynamic, dynamic>())[name];
                    if (mapped)
                    {
                        return mapped;
                    }
                }
            } else {
                if (getattr(target, "kind", "") == "ident")
                {
                    name = ((getattr(target, "value", "") || "")).ToString();
                    if ((ctx != null) && name)
                    {
                        mapped = (getattr(ctx, "function_returns", null) || new Dictionary<dynamic, dynamic>())[name];
                        if (mapped)
                        {
                            return mapped;
                        }
                    }
                }
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _call_return_type");
        }

        /// Return ``(cpp_type, needs_auto_note)`` for a value-returning expression.
        public static ValueTuple<string, bool> _return_expr_type(dynamic expr, dynamic fn, dynamic ctx)  // cross-module type(s): EmitContext, Expr, Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(expr, vibeir.dynamic))  // cross-module type(s): Expr
            {
                return ("auto", true);
            }
            if (_is_bool_expr(expr))
            {
                return ("bool", false);
            }
            var kind = getattr(expr, "kind", "");
            if (kind == "literal")
            {
                var mapped = _literal_cpp_type(getattr(expr, "value", null));
                return (mapped) ? ((mapped, false)) : (("auto", true));
            }
            if (kind == "fstring")
            {
                return ("std::string", false);
            }
            if (kind == "call")
            {
                mapped = _call_return_type(expr, fn, ctx);
                if (mapped)
                {
                    return (mapped, false);
                }
            }
            // Reuse the backend's existing best-effort typing for identifiers,
            // fields, container literals, arithmetic binaries and comprehensions.
            mapped = _expr_cpp_type(expr, ctx);
            if (mapped && (mapped != "auto"))
            {
                return (mapped, false);
            }
            return ("auto", true);
        #endif
            throw new System.NotImplementedException("bulk build: _return_expr_type");
        }

        /// Conservatively infer the C++ return type of an unannotated function.
        /// 
        /// Returns ``(cpp_type, needs_auto_note)``.  ``cpp_type`` is ``void`` only
        /// when there are no value-returning ``return`` statements.  Mixed or unknown
        /// expression types yield ``auto`` (with ``needs_auto_note`` set so the
        /// emitter can record why), never an invalid ``void``.
        public static ValueTuple<string, bool> _infer_return_type(dynamic fn, dynamic ctx = null)  // cross-module type(s): EmitContext, Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var value_returns = _walk_stmts((getattr(fn, "body", null) || new List<dynamic>())).Where(st => (getattr(st, "kind", "") == "return") && (getattr(st, "expr", null) != null)).Select(st => st).ToList();
            if (value_returns.Count == 0)
            {
                return ("void", false);
            }
            List<string> inferred = new List<string>();
            var needs_note = false;
            foreach (var st in value_returns)
            {
                (mapped, unknown) = _return_expr_type(st.expr, fn, ctx);
                inferred.Add((mapped || "auto"));
                needs_note = (needs_note || unknown);
            }
            List<string> distinct = new List<string>();
            foreach (var mapped in inferred)
            {
                if (!(/* membership helper: distinct */ false))
                {
                    distinct.Add(mapped);
                }
            }
            if (distinct.Count == 1)
            {
                return (distinct[0], needs_note);
            }
            // Conflicting return expressions: C++ cannot pick one spelling, but
            // ``auto`` lets the compiler deduce per return statement.
            return ("auto", true);
        #endif
            throw new System.NotImplementedException("bulk build: _infer_return_type");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // Operators whose result is always a boolean in the emitted C++.
            var _BOOL_OPS = frozenset(new HashSet<string> { "==", "!=", "<", "<=", ">", ">=", "&&", "||", "and", "or", "not", "is", "is not", "in", "not in", "eq", "neq", "lt", "le", "gt", "ge" });
            // Builtins that produce a boolean value.
            var _BOOL_BUILTINS = frozenset(new HashSet<string> { "bool", "hasattr", "isinstance", "all", "any" });
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

