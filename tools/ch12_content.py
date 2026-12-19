# -*- coding: utf-8 -*-
"""Summary content for Chapter 12 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 12, &ldquo;Writing Generic Code with
Templates&rdquo;</strong> (pages 503&ndash;552) &mdash; C++&rsquo;s tools for generic
programming. A <code>Grid</code> class template evolves through the chapter: written first as
hand-coded per-type classes, then as a real class template with non-type parameters and defaults,
member function templates (with copy-and-swap conversion operators and C++23 explicit object
parameters), and full specializations for <code>const char*</code>. Function templates follow
(overloading, friend operators, return-type deduction, the abbreviated
<code>auto</code>-parameter syntax), then variable templates &mdash; and finally
<strong>concepts</strong>: named, compile-time requirements that constrain template arguments
and turn pages of template errors into readable messages.</p>
<ul class="chapter-bullets">
<li>Class templates: writing, instantiating, distributing, parameterizing</li>
<li>How the compiler processes templates (two-phase name lookup, selective instantiation)</li>
<li>Member function templates, specializations, deriving, alias templates</li>
<li>Function templates and variable templates</li>
<li>Concepts: requires expressions, standard concepts, constraints on functions and classes</li>
</ul>
"""

SECTIONS = [
    (3, "Overview of Templates", """
<p>Generic programming writes reusable, type-independent code; templates are its fundamental
tool. Not strictly object-oriented, but combinable with OO (the <code>Grid</code> example works
with <code>GamePiece</code> subclasses). A template is a blueprint &mdash; the compiler generates
the actual type-specific code at compile time, exactly as if you had written each version by
hand.</p>
""", []),
    (3, "Class Templates", """
<p>A class template describes a family of classes parameterized by types (and values). The
chapter builds a 2-D <code>Grid&lt;T&gt;</code> &mdash; first motivating it with a non-generic
<code>GameBoard</code> &mdash; then covering instantiation, file organization, template
parameters, member function templates, specializations, inheritance, and alias templates.</p>
""", []),
    (4, "Writing a Class Template", """
<p>From a hand-written <code>GameBoard</code> of <code>GamePiece*</code>s to a generic
<code>Grid&lt;T&gt;</code>: the template header <code>template &lt;typename T&gt;</code> precedes
the class, <code>T</code> stands for the element type, and inside the class the name is
<code>Grid</code> while outside it is <code>Grid&lt;T&gt;</code>. Storage is
<code>std::optional&lt;T&gt;</code> cells so empty cells are representable.</p>
""", []),
    (5, "Coding Without Templates", """
<p>The starting point: a <code>GameBoard</code> of <code>GamePiece</code> pointers with
<code>setPieceAt()</code>/<code>getPieceAt()</code> and value semantics via deep-copying
constructors and <code>swap()</code>. It works for game pieces &mdash; but a board of ints,
strings, or spreadsheet cells would need a copy of the whole class with the element type
replaced. That duplicated-code pain is exactly what templates remove.</p>
""", []),
    (5, "A Template Grid Class", """
<p>The <code>Grid&lt;T&gt;</code> template: same members as <code>GameBoard</code> but with
<code>std::optional&lt;T&gt;</code> elements, <code>at()</code> accessors with
<code>const</code>-overloads, and explicitly defaulted copy operations. Out-of-class definitions
need the <code>template &lt;typename T&gt;</code> header repeated and the return type spelled
<code>Grid&lt;T&gt;</code>; inside the class body the injected class name <code>Grid</code>
suffices. The <code>verifyCoordinate()</code> helper throws on out-of-range access.</p>
""", []),
    (5, "Using the Grid Template", """
<p>Instantiate with angle brackets: <code>Grid&lt;int&gt; myIntGrid;</code> &mdash; a bare
<code>Grid</code> is a compile error. Element types can be pointers
(<code>Grid&lt;const char*&gt;</code>), other templates (<code>Grid&lt;vector&lt;int&gt;&gt;</code>),
or user classes (<code>Grid&lt;SpreadsheetCell&gt;</code>); grids can live on the free store
inside smart pointers, and helper functions take concrete instantiations
(<code>processIntGrid(Grid&lt;int&gt;&amp;)</code>).</p>
""", []),
    (4, "How the Compiler Processes Templates", """
<p>Two-phase name lookup: at template definition the compiler only syntax-checks (it
can&rsquo;t compile <code>x = y</code> without knowing the types); at each instantiation
(<code>Grid&lt;int&gt;</code>) it generates the real code by substituting the arguments. Unused
member functions of an uninstantiated template are never compiled &mdash; which has testing
consequences.</p>
""", []),
    (5, "Selective/Implicit Instantiation", """
<p>For an implicit instantiation like <code>Grid&lt;int&gt; myIntGrid;</code> the compiler
generates code for all <em>virtual</em> member functions but only for the <em>non-virtual</em>
ones actually called &mdash; <em>selective instantiation</em>. Calling only <code>at()</code>
generates the constructor, destructor, and <code>at()</code>; nothing else.</p>
""", []),
    (5, "Explicit Instantiation", """
<p>Syntax errors in unused member functions hide until called. Force full compilation with an
explicit instantiation: <code>template class Grid&lt;string&gt;;</code> &mdash; generates every
member for that type. Test with non-trivial types like <code>std::string</code>, not just
<code>int</code>, to shake out more errors.</p>
""", []),
    (5, "Template Requirements on Types", """
<p>Type-independent code still assumes things about the type: <code>Grid</code> requires its
element to be destructible, copy/move constructible, and copy/move assignable. Violating such
assumptions fails at instantiation with errors at the point of use &mdash; the motivation for
concepts later in the chapter.</p>
""", []),
    (4, "Distributing Template Code Between Files", """
<p>Every source file using a template must see both the class definition and the member
definitions. With modules there are two clean options: keep member definitions in the module
interface file (as the <code>Grid</code> example does), or split the class definition and the
implementations into two module interface <em>partitions</em> that the primary interface
re-exports (<code>export import :definition;</code> <code>export import :implementation;</code>).
The classic header approach requires <code>inline</code> definitions in headers.</p>
""", []),
    (5, "Member Function Definitions in Same File as Class Template Definition", """
<p>Simplest: define all member functions directly in the module interface file next to the class
template &mdash; importers get everything they need in one import.</p>
""", []),
    (5, "Member Function Definitions in Separate File", """
<p>Split into partitions: the primary interface <code>grid</code> does
<code>export import :definition;</code> and <code>export import :implementation;</code>; the
definition partition holds the class template; the implementation partition (which imports the
definition partition) holds the member definitions. Larger templates stay readable this
way.</p>
""", []),
    (4, "Template Parameters", """
<p>Template parameters are not limited to types: non-type (value) parameters, defaults, and
argument deduction all make templates more flexible and ergonomic.</p>
""", []),
    (5, "Non-type Template Parameters", """
<p>Parameters like <code>std::size_t WIDTH, HEIGHT</code> make dimensions part of the type:
<code>Grid&lt;int, 10, 10&gt;</code>. The size becomes a compile-time constant (arrays can use
it directly), and <code>Grid&lt;int, 10, 10&gt;</code> and
<code>Grid&lt;int, 20, 20&gt;</code> are distinct types. Arguments must be compile-time
constants: literals, <code>constexpr</code> values or functions &mdash; a plain
<code>size_t height { 10 };</code> variable is rejected.</p>
""", []),
    (5, "Default Values for Template Parameters", """
<p>Defaults read right-to-left like function defaults:
<code>template &lt;typename T = int, std::size_t WIDTH = 10, std::size_t HEIGHT = 10&gt;</code>
allows <code>Grid&lt;&gt;</code>, <code>Grid&lt;int&gt;</code>,
<code>Grid&lt;int, 5&gt;</code>&hellip; &mdash; but a completely bare <code>Grid</code> still
doesn&rsquo;t compile. Defaults are written only in the declaration, not in out-of-class
definitions.</p>
""", []),
    (5, "Class Template Argument Deduction", """
<p>CTAD deduces template arguments from constructor arguments: <code>pair pair3 { 1, 2.3
};</code> becomes <code>pair&lt;int, double&gt;</code> &mdash; no <code>make_pair()</code>
needed. It requires an initializer (<code>pair pair4;</code> is illegal) and every parameter
must be deducible or defaulted. Notably disabled for <code>unique_ptr</code>/<code>shared_ptr</code>
(the <code>T*</code> vs <code>T[]</code> ambiguity) &mdash; keep using
<code>make_unique()</code>/<code>make_shared()</code>.</p>
""", []),
    (4, "Member Function Templates", """
<p>Individual member functions can be templates &mdash; invaluable for cross-type copying:
<code>Grid&lt;int&gt;</code> and <code>Grid&lt;double&gt;</code> are different types, so plain
copy members can&rsquo;t convert; templated copy constructors and
<code>operator=</code> taking <code>const Grid&lt;E&gt;&amp;</code> can. Virtual functions and
destructors cannot be member templates. Nested-template syntax matters: inside
<code>Grid&lt;T&gt;</code>, <code>template &lt;typename E&gt;</code> adds one parameter &mdash;
not <code>template &lt;typename T, typename E&gt;</code>.</p>
""", [('Warning', "<p>Virtual member functions and destructors cannot be member function "
     "templates.</p>")]),
    (5, "Member Function Templates with Non-type Template Parameters", """
<p>With non-type parameters the converting members need matching extra parameters of their own:
<code>template &lt;typename E, std::size_t WIDTH2, std::size_t HEIGHT2&gt; Grid&amp;
operator=(const Grid&lt;E, WIDTH2, HEIGHT2&gt;&amp; rhs);</code>. Copy-and-swap keeps the
assignment exception-safe while converting element by element.</p>
""", []),
    (5, "Using Member Function Templates with Explicit Object Parameters to Avoid Code Duplication", """
<p>C++23 explicit object parameters (<code>this Self&amp;&amp; self</code>) collapse the
<code>const</code>/<code>non-const</code> accessor duplication: one
<code>auto&amp;&amp; at(this Self&amp;&amp; self, x, y)</code> covers both, forwarding
<code>self</code> with <code>std::forward_like</code> &mdash; deduplication for free.</p>
""", []),
    (4, "Class Template Specialization", """
<p>For types needing different behavior &mdash; a <code>Grid&lt;const char*&gt;</code> would
shallow-copy raw pointers &mdash; write a full <em>specialization</em>:
<code>template &lt;&gt; class Grid&lt;const char*&gt; { ... }</code>, storing
<code>std::string</code>s internally and deep-copying. The specialization lives in its own
module interface partition and must be complete: it re-implements everything it needs. Each
instantiation of a template for a type is a different, standalone type.</p>
""", []),
    (4, "Deriving from Class Templates", """
<p>Derive from an instantiation (<code>class ChessPiece : public GamePiece</code> style, now
<code>GameBoard&lt;ChessPiece&gt;</code>) or from the template itself with
<code>template &lt;typename T&gt; class MyGrid : public Grid&lt;T&gt;</code>. Two parsing rules:
dependent base-class members need <code>this-&gt;</code> (or a <code>using</code> declaration)
to be found, and inherited constructors use <code>using Grid&lt;T&gt;::Grid;</code>.</p>
""", []),
    (4, "Inheritance vs. Specialization", """
<p>Two different tools, often confused:</p>
""", [('Note', """
<table class="booktable">
<tr><th></th><th>Inheritance</th><th>Specialization</th></tr>
<tr><td>Reuses code?</td><td>Yes: Derived classes contain all base class data members and
member functions.</td><td>No: You must rewrite all required code in the
specialization.</td></tr>
<tr><td>Reuses name?</td><td>No: The derived class name must be different from the base class
name.</td><td>Yes: The specialization must have the same name as the original.</td></tr>
<tr><td>Supports polymorphism?</td><td>Yes: Objects of the derived class can stand in for
objects of the base class.</td><td>No: Each instantiation of a template for a type is a
different type.</td></tr>
</table>
<p>Use inheritance for extending implementations and for polymorphism; use specialization to
customize a template for specific types.</p>
""")]),
    (4, "Alias Templates", """
<p><code>using</code> aliases work for templates too:
<code>template &lt;typename T1, typename T2&gt; using MyMap = std::map&lt;T1, T2&gt;;</code>
gives a shorter name without wrapping the type. Alias templates cannot be specialized
themselves; type aliases (<code>using MyInt = int;</code>) and fixed-argument aliases cover the
common cases.</p>
""", []),
    (3, "Function Templates", """
<p>Function templates generate type-specific functions on demand. The chapter&rsquo;s running
example is <code>Find()</code>, searching a value in an array and returning an
<code>std::optional&lt;size_t&gt;</code> index &mdash; usable for ints, doubles, or
<code>SpreadsheetCell</code>s alike, called with explicit types
(<code>Find&lt;int&gt;(...)</code>) or by deduction.</p>
""", []),
    (4, "Function Overloads vs. Function Template", """
<p>Rule of thumb: if the body is identical for every type, write a function template; if the
body differs per type, write function overloads.</p>
""", []),
    (4, "Function Template Overloading", """
<p>Function template <em>specializations</em> exist but are best avoided (they skip overload
resolution surprises). Instead overload: a plain function like
<code>Find(const char* value, const char** arr, ...)</code> using <code>strcmp()</code> beats
the template&rsquo;s <code>operator==</code> for C-strings &mdash; and overloads are chosen
before the template when they match better.</p>
""", []),
    (4, "Function Templates as Friends of Class Templates", """
<p>To overload operators for a class template (e.g. <code>Grid</code> <code>operator+</code>
adding overlapping cells), a standalone function template must reach private members: declare
it a friend inside the class template
(<code>friend Grid&lt;T&gt; operator+(const Grid&lt;T&gt;&amp;, const Grid&lt;T&gt;&amp;);</code>),
with each instantiation befriending its matching function template.</p>
""", []),
    (4, "More on Template Type Parameter Deduction", """
<p>Deducible parameters must trail the explicit ones: in
<code>add&lt;RetType, T1, T2&gt;</code> calling <code>add&lt;long long&gt;(1, 2)</code>
suffices &mdash; but if <code>RetType</code> sits in the middle, everything before it must be
spelled out too (<code>add&lt;int, long long&gt;</code>). A default for the return type
(<code>RetType = long long</code>) makes fully deduced calls possible.</p>
""", []),
    (4, "Return Type of Function Templates", """
<p>When the return type depends on the operands, let the compiler deduce it with
<code>auto</code>/<code>decltype(auto)</code>:
<code>decltype(auto) add(const T1&amp; t1, const T2&amp; t2) { return t1 + t2; }</code>.
<code>decltype(auto)</code> preserves references; plain <code>auto</code> decays &mdash; the
<code>getString()</code> example shows the difference (<code>auto</code> copies,
<code>const auto&amp;</code> binds, <code>decltype(auto)</code> mirrors the exact return
type).</p>
""", []),
    (4, "Abbreviated Function Template Syntax", """
<p><code>auto</code> parameters make function templates terse: <code>decltype(auto) add(const
auto&amp; t1, const auto&amp; t2)</code> is equivalent to the full
<code>template &lt;typename T1, typename T2&gt;</code> form &mdash; each <code>auto</code> is a
distinct template parameter. Caveats: you can&rsquo;t force two parameters to share a type, and
the deduced types have no names (use <code>decltype</code> in the body or the long
syntax).</p>
""", []),
    (3, "Variable Templates", """
<p>Variables can be templates too: <code>template &lt;typename T&gt; constexpr T pi { T(3.14159)
};</code> used as <code>pi&lt;float&gt;</code> &mdash; one definition, a type-appropriate
constant per instantiation (the book shows <code>pi&lt;T&gt;</code> for float and double).
Handy for type-dependent constants and traits values.</p>
""", []),
    (3, "Concepts", """
<p>Concepts are <em>named requirements</em> that constrain template arguments, checked at
compile time <em>before</em> instantiation. Their main goal: human-readable template errors
instead of hundreds of lines from deep inside a failed instantiation. Model <em>semantics</em>
(<code>sortable</code>, <code>swappable</code>), not bare syntax (a type merely having
<code>operator+</code> says nothing about meaning).</p>
""", [('Note', "<p>When writing concepts, make sure they model semantics and not just "
     "syntax. Prefer predefined Standard Library concepts or combinations of them over writing "
     "your own.</p>")]),
    (4, "Syntax", """
<p>A concept is a named constraints expression:
<code>template &lt;parameter-list&gt; concept concept-name = constraints-expression;</code>
&mdash; e.g. <code>template &lt;typename T&gt; concept Big = sizeof(T) &gt; 4;</code>. Use it
in constraints (<code>template &lt;Big T&gt;</code>, <code>requires Big&lt;T&gt;</code>) or in
<code>auto</code>; the concept-name template form is <code>concept-name&lt;argument-list&gt;</code>.</p>
""", []),
    (4, "Constraints Expression", """
<p>The constraints expression is a compile-time predicate over the parameters &mdash; a concept
name, a comparison like <code>sizeof(T) &gt; 4</code>, or a requires expression &mdash;
combinable with <code>&amp;&amp;</code> and <code>||</code>. Violations are caught at the
constraint (<code>static_assert(!Big&lt;char&gt;)</code> yields a clean failure).</p>
""", []),
    (5, "Requires Expressions", """
<p><code>requires (parameter-list) { requirements; }</code> builds constraints from what a type
supports. Four requirement kinds: <strong>simple</strong> (an expression must compile &mdash;
<code>requires(T x) { x++; ++x; }</code> defines <code>Incrementable</code>; never evaluated),
<strong>type</strong> (<code>typename T::Name;</code>), <strong>compound</strong>
(<code>{ expression } noexcept -&gt; type-constraint;</code> like
<code>{ a == b } -&gt; convertible_to&lt;bool&gt;;</code>), and <strong>nested</strong>
(<code>requires InnerConcept&lt;T&gt;;</code> referencing other concepts). Parameters stand in
for local variables (none may be declared in the body).</p>
""", []),
    (5, "Combining Concept Expressions", """
<p>Constraints combine with <code>&amp;&amp;</code> and <code>||</code>:
<code>template &lt;typename T&gt; requires (Integral&lt;T&gt; || FloatingPoint&lt;T&gt;)</code>
&mdash; giving compound requirements of arbitrary shape.</p>
""", []),
    (4, "Predefined Standard Concepts", """
<p>The Standard Library ships 100+ concepts in <code>&lt;concepts&gt;</code> (and more in
<code>&lt;iterator&gt;</code>), grouped by category &mdash; prefer them over hand-rolled
concepts:</p>
<ul class="chapter-bullets">
<li>Core language concepts: <code>same_as</code>, <code>derived_from</code>,
<code>convertible_to</code>, <code>integral</code>, <code>floating_point</code>,
<code>copy_constructible</code>, and so on</li>
<li>Comparison concepts: <code>equality_comparable</code>, <code>totally_ordered</code>, and so
on</li>
<li>Object concepts: <code>movable</code>, <code>copyable</code>, and so on</li>
<li>Callable concepts: <code>invocable</code>, <code>predicate</code>, and so on</li>
<li>Iterator concepts (<code>&lt;iterator&gt;</code>): <code>random_access_iterator</code>,
<code>forward_iterator</code>, <code>incrementable</code>,
<code>indirectly_copyable</code>, <code>indirectly_swappable</code>, and so on</li>
<li>Algorithm requirements: <code>mergeable</code>, <code>sortable</code>,
<code>permutable</code>, and so on</li>
</ul>
<p>&ldquo;Indirectly&rdquo; concepts check the pointed-to elements, not the iterator
itself.</p>
""", []),
    (4, "Type-Constrained auto", """
<p>Concepts constrain <code>auto</code>: <code>Incrementable auto value1 { 1 };</code> compiles
(an <code>int</code> is incrementable) while <code>Incrementable auto value { "abc"s
};</code> fails &mdash; at the variable definition, not later at use. The same works for
deduced return types, abbreviated template parameters, and generic lambdas: more
self-documenting code and better error locations.</p>
""", []),
    (4, "Type Constraints and Function Templates", """
<p>Three spellings, one effect: <code>template &lt;typename T&gt; requires
constraints-expression</code>; a constrained parameter list
(<code>template &lt;convertible_to&lt;bool&gt; T&gt;</code>); or the abbreviated
<code>void process(const Incrementable auto&amp; t)</code>. Requirements can be concepts,
boolean constant expressions (<code>requires (sizeof(T) == 4)</code>), even inline requires
expressions. Overloads with different constraints resolve by specificity (see
subsumption).</p>
""", []),
    (5, "Constraint Subsumption", """
<p>When several constrained overloads match, the compiler picks the one whose constraints
<em>subsume</em> (imply) the others: <code>integral&lt;T&gt; &amp;&amp; sizeof(T) == 4</code>
beats plain <code>integral&lt;T&gt;</code> for <code>int</code>. Subsumption is decided
syntactically after normalization into conjunctions/disjunctions &mdash; semantic implications
(<code>sizeof(T)&gt;4</code> vs <code>&gt;=4</code>) don&rsquo;t count, and negations are
ignored.</p>
""", []),
    (4, "Type Constraints and Class Templates", """
<p>Class templates constrain the same way: <code>template &lt;std::derived_from&lt;GamePiece&gt;
T&gt; class GameBoard</code> (or <code>requires std::derived_from&lt;T, GamePiece&gt;</code>)
rejects non-piece elements at the template itself &mdash; clear errors at the point of
instantiation.</p>
""", []),
    (4, "Type Constraints and Class Member Functions", """
<p>Individual member functions can be constrained too &mdash; e.g. only accepting element types
convertible to <code>GamePiece</code> &mdash; letting a class template stay open for some
operations while restricting others.</p>
""", []),
    (4, "Constraint-Based Class Template Specialization and Function Template Overloading", """
<p>Constraints also steer overload resolution among templates: the unconstrained generic
<code>Find()</code>, an <code>integral</code>-constrained overload, and a
<code>floating_point</code>-constrained one (returning the matching type of index) coexist; each
call goes to the most constrained applicable version. This replaces many hand-written overload
pairs with one constrained template family.</p>
""", []),
    (4, "Best Practices", """
<ul class="chapter-bullets">
<li>Prefer predefined Standard Library concepts (or combinations) over writing your own.</li>
<li>Custom concepts must model semantics (orderable), not syntax (has <code>operator&lt;</code>).</li>
<li>Proper semantic requirements up front avoid breaking changes later.</li>
<li>Mark unmodified requires-expression parameters <code>const</code>.</li>
<li>Constrain all template type parameters of new templates &mdash; unconstrained parameters
should be a thing of the past.</li>
<li>Remember type constraints work with <code>auto</code> deduction too.</li>
</ul>
""", []),
    (3, "Summary", """
<p>The chapter introduced templates for generic programming: class templates and their member
function templates, template parameters (type and non-type, with defaults and deduction),
file organization via module partitions, and class template specialization for type-specific
behavior. Variable templates, function templates, and the abbreviated
<code>auto</code>-syntax add flexibility; concepts finish the picture by constraining template
arguments with readable, compile-time-checked requirements. Chapter 26 continues with advanced
templates (partial specializations, variadic templates, metaprogramming).</p>
""", []),
    (3, "Exercises", """
<p>Six exercises build a template toolbox: (1) a <code>KeyValuePair</code> class template with
getters/setters and CTAD; (2) a <code>const char*</code> specialization that stores
<code>std::string</code>s; (3) constrain the key to integer types and the value to
floating-point; (4) a <code>concat()</code> function template with a proper
<code>to_string</code>-based concept and abbreviated syntax; (5) extend <code>concat()</code>
to strings and mixes; (6) constrain the chapter&rsquo;s <code>Find()</code> template
appropriately.</p>
""", []),
]

FIGURES = {}
