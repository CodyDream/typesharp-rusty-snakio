/// Module assembly for the Python backend (VibeIR -> Python).
/// 
/// The shared emitter combines the expression, statement and declaration mixins.
/// ``emit`` is the single public entry point re-exported by
/// ``backends.python_backend``.
using System.Linq;
using System.Collections.Generic;
// using vibeir.Comment;  // Python import, not a C# namespace
// using vibeir.Expr;  // Python import, not a C# namespace
// using vibeir.Function;  // Python import, not a C# namespace
// using vibeir.Import;  // Python import, not a C# namespace
// using vibeir.Module;  // Python import, not a C# namespace
// using vibeir.Stmt;  // Python import, not a C# namespace
// using decl.DeclMixin;  // Python import, not a C# namespace
// using decl.protocol_decl_info;  // Python import, not a C# namespace
// using expr.ExprMixin;  // Python import, not a C# namespace
// using expr._ir_get;  // Python import, not a C# namespace
// using expr._iter_decl_members;  // Python import, not a C# namespace
// using expr._name;  // Python import, not a C# namespace
// using expr._protocol_tables;  // Python import, not a C# namespace
// using expr._type_needs_any;  // Python import, not a C# namespace
// using stmt.StmtMixin;  // Python import, not a C# namespace
namespace emit_832124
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
        public dynamic protocols;

        public _Emitter()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.lines = new List<dynamic>();
            this.protocols = null;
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

        /// Import paths tucked inside statement bodies (a frontend quirk).
        public static List<string> _nested_import_paths(dynamic module)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> paths = new List<string>();
            // def walk(items: List) -> None:
            //     for item in items or []:
            //         if isinstance(item, Import):
            //             paths.append(str(item.path or '').strip())
            //         if isinstance(item, Stmt):
            //             walk(item.body)
            //             walk(item.orelse)
            walk(module.imports);
            foreach (var f in (module.functions || new List<dynamic>()))
            {
                walk(f.body);
            }
            foreach (var t in (module.types || new List<dynamic>()))
            {
                foreach (var m in (t.methods || new List<dynamic>()))
                {
                    // A protocol's ``methods`` may hold Member nodes (no body).
                    walk((getattr(m, "body", null) || new List<dynamic>()));
                }
            }
            return paths;
        #endif
            throw new System.NotImplementedException("bulk build: _nested_import_paths");
        }

        /// Whether any emitted annotation will mention ``Any``.
        public static bool _needs_any(dynamic module, ValueTuple protocols)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // def expr(e: Optional[Expr]) -> bool:
            //     if e is None:
            //         return False
            //     if e.kind == 'new' and str(e.value or '').lower() in ('list', 'vec', 'array', 'slice', 'set', 'hashset', 'dict', 'map', 'hashmap', 'dictionary'):
            //         return True
            //     return _type_needs_any(e.vtype, protocols) or expr(e.left) or expr(e.right) or expr(e.target) or any((expr(a) for a in e.args or []))
            // def stmts(items: List[Stmt]) -> bool:
            //     for s in items or []:
            //         if _type_needs_any(s.vtype, protocols) or expr(s.expr) or expr(s.target) or expr(s.cond) or stmts(s.body) or stmts(s.orelse):
            //             return True
            //     return False
            // def fn(f: Function) -> bool:
            //     return _type_needs_any(_ir_get(f, 'return_type', None), protocols) or any((_type_needs_any(_ir_get(p, 'vtype', None), protocols) for p in _ir_get(f, 'params', None) or [])) or stmts(_ir_get(f, 'body', None) or [])
            return ((((module.functions || new List<dynamic>()).Select(f => fn(f)).Any(null) || (module.types || new List<dynamic>()).Select(t => fn(m)).Any(null)) || (module.types || new List<dynamic>()).Select(t => _type_needs_any(_ir_get(f, "vtype", null), protocols)).Any(null)) || (module.types || new List<dynamic>()).Select(t => _type_needs_any(_ir_get(m, "vtype", null), protocols)).Any(null));
        #endif
            throw new System.NotImplementedException("bulk build: _needs_any");
        }

        /// Fold module-level ``from M import ...`` lines that share a module.
        /// 
        /// A module's names are collected in first-seen order; repeated names (and
        /// whole repeated lines, e.g. a source-level ``from typing import Protocol``
        /// next to the synthesized combined typing import) drop out.  Anything that
        /// is not a plain from-import at indent 0 is passed through untouched, and a
        /// module with a single duplicate-free line keeps that line byte-for-byte,
        /// including its surrounding blank-line layout.
        public static List<string> _dedupe_from_imports(List<string> lines)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> @out = new List<string>();
            Dictionary<string, object> first = new Dictionary<string, object>();  // module -> index of that module's line in ``out``
            foreach (var line in lines)
            {
                if ((line != line.Trim()) || (/* membership helper: line */ false))
                {
                    @out.Add(line);
                    continue;
                }
                var match = _FROM_IMPORT_RE.match(line);
                if (!match)
                {
                    @out.Add(line);
                    continue;
                }
                (module, raw) = (match.group(1), match.group(2));
                var entries = raw.Split(",").Where(e => e.Trim()).Select(e => e.Trim()).ToList();
                if (entries.Count == 0)
                {
                    @out.Add(line);
                    continue;
                }
                var unique = list(dict.fromkeys(entries));
                if (!(/* membership helper: first */ false))
                {
                    first[module] = @out.Count;
                    @out.Add(((unique == entries)) ? (line) : (("from %s import %s" % (module, string.Join(", ", unique)))));
                    continue;
                }
                var idx = first[module];
                var prior = _FROM_IMPORT_RE.match(@out[idx]);
                var merged = (prior) ? (prior.group(2).Split(",").Where(e => e.Trim()).Select(e => e.Trim()).ToList()) : (new List<dynamic>());
                var changed = false;
                foreach (var entry in unique)
                {
                    if (!(merged.Contains(entry)))
                    {
                        merged.Add(entry);
                        changed = true;
                    }
                }
                if (changed)
                {
                    @out[idx] = ("from %s import %s" % (module, string.Join(", ", merged)));
                }
                // The extra line was separated from the earlier one by a blank line;
                // remove that separator along with it.
                if (@out && (@out[-1] == ""))
                {
                    @out.RemoveAt();
                }
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _dedupe_from_imports");
        }

        /// Render a VibeIR Module as Python source text.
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
            em.protocols = _protocol_tables(module);
            var comments = list((module.comments || new List<dynamic>()));
            var has_code = false;
            foreach (var c in comments)
            {
                if (c.placement == "before")
                {
                    em.lines.AddRange(em.comment_lines(c, 0));
                }
            }
            // Combine all typing names into one native import line.  The plain
            // ``from typing import Any`` path stays byte-identical for old IR.
            var paths = set(_nested_import_paths(module));
            paths.UnionWith((module.imports || new List<dynamic>()).Select(i => ((i.path || "")).ToString().Trim()));
            var protocols = (module.types || new List<dynamic>()).Where(t => ((getattr(t, "kind", "") || "")).ToString().ToLower() == "protocol").Select(t => t).ToList();
            var needs_protocol = (Convert.ToBoolean(protocols) || (paths.Contains("typing.Protocol")));
            var needs_runtime = ((paths.Contains("typing.runtime_checkable")) || protocols.Select(t => protocol_decl_info(t)[0]).Any(null));
            List<string> typing_names = new List<string>();
            if (needs_protocol)
            {
                typing_names.Add("Protocol");
            }
            if (needs_runtime)
            {
                typing_names.Add("runtime_checkable");
            }
            if (_needs_any(module, em.protocols))
            {
                typing_names.Add("Any");
            }
            if (typing_names)
            {
                em.Add(0, ("from typing import " + string.Join(", ", typing_names)));
                has_code = true;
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
                push(em.import_lines(imp, 0));
            }
            foreach (var decl in (module.types || new List<dynamic>()))
            {
                if (((getattr(decl, "kind", "") || "")).ToString().ToLower() == "protocol")
                {
                    // Decorator/base comments are rendered as real Python syntax by
                    // type_lines(); don't echo them a second time.
                    (_, visible) = protocol_decl_info(decl);
                    push(em.decorate(visible, em.type_lines(decl, 0), 0));
                } else {
                    push(em.decorate(decl.comments, em.type_lines(decl, 0), 0));
                }
            }
            foreach (var fn in (module.functions || new List<dynamic>()))
            {
                if (fn.is_top_level)
                {
                    // Synthetic container for source-level statements: emit its body
                    // directly at module level (indent 0) rather than defining a
                    // never-called ``def main(): ...`` wrapper.
                    var child = new _Emitter();
                    child.protocols = em.protocols;
                    child.stmts((fn.body || new List<dynamic>()), 0);
                    if (child.lines)
                    {
                        push(em.decorate(fn.comments, child.lines, 0));
                    }
                    // The frontend removed the source-level ``__main__`` guard and
                    // marked the real entry function; restore an equivalent guard
                    // so the generated program actually runs.
                } else {
                    push(em.decorate(fn.comments, em.function_lines(fn, 0), 0));
                    if (fn.is_entry)
                    {
                        push(new List<string> { "if __name__ == \"__main__\":", ("    %s()" % _name(fn.name)) });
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
            // Collapse redundant ``from ... import ...`` lines, then remove trailing
            // blank lines and allow at most one blank separator.
            em.lines = _dedupe_from_imports(em.lines);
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

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _FROM_IMPORT_RE = re.compile("^from\\s+(\\S+)\\s+import\\s+(.+?)\\s*$");
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

