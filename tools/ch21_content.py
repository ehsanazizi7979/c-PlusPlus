"""Chapter 21: String Localization and Regular Expressions
Book pages 883-912 (book's printed 831-860). Source of truth: work/ch21/ (prose.txt, code_blocks.json).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
Tables: Unicode escapes, locale names, facets, codecvt classes, greedy quantifiers,
character classes, class escapes, regex_replace escapes/flags.
"""

INTRO = """
<p>This chapter starts with <em>localization</em>: writing software that can be localized to
different regions around the world, displaying numbers, dates, currencies, and so on in the
appropriate format for a specific country or region. The second part introduces the
<em>regular expressions</em> library, which makes it easy to perform pattern matching on
strings: search for substrings matching a pattern, validate, parse, and transform strings.
Regular expressions are powerful &mdash; use them instead of hand-written string processing
code, which is error-prone.</p>
<ul class="chapter-bullets">
  <li><strong>Localization</strong> &mdash; wide characters (<code>wchar_t</code>,
  <code>L"..."</code> literals, <code>wcout</code>/<code>format()</code>), non-Western character
  sets (UCS/Unicode code points, UTF-8/16/32 encodings, <code>char8_t</code>/<code>char16_t</code>/
  <code>char32_t</code>, string prefixes and Unicode escape sequences), and localizable string
  literals (never hard-code native-language sentences).</li>
  <li><strong>Locales and facets</strong> &mdash; <code>std::locale</code> objects and their
  cultural facets; global locale and <code>imbue()</code>; character classification and
  conversion; <code>use_facet()</code>; the deprecated <code>codecvt</code> conversions.</li>
  <li><strong>Regular expressions</strong> &mdash; the ECMAScript grammar (anchors, wildcard,
  alternation, capture groups, quantifiers, precedence, character sets/classes, word
  boundaries, back references, lookaheads), raw string literals, and the
  <code>&lt;regex&gt;</code> library: <code>regex_match()</code>,
  <code>regex_search()</code>, <code>regex_iterator</code>,
  <code>regex_token_iterator</code>, and <code>regex_replace()</code>.</li>
</ul>
"""

SECTIONS = [
    (3, "Localization", """
<p>When learning C or C++ it&rsquo;s useful to think of a character as equivalent to a byte,
treating all characters as members of the ASCII character set &mdash; a 7-bit set usually stored
in an 8-bit <code>char</code>. In reality, successful programs are used throughout the world:
even if you don&rsquo;t initially write your program with international audiences in mind, you
shouldn&rsquo;t prevent yourself from localizing &mdash; making the software locale-aware &mdash;
at a later date. This section is an introduction to localization, character encodings, and
string code portability; entire books are dedicated to these topics.</p>
""", []),

    (4, "Wide Characters", """
<p>Not all languages or character sets fit in 8 bits. C++ has a built-in
<code>wchar_t</code> type that holds a <em>wide character</em>; languages with non-ASCII
characters (Japanese, Arabic, &hellip;) can be represented with it. The standard does not define
its size &mdash; some compilers use 16 bits, others 32 &mdash; so cross-platform code must not
assume a particular size. If there is any chance your program is used in a non-Western character
set context (there is!), use wide characters from the beginning: literals are prefixed with
<code>L</code>, the wide string class is <code>wstring</code>, wide streams are
<code>wofstream</code>/<code>wifstream</code> (Chapter 13), and the wide versions of the
standard streams are <code>wcout</code>, <code>wcin</code>, <code>wcerr</code>, and
<code>wclog</code>. <code>print()</code>/<code>println()</code> don&rsquo;t support
<code>wchar_t</code> string literals (they do support UTF-8 literals), but
<code>format()</code> does support wide-character strings.</p>
""", []),

    (4, "Non-Western Character Sets", """
<p>In wide character sets, characters are represented by numbers called <em>code points</em>.
The Universal Character Set (ISO 10646) and Unicode are standardized sets identifying
characters by an unambiguous name and a code point &mdash; the same characters with the same
numbers exist in both (Unicode 15 defines 149,186 characters). A code point is just a number;
an <em>encoding</em> specifies how to represent it as bytes: UTF-8 encodes a Unicode character
as one to four 8-bit bytes, UTF-16 as one or two 16-bit values, UTF-32 as exactly 32 bits.</p>
<ul class="chapter-bullets">
  <li><strong>Character types.</strong> <code>char</code> stores 8 bits (ASCII, or a building
  block of UTF-8 where one character spans up to four <code>char</code>s);
  <code>char8_t</code>/<code>char16_t</code>/<code>char32_t</code> (the
  <code>charx_t</code> types) store at least x bits as building blocks for UTF-x; the standard
  guarantees their minimum sizes, unlike <code>wchar_t</code> (compiler-specific size and
  encoding).</li>
  <li><strong>String literal prefixes.</strong> <code>u8</code> (char8_t, UTF-8),
  <code>u</code> (char16_t, UTF-16), <code>U</code> (char32_t, UTF-32), and <code>L</code>
  (wchar_t, compiler-dependent); all combine with the raw literal prefix <code>R</code>, e.g.
  <code>u8R"(...)"</code>. Character literals accept <code>u8</code>, <code>u</code>,
  <code>U</code>, and <code>L</code> as well.</li>
  <li><strong>String classes.</strong> <code>basic_string&lt;charx_t&gt;</code> aliases
  <code>string</code>, <code>wstring</code>, <code>u8string</code>, <code>u16string</code>,
  <code>u32string</code>, plus the matching <code>string_view</code> flavors. Multibyte
  strings use locale-dependent encodings (Shift-JIS, EUC-JP, &hellip;);
  <code>mbrtoc8()</code>/<code>c8rtomb()</code> and friends convert between
  <code>charx_t</code> and multibyte strings.</li>
  <li><strong>Practical limits.</strong> Beyond these, support for the <code>charx_t</code>
  types is thin &mdash; there is no <code>cout</code>/<code>println()</code>/<code>format()</code>
  support for them, so serious Unicode work needs third-party libraries such as ICU
  (icu-project.org). Since C++23 a <code>u8</code> literal may initialize
  <code>const char[]</code> (printable via <code>println()</code>);
  <code>char8_t[]</code> instead is a compilation error.</li>
</ul>
<p>Unicode code points can be embedded in non-raw string literals with the escape sequences
below (the examples encode ², superscript two). The braced forms introduced with C++23 avoid
ambiguity when the next character is a valid octal/hex digit; for <code>\\N{name}</code> the
name must be the official Unicode name.</p>
<table class="booktable">
<tr><th>Escape sequence</th><th>Description</th><th>Example: &sup2;</th></tr>
<tr><td><code>\\nnn</code></td><td>1 to 3 octal digits</td><td><code>\\262</code></td></tr>
<tr><td><code>\\o{n...}</code> (C++23)</td><td>Arbitrary number of octal digits</td><td><code>\\o{262}</code></td></tr>
<tr><td><code>\\xn...</code></td><td>Arbitrary number of hexadecimal digits</td><td><code>\\xB2</code> or <code>\\x00B2</code></td></tr>
<tr><td><code>\\x{n...}</code> (C++23)</td><td>Arbitrary number of hexadecimal digits</td><td><code>\\x{B2}</code> or <code>\\x{00B2}</code></td></tr>
<tr><td><code>\\unnnn</code></td><td>4 hexadecimal digits</td><td><code>\\u00B2</code></td></tr>
<tr><td><code>\\u{n...}</code> (C++23)</td><td>Arbitrary number of hexadecimal digits</td><td><code>\\u{B2}</code> or <code>\\u{00B2}</code></td></tr>
<tr><td><code>\\Unnnnnnnn</code></td><td>8 hexadecimal digits</td><td><code>\\U000000B2</code></td></tr>
<tr><td><code>\\N{name}</code></td><td>Universal character name</td><td><code>\\N{SUPERSCRIPT TWO}</code></td></tr>
</table>
""", []),

    (4, "Localizing String Literals", """
<p>A critical aspect of localization: never put native-language string literals in your source
code (except debug strings). On Windows, all strings go into STRINGTABLE resources; other
platforms offer similar facilities, and translation tools exist. Translating those resources
should be all that a new language requires &mdash; no source changes. Also never
<em>compose</em> sentences from localizable literals: &ldquo;5 bytes read from file1.txt&rdquo;
built inline cannot be reordered for German (&ldquo;5 Bytes aus file1.txt gelezen&rdquo;).
Instead, put a format string in the resource (English <code>"{0} bytes read from
{1}"</code>, German <code>"{0} Bytes aus {1} gelezen"</code>) and substitute values with
<code>vprint_unicode()</code> (Chapter 2) at runtime.</p>
""", []),

    (3, "Locales and Facets", """
<p>Character sets are only one of the differences in data representation between countries;
even Britain and the US differ in dates and monetary values. The standard C++ mechanism that
groups cultural parameters is a <em>locale</em>; an individual component of a locale (date
format, number format, &hellip;) is a <em>facet</em>. C++ provides built-in facets common to
all locales, plus ways to customize and add facets. Third-party libraries such as
boost.locale (with ICU as backend) make working with locales easier.</p>
""", []),

    (4, "Locales", """
<p>Locales (defined in <code>&lt;locale&gt;</code>) are objects that can be attached to a
stream; data is formatted according to the attached locale. Locale names are implementation
specific: POSIX uses two-letter language/area sections with an optional encoding
(<code>en_US</code>, <code>en_GB</code>, <code>ja_JP.jis</code>); Windows prefers the same with
a dash (<code>en-US</code>) and has an old format
<code>lang[_country_region[.code_page]]</code>:</p>
<table class="booktable">
<tr><th>Language</th><th>POSIX</th><th>Windows</th><th>Windows old</th></tr>
<tr><td>US English</td><td><code>en_US</code></td><td><code>en-US</code></td><td><code>English_United States</code></td></tr>
<tr><td>Great Britain English</td><td><code>en_GB</code></td><td><code>en-GB</code></td><td><code>English_Great Britain</code></td></tr>
</table>
<p>Most operating systems can determine the user&rsquo;s locale; passing an empty string to the
<code>std::locale</code> constructor creates a locale from the user&rsquo;s environment, which
you can query to make programmatic decisions.</p>
""", []),

    (4, "Global Locale", """
<p><code>std::locale::global()</code> replaces the global C++ locale; the default
<code>std::locale</code> constructor returns a copy of it. Beware: objects that use locales
(like <code>cout</code>) store a copy of the global locale at construction time &mdash;
changing the global locale afterwards does not affect them; use <code>imbue()</code> to change
an existing stream&rsquo;s locale. The example prints a number with the default locale, sets the
global locale to US English, and prints again &mdash; 32767 becomes 32,767.</p>
""", []),

    (4, "Using Locales", """
<p><code>imbue()</code> attaches a locale to a stream: <code>cout.imbue(locale { "" })</code>
formats everything according to the user&rsquo;s environment (32767 shows as 32,767 in the US,
32.767 in Dutch Belgium). The default is the classic/neutral locale named &ldquo;C&rdquo;
(ANSI C conventions, numbers without punctuation) &mdash; the sample also shows explicit
<code>locale { "C" }</code> and <code>locale { "en-US" }</code> output.
<code>print()</code>/<code>println()</code> use the C locale by default; the <code>L</code>
format specifier switches them to the global locale, and <code>format()</code> additionally
accepts a locale as first argument. A locale object&rsquo;s <code>name()</code> member returns
a string describing it (the example checks it for US English and greets accordingly).</p>
""", [
    ('Note', """<p>When writing data to a file that will be read back by a program, use the
neutral &ldquo;C&rdquo; locale &mdash; otherwise parsing will be difficult. When displaying
data in a user interface, format it according to the user locale <code>""</code>.</p>"""),
]),

    (4, "Character Classification", """
<p><code>&lt;locale&gt;</code> provides character classification functions
(<code>std::isspace()</code>, <code>isblank()</code>, <code>isprint()</code>,
<code>isgraph()</code>, <code>iscntrl()</code>, <code>isupper()</code>, <code>islower()</code>,
<code>isalpha()</code>, <code>isdigit()</code>, <code>ispunct()</code>,
<code>isxdigit()</code>, <code>isalnum()</code>) taking the character and the locale to
classify against. The example uses <code>isupper()</code> with a French locale: uppercase
&ldquo;&Eacute;&rdquo; reports true, lowercase &ldquo;&eacute;&rdquo; false.</p>
""", []),

    (4, "Character Conversion", """
<p><code>&lt;locale&gt;</code> also defines <code>std::toupper()</code> and
<code>std::tolower()</code>, taking the character and the locale. The example uppercases
&ldquo;&eacute;&rdquo; under <code>fr-FR</code>, yielding &ldquo;&Eacute;&rdquo;.</p>
""", []),

    (4, "Using Facets", """
<p><code>std::use_facet()</code> obtains a particular facet for a locale: the template argument
selects the facet, the function argument the locale &mdash; e.g.
<code>use_facet&lt;moneypunct&lt;wchar_t&gt;&gt;(locale { "en_GB" })</code> retrieves the
British monetary punctuation facet (the innermost template type selects the character type).
The standard facet categories (all in <code>&lt;locale&gt;</code>):</p>
<table class="booktable">
<tr><th>Facet</th><th>Description</th></tr>
<tr><td><code>ctype</code></td><td>Character classification facets</td></tr>
<tr><td><code>codecvt</code></td><td>Conversion facets (see next section)</td></tr>
<tr><td><code>collate</code></td><td>Comparing strings lexicographically</td></tr>
<tr><td><code>time_get</code></td><td>Parsing dates and times</td></tr>
<tr><td><code>time_put</code></td><td>Formatting dates and times</td></tr>
<tr><td><code>num_get</code></td><td>Parsing numeric values</td></tr>
<tr><td><code>num_put</code></td><td>Formatting numeric values</td></tr>
<tr><td><code>numpunct</code></td><td>Defines the formatting rules for numeric values</td></tr>
<tr><td><code>money_get</code></td><td>Parsing monetary values</td></tr>
<tr><td><code>money_put</code></td><td>Formatting monetary values</td></tr>
<tr><td><code>moneypunct</code></td><td>Defines the formatting rules for monetary values</td></tr>
</table>
<p>The example prints the currency symbol in US English and British English via
<code>moneypunct&lt;wchar_t&gt;::curr_symbol()</code> &mdash; depending on your environment the
pound symbol may show as a question mark, a box, or not at all.</p>
""", []),

    (4, "Conversions", """
<p>The C++ standard provides the <code>codecvt</code> class template for converting between
character encodings; <code>&lt;locale&gt;</code> defines four conversion classes:</p>
<table class="booktable">
<tr><th>Class</th><th>Description</th></tr>
<tr><td><code>codecvt&lt;char,char,mbstate_t&gt;</code></td><td>Identity conversion (no conversion)</td></tr>
<tr><td><code>codecvt&lt;char16_t,char,mbstate_t&gt;</code>, <code>codecvt&lt;char16_t,char8_t,mbstate_t&gt;</code></td><td>Conversion between UTF-16 and UTF-8</td></tr>
<tr><td><code>codecvt&lt;char32_t,char,mbstate_t&gt;</code>, <code>codecvt&lt;char32_t,char8_t,mbstate_t&gt;</code></td><td>Conversion between UTF-32 and UTF-8</td></tr>
<tr><td><code>codecvt&lt;wchar_t,char,mbstate_t&gt;</code></td><td>Conversion between wide (implementation-specific) and narrow encodings</td></tr>
</table>
<p>These facets are rather complicated: the example converts a narrow string to a wide string
with <code>codecvt&lt;wchar_t, char, mbstate_t&gt;::in()</code>, passing
<code>mbstate_t</code>, source and destination ranges, and receiving pointers past the
converted parts. The old <code>&lt;codecvt&gt;</code> facilities
(<code>codecvt_utf8</code>/<code>codecvt_utf16</code>/<code>codecvt_utf8_utf16</code> with
<code>wstring_convert</code>/<code>wbuffer_convert</code>) were deprecated in C++17 because
they handle errors poorly &mdash; ill-formed Unicode strings are a security risk &mdash; and
the API is too obscure; the book recommends third-party libraries such as ICU until a safe,
easy-to-use replacement appears.</p>
""", []),

    (3, "Regular Expressions", """
<p>Regular expressions (defined in <code>&lt;regex&gt;</code>) support a mini-language for
string processing. They can be used for <strong>validation</strong> (is the input a well-formed
phone number?), <strong>decision</strong> (JPEG or PNG name?), <strong>parsing</strong>
(extract year/month/day from a date), <strong>transformation</strong> (replace all
&ldquo;C++23&rdquo; with &ldquo;C++&rdquo;), <strong>iteration</strong> (extract all phone
numbers), and <strong>tokenization</strong> (split on delimiters). Writing correct and safe
string-processing code by hand is tricky &mdash; use the library.</p>
<ul class="chapter-bullets">
  <li><strong>Terminology.</strong> A <em>pattern</em> is the regular expression string. A
  <em>match</em> checks the pattern against all characters of [first, last); a
  <em>search</em> looks for some matching substring; a <em>replace</em> substitutes matching
  substrings using a substitution pattern.</li>
  <li><strong>Grammars.</strong> C++ supports several regular expression grammars &mdash;
  <code>ECMAScript</code> (the default, based on ECMA-262, the core of JavaScript &mdash; and
  the most powerful), <code>basic</code>, <code>extended</code>, <code>awk</code>,
  <code>grep</code>, and <code>egrep</code> &mdash; selectable with the
  <code>syntax_option_type</code>. If you&rsquo;re new to regular expressions, just use the
  default ECMAScript syntax.</li>
</ul>
""", []),

    (4, "ECMAScript Syntax", """
<p>A pattern is a sequence of characters representing what to match. Every character matches
itself except the special characters <code>^ $ \\ . * + ? ( ) [ ] { } |</code>, which must be
escaped with <code>\\</code> (e.g. <code>\\[</code>, <code>\\.</code>, <code>\\*</code>,
<code>\\\\</code>) to be matched literally. The building blocks:</p>
<ul class="chapter-bullets">
  <li><strong>Anchor.</strong> <code>^</code> matches the position after a line termination
  character and <code>$</code> the position of one; by default they also match the
  string&rsquo;s begin/end (can be disabled). <code>^test$</code> matches only the string
  <code>test</code>, not <code>1test</code>/<code>test2</code>.</li>
  <li><strong>Wildcard.</strong> <code>.</code> matches any single character except newline:
  <code>a.c</code> matches <code>abc</code>, <code>a5c</code>, but not <code>ab5c</code> or
  <code>ac</code>.</li>
  <li><strong>Alternation.</strong> <code>|</code> specifies an &ldquo;or&rdquo;:
  <code>a|b</code> matches a or b.</li>
  <li><strong>Grouping.</strong> Parentheses mark subexpressions &mdash; <em>capture
  groups</em>: they identify individual subsequences returned in the result
  (<code>(.)(ab|cd)(.)</code> on <code>1cd4</code> yields the full match plus 1, cd, 4), serve
  back references, and identify components in replace operations.</li>
  <li><strong>Quantifiers.</strong> <code>*</code> (zero or more), <code>+</code> (one or
  more), <code>?</code> (zero or one), and the bounded <code>{...}</code>:
  <code>b{n}</code> exactly n, <code>b{n,}</code> n or more, <code>b{n,m}</code> between n and
  m inclusive. These are <em>greedy</em> (longest match); adding <code>?</code> behind the
  quantifier (<code>*?</code>, <code>+?</code>, <code>??</code>, <code>{...}?</code>) makes it
  non-greedy (fewest repetitions that still match the remainder).</li>
  <li><strong>Precedence.</strong> Building blocks bind tightest, then quantifiers, then
  concatenation (<code>ab+c|d</code> = a, one-or-more b, then c, &mdash; or d), and
  alternation binds last. Parentheses override precedence; <code>(?:...)</code> groups without
  creating a capture group (<code>ab+(?:c|d)</code>).</li>
  <li><strong>Character set matches.</strong> <code>[c1c2...cn]</code> matches any listed
  character; <code>^</code> first means &ldquo;any but&rdquo; (<code>ab[^cde]</code>); escape
  <code>^</code>, <code>[</code>, <code>]</code> to match them literally
  (<code>[\\[\\^\\]]</code>). Ranges: <code>[a-zA-Z]</code>; escape a hyphen to match it
  (<code>[a-zA-Z\\-]+</code>). Character classes <code>[:name:]</code> (used within sets as
  <code>[[:alpha:]]</code>) denote character types &mdash; their meaning is locale-dependent
  (table assumes the standard C locale). Common classes have shorthands
  (<code>[:digit:]</code>/<code>[:d:]</code>/<code>\\d</code> all mean
  <code>[0-9]</code>).</li>
  <li><strong>Word boundary.</strong> A word boundary is the start of a word (a word character
  after a non-word character), the end of a word, or &mdash; by default &mdash; the
  begin/end of the source string when it starts/ends with a word character (letters, digits,
  underscore = <code>[A-Za-z0-9_]</code>; disable with
  <code>regex_constants::match_not_bow</code>/<code>match_not_eow</code>). Match one with
  <code>\\b</code>, anything but with <code>\\B</code>.</li>
  <li><strong>Back reference.</strong> <code>\\n</code> refers to the n-th captured group
  inside the expression: <code>(\\d+)-.*-\\1</code> matches <code>123-abc-123</code> and
  <code>1234-a-1234</code> (same digits both sides) but not <code>123-abc-1234</code>.</li>
  <li><strong>Lookahead.</strong> Positive <code>(?=pattern)</code> / negative
  <code>(?!pattern)</code> require that what follows matches (or does not match) the pattern,
  without consuming it: <code>a(?!b)</code> matches a not followed by b; <code>a(?=b)</code>
  matches a followed by b (b not part of the match). The password example requires at least one
  lowercase, one uppercase, one punctuation character, and 8+ characters.</li>
</ul>
<table class="booktable">
<tr><th>Regular expression</th><th>Submatches on <code>aaabbb</code></th></tr>
<tr><td>Greedy: <code>(a+)(ab)*(b+)</code></td><td><code>"aaa"</code> <code>""</code> <code>"bbb"</code></td></tr>
<tr><td>Non-greedy: <code>(a+?)(ab)*(b+)</code></td><td><code>"aa"</code> <code>"ab"</code> <code>"bb"</code></td></tr>
</table>
<table class="booktable">
<tr><th>Character class</th><th>Description (C locale)</th></tr>
<tr><td><code>digit</code>/<code>d</code></td><td>Digits 0&ndash;9.</td></tr>
<tr><td><code>xdigit</code></td><td>Digits and hex letters a&ndash;f, A&ndash;F.</td></tr>
<tr><td><code>alpha</code></td><td>Alphabetic characters (lowercase and uppercase letters).</td></tr>
<tr><td><code>alnum</code>/<code>w</code></td><td>Combination of alpha and digit (word characters).</td></tr>
<tr><td><code>lower</code>/<code>upper</code></td><td>Lowercase / uppercase letters.</td></tr>
<tr><td><code>blank</code></td><td>Whitespace separating words within a line: space and <code>\\t</code>.</td></tr>
<tr><td><code>space</code>/<code>s</code></td><td>Whitespace: space, <code>\\t</code>, <code>\\n</code>, <code>\\r</code>, <code>\\v</code>, <code>\\f</code>.</td></tr>
<tr><td><code>print</code></td><td>Printable characters (opposite of cntrl).</td></tr>
<tr><td><code>cntrl</code></td><td>Control characters (<code>\\f</code>, <code>\\n</code>, <code>\\r</code>, &hellip;).</td></tr>
<tr><td><code>graph</code></td><td>Printable except space.</td></tr>
<tr><td><code>punct</code></td><td>Graphical but not alphanumeric (<code>!</code>, <code>#</code>, <code>@</code>, <code>}</code>, &hellip;).</td></tr>
</table>
<table class="booktable">
<tr><th>Escape notation</th><th>Equivalent to</th></tr>
<tr><td><code>\\d</code></td><td><code>[[:d:]]</code></td></tr>
<tr><td><code>\\D</code></td><td><code>[^[:d:]]</code></td></tr>
<tr><td><code>\\s</code></td><td><code>[[:s:]]</code></td></tr>
<tr><td><code>\\S</code></td><td><code>[^[:s:]]</code></td></tr>
<tr><td><code>\\w</code></td><td><code>[_[:w:]]</code></td></tr>
<tr><td><code>\\W</code></td><td><code>[^_[:w:]]</code></td></tr>
</table>
""", []),

    (4, "Regular Expressions and Raw String Literals", """
<p>Regular expressions use many special characters that must be <em>additionally</em> escaped
in normal C++ string literals: a regex <code>\\d</code> must be written
<code>"\\\\d"</code>, and matching a single backslash <code>\\</code> (which is special in
<em>both</em> languages) requires <code>"\\\\\\\\"</code>. Raw string literals make this
readable: <code>R"(( |\\n|\\r|\\\\))"</code> matches spaces, newlines, carriage returns, and
backslashes &mdash; only the regex-level <code>\\\\</code> escapes remain.</p>
""", []),

    (4, "Common Regular Expressions", """
<p>Writing correct regular expressions is not always trivial &mdash; but for common patterns
(passwords, phone numbers, Social Security numbers, IP addresses, email addresses, credit card
numbers, dates, &hellip;) you don&rsquo;t have to: online collections at regexr.com,
regex101.com, regextester.com, and others provide tested patterns you can verify in the
browser before pasting them into your code.</p>
""", []),

    (4, "The regex Library", """
<p>Everything is defined in <code>&lt;regex&gt;</code> in namespace <code>std</code>. The
basic template types: <code>basic_regex</code> (an object representing a regular expression),
<code>match_results</code> (a matched substring including all captured groups &mdash; a
collection of <code>sub_match</code>es), and <code>sub_match</code> (a pair of iterators into
the input sequence spanning a matched capture group, with <code>str()</code> returning it as a
string). Three key algorithms &mdash; <code>regex_match()</code>,
<code>regex_search()</code>, <code>regex_replace()</code> &mdash; accept the source as a
string, C-style string, or begin/end iterator pair (any bidirectional iterator). Two iterators
find all occurrences: <code>regex_iterator</code> (over all matches) and
<code>regex_token_iterator</code> (over all capture groups of all matches). The code panel
lists the standard type aliases (<code>regex</code>/<code>wregex</code>,
<code>smatch</code>/<code>wsmatch</code>, <code>sregex_iterator</code>,
<code>sregex_token_iterator</code>, &hellip;).</p>
""", []),

    (4, "regex_match()", """
<p><code>regex_match()</code> compares a source string with a pattern and returns true if the
pattern matches the <em>entire</em> source string. Seven overloads share the form shown in the
panel: the InputSequence is an iterator pair, a string, or a C-style string; the optional
MatchResults (<code>match_results</code>&amp;) receives the match; RegEx is the pattern; the
optional Flags tune matching. If it returns false, only <code>empty()</code> and
<code>size()</code> may be called on the results; on true, inspect the
<code>match_results</code>.</p>
""", []),

    (4, "regex_match() Examples", """
<p>The first example validates a date entered as year/month/day:
<code>\\d{4}</code> matches four year digits, <code>(?:0?[1-9]|1[0-2])</code> matches months
1&ndash;12 (optional leading zero, in a non-capture group), and
<code>(?:0?[1-9]|[1-2][0-9]|3[0-1])</code> matches days 1&ndash;31. The second example adds
capture groups around all three parts and an <code>smatch</code> parameter: element [0] holds
the full match, [1] the year, [2] the month, [3] the day &mdash; extracted with
<code>m[i]</code> or <code>m[i].str()</code>.</p>
""", [
    ('Note', """<p>These date examples only check the shape (4-digit year, month 1&ndash;12,
day 1&ndash;31) &mdash; not the number of days per month or leap years. With separate
validation code the regex could be simplified to just digit counts.</p>"""),
]),

    (4, "regex_search()", """
<p><code>regex_search()</code> looks for a matching <em>substring</em> instead of matching the
whole string; seven overloads take the same form as <code>regex_match()</code> and return
whether a match was found somewhere in the input sequence.</p>
""", [
    ('Warning', """<p>Never use <code>regex_search()</code> in a loop to find all occurrences
of a pattern in a source string &mdash; manipulating begin/end iterators breaks anchors and
word boundaries and can loop forever on empty matches. Use a
<code>regex_iterator</code> or <code>regex_token_iterator</code> instead.</p>"""),
]),

    (4, "regex_search() Examples", """
<p>The example extracts code comments: the pattern <code>//\\s*(.+)$</code> finds
<code>//</code> followed by optional whitespace and captures the rest of the line
(<code>m[1]</code>; <code>m[1].first</code>/<code>.second</code> give its position).
<code>match_results</code> also offers <code>prefix()</code> and <code>suffix()</code> for the
text before and after the match.</p>
""", []),

    (4, "regex_iterator", """
<p>To extract all occurrences of a pattern, use <code>regex_iterator</code> or
<code>regex_token_iterator</code> &mdash; they work like Standard Library container
iterators. The end iterator is a default-constructed <code>regex_iterator</code> (there is
only one); constructing the start iterator with begin/end of the source and the regex makes a
standard iterator loop yield every match. Dereferencing gives a <code>match_results</code>;
<code>(*iter)[0]</code> is the matched substring.</p>
""", []),

    (4, "regex_iterator Examples", """
<p>The example splits input into words with <code>[\\w]+</code> and prints each between quotes
using <code>sregex_iterator</code> (for <code>std::string</code> sources). The second panel
shows the same loop with the regex constructed inline.</p>
""", []),

    (4, "regex_token_iterator", """
<p><code>regex_token_iterator</code> iterates over capture groups of all matches; its
constructor takes the source begin/end iterators, the regex, an optional SubMatches parameter,
and optional Flags. SubMatches can be a single index, a vector, an initializer_list, or a
C-style array of capture-group indices; omitting it (or 0) iterates over the full-match groups
(index 0).</p>
""", []),

    (4, "regex_token_iterator Examples", """
<p>The word-splitting example is rewritten with a token iterator
(<code>iter-&gt;str()</code> instead of <code>(*iter)[0].str()</code>). The date example
iterates over the second and third capture groups (month, day) via a
<code>vector</code> of indices &mdash; with <code>^</code>/<code>$</code> anchors added since
token iteration does not inherently match the whole sequence. Finally, index <code>-1</code>
enables <em>tokenization</em>: iterating over the substrings that do <em>not</em> match the
regex &mdash; a safer, more flexible <code>strtok()</code> replacement. Splitting on
<code>R"(\\s*[,;]\\s*)"</code> extracts comma/semicolon-separated fields with surrounding
whitespace removed, either by iterating or by constructing a <code>vector&lt;string&gt;</code>
directly from two token iterators.</p>
""", []),

    (4, "regex_replace()", """
<p><code>regex_replace()</code> replaces matching substrings using a formatting string that
references parts of the match with the escape sequences below. Four overloads return the
resulting string (InputSequence and FormatString as <code>std::string</code> or C-style
string); two write to an output iterator and return it.</p>
<table class="booktable">
<tr><th>Escape sequence</th><th>Replaced with</th></tr>
<tr><td><code>$n</code></td><td>The string matching the n-th capture group (<code>$1</code>, <code>$2</code>, &hellip;; n &gt; 0).</td></tr>
<tr><td><code>$&amp;</code></td><td>The string matching the entire regular expression.</td></tr>
<tr><td><code>$`</code></td><td>The part of the input to the left of the match.</td></tr>
<tr><td><code>$&acute;</code></td><td>The part of the input to the right of the match.</td></tr>
<tr><td><code>$$</code></td><td>A single dollar sign.</td></tr>
</table>
""", []),

    (4, "regex_replace() Examples", """
<p>The HTML example matches <code>&lt;h1&gt;(.*)&lt;/h1&gt;&lt;p&gt;(.*)&lt;/p&gt;</code>
against <code>&lt;body&gt;&lt;h1&gt;Header&lt;/h1&gt;&lt;p&gt;Some text&lt;/p&gt;&lt;/body&gt;</code>
and rebuilds it as <code>H1=$1 and P=$2</code> &mdash; the escape table shows each sequence&rsquo;s
replacement for this match. The behavior flags:</p>
<table class="booktable">
<tr><th>Flag</th><th>Description</th></tr>
<tr><td><code>format_default</code></td><td>Replace all occurrences and copy everything that does not match to the output.</td></tr>
<tr><td><code>format_no_copy</code></td><td>Replace all occurrences but copy nothing that does not match.</td></tr>
<tr><td><code>format_first_only</code></td><td>Replace only the first occurrence.</td></tr>
</table>
<p>With <code>format_no_copy</code> the surrounding <code>&lt;body&gt;&lt;/body&gt;</code> is
dropped. The final example replaces each word with itself plus a newline
(<code>$1\\n</code>) plus <code>format_no_copy</code> &mdash; one word per line, with no
loops at all.</p>
<table class="booktable">
<tr><th>Escape sequence</th><th>Replaced with (example match)</th></tr>
<tr><td><code>$1</code></td><td><code>Header</code></td></tr>
<tr><td><code>$2</code></td><td><code>Some text</code></td></tr>
<tr><td><code>$&amp;</code></td><td><code>&lt;h1&gt;Header&lt;/h1&gt;&lt;p&gt;Some text&lt;/p&gt;</code></td></tr>
<tr><td><code>$`</code></td><td><code>&lt;body&gt;</code></td></tr>
<tr><td><code>$&acute;</code></td><td><code>&lt;/body&gt;</code></td></tr>
</table>
""", []),

    (3, "Summary", """
<p>This chapter gave an appreciation for coding with localization in mind: adding support for a
new language or locale is infinitely easier when you plan ahead &mdash; use Unicode characters
and be mindful of locales. The second part explained the regular expressions library: once you
know the syntax, it becomes much easier to validate strings, search for substrings, and perform
find-and-replace operations. Get to know regular expressions and use them instead of writing
your own string manipulation routines &mdash; they will make your life easier.</p>
""", []),

    (3, "Exercises", """
<p>By solving the following exercises you can practice the material discussed in this chapter.
Solutions are available with the code download on the book&rsquo;s website
(www.wiley.com/go/proc++6e); if you are stuck, first reread parts of this chapter.</p>
<ul class="chapter-bullets">
  <li><strong>Exercise 21-1.</strong> Use an appropriate facet to figure out the decimal
  separator for formatting numbers according to the user&rsquo;s environment (consult a
  Standard Library reference for the exact member functions).</li>
  <li><strong>Exercise 21-2.</strong> Ask the user for a US-formatted phone number (e.g.
  202-555-0108) and validate its format with a regular expression (three digits, dash, three
  digits, dash, four digits). If valid, print the three parts on separate lines.</li>
  <li><strong>Exercise 21-3.</strong> Read a multi-line code snippet (terminated by a sentinel
  such as <code>@</code>, via <code>getline()</code> with a delimiter) and use a regular
  expression to remove all <code>//</code> comments from the lines.</li>
  <li><strong>Exercise 21-4.</strong> Test the password-validation lookahead expression from
  the &ldquo;Lookahead&rdquo; section; then extend it with one more rule: the password must
  also contain at least two digits.</li>
</ul>
""", []),
]

FIGURES = {}

SUMMARY = (
    "Localization: wide characters (wchar_t, L literals, wcout/wstring), Unicode code points "
    "and UTF-8/16/32 encodings with char8_t/char16_t/char32_t, string prefixes and Unicode "
    "escape sequences, localizable resource strings; locales and facets (global locale, imbue, "
    "character classification/conversion, use_facet, deprecated codecvt). Regular expressions: "
    "the ECMAScript grammar (anchors, wildcard, alternation, capture groups, quantifiers "
    "greedy/non-greedy, precedence, character sets and classes, word boundaries, back "
    "references, lookaheads), raw string literals, and the regex library -- regex_match, "
    "regex_search, regex_iterator, regex_token_iterator (incl. -1 tokenization), and "
    "regex_replace with $-escapes and format flags."
)

EXERCISES = [
    "21-1: Find the environment's decimal separator via a facet.",
    "21-2: Validate a US phone number and print its three parts.",
    "21-3: Strip // comments from multi-line source with a regex.",
    "21-4: Test the password lookahead regex; require two digits.",
]
