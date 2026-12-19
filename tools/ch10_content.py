# -*- coding: utf-8 -*-
"""Summary content for Chapter 10 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 10, &ldquo;Discovering Inheritance
Techniques&rdquo;</strong> (pages 409&ndash;472) &mdash; the language mechanisms for building new
classes on existing ones. You learn the syntax of inheritance (extending classes, what clients and
derived classes each see, <code>final</code>), how virtual member functions really work (vtables,
dynamic binding, virtual destructors), and the three big uses of inheritance: <strong>code
reuse</strong> (extending the third-party <code>WeatherPrediction</code> class),
<strong>polymorphism</strong> (the <code>SpreadsheetCell</code> hierarchy becomes abstract with
<code>StringSpreadsheetCell</code> and <code>DoubleSpreadsheetCell</code> siblings), and
<strong>multiple inheritance</strong> (with its name ambiguities, diamond problems, and mixin
uses). Then come the sharp edges &mdash; covariant return types, inherited constructors, the five
special cases in overriding, RTTI, non-public and virtual base classes &mdash; and finally the four
C++ casts (<code>static_cast</code>, <code>reinterpret_cast</code>, <code>dynamic_cast</code>,
<code>std::bit_cast</code>) with a decision table.</p>
<ul class="chapter-bullets">
<li>Extending classes, the client&rsquo;s and derived class&rsquo;s views, and <code>final</code></li>
<li>Overriding member functions: <code>virtual</code>, <code>override</code>, vtables, virtual
destructors</li>
<li>Inheritance for reuse and for polymorphism (the polymorphic SpreadsheetCell)</li>
<li>Parent construction/destruction order, slicing, upcasting and downcasting</li>
<li>Multiple inheritance, ambiguous bases, and virtual base classes</li>
<li>Run-time type facilities and the full cast toolbox</li>
</ul>
"""

SECTIONS = [
    (3, "Building Classes with Inheritance", """
<p>Without inheritance, classes are just data structures with behaviors; with it, new classes can
be <em>built on</em> existing ones, turning classes into reusable, extensible components. Copying
and pasting code into a new class is no substitute: bug fixes don&rsquo;t propagate, the compiler
sees no relationship (so no polymorphism), no true <em>is-a</em> relationship exists, and the
original source might not even be available. C++ has built-in support for the real thing. The
chapter&rsquo;s polymorphism part builds on the spreadsheet example from Chapters 8&ndash;9 and on
the OO methodology of Chapter 5.</p>
""", []),
    (4, "Extending Classes", """
<p>A class can <em>inherit from</em>, <em>derive from</em>, or <em>extend</em> another class:
<code>class Derived : public Base { ... }</code>. The new class automatically contains the parent
(base/superclass) members and describes only how it differs. The base class definition must be
complete before a derived class can extend it. Access specifiers of inherited members are
preserved; a derived class adds its own data members and member functions on top.</p>
""", []),
    (5, "A Client's View of Inheritance", """
<p>To client code, a <code>Derived</code> object <em>is</em> a <code>Base</code> object: all its
public members are available, and callers don&rsquo;t need to know which class in the chain
defined a member. The relationship is one-directional, though &mdash; <code>Base</code> knows
nothing about <code>Derived</code>, so a <code>Base</code> object can&rsquo;t call
<code>Derived</code>-only members. A pointer or reference to <code>Base</code> may point to a
<code>Derived</code> object (still exposing only <code>Base</code>&rsquo;s interface), which lets
any code operating on <code>Base</code> operate on <code>Derived</code> too (Figures
10.1&ndash;10.4 show the class chains and the embedded-base subobject).</p>
""", []),
    (5, "A Derived Class's View of Inheritance", """
<p>Inside <code>Derived</code>, base-class <code>public</code> and <code>protected</code> members
are accessible as if they were its own (a <code>protected</code> member like
<code>m_protectedInt</code> is fine to use; a <code>private</code> one is not). The derived class
writes only its augmentations. The book&rsquo;s access-level table summarizes what each specifier
means for clients, helpers, and derived classes.</p>
""", [('Note', """
<p><strong>Access specifiers at a glance.</strong></p>
<table class="booktable">
<tr><th>Specifier</th><th>Who can access</th><th>What to use it for</th></tr>
<tr><td><code>public</code></td><td>Any code can call a public member function or access a public
data member of an object.</td><td>Behaviors (member functions) that you want clients to use.
Access member functions (getters and setters) for private and protected data members.</td></tr>
<tr><td><code>protected</code></td><td>Any member function of the class can call protected member
functions and access protected data members. Member functions of derived classes can access
protected members of a base class.</td><td>&ldquo;Helper&rdquo; member functions that you do not
want clients to use.</td></tr>
<tr><td><code>private</code></td><td>Only member functions of the class can call private member
functions and access private data members. Member functions in derived classes cannot access
private members of a base class.</td><td>Everything should be private by default, especially data
members. You can provide protected getters and setters if you only want to allow derived classes
to access them, and provide public getters and setters if you want clients to access
them.</td></tr>
</table>
""")]),
    (5, "Preventing Inheritance", """
<p>Mark a class <code>final</code> &mdash; <code>class Foo final { };</code> &mdash; and any
attempt to inherit from it is a compilation error. Use it when a class is not designed for
extension.</p>
""", []),
    (4, "Overriding Member Functions", """
<p>Derived classes can replace inherited behavior. Without <code>virtual</code>, a derived member
function merely <em>hides</em> the base version; with <code>virtual</code>, calls through base
pointers/references dispatch to the derived implementation at run time. This section covers the
<code>virtual</code> keyword, the syntax of overriding, what clients see, why you should always
write <code>override</code>, how virtual dispatch is implemented (vtables), and how to prevent
overriding.</p>
""", []),
    (5, "The virtual Keyword", """
<p>Declaring a member function <code>virtual</code> in the base class lets derived classes
<em>override</em> it: the version belonging to the object&rsquo;s actual run-time type is called
when the call goes through a base pointer or reference. The derived declaration may repeat
<code>virtual</code> (optional &mdash; overriding implies virtual), and any derived class may
override it further down the chain.</p>
""", []),
    (5, "Syntax for Overriding a Member Function", """
<p>An override must match the base declaration&rsquo;s name, parameter types, and
<code>const</code>-ness exactly (spelling <code>override</code> after the signature). The
<code>virtual</code> keyword is optional in the derived class. If the signatures merely overload
instead of match, you get a <em>new</em> function that hides the base version &mdash; the
<code>override</code> keyword turns that mistake into a compile-time error.</p>
""", []),
    (5, "A Client's View of Overridden Member Functions", """
<p>Through a <code>Base</code> reference or pointer bound to a <code>Derived</code> object,
virtual calls reach <code>Derived</code>&rsquo;s implementations; non-virtual calls reach
<code>Base</code>&rsquo;s. Calling on a <code>Base</code> object calls <code>Base</code>&rsquo;s
versions. Member functions that don&rsquo;t exist in <code>Base</code> can&rsquo;t be called
through a <code>Base</code> pointer &mdash; even if the underlying object has them &mdash; unless
you cast back down.</p>
""", []),
    (5, "The override Keyword", """
<p><code>override</code> is optional but strongly recommended: without it, a typo in the derived
signature (say <code>int</code> instead of <code>double</code>) silently creates a <em>new</em>
virtual function that hides the base one &mdash; calls through the base go to the base version.
With <code>override</code>, such a mismatch is a compilation error. This also protects you when
the base class evolves and derived overrides are forgotten.</p>
""", [('Warning', "<p>Always use the <code>override</code> keyword on member functions that are "
     "meant to be overriding member functions from a base class.</p>")]),
    (5, "The Truth about virtual", """
<p>Each class with virtual member functions gets a <strong>vtable</strong> of function pointers,
and every object carries a vptr to its class&rsquo;s vtable; calls through pointers/references
follow the vptr at run time (<em>dynamic</em> / <em>late binding</em>). Calls on an object
directly use <em>static</em> binding at compile time. The overhead is one indirection &mdash;
which is why C++ (unlike Java) does not make everything virtual: you pay only for what you use.
Critically, destructors should be <code>virtual</code> whenever a class is meant to be a base:
deleting a derived object through a base pointer without a virtual destructor calls only the base
destructor and leaks the rest (the book&rsquo;s <code>m_string</code> example). If you don&rsquo;t
need custom destruction, write <code>virtual ~Base() = default;</code>.</p>
""", []),
    (5, "Preventing Overriding", """
<p>Mark a member function <code>final</code> &mdash; <code>virtual void func() final;</code>
&mdash; and derived classes cannot override it. A whole <code>final</code> class prevents all
overriding (and inheritance).</p>
""", []),
    (3, "Inheritance For Reuse", """
<p>Inheritance&rsquo;s first big win is code reuse: extend an existing class instead of copying
it, and gain its behavior plus customizations. The section works through a third-party
<code>WeatherPrediction</code> class that needs adaptation to local requirements.</p>
""", []),
    (4, "The WeatherPrediction Class", """
<p>A compiled third-party library offers <code>WeatherPrediction</code> (module
<code>weather_prediction</code>) with virtual members for setting the current Fahrenheit
temperature and the Jupiter&ndash;Mars distance, predicting tomorrow&rsquo;s temperature and rain
chance, and showing results. It almost fits &mdash; but the client needs Celsius support and a
different output format. Since the members are <code>virtual</code> (the class expects
extension), a derived class can fix both gaps without touching the library.</p>
""", []),
    (4, "Adding Functionality in a Derived Class", """
<p><code>MyWeatherPrediction : public WeatherPrediction</code> adds Celsius conveniences
(<code>setCurrentTempCelsius()</code>, <code>getTomorrowTempCelsius()</code>) that convert to and
from the Fahrenheit-based API &mdash; pure addition, no changes to the parent.</p>
""", []),
    (4, "Replacing Functionality in a Derived Class", """
<p>For behavior that must change (the output format), the derived class <em>overrides</em> the
parent&rsquo;s <code>showResult()</code> while still being able to call the original with
<code>WeatherPrediction::showResult()</code> when useful. Overriding + explicit parent calls =
replace or extend any virtual behavior.</p>
""", []),
    (3, "Respect Your Parents", """
<p>Derived classes live in a contract with their parents: construction and destruction have
determined orders, virtual calls behave differently inside constructors/destructors, parent names
can be referred to (or hidden), and casts between levels have rules of their own.</p>
""", []),
    (4, "Parent Constructors", """
<p>Construction order: (1) the base constructor runs &mdash; the default one unless the
derived&rsquo;s ctor-initializer names a specific base constructor (<code>Derived() : Base { 7
}</code>); (2) data members are constructed in declaration order; (3) the derived constructor
body runs. The rules apply recursively down the chain.</p>
""", []),
    (4, "Parent Destructors", """
<p>Destruction is the exact reverse: the class&rsquo;s destructor body, then members in reverse
declaration order, then the parent destructor &mdash; recursively, the most-derived object is
dismantled first. With virtual destructors throughout, the book&rsquo;s
<code>Something</code>/<code>Base</code>/<code>Derived</code> trace prints
&ldquo;123321&rdquo;.</p>
""", []),
    (4, "virtual Member Function Calls within Constructors and Destructor", """
<p>During construction and destruction the object&rsquo;s dynamic type is the class whose
constructor/destructor is currently running: a virtual call in a base constructor always reaches
the <em>base</em> version, not the derived override. Design constructors and destructors so they
don&rsquo;t rely on derived-class behavior.</p>
""", []),
    (4, "Referring to Parent Names", """
<p>A derived class can explicitly name parent members when needed: fully qualified
(<code>WeatherPrediction::getTemperature()</code>), via <code>using
WeatherPrediction::getTemperature;</code> to unhide an overload set, via <code>__super::</code>
(Microsoft extension), or with <code>typedef</code> aliases for long names. Watch out for
<em>name hiding</em>: a derived member named like a base member (the book&rsquo;s
<code>Book</code>/<code>Paperback</code> <code>getHeight()</code> example, Figure 10.6) hides the
base version entirely &mdash; a <code>using Base::name;</code> declaration brings it back.</p>
""", []),
    (4, "Casting Up and Down", """
<p>Assigning a <code>Derived</code> to a <code>Base</code> object <em>slices</em> off the derived
part; assigning to a <code>Base*</code> or <code>Base&</code> does not &mdash; that&rsquo;s
<em>upcasting</em>, the correct way to treat derived objects as their base (prefer reference
parameters in APIs). <em>Downcasting</em> (base &rarr; derived) is discouraged: a plain
<code>static_cast&lt;Derived*&gt;(base)</code> is unchecked and a sign of bad design &mdash; use
<code>dynamic_cast</code> with a run-time check when you truly need it.</p>
""", [('Warning', "<p>When upcasting, use a pointer or reference to the base class to avoid "
     "slicing.</p>")]),
    (3, "Inheritance for Polymorphism", """
<p>The second, even more powerful use of inheritance: treat a family of related classes
uniformly through base-class pointers or references, and let each object behave according to its
actual type. The <code>SpreadsheetCell</code> example from Chapters 8&ndash;9 is rebuilt as a
polymorphic hierarchy.</p>
""", []),
    (4, "Return of the Spreadsheet", """
<p>The single <code>SpreadsheetCell</code> class mixing string and double handling screams for a
hierarchical makeover: cells can hold different formats but respond to the same interface
(<code>set()</code>, <code>getString()</code>), which polymorphism exploits.</p>
""", []),
    (4, "Designing the Polymorphic Spreadsheet Cell", """
<p>A naive design (Figure 10.7) has <code>DoubleSpreadsheetCell</code> inherit
<code>StringSpreadsheetCell</code> for reuse &mdash; but a double cell really is-nota string
cell; it would override everything. The right design (Figure 10.8) is a common abstract
<code>SpreadsheetCell</code> base with sibling <code>StringSpreadsheetCell</code> and
<code>DoubleSpreadsheetCell</code> classes, each responsible for its own format.</p>
""", []),
    (4, "The SpreadsheetCell Base Class", """
<p>The base class holds the shared interface of the hierarchy: virtual setters and getters
implemented differently by each format, and shared conversion helpers. Its first version still
has plain virtual functions; the next step turns it into a true abstract class.</p>
""", []),
    (5, "A First Attempt", """
<p>The first cut: an <code>export module spreadsheet_cell;</code> with a
<code>SpreadsheetCell</code> class whose <code>set()</code>/<code>getString()</code> are virtual
with default (value-based) implementations. Workable, but it allows creating meaningless
&ldquo;generic&rdquo; cells &mdash; fixed next.</p>
""", []),
    (5, "Pure virtual Member Functions and Abstract Base Classes", """
<p>Marking a virtual member function <code>= 0</code> makes it <em>pure virtual</em>: the class
becomes an <em>abstract base class</em> that cannot be instantiated
(<code>SpreadsheetCell cell; // Error!</code>) but can serve as a pointer/reference type. Every
concrete derived class must override all pure virtual functions; then objects are created as
<code>unique_ptr&lt;SpreadsheetCell&gt;</code> pointing to derived instances.</p>
""", []),
    (4, "The Individual Derived Classes", """
<p>Two concrete cells implement the abstract interface &mdash; one storing
<code>std::optional&lt;std::string&gt;</code>, one storing
<code>std::optional&lt;double&gt;</code> &mdash; each in its own module, each overriding
<code>set()</code> and <code>getString()</code> for its format.</p>
""", []),
    (5, "StringSpreadsheetCell Class Definition", """
<p>The string cell&rsquo;s module (<code>string_spreadsheet_cell</code>) exports
<code>StringSpreadsheetCell : public SpreadsheetCell</code> with an
<code>optional&lt;string&gt; m_value</code> and overrides for <code>set(string_view)</code> and
<code>getString()</code>.</p>
""", []),
    (5, "StringSpreadsheetCell Implementation", """
<p>Trivial: <code>set()</code> stores the string; <code>getString()</code> returns
<code>m_value.value_or("")</code> &mdash; the real value or the empty string when no value has
been stored.</p>
""", []),
    (5, "DoubleSpreadsheetCell Class Definition and Implementation", """
<p>The double cell adds <code>set(double)</code> and <code>getValue()</code> overloads and keeps
<code>optional&lt;double&gt; m_value</code>; the <code>string_view</code> overload parses via the
private static <code>stringToDouble()</code>, and <code>getString()</code> formats via
<code>doubleToString()</code> or returns "" when empty. Each class stays self-centered on its own
format &mdash; one payoff of the hierarchy.</p>
""", []),
    (4, "Leveraging Polymorphism", """
<p>Client code can now hold a <code>vector&lt;unique_ptr&lt;SpreadsheetCell&gt;&gt;</code> mixing
<code>StringSpreadsheetCell</code> and <code>DoubleSpreadsheetCell</code> objects and process all
of them uniformly: <code>set()</code>, <code>getString()</code>, even <code>operator+</code> on
cells &mdash; each call dispatches to the actual object&rsquo;s behavior at run time. The
heterogeneous vector is the canonical polymorphism demo.</p>
""", []),
    (4, "Future Considerations", """
<p>A production hierarchy would still need conversions between cell types: a <em>converting
(typed) constructor</em> taking a sibling class (<code>StringSpreadsheetCell(const
DoubleSpreadsheetCell&)</code>) lets cells convert to each other&rsquo;s formats &mdash; and
declaring any constructor means you must re-declare the default constructor yourself. Symmetric
<code>operator+</code> overloads for each concrete pair round out the design.</p>
""", []),
    (4, "Providing Implementations for Pure virtual Member Functions", """
<p>Pure virtual functions <em>can</em> have bodies (defined out of class as
<code>void Base::doSomething() { ... }</code>), callable only through an explicit qualified call
&mdash; useful for common default behavior that derived classes may invoke with
<code>Base::doSomething()</code> while still being forced to override the function.</p>
""", []),
    (3, "Multiple Inheritance", """
<p>A class may derive from more than one base: <code>class Baz : public Foo, public Bar</code>.
It can express &ldquo;is-a X and is-a Y&rdquo; &mdash; but real-world objects rarely map well to
that, so MI is mostly used for mixins and component-based designs, and it brings name ambiguity
and the diamond problem in its wake.</p>
""", []),
    (4, "Inheriting from Multiple Classes", """
<p>The syntax lists several parents (<code>class DogBird : public Dog, public Bird</code>); the
object contains both base subobjects and inherits both interfaces. The book&rsquo;s
<code>Dog</code>+<code>Bird</code>=<code>DogBird</code> example (Figure 10.9) demonstrates calls
to each parent&rsquo;s members.</p>
""", []),
    (4, "Naming Collisions and Ambiguous Base Classes", """
<p>Multiple inheritance brings two kinds of ambiguity: identically named members from unrelated
parents, and the same base class reached through two paths (the diamond). Both surface as
compile-time errors on unqualified calls &mdash; and both have fixes.</p>
""", []),
    (5, "Name Ambiguity", """
<p>When <code>Dog</code> and <code>Bird</code> both declare <code>eat()</code>, a
<code>DogBird</code> has two of them and an unqualified call is ambiguous. Fix: qualify
(<code>Dog::eat()</code>), pick explicitly with <code>dynamic_cast&lt;Dog&amp;&gt;(animal).eat()</code>,
or resolve in the derived class (override both, or a <code>using</code> declaration).</p>
""", []),
    (5, "Ambiguous Base Classes", """
<p>If both parents derive from <code>Animal</code> (Figure 10.10), a <code>DogBird</code>
contains <em>two</em> <code>Animal</code> subobjects and any <code>Animal</code> member call is
ambiguous. The quick fix is to make the shared parent an empty interface; the real fix is
<em>virtual</em> base classes.</p>
""", []),
    (5, "Uses for Multiple Inheritance", """
<p>Sensible uses: <strong>mixin classes</strong> (small classes that add behavior, discussed
fully in Chapter 32) and <strong>component-based designs</strong> (e.g. an airplane simulator
with separate engine/fuselage hierarchies). The book&rsquo;s <code>PowerSource</code> and
<code>Car</code> hierarchies (Figure 10.11) show two parallel hierarchies that a
<code>GasolineCar</code>/<code>ElectricalCar</code> combines.</p>
""", []),
    (3, "Interesting and Obscure Inheritance Issues", """
<p>The fine print every serious class designer needs: covariant return types, inheriting
constructors, the five odd cases when overriding, copy/move behavior in derived classes, RTTI,
non-public inheritance, and virtual base classes.</p>
""", []),
    (5, "Changing the Overridden Member Function's Return Type", """
<p>Normally override with the exact prototype. Exception: <em>covariant return types</em> &mdash;
if the base returns a pointer/reference to class <code>X</code>, the override may return a
pointer/reference to a descendant of <code>X</code>. The book&rsquo;s parallel
<code>PowerSource</code>/<code>Car</code> hierarchies make <code>GasolineCar::getFilledUpPowerSource()</code>
return a <code>GasolinePowerSource*</code> where the base returns <code>PowerSource*</code>.
Return by value with a different type does not compile.</p>
""", []),
    (5, "Adding Overloads of virtual Base Class Member Functions to Derived Classes", """
<p>Declaring <em>any</em> function with the same name in the derived class hides all base
overloads of that name &mdash; including virtual ones you meant to keep. A
<code>using Base::funcName;</code> declaration in the derived class re-exposes the whole base
overload set alongside the new overloads.</p>
""", []),
    (4, "Inherited Constructors", """
<p><code>using Base::Base;</code> in the derived class inherits the base constructors: derived
objects can be built exactly like base ones. The inherited constructors behave like
forwarders &mdash; they initialize the base subobject, then the derived class&rsquo;s default
member initializers take over; other derived constructors are unaffected.</p>
""", []),
    (5, "Hiding of Inherited Constructors", """
<p>Declaring <em>any</em> constructor in the derived class hides all inherited constructors of
the same signature; the <code>using</code> declaration brings them back selectively. Default,
copy, and move constructors are never inherited.</p>
""", []),
    (5, "Inherited Constructors and Multiple Inheritance", """
<p>With several bases, <code>using Base1::Base1; using Base2::Base2;</code> inherits both
sets &mdash; except same-signature collisions, which are dropped; those still need explicit
derived constructors that initialize both parents.</p>
""", []),
    (5, "Initialization of Data Members", """
<p>When an inherited constructor runs, base-class data members are initialized by the base
constructor; derived-class data members are <em>not</em> initialized by it &mdash; they get only
default member initializers (or indeterminate values without them). Initialize derived members
in your own constructors when it matters.</p>
""", []),
    (4, "Special Cases in Overriding Member Functions", """
<p>Five edge cases of overriding deserve special attention: <code>static</code>, overloaded,
<code>private</code>, default-argument, and differently-accessed base member functions. Each
changes how hiding, dispatching, and access checking behave.</p>
""", []),
    (5, "The Base Class Member Function Is static", """
<p>A <code>static</code> member function can be inherited and hidden but not truly overridden
(it has no <code>this</code>, so there is no dynamic dispatch): calls through the derived class
go to the derived <em>name</em>, calls through the base class to the base one &mdash; resolution
is by static type at compile time.</p>
""", []),
    (5, "The Base Class Member Function Is Overloaded", """
<p>Overriding <em>one</em> overload of a base name hides the rest &mdash; a derived
<code>someFunction()</code> hides every base <code>someFunction(int)</code>,
<code>(double)</code>&hellip; Add <code>using Base::someFunction;</code> to keep them all, then
override what you need.</p>
""", []),
    (5, "The Base Class Member Function Is private", """
<p>Derived classes cannot <em>call</em> private base members &mdash; but they can still
<em>override</em> them: overriding works on the interface, not on access. The book&rsquo;s
<code>Secret</code>/<code>Blabber</code> example shows a private virtual
<code>reallySecret()</code> overridden in the derived class and dispatched correctly through the
public non-virtual <code>dontTell()</code> wrapper (a flavor of the NVI &ldquo;non-virtual
interface&rdquo; idiom).</p>
""", []),
    (5, "The Base Class Member Function Has Default Arguments", """
<p>Default arguments are resolved statically (from the <em>static</em> type of the call), while
the function body is chosen dynamically. Mixing different defaults in overrides produces
surprises: calling through the base gives the base&rsquo;s defaults with the derived&rsquo;s body.
Keep defaults identical across a hierarchy.</p>
""", []),
    (5, "The Base Class Member Function Has a Different Access Specification", """
<p>Overriding may change the access level: a <code>public</code> base function can be overridden
as <code>private</code> in the derived class (and vice versa). The call is legal or not according
to the <em>static</em> type used &mdash; the derived class&rsquo;s access specifier only matters
when calling through the derived type.</p>
""", []),
    (4, "Copy Constructors and Assignment Operators in Derived Classes", """
<p>The compiler-generated copy constructor and copy assignment of a derived class call their
base counterparts automatically for the base subobject (member-wise for the rest). Once you write
your own, you must remember to invoke the base versions yourself: a derived copy constructor
initializes the base with <code>Base { src }</code> in its ctor-initializer, and a derived
<code>operator=</code> starts with <code>Base::operator=(rhs);</code>.</p>
""", []),
    (4, "Run-Time Type Facilities", """
<p>RTTI gives a run-time view of an object&rsquo;s type: <code>dynamic_cast()</code> (safe casts
in a hierarchy &mdash; requires virtual functions) and the <code>typeid</code> operator, yielding
an <code>std::type_info</code> reference whose <code>name()</code> returns the
compiler-dependent type name. The book&rsquo;s <code>Loggable</code> base class logs messages
tagged with <code>typeid(*this).name()</code> from a base member function. RTTI works only with
polymorphic (virtual) types and adds a little overhead.</p>
""", []),
    (4, "Non-public Inheritance", """
<p>A base can be listed <code>protected</code> or <code>private</code> (the default for
<code>class</code>; <code>struct</code> defaults to public). Then all inherited public and
protected members become protected (or private) inside the derived class &mdash; the
implementation is reused, but the is-a relationship is not exposed to clients. It is rarely
needed; prefer composition when in doubt.</p>
""", []),
    (4, "Virtual Base Classes", """
<p>To keep a single shared base in a diamond, make it a <em>virtual</em> base class
(<code>class Dog : public virtual Animal</code>): no matter how many paths lead to it, the
<code>Animal</code> subobject exists exactly once and calls are unambiguous. The most-derived
class is responsible for constructing the virtual base (its ctor-initializer wins; intermediate
initializations are ignored). Virtual base classes solve the shared-parent problem at the cost of
slightly more complex object layout.</p>
""", []),
    (3, "Casts", """
<p>C++ offers four named casts, each with a clear intent &mdash; plus old C-style casts that
combine them and hide mistakes. The right cast documents <em>why</em> the conversion is valid and
enforces it where possible.</p>
""", []),
    (4, "static_cast()", """
<p>The workhorse: any implicit conversion done explicitly (numeric, pointer up/down within a
hierarchy, explicit conversions via user-defined constructors). It checks what it can at compile
time (e.g. rejecting unrelated pointers) but does no run-time checks &mdash; downcasting with it
is on you. Also the cast to <code>void</code> to mark return values intentionally unused.</p>
""", []),
    (4, "reinterpret_cast()", """
<p>The dangerous one: reinterprets a bit pattern as another type &mdash; pointer-to-pointer
between unrelated types, pointer&harr;integer, function-pointer conversions. Implementation-
defined and often non-portable; reserve it for low-level system code where the meaning of the
bits is genuinely understood.</p>
""", []),
    (4, "dynamic_cast()", """
<p>The safe one: a run-time-checked cast inside an inheritance hierarchy (RTTI-based; the class
must be polymorphic &mdash; have virtual functions). Returns <code>nullptr</code> on failure for
pointers, throws <code>std::bad_cast</code> for references. Use it when you genuinely need to
navigate a hierarchy at run time.</p>
""", []),
    (4, "std::bit_cast()", """
<p>C++20&rsquo;s <code>std::bit_cast&lt;T&gt;(value)</code> reinterprets the <em>object
representation</em> of a trivially copyable value as another type &mdash; e.g. round-tripping a
<code>float</code> through an <code>unsigned int</code> &mdash; unlike
<code>reinterpret_cast</code>, it is safe, constexpr-friendly, and the right tool for binary I/O
of trivially copyable types.</p>
""", []),
    (4, "Summary of Casts", """
<p>Pick the cast by situation &mdash; const-ness, language/user conversions, object reinterpreting,
hierarchy navigation, or raw bit tricks:</p>
""", [('Note', """
<table class="booktable">
<tr><th>Situation</th><th>Cast</th></tr>
<tr><td>Remove const-ness</td><td><code>const_cast()</code></td></tr>
<tr><td>Explicit cast supported by the language (for example, int to double, int to bool)</td>
<td><code>static_cast()</code></td></tr>
<tr><td>Explicit cast supported by user-defined constructors or conversions</td>
<td><code>static_cast()</code></td></tr>
<tr><td>Object of one class to object of another (unrelated) class</td>
<td><code>bit_cast()</code></td></tr>
<tr><td>Pointer-to-object of one class to pointer-to-object of another class in the same
inheritance hierarchy</td><td><code>dynamic_cast()</code> recommended, or
<code>static_cast()</code></td></tr>
<tr><td>Reference-to-object of one class to reference-to-object of another class in the same
inheritance hierarchy</td><td><code>dynamic_cast()</code> recommended, or
<code>static_cast()</code></td></tr>
<tr><td>Pointer-to-type to unrelated pointer-to-type</td><td><code>reinterpret_cast()</code></td>
</tr>
<tr><td>Reference-to-type to unrelated reference-to-type</td>
<td><code>reinterpret_cast()</code></td></tr>
<tr><td>Pointer-to-function to pointer-to-function</td><td><code>reinterpret_cast()</code></td>
</tr>
</table>
""")]),
    (3, "Summary", """
<p>This chapter covered inheritance in depth: its many applications &mdash; code reuse via
extension, polymorphism via abstract hierarchies with virtual dispatch &mdash; and its abuses,
like poorly designed multiple inheritance. Along the way came the cases needing special
attention: construction/destruction order, virtual destructors, <code>override</code> discipline,
name hiding, inherited constructors, covariant returns, RTTI, and virtual base classes. With
these tools, inheritance becomes a workhorse of object-oriented design.</p>
""", []),
    (3, "Exercises", """
<p>Four exercises extend the <code>Person</code> hierarchy from Chapter 9: (1) add an
<code>Employee</code> class (plus <code>Manager</code> and <code>Director</code>) with an employee
ID, all exported from an <code>HR</code> namespace via <code>export namespace HR { /* ... */
}</code>; (2) add a <code>toString()</code> override at each level that delegates part of the work
to its parent; (3) practice polymorphism with a heterogeneous <code>vector</code> of
persons/employees/managers/directors processed in one range-based loop; (4) design promotion
support (employee &rarr; manager &rarr; director) for the hierarchy.</p>
""", []),
]

FIGURES = {
    "Extending Classes": [
        ("work/ch10/images/figure_10_1.png",
         "Figure 10.1: The simple relationship between Derived and Base — Derived inherits "
         "from Base."),
        ("work/ch10/images/figure_10_2.png",
         "Figure 10.2: A chain of classes — a third class can inherit from Derived, forming "
         "Base <- Derived <- Third."),
        ("work/ch10/images/figure_10_3.png",
         "Figure 10.3: Sibling derived classes — additional classes can inherit from Base "
         "alongside Derived."),
        ("work/ch10/images/figure_10_4.png",
         "Figure 10.4: A derived object contains an instance of the base class as a subobject."),
    ],
    "The Truth about virtual": [
        ("work/ch10/images/figure_10_5.png",
         "Figure 10.5: High-level view of the vtables of a myBase and a myDerived instance — "
         "each object's vptr points to its class's table of virtual function pointers; "
         "non-virtual functions have no entries."),
    ],
    "Referring to Parent Names": [
        ("work/ch10/images/figure_10_6.png",
         "Figure 10.6: A class hierarchy of book types used to study name hiding of "
         "getHeight() between Book and its derived classes."),
    ],
    "Designing the Polymorphic Spreadsheet Cell": [
        ("work/ch10/images/figure_10_7.png",
         "Figure 10.7: A reuse-oriented design where DoubleSpreadsheetCell derives from "
         "StringSpreadsheetCell — which forces the derived class to override nearly "
         "everything."),
        ("work/ch10/images/figure_10_8.png",
         "Figure 10.8: The polymorphic design — an abstract SpreadsheetCell base class with "
         "sibling StringSpreadsheetCell and DoubleSpreadsheetCell classes."),
    ],
    "Inheriting from Multiple Classes": [
        ("work/ch10/images/figure_10_9.png",
         "Figure 10.9: The Dog and Bird classes used to demonstrate multiple inheritance "
         "(DogBird is-a Dog and is-a Bird)."),
    ],
    "Ambiguous Base Classes": [
        ("work/ch10/images/figure_10_10.png",
         "Figure 10.10: The Animal class as a common parent of Dog and Bird — the diamond "
         "that gives DogBird two Animal subobjects."),
    ],
    "Uses for Multiple Inheritance": [
        ("work/ch10/images/figure_10_11.png",
         "Figure 10.11: Two parallel class hierarchies — PowerSource (GasolinePowerSource, "
         "ElectricalPowerSource) and Car (GasolineCar, ElectricalCar)."),
    ],
    "Virtual Base Classes": [
        ("work/ch10/images/figure_10_12.png",
         "Figure 10.12: The ambiguous base class problem again — without virtual base "
         "classes, DogBird contains two separate Animal subobjects."),
    ],
}
