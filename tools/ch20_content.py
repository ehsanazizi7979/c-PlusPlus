"""Chapter 20: Mastering Standard Library Algorithms
Book pages 843-881 (book's printed 791-829). Source of truth: work/ch20/ (prose.txt, code_blocks.json).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
Tables: execution policies (Parallel Algorithms) and scan formulas (Scan Algorithms).
"""

INTRO = """
<p>The Standard Library contains an impressive collection of generic data structures &mdash; and,
on top of that, a large assortment of generic <em>algorithms</em> that can, with some exceptions, be
applied to elements from any container: find, sort, and process elements and perform a host of
other operations. The beauty of the algorithms is that they are independent not only of the types
of the underlying elements, but also of the types of the containers they operate on: they perform
their work using only the iterator or ranges interfaces (Chapter 17).</p>
<ul class="chapter-bullets">
  <li><strong>Overview of algorithms</strong> &mdash; function templates over iterator pairs
  (common ranges); iterator-category requirements (<code>copy_backward()</code> needs
  bidirectional, <code>stable_sort()</code> random access); most live in
  <code>&lt;algorithm&gt;</code>, numerical ones in <code>&lt;numeric&gt;</code>; deep dives into
  <code>find()</code>, <code>find_if()</code>, and <code>accumulate()</code>, plus move semantics
  and the rules for algorithm callbacks.</li>
  <li><strong>Algorithm details</strong> &mdash; worked examples of every category: search and
  comparison, counting, the modifying sequence algorithms (generate/transform/copy/move/replace/
  erase/remove/unique/shuffle/sample/reverse), shifting, <code>for_each()</code>, partitioning,
  sorting and <code>nth_element()</code>, binary search, set algorithms and
  <code>merge()</code>, min/max and <code>clamp()</code>.</li>
  <li><strong>Parallel algorithms</strong> &mdash; 60+ algorithms with optional execution
  policies (<code>seq</code>, <code>par</code>, <code>par_unseq</code>, <code>unseq</code>) and
  their rules and restrictions.</li>
  <li><strong>Numerical processing</strong> &mdash; <code>iota()</code>, the reduce family
  (<code>reduce()</code>, <code>inner_product()</code>, <code>transform_reduce()</code>) and the
  scan (prefix-sum) algorithms.</li>
  <li><strong>Constrained algorithms</strong> &mdash; the <code>std::ranges</code> variants with
  concepts, ranges and projections, and the C++23 constrained-only algorithms
  (<code>contains()</code>, <code>starts_with()</code>, the fold family).</li>
</ul>
"""

SECTIONS = [
    (3, "Overview of Algorithms", """
<p>The &ldquo;magic&rdquo; behind the unconstrained algorithms is that they work on iterator
intermediaries instead of on the containers themselves, so they are not tied to specific container
implementations. All Standard Library algorithms are implemented as function templates whose
template type parameters are usually iterator types, passed as ordinary arguments; since the
template types can be deduced, you can call the algorithms as if they were normal functions.</p>
<ul class="chapter-bullets">
  <li><strong>Sequences.</strong> Most algorithms require a source sequence given as an iterator
  pair &mdash; a begin and end iterator, called a <em>common range</em>. Common ranges are
  half-open: they include the first element but exclude the last; the end iterator is a
  &ldquo;past-the-end&rdquo; marker.</li>
  <li><strong>Iterator requirements.</strong> Algorithms pose requirements on the iterators passed
  to them: <code>copy_backward()</code> requires bidirectional iterators,
  <code>stable_sort()</code> requires random access iterators. Such algorithms cannot work on
  containers that do not provide the necessary iterators &mdash; e.g.
  <code>forward_list</code> supports only forward iterators, so
  <code>copy_backward()</code>/<code>stable_sort()</code> cannot work on it.</li>
  <li><strong>Headers.</strong> The majority of the algorithms are defined in
  <code>&lt;algorithm&gt;</code>, with some numerical algorithms in
  <code>&lt;numeric&gt;</code>; all are in the <code>std</code> namespace.</li>
  <li><strong>constexpr.</strong> Most algorithms are <code>constexpr</code> and can be used in
  constexpr functions; consult a Standard Library reference to discover exactly which.</li>
</ul>
<p>This chapter first describes <code>find()</code>, <code>find_if()</code>, and
<code>accumulate()</code> in detail; after you&rsquo;ve seen how a few algorithms work, the rest
are easy to pick up from representative samples.</p>
""", []),

    (4, "The find and find_if Algorithms", """
<p><code>find()</code> looks for a specific element in a common range and works on any container
type. It returns an iterator referring to the element found, or the end iterator of the range if
the element is not found. The range need not be the entire container &mdash; it can be a
subrange. The chapter&rsquo;s <code>populateContainer()</code> function template (used throughout)
fills any container that supports <code>push_back(int)</code> from user input.</p>
<p><code>find_if()</code> is similar, except that it accepts a predicate callback returning
<code>true</code> or <code>false</code> instead of a simple element to match; it calls the
predicate on each element until it returns <code>true</code>. The &ldquo;perfect score&rdquo;
example shows three callback styles: a plain function pointer, a functor (whose
<code>operator()</code> may be <code>static</code> since C++23), and a lambda expression. With an
initializer for <code>if</code> statements, calling <code>find()</code> and checking the result
fits in one statement.</p>
""", [
    ('Warning', """<p>If <code>find()</code> fails to find an element, it returns an iterator
equal to the end iterator specified in the function call, <em>not</em> the end iterator of the
underlying container.</p>"""),
    ('Warning', """<p>If a container provides a member function with the same functionality as a
generic algorithm, use the member function instead &mdash; it&rsquo;s faster. The generic
<code>find()</code> runs in linear time even on a <code>map</code>, while
<code>map::find()</code> runs in logarithmic time.</p>"""),
]),

    (4, "The accumulate Algorithm", """
<p>It&rsquo;s often useful to calculate the sum, or some other arithmetic quantity, of elements in
a container. <code>accumulate()</code> &mdash; defined in <code>&lt;numeric&gt;</code>, not
<code>&lt;algorithm&gt;</code> &mdash; does just that: in its basic form it sums the elements of a
range, with a third parameter giving the initial value (0.0, the identity for addition, for a
fresh sum). A second overload takes a binary callback instead of the default addition: the
geometric-mean example accumulates a product with a plain <code>product()</code> function (initial
value 1, the identity for multiplication), with a lambda, or with the transparent
<code>multiplies&lt;&gt;</code> function object.</p>
""", []),

    (4, "Move Semantics with Algorithms", """
<p>Just like Standard Library containers, the algorithms are optimized to use move semantics at
appropriate times &mdash; moving objects instead of performing potentially expensive copies,
which can greatly speed up certain algorithms such as <code>remove()</code>. For this reason it is
highly recommended to implement move semantics (move constructor and move assignment operator)
in custom element classes; both should be marked <code>noexcept</code>, otherwise they won&rsquo;t
be used (Chapter 9, &ldquo;Implementing Move Semantics&rdquo;).</p>
""", []),

    (4, "Algorithm Callbacks", """
<p>Algorithms are allowed to make multiple copies of given callbacks (functors, lambda
expressions) and call different copies for different elements &mdash; which places strong
restrictions on the side effects of callbacks: basically, callbacks must be stateless. For
functors, the function call operator needs to be <code>const</code>; lambda expressions cannot be
marked <code>mutable</code>.</p>
<ul class="chapter-bullets">
  <li><strong>Exceptions.</strong> <code>generate()</code> and <code>generate_n()</code> accept
  stateful callbacks (but still make one copy and do not return it). Only
  <code>for_each()</code> copies the callback once and <em>returns</em> that copy when finished,
  so you can access the changed state through the returned value.</li>
  <li><strong><code>std::ref()</code>.</strong> To prevent copies, pass a callback reference with
  <code>std::ref()</code>; the algorithm then always uses the same instance. The example counts
  calls in a stateful lambda: without <code>ref()</code>, the explicit final call starts again at
  1 (a different copy); with <code>ref(isPerfectScore)</code> the output continues at 4.</li>
</ul>
""", [
    ('Warning', """<p>The algorithms are allowed to make multiple copies of given callbacks, such
as functors and lambda expressions, and call different copies for different elements.</p>"""),
]),

    (3, "Algorithm Details", """
<p>Chapter 16 lists all available Standard Library algorithms by category. This chapter&rsquo;s
goal is not a reference-style overview; instead it picks a number of categories and provides
examples. Once you can use these, you should have no problems with the others &mdash; consult a
Standard Library reference for the full list. Most algorithms are defined in
<code>&lt;algorithm&gt;</code>, a few in <code>&lt;numeric&gt;</code>, all in the
<code>std</code> namespace.</p>
""", []),

    (4, "Non-modifying Sequence Algorithms", """
<p>Non-modifying sequence algorithms do not modify the sequence of elements they operate on. They
include algorithms for searching elements in a range, comparing two ranges, and a number of
counting algorithms &mdash; each covered in its own section below.</p>
""", []),

    (4, "Search Algorithms", """
<p>You&rsquo;ve already seen <code>find()</code> and <code>find_if()</code>. The Standard Library
provides several other variations of the basic <code>find()</code>. All these algorithms use
<code>operator==</code> (or <code>&lt;</code>) as the default comparison operator, and provide
overloads accepting a different comparison callback. The big example demonstrates
<code>find_if_not()</code> (first element <em>not</em> satisfying a predicate),
<code>adjacent_find()</code> (first pair of matching consecutive elements),
<code>find_first_of()</code> (first of several target values), <code>search()</code> (first
subsequence), <code>find_end()</code> (last subsequence), and <code>search_n()</code> (first run
of n equal elements) on one vector.</p>
""", [
    ('Note', """<p>Some containers have member functions equivalent to generic algorithms; use
those member functions instead &mdash; they are more efficient (e.g.
<code>std::set::find()</code>).</p>"""),
]),

    (4, "Specialized Searchers", """
<p>An optional parameter to <code>search()</code> lets you specify which search algorithm to use:
<code>default_searcher</code>, <code>boyer_moore_searcher</code>, or
<code>boyer_moore_horspool_searcher</code>, all in <code>&lt;functional&gt;</code>. The last two
implement the well-known Boyer-Moore and Boyer-Moore-Horspool algorithms &mdash; more efficient
than the default searcher for finding a substring (the needle) in a larger text (the haystack).
The worst-case complexity is O(N+M) when the pattern is not found and O(N*M) when it is found; in
practice these searchers are sublinear (better than O(N)) because they skip characters, and the
longer the needle, the faster they get. Boyer-Moore-Horspool has less constant overhead but can
have significantly higher worst-case complexity &mdash; which one to choose depends on the use
case.</p>
""", []),

    (4, "Comparison Algorithms", """
<p>Entire ranges can be compared in several ways: <code>equal()</code>,
<code>mismatch()</code>, <code>lexicographical_compare()</code>, and
<code>lexicographical_compare_three_way()</code>. These can compare sequences from different
containers (e.g. a <code>vector</code> with a <code>list</code>) and work best with sequential
containers, comparing values in corresponding positions:</p>
<ul class="chapter-bullets">
  <li><code>equal()</code> returns true if all corresponding elements are equal. Since C++14 an
  overload accepts four iterators (begin/end of both ranges), coping with different sizes &mdash;
  always prefer the four-iterator version because it&rsquo;s safer (the old three-iterator
  version required equal sizes).</li>
  <li><code>mismatch()</code> returns a pair of iterators, one per range, indicating where the
  corresponding elements mismatch; also in three- and four-iterator versions &mdash; again use
  the four-iterator version for safety.</li>
  <li><code>lexicographical_compare()</code> compares elements at the same position
  sequentially, returning true if the first unequal element of the first range is less than its
  counterpart &mdash; or the first range is an equal-valued prefix of a longer second range
  (dictionary rules generalized to any type).</li>
  <li><code>lexicographical_compare_three_way()</code> is similar but performs a three-way
  comparison and returns a comparison category (<code>strong_ordering</code>,
  <code>weak_ordering</code>, or <code>partial_ordering</code>, Chapter 1) instead of a
  Boolean.</li>
</ul>
<p>Additionally, <code>all_of()</code>, <code>any_of()</code>, and <code>none_of()</code> work on
a single range.</p>
""", [
    ('Note', """<p>To compare all elements of two containers of the same type, just use
<code>operator==</code> or <code>operator&lt;</code>. These algorithms are useful for subranges,
C-style arrays, and sequences from different container types.</p>"""),
]),

    (4, "Counting Algorithms", """
<p>The non-modifying counting algorithms are <code>count()</code> and <code>count_if()</code>.
The example counts elements greater than a threshold with a lambda capturing the threshold by
value. The extended version demonstrates capturing by reference: a
<code>callCounter</code> variable counts how often the lambda runs.</p>
""", []),

    (4, "Modifying Sequence Algorithms", """
<p>The modifying sequence algorithms copy elements between ranges, remove elements, reverse
ranges, and more. Some use a <em>source</em> and <em>destination</em> range (elements are read
from the source and modified in the destination); others work in-place on a single range (e.g.
<code>generate()</code>). The following subsections walk through a representative selection;
Chapter 16 lists them all.</p>
""", [
    ('Warning', """<p>The modifying algorithms cannot insert elements into a destination. They
can only overwrite/modify whatever elements are in the destination already. Chapter 17 shows how
iterator adapters can really insert into a destination.</p>"""),
    ('Note', """<p>Ranges from maps and multimaps cannot be used as destinations of modifying
algorithms: these overwrite entire elements, but map elements are key/value pairs whose key is
<code>const</code> and cannot be assigned to. The same holds for set and multiset. Use an insert
iterator instead (Chapter 17).</p>"""),
]),

    (4, "generate", """
<p><code>generate()</code> requires a common range and replaces the values in that range with the
values returned by the callback given as third argument. The example uses a lambda to put the
numbers 2, 4, 8, 16, and so on in a vector (each call doubles a captured-by-reference
value).</p>
""", []),

    (4, "transform", """
<p>One overload of <code>transform()</code> applies a callback to each element of a range and
stores each new element in a destination range &mdash; source and destination may be the same for
in-place work. Parameters: begin/end iterators of the source, a begin iterator of the
destination, and the callback (the example adds 100 to each element). A second overload calls a
binary function on pairs of elements from two ranges (begin/end of the first, begin of the second,
begin of the destination); the example sums pairs of two vectors back into the first.</p>
""", [
    ('Note', """<p><code>transform()</code> and the other modifying algorithms often return an
iterator referring to the past-the-end value of the destination range; the book&rsquo;s examples
usually ignore that return value.</p>"""),
]),

    (4, "copy", """
<p><code>copy()</code> copies elements from one range to another, first to last. Source and
destination must differ, but may overlap with restrictions: for <code>copy(b,e,d)</code>,
overlapping is fine if d is before b; if d is within [b,e) the behavior is undefined. Like all
modifying algorithms, <code>copy()</code> cannot insert &mdash; it overwrites; the example uses
<code>resize()</code> to make the destination big enough. <code>copy_backward()</code> copies
from the last element backward and accepts <code>end(vec2)</code> as destination (overlap fine if
d is after e; undefined if d is in (b,e]). <code>copy_if()</code> copies only elements satisfying
a predicate and returns an iterator past the last copied element (used with
<code>erase()</code> to trim the destination), and <code>copy_n()</code> copies n elements from a
start iterator &mdash; without bounds checking, so you must not overrun the source.</p>
""", []),

    (4, "move", """
<p>There are two move-related algorithms: <code>move()</code> and <code>move_backward()</code>.
Both use move semantics (Chapter 9), so element classes need a move assignment operator. The
example moves three <code>MyClass</code> objects from <code>vecSrc</code> to
<code>vecDst</code> &mdash; note the two different <code>move()</code>s: the single-argument one
from <code>&lt;utility&gt;</code> converts an lvalue to an rvalue, while the three-argument one
is the algorithm that moves elements between containers. <code>move_backward()</code> moves from
last to first; overlap restrictions match <code>copy()</code>/<code>copy_backward()</code>.</p>
""", [
    ('Note', """<p>Source objects in a move operation are left in some valid but indeterminate
state &mdash; don&rsquo;t use <code>vecSrc</code>&rsquo;s elements after the move unless you
bring them back to a determinate state (e.g. with <code>setString()</code>).</p>"""),
]),

    (4, "replace", """
<p><code>replace()</code> and <code>replace_if()</code> replace elements matching a value or
predicate with a new value: the callback in <code>replace_if()</code> returns true to replace the
element with the fourth argument&rsquo;s value (the example zeroes all odd values).
<code>replace_copy()</code>/<code>replace_copy_if()</code> copy the results to a different
destination range, which must already be large enough.</p>
""", []),

    (4, "erase", """
<p>Since Chapter 18: <code>std::erase()</code> and <code>std::erase_if()</code> (uniform
container erasure) support almost all containers. <code>erase()</code> deletes all elements
matching a value; <code>erase_if()</code> deletes all matching a predicate. They take a reference
to a container (not a common range) and are the preferred way to erase elements &mdash; the
example removes all empty strings with one <code>erase_if()</code> call.</p>
""", [
    ('Note', """<p><code>std::erase()</code> does not work with ordered and unordered associative
containers: their <code>erase(key)</code> member function is much more performant and should be
used instead. <code>erase_if()</code> works with all containers.</p>"""),
]),

    (4, "remove", """
<p>Before C++20 (legacy code), removing elements matching a condition was done by hand: iterating
and calling the container&rsquo;s <code>erase()</code> member is extremely inefficient on a
<code>vector</code> (quadratic complexity from keeping it contiguous, plus error-prone iterator
handling). The better solution is the <em>remove-erase idiom</em>, in linear time: the remove
algorithms only have the iterator abstraction, so they cannot really remove elements. Instead
<code>remove()</code>/<code>remove_if()</code> replace matched elements with the next kept element
via move assignments, moving all kept elements toward the beginning, and return an iterator to
the first element to be erased; you then call <code>erase()</code> on the container with that
iterator to the end. Take care with the moved-from tail. <code>remove_copy()</code> and
<code>remove_copy_if()</code> copy kept elements to another destination instead of changing the
source. The remove family is stable: it maintains the order of the kept elements.</p>
""", [
    ('Warning', """<p>When using the remove-erase idiom, make sure not to forget the second
argument to <code>erase()</code>! Without it, <code>erase()</code> erases only a single element
&mdash; the one referred to by the first argument.</p>"""),
    ('Note', """<p>Prefer <code>std::erase_if()</code>/<code>std::erase()</code> (or
<code>erase(key)</code> for associative containers) over the remove-erase idiom &mdash; and
definitely over handwritten loops.</p>"""),
]),

    (4, "unique", """
<p><code>unique()</code> is a special case of <code>remove()</code> that removes all duplicate
<em>contiguous</em> elements; use it on sorted sequences. It works like <code>remove()</code>:
kept elements move to the front and an iterator to the erase-range is returned, so
<code>unique()</code> must be followed by a call to <code>erase()</code>.
<code>unique_copy()</code> copies results to a new destination range. The
<code>list</code> container provides its own <code>unique()</code> member with the same semantics
&mdash; see the &ldquo;list Example: Determining Enrollment&rdquo; in Chapter 18.</p>
""", []),

    (4, "shuffle", """
<p><code>shuffle()</code> rearranges the elements of a range in a random order with linear
complexity &mdash; e.g. shuffling a deck of cards. It needs a begin and end iterator and a
uniform random number generator object (random engines and seeding are covered in Chapter 23);
the example runs <code>default_random_engine</code> seeded from <code>random_device</code> and
prints six shuffles of 1..9.</p>
""", []),

    (4, "sample", """
<p><code>sample()</code> selects n randomly chosen elements from a source range and stores them
in a destination range. Five parameters: a begin/end iterator of the range to sample, a begin
iterator of the destination, the number of elements to select, and a random number generation
engine. The example draws five samples from 1..9 six times.</p>
""", []),

    (4, "reverse", """
<p><code>reverse()</code> reverses the order of the elements in a range: first swaps with last,
second with second-to-last, and so on. The basic form runs in place and needs a begin and end
iterator; <code>reverse_copy()</code> copies the reversed result to a new destination (source
begin/end + destination begin), which must already be large enough.</p>
""", []),

    (4, "Shifting Elements", """
<p><code>shift_left()</code> and <code>shift_right()</code> shift elements in a range by moving
them to their new position. <code>shift_left()</code> returns an iterator to the end of the new
range; <code>shift_right()</code> returns an iterator to the beginning of the new range. After
either call you must use the returned iterator in <code>erase()</code> to delete the elements
that fell off the end &mdash; the example shifts 11,22,33,44,55 left then right by two.</p>
""", []),

    (4, "Operational Algorithms", """
<p>There are only two algorithms in this category: <code>for_each()</code> and
<code>for_each_n()</code>. They execute a callback on each element of a range
(<code>for_each()</code>) or on the first n elements (<code>for_each_n()</code>); the callback
may modify elements if the iterator type is non-const. They are listed so you know they exist
&mdash; a simple range-based for loop is often easier and more readable.</p>
""", []),

    (4, "for_each", """
<p>The first example uses a generic lambda to print the elements of a map (p is
<code>const pair&lt;int, int&gt;&amp;</code>). The second calculates the sum and product of a
range in one pass with a lambda capturing <code>sum</code> and <code>product</code> by reference
&mdash; by value would not be visible outside. The third writes a stateful
<code>SumAndProduct</code> functor accumulating both: <code>for_each()</code> copies the functor
and returns the copy, so you must capture the return value to read the results &mdash; or pass
the functor by reference with <code>std::ref()</code>. Finally, the callback may take a
reference-to-non-const parameter and modify the actual range (doubling every value).</p>
""", []),

    (4, "for_each_n", """
<p><code>for_each_n()</code> requires a begin iterator of the range, the number of elements n,
and a callback; it returns an iterator equal to begin + n, without bounds checking. The example
iterates over the first two elements of a map.</p>
""", []),

    (4, "Partition Algorithms", """
<p><code>partition_copy()</code> copies elements from a source to two destinations, selecting
where each element goes based on a predicate; it returns a pair of iterators past the last copied
element in each destination, usable with <code>erase()</code> to trim excess elements. The
example separates even and odd numbers. <code>partition()</code> rearranges a single sequence so
that all elements for which the predicate returns true come before those for which it returns
false (without preserving order within each partition). More partition algorithms are listed in
Chapter 16.</p>
""", []),

    (4, "Sorting Algorithms", """
<p>Sorting reorders a container so that sequential elements maintain an ordering &mdash;
relevant only for sequential collections: ordered associative containers already keep elements
sorted, unordered ones have no ordering concept. <code>list</code> and
<code>forward_list</code> provide their own, more efficient, sorting members, so the generic
sorting algorithms are most useful for vectors, deques, arrays, and C-style arrays.</p>
<ul class="chapter-bullets">
  <li><code>sort()</code> sorts in O(N log N), by default nondecreasing per
  <code>operator&lt;</code>; a different comparator (e.g. transparent
  <code>greater&lt;&gt;</code>) changes the order.
  <code>stable_sort()</code> maintains the relative order of equal elements but is less
  efficient. <code>is_sorted()</code> reports whether a range is sorted and
  <code>is_sorted_until()</code> returns an iterator up to which the range is sorted.</li>
  <li><code>nth_element()</code> is a powerful selection algorithm in linear time O(n): after
  <code>nth_element(begin, nth, end)</code>, the element at <em>nth</em> is the one that would be
  there if the whole range were sorted; everything before is less, everything after is greater.
  The examples find the third largest element, and the five largest elements in sorted order
  (partition with <code>nth_element</code>, then sort just the first subrange).</li>
</ul>
""", []),

    (4, "Binary Search Algorithms", """
<p>Several search algorithms work only on sorted (or suitably partitioned) sequences:
<code>binary_search()</code>, <code>lower_bound()</code>, <code>upper_bound()</code>, and
<code>equal_range()</code>. Associative containers have equivalent member functions &mdash; use
those instead (Chapter 18).</p>
<p><code>lower_bound()</code> finds the first element not less than (greater or equal to) a given
value &mdash; e.g. at which position to insert a new value into a sorted vector so it stays
sorted. <code>binary_search()</code> finds a matching element in logarithmic time (comparing the
middle element and halving the range each step), returning true/false; an optional comparator is
accepted.</p>
""", []),

    (4, "Set Algorithms", """
<p>The set algorithms work on any sorted range. <code>includes()</code> implements subset
determination. <code>set_union()</code>, <code>set_intersection()</code>,
<code>set_difference()</code>, and <code>set_symmetric_difference()</code> implement the standard
set-theory semantics: union = all elements in either set; intersection = elements in both;
difference = elements in the first but not the second; symmetric difference = &ldquo;exclusive
or&rdquo; (in one, but not both). The example defines a constrained
<code>DumpRange()</code> helper (using <code>ranges::subrange()</code> to print a range) and
demonstrates all of them. <code>merge()</code> merges two sorted ranges into one sorted range in
linear time, taking start/end of both sources, a destination begin, and optionally a comparator
&mdash; concatenating and sorting would be O(N log N) instead.</p>
""", [
    ('Warning', """<p>Make sure your result range is large enough: for
<code>set_union()</code>/<code>set_symmetric_difference()</code> the result is at most the sum of
the input sizes; for <code>set_intersection()</code> at most the smallest input; for
<code>set_difference()</code> at most the first range&rsquo;s size.</p>"""),
    ('Warning', """<p>You can&rsquo;t store results in common ranges from associative
containers (including sets): they don&rsquo;t allow changes to their keys. And always supply a
big enough destination range for <code>merge()</code>!</p>"""),
]),

    (4, "Minimum/Maximum Algorithms", """
<p><code>min()</code> and <code>max()</code> compare two or more elements with
<code>operator&lt;</code> (or a user-supplied predicate), returning a reference-to-const to the
smallest or largest. <code>minmax()</code> returns a <code>pair</code> of both (works nicely with
structured bindings). These work on individual elements, not ranges. For ranges,
<code>min_element()</code>/<code>max_element()</code> return iterators to the smallest/largest
element, and <code>minmax_element()</code> returns a pair of such iterators.
<code>clamp(v, lo, hi)</code> (in <code>&lt;algorithm&gt;</code>) returns a reference to
<code>lo</code> if v &lt; lo, to <code>hi</code> if v &gt; hi, otherwise to v.</p>
""", [
    ('Note', """<p>Beware non-standard <code>MIN()</code>/<code>MAX()</code> macros (glibc,
Windows.h): macros may evaluate arguments twice, while <code>std::min()</code>/<code>std::max()</code>
evaluate each exactly once. If such macros interfere, three workarounds exist:
<code>#undef min</code>/<code>#undef max</code> after the problematic header;
<code>#define NOMINMAX</code> before including <code>Windows.h</code>; or an extra set of
parentheses: <code>(std::max)(1, 2)</code>.</p>"""),
]),

    (4, "Parallel Algorithms", """
<p>C++ supports executing more than 60 Standard Library iterator-based algorithms in parallel to
improve performance (<code>for_each()</code>, <code>all_of()</code>, <code>copy()</code>,
<code>count_if()</code>, <code>find()</code>, <code>replace()</code>, <code>search()</code>,
<code>sort()</code>, <code>transform()</code>, and many more). Parallel-capable algorithms accept
an optional <em>execution policy</em> as first parameter, specifying whether the algorithm may be
vectorized (replacing several CPU instructions with a single SIMD instruction: single
instruction, multiple data) and/or run in parallel. The four standard policy types and their
global instances live in <code>&lt;execution&gt;</code> in namespace
<code>std::execution</code>:</p>
<table class="booktable">
<tr><th>Execution policy type</th><th>Global instance</th><th>Description</th></tr>
<tr><td><code>sequenced_policy</code></td><td><code>seq</code></td><td>Not allowed to parallelize or vectorize its execution.</td></tr>
<tr><td><code>parallel_policy</code></td><td><code>par</code></td><td>Allowed to parallelize but not vectorize its execution.</td></tr>
<tr><td><code>parallel_unsequenced_policy</code></td><td><code>par_unseq</code></td><td>Allowed to parallelize and vectorize; may migrate execution across threads.</td></tr>
<tr><td><code>unsequenced_policy</code></td><td><code>unseq</code></td><td>Allowed to vectorize but not parallelize its execution.</td></tr>
</table>
<p>Implementations may add further policies. Using one is a matter of passing it first:
<code>sort(execution::par, begin(values), end(values))</code>. For
<code>par_unseq</code>/<code>unseq</code>, callback invocations may be interleaved (unsequenced)
to help vectorization, so callbacks must not allocate/free memory, acquire mutexes, use
non-lock-free <code>std::atomic</code>s (Chapter 27), etc. Parallel algorithms take no measures
to prevent data races and deadlocks &mdash; that&rsquo;s your responsibility (Chapter 27). The
parallel overloads are not <code>constexpr</code>, and their return types can differ (the
parallel <code>for_each()</code> returns nothing instead of the callback). Parallel execution is
not automatically faster &mdash; small inputs or non-random-access containers may slow down due
to overhead; profile both overloads and pick the most performant (Chapter 29).</p>
""", [
    ('Warning', """<p>Callbacks passed to parallel algorithms are not allowed to throw any
uncaught exceptions. Doing so triggers <code>std::terminate()</code>, terminating the
application.</p>"""),
    ('Note', """<p>With large datasets, or a large amount of work per element, use the parallel
overloads of algorithms to increase performance.</p>"""),
]),

    (4, "Numerical Processing Algorithms", """
<p>You&rsquo;ve already seen one numerical processing algorithm: <code>accumulate()</code>. This
section gives examples of more numerical algorithms (all in <code>&lt;numeric&gt;</code>):
<code>iota()</code>, the reduce family, and the scan algorithms.</p>
""", []),

    (4, "iota", """
<p><code>iota()</code> generates a sequence of values in a range starting with a specified value
and applying <code>operator++</code> for each successive value &mdash; it works on any element
type implementing <code>operator++</code>. The example fills a vector of 10 with 5, 6, &hellip;,
14.</p>
""", []),

    (4, "Reduce Algorithms", """
<p>The Standard Library has four reduce algorithms: <code>accumulate()</code>,
<code>reduce()</code>, <code>inner_product()</code>, and <code>transform_reduce()</code>, all in
<code>&lt;numeric&gt;</code>. All repeatedly apply an operator to combine two elements of a range
(or two ranges) until one value remains &mdash; also called accumulate, aggregate, compress,
inject, or fold algorithms. In general they compute
<code>Init &#920; x0 &#920; x1 &#920; &hellip; &#920; xn-1</code> for a range [x0, xn), initial
value Init, and binary operator &#920; (default <code>operator+</code> for
<code>accumulate()</code>, <code>std::plus</code> for <code>reduce()</code>).</p>
""", []),

    (4, "reduce", """
<p><code>std::accumulate()</code> is one of the few algorithms without parallel execution
support. Use <code>std::reduce()</code> to calculate a generalized sum with the option to execute
in parallel. The example computes the same sum twice &mdash; with
<code>accumulate()</code>, and with <code>reduce(execution::par_unseq, &hellip;)</code>, which
can be much faster on big input ranges. Both take begin/end iterators and an initial value.</p>
""", []),

    (4, "inner_product", """
<p><code>inner_product()</code> calculates the inner product of two sequences &mdash; the example
computes (1*9)+(2*8)+(3*7)+(4*6) = 70. It accepts two additional binary operators used in the
calculation (default <code>operator+</code> and <code>operator*</code>). Like
<code>accumulate()</code>, it does not support parallel execution &mdash; use
<code>transform_reduce()</code> when you need that.</p>
""", []),

    (4, "transform_reduce", """
<p><code>transform_reduce()</code> supports parallel execution, on a single range or on two. On
one range it computes <code>Init &#920; f(x0) &#920; f(x1) &#920; &hellip; &#920;
f(xn-1)</code>: a unary function f is applied to the elements before the generalized sum (like
<code>transform()</code> feeding <code>reduce()</code>). On two ranges it behaves like
<code>inner_product()</code>, except the default operators are <code>std::plus</code> and
<code>std::multiplies</code> instead of <code>operator+</code> and <code>operator*</code>.</p>
""", []),

    (4, "Scan Algorithms", """
<p>Scan algorithms &mdash; also called prefix sum, cumulative sum, or partial sum algorithms
&mdash; produce another range containing sums of the elements of the source range. The book
compares what <code>exclusive_scan()</code> versus
<code>inclusive_scan()</code>/<code>partial_sum()</code> compute for a range [x0, xn), initial
value Init (0 for <code>partial_sum()</code>), and binary operator &#920;:</p>
<table class="booktable">
<tr><th><code>exclusive_scan()</code></th><th><code>inclusive_scan()</code> / <code>partial_sum()</code></th></tr>
<tr><td><code>y0 = Init</code></td><td><code>y0 = Init &#920; x0</code></td></tr>
<tr><td><code>y1 = Init &#920; x0</code></td><td><code>y1 = Init &#920; x0 &#920; x1</code></td></tr>
<tr><td><code>y2 = Init &#920; x0 &#920; x1</code></td><td>&hellip;</td></tr>
<tr><td><code>yn-1 = Init &#920; x0 &#920; &hellip; &#920; xn-2</code></td><td><code>yn-1 = Init &#920; x0 &#920; &hellip; &#920; xn-1</code></td></tr>
</table>
<p>The five scan algorithms &mdash; <code>exclusive_scan()</code>,
<code>inclusive_scan()</code>/<code>partial_sum()</code>,
<code>transform_exclusive_scan()</code>, and <code>transform_inclusive_scan()</code>, all in
<code>&lt;numeric&gt;</code> &mdash; where the two transform variants first apply a unary
function to the elements before calculating the generalized sum (like
<code>transform_reduce()</code>). All except <code>partial_sum()</code> accept an optional
execution policy; evaluation order is non-deterministic for the parallelizable ones, while
guaranteed left-to-right for <code>partial_sum()</code> and <code>accumulate()</code> &mdash;
which is exactly why those two cannot be parallelized.</p>
""", []),

    (4, "Constrained Algorithms", """
<p>Most algorithms have constrained variants in the <code>std::ranges</code> namespace, defined
in <code>&lt;algorithm&gt;</code> and <code>&lt;numeric&gt;</code> like the unconstrained ones,
but using concepts (Chapter 12) to constrain their template type parameters. The benefits:
better compiler error messages (e.g. <code>ranges::sort()</code> tells you the iterators are not
random access, instead of a bunch of cryptic errors from <code>std::sort()</code>), acceptance of
either a begin/end iterator pair <em>or</em> a range as a single argument, and support for
projections (ranges and projections: Chapter 17).</p>
""", [
    ('Note', """<p>Constrained algorithms do not support parallel execution yet, so they do not
accept a parallel execution policy as an argument.</p>"""),
]),

    (4, "Constrained find", """
<p><code>std::ranges::find()</code> can be called with a pair of iterators (working like
unconstrained <code>std::find()</code>) or with a range as a single argument &mdash; far less
tedious and error-prone when applying an algorithm to a whole container.</p>
""", []),

    (4, "Constrained generate", """
<p>The constrained <code>ranges::generate()</code> fills a vector with increasing integers using
a <code>nextNumber</code> lambda, then calls the lambda four more times &mdash; the output shows
the extra calls restart at 1, because <code>generate()</code> copied the lambda. Pass
<code>ref(nextNumber)</code> and the vector ends at 10 while the extra calls continue with 11,
12, 13, 14.</p>
""", []),

    (4, "Constrained for_each", """
<p><code>ranges::for_each()</code> works on a filtered view created with
<code>views::filter</code> (in <code>&lt;ranges&gt;</code>): the example keeps only even values
in the view and multiplies those by 10 &mdash; outputting the vector afterwards confirms only
even values changed.</p>
""", []),

    (4, "Constrained-Only Algorithms", """
<p>C++23 introduces algorithms available only as constrained algorithms in
<code>std::ranges</code>: the non-modifying sequence algorithms
<code>contains()</code>, <code>contains_subrange()</code>, <code>starts_with()</code>,
<code>ends_with()</code>, <code>find_last()</code>, <code>find_last_if()</code>,
<code>find_last_if_not()</code>, and the fold algorithms <code>fold_left()</code>,
<code>fold_left_first()</code>, <code>fold_right()</code>, <code>fold_right_last()</code>,
<code>fold_left_with_iter()</code>, and <code>fold_left_first_with_iter()</code>. The
<code>contains</code>/<code>starts_with</code> example tests a vector against a subvector. The
fold example divides 500 by 10 by 2 both ways: <code>fold_left_first()</code> computes
((500/10)/2) = 25 while <code>fold_right_last()</code> computes (500/(10/2)) = 100. The
<code>fold_left_first()</code>/<code>fold_right_last()</code> algorithms return an
<code>optional</code>, so <code>value_or()</code> handles an empty result.</p>
""", []),

    (3, "Summary", """
<p>This chapter provided coding examples for a selection of Standard Library algorithms and
showed that combining them with lambda expressions allows you to write elegant, easy-to-understand
code. Together with the previous chapters, you should have gained an appreciation for the
usefulness and power of the Standard Library containers and algorithms. The following chapters
continue with other Standard Library functionality: regular expressions (Chapter 21), date and
time support (Chapter 22), random numbers (Chapter 23), additional vocabulary types (Chapter 24),
and advanced features such as allocators and writing your own Standard Library-compliant
algorithms and containers (Chapter 25).</p>
""", []),

    (3, "Exercises", """
<p>By solving the following exercises you can practice the material discussed in this chapter.
Solutions are available with the code download on the book&rsquo;s website
(www.wiley.com/go/proc++6e); if you are stuck, first reread parts of this chapter.</p>
<ul class="chapter-bullets">
  <li><strong>Exercise 20-1.</strong> Look up the parameters for
  <code>ranges::fill()</code>. Ask the user for a number and use <code>fill()</code> to fill a
  vector of 10 integers with it; print the vector for verification. Provide a second solution
  using <code>std::fill()</code>.</li>
  <li><strong>Exercise 20-2.</strong> Using the &ldquo;Permutation Algorithms&rdquo; section of
  Chapter 16 and a Standard Library reference, write a program that asks for a few numbers and
  prints all possible permutations of them. Two solutions: one with only constrained algorithms,
  one with legacy unconstrained algorithms.</li>
  <li><strong>Exercise 20-3.</strong> Write <code>trim()</code> that removes all leading and
  trailing whitespace from a string and returns the result, using only constrained algorithms
  (<code>std::isspace(c)</code> from <code>&lt;cctype&gt;</code> tests whitespace). Test with
  several strings.</li>
  <li><strong>Exercise 20-4.</strong> Use a constrained algorithm to create a vector containing
  1..20. Then, with a <em>single</em> constrained algorithm call, copy all even and odd numbers
  to <code>evens</code> and <code>odds</code> containers without reserving space &mdash; evens in
  ascending and odds in descending order. Choose container types carefully (hint: Chapter
  17).</li>
  <li><strong>Exercise 20-5.</strong> Redo Exercise 20-3 using only legacy, unconstrained
  algorithms.</li>
</ul>
""", []),
]

FIGURES = {}

SUMMARY = (
    "Standard Library algorithms as function templates over iterator pairs (common ranges): "
    "find/find_if/accumulate in depth, move semantics and callback rules (stateless or std::ref), "
    "then worked examples of every category -- search and Boyer-Moore searchers, comparison, "
    "counting, the modifying sequence algorithms (generate/transform/copy/move/replace/erase/"
    "remove-erase idiom/unique/shuffle/sample/reverse), shifting, for_each/for_each_n, partition, "
    "sorting and nth_element, binary search, set algorithms and merge, min/max/clamp, parallel "
    "execution policies (seq/par/par_unseq/unseq), numerical processing (iota, reduce, "
    "inner_product, transform_reduce, scan/prefix sums), and the constrained std::ranges "
    "variants plus C++23 contains/starts_with and fold algorithms."
)

EXERCISES = [
    "20-1: ranges::fill() and std::fill() to fill 10 integers.",
    "20-2: Print all permutations of entered numbers (constrained + unconstrained).",
    "20-3: trim() whitespace with constrained algorithms.",
    "20-4: One constrained call copying evens/odd into sorted containers.",
    "20-5: Redo trim() with legacy unconstrained algorithms.",
]
