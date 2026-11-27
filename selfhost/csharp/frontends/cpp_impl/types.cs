/// C++ type spelling conversion.
/// 
/// Pointer/reference suffixes and cv-qualifiers are stripped for the canonical
/// name but retained in ``VType.original`` so a C++ backend can put them back.
/// Every conversion ultimately goes through ``vibeir.parse_type``.
// using vibeir;  // Python import, not a C# namespace
namespace types_22e5e1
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
        public static dynamic _convert_type(string text)  // cross-module type(s): VType
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!text)
            {
                return null;
            }
            var raw = re.sub("\\s+", " ", text.Trim());
            var core = raw;
            core = re.sub("\\bconst\\s*$", "", core).Trim();
            core = re.sub("\\bvolatile\\s*$", "", core).Trim();
            core = re.sub("[\\*&]+$", "", core).Trim();
            core = re.sub("^(?:const|volatile)\\s+", "", core).Trim();
            if (!core)
            {
                core = raw;
            }
            var vt = vibeir.parse_type(core);
            if (vt == null)
            {
                return null;
            }
            return vibeir.dynamic(/* name */ vt.name, /* original */ raw, /* args */ vt.args);  // cross-module type(s): VType
        #endif
            throw new System.NotImplementedException("bulk build: _convert_type");
        }

        public static bool _is_type_spelling(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = text.Trim();
            if (t.Length == 0)
            {
                return false;
            }
            if (_TYPE_START_RE.match(t))
            {
                return true;
            }
            if (_CUSTOM_TYPE_RE.match(t))
            {
                return true;
            }
            return false;
        #endif
            throw new System.NotImplementedException("bulk build: _is_type_spelling");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var _TYPE_START_RE = re.compile("^(?:const|volatile|static|extern|register|mutable|constexpr|inline|unsigned|signed|short|long|void|bool|char|wchar_t|int|float|double|auto)\\b");
            var _CUSTOM_TYPE_RE = re.compile("^(?:[A-Z][A-Za-z0-9_]*|std::[A-Za-z_]\\w*)(?:\\s*<.*>)?[\\*&]*$");
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

