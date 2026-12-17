# -*- coding: utf-8 -*-
"""Summary content for Chapter 9 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 9, &ldquo;Mastering Classes and Objects&rdquo;</strong>
(pages 347&ndash;408) &mdash; the advanced class mechanisms that turn competent classes into
production-quality ones. The running example grows up: <code>SpreadsheetCell</code> from Chapter 8
is joined by a <code>Spreadsheet</code> class that owns a dynamically allocated 2-D grid of cells,
and every hard part of resource ownership is worked through: destructors, deep copying, move
semantics with rvalue references, the copy-and-swap and move-and-swap idioms, and the rule of
zero. The chapter then tours member function varieties, compile-time computation with
<code>constexpr</code>/<code>consteval</code>, every kind of data member, nested classes and
enumerations, operator overloading (arithmetic and the C++20 comparison operators), and finally
the pimpl idiom for stable interfaces.</p>
<ul class="chapter-bullets">
<li>Friends, dynamic memory inside objects, and the rule of five / rule of zero</li>
<li>Rvalue references, move semantics, and the copy-and-swap idiom</li>
<li>static / const / mutable / inline / ref-qualified member functions and overloading</li>
<li>Compile-time computation with constexpr and consteval</li>
<li>static, inline, constexpr, and reference data members</li>
<li>Nested classes, scoped enumerations, operator overloading, and stable interfaces</li>
</ul>
"""

SECTIONS = [
    (3, "Friends", """
<p>Classes can grant other classes, individual member functions, or non-member functions access to
their <code>protected</code> and <code>private</code> members by declaring them <em>friends</em>.
<code>friend class Bar;</code> inside <code>Foo</code> makes every member of <code>Bar</code> a
friend; <code>friend void Bar::processFoo(const Foo&);</code> makes just that one member function
a friend; plain free functions work the same way. Friendship must be granted by the class being
accessed (it is not inherited or transitive), and it is not part of the class&rsquo;s public
interface &mdash; it simply lets closely coupled code (say, a <code>Spreadsheet</code> that needs
to inspect <code>SpreadsheetCell</code> internals) skip accessor overhead.</p>
""", []),
    (3, "Dynamic Memory Allocation in Objects", """
<p>When an object cannot know at compile time how much memory it will need, it should allocate
that memory dynamically at run time &mdash; and then shoulder all the responsibility that comes
with it: freeing the memory, defining what copying means, and defining what assignment means.
This section develops a <code>Spreadsheet</code> class that owns a dynamically allocated
two-dimensional array of <code>SpreadsheetCell</code>s as a running example for every one of
these challenges. The book&rsquo;s version uses raw pointers on purpose so that the mechanics are
visible; production code should use Standard Library containers or smart pointers instead.</p>
""", []),
    (4, "The Spreadsheet Class", """
<p>A <code>Spreadsheet</code> is a 2-D array of <code>SpreadsheetCell</code>s with
<code>setCellAt()</code>/<code>getCellAt()</code> accessors. It lives in its own module
(<code>export module spreadsheet;</code>) which <code>export import spreadsheet_cell;</code>s the
cell module so that users of <code>spreadsheet</code> see <code>SpreadsheetCell</code> too. The
storage is a <code>SpreadsheetCell** m_cells</code> &mdash; a pointer-to-pointer standing in for an
array of arrays &mdash; because each spreadsheet can have a different size. The constructor
allocates one <code>new[]</code> row of pointers plus one <code>new[]</code> cell array per row;
<code>getCellAt()</code> is overloaded on <code>const</code> (mutable vs. <code>const</code>
objects). Figure 9.1 shows the memory layout of one such object.</p>
""", []),
    (4, "Freeing Memory with Destructors", """
<p>Whatever an object allocates, its destructor should free: the compiler guarantees
<code>~Spreadsheet()</code> runs when the object dies. The destructor carries the class name
prefixed with <code>~</code>, takes no arguments, and there can be only one. The book&rsquo;s
<code>Spreadsheet</code> destructor loops over the rows deleting each <code>m_cells[i]</code>, then
deletes the row-pointer array itself. Destructors should never throw, and they should be used
almost exclusively for freeing resources.</p>
""", []),
    (4, "Handling Copying and Assignment", """
<p>Without user-written copy operations, the compiler-generated ones copy pointer members
<em>bitwise</em>: two objects end up sharing one allocation (a shallow copy, Figure 9.2). When the
first object&rsquo;s destructor frees that shared memory, the other holds a <em>dangling
pointer</em> (Figure 9.3) &mdash; and assignment is worse: the target&rsquo;s old memory simply
leaks (Figure 9.4). The fix is a deep copy: allocate fresh storage and copy the contents element
by element (Figure 9.5). Both the copy constructor and the copy assignment operator must be
written by hand whenever the class owns dynamically allocated memory.</p>
""", []),
    (5, "The Spreadsheet Copy Constructor", """
<p>The copy constructor <code>Spreadsheet(const Spreadsheet& src)</code> allocates its own grid
(copying the width and height first), then copies each cell of <code>src</code> into the new grid
&mdash; a deep copy. With it in place, <code>Spreadsheet s2 { s1 }</code> produces an independent
object that can outlive <code>s1</code> safely.</p>
""", []),
    (5, "The Spreadsheet Assignment Operator", """
<p>Copy assignment must do three things the compiler-generated version cannot: avoid destroying
<code>this</code>&rsquo;s data before it is safely copied, release the old memory to prevent leaks,
and handle self-assignment (<code>s1 = s1</code>). The book shows the copy-and-swap idiom:
implement a <code>swap()</code> member (exchanging the grids of two spreadsheets) and define
<code>operator=</code> to take its parameter by value, swap it with <code>*this</code>, and return
<code>*this</code> &mdash; the old data is freed automatically when the by-value copy dies, and
self-assignment is a harmless swap. This version is also <code>noexcept</code>-friendly and gives
strong exception safety.</p>
""", []),
    (5, "Disallowing Assignment and Pass-by-Value", """
<p>Sometimes the simplest policy is to forbid copying entirely: <code>Spreadsheet(const
Spreadsheet& src) = delete;</code> plus <code>Spreadsheet& operator=(const Spreadsheet& rhs) =
delete;</code>. Deleted functions are never implemented &mdash; the compiler rejects any call, so
copying, assignment, pass-by-value, and returning by value all become compile-time errors with a
message like <em>&ldquo;attempting to reference a deleted function&rdquo;</em>. (A cheap trick to
block pass-by-value alone is to declare a private, unimplemented copy constructor, but
<code>= delete</code> is the modern way.)</p>
""", []),
    (4, "Handling Moving with Move Semantics", """
<p>Moving transfers ownership of memory and other resources from one object to another &mdash; a
shallow copy plus an ownership hand-off that prevents both dangling pointers and leaks. A class
supports moving with a <em>move constructor</em> and <em>move assignment operator</em>, invoked
automatically for temporaries or explicitly via <code>std::move()</code>. The moved-from object is
left in a valid but unspecified state (reset to empty is good practice); never use it afterwards
except for the Standard Library smart pointers, which are guaranteed to become
<code>nullptr</code>. Once a class declares one of the five special member functions, it should
declare all five &mdash; the <em>rule of five</em>:</p>
""", [('Note', """
<p><strong>Rule of five.</strong></p>
<table class="booktable">
<tr><th>Special member function</th><th>Signature</th><th>Role</th></tr>
<tr><td>Destructor</td><td><code>~Spreadsheet()</code></td><td>Releases owned resources</td></tr>
<tr><td>Copy constructor</td><td><code>Spreadsheet(const Spreadsheet&)</code></td><td>Deep-copies
another object</td></tr>
<tr><td>Move constructor</td><td><code>Spreadsheet(Spreadsheet&&) noexcept</code></td><td>Steals
another object&rsquo;s resources</td></tr>
<tr><td>Copy assignment</td><td><code>Spreadsheet& operator=(const Spreadsheet&)</code></td>
<td>Releases own resources, then deep-copies</td></tr>
<tr><td>Move assignment</td><td><code>Spreadsheet& operator=(Spreadsheet&&) noexcept</code></td>
<td>Releases own resources, then steals</td></tr>
</table>
<p>A class that declares one of these five should declare all five (implement, default, or delete).</p>
""")]),
    (5, "Rvalue References", """
<p>An <em>lvalue</em> is anything you can take the address of (a named variable); an <em>rvalue</em>
is everything else &mdash; literals, temporaries, the result of <code>4 * 2</code> or of a
by-value return. An <em>rvalue reference</em> (<code>type&&</code>) binds to rvalues, letting you
write overloads that move instead of copy. Two <code>handleMessage()</code> overloads &mdash; one
taking <code>string&</code>, one <code>string&&</code> &mdash; demonstrate the dispatch: a named
variable calls the lvalue version, while <code>handleMessage("Hello")</code> or
<code>std::move(value)</code> calls the rvalue version. A function returning
reference-to-non-const produces an lvalue; by-value returns produce rvalues.</p>
""", []),
    (5, "Decay Copy", """
<p><code>auto y { x }</code> copies <code>x</code> and names the copy &mdash; an lvalue. C++23 adds
the <em>decay-copy</em> syntax <code>auto(x)</code> / <code>auto{x}</code>, which makes a copy
<em>as an rvalue</em>. With only an <code>handleMessage(string&&)</code> overload, passing a named
variable fails &mdash; but <code>handleMessage(auto(value))</code> compiles: it copies
<code>value</code> and passes the copy as an rvalue, leaving the original untouched (unlike
<code>std::move()</code>, which leaves the source in a moved-from state).</p>
""", []),
    (5, "Implementing Move Semantics", """
<p>Add a move constructor and move assignment operator, both marked <code>noexcept</code> &mdash;
Standard Library containers only move their elements if moving cannot throw (strong exception
safety). Two helpers keep things clean: <code>cleanup()</code> frees the grid (used by the
destructor and move assignment) and <code>moveFrom()</code> steals the source&rsquo;s members and
resets it to empty. The book shows <code>moveFrom()</code> first with plain copies and resets,
then a tighter C++23 version using <code>std::exchange()</code> (one-liners that set the source
member and return its old value), and a version that moves non-primitive members like
<code>m_name</code> with <code>std::move()</code>. Finally, if the class has a
<code>swap()</code>, the move operations become trivial: the move constructor is
<code>{ swap(src); }</code> and move assignment is <code>{ swap(rhs); return *this; }</code>
&mdash; the move-and-swap idiom.</p>
""", []),
    (5, "Testing the Spreadsheet Move Operations", """
<p>Constructing a named spreadsheet from a temporary <code>Spreadsheet { 2, 2 }</code> calls the
move constructor (traceable with logging constructor calls); assigning a temporary to an existing
object calls move assignment; and <code>vector::push_back(Spreadsheet { 100, 100 })</code> moves
the temporary into the vector with no copying at all. A full trace (shown in the book&rsquo;s
test) prints one normal constructor, one move constructor, and only the destructors of the
temporaries that were created &mdash; zero deep copies.</p>
""", []),
    (5, "Implementing a Swap Function with Move Semantics", """
<p>A naive <code>swap()</code> exchanging two objects via a temporary copy is expensive. A
member <code>Swap()</code> built on move semantics &mdash; or simply on
<code>std::exchange()</code> &mdash; swaps two spreadsheets by exchanging their three pointers,
with no allocation and no copying. All the moving, the move-assignment idiom, and the
copy-and-swap assignment rely on this cheap swap.</p>
""", []),
    (5, "Using std::move() in Return Statements", """
<p>Since C++17, returning a nameless temporary (<code>return Spreadsheet { 2, 2 };</code>) is
<em>mandatory elision</em> &mdash; no copy or move happens. Returning a local variable may get
named return value optimization (NRVO), which is optional but common; even without it, the
compiler falls back to a move. Wrapping the return in <code>std::move()</code> actively
<em>prevents</em> NRVO and can be slower &mdash; don&rsquo;t. (Even when NRVO elides the call, the
copy/move constructor must still be accessible or the program is ill-formed.) The one place
<code>std::move()</code> does help is when the returned name is a reference/conditional:
<code>return std::move(cond ? a : b);</code>.</p>
""", []),
    (5, "Optimal Way to Pass Arguments to Functions", """
<p>With rvalues in play, the classic &ldquo;pass everything by <code>const</code>& reference&rdquo;
rule gets a refinement for functions that <em>store</em> their argument anyway: provide two
overloads &mdash; <code>setData(const vector<int>&)</code> (copies) and <code>setData(vector<int>&&)</code>
(moves) &mdash; so temporaries are moved and named arguments are copied only once. The book also
discusses the pass-by-value single-overload alternative and templates that take arguments by
universal reference. The final advice matrix: primitives by value; non-primitives that are only
read by <code>const</code>& reference; everything else designed per function intent.</p>
""", []),
    (4, "Rule of Zero", """
<p>The rule of five says: declare one of the destructor/copy/move members, declare them all. The
<em>rule of zero</em> is even better &mdash; design classes so that they need none of the five at
all. For non-polymorphic types this means never owning raw resources directly: use Standard
Library containers (<code>vector&lt;vector&lt;SpreadsheetCell&gt;&gt;</code> instead of
<code>SpreadsheetCell**</code>) and smart pointers, which handle copying, moving, and freeing for
you. The handwritten five should be reserved for custom RAII resource classes; in modern C++,
adopt the rule of zero.</p>
""", [('Warning', "<p><strong>Modern C++:</strong> adopt the rule of zero! Let <code>std::vector</code>, "
     "<code>std::string</code>, <code>std::unique_ptr</code> and friends own your resources so "
     "your classes need no destructor, no copy/move boilerplate.</p>")]),
    (3, "More About Member Functions", """
<p>Beyond ordinary member functions, C++ lets you write functions that belong to the class as a
whole (<code>static</code>), that promise not to modify the object (<code>const</code>), that
<em>may</em> modify special members even in <code>const</code> objects (<code>mutable</code>), that
exist in multiple overloads distinguished by the <code>const</code>-ness or value category of
<code>*this</code>, and that live right inside the class definition (<code>inline</code>) &mdash;
plus functions with default arguments. The next sections cover each flavor.</p>
""", []),
    (4, "static Member Functions", """
<p>A <code>static</code> member function belongs to the class, not to any object: it has no
<code>this</code> pointer and can be called without an instance. Helpers that never touch object
state &mdash; like <code>SpreadsheetCell::stringToDouble()</code> and
<code>doubleToString()</code> &mdash; should be <code>static</code>. They can access
<code>static</code> data members and other <code>static</code> members only, and they can be
called through an object as well, though the object is then ignored.</p>
""", []),
    (4, "const Member Functions", """
<p>Appending <code>const</code> to a member function&rsquo;s signature promises it will not modify
any non-<code>mutable</code> data member &mdash; it is part of the function type, so
<code>const</code> objects can only call <code>const</code> member functions. Good practice is to
make every non-mutating member function <code>const</code> (like <code>Spreadsheet::getCellAt()
const</code>). One wrinkle: a <code>const</code> member function returning a plain reference would
let callers mutate the object through the back door, so it should return a reference-to-const.</p>
""", []),
    (5, "mutable Data Members", """
<p>Members declared <code>mutable</code> may be modified even inside <code>const</code> member
functions &mdash; useful for caches, access counters, or lazy-computed state. The book&rsquo;s
<code>SpreadsheetCell</code> keeps a <code>mutable std::size_t m_numAccesses</code> counter that
every <code>const</code> <code>getValue()</code> call can still increment, while the cell itself
stays logically constant.</p>
""", []),
    (4, "Member Function Overloading", """
<p>Like free functions, member functions can be overloaded by parameter type/count. On top of
that, member functions can also be overloaded on properties of <code>*this</code> itself: its
<code>const</code>-ness and its value category (lvalue vs. rvalue) &mdash; and any overload can be
explicitly deleted to steer overload resolution away from dangerous calls.</p>
""", []),
    (5, "Overloading Based on const", """
<p>A <code>const</code> and a non-<code>const</code> version of the same member function may
coexist: the compiler picks the non-<code>const</code> overload for non-<code>const</code> objects
and the <code>const</code> overload for <code>const</code> ones. The book&rsquo;s
<code>Spreadsheet::getCellAt()</code> pair returns <code>SpreadsheetCell&</code> or
<code>const SpreadsheetCell&</code> accordingly, so <code>const</code> objects cannot be mutated
through the returned reference. A common gotcha: the two overloads must agree in everything but
<code>const</code>, or they are different functions rather than overloads.</p>
""", []),
    (5, "Explicitly Deleting Overloads", """
<p><code>= delete</code> works on ordinary overloads too: the function exists for overload
resolution but cannot be called. This lets a class steer calls to the right overload &mdash; for
example deleting the <code>const</code>-qualified overload of an accessor that must not be called
on <code>const</code> objects, or blocking implicit conversions by deleting unwanted parameter
types. Any call that selects a deleted function is a compile-time error.</p>
""", []),
    (5, "Ref-Qualified Member Functions", """
<p>Member functions can be qualified with <code>&amp;</code> (callable only on lvalues) or
<code>&amp;&amp;</code> (callable only on rvalues): <code>TextHolder& operator=(const string& rhs)
&</code> refuses assignment to temporaries. Combined with <code>const</code>-overloading this gives
four possible qualifiers per signature. Ref-qualifiers prevent nonsensical operations on
temporaries and let rvalue overloads move out of <code>*this</code> when the object is about to
die.</p>
""", []),
    (4, "Inline Member Functions", """
<p>Member functions defined directly inside the class definition are implicitly
<code>inline</code>: their code may be expanded at the call site, and multiple identical
definitions across translation units are allowed. The keyword <code>inline</code> can be written
explicitly (the book shows a <code>SpreadsheetCell</code> with inline <code>getValue()</code> /
<code>getString()</code> bodies). Inline functions must still be defined in every translation unit
that uses them &mdash; hence they conventionally live in module interfaces or header files.</p>
""", []),
    (4, "Default Arguments", """
<p>Member functions may give parameters default values, exactly like free functions: the call site
can omit trailing arguments. Defaults may even use <code>static</code> class constants such as
<code>Spreadsheet::MaxWidth</code>. Rules: defaults must be trailing, they are part of the
declaration (not repeated in the definition), and they are fixed at compile time &mdash; beware of
overloads whose defaults could make two calls ambiguous.</p>
""", []),
    (3, "Constexpr and Consteval", """
<p><code>constexpr</code> and <code>consteval</code> let you move computation from run time to
compile time &mdash; for free functions, member functions, constructors, and entire class
subobjects &mdash; producing faster code and errors caught at compile time.</p>
""", []),
    (4, "The constexpr Keyword", """
<p>A <code>constexpr</code> function <em>can</em> run at compile time when its arguments are
compile-time constants, and at run time otherwise &mdash; one function, both worlds. The
<code>SpreadsheetCell</code> constructor made <code>constexpr</code> allows
<code>constexpr SpreadsheetCell cell { 5.0 };</code>, a fully compile-time object usable in
constant expressions. Restrictions: the body must be a single return (pre-C++14) / follow
constant-expression rules (no dynamic allocation, no virtuals in constant evaluation), and any
function you want evaluated at compile time must be visible at compile time.</p>
""", []),
    (4, "The consteval Keyword", """
<p>C++20&rsquo;s <code>consteval</code> marks a function an <em>immediate function</em>: every
call must produce a compile-time constant &mdash; the compiler errors out if arguments are not
compile-time values. Use it when run-time evaluation is meaningless (or dangerous): hashing for
template parameters, compile-time lookup tables. C++23 adds <code>if consteval</code> to branch
on whether the current evaluation is happening at compile time.</p>
""", []),
    (4, "constexpr and consteval Classes", """
<p>A whole class can be built for compile-time use: mark constructors and member functions
<code>constexpr</code> and instances become <code>constexpr</code> objects usable in constant
expressions. <code>consteval</code> constructors force compile-time creation. Such classes must
not use virtual functions or dynamic allocation; their destructors are trivial. The
<code>SpreadsheetCell</code> example becomes a small <code>constexpr</code> value type whose
arithmetic is fully evaluated by the compiler.</p>
""", []),
    (3, "Different Kinds of Data Members", """
<p>Beyond plain per-object fields, data members can be <code>static</code> (one copy for the whole
class), <code>inline static</code> (defined in-class), <code>constexpr static</code>
(compile-time constants), or references (binding to an external object for the member&rsquo;s
whole life).</p>
""", []),
    (4, "static Data Members", """
<p>A <code>static</code> data member belongs to the class itself: exactly one instance shared by
all objects. <code>Spreadsheet</code> gets <code>static std::size_t s_counter</code> &mdash; an
object counter incremented in constructors and decremented in destructors. Before C++17 the
member had to be defined once outside the class; access is via
<code>Spreadsheet::s_counter</code> or through any object.</p>
""", []),
    (5, "Inline Variables", """
<p>C++17&rsquo;s <code>inline</code> variables let you define a <code>static</code> data member
right in the class definition &mdash; <code>inline static std::size_t s_counter { 0 };</code>
&mdash; with no out-of-class definition and no duplicate-definition risk across translation units.
This is the modern idiom for static members with an initial value.</p>
""", []),
    (5, "Accessing static Data Members from within Class Member Functions", """
<p>Inside member functions, <code>static</code> data members are simply referred to by name
(<code>s_counter</code>) like any other member &mdash; there is no <code>this</code> involved, so
the member works identically in <code>static</code> and non-<code>static</code> member functions,
and even <code>const</code> member functions may modify a <code>static</code> member.</p>
""", []),
    (4, "constexpr static Data Members", """
<p>A <code>static constexpr</code> data member is a compile-time constant of the class:
<code>static constexpr std::size_t MaxHeight { 100 };</code> can serve as an array bound, a
default argument, or a template argument, and is implicitly <code>const</code> and (since C++17)
<code>inline</code>. It needs no out-of-class definition and cannot be modified at run time.</p>
""", []),
    (5, "Accessing static Data Members from Outside Class Member Functions", """
<p>From outside the class, static members are reached with the scope resolution operator:
<code>Spreadsheet::s_counter</code> (public ones, that is). The syntax works from any free
function or other class; you may also write <code>s1.s_counter</code>, but the object is ignored.
Private <code>static</code> members need a public accessor or friend to be reached from outside.</p>
""", []),
    (4, "Reference Data Members", """
<p>A data member that is a reference &mdash; <code>SpreadsheetApplication& m_theApp;</code>
&mdash; binds to an external object at construction and can never be reseated, giving each
<code>Spreadsheet</code> a permanent handle on its application. Because references must be
initialized, such members are best initialized in the constructor&rsquo;s initializer list
(member-initializer list), and they influence the rule-of-five members: copying a reference
member copies the <em>binding</em>, which is usually what you want. Use a reference member when
the link is fixed and required; use a pointer when it can change or be absent.</p>
""", []),
    (3, "Nested Classes", """
<p>Classes may contain other classes, structs, type aliases, and enumerations &mdash; everything
declared inside lives in the enclosing class&rsquo;s scope and is accessed with
<code>ClassName::</code> syntax. Defining <code>class Cell</code> inside <code>Spreadsheet</code>
makes the cell an implementation detail of the spreadsheet: users write
<code>Spreadsheet::Cell</code> and member definitions are spelled
<code>Spreadsheet::Cell::Cell(double)</code>. Return types of enclosing-class member functions
must be qualified too (<code>const Spreadsheet::Cell& getCellAt(...)</code>), though parameter
types need no qualification inside the class. To keep the header tidy, the nested class can be
forward-declared inside and defined out of line as <code>class Spreadsheet::Cell { ... };</code>.
A nested class is just a scoping mechanism &mdash; it has no special access to the enclosing
class&rsquo;s members.</p>
""", []),
    (3, "Enumerations Inside Classes", """
<p>Enumerations are commonly nested in the class that uses them, keeping the enumerators in the
class scope: <code>Spreadsheet::Color</code> with <code>Color::Red</code> etc. Combined with
C++11 scoped enumerations (<code>enum class</code>), nested enums give strongly typed, collision
free constants such as <code>Spreadsheet::Color::Blue</code>.</p>
""", []),
    (3, "Operator Overloading", """
<p>Most operators can be redefined for your classes so that objects work with natural syntax:
<code>cell1 + cell2</code> instead of <code>cell1.add(cell2)</code>. An overloaded operator is
just a specially named function &mdash; <code>operator+</code> &mdash; and you decide whether it
is a member or a global function; what it does is entirely up to you (though operators should keep
their conventional meaning). Only existing operators can be overloaded; you cannot invent new
ones, change arity, or alter precedence. The following sections develop addition for
<code>SpreadsheetCell</code> in three attempts and then cover arithmetic, shorthand, and the
comparison operators &mdash; dramatically simplified since C++20.</p>
""", []),
    (4, "Example: Implementing Addition for SpreadsheetCells", """
<p>Adding two <code>SpreadsheetCell</code>s should produce a new cell holding the sum of their
values &mdash; without changing either operand. The chapter approaches this in three steps: a
plain member function, a member <code>operator+</code>, and finally a global
<code>operator+</code> (with a friend declaration) &mdash; each step fixing the limitations of
the previous design.</p>
""", []),
    (5, "First Attempt: The add Member Function", """
<p>A member <code>SpreadsheetCell add(const SpreadsheetCell& cell) const</code> sums the values
and returns a new cell. It works &mdash; <code>myCell.add(aThirdCell)</code> &mdash; but the call
syntax is unnatural compared to <code>myCell + aThirdCell</code>, and it only accepts a
<code>SpreadsheetCell</code> on the right-hand side.</p>
""", []),
    (5, "Second Attempt: Overloaded operator+ as a Member Function", """
<p>Renaming <code>add()</code> to <code>operator+</code> gives natural syntax:
<code>myCell + aThirdCell</code>. But as a member function, the left operand must be a
<code>SpreadsheetCell</code> &mdash; <code>5.6 + myCell</code> does not compile, and the
symmetry of addition is lost.</p>
""", []),
    (5, "Third Attempt: Global operator+", """
<p>Making <code>operator+</code> a global function fixes symmetry:
<code>myCell + 5.6</code> and <code>5.6 + myCell</code> both work via implicit conversion. But
global operators cannot access private members &mdash; unless the class grants friendship:
<code>friend SpreadsheetCell operator+(const SpreadsheetCell& lhs, const SpreadsheetCell& rhs);</code>.
This is the idiomatic pattern for symmetric binary operators.</p>
""", []),
    (4, "Overloading Arithmetic Operators", """
<p>The same pattern applies to <code>-</code>, <code>*</code>, and <code>/</code>: global
<code>friend</code> functions (or members, if asymmetry is acceptable) returning a new
<code>SpreadsheetCell</code> by value. Each operator should behave like its built-in counterpart:
operands are read via <code>const</code> references, the result is a fresh object, and the
left-hand value is unchanged.</p>
""", []),
    (5, "Overloading the Arithmetic Shorthand Operators", """
<p>Operators like <code>+=</code>, <code>-=</code>, <code>*=</code>, and <code>/=</code> are
<em>not</em> implied by their non-shorthand siblings &mdash; each must be overloaded explicitly.
They modify the left operand in place and return a reference to it
(<code>SpreadsheetCell& operator+=(const SpreadsheetCell& rhs);</code>). Because the left operand
must be an object of your class, shorthand operators should be member functions. Implementing
<code>+=</code> in terms of <code>+ =</code> is the usual way to keep both consistent.</p>
""", []),
    (4, "Overloading Comparison Operators", """
<p>Comparison operators let you write <code>cell1 &lt; cell2</code> instead of calling
comparison functions. Before C++20, each of the six operators needed its own overload; since
C++20, one <code>operator==</code> plus one <code>operator&lt;=&gt;</code> (the three-way
comparison) yields all of them, and the compiler can even generate both for you.</p>
""", []),
    (5, "Overloading Comparison Operators Before C++20", """
<p>Prior to C++20, all six operators &mdash; <code>==</code>, <code>!=</code>, <code>&lt;</code>,
<code>&gt;</code>, <code>&lt;=</code>, <code>&gt;=</code> &mdash; had to be written by hand as
global functions (typically <code>friend</code>s or free functions for symmetry), each returning
<code>bool</code>. The implementations are one-liners comparing <code>m_value</code>, but
maintaining six consistent overloads is repetitive and error-prone.</p>
""", []),
    (5, "Overloading Comparison Operators Since C++20", """
<p>Since C++20, implement <code>operator==</code> as a (preferably <code>[[nodiscard]]</code>)
member: the compiler rewrites <code>10 == myCell</code> as <code>myCell == 10</code> and derives
<code>!=</code> automatically. Then add the three-way comparison
<code>std::partial_ordering operator&lt;=&gt;(const SpreadsheetCell&)</code> &mdash;
<code>partial_ordering</code> because a <code>double</code> value like NaN breaks total ordering.
With <code>==</code> and <code>&lt;=&gt;</code> in place, all six comparisons compile. (The
compiler never rewrites <code>==</code> in terms of <code>&lt;=&gt;</code> &mdash; a dedicated
<code>==</code> like <code>std::string</code>&rsquo;s length check is usually faster.)</p>
""", []),
    (5, "Compiler-Generated Comparison Operators", """
<p>When comparisons are just member-wise lexicographical comparisons, let the compiler write
them: <code>bool operator==(const SpreadsheetCell&) const = default;</code> and
<code>std::partial_ordering operator&lt;=&gt;(const SpreadsheetCell&) const = default;</code>.
Defaulting only <code>&lt;=&gt;</code> implies a defaulted <code>==</code> as well. The generated
versions compare data members in declaration order &mdash; which is why the book stores
<code>m_value</code> as a <code>double</code> and handles conversions explicitly.</p>
""", []),
    (3, "Building Stable Interfaces", """
<p>C++ forces public and private parts into one class definition, so even a private change
recompiles every client &mdash; a real burden in large projects. The remedy is the
<em>pimpl idiom</em> (private implementation / bridge pattern): split each class into an
interface class and an implementation class so that clients depend only on the stable interface.</p>
""", []),
    (4, "Using Interface and Implementation Classes", """
<p>Write two classes per design: the <em>implementation class</em> (<code>Spreadsheet::Impl</code>)
holds the real members and logic; the <em>interface class</em> (<code>Spreadsheet</code>) exposes
identical public signatures but has exactly one data member &mdash; a pointer to the
implementation object &mdash; and forwards every call. Because only a pointer is stored, changing
the implementation never touches the interface header: no client recompilation at all. (The
member must be a pointer; a by-value implementation would drag its definition into every client.)
Cost: one extra allocation and an indirection per call; benefit: a truly stable interface &mdash;
the technique used throughout large libraries and frameworks.</p>
""", []),
    (3, "Summary", """
<p>Together with Chapter 8, this chapter completes the toolkit for solid, well-designed classes.
Dynamic memory in objects means writing a destructor, copy constructor, copy assignment, move
constructor, and move assignment that deep-copy, move, and free correctly &mdash; or deleting
copying entirely &mdash; and using copy-and-swap / move-and-swap for exception-safe assignment.
You met the rule of zero as the modern default, rvalue references and move semantics as the
performance tool, <code>constexpr</code>/<code>consteval</code> for compile-time computation, and
the full zoo of data and member function kinds (static, const, mutable, inline, ref-qualified,
defaulted comparisons). Finally, operator overloading gives classes natural syntax, and separate
interface/implementation classes (pimpl) keep interfaces stable. Next up: inheritance.</p>
""", []),
    (3, "Exercises", """
<p>Five exercises continue the <code>Person</code> class from Chapter 8: (1) adapt
<code>Person</code> to store first/last name and address on the free store with deep-copying
big-five members; (2) extend it with move semantics and test all operations; (3) write the six
comparison operators manually (no <code>&lt;=&gt;</code>) and test them; (4) refactor
<code>Person</code> for a stable interface using interface and implementation classes; (5) tune
<code>getFirstName()</code>/<code>getLastName()</code> for optimal argument passing and
benchmark.</p>
""", []),
]

FIGURES = {
    "The Spreadsheet Class": [
        ("work/ch9/images/figure_9_1.png",
         "Figure 9.1: A Spreadsheet object s1 (width 4, height 3) — the stack object holds "
         "width, height and the m_cells pointer, which chains through a heap array of row pointers "
         "to each row of heap-allocated SpreadsheetCell objects."),
    ],
    "Handling Copying and Assignment": [
        ("work/ch9/images/figure_9_2.png",
         "Figure 9.2: A shallow copy (s2 from s1) — both objects' m_cells pointers "
         "point at the same grid; a change through one is seen by the other."),
        ("work/ch9/images/figure_9_3.png",
         "Figure 9.3: After s1 is destroyed its grid is freed, leaving s2's m_cells as a "
         "dangling pointer to invalid memory."),
    ],
    "The Spreadsheet Assignment Operator": [
        ("work/ch9/images/figure_9_4.png",
         "Figure 9.4: Assignment with the compiler-generated operator= — s1's original "
         "grid leaks and both objects share s2's grid."),
        ("work/ch9/images/figure_9_5.png",
         "Figure 9.5: Assignment with a deep-copying operator= — s1 gets its own fresh copy "
         "of the data and the old grid is properly freed."),
    ],
}
