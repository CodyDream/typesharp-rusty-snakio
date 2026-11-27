/// Command line interface and public transpile() helper for VibeIR.
/// 
/// Usage:
/// python cli.py --from python --to rust input_file
/// python cli.py --from python --to rust --dump-ir input_file
/// echo 'print("Hello")' | python cli.py --from python --to rust -
/// python cli.py --from python --to rust --input-dir src --output-dir out
/// 
/// Frontends and backends are imported lazily so that this module can be imported
/// before all of the language modules have been written.
using System;
using System.Linq;
using System.Collections.Generic;
// using vibeir;  // Python import, not a C# namespace
// using diagnostics.format_exception;  // Python import, not a C# namespace
namespace cli_34a7b2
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


    public static partial class Program
    {
        // original module constant SOURCE_SUFFIXES = new Dictionary<string, ValueTuple<string>> { {"python", (".py")}, {"rust", (".rs")}, {"csharp", (".cs")}, {"cpp", (".cpp", ".cc", ".cxx")}, {"typescript", (".ts")} }
        public static readonly dynamic SOURCE_SUFFIXES = null;
        // original module constant _FORMAT_TIMEOUT = 20
        public static readonly dynamic _FORMAT_TIMEOUT = null;

        /// Validate a language code against vibeir.LANGUAGES.
        public static string _check_language(string lang, string role)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (!(/* membership helper: vibeir.LANGUAGES */ false))
            {
                throw new Exception(ValueError(string.Format("unknown {} language {!r}; expected one of: {}", role, lang, string.Join(", ", vibeir.LANGUAGES))));
            }
            return lang;
        #endif
            throw new System.NotImplementedException("bulk build: _check_language");
        }

        /// Import and return the frontend module for ``lang`` (lazily).
        public static dynamic _frontend(string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            _check_language(lang, "source");
            return importlib.import_module(string.Format("frontends.{}_frontend", lang));
        #endif
            throw new System.NotImplementedException("bulk build: _frontend");
        }

        /// Import and return the backend module for ``lang`` (lazily).
        public static dynamic _backend(string lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            _check_language(lang, "target");
            return importlib.import_module(string.Format("backends.{}_backend", lang));
        #endif
            throw new System.NotImplementedException("bulk build: _backend");
        }

        /// Translate ``source`` and return both the emitted code and its VibeIR.
        /// 
        /// Kept as a separate helper so the CLI can dump the IR with ``vibeir.dump``.
        public static ValueTuple<string, dynamic> transpile_with_module(string source, string from_lang, string to_lang)  // cross-module type(s): Module
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // Validate both codes before importing anything, so a bad target code is
            // reported even when no frontend/backend modules are available yet.
            _check_language(from_lang, "source");
            _check_language(to_lang, "target");
            var frontend = _frontend(from_lang);
            var backend = _backend(to_lang);
            var parse = getattr(frontend, "parse", null);
            var emit = getattr(backend, "emit", null);
            if (!callable(parse))
            {
                throw new Exception(RuntimeError(string.Format("frontends.{}_frontend does not expose a callable parse()", from_lang)));
            }
            if (!callable(emit))
            {
                throw new Exception(RuntimeError(string.Format("backends.{}_backend does not expose a callable emit()", to_lang)));
            }
            var module = parse(source);
            if (!isinstance(module, vibeir.dynamic))  // cross-module type(s): Module
            {
                throw new Exception(TypeError(string.Format("frontends.{}_frontend.parse() returned {}, expected vibeir.Module", from_lang, type(module).__name__)));
            }
            return (emit(module), module);
        #endif
            throw new System.NotImplementedException("bulk build: transpile_with_module");
        }

        /// Translate source code from one language to another via VibeIR.
        public static string transpile(string source, string from_lang, string to_lang)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            return transpile_with_module(source, from_lang, to_lang)[0];
        #endif
            throw new System.NotImplementedException("bulk build: transpile");
        }

        // ---------------------------------------------------------------------------
        // Diagnostics
        // ---------------------------------------------------------------------------
        /// Render an exception for the CLI, using diagnostics.py when available.
        /// 
        /// The diagnostics helper is imported lazily: it is owned by another module
        /// and may not exist yet.  Callers accept both ``format_exception(exc)`` and
        /// variants that take a path, so a missing helper only degrades the message,
        /// never the exit status.
        public static string _format_exception(Exception exc, string path = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var formatter = null;
            try
            {
                // type: ignore
            }
            catch (Exception e) when (e is ImportError)
            {
                formatter = null;
            }
            if ((formatter != null) && callable(formatter))
            {
                // Prefer the location-aware form (``path`` is keyword-only in the
                // current helper), then fall back to the simplest possible signature.
                var attempts = new List<dynamic>();
                if (path != null)
                {
                    attempts.Add(() => formatter(exc, /* path */ path));  // type: ignore[operator]
                    attempts.Add(() => formatter(exc, path));  // type: ignore[operator]
                }
                attempts.Add(() => formatter(exc));  // type: ignore[operator]
                foreach (var attempt in attempts)
                {
                    try
                    {
                        var text = attempt();
                    }
                    catch (Exception e) when (e is TypeError)
                    {
                        continue;  // incompatible signature, try the next one
                    }
                    catch (Exception e) when (e is Exception)
                    {
                        break;  // formatter itself is broken; fall back
                    }
                    if (isinstance(text, str) && text.Trim())
                    {
                        return text.TrimEnd();
                    }
                }
            }
            return ((exc).ToString() || type(exc).__name__);
        #endif
            throw new System.NotImplementedException("bulk build: _format_exception");
        }

        // ---------------------------------------------------------------------------
        // Optional external formatters (best effort only)
        // ---------------------------------------------------------------------------
        /// Print a single-line warning; optionally de-duplicate repeated ones.
        public static void _warn(string message, HashSet<string> warned = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var line = ("warning: " + string.Join(" ", (message).ToString().Split()));
            if (warned != null)
            {
                if (/* membership helper: warned */ false)
                {
                    return;
                }
                warned.Add(line);
            }
            Console.WriteLine(line);
        #endif
            throw new System.NotImplementedException("bulk build: _warn");
        }

        /// Run ``cmd`` and return its stdout, or None if it is unavailable/fails.
        /// 
        /// With ``temp_suffix`` the code is written to a temporary file whose path is
        /// appended to ``cmd`` (clang-format); otherwise the code is piped to the
        /// formatter's stdin (rustfmt / deno fmt / prettier).
        public static string _run_formatter(dynamic cmd, string code, string temp_suffix = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            try
            {
                if (temp_suffix)
                {
                    // with tempfile.TemporaryDirectory() as tmpdir:
                    //     src = os.path.join(tmpdir, 'input' + temp_suffix)
                    //     with open(src, 'w', encoding='utf-8') as handle:
                    //         handle.write(code)
                    //     proc = subprocess.run(cmd + [src], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=_FORMAT_TIMEOUT)
                } else {
                    var proc = subprocess.run(cmd, /* input */ code, /* stdout */ subprocess.PIPE, /* stderr */ subprocess.PIPE, /* text */ true, /* timeout */ Program._FORMAT_TIMEOUT);
                }
            }
            catch (Exception e) when (e is (OSError, subprocess.SubprocessError))
            {
                return null;
            }
            if (proc.returncode != 0)
            {
                return null;
            }
            var @out = (proc.stdout || "");
            return (@out.Trim()) ? (@out) : (null);
        #endif
            throw new System.NotImplementedException("bulk build: _run_formatter");
        }

        /// Try to format emitted code; always return usable (possibly raw) code.
        public static string _format_code(string code, string lang, HashSet<string> warned = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            if (lang == "rust")
            {
                if (shutil.which("rustfmt") == null)
                {
                    _warn("rustfmt not found; leaving Rust output unformatted", warned);
                    return code;
                }
                // rustfmt reads stdin when given no files; this avoids the filename
                // header that "--emit stdout <file>" prepends to its output.
                var formatted = _run_formatter(new List<string> { "rustfmt" }, code);
                if (formatted == null)
                {
                    _warn("rustfmt failed; leaving Rust output unformatted", warned);
                    return code;
                }
                return formatted;
            }
            if (lang == "typescript")
            {
                if (shutil.which("deno"))
                {
                    formatted = _run_formatter(new List<string> { "deno", "fmt", "--ext", "ts", "-" }, code);
                    if (formatted != null)
                    {
                        return formatted;
                    }
                }
                if (shutil.which("npx"))
                {
                    // --no-install guarantees we never download prettier.
                    formatted = _run_formatter(new List<string> { "npx", "--no-install", "prettier", "--stdin-filepath", "input.ts" }, code);
                    if (formatted != null)
                    {
                        return formatted;
                    }
                }
                _warn("no usable TypeScript formatter (deno fmt / npx prettier); leaving output unformatted", warned);
                return code;
            }
            if (lang == "cpp")
            {
                if (shutil.which("clang-format") == null)
                {
                    _warn("clang-format not found; leaving C++ output unformatted", warned);
                    return code;
                }
                formatted = _run_formatter(new List<string> { "clang-format" }, code, ".cpp");
                if (formatted == null)
                {
                    _warn("clang-format failed; leaving C++ output unformatted", warned);
                    return code;
                }
                return formatted;
            }
            _warn(string.Format("no formatter configured for {}; leaving output unformatted", lang), warned);
            return code;
        #endif
            throw new System.NotImplementedException("bulk build: _format_code");
        }

        // ---------------------------------------------------------------------------
        // Argument parsing and CLI flows
        // ---------------------------------------------------------------------------
        public static dynamic build_parser()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parser = argparse.ArgumentParser(/* prog */ "cli.py", /* description */ "Translate source code between languages using VibeIR.");
            parser.add_argument("--from", /* dest */ "from_lang", /* required */ true, /* choices */ vibeir.LANGUAGES, /* metavar */ "LANG", /* help */ string.Format("source language: {}", string.Join(", ", vibeir.LANGUAGES)));
            parser.add_argument("--to", /* dest */ "to_lang", /* required */ true, /* choices */ vibeir.LANGUAGES, /* metavar */ "LANG", /* help */ string.Format("target language: {}", string.Join(", ", vibeir.LANGUAGES)));
            parser.add_argument("--dump-ir", /* dest */ "dump_ir", /* action */ "store_true", /* help */ "print the VibeIR JSON dump to stderr");
            parser.add_argument("--input-dir", /* help */ "translate every matching source file in this directory");
            parser.add_argument("--output-dir", /* help */ "destination directory for batch mode (used with --input-dir)");
            parser.add_argument("--recursive", /* action */ "store_true", /* help */ "include subdirectories when scanning --input-dir");
            parser.add_argument("--format", /* dest */ "do_format", /* action */ "store_true", /* help */ "run an external formatter on generated code when one is available");
            parser.add_argument("input_file", /* nargs */ "?", /* help */ "path to the source file (omit or use '-' to read from stdin)");
            return parser;
        #endif
            throw new System.NotImplementedException("bulk build: build_parser");
        }

        /// Translate all matching files in --input-dir into --output-dir.
        public static int _run_batch(dynamic args, HashSet<string> warned)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var input_dir = Path(args.input_dir);
            var output_dir = Path(args.output_dir);
            if (!input_dir.is_dir())
            {
                Console.WriteLine(string.Format("input directory does not exist: {}", input_dir));
                return 1;
            }
            var suffixes = set(Program.SOURCE_SUFFIXES[args.from_lang]);
            var target_suffix = Program.SOURCE_SUFFIXES[args.to_lang][0];
            try
            {
                var candidates = (args.recursive) ? (input_dir.rglob("*")) : (input_dir.iterdir());
                var files = candidates.Where(p => p.is_file() && (suffixes.Contains(p.suffix.ToLower()))).Select(p => p).OrderBy(x => x).ToList();
            }
            catch (Exception exc) when (exc is OSError)
            {
                Console.WriteLine(_format_exception(exc, (input_dir).ToString()));
                return 1;
            }
            var translated = 0;
            var failed = 0;
            foreach (var path in files)
            {
                var rel = path.relative_to(input_dir);
                var out_path = (output_dir / rel.with_suffix(target_suffix));
                try
                {
                    var source = path.read_text(/* encoding */ "utf-8");
                    (code, module) = transpile_with_module(source, args.from_lang, args.to_lang);
                    if (args.dump_ir)
                    {
                        Console.WriteLine(vibeir.dump(module));
                    }
                    if (args.do_format)
                    {
                        var code = _format_code(code, args.to_lang, warned);
                    }
                    out_path.parent.mkdir(/* parents */ true, /* exist_ok */ true);
                    // with open(out_path, 'w', encoding='utf-8') as handle:
                    //     handle.write(code)
                    translated = (translated + 1);
                }
                catch (Exception exc) when (exc is Exception)
                {
                    failed = (failed + 1);  // one bad file must not stop the batch
                    Console.WriteLine(_format_exception(exc, (path).ToString()));
                }
            }
            Console.WriteLine(string.Format("{} translated, {} failed", translated, failed));
            return (failed) ? (1) : (0);
        #endif
            throw new System.NotImplementedException("bulk build: _run_batch");
        }

        public static int main(List<string> argv = null)
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            var parser = build_parser();
            var args = parser.parse_args(argv);
            if ((args.input_dir == null) != (args.output_dir == null))
            {
                parser.error("--input-dir and --output-dir must be given together");
            }
            HashSet<string> warned = set();
            if (args.input_dir != null)
            {
                return _run_batch(args, warned);
            }
            var use_stdin = ((args.input_file == null) || (args.input_file == "-"));
            var label = (use_stdin) ? ("<stdin>") : (args.input_file);
            if (use_stdin)
            {
                try
                {
                    var source = sys.stdin.ReadToEnd();
                }
                catch (Exception exc) when (exc is OSError)
                {
                    Console.WriteLine(_format_exception(exc, label));
                    return 1;
                }
            } else {
                try
                {
                    // with open(args.input_file, 'r', encoding='utf-8') as handle:
                    //     source = handle.read()
                }
                catch (Exception exc) when (exc is OSError)
                {
                    Console.WriteLine(_format_exception(exc, args.input_file));
                    return 1;
                }
            }
            try
            {
                (code, module) = transpile_with_module(source, args.from_lang, args.to_lang);
            }
            catch (Exception exc) when (exc is Exception)
            {
                Console.WriteLine(_format_exception(exc, label));  // keep CLI failures readable instead of a traceback
                return 1;
            }
            if (args.dump_ir)
            {
                Console.WriteLine(vibeir.dump(module));
            }
            if (args.do_format)
            {
                var code = _format_code(code, args.to_lang, warned);
            }
            Console.WriteLine(code);
            return 0;
        #endif
            throw new System.NotImplementedException("bulk build: main");
        }

        public static void __main__()
        {
            // Bulk build: original Python body kept for reference;
            // Python-only names and other namespaces are not bound here.
        #if false
            // Batch mode maps a language code to the source suffixes that belong to it.
            // The first suffix is also the target suffix used when writing generated files.
            sys.exit(main());
        #endif
            throw new System.NotImplementedException("bulk build: __main__");
        }

        public static void Main()
        {
            Console.WriteLine("VibeIR generated entry: cli");
            // Original Python entry: main (a __main__ guard or a real def main).
            // Python-only runtime modules have no C# equivalent; a failed
            // call is reported instead of terminating the process.
            try
            {
                main();
            }
            catch (Exception exc)
            {
                Console.WriteLine("Python runtime unavailable: " + exc.GetType().Name);
            }
        }
    }
}

