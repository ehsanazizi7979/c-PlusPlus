# -*- coding: utf-8 -*-
"""Summary content for Chapter 1 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).

Each entry: (level, title, summary_html, [callouts]) where callouts are
(kind, html) tuples rendered as NOTE / WARNING / TIP boxes (as in the book).
The `title` must exactly match the section names used for code-block assignment.
"""

INTRO = """
<p>This page summarizes <strong>Chapter 1, &ldquo;A Crash Course in C++ and the Standard Library&rdquo;</strong>
of <em>Professional C++</em>, 6th Edition by Marc Gregoire (Wiley, 2024), pages 55&ndash;138 of the book.
The chapter is a fast but wide tour of the parts of C++ and the Standard Library that professional
programmers encounter every day&mdash;so the rest of the book can use modern constructs from page one.
It is <em>not</em> a complete language lesson: basics like &ldquo;what a program is&rdquo; or recursion are skipped,
as are esoteric corners (<code>union</code>, <code>volatile</code>) and C-isms that matter less in C++.</p>
<ul class="chapter-bullets">
<li>A brief overview of the most important parts and syntax of the C++ language and the C++ Standard Library</li>
<li>How to write a basic class</li>
<li>How scope resolution works</li>
<li>What uniform initialization is</li>
<li>The use of <code>const</code></li>
<li>What pointers, references, exceptions, and type aliases are</li>
<li>Basics of type inference</li>
</ul>
<p>The book is written against <strong>C++23</strong>: examples use <code>import std;</code> and
<code>std::println()</code>, with <code>#include</code> + I/O-stream fallbacks described for older compilers.
All of the chapter&rsquo;s code listings and figures are embedded below in book order, and the
<a href="#live-demo">live demo</a> at the end compiles and runs adapted versions of the examples for real.</p>
"""

SECTIONS = [
    (3, "C++ Crash Course", """
<p>C++ began as &ldquo;C with classes&rdquo;&mdash;a better C&mdash;and later fixed many rough edges of C.
C programmers will recognize much of the syntax, but watch for new constructs: the C++23 standard
runs to 2,000+ pages versus fewer than 800 for C23. This opening section walks through the core
syntax you use daily.</p>""", []),

    (4, "The Obligatory \u201cHello, World\u201d Program", """
<p>The simplest complete C++ program exhibits the five pillars of every program: comments,
importing modules, the <code>main()</code> function, printing text, and returning from a function.
On a C++23 toolchain it needs just two real lines&mdash;<code>import std;</code> and
<code>std::println("Hello, World!");</code>.</p>""", []),

    (5, "Comments", """
<p>Two flavors: <code>// line comments</code> and <code>/* multiline */</code> blocks. The compiler
ignores both. (Chapter 3 covers comment style.)</p>""", []),

    (5, "Importing Modules", """
<p>Modules (C++20) replace header files. <code>import std;</code> (C++23) pulls in the entire
Standard Library through the standard named module <code>std</code>; alternatively import individual
headers with angle brackets, e.g. <code>import &lt;print&gt;</code>. You can also write your own modules.</p>""",
     [("NOTE", "With <code>import std;</code> no angle brackets are used; individual header imports "
               "require them. If your compiler lacks module support, use <code>#include</code> instead. "
               "Appendix C lists all Standard Library headers.")]),

    (5, "How the Compiler Processes Your Source Code", """
<p>Building a program is a three-step pipeline: (1) the <em>preprocessor</em> handles directives
(<code>#include</code>&hellip;) producing a <em>translation unit</em>; (2) each translation unit is
compiled into an object file with unresolved references; (3) the <em>linker</em> resolves those
references and produces the executable.</p>""",
     [("NOTE", "C++23 mandates that compilers accept UTF-8 source files. Use <code>/utf-8</code> with "
               "Visual C++, <code>-finput-charset=UTF-8</code> with GCC; Clang assumes UTF-8.")]),

    (5, "Preprocessor Directives", """
<p>Directives start with <code>#</code>. <code>#include &lt;print&gt;</code> textually copies the
header into your file. This is the fallback when modules are unavailable; the book prefers modules
and mentions which header each facility lives in.</p>""", []),

    (5, "The main() Function", """
<p><code>main()</code> returns <code>int</code> (the process exit status) and takes either no
parameters or <code>(int argc, char** argv)</code>. Real arguments start at <code>argv[1]</code>;
don&rsquo;t trust <code>argv[0]</code> as the program name.</p>""", []),

    (5, "Printing Text", """
<p>C++23 adds <code>std::print()</code>/<code>std::println()</code> from <code>&lt;print&gt;</code>.
The first argument is a format string with <code>{}</code> replacement fields filled from subsequent
arguments; <code>println</code> appends a newline, <code>print</code> does not. You can also print to
<code>std::cerr</code> by passing the stream as the first argument.</p>""", []),

    (5, "I/O Streams", """
<p>The pre-C++23 workhorse: think of <code>std::cout</code> / <code>std::cerr</code> as laundry
chutes for data, fed with <code>&lt;&lt;</code>; input comes from <code>std::cin</code> with
<code>&gt;&gt;</code> (which stops at whitespace). C++20&rsquo;s <code>std::format()</code> formats
strings with the same <code>{}</code> fields, so <code>println(fmt, x)</code> equals
<code>cout &lt;&lt; format(fmt, x) &lt;&lt; endl</code>. Escape sequences: <code>\\n \\r \\t \\\\ \\\"</code>.
Prefer modern <code>print</code>/<code>format</code>/streams over type-unsafe <code>printf</code>/<code>scanf</code>.</p>""",
     [("WARNING", "Avoid <code>std::endl</code> in hot loops&mdash;it flushes buffers every time. "
                  "Prefer <code>'\\n'</code>, which only inserts a newline.")]),

    (5, "Returning from a Function", """
<p><code>return 0;</code> signals success to the OS; non-zero signals errors. In <code>main()</code>
the return is optional&mdash;the compiler inserts <code>return 0;</code>.</p>""", []),

    (4, "Namespaces", """
<p>Namespaces prevent name collisions between your code and third-party libraries. Enclose
declarations in <code>namespace mycode { ... }</code> and qualify with the scope-resolution operator
(<code>mycode::foo()</code>), or say <code>using namespace mycode;</code> / <code>using mycode::foo;</code>
to skip qualification. <code>main()</code> must live in the global namespace.</p>""",
     [("WARNING", "Never put a <code>using</code> directive or declaration at global scope in a header "
                  "file&mdash;you force it on everyone who includes it. Overusing <code>using namespace</code> "
                  "effectively eliminates namespaces.")]),

    (5, "Nested Namespace", """
<p>Since C++17, nested namespaces use compact syntax: <code>namespace MyLib::Utils { ... }</code>
instead of nesting braces.</p>""", []),

    (5, "Namespace Alias", """
<p>Give a namespace a shorter name: <code>namespace MyOtherLib = MyLib::Utils;</code>.</p>""", []),

    (4, "Literals", """
<p>Integral literals: decimal <code>123</code>, octal <code>0173</code> (leading zero!), hexadecimal
<code>0x7B</code>, binary <code>0b1111011</code>. Suffixes force types (<code>3.14f</code> is a
<code>float</code>); single quotes separate digits (<code>1'000'000</code>); adjacent string literals
are concatenated automatically; user-defined literals exist (Chapter 15).</p>""",
     [("WARNING", "Never put a <code>0</code> in front of a number unless you mean octal!")]),

    (4, "Variables", """
<p>Declare variables anywhere in a block; use them below their declaration. <em>Uninitialized</em>
variables hold semi-random garbage&mdash;a classic bug source&mdash;so always initialize.
Built-in types: <code>int</code>, <code>short</code>, <code>long</code>, <code>long long</code>
(plus <code>unsigned</code> variants), <code>float</code>/<code>double</code>/<code>long double</code>,
<code>char</code> (signedness is implementation-defined!), <code>char8_t</code>/<code>char16_t</code>/<code>char32_t</code>,
<code>wchar_t</code>, and <code>bool</code>. <code>std::byte</code> (<code>&lt;cstddef&gt;</code>) models
raw bytes. C++ has no built-in string type&mdash;that&rsquo;s <code>std::string</code> (Chapter 2).</p>""", []),

    (5, "Numerical Limits", """
<p>Use <code>std::numeric_limits&lt;int&gt;::max()</code> and friends (from <code>&lt;limits&gt;</code>)
instead of C macros like <code>INT_MAX</code>. For floating-point types, <code>min()</code> is the
smallest <em>positive</em> value while <code>lowest()</code> is the most negative one (<code>-max()</code>).</p>""", []),

    (5, "Zero Initialization", """
<p><code>{0}</code> or a bare <code>{}</code> zero-initializes: integers to 0, floats to 0.0, pointers
to <code>nullptr</code>, and class objects via their default constructor.</p>""", []),

    (5, "Casting", """
<p>Three explicit conversions: C-style casts (avoid), function-style (rare), and
<code>static_cast&lt;int&gt;(x)</code>&mdash;the verbose but clean, recommended form. Implicit coercion
(e.g. <code>short</code> &rarr; <code>long</code>) is allowed but beware of silent data loss
(<code>float</code> &rarr; <code>int</code> truncates; huge floats overflow). Chapter 10 details all
cast types.</p>""", []),

    (5, "Floating-Point Numbers", """
<p>Floating-point math is subtle: mixing magnitudes loses precision, subtracting near-equal values is
unstable, and many decimals have no exact representation. Special values: &plusmn;infinity and NaN
(check with <code>std::isnan</code> / <code>std::isinf</code> from <code>&lt;cmath&gt;</code>; obtain
them via <code>numeric_limits</code>). C++23 optionally adds IEEE-754 extended types
(<code>float16_t</code>&hellip;<code>float128_t</code>, <code>bfloat16_t</code>) with literal suffixes
like <code>F16</code>/<code>BF16</code>. Let <code>double</code> be your default type.</p>""", []),

    (4, "Operators", """
<p>Assignment <code>=</code>, arithmetic <code>+ - * / %</code>, <code>++</code>/<code>--</code>
(prefix vs. postfix), compound assignment (<code>+=</code> etc.), and bitwise
<code>&amp; | ^ &lt;&lt; &gt;&gt;</code>. Mixed-type operands are implicitly converted&mdash;prefer
explicit <code>static_cast</code> to make intent clear. Operator <em>precedence</em> matters:
<code>34 + 8 * 2 + 21 / 7 % 2</code> evaluates to <strong>51</strong>, not 1&mdash;use parentheses
to communicate intent. Chapter 15 covers the full table and operator overloading.</p>""", []),

    (4, "Enumerations", """
<p>Plain <code>int</code> constants are unsafe (a king shouldn&rsquo;t &ldquo;increment&rdquo; into a
queen). <code>enum class PieceType { King, Queen, Rook, Pawn }</code> defines a strongly typed
enumeration whose enumerators don&rsquo;t leak into the enclosing scope and don&rsquo;t implicitly
convert to <code>int</code>. Assign explicit underlying values (gaps are fine: <code>King = 1, Queen,
Rook = 10, Pawn</code>), pick a custom underlying type, and use <code>std::to_underlying()</code>
(C++23) to get the integer. Qualify enumerators (<code>PieceType::King</code>) or use a scoped
<code>using enum PieceType;</code>.</p>""",
     [("WARNING", "Keep <code>using enum</code> / <code>using</code> declarations in the smallest scope "
                  "possible, or you reintroduce name clashes.")]),

    (5, "Old-Style Enumerations", """
<p>Legacy <code>enum</code> (unscoped) enumerators leak into the parent scope, can collide with other
names, and are type-unsafe (they act as plain integers). They exist only for legacy code&mdash;always
use <code>enum class</code> in new code.</p>""", []),

    (4, "Structs", """
<p>A struct bundles existing types into a new one&mdash;classically a database record. The book&rsquo;s
first self-written module, <code>employee.cppm</code>, exports an <code>Employee</code> struct
(<code>export module employee;</code> + <code>export struct</code>). Access fields with the dot
operator.</p>""", []),

    (4, "Conditional Statements", """
<p><code>if</code>/<code>else if</code>/<code>else</code> for branching; <code>switch</code> for
multi-way selection over integral/enumeration values. Each <code>case</code> normally ends with
<code>break</code>; intentional fall-through should be marked <code>[[fallthrough]]</code> to silence
warnings. Both <code>if</code> and <code>switch</code> accept an initializer before the condition.</p>""", []),

    (5, "if/else Statements", """
<p>The classic conditional chain. The controlling expression must yield a Boolean (or convertible)
value; braces make the structure explicit.</p>""", []),

    (5, "switch Statements", """
<p>Case labels must be compile-time constants; <code>default</code> catches everything else.
A <code>using enum</code> declaration scoped to the <code>switch</code> keeps case labels readable
without polluting the outer scope.</p>""", []),

    (4, "The Conditional Operator", """
<p>C++&rsquo;s only ternary operator: <code>condition ? valueIfTrue : valueIfFalse</code>&mdash;a
compact expression form of if/else.</p>""", []),

    (4, "Logical Evaluation Operators", """
<p>Logical NOT <code>!</code>, AND <code>&amp;&amp;</code>, OR <code>||</code> for Boolean logic.
Evaluation is <strong>short-circuiting</strong>: in <code>a &amp;&amp; b</code>, <code>b</code> is
only evaluated when <code>a</code> is true&mdash;perfect for guard checks like
<code>ptr &amp;&amp; ptr-&gt;salary &gt; 0</code>.</p>""", []),

    (4, "Three-Way Comparisons", """
<p>The spaceship operator <code>&lt;=&gt;</code> (C++20, <code>&lt;compare&gt;</code>) orders two
operands in one pass. Three result categories: <code>strong_ordering</code> (plain values),
<code>weak_ordering</code> (non-equal but equivalent, e.g. case-insensitive strings), and
<code>partial_ordering</code> (can be <code>unordered</code>&mdash;floating point with NaN).
Named helpers <code>std::is_eq()</code>, <code>is_lt()</code>, &hellip; interpret results. Mostly a
win for expensive-to-compare types (Chapter 9).</p>""", []),

    (4, "Functions", """
<p>Decompose large programs into concise functions. A <em>declaration</em> (prototype/header) makes a
function callable; the <em>definition</em> provides the body, or linking fails. The <em>signature</em>
is name + parameter list (without return type). <code>void</code> means no value is returned; empty
parentheses mean no parameters (no <code>void</code> needed, unlike C).</p>""", []),

    (5, "Function Return Type Deduction", """
<p>Write <code>auto</code> as the return type and the compiler deduces it from the
<code>return</code> statements&mdash;all of which must resolve to exactly the same type.
Recursive calls are allowed after the first non-recursive <code>return</code>.</p>""", []),

    (5, "Current Function\u2019s Name", """
<p>Every function has a predefined local variable <code>__func__</code> holding the function&rsquo;s
name&mdash;handy for logging.</p>""", []),

    (5, "Function Overloading", """
<p>Several functions may share a name if their parameter lists differ (count or types). Return type
alone is not a distinguishing feature. The compiler picks the right overload at the call
(<em>overload resolution</em>).</p>""", []),

    (4, "Attributes", """
<p>Standardized in C++11, attributes (<code>[[attribute]]</code>) attach extra information that
compilers can act on. Besides <code>[[fallthrough]]</code> (seen in <code>switch</code>), the
standard defines several more, detailed below.</p>""", []),

    (5, "[[nodiscard]]", """
<p>Warns when a caller ignores the return value of a function&mdash;ideal for error codes. Also
applicable to classes and enumerations; an optional reason string is shown in the warning.</p>""", []),

    (5, "[[maybe_unused]]", """
<p>Suppresses &ldquo;unused&rdquo; warnings for entities that intentionally go unused&mdash;parameters,
variables, types, and more.</p>""", []),

    (5, "[[noreturn]]", """
<p>Declares that a function never returns (it terminates or throws). This removes spurious
&ldquo;not all control paths return a value&rdquo; warnings.</p>""", []),

    (5, "[[deprecated]]", """
<p>Marks an entity as discouraged-but-usable, optionally with a reason. Use triggers a compiler
warning (or error).</p>""", []),

    (5, "[[likely]] and [[unlikely]]", """
<p>Branch-probability hints for <code>if</code>/<code>switch</code> arms. Modern compilers and CPUs
predict branches well, so use these only in proven performance-critical code.</p>""", []),

    (5, "[[assume]]", """
<p>C++23 optimization hint: <code>[[assume(x &gt;= 0)]];</code> tells the compiler an expression is
true without evaluating it&mdash;e.g. letting it turn a signed division by 32 into a simple shift.</p>""", []),

    (4, "C-Style Arrays", """
<p>Legacy but common in old code: fixed-size arrays whose size must be a compile-time constant,
indexed from <strong>0</strong>. Zero-initialize with <code>{}</code>; an initializer list can deduce
the size; partial initializers zero-fill the rest. Get the size with <code>std::size()</code>
(<code>&lt;array&gt;</code>) or the older <code>sizeof</code> trick; <code>std::size_t</code> is the
unsigned size type (C++23 literal <code>uz</code>). Multidimensional arrays work too (Figure 1.1).
Prefer <code>std::array</code> / <code>std::vector</code> in modern code.</p>""", []),

    (4, "std::array", """
<p><code>std::array&lt;int, 3&gt;</code> (<code>&lt;array&gt;</code>) is a thin, fixed-size wrapper
around C-style arrays that knows its own size, never decays to a pointer, and supports iterators.
Class Template Argument Deduction (CTAD) lets you write <code>array myArray { 1, 2, 3 };</code> and
the compiler deduces <code>array&lt;int, 3&gt;</code>.</p>""", []),

    (4, "std::vector", """
<p><code>std::vector&lt;int&gt;</code> (<code>&lt;vector&gt;</code>) is the workhorse dynamic
container: it grows and shrinks at run time, manages its own memory, and is accessed like an array
(<code>myVector[0]</code>) or grown with <code>push_back()</code>. CTAD works here too (an initializer
is required). All elements share one type. Chapters 17&ndash;18 cover containers in depth.</p>""", []),

    (4, "std::pair", """
<p><code>std::pair</code> (<code>&lt;utility&gt;</code>) groups two values of possibly different
types, accessed via <code>.first</code> and <code>.second</code>. The book advises preferring a small
named struct/class over returning pairs&mdash;<code>first</code>/<code>second</code> tell the reader
little.</p>""", []),

    (4, "std::optional", """
<p><code>std::optional&lt;int&gt;</code> (<code>&lt;optional&gt;</code>) holds a value&hellip; or
nothing. It replaces sentinel returns (<code>-1</code>, <code>nullptr</code>, <code>EOF</code>) and
output parameters. Test with <code>has_value()</code> or just <code>if (opt)</code>; extract with
<code>value()</code> (throws <code>std::bad_optional_access</code> when empty), <code>*</code>, or
<code>value_or(fallback)</code>. <code>optional&lt;T&amp;&gt;</code> is not allowed&mdash;store a
pointer instead.</p>""", []),

    (4, "Structured Bindings", """
<p>Unpack arrays, structs (all-public members), and pairs into named variables in one line:
<code>auto [x, y, z] { myArray };</code>. The number of names must match the number of elements,
and <code>auto</code> is mandatory. Use <code>auto&amp;</code> / <code>const auto&amp;</code> to bind
references instead of copies.</p>""", []),

    (4, "Loops", """
<p>Four mechanisms: <code>while</code> (test first), <code>do/while</code> (body always runs once),
<code>for</code> (init; condition; iteration), and the range-based <code>for</code> (iterate a
container). <code>break</code> exits early; <code>continue</code> skips to the next iteration
(use sparingly&mdash;it scatters control flow).</p>""", []),

    (5, "The while Loop", """
<p>Repeats while its condition holds; classic for unknown-iteration-count loops.</p>""", []),

    (5, "The do/while Loop", """
<p>Runs the body first, then tests&mdash;guaranteeing at least one execution (menus, prompts).</p>""", []),

    (5, "The for Loop", """
<p>Start expression, continuation condition, and per-iteration statement on one line&mdash;usually
clearer than the equivalent <code>while</code>. The loop variable is scoped to the loop.</p>""", []),

    (5, "The Range-Based for Loop", """
<p><code>for (auto&amp; x : container)</code> iterates anything with <code>begin()</code>/<code>end()</code>&mdash;
C arrays, initializer lists, <code>std::array</code>, <code>vector</code>, and all Standard Library
containers. Iterate by reference to avoid copies. An initializer may precede the range since C++20.</p>""", []),

    (4, "Initializer Lists", """
<p><code>std::initializer_list&lt;int&gt;</code> (<code>&lt;initializer_list&gt;</code>) lets a
function accept a braced, variable-length argument list: <code>sum({ 1, 2, 3, 4 })</code>. Lists are
type-safe&mdash;mixed types (or narrowing <code>double</code> &rarr; <code>int</code>) fail to compile.</p>""", []),

    (4, "Strings in C++", """
<p>Two worlds: C-style zero-terminated character arrays (error-prone) and <code>std::string</code>
(<code>&lt;string&gt;</code>), which wraps that representation in a safe, easy type that behaves like
a basic type (indexing with <code>[]</code>, initialization from literals). Chapter 2 covers strings
in full.</p>""", []),

    (4, "C++ as an Object-Oriented Language", """
<p>Everything so far was &ldquo;better C&rdquo;&mdash;now the leap: classes, the core of OOP. A class
combines data members (properties) and member functions (behaviors) with access control
(<code>public</code>/<code>protected</code>/<code>private</code>). Keep data members private and expose
getters/setters; prefix members with <code>m_</code>. Classes live in module interface files
(<code>.cppm</code>) with implementations in <code>.cpp</code> module implementation files. The
<code>AirlineTicket</code> example shows constructors (with constructor initializers or in-class
initializers), destructors (<code>~Class()</code>), and calling member functions on objects.</p>""", []),

    (5, "Defining Classes", """
<p>Declare the class, its members and member functions, each with an access level. The constructor
(initializer list or in-class default member initializers) sets up objects; the destructor cleans up
when needed (files, memory). Member function bodies may live in the interface file or the
implementation file (which starts with <code>module airline_ticket;</code>).</p>""", []),

    (5, "Using Classes", """
<p>Import the module (<code>import airline_ticket;</code>) and use the class like a built-in type:
create objects, call member functions. Chapters 8&ndash;10 go deep.</p>""", []),

    (4, "Scope Resolution", """
<p>Every name lives in a scope: namespaces, functions, brace-delimited blocks, classes, and
<code>for</code>/<code>if</code>/<code>switch</code> initializers. Lookup walks outward to the global
scope; <code>::</code> forces a specific scope (e.g. <code>::get()</code> for the global version).
Anonymous namespaces and global <code>using</code> directives can make lookups ambiguous.</p>""", []),

    (4, "Uniform Initialization", """
<p>Before C++11, structs used <code>{...}</code> but classes needed constructor syntax. Since C++11,
<code>{...}</code> initializes almost anything uniformly (calling constructors when needed);
<code>=</code> is optional. Empty <code>{}</code> zero-initializes (vs. default-initialization with
random garbage). Crucially, braces <strong>prevent narrowing</strong>: <code>int x { 3.14 };</code> is
a compile error (use <code>gsl::narrow_cast()</code> when narrowing is intentional). The book uses
uniform initialization throughout.</p>""",
     [("NOTE", "Prefer uniform initialization <code>{...}</code> over <code>=</code> assignment for "
               "initializing variables.")]),

    (5, "Designated Initializers", """
<p>Name the members you initialize: <code>Employee { .firstInitial = 'J', .lastInitial = 'D' }</code>&mdash;much
clearer than positional values. Rules: aggregates only, declaration order required, no mixing
designated and positional entries. Omitted members take their in-class initializer (or zero).
Adding new members later keeps existing code working.</p>""", []),

    (4, "Pointers and Dynamic Memory", """
<p>Dynamic memory supports data whose size isn&rsquo;t fixed at compile time&mdash;the bread and
butter of non-trivial programs.</p>""", []),

    (5, "The Stack and the Free Store", """
<p>Memory splits into the <em>stack</em> (a deck of cards: one stack frame per active function, locals
living in the current frame, automatic cleanup on return) and the <em>free store</em> (a flat pile of
bits where <code>new</code> deposits allocations that live until you <code>delete</code> them).</p>""",
     [("WARNING", "Raw (unowned) pointers are tolerated only in legacy code. In new code use the smart "
                  "pointers of Chapter 7 whenever ownership is involved.")]),

    (5, "Working with Pointers", """
<p>Declare with <code>int* p;</code>&mdash;the <code>*</code> marks a pointer to some integer memory.
Uninitialized pointers are dangerous: always initialize at declaration (typically to
<code>nullptr</code>). <code>new int</code> allocates; <code>*p</code> dereferences;
<code>p = 8;</code> would <em>reseats</em> the pointer (don&rsquo;t!), while
<code>*p = 8;</code> stores into the pointee. <code>&amp;x</code> takes an address;
<code>-&gt;</code> dereferences-and-accesses in one step;
<code>anEmployee &amp;&amp; anEmployee-&gt;salary &gt; 0</code> short-circuits safely.
<code>delete p; p = nullptr;</code> frees and neutralizes.</p>""", []),

    (5, "Dynamically Allocated Arrays", """
<p><code>new int[size]</code> allocates a run-time-sized array on the free store (the pointer itself
stays on the stack&mdash;see Figure 1.3); release it with <code>delete[]</code> (the brackets matter!).
Prefer <code>std::vector</code> and smart pointers (Chapter 7) over raw <code>new[]</code>/<code>delete[]</code>,
and never mix with <code>malloc()</code>/<code>free()</code>.</p>""",
     [("WARNING", "Every <code>new</code> needs exactly one <code>delete</code>, every <code>new[]</code> "
                  "exactly one <code>delete[]</code>. Mismatches leak memory or worse.")]),

    (5, "Null Pointer Constant", """
<p>Old <code>NULL</code> is just <code>0</code> in disguise&mdash;it can silently bind to integer
overloads (a call meant for a pointer calls <code>func(int)</code>!). <code>nullptr</code> is a true
pointer constant and makes such mistakes compile errors.</p>""", []),

    (4, "The Use of const", """
<p><code>const</code> means &ldquo;this will not change&rdquo;&mdash;enforced by the compiler, and
exploitable by the optimizer. Prefer <code>const</code> constants over <code>#define</code>.</p>""", []),

    (5, "const as a Qualifier for a Type", """
<p>With pointers, <code>const</code> gets subtle: <code>const int* p</code> (or
<code>int const* p</code>) forbids changing the <em>pointee</em>; <code>int* const p</code> forbids
reseating the <em>pointer</em> (it must be initialized at once); <code>const int* const</code> locks
both. Rule of thumb: <strong>read declarations right to left</strong> (<code>int* const p</code> =
&ldquo;p is a const pointer to an int&rdquo;). <code>const</code> parameters protect arguments from
being modified inside a function.</p>""", []),

    (5, "const Member Functions", """
<p>Mark member functions <code>const</code> (in both declaration and definition) whenever they don&rsquo;t
modify data members&mdash;the <em>const-correctness</em> principle. Read-only member functions are
<em>inspectors</em>; modifying ones are <em>mutators</em>.</p>""", []),

    (4, "References", """
<p>A reference is an alias for another variable&mdash;an implicit pointer without the syntax noise.
Professional C++ uses references everywhere.</p>""", []),

    (5, "Reference Variables", """
<p><code>int&amp; xRef { x };</code> creates another name for <code>x</code>; both see every change.
A reference <strong>must be initialized</strong> and can never be reseated&mdash;later assignment
changes the referred <em>value</em>, not the target. References-to-const (<code>const int&amp;</code>)
may bind to literals and temporaries (extending their lifetime). Take a reference&rsquo;s address with
<code>&amp;</code> and you get the original&rsquo;s address. There are no references-to-references or
pointers-to-references; <code>int*&amp; r</code> is a reference to a pointer.</p>""", []),

    (5, "Reference Data Members", """
<p>Class members may be references, but since references can&rsquo;t be reseated they must be bound in
the <strong>constructor initializer</strong> (the <code>: m_x { x }</code> part), not in the body.</p>""", []),

    (5, "Reference Parameters", """
<p>Pass-by-reference gives true by-reference semantics: <code>void swap(int&amp; a, int&amp; b)</code>
edits the caller&rsquo;s variables with no address-of/dereference noise. Avoid <em>output parameters</em>
where possible&mdash;just return the result. Pass-by-reference-to-const
(<code>const std::string&amp; s</code>) avoids copying large objects while protecting them; reserve
pass-by-value for cheap built-ins (Chapter 9 revisits with move semantics).</p>""", []),

    (5, "Reference Return Values", """
<p>You may return a reference only if the referent outlives the call&mdash;<strong>never</strong> a
reference to a local. It&rsquo;s how <code>operator=</code> and similar can be assigned to, and how
expensive objects avoid copies (const references).</p>""", []),

    (5, "Deciding Between References and Pointers", """
<p>Everything references do, pointers could do&mdash;but messier. References are cleaner and safer
(no null references, no explicit dereferencing), so prefer them. You <em>need</em> pointers when the
target may be <code>nullptr</code>, must be reseated, comes from <code>new</code>, or must be stored
as polymorphic objects. The book demonstrates <code>separateOddsAndEvens()</code> evolving from
C-style double-pointers &rarr; reference parameters &rarr; <code>std::vector</code> &rarr; returning a
result struct (best). Since C++17, returning temporaries is guaranteed copy-free (mandatory elision;
NRVO applies to named locals).</p>""",
     [("NOTE", "Prefer references over pointers&mdash;use a pointer only when a reference is not "
               "possible. Avoid output parameters: if a function produces a result, return it by value.")]),

    (4, "const_cast()", """
<p>C++ has five cast types (<code>const_cast</code>, <code>static_cast</code>, <code>reinterpret_cast</code>,
<code>dynamic_cast</code>, <code>std::bit_cast</code>; the rest in Chapter 10). Only
<code>const_cast</code> may add or remove <code>const</code>&mdash;sometimes necessary with third-party
APIs that disagree on constness, but only when you&rsquo;re sure nothing modifies the object.
<code>std::as_const()</code> (<code>&lt;utility&gt;</code>) is the tidy way to <em>add</em> const.</p>""", []),

    (4, "Exceptions", """
<p>Exceptions handle exceptional situations (host down, divide by zero) without inventing magic return
values. A function <code>throw</code>s an exception object (e.g. <code>std::invalid_argument</code>
from <code>&lt;stdexcept&gt;</code>); a caller handles it in a <code>try</code>/<code>catch</code> block.
Catch by <code>const</code> reference and use <code>what()</code> for the message. After a throw,
execution jumps to the catch block (skipping the rest). Uncaught exceptions terminate the program;
Chapter 14 covers the finer points.</p>""", []),

    (4, "Type Aliases", """
<p><code>using IntPtr = int*;</code> introduces a synonym, not a new type&mdash;both names are
interchangeable. Their main job is taming unwieldy template types; e.g. the Standard Library&rsquo;s
<code>using string = basic_string&lt;char&gt;;</code> makes <code>std::string</code> possible.</p>""", []),

    (4, "typedefs", """
<p>The pre-C++11 way to alias: <code>typedef int* IntPtr;</code>&mdash;same semantics, reversed,
confusing syntax. Type aliases are more powerful with templates: <strong>always prefer
<code>using</code></strong>.</p>""", []),

    (4, "Type Inference", """
<p>Let the compiler compute types: <code>auto</code> and <code>decltype</code>.</p>""", []),

    (5, "The auto Keyword", """
<p><code>auto</code> deduces a variable&rsquo;s type from its initializer&mdash;golden for complicated
return types. Beware: plain <code>auto</code> strips <code>const</code> and references (making
copies!); write <code>const auto&amp;</code> to keep both, and prefer <code>auto*</code> for pointers
(where <code>const auto p</code> means <code>int* const</code>, usually not what you want). With
braces, copy list initialization <code>auto x = {1,2};</code> yields a
<code>std::initializer_list</code> and demands same-type elements, while direct initialization
<code>auto x {1};</code> deduces the element type.</p>""", []),

    (5, "The decltype Keyword", """
<p><code>decltype(expr)</code> computes an expression&rsquo;s exact type&mdash;<em>keeping</em>
reference and <code>const</code> qualifiers (unlike <code>auto</code>): a
<code>const std::string&amp;</code> stays a <code>const std::string&amp;</code>, no copy. Its power
shows in templates (Chapters 12 &amp; 26).</p>""", []),

    (4, "The Standard Library", """
<p>Don&rsquo;t reinvent: the Standard Library offers heavily tested, highly optimized classes and
algorithms (Chapters 16&ndash;24). C programmers especially should reach for
<code>std::string</code>, <code>array</code>, <code>vector</code>, <code>pair</code>, and
<code>optional</code> before writing manual C solutions&mdash;which is why the chapter already
introduced them.</p>""", []),

    (3, "Your First Bigger C++ Program", """
<p>The chapter closes with a complete, realistic program&mdash;an <strong>employee records
system</strong>&mdash;that combines classes, modules, exceptions, streams, vectors, namespaces, and
references into three parts: the <code>Employee</code> class (one person&rsquo;s record), the
<code>Database</code> class (all employees, automatic employee numbering), and a menu-driven user
interface.</p>
<p>Feature set: hire and fire employees, promote and demote them, and view all / current / former
employees.</p>""", []),

    (4, "The Employee Class", """
<p><code>Employee</code> encapsulates one employee: name, number, salary, and hired status, with
member functions to promote/demote, hire/fire, and display itself on the console. Data members are
private behind getters/setters&mdash;trivial today, but they enable bounds checking, breakpoints, and
storage changes later.</p>""", []),

    (5, "Employee.cppm", """
<p>The module interface file exports module <code>employee</code> inside the <code>Records</code>
namespace, with constants (<code>DefaultStartingSalary</code>, exported
<code>DefaultRaiseAndDemeritAmount</code>) and the class declaration: constructor from first/last
name, promote/demote (default amounts), hire/fire, <code>display()</code>, and getters/setters.
In-class initializers give new employees empty names, number <code>-1</code>, the default salary, and
<em>not hired</em> status.</p>""", []),

    (5, "Employee.cpp", """
<p>The module implementation file (<code>module employee;</code>) defines the members: the
constructor uses a constructor initializer; promote/demote route through
<code>setSalary()</code> (default arguments appear only in declarations); hire/fire flip
<code>m_hired</code>; <code>display()</code> prints the record using getters even inside the
class&mdash;good style.</p>""", []),

    (5, "EmployeeTest.cpp", """
<p>A throwaway <code>main()</code> to exercise <code>Employee</code> in isolation while developing.
The book notes that proper <em>unit tests</em> (Chapter 30) stay in the code base and run
automatically&mdash;a much better approach.</p>""", []),

    (4, "The Database Class", """
<p><code>Database</code> stores all <code>Employee</code> objects in a
<code>std::vector</code> and assigns employee numbers automatically (starting at
<code>FirstEmployeeNumber</code>, 1000). <code>addEmployee()</code> returns a reference to the new
record; overloaded <code>getEmployee()</code> retrieves by number or by name, throwing
<code>std::logic_error</code> when no match is found; <code>displayAll()</code> /
<code>displayCurrent()</code> / <code>displayFormer()</code> filter with range-based
<code>for</code> loops using <code>auto&amp;</code> to avoid copying.</p>""", []),

    (5, "Database.cppm", """
<p>Module interface for <code>database</code>: imports the <code>employee</code> module, defines
<code>FirstEmployeeNumber</code>, and declares the public API and private members
(<code>m_employees</code>, <code>m_nextEmployeeNumber</code>).</p>""", []),

    (5, "Database.cpp", """
<p>Implementations: <code>addEmployee()</code> builds an <code>Employee</code>, assigns the next
number (post-increment), hires, and <code>push_back()</code>s it, returning
<code>m_employees.back()</code>; <code>getEmployee()</code> loops and throws on failure; the display
functions loop and ask each employee to display itself when the filter matches.</p>""", []),

    (5, "DatabaseTest.cpp", """
<p>Quick smoke test: add three employees (with a fire, a salary change, a promote) and print all /
current / former views.</p>""", []),

    (4, "The User Interface", """
<p>A menu loop (<code>displayMenu()</code> + <code>switch</code>) drives hire/fire/promote and the
three listing views; <code>0</code> quits. Helpers <code>doHire</code>/<code>doFire</code>/<code>doPromote</code>
read input with <code>cin</code> and use the database; <code>doFire</code>/<code>doPromote</code>
wrap <code>getEmployee()</code> in <code>try</code>/<code>catch</code> and report
<code>logic_error</code>s (e.g. &ldquo;No employee found.&rdquo;) gracefully. The UI trusts the user
to type numbers&mdash;robust input validation is promised in Chapter 13.</p>""", []),

    (4, "Evaluating the Program", """
<p>The program deliberately doesn&rsquo;t expose every <code>Database</code>/<code>Employee</code>
capability&mdash;extending the UI and adding features is the suggested practice. When something is
unclear, reread the matching section and <em>play</em> with the code (e.g. write a tiny
<code>main()</code> around the conditional operator).</p>""", []),

    (3, "Summary", """
<p>This crash course lays the foundation for professional C++: core syntax, modern Standard Library
basics (<code>string</code>, <code>array</code>, <code>vector</code>, <code>pair</code>,
<code>optional</code>), OOP fundamentals, references vs. pointers, <code>const</code>, exceptions, and
type inference&mdash;capped by a complete multi-class program. Keep this chapter as a reference as
you dive deeper in the rest of the book. Next up: Chapter 2, strings and string views.</p>""", []),

    (3, "Exercises", """
<p>Seven hands-on exercises (solutions in the book&rsquo;s code download at
<code>wiley.com/go/proc++6e</code>&mdash;try solving them yourself first!):</p>
<ol class="exercises">
<li>Move the <code>Employee</code> struct into an <code>HR</code> namespace (fix up <code>main()</code>)
and use designated initializers.</li>
<li>Add an enumeration <code>title</code> (Manager / Senior Engineer / Engineer) to
<code>Employee</code>&mdash;which kind of enumeration and why? Print it human-readably with
<code>switch</code>.</li>
<li>Store three <code>Employee</code> instances in an <code>std::array</code> and print them with a
range-based for loop.</li>
<li>Same with an <code>std::vector</code> and <code>push_back()</code>.</li>
<li>Replace the first/last initials with full first/last name strings.</li>
<li>Make the <code>AirlineTicket</code> class use references wherever possible and be const-correct.</li>
<li>Add an optional frequent-flyer number to <code>AirlineTicket</code>&mdash;what is the best way to
represent that optional member? Add a setter/getter and test.</li>
</ol>""", []),
]

# figure placements: section title -> list of (image file, caption, credit)
FIGURES = {
    "C-Style Arrays": [("work/ch1/images/figure_1_1.png",
                        "Figure 1.1: A two-dimensional array visualized as a tic-tac-toe board, with the index pair of each square.")],
    "The Stack and the Free Store": [("work/ch1/images/figure_1_2.png",
                        "Figure 1.2: The stack during execution of foo(), called from main(). Each function call adds a stack frame; foo() has declared two integer values.")],
    "Dynamically Allocated Arrays": [("work/ch1/images/figure_1_3.png",
                        "Figure 1.3: The pointer variable myVariableSizedArray lives on the stack, while the dynamically allocated array it points to lives on the free store.")],
}
