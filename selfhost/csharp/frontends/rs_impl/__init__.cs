/// Rust frontend implementation package.
/// 
/// The parsing engine is language-parameterised (it is shared in shape with the
/// C# frontend); this package binds it to ``LANG = "rust"``.  Concern modules:
/// 
/// lex   - comment scanning and chunk splitting
/// expr  - expression tokenizer / recursive-descent parser
/// stmt  - simple statements and comment helpers
/// decl  - function / type / import header recognition
/// parse - block parser, module assembly and the public ``parse``
using System.Collections.Generic;
// using parse.LANG;  // Python import, not a C# namespace
// using parse.parse;  // Python import, not a C# namespace
namespace __init___ba7fac
{

    public static partial class Program
    {
        // Python __all__ = new List<string> { "parse", "LANG" } (export metadata, not a C# member)
    }
}

