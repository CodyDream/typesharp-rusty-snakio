/// Declaration recognition for the C-style frontends.
/// 
/// Function/type/namespace headers and import spellings are keyed by language in
/// small handler registries.  All type spellings go through ``vibeir.parse_type``
/// so the canonical type plus its original spelling survive intact.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
namespace decl_671c0f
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
        // original module constant _VISIBILITY_WORDS = ("public", "private", "protected", "internal")
        public static readonly dynamic _VISIBILITY_WORDS = null;
        // original module constant _RUST_TYPE_KIND = new Dictionary<string, string> { {"enum", "enum"}, {"trait", "trait"}, {"struct", "struct"}, {"union", "struct"} }
        public static readonly dynamic _RUST_TYPE_KIND = null;

        public static List<string> _split_params(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> parts = new List<string>();
            var depth = 0;
            var cur = "";
            foreach (var ch in text)
            {
                if ("<([".Contains(ch))
                {
                    depth = (depth + 1);
                } else {
                    if ((">)]".Contains(ch)))
                    {
                        depth = Math.Max(0, (depth - 1));
                    }
                }
                if ((ch == ",") && (depth == 0))
                {
                    parts.Add(cur.Trim());
                    cur = "";
                } else {
                    cur = (cur + ch);
                }
            }
            if (cur.Trim())
            {
                parts.Add(cur.Trim());
            }
            return parts;
        #endif
            throw new System.NotImplementedException("bulk build: _split_params");
        }

        public static List<dynamic> _rust_params(string text)  // cross-module type(s): Param
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> @out = new List<dynamic>();  // cross-module type(s): Param
            foreach (var part in _split_params(text))
            {
                var p = re.sub("^(?:mut|ref)\\s+", "", part.Trim());
                if (!(/* membership helper: p */ false))
                {
                    continue;
                }
                (name, typ) = p.Split(":", 1);
                @out.Add(ir.dynamic(name.Trim(), ir.parse_type(typ.Trim())));  // cross-module type(s): Param
            }
            return @out;
        #endif
            throw new System.NotImplementedException("bulk build: _rust_params");
        }

        // -- function headers ---------------------------------------------------------
        public static dynamic _fn_header_rust(string header, string lang)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _RUST_FN_RE.match(header.Trim());
            if (!m)
            {
                return null;
            }
            return ir.dynamic(/* name */ m.group("name"), /* params */ _rust_params(m.group("params")), /* return_type */ (m.group("ret")) ? (ir.parse_type(m.group("ret"))) : (null), /* visibility */ (m.group("vis").Trim()) ? ("public") : (""), /* is_async */ (/* membership helper: header[/* :m.start('name') * / null] */ false));  // cross-module type(s): Function
        #endif
            throw new System.NotImplementedException("bulk build: _fn_header_rust");
        }

        public static dynamic _fn_header_csharp(string header, string lang)  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _CSHARP_FN_RE.match(header.Trim());
            if (!m)
            {
                return null;
            }
            var mods = m.group("mods").Split();
            var vis = next(Program._VISIBILITY_WORDS.Where(x => /* membership helper: mods */ false).Select(x => x), "");
            List<dynamic> @params = new List<dynamic>();  // cross-module type(s): Param
            foreach (var part in _split_params(m.group("params")))
            {
                var p = _CSHARP_PARAM_MODS_RE.sub("", part.Trim());
                p = p.Split("=", 1)[0].Trim();
                var pm = _CSHARP_PARAM_RE.match(p);
                if (pm)
                {
                    @params.Add(ir.dynamic(pm.group("name"), ir.parse_type(pm.group("type"))));  // cross-module type(s): Param
                } else {
                    @params.Add(ir.dynamic(p, null));  // cross-module type(s): Param
                }
            }
            var fn = ir.dynamic(/* name */ m.group("name"), /* params */ @params, /* return_type */ (m.group("ret")) ? (ir.parse_type(m.group("ret"))) : (null), /* visibility */ vis, /* is_async */ (/* membership helper: mods */ false));  // cross-module type(s): Function
            var extra = mods.Where(x => !(System.Linq.Enumerable.Contains<object>(new object[] { "public", "private", "protected", "internal", "async" }, x))).Select(x => x).ToList();
            if (extra)
            {
                fn.comments.Add(ir.dynamic(string.Join(" ", extra), "line", "inline"));  // cross-module type(s): Comment
            }
            return fn;
        #endif
            throw new System.NotImplementedException("bulk build: _fn_header_csharp");
        }

        public static dynamic _parse_fn_header(string header, string lang = "rust")  // cross-module type(s): Function
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var handler = _FN_HEADER_HANDLERS[lang];
            return handler(header, lang);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_fn_header");
        }

        // -- type / namespace headers --------------------------------------------------
        public static ValueTuple<dynamic> _type_header_csharp(string header, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _CSHARP_TYPE_RE.match(header.Trim());
            if (!m)
            {
                return null;
            }
            return (m.group("kind"), m.group("name"), m.group("mods").Trim());
        #endif
            throw new System.NotImplementedException("bulk build: _type_header_csharp");
        }

        public static ValueTuple<dynamic> _type_header_rust(string header, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _RUST_TYPE_RE.match(header.Trim());
            if (!m)
            {
                return null;
            }
            return (Program._RUST_TYPE_KIND[m.group("kind")], m.group("name"), m.group("mods").Trim());
        #endif
            throw new System.NotImplementedException("bulk build: _type_header_rust");
        }

        /// Return ``(kind, name, modifiers)`` for a type header, or None.
        public static ValueTuple<string, string, string> _type_header(string header, string lang = "rust")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var handler = _TYPE_HEADER_HANDLERS[lang];
            return handler(header, lang);
        #endif
            throw new System.NotImplementedException("bulk build: _type_header");
        }

        public static string _namespace_header_csharp(string header, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _CSHARP_NS_RE.match(header.Trim());
            return (m) ? (("namespace " + m.group(1))) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _namespace_header_csharp");
        }

        public static string _namespace_header_rust(string header, string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var m = _RUST_NS_RE.match(header.Trim());
            return (m) ? (("mod " + m.group(1))) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _namespace_header_rust");
        }

        public static string _namespace_header(string header, string lang = "rust")
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var handler = _NAMESPACE_HEADER_HANDLERS[lang];
            return handler(header, lang);
        #endif
            throw new System.NotImplementedException("bulk build: _namespace_header");
        }

        // -- imports ------------------------------------------------------------------
        public static List<dynamic> _rust_imports(string text)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var s = re.sub("^use\\s+", "", text.Trim()).TrimEnd(";").Trim();
            var alias = "";
            var m = re.search("\\s+as\\s+([A-Za-z_]\\w*)$", s);
            if (m)
            {
                alias = m.group(1);
                s = s[/* :m.start() */ null].Trim();
            }
            if ((/* membership helper: s */ false) && s.EndsWith("}"))
            {
                (head, inner) = s.Split("::{", 1);
                var parts = inner[/* :-1 */ null].Split(",").Where(p => p.Trim()).Select(p => p.Trim()).ToList();
                return parts.Select(p => ir.dynamic(((head.Trim() + "::") + p), alias)).ToList();  // cross-module type(s): Import
            }
            if (s.EndsWith("::*"))
            {
                return new List<dynamic> { ir.dynamic(s) };  // cross-module type(s): Import
            }
            return new List<dynamic> { ir.dynamic(s, alias) };  // cross-module type(s): Import
        #endif
            throw new System.NotImplementedException("bulk build: _rust_imports");
        }

        public static List<dynamic> _csharp_imports(string text)  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var s = re.sub("^using\\s+", "", text.Trim()).TrimEnd(";").Trim();
            if (s.StartsWith("static "))
            {
                s = s[/* len('static '): */ null].Trim();
            }
            var m = re.match("^([A-Za-z_]\\w*)\\s*=\\s*(.+)$", s);
            if (m)
            {
                return new List<dynamic> { ir.dynamic(m.group(2).Trim(), m.group(1)) };  // cross-module type(s): Import
            }
            return new List<dynamic> { ir.dynamic(s) };  // cross-module type(s): Import
        #endif
            throw new System.NotImplementedException("bulk build: _csharp_imports");
        }

        public static List<dynamic> _parse_imports(string text, string lang = "rust")  // cross-module type(s): Import
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var handler = _IMPORT_HANDLERS[lang];
            return handler(text);
        #endif
            throw new System.NotImplementedException("bulk build: _parse_imports");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try  // package import (cli.py / tests)
            {
            }
            catch (Exception e) when (e is (ImportError, ValueError))
            {
                // direct import / script use
            }
            var _RUST_FN_RE = re.compile("^(?P<vis>(?:pub(?:\\([^)]*\\))?\\s+)?)(?:async\\s+)?fn\\s+(?P<name>[A-Za-z_]\\w*)(?:<[^>]*>)?\\s*\\((?P<params>.*)\\)\\s*(?:->\\s*(?P<ret>.+))?$", re.S);
            var _CSHARP_FN_RE = re.compile("^(?P<mods>(?:(?:public|private|protected|internal|static|virtual|override|abstract|sealed|async|extern|partial|unsafe|new|readonly)\\s+)*)(?:(?P<ret>[A-Za-z_]\\w*(?:\\.[A-Za-z_]\\w*)*(?:<[^()]*>)?(?:\\[\\])?(?:\\?)?)\\s+)?(?P<name>[A-Za-z_]\\w*)(?:<[^>]*>)?\\s*\\((?P<params>.*)\\)$", re.S);
            var _CSHARP_PARAM_MODS_RE = re.compile("^(?:ref|out|in|params|this)\\s+");
            var _CSHARP_PARAM_RE = re.compile("^(?P<type>[A-Za-z_]\\w*(?:\\.[A-Za-z_]\\w*)*(?:<[^>]*>)?(?:\\[\\])?(?:\\?)?)\\s+(?P<name>[A-Za-z_]\\w*)$");
            var _CSHARP_TYPE_RE = re.compile("^(?P<mods>(?:(?:public|private|protected|internal|abstract|sealed|static|partial|new)\\s+)*)(?P<kind>class|struct|interface|record|enum)\\s+(?P<name>[A-Za-z_]\\w*)(?:\\s*:\\s*[^{]+)?$");
            var _RUST_TYPE_RE = re.compile("^(?P<mods>(?:pub(?:\\([^)]*\\))?\\s+)?)(?P<kind>struct|enum|trait|union)\\s+(?P<name>[A-Za-z_]\\w*)(?:<[^>]*>)?(?:\\s*:\\s*[^{]+)?$");
            var _CSHARP_NS_RE = re.compile("^namespace\\s+([\\w.]+)$");
            var _RUST_NS_RE = re.compile("^mod\\s+([A-Za-z_]\\w*)$");
            var _CS_PROPERTY_RE = re.compile("^(?P<mods>(?:(?:public|private|protected|internal|static|virtual|override|abstract|sealed|extern|partial|new|readonly)\\s+)*)(?P<type>[A-Za-z_]\\w*(?:\\.[A-Za-z_]\\w*)*(?:<[^>]*>)?(?:\\[\\])?(?:\\?)?)\\s+(?P<name>[A-Za-z_]\\w*)$");
            var _CS_FIELD_RE = re.compile("^(?P<mods>(?:(?:public|private|protected|internal|static|readonly|const|volatile|unsafe|extern|partial|new|abstract|sealed|virtual|override)\\s+)*)(?P<type>[A-Za-z_]\\w*(?:\\.[A-Za-z_]\\w*)*(?:<[^;=]+>)?(?:\\[\\])?(?:\\?)?)\\s+(?P<name>[A-Za-z_]\\w*)\\s*(?:=\\s*(?P<expr>.*))?$", re.S);
            // Unknown languages deliberately fall through to the C# form, mirroring the
            // original `if lang == "rust": ... else: ...` control flow.
            var _FN_HEADER_HANDLERS = new Dictionary<string, dynamic> { {"rust", _fn_header_rust} };
            var _TYPE_HEADER_HANDLERS = new Dictionary<string, dynamic> { {"csharp", _type_header_csharp} };
            var _NAMESPACE_HEADER_HANDLERS = new Dictionary<string, dynamic> { {"csharp", _namespace_header_csharp} };
            var _IMPORT_HANDLERS = new Dictionary<string, dynamic> { {"rust", _rust_imports}, {"csharp", _csharp_imports} };
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

