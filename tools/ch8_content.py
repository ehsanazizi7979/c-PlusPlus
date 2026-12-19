# -*- coding: utf-8 -*-
"""Summary content for Chapter 8 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 8, &ldquo;Gaining Proficiency with Classes and
Objects&rdquo;</strong> (pages 311&ndash;346) &mdash; the fundamental syntax and semantics of
C++&rsquo;s object-oriented core, built around a running <strong>spreadsheet example</strong>.
You write classes (definitions and member functions), create objects on the stack or free store,
and then master the object life cycle: constructors in all their forms (default, multiple, copy,
initializer-list, delegating, converting/explicit), destructors, and the assignment operator &mdash;
plus exactly which of these the compiler writes for you.</p>
<ul class="chapter-bullets">
<li>How to write classes and define member functions</li>
<li>How to create and use objects</li>
<li>The this pointer and explicit object parameters</li>
<li>The object life cycle: creation, destruction, and assignment</li>
<li>Constructors in all their forms, destructors, and the assignment operator</li>
<li>Which constructors the compiler generates for you</li>
</ul>
"""

SECTIONS = [
    (3, "Introducing the Spreadsheet Example", """
<p>A simple spreadsheet: a 2-D grid of cells, each holding a number or string. Two basic classes:
<strong>SpreadsheetCell</strong> (a cell) and <strong>Spreadsheet</strong> (contains cells), plus a
<strong>SpreadsheetApplication</strong> managing a collection of spreadsheets. This chapter develops
<code>SpreadsheetCell</code>; Chapter 9 builds the rest. NOTE: the chapter shows several evolving
versions of <code>SpreadsheetCell</code> to introduce concepts gradually &mdash; early versions
deliberately omit features not yet covered.</p>""",
     [("NOTE", "This chapter shows several different versions of the SpreadsheetCell class in order "
               "to introduce concepts gradually. Thus, the various attempts at the class throughout "
               "the chapter do not always illustrate the &ldquo;best&rdquo; way to do every aspect "
               "of class writing.")]),

    (3, "Writing Classes", """
<p>A class specifies <strong>behaviors</strong> (member functions) and <strong>properties</strong>
(data members). Two tasks: define the class, then define its member functions.</p>""", []),

    (4, "Class Definitions", """
<p>The first <code>SpreadsheetCell</code>: one private <code>double m_value</code> with public
<code>setValue()</code>/<code>getValue()</code> and private conversion helpers &mdash; packaged in a
<code>spreadsheet_cell</code> module (<code>export class SpreadsheetCell { ... }</code>, listing
below). A class definition is only a blueprint &mdash; it creates no objects.</p>""", []),

    (5, "Class Members", """
<p>Member functions (behaviors) and data members (properties). The interface: public member
functions like <code>void setValue(double value);</code> and <code>double getValue() const;</code>;
the state: private <code>double m_value;</code>.</p>""", []),

    (5, "Access Control", """
<p><code>public</code> members are callable by anyone; <code>private</code> members (the default for
<code>class</code>) are for the class itself. <code>struct</code> is a <code>class</code> that
defaults to public (the <code>Point</code> struct below) &mdash; use it for passive data. Never make
data members public; expose them via member functions instead. Access control is at the class level:
a member function may touch private members of <em>other objects of the same class</em>.</p>""", []),

    (5, "Order of Declarations", """
<p>Inside the class body, members can be declared in any order &mdash; and the order of
<em>declaration</em> matters later for construction/destruction order. Public interface first,
private implementation after, is the usual style (listing below).</p>""", []),

    (5, "In-Class Member Initializers", """
<p>Data members can carry default values right in the class definition
(<code>double m_value { 0.0 }</code>), applied whenever a constructor doesn&rsquo;t override them
&mdash; the modern replacement for initializing every member in every constructor body.</p>""", []),

    (4, "Defining Member Functions", """
<p>Member functions are defined like free functions but with the class name and scope-resolution
operator: <code>void SpreadsheetCell::setValue(double value) { ... }</code> &mdash; the module
implementation unit (<code>module spreadsheet_cell;</code>) holds these bodies (listing below).
Don&rsquo;t repeat the access specifier in the definition.</p>""", []),

    (5, "Accessing Data Members", """
<p>Inside a member function body, all data members are accessible for the specific object the call
runs on: <code>m_value = value;</code> changes the member of <em>that</em> object. Two calls on two
objects execute the same line against two different members.</p>""", []),

    (5, "Calling Other Member Functions", """
<p>Member functions call each other freely. The extended <code>SpreadsheetCell</code> adds
<code>setString()</code>/<code>getString()</code>: setting a string tries to convert it to a number
(invalid strings give 0), and <code>setValue()</code>/<code>getValue()</code> are reused internally
&mdash; one concept per function, composed (listings below).</p>""", []),

    (4, "Using Objects", """
<p>A class is a blueprint; declaring a variable of that type builds an &ldquo;object&rdquo; (a
house). Two places to build them: the stack and the free store.</p>""", []),

    (5, "Objects on the Stack", """
<p><code>SpreadsheetCell myCell, anotherCell;</code> &mdash; just like declaring variables, with the
class name as the type. The dot operator (<code>myCell.setValue(6)</code>) calls member functions
(the &ldquo;member access&rdquo; operator). The sample program prints
<code>cell 1: 6</code> / <code>cell 2: 3.2</code> (output below).</p>""", []),

    (5, "Objects on the Free Store", """
<p><code>new SpreadsheetCell{}</code> returns a pointer; the arrow operator
(<code>myCellp-&gt;setValue(3.7)</code>) combines <code>*</code> and <code>.</code> (the explicit
<code>(*myCellp).setValue(...)</code> form works but is awkward). Remember <code>delete</code> &mdash;
or, much better, let a smart pointer own it (<code>make_unique&lt;SpreadsheetCell&gt;()</code>), and
never worry about freeing again.</p>""",
     [("WARNING", "When you allocate an object with new, free it with delete after you are finished "
                  "with it, or, better yet, use smart pointers to manage the memory automatically!")]),

    (4, "The this Pointer", """
<p>Every non-static member call receives a hidden <code>this</code> pointer to its object. Use it to
disambiguate names (<code>value = value; // Confusing!</code> becomes
<code>this-&gt;value = value;</code> &mdash; though the Chapter 3 naming conventions prevent the
collision entirely) and to pass the current object along: <code>printCell(*this)</code>. (For
printing objects, a custom formatter (Chapter 2) or an overloaded <code>&lt;&lt;</code> (Chapter 15)
beats a standalone <code>printCell()</code>.)</p>""",
     [("NOTE", "With some compilers or compiler settings, the confusing line compiles without any "
               "warnings or errors, but it will not produce the results that you are expecting.")]),

    (4, "Explicit Object Parameter", """
<p>C++23 alternative: declare the object parameter yourself &mdash;
<code>void setValue(this SpreadsheetCell&amp; self, double value)</code> &mdash; and use
<code>self</code> instead of an implicit <code>this</code>. Useful for constrained templates and
deduplicated const/non-const overloads (details in Chapter 12).</p>""", []),

    (3, "Understanding Object Life Cycles", """
<p>Three activities define an object&rsquo;s life: <strong>creation</strong>, <strong>destruction</strong>,
and <strong>assignment</strong> &mdash; each with a member function you can customize.</p>""", []),

    (4, "Object Creation", """
<p>Objects are created where declared (stack) or where allocated (smart pointer/<code>new</code>/<code>new[]</code>);
embedded member objects are created with them (the <code>std::string</code> inside
<code>MyClass</code>, listing below). Variables get initial values at declaration
(<code>int x { 0 }</code>); objects get them from a special member function &mdash; the
<strong>constructor</strong> (a <em>ctor</em>, pronounced &ldquo;see-tor&rdquo;) &mdash; which runs
whenever an object is created.</p>""", []),

    (5, "Writing Constructors", """
<p>A constructor is named like the class, has no return type, and may take parameters. A
constructor callable with no arguments is a <strong>default constructor</strong> (no parameters, or
all defaulted). Defined with the usual scope resolution &mdash; giving the funny-looking
<code>SpreadsheetCell::SpreadsheetCell(double initialValue) { setValue(initialValue); }</code>
(listings below).</p>""", []),

    (5, "Using Constructors", """
<p>Constructors initialize as they create, for stack and free-store objects alike. Stack forms:
<code>SpreadsheetCell myCell(5)</code> or the preferred braced
<code>SpreadsheetCell myCell { 5 }</code> (most vexing parse alert: a direct call like
<code>myCell.SpreadsheetCell(5)</code> does not &mdash; and may not &mdash; compile). Free store:
<code>make_unique&lt;SpreadsheetCell&gt;(4)</code> or
<code>new SpreadsheetCell{ 4 }</code> (listing below).</p>""", []),

    (5, "Providing Multiple Constructors", """
<p>Overload constructors for different entry points: a <code>double</code> version and a
<code>std::string_view</code> version (which parses text &mdash; invalid text becomes 0). Which one
runs is decided by overload resolution from the initializers
(<code>SpreadsheetCell aThirdCell { "test" }</code> vs <code>{ 4.4 }</code> vs a
<code>make_unique</code> call &mdash; listing below).</p>""", []),

    (5, "Default Constructors", """
<p>A zero-argument constructor. <strong>When you need one:</strong> creating an <em>array</em> of
objects default-constructs each element &mdash; <code>SpreadsheetCell cells[3];</code> and
<code>new SpreadsheetCell[10]</code> fail to compile without a default constructor (you can
hand-initialize every element instead, but a default constructor is easier). If you declare no
constructors at all, the compiler writes a default one for you. <strong>How to write one:</strong>
<code>SpreadsheetCell::SpreadsheetCell() { m_value = 0; }</code> &mdash; or empty with an in-class
member initializer. <strong>The most vexing parse:</strong> <code>SpreadsheetCell myCell();</code>
compiles but declares a <em>function</em> named <code>myCell</code> &mdash; use
<code>SpreadsheetCell myCell;</code> or <code>SpreadsheetCell myCell { };</code>. With
<code>= default</code> you can ask the compiler for exactly its default; with smart-pointer
creation (<code>make_unique&lt;SpreadsheetCell&gt;()</code>) and the brace forms, default
construction is everywhere.</p>""", []),

    (5, "Constructor Initializers aka Ctor-Initializers", """
<p>Instead of assigning members in the body, initialize them in the member initializer list:
<code>SpreadsheetCell::SpreadsheetCell(double initialValue) : m_value { initialValue } { }</code>.
This isn&rsquo;t just syntax &mdash; it&rsquo;s <em>construction</em>, not post-hoc assignment: all
members must be created before the body runs, so the list is more efficient and sometimes the only
option. Members that <strong>must</strong> be initialized in a ctor-initializer (or in-class):</p>
<table class="booktable">
<tr><th>DATA TYPE</th><th>EXPLANATION</th></tr>
<tr><td>const data members</td><td>A const variable cannot be assigned after creation; its value
must come at creation time.</td></tr>
<tr><td>Reference data members</td><td>References must refer to something from the start and can
never be reseated.</td></tr>
<tr><td>Object members without a default constructor</td><td>C++ tries the member&rsquo;s default
constructor; without one, you must say which constructor to call.</td></tr>
<tr><td>Base classes without default constructors</td><td>Covered in Chapter 10.</td></tr>
</table>
<p><strong>Caveat:</strong> members are initialized in <em>declaration</em> order, not list order.
The <code>Foo</code>/<code>MyClass</code> example (listings below) prints the initialized member
first and garbage when the order is wrong. Order your initializer list to match the class
definition.</p>""",
     [("NOTE", "Ctor-initializers allow initialization of data members at the time of their "
               "creation.")]),

    (5, "Copy Constructors", """
<p><code>SpreadsheetCell(const SpreadsheetCell&amp; src)</code> creates an exact copy of another
object &mdash; reference-to-const source, no return value, typically one ctor-initializer per
member (<code>: m_value { src.m_value }</code>). Without one, the compiler generates the member-wise
equivalent <code>: m1 { src.m1 }, ... mn { src.mn }</code> &mdash; usually good enough (Chapter 9
covers when it isn&rsquo;t). <strong>When it&rsquo;s called:</strong> pass-by-value function
arguments (the <code>printString(string value)</code> case), returning objects, and explicit
initialization like <code>SpreadsheetCell myCell2 { myCell1 }</code>.</p>""",
     [("NOTE", "The SpreadsheetCell copy constructor is shown only for demonstration purposes. In "
               "fact, in this case, the copy constructor can be omitted because the default "
               "compiler-generated one is good enough.")]),

    (5, "Initializer-List Constructors", """
<p>A constructor taking <code>std::initializer_list&lt;T&gt;</code> lets objects be created from
brace lists &mdash; <code>EvenSequence</code> (below) takes a list of doubles and rejects odd-sized
lists. This is what powers <code>vector&lt;string&gt; myVec { "String 1", ... }</code> &mdash; three
strings, not one. But beware the brace/paren split:
<code>vector&lt;int&gt; v1 { 6 }</code> is a one-element vector; <code>vector&lt;int&gt; v2( 6 )</code>
is six zero-initialized elements.</p>""", []),

    (5, "Delegating Constructors", """
<p>A constructor may call another constructor of the same class in its initializer list &mdash;
<code>SpreadsheetCell::SpreadsheetCell(string_view) : SpreadsheetCell { stringToDouble(...) } {}</code>
&mdash; funneling all overloads into one master constructor instead of duplicating bodies.</p>""", []),

    (5, "Converting Constructors and Explicit Constructors", """
<p>Single-parameter constructors (and, since C++11, multi-parameter ones under list initialization)
act as <strong>converting constructors</strong>: <code>myCell = 5;</code> and
<code>myCell = "6"sv;</code> silently build temporary <code>SpreadsheetCell</code>s (listings
below). When that&rsquo;s not wanted, mark the constructor <code>explicit</code> (in the class
definition) &mdash; implicit conversions then stop at the compiler. C++23&rsquo;s
<code>explicit(true)</code>/<code>explicit(false)</code> lets a template parameter decide per
instantiation.</p>""", []),

    (5, "Summary of Compiler-Generated Constructors", """
<p>The rules of compiler generation, in the book&rsquo;s own table:</p>
<table class="booktable">
<tr><th>IF YOU DEFINE&hellip;</th><th>THEN THE COMPILER GENERATES&hellip;</th>
<th>AND YOU CAN CREATE AN OBJECT&hellip;</th></tr>
<tr><td>[no constructors]</td><td>A default constructor, a copy constructor</td>
<td>With no arguments: <code>SpreadsheetCell a;</code><br>As a copy: <code>SpreadsheetCell b{a};</code></td></tr>
<tr><td>A default constructor only</td><td>A copy constructor</td>
<td>With no arguments; as a copy</td></tr>
<tr><td>A copy constructor only</td><td>No constructors</td>
<td>Theoretically as a copy (practically none &mdash; there are no non-copy constructors)</td></tr>
<tr><td>A single- or multi-argument non-copy constructor only</td><td>A copy constructor</td>
<td>With arguments: <code>SpreadsheetCell a{6};</code><br>As a copy</td></tr>
<tr><td>A default constructor as well as a single- or multi-argument non-copy constructor</td>
<td>A copy constructor</td>
<td>With no arguments; with arguments; as a copy</td></tr>
</table>
<p>Note the asymmetry: the compiler always writes a copy constructor until you write one &mdash; but
the moment you define <em>any</em> constructor, default construction is gone. Explicitly
<code>= default</code>ed or <code>= delete</code>d members can change the picture. (Move
constructors &mdash; Chapter 9 &mdash; complete the set.)</p>""", []),

    (4, "Object Destruction", """
<p>Two things happen at destruction: the <strong>destructor</strong> runs (your cleanup chance
&mdash; free memory, close files), then the memory is freed. The destructor is the class name
prefixed with <code>~</code>, returns nothing, takes no parameters
(<code>~SpreadsheetCell() { println("Destructor called."); }</code>). No destructor declared? The
compiler writes one doing recursive member-wise destruction. Stack objects die at the closing brace
of their scope, in <strong>reverse order of construction</strong> (listings below) &mdash; including
data members (reverse of declaration order). Free-store objects die only when you <code>delete</code>
them &mdash; the example below intentionally leaks <code>cellPtr2</code> to show the contrast.</p>""",
     [("WARNING", "Do not write programs where a dynamically allocated object is never deleted. Make "
                  "sure you always free dynamically allocated memory by calling delete or delete[] "
                  "depending on whether the memory was allocated using new or new[]. Or better yet, "
                  "use smart pointers!")]),

    (4, "Assigning to Objects", """
<p><code>anotherCell = myCell;</code> overwrites an existing object &mdash; in C++ terms that is
<em>assignment</em>, not copying. &ldquo;Copying&rdquo; happens only at initialization (the copy
constructor); later overwriting goes through the <strong>assignment operator</strong>
(<code>operator=</code>) &mdash; the copy assignment operator (Chapter 9 adds the move variant).
Whatever the compiler&rsquo;s default member-wise assignment would do, you can replace it with your
own.</p>""",
     [("NOTE", "The assignment operator as explained in this section is sometimes called the copy "
               "assignment operator because data is copied from the right-hand side object to the "
               "left-hand side object. Chapter 9 discusses another kind, the move assignment "
               "operator.")]),

    (5, "Declaring an Assignment Operator", """
<p><code>SpreadsheetCell&amp; operator=(const SpreadsheetCell&amp; rhs);</code> &mdash; returns
<code>*this</code> so assignments chain: <code>myCell = anotherCell = aThirdCell;</code> is just
<code>myCell.operator=(anotherCell.operator=(aThirdCell));</code> (listings below).</p>""", []),

    (5, "Defining an Assignment Operator", """
<p>Assign every data member from <code>rhs</code> and return <code>*this</code> &mdash; but guard
against <strong>self-assignment</strong> (<code>cell = cell;</code>): the standard check is
<code>if (this == &amp;rhs) return *this;</code> (listings below).</p>""", []),

    (5, "Explicitly Defaulted and Deleted Assignment Operator", """
<p>Ask for the compiler&rsquo;s version with <code>operator=(const SpreadsheetCell&amp; rhs) =
default;</code>, or forbid assignment entirely with <code>= delete</code>.</p>""", []),

    (4, "Compiler-Generated Copy Constructor and Copy Assignment Operator", """
<p>C++11 deprecated generating a copy constructor when the class has a user-declared copy assignment
operator or destructor (and vice versa). Need the generated one anyway? Say so:
<code>MyClass(const MyClass&amp; src) = default;</code>,
<code>MyClass&amp; operator=(const MyClass&amp; rhs) = default;</code>.</p>""", []),

    (4, "Distinguishing Copying from Assignment", """
<p>The rule of thumb: things that look like <em>declarations</em> use the copy constructor; things
that look like <em>assignment statements</em> call <code>operator=</code>.
<code>SpreadsheetCell anotherCell { myCell }</code> &rarr; copy ctor. Surprisingly,
<code>SpreadsheetCell aThirdCell = myCell;</code> &rarr; <strong>also</strong> copy ctor (it&rsquo;s
a declaration! <code>operator=</code> is not called). But <code>anotherCell = myCell;</code> on an
existing object &rarr; <code>operator=</code>.</p>""", []),

    (5, "Objects as Return Values", """
<p><code>s1 = myCell2.getString();</code> can invoke a copy constructor (for the unnamed temporary
returned) <em>and</em> an assignment operator (<code>s1</code>), then destroy the temporary &mdash;
while <code>string s2 = myCell3.getString();</code> calls <code>s2</code>&rsquo;s copy constructor
instead. Move semantics (Chapter 9) and copy elision (Chapter 1) optimize most of this away. Lost?
Add temporary trace output or step through with a debugger.</p>""", []),

    (5, "Copy Constructors and Object Members", """
<p>Constructors of containing objects call copy constructors of their member objects recursively.
In your own copy constructor you can do the same in the member initializer list
(<code>: m_value { src.m_value }</code>) or assign in the body &mdash; the initializer-list way is
cleaner and avoids double construction (two versions below).</p>""", []),

    (3, "Summary", """
<p>The fundamentals of C++ OOP: writing classes, access control, defining member functions, and
using objects on the stack and free store; the <code>this</code> pointer and C++23 explicit object
parameters; and the full object life cycle &mdash; constructors (default, multiple, copy,
initializer-list, delegating, converting/explicit), ctor-initializers, destructors, and copy
assignment operators &mdash; including exactly which the compiler writes for you and when. Next,
Chapter 9 covers the tricks and subtleties.</p>""", []),

    (3, "Exercises", """
<p>Four exercises building a <code>Person</code> class (solutions at
<code>wiley.com/go/proc++6e</code>):</p>
<ol class="exercises">
<li>Implement <code>Person</code> (first/last name) with a two-argument constructor, getters and
setters, and a small <code>main()</code> creating objects on the stack and the free store.</li>
<li>With those members, <code>Person persons[3];</code> doesn&rsquo;t compile &mdash; why? Fix the
class so it works.</li>
<li>Add a copy constructor, copy assignment operator, and destructor &mdash; each printing a trace
line &mdash; and test them (even though the compiler-generated versions would suffice).</li>
<li>Remove those three again; add an initials member with getter/setter and a three-argument
constructor &mdash; and watch which calls you now have to make explicit.</li>
</ol>""", []),
]

FIGURES = {}
