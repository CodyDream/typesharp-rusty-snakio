/// C++ comment / line scanning.
/// 
/// Physical lines are stripped of comments while retaining the original text,
/// then logical continuation lines are merged and braces are expanded into their
/// own segments so block parsing is depth driven.
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
namespace lex_f1a09b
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
    /// One logical code segment (comments already extracted).
    public class Seg
    {
        public string code;
        public string raw;
        public int no;
        public List<dynamic> comments { get; set; } = default;  // original initializer: new List<dynamic>()  // cross-module type(s): Comment
    }

    public static partial class Program
    {
        public static string _clean_block(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var @out = new List<dynamic>();
            foreach (var line in text.Split("\n"))
            {
                var s = line.Trim();
                if (s.StartsWith("*"))
                {
                    s = s[/* 1: */ null].Trim();
                }
                @out.Add(s);
            }
            return string.Join("\n", @out);
        #endif
            throw new System.NotImplementedException("bulk build: _clean_block");
        }

        public static dynamic _make_comment(string text, string style, string placement)  // cross-module type(s): Comment
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var t = text.Trim();
            if (t.StartsWith("///") || t.StartsWith("//!"))
            {
                (style, t) = ("doc", t[/* 3: */ null].Trim());
            } else {
                if (t.StartsWith("//"))
                {
                    t = t[/* 2: */ null].Trim();
                } else {
                    if (t.StartsWith("/**"))
                    {
                        style = "doc";
                        t = t[/* 3: */ null];
                        if (t.EndsWith("*/"))
                        {
                            t = t[/* :-2 */ null];
                        }
                        t = _clean_block(t);
                    } else {
                        if (t.StartsWith("/*"))
                        {
                            style = ((style != "doc")) ? ("block") : ("doc");
                            t = t[/* 2: */ null];
                            if (t.EndsWith("*/"))
                            {
                                t = t[/* :-2 */ null];
                            }
                            t = _clean_block(t);
                        }
                    }
                }
            }
            return vibeir.dynamic(/* text */ t.Trim(), /* style */ style, /* placement */ placement);  // cross-module type(s): Comment
        #endif
            throw new System.NotImplementedException("bulk build: _make_comment");
        }

        /// Strip comments from every physical line and remember them separately.
        public static List<Seg> _scan_lines(string source)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<Seg> units = new List<Seg>();
            var in_block = false;
            List<string> block_buf = new List<string>();
            var block_style = "block";
            foreach (var no_line in enumerate(source.splitlines(), 1))
            {
                List<string> chars = new List<string>();
                List<dynamic> comments = new List<dynamic>();  // cross-module type(s): Comment
                (i, n) = (0, line.Count);
                {
                    var in_str = false;
                    var in_char = false;
                    var esc = false;
                }
                while (i < n)
                {
                    var c = line[i];
                    if (in_block)
                    {
                        if (((c == "*") && ((i + 1) < n)) && (line[(i + 1)] == "/"))
                        {
                            block_buf.Add("*/");
                            comments.Add(_make_comment(string.Join("", block_buf), block_style, (string.Join("", chars).Trim()) ? ("inline") : ("before")));
                            (block_buf, in_block) = (new List<dynamic>(), false);
                            i = (i + 2);
                        } else {
                            block_buf.Add(c);
                            i = (i + 1);
                        }
                        continue;
                    }
                    if (in_str)
                    {
                        chars.Add(c);
                        if (esc)
                        {
                            esc = false;
                        } else {
                            if (c == "\\")
                            {
                                esc = true;
                            } else {
                                if (c == "\"")
                                {
                                    in_str = false;
                                }
                            }
                        }
                        i = (i + 1);
                        continue;
                    }
                    if (in_char)
                    {
                        chars.Add(c);
                        if (esc)
                        {
                            esc = false;
                        } else {
                            if (c == "\\")
                            {
                                esc = true;
                            } else {
                                if (c == "'")
                                {
                                    in_char = false;
                                }
                            }
                        }
                        i = (i + 1);
                        continue;
                    }
                    if (c == "\"")
                    {
                        in_str = true;
                        chars.Add(c);
                        i = (i + 1);
                        continue;
                    }
                    if (c == "'")
                    {
                        in_char = true;
                        chars.Add(c);
                        i = (i + 1);
                        continue;
                    }
                    if (((c == "/") && ((i + 1) < n)) && (line[(i + 1)] == "/"))
                    {
                        var body = line[/* i + 2: */ null];
                        var style = (body.StartsWith(("/", "!"))) ? ("doc") : ("line");
                        comments.Add(_make_comment(("//" + body), style, (string.Join("", chars).Trim()) ? ("inline") : ("before")));
                        break;
                    }
                    if (((c == "/") && ((i + 1) < n)) && (line[(i + 1)] == "*"))
                    {
                        block_style = ((((i + 2) < n) && (line[(i + 2)] == "*"))) ? ("doc") : ("block");
                        block_buf = ((block_style == "doc")) ? (new List<string> { "/**" }) : (new List<string> { "/*" });
                        i = (i + ((block_style == "doc")) ? (3) : (2));
                        in_block = true;
                        continue;
                    }
                    chars.Add(c);
                    i = (i + 1);
                }
                if (in_block)
                {
                    block_buf.Add("\n");
                }
                units.Add(new Seg(string.Join("", chars).Trim(), line, no, comments));
            }
            if (in_block)
            {
                units.Add(new Seg("", "", (source.splitlines().Count + 1), new List<dynamic> { _make_comment(string.Join("", block_buf), block_style, "before") }));  // cross-module type(s): Comment
            }
            return units;
        #endif
            throw new System.NotImplementedException("bulk build: _scan_lines");
        }

        public static bool _needs_continuation(string code)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var s = code.Trim();
            if (s.Length == 0)
            {
                return false;
            }
            if (s.EndsWith("\\"))
            {
                return true;
            }
            (depth, in_str, in_char, esc) = (0, false, false, false);
            foreach (var c in s)
            {
                if (in_str)
                {
                    if (esc)
                    {
                        var esc = false;
                    } else {
                        if (c == "\\")
                        {
                            esc = true;
                        } else {
                            if (c == "\"")
                            {
                                var in_str = false;
                            }
                        }
                    }
                    continue;
                }
                if (in_char)
                {
                    if (esc)
                    {
                        esc = false;
                    } else {
                        if (c == "\\")
                        {
                            esc = true;
                        } else {
                            if (c == "'")
                            {
                                var in_char = false;
                            }
                        }
                    }
                    continue;
                }
                if (c == "\"")
                {
                    in_str = true;
                } else {
                    if (c == "'")
                    {
                        in_char = true;
                    } else {
                        if ("([".Contains(c))
                        {
                            depth = (depth + 1);
                        } else {
                            if ((")]".Contains(c)))
                            {
                                depth = (depth - 1);
                            }
                        }
                    }
                }
            }
            if (depth > 0)
            {
                return true;
            }
            // NB: a trailing ':' is deliberately *not* treated as a continuation: it
            // usually terminates a class access specifier (`public:`) or a label.
            return Convert.ToBoolean(re.search("(?:\\+|-|\\*|/|%|=|,|&&|\\|\\||==|!=|<=|>=|<<|>>|&|\\||\\^|\\?)$", s));
        #endif
            throw new System.NotImplementedException("bulk build: _needs_continuation");
        }

        public static List<Seg> _merge_continuations(List<Seg> units)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<Seg> merged = new List<Seg>();
            Seg cur = null;
            foreach (var u in units)
            {
                if (cur == null)
                {
                    if (u.code)
                    {
                        cur = new Seg(u.code, u.raw, u.no, list(u.comments));
                    } else {
                        merged.Add(new Seg("", u.raw, u.no, list(u.comments)));
                    }
                    continue;
                }
                if (_needs_continuation(cur.code))
                {
                    cur.code = (u.code) ? (((cur.code + " ") + u.code)) : (cur.code);
                    cur.raw = (cur.raw + ("\n" + u.raw));
                    cur.comments.AddRange(u.comments);
                    continue;
                }
                merged.Add(cur);
                if (u.code)
                {
                    cur = new Seg(u.code, u.raw, u.no, list(u.comments));
                } else {
                    merged.Add(new Seg("", u.raw, u.no, list(u.comments)));
                    cur = null;
                }
            }
            if (cur != null)
            {
                merged.Add(cur);
            }
            return merged;
        #endif
            throw new System.NotImplementedException("bulk build: _merge_continuations");
        }

        /// Turn braces into their own segments so block parsing is depth driven.
        public static List<Seg> _expand_braces(Seg line)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var code = line.code;
            if (!code)
            {
                return new List<Seg> { new Seg("", line.raw, line.no, list(line.comments)) };
            }
            List<ValueTuple<string, string>> pieces = new List<ValueTuple<string, string>>();
            List<string> buf = new List<string>();
            {
                var in_str = false;
                var in_char = false;
                var esc = false;
            }
            foreach (var c in code)
            {
                if (in_str)
                {
                    buf.Add(c);
                    if (esc)
                    {
                        esc = false;
                    } else {
                        if (c == "\\")
                        {
                            esc = true;
                        } else {
                            if (c == "\"")
                            {
                                in_str = false;
                            }
                        }
                    }
                    continue;
                }
                if (in_char)
                {
                    buf.Add(c);
                    if (esc)
                    {
                        esc = false;
                    } else {
                        if (c == "\\")
                        {
                            esc = true;
                        } else {
                            if (c == "'")
                            {
                                in_char = false;
                            }
                        }
                    }
                    continue;
                }
                if (c == "\"")
                {
                    in_str = true;
                    buf.Add(c);
                    continue;
                }
                if (c == "'")
                {
                    in_char = true;
                    buf.Add(c);
                    continue;
                }
                if ("{}".Contains(c))
                {
                    var head = string.Join("", buf).Trim();
                    if (head)
                    {
                        pieces.Add(("code", head));
                    }
                    pieces.Add(("brace", c));
                    buf = new List<dynamic>();
                    continue;
                }
                buf.Add(c);
            }
            var tail = string.Join("", buf).Trim();
            if (tail)
            {
                pieces.Add(("code", tail));
            }
            if (!pieces)
            {
                return new List<Seg> { new Seg("", line.raw, line.no, list(line.comments)) };
            }
            List<Seg> result = new List<Seg>();
            foreach (var idx_text in enumerate(pieces))
            {
                var comments = ((idx == (pieces.Count - 1))) ? (list(line.comments)) : (new List<dynamic>());
                if (text == ";")  // stray semicolon after a class / block
                {
                    continue;
                }
                result.Add(new Seg(text, text, line.no, comments));
            }
            if (!result)
            {
                result.Add(new Seg("", line.raw, line.no, list(line.comments)));
            }
            // keep comments alive even if the semicolon was the only last segment
            if ((result && (result[-1].comments != line.comments)) && line.comments)
            {
                foreach (var c in line.comments)
                {
                    if (!(/* membership helper: result[-1].comments */ false))
                    {
                        result[-1].comments.Add(c);
                    }
                }
            }
            return result;
        #endif
            throw new System.NotImplementedException("bulk build: _expand_braces");
        }
    }
}

