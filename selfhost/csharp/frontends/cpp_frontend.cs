/// C++ -> VibeIR frontend.
/// 
/// Thin re-export of :mod:`frontends.cpp_impl`, which splits the parser by
/// concern (types / lex / expr / decl / stmt / parse).  Kept here so existing
/// ``frontends.cpp_frontend.parse`` imports keep working unchanged.
/// 
/// Public entry point: ``parse(source: str) -> vibeir.Module``.
using System;
using System.Collections.Generic;
// using cpp_impl.parse;  // Python import, not a C# namespace
// using cpp_impl.parse;  // Python import, not a C# namespace
namespace cpp_frontend_074dd0
{

    public static partial class Program
    {
        // Python __all__ = new List<string> { "parse" } (export metadata, not a C# member)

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
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

