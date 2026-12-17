# -*- coding: utf-8 -*-
"""Summary content for Chapter 2 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as ch1_content.py: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 2, &ldquo;Working with Strings and String Views&rdquo;</strong>
(pages 139&ndash;170). Every program uses strings: C&rsquo;s null-terminated character arrays are error-prone
(buffer overflows, no bounds checking), while C++ makes strings a first-class data type. The chapter
covers <code>std::string</code> and <code>std::string_view</code> in depth, numeric conversions, and the
C++20/23 formatting library (<code>std::format</code>, <code>std::print</code>/<code>println</code>) including
range formatting and custom types.</p>
<ul class="chapter-bullets">
<li>The differences between C-style strings and C++ strings</li>
<li>Details of the C++ <code>std::string</code> class</li>
<li>Why you should use <code>std::string_view</code></li>
<li>What raw string literals are</li>
<li>How to produce formatted text</li>
<li>How to format entire ranges of elements to a string</li>
</ul>
"""

SECTIONS = [
    (3, "Dynamic Strings", """
<p>First-class string types can grow arbitrarily, extract and replace substrings, and manage their own
memory&mdash;things C&rsquo;s primitive byte arrays never could. The chapter starts with a look back at
C-style strings (still needed for C APIs and OS interfaces) before introducing what C++ offers.</p>""", []),

    (4, "C-Style Strings", """
<p>C strings are character arrays terminated by a <code>\\0</code> (NUL&mdash;one L, not the NULL pointer).
The classic bug: forgetting the extra byte for the terminator&mdash;<code>"hello"</code> needs
<strong>six</strong> bytes (see Figure 2.1). The <code>&lt;cstring&gt;</code> functions
(<code>strcpy()</code>, <code>strcat()</code>, <code>strlen()</code>&hellip;) never manage memory for you:
a naive <code>copyString()</code> that allocates <code>strlen(str)</code> is off by one&mdash;correct is
<code>strlen(str) + 1</code>. Never use <code>sizeof()</code> for string length: on a
<code>char[]</code> it includes the NUL; on a <code>char*</code> it returns the size of a
<em>pointer</em>.</p>""",
     [("WARNING", "Visual Studio warns/errors on the C string functions (deprecation/security). The secure "
                  "variants (<code>strcpy_s()</code>, <code>strcat_s()</code>) help, but the real fix is "
                  "<code>std::string</code>.")]),

    (4, "String Literals", """
<p>String literals live in <em>read-only</em> memory and may be pooled (500 uses of
<code>"hello"</code> can share one copy). They are really &ldquo;arrays of n <code>const char</code>&rdquo;;
assigning one to a <code>char*</code> and modifying it is <strong>undefined behavior</strong>. Use
<code>const char*</code> to let the compiler catch writes, or copy into a <code>char[]</code> when you
need a mutable buffer.</p>""", []),

    (5, "Raw String Literals", """
<p>Raw literals <code>R"( ... )"</code> span multiple lines, need no escaping of embedded quotes, and
treat <code>\\t</code>/<code>\\n</code> as plain text&mdash;perfect for regexes, SQL, and Windows paths.
If the text itself contains <code>)"</code>, add a delimiter: <code>R"-(...)-"</code>. Great for database
queries, regular expressions, and file paths.</p>""", []),

    (4, "The C++ std::string Class", """
<p><code>std::string</code> (an instantiation of <code>std::basic_string</code>, from
<code>&lt;string&gt;</code>) is a real first-class type: it manages memory, overloads operators, and
kills the buffer-overrun class of bugs. Treat it like a built-in type&mdash;the more you do, the better.</p>""",
     [("NOTE", "C strings are simple and lightweight&mdash;but unforgiving, memory-bug-prone, and not "
               "object-oriented. C++ strings solve all of that; pick <code>std::string</code> for new code.")]),

    (5, "What Is Wrong with C-Style Strings?", """
<p>The book&rsquo;s pro/con list: C strings are simple, lightweight, and low-level&mdash;but simulating a
first-class string with them takes incredible effort, invites hard-to-find memory bugs, ignores C++&rsquo;s
OO nature, and forces every programmer to know the underlying representation. The disadvantages win.</p>""", []),

    (5, "Using the std::string Class", """
<p>Operator overloading makes strings behave naturally: <code>+</code>/<code>+=</code> concatenate,
<code>== != &lt; &gt;</code> compare <em>contents</em> (C&rsquo;s <code>==</code> compares pointers and
<code>strcmp()</code> is clumsy&mdash;and <code>if (a.compare(b))</code> is a trap, since 0 means
<em>equal</em>). C++20&rsquo;s <code>&lt;=&gt;</code> works too. Memory is automatic: no leaks, resizing
handled, destructors clean up; <code>[]</code> accesses characters, <code>=</code> copies.
<code>c_str()</code> yields a C-compatible <code>const char*</code> (invalidated by reallocation&mdash;never
return it from a function); since C++17 <code>data()</code> gives a mutable <code>char*</code> on
non-const strings. Handy operations: <code>substr()</code>, <code>find()</code>,
<code>replace()</code>, <code>starts_with()</code>/<code>ends_with()</code>, <code>contains()</code>
(C++23). Since C++23, constructing a string from <code>nullptr</code> is a compile error.</p>""", []),

    (5, "std::string Literals", """
<p>The <code>s</code> suffix turns a literal into an <code>std::string</code>:
<code>auto s { "Hello World"s }</code> (without it, <code>auto</code> deduces <code>const char*</code>!).
The suffix lives in <code>std::literals::string_literals</code>&mdash;inline namespaces, so
<code>using namespace std::literals;</code> (or <code>std::string_literals</code>, or even just
<code>std</code>) makes it available.</p>""", []),

    (5, "CTAD with std::vector and Strings", """
<p>A famous pitfall: <code>vector names { "John", "Sam", "Joe" }</code> deduces
<code>vector&lt;const char*&gt;</code>, <strong>not</strong> <code>vector&lt;string&gt;</code>&mdash;possible
weird behavior or crashes later. Write <code>vector names { "John"s, "Sam"s, "Joe"s }</code> to get
strings.</p>""", []),

    (4, "Numeric Conversions", """
<p>Two layers of number&nbsp;&harr;&nbsp;string conversion in the Standard Library: convenient
high-level helpers and ultra-fast low-level primitives.</p>""", []),

    (5, "High-Level Numeric Conversions", """
<p><code>to_string()</code> converts any numeric type to a string. The reverse&mdash;<code>stoi()</code>,
<code>stol()</code>, <code>stoul()</code>, <code>stoll()</code>, <code>stoull()</code>,
<code>stof()</code>/<code>stod()</code>/<code>stold()</code>&mdash;accepts an optional
<code>pos</code> (first unconverted character) and <code>base</code> (with base 0: auto-detect
<code>0x</code>&rarr;hex, leading <code>0</code>&rarr;octal). They skip leading whitespace and throw
<code>invalid_argument</code> / <code>out_of_range</code> on bad input.</p>""", []),

    (5, "Low-Level Numeric Conversions", """
<p><code>&lt;charconv&gt;</code> provides <code>to_chars()</code>/<code>from_chars()</code> over raw
buffers: zero allocations, locale-independent, and tuned for speed&mdash;orders of magnitude faster than
the high-level functions, with <strong>perfect round-tripping</strong> (serialize then deserialize
reproduces the exact value). Ideal for JSON/XML serialization. Results come as
<code>to_chars_result</code>/<code>from_chars_result</code> (<code>ptr</code> + <code>errc</code>), often
unpacked with structured bindings. Floating-point overloads support
<code>chars_format</code> (scientific / fixed / hex / general). Note:
<code>from_chars()</code> does <em>not</em> skip whitespace. (C++23 makes the integer overloads
<code>constexpr</code>.)</p>""", []),

    (4, "The std::string_view Class", """
<p>Before C++17, a read-only string parameter meant <code>const char*</code> (losing the string API),
<code>const string&amp;</code> (always a real string&mdash;temporaries from literals!), or ugly overloads.
<code>std::string_view</code> (<code>&lt;string_view&gt;</code>) is the drop-in replacement: a read-only
view (pointer + length) that <strong>never copies</strong>, with a <code>string</code>-like interface
plus <code>remove_prefix()</code>/<code>remove_suffix()</code>. Pass views <em>by value</em>&mdash;they are
tiny. Construct from literals, strings, raw buffers + length, or ranges. Converting a view
<em>to</em> a string requires an explicit constructor (to prevent accidental copies), and
<code>string + string_view</code> does not compile&mdash;wrap in <code>string{...}</code> or use
<code>append()</code>.</p>""",
     [("NOTE", "Prefer <code>std::string_view</code> over <code>const string&amp;</code> or "
               "<code>const char*</code> for read-only string parameters."),
      ("WARNING", "Return <code>string</code> (or <code>const string&amp;</code>), never "
                  "<code>string_view</code>&mdash;the viewed string could reallocate and dangle. Same for "
                  "storing a view as a data member: prefer <code>std::string</code>.")]),

    (5, "std::string_view and Temporary Strings", """
<p><code>string_view sv { s + " World!" };</code> is undefined behavior: the temporary string dies at the
end of the statement, leaving a dangling view. Never store a view of a temporary.</p>""",
     [("WARNING", "Never use <code>std::string_view</code> to store a view of temporary strings.")]),

    (5, "std::string_view Literals", """
<p>The <code>sv</code> suffix makes a literal a <code>string_view</code>:
<code>auto sv { "My string_view"sv }</code>. It needs one of the
<code>std::literals::string_view_literals</code> / <code>std::string_view_literals</code> /
<code>std::literals</code> / <code>std</code> using directives.</p>""", []),

    (4, "Nonstandard Strings", """
<p>Frameworks bring their own strings (MFC&rsquo;s <code>CString</code>, Qt, &hellip;) and
<code>std::string</code> is encoding-agnostic (see Chapter 21). Whatever you choose as a team: never
pick C-style strings; if you use <code>std::string</code>, pass read-only strings as
<code>std::string_view</code>.</p>""", []),

    (3, "Formatting and Printing Strings", """
<p>The evolution: <code>printf()</code> (readable format strings but not type-safe, not extensible) vs.
I/O streams (type-safe and extensible but hard to read/translate). C++20&rsquo;s
<code>std::format()</code> (<code>&lt;format&gt;</code>) combines both worlds&mdash;type-safe,
extensible, translator-friendly&mdash;and C++23&rsquo;s <code>std::print()</code>/<code>println()</code>
add direct output with better Unicode support (e.g. <code>println("こんにちは世界")</code> and emojis
print correctly). They are also <em>faster</em> than raw streams. The book uses
<code>println()</code> in all examples from here on.</p>""", []),

    (4, "Format Strings", """
<p>A format string pairs <code>{}</code> replacement fields with the following arguments; literal
braces escape as <code>{{</code>/<code>}}</code>. Inside a field:
<code>[index][:specifier]</code>&mdash;an optional argument index and an optional format specifier.
The format string is mandatory: <code>println(x)</code> won&rsquo;t compile; write
<code>println("{}", x)</code> (and <code>println("{}")</code> for a lone newline&mdash;bare
<code>println()</code> prints nothing).</p>""", []),

    (4, "Argument Indices", """
<p>Either omit all indices (arguments fill fields in order) or number every field with its zero-based
argument index&mdash;mixing the two styles is invalid. Indices may repeat, and they decouple output
order from argument order: invaluable for translation (e.g. Chinese
<code>"从{1}中读取{0}个字节。"</code> keeps the same argument list).</p>""", []),

    (4, "Printing to Different Destinations", """
<p>The same format strings print anywhere: <code>print()</code>/<code>println()</code> default to
<code>std::cout</code>; pass <code>std::cerr</code> as the first argument for the error console.</p>""", []),

    (4, "Compile-Time Verification of Format Strings", """
<p>C++23 requires the format string of <code>format()</code>/<code>print()</code>/<code>println()</code>
to be a compile-time constant&mdash;syntax errors in format strings are caught at compile time (though
the diagnostics can be cryptic). <code>constexpr</code> format strings are fine.</p>""", []),

    (5, "Non-Compile-Time Constant Format Strings", """
<p>For localized/translated format strings (runtime strings), use
<code>std::vprint_unicode()</code> / <code>std::vprint_nonunicode()</code> with
<code>std::make_format_args()</code>&mdash;a bit harder to use, but they accept non-constant format
strings.</p>""", []),

    (5, "Handling Errors in Non-Compile-Time Constant Format Strings", """
<p>Runtime-verified format strings throw <code>std::format_error</code> on mistakes (e.g. referencing
argument <code>{5}</code> when only one argument exists &rarr; &ldquo;Argument not found.&rdquo;).
<code>std::format()</code>/<code>print()</code>/<code>println()</code> never throw it&mdash;they check at
compile time. <code>std::vformat()</code> and <code>vprint_unicode()</code> can.</p>""", []),

    (4, "Format Specifiers", """
<p>After the colon comes the specifier that shapes the output:
<strong><code>[[fill]align][sign][#][0][width][.precision][L][type]</code></strong>&mdash;every part
optional and covered in the subsections below.</p>""", []),

    (5, "width", """
<p>Minimum field width&mdash;a literal number or a <em>dynamic</em> <code>{}</code> taken from an
argument (<code>{:{}}</code> = next argument, <code>{1:{0}}</code> = explicit index).</p>""", []),

    (5, "[fill]align", """
<p>Fill character + alignment: <code>&lt;</code> left (default for non-numeric),
<code>&gt;</code> right (default for numbers), <code>^</code> center (odd fills go right).
Needs a width to have an effect. Trick: <code>{:=&gt;16}</code> prints a character N times (a
16-character separator line).</p>""", []),

    (5, "sign", """
<p><code>-</code> signs only negatives (default), <code>+</code> signs everything,
<code> </code> (space) uses a blank for positives.</p>""", []),

    (5, "#", """
<p>Alternate form: adds <code>0x</code>/<code>0X</code>/<code>0b</code>/<code>0B</code>/<code>0</code>
prefixes to binary/octal/hex integers, and always keeps the decimal separator for floats. The
following two subsections show it in action.</p>""", []),

    (5, "type", """
<p>Output type: integers <code>b B d o x X</code> (default <code>d</code>); floats
<code>e E f F g G a A</code> (default <code>g</code>); Booleans <code>s</code> (true/false) or integer
forms (default <code>s</code>); characters <code>c</code> or <code>?</code> (escaped) or integer forms
(default <code>c</code>); strings <code>s</code> or <code>?</code> (escaped); pointers <code>p</code>
&mdash; only <code>void*</code> can be formatted (use <code>static_cast&lt;void*&gt;</code>).</p>""", []),

    (5, "precision", """
<p><code>.N</code> for floats (total digits, or digits after the point with <code>f</code>/<code>F</code>)
and strings (character count). Dynamic via <code>{:.{}}</code> / index, just like width.</p>""", []),

    (5, "0", """
<p>Zero-pad numbers to the width&mdash;after any sign and after <code>0x</code>/<code>0b</code>
prefixes. Ignored when an explicit alignment is given. E.g. <code>{:#06X}</code> &rarr;
<code>0X002A</code>.</p>""", []),

    (5, "L", """
<p>Locale-aware separators (thousands, decimal) for arithmetic types&mdash;pass an
<code>std::locale</code> as the first parameter of <code>std::format()</code> (not
<code>print()</code>/<code>println()</code>). E.g. the Dutch locale formats 1.2 as
<code>1,2</code>. (Locales in Chapter 21.)</p>""", []),

    (4, "Formatting Escaped Characters and Strings", """
<p>C++23&rsquo;s <code>?</code> type prints strings/characters like source literals&mdash;quoted and
escaped (<code>\\t</code>, <code>\\n</code>, <code>\\\\</code>, <code>\\"</code>, <code>\\'</code>;
unprintables as <code>\\u{hex}</code>)&mdash;handy for logging and debugging. Quote escaping matches the
output kind: double quotes in strings, single quotes in characters.</p>""", []),

    (4, "Formatting Ranges", """
<p>C++23 formats whole ranges directly: <code>println("{}", values)</code> prints
<code>[11, 22, 33]</code>&mdash;comma-separated, bracketed, strings escaped. Nested specifiers
<code>[[fill]align][width][n][range-type][:range-underlying-spec]</code> control everything:
<code>n</code> drops the brackets, per-element specs format items (<code>{::*^6}</code>), pairs/tuples
use <code>(a, b)</code> with <code>m</code> for <code>a: b</code>, <code>s</code>/<code>?s</code>
format a char range as a (escaped) string, and ranges of ranges nest arbitrarily deep
(<code>{:n:n}</code>).</p>""", []),

    (4, "Support for Custom Types", """
<p>The formatting library extends to user types via a specialization of
<code>std::formatter&lt;T&gt;</code> with two member function templates: <code>parse()</code> (walks the
specifier range <code>[begin(context), end(context))</code>, stores options, returns an iterator past
the spec) and <code>format()</code> (writes to <code>ctx.out()</code>, typically via
<code>std::format_to()</code>). The chapter&rsquo;s <code>KeyValue</code> example supports custom
specifiers (<code>{:k}</code>, <code>{:v}</code>, <code>{:b}</code>) and nested key/value formats
(<code>{:b:KeyFormat:ValueFormat}</code>)&mdash;using techniques from Chapters 9, 12, 14 and 17 that you
can return to later in the book.</p>""", []),

    (3, "Summary", """
<p>Strings are everywhere, so get them right: avoid C-style strings in new code; use
<code>std::string</code> as a first-class type; pass read-only strings as
<code>std::string_view</code> (but never of temporaries); reach for the high- or low-level numeric
converters as your performance needs dictate; and format output with the type-safe, extensible
formatting library&mdash;including whole ranges and your own types. Next, Chapter 3 turns to coding
style: documentation, decomposition, naming, and formatting.</p>""", []),

    (3, "Exercises", """
<p>Five exercises (solutions in the code download at <code>wiley.com/go/proc++6e</code>&mdash;try them
yourself first):</p>
<ol class="exercises">
<li>Read two strings and print them in alphabetical order using the <strong>three-way comparison
operator</strong> (read with <code>cin &gt;&gt;</code> or <code>getline</code>).</li>
<li>Replace-all function: given haystack, needle, and replacement, return a copy with every needle
replaced&mdash;using only <code>std::string</code>. Which parameter types and why?</li>
<li>Redo Exercise 2-2 with <code>std::string_view</code> wherever reasonable.</li>
<li>Read numbers until <code>0</code> into a vector, then print a table where each column formats the
number differently.</li>
<li>Read words until <code>*</code> into a vector; find the longest word, then print all words in
five columns per row, each column as wide as the longest word, centered, separated by <code>|</code>.</li>
</ol>""", []),
]

FIGURES = {
    "C-Style Strings": [("work/ch2/images/figure_2_1.png",
        "Figure 2.1: The C-style string myString needs six bytes of memory: five characters plus the trailing NUL (\\0) terminator.")],
}
