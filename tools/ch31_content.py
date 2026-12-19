#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 31 content: Conquering Debugging."""

CHAPTER = 31
TITLE = "Conquering Debugging"
PAGES = "1169\u20131205"

INTRO = """\n<p>Your code will contain bugs. Every professional programmer would like to write bug-free code,
but few software engineers succeed &mdash; bugs are endemic in software, and yours is probably no
exception. Unless you plan to bribe your co-workers into fixing all your bugs, you cannot be a
professional C++ programmer without knowing how to debug C++ code. One factor that often
distinguishes experienced programmers from novices is their debugging skills.</p>
<p>Debugging is rarely given enough attention in courses and books: it seems to be the skill
everyone wants you to know, but no one knows how to teach. This chapter provides concrete
debugging guidelines and techniques: the fundamental law of debugging and bug taxonomies, tips
for avoiding bugs, techniques for planning for bugs (error logging, debug traces, assertions,
crash dumps), specific tips for the problems that arise (reproducing bugs; debugging reproducible
and nonreproducible bugs, memory errors, and multithreaded programs), and a step-by-step
debugging example.</p>"""

TABLE_FREEING = """\n<table class="booktable">
<tr><th>Error type</th><th>Symptoms</th><th>Example</th></tr>
<tr><td>Memory leak</td>
<td>Process memory usage grows over time. Process runs more slowly over time. Eventually,
depending on the OS, operations and system calls fail because of lack of memory.</td>
<td><pre>void memoryLeak()
{
  int* p { new int[1000] };
  return; // Not freeing p!
}</pre></td></tr>
<tr><td>Using mismatched allocation and free operations</td>
<td>Does not usually cause a crash immediately. This type of error can cause memory corruption
on some platforms, which might show up as a crash later in the program. Certain mismatches can
also cause memory leaks.</td>
<td><pre>void mismatchedFree()
{
  int* p1{(int*)malloc(sizeof(int))};
  int* p2{new int};
  int* p3{new int[1000]};
  delete p1;  // Should use free()!
  delete[] p2;// Should use delete!
  free(p3);   // Should use delete[]!
}</pre></td></tr>
<tr><td>Freeing memory more than once</td>
<td>Can cause a crash if the memory at that location has been handed out in another allocation
between the two calls to delete.</td>
<td><pre>void doubleFree()
{
  int* p1 { new int[1000] };
  delete[] p1;
  int* p2 { new int[1000] };
  delete[] p1; // Freeing p1 twice!
} // Leaking memory of p2!</pre></td></tr>
<tr><td>Freeing unallocated memory</td>
<td>Usually causes a crash.</td>
<td><pre>void freeUnallocated()
{
  int* p{reinterpret_cast&lt;int*&gt;(10)};
  delete p; // p not a valid pointer!
}</pre></td></tr>
<tr><td>Freeing stack memory</td>
<td>Technically a special case of freeing unallocated memory. This usually causes a crash.</td>
<td><pre>void freeStack()
{
  int x;
  int* p { &amp;x };
  delete p; // Freeing stack memory!
}</pre></td></tr>
</table>"""

TABLE_ACCESS = """\n<table class="booktable">
<tr><th>Error type</th><th>Symptoms</th><th>Example</th></tr>
<tr><td>Accessing invalid memory</td>
<td>Almost always causes the program to crash immediately.</td>
<td><pre>void accessInvalid()
{
  int* p {reinterpret_cast&lt;int*&gt;(10)};
  *p = 5; // p is not a valid pointer!
}</pre></td></tr>
<tr><td>Accessing freed memory</td>
<td>Does not usually cause a crash. If the memory has been handed out in another allocation,
this error type can cause &ldquo;strange&rdquo; and potentially dangerous values to appear
unexpectedly.</td>
<td><pre>void accessFreed()
{
  int* p1 { new int };
  delete p1;
  *p1 = 5; // The memory pointed to
           // by p1 has been freed!
}</pre></td></tr>
<tr><td>Accessing memory in a different allocation</td>
<td>Does not usually cause a crash. This error type can cause &ldquo;strange&rdquo; and
potentially dangerous values to appear unexpectedly in other variables or temporary objects,
or even change the control flow of the program.</td>
<td><pre>void accessElsewhere()
{
  int x, y[10], z;
  x = 0;
  z = 0;
  for (int i { 0 }; i &lt;= 10; ++i) {
    y[i] = 5; // BUG for i==10! element
             // 10 is past end of array
  }
}</pre></td></tr>
<tr><td>Reading uninitialized memory</td>
<td>Does not cause a crash, unless you use the uninitialized value as a pointer or array index
and dereference it (as in the example). Even then, it will not always cause a crash.</td>
<td><pre>void readUninitialized()
{
  int* p;
  print("{}",*p);// p is uninitialized!
}</pre></td></tr>
</table>"""

SECTIONS = [
    (3, "Introduction", INTRO, []),
    (3, "The Fundamental Law of Debugging",
     """\n<p>The first rule of debugging is to be honest with yourself and admit that your code
will contain bugs! This realistic assessment enables you to put your best effort into
preventing bugs from crawling into your code in the first place, while you simultaneously
include the necessary features to make debugging as easy as possible.</p>
<p><b>WARNING</b> The fundamental law of debugging states that you should avoid bugs when
you're coding, but plan for bugs in your code.</p>""", []),
    (3, "Bug Taxonomies",
     """\n<p>A bug is incorrect run-time behavior &mdash; <b>catastrophic</b> (program crashes,
data corruption, operating system failures; for medical software, a radiation overdose) or
<b>noncatastrophic</b> &mdash; <i>logical bugs</i>: a browser returns the wrong page, a
spreadsheet computes the wrong standard deviation. There are also <b>cosmetic bugs</b>: a
button stays enabled when it shouldn't &mdash; clicking it does nothing, all computations are
correct &mdash; it just doesn't look as &ldquo;nice&rdquo; as it should. The <i>root cause</i>
of a bug is the mistake in the program that causes the incorrect behavior; debugging includes
both determining the root cause and fixing the code so the bug will not occur again.</p>""", []),
    (3, "Avoid Bugs",
     """\n<p>It's impossible to write completely bug-free code, so debugging skills matter
&mdash; but a few tips minimize the bug count:</p>
<ul>
<li><b>Read this book from cover to cover</b> &mdash; learn C++ intimately, especially
pointers and memory management. Then recommend it to friends and co-workers.</li>
<li><b>Design before you code.</b> Starting to code without thinking about design leads to
convoluted, error-prone designs and omitted edge cases. Don't be afraid to change the design
during implementation when you find issues you didn't think of before.</li>
<li><b>Do code reviews.</b> In a professional environment, every single line of code should
be peer reviewed; a fresh perspective notices problems.</li>
<li><b>Test, test, and test again</b> &mdash; and have others test your code.</li>
<li><b>Write automated unit tests</b> for all implemented features, run automatically as part
of continuous integration or after each local compilation (Chapter 30).</li>
<li><b>Expect error conditions and handle them appropriately</b> &mdash; in particular with
files and network connections. They <i>will</i> occur (Chapters 13 and 14).</li>
<li><b>Use smart pointers</b> to avoid resource leaks.</li>
<li><b>Don't ignore compiler warnings.</b> Compile with a high warning level and treat
warnings as errors (-Werror with GCC/Clang; Treat Warnings As Errors in Visual C++).</li>
<li><b>Use static code analysis</b> &mdash; ideally live in your IDE, and in your build
process.</li>
<li><b>Use good coding style</b>: readability, meaningful names, no abbreviations, comments,
<code>override</code>, <code>explicit</code>.</li>
</ul>""", []),
    (3, "Plan for Bugs",
     """\n<p>Your programs should contain functionality that enables easier debugging when the
inevitable bugs arise. This section presents sample implementations you can incorporate into
your own programs.</p>""", []),
    (4, "Error Logging",
     """\n<p>Scenario: a user reports the program &ldquo;stopped working&rdquo; mid-operation,
but can't remember what he did or any error messages. Now imagine you can also examine the
error log and find &ldquo;Error: unable to open config.xml file&rdquo; &mdash; near that log
statement you find a read from the file without checking whether it opened. Root cause
found.</p>
<p><b>Error logging</b> writes error messages to persistent storage so they survive an
application &mdash; or machine &mdash; crash. User reports are unreliable, and many programs
(kernels, daemons) run unattended: logs are their only communication. Log errors as you
encounter them: logging is platform-dependent (syslog on Unix, the event reporting API on
Windows; cross-platform frameworks: log4cpp and Boost.Log). Don't write fine-grained traces
to log files &mdash; persistent writes are slow, and trace detail confuses users (and can
leak intellectual property).</p>
<p><b>What to log:</b> unrecoverable errors (a system call failing unexpectedly); errors an
administrator can act on (low memory, malformed data, disk full, network down); unexpected
errors &mdash; code paths you never expected, variables with unexpected values (an
unexpected error represents a bug in your program); potential security breaches (unauthorized
addresses, denial-of-service attempts).</p>
<p><b>What to include:</b> at least the date, time, and message; the thread ID in
multithreaded applications; and since C++23, a (partial) <code>std::stacktrace</code>.
Log warnings too, and give users a way to adjust the log level (&ldquo;error&rdquo;,
&ldquo;warning&rdquo;, &ldquo;info&rdquo;) at run time.</p>""", []),
    (4, "Debug Traces",
     """\n<p>For complicated problems, public error messages rarely contain enough information:
you need a complete trace of the code path taken, or the values of variables before the bug
showed up. Alongside basic messages, include the thread ID (in multithreaded programs), the
name of the function generating the trace, and the source file name. Add this tracing through
a special debug mode or via a ring buffer (below); make trace logging thread-safe in
multithreaded programs.</p>
<p><b>WARNING</b> Trace files can be written in text format, but if you do, be careful with
logging too much detail. You don't want to leak intellectual property through your log files!
Logging too much implementation details can also be dangerous if hackers can get a hold of the
trace output!</p>""", []),
    (4, "Debug Mode",
     """\n<p>A first technique to add debug traces is a <i>debug mode</i>: the program writes
trace output to standard error or to a file, and perhaps does extra checking during execution.
All the following examples write traces in text format.</p>""", []),
    (4, "Start-Time Debug Mode",
     """\n<p>Run with or without debug mode depending on a command-line argument: the debug
code ships in the &ldquo;release&rdquo; binary and can be enabled at a customer site &mdash;
but the program must be restarted in debug mode, which may cost you information about certain
bugs. The example wraps all logging in a <code>Logger</code> class (two static members: the
log file name and an enabled flag; a static variadic <code>log()</code> that opens, writes,
flushes, and closes the file on each call &mdash; slower, but it guarantees correct logging).
The <code>LOG()</code> macro forwards <code>__VA_ARGS__</code> and prepends
<code>__func__</code>: a call to <code>LOG(&quot;The value is: &quot;, value);</code> becomes
<code>Logger::log(__func__, &quot;(): &quot;, &quot;The value is: &quot;, value);</code>.
Since C++ has no standard command-line parsing, <code>isDebugSet()</code> simply checks the
arguments for <code>-d</code> using <code>ranges::contains</code>. Two throwaway classes with
<code>operator&lt;&lt;</code> give the logger something to dump.</p>""", []),
    (4, "Compile-Time Debug Mode",
     """\n<p>Use a preprocessor symbol such as <code>DEBUG_MODE</code> (or the compiler's
<code>NDEBUG</code>) with <code>#ifdef</code> to compile debug code selectively &mdash; define
it with <code>-Dsymbol</code> (GCC) or <code>/D symbol</code> (Visual C++). The debug code is
not compiled into the release binary (no size cost), but there is no way to enable debugging
at a customer site.</p>
<p><b>WARNING</b> Be careful not to put any code that must be executed for correct program
functioning inside your LOG() calls &mdash; with DEBUG_MODE undefined, the preprocessor
replaces the whole call with a no-op, removing <code>calculateResult()</code> as well!</p>
<p>With logging compiled out, variables may become unused &mdash; silence the resulting
warnings with the <code>[[maybe_unused]]</code> attribute on <code>main</code>'s
parameters.</p>""", []),
    (4, "Run-Time Debug Mode",
     """\n<p>The most flexible way: enable or disable debug mode at run time through an
asynchronous interface &mdash; an interprocess call (sockets, signals, RPCs) or a UI menu
command. C++ provides no standard interprocess or UI facilities, so no example is shown.</p>""", []),
    (4, "Ring Buffers",
     """\n<p>Debug mode helps with reproducible problems and tests, but bugs often strike in
non-debug mode &mdash; by the time anyone enables debugging it's too late. Instead, trace
<i>always</i>, keeping only the most recent traces: log-file rotation is one way, but for
performance it's better to store traces in memory and dump them to standard error or a file
on demand. A <b>ring buffer</b> (circular buffer) stores a fixed number of messages; when
full, it overwrites the oldest entries, cycling indefinitely.</p>""", []),
    (4, "Ring Buffer Interface",
     """\n<p>The client sets the number of entries in the constructor and adds messages with
the variadic <code>addEntry()</code>; an optional output stream receives entries as they are
queued (<code>setOutput()</code> resets it), and <code>operator&lt;&lt;</code> streams the
entire buffer. Entry 0 throws <code>invalid_argument</code> if the requested size is zero.</p>""", []),
    (4, "Ring Buffer Implementation",
     """\n<p>The buffer stores a fixed number of <code>string</code> objects (not the most
efficient choice &mdash; a fixed byte arena is possible &mdash; but sufficient outside
high-performance applications). The constructor throws
<code>invalid_argument</code> for a zero-sized buffer; <code>addStringEntry()</code> writes
the entry to <code>m_outStream</code> if set, moves it into the next free slot, and advances
<code>m_next</code>, wrapping at the end; <code>operator&lt;&lt;</code> prints entries in
order from <code>m_next</code> when the buffer has wrapped.</p>""", []),
    (4, "Using the Ring Buffer",
     """\n<p>Create a <code>RingBuffer</code>, redirect <code>LOG()</code> to
<code>addEntry()</code>, and print <code>debugBuffer</code> whenever you need the trace
&mdash; the start-time debug mode program again, with changes highlighted in the panel.</p>""", []),
    (4, "Displaying the Ring Buffer Contents",
     """\n<p>Storing traces in memory is only useful with a way to get them out. Provide a
&ldquo;hook&rdquo; (like the run-time debug-mode interface) to export the messages; on a
fatal error, export the ring buffer to a log file before exiting. Or obtain a memory dump of
the program &mdash; each platform handles dumps differently.</p>""", []),
    (4, "Assertions",
     """\n<p><code>&lt;cassert&gt;</code> defines the <code>assert()</code> macro: if the
Boolean expression evaluates to false, it prints an error message and terminates the program;
if true, it does nothing.</p>
<p><b>WARNING</b> Normally, you should avoid any library functions or macros that can
terminate your program. The assert() macro is an exception. If an assertion triggers, it means
that some assumption is wrong or that something is catastrophically, unrecoverably wrong, and
the only sane thing to do is to terminate the application at that very moment, instead of
continuing.</p>
<p>Assertions &ldquo;force&rdquo; your program to exhibit a bug at the exact point where it
originates; without them, incorrect values can propagate and the bug shows up much later.
A failing assertion prints a compiler-dependent message (see the output panel). For a custom
message, use the comma operator with extra parentheses
&mdash; <code>assert((&quot;A custom message...&quot;, coordinate.size() == 3));</code> &mdash;
and to make an assert <i>always</i> fail: <code>assert(!&quot;This should never
happen.&quot;);</code>.</p>
<p><b>NOTE</b> The behavior of the standard assert() macro depends on the NDEBUG
preprocessor symbol: with NDEBUG defined (release builds), asserts are stripped.</p>
<p><b>WARNING</b> Be careful not to put any code that must be executed for correct program
functioning inside assertions &mdash; in a release build that strips assertions, the call to
calculateResult() is stripped as well!</p>""", []),
    (4, "Crash Dumps",
     """\n<p>Make sure your programs create <b>crash dumps</b> (memory dumps, core dumps):
dump files created on crash, containing the running threads, their call stacks, and so on.
Creation is platform-dependent &mdash; Breakpad (github.com/google/breakpad/) is a
cross-platform open-source library that writes and processes crash dumps. Set up a
<i>symbol server</i> (debugging symbols of released binaries, to interpret customer dumps)
and a <i>version control server</i> (to fetch the exact source revision that produced the
dump).</p>
<p>From my personal experience, I have found that a crash dump is often worth more than a
thousand bug reports.</p>""", []),
    (3, "Debugging Techniques",
     """\n<p>Debugging can be incredibly frustrating &mdash; but a systematic approach makes
it significantly easier. Your first step should always be to <i>reproduce the bug</i>;
depending on whether you can, your approach differs. The next sections cover reproducing bugs
and debugging reproducible bugs, nonreproducible bugs, and regressions, then memory errors
and multithreaded programs, and finally a step-by-step example.</p>""", []),
    (4, "Reproducing Bugs",
     """\n<p>A consistently reproducible bug is far easier to root-cause (a bug reproducible by
Alice but not Bob is itself a clue). Run the program in a similar environment with the same
inputs &mdash; <i>all</i> inputs, from startup to the bug's appearance. A common mistake is
to perform only the triggering action: the bug may be caused by an entire sequence (the web
browser dies on the one-million-and-first queued request &mdash; restarting and requesting
once won't reproduce it). When the full sequence is impossible to emulate: repeat the
triggering action with as many similar inputs as possible; review the related code for a
likely cause; let automated tests exercise similar functionality (24 hours of testing beats
24 hours of your time); run slight test variations concurrently on multiple machines; and run
stress tests. Once reproduced, shrink the sequence to the <i>smallest</i> one that triggers
the bug &mdash; the simplest test case to find the root cause and verify the fix.</p>""", []),
    (4, "Debugging Reproducible Bugs",
     """\n<p>Now find the exact lines that trigger the problem, with either of two strategies.
<b>Use a debugger:</b> step through execution and inspect memory and variables &mdash; with
source code available, use a <i>symbolic</i> debugger (built on your variable and class
names), which requires compiling with debug symbols. <b>Log debug messages:</b> add enough
debug output and watch where the bug appears &mdash; usually not recommended when you have a
debugger, but if your program is already instrumented, running in debug mode while
reproducing may directly reveal the root cause. (Bugs sometimes vanish when logging is
enabled, because logging slightly changes your application's timings.) The debugging example
below demonstrates both approaches.</p>""", []),
    (4, "Debugging Nonreproducible Bugs",
     """\n<p>Significantly harder &mdash; little information, much guesswork. Strategies:</p>
<ul>
<li><b>Turn it into a reproducible bug</b> using educated guesses about where it lies.</li>
<li><b>Analyze error logs</b> &mdash; errors logged just before the bug likely contributed;
a well-instrumented program may have logged the exact reason.</li>
<li><b>Obtain and analyze traces</b> &mdash; a ring buffer's contents at the time of the bug
should lead you right to its location.</li>
<li><b>Examine a crash/memory dump</b> &mdash; Unix/Linux core files &mdash; with the
platform's tools: stack traces and memory contents before death.</li>
<li><b>Inspect the code</b> &mdash; often the only strategy, and surprisingly effective:
tracing the code path manually with the bug's perspective reveals mistakes you overlooked.</li>
<li><b>Use a memory-watching tool</b> (see below) &mdash; they often alert you to memory
errors that seem unrelated to the bug.</li>
</ul>""", []),
    (4, "Debugging Regressions",
     """\n<p>A regression: a feature that used to work, and unexpectedly stopped. Look at the
<i>change logs</i> of relevant files since the feature was last known good &mdash; something
suspicious may point at the root cause. Or <b>bisect</b>: binary-search older versions (old
binaries or reverted source) to find when it started going wrong, then inspect the change log
for that point. (Bisecting requires that you can reproduce the bug.)</p>""", []),
    (4, "Debugging Memory Problems",
     """\n<p>Most catastrophic bugs &mdash; crashes &mdash; are caused by memory errors, and
many subtle bugs are triggered by them too. Obvious ones (null dereference) terminate the
program by default, though platforms let you respond and take remedial action &mdash; a text
editor really should attempt to save modified buffers under a &ldquo;recovered&rdquo; name.
Others are insidious: writing past the end of a stack array corrupts another variable whose
wrong value surfaces later; writing past a free-store array corrupts the heap, causing errors
in later allocations. Chapter 7 covered these errors as what to avoid when coding; this
section looks at identifying them in buggy code.</p>
<p><b>WARNING</b> Most, if not all, of the following memory problems can be avoided by using
smart pointers instead of raw pointers.</p>""", []),
    (4, "Categories of Memory Errors",
     """\n<p>To debug memory problems, know the types of errors that can occur. Each category
below lists error types with a small code example and the <i>symptoms</i> you might observe
&mdash; a symptom is an observable behavior caused by a bug, not the bug itself. Crashes can
manifest differently per platform (segmentation faults, bus errors, access violations), and
some errors don't terminate the program immediately &mdash; they lead to problems later in
execution.</p>""",
     [("Note", "<b>Memory-freeing errors</b> &mdash; five major errors that involve freeing "
       "memory:" + TABLE_FREEING),
      ("Note", "<b>Memory-access errors</b> &mdash; errors that involve the actual reading "
       "and writing of memory:" + TABLE_ACCESS)]),
    (4, "Debugging Multithreaded Programs",
     """\n<p>Multithreaded programs are common, and their bugs &mdash; often caused by
variations in OS scheduling &mdash; can be very difficult to reproduce. Techniques:</p>
<ul>
<li><b>Use a debugger</b>: deadlocks are relatively easy to diagnose &mdash; break in and
inspect which threads are blocked on which line; combine with trace logs showing how the
deadlock arose.</li>
<li><b>Use log-based debugging</b>: log before and after critical sections and around lock
acquisition/release &mdash; extremely useful for race conditions (but logging itself slightly
changes timings and might hide the bug).</li>
<li><b>Insert forced sleeps and context switches</b>: <code>sleep_until()</code> /
<code>sleep_for()</code> right before releasing a lock, signaling a condition variable, or
accessing shared data can reveal race conditions that would otherwise go undetected. Once the
root cause is found, fix it properly &mdash; <b>never</b> leave the forced sleeps in your
code! That would be the wrong &ldquo;fix.&rdquo;</li>
<li><b>Perform code review</b>: try to prove over and over that what happened is not
possible, until you see how it is. Write down these &ldquo;proofs&rdquo; in comments, and do
pair debugging with a co-worker.</li>
</ul>""", []),
    (3, "Debugging Example: Article Citations",
     """\n<p>A buggy program, debugged and fixed step by step. Your team's web page lets users
search for research articles citing a particular paper; you own the code reading raw citation
data from text files &mdash; one file per paper: line 1 is the author/title/publication info,
line 2 is empty, and each subsequent line is one citation. The panel shows a sample file for
one of the most important papers in computer science.</p>
<p>The example is small but representative: many classes you write will not be much bigger.
Imagine failing to test this thoroughly before integration &mdash; the bugs would surface
later, costing you and other engineers more time to narrow down. The techniques shown apply
to all debugging, large or small.</p>""", []),
    (4, "Buggy Implementation of an ArticleCitations Class",
     """\n<p>The <code>ArticleCitations</code> class (in an <code>article_citations</code>
module) stores the article information from the first line in one string, and the citations
in a <b>C-style array</b> of strings. The panel code contains the seed of several bugs: a
copy constructor and assignment operator going through <code>copy()</code>, a destructor
freeing <code>m_citations</code>, and a <code>readFile()</code> that counts the citations,
allocates the array, and reads them back.</p>""", []),
    (4, "Testing the ArticleCitations Class",
     """\n<p>The test program asks for a filename, constructs an <code>ArticleCitations</code>,
and passes it <b>by value</b> to <code>processCitations()</code> (deliberately buggy &mdash;
in production, pass by reference-to-const). Testing on the Turing paper works &mdash; but
examine the output: the first run shows the article but a wrong number of citations. Trying
<b>log-based debugging</b>, instrument <code>readFile()</code> with <code>println()</code>
calls; the log shows citations counted correctly but only partially read. Adding stream-state
checks (<code>printStreamState()</code>) shows the stream entering <code>eof</code> state
midway &mdash; <code>readFile()</code> never calls <code>clear()</code> on the istream after
reaching the end of the file while counting. The corrected version fixes exactly that (and
drops the debug prints).</p>""", []),
    (4, "Using the GDB Debugger on Linux",
     """\n<p>Blaze ahead to a special case &mdash; a file with <i>no</i> citations
(paper2.txt) &mdash; and the program dies with <code>std::bad_alloc</code>. Time for a
debugger: GDB on Unix/Linux (compile with <code>-g</code>). The transcript shows the crash,
a <code>bt</code> backtrace (find the first frame from the top in your own code &mdash; frame
#8, <code>ArticleCitations::copy()</code>, invoked because <code>main()</code> passes by
value), <code>frame 8</code> + <code>list</code> to see the offending line, and
<code>print src</code> revealing the smoking gun: <code>m_numCitations</code> is
<b>-1</b>. For a file with no citations, <code>readFile()</code> sets
<code>m_numCitations</code> to -1, and <code>copy()</code> then does
<code>new string[-1]</code>. The fix: always initialize <code>m_numCitations</code> to 0
&mdash; and free any previously allocated <code>m_citations</code> array, since
<code>readFile()</code> can be called multiple times on the same object.</p>
<p>As this example shows, bugs don't always show up right away. It often takes a debugger
and some persistence to find them.</p>""", []),
    (4, "Using the Visual C++ 2022 Debugger",
     """\n<p>The same procedure with the Microsoft Visual C++ 2022 debugger. Create a Console
App project named ArticleCitations; the Solution Explorer shows the generated files
(Figure 31.1) &mdash; delete <code>ArticleCitations.cpp</code> as you will add your own.
Running the program and breaking on the exception shows <code>std::bad_array_new_length</code>
thrown at the <code>new string[m_numCitations]</code> line (Figure 31.2); if the code you see
is not code you wrote, find the line in your code that caused the exception. The Call Stack
window (Debug &rsaquo; Windows &rsaquo; Call Stack, Figure 31.3) shows the problem in
<code>ArticleCitations::copy()</code>, just as with GDB, and hovering over <code>src</code>
&mdash; or watching it in the Autos window (Figure 31.4) &mdash; shows
<code>m_numCitations</code> is -1. The reason and the fix are the same as in the GDB
example.</p>""", []),
    (3, "Summary",
     """\n<p>The most important concept in this chapter is the fundamental law of debugging:
avoid bugs when you're coding, but plan for bugs in your code. The reality of programming is
that bugs will appear &mdash; if you've prepared your program with error logging, debug
traces, and assertions, the actual debugging will be significantly easier.</p>
<p>When debugging, the most important rule is to reproduce the problem; then use a symbolic
debugger or log-based debugging to track down the root cause. Memory errors present
particular difficulties and account for the majority of bugs in legacy C++ code. Debugging is
a hard skill to learn &mdash; to take your C++ skills to a professional level, you will have
to practice debugging a lot.</p>""", []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but
if stuck, first reread parts of this chapter to try to find an answer yourself.</p>
<p><b>Exercise 31-1</b> &mdash; What is the fundamental law of debugging?</p>
<p><b>Exercise 31-2</b> &mdash; Can you spot any problems with the <code>getData()</code>
program in the first panel below?</p>
<p><b>Exercise 31-3</b> &mdash; Given the <code>sum()</code> program in the second panel: it
calculates the sum of a set of values; for 1, 2, and 3 you expect 6, but on my machine the
result is -2 for a debug build and a different random number each release run (920865056,
-321371431, &hellip;). What's going on? Use a symbolic debugger and its step-by-step
execution mode to pinpoint the root cause.</p>
<p><b>Exercise 31-4</b> (advanced) &mdash; Modify the start-time debug mode example to use
<code>std::source_location</code> (Chapter 14) to get rid of the old-style <code>LOG()</code>
macro. This is trickier than it sounds: <code>Logger::log()</code> is a variadic function
template, so you cannot just add a named <code>source_location</code> parameter after the
variadic parameter pack. One trick is a helper class <code>Log</code>: its constructor
accepts a variadic pack and a <code>source_location</code> and forwards the work to
<code>Logger::log()</code>. The final part of the trick is the deduction guide in the third
panel (see Chapter 12).</p>""", []),
]

FIGURES = {
    "Using the Visual C++ 2022 Debugger": [
        ("work/ch31/images/fig31_1_solution_explorer.png",
         "FIGURE 31.1: The Solution Explorer for the new ArticleCitations project, with the "
         "generated ArticleCitations.cpp under Source Files."),
        ("work/ch31/images/fig31_2_exception_unhandled.png",
         "FIGURE 31.2: The debugger breaks on the unhandled std::bad_array_new_length "
         "exception at the new string[m_numCitations] line in copy()."),
        ("work/ch31/images/fig31_3_call_stack.png",
         "FIGURE 31.3: The Call Stack window highlights ArticleCitations::copy() at line 39 "
         "as the frame that caused the exception."),
        ("work/ch31/images/fig31_4_autos.png",
         "FIGURE 31.4: The Autos window shows src.m_numCitations is -1 — the root cause "
         "found by inspecting variables."),
    ],
}
