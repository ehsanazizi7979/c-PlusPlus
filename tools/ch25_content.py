#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 25 content: Customizing and Extending the Standard Library.

Schema (as consumed by tools/build_html.py):
  SECTIONS: list of (level, title, summary_html, callouts) tuples;
            code_blocks.json 'section' and FIGURES keys use the title.
  FIGURES:  {section title: [(work/ch25/images/....png, "FIGURE 25.1: ...")]}
  TABLES:   rendered as callouts with <table class="booktable">.
"""

CHAPTER = 25
TITLE = "Customizing and Extending the Standard Library"
PAGES = "961\u2013995"

INTRO = """\n<p>Chapter 25 caps the Standard Library tour with its extension points. It covers
allocators (and polymorphic memory resources) that customize how containers allocate memory, then
turns to writing your own Standard Library-style code: a modernized <code>find_all()</code>
algorithm with concepts, projections, and sentinels, and &mdash; over most of the chapter &mdash;
an almost complete development of a Standard Library-compliant <code>directed_graph</code>
container with its own iterator, reverse iterator support, adjacent-node ranges, and
initializer-list/range interfaces. The chapter's own goal: even if you never write another
Standard Library container, you come to understand the library's mentality &mdash; and use it
better.</p>"""

TABLE_TYPES = """\n<table class="booktable">
<tr><th>Type name</th><th>Description</th></tr>
<tr><td><code>value_type</code></td><td>The element type stored in the container</td></tr>
<tr><td><code>reference</code></td><td>A reference to the element type stored in the container</td></tr>
<tr><td><code>const_reference</code></td><td>A reference-to-const to the element type stored in the container</td></tr>
<tr><td><code>iterator</code></td><td>The type for iterating over elements of the container</td></tr>
<tr><td><code>const_iterator</code></td><td>A version of iterator for iterating over const elements of the container</td></tr>
<tr><td><code>size_type</code></td><td>A type that can represent the number of elements in the container; usually <code>size_t</code> (from <code>&lt;cstddef&gt;</code>)</td></tr>
<tr><td><code>difference_type</code></td><td>A type that can represent the difference of two iterators for the container; usually <code>ptrdiff_t</code> (from <code>&lt;cstddef&gt;</code>)</td></tr>
</table>"""

TABLE_MEMBERS = """\n<table class="booktable">
<tr><th>Member function</th><th>Description</th><th>Worst-case complexity</th></tr>
<tr><td>Default constructor</td><td>Constructs an empty container</td><td>Constant</td></tr>
<tr><td>Copy constructor</td><td>Performs a deep copy of the container</td><td>Linear</td></tr>
<tr><td>Move constructor</td><td>Performs a move constructing operation</td><td>Constant</td></tr>
<tr><td>Copy assignment operator</td><td>Performs a deep copy of the container</td><td>Linear</td></tr>
<tr><td>Move assignment operator</td><td>Performs a move assignment operation</td><td>Constant</td></tr>
<tr><td>Destructor</td><td>Destroys any elements left in the container and frees their heap-allocated memory, if any</td><td>Linear</td></tr>
<tr><td><code>iterator begin(); const_iterator begin() const;</code></td><td>Returns an iterator or const iterator referring to the first element in the container</td><td>Constant</td></tr>
<tr><td><code>iterator end(); const_iterator end() const;</code></td><td>Returns an iterator or const iterator referring to one-past-the-last element in the container</td><td>Constant</td></tr>
<tr><td><code>const_iterator cbegin() const;</code></td><td>Same as <code>begin() const</code></td><td>Constant</td></tr>
<tr><td><code>const_iterator cend() const;</code></td><td>Same as <code>end() const</code></td><td>Constant</td></tr>
<tr><td><code>operator==</code></td><td>Comparison operator that compares two containers</td><td>Linear</td></tr>
<tr><td><code>void swap(Container&amp;) noexcept;</code></td><td>Swaps the contents of the container passed to the member function with the object on which the member function is called</td><td>Constant</td></tr>
<tr><td><code>size_type size() const;</code></td><td>Returns the number of elements in the container</td><td>Constant</td></tr>
<tr><td><code>size_type max_size() const;</code></td><td>Returns the maximum number of elements the container can hold</td><td>Constant</td></tr>
<tr><td><code>bool empty() const;</code></td><td>Returns whether the container has any elements</td><td>Constant</td></tr>
</table>"""

TABLE_REVERSE = """\n<table class="booktable">
<tr><th>Type name</th><th>Description</th></tr>
<tr><td><code>reverse_iterator</code></td><td>The type for iterating over elements of the container in reverse order</td></tr>
<tr><td><code>const_reverse_iterator</code></td><td>A version of reverse_iterator for iterating over const elements of the container in reverse order</td></tr>
</table>"""

SECTIONS = [
    (3, "Allocators",
     """\n<p>Every Standard Library container takes an <b>Allocator</b> type as a template type
parameter, defaulting to <code>std::allocator&lt;T&gt;</code> &mdash; a simple wrapper around
<code>new</code>/<code>delete</code>. Every memory allocation a container performs goes through the
allocator's <code>allocate()</code>, every deallocation through <code>deallocate()</code>. Crucially,
<code>allocate()</code> only reserves uninitialized memory &mdash; it calls no constructor; a
placement <code>new</code> operator (Chapter 15) constructs objects in place, and
<code>deallocate()</code> likewise frees raw memory without running destructors. The panel shows the
<code>vector</code> signature with its Allocator parameter and a contrived custom allocator demo;
Chapter 29, &ldquo;Writing Efficient C++,&rdquo; shows a realistic object-pool allocator.</p>
<p>A custom allocator class must provide <code>allocate()</code>, <code>deallocate()</code>, and
several other required member functions and type aliases. Reasons to write one: unacceptable
allocator performance, or OS-specific capabilities like shared memory segments that must back
Standard Library containers. It is complex and easy to get wrong &mdash; not to be approached
lightly.</p>
<p>The Standard Library also has <b>polymorphic memory allocators</b>. The problem they solve: the
allocator being a template type parameter means <code>vector&lt;int, A1&gt;</code> and
<code>vector&lt;int, A2&gt;</code> are completely different types and cannot be assigned to one
another. Defined in <code>&lt;memory_resource&gt;</code> in the <code>std::pmr</code> namespace,
<code>std::pmr::polymorphic_allocator</code> is a proper Allocator whose behavior depends on the
<code>memory_resource</code> it is constructed with, not on template parameters &mdash; so different
polymorphic_allocators can behave in completely different ways while all sharing one type. The
standard provides built-in memory resources (including <code>monotonic_buffer_resource</code>) plus
template aliases such as <code>std::pmr::vector&lt;T&gt;</code>. Note that
<code>std::pmr::vector&lt;T&gt;</code> is still a different type from <code>std::vector&lt;T&gt;</code>,
but two <code>pmr::vector</code> objects affiliated with different memory resources are the same
type and mutually assignable.</p>
<p>In the author's experience both custom and polymorphic allocators are advanced, rarely used
features in day-to-day coding &mdash; he has never used them himself &mdash; so a detailed
discussion falls outside this book's scope; Appendix B points to dedicated Standard Library
references.</p>""",
     []),
    (3, "Extending the Standard Library",
     """\n<p>No library can include every utility every client might need, so the best libraries are
extensible. The Standard Library is inherently extensible thanks to its fundamental structure of
separating data from the algorithms that operate on them: you can write your own containers that
work with the standard algorithms by providing conforming iterators, and your own algorithms that
work with iterators from the standard containers. One rule is absolute: you are <b>not</b> allowed
to put your own containers and algorithms in the <code>std</code> namespace.</p>
<p>Why bother conforming? For trivial code it may not be worth the extra effort, but for
substantial code you plan to reuse it pays off three ways: other C++ programmers understand your
interfaces instantly; you can use your container or algorithm with the rest of the Standard Library
without special hacks or adapters; and the requirements force the rigor that produces solid
code.</p>""",
     [("Note", """\n<p>This book usually names functions without underscores and with each word of the
name capitalized except the first, for example <code>getIndex()</code>. However, this chapter talks
about extending the Standard Library, hence it uses the naming conventions used by the Standard
Library: function and member function names are all lowercase with underscores separating the
words, for example <code>get_index()</code>. Class names also follow the Standard Library naming
conventions.</p>""")]),
    (4, "Writing a Standard Library Algorithm",
     """\n<p>Suppose you want to find <i>all</i> elements matching a predicate in a range, together
with their positions. <code>find()</code>/<code>find_if()</code> return an iterator to only one
element; <code>copy_if()</code> fills the output with copies of the found elements, losing their
positions; even <code>copy_if()</code> with a <code>back_insert_iterator</code> into a
<code>vector&lt;reference_wrapper&lt;T&gt;&gt;</code> (Chapter 17) gives no positions. There is no
standard algorithm returning iterators to all matches &mdash; so write your own:
<code>find_all()</code>.</p>
<p>First the prototype, modeled on <code>copy_if()</code>: an input range, an output iterator for
the resulting matches, and a predicate, returning an output iterator one-past-the-last element
stored. Modern C++ constrains the template parameters properly: the <code>forward_iterator</code>
concept (dereferenceable, incrementable, and more), the
<code>output_iterator&lt;ForwardIterator&gt;</code> concept, and
<code>indirect_unary_predicate</code> &mdash; a predefined requirement set for unary predicate
arguments, &ldquo;indirect&rdquo; because the requirements apply to the type the iterator refers
to, not the iterator type itself. An alternative design omits the output iterator and returns an
input-sequence iterator over just the matches; that requires writing your own iterator class,
covered later in this chapter.</p>
<p>The implementation iterates all elements, uses <code>invoke()</code> to call the predicate on
each, and stores iterators to matching elements in the output sequence. Like
<code>copy_if()</code> it only overwrites existing output elements &mdash; so make the output big
enough, or use an adapter such as <code>back_insert_iterator</code>. The example collects matches
for values equal to 10 into a vector of iterators (no element copies!), counts them, and prints
each matched element with its position.</p>""",
     []),
    (4, "Modernized find_all",
     """\n<p>As Chapter 17 explains, most constrained algorithms accept a projection parameter, and
constrained algorithms typically pair a normal begin iterator with a different-typed end marker
&mdash; a <b>sentinel</b>. The modernized <code>find_all()</code> adds both: the
<code>sentinel_for</code> constraint ensures the expression <code>first != last</code> is valid,
and a <code>Projection</code> template parameter (defaulting to the identity operation)
transforms each element before the predicate is applied.</p>
<p>The test doubles each element through the projection and checks for 10, so it matches elements
equal to 5 &mdash; three of them, at positions 0, 2, and 6. Comparing the output with the previous
section makes the projection's effect obvious.</p>""",
     []),
    (4, "Writing a Standard Library Container",
     """\n<p>The Standard Library maintains a list of requirements every container must fulfill, plus
supplementary requirements for sequential, ordered associative, or unordered associative
containers. The book's suggested workflow: write the basic container first (as a class template,
general conventions only), then add iterator support so it works with the Standard Library
framework, then member functions and type aliases fulfilling the basic container requirements, and
finally any additional requirements. This chapter follows that path to develop a <b>directed
graph</b> (<i>digraph</i>) data structure.</p>
<p>A directed graph (Figure 25.1) consists of a set of nodes, also called vertices, connected by
directed edges &mdash; each edge has a direction, indicated by arrows. There are multiple memory
representations: edge lists, adjacency matrices, and adjacency lists. This implementation uses
adjacency lists: nodes are stored in a vector, and each node keeps an adjacency list of its
neighboring nodes. For the tiny graph of Figure 25.2 (A points to B and C, B points to C), that is
a table of rows {A: B, C}, {B: C}, {C: &mdash;} &mdash; stored as a vector whose elements each
represent one row: a node and its adjacency list.</p>
<p>All values stored in a <code>directed_graph</code> must be unique. This might not be the most
performant graph implementation &mdash; but the point of the chapter is the process of making a
data structure follow the Standard Library philosophy.</p>
<p>First the node type: <code>graph_node&lt;T&gt;</code> holds a value and a <code>std::set</code>
of indices of adjacent nodes (a set prevents duplicate adjacency entries), with a constructor and
a const-only <code>value()</code> accessor &mdash; values never change. It lives in a
<code>directed_graph:node</code> partition (<code>graph_node.cppm</code>) in a
<code>details</code> namespace, <i>not</i> exported from the module: users of directed graphs
should not touch graph nodes directly. No constraints are placed on <code>T</code>, just as with
<code>vector</code>: element requirements depend on which operations are actually performed. Note
that the constructor initializes <code>m_data(std::move(t))</code> with parentheses &mdash; uniform
initialization <code>m_data{std::move(t)}</code> might not compile when <code>T</code> is a
user-defined type.</p>
<p>Next the <code>directed_graph</code> class itself, defined in a <code>directed_graph</code>
module. It supports three basic operations &mdash; insertion, deletion, and lookup &mdash; and is
swappable. The element type is a template type parameter like <code>vector</code>'s. The interface
defines no user-provided copy/move constructors, assignment operators, or destructor: the class
follows the Rule of Zero (Chapter 9).</p>""",
     []),
    (4, "The Implementation",
     """\n<p>The implementation model: a list of nodes where each node contains its value and its set
of adjacent node <i>indices</i>; since adjacency lists reference nodes by index, nodes must be
index-accessible, so a <code>vector</code> of <code>graph_node</code> instances is the natural
storage. The first private members are the <code>node_container_type</code> alias and the
<code>m_nodes</code> vector.</p>
<p><b>Searching nodes.</b> Insert and delete both need to find a node by value, so a private
<code>find_node()</code> helper comes first, with const and non-const overloads. The implementation
uses the <code>find_if()</code> algorithm (Chapter 20) over <code>m_nodes</code>, returning an
iterator to the matching node or end. The function header looks confusing, particularly the
mandatory <code>typename</code>: <code>node_container_type::iterator</code> (i.e.,
<code>vector&lt;details::graph_node&lt;T&gt;&gt;::iterator</code>) is dependent on the
<code>T</code> template parameter, so any dependent type must be prefixed with
<code>typename</code>.</p>
<p><b>Inserting nodes.</b> <code>insert()</code> first checks for an existing node with the given
value; if absent, it creates one via <code>emplace_back()</code>, passing the graph pointer and
the node value to the <code>graph_node</code> constructor. The interface takes <code>T</code> by
value &mdash; optimal here, per Chapter 9's &ldquo;Optimal Way to Pass Arguments to
Functions.&rdquo;</p>
<p><b>Inserting edges.</b> <code>insert_edge(from, to)</code> searches for both endpoint nodes,
returning false if either is missing; otherwise it computes the index of the to-node with the
<code>get_index_of_node()</code> helper and adds that index to the from-node's adjacency list. It
returns true if and only if the graph changed &mdash; hence the <code>.second</code> on the
<code>pair&lt;iterator,bool&gt;</code> returned by <code>set::insert()</code> (Chapter 18).</p>
<p><b>Deleting nodes.</b> <code>erase()</code> mirrors <code>insert()</code>: find the node, and
if it exists remove it. Removal is a two-step procedure: (1) remove the to-be-deleted node's index
from every adjacency list (updating remaining indices for the shift), then (2) remove the node
itself. A <code>graph_node::remove_node_index()</code> helper handles step 1 &mdash; tricky
because a <code>set</code>'s values cannot be modified, so the code converts the set to a vector,
updates the affected indices with <code>for_each()</code>, then clears the set and reinserts. (Not
the most performant &mdash; again, not the point.) A <code>directed_graph</code> helper
<code>remove_all_links_to()</code> iterates all nodes and drops the deleted node's index from each
adjacency list; with it, the actual <code>erase()</code> implementation becomes easy.</p>
<p><b>Deleting edges</b> mirrors inserting them: look up both nodes; if found, remove the to-node's
index from the from-node's adjacency list. <b>Removing all elements</b> is just
<code>clear()</code> on <code>m_nodes</code>; <b>swapping</b> two graphs swaps their single data
member, with an exported stand-alone <code>swap()</code> forwarding to the member. <b>Accessing
nodes</b> by index uses <code>operator[]</code>, which, exactly like <code>vector</code>'s,
performs no bounds checking.</p>
<p><b>Comparing graphs.</b> Two directed graphs are equal iff they contain the same set of nodes
and the same edges. The complication: graphs could have been built by inserting nodes in different
orders, so comparing <code>m_nodes</code> elementwise is wrong. Instead: compare sizes first; then
for each node of one graph, find the same node in the other (else not equal), convert both nodes'
adjacent <i>indices</i> to adjacent <i>values</i> with the
<code>get_adjacent_nodes_values()</code> helper (a <code>std::set&lt;T&gt;</code> of neighbor
values, built from the index list), and compare those sets.</p>
<p>A second <code>get_adjacent_nodes_values()</code> overload takes a node value and returns the
adjacent values for that node (empty set if the node does not exist). Then <b>size()</b> returns
the node count, and for testing there is <b>to_dot()</b>: graphs print in DOT, a graph description
language with tools that render them graphically &mdash; <code>to_dot()</code> emits
<code>digraph name {</code>, one <code>from -&gt; to</code> line per edge (or a bare node value for
isolated nodes), and the closing brace.</p>
<p>With the basic class complete, the test drive: insert 11, 22, 33, 44, 55; add edges
11&rarr;33, 22&rarr;33, 22&rarr;44, 22&rarr;55, 33&rarr;44, 44&rarr;55; print the DOT form;
remove edge 22&rarr;44 and node 44; print again; report the size. The output shows the six-edge
digraph, then the pruned one, and &ldquo;Size: 4&rdquo;.</p>""",
     []),
    (4, "Making directed_graph a Standard Library Container",
     """\n<p>The basic implementation follows the spirit, but not the letter, of the Standard
Library. To use the Standard Library algorithms on a <code>directed_graph</code> you must satisfy
the standard's container requirements: the mandated public type aliases (Table 25.1) and member
functions (Table 25.2).</p>
<p>Here are the aliases (except <code>iterator</code>/<code>const_iterator</code>, covered when
writing iterators). With them, member signatures can be refined: the earlier
<code>const T&amp; operator[](std::size_t index) const</code> becomes
<code>const_reference operator[](size_type index) const</code>. For the obligatory member
functions, the Rule of Zero means no explicit special members are needed; <code>size()</code>,
<code>max_size()</code>, and <code>empty()</code> are declared with <code>[[nodiscard]]</code> and
simply forward to the <code>m_nodes</code> vector (note the fully qualified
<code>typename directed_graph&lt;T&gt;::size_type</code> return types in the out-of-class
implementations).</p>
<p>Finally, just like <code>vector</code>, the unchecked <code>operator[]</code> is augmented with
<code>at()</code>, which throws <code>std::out_of_range</code> for an out-of-bounds index; its
implementation forwards to <code>m_nodes.at()</code>.</p>""",
     [("Note", "<b>Table 25.1:</b> Required type aliases for a Standard Library container." + TABLE_TYPES),
      ("Note", "<b>Table 25.2:</b> Required member functions for a Standard Library container, with worst-case complexity." + TABLE_MEMBERS)]),
    (4, "Writing an Iterator",
     """\n<p>The most important container requirement is iterator support: to work with the generic
algorithms, every container must provide an iterator type with overloaded
<code>operator++</code>, <code>*</code>, <code>-&gt;</code>, and <code>==</code>, plus operations
depending on its specific behavior. Four design decisions: (1) <i>what kind</i> &mdash;
bidirectional is a good fit for a directed graph (add <code>operator--</code>; a random-access
upgrade with <code>+</code>, <code>-</code>, <code>+=</code>, <code>-=</code>, <code>&lt;</code>,
<code>&gt;</code>, <code>&lt;=</code>, <code>&gt;=</code>, <code>[]</code> makes an excellent
exercise); (2) <i>element order</i> &mdash; the graph is unsorted, so iteration follows insertion
order (like <code>std::unordered_set</code>); all that matters is that <code>begin()</code> to
<code>end()</code> hits every element exactly once; (3) <i>internal representation</i> &mdash; a
wrapper around a <code>vector</code> iterator into <code>m_nodes</code>, whose own end iterator
becomes the graph's end marker; (4) <i>iterator vs const_iterator</i> &mdash; since node values
cannot change once in the graph (uniqueness!), both aliases point at one
<code>const_directed_graph_iterator_impl</code> template, like <code>std::set</code>. (If you do
have two iterator types, remember an iterator must convert to a const_iterator.)</p>
<p>The <code>const_directed_graph_iterator_impl&lt;DirectedGraph&gt;</code> class template is
parameterized on its graph type to keep a one-to-one mapping between iterator and container
instantiation. It does not need to derive from anything &mdash; anything that behaves like an
iterator is one &mdash; but to be usable by generic algorithms its traits must be specified. The
default <code>iterator_traits</code> grabs five aliases from the iterator itself, so the class
defines <code>value_type</code>, <code>difference_type</code>, <code>iterator_category</code>
(<code>std::bidirectional_iterator_tag</code>), <code>pointer</code>, and <code>reference</code>
directly. The class follows the Rule of Zero.</p>
<p>The member function implementations: the converting constructor initializes
<code>m_nodeIterator</code> (the default constructor is defaulted; operations on a
default-constructed iterator may have undefined results). The dereferencing operators are
asymmetric: <code>operator*</code> returns a reference to the actual element, while
<code>operator-&gt;</code> returns a <i>pointer</i> so the compiler can apply <code>-&gt;</code>
once more to reach the element's members. The prefix increment returns <code>*this</code>, the
postfix one returns the old iterator; decrement is analogous. Iterators need be no safer than raw
pointers &mdash; no bounds checking.</p>
<p>For the graph side: declare the iterator friendship (the iterator touches the private
<code>node_container_type</code>), add the <code>iterator</code>/<code>const_iterator</code>
aliases and the <code>begin()</code>/<code>end()</code>/<code>cbegin()</code>/<code>cend()</code>
prototypes. Because both aliases refer to const elements, users cannot modify node values through
iterators &mdash; duplicates would otherwise become possible (same principle as
<code>std::set</code>). The non-const <code>begin()</code>/<code>end()</code> overloads are not
strictly necessary but the container requirements demand them. The implementations simply forward
to <code>std::begin</code>/<code>std::end</code> on <code>m_nodes</code>, and
<code>cbegin()</code>/<code>cend()</code> forward to the const overloads.</p>
<p>With iterator support in place, other members are upgraded toward Standard Library
conventions. <code>insert()</code> changes from returning <code>bool</code> to returning
<code>std::pair&lt;iterator, bool&gt;</code>: the Boolean is true if the element was added, false
if it was already in the graph, and the iterator refers to the new or the existing element. A
hint-taking overload exists purely for symmetry with other containers (the hint is ignored), and a
range-taking overload is a member function template accepting iterators from any container,
implemented via <code>insert_iterator</code> (Chapter 17).</p>
<p><code>erase()</code> is split into iterator-based overloads &mdash; one taking a position, one
a range &mdash; both returning an iterator to the node after the last deleted one. And a public
<code>find()</code> member returning an iterator is specified; its implementation is left as
Exercise 25-3.</p>
<p>The payoff: iterate a <code>directed_graph</code> like any standard container, using iterators
explicitly (even the non-member <code>cbegin()</code>/<code>cend()</code>), range-based for, or
Standard Library algorithms &mdash; <code>find()</code>, <code>count_if()</code>, iterator-based
<code>erase()</code>. But note: since only const iterators exist, only non-modifying algorithms are
supported, just as with <code>std::set</code> (the remove-erase idiom does not compile).</p>""",
     [("Note", """\n<p>In the past, it was recommended to derive custom iterators from the
<code>std::iterator</code> class template, defined in <code>&lt;iterator&gt;</code>. This class
template has been deprecated and should not be used anymore.</p>""")]),
    (4, "Adding Support for Reverse Iterators",
     """\n<p>A container with bidirectional iterators is considered <b>reversible</b> and should
provide the two extra type aliases of Table 25.3, plus <code>rbegin()</code>/<code>rend()</code>
(symmetric with <code>begin()</code>/<code>end()</code>) and
<code>crbegin()</code>/<code>crend()</code> (symmetric with <code>cbegin()</code>/<code>cend()</code>).
The two new aliases are expressed with the standard <code>std::reverse_iterator</code> adapter
(Chapter 17), and the implementations are pure one-line forwardings built on
<code>begin()</code>/<code>end()</code>. Printing nodes in reverse order is then a plain loop from
<code>rbegin()</code> to <code>rend()</code>.</p>""",
     [("Note", "<b>Table 25.3:</b> Additional type aliases for reversible containers." + TABLE_REVERSE)]),
    (4, "Iterating over Adjacent Nodes",
     """\n<p>The earlier <code>get_adjacent_nodes_values()</code> copies adjacent nodes into another
container. To iterate adjacent nodes <i>without</i> copying, the book adds a
<code>const_adjacent_nodes_iterator_impl</code> class template following the same principles as
the main iterator (code omitted here &mdash; see the downloadable source archive), and augments
the interface with its alias, a small <code>nodes_adjacent_to_result</code> range structure (with
<code>begin()</code>/<code>end()</code>), and a <code>nodes_adjacent_to()</code> member function
returning an <code>std::optional</code> of that range &mdash; empty when the node value is not
found.</p>
<p>The implementation looks up the node and returns the range wrapping const iterators into its
adjacency index list (each of which dereferences to the neighbor's value). With it, printing all
neighbors of node 22 becomes a trivial range-based for over
<code>*nodesAdjacentTo22</code>.</p>""",
     []),
    (4, "Printing Graphs",
     """\n<p>Now that <code>nodes_adjacent_to()</code> exists, the <code>to_dot()</code> helper can
be simplified: iterate the graph itself with range-based for, get each node's neighbors via
<code>nodes_adjacent_to()</code>, and print either a bare node value (no neighbors) or one
<code>from -&gt; to</code> line per adjacent node.</p>""",
     []),
    (4, "Additional Standard Library-Like Functionality",
     """\n<p>A few more standard-shaped features complete the container. <b>assign()</b> (a range
overload as a member template, plus an initializer-list overload) clears the current graph and
inserts the given elements; the implementations are trivial one-liners. An <b>initializer-list
<code>insert()</code></b> overload adds nodes in bulk:
<code>graph.insert({ 66, 77, 88 })</code>.</p>
<p>Then come an <b>initializer-list constructor and assignment operator</b>. As the first
user-provided constructors/assignments, they force explicit defaulting of the default, copy, and
move variants. The assignment operator uses a copy-and-swap-like algorithm for the strong
exception guarantee: build the work in a temporary and commit with the non-throwing
<code>swap()</code>.</p>
<p>With them, graphs can be built with uniform initialization
(<code>directed_graph&lt;int&gt; graph { 11, 22, 33 };</code>) instead of
default-construct-then-<code>insert()</code>; they can be assigned from a braced list; and thanks
to the initializer-list constructor plus class template argument deduction (CTAD), the element
type can be dropped entirely:
<code>directed_graph graph { 11, 22, 33 };</code>.</p>
<p>An iterator-range constructor (a member template forwarding to <code>assign()</code>) is added
too, and C++23-style <b><code>insert_range()</code></b> inserts elements from any range &mdash;
constrained with the <code>std::ranges::input_range</code> concept &mdash; e.g. from a
<code>vector</code>. Finally, an extra <code>erase()</code> overload taking a node value returns
the number of nodes erased (always 0 or 1), like <code>std::set</code>.</p>""",
     []),
    (4, "Further Improvements",
     """\n<p>The class can grow further: a cycle check making the graph a directed acyclic graph;
random-access iterator support instead of bidirectional; node-related functionality like the
associative containers' <code>node_type</code> and <code>extract()</code> (Chapter 18); and
&mdash; more complicated &mdash; custom allocator support as all Standard Library containers have,
requiring the <code>std::allocator_traits</code> machinery (<code>construct()</code>,
<code>destroy()</code>, <code>propagate_on_container_move_assignment</code>,
<code>propagate_on_container_copy_assignment</code>,
<code>propagate_on_container_swap</code>, and more).</p>""",
     []),
    (4, "Other Container Types",
     """\n<p>The <code>directed_graph</code> is basically a sequential container that borrows
associative-container behaviors (like the return types of <code>insert()</code>). If you write a
pure sequential, ordered associative, or unordered associative container instead, follow that
category's specific requirement set: <code>deque</code> follows the sequential requirements almost
exactly (its only extra being an unrequired <code>resize()</code>); <code>map</code> models
ordered associative, and <code>unordered_map</code> unordered associative containers.</p>""",
     []),
    (3, "Summary",
     """\n<p>This chapter introduced allocators that customize how memory is allocated and
deallocated for containers, showed how to write your own algorithms working with Standard Library
container data, and &mdash; for most of its length &mdash; walked almost the complete development
of a Standard Library-compliant <code>directed_graph</code> container. Thanks to its iterator
support it is compatible with the Standard Library algorithms.</p>
<p>Even if you never write another Standard Library algorithm or container, you now have an
appreciation for the steps involved and a better understanding of the Standard Library's
mentality and capabilities &mdash; and can put it to better use. This chapter concludes the tour
of the C++ Standard Library; some features remain omitted (see Appendix B). Do not force these
features into programs without a real need &mdash; but where they make sense, start with the
containers, throw in an algorithm or two, and before you know it you'll be a convert!</p>""",
     []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but if
stuck, first reread parts of the chapter.</p>
<p><b>Exercise 25-1</b> &mdash; Write an algorithm <code>transform_if()</code>, similar to
<code>transform()</code> (Chapter 20) but accepting an extra predicate and transforming only
elements for which the predicate returns true; other elements are left untouched. Test it by
creating an array of integers and using <code>transform_if()</code> to copy them into a vector
while multiplying all odd values by 2.</p>
<p><b>Exercise 25-2</b> &mdash; Write an algorithm <code>generate_fibonacci()</code> that fills a
given range with a Fibonacci series (0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, &hellip;; each
value is the sum of the two previous ones). Your implementation may contain no manually written
loops and no recursion &mdash; use the Standard Library's <code>generate()</code> algorithm to do
most of the work. (The ratio of successive Fibonacci numbers converges to the golden ratio,
1.618034&hellip;, which occurs throughout nature &mdash; tree branching, artichoke flowers,
petals, shells &mdash; and is artistically attractive, hence its use by architects and garden
designers.)</p>
<p><b>Exercise 25-3</b> &mdash; Implement a <code>find(const T&amp;)</code> member function for
the <code>directed_graph</code> class template.</p>
<p><b>Exercise 25-4</b> &mdash; All associative containers have a <code>contains()</code> member
function returning whether a given element is in the container. Add an implementation of
<code>contains()</code> to <code>directed_graph</code>.</p>""",
     []),
]

FIGURES = {
    "Writing a Standard Library Container": [
        ("work/ch25/images/fig25_1_directed_graph.png",
         "FIGURE 25.1: A directed graph &mdash; nodes (vertices) connected by directed edges, "
         "each edge carrying a direction indicated by the arrows."),
        ("work/ch25/images/fig25_2_graph_node.png",
         "FIGURE 25.2: A small directed graph (A points to B and C, B points to C) and its "
         "adjacency-list representation: node A lists B and C; node B lists C."),
    ],
}
