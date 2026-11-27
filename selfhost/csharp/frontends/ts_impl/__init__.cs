/// TypeScript frontend implementation package.
/// 
/// The parser state lives in one composite class; its methods are grouped by
/// concern into mixins:
/// 
/// lex   - tokenizer, token/comment records, string unescaping
/// expr  - expression parsing and print-call normalisation
/// stmt  - statements, blocks and the keyword dispatch registry
/// decl  - imports, functions and classes
/// parse - module assembly and the public ``parse``
using System.Collections.Generic;
// using parse.parse;  // Python import, not a C# namespace
namespace __init___fe558c
{

    public static partial class Program
    {
        // Python __all__ = new List<string> { "parse" } (export metadata, not a C# member)
    }
}

