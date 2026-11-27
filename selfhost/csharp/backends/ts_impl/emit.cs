/// Module assembly for the TypeScript backend (VibeIR -> TypeScript).
/// 
/// The shared emitter combines the expression, statement and declaration mixins.
/// ``emit`` is the single public entry point re-exported by
/// ``backends.typescript_backend``.
using System.Linq;
using System.Collections.Generic;
// using vibeir.Module;  // Python import, not a C# namespace
// using vibeir.TypeDecl;  // Python import, not a C# namespace
// using decl.DeclMixin;  // Python import, not a C# namespace
// using decl._is_python_stdlib_import;  // Python import, not a C# namespace
// using expr.ExprMixin;  // Python import, not a C# namespace
// using expr._is_decl_member;  // Python import, not a C# namespace
// using expr._iter_decl_members;  // Python import, not a C# namespace
// using expr._member_is_method;  // Python import, not a C# namespace
// using expr._member_name;  // Python import, not a C# namespace
// using expr._name;  // Python import, not a C# namespace
// using expr.build_print_types;  // Python import, not a C# namespace
// using stmt.StmtMixin;  // Python import, not a C# namespace
namespace emit_9e405e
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


    // extends ExprMixin, StmtMixin, DeclMixin
    /// State shared by all three rendering halves (just the output lines).
    public class _Emitter
    {
        public List<dynamic> lines;
        public string receiver;
        public HashSet<dynamic> class_names;
        public Dictionary<dynamic, dynamic> protocol_members_map;
        public dynamic print_types;
        public HashSet<dynamic> dict_names;

        public _Emitter()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.lines = new List<dynamic>();
            // Set while emitting a method so bare ``self`` references become
            // ``this``; class names let ordinary class calls become ``new``.
            this.receiver = "";
            this.class_names = set();
            // Protocol name -> required members (derived from TypeDecl.kind).
            this.protocol_members_map = new Dictionary<dynamic, dynamic>();
            // Minimal inferred types used only to render print() arguments.
            this.print_types = null;
            // Names known to hold Python dicts, so ``.get`` / ``in`` can be
            // translated with Python's own-key semantics.
            this.dict_names = set();
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public void add(int indent, string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.lines.Add((text) ? (((" " * indent) + text)) : (""));
        #endif
            throw new System.NotImplementedException("bulk build: add");
        }
    }

    public static partial class Program
    {
        // Python __all__ = new List<string> { "emit", "_Emitter" } (export metadata, not a C# member)

        /// Member names/flags of a protocol, for structural checks and annotations.
        public static List<Dictionary<string, object>> _protocol_members(dynamic decl)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<Dictionary<string, object>> members = new List<Dictionary<string, object>>();
            var seen = set();
            foreach (var field in (decl.fields || new List<dynamic>()))
            {
                if (_is_decl_member(field) && _member_is_method(field))
                {
                    continue;
                }
                var name = _member_name(field);
                if (name && !(seen.Contains(name)))
                {
                    seen.Add(name);
                    members.Add(new Dictionary<string, bool> { {"name", name}, {"is_method", false} });
                }
            }
            foreach (var method in (decl.methods || new List<dynamic>()))
            {
                if (_is_decl_member(method))
                {
                    continue;  // included with the other dynamic nodes below  // cross-module type(s): Member
                }
                name = _member_name(method);
                if (name && !(seen.Contains(name)))
                {
                    seen.Add(name);
                    members.Add(new Dictionary<string, bool> { {"name", name}, {"is_method", true} });
                }
            }
            foreach (var member in _iter_decl_members(decl))
            {
                name = _member_name(member);
                if (name && !(seen.Contains(name)))
                {
                    seen.Add(name);
                    members.Add(new Dictionary<string, dynamic> { {"name", name}, {"is_method", _member_is_method(member)} });
                }
            }
            return members;
        #endif
            throw new System.NotImplementedException("bulk build: _protocol_members");
        }

        /// Drop Python-only Protocol spelling from a protocol declaration.
        public static List<object> _decl_comments(dynamic decl)  // cross-module type(s): TypeDecl
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var comments = list((decl.comments || new List<dynamic>()));
            if ((decl.kind || "class").ToLower() == "protocol")
            {
                comments = comments.Where(c => !(((c.text || "")).ToString().ToLower().Contains("protocol")) && !(((c.text || "")).ToString().ToLower().Contains("runtime_checkable"))).Select(c => c).ToList();
            }
            return comments;
        #endif
            throw new System.NotImplementedException("bulk build: _decl_comments");
        }

        /// Render a VibeIR Module as TypeScript source text.
        public static string emit(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (module == null)
            {
                return "";
            }
            var em = new _Emitter();
            em.class_names = (module.types || new List<dynamic>()).Select(t => t.name).ToList();
            em.print_types = build_print_types(module);
            em.protocol_members_map = /* {t.name: _protocol_members(t) for t in module.types or [] if (t.kind or 'class').lower() == 'protocol'} */ null;
            var comments = list((module.comments || new List<dynamic>()));
            var has_code = false;
            foreach (var c in comments)
            {
                if (c.placement == "before")
                {
                    em.lines.AddRange(em.comment_lines(c, 0));
                }
            }
            // def push(lines: List[str]) -> None:
            //     nonlocal has_code
            //     if not lines:
            //         return
            //     if has_code:
            //         em.add(0, '')
            //     em.lines.extend(lines)
            //     has_code = True
            foreach (var imp in (module.imports || new List<dynamic>()))
            {
                if (_is_python_stdlib_import(imp))
                {
                    continue;
                }
                push(em.import_lines(imp, 0));
            }
            foreach (var decl in (module.types || new List<dynamic>()))
            {
                push(em.decorate(_decl_comments(decl), em.type_lines(decl, 0), 0));
            }
            foreach (var fn in (module.functions || new List<dynamic>()))
            {
                if (fn.is_top_level)
                {
                    // Synthetic container for source-level statements: emit its body
                    // directly at module level (indent 0) rather than defining a
                    // never-called ``function main() { ... }`` wrapper.
                    var child = new _Emitter();
                    child.receiver = em.receiver;
                    child.class_names = set(em.class_names);
                    child.protocol_members_map = em.protocol_members_map;
                    child.print_types = em.print_types;
                    child.dict_names = set(em.dict_names);
                    child.stmts((fn.body || new List<dynamic>()), 0);
                    if (child.lines)
                    {
                        push(em.decorate(fn.comments, child.lines, 0));
                    }
                    // A genuine main() entry point becomes a top-level invocation.
                } else {
                    push(em.decorate(fn.comments, em.function_lines(fn, 0), 0));
                    if (fn.is_entry)
                    {
                        push(new List<dynamic> { ("%s();" % _name(fn.name)) });
                    }
                }
            }
            foreach (var c in comments)
            {
                if (c.placement != "before")
                {
                    push(em.comment_lines(c, 0));
                }
            }
            List<string> @out = new List<string>();
            foreach (var line in em.lines)
            {
                if ((line == "") && (!@out || (@out[-1] == "")))
                {
                    continue;
                }
                @out.Add(line);
            }
            while (@out && (@out[-1] == ""))
            {
                @out.RemoveAt();
            }
            if (!@out)
            {
                return "";
            }
            return (string.Join("\n", @out) + "\n");
        #endif
            throw new System.NotImplementedException("bulk build: emit");
        }
    }
}

