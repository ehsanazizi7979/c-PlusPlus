# -*- coding: utf-8 -*-
"""Summary content for Chapter 14 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 14, &ldquo;Handling Errors&rdquo;</strong>
(pages 585&ndash;628) &mdash; C++ exceptions done right. From why exceptions beat ad-hoc
return codes (and <code>errno</code>, and <code>setjmp()/longjmp()</code>) to the full
mechanics: throwing, catching by reference-to-const, matching, catch-alls, uncaught
exceptions and <code>set_terminate()</code>, the <code>noexcept</code> family. Exceptions
become polymorphic through the standard hierarchy (Figure 14.3) and your own exception
classes &mdash; which can embed the exact <code>source_location</code> and even the full
C++23 stack trace at the throw point. The chapter closes with the classic hard cases
&mdash; allocation failures, constructors (no destructor runs!), function-try-blocks,
destructors &mdash; and the four exception-safety guarantees.</p>
<ul class="chapter-bullets">
<li>Errors and exceptions: why exceptions, the recommendation</li>
<li>Exception mechanics: throw/catch, types, matching, noexcept, terminate</li>
<li>Polymorphism: standard hierarchy, custom exception classes, nested exceptions</li>
<li>Rethrowing, stack unwinding and cleanup (smart pointers!)</li>
<li>source_location and the C++23 stack trace library</li>
<li>Memory allocation errors, constructors, function-try-blocks, destructors</li>
</ul>
"""

SECTIONS = [
    (3, "Errors and Exceptions", """
<p>Every program faces exceptional situations &mdash; files that won&rsquo;t open, dead
networks, bad input. C provides return codes and <code>errno</code>; Java enforces
exceptions; C++ offers exceptions as language support without requiring them &mdash; though
you can&rsquo;t ignore them: <code>new</code> and much of the Standard Library throw by
default.</p>
""", []),
    (4, "What Are Exceptions, Anyway?", """
<p>An exception lets code notify other code of an error <em>without following the normal
control flow</em>: the thrower <strong>throws</strong>, the handler <strong>catches</strong>,
possibly several calls up the stack (the outfielder throwing the baseball to the nearest
infielder). Figures 14.1 and 14.2 show the mechanism on a three-frame stack: <code>C()</code>
throws inside a call chain <code>A() &rarr; B() &rarr; C()</code>; the handler in
<code>A()</code> catches and the frames of <code>C()</code> and <code>B()</code> are
removed.</p>
""", []),
    (4, "Why Exceptions in C++ Are a Good Thing", """
<p>C-style error handling &mdash; integer return codes plus the thread-local
<code>errno</code> macro &mdash; is used inconsistently (0/-1 + errno, or 0/nonzero, or
0-for-failure&hellip;; the Solaris <code>sem_init()</code>/<code>sema_init()</code> pair
even disagrees between sibling libraries). A function can return only one value, so
value-plus-error needs <code>pair</code>/<code>tuple</code>, C++23&rsquo;s
<code>std::expected</code> (Chapter 24), a custom struct, or out-parameters &mdash; and
callers forget to check. <code>setjmp()/longjmp()</code> bypasses scoped destructors and
must be avoided entirely.</p>
<p>Exceptions are easier, more consistent, and safer: they <strong>cannot be
ignored</strong> (an uncaught exception terminates the program; <code>[[nodiscard]]</code>
is not foolproof), they carry <strong>arbitrary information</strong>, and they
<strong>skip call-stack levels</strong> &mdash; no manual propagation through intermediate
functions. Modern compilers make the non-throwing path as fast as (or faster than)
return-code checking. But exceptions must not be used for normal control flow &mdash; only
for genuinely exceptional events.</p>
""", []),
    (4, "Recommendation", """
<p>The author recommends exceptions: their structure and formalization outweigh the
drawbacks &mdash; and the Standard Library, Boost, and other popular libraries throw
them, so you must handle them regardless.</p>
""", []),
    (3, "Exception Mechanics", """
<p>The running example: <code>readIntegerFile()</code>, which opens a file and reads
integers into a <code>vector</code> &mdash; with zero error handling. The
<code>while (inputStream &gt;&gt; temp)</code> loop quietly stops at end-of-file
<em>or</em> error (the <code>fail</code> bit), the perfect place to start.</p>
""", []),
    (4, "Throwing and Catching Exceptions", """
<p>Two halves: a <code>try</code>/<code>catch</code> construct and a <code>throw</code>
statement (often deep inside a library). If nothing throws, the catch blocks are skipped;
if something throws, control jumps immediately to the matching catch (skipping the rest of
the function), and after the handler, execution continues with the code following the
try/catch unless the handler transfers control. The canonical first example:
<code>safeDivide()</code> throws <code>invalid_argument { &quot;Divide by zero&quot; }</code>
and <code>main()</code> catches it by <code>const invalid_argument&amp;</code> and prints
<code>e.what()</code>. Standard exceptions live in <code>&lt;stdexcept&gt;</code>/
<code>&lt;exception&gt;</code> and all support <code>what()</code> (UTF-8 strings work
despite the <code>const char*</code> return).</p>
""", [('Note', "<p>Always document the possible exceptions a function can throw in its code "
     "documentation, because users of the function need to know which exceptions might get "
     "thrown so they can properly handle them.</p>")]),
    (4, "Exception Types", """
<p>You can throw <em>any</em> type &mdash; <code>throw 5;</code> with
<code>catch (int e)</code>, or a <code>const char*</code> message. But prefer objects:
their class name conveys information, and they can store rich data (message strings and
more).</p>
""", [('Note', "<p>You should generally throw objects rather than other data types as "
     "exceptions: objects convey information by their class name, and objects can store all "
     "kinds of information, including strings that describe the exception.</p>")]),
    (4, "Catching Exception Objects as Reference-to-Const", """
<p>Catch clauses may take by value, by reference, or by reference-to-const &mdash; and
pointers work if pointers are thrown. The rule:</p>
""", [('Note', "<p>Always throw objects as exceptions, and always catch exception objects "
     "as reference-to-const! This avoids object slicing (Chapter 10), which could happen "
     "when you catch by value; capturing by reference-to-non-const is not recommended "
     "either, as caught exceptions are normally never modified.</p>")]),
    (4, "Throwing and Catching Multiple Exceptions", """
<p><code>readIntegerFile()</code> grown up: throw <code>runtime_error</code> (a descriptive
string) for both open and read failures &mdash; caught by a single
<code>catch (const exception&amp;)</code> &mdash; or throw distinct types
(<code>invalid_argument</code> for open, <code>runtime_error</code> for read) matched by
separate catch clauses. The compiler matches in <strong>syntactic order</strong>: the first
matching handler wins. <code>const</code> in the catch type never affects matching.
<code>catch (...)</code> is the wildcard catch-all &mdash; no details about the exception,
but useful to log and <strong>rethrow</strong> with a bare <code>throw;</code>, or for
poorly documented code. With full knowledge of the thrown set, explicit typed handlers beat
a catch-all.</p>
""", []),
    (4, "Uncaught Exceptions", """
<p>Conceptually, the runtime wraps your <code>main()</code> in a catch-all; an uncaught
exception calls <code>terminate()</code> (which calls <code>abort()</code>) and kills the
program. <code>set_terminate()</code> installs a custom <code>terminate_handler</code>
&mdash; but the handler must still end the process (<code>abort()</code> or
<code>_Exit()</code>; <code>exit()</code> is discouraged) &mdash; destructors of locals
won&rsquo;t run. Professional code uses the handler to write a crash dump (call stack,
locals) before dying. Still: catch and handle each exception individually whenever
possible.</p>
""", [('Warning', "<p>You should catch and handle all exceptions thrown in your programs, "
     "as far as possible.</p>")]),
    (4, "noexcept Specifier", """
<p><code>noexcept</code> promises a function throws nothing &mdash; if it throws anyway,
<code>terminate()</code> is called. An override may add <code>noexcept</code> even when the
base virtual isn&rsquo;t (not the reverse).</p>
""", []),
    (4, "noexcept(expression) Specifier", """
<p><code>noexcept(expr)</code> marks a function noexcept iff <code>expr</code> is true;
<code>noexcept</code> &equiv; <code>noexcept(true)</code>;
<code>noexcept(false)</code> (the default) permits throwing.</p>
""", []),
    (4, "noexcept(expression) Operator", """
<p>The <code>noexcept(expr)</code> <em>operator</em> returns at compile time whether an
expression is noexcept &mdash; e.g. <code>f3()</code> marked
<code>noexcept(noexcept(f1()))</code> is noexcept because <code>f1()</code> is; the demo
prints <code>true false true false</code> for <code>f1..f4</code>.</p>
""", []),
    (4, "Throw Lists", """
<p>Old-style dynamic exception specifications (<code>throw(A, B)</code>) are dead:
deprecated in C++11, removed in C++17 (only <code>noexcept</code> and the
<code>throw()</code> alias survived); <code>throw()</code> itself was removed in C++20.
Only <code>noexcept</code> remains.</p>
""", [('Warning', "<p>C++11 has deprecated, and C++17 has removed support for exception "
     "specifications, apart from <code>noexcept</code> and <code>throw()</code>. The latter "
     "was equivalent to <code>noexcept</code>. Since C++20, support for "
     "<code>throw()</code> has been removed as well.</p>")]),
    (3, "Exceptions and Polymorphism", """
<p>Exception classes work best as a hierarchy, so catch clauses can be polymorphic.</p>
""", []),
    (4, "The Standard Exception Hierarchy", """
<p>All Standard Library exceptions derive (directly or indirectly) from
<code>std::exception</code> (<code>&lt;exception&gt;</code>); everything in the hierarchy
provides <code>what()</code>. The two big branches are <code>logic_error</code> and
<code>runtime_error</code> (<code>&lt;stdexcept&gt;</code>) with their derived types, plus
the special-purpose classes (<code>bad_alloc</code>, <code>bad_cast</code>,
<code>bad_any_cast</code>, <code>ios_base::failure</code>,
<code>filesystem::filesystem_error</code>, <code>chrono</code> exceptions, and more).
Some classes (e.g. <code>runtime_error</code>, <code>invalid_argument</code>) require the
<code>what()</code> string in the constructor &mdash; <code>format()</code> builds
filename-embedding messages.</p>
""", []),
    (4, "Catching Exceptions in a Class Hierarchy", """
<p>Because <code>invalid_argument</code> and <code>runtime_error</code> derive from
<code>exception</code>, one <code>catch (const exception&amp;)</code> can replace both
&mdash; the higher in the hierarchy, the less specific the handling. Catch at the most
specific level possible, and order catch clauses <strong>most restrictive first</strong>:
the first syntactic match wins, so a leading <code>catch (const exception&amp;)</code>
swallows everything and shadows later handlers (some compilers warn).</p>
""", [('Warning', "<p>When you catch exceptions polymorphically, make sure to catch them by "
     "reference! If you catch exceptions by value, you can encounter slicing, in which case "
     "you lose information from the object.</p>")]),
    (4, "Writing Your Own Exception Classes", """
<p>Roll your own for meaningful names and extra data &mdash; and always inherit (directly
or indirectly) from <code>std::exception</code>. The chapter builds a
<code>FileError</code> base (stores the filename, exposes <code>getFilename()</code>,
lets derived classes <code>setMessage()</code>, overrides <code>what()</code>) with
<code>FileOpenError</code> and <code>FileReadError</code> (adds the failing line number)
&mdash; thrown by a line-tracking <code>readIntegerFile()</code> and caught in one
polymorphic <code>catch (const FileError&amp;)</code>. Caveats: thrown objects are
<em>always</em> moved or copied at least once &mdash; exception classes must be
copyable/moveable (Rule of Five if they own memory); catching by reference avoids further
copies.</p>
""", [('Warning', "<p>Objects thrown as exceptions are always moved or copied at least "
     "once.</p>")]),
    (4, "Nested Exceptions", """
<p>When handling one exception triggers another, throwing the second would lose the first.
<code>std::throw_with_nested()</code> wraps the currently-handled exception inside a new
one (an unnamed compiler-generated type deriving from both the thrown class and
<code>std::nested_exception</code> &mdash; multiple inheritance again). The nested
<code>exception_ptr</code> is captured via <code>current_exception()</code>. The handler
retrieves it with <code>dynamic_cast&lt;const nested_exception*&gt;</code> +
<code>rethrow_nested()</code>, or directly with the helper
<code>std::rethrow_if_nested()</code>. Also useful to translate third-party exception types
into your own. All of these live in <code>&lt;exception&gt;</code>.</p>
""", []),
    (3, "Rethrowing Exceptions", """
<p>A bare <code>throw;</code> rethrows the current exception <em>without copying</em> &mdash;
the canonical pattern for &ldquo;log and pass on.&rdquo; The pitfall:
<code>throw e;</code> copy-constructs from the named object and <strong>slices</strong>
&mdash; a caught <code>invalid_argument</code> re-emerges as a plain
<code>exception</code>, so the derived-type handler in <code>main()</code> no longer
matches.</p>
""", [('Warning', "<p>Always use <code>throw;</code> to rethrow an exception. Never do "
     "something like <code>throw e;</code> to rethrow a caught exception "
     "<code>e</code>!</p>")]),
    (3, "Stack Unwinding and Cleanup", """
<p>When an exception propagates to a handler, intermediate stack frames are
<strong>unwound</strong>: local destructors run, the remaining code in each function is
skipped. Pointers are <em>not</em> freed &mdash; the <code>funcOne()</code>/<code>funcTwo()</code>
example leaks <code>*str2</code> (while the local <code>ifstream</code> and
<code>string</code> clean up correctly). Never mix C-style
<code>new</code>/<code>delete</code> bookkeeping with exceptions; prefer stack
allocations, or:</p>
""", [('Warning', "<p>Careless exception handling can lead to memory and resource "
     "leaks.</p>")]),
    (4, "Use Smart Pointers", """
<p>If dynamic allocation is unavoidable, wrap it: <code>auto str2 {
make_unique&lt;string&gt;(&quot;hello&quot;) }</code> is deleted automatically on normal
exit <em>and</em> on unwind. RAII objects (Chapter 32) free their resource in the
destructor &mdash; no remembering required.</p>
""", []),
    (4, "Catch, Cleanup, and Rethrow", """
<p>Alternatively wrap the call in <code>try { ... } catch (...) { delete str2; throw; }</code>
&mdash; clean up, then rethrow with bare <code>throw;</code>. It works but duplicates the
cleanup code (the normal path needs the same <code>delete</code>) and is error-prone; the
preferred order is stack allocation &rarr; smart pointers/RAII &rarr; this technique.</p>
""", [('Warning', "<p>The preferred solution is to use stack-based allocation, or, if not "
     "possible, to use smart pointers or other RAII classes instead of the catch, cleanup, "
     "and rethrow technique.</p>")]),
    (3, "Source Location", """
<p>Before C++20, source positions came from preprocessor macros; since C++20,
<code>std::source_location</code> (<code>&lt;source_location&gt;</code>) provides them
properly, created at any point via the static <code>current()</code>:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Macro</th><th>Description</th></tr>
<tr><td><code>__FILE__</code></td><td>Replaced with the current source code filename</td></tr>
<tr><td><code>__LINE__</code></td><td>Replaced with the current line number in the source code</td></tr>
</table>
<table class="booktable">
<tr><th>Accessor</th><th>Description</th></tr>
<tr><td><code>file_name()</code></td><td>Contains the current source code filename</td></tr>
<tr><td><code>function_name()</code></td><td>Contains the current function name, if the current position is inside a function</td></tr>
<tr><td><code>line()</code></td><td>Contains the current line number in the source code</td></tr>
<tr><td><code>column()</code></td><td>Contains the current column number in the source code</td></tr>
</table>
<p>(Every function also has the static <code>__func__</code> character array with its
name.)</p>
""")]),
    (4, "Source Location for Logging", """
<p>The trick of the chapter&rsquo;s <code>logMessage()</code>: give the
<code>source_location</code> parameter a default of
<code>source_location::current()</code> &mdash; then <code>current()</code> is evaluated
<em>at the call site</em>, capturing the caller&rsquo;s file/line/function automatically,
no macros needed.</p>
""", []),
    (4, "Automatically Embed a Source Location in Custom Exceptions", """
<p>Give your exception class a <code>source_location</code> member (defaulting to
<code>current()</code> in the constructor) plus a <code>where()</code> accessor &mdash; the
throw site is recorded without any cooperation from the thrower, and the handler can print
the exact line and function.</p>
""", []),
    (3, "Stack Trace", """
<p>A stack trace (call stack) records the chain of frames &mdash; arguments and return
addresses &mdash; that led to the current point; vital for debugging (Chapter 31).
Everything in this section is new since C++23.</p>
""", []),
    (4, "The Stack Trace Library", """
<p><code>&lt;stacktrace&gt;</code>: <code>std::stacktrace::current()</code> captures the
trace (an optional integer skips top frames); it prints with <code>print()</code>/<code>println()</code>
or converts with <code>std::to_string()</code>. Frames are
<code>std::stacktrace_entry</code> objects with <code>description()</code>,
<code>source_file()</code> and <code>source_line()</code> &mdash; iterate with a
range-based for to print per-frame descriptions (the sample shows 10 frames from
<code>C()</code> up through the runtime and kernel).</p>
""", []),
    (4, "Automatically Embed a Stack Trace in Custom Exceptions", """
<p>Extend the <code>source_location</code> exception with a stack trace member: capture
with <code>stacktrace::current(1)</code> &mdash; skipping the constructor&rsquo;s own top
frame &mdash; and expose it (<code>how()</code>), so handlers print the exact throw-site
<strong>and</strong> the call chain that led there. The book&rsquo;s advice for custom
exceptions:</p>
""", [('Note', "<p>If you are using custom exceptions, embed a stack trace in them for "
     "easier debugging of errors.</p>")]),
    (3, "Common Error-Handling Issues", """
<p>Whatever your mechanism, formalize an error-handling plan and apply it uniformly across
all modules &mdash; that matters more than the tool. The classic hard cases:</p>
""", []),
    (4, "Memory Allocation Errors", """
<p><code>new</code>/<code>new[]</code> throw <code>bad_alloc</code> (<code>&lt;new&gt;</code>)
on failure &mdash; rare on 64-bit, real on mobile/legacy. Wrap big allocations in
try/catch (logging the failure may itself allocate!). If you dislike exceptions,
<code>new(nothrow)</code> returns <code>nullptr</code> instead (easy to forget to check).
Or customize the failure path with <code>set_new_handler()</code>: the handler is called in
a retry loop and must fix the situation &mdash; free reserved memory (the
save-the-document trick), throw a <code>bad_alloc</code>-derived exception
(<code>please_terminate_me</code>), or install another handler; otherwise: infinite
loop.</p>
""", []),
    (5, "Non-throwing new", """
<p><code>int* ptr { new(nothrow) int[integerCount] }</code> returns <code>nullptr</code>
instead of throwing &mdash; the book does <em>not</em> recommend it: an exception cannot
be ignored, a forgotten null-check can.</p>
""", []),
    (5, "Customizing Memory Allocation Failure Behavior", """
<p>The new-handler cycle and its three escapes &mdash; make memory available, throw a
<code>bad_alloc</code>-derived exception, or chain a different handler &mdash; with the
<code>please_terminate_me</code> example caught at top level and exited via
<code>return</code>.</p>
""", []),
    (4, "Errors in Constructors", """
<p>Constructors can&rsquo;t return errors &mdash; but they <em>can</em> throw. The catch:
if an exception leaves a constructor, <strong>the destructor is never called</strong> for
that object &mdash; the constructor must clean up everything it allocated before letting
the exception escape. The <code>Matrix</code> template shows the pattern: the first
<code>new</code> needs no protection (nothing to free yet); subsequent failures
<code>catch (...)</code>, call <code>cleanup()</code> (safe on zero-initialized
<code>nullptr</code> rows), and <code>throw_with_nested(bad_alloc{})</code>. Inheritance
helps: C++ destroys all fully constructed subobjects (base classes, members) even when a
later constructor throws. Never throw from constructors of global objects (they run before
<code>main()</code>, nothing can catch).</p>
""", [('Warning', "<p>Remember, if an exception leaves a constructor, the destructor for "
     "that object will never be called!</p>")]),
    (4, "Function-Try-Blocks for Constructors", """
<p>To catch exceptions from a <em>ctor-initializer</em>, use a function-try-block:
<code>MyClass::MyClass() try : m_data { ... }, m_subObject { 42 } { ... } catch (const
exception&amp; e) { ... }</code> &mdash; <code>try</code> before the initializer, handlers
after the closing brace. Rules: handlers catch initializer- and body-thrown exceptions;
they must rethrow (or throw anew) &mdash; the runtime rethrows automatically otherwise;
all fully constructed subobjects are destroyed before handler entry (so don&rsquo;t touch
object members &mdash; free raw members like <code>m_data</code> instead); no
<code>return</code>. Useful only for translating exceptions, logging, or freeing raw
resources &mdash; the honest recommendation:</p>
""", [('Warning', "<p>Avoid using function-try-blocks! They are usually necessary only "
     "when you have raw resources as data members. Raw resources should be avoided by using "
     "RAII classes such as <code>std::vector</code> or <code>unique_ptr</code>.</p>")]),
    (4, "Errors in Destructors", """
<p>Never let exceptions escape a destructor: clients can&rsquo;t reasonably handle them
(destructors are called automatically), a throwing destructor forfeits your one chance to
free resources, destructors are implicitly <code>noexcept</code> (a throw =
<code>terminate()</code>), and destructors run during unwinding &mdash; a second exception
mid-unwind = <code>terminate()</code>. The C++17 <code>uncaught_exceptions()</code> count
can detect unwinding, but using it correctly is messy &mdash; avoid.</p>
""", [('Warning', "<p>Be careful not to let any exceptions escape from a destructor.</p>")]),
    (3, "Exception Safety Guarantees", """
<p>Four levels a function can promise its callers:</p>
<ul class="chapter-bullets">
<li><strong>Nothrow (nofail)</strong> &mdash; never throws.</li>
<li><strong>Strong</strong> &mdash; on exception, everything rolls back to the pre-call
state (the copy-and-swap idiom of Chapter 9 provides this).</li>
<li><strong>Basic</strong> &mdash; on exception, objects stay valid and no resources leak,
but their state may have changed.</li>
<li><strong>No guarantee</strong> &mdash; anything can be broken or leaked.</li>
</ul>
""", [('Note', "<p>If a function can throw exceptions, then it should provide, at the very "
     "least, a basic exception guarantee.</p>")]),
    (3, "Summary", """
<p>Design your programs with an error-handling plan from the start. Exceptions provide the
syntax (<code>throw</code>, <code>try</code>/<code>catch</code>, <code>noexcept</code>),
the polymorphic standard hierarchy with <code>what()</code>, and the tools for custom
exception classes that embed <code>source_location</code> and the C++23 stack trace. Handle
the hard cases &mdash; allocation failures, constructors (clean up before throwing!),
destructors (don&rsquo;t throw!) &mdash; and promise your callers at least a basic
exception-safety guarantee.</p>
""", []),
    (3, "Exercises", """
<p>Four exercises: (1) find and fix the bugs in the <code>verifyDataSize()</code>/
<code>processData()</code> code shown here without compiling; (2) retrofit the Chapter 13
<code>changeNumberForID()</code> bidirectional-I/O example with exceptions everywhere &mdash;
and spot the function-header change this enables; (3) add exception-based error handling to
the person database of Exercise 13-3; (4) harden the Chapter 9 <code>Spreadsheet</code>
move-semantics example: handle allocation failures, add maximum width/height checks, and
write an <code>InvalidCoordinate</code> exception storing the invalid coordinate and the
allowed range, used in <code>verifyCoordinate()</code>.</p>
""", []),
]

FIGURES = {
    "What Are Exceptions, Anyway?": [
        ("work/ch14/images/fig_14_1.png",
         "Figure 14.1: A stack of three function calls: A() holds the exception handler and "
         "calls B(), which calls C(), which throws the exception."),
        ("work/ch14/images/fig_14_2.png",
         "Figure 14.2: The handler in A() catches the exception. The stack frames for C() "
         "and B() have been removed, leaving only A()."),
    ],
    "The Standard Exception Hierarchy": [
        ("work/ch14/images/fig_14_3.png",
         "Figure 14.3: The standard exception hierarchy: std::exception with logic_error and "
         "runtime_error branches and the special-purpose classes, grouped by header."),
    ],
}
