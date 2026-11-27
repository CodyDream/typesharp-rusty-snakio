/// TypeScript source -> VibeIR frontend.
/// 
/// Thin re-export of :mod:`frontends.ts_impl`, which splits the parser by concern
/// (lex / expr / stmt / decl / parse).  Kept here so existing
/// ``frontends.typescript_frontend.parse`` imports keep working unchanged.
/// 
/// Public entry point: ``parse(source: str) -> vibeir.Module``.
using System;
using System.Collections.Generic;
// using ts_impl.parse;  // Python import, not a C# namespace
// using ts_impl.parse;  // Python import, not a C# namespace
namespace typescript_frontend_6e6ab2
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

