# -*- coding: utf-8 -*-
"""Summary content for Chapter 17 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 17, &ldquo;Understanding Iterators and the Ranges
Library&rdquo;</strong> (pages 705&ndash;734) &mdash; the abstraction layer that lets any
algorithm work with any container. Iterators are glorified pointers with standard
interfaces and six capability categories (input, output, forward, bidirectional,
random access, contiguous); stream iterators turn I/O streams into iterator sources and
destinations; iterator adapters (insert, reverse, move) adapt containers and other
iterators. The second half covers the <strong>ranges library</strong>: constrained
algorithms with projections, lazily evaluated <strong>views</strong> composed into
pipelines with <code>|</code>, range <strong>factories</strong> that produce values on
demand, and C++23&rsquo;s <code>ranges::to()</code> for materializing views into
containers &mdash; functional-style code that states <em>what</em> you want, not
<em>how</em>.</p>
<ul class="chapter-bullets">
<li>Iterators: the six categories, begin/end, iterator_traits, tag dispatching</li>
<li>Stream iterators and the insert / reverse / move adapters</li>
<li>Constrained algorithms with projections (ranges::sort)</li>
<li>Views: lazy, nonowning pipelines composed with the pipe operator</li>
<li>Range factories and converting ranges into containers (C++23)</li>
</ul>
"""

SECTIONS = [
    (3, "Iterators", """
<p>The Standard Library uses the <em>iterator pattern</em>: each container supplies a
container-specific iterator &mdash; a &ldquo;glorified pointer&rdquo; that traverses its
elements &mdash; all adhering to standard interfaces. Iterators are easier to use
correctly than pointer arithmetic, can bounds-check in debug builds, and let the
container&rsquo;s internals change without touching iterator-based code. Basics:
<code>operator++</code> moves to the next element, <code>operator*</code>/<code>operator-&gt;</code>
access the element, <code>==</code>/<code>!=</code> compare, and some support
<code>operator--</code>. All iterators must be copy constructible, copy assignable,
destructible, and swappable. The standard defines <strong>six categories</strong>:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Iterator category</th><th>Operations required</th><th>Comments</th></tr>
<tr><td>Input (Read)</td><td><code>operator++, *, -&gt;, =, ==, !=</code>, copy constructor</td><td>Read-only access, forward only (no <code>--</code>); assignable, copyable, comparable.</td></tr>
<tr><td>Output (Write)</td><td><code>operator++, *, =</code>, copy constructor</td><td>Write-only access, forward only; assignable but <em>not</em> equality-comparable; <code>*iter = value</code>; no <code>operator-&gt;</code>; prefix and postfix <code>++</code>.</td></tr>
<tr><td>Forward</td><td>Input capabilities plus default constructor</td><td>Read access, forward only; assignable, copyable, comparable.</td></tr>
<tr><td>Bidirectional</td><td>Forward capabilities plus <code>operator--</code></td><td>Everything forward provides, plus moving backward; prefix and postfix <code>--</code>.</td></tr>
<tr><td>Random access</td><td>Bidirectional capability plus <code>operator+, -, +=, -=, &lt;, &gt;, &lt;=, &gt;=, []</code></td><td>Equivalent to raw pointers: pointer arithmetic, array indexing, all comparisons.</td></tr>
<tr><td>Contiguous</td><td>Random-access capability and physically adjacent elements in memory</td><td>Iterators of <code>std::array</code>, <code>vector</code> (not <code>vector&lt;bool&gt;</code>), <code>string</code>, <code>string_view</code>.</td></tr>
</table>
<p>There is no formal class hierarchy, but one can deduce the hierarchy shown in
Figure&nbsp;17.1: every contiguous iterator is also random access, and so on down to
input. Iterators that also satisfy the output requirements are <em>mutable</em>;
otherwise <em>constant</em>. Algorithms state their requirements with names like
<code>RandomAccessIterator</code> &mdash; but before the ranges library these were just
names: passing a bidirectional iterator where random access is needed compiles the
instantiation and then fails deep inside the algorithm (the book shows the resulting
MSVC&nbsp;C2676 error, panel below). Constrained algorithms fix this with concepts.</p>
""")]),
    (4, "Getting Iterators for Containers", """
<p>Every iterator-supporting container exposes <code>iterator</code> and
<code>const_iterator</code> (plus reverse variants). <code>begin()</code> returns an
iterator to the first element, <code>end()</code> to <em>one past the last</em> &mdash; a
<strong>half-open range</strong> <code>[begin, end)</code> that cleanly supports empty
ranges (<code>begin() == end()</code>). Members: <code>cbegin()/cend()</code> (const),
<code>rbegin()/rend()</code> (reverse), <code>crbegin()/crend()</code> (const reverse).
<code>&lt;iterator&gt;</code> adds global nonmember equivalents &mdash; prefer these:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Function name</th><th>Function synopsis</th></tr>
<tr><td><code>begin()</code>, <code>end()</code></td><td>Returns a non-const iterator to the first, and one past the last, element in a sequence</td></tr>
<tr><td><code>cbegin()</code>, <code>cend()</code></td><td>Returns a const iterator to the first, and one past the last, element in a sequence</td></tr>
<tr><td><code>rbegin()</code>, <code>rend()</code></td><td>Returns a non-const reverse iterator to the last, and one before the first, element in a sequence</td></tr>
<tr><td><code>crbegin()</code>, <code>crend()</code></td><td>Returns a const reverse iterator to the last, and one before the first, element in a sequence</td></tr>
</table>
<p>In generic code call them unqualified (panel below): <code>using std::begin;</code>
then <code>begin(...)</code> &mdash; argument-dependent lookup (ADL) finds
<code>std::begin</code> for standard containers and <em>your</em> specializations in your
own namespace, so custom types work without qualification. A sequence specified by two
iterators is called a <em>common range</em>.</p>
""")]),
    (4, "Iterator Traits", """
<p>Algorithm implementations often need to know about their iterators: the element type
for temporaries, or the category for dispatching. The <code>iterator_traits</code> class
template (<code>&lt;iterator&gt;</code>) exposes five aliases for an iterator type:
<code>value_type</code> (element type), <code>difference_type</code> (distance type),
<code>iterator_category</code> (<code>input_iterator_tag</code>,
<code>output_iterator_tag</code>, <code>forward_iterator_tag</code>,
<code>bidirectional_iterator_tag</code>, <code>random_access_iterator_tag</code>,
<code>contiguous_iterator_tag</code>), <code>pointer</code> and <code>reference</code>.
Accessing a dependent type requires <code>typename</code> &mdash; as in
<code>typename iterator_traits&lt;Iter&gt;::value_type</code> (panel below).</p>
""", []),
    (4, "Examples", """
<p>Iterating with explicit iterators: test the end of a common range with
<code>!=</code>, never <code>&lt;</code> &mdash; <code>!=</code> works for all iterator
categories while <code>&lt;</code> is not supported by bidirectional and forward
iterators. A helper like <code>myPrint(begin, end)</code> can be constrained with the
<code>input_iterator</code> concept (C++20); <code>myFind()</code> takes its search value
as <code>const typename iterator_traits&lt;Iter&gt;::value_type&amp;</code> and returns
the found iterator (or <code>end</code>), with <code>std::distance()</code> computing
positions.</p>
""", []),
    (4, "Function Dispatching Using Iterator Traits", """
<p>Library implementations of <code>std::advance()</code> use <em>function dispatching</em>:
tag-dispatch on <code>iterator_category</code> selects an implementation optimal for the
iterator (linear <code>++</code> loop for input, <code>++</code>/<code>--</code> for
bidirectional, single <code>+=</code> for random access). The panels show a simplified
<code>myAdvance()</code> built this way, and the far simpler C++20 rewrite using three
concept-constrained overloads (<code>input_iterator</code>,
<code>bidirectional_iterator</code>, <code>random_access_iterator</code>) &mdash; the
compiler picks the most specialized one.</p>
""", []),
    (3, "Stream Iterators", """
<p>Four iterator-like class templates treat input and output streams as iterator sources
and destinations, plugging streams directly into iterator-based algorithms:
<code>ostream_iterator</code> (output, writes each element plus a delimiter string to a
<code>basic_ostream</code>), <code>istream_iterator</code> (input, reads elements of a
type via <code>operator&gt;&gt;</code>; a default-constructed one is the end iterator),
<code>ostreambuf_iterator</code> and <code>istreambuf_iterator</code> (character-level
I/O on <code>basic_streambuf</code>).</p>
""", []),
    (4, "Output Stream Iterator: ostream_iterator", """
<p><code>ostream_iterator&lt;T&gt;</code> takes an output stream and a delimiter string.
Combined with a generic copy like <code>myCopy()</code> (constrained with
<code>input_iterator</code>/<code>output_iterator</code>), it can print a container with a
single call &mdash; no sizing or explicit loops.</p>
""", []),
    (4, "Input Stream Iterator: istream_iterator", """
<p><code>istream_iterator&lt;T&gt;</code> reads whitespace-separated values from an input
stream; end-of-stream (Windows: Ctrl+Z then Enter; Linux/macOS: Ctrl+D) makes it equal to
a default-constructed end iterator &mdash; so <code>sum(numbersIter, endIter)</code>
simply adds everything the user typed.</p>
""", []),
    (4, "Input Stream Iterator: istreambuf_iterator", """
<p>At the character level, <code>istreambuf_iterator&lt;char&gt;</code> over a
<code>ifstream</code> plus a default-constructed end iterator constructs a whole file into
a <code>string</code> in one statement.</p>
""", []),
    (3, "Iterator Adapters", """
<p>Special iterators defined in <code>&lt;iterator&gt;</code>. One group wraps a
<em>container</em> and is usually used as output iterators &mdash; the three insert
iterators. Another wraps <em>another iterator</em>, usually as input iterators:
<code>reverse_iterator</code> (reverses iteration order) and <code>move_iterator</code>
(dereferences to an rvalue reference so elements can be moved instead of copied). Writing
your own adapters is possible but out of scope.</p>
""", []),
    (4, "Insert Iterators", """
<p>Algorithms like <code>myCopy()</code> replace elements; insert iterators make them
<em>insert</em> instead, so the destination never needs to be pre-sized:
<code>back_insert_iterator</code> (calls <code>push_back()</code>),
<code>front_insert_iterator</code> (<code>push_front()</code>) and
<code>insert_iterator</code> (<code>insert(position, element)</code>, forwarding the
position hint). The last one enables using associative containers as destinations of
modifying algorithms &mdash; essential because keys must not be modified in place.
Helpers <code>back_inserter()</code>, <code>front_inserter()</code>,
<code>inserter()</code> create them; CTAD works directly on the class templates.</p>
""", []),
    (4, "Reverse Iterators", """
<p><code>reverse_iterator</code> adapts a bidirectional or random-access iterator to
iterate backward: <code>operator++</code> calls <code>operator--</code> underneath. Every
reversible container (all except <code>forward_list</code> and the unordered associative
containers) supplies <code>rbegin()</code>/<code>rend()</code>. Because the reverse
iterator refers to the element the base iterator is one past, getting at the same element
via <code>base()</code> requires subtracting one &mdash; the panel finds the <em>last</em>
22 by searching backward.</p>
""", []),
    (4, "Move Iterators", """
<p><code>move_iterator</code> turns copies into moves &mdash; when the source will be
destroyed anyway (Chapter&nbsp;9 move semantics). <code>std::make_move_iterator()</code>
(or CTAD with <code>move_iterator</code>) wraps begin/end, and constructing e.g. a vector
from a move-iterator range calls the <strong>move constructor</strong> instead of the copy
constructor. Warning: never use an object after it has been moved from. The
<code>MoveableClass</code> panel makes every special member announce itself, so the
outputs show exactly which constructor runs when a vector grows, copies, and moves.</p>
""", []),
    (3, "Ranges", """
<p>Iterator pairs work, but always passing begin/end is cumbersome and error-prone (mismatched
iterators). The ranges library (<code>&lt;ranges&gt;</code>, <code>std::ranges</code>) is
an abstraction layer on top of iterators with five major components: <strong>ranges</strong>
(a concept: anything with a begin/end, e.g. containers, <code>string_view</code>),
<strong>constrained algorithms</strong> (range- or iterator-pair variants of most
algorithms, properly constrained &mdash; better error messages), <strong>projections</strong>
(a callback transforming each element before the algorithm sees it), <strong>views</strong>
(lazy transform/filter pipelines) and <strong>factories</strong> (construct views producing
values on demand). Iterate a range with the free accessors
<code>ranges::begin()/end()/rbegin()&hellip;</code>; <code>std::format()</code>,
<code>print()</code> and <code>println()</code> accept ranges directly. Lambdas (detailed
in Chapter&nbsp;19) are used heavily here &mdash; a lambda
<code>[](const auto&amp; p) { return p.getFirstName(); }</code> is just a small unnamed
inline function; parameters may even be <code>auto</code>.</p>
""", []),
    (4, "Constrained Algorithms", """
<p>Most algorithms from Chapter&nbsp;16 have constrained equivalents in
<code>std::ranges</code> (or <code>std::ranges::views</code> &mdash; recommended: always
prefer them where possible). <code>ranges::sort(data)</code> states the intent &ldquo;sort
this container&rdquo; &mdash; no iterators, no mismatches. <strong>Projections</strong>
(3rd parameter, after the comparator &mdash; default <code>std::ranges::less</code>)
transform elements before comparison: with a <code>Person</code> class lacking
<code>operator&lt;</code>, plain <code>sort()</code> and even bare
<code>ranges::sort()</code> fail to compile, but
<code>ranges::sort(persons, {}, &amp;Person::getFirstName)</code> sorts by first name
using a pointer-to-member &mdash; or a lambda for arbitrary logic.</p>
""", []),
    (4, "Views", """
<p>A view transforms or filters an underlying range&rsquo;s elements and composes with
other views into pipelines &mdash; far more readable than hand-built temporary containers.
Key properties: <strong>lazily evaluated</strong> (constructing a view does nothing; work
happens on iteration/dereference), <strong>nonowning</strong> (the container owns the
data &mdash; C++23 slightly relaxes this: a view may own elements if it&rsquo;s
non-copyable or O(1)-copyable), and <strong>nonmutating</strong> (a view never modifies
the underlying data &mdash; but if the underlying range is writable, you can modify its
elements <em>through</em> a view). A view is itself a range; a container is a range but
not a view. Range adapters create views &mdash; either via constructors
(<code>std::ranges::operation_view { range, args... }</code>) or, usually, adapter objects
from <code>std::ranges::views</code> (= <code>std::views</code>) piped with
<code>|</code>: <code>range | views::operation(args...)</code>. The chapter&rsquo;s big
demo (panel below) chains filter &rarr; transform &rarr; drop &rarr; reverse plus the
C++23 <code>zip</code>, <code>adjacent</code>, <code>chunk</code>, <code>stride</code>,
<code>enumerate</code>+<code>split</code>, <code>as_rvalue</code> and
<code>cartesian_product</code> adapters; later panels show the one-pipeline form,
modifying through views, and mapping elements to another type.</p>
""", [('Note', """
<table class="booktable">
<tr><th>Range adapter</th><th>Description</th></tr>
<tr><td><code>views::all</code></td><td>Creates a view that includes all elements of a range.</td></tr>
<tr><td><code>filter_view</code> / <code>views::filter</code></td><td>Filters the elements of an underlying sequence based on a given predicate. If the predicate returns true, the element is kept, otherwise it is skipped.</td></tr>
<tr><td><code>transform_view</code> / <code>views::transform</code></td><td>Applies a callback to each element of an underlying sequence to transform the element to some other value, possibly of a different type.</td></tr>
<tr><td><code>take_view</code> / <code>views::take</code></td><td>Creates a view of the first n elements of another view.</td></tr>
<tr><td><code>take_while_view</code> / <code>views::take_while</code></td><td>Creates a view of the initial elements of an underlying sequence until an element is reached for which a given predicate returns false.</td></tr>
<tr><td><code>drop_view</code> / <code>views::drop</code></td><td>Creates a view by dropping the first n elements of another view.</td></tr>
<tr><td><code>drop_while_view</code> / <code>views::drop_while</code></td><td>Creates a view by dropping all initial elements of an underlying sequence until an element is reached for which a given predicate returns false.</td></tr>
<tr><td><code>join_view</code> / <code>views::join</code></td><td>Flattens a view of ranges into a view. For example, flatten a <code>vector&lt;vector&lt;int&gt;&gt;</code> into a <code>vector&lt;int&gt;</code>.</td></tr>
<tr><td><code>lazy_split_view</code> / <code>views::lazy_split</code>, <code>split_view</code> / <code>views::split</code></td><td>Given a delimiter, splits a given view into subranges on the delimiter. The delimiter can be a single element or a view of elements.</td></tr>
<tr><td><code>reverse_view</code> / <code>views::reverse</code></td><td>Creates a view that iterates over the elements of another view in reverse order. The view must be a bidirectional view.</td></tr>
<tr><td><code>elements_view</code> / <code>views::elements</code></td><td>Requires a view of tuple-like elements, creates a view of the nth elements of the tuple-like elements.</td></tr>
<tr><td><code>keys_view</code> / <code>views::keys</code></td><td>Requires a view of pair-like elements, creates a view of the first element of each pair.</td></tr>
<tr><td><code>values_view</code> / <code>views::values</code></td><td>Requires a view of pair-like elements, creates a view of the second element of each pair.</td></tr>
<tr><td><code>common_view</code> / <code>views::common</code></td><td>Converts a range whose begin()/end() return different types (iterator + sentinel) into a common range, for functions expecting same-typed iterator pairs.</td></tr>
<tr><td><code>as_const_view</code> / <code>views::as_const</code> (C++23)</td><td>Creates a view through which the elements of an underlying sequence cannot be modified.</td></tr>
<tr><td><code>as_rvalue_view</code> / <code>views::as_rvalue</code> (C++23)</td><td>Creates a view of rvalues of all elements of an underlying sequence.</td></tr>
<tr><td><code>enumerate_view</code> / <code>views::enumerate</code> (C++23)</td><td>Creates a view where each element represents the position and value of all elements of an underlying sequence.</td></tr>
<tr><td><code>zip_view</code> / <code>views::zip</code> (C++23)</td><td>Creates a view consisting of tuples of reference to corresponding elements of all given views.</td></tr>
<tr><td><code>zip_transform_view</code> / <code>views::zip_transform</code> (C++23)</td><td>Creates a view whose ith element is the result of applying a given callable to the ith elements of all given views.</td></tr>
<tr><td><code>adjacent_view</code> / <code>views::adjacent</code> (C++23)</td><td>For a given n, creates a view whose ith element is a tuple of references to the ith through (i+n&minus;1)th elements of a given view.</td></tr>
<tr><td><code>adjacent_transform_view</code> / <code>views::adjacent_transform</code> (C++23)</td><td>For a given n, creates a view whose ith element is the result of applying a given callable to the ith through (i+n&minus;1)th elements of a given view.</td></tr>
<tr><td><code>views::pairwise</code>, <code>views::pairwise_transform</code> (C++23)</td><td>Helper types representing <code>views::adjacent&lt;2&gt;</code> and <code>views::adjacent_transform&lt;2&gt;</code> respectively.</td></tr>
<tr><td><code>join_with_view</code> / <code>views::join_with</code> (C++23)</td><td>Given a delimiter, flattens the elements of a given view, inserting every element of the delimiter in between elements of the view.</td></tr>
<tr><td><code>stride_view</code> / <code>views::stride</code> (C++23)</td><td>For a given n, creates a view of an underlying sequence, advancing over n elements at a time, instead of one by one.</td></tr>
<tr><td><code>slide_view</code> / <code>views::slide</code> (C++23)</td><td>For a given n, creates a view whose ith element is a view over the ith through (i+n&minus;1)th elements of the original view. Window size n is a runtime parameter (a template argument for <code>adjacent</code>).</td></tr>
<tr><td><code>chunk_view</code> / <code>views::chunk</code> (C++23)</td><td>For a given n, creates a range of views that are n-sized non-overlapping successive chunks of the elements of the original view, in order.</td></tr>
<tr><td><code>chunk_by_view</code> / <code>views::chunk_by</code> (C++23)</td><td>Splits a given view into subranges between each pair of adjacent elements for which a given predicate returns false.</td></tr>
<tr><td><code>cartesian_product_view</code> / <code>views::cartesian_product</code> (C++23)</td><td>Given a number of ranges, n, creates a view of tuples calculated by the n-ary cartesian product of the provided ranges.</td></tr>
</table>
""")]),
    (4, "Range Factories", """
<p>Factories construct views that produce elements lazily on demand &mdash; enabling
infinite sequences (safe because everything is lazy until you iterate):</p>
""", [('Note', """
<table class="booktable">
<tr><th>Range factory</th><th>Description</th></tr>
<tr><td><code>empty_view</code></td><td>Creates an empty view.</td></tr>
<tr><td><code>single_view</code></td><td>Creates a view with a single given element.</td></tr>
<tr><td><code>iota_view</code></td><td>Creates an infinite or a bounded view containing elements starting with an initial value, and where each subsequent element has a value equal to the value of the previous element incremented by one.</td></tr>
<tr><td><code>repeat_view</code></td><td>Creates a view that repeats a given value. The resulting view can be unbounded (infinite) or bounded by a given number of values.</td></tr>
<tr><td><code>basic_istream_view</code> / <code>istream_view</code></td><td>Creates a view containing elements retrieved by calling the extraction operator, <code>operator&gt;&gt;</code>, on an underlying input stream.</td></tr>
</table>
<p><code>std::ranges::iota_view { 10 }</code> and
<code>std::ranges::views::iota(10)</code> are equivalent. The panels build the classic
infinite pipeline (iota &rarr; filter &rarr; transform &rarr; take), then
<code>views::repeat(42, 5)</code>, and an input-stream view doubled through
<code>take_while</code> + <code>transform</code>.</p>
""")]),
    (4, "Converting a Range into a Container", """
<p>Before C++23, materializing a view into a container was awkward. C++23 adds
<code>std::ranges::to()</code>: convert a view (or any range) into a container &mdash;
same or different element type &mdash; via <code>ranges::to&lt;set&gt;(vec)</code>, the
pipe form <code>vec | ranges::to&lt;set&lt;double&gt;&gt;()</code>, or the
<code>from_range</code> constructor (<code>set&lt;double&gt; s { from_range, vec }</code>).
C++23 also adds container members of the form <code>xyz_range()</code> &mdash;
<code>insert_range()</code>, <code>append_range()</code>, <code>prepend_range()</code>,
<code>assign_range()</code>, <code>push_range()</code> etc. &mdash; filling containers
straight from a range (panels).</p>
""", []),
    (3, "Summary", """
<p>Iterators abstract navigation through a container&rsquo;s elements &mdash; any
algorithm works with any container that provides the required category. Stream iterators
plug standard input/output into algorithms; insert, reverse and move adapters extend
iterator power. The ranges library enables functional-style code: constrained algorithms
with projections, lazily evaluated view pipelines composed with <code>|</code>, factories
for on-demand sequences (including infinite ones), and C++23&rsquo;s
<code>ranges::to()</code> to materialize results. Chapters&nbsp;18&ndash;20 cover
containers, function objects/lambdas and algorithms in depth.</p>
""", []),
    (3, "Exercises", """
<p>Five challenges: (1) a single lazy pipeline: 10&ndash;100 &rarr; squared &rarr; drop
multiples of 5 &rarr; <code>to_string()</code>; (2) a Person/age pair vector &rarr;
extract ages &rarr; keep 12&ndash;65 &rarr; average via the chapter&rsquo;s
<code>sum()</code> (needs a <em>common range</em>); (3) add <code>operator&lt;&lt;</code>
to Person, print the first four names via <code>myCopy()</code>, then a projected
pipeline of last names in one <code>println()</code>; (4) read integers until -1 with
<code>ranges::istream_view()</code> into a vector, then verify; bonus: rewrite (4) with no
explicit loops (e.g. <code>std::ranges::copy()</code>).</p>
""", []),
]

FIGURES = {
    "Iterators": [
        ("work/ch17/images/fig17_1_iterator_hierarchy.png",
         "FIGURE 17.1: The iterator hierarchy. Dotted lines are used because the figure is not a real class hierarchy."),
    ],
}
