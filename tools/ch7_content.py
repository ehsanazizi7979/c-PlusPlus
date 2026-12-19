# -*- coding: utf-8 -*-
"""Summary content for Chapter 7 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 7, &ldquo;Memory Management&rdquo;</strong>
(pages 273&ndash;310) &mdash; the first chapter of Part III, <em>C++ Coding the Professional
Way</em>. With modern constructs (<code>std::vector</code>, <code>std::string</code>&hellip;) C++ is a
safe language &mdash; but it also lets you &ldquo;drive off-road&rdquo; with manual memory
management, a particularly error-prone area. This chapter explains how memory works behind the
scenes: dynamic allocation, arrays and pointers, the array-pointer duality, low-level operations,
common pitfalls (leaks, double deletion) and their tools &mdash; and the smart pointers that make
most of those pitfalls disappear.</p>
<ul class="chapter-bullets">
<li>How to work with dynamic memory</li>
<li>How to work with arrays and pointers on the free store</li>
<li>Array-pointer duality</li>
<li>Low-level memory operations</li>
<li>Common memory pitfalls and how to avoid them</li>
<li>Smart pointers</li>
</ul>
"""

SECTIONS = [
    (3, "Working with Dynamic Memory", """
<p>Variables you declare inside a function live on the <strong>stack</strong> and disappear when the
function returns. Memory you explicitly allocate with <code>new</code> lives on the
<strong>free store</strong> (a.k.a. heap) and stays yours until you release it &mdash; the cause of
most C++ memory bugs when done by hand.</p>""", []),

    (4, "How to Picture Memory", """
<p>Picture memory as a big spreadsheet: every cell has a unique numeric address. A variable&rsquo;s
name is a label for its address; a <em>pointer</em> is a variable whose value is an address.
<code>int i { 7 }</code> puts the value 7 in a stack cell (Figure&nbsp;7.1). With
<code>int* ptr { new int }</code>, <code>ptr</code> lives on the stack but points at a free-store
cell holding the int (Figure&nbsp;7.2) &mdash; two allocations, one pointer. Pointers themselves can
live on the free store too: <code>int** handle</code> gives two levels of indirection, a stack
pointer to a free-store pointer to a free-store int (Figure&nbsp;7.3).</p>""", []),

    (4, "Allocation and Deallocation", """
<p><code>new</code> allocates and constructs; <code>delete</code> destructs and releases. The rules
that follow in the subsections apply to every <code>new</code>/<code>delete</code> pair.</p>""", []),

    (5, "Using new and delete", """
<p><code>int* ptr { new int }</code> allocates space for one int on the free store and returns its
address. <code>delete ptr</code> frees it. Everything allocated with <code>new</code> must be
deleted exactly once &mdash; and every pointer you delete should be set to
<code>nullptr</code> (or reassigned) so it can&rsquo;t dangle. Don&rsquo;t leave raw pointers
uninitialized either. <code>new int;</code> with the result discarded leaks instantly (listing
below). The pairing rule: every <code>new</code> gets one <code>delete</code>; every
<code>new[]</code> gets one <code>delete[]</code>.</p>""", []),

    (5, "What About My Good Friend malloc?", """
<p>C&rsquo;s <code>malloc()</code> still exists in C++ &mdash; but avoid it. The main advantage of
<code>new</code> is that it doesn&rsquo;t just allocate memory, it <strong>constructs
objects</strong>. <code>(Foo*)malloc(sizeof(Foo))</code> gives you raw, unconstructed bytes;
<code>new Foo{}</code> gives a live object. (And <code>delete</code> destroys before releasing.)
<code>leaky()</code> on the previous page shows how little it takes to orphan memory.</p>""", []),

    (5, "When Memory Allocation Fails", """
<p>By default, if allocation fails, <code>new</code> throws <code>std::bad_alloc</code> (Chapter 14).
If you prefer null checks to exceptions, use the <code>std::nothrow</code> form &mdash;
<code>new(std::nothrow) int</code> returns <code>nullptr</code> instead of throwing.</p>""", []),

    (4, "Arrays", """
<p>C-style arrays can live on the stack (fixed size) or on the free store (size decided at run time)
&mdash; and neither kind knows its own size.</p>""", []),

    (5, "Arrays of Primitive Types", """
<p>Stack arrays: <code>int myArray[5]</code>; initialize with braces (<code>{ 1, 2, 3, 4, 5 }</code>;
partially specified elements zero-fill the rest; <code>{ }</code> zeroes everything; omitting the
size deduces it). Free-store arrays: <code>new int[5]</code> (or <code>new(std::nothrow) int[5]</code>;
or <code>new int[] { 1, 2, 3, 4, 5 }</code>) &mdash; their big advantage is a run-time size. But the
caller must remember to <code>delete[]</code> and to know the length: as
<code>createDocumentArray()</code> shows, a returned <code>Document*</code> tells the caller
neither its size nor its ownership &mdash; exactly the gap <code>std::vector</code> fills (NOTE).
A dynamically <em>allocated</em> array is not a dynamic array &mdash; its size never changes after
allocation.</p>""",
     [("NOTE", "There are data structures that do dynamically adjust their size and that do know "
               "their actual size, for example Standard Library containers. You should use those "
               "instead of C-style arrays.")]),

    (5, "Arrays of Objects", """
<p>The stack/free-store distinction applies to user-defined types as well. Allocate
<code>new Simple[4]</code> and the constructor runs four times (listing below);
Figure&nbsp;7.7 shows the resulting contiguous memory &mdash; no different from an array of basic
types.</p>""", []),

    (5, "Deleting Arrays", """
<p>Memory allocated with <code>new[]</code> must be released with <code>delete[]</code>, which
destructs every element in addition to freeing the block. For an array of <em>pointers</em> (each
pointing to its own object), delete each object first, then <code>delete[]</code> the array of
pointers &mdash; and null out pointers as you go.</p>""", []),

    (5, "Multidimensional Arrays", """
<p>Stack-based multidimensional arrays are a single contiguous block:
<code>char board[3][3] {}</code> lays out 9 cells in a row (Figure&nbsp;7.8); <code>board[0]</code>
is the first subarray (Figure&nbsp;7.9) and <code>board[0][1]</code> adds the second subscript
within it (Figure&nbsp;7.10). There is no <code>new char[i][j]</code> &mdash; that won&rsquo;t
compile, because the free store has no notion of subarrays. The dynamic version is an array of
<em>pointers to arrays</em>: <code>allocateCharacterBoard()</code> allocates
<code>char*[xDimension]</code> first, then one <code>char[yDimension]</code> per row (the layout in
Figure&nbsp;7.11); <code>releaseCharacterBoard()</code> deletes each subarray, then the top-level
array.</p>""", []),

    (4, "Working with Pointers", """
<p>Two subsections make pointers less scary: a mental model for what they are, and how casting
interacts with them.</p>""", []),

    (5, "A Mental Model for Pointers", """
<p>Pointers are just variables holding addresses &mdash; nothing more. You can even invent addresses
(<code>char* scaryPointer { (char*)7 }</code>) though dereferencing them is undefined. A helpful
picture: streets with house numbers. A 2&times;2 grid in the free store has contiguous addresses,
and a pointer is a scrap of paper with one of those numbers written on it (Figure&nbsp;7.12 &mdash;
the addresses shown are illustrative only). The road to data: the pointer lives <em>on</em> the
stack; the data lives <em>at</em> the address it stores.</p>""", []),

    (5, "Casting with Pointers", """
<p>Old-style casts like <code>(char*)documentPtr</code> reinterpret a <code>Document*</code> as raw
bytes. C++&rsquo;s named casts make intent and safety explicit: <code>static_cast</code> refuses
such unrelated conversions at compile time (it won&rsquo;t compile &mdash; listing below), while
<code>reinterpret_cast</code> would allow it deliberately; <code>dynamic_cast</code> performs
checked navigation within a class hierarchy at run time (returning <code>nullptr</code> or throwing
&mdash; Chapter 10 covers it).</p>""", []),

    (3, "Array-Pointer Duality", """
<p>Arrays and pointers are deeply related &mdash; but not identical. Understanding the duality
explains most array/pointer confusion.</p>""", []),

    (4, "Arrays Decay to Pointers", """
<p>When used in most expressions, an array <em>decays</em> to a pointer to its first element: a
function like <code>void doubleInts(int* theArray, size_t size)</code> sees only a pointer (and
<code>int theArray[]</code> is just the same thing in disguise) &mdash; the three declarations below
are equivalent. That&rsquo;s why the function needs an explicit size and why
<code>std::size()</code> (C++17; the pre-C++17 idiom is <code>sizeof(a)/sizeof(a[0])</code>) must be
taken on the array itself, before it decays. When the size is a compile-time constant you can bind
the array by reference (<code>int (&amp;theArray)[4]</code>) or template on the size
(<code>template &lt;size_t N&gt;</code>), keeping the length with the array.</p>""", []),

    (4, "Not All Pointers Are Arrays!", """
<p>The flip side: a pointer is not an array. <code>int* ptr { new int }</code> points to a
<em>single</em> int &mdash; indexing it as <code>ptr[5]</code> is undefined behavior. Only
<code>int* myArray { new int[8] }</code> points to a genuine sequence you may index. (And stack
array names and free-store pointers differ in other ways: the name itself isn&rsquo;t a modifiable
variable.)</p>""", []),

    (3, "Low-Level Memory Operations", """
<p>Beyond allocation itself: pointer arithmetic, custom allocators, garbage collection, and object
pools &mdash; the deep end of the pool, useful to understand even when you never dive in.</p>""", []),

    (4, "Pointer Arithmetic", """
<p>The compiler scales pointer math by the pointed-to type: <code>ptr + 1</code> moves
<code>sizeof(T)</code> bytes. <code>myArray[2] = 33</code> and <code>*(myArray + 2) = 33</code> are
equivalent &mdash; but the real power of <code>myArray + 2</code> is that it&rsquo;s still an
<code>int*</code>, a window onto a smaller array. With wide strings, <code>toCaps(myString + 7)</code>
passes just the &ldquo;World&rdquo; half, and <code>wchar_t</code> scaling is automatic. Subtracting
two pointers of the same type yields the number of <em>elements</em> between them, not bytes.</p>""", []),

    (4, "Custom Memory Management", """
<p>For 99% of cases (some say 100%), built-in <code>new</code>/<code>delete</code> suffice. Under
extreme constraints or special conditions (shared memory), a class can carve up one large block
itself, dodging the per-allocation bookkeeping overhead &mdash; a big win for enormous numbers of
small objects. This means overloading <code>operator new</code>/<code>delete</code> (Chapter 15).</p>""", []),

    (4, "Garbage Collection", """
<p>In C#/Java the runtime reclaims unreachable objects automatically. C++ has no built-in GC;
instead, smart pointers (<code>shared_ptr</code>) deliver similar behavior: the resource dies with
its last owner. You <em>can</em> implement mark-and-sweep (scan every pointer, free the unmarked)
&mdash; but done wrong it&rsquo;s worse than <code>delete</code>, and even done right, GC has
downsides: collector pauses can make the program unresponsive, and destructors become
non-deterministic (files stay open, locks stay held until some indeterminate collection). Prefer
researched GC libraries if you really need one.</p>""", []),

    (4, "Object Pools", """
<p>GC is buying picnic plates and leaving the used ones for someone else to throw away;
<strong>object pools</strong> are recycling: pre-allocate a reasonable number of objects and reuse
them after &ldquo;cleaning.&rdquo; Ideal when you need many same-type objects over time and
construction is expensive (Chapter 29 covers the performance angle).</p>""", []),

    (3, "Common Memory Pitfalls", """
<p>Manual <code>new</code>/<code>delete</code> and low-level operations invite errors; every leak
or bad pointer has its own nuances and there is no magic bullet &mdash; but the categories below
cover most of the territory, along with tools to detect them.</p>""", []),

    (4, "Underallocating Data Buffers and Out-of-Bounds Memory Access", """
<p>Buffer overruns: the <code>strcat</code> loop below happily writes past
<code>buffer[1024]</code> &mdash; <code>strcat</code> gives no guarantees. The same class of bug is
writing one past the end of an array (<code>values[10]</code> on a 10-element array &mdash; see the
exercises). The cure: use containers that know their bounds (<code>std::string</code>,
<code>std::vector</code>, <code>std::span</code>&hellip;) instead of raw buffers.</p>""", []),

    (4, "Memory Leaks", """
<p>In modern C++, there are no memory leaks &mdash; as long as you stay on-road with
<code>std::vector</code>, <code>string</code>, and friends. Off-road, a leak is memory allocated
and never released; once you lose the last pointer to it, it&rsquo;s gone forever. Beware: even a
class with a perfect constructor/destructor pair leaks if an out-parameter pointer is overwritten
without deleting the old object first (listing below).</p>""", []),

    (5, "Finding and Fixing Memory Leaks in Windows with Visual C++", """
<p>Visual C++&rsquo;s CRT debug heap: define <code>_CRTDBG_MAP_ALLOC</code> and include
<code>&lt;crtdbg.h&gt;</code>; redirect <code>new</code> to <code>DBG_NEW</code> (recording file and
line); call <code>_CrtSetDbgFlag</code> with <code>_CRTDBG_LEAK_CHECK_DF</code> &mdash; at exit the
report names each leaked block, its allocation order id, file, and line (output below). Use
<code>_CrtSetBreakAlloc(147)</code> to break at the allocation numbered 147 and catch the leak in
the debugger.</p>""", []),

    (5, "Finding and Fixing Memory Leaks in Linux with Valgrind", """
<p>On Linux (and other Unixes) run the program under <code>valgrind</code>: it reports still
reachable and definitely lost blocks with the allocation call stack (sample output below), plus
out-of-bounds accesses and other errors &mdash; no code changes needed.</p>""", []),

    (4, "Double-Deletion and Invalid Pointers", """
<p>After <code>delete</code>, a pointer dangles; deleting again may free memory that has since been
reallocated to someone else. Both bugs hide well &mdash; quick successive deletes may
&ldquo;work&rdquo; indefinitely, and a just-deleted object is usually still intact &mdash; but the
allocator owes you nothing. Rule: set pointers to <code>nullptr</code> after
<code>delete</code> (deleting <code>nullptr</code> is safe), and use leak detectors, which usually
catch double deletion too.</p>""", []),

    (3, "Smart Pointers", """
<p>The recommended way out: a smart pointer owns a dynamically allocated resource and frees it
automatically when it goes out of scope or is reset &mdash; as locals, as data members, or when
passing ownership between functions. Templates make them type safe for any pointer type, and
operator overloading (<code>*</code>, <code>-&gt;</code>, <code>[]</code>) makes them feel like raw
pointers. Two ownership flavors in the Standard Library:
<code>std::unique_ptr</code> (sole owner) and <code>std::shared_ptr</code> (shared owner, freed by
the last one standing).</p>""", []),

    (4, "unique_ptr", """
<p><code>unique_ptr</code> has unique ownership semantics: when it dies, the resource dies &mdash;
no copies allowed, ownership only moves (Chapter 9).</p>""", []),

    (5, "Creating unique_ptrs", """
<p>Prefer <code>make_unique&lt;Simple&gt;()</code> over <code>unique_ptr&lt;Simple&gt; { new
Simple{} }</code>: it&rsquo;s concise and exception-safe (a function call like
<code>foo(unique_ptr&lt;Simple&gt;{ new Simple{} }, unique_ptr&lt;Bar&gt;{ new Bar{ data() } })</code>
can leak if argument evaluation interleaves badly; the <code>make_unique</code> form cannot).
Compare the three little functions below: <code>leaky()</code> never releases;
<code>couldBeLeaky()</code> releases only on the happy path (an exception before
<code>delete</code> leaks); <code>notLeaky()</code> with <code>make_unique</code> is safe no matter
how it exits.</p>""", []),

    (5, "Using unique_ptrs", """
<p>Dereference with <code>-&gt;</code> or <code>(*ptr)</code> like a raw pointer. Pass raw access to
non-owning code via <code>.get()</code> (ownership stays put). <code>.reset()</code> frees (and can
replace) the resource; <code>.release()</code> gives up ownership &mdash; then <em>you</em> must
<code>delete</code> the returned raw pointer. Moving a <code>unique_ptr</code> into a member (the
<code>Foo</code> example) transfers ownership cleanly &mdash; the whole point of the type.</p>""", []),

    (5, "unique_ptr and C-Style Arrays", """
<p><code>make_unique&lt;int[]&gt;(10)</code> (or <code>unique_ptr&lt;int[]&gt;</code>) manages a
dynamic array and uses <code>delete[]</code> correctly; elements are indexed as usual
(<code>myVariableSizedArray[1] = 123</code>). Prefer, again, <code>std::vector</code> when you
can.</p>""", []),

    (5, "Custom Deleters", """
<p>For resources not acquired with plain <code>new</code>, give the smart pointer a deleter:
<code>unique_ptr&lt;int, decltype(&amp;my_free)&gt; { my_alloc(42), my_free }</code> (listings
below). The deleter becomes part of the pointer&rsquo;s type, so different deleters are different
types &mdash; each with zero overhead when it&rsquo;s a plain function pointer or lambda.</p>""", []),

    (4, "shared_ptr", """
<p><code>shared_ptr</code> allows several smart pointers to refer to the same resource; the last one
destroyed frees it.</p>""", []),

    (5, "Creating and Using shared_ptrs", """
<p>Create with <code>make_shared&lt;Simple&gt;()</code> (preferred &mdash; one allocation for object
and control block) or from a raw pointer. Shared pointers also accept custom deleters &mdash; e.g.
<code>shared_ptr&lt;int&gt; { my_alloc(42), my_free }</code>, or wrapping a C <code>FILE*</code> with
an <code>fclose</code>-ing deleter (listing below), so even C handles get RAII treatment.</p>""", []),

    (5, "The Need for Reference Counting", """
<p>How does the last owner know it&rsquo;s last? <strong>Reference counting</strong>: every copy
increments a counter, every destruction decrements it, and zero triggers the free. This kills the
double-deletion problem of raw pointer copies (listings below): <code>smartPtr1</code>/<code>smartPtr2</code>
free the <code>Simple</code> exactly once. Caveat: it works only when no raw pointers meddle &mdash;
wrapping the <em>same</em> raw pointer in two <code>shared_ptr</code>s double-counts and double-frees
(ctor once, dtor twice &mdash; output below). The same trap exists for
<code>unique_ptr</code>.</p>""", []),

    (5, "Casting a shared_ptr", """
<p>Cast <code>shared_ptr</code>s with the smart-pointer casts
<code>const_pointer_cast()</code>, <code>dynamic_pointer_cast()</code>,
<code>static_pointer_cast()</code>, <code>reinterpret_pointer_cast()</code> &mdash; mirroring
<code>const_cast</code>/<code>dynamic_cast</code>/<code>static_cast</code>/<code>reinterpret_cast</code>
(Chapter 10). These work only with <code>shared_ptr</code>, not <code>unique_ptr</code>.</p>""", []),

    (5, "Aliasing", """
<p>A <code>shared_ptr</code> can <em>own</em> one object but <em>point to</em> another (typically a
member of it): <code>shared_ptr&lt;int&gt; { foo, &amp;foo-&gt;m_data }</code> keeps the whole
<code>Foo</code> alive while handing out an <code>int</code> view. The owned pointer feeds the
reference count; the stored pointer is what <code>*</code>/<code>get()</code> return; the
<code>Foo</code> is destroyed only when both smart pointers are gone.</p>""",
     [("WARNING", "In modern C++ code, raw pointers are allowed only if there is no ownership "
                  "involved! If there is ownership involved, use unique_ptr by default, and "
                  "shared_ptr if ownership needs to be shared. Additionally, use make_unique() and "
                  "make_shared() to create these smart pointers. By doing so, there should be "
                  "almost no need to directly call the new operator, and there should never be a "
                  "need to call delete.")]),

    (4, "weak_ptr", """
<p><code>weak_ptr</code> observes a <code>shared_ptr</code>-managed resource <em>without</em> owning
it &mdash; so it neither extends the lifetime nor destroys the resource. Use it to ask &ldquo;is it
still alive?&rdquo;: <code>lock()</code> returns a <code>shared_ptr</code> (or <code>nullptr</code>
if already freed), or constructing a <code>shared_ptr</code> from a <code>weak_ptr</code> throws
<code>std::bad_weak_ptr</code> if it&rsquo;s gone. The example below checks the resource before and
after resetting the owning <code>shared_ptr</code> (output included).</p>""", []),

    (4, "Passing to Functions", """
<p>Accept a smart pointer <strong>only</strong> when ownership moves (take
<code>unique_ptr</code> by value, using move semantics) or is shared (take
<code>shared_ptr</code> by value). Otherwise &mdash; no ownership involved &mdash; take a reference
(or raw pointer if <code>nullptr</code> is a valid meaning). <code>const shared_ptr&lt;T&gt;&amp;</code>
or <code>const unique_ptr&lt;T&gt;&amp;</code> parameters almost never make sense.</p>""", []),

    (4, "Returning from Functions", """
<p>All three smart pointers return by value efficiently, thanks to copy elision (Chapter 1) and
move semantics (Chapter 9): <code>create()</code> below builds a <code>unique_ptr</code> and returns
it straight into the caller&rsquo;s hands &mdash; ownership transferred with zero fuss and no
possible leak.</p>""", []),

    (4, "enable_shared_from_this", """
<p>A member function of a <code>shared_ptr</code>-owned object sometimes needs to hand out a
<code>shared_ptr</code> to <em>this</em>. Deriving from
<code>std::enable_shared_from_this&lt;Foo&gt;</code> and calling
<code>shared_from_this()</code> safely shares the existing ownership (listing below). Never write
<code>shared_ptr&lt;Foo&gt;(this)</code> (the &ldquo;completely wrong&rdquo; counter-example): it
creates a second, independent reference count &mdash; and a double free.</p>""", []),

    (4, "Interoperability of Smart Pointers with C-Style Functions", """
<p>Old C APIs return error codes and fill output parameters
(<code>errorcode my_alloc(int value, int** data)</code>) &mdash; work the smart pointer in with
<code>.reset()</code>, or use C++23&rsquo;s <code>std::inout_ptr()</code> (in
<code>&lt;memory&gt;</code>), which adapts the smart pointer directly to the
<code>T**</code> parameter (listings below).</p>""", []),

    (4, "The Old and Removed auto_ptr", """
<p>The pre-C++11 <code>auto_ptr</code> was a flawed smart pointer (it broke down inside Standard
Library containers): deprecated in C++11 and removed in C++17, replaced by
<code>unique_ptr</code>/<code>shared_ptr</code>. It is mentioned only so you recognize it in old
code &mdash; and never use it.</p>""",
     [("WARNING", "Never use the old auto_ptr smart pointer! Instead, use unique_ptr by default or "
                  "shared_ptr if you need shared ownership.")]),

    (3, "Summary", """
<p>Two key takeaways: understand how pointers work under the hood (the memory picture, decay,
arithmetic), and avoid raw pointers whenever ownership is involved &mdash; use safe C++
alternatives: <code>string</code>, <code>vector</code>, and the smart pointers. With those, and
memory-checking tools for the off-road moments, dynamic memory stops being a bug factory.</p>""", []),

    (3, "Exercises", """
<p>Four exercises (solutions at <code>wiley.com/go/proc++6e</code>):</p>
<ol class="exercises">
<li>List every problem with the code below (the array snippet &mdash; fixing it is Exercise 7-2).</li>
<li>Rewrite the Exercise 7-1 snippet using modern, safe C++.</li>
<li>Write a basic class to store a 3-D point (x, y, z) &mdash; with everything this chapter
taught about members that manage memory.</li>
<li>The <code>fillWithM()</code> function below appeared under out-of-bounds access &mdash; analyze
and fix it.</li>
</ol>""", []),
]

FIGURES = {
    "How to Picture Memory": [
        ("work/ch7/images/figure_7_1.png",
         "Figure 7.1: Memory after int i { 7 } \u2014 the value 7 in a single stack cell."),
        ("work/ch7/images/figure_7_2.png",
         "Figure 7.2: Memory after allocating an int on the free store \u2014 ptr lives on the stack and points to the free-store int."),
        ("work/ch7/images/figure_7_3.png",
         "Figure 7.3: Two levels of indirection \u2014 a stack handle pointing to a free-store pointer, which points to the free-store int."),
    ],
    "Using new and delete": [
        ("work/ch7/images/figure_7_4.png",
         "Figure 7.4: new allocates enough free-store memory to hold an int and returns its address."),
    ],
    "Arrays of Primitive Types": [
        ("work/ch7/images/figure_7_5.png",
         "Figure 7.5: A stack-based array in memory \u2014 five contiguous cells."),
        ("work/ch7/images/figure_7_6.png",
         "Figure 7.6: A free-store array \u2014 similar, but the block is reached through a pointer on the stack."),
    ],
    "Arrays of Objects": [
        ("work/ch7/images/figure_7_7.png",
         "Figure 7.7: Memory diagram for an array of Simple objects \u2014 no different from an array of basic types."),
    ],
    "Multidimensional Arrays": [
        ("work/ch7/images/figure_7_8.png",
         "Figure 7.8: A stack-based 3x3 board as one contiguous block of nine cells."),
        ("work/ch7/images/figure_7_9.png",
         "Figure 7.9: board[0] refers to the first highlighted subarray."),
        ("work/ch7/images/figure_7_10.png",
         "Figure 7.10: board[0][1] \u2014 the second subscript picks the cell within the subarray."),
        ("work/ch7/images/figure_7_11.png",
         "Figure 7.11: A dynamically allocated 2x2 board \u2014 board is a char** on the stack; board[0]/board[1] point to the two row arrays in the free store."),
    ],
    "A Mental Model for Pointers": [
        ("work/ch7/images/figure_7_12.png",
         "Figure 7.12: A two-by-two grid in the free store (illustrative addresses) \u2014 a pointer is just a note with one of those addresses."),
    ],
}
