# -*- coding: utf-8 -*-
"""Summary content for Chapter 18 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 18, &ldquo;Standard Library
Containers&rdquo;</strong> (pages 735&ndash;812) &mdash; the deepest dive in the book: every
Standard Library data structure, its interface, trade-offs and worked examples. After a
containers overview (element requirements, error checking), it covers
<strong>sequential containers</strong> (<code>vector</code> in depth &mdash; iterators,
insert/erase, move/emplace, the memory allocation scheme, capacity, and a full
Round-Robin scheduler example &mdash; plus <code>vector&lt;bool&gt;</code>,
<code>deque</code>, <code>list</code> (splicing, enrollment example),
<code>forward_list</code>, <code>array</code>), <strong>sequential views</strong>
(<code>span</code>, <code>mdspan</code>), <strong>container adapters</strong>
(<code>queue</code> with a network packet buffer, <code>priority_queue</code> with an
error correlator, <code>stack</code>), <strong>associative containers</strong>
(<code>pair</code>, <code>map</code> with a bank-account database, <code>multimap</code>
with buddy lists, <code>set</code> with an access-control list, hash functions and the
unordered family with a phone book, C++23 flat adapters, performance guidance) and
<strong>other containers</strong> (C-style arrays, strings, streams,
<code>bitset</code> with a cable-company channel manager).</p>
<ul class="chapter-bullets">
<li>Overview: element requirements, allocators/comparators, error handling</li>
<li>Sequential: vector (the default), deque, list, forward_list, array</li>
<li>Views: span and mdspan; adapters: queue, priority_queue, stack</li>
<li>Associative: map/set families, hash tables + custom hashes, C++23 flat adapters</li>
<li>Other: C-style arrays as iterator ranges, strings, streams, bitset</li>
</ul>
"""

SECTIONS = [
    (3, "Containers Overview", """
<p>Containers are generic data structures &mdash; class templates for storing collections
&mdash; that grow/shrink as needed, unlike fixed-size C-style arrays (whose overruns cause
crashes and security holes). Learn one container per category and the rest are easy. The
families: <strong>sequential containers</strong> (<code>vector</code>,
<code>deque</code>, <code>list</code>, <code>forward_list</code>, <code>array</code>),
<strong>sequential views</strong> (<code>span</code>, <code>mdspan</code>),
<strong>container adapters</strong> (<code>queue</code>, <code>priority_queue</code>,
<code>stack</code>), <strong>ordered associative containers</strong>
(<code>map</code>/<code>multimap</code>, <code>set</code>/<code>multiset</code>),
<strong>unordered associative containers / hash tables</strong>
(<code>unordered_map</code>, <code>unordered_multimap</code>,
<code>unordered_set</code>, <code>unordered_multiset</code>), <strong>flat associative
container adapters</strong> (<code>flat_map</code>/<code>flat_multimap</code>,
<code>flat_set</code>/<code>flat_multiset</code>, C++23) and <strong>other</strong>
(C-style arrays, strings, streams, <code>bitset</code>).</p>
""", []),
    (4, "Requirements on Elements", """
<p>Containers use <strong>value semantics</strong>: they store copies, assign with
<code>operator=</code>, destroy with the destructor &mdash; element types should be
copyable. For reference semantics store pointers, <code>std::reference_wrapper</code>
(<code>std::ref()</code>/<code>cref()</code>, <code>.get()</code>) or
<code>std::unique_ptr</code>. Move-only types can be stored, but some operations then
won&rsquo;t compile. Template parameters include an <strong>allocator</strong> (default
<code>std::allocator&lt;T&gt;</code> &mdash; ignore it unless you have special memory
needs) and, for associative containers, a <strong>comparator</strong> (default
<code>std::less</code> / <code>operator&lt;</code>). With the defaults, elements
need:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Member function</th><th>Description</th><th>Notes</th></tr>
<tr><td>Copy constructor</td><td>Creates a new element equal to the old one, safe to destruct independently.</td><td>Used on every insert except emplace member functions.</td></tr>
<tr><td>Move constructor</td><td>Creates a new element by moving all content from the source.</td><td>Used for rvalue sources and when a vector grows; must be <code>noexcept</code>, otherwise it won&rsquo;t be used!</td></tr>
<tr><td>Assignment operator</td><td>Replaces element contents with a copy of the source.</td><td>Used whenever you modify an element.</td></tr>
<tr><td>Move assignment operator</td><td>Replaces element contents by moving from the source.</td><td>For rvalue sources; should be <code>noexcept</code>.</td></tr>
<tr><td>Destructor</td><td>Cleans up an element.</td><td>Used whenever an element is removed or a container is resized/destroyed.</td></tr>
<tr><td>Default constructor</td><td>Constructs an element without arguments.</td><td>Required only for certain operations (e.g. <code>resize()</code> with one argument, <code>map::operator[]</code>).</td></tr>
<tr><td><code>operator==</code></td><td>Compares two elements for equality.</td><td>Required for keys in unordered associative containers and certain operations.</td></tr>
<tr><td><code>operator&lt;</code></td><td>Determines whether one element is less than another.</td><td>Required for keys in ordered associative containers and flat adapters, and certain operations.</td></tr>
<tr><td><code>operator&gt;, &lt;=, &gt;=, !=</code></td><td>Compares two elements.</td><td>Required when comparing two containers.</td></tr>
</table>
"""), ('Warning', """
<p>The Standard Library containers often move or copy elements &mdash; for best
performance make the stored type support move semantics (Chapter&nbsp;9), or keep copy
construction/assignment as efficient as possible.</p>
""")]),
    (4, "Exceptions and Error Checking", """
<p>Containers provide <strong>limited error checking</strong> &mdash; clients ensure valid
use. Some member functions throw in certain conditions (e.g. out-of-bounds
<code>at()</code>, <code>out_of_range</code> from empty adapter <code>front()</code>
access); this chapter notes exceptions where appropriate.</p>
""", []),
    (3, "Sequential Containers", """
<p>Sequential containers store elements <em>in a sequence</em>. The best way to learn them
is with <code>vector</code> first &mdash; then switching to another sequential container is
easy.</p>
""", []),
    (4, "vector", """
<p><code>std::vector</code> (<code>&lt;vector&gt;</code>) is a dynamic array &mdash;
<em>your default container</em>: constant-time random access, amortized constant
<code>push_back()</code>, linear insert/delete elsewhere. Template: <code>vector&lt;T,
Allocator = allocator&lt;T&gt;&gt;</code>; <code>constexpr</code> since C++20 (usable at
compile time).</p>
<p><strong>Fixed-length vectors</strong> &mdash; a vector of N elements behaves like a safe
array: <code>operator[]</code> (unchecked, undefined out-of-bounds), <code>at()</code>
(checked, throws <code>out_of_range</code>), <code>front()/back()</code>, iterators. The
book&rsquo;s test-score normalizer reads 10 scores, tracks the max, then divides each by
<code>max/100</code> (panels). <strong>Dynamic-length vectors</strong>: start empty and
<code>push_back()</code> in a loop &mdash; the vector allocates as needed (panel).
<strong>Formatting/printing</strong> (C++23): <code>println("{}", values)</code> prints
<code>[1.1, 2.2, 3.3]</code>, <code>println("{:n}", values)</code> without brackets.</p>
<p><strong>Details</strong> &mdash; constructors: <code>vector&lt;int&gt;(10, 100)</code>
(10&times;100), zero-init default values, initializer lists, CTAD
(<code>vector{1,2,3}</code>); <code>assign()</code> replaces all elements;
<code>swap()</code> is constant time; the six comparison operators compare
lexicographically. <strong>Iterators</strong>: prefer range-based for over explicit
iterators; <code>cbegin()/cend()</code> give <code>const_iterator</code>s (read-only;
converting back to <code>iterator</code> doesn&rsquo;t compile); iterators are
pointer-unsafe &mdash; dereferencing <code>end()</code> or mixing iterators of different
containers is undefined behavior (MSVC debug asserts). Vector iterators are
<em>random access</em> (<code>it += 5; --it;</code>). When iterating over object elements,
<code>it-&gt;member()</code> works; for references in a vector use
<code>vector&lt;reference_wrapper&lt;string&gt;&gt;</code> with <code>ref()</code> and
<code>.get()</code>.</p>
<p><strong>Adding and removing</strong> &mdash; <code>insert()</code> overloads: single
element, n copies, iterator range, initializer list, and rvalue/move variants;
C++23&rsquo;s <code>append_range()</code> adds a whole range; <code>erase()</code> removes
one element or a range; <code>clear()</code>; <code>pop_back()</code>; C++20 free
functions <code>std::erase(values, 2)</code> / <code>std::erase_if(values, pred)</code>
(the elegant form of the remove-erase idiom). Insert/erase in the middle shifts subsequent
elements &mdash; <strong>linear time, and iterators at or after the point of change are
invalidated</strong>. <strong>Emplace operations</strong> construct in place:
<code>vec.emplace_back(5, 'a')</code> vs <code>push_back(string(5, 'a'))</code>;
<code>emplace_back()</code> returns a reference to the new element.</p>
<p><strong>Memory allocation</strong> &mdash; a vector over-allocates: <code>size()</code>
vs <code>capacity()</code> (elements insertable without reallocation =
<code>capacity() - size()</code>; free helpers <code>std::size()</code>/<code>std::empty()</code>/<code>std::ssize()</code>).
<code>push_back()</code> is <em>amortized constant</em>; a reallocation moves everything
and <strong>invalidates all iterators</strong> &mdash; if you don&rsquo;t control
reallocations, assume every insertion invalidates them. Control it with
<code>reserve()</code> (capacity, not size!) or a sized constructor. Reclaim memory with
<code>shrink_to_fit()</code> (a request) or the idiom <code>vector&lt;int&gt;().swap(v);</code>
(guaranteed). <code>data()</code> gives direct access to the contiguous storage.</p>
<p><strong>Move semantics</strong> &mdash; all containers have move constructor/assignment;
returning a vector by value is free. Element move members must be
<code>noexcept</code> for reallocations to use them &mdash; otherwise the container copies
to preserve strong exception safety (<code>std::move_if_noexcept()</code> encapsulates
this). The <strong>RoundRobin</strong> example (panels) wraps a vector into a generic
round-robin scheduler: <code>add()</code>/<code>remove()</code> protect
<code>m_nextElement</code> across reallocations and erasures by saving the iterator offset
(<code>ptrdiff_t pos</code>), <code>getNext()</code> cycles modulo the size; a
<code>Process</code>/<code>Scheduler</code> demo shows time slices and removal.</p>
""", []),
    (4, "The vector<bool> Specialization", """
<p>The standard requires a <code>vector&lt;bool&gt;</code> specialization packing bits
(1 bit per bool, using some int-sized unit). Consequences: elements aren&rsquo;t real
bools &mdash; <code>operator[]</code> returns a <em>proxy reference</em> (assignment
flips the bit; <code>~</code> on the container complements all bits!), you can&rsquo;t
take element addresses, and algorithms expecting real references may fail. The space
savings rarely justify it &mdash; use <code>bitset</code> for packed flags or
<code>vector&lt;char&gt;</code>/<code>vector&lt;int&gt;</code> for real elements.</p>
""", []),
    (4, "deque", """
<p><code>std::deque</code> (double-ended queue, <code>&lt;deque&gt;</code>) is like a
vector with constant-time insertion/removal at <em>both</em> ends: it adds
<code>push_front()</code>, <code>pop_front()</code>, <code>emplace_front()</code> and
C++23 <code>prepend_range()</code>. Unlike vector it never moves elements to bigger arrays
&mdash; elements are <em>not</em> contiguous and its memory scheme is not exposed
(<code>data()</code> unavailable). Random access remains constant time.</p>
""", []),
    (4, "list", """
<p><code>std::list</code> (<code>&lt;list&gt;</code>) is a doubly linked list: constant-time
insert/delete at any position once located, but <strong>no random access</strong> &mdash;
only <code>front()</code>/<code>back()</code> reach elements directly (linear otherwise);
its iterators are bidirectional. Single-element add/remove is constant time, multi-element
linear. <strong>Splicing</strong> inserts an entire list into another in constant time
&mdash; but is <em>destructive</em> to the source (panel: dictionary words merged). The
list-specific algorithm members beat the generic ones (they manipulate links, no copying):
the enrollment example merges course rosters with <code>append_range()</code>,
<code>sort()</code>, <code>unique()</code>, <code>remove()</code> (panel) &mdash; and
earns the right to use <code>splice()</code>, <code>merge()</code>,
<code>remove()</code>/<code>remove_if()</code>, <code>unique()</code>,
<code>sort()</code>, <code>reverse()</code> as members:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Member function</th><th>Description</th></tr>
<tr><td><code>remove()</code>, <code>remove_if()</code></td><td>Removes all elements matching certain criteria from a list and returns the number of removed elements.</td></tr>
<tr><td><code>unique()</code></td><td>Removes duplicate consecutive elements from a list, based on <code>operator==</code> or a user-supplied binary predicate, and returns the number of removed elements.</td></tr>
<tr><td><code>merge()</code></td><td>Merges two lists. Both lists must be sorted according to <code>operator&lt;</code> or a user-defined comparator. Like <code>splice()</code>, <code>merge()</code> is destructive to the list passed as an argument.</td></tr>
<tr><td><code>sort()</code></td><td>Performs a stable sort on elements in a list.</td></tr>
<tr><td><code>reverse()</code></td><td>Reverses the order of the elements in a list.</td></tr>
</table>
""")]),
    (4, "forward_list", """
<p><code>std::forward_list</code> (<code>&lt;forward_list&gt;</code>) is a singly linked
list &mdash; less memory, forward iteration only. Since there is no way back, it adds
<code>before_begin()</code>/<code>cbefore_begin()</code> (an imaginary element before the
first) and <code>after</code>-style members: <code>insert_after()</code>,
<code>erase_after()</code>, <code>emplace_after()</code>, <code>splice_after()</code>,
C++23 <code>insert_range_after()</code>/<code>prepend_range()</code>. Versus
<code>list</code>: no <code>back()/push_back()/pop_back()</code>, no <code>size()</code>,
no <code>insert()/erase()</code> at an iterator &mdash; but the same special algorithms
(<code>sort()</code>, <code>merge()</code>, <code>remove()</code>,
<code>unique()</code>&hellip;) as members. The example splices lists at the front
(<code>splice_after(list1.before_begin(), list2)</code>) and appends at the end by walking
an iterator to the last element, then <code>insert_after()</code>.</p>
""", []),
    (4, "array", """
<p><code>std::array&lt;T, N&gt;</code> (<code>&lt;array&gt;</code>) is a fixed-size
container &mdash; a safer C-style array: knows <code>size()</code>, supports
range-based-for, iterators, <code>fill()</code>, comparisons; random access; stack
friendly. Without initializer values, elements are <em>uninitialized</em> (like C arrays,
unlike vector). CTAD (<code>array myArray { 11, 22, 33 }</code>);
<code>std::get&lt;n&gt;(arr)</code> checks the (compile-time) index &mdash;
<code>get&lt;10&gt;</code> on a 3-element array is a compile error; free
<code>std::size()</code> works too. <code>std::to_array()</code> converts a C-style array
(<code>to_array(carray)</code> &rarr; <code>array&lt;double, 4&gt;</code>).</p>
""", []),
    (3, "Sequential Views", """
<p>Non-owning views over a contiguous sequence of data &mdash; <code>span</code> and
<code>mdspan</code>.</p>
""", []),
    (4, "span", """
<p>Why overload <code>print()</code> for <code>vector</code>, C-arrays and
<code>array</code>? <code>std::span&lt;int&gt; values</code> (<code>&lt;span&gt;</code>)
writes it <strong>once</strong> for all of them (panels). A span is a pointer + count:
cheap to copy, pass by value, <strong>never copies data</strong>. Constructors take a whole
vector/array/C-array or any contiguous part (address + count); subviews via
<code>subspan(offset, count)</code>, <code>first(n)</code>, <code>last(n)</code>; usual
members <code>begin/end/front/back/operator[]/data/size/empty</code>. Unlike
<code>string_view</code>, a span can be <strong>read/write</strong> &mdash; modifying
through it modifies the underlying container. Prefer <code>span&lt;const T&gt;</code> for
read-only parameters.</p>
""", []),
    (4, "mdspan", """
<p><code>std::mdspan</code> (C++23, <code>&lt;mdspan&gt;</code>) is a multidimensional
view over contiguous data: <code>ElementType</code>, <code>Extents</code> (dimension
count/sizes &mdash; static or dynamic <code>dynamic_extent</code>), a
<code>LayoutPolicy</code> (<code>layout_right</code> row-major default,
<code>layout_left</code> column-major, <code>layout_stride</code>) and an
<code>AccessorPolicy</code> (default <code>default_accessor</code>; custom ones &mdash;
tiled, Hilbert curve &mdash; are possible). Construct with a pointer plus one or more
(dynamically sized) extents; access with the multidimensional
<code>operator[]</code> (<code>mdSpan[i, j]</code>); query
<code>extents().extent(n)</code>, <code>stride(n)</code>, <code>size()</code>. Panels show
a 2&times;4 row-major view of 8 ints, the column-major <code>layout_left</code> variant
(flipped output) and a mixed static/dynamic extent.</p>
""", []),
    (3, "Container Adapters", """
<p><code>queue</code>, <code>priority_queue</code> and <code>stack</code> wrap a
sequential container (swappable via template parameter) and expose only the operations
appropriate to the data-hiding concept &mdash; no iterators, no bulk erase, not usable in
range-based for loops.</p>
""", []),
    (4, "queue", """
<p><code>template &lt;typename T, typename Container = deque&lt;T&gt;&gt; class
queue</code> &mdash; FIFO with nine operations (<code>push()</code>,
<code>pop()</code>, <code>front()</code>, <code>back()</code>, <code>empty()</code>,
<code>size()</code>&hellip;). The underlying container must provide
<code>push_back()</code> and <code>pop_front()</code> &mdash; so only <code>deque</code>
and <code>list</code> qualify (C++23 adds a constructor from an iterator pair).
<code>front()</code>/<code>back()</code> return (const) references. Warning:
<code>pop()</code> does <em>not</em> return the element &mdash; grab
<code>front()</code> first. The <strong>PacketBuffer</strong> example (panels) buffers
network packets with a max size &mdash; over-capacity packets dropped, FIFO processing;
note that real use needs thread synchronization (Chapter&nbsp;27).</p>
""", []),
    (4, "priority_queue", """
<p><code>template &lt;typename T, typename Container = vector&lt;T&gt;, typename Compare
= less&lt;T&gt;&gt;</code> &mdash; keeps elements in priority order (a heap):
<code>top()</code> is the <em>highest</em> priority (with the default
<code>less</code>, the &ldquo;largest&rdquo;; equal priorities are unordered). The
underlying container needs random-access iterators (<code>vector</code> or
<code>deque</code> &mdash; not <code>list</code>). The fewest operations of any adapter:
<code>push()</code>, <code>pop()</code>, <code>top()</code>, <code>empty()</code>,
<code>size()</code>; <code>top()</code> returns a reference-to-const (modifying would break
the order) and there is no access to the tail. The <strong>ErrorCorrelator</strong>
example (panels): errors with priorities compared via <code>operator&lt;=&gt;</code>,
processed highest-priority first.</p>
""", []),
    (4, "stack", """
<p><code>template &lt;typename T, typename Container = deque&lt;T&gt;&gt; class
stack</code> &mdash; LIFO; <code>vector</code>, <code>list</code> or
<code>deque</code> underneath. C++23 adds a range constructor. Revising the
ErrorCorrelator to hand out the <em>most recent</em> error is a one-line change &mdash;
swap <code>priority_queue</code> for <code>stack</code>; the <code>push</code>/<code>pop</code>/<code>top</code>
interface is identical.</p>
""", []),
    (3, "Associative Containers", """
<p>Three families map keys to values instead of storing a linear sequence:
<strong>ordered</strong> (<code>map</code>/<code>multimap</code>/<code>set</code>/<code>multiset</code>
&mdash; sorted, logarithmic everything), <strong>unordered</strong> (hash tables &mdash;
average constant time) and <strong>flat adapters</strong> (C++23 sorted sequential
containers with cache-friendly layouts).</p>
""", []),
    (4, "Ordered Associative Containers", """
<p>First the <strong><code>std::pair</code></strong> utility (<code>&lt;utility&gt;</code>):
two heterogeneous values with <code>.first</code>/<code>.second</code>, comparisons
(lexicographic), CTAD (panel). Then <strong><code>map</code></strong>
(<code>&lt;map&gt;</code>) &mdash; key/value pairs kept <em>sorted by key</em> (a balanced
tree internally, not exposed); insert/delete/lookup all logarithmic; enumeration yields
keys in order; use it whenever you&rsquo;d hand-roll a sorted association. Template:
<code>map&lt;Key, T, Compare = less&lt;Key&gt;, Allocator&gt;</code>. Construction uses
<code>pair</code>s or initializer lists &mdash; CTAD struggles with
<code>{"Marc G."s, 12}</code>, write explicit pairs with the <code>s</code> string
literal. C++23 formats maps: <code>{"Marc G.": 12, ...}</code>.</p>
<p><strong>Inserting</strong> &mdash; <code>insert()</code> returns
<code>pair&lt;iterator, bool&gt;</code> (success &rarr; iterator to the element; failure
&rarr; existing key) &mdash; use <code>if (auto [iter, success] { m.insert(...) }; success)</code>
with structured bindings; <code>insert_or_assign()</code> overwrites;
C++23 <code>insert_range()</code>; <code>operator[]</code> always succeeds but
default-constructs missing values (needs a default constructor, less efficient);
<code>try_emplace()</code>/<code>emplace()</code> construct values in place only if the key
is new. <strong>Iterators</strong> are bidirectional over <code>pair&lt;const Key,
T&gt;</code> &mdash; the key is immutable (modifying it is a compile error); iterate with
structured bindings: <code>for (const auto&amp; [key, data] : dataMap)</code>.
<strong>Lookup</strong> &mdash; <code>operator[]</code> (inserts!), <code>at()</code>
(throws <code>out_of_range</code>), <code>find()</code> (iterator or <code>end()</code>),
<code>contains()</code> (bool). <strong>Removing</strong> &mdash; <code>erase()</code> by
iterator, key (count returned) or range. <strong>Nodes</strong> &mdash; ordered/unordered
associative containers are node-based: <code>extract()</code> returns a
<em>node handle</em> (sole owner, read/write key &amp; value) &mdash; reinsert into another
container with zero copying/moving; <code>merge()</code> moves all compatible nodes
(duplicates left behind in the source). The <strong>BankDB</strong> example (panels):
<code>map&lt;int, BankAccount&gt;</code> with <code>emplace</code>, find by number or name,
and <code>merge()</code> to combine databases.</p>
<p><strong><code>multimap</code></strong> allows duplicate keys: no
<code>operator[]</code>/<code>at()</code>; inserts always succeed (check first to avoid
redundant key/value pairs); lookup with <code>equal_range()</code> /
<code>lower_bound()</code>+<code>upper_bound()</code> (all entries for a key live
together); erase-by-key removes <em>all</em> matches. The <strong>BuddyList</strong>
example (panels) stores name&rarr;buddy pairs and gathers friends with
<code>equal_range()</code> &mdash; or in one lazy pipeline with
<code>ranges::subrange | views::values | ranges::to&lt;vector&gt;()</code>.
<strong><code>set</code></strong> (<code>&lt;set&gt;</code>) is a map without values:
unique, sorted elements; the interface mirrors map minus value handling; elements are
immutable. The <strong>AccessList</strong> example (panels) keeps sorted unique users in a
<code>set&lt;string&gt;</code>. <strong><code>multiset</code></strong> allows duplicate
elements.</p>
""", []),
    (4, "Unordered Associative Containers Or Hash Tables", """
<p><code>unordered_map</code>, <code>unordered_multimap</code>,
<code>unordered_set</code>, <code>unordered_multiset</code> &mdash; the same interfaces,
but <strong>unsorted hash tables</strong>: average constant-time insert/delete/lookup
(worst linear). <strong>Hash functions</strong>: keys hash to bucket indices in an array
of buckets; equal indices are <em>collisions</em>, resolved by <strong>linear
chaining</strong> (each bucket points to a linked list &mdash; Figure&nbsp;18.1). A lookup
= one hash call + equality checks along the chain; a <em>perfect hash</em> (no collisions)
is constant time, real ones average near 1. The standard provides hashes for pointers,
integral/floating types, strings, <code>string_view</code>, <code>optional</code>,
<code>variant</code> and more; for your own key types write a
<code>std::hash</code> specialization &mdash; the allowed exception to &ldquo;never touch
namespace std&rdquo; (panel: <code>IntWrapper</code> + <code>hash&lt;IntWrapper&gt;</code>
delegating to <code>hash&lt;int&gt;</code>). <code>unordered_map</code> takes five
template parameters (key, value, hash, equality comparator, allocator); iteration order is
unspecified and can differ per system. Versus <code>map</code>: no
<code>lower_bound()/upper_bound()</code> (order!), but bucket APIs
(<code>bucket()</code>, <code>bucket_count()</code>, <code>bucket_size()</code>,
<code>load_factor()</code>, <code>max_load_factor()</code>, <code>rehash()</code>,
local iterators <code>cbegin(n)/cend(n)</code>) &mdash; all shown in the
<strong>phoneBook</strong> example (panel).
<code>unordered_multimap</code>/<code>unordered_multiset</code>: duplicate keys/elements;
no <code>operator[]</code>/<code>at()</code>; lookups via <code>equal_range()</code>.</p>
""", [('Note', """
<table class="booktable">
<tr><th>Operation</th><th>map</th><th>unordered_map</th></tr>
<tr><td>insert / insert_or_assign / try_emplace / emplace / erase / clear / extract / merge / find / contains / count / equal_range</td><td>&#9679;</td><td>&#9679;</td></tr>
<tr><td><code>operator[]</code>, <code>at()</code></td><td>&#9679;</td><td>&#9679;</td></tr>
<tr><td>sorted iteration order; <code>lower_bound()</code>, <code>upper_bound()</code>, <code>key_comp()</code></td><td>&#9679;</td><td>&#9633;</td></tr>
<tr><td>bucket interface: <code>bucket()</code>, <code>bucket_count()</code>, <code>bucket_size()</code>, <code>max_bucket_count()</code>, <code>rehash()</code>, local iterators <code>begin(n)/end(n)</code></td><td>&#9633;</td><td>&#9679;</td></tr>
<tr><td><code>load_factor()</code>, <code>max_load_factor()</code></td><td>&#9633;</td><td>&#9679;</td></tr>
<tr><td>average complexity of insert/delete/lookup</td><td>O(log N)</td><td>O(1) &mdash; worst O(N)</td></tr>
</table>
""")]),
    (4, "Flat Set and Flat Map Associative Container Adapters", """
<p>C++23 adds <code>std::flat_set</code>/<code>flat_multiset</code>
(<code>&lt;flat_set&gt;</code>) and <code>std::flat_map</code>/<code>flat_multimap</code>
(<code>&lt;flat_map&gt;</code>): an associative interface over sorted
<em>sequential</em> containers (two for flat_map &mdash; keys and values; default
<code>vector</code>, any random-access container works). Unique keys like
<code>set</code>/<code>map</code>; interface nearly identical &mdash; but
<strong>no node handles</strong> and <strong>random-access</strong> iterators (vs
bidirectional). Trade-off: linear insert/delete (element shifting), logarithmic lookup,
but iteration and cache behavior are much better and memory per element is lower. They are
often drop-in replacements &mdash; the AccessList becomes
<code>flat_set&lt;string&gt; m_allowed;</code> with nothing else changed.</p>
""", []),
    (4, "Performance of Associative Containers", """
<p>Which flavor? <strong>Iteration-heavy</strong> &rarr; flat adapters (contiguous
memory). <strong>Other operations</strong> &rarr; unordered usually beats ordered.
Real requirements &rarr; benchmark all three (Chapter&nbsp;29). Ordered needs
<code>operator&lt;</code> for your keys; unordered needs a hash &mdash; usually harder to
write.</p>
""", []),
    (3, "Other Containers", """
<p>C-style arrays, strings, streams and <code>bitset</code> share container
characteristics.</p>
""", []),
    (4, "Standard C-Style Arrays", """
<p>Raw pointers satisfy the iterator requirements &mdash; so C-style arrays plug straight
into Standard Library algorithms and member functions: iterators are
<code>&amp;values[0]</code> .. <code>&amp;values[0] + size</code> (or just the array name
+ count). <code>std::begin()/std::size()</code> work on statically allocated arrays not
accessed through pointers (not on dynamically allocated ones). Copy into a vector with
<code>vec.insert(end(vec), cbegin(values), cend(values))</code> or C++23
<code>vec.append_range(values)</code>.</p>
""", []),
    (4, "Strings", """
<p>A <code>string</code> is a sequential container of characters &mdash; use
<code>insert()</code>, <code>push_back()</code>, range-based for and iterators like any
container (panel). Beyond that, strings add a host of member/friend functions &mdash; a
cluttered interface (Chapter&nbsp;6 design pitfall); the string class is covered in
Chapter&nbsp;2.</p>
""", []),
    (4, "Streams", """
<p>Streams don&rsquo;t store elements but are sequences of characters &mdash; usable with
the stream iterators of Chapter&nbsp;17; no Standard Library container member functions
apply.</p>
""", []),
    (4, "bitset", """
<p><code>std::bitset&lt;N&gt;</code> (<code>&lt;bitset&gt;</code>) is a fixed-length
bit sequence with N fixed at compile time &mdash; not a true container (no iteration, no
element type) but a handy utility: <code>set()</code>/<code>reset()</code>/<code>flip()</code>/<code>test()</code>,
<code>operator[]</code>, <code>to_string()</code> (leftmost char = highest bit),
construction from 0/1 strings, and full bitwise operators
(<code>&amp;, |, ^, ~, &lt;&lt;, &gt;&gt;</code>) with the usual conventions (panels). The
<strong>CableCompany</strong> example (panels) maps package and customer names to
<code>bitset&lt;10&gt;</code> channel sets &mdash; <code>addPackage</code>,
<code>newCustomer</code>, <code>addPackageToCustomer</code> (a single
<code>|=</code>!), <code>getCustomerChannels</code>.</p>
""", []),
    (3, "Summary", """
<p>The Standard Library provides a complete, professional set of containers: sequential
containers and views, adapters and associative containers (ordered, unordered, flat),
plus strings, streams and bitsets &mdash; use them instead of writing your own data
structures. Next: function pointers, function objects and lambda expressions
(Chapter&nbsp;19) &mdash; the key to the generic algorithms of Chapter&nbsp;20.</p>
""", []),
    (3, "Exercises", """
<p>Four challenges: (1) vector practice &mdash; start <code>{2, 5}</code>, insert 3 and 4
in place, prepend a <code>{0, 1}</code> vector, fill a third vector by iterating
<em>in reverse</em>, print with <code>println()</code> and with a range-based for;
(2) a <code>phone_book</code> module &mdash; a PhoneBook storing phone numbers per
Person (Exercise 15-4&rsquo;s Person with its user-defined literal) with add/remove/get
member functions; (3) replace your Exercise 15-1 <code>AssociativeArray</code> with a
Standard Library container &mdash; what changes in <code>main()</code>?; (4) a
non-template <code>average()</code> over a sequence of doubles working with vector or
array subsequences &mdash; bonus: make it a template restricted to integral/floating-point
types and note the effect on your tests.</p>
""", []),
]

FIGURES = {
    "Unordered Associative Containers Or Hash Tables": [
        ("work/ch18/images/fig18_1_hash_collisions.png",
         "FIGURE 18.1: A hash table using linear chaining. Two collisions: 'Marc G.' and 'John D.' share bucket 128; 'Scott K.' and 'Johan G.' share bucket 129."),
    ],
}
