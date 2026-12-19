#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 26 content: Advanced Templates.

Schema (as consumed by tools/build_html.py):
  SECTIONS: list of (level, title, summary_html, callouts) tuples.
  FIGURES:  {section title: [(path, caption)]}  -- chapter has no figures.
  Tables are callouts containing <table class="booktable">.
"""

CHAPTER = 26
TITLE = "Advanced Templates"
PAGES = "997\u20131036"

INTRO = """\n<p>Chapter 26 continues the template discussion from Chapter 12 into the deep end: the
different kinds of template parameters (type, non-type, and template template parameters), class
template partial specialization, emulating function partial specialization with overloading, template
recursion (an N-dimensional grid built from a recursive <code>NDGrid</code>), variadic templates
with type-safe variable-length argument lists, <code>constexpr&nbsp;if</code>, mixin class packs,
fold expressions, and template metaprogramming &mdash; compile-time factorials, loop unrolling,
tuple printing, the full type-traits library, SFINAE with <code>enable_if</code>, and static
assertions. If templates interest you and you want to uncover their full power: obscure, but
fascinating, details follow.</p>"""

TABLE_FOLDS = """\n<table class="booktable">
<tr><th>Name</th><th>Expression</th><th>Is expanded to</th></tr>
<tr><td>Unary right fold</td><td><code>(pack &Theta; ...)</code></td><td><code>pack0 &Theta; (... &Theta; (packn-1 &Theta; packn))</code></td></tr>
<tr><td>Unary left fold</td><td><code>(... &Theta; pack)</code></td><td><code>((pack0 &Theta; pack1) &Theta; ...) &Theta; packn</code></td></tr>
<tr><td>Binary right fold</td><td><code>(pack &Theta; ... &Theta; Init)</code></td><td><code>pack0 &Theta; (... &Theta; (packn-1 &Theta; (packn &Theta; Init)))</code></td></tr>
<tr><td>Binary left fold</td><td><code>(Init &Theta; ... &Theta; pack)</code></td><td><code>(((Init &Theta; pack0) &Theta; pack1) &Theta; ...) &Theta; packn</code></td></tr>
</table>"""

TABLE_TRAITS = """\n<table class="booktable">
<tr><th>Category</th><th>Example type traits</th></tr>
<tr><td>Primary type categories</td><td><code>is_void</code>, <code>is_integral</code>, <code>is_floating_point</code>, <code>is_pointer</code>, <code>is_function</code>, ...</td></tr>
<tr><td>Type properties</td><td><code>is_const</code>, <code>is_polymorphic</code>, <code>is_unsigned</code>, <code>is_constructible</code>, <code>is_copy_constructible</code>, <code>is_move_constructible</code>, <code>is_assignable</code>, <code>is_trivially_copyable</code>, <code>is_swappable</code>, <code>is_nothrow_swappable</code>, <code>has_virtual_destructor</code>, <code>has_unique_object_representations</code>, <code>is_scoped_enum*</code>, <code>is_implicit_lifetime*</code>, ...</td></tr>
<tr><td>Property queries</td><td><code>alignment_of</code>, <code>rank</code>, <code>extent</code></td></tr>
<tr><td>Composite type categories</td><td><code>is_arithmetic</code>, <code>is_reference</code>, <code>is_object</code>, <code>is_scalar</code>, ...</td></tr>
<tr><td>Type relationships</td><td><code>is_same</code>, <code>is_base_of</code>, <code>is_convertible</code>, <code>is_invocable</code>, <code>is_nothrow_invocable</code>, ...</td></tr>
<tr><td>const-volatile modifications</td><td><code>remove_const</code>, <code>add_const</code>, ...</td></tr>
<tr><td>Sign modifications</td><td><code>make_signed</code>, <code>make_unsigned</code></td></tr>
<tr><td>Array modifications</td><td><code>remove_extent</code>, <code>remove_all_extents</code></td></tr>
<tr><td>Logical operator traits</td><td><code>conjunction</code>, <code>disjunction</code>, <code>negation</code></td></tr>
<tr><td>Reference modifications</td><td><code>remove_reference</code>, <code>add_lvalue_reference</code>, <code>add_rvalue_reference</code></td></tr>
<tr><td>Pointer modifications</td><td><code>remove_pointer</code>, <code>add_pointer</code></td></tr>
<tr><td>Constant evaluation context</td><td><code>is_constant_evaluated</code></td></tr>
<tr><td>Other transformations</td><td><code>enable_if</code>, <code>conditional</code>, <code>invoke_result</code>, <code>type_identity</code>, <code>remove_cvref</code>, <code>common_reference</code>, <code>decay</code>, ...</td></tr>
</table>"""

SECTIONS = [
    (3, "More About Template Parameters",
     """\n<p>There are three kinds of template parameters: template <b>type</b> parameters, <b>non-type</b>
template parameters (compile-time constants such as <code>std::size_t</code>), and <b>template
template</b> parameters (parameters that are themselves templates). Chapter 12 used all three
briefly; this chapter digs into each in turn, using an extended <code>Grid</code> class as the
running example.</p>""",
     []),
    (4, "More About Template Type Parameters",
     """\n<p>Nothing stops you from using multiple template type parameters, or from giving them default
values &mdash; defaults may even refer to earlier parameters. The <code>Grid</code> example is
reworked so its storage container is a template parameter constrained by a
<code>GridContainerType</code> concept: the container must be a random-access range with a
<code>value_type</code> and a <code>resize()</code> member. The member functions use
<code>typename Container::value_type</code> for element access; the constructor just calls
<code>resize()</code> on the container, and the usual special members are explicitly defaulted.</p>
<p>With a default for the Container parameter &mdash;
<code>GridContainerType Container = std::vector&lt;std::optional&lt;T&gt;&gt;</code> &mdash; the
common case collapses to <code>Grid&lt;int&gt;</code>, while exotic storage like
<code>deque</code> stays possible. A wrong instantiation such as
<code>Grid&lt;int, double&gt;</code> is caught neatly by the concept constraint instead of a wall
of errors.</p>""",
     []),
    (4, "Introducing Template Template Parameters",
     """\n<p>The Container parameter above still forces verbose spellings like
<code>Grid&lt;int, vector&lt;optional&lt;int&gt;&gt;&gt;</code>. Wouldn't
<code>Grid&lt;int, vector&gt;</code> be nicer? That requires passing a <i>template</i> as a
template parameter &mdash; a <b>template template parameter</b>. Its syntax mirrors a template
declaration's parameter list: <code>template &lt;typename E, typename Allocator =
std::allocator&lt;E&gt;&gt; class Container</code> (or <code>typename Container</code>). The
<code>Grid</code> class then stores a <code>Container&lt;std::optional&lt;T&gt;&gt;</code>, and
member implementations repeat the template template parameter in their headers.</p>
<p>Note that the template template parameter's own parameter list must match the actual template's
(here <code>vector</code>'s element and allocator parameters) &mdash; or use compatible
defaults.</p>""",
     []),
    (4, "More About Non-type Template Parameters",
     """\n<p>Non-type parameters are compile-time constants: integers, pointers, references, enumerations,
and more. A neat use: a default value for the grid's cells as a non-type parameter of type
<code>T</code> &mdash; <code>template &lt;typename T, T DEFAULT = T{}&gt;</code> &mdash; so
<code>Grid&lt;int&gt;</code> zero-initializes while <code>Grid&lt;int, 10&gt;</code> fills with
tens. The restriction: the argument must be a compile-time constant, so passing a runtime object
like a <code>SpreadsheetCell</code> variable does not compile.</p>""",
     []),
    (3, "Class Template Partial Specialization",
     """\n<p>Chapter 12 showed a <i>full</i> specialization of <code>Grid</code> for
<code>const char*</code>. But the world has many pointer types &mdash; you cannot write a full
specialization for each. <b>Partial specialization</code> specializes a class template for a
<i>family</i> of types. The new example uses a fixed-size grid with non-type
<code>WIDTH</code>/<code>HEIGHT</code> parameters (the primary template), then specializes it:</p>
<ul>
<li><code>Grid&lt;const char*, WIDTH, HEIGHT&gt;</code> &mdash; only the element type is fixed; the
non-type parameters stay generic. Elements are stored as
<code>std::optional&lt;std::string&gt;</code> so the grid owns copies of C-strings. Member
functions must be redefined for the specialization (e.g., <code>at()</code> returning
<code>optional&lt;string&gt;&amp;</code>).</li>
<li><code>Grid&lt;U*&gt;</code> &mdash; a partial specialization for <i>any</i> pointer type
<code>U*</code>. Here the class itself is rewritten to own <code>std::unique_ptr&lt;U&gt;</code>
cells, which forces user-defined copy/move semantics: the copy constructor delegates to the
conventional constructor and deep-copies each element with
<code>std::make_unique&lt;U&gt;(*src.m_cells[i])</code>.</li>
</ul>
<p>Note <code>Grid&lt;2, 3&gt;</code> does not compile &mdash; partial specialization does not
remove the need to specify every parameter. And when you write
<code>Grid&lt;const char*, WIDTH, HEIGHT&gt;</code> in the definition of a member of the
specialization, that name already refers to the specialized class.</p>""",
     []),
    (3, "Emulating Function Partial Specialization with Overloading",
     """\n<p>Function templates cannot be partially specialized &mdash; but overloading achieves the same
goal. The <code>Find()</code> template searches an array for a value and returns an
<code>optional&lt;size_t&gt;</code> index. A non-template overload for
<code>const char*</code> arrays uses <code>strcmp</code> instead of <code>==</code>, and a
pointer-aware overload (<code>T*</code> values compared through <code>*arr[i] == *value</code>)
handles arrays of pointers. The test suite shows which overload (or explicit specialization) each
call picks: integers and doubles by deduction or explicitly, C-strings via the overload, pointers
via the pointer overload, and class types like <code>SpreadsheetCell</code> through the
template.</p>""",
     []),
    (3, "Template Recursion",
     """\n<p>Template recursion instantiates a template with its own output. The first attempt at an
N-dimensional grid is nesting: <code>OneDGrid&lt;OneDGrid&lt;OneDGrid&lt;int&gt;&gt;&gt;</code>
&mdash; correct but painfully verbose. The clean solution, <code>NDGrid&lt;T, N&gt;</code>,
recurses on the dimension: <code>operator[]</code> returns an <code>NDGrid&lt;T, N-1&gt;&amp;</code>
and each dimension resizes its children to the same extent. The recursion terminates in a partial
specialization <code>NDGrid&lt;T, 1&gt;</code> &mdash; a plain vector-backed one-dimensional grid.
Writing <code>NDGrid&lt;int, 3&gt; my3DGrid { 4 };</code> then <code>my3DGrid[2][1][2] =
5</code> works exactly as expected. The trickiest part (beyond the recursion itself) is sizing each
dimension consistently.</p>""",
     []),
    (3, "Variadic Templates",
     """\n<p>Variadic templates accept a <b>parameter pack</b> &mdash; any number of template arguments of
any type: <code>template &lt;typename... Types&gt; class MyVariadicTemplate</code>. Instantiations
can carry any number of arguments, even zero (<code>MyVariadicTemplate&lt;&gt;</code>), and a
regular parameter can precede the pack (<code>template &lt;typename T1, typename...
Types&gt;</code>).</p>""",
     []),
    (4, "Type-Safe Variable-Length Argument Lists",
     """\n<p>Variadic templates give <i>type-safe</i> variable-length argument lists &mdash; the modern
replacement for C's unsafe ellipsis. <code>processValues()</code> pairs a base case (no arguments
left) with a recursive overload that peels off the first argument via
<code>handleValue()</code> and calls itself with <code>args...</code>. A trace of
<code>processValues(1, 2, 3.56, "test", 1.1f)</code> shows the unrolling. The
<code>sizeof...(args)</code> operator reports the number of arguments left in a pack.</p>
<p>Better still is perfect forwarding: <code>processValues(T1&amp;&amp; arg1, Tn&amp;&amp;...
args)</code> with <code>forward&lt;T1&gt;(arg1)</code> and
<code>processValues(forward&lt;Tn&gt;(args)...)</code> forwards every argument without copying or
slicing.</p>""",
     []),
    (4, "constexpr if",
     """\n<p><code>constexpr if</code> statements execute at compile time: if a branch's condition is
false, that branch is not even instantiated. Combined with <code>sizeof...</code>, the recursion
above loses its base case &mdash; <code>if constexpr (sizeof...(args) &gt; 0)</code> simply
compiles away the recursive call when no arguments remain.</p>""",
     []),
    (4, "Variable Number of Mixin Classes",
     """\n<p>Packs are not limited to types used as values. <code>MyClass : public Mixins...</code>
inherits from a whole pack of mixin classes, and its constructor initializes them with
<code>: Mixins { mixins }...</code>. A <code>MyClass&lt;Mixin1, Mixin2&gt;</code> instance exposes
both mixin interfaces; <code>MyClass&lt;Mixin1&gt;</code> only the first; <code>MyClass&lt;&gt;</code>
neither. The base classes a class ends up with are decided at compile time by its template
arguments.</p>""",
     []),
    (4, "Fold Expressions",
     """\n<p>C++ fold expressions apply an operator over an entire parameter pack &mdash; reducing the
pack to a single value &mdash; without explicit recursion. Table 26.1 lists the four forms; the
placeholder &Theta; stands for any of the binary operators (<code>+ - * / % ^ &amp; | &lt;&lt;
&gt;&gt; += -= *= /= %= ^= &amp;= |= &lt;&lt;= &gt;&gt;= == != &lt; &lt;= &gt; &gt;= &amp;&amp;
|| , .* -&gt;*</code>).</p>
<p>The recursive <code>processValues()</code> collapses to one line:
<code>(handleValue(forward&lt;Tn&gt;(args)) , ...)</code>, a unary left fold over the comma
operator. <code>printValues()</code> folds <code>println</code> the same way. A binary left fold
<code>(init + ... + values)</code> sums a pack (plus its expansion), while
<code>(... + values)</code> is the unary form. Because an empty unary <code>+</code> fold would be
ill-formed for most types, the constrained version adds a
<code>SameTypes</code> concept expressed <i>itself</i> as a fold:
<code>(std::same_as&lt;T, Us&gt; &amp;&amp; ...)</code>. Empty folds have identity values:
<code>allEven()</code> (folded <code>&amp;&amp;</code>) is true, <code>anyEven()</code> (folded
<code>||</code>) is false.</p>""",
     [("Note", "<b>Table 26.1:</b> The four kinds of fold expressions." + TABLE_FOLDS)]),
    (3, "Metaprogramming",
     """\n<p>Template metaprogramming performs calculations at <i>compile</i> time instead of run time.
The compiler executes the metaprogram while instantiating templates &mdash; classic
metaprograms are built on template recursion and specialization.</p>""",
     []),
    (4, "Factorial at Compile Time",
     """\n<p>The <code>Factorial&lt;f&gt;</code> class computes
<code>f * Factorial&lt;f-1&gt;::value</code>, terminating in the full specialization
<code>Factorial&lt;0&gt;</code> with <code>value = 1</code>. Reading
<code>Factorial&lt;6&gt;::value</code> yields 720 with zero run-time cost. Modern C++ gets the
same result far more readably with a <code>consteval</code> recursive function &mdash; evaluated
strictly at compile time.</p>""",
     []),
    (4, "Loop Unrolling",
     """\n<p>A second classic: unroll loops at compile time. <code>Loop&lt;i&gt;::run(func)</code> calls
<code>Loop&lt;i-1&gt;::run(func)</code> and then <code>func(i)</code>, terminating at
<code>Loop&lt;0&gt;</code>. <code>Loop&lt;3&gt;::run(doWork)</code> becomes three straight calls
<code>doWork(1)</code>, <code>doWork(2)</code>, <code>doWork(3)</code> &mdash; no loop
instruction in sight.</p>""",
     []),
    (4, "Printing Tuples",
     """\n<p>Printing a <code>tuple</code>'s elements generically needs to visit each index &mdash;
another job for template recursion. <code>TuplePrint&lt;TupleType, N&gt;</code> recursively
instantiates <code>TuplePrint&lt;TupleType, N-1&gt;</code> before printing
<code>get&lt;N-1&gt;(t)</code>, so elements print in order; the
<code>TuplePrint&lt;TupleType, 0&gt;</code> specialization stops the recursion.</p>
<p>Wrapping this in a <code>tuplePrint()</code> helper hides the helper class;
<code>constexpr if</code> then removes the need for the terminating specialization; a purely
function-based version recurses through <code>tuplePrintHelper()</code>; and a default template
argument <code>N = tuple_size&lt;TupleType&gt;::value</code> simplifies the public interface to
just <code>tuplePrint(t1)</code>.</p>""",
     []),
    (4, "Using a Compile-Time Integer Sequence with Folding",
     """\n<p>There is a neat solution without any recursion at all:
<code>std::index_sequence</code>/<code>std::make_index_sequence</code> expand into a compile-time
index list, and a fold over the comma operator prints every <code>get&lt;Indices&gt;(t)</code> in
order. The expansion is a plain nested comma expression &mdash; and it can even run in
reverse.</p>""",
     []),
    (4, "Type Traits",
     """\n<p>Type traits, defined in <code>&lt;type_traits&gt;</code>, let you make decisions about
types at compile time. Each trait is a class template deriving from
<code>integral_constant&lt;T, v&gt;</code> (which provides <code>::value</code>, a
<code>value_type</code>/<code>type</code> alias, and a constexpr conversion/call operator), or
from its <code>true_type</code>/<code>false_type</code> aliases &mdash; for example
<code>is_integral&lt;bool&gt;</code> derives from <code>true_type</code>. Query them with
<code>is_integral&lt;int&gt;::value</code>, or more conveniently with the
<code>_v</code> variable templates (<code>is_integral_v&lt;int&gt;</code>). Table 26.2 lists the
categories of available traits.</p>""",
     [("Note", "<b>Table 26.2:</b> Type trait categories and example traits (see a Standard Library reference for the complete list)." + TABLE_TRAITS)]),
    (4, "Using Type Categories",
     """\n<p>Type categories enable <b>tag dispatch</b>: <code>process()</code> forwards to overloaded
<code>processHelper()</code> functions distinguished by <code>true_type</code> or
<code>false_type</code> parameters, choosing integral vs non-integral behavior at compile time
with no run-time <code>if</code>. The modern simplification is
<code>if constexpr (is_integral_v&lt;T&gt;)</code> in a single function.</p>""",
     []),
    (4, "Using Type Relationships",
     """\n<p><code>is_same_v&lt;T1, T2&gt;</code> answers whether two types are identical. The
<code>same()</code> function reports it for two values. Because <code>is_same</code> is a type,
it can also drive overload resolution directly: one <code>same()</code> overload for two
<i>different</i> template types and one where both parameters have the <i>same</i> type
<code>T</code> &mdash; the compiler picks the right one without any trait being queried in the
body.</p>""",
     []),
    (4, "Using the conditional Type Trait",
     """\n<p><code>conditional&lt;B, T, F&gt;::type</code> is a compile-time ternary operator on
<i>types</i>: the partial specialization selects <code>F</code> when <code>B</code> is false.
The motivating example is <code>move_assign_if_noexcept()</code>: if <code>T</code> is nothrow
move assignable it returns <code>T&amp;&amp;</code> (move), otherwise <code>const T&amp;</code>
(copy) &mdash; implemented with <code>is_nothrow_move_assignable_v&lt;T&gt;</code>. The
<code>conditional_t</code> alias trims the spelling. The demo classes show the result: a plain
move-assignable type gets copy-assigned, a nothrow one gets move-assigned.</p>""",
     []),
    (4, "Using Type Modification Type Traits",
     """\n<p>Modification traits transform types: <code>remove_pointer_t&lt;string*&gt;</code> is
<code>string</code>. They are easy to write yourself with partial specialization &mdash; a
hand-rolled <code>my_remove_pointer</code> (primary template, partial specializations for
<code>T*</code> and <code>T* const</code>, and a <code>_t</code> alias) demonstrates the
pattern.</p>""",
     []),
    (4, "Using enable_if",
     """\n<p><code>enable_if&lt;B, T&gt;</code> only defines <code>::type</code> when
<code>B</code> is true &mdash; the foundation of <b>SFINAE</b> (Substitution Failure Is Not An
Error): during overload resolution a substitution failure just removes the candidate instead of
being a hard error. The <code>checkType()</code> pair uses
<code>enable_if_t&lt;is_same_v&lt;T1,T2&gt;, bool&gt;</code> (and its negation) as return types
so exactly one overload exists for any type pair. The same trick can move into a non-type
template parameter (<code>enable_if_t&lt;...&gt;* = nullptr</code>) &mdash; and in modern C++ the
whole mechanism is replaced by simple <code>requires</code> clauses. SFINAE is powerful but
notoriously subtle; use it judiciously &mdash; prefer concepts when you can.</p>""",
     []),
    (4, "Using constexpr if to Simplify enable_if Constructs",
     """\n<p>Where SFINAE chooses between whole overloads, <code>constexpr if</code> can guard the
<i>body</i> instead. Given <code>IsDoable</code> (with <code>doit()</code>) and a
<code>Derived</code> class, <code>callDoit()</code> either invokes <code>t.doit()</code> or
prints a refusal. The enable_if version duplicates the function; the <code>if constexpr
(is_base_of_v&lt;IsDoable, T&gt;)</code> version keeps one function; and a requires-expression
<code>if constexpr (requires { t.doit(); })</code> drops even the trait, testing the exact
ability needed.</p>""",
     []),
    (4, "Logical Operator Traits",
     """\n<p><code>conjunction_v</code>, <code>disjunction_v</code>, and <code>negation_v</code>
combine boolean type traits at compile time: <code>conjunction_v&lt;is_integral&lt;int&gt;,
is_integral&lt;short&gt;&gt;</code> is true while adding <code>is_integral&lt;double&gt;</code>
makes it false, and <code>negation_v&lt;is_integral&lt;int&gt;&gt;</code> is false.</p>""",
     []),
    (4, "Static Assertions",
     """\n<p><code>static_assert(expr, message)</code> fires a compile-time error when
<code>expr</code> is false &mdash; for example guarding 64-bit compilation with
<code>static_assert(sizeof(void*) == 8, "Requires 64-bit compilation.")</code>; the message is
optional. Combined with type traits, it validates template arguments at instantiation time, as in
<code>foo()</code> asserting <code>is_integral_v&lt;T&gt;</code>.</p>""",
     []),
    (4, "Metaprogramming Conclusion",
     """\n<p>Metaprogramming and type traits are powerful tools &mdash; and they keep growing: new
traits and traits-friendly library features continue to be added to the standard. Expect them to
become even more capable in the future.</p>""",
     []),
    (3, "Summary",
     """\n<p>This chapter is a continuation of the template discussion from Chapter 12: templates for
generic programming and template metaprogramming for compile-time computations. Even if you did
not follow every example on first reading &mdash; the techniques are hard and the syntax gets
tricky for complicated templates &mdash; you now have an appreciation for the power of these
features and an idea of how to apply them. When you write your own class or function templates,
consult this chapter and Chapter 12 as a syntax reference.</p>""",
     []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but if
stuck, first reread parts of the chapter.</p>
<p><b>Exercise 26-1</b> &mdash; In Exercise 12-2, you wrote a full specialization of a
<code>KeyValuePair</code> class template for <code>const char*</code> keys and values. Replace
that full specialization with a partial specialization where the values are of type
<code>const char*</code> but the keys can be of any type.</p>
<p><b>Exercise 26-2</b> &mdash; Calculate the <i>n</i>th number in the Fibonacci series at
<i>compile time</i> using template recursion (0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, &hellip;).
Can you also provide a variable template to make your recursive Fibonacci template easier to
use?</p>
<p><b>Exercise 26-3</b> &mdash; Take your Exercise 26-2 solution and modify it so the
calculation still happens at compile time, but <i>without</i> any template or function
recursion.</p>
<p><b>Exercise 26-4</b> &mdash; Write a variadic function template
<code>push_back_values()</code> accepting a reference to a vector and a variable number of values,
using a fold expression to push all values into the vector. Then write an
<code>insert_values()</code> doing the same via
<code>vector::insert(initializer_list&lt;value_type&gt;)</code>. What's the difference?</p>
<p><b>Exercise 26-5</b> &mdash; Write a <code>multiply()</code> non-abbreviated function template
accepting two template type parameters <code>T1</code> and <code>T2</code>. Use a type trait to
verify that both types are arithmetic; if so multiply and return the result, otherwise throw an
exception containing the names of both types.</p>
<p><b>Exercise 26-6</b> &mdash; Advanced. Transform your Exercise 26-5 solution to use an
abbreviated function template.</p>""",
     []),
]

FIGURES = {}
