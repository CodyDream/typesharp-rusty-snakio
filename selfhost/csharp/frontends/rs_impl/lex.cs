/// Lexing / comment scanning for the C-style frontends (Rust, C#).
/// 
/// Blanks out comments while preserving offsets, collects first-class comment
/// records with style/placement, and splits code into ``;`` / ``{`` / ``}``
/// chunks.  Purely mechanical: offsets are kept so comments can be reattached to
/// the statement that follows or shares a line with them.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using vibeir;  // Python import, not a C# namespace
namespace lex_f77beb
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


    // @dataclass
    public class _CommentRec
    {
        public int start;
        public int end;
        public int line;
        public dynamic comment;  // cross-module type(s): Comment
    }

    // @dataclass
    /// A piece of code terminated by ';', '{' or '}' at top bracket depth.
    public class _Chunk
    {
        public string text;
        public int start;
        public int end;
        public int line_start;
        public int line_end;
        public List<dynamic> before { get; set; } = default;  // original initializer: new List<dynamic>()  // cross-module type(s): Comment
        public List<dynamic> inline { get; set; } = default;  // original initializer: new List<dynamic>()  // cross-module type(s): Comment
    }

    public static partial class Program
    {
        // original module constant _COMMENT_OPENERS = new Dictionary<string, string> { {"//", "line"}, {"///", "doc"}, {"/*", "block"}, {"/**", "doc"} }
        public static readonly dynamic _COMMENT_OPENERS = null;

        /// Index just past a string literal starting at *i*, or None.
        public static int? _string_end(string s, int i)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var n = s.Length;
            // Rust raw strings: r#"..."#, br##"..."##
            var m = re.match("(?:[rR][bB]?|[bB][rR])?(#+)\"", s[/* i: */ null]);
            if (m && m.group(1))
            {
                var close = ("\"" + m.group(1));
                var j = s.IndexOf(close, (i + m.end()));
                return ((j < 0)) ? (null) : ((j + close.Length));
            }
            // C# style verbatim string (harmless here)
            if (s.StartsWith("@\"", i))
            {
                j = (i + 2);
                while (j < n)
                {
                    if (s[j] == "\"")
                    {
                        if (((j + 1) < n) && (s[(j + 1)] == "\""))
                        {
                            j = (j + 2);
                            continue;
                        }
                        return (j + 1);
                    }
                    j = (j + 1);
                }
                return null;
            }
            m = re.match("(?:[rR][bB]?|[bB][rR]|[@$])?\"", s[/* i: */ null]);
            if (!m)
            {
                return null;
            }
            j = (i + m.end());
            while (j < n)
            {
                if (s[j] == "\\")
                {
                    j = (j + 2);
                    continue;
                }
                if (s[j] == "\"")
                {
                    return (j + 1);
                }
                if (s[j] == "\n")
                {
                    return j;
                }
                j = (j + 1);
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _string_end");
        }

        /// Index just past a character literal; None for Rust lifetimes like 'a.
        public static int? _char_end(string s, int i)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (s[i] != "'")
            {
                return null;
            }
            var j = (i + 1);
            if (j >= s.Length)
            {
                return null;
            }
            if (s[j] == "\\")
            {
                j = (j + 2);
            } else {
                j = (j + 1);
            }
            if ((j < s.Length) && (s[j] == "'"))
            {
                return (j + 1);
            }
            return null;
        #endif
            throw new System.NotImplementedException("bulk build: _char_end");
        }

        public static dynamic _line_index(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var newlines = re.finditer("\n", text).Select(m => m.start()).ToList();
            // def line_at(pos: int) -> int:
            //     return bisect.bisect_right(newlines, pos) + 1
            return line_at;
        #endif
            throw new System.NotImplementedException("bulk build: _line_index");
        }

        /// Blank out comments (preserving offsets/newlines) and collect them.
        public static ValueTuple<string, List<_CommentRec>> _strip_comments(string source)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var clean = list(source);
            List<_CommentRec> recs = new List<_CommentRec>();
            var n = source.Length;
            var line_at = _line_index(source);
            var i = 0;
            while (i < n)
            {
                var c = source[i];
                var se = _string_end(source, i);
                if ((se != null) && ("\"rRbB@$".Contains(c)))
                {
                    i = se;
                    continue;
                }
                var ce = _char_end(source, i);
                if (ce != null)
                {
                    i = ce;
                    continue;
                }
                if (((c == "/") && ((i + 1) < n)) && (source[(i + 1)] == "/"))
                {
                    var j = source.IndexOf("\n", i);
                    if (j < 0)
                    {
                        j = n;
                    }
                    var line_start = (source.LastIndexOf("\n", 0, i) + 1);
                    var inline = Convert.ToBoolean(source[/* line_start:i */ null].Trim());
                    var style = (source.StartsWith("///", i)) ? (Program._COMMENT_OPENERS["///"]) : (Program._COMMENT_OPENERS["//"]);
                    var raw = source[/* i + (3 if style == 'doc' else 2):j */ null];
                    recs.Add(new _CommentRec(i, j, line_at(i), ir.dynamic(raw.Trim(), style, (inline) ? ("inline") : ("before"))));  // cross-module type(s): Comment
                    foreach (var k in Enumerable.Range(0, i))
                    {
                        clean[k] = " ";
                    }
                    i = j;
                    continue;
                }
                if (((c == "/") && ((i + 1) < n)) && (source[(i + 1)] == "*"))
                {
                    j = source.IndexOf("*/", (i + 2));
                    if (j < 0)
                    {
                        j = (n - 2);
                    }
                    var end = Math.Min(n, (j + 2));
                    line_start = (source.LastIndexOf("\n", 0, i) + 1);
                    inline = Convert.ToBoolean(source[/* line_start:i */ null].Trim());
                    style = (source.StartsWith("/**", i)) ? (Program._COMMENT_OPENERS["/**"]) : (Program._COMMENT_OPENERS["/*"]);
                    var block = source[/* i:end */ null];
                    var lines = block.Split("\n");
                    foreach (var k_ln in enumerate(lines))
                    {
                        var t = ln.Trim();
                        if (k == 0)
                        {
                            t = t[/* 2: */ null].TrimStart("*").Trim();
                        }
                        if ((k == (lines.Count - 1)) && t.EndsWith("*/"))
                        {
                            t = t[/* :-2 */ null].Trim();
                        } else {
                            if (k > 0)
                            {
                                t = t.TrimStart("*").Trim();
                            }
                        }
                        if (t)
                        {
                            recs.Add(new _CommentRec(i, (i + block.Count), (line_at(i) + k), ir.dynamic(t, style, ((inline && (k == 0))) ? ("inline") : ("before"))));  // cross-module type(s): Comment
                        }
                    }
                    foreach (var k in Enumerable.Range(0, i))
                    {
                        if (clean[k] != "\n")
                        {
                            clean[k] = " ";
                        }
                    }
                    i = end;
                    continue;
                }
                i = (i + 1);
            }
            return (string.Join("", clean), recs);
        #endif
            throw new System.NotImplementedException("bulk build: _strip_comments");
        }

        public static List<_Chunk> _make_chunks(string clean)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var n = clean.Length;
            var line_at = _line_index(clean);
            List<_Chunk> chunks = new List<_Chunk>();
            var start = 0;
            var depth = 0;
            var i = 0;
            while (i < n)
            {
                var c = clean[i];
                var se = _string_end(clean, i);
                if ((se != null) && ("\"rRbB@$".Contains(c)))
                {
                    i = se;
                    continue;
                }
                var ce = _char_end(clean, i);
                if (ce != null)
                {
                    i = ce;
                    continue;
                }
                if ("([".Contains(c))
                {
                    depth = (depth + 1);
                } else {
                    if ((")]".Contains(c)))
                    {
                        depth = Math.Max(0, (depth - 1));
                    } else {
                        if ((depth == 0) && (";{}".Contains(c)))
                        {
                            var text = clean[/* start:i + 1 */ null].Trim();
                            if (text)
                            {
                                var first = (start + (clean[/* start:i + 1 */ null].Count - clean[/* start:i + 1 */ null].TrimStart().Count));
                                chunks.Add(new _Chunk(text, first, (i + 1), line_at(first), line_at(i)));
                            }
                            start = (i + 1);
                        }
                    }
                }
                i = (i + 1);
            }
            var tail = clean[/* start: */ null].Trim();
            if (tail)
            {
                first = (start + (clean[/* start: */ null].Count - clean[/* start: */ null].TrimStart().Count));
                chunks.Add(new _Chunk(tail, first, n, line_at(first), line_at(Math.Max(0, (n - 1)))));
            }
            return chunks;
        #endif
            throw new System.NotImplementedException("bulk build: _make_chunks");
        }

        /// Attach comment records to chunks; return those with no home (trailing).
        public static List<dynamic> _attach_comments(List<_Chunk> chunks, List<_CommentRec> recs)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<dynamic> trailing = new List<dynamic>();  // cross-module type(s): Comment
            foreach (var rec in recs)
            {
                var c = rec.comment;
                var placed = false;
                if (c.placement == "inline")
                {
                    var cands = chunks.Where(ch => ((ch.line_start <= rec.line) <= ch.line_end) && (ch.end <= rec.start)).Select(ch => ch).ToList();
                    if (cands)
                    {
                        cands[-1].inline.Add(c);
                        placed = true;
                    }
                }
                if (!placed)
                {
                    var target = next(chunks.Where(ch => ch.start >= rec.end).Select(ch => ch), null);
                    if (target != null)
                    {
                        target.before.Add(c);
                    } else {
                        trailing.Add(c);
                    }
                }
            }
            return trailing;
        #endif
            throw new System.NotImplementedException("bulk build: _attach_comments");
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
            // Comment introducers keyed by the delimiter found by the scanner.  The value
            // selects how the raw body is trimmed and what ``style`` the Comment receives.
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

