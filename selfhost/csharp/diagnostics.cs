/// Small, dependency-free helpers for readable one-line diagnostics.
/// 
/// The CLI must never print a traceback for an expected failure (bad input file,
/// unknown language, syntax error in source, ...).  This module turns an
/// exception into a compact ``path:line:col: message`` string using only public
/// attributes of the exception -- no traceback extraction, no ``traceback``
/// module, no source-file re-reading.
/// 
/// Public API:
/// format_exception(exc, *, path=None, source=None) -> str
/// format_diagnostics(items) -> str
/// Diagnostic  -- optional structured representation with a nice __str__
using System;
using System.Linq;
using System.Collections.Generic;
namespace diagnostics_3c9c56
{

    // @dataclass(frozen=True)
    /// A structured diagnostic: optional path/position plus a message.
    public class Diagnostic
    {
        public string path = default;  // original initializer: null
        public int? line = default;  // original initializer: null
        public int? col = default;  // original initializer: null
        public string message = default;  // original initializer: ""

        /// Render as ``path:line:col: message`` (skipping missing fields).
        public override string ToString()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var position = null;
            if ((this.line != null) || (this.col != null))
            {
                position = string.Format("{}:{}", ((this.line != null)) ? (this.line) : ("?"), ((this.col != null)) ? (this.col) : ("?"));
            }
            var head = string.Join(":", (this.path, position).Where(part => (part != null) && (part != "")).Select(part => part));
            return (head) ? (string.Format("{}: {}", head, this.message)) : (this.message);
        #endif
            throw new System.NotImplementedException("bulk build: __str__");
        }

        // @classmethod
        /// Build a Diagnostic from *exc* using the same rules as format_exception.
        public Diagnostic from_exception(Exception exc, string path = null, string source = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (path_str, line, col, message) = _parts(exc, path, source);
            return this(/* path */ path_str, /* line */ ((line != null)) ? (Convert.ToInt32(line)) : (null), /* col */ ((col != null)) ? (Convert.ToInt32(col)) : (null), /* message */ message);
        #endif
            throw new System.NotImplementedException("bulk build: from_exception");
        }
    }

    public static partial class Program
    {
        // Python __all__ = new List<string> { "Diagnostic", "format_exception", "format_diagnostics" } (export metadata, not a C# member)
        // original module constant _ERRNO_PREFIX = "[errno"
        public static readonly dynamic _ERRNO_PREFIX = null;

        /// Return a single-line message for *exc* (empty messages use the class name).
        public static string _message(Exception exc)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var message = string.Join(" ", (exc).ToString().Split());
            return (message || type(exc).__name__);
        #endif
            throw new System.NotImplementedException("bulk build: _message");
        }

        /// Decide whether the class name actually adds information to *message*.
        /// 
        /// It is omitted for syntax-style errors (the location plus message is
        /// enough), for messages that already repeat the class name, and for errno
        /// messages.  For unexpected exceptions the class name is the only hint
        /// about what kind of failure occurred, so it is kept.
        public static bool _include_class_name(Exception exc, string message)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var name = type(exc).__name__;
            if (message == name)
            {
                return false;
            }
            if (/* membership helper: _SELF_DESCRIBING */ false)
            {
                return false;
            }
            if (message.ToLower().Contains(name.ToLower()))
            {
                return false;
            }
            if (message.ToLower().StartsWith(Program._ERRNO_PREFIX))
            {
                return false;
            }
            return true;
        #endif
            throw new System.NotImplementedException("bulk build: _include_class_name");
        }

        /// Return ``line:col`` when the exception carries a position, else None.
        public static string _location(Exception exc)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var line = getattr(exc, "lineno", null);
            var col = getattr(exc, "offset", null);
            if ((line == null) && (col == null))
            {
                return null;
            }
            return string.Format("{}:{}", (isinstance(line, @int)) ? (line) : ("?"), (isinstance(col, @int)) ? (col) : ("?"));
        #endif
            throw new System.NotImplementedException("bulk build: _location");
        }

        /// Return a short offending-line snippet, if one is available.
        public static string _snippet(Exception exc, string source)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var text = (getattr(exc, "text", null) || source);
            if (!text)
            {
                return null;
            }
            if (!isinstance(text, str))
            {
                text = (text).ToString();
            }
            if (source && !getattr(exc, "text", null))
            {
                // ``source`` may be a whole file: pick the reported line when possible.
                var line = getattr(exc, "lineno", null);
                var lines = source.splitlines();
                if (isinstance(line, @int) && ((1 <= line) <= lines.Count))
                {
                    text = lines[(line - 1)];
                }
            }
            text = string.Join(" ", text.Split());
            if (!text)
            {
                return null;
            }
            if (text.Count > 60)
            {
                text = (text[/* :57 */ null] + "...");
            }
            return text;
        #endif
            throw new System.NotImplementedException("bulk build: _snippet");
        }

        /// Compute (path, line, col, message) used by both public helpers.
        public static ValueTuple<string, string, string, string> _parts(Exception exc, string path, string source)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var message = _message(exc);
            if (_include_class_name(exc, message))
            {
                message = string.Format("{}: {}", type(exc).__name__, message);
            }
            var snippet = _snippet(exc, source);
            if (snippet)
            {
                message = (message + string.Format(" (near: {!r})", snippet));
            }
            var line = getattr(exc, "lineno", null);
            var col = getattr(exc, "offset", null);
            return ((path) ? ((path).ToString()) : (null), (isinstance(line, @int)) ? ((line).ToString()) : (null), (isinstance(col, @int)) ? ((col).ToString()) : (null), message);
        #endif
            throw new System.NotImplementedException("bulk build: _parts");
        }

        /// Format *exc* as a single readable diagnostic line.
        /// 
        /// With a position (e.g. ``SyntaxError.lineno``/``offset``) the result is
        /// ``path:line:col: message``; without one it is ``path: message``, or just
        /// ``message`` when no ``path`` is given.  The exception class name is
        /// included only when it helps identify an otherwise opaque failure.
        /// ``source`` (optionally the whole source text) may add a short
        /// ``(near: '...')`` hint.  No traceback or stack frame is ever emitted.
        public static string format_exception(Exception exc, string path = null, string source = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            (path_str, line, col, message) = _parts(exc, path, source);
            var head = string.Join(":", (path_str, line, col).Where(part => part != null).Select(part => part));
            return (head) ? (string.Format("{}: {}", head, message)) : (message);
        #endif
            throw new System.NotImplementedException("bulk build: format_exception");
        }

        /// Join already-formatted diagnostics into one line per item.
        /// 
        /// ``None`` and blank entries are dropped; other objects are converted with
        /// :func:`str`, so both strings and :class:`Diagnostic` instances work.
        /// Returns an empty string when there is nothing to show.
        public static string format_diagnostics(List<object> items)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var lines = new List<dynamic>();
            foreach (var item in items)
            {
                if (item == null)
                {
                    continue;
                }
                var text = (item).ToString().Trim();
                if (text)
                {
                    lines.Add(text);
                }
            }
            return string.Join("\n", lines);
        #endif
            throw new System.NotImplementedException("bulk build: format_diagnostics");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // These exceptions already say what went wrong in their message; repeating the
            // class name would only add noise.
            var _SELF_DESCRIBING = frozenset(new HashSet<string> { "SyntaxError", "IndentationError", "TabError" });
            // OS errors carry "[Errno N] ..." which is more specific than the class name.
            // Tiny demo: two common CLI failures, formatted without any traceback.
            try
            {
                compile("x = (", "<demo>", "exec");
            }
            catch (Exception exc) when (exc is SyntaxError)
            {
                Console.WriteLine(format_exception(exc, path: "demo.py", source: "x = (\n"));  // pragma: no cover - demonstration only
            }
            Console.WriteLine(format_exception(FileNotFoundError("[Errno 2] No such file or directory: 'nope.py'"), path: "cli.py"));
            Console.WriteLine(format_diagnostics(new List<Diagnostic> { new Diagnostic("demo.py", 1, 5, "invalid syntax") }));
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

