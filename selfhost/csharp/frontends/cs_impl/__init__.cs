/// C# frontend implementation package.
/// 
/// C# and Rust share one language-parameterised C-style parsing engine, which
/// lives in :mod:`frontends.rs_impl`.  This package binds it to ``LANG =
/// "csharp"`` and mirrors the concern-module layout for discoverability:
/// 
/// lex / expr / stmt / decl - C#-bound re-exports of the shared helpers
/// parse                    - module assembly / public ``parse``
using System.Collections.Generic;
// using parse.LANG;  // Python import, not a C# namespace
// using parse.parse;  // Python import, not a C# namespace
namespace __init___b5cca8
{

    public static partial class Program
    {
        // Python __all__ = new List<string> { "parse", "LANG" } (export metadata, not a C# member)
    }
}

