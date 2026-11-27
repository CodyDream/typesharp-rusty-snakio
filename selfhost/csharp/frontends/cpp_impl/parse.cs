/// C++ module assembly and public entry point.
/// 
/// ``_Parser`` combines the declaration and statement mixins and buckets parsed
/// items into imports / types / functions / comments / synthetic top-level code.
/// ``#include`` directives are converted to ``Import`` nodes; all other
/// preprocessor text is retained as comments.
using System;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using decl.DeclMixin;  // Python import, not a C# namespace
// using decl._INCLUDE_RE;  // Python import, not a C# namespace
// using lex.Seg;  // Python import, not a C# namespace
// using lex._expand_braces;  // Python import, not a C# namespace
// using lex._merge_continuations;  // Python import, not a C# namespace
// using lex._scan_lines;  // Python import, not a C# namespace
// using stmt.StmtMixin;  // Python import, not a C# namespace
namespace parse_84cfee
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


    // extends DeclMixin, StmtMixin
    public class _Parser
    {
        public List<dynamic> segs;  // cross-module type(s): Seg
        public int i;

        public _Parser(List<dynamic> segs)  // cross-module type(s): Seg
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.segs = segs;
            this.i = 0;
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public dynamic parse_module()  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var module = vibeir.dynamic(/* source_lang */ "cpp");  // cross-module type(s): Module
            List<dynamic> top_level = new List<dynamic>();  // cross-module type(s): Stmt
            foreach (var item in this.parse_items(/* stop_on_close */ false, /* visibility */ ""))
            {
                var kind = _module_item_kind(item);
                if (kind == "top")
                {
                    // Valid statements (which may carry `raw` as source metadata)
                    // must never be demoted to comments.
                    top_level.Add(item);
                } else {
                    _MODULE_ITEM_HANDLERS[kind](module, item);
                }
            }
            if (top_level)
            {
                module.functions.Add(vibeir.dynamic("main", /* body */ top_level, /* comments */ new List<dynamic>(), /* is_top_level */ true));  // cross-module type(s): Function
                setattr(module, "body", list(top_level));
            }
            return module;
        #endif
            throw new System.NotImplementedException("bulk build: parse_module");
        }
    }

    public static partial class Program
    {
        // duck type: kind
        public static string _module_item_kind(dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (isinstance(item, vibeir.dynamic))  // cross-module type(s): Function
            {
                return "function";
            }
            if (isinstance(item, vibeir.dynamic))  // cross-module type(s): TypeDecl
            {
                return "type";
            }
            if (isinstance(item, vibeir.dynamic))  // cross-module type(s): Stmt
            {
                if (item.kind == "comment")
                {
                    return "comment";
                }
                if (item.kind == "raw")
                {
                    return "raw";
                }
                return "top";
            }
            return "top";
        #endif
            throw new System.NotImplementedException("bulk build: _module_item_kind");
        }

        // duck type: functions
        public static void _module_add_function(dynamic module, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            module.functions.Add(item);
        #endif
            throw new System.NotImplementedException("bulk build: _module_add_function");
        }

        // duck type: types
        public static void _module_add_type(dynamic module, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            module.types.Add(item);
        #endif
            throw new System.NotImplementedException("bulk build: _module_add_type");
        }

        // duck type: comments
        // duck type: comments
        public static void _module_add_comment(dynamic module, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            module.comments.AddRange(item.comments);
        #endif
            throw new System.NotImplementedException("bulk build: _module_add_comment");
        }

        // duck type: comments
        // duck type: raw
        public static void _module_add_raw(dynamic module, dynamic item)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // Unparsed lines and preprocessor directives are kept as comments so no
            // source information is lost.
            module.comments.Add(vibeir.dynamic(/* text */ item.raw, /* style */ "line", /* placement */ "before"));  // cross-module type(s): Comment
        #endif
            throw new System.NotImplementedException("bulk build: _module_add_raw");
        }

        /// Parse C++ source into a VibeIR module.
        public static dynamic parse(string source)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var units = _scan_lines((source || ""));
            List<dynamic> segs = new List<dynamic>();  // cross-module type(s): Seg
            foreach (var line in _merge_continuations(units))
            {
                segs.AddRange(_expand_braces(line));
            }
            var module = new _Parser(segs).parse_module();
            // #include directives become imports; other directives are preserved as
            // comments so no preprocessor information is lost.
            List<dynamic> imports = new List<dynamic>();  // cross-module type(s): Import
            List<dynamic> kept = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var c in module.comments)
            {
                var m = _INCLUDE_RE.match(c.text.Trim());
                if (m)
                {
                    imports.Add(vibeir.dynamic(/* path */ m.group(1)));  // cross-module type(s): Import
                } else {
                    kept.Add(c);
                }
            }
            module.imports = (imports + module.imports);
            module.comments = kept;
            return module;
        #endif
            throw new System.NotImplementedException("bulk build: parse");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _MODULE_ITEM_HANDLERS = new Dictionary<string, dynamic> { {"function", _module_add_function}, {"type", _module_add_type}, {"comment", _module_add_comment}, {"raw", _module_add_raw} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

