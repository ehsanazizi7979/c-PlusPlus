# -*- coding: utf-8 -*-
"""Summary content for Chapter 15 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 15, &ldquo;Overloading C++ Operators&rdquo;</strong>
(pages 629&ndash;670) &mdash; making classes behave like built-in types. After the rules
(no new symbols, fixed arity/precedence, no redefining built-in operators) and the design
choices (member vs global, argument and return types, expected behavior), the chapter
overloads everything in turn: unary and arithmetic operators, increment/decrement (the
dummy-<code>int</code> hack), stream insertion/extraction, subscripting (read-only,
multidimensional, non-integral, <code>static</code>), the function call operator (functors),
the dereferencing operators (a smart-pointer <code>Pointer&lt;T&gt;</code>),
conversion operators (<code>operator auto</code>, <code>explicit</code>, Boolean
contexts), memory allocation/deallocation (<code>operator new</code>/<code>delete</code>
overloads), and user-defined literals (cooked and raw). Three reference tables: the
summary of overloadable operators, operator precedence, and alternative operator
tokens.</p>
<ul class="chapter-bullets">
<li>Why overload; limitations, choices, and operators to avoid</li>
<li>Arithmetic, increment/decrement, bitwise, and stream operators</li>
<li>Subscripting: read-only, multidimensional (C++23), non-integral, static (C++23)</li>
<li>Functors, dereferencing operators, and conversion operators</li>
<li>operator new/delete and user-defined literals</li>
</ul>
"""

SECTIONS = [
    (3, "Overview of Operator Overloading", """
<p>Operator overloading lets classes behave like built-in types &mdash; fractions with
<code>+</code>, classes that look like arrays, functions, or pointers. Chapters 5, 6, 8
and 9 introduced the basics; this chapter goes further.</p>
""", []),
    (4, "Why Overload Operators?", """
<p>Make classes intuitive for <em>users</em>: <code>+</code> on a fraction class, or precise
control over allocation for your objects. Overloading eases client code, not the class
developer&rsquo;s work.</p>
""", [('Note', "<p>Operator overloading doesn't necessarily make things easier for you as "
     "the class developer; its main purpose is to make things easier for users of the "
     "class.</p>")]),
    (4, "Limitations to Operator Overloading", """
<p>You <strong>cannot</strong>: add new operator symbols; overload <code>.</code>,
<code>.*</code>, <code>::</code>, <code>?:</code>; change an operator&rsquo;s
<em>arity</em> (only <code>()</code>, <code>new</code>, <code>delete</code> &mdash; and
since C++23 <code>[]</code> &mdash; may vary argument counts); change precedence or
associativity (the <code>x^3+y</code> vector-power trap evaluates as
<code>x^(3+y)</code>); or redefine operators for built-in types (at least one operand
must be a user-defined type &mdash; except the global memory allocation operators).
Dual-meaning operators (<code>-</code>, <code>*</code>, <code>&lt;&lt;</code>) can have
both meanings overloaded.</p>
""", []),
    (4, "Choices in Operator Overloading", """
<p>Overloaded operators are named <code>operatorX</code> &mdash; global functions or member
functions (friends only as a last resort).</p>
<p><strong>Member or global?</strong> Three groups: operators that <em>must</em> be members
(<code>operator=</code>, <code>[]</code>, <code>()</code>, conversion operators); that
<em>must</em> be global (<code>&lt;&lt;</code>/<code>&gt;&gt;</code> &mdash; the stream is
the left operand &mdash; and commutative binary operators like <code>+</code> where
implicit conversions on the left operand matter); and those that can be either &mdash;
prefer members (they can be <code>virtual</code>), mark them <code>const</code> when they
don&rsquo;t modify, and put global ones in the class&rsquo;s namespace.</p>
<p><strong>Arguments:</strong> fixed count (unary/binary); take non-primitives by
reference (unless always copying), and <code>const</code> unless modified.
<strong>Returns:</strong> mimic built-in semantics (<code>bool</code> for comparisons, an
object for arithmetic, <code>*this</code> reference from <code>operator=</code> for
chaining); return a reference when no new object is constructed, otherwise by value;
lvalue results (all assignment operators!) must be non-const. <strong>Behavior:</strong>
do what clients expect &mdash; <code>operator+</code> adds (or concatenates), it doesn&rsquo;t
launch Scrabble.</p>
""", []),
    (4, "Operators You Shouldn't Overload", """
<p>Three operators are legal to overload but unwise: <strong>address-of
(<code>operator&amp;</code>)</strong> &mdash; confuses fundamental language behavior (the
entire Standard Library never overloads it); <strong><code>&amp;&amp;</code> and
<code>||</code></strong> &mdash; overloading loses short-circuit evaluation (both operands
must be evaluated before the call) &mdash; provide <code>&amp;</code> and <code>|</code>
instead; and the <strong>comma operator</strong> (the sequencing operator &mdash; evaluates
two expressions left to right).</p>
""", []),
    (4, "Summary of Overloadable Operators", """
<p>The chapter&rsquo;s master reference (panels below) lists every overloadable operator
with sample prototypes &mdash; <code>T</code> is your class, <code>E</code> another type.
The quick guide to which form to write:</p>
<ul class="chapter-bullets">
<li><strong>Member required:</strong> <code>=</code>, <code>[]</code>, <code>()</code>,
conversion operators, (and <code>-&gt;</code>); <strong>global required:</strong>
<code>&lt;&lt;</code>/<code>&gt;&gt;</code>, user-defined literal operators</li>
<li><strong>Global recommended:</strong> binary arithmetic (<code>+ - * / %</code>) and
binary bitwise (<code>&lt;&lt; &gt;&gt; &amp; | ^</code>) &mdash; so the left operand can
be another type; <strong>member recommended:</strong> unary operators, increment/
decrement, compound assignments, <code>&lt;=&gt;</code>/<code>==</code> (post-C++20),
memory routines, dereferencing</li>
<li><strong>Never:</strong> address-of, <code>.*</code>/<code>-&gt;*</code>, comma</li>
</ul>
<p>Not in the table because they cannot be overloaded: <code>.</code>, <code>.*</code>,
<code>::</code>, <code>?:</code>.</p>
""", []),
    (4, "Rvalue References", """
<p>Most operators deserve an lvalue- and an rvalue-reference overload. The
<code>std::string</code> <code>operator+</code> overload set is the model: an all-rvalue
version reuses the memory of a temporary (<code>move(lhs.append(rhs))</code> or
<code>move(rhs.insert(0, lhs))</code>), mixed versions reuse one side, and the
all-lvalue version allocates. The prototypes at left show the four combinations &mdash;
the same move-assignment trick from Chapter 9.</p>
""", []),
    (4, "Precedence and Associativity", """
<p>Overloading cannot change precedence or associativity &mdash; but you must know them
(e.g. <code>^</code> binds looser than <code>+</code>). The full table, including
not-yet-seen operators (<code>co_await</code>, <code>co_yield</code>), lower number =
executed first:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Precedence</th><th>Operator</th><th>Associativity</th></tr>
<tr><td>1</td><td><code>::</code></td><td>Left-to-right</td></tr>
<tr><td>2</td><td><code>x++ x-- x() x[] T() T{} . -&gt;</code></td><td>Left-to-right</td></tr>
<tr><td>3</td><td><code>++x --x +x -x ! ~ *x &amp;x (T) sizeof co_await new delete new[] delete[]</code></td><td>Right-to-left</td></tr>
<tr><td>4</td><td><code>.* -&gt;*</code></td><td>Left-to-right</td></tr>
<tr><td>5</td><td><code>x*y x/y x%y</code></td><td>Left-to-right</td></tr>
<tr><td>6</td><td><code>x+y x-y</code></td><td>Left-to-right</td></tr>
<tr><td>7</td><td><code>&lt;&lt; &gt;&gt;</code></td><td>Left-to-right</td></tr>
<tr><td>8</td><td><code>&lt;=&gt;</code></td><td>Left-to-right</td></tr>
<tr><td>9</td><td><code>&lt; &lt;= &gt; &gt;=</code></td><td>Left-to-right</td></tr>
<tr><td>10</td><td><code>== !=</code></td><td>Left-to-right</td></tr>
<tr><td>11</td><td><code>x&amp;y</code></td><td>Left-to-right</td></tr>
<tr><td>12</td><td><code>^</code></td><td>Left-to-right</td></tr>
<tr><td>13</td><td><code>|</code></td><td>Left-to-right</td></tr>
<tr><td>14</td><td><code>&amp;&amp;</code></td><td>Left-to-right</td></tr>
<tr><td>15</td><td><code>||</code></td><td>Left-to-right</td></tr>
<tr><td>16</td><td><code>x?y:z throw co_yield</code>; <code>= += -= *= /= %= &lt;&lt;= &gt;&gt;= &amp;= ^= |=</code></td><td>Right-to-left</td></tr>
<tr><td>17</td><td><code>,</code></td><td>Left-to-right</td></tr>
</table>
""")]),
    (4, "Relational Operators", """
<p>The pre-C++20 shortcut: <code>std::rel_ops</code> function templates generate
<code>!= &gt; &lt;= &gt;=</code> from <code>==</code> and <code>&lt;</code>. But they
pollute all classes, break <code>std::greater</code>-style comparators and implicit
conversions &mdash; and C++20 deprecated the namespace. Instead default or implement
<code>operator&lt;=&gt;</code> (and <code>==</code>).</p>
""", [('Warning', "<p>Never use <code>std::rel_ops</code>; it has been deprecated since "
     "C++20! To add support for all six comparison operators, just explicitly default or "
     "implement <code>operator&lt;=&gt;</code> and possibly <code>operator==</code>.</p>")]),
    (4, "Alternative Notation", """
<p>For old character sets lacking <code>~ | ^</code> etc., C++ accepts keyword spellings
(also usable as identifiers in plain code):</p>
""", [('Note', """
<table class="booktable">
<tr><th>Operator</th><th>Alternative notation</th></tr>
<tr><td><code>&amp;&amp;</code></td><td><code>and</code></td></tr>
<tr><td><code>&amp;</code></td><td><code>bitand</code></td></tr>
<tr><td><code>&amp;=</code></td><td><code>and_eq</code></td></tr>
<tr><td><code>||</code></td><td><code>or</code></td></tr>
<tr><td><code>|</code></td><td><code>bitor</code></td></tr>
<tr><td><code>|=</code></td><td><code>or_eq</code></td></tr>
<tr><td><code>^</code></td><td><code>xor</code></td></tr>
<tr><td><code>^=</code></td><td><code>xor_eq</code></td></tr>
<tr><td><code>~</code></td><td><code>compl</code></td></tr>
<tr><td><code>!</code></td><td><code>not</code></td></tr>
<tr><td><code>!=</code></td><td><code>not_eq</code></td></tr>
</table>
""")]),
    (3, "Overloading The Arithmetic Operators", """
<p>Chapter 9 covered binary arithmetic and compound assignment; this section completes the
set with unary operators and increment/decrement.</p>
""", []),
    (4, "Overloading Unary Minus and Unary Plus", """
<p>Unary minus negates; unary plus is the identity (usually not overloaded). They
don&rsquo;t modify the operand, so they are <code>const</code> and must return a
<em>new</em> object by value &mdash; e.g.
<code>SpreadsheetCell SpreadsheetCell::operator-() const { return SpreadsheetCell {
-getValue() }; }</code>.</p>
""", []),
    (4, "Overloading Increment and Decrement", """
<p>Prefix and postfix share the operator name; C++&rsquo;s hack distinguishes them:
<strong>prefix</strong> takes no argument, <strong>postfix</strong> takes a dummy
<code>int</code>. Prefix returns a reference to the updated object; postfix returns the
<em>old</em> value by value (it can&rsquo;t return a reference) &mdash; implement postfix
in terms of prefix. Works for smart-pointer <code>++</code>/<code>--</code> too.</p>
""", [('Note', "<p>It is recommended to implement the postfix operator in terms of the "
     "prefix operator.</p>")]),
    (3, "Overloading the Bitwise and Binary Logical Operators", """
<p>Bitwise operators mirror the arithmetic ones (see the summary table for prototypes)
&mdash; just less common. Logical <code>&amp;&amp;</code>/<code>||</code> should
<em>not</em> be overloaded: they aggregate Booleans and overloading kills short-circuit
evaluation (both sides are evaluated before binding). If a class needs logical operators,
provide <code>&amp;</code> and <code>|</code>.</p>
""", []),
    (3, "Overloading the Insertion and Extraction Operators", """
<p><code>operator&lt;&lt;</code>/<code>operator&gt;&gt;</code> let your classes stream
like <code>int</code>s. They <strong>must be global functions</strong> (the left operand
is the stream!) taking <code>ostream&amp;</code>/<code>istream&amp;</code> first &mdash;
so they work with files, string streams, <code>cout</code>, &hellip; The object parameter
is <code>const</code> for insertion, non-const for extraction; <strong>both return the
stream reference</strong> &mdash; that&rsquo;s what makes
<code>cin &gt;&gt; a &gt;&gt; b &gt;&gt; c</code> compile (it is
<code>operator&gt;&gt;(operator&gt;&gt;(operator&gt;&gt;(cin, a), b), c)</code>).</p>
""", []),
    (3, "Overloading the Subscripting Operator", """
<p>The chapter builds an <code>Array&lt;T&gt;</code> with dynamic growth: raw storage
grown by <code>resize()</code> (exception-safe via <code>unique_ptr</code> &mdash; new
array, copy elements, only then swap), <code>setElementAt()</code>/<code>getElementAt()</code>
first, then <code>operator[]</code> added &mdash; returning <code>T&amp;</code> so
<code>myArray[i] = 100</code> works as an lvalue. Since C++23, <code>operator[]</code> may
take multiple parameters (multidimensional) and may be <code>static</code>.</p>
""", [('Note', "<p>The Array example is not memory-efficient: assigning only element 4000 "
     "allocates 4004 zero-initialized elements. Zero-initialization default-constructs "
     "objects, zeroes numeric types, and nulls pointers.</p>")]),
    (4, "Providing Read-Only Access with operator[]", """
<p>Two <code>operator[]</code> overloads: <code>T&amp;</code> (non-const, may grow) and
<code>const T&amp; operator[](size_t) const</code> (read-only &mdash; throws
<code>out_of_range</code> instead of resizing; allocating on a read makes no sense). The
const overload fires for const objects &mdash; not for non-const objects that happen not
to modify. Alternative to throwing: return a zero-initialized <code>static</code>
<code>nullValue</code>.</p>
""", []),
    (4, "Multidimensional Subscripting Operator", """
<p>C++23: <code>Grid</code>&rsquo;s <code>at(x, y)</code> becomes
<code>operator[](size_t x, size_t y)</code> (const + non-const) &mdash; the non-const
version delegates via <code>const_cast&lt;&gt;(std::as_const(*this)[x, y])</code> to
avoid duplication. Usage reads like <code>myIntGrid[x, y]</code>.</p>
""", []),
    (4, "Non-integral Array Indices", """
<p>Think of <code>operator[]</code> as a mapping from a key domain to a value domain
&mdash; the index can be any type. The Standard Library associative containers
(<code>std::map</code>, Chapter 18) index with keys; a string-keyed
<code>operator[](string_view)</code> associative array is Exercise 15-1.</p>
""", []),
    (4, "static Subscripting Operator", """
<p>C++23: mark <code>operator[]</code> <code>static</code> (with <code>constexpr</code>,
<code>noexcept</code>) when it doesn&rsquo;t need <code>this</code> &mdash; better
optimization. The <code>FigureEnumToString</code> example maps a
<code>Figure</code> enum to its name with
<code>static constexpr string_view operator[](Figure)</code>, usable both on instances
(<code>converter[f]</code>) and on temporaries (<code>FigureEnumToString{}[f]</code>).</p>
""", []),
    (3, "Overloading the Function Call Operator", """
<p><code>operator()</code> turns objects into <strong>function objects (functors)</strong>
usable like function pointers &mdash; e.g. <code>Squarer square; int xSquared {
square(x) };</code> next to <code>square.doSquare(x)</code>. Advantages over plain
functions: functors can carry state between calls (a running sum) and be customized via
data members &mdash; without globals/statics (thread-unsafe). Any number of
<code>operator()</code> overloads is allowed. The real payoff is in Standard Library
algorithms (Chapters 19&ndash;20).</p>
""", []),
    (4, "static Function Call Operator", """
<p>C++23: a <code>static constexpr</code> <code>operator()</code> (no <code>this</code>
needed) lets the compiler optimize &mdash; and you can take its address
(<code>&amp;Squarer::operator()</code>) to pass it like a plain function pointer, faster
for Standard Library callables.</p>
""", []),
    (3, "Overloading the Dereferencing Operators", """
<p><code>*</code>, <code>-&gt;</code> (and <code>-&gt;*</code>) can be overloaded to make
objects behave like pointers &mdash; for smart pointers and iterators. The chapter&rsquo;s
<code>Pointer&lt;T&gt;</code> template stores a raw pointer, deletes it in the
<code>reset()</code> destructor, deletes copy, moves via
<code>std::exchange</code> &mdash; then gains the dereferencing operators below.
<code>cell-&gt;set(5)</code> means <code>(*cell).set(5)</code>.</p>
""", [('Warning', "<p>C++ has two standard smart pointers called "
     "<code>std::unique_ptr</code> and <code>shared_ptr</code>. You should use these "
     "standard smart pointers instead of writing your own. And you should rarely, if ever, "
     "write an implementation of just one of <code>operator*</code> and "
     "<code>operator-&gt;</code> &mdash; write both together.</p>")]),
    (4, "Implementing operator*", """
<p>Return a <strong>reference</strong> to the pointee &mdash;
<code>T&amp; operator*()</code> plus a <code>const</code> overload returning
<code>const T&amp;</code> &mdash; so <code>*smartInt = 5</code> writes through the
wrapper.</p>
""", []),
    (4, "Implementing operator->", """
<p><code>operator.</code> cannot be overloaded, so C++ treats <code>-&gt;</code>
specially: <code>smartCell-&gt;set(5)</code> becomes
<code>(smartCell.operator-&gt;())-&gt;set(5)</code> &mdash; the compiler keeps applying
<code>-&gt;</code> to your result, so <strong>return a pointer</strong>
(<code>T* operator-&gt;()</code> + const overload). Asymmetric with
<code>operator*</code>, but you get used to it.</p>
""", []),
    (4, "What in the World Are operator.* and operator->*?", """
<p>Pointers-to-members need an object to act on: <code>.*</code>/<code>-&gt;*</code>
dereference a member pointer in the context of an object (details in Chapter 19).
<code>operator.*</code> cannot be overloaded (like <code>operator.</code>);
<code>operator-&gt;*</code> can, but it&rsquo;s rarely worth it &mdash; even
<code>std::shared_ptr</code> doesn&rsquo;t.</p>
""", []),
    (3, "Writing Conversion Operators", """
<p><code>double d1 { cell }</code> doesn&rsquo;t compile until you write
<code>operator double()</code> &mdash; no return type (the name <em>is</em> the return
type), marked <code>const</code>. Same syntax converts to <code>std::string</code>
(then <code>string str1 = cell;</code> works; uniform-init needs
<code>static_cast&lt;string&gt;(cell)</code>). One conversion operator per target
type.</p>
""", []),
    (4, "Operator auto", """
<p><code>operator auto() const { return getValue(); }</code> lets the compiler deduce the
target type &mdash; but the implementation must be visible in the class definition, and
plain <code>auto</code> strips reference/const (add them explicitly:
<code>operator const auto&amp;()</code>). <code>explicit</code> works here too.</p>
""", []),
    (4, "Solving Ambiguity Problems with Explicit Conversion Operators", """
<p>Adding <code>operator double()</code> makes <code>cell + 3.4</code> ambiguous: convert
<em>cell</em> to double and add, or convert 3.4 via the <code>double</code> constructor
and use <code>SpreadsheetCell::operator+</code>? The pre-C++11 fix (<code>explicit</code>
constructor) blocks the wanted conversion too. Since C++11: mark the conversion operator
<code>explicit</code> &mdash; implicit conversion is blocked where it causes ambiguity,
while <code>static_cast&lt;double&gt;(cell)</code> and the rest of the code keep
working.</p>
""", []),
    (4, "Conversions for Boolean Expressions", """
<p>To use <code>Pointer</code> objects in <code>if (p)</code>, <code>if (!p)</code>,
<code>p != nullptr</code>, add a conversion &mdash; classically
<code>operator void*()</code> (a pointer you can only test). <code>operator bool()</code>
seems more direct but drags in the promotion rules (<code>bool</code> silently converts
to <code>int</code>, so <code>int i = smartCell;</code> compiles!), and
<code>p != nullptr</code> needs a bespoke <code>friend operator!=</code> (whose presence
then breaks <code>p != 0</code>). Messy enough that many programmers prefer
<code>operator void*()</code>. Your operator choices shape how clients can use the
class.</p>
""", []),
    (3, "Overloading the Memory Allocation and Deallocation Operators", """
<p>You can customize allocation globally or per class &mdash; useful against fragmentation
(memory pools, Chapter 29). Overload with care:</p>
""", [('Warning', "<p>Unless you know a lot about memory allocation strategies, attempts "
     "to overload the memory allocation routines are rarely worth the trouble. Don't "
     "overload them just because it sounds like a neat idea.</p>")]),
    (4, "How new and delete Really Work", """
<p><code>new SpreadsheetCell{}</code> (the <em>new-expression</em>) = <code>operator
new</code> (allocate) + constructor; <code>delete cell</code> = destructor +
<code>operator delete</code>. You can overload the six <code>operator new</code> /
six <code>operator delete</code> forms (plain, array, nothrow, placement &times;
single/array), but <strong>not</strong> the new-/delete-expressions themselves.
Placement new (<code>new (ptr) SpreadsheetCell{}</code>) constructs in pre-allocated
memory &mdash; the seed of memory pools; its <code>operator new</code> overload is
standard and cannot be replaced. The asymmetry of the delete side: the nothrow/placement
<code>operator delete</code> overloads only matter when a constructor throws (they match
the <code>operator new</code> used); ordinary <code>delete</code> never calls them.</p>
""", []),
    (4, "Overloading operator new and operator delete", """
<p>Replacing the <em>global</em> operators (&ldquo;not for the fainthearted&rdquo;)
affects every allocation &mdash; and the replacement must never itself call
<code>new</code> (infinite recursion &mdash; not even <code>print()</code>). More useful:
per-class overloads, called only for that class&rsquo;s objects. The
<code>MemoryDemo</code> example overloads the four non-placement forms, each logging and
delegating to the global (<code>::operator new(...)</code>) version.</p>
""", [('Warning', "<p>Whenever you overload <code>operator new</code>, overload the "
     "corresponding form of <code>operator delete</code> &mdash; otherwise memory is "
     "allocated as you specify but freed with built-in semantics. Overload all forms, or "
     "explicitly <code>= delete</code> the ones you don't want, to prevent "
     "inconsistencies.</p>")]),
    (4, "Explicitly Deleting or Defaulting operator new and operator delete", """
<p><code>= delete</code> isn&rsquo;t just for constructors: a class with
<code>void* operator new(std::size_t) = delete;</code> (and <code>new[]</code>, nothrow
variants) can never be dynamically allocated &mdash; every <code>new MyClass</code> is a
compile error.</p>
""", []),
    (4, "Overloading operator new and operator delete with Extra Parameters", """
<p>Extra parameters (flags, debug filename/line) ride along with the familiar
<code>new(5) MemoryDemo{}</code> call syntax: declare
<code>void* operator new(std::size_t size, int extra)</code> &mdash; the compiler then
permits the matching new-expression. Define the twin
<code>operator delete(void*, int)</code> too: you never call it yourself; the runtime
calls it if the constructor throws.</p>
""", []),
    (4, "Overloading operator delete with Size of Memory as Parameter", """
<p><code>operator delete(void* ptr, std::size_t size)</code> receives the block size
&mdash; handy inside a custom allocator. Caveat: if both sized and unsized overloads
exist, the unsized one always wins &mdash; to use the sized form, declare only it.</p>
""", [('Warning', "<p>If a class declares two overloads of <code>operator delete</code> "
     "with one overload taking the size as a parameter and the other doesn't, the overload "
     "without the size parameter will always get called. If you want the overload with the "
     "size parameter to be used, write only that overload.</p>")]),
    (3, "Overloading User-Defined Literal Operators", """
<p>Built-in literals (<code>'a'</code>, <code>&quot;A string&quot;</code>,
<code>3.14f</code>, <code>0xabc</code>) got company: the Standard Library defines its own
suffixes, and you can define yours.</p>
""", []),
    (4, "Standard Library Literals", """
<p>Standard literals (no leading underscore) live in inline subnamespaces of
<code>std::literals</code>, so any of <code>using namespace std::literals;</code>,
<code>std::string_literals;</code> or <code>std::literals::string_literals;</code> makes
them available:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Literal</th><th>Creates instances of&hellip;</th><th>Example</th><th>Requires namespace</th></tr>
<tr><td><code>s</code></td><td><code>string</code></td><td><code>auto myString { &quot;Hello&quot;s };</code></td><td><code>string_literals</code></td></tr>
<tr><td><code>sv</code></td><td><code>string_view</code></td><td><code>auto myStringView { &quot;Hello&quot;sv };</code></td><td><code>string_view_literals</code></td></tr>
<tr><td><code>h, min, s, ms, us, ns</code></td><td><code>chrono::duration</code></td><td><code>auto myDuration { 42min };</code></td><td><code>chrono_literals</code></td></tr>
<tr><td><code>y, d</code></td><td><code>chrono::year</code> and <code>day</code></td><td><code>auto thisYear { 2024y };</code></td><td><code>chrono_literals</code></td></tr>
<tr><td><code>i, il, if</code></td><td><code>complex&lt;T&gt;</code> with <code>T</code> equal to <code>double</code>, <code>long double</code>, <code>float</code>, respectively</td><td><code>auto myComplexNumber { 1.3i };</code></td><td><code>complex_literals</code></td></tr>
</table>
""")]),
    (4, "User-Defined Literals", """
<p>Your own literals start with exactly one underscore (<code>_km</code>, <code>_m</code>,
<code>_s</code>). A <strong>cooked</strong> operator receives an interpreted type &mdash;
<code>operator &quot;&quot;_km(long double)</code> for numbers (or
<code>(const char*, size_t)</code> for strings) &mdash; the <code>Length</code> example
builds <code>1.2_km</code>/<code>1200m</code> through friend operators accessing a private
constructor (no space between <code>&quot;&quot;</code> and the underscore). A
<strong>raw</strong> operator takes <code>const char*</code> and parses the characters
itself (<code>1.23_m</code> raw works; <code>&quot;1.23&quot;_m</code> needs the cooked
two-parameter form). Without the <code>_s</code> operator, <code>auto str3 {
&quot;Hello World&quot; }</code> deduces <code>const char*</code>; with it, <code>string</code>.</p>
""", [('Note', "<p>Raw-mode literal operators work only with non-string literals. "
     "For example, <code>1.23_m</code> could be implemented with a raw-mode literal "
     "operator, but <code>&quot;1.23&quot;_m</code> cannot.</p>")]),
    (3, "Summary", """
<p>Operator overloading, used with restraint and conventional semantics, gives classes the
ergonomics of built-in types &mdash; the rest of the book relies on it for abstractions
and clean interfaces. The summary-table panels above are the reference for prototypes and
member-vs-global placement. With this chapter, the language-focused part closes: the
following chapters turn to the C++ Standard Library.</p>
""", []),
    (3, "Exercises", """
<p>Four exercises: (1) an <code>AssociativeArray</code> class template with string keys
and subscripting over non-integral indices (in practice: just use <code>std::map</code>);
(2) insertion/extraction operators for the <code>Person</code> class (round-trip safe);
(3) a string conversion operator returning first + last name; (4) a user-defined literal
<code>_p</code> &mdash; <code>&quot;Peter Van Weert&quot;_p</code> &mdash; building a
<code>Person</code> with spaces allowed in the last name only.</p>
""", []),
]

FIGURES = {}
