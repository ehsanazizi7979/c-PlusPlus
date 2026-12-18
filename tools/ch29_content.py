#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 29 content: Writing Efficient C++."""

CHAPTER = 29
TITLE = "Writing Efficient C++"
PAGES = "1117\u20131143"

INTRO = """\n<p>Chapter 29 is about writing C++ that runs efficiently &mdash; not about efficiently
writing programs; the time you save reading it is your users', not your own. It defines
performance and efficiency, argues that C++ is not an inherently slow language, surveys
language-level optimizations (pass-by-reference, move semantics, avoiding temporaries,
pre-allocation, <code>inline</code>, <code>std::unreachable</code>), shows why design-level
efficiency matters far more (algorithms, caching, an object pool with benchmarks), and
demonstrates profiling with gprof and Visual C++ 2022 &mdash; measuring before and after every
optimization.</p>"""

SECTIONS = [
    (3, "Overview of Performance and Efficiency",
     """\n<p><b>Performance</b> can refer to speed, memory usage, disk access, and network use
&mdash; this chapter focuses on speed. <b>Efficiency</b> means running without wasted effort:
an efficient program completes its tasks as quickly as possible within the given
circumstances; it can be efficient without being fast if the domain is inherently slow.</p>
<p><b>Two approaches to efficiency.</b> Language-level efficiency (pass-by-reference etc.)
only gets you so far; far more important is <i>design-level</i> efficiency: choosing efficient
algorithms, avoiding unnecessary steps and computations, selecting appropriate design
optimizations. More often than not, optimizing existing code means replacing a bad algorithm
or data structure with a better one.</p>
<p><b>Two kinds of programs.</b> System-level software, embedded systems, intensive
computational applications, and real-time games require extremely high efficiency &mdash;
most programs don't. Like building family cars versus race cars: every car must be reasonably
efficient, but don't waste time optimizing family cars for speeds they'll never reach.</p>
<p><b>Is C++ an inefficient language?</b> No. What runs is the compiler's machine output, not
your source &mdash; benchmarks compare compiler optimizations, not languages, and C++
compilers optimize high-level constructs away (often better than C compilers, which see less
R&amp;D today). Yes, virtual functions need a vtable and indirection &mdash; but a comparable
non-virtual call would need a conditional to choose the function; if you don't use a feature
(&ldquo;you don't need to pay for it&rdquo;), non-virtual C++ calls are identical to C calls.
High-level constructs let you write cleaner, more maintainable, more <i>design</i>-efficient
programs; and unlike C# or Java, C++ runs directly on the CPU with no virtual machine.</p>""", []),
    (3, "Language-Level Efficiency",
     """\n<p>Language-level tips matter and can help &mdash; but they are far less important than
overall design and algorithm choices: pass-by-reference won't save a program that performs
twice as many disk writes as needed. A rule of thumb: never optimize a particular area unless
a profiler flags it as a bottleneck; some tricks are done automatically by good optimizing
compilers. That said, some language-level optimizations (like pass-by-reference) are simply
good coding style.</p>
<p><b>WARNING</b> Apply language-level optimizations thoughtfully: make a clean, well-structured
design and implementation first, then use a profiler, and only invest time in the parts it
flags.</p>""", []),
    (4, "Pass-by-Value or Pass-by-Reference",
     """\n<p>The rule from Chapters 1 and 9 is worth repeating:</p>
<p><b>WARNING</b> Prefer pass-by-value parameters for parameters that a function inherently
would copy, but only if the parameter is of a type that supports move semantics. Otherwise,
use reference-to-const parameters.</p>
<p>Watch for slicing when passing derived objects by value into base-typed parameters, and for
copying costs. But pass-by-value is sometimes optimal &mdash; e.g., a <code>Person</code>
constructor taking <code>firstName</code>/<code>lastName</code> by value and moving them into
members (it would copy anyway). By contrast, a <code>processPerson(Person p)</code> called
with an existing <code>Person me</code> copies <code>me</code> &mdash; including both
<code>string</code> members' copy constructors &mdash; and then destroys the parameter on
exit (three more destructor calls); <code>processPerson(const Person&amp; p)</code> incurs
none of that. If a function must modify an object, pass by reference-to-non-const; if not, by
value or reference-to-const. Avoid pass-by-pointer &mdash; a C throwback, rarely suitable in
C++ unless <code>nullptr</code> has meaning in your design.</p>""", []),
    (4, "Return-by-Value or Return-by-Reference",
     """\n<p>Returning objects by reference avoids copies &mdash; but it is sometimes impossible,
as with overloaded <code>operator+</code>, and you must never return a reference or pointer
to a local object that dies when the function exits. Returning by value is usually fine:
mandatory and non-mandatory copy/move elision plus move semantics (Chapter 9) optimize
it.</p>""", []),
    (4, "Catch Exceptions by Reference",
     """\n<p>As noted in Chapter 14: catch exceptions by reference to avoid slicing and
unnecessary copying. Throwing is already heavy &mdash; every little efficiency helps.</p>""", []),
    (4, "Use Move Semantics",
     """\n<p>Make sure your classes support move semantics &mdash; compiler-generated, explicitly
defaulted, or hand-written. Per the rule of zero (Chapter 9), design so that the
compiler-generated copy/move operations suffice. With move semantics, lots of operations
become more efficient &mdash; especially in combination with Standard Library containers and
algorithms.</p>""", []),
    (4, "Avoid Creating Temporary Objects",
     """\n<p>The compiler creates temporary, unnamed objects in several circumstances. With a
non-explicit <code>SpreadsheetCell(double)</code> constructor and a global
<code>operator+</code>, the statements <code>aThirdCell = myCell + 5.6;</code> and
<code>aThirdCell = myCell + 4;</code> each construct a temporary <code>SpreadsheetCell</code>
(the second even coerces <code>4</code> to <code>double</code> first), call
<code>operator+</code> with it, then destroy it &mdash; insert <code>print()</code> statements
in the constructor/destructor and watch the printout. In general the compiler constructs a
temporary whenever code converts a variable of one type to another for use in a larger
expression &mdash; mostly at function calls: calling <code>doSomething(const
SpreadsheetCell&amp; s)</code> with <code>5.56</code> builds a temporary (remove the
<code>const</code> and you must pass an lvalue). Avoid forcing temporaries where possible; at
least be aware of the &ldquo;feature&rdquo; so performance and profiling results don't
surprise you. Move semantics makes temporaries cheaper &mdash; another reason to support
it.</p>""", []),
    (4, "Pre-allocate Memory",
     """\n<p>Standard Library containers grow automatically, but growth has a cost: an
<code>std::vector</code> stores elements contiguously; growing means a new allocation and
moving/copying every element &mdash; serious for <code>push_back()</code> loops adding
millions of elements. If you know (or roughly estimate) the final count, pre-allocate with
<code>reserve()</code> (capacity) or <code>resize()</code> (size) before adding
elements.</p>""", []),
    (4, "Use Inline Functions",
     """\n<p>Some compilers use <code>inline</code> as a hint to optimize a marked function more
aggressively (especially at low optimization levels). If a particular small function is a
bottleneck, try marking it <code>inline</code> &mdash; but don't overuse it: it throws away
the design principle of separating interface from implementation.</p>""", []),
    (4, "Mark Unreachable Code",
     """\n<p><code>std::unreachable()</code> (C++23, <code>&lt;utility&gt;</code>) marks source
locations as unreachable, helping the compiler optimize. Example from the proposal (P0627R6):
a function whose <code>int</code> parameter can only ever be 0, 1, 2, or 3 &mdash; its
<code>switch</code> handles all four values, but the compiler must still emit a range check.
Adding <code>default: unreachable();</code> tells the compiler that case never happens, so it
can jump straight to the right case &mdash; measurable in tight loops. If
<code>unreachable()</code> is ever reached at run time (e.g., argument 8), the result is
undefined behavior.</p>""", []),
    (3, "Design-Level Efficiency",
     """\n<p>Design choices affect performance far more than language details: an O(n&sup2;)
algorithm where an O(n) one exists performs the square of the necessary operations &mdash;
1,000,000 versus 1,000 for n = 1,000 &mdash; no language-level optimization can save that.
Choose algorithms carefully (Chapter 4 covers big-O notation). Use existing, battle-tested
data structures and algorithms (Standard Library, Boost) instead of writing your own, and
consider multithreading (Chapter 27) to use all processing power. Two more techniques:
caching and object pools.</p>""", []),
    (4, "Cache Where Necessary",
     """\n<p>Caching stores items for future use to avoid retrieving or recalculating them &mdash;
like hardware memory caches. If a task is slow, don't perform it more than necessary; store
the result the first time. Usually-slow tasks: <b>disk access</b> (don't open and read the
same file twice; keep it in RAM), <b>network communication</b> (treat like file access; cache
static information), <b>mathematical computations</b> (share a complex result; a simple one is
faster to recompute &mdash; use a profiler to be sure), <b>object allocation</b> (use an
object pool for many short-lived objects), and <b>thread creation</b> (cache threads in a
thread pool).</p>
<p>The classic problem: cached data is a copy &mdash; the original may change (a config file
the user edits while your program runs). You need <i>cache invalidation</i>: stop using or
repopulate the cache when the underlying data changes &mdash; e.g., the data manager notifies
you through a registered callback, or your program polls for triggering events. And hide
caching details from the public interface so the mechanism can change freely.</p>
<p><b>NOTE</b> Maintaining caches takes code, memory, and processing time, and caches can be
a source of subtle bugs. Only add caching where a profiler shows a bottleneck: first write
clean and correct code, then profile, then optimize.</p>""", []),
    (4, "Use Object Pools",
     """\n<p>This kind of object pool allocates a large chunk of memory at once and creates
smaller objects in-place; clients reuse them without extra memory-manager calls. It shines
&mdash; as the benchmarks show &mdash; for objects with big data members. Whether a pool is
right for a use case can only be decided by profiling.</p>""", []),
    (4, "An Object Pool Implementation",
     """\n<p>The <code>ObjectPool&lt;T, Allocator&gt;</code> class template keeps a vector of
chunks (blocks of uninitialized memory, each big enough for a growing number of T's) and a
vector of pointers to all free objects. <code>acquireObject()</code> hands out a constructed
object &mdash; allocating a new chunk first if none are free &mdash; and returns a
<code>shared_ptr</code> with a custom deleter that destroys the object and returns it to the
pool. The pool only grows; it is destroyed when the pool is (which asserts that everything has
been returned). It is not thread-safe (Chapter 27 shows how to make it so), and the pool must
outlive all objects handed out. Key details: a chunk is raw memory (no constructors run until
<code>acquireObject()</code> uses placement new with perfectly forwarded arguments);
<code>std::iota</code> fills the free list with <code>T*</code> pointers (pointer arithmetic
steps through the block); the chunk size doubles each time (like <code>std::vector</code>);
accessing a placement-new'd object through the original pointer triggers undefined behavior if
T has const/reference members &mdash; <code>std::launder</code> (<code>&lt;new&gt;</code>)
fixes that. The benchmark at the end compares the pool against
<code>make_unique</code>/new for 500,000 iterations of an <code>ExpensiveObject</code> with a
32&nbsp;MB array: the pool version runs roughly two orders of magnitude faster (54.5ms vs
9463.2ms in the book's run).</p>""", []),
    (3, "Profiling",
     """\n<p>Think about efficiency as you design &mdash; but don't get obsessed: first make a
clean, well-structured design, then use a profiler, and optimize only what it flags. The
&ldquo;90/10&rdquo; rule (Chapter 4): 90 percent of running time is spent in 10 percent of
the code &mdash; you could optimize 90 percent of your code and improve the total by only 10
percent. Profile before <i>and</i> after optimizing to prove the effect. Tools: Visual C++'s
built-in profiler (free Community edition exists), IBM Rational PurifyPlus, Very Sleepy and
Luke Stackwalker (Windows), Valgrind and gprof (Unix/Linux). This section demonstrates gprof
and the Visual C++ 2022 profiler.</p>""", []),
    (4, "Profiling Example with gprof",
     """\n<p>The running example: a backend for a US Social Security Administration baby-name
look-up site. Input is a file with every new baby's name (with duplicates); the program
answers &ldquo;what is the rank of name X?&rdquo; and &ldquo;how many babies have name
X?&rdquo;. The first design is a <code>NameDB</code> storing <code>vector&lt;pair&lt;string,
int&gt;&gt;</code> with linear-search helpers <code>nameExists()</code>,
<code>incrementNameCount()</code>, <code>addNewName()</code>, and rank/absolute lookups
&mdash; deliberately simple, with performance bugs that are &ldquo;not subtle.&rdquo; (The
book notes that real efficiency issues are usually more complex, but a program long enough to
show them would be too lengthy.)</p>""", []),
    (4, "Profiling the First Design Attempt",
     """\n<p>Compile with profiling enabled
(<code>gcc -lstdc++ -std=c++2b -pg -fmodules-ts -o namedb NameDB.cpp NameDBTest.cpp</code>),
run it, then <code>gprof namedb gmon.out &gt; gprof_analysis.out</code>. The call graph shows
<code>main</code> at 14.06s total, with the <code>NameDB</code> constructor at 99.6% (14.00s)
&mdash; and inside it <code>nameExists()</code> (500,500 calls) and
<code>incrementNameCount()</code> (499,500 calls) take almost all the time, called almost the
same number of times. That makes sense: most names are duplicates, so nearly every
<code>nameExists()</code> is followed by <code>incrementNameCount()</code> &mdash; the two
functions are nearly identical and could be combined, and most of their work is searching the
vector: a sorted data structure would reduce the search time.</p>""", []),
    (4, "Second Design Attempt",
     """\n<p>The redesign stores names in an <code>std::map&lt;string, int&gt;</code>:
O(log&nbsp;n) lookups instead of O(n) vector scans (a good exercise: try
<code>std::unordered_map</code> &mdash; expected O(1) &mdash; and profile to compare).
<code>nameExists()</code> and <code>incrementNameCount()</code> merge into one
<code>incrementIfExists()</code>, and the lookups become <code>find()</code> calls.</p>""", []),
    (4, "Profiling the Second Design Attempt",
     """\n<p>The gprof data is encouraging: the total drops from 14.06s to 0.21s, with the
constructor at 95.2% and <code>incrementIfExists()</code> doing all the work. Timings are now
so small that you might see more <code>map</code> member functions than <code>NameDB</code>
functions in your own run. One further simplification: since
<code>incrementIfExists()</code>'s logic is what the constructor needs anyway, the loop
collapses to <code>m_names[name] += 1;</code> &mdash; the <code>map</code> operator[]
default-constructs missing entries to 0.</p>""", []),
    (4, "Profiling Example with Visual C++ 2022",
     """\n<p>Most editions of Visual C++ 2022 include a GUI profiler. Open the project (the same
inefficient NameDB code), set the configuration to Release, then Debug &rsaquo; Performance
Profiler (Figure 29.1). Two of the tools: <b>CPU Usage</b> (low overhead &mdash; use it first)
and <b>Instrumentation</b> (injects code to count calls and time them accurately, with much
bigger impact &mdash; use when CPU Usage isn't enough). Enable CPU Usage and start: when the
program finishes, Visual Studio opens the report (Figure 29.2) showing the hot path &mdash;
just like gprof, it reveals the <code>NameDB</code> constructor taking 99.53% of running
time. The report is interactive: drill into <code>NameDB::NameDB</code> to get Figure 29.3
&mdash; the hot path tree on top and the actual source below, with per-line percentages and
the hottest lines shaded red. It instantly shows <code>incrementNameCount()</code> (46.47%)
and <code>nameExists()</code> (52.90%) taking roughly the same time. The Current View
drop-down switches between views of the profiling data.</p>""", []),
    (3, "Summary",
     """\n<p>This chapter discussed efficiency and performance in C++ with specific techniques
for writing more efficient applications. Two important things to remember: don't get obsessed
with performance while designing and coding &mdash; first make a correct, well-structured
design and implementation, then use a profiler and optimize only the flagged bottlenecks; and
design-level efficiency is far more important than language-level efficiency &mdash; never use
algorithms or data structures with bad complexity when better ones exist.</p>""", []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but if
stuck, first reread parts of this chapter to try to find an answer yourself.</p>
<p><b>Exercise 29-1</b> &mdash; What are the two most important things to remember from this
chapter?</p>
<p><b>Exercise 29-2</b> &mdash; Modify the final NameDB solution from the &ldquo;Profiling&rdquo;
section to use an <code>std::unordered_map</code> instead of a map. Profile your code before
and after your changes and compare the results.</p>
<p><b>Exercise 29-3</b> &mdash; From the profiling results of Exercise 29-2, it now looks like
<code>operator&gt;&gt;</code> in the NameDB constructor is the bottleneck. Can you change the
implementation to avoid using <code>operator&gt;&gt;</code>? Since each line in the input file
contains one name, maybe it's faster to simply use <code>std::getline()</code>? Try to modify
your implementation as such and compare the profiling results before and after your
changes.</p>""", []),
]

FIGURES = {
    "Profiling Example with Visual C++ 2022": [
        ("work/ch29/images/fig29_1_vc_profiler.png",
         "FIGURE 29.1: The Visual C++ 2022 Performance Profiler window for the NameDB project "
         "with the CPU Usage tool available."),
        ("work/ch29/images/fig29_2_hot_path.png",
         "FIGURE 29.2: The profiling report after running NameDB: the hot path leads straight "
         "to NameDB::NameDB at 99.53% of total CPU time."),
        ("work/ch29/images/fig29_3_drilldown.png",
         "FIGURE 29.3: Drilling into NameDB::NameDB: the call tree above and the source below, "
         "with nameExists() (52.90%) and incrementNameCount() (46.47%) shaded red."),
    ],
}
