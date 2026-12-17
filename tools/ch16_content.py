# -*- coding: utf-8 -*-
"""Summary content for Chapter 16 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 16, &ldquo;Overview of the C++ Standard
Library&rdquo;</strong> (pages 671&ndash;704) &mdash; the tour of the most important
library you will use. Its heart is generic containers and algorithms (the old
&ldquo;STL&rdquo;), designed for speed and orthogonality. The chapter first states the
coding principles (templates, operator overloading), then surveys the components
&mdash; strings, regex, streams, smart pointers, exceptions, numerics (constants,
integer comparisons, bit manipulation), chrono, random, vocabulary types, filesystem,
multithreading, type traits, feature-test macros, source_location, stacktrace &mdash;
and then the big two: <strong>containers</strong> (sequential, views, adapters,
associative, hash, flat, bitset &mdash; with a performance table) and
<strong>algorithms</strong> (100+ in categories from searching to numeric processing),
closed by the ranges library and what the library is missing.</p>
<ul class="chapter-bullets">
<li>Coding principles: templates and operator overloading</li>
<li>Component tour: strings to stack traces</li>
<li>Containers: every data structure with big-O guidance &mdash; vector is the default</li>
<li>Algorithms: categorized reference of 100+ generic algorithms</li>
<li>Ranges library and what&rsquo;s missing (thread safety, trees/graphs)</li>
</ul>
"""

SECTIONS = [
    (3, "Coding Principles", """
<p>The Standard Library is built on two C++ pillars &mdash; templates and operator
overloading &mdash; and lives in the <code>std</code> namespace (or subnamespaces). It
also repackages most C11 headers as <code>&lt;c...&gt;</code> (<code>&lt;cstdio&gt;</code>
etc. &mdash; prefer the C++ equivalents; <code>&lt;ccomplex&gt;</code>,
<code>&lt;ctgmath&gt;</code>, <code>&lt;ciso646&gt;</code>, <code>&lt;cstdalign&gt;</code>,
<code>&lt;cstdbool&gt;</code> are gone since C++20, and C headers aren&rsquo;t guaranteed
importable &mdash; use <code>#include</code>). Mastering the library saves immeasurable
time over hand-written containers and algorithms.</p>
""", []),
    (4, "Use of Templates", """
<p>Templates enable generic programming: the template author specifies the requirements
(an operator, a copy constructor&hellip;) and uses only those; the object author supplies
them. Even if you never write templates, you need their syntax to use the library
&mdash; (re)read Chapter 12 first if needed.</p>
""", []),
    (4, "Use of Operator Overloading", """
<p>The library overloads operators extensively (<code>+</code> on strings,
<code>[]</code> on maps, <code>&lt;&lt;</code> on streams&hellip;). Chapter 9 covers
the basics you need; Chapter 15 the details.</p>
""", []),
    (3, "Overview of the C++ Standard Library", """
<p>A design-level tour of the components; the coding details live in the chapters that
follow (and Appendix C lists all headers). Two guiding ideas: performance (containers and
algorithms should match or beat hand-written code) and orthogonality (any algorithm works
with any container via iterators/ranges).</p>
""", []),
    (4, "Strings", """
<p><code>std::string</code> (<code>&lt;string&gt;</code> &mdash; really a
<code>basic_string&lt;char&gt;</code> alias) replaces C strings with memory management,
bounds checking, comparison, concatenation and manipulation;
<code>string_view</code> (<code>&lt;string_view&gt;</code>) is a non-copying read-only
view usable as a drop-in for <code>const string&amp;</code>. Unicode/localization live in
<code>&lt;locale&gt;</code> (Chapter 21); type-safe formatting via
<code>std::format()</code> (<code>&lt;format&gt;</code>) with C++23
<code>print()</code>/<code>println()</code> helpers (Chapter 2).</p>
""", []),
    (4, "Regular Expressions", """
<p><code>&lt;regex&gt;</code> provides pattern matching, searching and replacement in
strings &mdash; text processing made easy (Chapter 21).</p>
""", []),
    (4, "I/O Streams", """
<p>The stream model reads/writes built-in and custom types from/to files, console and
strings &mdash; <code>&lt;fstream&gt;</code>, <code>&lt;iomanip&gt;</code>,
<code>&lt;ios&gt;</code>, <code>&lt;iosfwd&gt;</code>, <code>&lt;iostream&gt;</code>,
<code>&lt;istream&gt;</code>, <code>&lt;ostream&gt;</code>, <code>&lt;sstream&gt;</code>,
<code>&lt;streambuf&gt;</code>, <code>&lt;strstream&gt;</code>, and C++23
<code>&lt;spanstream&gt;</code> (Chapter 13).</p>
""", []),
    (4, "Smart Pointers", """
<p>Manual memory management fails in three classic ways &mdash; leaks (never deleted),
dangling pointers (deleted while still referenced), double deletion. The fixes:
<code>unique_ptr</code>, <code>shared_ptr</code>, <code>weak_ptr</code>
(<code>&lt;memory&gt;</code>, Chapter 7).</p>
""", []),
    (4, "Exceptions", """
<p>The standard exception hierarchy (<code>&lt;exception&gt;</code>,
<code>&lt;stdexcept&gt;</code>, <code>&lt;system_error&gt;</code>) &mdash; use it as-is
or derive your own types (Chapter 14).</p>
""", []),
    (4, "Standard Integer Types", """
<p><code>&lt;cstdint&gt;</code> defines exact-width integers
(<code>int8_t</code>&hellip;<code>uint64_t</code>) with min/max macros &mdash; essential
for cross-platform code (Chapter 34).</p>
""", []),
    (4, "Numerics Library", """
<p>Math functions (<code>abs()</code>, <code>remainder()</code>, <code>fma()</code>,
trig, special functions like Bessel and elliptic integrals; <code>lerp(a,b,t)</code>
interpolates) in <code>&lt;cmath&gt;</code>/<code>&lt;cstdlib&gt;</code> &mdash; many
<code>constexpr</code> since C++23. <code>&lt;numeric&gt;</code> adds
<code>gcd()</code>/<code>lcm()</code> and <code>midpoint()</code>;
<code>&lt;complex&gt;</code> the complex numbers; <code>&lt;ratio&gt;</code> exact
compile-time rationals (Chapter 22); <code>&lt;valarray&gt;</code> numeric
vector/matrix building blocks (not covered further). The
<code>std::numbers</code> constants (<code>&lt;numbers&gt;</code>):</p>
""", [('Note', """
<table class="booktable">
<tr><th>Constant</th><th>Description</th><th>Approximation</th></tr>
<tr><td><code>pi</code></td><td>The value of pi (&pi;)</td><td>3.141592653589793</td></tr>
<tr><td><code>inv_pi</code></td><td>The inverse of pi</td><td>0.3183098861837907</td></tr>
<tr><td><code>sqrt2</code></td><td>The square root of 2</td><td>1.4142135623730951</td></tr>
<tr><td><code>e</code></td><td>Euler&rsquo;s number e</td><td>2.718281828459045</td></tr>
<tr><td><code>phi</code></td><td>The golden ratio</td><td>1.618033988749895</td></tr>
</table>
""")]),
    (4, "Integer Comparisons", """
<p><code>std::cmp_equal()</code>, <code>cmp_not_equal()</code>,
<code>cmp_less()</code>, <code>cmp_less_equal()</code>,
<code>cmp_greater()</code>, <code>cmp_greater_equal()</code>
(<code>&lt;utility&gt;</code>) compare integers <strong>safely across signed/unsigned</strong>
&mdash; the classic trap: <code>-1 &gt; 0u</code> is <code>true</code> (the -1 converts
to a huge unsigned), while <code>cmp_greater(-1, 0u)</code> correctly reports
<code>false</code>:</p>
""", []),
    (4, "Bit Manipulation", """
<p><code>&lt;bit&gt;</code> provides bit utilities (all take an unsigned integral first
argument):</p>
""", [('Note', """
<table class="booktable">
<tr><th>Function</th><th>Description</th></tr>
<tr><td><code>has_single_bit()</code></td><td>Returns true if a given value contains only a single bit, that is, is an integral power of two.</td></tr>
<tr><td><code>bit_ceil()</code></td><td>Returns the smallest integral power of two greater than or equal to a given value.</td></tr>
<tr><td><code>bit_floor()</code></td><td>Returns the largest integral power of two smaller than or equal to a given value.</td></tr>
<tr><td><code>bit_width()</code></td><td>Returns the number of bits needed to store a given value.</td></tr>
<tr><td><code>rotl()</code>, <code>rotr()</code></td><td>Rotates the bits of a given value to the left or right respectively over a given number of positions.</td></tr>
<tr><td><code>countl_zero()</code>, <code>countl_one()</code></td><td>Returns the number of consecutive zero or one bits respectively in a given value starting from the left, that is, starting with the most-significant bit.</td></tr>
<tr><td><code>countr_zero()</code>, <code>countr_one()</code></td><td>Returns the number of consecutive zero or one bits, respectively, in a given value starting from the right, that is, starting with the least-significant bit.</td></tr>
<tr><td><code>popcount()</code></td><td>Returns the number of one bits in a given value.</td></tr>
<tr><td><code>byteswap()</code></td><td>Reverses the individual bytes of integral types. (C++23)</td></tr>
</table>
""")]),
    (4, "Time and Date Utilities", """
<p><code>&lt;chrono&gt;</code> covers durations, clocks, calendars, time zones and
conversion between them; <code>&lt;ctime&gt;</code> keeps the C-style utilities
(Chapter 22).</p>
""", []),
    (4, "Random Numbers", """
<p>Beyond the low-quality <code>srand()</code>/<code>rand()</code>: since C++11
<code>&lt;random&gt;</code> offers engines, engine adapters and distributions (normal,
negative exponential, &hellip;) for high-quality pseudo-random numbers (Chapter 23).</p>
""", []),
    (4, "Initializer Lists", """
<p><code>&lt;initializer_list&gt;</code> powers brace-initializer arguments &mdash;
functions taking a variable number of values (Chapter 1).</p>
""", []),
    (4, "Pair and Tuple", """
<p><code>std::pair</code> (<code>&lt;utility&gt;</code>) stores two heterogeneous
values; <code>std::tuple</code> (<code>&lt;tuple&gt;</code>) generalizes to a fixed-size
compile-time sequence of heterogeneous values (Chapters 1 and 24). Containers, by
contrast, are homogeneous.</p>
""", []),
    (4, "Vocabulary Types", """
<p>Types used as freely as <code>int</code> &mdash; safer, more efficient code:
<code>vector</code>, <code>string</code>, <code>unique_ptr</code>,
<code>shared_ptr</code>, <code>optional</code> (a value or nothing &mdash; with monadic
chaining in C++23) and, from Chapter 24: <code>variant</code> (one of a fixed set of
types), <code>any</code> (any type), <code>tuple</code>, and C++23&rsquo;s
<code>expected</code> (a value <em>or</em> an error &mdash; ideal function return
type).</p>
""", []),
    (4, "Function Objects", """
<p>Classes with <code>operator()</code> &mdash; used as algorithm predicates.
<code>&lt;functional&gt;</code> ships predefined function objects and combinators
(Chapter 19).</p>
""", []),
    (4, "Filesystem", """
<p><code>&lt;filesystem&gt;</code> (<code>std::filesystem</code>): portable paths,
directory iteration, file queries and metadata (Chapter 13).</p>
""", []),
    (4, "Multithreading", """
<p>Building blocks for multicore code: <code>thread</code>/<code>jthread</code>
(auto-join, cancellable) in <code>&lt;thread&gt;</code>; <code>&lt;atomic&gt;</code>
thread-safe data access against data races; <code>&lt;mutex&gt;</code>,
<code>&lt;condition_variable&gt;</code>, semaphores/latches/barriers
(<code>&lt;semaphore&gt;</code>, <code>&lt;latch&gt;</code>,
<code>&lt;barrier&gt;</code>) for synchronization; and the easier
<code>async</code>/<code>future</code> (<code>&lt;future&gt;</code>) for
compute-and-return (Chapter 27).</p>
""", []),
    (4, "Type Traits", """
<p><code>&lt;type_traits&gt;</code>: compile-time type information &mdash; the
engine of advanced templates (Chapter 26).</p>
""", []),
    (4, "Standard Library Feature-Test Macros", """
<p>Library features get macros like <code>__cpp_lib_concepts</code>,
<code>__cpp_lib_ranges</code>, <code>__cpp_lib_filesystem</code>,
<code>__cpp_lib_constexpr_vector</code>&hellip; (value = <code>YYYYMM</code> the feature
was added, e.g. <code>__cpp_lib_filesystem</code> = 201703). Unlike core-language
macros, these live in <code>&lt;version&gt;</code> &mdash; and since macros are invisible
to <code>import std;</code>, you need <code>import &lt;version&gt;;</code> or
<code>#include &lt;version&gt;</code>:</p>
""", []),
    (4, "<version>", """
<p><code>&lt;version&gt;</code> exposes implementation-dependent library information
(version number, release date, copyright) and all Standard Library feature-test
macros.</p>
""", []),
    (4, "Source Location", """
<p><code>std::source_location</code> (<code>&lt;source_location&gt;</code>) replaces
<code>__FILE__</code>/<code>__LINE__</code> for logging and exception throw-sites
(Chapter 14).</p>
""", []),
    (4, "Stack Trace", """
<p><code>&lt;stacktrace&gt;</code> (<code>std::stacktrace</code>,
<code>stacktrace_entry</code>) captures and inspects the call stack at any moment
(Chapter 14).</p>
""", []),
    (4, "Containers", """
<p>Standard data structures &mdash; never write a linked list or queue again. All
containers are class templates holding <em>homogeneous</em> elements (wrap
<code>any</code>/<code>variant</code> for heterogeneity); the standard fixes the
interface <em>and</em> performance requirements, not the implementation.</p>
<p><strong>Sequential</strong> &mdash; <code>vector</code> (contiguous, grows; amortized
O(1) push at the end, O(1) access &mdash; <em>your default container</em>, often faster
than lists even for mid-inserts thanks to cache locality; <code>vector&lt;bool&gt;</code>
space-optimized specialization), <code>list</code> (doubly linked; O(1) insert/delete
once positioned, O(N) lookup), <code>forward_list</code> (singly linked, less memory),
<code>deque</code> (fast insert/delete at both ends, O(1) access; not contiguous),
<code>array</code> (fixed-size C-array replacement: knows its size, stack-friendly).
<strong>Sequential views</strong> &mdash; <code>span</code> (read or read/write view over
contiguous data; prefer <code>span&lt;const T&gt;</code> parameters), <code>mdspan</code>
(multidimensional view). <strong>Container adapters</strong> &mdash; <code>queue</code>
(FIFO &mdash; bank-customer simulation), <code>priority_queue</code> (serve by priority
&mdash; the business-customer lane), <code>stack</code> (FILO/LIFO &mdash; newest error
first); built atop <code>vector</code>/<code>list</code>/<code>deque</code>.
<strong>Ordered associative</strong> &mdash; <code>set</code>/<code>multiset</code>
(unique / duplicate-friendly sorted elements; O(log N) insert/delete/lookup; elements
immutable &mdash; erase+insert to change), <code>map</code>/<code>multimap</code>
(sorted key/value associative arrays with <code>operator[]</code>).
<strong>Unordered (hash)</strong> &mdash; <code>unordered_map</code>/<code>unordered_multimap</code>
(<code>&lt;unordered_map&gt;</code>), <code>unordered_set</code>/<code>unordered_multiset</code>
(<code>&lt;unordered_set&gt;</code>): average O(1) everything, unsorted (&ldquo;hash_&rdquo;
names clash with third-party libraries &mdash; hence &ldquo;unordered&rdquo;).
<strong>Flat adapters (C++23)</strong> &mdash; <code>flat_set</code>/<code>flat_multiset</code>,
<code>flat_map</code>/<code>flat_multimap</code>: associative interfaces over sorted
sequential containers &mdash; cache-friendly, near drop-in for the ordered ones (no
node operations). <strong>bitset</strong> &mdash; fixed-size N-bit flag sequence,
any N (not an element container). Strings are containers too &mdash; some algorithms
work on them directly.</p>
""", [('Note', """
<table class="booktable">
<tr><th>Name</th><th>Type</th><th>Insert</th><th>Delete</th><th>Lookup</th></tr>
<tr><td><code>vector</code></td><td>Sequential</td><td>Amortized O(1) at the end; O(N) otherwise</td><td>O(1) at the end; O(N) otherwise</td><td>O(1)</td></tr>
<tr><td><code>list</code></td><td>Sequential</td><td>O(1) at the beginning and the end, and once positioned</td><td>O(1) at the beginning and the end, and once positioned</td><td>O(1) first or last; O(N) otherwise</td></tr>
<tr><td><code>forward_list</code></td><td>Sequential</td><td>O(1) at the beginning, and once positioned</td><td>O(1) at the beginning, and once positioned</td><td>O(1) first element; O(N) otherwise</td></tr>
<tr><td><code>deque</code></td><td>Sequential</td><td>O(1) at the beginning or end; O(N) otherwise</td><td>O(1) at the beginning or end; O(N) otherwise</td><td>O(1)</td></tr>
<tr><td><code>array</code></td><td>Sequential</td><td>N/A</td><td>N/A</td><td>O(1)</td></tr>
<tr><td><code>queue</code></td><td>Container adapter</td><td colspan="2">Depends on underlying container; O(1) for list and deque</td><td>N/A</td></tr>
<tr><td><code>priority_queue</code></td><td>Container adapter</td><td colspan="2">Depends on underlying container; amortized O(log N) for vector, O(log N) for deque</td><td>N/A</td></tr>
<tr><td><code>stack</code></td><td>Container adapter</td><td colspan="2">Depends on underlying container; O(1) for list and deque, amortized O(1) for vector</td><td>N/A</td></tr>
<tr><td><code>set</code>, <code>multiset</code></td><td>Sorted associative</td><td>O(log N)</td><td>O(log N)</td><td>O(log N)</td></tr>
<tr><td><code>map</code>, <code>multimap</code></td><td>Sorted associative</td><td>O(log N)</td><td>O(log N)</td><td>O(log N)</td></tr>
<tr><td><code>unordered_map</code>, <code>unordered_multimap</code></td><td>Unordered associative / hash table</td><td>Average O(1); worst O(N)</td><td>Average O(1); worst O(N)</td><td>Average O(1); worst O(N)</td></tr>
<tr><td><code>unordered_set</code>, <code>unordered_multiset</code></td><td>Unordered associative / hash table</td><td>Average O(1); worst O(N)</td><td>Average O(1); worst O(N)</td><td>Average O(1); worst O(N)</td></tr>
<tr><td><code>flat_set</code>, <code>flat_multiset</code></td><td>Flat set adapter (C++23)</td><td>O(N)</td><td>O(N)</td><td>O(log N)</td></tr>
<tr><td><code>flat_map</code>, <code>flat_multimap</code></td><td>Flat map adapter (C++23)</td><td>O(N)</td><td>O(N)</td><td>O(log N)</td></tr>
<tr><td><code>bitset</code></td><td>Special</td><td>N/A</td><td>N/A</td><td>O(1)</td></tr>
</table>
<p><strong>When to use:</strong> <code>vector</code> by default (only switch after a
profiler says so); <code>list</code>/<code>forward_list</code> rarely; <code>deque</code>
when both ends need fast insert/remove; <code>array</code> for fixed-size collections;
<code>queue</code> for FIFO, <code>priority_queue</code> for priority service,
<code>stack</code> for FILO; <code>set</code>/<code>map</code> for sorted keys with
equal O(log N) trade-offs; the unordered family when unsorted O(1) average beats
sorting; the flat adapters when cache-friendliness beats node-based containers;
<code>bitset</code> for flag collections.</p>
""")]),
    (4, "Algorithms", """
<p>100+ generic algorithms as function templates &mdash; deliberately <em>separate</em>
from containers (orthogonality), operating through iterators or ranges
(Chapter 17). Prefer a container&rsquo;s own member version of an algorithm when it
exists (<code>set::find()</code> beats the generic <code>find()</code>). Categories
(all in <code>&lt;algorithm&gt;</code> unless noted; linear complexity unless stated):</p>
<ul class="chapter-bullets">
<li><strong>Non-modifying &mdash; searching</strong> (unsorted sequences):
<code>adjacent_find()</code>, <code>find()</code>, <code>find_if()</code>,
<code>find_if_not()</code>, <code>find_first_of()</code> (O(N&middot;M)),
<code>find_end()</code>, <code>search()</code> (O(N&middot;M), optional
Boyer&ndash;Moore searchers), <code>search_n()</code></li>
<li><strong>Non-modifying &mdash; comparing:</strong> <code>equal()</code>,
<code>mismatch()</code>, <code>lexicographical_compare()</code>,
<code>lexicographical_compare_three_way()</code> (returns
<code>strong_ordering</code>/<code>weak_ordering</code>/<code>partial_ordering</code>)</li>
<li><strong>Non-modifying &mdash; counting:</strong> <code>all_of()</code>,
<code>any_of()</code>, <code>none_of()</code>, <code>count()</code>,
<code>count_if()</code></li>
<li><strong>Modifying:</strong> <code>copy()</code>, <code>copy_if()</code>,
<code>copy_n()</code>, <code>copy_backward()</code>, <code>fill()</code>,
<code>fill_n()</code>, <code>generate()</code>, <code>generate_n()</code>,
<code>move()</code>, <code>move_backward()</code>, <code>remove()</code>,
<code>remove_if()</code> (+ <code>remove_copy(_if)</code>), <code>replace()</code>,
<code>replace_if()</code> (+ <code>replace_copy(_if)</code>),
<code>reverse()</code> (+ <code>reverse_copy</code>), <code>rotate()</code> (+ copy),
<code>sample()</code>, <code>shift_left()</code>/<code>shift_right()</code>,
<code>shuffle()</code> (<code>random_shuffle()</code> removed in C++17),
<code>transform()</code>, <code>unique()</code> (+ <code>unique_copy</code>)</li>
<li><strong>Operational:</strong> <code>for_each()</code>,
<code>for_each_n()</code>; <strong>swap:</strong> <code>swap()</code>,
<code>iter_swap()</code>, <code>swap_ranges()</code></li>
<li><strong>Partitioning:</strong> <code>is_partitioned()</code>,
<code>partition()</code>, <code>stable_partition()</code> (linear&middot;logarithmic),
<code>partition_copy()</code>, <code>partition_point()</code> (logarithmic)</li>
<li><strong>Sorting</strong> (linear&middot;logarithmic): <code>is_sorted()</code>,
<code>is_sorted_until()</code>, <code>nth_element()</code>,
<code>partial_sort()</code> (+ copy), <code>sort()</code>,
<code>stable_sort()</code></li>
<li><strong>Binary search</strong> (sorted sequences, logarithmic):
<code>lower_bound()</code>, <code>upper_bound()</code>,
<code>equal_range()</code>, <code>binary_search()</code></li>
<li><strong>Set algorithms on sorted sequences:</strong> <code>includes()</code>,
<code>set_union()</code>, <code>set_intersection()</code>,
<code>set_difference()</code>, <code>set_symmetric_difference()</code>; plus
<code>inplace_merge()</code> (linear&middot;logarithmic) and
<code>merge()</code></li>
<li><strong>Heap</strong> (semi-sorted &ldquo;top is quick&rdquo; structure behind
<code>priority_queue</code>): <code>is_heap()</code>, <code>is_heap_until()</code>,
<code>make_heap()</code>, <code>sort_heap()</code> (linear&middot;logarithmic),
<code>push_heap()</code>/<code>pop_heap()</code> (logarithmic)</li>
<li><strong>Min/max:</strong> <code>clamp()</code>, <code>min()</code>,
<code>max()</code>, <code>minmax()</code>, <code>min_element()</code>,
<code>max_element()</code>, <code>minmax_element()</code></li>
<li><strong>Numerical processing</strong> (<code>&lt;numeric&gt;</code>):
<code>iota()</code>, <code>adjacent_difference()</code>,
<code>partial_sum()</code>, <code>exclusive_scan()</code>/<code>inclusive_scan()</code>
(nondeterministic summation order), <code>transform_(exclusive|inclusive)_scan()</code>,
<code>accumulate()</code>, <code>inner_product()</code> (vector dot product),
<code>reduce()</code> (parallel-friendly accumulate),
<code>transform_reduce()</code></li>
<li><strong>Permutations:</strong> <code>is_permutation()</code> (quadratic),
<code>next_permutation()</code>, <code>prev_permutation()</code> (lexicographical
permutation walking)</li>
</ul>
<p>The library&rsquo;s generality means many parameters exist for cases you may never
need &mdash; know what exists.</p>
""", []),
    (4, "Ranges Library", """
<p><code>&lt;ranges></code> (<code>std::ranges</code>) makes sequence work elegant:
no mismatched begin/end iterators, lazy range adapters (transform, filter) and
factories. Most algorithms have constrained range variants with concept-based
constraints &mdash; better error messages. C++23 adds ranges-only algorithms (linear):
<code>contains()</code>/<code>contains_subrange()</code>,
<code>starts_with()</code>/<code>ends_with()</code>,
<code>find_last()</code>/<code>find_last_if()</code>/<code>find_last_if_not()</code>,
and the fold family &mdash; <code>fold_left()</code>/<code>fold_left_first()</code>
(returns <code>optional</code>), <code>fold_right()</code>/<code>fold_right_last()</code>,
<code>fold_left_with_iter()</code>/<code>fold_left_first_with_iter()</code> (returning
<code>fold_left_with_iter_result</code>) (Chapters 17 and 20).</p>
""", []),
    (4, "What's Missing from the Standard Library", """
<p>Two notable gaps: no guaranteed <strong>thread safety</strong> for simultaneous
container access from multiple threads, and no generic <strong>tree or graph</strong>
structures (<code>map</code>/<code>set</code> are balanced trees inside, but the
interface doesn&rsquo;t expose it). The library is extensible (Chapter 25) &mdash; write
Standard-Library-compliant containers/algorithms or adopt a compliant third-party
library.</p>
""", []),
    (3, "Summary", """
<p>The C++ Standard Library subsumes the C library and adds strings, I/O, error handling,
generic containers, 100+ algorithms and the ranges library &mdash; as fast or faster
than hand-written code. The following chapters dig into each area: iterators and ranges
(17), containers (18), function objects and lambdas (19), algorithms (20), and
more.</p>
""", []),
    (3, "Exercises", """
<p>Four questions: (1) what should be your preferred container and why?
(<code>vector</code> &mdash; contiguous memory wins); (2) <code>map</code> vs
<code>unordered_map</code> (sorted O(log N) vs unsorted average O(1)); (3) what are
vocabulary types &mdash; and name the new ones (<code>variant</code>,
<code>any</code>, <code>tuple</code>, <code>optional</code>,
<code>expected</code>); (4) model the spring-loaded plate stack of a self-service
restaurant (a <code>stack</code> &mdash; LIFO).</p>
""", []),
]

FIGURES = {}
