/// Expression handling and shared helpers for the Rust backend.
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
/// a comment otherwise, so adding a new IR kind can never crash the backend.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
namespace expr_10aeb0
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
        public dynamic return_vtype;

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
            // Effective return type of the function currently being emitted.  It is
            // either the declared type or the conservative inference made by
            // ``decl.function``; statement emitters use it to coerce return values.
            this.return_vtype = null;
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
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }
    }

    public static partial class Program
    {
        // original module constant _INDENT = "    "
        public static readonly dynamic _INDENT = null;
        // original module constant _RUST_KEYWORDS = new HashSet<string> { "as", "async", "await", "break", "const", "continue", "crate", "do", "dyn", "else", "enum", "extern", "false", "final", "fn", "for", "if", "impl", "in", "let", "loop", "macro", "match", "mod", "move", "mut", "override", "priv", "pub", "ref", "return", "safe", "self", "Self", "static", "struct", "super", "trait", "true", "try", "type", "typeof", "union", "unsafe", "use", "where", "while", "yield", "gen", "raw" }
        public static readonly dynamic _RUST_KEYWORDS = null;
        // original module constant _RUST_BUILTINS = new Dictionary<string, string> { {"void", "()"}, {"unit", "()"}, {"()", "()"}, {"none", "()"}, {"bool", "bool"}, {"boolean", "bool"}, {"int", "i32"}, {"float", "f64"}, {"str", "String"}, {"any", "Box<dyn std::any::Any>"}, {"set", "HashSet"}, {"tuple", ""} }
        public static readonly dynamic _RUST_BUILTINS = null;
        // original module constant _BINARY_OPS = new Dictionary<string, string> { {"and", "&&"}, {"or", "||"}, {"===", "=="}, {"!==", "!="}, {"is", "=="}, {"is not", "!="}, {"//", "/"}, {"mod", "%"} }
        public static readonly dynamic _BINARY_OPS = null;
        // original module constant _UNARY_OPS = new Dictionary<string, string> { {"not", "!"}, {"!", "!"}, {"~", "!"} }
        public static readonly dynamic _UNARY_OPS = null;
        // original module constant _PRINT_NAMES = new HashSet<string> { "print", "println", "printf", "console.log", "Console.WriteLine" }
        public static readonly dynamic _PRINT_NAMES = null;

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
        // Structural / duck typing (shared by expressions, declarations and assembly)
        // 
        // Rust has traits, not Python structural tests.  The helpers below turn IR
        // ``VType(kind="duck")`` values into either a declared protocol's trait name or
        // a generated inline trait.  They never emit Python spelling.
        // ---------------------------------------------------------------------------
        /// Accept a VType or its JSON/dumped mapping form.
        public static dynamic _as_vtype(object value)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(value, vibeir.dynamic))  // cross-module type(s): VType
            {
                return value;
            }
            if (isinstance(value, dict))
            {
                return vibeir.dynamic(/* name */ ((value["name"] || "any")).ToString(), /* original */ ((value["original"] || "")).ToString(), /* args */ (value["args"] || new List<dynamic>()).Select(v => _as_vtype(v)).Where(a => a).Select(a => a).ToList(), /* kind */ ((value["kind"] || "nominal")).ToString(), /* members */ (value["members"] || new List<dynamic>()).Select(v => _as_member(v)).Where(m => m).Select(m => m).ToList());  // cross-module type(s): VType
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _as_vtype");
        }

        public static dynamic _as_param(object value)  // cross-module type(s): Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(value, vibeir.dynamic))  // cross-module type(s): Param
            {
                return value;
            }
            if (isinstance(value, dict))
            {
                return vibeir.dynamic(/* name */ ((value["name"] || "_")).ToString(), /* vtype */ _as_vtype(value["vtype"]));  // cross-module type(s): Param
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _as_param");
        }

        public static dynamic _as_member(object value)  // cross-module type(s): Member
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(value, vibeir.dynamic))  // cross-module type(s): Member
            {
                return value;
            }
            if (isinstance(value, dict))
            {
                return vibeir.dynamic(/* name */ ((value["name"] || "_")).ToString(), /* is_method */ Convert.ToBoolean(value["is_method"]), /* params */ (value["params"] || new List<dynamic>()).Select(v => _as_param(v)).Where(p => p).Select(p => p).ToList(), /* return_type */ _as_vtype(value["return_type"]), /* vtype */ _as_vtype(value["vtype"]));  // cross-module type(s): Member
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _as_member");
        }

        public static bool _is_duck(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((vtype != null) && ((vtype.kind || "nominal").ToLower() == "duck"));
        #endif
            throw new System.NotImplementedException("bulk build: _is_duck");
        }

        public static bool _is_dynamic(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((vtype != null) && ((vtype.kind || "nominal").ToLower() == "dynamic"));
        #endif
            throw new System.NotImplementedException("bulk build: _is_dynamic");
        }

        public static List<dynamic> _duck_members(dynamic vtype)  // cross-module type(s): Member, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_is_duck(vtype)) ? ((vtype.members || new List<dynamic>())) : (new List<dynamic>()).Select(v => _as_member(v)).Where(m => m).Select(m => m).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _duck_members");
        }

        public static List<dynamic> _protocol_decls(object ctx)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if (c == null)
            {
                return new List<dynamic>();
            }
            return (getattr(c, "types", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()).Values.Where(td => (getattr(td, "kind", "") || "class").ToLower() == "protocol").Select(td => td).ToList();
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_decls");
        }

        public static HashSet<object> _protocol_member_names(dynamic td)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var names = (td.methods || new List<dynamic>()).Select(m => (m.name).ToString()).ToList();
            names.UnionWith((td.fields || new List<dynamic>()).Select(f => (f.name).ToString()));
            return names;
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_member_names");
        }

        /// True when a protocol declares data attributes (not just methods).
        public static bool _protocol_has_attributes(dynamic td)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (Convert.ToBoolean((td.fields || new List<dynamic>())) || (td.methods || new List<dynamic>()).Select(m => (getattr(m, "is_method", true) == false)).Any(null));
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_has_attributes");
        }

        /// Find the declared protocol a duck type refers to (name, then member set).
        public static dynamic _match_protocol(object ctx, dynamic vtype)  // cross-module type(s): TypeDecl, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!_is_duck(vtype))
            {
                return null;
            }
            var decls = _protocol_decls(ctx);
            var hints = ((vtype.original || ""), (vtype.name || "")).Where(spelling => spelling && (spelling.ToLower() != "any")).Select(spelling => _rust_name(spelling)).ToList();
            foreach (var td in decls)
            {
                if (hints.Contains(_rust_name(td.name)))
                {
                    return td;
                }
            }
            var wanted = _duck_members(vtype).Select(m => (m.name).ToString()).ToList();
            if (wanted)
            {
                foreach (var td in decls)
                {
                    if (_protocol_member_names(td) == wanted)
                    {
                        return td;
                    }
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _match_protocol");
        }

        public static string _pascal(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return string.Join("", _snake(name).Split("_").Where(part => part).Select(part => (part[/* :1 */ null].ToUpper() + part[/* 1: */ null])));
        #endif
            throw new System.NotImplementedException("bulk build: _pascal");
        }

        /// Resolve an attribute member's type, preferring a declared protocol field.
        /// 
        /// Inferred duck members often carry ``dynamic`` for attributes because the
        /// plain field read gives no type information.  A matching protocol's annotated
        /// field is more precise and must be used so generated accessor signatures
        /// agree with the implementing struct.
        public static dynamic _attribute_member_type(object ctx, dynamic member)  // cross-module type(s): Member, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var vtype = member.vtype;
            if ((vtype == null) || (_canon(vtype) == "any"))
            {
                foreach (var declared in _protocol_decls(ctx))
                {
                    foreach (var field in (declared.fields || new List<dynamic>()))
                    {
                        if (((field.name).ToString() == (member.name).ToString()) && (field.vtype != null))
                        {
                            return field.vtype;
                        }
                    }
                }
            }
            return vtype;
        #endif
            throw new System.NotImplementedException("bulk build: _attribute_member_type");
        }

        /// Infer a stub's return type from concrete methods/functions with that name.
        /// 
        /// A structural member inferred from ``obj.method()`` often carries no
        /// ``return_type`` even though every implementation is annotated.  Rust traits
        /// must state their return type, so consult the signatures present in the
        /// module before falling back to ``()``.
        public static dynamic _impl_return_vtype(object ctx, object name)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if (c == null)
            {
                return null;
            }
            var key = ((name || "")).ToString();
            foreach (var td in (getattr(c, "types", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()).Values)
            {
                foreach (var method in (td.methods || new List<dynamic>()))
                {
                    if ((((method.name).ToString() == key) && (method.return_type != null)) && (_canon(method.return_type) != "void"))
                    {
                        return method.return_type;
                    }
                }
            }
            foreach (var registry in ("functions", "methods"))
            {
                var fn = (getattr(c, registry, new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>())[key];
                if (((fn != null) && (fn.return_type != null)) && (_canon(fn.return_type) != "void"))
                {
                    return fn.return_type;
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _impl_return_vtype");
        }

        /// Render one trait method signature; attributes become accessor methods.
        public static string _inline_member_signature(dynamic member, object ctx = null)  // cross-module type(s): Member
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = _rust_name(member.name);
            if (!member.is_method)
            {
                var hint = _rust_type(_attribute_member_type(ctx, member));
                return ("fn %s(&self) -> %s;" % (name, hint));
            }
            List<string> @params = new List<string>();
            foreach (var param in (member.@params || new List<dynamic>()))
            {
                hint = ((param.vtype != null)) ? (_rust_type(param.vtype)) : ("Box<dyn std::any::Any>");
                @params.Add(("%s: %s" % (_rust_name(param.name), hint)));
            }
            var ret = (member.return_type || _impl_return_vtype(ctx, member.name));
            var tail = (((ret != null) && (_canon(ret) != "void"))) ? ((" -> %s" % _rust_type(ret))) : (" -> ()");
            var receiver = string.Join(", ", @params);
            return ("fn %s(&self%s)%s;" % (name, (receiver) ? ((", " + receiver)) : (""), tail));
        #endif
            throw new System.NotImplementedException("bulk build: _inline_member_signature");
        }

        /// Generic bounds and inline traits needed by *fn* (cached, deterministic).
        public static Dictionary<string, object> _duck_plan(object ctx, dynamic fn)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if (c == null)
            {
                return new Dictionary<string, dynamic> { {"generics", new List<dynamic>()}, {"param_types", new Dictionary<dynamic, dynamic>()}, {"traits", new List<dynamic>()} };
            }
            var cache = getattr(c, "_duck_plans", null);
            if (cache == null)
            {
                cache = new Dictionary<dynamic, dynamic>();
                c._duck_plans = cache;
            }
            var key = id(fn);
            if (/* membership helper: cache */ false)
            {
                return cache[key];
            }
            Dictionary<string, object> plans = new Dictionary<string, object> { {"generics", new List<dynamic>()}, {"param_types", new Dictionary<string, object>()}, {"traits", new List<dynamic>()} };
            Dictionary<string, object> sigs = getattr(c, "_duck_trait_sigs", null);
            if (sigs == null)
            {
                sigs = new Dictionary<dynamic, dynamic>();
                c._duck_trait_sigs = sigs;
            }
            Dictionary<string, object> trait_members = getattr(c, "_duck_trait_members", null);
            if (trait_members == null)
            {
                trait_members = new Dictionary<dynamic, dynamic>();
                c._duck_trait_members = trait_members;
            }
            var used = (getattr(c, "types", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()).Values.Select(td => _rust_name(td.name)).ToList();
            var names = ("T", "U", "V", "W", "X", "Y", "Z");
            foreach (var index_param in enumerate((fn.@params || new List<dynamic>())))
            {
                var vtype = param.vtype;
                if (!_is_duck(vtype))
                {
                    continue;
                }
                var declared = _match_protocol(c, vtype);
                if (declared != null)
                {
                    var trait = _rust_name(declared.name);
                } else {
                    var label = ((vtype.original || vtype.name) || "").Trim();
                    var @base = ((label && (label.ToLower() != "any"))) ? (_pascal(label)) : ("");
                    if (@base.Length == 0)
                    {
                        @base = (string.Join("", _duck_members(vtype).Select(m => _pascal(m.name)).OrderBy(x => x).ToList()) || "Duck");
                        if (@base.EndsWith("Duck").Length == 0)
                        {
                            @base = (@base + "Duck");
                        }
                    }
                    trait = @base;
                    var suffix = 2;
                    while (used.Contains(trait))
                    {
                        trait = ("%s%d" % (@base, suffix));
                        suffix = (suffix + 1);
                    }
                    used.Add(trait);
                    if (!(/* membership helper: sigs */ false))
                    {
                        sigs[trait] = _duck_members(vtype).Select(m => _inline_member_signature(m, c)).ToList();
                    }
                    if (!(/* membership helper: trait_members */ false))
                    {
                        trait_members[trait] = _duck_members(vtype).Select(m => vibeir.dynamic(/* name */ (m.name).ToString(), /* is_method */ Convert.ToBoolean(m.is_method), /* params */ list((m.@params || new List<dynamic>())), /* return_type */ (m.return_type || _impl_return_vtype(c, m.name)), /* vtype */ m.vtype)).ToList();  // cross-module type(s): Member
                    }
                    if (!(/* membership helper: plans["traits"] */ false))
                    {
                        plans["traits"].Add(trait);
                    }
                }
                var position = plans["generics"].Count;
                var generic = ((position < names.Count)) ? (names[position]) : (("T%d" % (position + 1)));
                plans["generics"].Add(("%s: %s" % (generic, trait)));
                // Borrow structural parameters: taking them by value would move the
                // caller's object and make repeated use of the same value impossible.
                plans["param_types"][index] = ("&" + generic);
            }
            cache[key] = plans;
            return plans;
        #endif
            throw new System.NotImplementedException("bulk build: _duck_plan");
        }

        /// Emit one generated structural trait at module level.
        public static List<string> _duck_trait_lines(object ctx, string name, string owner = "")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> sigs = ((getattr(ctx, "_duck_trait_sigs", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>())[name] || new List<string>());
            List<string> lines = new List<string>();
            if (owner)
            {
                lines.Add(("// structural requirement for %s" % owner));
            }
            lines.Add(("pub trait %s {" % name));
            lines.AddRange(sigs.Select(sig => ("    " + sig)));
            if (!sigs)
            {
                lines.Add("    // no required members");
            }
            lines.Add("}");
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _duck_trait_lines");
        }

        /// Implement a generated structural trait for every matching class.
        /// 
        /// Rust traits are nominal, so the trait generated from a Python duck type is
        /// useless unless a concrete class explicitly implements it.  The signatures
        /// are copied verbatim from the trait declaration, then each method delegates
        /// to the inherent method (or field) already emitted for the class.
        public static List<string> _duck_trait_impl_lines(object ctx, string name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if (c == null)
            {
                return new List<dynamic>();
            }
            List<string> sigs = ((getattr(c, "_duck_trait_sigs", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>())[name] || new List<string>());
            if (!sigs)
            {
                return new List<dynamic>();
            }
            Dictionary<string, object> required = new Dictionary<string, object>();
            foreach (var sig in sigs)
            {
                var match = _TRAIT_METHOD_RE.match(sig);
                if (match == null)
                {
                    continue;
                }
                var arg_names = _split_generics((match.group(2) || "")).Select(part => part.Split(":", 1)[0].Trim()).ToList();
                required[match.group(1)] = (arg_names, sig);
            }
            if (!required)
            {
                return new List<dynamic>();
            }
            List<string> lines = new List<string>();
            foreach (var td in (getattr(c, "types", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()).Values)
            {
                if (!(System.Linq.Enumerable.Contains<object>(new object[] { "class", "struct", "record" }, (td.kind || "class").ToLower())))
                {
                    continue;
                }
                var own = /* {str(m.name): m for m in td.methods or [] if getattr(m, 'is_method', True)} */ null;
                var fields = (td.fields || new List<dynamic>()).Select(f => (f.name).ToString()).ToList();
                if (!required.Select(member => ((/* membership helper: own */ false) || (fields.Contains(member)))).All(null))
                {
                    continue;
                }
                lines.Add("");
                lines.Add(("impl %s for %s {" % (name, _rust_name(td.name))));
                foreach (var member_name_arg_names_sig in required)
                {
                    lines.Add((("    " + sig[/* :-1 */ null]) + " {"));
                    if ((fields.Contains(member_name)) && !(/* membership helper: own */ false))
                    {
                        lines.Add(("        self.%s" % _rust_name(member_name)));
                    } else {
                        var args = string.Join(", ", (new List<string> { "self" } + arg_names.Select(p => _rust_name(p)).ToList()));
                        lines.Add(("        %s::%s(%s)" % (_rust_name(td.name), _rust_name(member_name), args)));
                    }
                    lines.Add("    }");
                }
                lines.Add("}");
            }
            return lines;
        #endif
            throw new System.NotImplementedException("bulk build: _duck_trait_impl_lines");
        }

        public static string _protocol_label(object value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(value, str))
            {
                return value.Trim().rsplit(".", 1)[-1];
            }
            var vtype = _as_vtype(value);
            if (vtype != null)
            {
                return ((vtype.original || vtype.name) || "").Trim().rsplit(".", 1)[-1];
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_label");
        }

        public static bool _static_has_member(object ctx, dynamic target, string name)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var vtype = _infer_vtype(ctx, target);
            return (_is_duck(vtype) && (_duck_members(vtype).Select(m => (m.name).ToString()).ToList().Contains(name)));
        #endif
            throw new System.NotImplementedException("bulk build: _static_has_member");
        }

        public static bool _static_matches_protocol(object ctx, dynamic target, string label)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var vtype = _infer_vtype(ctx, target);
            if (!_is_duck(vtype) || label.Length == 0)
            {
                return false;
            }
            var hints = ((vtype.original || ""), (vtype.name || "")).Where(spelling => spelling && (spelling.ToLower() != "any")).Select(spelling => _rust_name(spelling)).ToList();
            var wanted = _rust_name(label);
            if (hints.Contains(wanted))
            {
                return true;
            }
            var declared = _match_protocol(ctx, vtype);
            return ((declared != null) && (_rust_name(declared.name) == wanted));
        #endif
            throw new System.NotImplementedException("bulk build: _static_matches_protocol");
        }

        /// True when ``target.name`` is a structural attribute, not a struct field.
        /// 
        /// Rust traits cannot expose fields directly; attributes on a duck receiver are
        /// rendered through an accessor method instead.  Both inferred duck members
        /// and declared protocol fields count as attributes.
        public static bool _duck_attribute(object ctx, dynamic target, string name)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var vtype = _infer_vtype(ctx, target);
            foreach (var member in _duck_members(vtype))
            {
                if (((member.name).ToString() == name) && !member.is_method)
                {
                    return true;
                }
            }
            var declared = _match_protocol(ctx, vtype);
            return ((declared != null) && (declared.fields || new List<dynamic>()).Select(field => ((field.name).ToString() == name)).Any(null));
        #endif
            throw new System.NotImplementedException("bulk build: _duck_attribute");
        }

        /// Initializer for a struct field: ``Param.default`` when present.
        public static string _field_init(object ctx, dynamic field)  // cross-module type(s): Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @default = getattr(field, "default", null);
            if (@default != null)
            {
                var rendered = expr(ctx, @default);
                if (((_canon(field.vtype) == "str") && (getattr(@default, "kind", "") == "literal")) && isinstance(getattr(@default, "value", null), str))
                {
                    rendered = (rendered + ".to_string()");
                }
                return rendered;
            }
            return _default_init(field.vtype);
        #endif
            throw new System.NotImplementedException("bulk build: _field_init");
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

        public static string _snake(string name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var s = re.sub("[^0-9A-Za-z]+", "_", (name).ToString());
            s = re.sub("(.)([A-Z][a-z]+)", "\\1_\\2", s);
            s = re.sub("([a-z0-9])([A-Z])", "\\1_\\2", s);
            s = re.sub("_+", "_", s).Trim("_").ToLower();
            if (!s)
            {
                return "_";
            }
            if (s[0].isdigit())
            {
                s = ("_" + s);
            }
            return s;
        #endif
            throw new System.NotImplementedException("bulk build: _snake");
        }

        /// Keep valid original names; only repair truly invalid / keyword names.
        public static string _rust_name(object name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var n = ((name || "")).ToString();
            if (n.Length == 0)
            {
                return "_";
            }
            if (re.fullmatch("[A-Za-z_][A-Za-z0-9_]*", n) && !(Program._RUST_KEYWORDS.Contains(n)))
            {
                return n;
            }
            n = _snake(n);
            if ((Program._RUST_KEYWORDS.Contains(n)) || (System.Linq.Enumerable.Contains<object>(new object[] { "self", "Self" }, n)))
            {
                n = (n + "_");
            }
            return n;
        #endif
            throw new System.NotImplementedException("bulk build: _rust_name");
        }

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

        public static string _rust_type(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (vtype == null)
            {
                return "Box<dyn std::any::Any>";
            }
            if (_is_dynamic(vtype))
            {
                return "Box<dyn std::any::Any> /* dynamic value */";
            }
            if (_is_duck(vtype))
            {
                // Outside a generic parameter a structural value is a trait object.
                var hint = ((vtype.original || vtype.name) || "").Trim();
                if (hint && (hint.ToLower() != "any"))
                {
                    return ("Box<dyn %s>" % _rust_name(hint));
                }
                return "Box<dyn std::any::Any> /* structural value */";
            }
            var name = _canon(vtype);
            var args = _generic_args(vtype);
            if (name == "list")
            {
                return ("Vec<%s>" % _rust_type((args) ? (args[0]) : (null)));
            }
            if (name == "dict")
            {
                var key = ((args.Count > 0)) ? (args[0]) : (null);
                var val = ((args.Count > 1)) ? (args[1]) : (null);
                return ("HashMap<%s, %s>" % (_rust_type(key), _rust_type(val)));
            }
            if (name == "set")
            {
                return ("HashSet<%s>" % _rust_type((args) ? (args[0]) : (null)));
            }
            if (name == "tuple")
            {
                if (args.Count == 0)
                {
                    return "()";
                }
                return ("(%s)" % string.Join(", ", args.Select(a => _rust_type(a))));
            }
            if (Program._RUST_BUILTINS.ContainsKey(name))
            {
                var spelling = Program._RUST_BUILTINS[name];
                return (spelling) ? (spelling) : ("()");
            }
            if (args)
            {
                return ("%s<%s>" % (name, string.Join(", ", args.Select(a => _rust_type(a)))));
            }
            return name;
        #endif
            throw new System.NotImplementedException("bulk build: _rust_type");
        }

        public static bool _void_type(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ((vtype == null) || (_canon(vtype) == "void"));
        #endif
            throw new System.NotImplementedException("bulk build: _void_type");
        }

        /// Rust value used to initialise an otherwise unassigned field.
        public static string _default_init(dynamic vtype)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = _canon(vtype);
            if (name == "str")
            {
                return "String::new()";
            }
            if (name == "int")
            {
                return "0";
            }
            if (name == "float")
            {
                return "0.0";
            }
            if (name == "bool")
            {
                return "false";
            }
            if (name == "list")
            {
                return "Vec::new()";
            }
            if (name == "dict")
            {
                return "HashMap::new()";
            }
            if (name == "set")
            {
                return "HashSet::new()";
            }
            return "Default::default()";
        #endif
            throw new System.NotImplementedException("bulk build: _default_init");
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

        /// Best-effort type inference for collection and numeric operations.
        public static dynamic _infer_vtype(object ctx, dynamic node)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return null;
            }
            var c = _context(ctx);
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
                return _infer_vtype(c, node.target);
            }
            if (node.kind == "new")
            {
                if (node.vtype != null)
                {
                    return node.vtype;
                }
                var container = ((node.value || "")).ToString().ToLower();
                if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "tuple", "set" }, container))
                {
                    var args = (node.args || new List<dynamic>()).Select(a => (_infer_vtype(c, a) || _vtype("any"))).ToList();
                    return _vtype("list", args);
                }
                if (container == "dict")
                {
                    return _vtype("dict");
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
                if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "sorted" }, name))
                {
                    return _vtype("list");
                }
                if (node.target != null)
                {
                    return _infer_vtype(c, node.target);
                }
            }
            if ((node.kind == "conditional") && isinstance(node.data, dict))
            {
                return _infer_vtype(c, node.data["then"]);
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _infer_vtype");
        }

        /// Return type of a member on a structural value.
        /// 
        /// Frontends often leave the ``Member.return_type`` of an inferred duck member
        /// empty.  In that case the matching method of the declared protocol supplies
        /// the type, which is the most specific information available in the IR.
        public static dynamic _member_return_type(object ctx, dynamic vtype, string name)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var member in _duck_members(vtype))
            {
                if (((member.name).ToString() == name) && (member.return_type != null))
                {
                    if (_canon(member.return_type) != "void")
                    {
                        return member.return_type;
                    }
                }
            }
            var declared = _match_protocol(ctx, vtype);
            if (declared != null)
            {
                foreach (var method in (declared.methods || new List<dynamic>()))
                {
                    if ((((method.name).ToString() == name) && (method.return_type != null)) && (_canon(method.return_type) != "void"))
                    {
                        return method.return_type;
                    }
                }
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _member_return_type");
        }

        /// Infer the VType of a returned expression, or ``None`` when unknown.
        public static dynamic _infer_expr_vtype(object ctx, dynamic node)  // cross-module type(s): Expr, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return null;
            }
            if (node.kind == "typecheck")
            {
                return _vtype("bool");
            }
            if (node.kind == "fstring")
            {
                return _vtype("str");
            }
            if (node.kind == "binary")
            {
                if (/* membership helper: _BOOL_RESULT_OPS */ false)
                {
                    return _vtype("bool");
                }
                var left = _infer_expr_vtype(ctx, node.left);
                if ((left != null) && !(System.Linq.Enumerable.Contains<object>(new object[] { "any", "void" }, _canon(left))))
                {
                    return left;
                }
                return _infer_expr_vtype(ctx, node.right);
            }
            if (node.kind == "unary")
            {
                if (System.Linq.Enumerable.Contains<object>(new object[] { "not", "!" }, ((node.op || "")).ToString()))
                {
                    return _vtype("bool");
                }
                return _infer_expr_vtype(ctx, node.right);
            }
            if (((node.kind == "call") && (node.target != null)) && (node.target.kind == "field"))
            {
                var owner = _infer_vtype(ctx, node.target.target);
                if (_is_duck(owner))
                {
                    var found = _member_return_type(ctx, owner, ((node.target.value || "")).ToString());
                    if (found != null)
                    {
                        return found;
                    }
                }
            }
            if ((node.kind == "conditional") && isinstance(node.data, dict))
            {
                return (_infer_expr_vtype(ctx, node.data["then"]) || _infer_expr_vtype(ctx, node.data["else"]));
            }
            if (node.kind == "comprehension")
            {
                return _vtype("list");
            }
            return _infer_vtype(ctx, node);
        #endif
            throw new System.NotImplementedException("bulk build: _infer_expr_vtype");
        }

        /// Return the inferred return type of *fn*, or ``None`` for a void function.
        /// 
        /// A bare ``return;`` is ignored: value returns win.  Conflicting or unknown
        /// value types degrade to ``any`` (``Box<dyn std::any::Any>``) so the emitted
        /// signature can never be ``()`` while the body returns a value.
        public static dynamic _infer_return_vtype(object ctx, dynamic fn)  // cross-module type(s): Function, VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            var saved_vars = (c) ? (dict((getattr(c, "vars", new Dictionary<dynamic, dynamic>()) || new Dictionary<dynamic, dynamic>()))) : (new Dictionary<dynamic, dynamic>());
            if (c != null)
            {
                foreach (var param in (fn.@params || new List<dynamic>()))
                {
                    if (!(System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, (param.name).ToString())))
                    {
                        c.vars[(param.name).ToString()] = param.vtype;
                    }
                }
            }
            try
            {
                dynamic inferred = null;  // cross-module type(s): VType
                foreach (var stmt in _iter_stmts(fn.body))
                {
                    if (c != null)
                    {
                        // Track local variables so ``return values`` resolves to the
                        // collection built earlier in the function instead of ``any``.
                        if (stmt.kind == "var")
                        {
                            var local = (stmt.vtype || ((stmt.expr != null)) ? (_infer_expr_vtype(c, stmt.expr)) : (null));
                            c.vars[(stmt.name).ToString()] = local;
                            continue;
                        }
                        if (stmt.kind == "for")
                        {
                            var source = _infer_expr_vtype(c, stmt.expr);
                            var args = _generic_args(source);
                            c.vars[(stmt.name).ToString()] = (args) ? (args[0]) : (null);
                            continue;
                        }
                        if ((((((stmt.kind == "expr") && (stmt.expr != null)) && (stmt.expr.kind == "builtin")) && (System.Linq.Enumerable.Contains<object>(new object[] { "append", "add", "push" }, (stmt.expr.value).ToString().ToLower()))) && (stmt.expr.target != null)) && (stmt.expr.target.kind == "ident"))
                        {
                            var container = c.vars[(stmt.expr.target.value).ToString()];
                            if (((container != null) && (System.Linq.Enumerable.Contains<object>(new object[] { "list", "set" }, _canon(container)))) && stmt.expr.args)
                            {
                                var element = _infer_expr_vtype(c, stmt.expr.args[0]);
                                if (element != null)
                                {
                                    var old = _generic_args(container);
                                    if (old.Count == 0 || (_canon(old[0]) == "any"))
                                    {
                                        c.vars[(stmt.expr.target.value).ToString()] = vibeir.dynamic(/* name */ container.name, /* original */ container.original, /* args */ new List<dynamic> { element }, /* kind */ container.kind, /* members */ list((container.members || new List<dynamic>())));  // cross-module type(s): VType
                                    }
                                }
                            }
                            continue;
                        }
                    }
                    if ((stmt.kind != "return") || (stmt.expr == null))
                    {
                        continue;
                    }
                    var found = (_infer_expr_vtype(c, stmt.expr) || _vtype("any"));
                    if (inferred == null)
                    {
                        inferred = found;
                    } else {
                        if (_canon(inferred) != _canon(found))
                        {
                            inferred = _vtype("any");
                        }
                    }
                }
                return inferred;
            }
            finally
            {
                if (c != null)
                {
                    c.vars = saved_vars;
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _infer_return_vtype");
        }

        public static string _typecheck_owner(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = getattr(node, "target", null);
            if ((target != null) && (getattr(target, "kind", "") == "ident"))
            {
                return ((target.value || "")).ToString();
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _typecheck_owner");
        }

        /// Refine a dynamic parameter used in structural tests into a duck type.
        /// 
        /// A parameter that is only tested with ``hasattr`` / ``isinstance`` is a
        /// structural parameter in all but name.  Promoting it lets the Rust backend
        /// express the check as a generic trait bound (and emit ``true`` when the
        /// bound is statically known) instead of an always-false dynamic check.
        public static void _promote_dynamic_params(object ctx, dynamic fn)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var c = _context(ctx);
            if ((c == null) || Convert.ToBoolean(getattr(fn, "is_entry", false)))
            {
                return;
            }
            foreach (var param in (fn.@params || new List<dynamic>()))
            {
                if (!_is_dynamic(param.vtype))
                {
                    continue;
                }
                var name = (param.name).ToString();
                List<string> members = new List<string>();
                List<string> protocols = new List<string>();
                foreach (var stmt in _iter_stmts(fn.body))
                {
                    foreach (var root in (stmt.expr, stmt.cond, stmt.target))
                    {
                        foreach (var sub in _iter_exprs(root))
                        {
                            if ((sub.kind != "typecheck") || (_typecheck_owner(sub) != name))
                            {
                                continue;
                            }
                            var op = ((sub.value || "")).ToString().ToLower();
                            var data = (sub.data || new Dictionary<dynamic, dynamic>());
                            if (op == "hasattr")
                            {
                                var member = ((data["name"] || "")).ToString();
                                if (member)
                                {
                                    members.Add(member);
                                }
                            } else {
                                if (op == "duck")
                                {
                                    foreach (var raw in (data["members"] || new List<dynamic>()))
                                    {
                                        var member_node = _as_member(raw);
                                        if (member_node != null)
                                        {
                                            members.Add((member_node.name).ToString());
                                        }
                                    }
                                } else {
                                    if (op == "isinstance")
                                    {
                                        var label = _protocol_label(data["type"]);
                                        if (label)
                                        {
                                            protocols.Add(label);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if (!members && !protocols)
                {
                    continue;
                }
                var declared = null;
                if (protocols)
                {
                    var wanted = _rust_name(protocols[0]);
                    declared = next((c.types || new Dictionary<dynamic, dynamic>()).Values.Where(td => ((td.kind || "class").ToLower() == "protocol") && (_rust_name(td.name) == wanted)).Select(td => td), null);
                }
                if ((declared == null) && members)
                {
                    // A bare ``hasattr(o, "fly")`` names no protocol, but a declared
                    // protocol that requires the same member gives Rust a real trait
                    // bound.  Without it the parameter would be an unconstrained
                    // ``Box<dyn Any>`` and the check could never be compiled as true.
                    declared = next((c.types || new Dictionary<dynamic, dynamic>()).Values.Where(td => (((td.kind || "class").ToLower() == "protocol") && _protocol_has_attributes(td)) && (set(members) <= _protocol_member_names(td))).Select(td => td), null);
                }
                if (declared == null)
                {
                    // Without a declared protocol there is no Rust trait to bind; keep
                    // the dynamic parameter rather than inventing an unimplementable one.
                    continue;
                }
                var duck_members = (declared.methods || new List<dynamic>()).Where(m => getattr(m, "is_method", true)).Select(m => vibeir.dynamic(/* name */ (m.name).ToString(), /* is_method */ true, /* params */ (m.@params || new List<dynamic>()).Select(p => vibeir.dynamic(/* name */ (p.name).ToString(), /* vtype */ p.vtype)).ToList(), /* return_type */ m.return_type)).ToList();  // cross-module type(s): Member, Param
                duck_members.AddRange((declared.fields || new List<dynamic>()).Select(f => vibeir.dynamic(/* name */ (f.name).ToString(), /* is_method */ false, /* vtype */ f.vtype)));  // cross-module type(s): Member
                param.vtype = vibeir.dynamic(/* name */ "any", /* original */ (declared.name).ToString(), /* args */ new List<dynamic>(), /* kind */ "duck", /* members */ duck_members);  // cross-module type(s): VType
            }
        #endif
            throw new System.NotImplementedException("bulk build: _promote_dynamic_params");
        }

        public static bool _is_str_expr(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (_canon(_infer_vtype(ctx, node)) == "str");
        #endif
            throw new System.NotImplementedException("bulk build: _is_str_expr");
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

        public static void _iter_exprs(dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!isinstance(node, vibeir.dynamic))  // cross-module type(s): Expr
            {
                return;
            }
            /* (yield node) */ null;
            foreach (var child in (getattr(node, "target", null), getattr(node, "left", null), getattr(node, "right", null), getattr(node, "cond", null)))
            {
                /* (yield from _iter_exprs(child)) */ null;
            }
            foreach (var arg in (node.args || new List<dynamic>()))
            {
                /* (yield from _iter_exprs(arg)) */ null;
            }
            if (isinstance(node.data, dict))
            {
                foreach (var value in node.data.Values)
                {
                    if (isinstance(value, vibeir.dynamic))  // cross-module type(s): Expr
                    {
                        /* (yield from _iter_exprs(value)) */ null;
                    } else {
                        if (isinstance(value, (list, tuple)))
                        {
                            foreach (var item in value)
                            {
                                if (isinstance(item, (list, tuple)) && (item.Count == 2))
                                {
                                    /* (yield from _iter_exprs(item[1])) */ null;
                                } else {
                                    /* (yield from _iter_exprs(item)) */ null;
                                }
                            }
                        }
                    }
                }
            }
        #endif
            throw new System.NotImplementedException("bulk build: _iter_exprs");
        }

        /// True when the method body writes through its receiver.
        public static bool _needs_mut_self(dynamic fn)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            foreach (var stmt in _iter_stmts(fn.body))
            {
                if ((stmt.kind == "assign") && (stmt.target != null))
                {
                    if (_field_target_name(stmt.target))
                    {
                        return true;
                    }
                }
                foreach (var expr_node in _iter_exprs(stmt.expr))
                {
                    if (((expr_node.kind == "builtin") && (System.Linq.Enumerable.Contains<object>(new object[] { "append", "extend", "insert", "remove", "pop", "clear", "sort", "reverse", "add", "discard", "update", "write" }, expr_node.value))) && _field_target_name(expr_node.target))
                    {
                        return true;
                    }
                }
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _needs_mut_self");
        }

        /// Explicit fields plus ``self.x = ...`` assignments in ``__init__``.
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
                    fields.Add(vibeir.dynamic(/* name */ name, /* vtype */ infer(stmt.expr, pmap)));  // cross-module type(s): Param
                    known.Add(name);
                }
            }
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
                        local_vars[stmt.name] = (stmt.vtype || infer(stmt.expr, local_vars));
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
                    var element = infer((expr_node.args) ? (expr_node.args[0]) : (null), local_vars);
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
        // Generic IR walking (for auto-import detection)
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

        // ---------------------------------------------------------------------------
        // Literals / operators
        // ---------------------------------------------------------------------------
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
                                                    @out.Add(("\\u{%x}" % code));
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

        public static string _rust_string(string value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (("\"" + _escape_text(value)) + "\"");
        #endif
            throw new System.NotImplementedException("bulk build: _rust_string");
        }

        public static string _float_lit(double value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (math.isinf(value))
            {
                return ((value > 0)) ? ("f64::INFINITY") : ("f64::NEG_INFINITY");
            }
            if (math.isnan(value))
            {
                return "f64::NAN";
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

        public static bool _is_print(dynamic expr)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = expr.target;
            return ((((expr.kind == "call") && (target != null)) && (target.kind == "ident")) && (Program._PRINT_NAMES.Contains((target.value).ToString())));
        #endif
            throw new System.NotImplementedException("bulk build: _is_print");
        }

        /// Return the Rust format trait to use for *node* (``""`` or ``"?"``).
        /// 
        /// ``Vec``/``HashMap``/``HashSet``/tuples and dynamic values cannot be
        /// formatted with ``Display``; they need ``Debug``.  Scalars and values whose
        /// type is unknown keep the default formatter so existing output (notably
        /// ``println!("Hello, World!")``) stays byte-for-byte identical.
        public static string _fmt_spec(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (node == null)
            {
                return "";
            }
            var vtype = _infer_vtype(ctx, node);
            if (vtype == null)
            {
                vtype = _infer_expr_vtype(ctx, node);
            }
            if (vtype == null)
            {
                return "";
            }
            var kind = (getattr(vtype, "kind", "nominal") || "nominal").ToLower();
            if (((System.Linq.Enumerable.Contains<object>(new object[] { "dynamic", "duck" }, kind)) || (/* membership helper: _CONTAINER_CANON */ false)) || (_canon(vtype) == "any"))
            {
                return "?";
            }
            return "";
        #endif
            throw new System.NotImplementedException("bulk build: _fmt_spec");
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
            //         return 'None'
            //     case bool():
            //         return 'true' if value else 'false'
            //     case str():
            //         return _rust_string(value)
            //     case float():
            //         return _float_lit(value)
            //     case int():
            //         return str(value)
            //     case _:
            //         return _rust_string(str(value))
        #endif
            throw new System.NotImplementedException("bulk build: _literal");
        }

        public static string _ident(object _ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = ((node.value || "")).ToString();
            // Python's implicit receiver is a valid Rust method receiver.
            if (System.Linq.Enumerable.Contains<object>(new object[] { "self", "cls" }, name))
            {
                return "self";
            }
            return _rust_name(name);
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
                return ("(%s).pow(%s)" % (left, right));
            }
            if (node.op == "+")
            {
                // Python's ``str + str`` concatenates; Rust's ``String + &str`` does
                // not accept two owned Strings (or a literal on the left).  format!
                // works for every combination and always yields an owned String.
                var left_type = (_infer_vtype(ctx, node.left) || _infer_expr_vtype(ctx, node.left));
                var right_type = (_infer_vtype(ctx, node.right) || _infer_expr_vtype(ctx, node.right));
                if ((_canon(left_type) == "str") || (_canon(right_type) == "str"))
                {
                    return ("format!(\"{}{}\", %s, %s)" % (left, right));
                }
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
            if (op == "!")
            {
                var inferred = _infer_vtype(ctx, node.right);
                if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "dict", "set", "tuple", "str" }, _canon(inferred)))
                {
                    return ("%s.is_empty()" % inner);
                }
            }
            return ("%s%s" % (op, inner));
        #endif
            throw new System.NotImplementedException("bulk build: _unary");
        }

        /// Return (format string, rendered argument expressions) for an f-string.
        public static ValueTuple _format_parts(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var parts = (data["parts"] || new List<dynamic>());
            var specs = (data["format_specs"] || new Dictionary<dynamic, dynamic>());
            List<string> chunks = new List<string> { "\"" };
            List<string> args = new List<string>();
            foreach (var index_part in enumerate(parts))
            {
                (kind, payload) = ((isinstance(part, (tuple, list)) && (part.Count == 2))) ? (part) : (("text", (part).ToString()));
                if (kind == "text")
                {
                    chunks.Add(_escape_text(payload, interpolation: true));
                    continue;
                }
                var debug = (_fmt_spec(ctx, payload) == "?");
                var spec = specs[index];
                if (spec == null)
                {
                    spec = specs[(index).ToString()];
                }
                if (debug)
                {
                    var placeholder = "{:?}";
                } else {
                    if (spec)
                    {
                        var spec_text = (spec).ToString();
                        if (spec_text.EndsWith("f"))
                        {
                            spec_text = spec_text[/* :-1 */ null];
                        }
                        placeholder = ("{:%s}" % _escape_text(spec_text, interpolation: true));
                    } else {
                        placeholder = "{}";
                    }
                }
                chunks.Add(placeholder);
                args.Add(expr(ctx, payload));
            }
            chunks.Add("\"");
            return (string.Join("", chunks), args);
        #endif
            throw new System.NotImplementedException("bulk build: _format_parts");
        }

        public static string _fstring(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (fmt, args) = _format_parts(ctx, node);
            if (!args)
            {
                return fmt;
            }
            return ("format!(%s, %s)" % (fmt, string.Join(", ", args)));
        #endif
            throw new System.NotImplementedException("bulk build: _fstring");
        }

        public static string _print(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var args = (node.args || new List<dynamic>());
            if (!args)
            {
                return "println!()";
            }
            if (args.Count == 1)
            {
                var first = args[0];
                if ((first.kind == "literal") && isinstance(first.value, str))
                {
                    var text = first.value.Replace("{", "{{").Replace("}", "}}");
                    return ("println!(%s)" % _rust_string(text));
                }
                if (first.kind == "fstring")
                {
                    (fmt, values) = _format_parts(ctx, first);
                    if (values)
                    {
                        return ("println!(%s, %s)" % (fmt, string.Join(", ", values)));
                    }
                    return ("println!(%s)" % fmt);
                }
            }
            var specs = args.Select(a => ((_fmt_spec(ctx, a) != "?")) ? ("{}") : ("{:?}")).ToList();
            var placeholders = _rust_string(string.Join(" ", specs));
            var rendered = string.Join(", ", args.Select(a => expr(ctx, a)));
            return ("println!(%s, %s)" % (placeholders, rendered));
        #endif
            throw new System.NotImplementedException("bulk build: _print");
        }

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

        /// Render one call argument so it matches the callee's Rust parameter.
        public static string _adapt_arg(object ctx, dynamic arg, dynamic param, int param_index, Dictionary<string, object> generic_types)  // cross-module type(s): Expr, Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var rendered = expr(ctx, arg);
            var spelling = generic_types[param_index];
            if ((spelling && spelling.StartsWith("&")) && rendered.StartsWith("&").Length == 0)
            {
                rendered = ("&" + rendered);
            } else {
                if (((!(generic_types.ContainsKey(param_index)) && _is_dynamic(param.vtype)) && (_canon(_infer_vtype(ctx, arg)) != "any")) && rendered.StartsWith("Box::new(").Length == 0)
                {
                    rendered = ("Box::new(%s)" % rendered);
                }
            }
            // Rust string literals are ``&str`` while the canonical `str` type is an
            // owned ``String``; Python's ``"..."`` argument needs an explicit conversion.
            if ((((_canon(param.vtype) == "str") && rendered.StartsWith("\"")) && (arg.kind == "literal")) && isinstance(arg.value, str))
            {
                rendered = (rendered + ".to_string()");
            }
            return rendered;
        #endif
            throw new System.NotImplementedException("bulk build: _adapt_arg");
        }

        /// Rust has no named/default arguments: map both onto the callee signature.
        public static string _render_args(object ctx, dynamic node, List<dynamic> @params = null, string receiver = "", dynamic fn = null)  // cross-module type(s): Expr, Function, Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (positional, kwargs, stars) = _split_args(node);
            var sig_params = enumerate((@params || new List<dynamic>())).Where(index_p => !(System.Linq.Enumerable.Contains<object>(new object[] { receiver, "self", "cls" }, (p.name).ToString()))).Select(index_p => (index, p)).ToList();
            Dictionary<string, object> generic_types = new Dictionary<string, object>();
            if (fn != null)
            {
                generic_types = ((_duck_plan(ctx, fn) || new Dictionary<dynamic, dynamic>())["param_types"] || new Dictionary<dynamic, dynamic>());
            }
            // The function registry supplies the parameter list; build the Rust
            // argument vector in declaration order, filling omissions from defaults.
            Dictionary<string, object> by_position = new Dictionary<string, object>();
            foreach (var index_arg in enumerate(positional))
            {
                if (index < sig_params.Count)
                {
                    (param_index, param) = sig_params[index];
                    by_position[index] = _adapt_arg(ctx, arg, param, param_index, generic_types);
                } else {
                    by_position[index] = expr(ctx, arg);
                }
            }
            foreach (var name_value in kwargs)
            {
                var match = next(enumerate(sig_params).Where(position_index_param => (param.name).ToString() == (name).ToString()).Select(position_index_param => position), null);
                if (match == null)
                {
                    by_position[by_position.Count] = ("/* %s */ %s" % (_rust_name(name), expr(ctx, value)));
                    continue;
                }
                (param_index, param) = sig_params[match];
                var rendered = _adapt_arg(ctx, value, param, param_index, generic_types);
                by_position[match] = ("/* %s */ %s" % (_rust_name(name), rendered));
            }
            foreach (var position_param_index_param in enumerate(sig_params))
            {
                if (/* membership helper: by_position */ false)
                {
                    continue;
                }
                var @default = getattr(param, "default", null);
                if (@default != null)
                {
                    by_position[position] = _adapt_arg(ctx, @default, param, param_index, generic_types);
                }
            }
            var parts = by_position.OrderBy(x => x).ToList().Select(position => by_position[position]).ToList();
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
                if (ctor == null)
                {
                    // A class without an explicit __init__ still needs a usable
                    // constructor in Rust: emit a struct literal with default fields.
                    var fields = _synthesized_fields(c.types[name]);
                    var init = string.Join(", ", fields.Select(field => ("%s: %s" % (_rust_name((field.name).ToString()), _field_init(ctx, field)))));
                    return ("%s { %s }" % (_rust_name(name), init));
                }
                var @params = (ctor) ? (ctor.@params) : (null);
                var receiver = (ctor) ? (ctor.receiver) : ("");
                return ("%s::new(%s)" % (_rust_name(name), _render_args(ctx, node, @params, receiver, ctor)));
            }
            var target = ((node.target != null)) ? (expr(ctx, node.target)) : ("");
            var fn = _resolve_function(ctx, node);
            @params = (fn) ? (fn.@params) : (null);
            receiver = (fn) ? (fn.receiver) : ("");
            return ("%s(%s)" % (target, _render_args(ctx, node, @params, receiver, fn)));
        #endif
            throw new System.NotImplementedException("bulk build: _call");
        }

        public static string _field(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var target = expr(ctx, node.target);
            var name = _rust_name(node.value);
            if (_duck_attribute(ctx, node.target, (node.value).ToString()))
            {
                // Traits cannot declare data fields; attributes are exposed as accessor
                // methods on the structural trait and on its implementations.
                return ("%s.%s()" % (target, name));
            }
            return ("%s.%s" % (target, name));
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
            var args = (node.args || new List<dynamic>());
            if (System.Linq.Enumerable.Contains<object>(new object[] { "list", "tuple", "set", "dict" }, container))
            {
                if (!args)
                {
                    if (container == "list")
                    {
                        return "Vec::new()";
                    }
                    if (container == "dict")
                    {
                        return "HashMap::new()";
                    }
                    if (container == "set")
                    {
                        return "HashSet::new()";
                    }
                    return "()";
                }
                var rendered = args.Select(a => expr(ctx, a)).ToList();
                if (container == "list")
                {
                    return ("vec![%s]" % string.Join(", ", rendered));
                }
                if (container == "tuple")
                {
                    return ("(%s%s)" % (string.Join(", ", rendered), ((rendered.Count == 1)) ? (",") : ("")));
                }
                if (container == "set")
                {
                    return ("vec![%s].into_iter().collect()" % string.Join(", ", rendered));
                }
                var entries = new List<dynamic>();
                foreach (var arg in args)
                {
                    if ((arg.kind == "binary") && (arg.op == ":"))
                    {
                        entries.Add(("(%s, %s)" % (expr(ctx, arg.left), expr(ctx, arg.right))));
                    } else {
                        entries.Add(expr(ctx, arg));
                    }
                }
                return ("HashMap::from([%s])" % string.Join(", ", entries));
            }
            rendered = args.Select(a => expr(ctx, a)).ToList();
            if ((hint != null) && (_canon(hint) == container))
            {
                // A type-hinted constructor still uses the canonical Rust spelling.
                {
                }
            }
            return ("%s(%s)" % (_rust_name((node.value || "")), string.Join(", ", rendered)));
        #endif
            throw new System.NotImplementedException("bulk build: _new");
        }

        public static string _cast(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return ("(%s) as %s" % (expr(ctx, node.right), _rust_type(node.vtype)));
        #endif
            throw new System.NotImplementedException("bulk build: _cast");
        }

        public static string _conditional(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var cond = ((node.cond != null)) ? (expr(ctx, node.cond)) : ("false");
            var then = ((data["then"] != null)) ? (expr(ctx, data["then"])) : ("()");
            var orelse = ((data["else"] != null)) ? (expr(ctx, data["else"])) : ("()");
            return ("if %s { %s } else { %s }" % (cond, then, orelse));
        #endif
            throw new System.NotImplementedException("bulk build: _conditional");
        }

        public static string _comprehension(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var var = _rust_name((data["var"] || "item"));
            // ``iter()`` yields references; ``filter`` then hands the closure a
            // *double* reference, which Rust cannot use in arithmetic.  Cloning the
            // items up front gives closures owned values and lets a collected Vec hold
            // owned elements (as required by ``return [t for t in self.tasks ...]``).
            var parts = new List<string> { expr(ctx, data["iter"]), ".iter().cloned()" };
            var filter_expr = data["filter"];
            if (filter_expr != null)
            {
                parts.Add((".filter(|%s| %s)" % (var, expr(ctx, filter_expr))));
            }
            parts.Add((".map(|%s| %s)" % (var, expr(ctx, data["elt"]))));
            if (!data["generator"])
            {
                parts.Add(".collect::<Vec<_>>()");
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
            var head = ("|%s|" % string.Join(", ", @params.Select(p => _rust_name(p))));
            return ("%s %s" % (head, expr(ctx, data["body"])));
        #endif
            throw new System.NotImplementedException("bulk build: _lambda");
        }

        public static List<string> _builtin_kw_tail(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var chunks = (data["kwargs"] || new Dictionary<dynamic, dynamic>()).Select(name_value => ("/* %s */ %s" % (_rust_name(name), expr(ctx, value)))).ToList();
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
            //     return vals[index] if index < len(vals) else '()'
            if (name == "len")
            {
                return ("%s.len()" % at(0));
            }
            if (name == "sum")
            {
                if (args && (args[0].kind == "comprehension"))
                {
                    return ("%s.sum::<i32>()" % expr(ctx, args[0]));
                }
                return ("%s.iter().sum::<i32>()" % at(0));
            }
            if (name == "sorted")
            {
                var source = at(0);
                var key = kwargs["key"];
                var key_text = ((key != null)) ? (expr(ctx, key)) : (((vals.Count > 1)) ? (at(1)) : (null));
                if (key_text && key_text.StartsWith("|"))
                {
                    (method, arg) = ("sort_by_key", key_text);
                } else {
                    (method, arg) = ("sort_by", "|x, y| x.cmp(y)");
                }
                var reverse = kwargs["reverse"];
                var descending = ((reverse != null) && Convert.ToBoolean(getattr(reverse, "value", true)));
                var suffix = (descending) ? (".reverse()") : ("");
                return ("{ let mut sorted_items = %s.clone(); sorted_items.%s(%s)%s; sorted_items }" % (source, method, arg, suffix));
            }
            if (name == "str")
            {
                return ("(%s).to_string()" % at(0));
            }
            if (name == "int")
            {
                if ((args && (args[0].kind == "literal")) && isinstance(args[0].value, str))
                {
                    return ("(%s).parse::<i32>().unwrap_or(0)" % at(0));
                }
                return ("(%s) as i32" % at(0));
            }
            if (name == "float")
            {
                if ((args && (args[0].kind == "literal")) && isinstance(args[0].value, str))
                {
                    return ("(%s).parse::<f64>().unwrap_or(0.0)" % at(0));
                }
                return ("(%s) as f64" % at(0));
            }
            if (name == "bool")
            {
                return ("(%s) != 0" % at(0));
            }
            if (name == "abs")
            {
                return ("(%s).abs()" % at(0));
            }
            if (name == "round")
            {
                return ("(%s).round()" % at(0));
            }
            if (name == "pow")
            {
                return ("(%s).pow(%s)" % (at(0), at(1)));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "min", "max" }, name))
            {
                if (vals.Count >= 2)
                {
                    return ("(%s).%s(%s)" % (at(0), name, at(1)));
                }
                return ("%s.iter().%s()" % (at(0), name));
            }
            if (name == "range")
            {
                return ("0..%s" % at(0));
            }
            if (name == "reversed")
            {
                return ("%s.iter().rev()" % at(0));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "repr", "ascii" }, name))
            {
                return ("format!(\"{:?}\", %s)" % at(0));
            }
            if (System.Linq.Enumerable.Contains<object>(new object[] { "map", "filter", "any", "all" }, name))
            {
                var method = new Dictionary<string, string> { {"map", "map"}, {"filter", "filter"}, {"any", "any"}, {"all", "all"} }[name];
                var inner = at(1);
                if (!inner.StartsWith("|"))
                {
                    inner = ("|x| %s" % inner);
                }
                return ("%s.iter().%s(%s)" % (at(0), method, inner));
            }
            if (recv != null)
            {
                var mapping = new Dictionary<string, string> { {"extend", "extend"}, {"insert", "insert"}, {"remove", "remove"}, {"pop", "pop"}, {"clear", "clear"}, {"sort", "sort"}, {"reverse", "reverse"}, {"add", "insert"}, {"discard", "remove"}, {"update", "extend"}, {"strip", "trim"}, {"lstrip", "trim_start"}, {"rstrip", "trim_end"}, {"lower", "to_lowercase"}, {"upper", "to_uppercase"}, {"capitalize", "to_lowercase"}, {"title", "to_lowercase"}, {"replace", "replace"}, {"split", "split"}, {"startswith", "starts_with"}, {"endswith", "ends_with"}, {"find", "find"}, {"rfind", "rfind"}, {"read", "read_to_string"}, {"close", "close"} };
                if (name == "append")
                {
                    // Python keeps the caller's object after ``list.append(obj)``;
                    // Rust's Vec::push moves it.  Clone named, owned values so a later
                    // ``return obj`` (as in examples/task_manager.py) still works.
                    var values = new List<dynamic>();
                    foreach (var arg_node_rendered in zip(args, vals))
                    {
                        var vtype = (_infer_vtype(ctx, arg_node) || _infer_expr_vtype(ctx, arg_node));
                        if ((((arg_node.kind == "ident") && (vtype != null)) && !(System.Linq.Enumerable.Contains<object>(new object[] { "int", "float", "bool", "any" }, _canon(vtype)))) && !rendered.EndsWith(".clone()"))
                        {
                            var rendered = ("%s.clone()" % rendered);
                        }
                        values.Add(rendered);
                    }
                    return ("%s.push(%s)" % (recv, string.Join(", ", values)));
                }
                if (name == "join")
                {
                    return ("%s.join(%s)" % (recv, at(0)));
                }
                if (name == "format")
                {
                    return ("format!(%s%s)" % (recv, (vals) ? ((", " + string.Join(", ", vals))) : ("")));
                }
                if (name == "write")
                {
                    return ("write!(%s%s)" % (recv, (vals) ? ((", " + string.Join(", ", vals))) : ("")));
                }
                if (name == "get")
                {
                    return ("%s.get(%s)" % (recv, at(0)));
                }
                if (name == "items")
                {
                    return ("%s.iter()" % recv);
                }
                if (name == "keys")
                {
                    return ("%s.keys()" % recv);
                }
                if (name == "values")
                {
                    return ("%s.values()" % recv);
                }
                if (name == "count")
                {
                    return ("%s.iter().count()" % recv);
                }
                if (name == "copy")
                {
                    return ("%s.clone()" % recv);
                }
                if (name == "index")
                {
                    return ("%s.iter().position(%s)" % (recv, at(0)));
                }
                if (mapping.ContainsKey(name))
                {
                    return ("%s.%s(%s)" % (recv, mapping[name], string.Join(", ", (vals + _builtin_kw_tail(ctx, node)))));
                }
                return ("%s.%s(%s)" % (recv, _rust_name(name), string.Join(", ", (vals + _builtin_kw_tail(ctx, node)))));
            }
            return ("%s(%s)" % (_rust_name(name), string.Join(", ", (vals + _builtin_kw_tail(ctx, node)))));
        #endif
            throw new System.NotImplementedException("bulk build: _builtin");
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

        /// Structural tests: Rust traits are static, so report a deterministic result.
        /// 
        /// There is no runtime trait-membership test for a generic value; the boolean
        /// below reflects what the compiler already knows from the trait bound.  The
        /// comment records the required member/protocol names, never Python syntax.
        public static string _typecheck(object ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var op = (node.value || "").ToLower();
            var data = (node.data || new Dictionary<dynamic, dynamic>());
            var limit = "Rust trait membership is static";
            if (op == "hasattr")
            {
                var name = ((data["name"] || "")).ToString();
                if (name && _static_has_member(ctx, node.target, name))
                {
                    return ("true /* duck check: %s (static bound); %s */" % (name, limit));
                }
                return ("false /* duck check unavailable: %s; %s */" % ((name || "?"), limit));
            }
            if (op == "duck")
            {
                var names = (data["members"] || new List<dynamic>()).Select(v => _as_member(v)).Where(m => m).Select(m => m).Select(member => (member.name).ToString()).ToList();
                if (names && names.Select(name => _static_has_member(ctx, node.target, name)).All(null))
                {
                    return ("true /* duck check: %s (static bound); %s */" % (string.Join(", ", names), limit));
                }
                return ("false /* duck check unavailable: %s; %s */" % ((string.Join(", ", names) || "no members"), limit));
            }
            if (op == "isinstance")
            {
                var protocol = _protocol_label(data["type"]);
                if (protocol && _static_matches_protocol(ctx, node.target, protocol))
                {
                    return ("true /* protocol check: %s (static bound); %s */" % (protocol, limit));
                }
                return ("false /* protocol check unavailable: %s; %s */" % ((protocol || "unknown protocol"), limit));
            }
            return ("false /* structural check unavailable: %s; %s */" % ((op || "?"), limit));
        #endif
            throw new System.NotImplementedException("bulk build: _typecheck");
        }

        /// Historical spelling for higher-level kinds without a dedicated rendering.
        public static string _legacy(object _ctx, dynamic node)  // cross-module type(s): Expr
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return (node.raw || ((node.value || "")).ToString());
        #endif
            throw new System.NotImplementedException("bulk build: _legacy");
        }

        /// Last resort for an unrecognised expression kind.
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
                return "()";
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
            // A trait method signature produced by ``_inline_member_signature``.
            var _TRAIT_METHOD_RE = re.compile("^\\s*fn\\s+([A-Za-z_]\\w*)\\s*\\(\\s*&self\\s*(?:,\\s*(.*?)\\s*)?\\)\\s*(?:->\\s*(.+?)\\s*)?;\\s*$", re.S);
            // ---------------------------------------------------------------------------
            // Names
            // ---------------------------------------------------------------------------
            // ---------------------------------------------------------------------------
            // Types
            // ---------------------------------------------------------------------------
            var _GENERIC_RE = re.compile("^([A-Za-z_]\\w*)\\[(.+)\\]$", re.S);
            // ---------------------------------------------------------------------------
            // Conservative return-type inference
            // 
            // Python annotations are optional, so ``Function.return_type`` is frequently
            // ``None`` even when the body returns a value.  Rust, however, requires the
            // declared return type to agree with the body.  The helpers below infer a type
            // from value-returning statements (including nested blocks) and are used only
            // when no annotation is present.  They deliberately never guess a value-return
            // function to be ``()``.
            // ---------------------------------------------------------------------------
            var _BOOL_RESULT_OPS = frozenset(new HashSet<string> { "&&", "||", "and", "or", "==", "!=", "===", "!==", "<", "<=", ">", ">=", "is", "is not", "in", "not in" });
            // : Canonical types that have ``Debug`` but no ``Display`` in Rust.
            var _CONTAINER_CANON = frozenset(new HashSet<string> { "list", "dict", "set", "tuple" });
            // : Dispatch table keyed by ``Expr.kind``; add a handler here to support a new kind.
            Dictionary<string, Func<object, dynamic, string>> EXPR_HANDLERS = new Dictionary<string, Func<object, dynamic, string>> { {"literal", _literal}, {"ident", _ident}, {"binary", _binary}, {"unary", _unary}, {"call", _call}, {"field", _field}, {"index", _index}, {"new", _new}, {"cast", _cast}, {"raw", _raw}, {"fstring", _fstring}, {"conditional", _conditional}, {"comprehension", _comprehension}, {"lambda", _lambda}, {"builtin", _builtin}, {"typecheck", _typecheck} };  // cross-module type(s): Expr
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

