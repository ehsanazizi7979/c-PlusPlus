# -*- coding: utf-8 -*-
"""Summary content for Chapter 11 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 11, &ldquo;Modules, Header Files, and Miscellaneous
Topics&rdquo;</strong> (pages 473&ndash;502) &mdash; the machinery that organizes code into
reusable components and the legacy mechanisms it replaced. The chapter details C++20
<strong>modules</strong> (interface/implementation files, visibility vs. reachability, submodules,
partitions, private module fragments, header units), then the old world: preprocessor directives
and the dangers of macros, linkage and the one definition rule, header-file hazards (duplicate
definitions, circular dependencies), feature-test macros, the many hats of the <code>static</code>
keyword, and C-style variable-length argument lists &mdash; included so you can read legacy code,
not write more of it.</p>
<ul class="chapter-bullets">
<li>Authoring and consuming modules; unmodularizing for older compilers</li>
<li>Preprocessor directives, macros, and why to avoid both in new code</li>
<li>Linkage types, the one definition rule, and header-file pitfalls</li>
<li>Feature-test macros; the static and extern keywords</li>
<li>C-style variable-length argument lists (and why not to use them)</li>
</ul>
"""

SECTIONS = [
    (3, "Modules", """
<p>Before C++20, header files provided interfaces to reusable code &mdash; with well-known
problems: multiple-include hazards, include-order sensitivity, and recompiling tens of thousands
of lines (<code>&lt;iostream&gt;</code> alone) in every translation unit that includes them.
Modules solve all of it: import order doesn&rsquo;t matter, modules compile once to a binary
format reused by every importer, incremental builds improve (changing a function
<em>implementation</em> in an interface file doesn&rsquo;t recompile users), and modules are
self-isolating from macros in both directions. If your compiler supports modules, new code
should use them to structure logically separated building blocks; legacy headers still matter
until the ecosystem fully transitions.</p>
""", [('Note', "<p>With all the discussed benefits, if your compiler supports modules, newly "
     "written code should use modules to structure code into building blocks that are logically "
     "separated. How to compile modules is compiler dependent &mdash; consult your compiler's "
     "documentation.</p>")]),
    (4, "Unmodularizing Code", """
<p>For compilers without full module support, the book&rsquo;s modular examples can be
converted back: rename <code>.cppm</code> to <code>.h</code>, add <code>#pragma once</code>,
drop <code>export module xyz;</code>, replace <code>module xyz;</code> and all
<code>import</code>/<code>export import</code> with <code>#include</code> directives (an
<code>import std;</code> becomes the individual Standard Library headers &mdash; see Appendix C),
remove <code>export</code> keywords and the <code>module;</code> global module fragment, and add
<code>inline</code> to any function or variable definitions that end up in headers.</p>
""", []),
    (4, "Standard Named Modules", """
<p>Importing the <code>std</code> named module gives the entire C++ Standard Library, including
all C functionality (e.g. from <code>&lt;cstddef&gt;</code>). Individual importable headers
(<code>import &lt;vector&gt;;</code>) and the classic <code>#include</code> style are discussed
below; C++23 is the first standard that formally describes the <code>std</code> module.</p>
""", []),
    (4, "Module Interface Files", """
<p>A module interface file (conventionally <code>.cppm</code>) starts with the module
declaration <code>export module person;</code> and exports declarations &mdash; functions,
classes, namespaces, aliases &mdash; with the <code>export</code> keyword. Exporting a
namespace (<code>export namespace DataModel { ... }</code>) exports everything inside it. A
consumed module&rsquo;s entities are used with <code>import person;</code>. Module names may
contain dots (<code>mycompany.datamodel.core</code>); the interface file is compiled once and
every importer reuses the compiled artifact.</p>
""", []),
    (4, "Module Implementation Files", """
<p>Implementations go in module implementation files (conventionally <code>.cpp</code>) that
declare <code>module person;</code> <em>without</em> <code>export</code>. An implementation
file is part of its module: it sees the interface&rsquo;s imports implicitly and can define the
exported functions. Implementation files cannot export anything &mdash; only module interface
files can. A separate <code>test.cpp</code> with <code>import person;</code> is <em>not</em> part
of the module.</p>
""", []),
    (4, "Splitting Interface from Implementation", """
<p>Keep interfaces (signatures) in the interface file and definitions in implementation files:
changing an implementation then recompiles only the module itself, not its users &mdash; a big
incremental-build win. Exceptions: functions marked <code>inline</code> and template definitions
must live in the interface; member functions defined inside class definitions are implicitly
inline. Implementations may stay in the interface as long as they don&rsquo;t obscure the
interface.</p>
""", []),
    (4, "Visibility vs. Reachability", """
<p>Importing <code>person</code> does not make <code>std::string</code> <em>visible</em> in the
importer (its <code>import std;</code> doesn&rsquo;t propagate) &mdash; naming
<code>std::string</code> directly fails. But std entities are <em>reachable</em>: member
functions of reachable classes become visible automatically, so <code>auto</code>-deduced
results and calls like <code>person.getLastName().length()</code> work fine. To spell the type
name yourself, import <code>std</code> or <code>&lt;string&gt;</code> explicitly.</p>
""", []),
    (4, "Submodules", """
<p>Dots in module names let you structure a hierarchy of submodules &mdash; e.g.
<code>datamodel.person</code> and <code>datamodel.address</code> exported from a
<code>datamodel</code> aggregator. The structuring is visible to users, who can
<code>import datamodel.person;</code> selectively or <code>import datamodel;</code> for the
whole thing. Compile each submodule file separately.</p>
""", []),
    (4, "Module Partitions", """
<p>Partitions split a module <em>internally</em> &mdash; invisible to users. A partition is
declared with a colon (<code>export module datamodel:person;</code>) in a module interface
partition file; every interface partition must ultimately be exported by the primary module
interface file (<code>export module datamodel;</code>). Caveats: only one file may carry a given
partition name &mdash; implementations for a partition&rsquo;s declarations go in an
implementation file for the whole module (<code>module datamodel;</code>, not
<code>module datamodel:address;</code>).</p>
""", [('Warning', "<p>Multiple files cannot have the same partition name. Implementations for "
     "declarations in a module interface partition file cannot go in an implementation file with "
     "the same partition name &mdash; put them in a module implementation file for the module "
     "instead.</p>")]),
    (5, "Implementation Partitions", """
<p>A partition can also be declared in an ordinary <code>.cpp</code> &mdash; an
<em>implementation (internal) partition</em> such as <code>module math:details;</code>. It
cannot be exported; it is the place for helper functions shared by the module&rsquo;s other
implementation files, which pull them in with <code>import :details;</code>. Use one only when
several files need the helpers.</p>
""", []),
    (4, "Private Module Fragment", """
<p>The primary interface file may end with a <em>private module fragment</em>:
<code>module :private;</code> &mdash; everything after it belongs to the module but is not
exported and not visible to consumers. This achieves the pimpl separation of Chapter 9 inside a
single file: the exported <code>Adder</code> class holds a pointer to an implementation class
defined (and destroyed) only in the private fragment. Consumers that try to use the
implementation directly get a compile error.</p>
""", []),
    (4, "Header Units", """
<p>For legacy headers, C++20 offers <em>header units</em>: <code>import &quot;person.h&quot;;</code>
(or <code>import &lt;vector&gt;;</code>) imports a header as a single compiled unit &mdash; no
include-order or multiple-include problems. Relative and absolute paths both work; conversion of
a header to a header unit is compiler-specific.</p>
""", []),
    (4, "Importable Standard Library Headers", """
<p>All Standard Library headers are importable (<code>import &lt;vector&gt;;</code>), and
<code>import std;</code> brings the whole library as the <code>std</code> named module. To mix
macros (which <code>import std;</code> does not export) with modules, a <em>global module
fragment</em> &mdash; <code>module;</code> at the very top of the file &mdash; can hold
<code>#include</code> directives before the module declaration.</p>
""", []),
    (3, "Preprocessor Directives", """
<p>Before the compiler proper runs, the preprocessor handles directives &mdash; text insertion,
macro substitution, and conditional compilation. The book&rsquo;s reference table of the most
common directives:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Preprocessor directive</th><th>Functionality</th><th>Common uses</th></tr>
<tr><td><code>#include [file]</code></td><td>The contents of the file with name [file] is
inserted into the code at the location of the directive.</td><td>Almost always used to include
header files so that code can make use of functionality defined elsewhere.</td></tr>
<tr><td><code>#define [id] [value]</code></td><td>Every occurrence of the identifier [id] is
replaced with [value].</td><td>Often used in C to define a constant value or a macro. C++
provides better mechanisms for constants and most types of macros. Macros can be dangerous, so
use them cautiously.</td></tr>
<tr><td><code>#undef [id]</code></td><td>Undefines the identifier [id] previously defined using
<code>#define</code>.</td><td>Used if a defined identifier is only required within a limited
scope of the code.</td></tr>
<tr><td><code>#if [expression]</code> <code>#elif [expression]</code> <code>#else</code>
<code>#endif</code></td><td>Conditionally include a block of code based on the result of a given
expression.</td><td>Often used to provide specific code for specific platforms.</td></tr>
<tr><td><code>#ifdef [id]</code> <code>#endif</code><br><code>#ifndef [id]</code>
<code>#endif</code></td><td>Conditionally include code based on whether the specified identifier
has been defined with <code>#define</code>. <code>#ifdef [id]</code> is equivalent to
<code>#if defined(id)</code> and <code>#ifndef [id]</code> is equivalent to
<code>#if !defined(id)</code>.</td><td>Used most frequently to protect against circular includes.
Each header file starts with an <code>#ifndef</code> checking the absence of an identifier,
followed by a <code>#define</code> directive to define that identifier. The header file ends
with an <code>#endif</code>. This prevents the file from being included multiple times.</td></tr>
<tr><td><code>#elifdef [id]</code> <code>#elifndef [id]</code></td><td><code>#elifdef [id]</code>
is equivalent to <code>#elif defined(id)</code> and <code>#elifndef [id]</code> is equivalent to
<code>#elif !defined(id)</code>.</td><td>Shorthand notations for other functionality.</td></tr>
<tr><td><code>#pragma [xyz]</code></td><td>Controls compiler-specific behavior. [xyz] is
compiler dependent. Most compilers support <code>once</code> to prevent a header file from being
included multiple times.</td><td>See the Header Files section later in this chapter for an
example.</td></tr>
<tr><td><code>#error [message]</code></td><td>Causes the compilation to stop with the given
message.</td><td>Can be used to stop the compilation if the user tries to compile code on an
unsupported platform.</td></tr>
<tr><td><code>#warning [message]</code></td><td>Causes the compiler to emit the given message as
a warning, but compilation continues.</td><td>Used to display a warning to the user without
affecting the compilation result.</td></tr>
</table>
""")]),
    (4, "Preprocessor Macros", """
<p>Macros like <code>#define SQUARE(x) ((x) * (x))</code> are C remnants resembling inline
functions &mdash; but with no type checking and dumb textual substitution: without protective
parentheses, <code>SQUARE(2 + 3)</code> expands to <code>(2 + 3 * 2 + 3)</code> = 11, not 25.
Arguments are substituted textually, so
<code>SQUARE(veryExpensiveFunctionCallToComputeNumber())</code> calls the function twice. Macros
also break debuggers (the code you write isn&rsquo;t the code compiled). Avoid them entirely in
favor of inline functions &mdash; they are shown only because legacy code still uses them.</p>
""", [('Warning', "<p>Macros are not type-checked, evaluate arguments textually (double "
     "evaluation!), and hide the real code from debuggers. Prefer inline functions or "
     "constexpr.</p>")]),
    (3, "Linkage", """
<p>Compilation pipeline: the preprocessor produces translation units, each compiled to an object
file with unresolved references, and the linker joins everything into the executable. Every name
has one of four linkages: <strong>no linkage</strong> (only its own scope), <strong>external
linkage</strong> (any translation unit), <strong>internal linkage</strong> a.k.a. static linkage
(current translation unit only), and <strong>module linkage</strong> (any translation unit of the
same module). Linkage decides where a name can be defined and accessed.</p>
""", []),
    (4, "Internal Linkage", """
<p>Functions and globals default to external linkage &mdash; <code>main()</code> can call
<code>f()</code> defined in another file. Wrapping a definition in an anonymous namespace (or
marking it <code>static</code>) gives it internal linkage: the name exists only in its own
translation unit, and other files&rsquo; <code>f()</code> calls fail to link. In modules,
non-exported entities automatically have module linkage &mdash; multiple modules can hold
private entities with the same name without conflict.</p>
""", []),
    (4, "The extern Keyword", """
<p><code>extern</code> grants external linkage (e.g. to <code>const</code>s and typedefs, which
default to internal) &mdash; but mostly it <em>declares</em> without defining: the compiler
allocates no space until a separate definition exists (<code>extern int x;</code> then
<code>int x { 3 };</code>). Initializing in the <code>extern</code> statement makes it a
definition. The real use is referencing a global from another source file:
<code>extern int x;</code> in the consuming file.</p>
""", []),
    (3, "Header Files", """
<p>Headers (<code>.h</code>) predate modules as the interface mechanism: declarations and class
definitions go in headers, definitions in <code>.cpp</code> files. All definitions are
declarations, but not vice versa. This book uses modules throughout, but legacy bases are full
of headers &mdash; so the tricky parts (ODR, duplicate definitions, circular dependencies,
<code>__has_include</code>) are worth knowing.</p>
""", []),
    (4, "One Definition Rule (ODR)", """
<p>A translation unit may contain exactly one definition of each variable, function, class,
enum, concept, or template; the whole program may contain exactly one definition of non-inline
functions and variables. Headers make ODR violations easy (the same header included twice);
modules make them hard &mdash; non-exported entities have module linkage, so several modules can
define same-named private entities safely.</p>
""", []),
    (4, "Duplicate Definitions", """
<p>If <code>A.h</code> and <code>B.h</code> both include <code>Logger.h</code>, a file
including both gets two <code>Logger</code> definitions. Fix: <em>include guards</em> &mdash;
<code>#ifndef LOGGER_H / #define LOGGER_H / ... / #endif</code> &mdash; or the simpler
<code>#pragma once</code> at the top of the header. Both prevent only multiple inclusions within
one translation unit, not across translation units.</p>
""", []),
    (4, "Circular Dependencies", """
<p>When two headers need each other, <em>forward declarations</em> break the cycle: declare
<code>class Logger;</code> without its header. You may hold pointers and references to, declare
functions returning by value, and take by-value parameters of forward-declared classes &mdash;
but any code that <em>uses</em> the class must include its real header where the definition is
complete.</p>
""", []),
    (4, "Querying Existence of Headers", """
<p><code>#if __has_include(&lt;optional&gt;)</code> tests at preprocessing time whether a header
exists &mdash; useful for writing code that adapts to optional library facilities or platform
differences.</p>
""", []),
    (4, "Module Import Declarations", """
<p><code>import</code> and <code>export import</code> declarations name modules (or header
units) whose exported entities become usable; they may appear in namespace scope too. An
<code>export import</code> in an interface file re-exports the imported module to your
consumers &mdash; as the <code>spreadsheet</code> module did for <code>spreadsheet_cell</code>
in Chapter 9.</p>
""", []),
    (3, "Feature-Test Macros for Core Language Features", """
<p>Compilers expose feature-test macros &mdash; all starting with <code>__cpp_</code> or
<code>__has_cpp_</code> &mdash; so code can detect which core language features exist. The macro
value is the <code>YYYYMM</code> date the feature was added or updated
(<code>__cpp_binary_literals</code> is <code>201304</code>; <code>__has_cpp_attribute(nodiscard)</code>
may be <code>201603</code> or <code>201907</code> when the reason-string form arrived). Examples
from the book&rsquo;s list:</p>
<ul class="chapter-bullets">
<li><code>__cpp_range_based_for</code></li>
<li><code>__cpp_binary_literals</code></li>
<li><code>__cpp_char8_t</code></li>
<li><code>__cpp_generic_lambdas</code></li>
<li><code>__cpp_consteval</code></li>
<li><code>__cpp_coroutines</code></li>
<li><code>__has_cpp_attribute([attribute_name])</code></li>
</ul>
<p>These core-language macros are always available (no header needed); see a full C++ reference
for the complete list.</p>
""", []),
    (3, "The Static Keyword", """
<p><code>static</code> wears several unrelated hats &mdash; a historical attempt to avoid new
keywords: internal linkage (this chapter), class-level data members and member functions, and
function-scope variables that survive their scope.</p>
""", []),
    (4, "static Data Members and Member Functions", """
<p>Recap of Chapter 9: <code>static</code> data members live once per class (not per object);
<code>static</code> member functions run without an object &mdash; no <code>this</code> pointer,
and they cannot be <code>const</code>.</p>
""", []),
    (4, "static Variables in Functions", """
<p>A function-local <code>static</code> variable persists between calls &mdash; like a global
visible only inside the function. A classic use is remembering one-time initialization inside
<code>performTask()</code>. But they hide state and are easy to get wrong (the naive pattern has
a data race in multithreaded code); prefer keeping state in an object&rsquo;s constructor.
Legitimate uses remain, like the Meyers singleton (Chapter 33).</p>
""", [('Note', "<p>Avoid using stand-alone static variables. Maintain state within an object "
     "instead. The naive <code>performTask()</code> initialization flag is not thread-safe; "
     "multithreading is covered in Chapter 27.</p>")]),
    (4, "Order of Initialization of Nonlocal Variables", """
<p>All global and static variables are initialized before <code>main()</code>; within one source
file, in order of appearance (<code>Demo::x</code> before <code>y</code> in the book&rsquo;s
example). Across source files the order is <em>undefined</em> &mdash; dangerous when one global
object&rsquo;s constructor assumes another global is already constructed. Keep globals
independent or initialize them lazily.</p>
""", []),
    (4, "Order of Destruction of Nonlocal Variables", """
<p>Nonlocal variables are destroyed in reverse order of initialization &mdash; and since
cross-file initialization order is undefined, so is cross-file destruction order. A destructor
must not rely on globals from other files still being alive.</p>
""", []),
    (3, "C-Style Variable-Length Argument Lists", """
<p>Legacy C code offers <code>printf()</code>-style variadic functions: one typed, named
parameter followed by <code>...</code>. The book&rsquo;s <code>debugOut()</code> example prints
to <code>stderr</code> when a debug flag is set, using <code>va_list</code>,
<code>va_start(ap, str)</code> (second argument = rightmost named parameter), a
<code>vfprintf()</code> call, and mandatory <code>va_end()</code>. Note the macros
(<code>&lt;cstdarg&gt;</code>, <code>stderr</code> from <code>&lt;cstdio&gt;</code>) need
explicit <code>#include</code>s &mdash; <code>import std;</code> exports no macros. In new code,
use variadic templates (Chapter 26) instead.</p>
""", []),
    (4, "Accessing the Arguments", """
<p><code>va_arg(ap, type)</code> fetches arguments one by one &mdash; but nothing tells you
where the list ends: the caller must supply a count (the book&rsquo;s <code>printInts(unsigned
num, ...)</code>) or a sentinel like a trailing <code>nullptr</code>. Every scheme is burdensome
and error-prone for both caller and callee.</p>
""", []),
    (4, "Why You Shouldn't Use C-Style Variable-Length Argument Lists", """
<p>The risks, visible in <code>printInts()</code> itself: you don&rsquo;t know the number of
arguments (you must trust the caller&rsquo;s count or matching format specifiers), and you
don&rsquo;t know the types (<code>va_arg</code> interprets memory by a type you declare &mdash;
mismatch is undefined behavior). There is no compile-time checking at all. That is why C++
invented variadic templates.</p>
""", []),
    (3, "Summary", """
<p>The chapter detailed authoring and consuming modules (and migrating to and from them), the
tricky parts of old-style headers (ODR, duplicate definitions, circular dependencies),
preprocessor directives and macros, linkage, feature-test macros, and the various
<code>static</code>/<code>extern</code> uses &mdash; finishing with C-style variable-length
argument lists. Both preprocessor directives and C-style varargs are important to
<em>understand</em> for legacy code, and to <em>avoid</em> in new code. Next: templates and
generic code.</p>
""", []),
    (3, "Exercises", """
<p>Five exercises build a <code>simulator</code> module incrementally: (1) a single-file module
with <code>CarSimulator</code> and <code>BikeSimulator</code> in a <code>Simulator</code>
namespace; (2) split it into a primary interface plus two implementation files; (3) restructure
with <code>simulator:car</code> and <code>simulator:bike</code> module interface partitions;
(4) add an <code>internals</code> implementation partition with a
<code>convertMilesToKm()</code> helper used by <code>setOdometer()</code> &mdash; while
<code>main()</code> cannot call it; (5) write preprocessor conditionals that warn, ignore, or
<code>#error</code> based on a macro value 0/1/other.</p>
""", []),
]

FIGURES = {}
