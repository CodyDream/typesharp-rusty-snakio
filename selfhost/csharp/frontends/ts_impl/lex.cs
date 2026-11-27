/// TypeScript tokenizer / comment scanning.
/// 
/// A small hand-written scanner: whitespace, line/block comments (with style and
/// placement), strings (including backtick templates), numbers and identifiers.
/// Comments are collected separately from tokens and attached later by line.
using System;
using System.Collections.Generic;
namespace lex_089297
{

    public class _Tok
    {
        public List<dynamic> __slots__ = default;  // original initializer: ("kind", "value", "line", "col")
        public string kind;
        public string value;
        public int line;
        public int col;

        public _Tok(string kind, string value, int line, int col)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.kind = kind;
            this.value = value;
            this.line = line;
            this.col = col;
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }

        public string __repr__()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return $"_Tok({this.kind}, {(this.value).ToString()}, {this.line})";
        #endif
            throw new System.NotImplementedException("bulk build: __repr__");
        }
    }

    public class _Cmt
    {
        public List<dynamic> __slots__ = default;  // original initializer: ("text", "style", "placement", "line")
        public string text;
        public string style;
        public string placement;
        public int line;

        public _Cmt(string text, string style, string placement, int line)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            this.text = text;
            this.style = style;
            this.placement = placement;
            this.line = line;
        #endif
            throw new System.NotImplementedException("bulk build: __init__");
        }
    }

    public static partial class Program
    {
        // original module constant _PUNCT = new List<string> { ">>>=", "===", "!==", ">>>", "**=", "&&=", "||=", "??=", "...", "=>", "==", "!=", "<=", ">=", "&&", "||", "??", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<", ">>", "?.", "**" }
        public static readonly dynamic _PUNCT = null;
        // original module constant _MODIFIERS = new HashSet<string> { "public", "private", "protected", "static", "readonly", "abstract", "override", "declare" }
        public static readonly dynamic _MODIFIERS = null;

        public static string _clean_block(string raw)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<string> lines = new List<string>();
            foreach (var line in raw.Split("\n"))
            {
                var piece = line.Trim();
                if (piece.StartsWith("*"))
                {
                    piece = piece[/* 1: */ null].Trim();
                }
                lines.Add(piece);
            }
            return string.Join("\n", lines).Trim();
        #endif
            throw new System.NotImplementedException("bulk build: _clean_block");
        }

        public static string _unescape(string text)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var repl = new Dictionary<string, string> { {"\\n", "\n"}, {"\\r", "\r"}, {"\\t", "\t"}, {"\\0", "\0"}, {"\\b", "\u0008"}, {"\\f", "\u000c"}, {"\\v", "\u000b"}, {"\\\"", "\""}, {"\\'", "'"}, {"\\\\", "\\"} };
            List<string> @out = new List<string>();
            var i = 0;
            while (i < text.Length)
            {
                if ((text[i] == "\\") && ((i + 1) < text.Length))
                {
                    var pair = text[/* i:i + 2 */ null];
                    if (repl.ContainsKey(pair))
                    {
                        @out.Add(repl[pair]);
                        i = (i + 2);
                        continue;
                    }
                    var uni = re.match("\\\\u([0-9a-fA-F]{4})", text[/* i: */ null]);
                    if (uni)
                    {
                        try
                        {
                            @out.Add(chr(Convert.ToInt32(uni.group(1))));
                            i = (i + 6);
                            continue;
                        }
                        catch (Exception e) when (e is ValueError)
                        {
                            {
                            }
                        }
                    }
                }
                @out.Add(text[i]);
                i = (i + 1);
            }
            return string.Join("", @out);
        #endif
            throw new System.NotImplementedException("bulk build: _unescape");
        }

        public static ValueTuple<List<_Tok>, List<_Cmt>> _tokenize(string source)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            List<_Tok> tokens = new List<_Tok>();
            List<_Cmt> comments = new List<_Cmt>();
            var n = source.Length;
            var i = 0;
            var line = 1;
            var line_start = 0;
            // def advance(text: str) -> None:
            //     nonlocal i, line, line_start
            //     for offset, ch in enumerate(text):
            //         if ch == '\n':
            //             line += 1
            //             line_start = i + offset + 1
            //     i += len(text)
            while (i < n)
            {
                var ch = source[i];
                if (ch == "\n")
                {
                    advance("\n");
                    continue;
                }
                if (" \t\r\u000c\u000b".Contains(ch))
                {
                    advance(ch);
                    continue;
                }
                var col = (i - line_start);
                if (source.StartsWith("//", i))
                {
                    var end = source.IndexOf("\n", i);
                    if (end < 0)
                    {
                        end = n;
                    }
                    var text = source[/* i + 2:end */ null].Trim();
                    var placement = (source[/* line_start:i */ null].Trim()) ? ("inline") : ("before");
                    comments.Add(new _Cmt(text, "line", placement, line));
                    advance(source[/* i:end */ null]);
                    continue;
                }
                if (source.StartsWith("/*", i))
                {
                    var close = source.IndexOf("*/", (i + 2));
                    end = ((close < 0)) ? (n) : ((close + 2));
                    var raw = source[/* i:end */ null];
                    var style = (raw.StartsWith("/**")) ? ("doc") : ("block");
                    var inner = (raw.EndsWith("*/")) ? (raw[/* 2: */ null]) : (raw[/* 2: */ null]);
                    if (inner.EndsWith("*/"))
                    {
                        inner = inner[/* :-2 */ null];
                    }
                    placement = (source[/* line_start:i */ null].Trim()) ? ("inline") : ("before");
                    comments.Add(new _Cmt(_clean_block(inner), style, placement, line));
                    advance(raw);
                    continue;
                }
                if ("\"'`".Contains(ch))
                {
                    var quote = ch;
                    var j = (i + 1);
                    while (j < n)
                    {
                        if (source[j] == "\\")
                        {
                            j = (j + 2);
                            continue;
                        }
                        if (source[j] == quote)
                        {
                            j = (j + 1);
                            break;
                        }
                        if ((source[j] == "\n") && (quote != "`"))
                        {
                            break;
                        }
                        j = (j + 1);
                    }
                    raw = source[/* i:j */ null];
                    tokens.Add(new _Tok("string", raw, line, col));
                    advance(raw);
                    continue;
                }
                if (ch.isdigit() || (((ch == ".") && ((i + 1) < n)) && source[(i + 1)].isdigit()))
                {
                    j = (i + 1);
                    while ((j < n) && (source[j].isalnum() || ("._".Contains(source[j]))))
                    {
                        j = (j + 1);
                    }
                    raw = source[/* i:j */ null];
                    tokens.Add(new _Tok("number", raw, line, col));
                    advance(raw);
                    continue;
                }
                if (ch.isalpha() || ("_$".Contains(ch)))
                {
                    j = (i + 1);
                    while ((j < n) && (source[j].isalnum() || ("_$".Contains(source[j]))))
                    {
                        j = (j + 1);
                    }
                    raw = source[/* i:j */ null];
                    tokens.Add(new _Tok("ident", raw, line, col));
                    advance(raw);
                    continue;
                }
                var matched = null;
                foreach (var punct in Program._PUNCT)
                {
                    if (source.StartsWith(punct, i))
                    {
                        matched = punct;
                        break;
                    }
                }
                if (matched == null)
                {
                    matched = ch;
                }
                tokens.Add(new _Tok("punct", matched, line, col));
                advance(matched);
            }
            tokens.Add(new _Tok("eof", "", line, (i - line_start)));
            return (tokens, comments);
        #endif
            throw new System.NotImplementedException("bulk build: _tokenize");
        }

        public static void main()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            Program._PUNCT.Sort(/* key */ len, /* reverse */ true);
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }
    }
}

