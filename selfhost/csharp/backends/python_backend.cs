/// Python backend: VibeIR -> Python source.
/// 
/// Implements the ``emit(module: vibeir.Module) -> str`` contract from SPEC.md.
/// Implementation lives in ``backends.py_impl``; this module is a thin re-export
/// so existing imports (e.g. ``cli.py``) keep working.
using System;
using System.Collections.Generic;
// using py_impl.emit.emit;  // Python import, not a C# namespace
// using backends.py_impl.emit.emit;  // Python import, not a C# namespace
namespace python_backend_ae12da
{

    public static partial class Program
    {
        // Python __all__ = new List<string> { "emit" } (export metadata, not a C# member)

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try  // normal import when the package is on sys.path
            {
            }
            catch (Exception e) when (e is ImportError)
            {
                sys.path.Insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))));  // e.g. when the file is run directly
            }
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

