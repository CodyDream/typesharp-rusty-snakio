/// VibeIR core model for TypeSharp Rusty++ snakio.
/// 
/// A high-level, source-faithful intermediate representation. No SSA, no lowering,
/// no aggressive optimization: comments, identifiers and structure survive.
using System.Linq;
using System.Collections.Generic;
namespace vibeir_308201
{

    // @dataclass
    /// Canonical type plus its original source spelling.
    /// 
    /// ``kind`` selects how a backend should interpret the type:
    /// * ``"nominal"`` -- a named type in the target language (the default);
    /// * ``"duck"``    -- a structural type: any value with the listed ``members``
    /// is accepted (a Protocol/interface/concept);
    /// * ``"dynamic"`` -- unconstrained, statically unknown value.
    /// 
    /// The first three constructor arguments keep their original meaning, so
    /// existing code building ``VType(name, original, args)`` stays valid.
    public class VType
    {
        public string name;
        public string original = default;  // original initializer: ""
        public List<VType> args { get; set; } = default;  // original initializer: new List<VType>()
        public string kind = default;  // original initializer: "nominal"
        public List<Member> members { get; set; } = default;  // original initializer: new List<Member>()
    }

    // @dataclass
    /// One required member of a duck/structural (``VType.kind == "duck"``) type.
    /// 
    /// Methods carry ``is_method=True`` plus ``params`` and ``return_type``;
    /// attributes carry a plain ``vtype``.  ``Param`` is defined later in source
    /// order, but deferred annotations keep the forward references
    /// valid, and ``dataclasses.asdict`` handles the cycle-free graph.
    public class Member
    {
        public string name;
        public bool is_method = default;  // original initializer: false
        public List<Param> @params { get; set; } = default;  // original initializer: new List<Param>()
        public VType return_type = default;  // original initializer: null
        public VType vtype = default;  // original initializer: null
    }

    // @dataclass
    /// A first-class comment node. text is the raw comment body (no // or #).
    public class Comment
    {
        public string text;
        public string style = default;  // original initializer: "line"
        public string placement = default;  // original initializer: "before"
    }

    // @dataclass
    /// Expression node.
    /// 
    /// kinds:
    /// literal       -> value holds a python value (str/int/float/bool/None)
    /// ident         -> value holds the identifier name
    /// binary        -> left, op, right
    /// unary         -> op, right
    /// call          -> target (Expr), args (List[Expr]); keyword args in data
    /// field         -> target (Expr), value (field name)
    /// index         -> target (Expr), args (one index Expr)
    /// new           -> value (type name), args (constructor args)
    /// cast          -> vtype (cast target), right (expression)
    /// raw           -> raw source snippet (last-resort fallback)
    /// fstring       -> data["parts"]: list of ("text", str) | ("expr", Expr)
    /// conditional   -> cond, data["then"] (Expr), data["else"] (Expr)
    /// comprehension -> data["elt"], "var", "iter", "filter", "generator"
    /// lambda        -> data["params"] (list[str]), data["body"] (Expr)
    /// builtin       -> value (name), args / target, optional data["kwargs"]
    /// typecheck     -> value ("hasattr"|"isinstance"|"duck"), target, data (see SPEC)
    /// 
    /// ``data`` is a language-neutral payload for the higher-level kinds above.
    /// See SPEC.md for the exact, normative schema of every key.  Existing kinds
    /// ignore ``data`` unless noted, so old frontends/backends keep working.
    public class Expr
    {
        public string kind;
        public object value = default;  // original initializer: null
        public string op = default;  // original initializer: ""
        public Expr left = default;  // original initializer: null
        public Expr right = default;  // original initializer: null
        public List<Expr> args { get; set; } = default;  // original initializer: new List<Expr>()
        public Expr target = default;  // original initializer: null
        public VType vtype = default;  // original initializer: null
        public string raw = default;  // original initializer: ""
        public Dictionary<string, object> data { get; set; } = default;  // original initializer: new Dictionary<string, object>()
        public Expr cond = default;  // original initializer: null
    }

    // @dataclass
    /// Statement node.
    /// 
    /// kinds:
    /// var      -> name, vtype, expr, mutable
    /// assign   -> target, expr
    /// expr     -> expr
    /// return   -> expr (may be None)
    /// if       -> cond, body, orelse
    /// for      -> name (loop var), expr (iterable), body
    /// while    -> cond, body
    /// break    -> (nothing)
    /// continue -> (nothing)
    /// comment  -> comments[0] carries the comment
    /// block    -> body
    /// raw      -> raw source line
    public class Stmt
    {
        public string kind;
        public string name = default;  // original initializer: ""
        public VType vtype = default;  // original initializer: null
        public Expr expr = default;  // original initializer: null
        public Expr target = default;  // original initializer: null
        public Expr cond = default;  // original initializer: null
        public List<Stmt> body { get; set; } = default;  // original initializer: new List<Stmt>()
        public List<Stmt> orelse { get; set; } = default;  // original initializer: new List<Stmt>()
        public List<Comment> comments { get; set; } = default;  // original initializer: new List<Comment>()
        public string raw = default;  // original initializer: ""
        public bool mutable = default;  // original initializer: true
    }

    // @dataclass
    public class Param
    {
        public string name;
        public VType vtype = default;  // original initializer: null
        public Expr @default = default;  // original initializer: null
    }

    // @dataclass
    public class Function
    {
        public string name;
        public List<Param> @params { get; set; } = default;  // original initializer: new List<Param>()
        public VType return_type = default;  // original initializer: null
        public List<Stmt> body { get; set; } = default;  // original initializer: new List<Stmt>()
        public List<Comment> comments { get; set; } = default;  // original initializer: new List<Comment>()
        public string visibility = default;  // original initializer: ""
        public bool is_async = default;  // original initializer: false
        public bool is_top_level = default;  // original initializer: false
        public string receiver = default;  // original initializer: ""
        public bool is_constructor = default;  // original initializer: false
        public bool is_stringify = default;  // original initializer: false
        public bool is_entry = default;  // original initializer: false
    }

    // @dataclass
    public class TypeDecl
    {
        public string name;
        public string kind = default;  // original initializer: "class"
        public List<Param> fields { get; set; } = default;  // original initializer: new List<Param>()
        public List<Function> methods { get; set; } = default;  // original initializer: new List<Function>()
        public List<Comment> comments { get; set; } = default;  // original initializer: new List<Comment>()
    }

    // @dataclass
    public class Import
    {
        public string path;
        public string alias = default;  // original initializer: ""
    }

    // @dataclass
    public class Module
    {
        public string source_lang = default;  // original initializer: ""
        public List<Import> imports { get; set; } = default;  // original initializer: new List<Import>()
        public List<TypeDecl> types { get; set; } = default;  // original initializer: new List<TypeDecl>()
        public List<Function> functions { get; set; } = default;  // original initializer: new List<Function>()
        public List<Comment> comments { get; set; } = default;  // original initializer: new List<Comment>()
    }

    // ---------------------------------------------------------------------------
    // Canonical type mapping
    // ---------------------------------------------------------------------------

    public static partial class Program
    {
        // original module constant LANGUAGES = ("python", "rust", "csharp", "cpp", "typescript")
        public static readonly dynamic LANGUAGES = null;
        // original module constant _TYPE_MAP = new Dictionary<string, string> { {"void", "void"}, {"unit", "void"}, {"()", "void"}, {"none", "void"}, {"bool", "bool"}, {"boolean", "bool"}, {"int", "int"}, {"integer", "int"}, {"i8", "int"}, {"i16", "int"}, {"i32", "int"}, {"i64", "int"}, {"isize", "int"}, {"long", "int"}, {"short", "int"}, {"sbyte", "int"}, {"uint", "int"}, {"u8", "int"}, {"u16", "int"}, {"u32", "int"}, {"u64", "int"}, {"float", "float"}, {"double", "float"}, {"f32", "float"}, {"f64", "float"}, {"decimal", "float"}, {"number", "float"}, {"str", "str"}, {"string", "str"}, {"&str", "str"}, {"string_view", "str"}, {"char", "str"}, {"char*", "str"}, {"std::string", "str"}, {"std::string_view", "str"}, {"list", "list"}, {"vec", "list"}, {"array", "list"}, {"slice", "list"}, {"dict", "dict"}, {"map", "dict"}, {"hashmap", "dict"}, {"dictionary", "dict"}, {"object", "any"}, {"any", "any"}, {"dynamic", "any"}, {"object?", "any"} }
        public static readonly dynamic _TYPE_MAP = null;

        // ---------------------------------------------------------------------------
        // Convenience constructors (used by frontends)
        // ---------------------------------------------------------------------------
        public static Expr ident(string name)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("ident", /* value */ name);
        #endif
            throw new System.NotImplementedException("bulk build: ident");
        }

        public static Expr literal(object value)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("literal", /* value */ value);
        #endif
            throw new System.NotImplementedException("bulk build: literal");
        }

        public static Expr call(Expr target, List<Expr> args = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("call", /* target */ target, /* args */ list((args || new List<dynamic>())));
        #endif
            throw new System.NotImplementedException("bulk build: call");
        }

        public static Expr binary(Expr left, string op, Expr right)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("binary", /* op */ op, /* left */ left, /* right */ right);
        #endif
            throw new System.NotImplementedException("bulk build: binary");
        }

        /// parts: [("text", str) | ("expr", Expr), ...].
        public static Expr fstring(List<ValueTuple> parts)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("fstring", /* data */ new Dictionary<string, List<int>> { {"parts", list(parts)} });
        #endif
            throw new System.NotImplementedException("bulk build: fstring");
        }

        /// Ternary/conditional expression: cond ? then : orelse.
        public static Expr conditional(Expr cond, Expr then, Expr orelse)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("conditional", /* cond */ cond, /* data */ new Dictionary<string, Expr> { {"then", then}, {"else", orelse} });
        #endif
            throw new System.NotImplementedException("bulk build: conditional");
        }

        /// List comprehension / generator expression (see SPEC.md).
        public static Expr comprehension(Expr elt, string var, Expr iter_expr, Expr filter_expr = null, bool generator = false, object extra = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            Dictionary<string, object> data = new Dictionary<string, object> { {"elt", elt}, {"var", var}, {"iter", iter_expr}, {"filter", filter_expr}, {"generator", Convert.ToBoolean(generator)} };
            data.UnionWith(extra);
            return new Expr("comprehension", /* data */ data);
        #endif
            throw new System.NotImplementedException("bulk build: comprehension");
        }

        public static Expr lambda_expr(List<string> @params, Expr body)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("lambda", /* data */ new Dictionary<string, dynamic> { {"params", list(@params)}, {"body", body} });
        #endif
            throw new System.NotImplementedException("bulk build: lambda_expr");
        }

        /// A language-neutral builtin/container/string operation (see SPEC.md).
        public static Expr builtin(string name, List<Expr> args = null, Expr target = null, Dictionary<string, Expr> kwargs = null, object extra = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            Dictionary<string, object> data = dict(extra);
            if (kwargs)
            {
                data["kwargs"] = dict(kwargs);
            }
            return new Expr("builtin", /* value */ name, /* args */ list((args || new List<dynamic>())), /* target */ target, /* data */ data);
        #endif
            throw new System.NotImplementedException("bulk build: builtin");
        }

        /// A structural type requiring *members* (see SPEC.md).
        public static VType duck_type(string name, List<Member> members)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new VType(/* name */ name, /* original */ "", /* kind */ "duck", /* members */ list(members));
        #endif
            throw new System.NotImplementedException("bulk build: duck_type");
        }

        /// An unconstrained dynamic value: ``VType(name="any", kind="dynamic")``.
        public static VType dynamic_type()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new VType(/* name */ "any", /* original */ "", /* kind */ "dynamic");
        #endif
            throw new System.NotImplementedException("bulk build: dynamic_type");
        }

        /// A runtime/structural test: ``hasattr``, ``isinstance`` or ``duck``.
        /// 
        /// ``data`` is stored verbatim in ``Expr.data``; see SPEC.md for the exact
        /// per-operator schema.
        public static Expr typecheck(string op, Expr target, object data)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Expr("typecheck", /* value */ op, /* target */ target, /* data */ dict(data));
        #endif
            throw new System.NotImplementedException("bulk build: typecheck");
        }

        public static Comment comment(string text, string style = "line", string placement = "before")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return new Comment(/* text */ text.Trim(), /* style */ style, /* placement */ placement);
        #endif
            throw new System.NotImplementedException("bulk build: comment");
        }

        /// Turn a source type spelling into a canonical VType, preserving original.
        public static VType parse_type(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!text)
            {
                return null;
            }
            var raw = text.Trim();
            var name = raw;
            List<VType> args = new List<VType>();
            // generic / generic-array: List<int>, Vec<String>, Dictionary<string,int>, string[]
            if ((/* membership helper: raw */ false) && raw.EndsWith(">"))
            {
                (head, inner) = raw.Split("<", 1);
                var inner = inner[/* :-1 */ null];
                name = head.Trim();
                var depth = 0;
                var part = "";
                List<string> parts = new List<string>();
                foreach (var ch in inner)
                {
                    if (ch == "<")
                    {
                        depth = (depth + 1);
                    } else {
                        if (ch == ">")
                        {
                            depth = (depth - 1);
                        }
                    }
                    if ((ch == ",") && (depth == 0))
                    {
                        parts.Add(part.Trim());
                        part = "";
                    } else {
                        part = (part + ch);
                    }
                }
                if (part.Trim())
                {
                    parts.Add(part.Trim());
                }
                args = parts.Where(p => p).Select(p => parse_type(p)).ToList();  // type: ignore[misc]
                // type: ignore[misc]
            } else {
                if (raw.EndsWith("[]"))
                {
                    name = "list";
                    args = new List<VType> { parse_type(raw[/* :-2 */ null]) };
                }
            }
            var @base = name.ToLower().Replace("std::", "").Replace("system.", "");
            var canonical = Program._TYPE_MAP[@base];
            return new VType(/* name */ canonical, /* original */ raw, /* args */ args);
        #endif
            throw new System.NotImplementedException("bulk build: parse_type");
        }

        /// Human-readable JSON dump of VibeIR (for debugging).
        public static string dump(Module module)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return json.dumps(asdict(module), /* indent */ 2, /* ensure_ascii */ false);
        #endif
            throw new System.NotImplementedException("bulk build: dump");
        }
    }
}

