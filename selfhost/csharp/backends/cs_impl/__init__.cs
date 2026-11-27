/// C# backend implementation, split by IR node family.
/// 
/// expr.py  - expressions and shared helpers
/// stmt.py  - statements
/// decl.py  - functions and type declarations
/// emit.py  - module assembly / public emit()
/// 
/// Only ``emit`` is part of the backend's public interface; ``cli.py`` imports
/// ``backends.csharp_backend.emit``, which re-exports the function defined here.
using System.Collections.Generic;
// using emit.emit;  // Python import, not a C# namespace
namespace __init___4a2cb8
{

    public static partial class Program
    {
        // Python __all__ = new List<string> { "emit" } (export metadata, not a C# member)
    }
}

