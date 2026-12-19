#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 32 content: Incorporating Design Techniques and Frameworks."""

CHAPTER = 32
TITLE = "Incorporating Design Techniques and Frameworks"
PAGES = "1207\u20131230"

INTRO = """\n<p>A design technique is a general-purpose approach to solve a common problem &mdash;
sometimes a language feature used to overcome an annoying deficiency, sometimes a piece of
code reused across programs. <b>Design techniques</b> are C++ idioms that aren't necessarily
built into the language but are nonetheless frequently used. This chapter first reviews the
language features you use constantly but might have forgotten the syntax for &mdash; writing
classes, deriving, lambdas, the copy-and-swap idiom, exceptions, class templates, constraints,
and file I/O. It then covers higher-level techniques that build on those features &mdash;
Resource Acquisition Is Initialization, double dispatch, and mixin classes &mdash; and
concludes with an introduction to object-oriented frameworks, which greatly ease the
development of large applications.</p>"""

SECTIONS = [
    (3, "Introduction", INTRO, []),
    (3, "\u201cI Can Never Remember How To. . .\u201d",
     """\n<p>The C++ standard specification is more than 2,000 pages long &mdash; it is
impossible to memorize it all, and even C++ experts need to look things up sometimes. This
section presents examples of coding techniques used in almost all C++ programs: when you
remember the concept but forgot the syntax, turn here for a refresher.</p>""", []),
    (4, ". . .Write a Class",
     """\n<p>Starting from scratch: a <code>Simple</code> class in a module interface file
&mdash; constructor, defaulted virtual destructor, deleted copy operations, defaulted move
operations, public/protected/private members, a constant, and a static inline data member.</p>
<p><b>NOTE</b> This class definition shows some things that are possible but not recommended:
the public data member, for example. If your class is meant to be a base class, make at least
your destructor virtual; if you don't need code inside it, explicitly default it. Otherwise,
mark the class <code>final</code> and keep the destructor non-virtual.</p>""", []),
    (4, ". . .Derive from an Existing Class",
     """\n<p>To derive from an existing class, declare a new class that is an extension of
another: <code>DerivedSimple</code> derives from <code>Simple</code> in a
<code>derived_simple</code> module &mdash; with an initializing constructor, an overridden
member function that can call the base-class implementation explicitly, and a new virtual
member function.</p>""", []),
    (4, ". . .Write a Lambda Expression",
     """\n<p>Small anonymous inline functions, especially powerful with Standard Library
algorithms. The example uses <code>ranges::count_if()</code> with a lambda that captures
<code>callCount</code> by reference to count the even values in a vector &mdash; while
counting how often the lambda runs. Chapter 19 covers lambdas in detail.</p>""", []),
    (4, ". . .Use the Copy-and-Swap Idiom",
     """\n<p>Discussed in detail in Chapter 9: an idiom to implement a possibly throwing
operation with a <i>strong exception-safety guarantee</i> &mdash; all-or-nothing. Create a
copy of the object, modify that copy (possibly throwing), and finally swap it with the
original using a non-throwing <code>swap()</code>. A copy assignment operator is the classic
use: make a local copy of the source, then swap. The class declares a copy constructor, a
copy assignment operator, and a <code>noexcept</code> <code>swap()</code> member function
plus a standalone <code>noexcept swap()</code> &mdash; the implementation delegates through
<code>swap()</code>.</p>""", []),
    (4, ". . .Throw and Catch Exceptions",
     """\n<p>A syntax refresher using the built-in <code>std::runtime_error</code> (in larger
programs you'll write your own exception classes): <code>throwIf()</code> throws when asked,
and <code>main()</code> wraps calls in <code>try</code>/<code>catch (const
runtime_error&amp;)</code>, printing <code>e.what()</code> on the error stream.</p>""", []),
    (4, ". . .Write a Class Template",
     """\n<p><code>SimpleWrapper&lt;T&gt;</code> wraps a reference to a <code>T</code>;
clients use CTAD (<code>SimpleWrapper intWrapper { i };</code>) or the explicit form
(<code>SimpleWrapper&lt;int&gt;</code>). Wrapping an integer and a string shows the wrapped
values change with the referred object. Chapter 12 and Chapter 26 discuss templates.</p>""", []),
    (4, ". . .Constrain Template Parameters",
     """\n<p>With concepts, you can put constraints on the template parameters of class and
function templates: <code>requires (std::floating_point&lt;T&gt; ||
std::integral&lt;T&gt;)</code> restricts <code>SimpleWrapper</code> to floating-point or
integral types &mdash; any other type is a compilation error.</p>""", []),
    (4, ". . .Write to a File",
     """\n<p>Open an <code>ofstream</code>, check <code>fail()</code>, write, close; then
reopen with <code>ios_base::app</code> to append &mdash; again checking for failure before
writing.</p>""", []),
    (4, ". . .Read from a File",
     """\n<p>Open an <code>ifstream</code>, check <code>fail()</code>, then read tokens with
<code>while (inputFile &gt;&gt; nextToken)</code>. To read an entire text file in one call,
use <code>getline(inputFile, fileContents, '\\0')</code> (not for binary files &mdash; they
may contain <code>\\0</code> characters), or build the string from
<code>istreambuf_iterator</code>s (Chapter 17).</p>""", []),
    (3, "There Must Be a Better Way",
     """\n<p>As you read this, thousands of C++ programmers are solving problems that have
already been solved &mdash; someone in San Jose is reinventing a reference-counting smart
pointer; a programmer on a Mediterranean island is designing a hierarchy that could benefit
immensely from mixin classes. As a professional, spend less time reinventing the wheel and
more time adapting reusable concepts. This section gives general-purpose approaches you can
apply directly or customize.</p>""", []),
    (4, "Resource Acquisition Is Initialization",
     """\n<p><b>RAII</b> acquires ownership of a resource in the constructor and
automatically frees it in the destructor &mdash; both at deterministic points in time. The
<code>File</code> class wraps a C-style <code>std::FILE*</code>: it closes the file when the
instance goes out of scope and provides <code>get()</code>, <code>release()</code>, and
<code>reset()</code> like <code>std::unique_ptr</code>; copy operations are deleted, moves
are allowed via <code>std::exchange</code>.</p>
<p><b>The unnamed-instance pitfall.</b> <code>File myFile { std::fopen(...) };</code> is
correct &mdash; but <code>File { std::fopen(...) };</code> silently creates a temporary that
is destroyed at the end of the statement, with no compiler warning. Mark RAII constructors
<code>[[nodiscard]]</code> to get one. <code>std::unique_lock</code> shows the same trap
&mdash; the unnamed <code>unique_lock&lt;mutex&gt;(m_mutex);</code> declares a <i>variable</i>
<code>m_mutex</code> (hiding the member; MSVC warns C4458), while
<code>unique_lock&lt;mutex&gt; { m_mutex };</code> locks and immediately unlocks; and the
typo'd <code>unique_lock&lt;mutex&gt;(m);</code> just default-constructs a useless lock.</p>
<p><b>WARNING</b> Make sure you always name your RAII instances! Additionally, I recommend
not to include a default constructor in an RAII class. That avoids some of the issues
discussed here.</p>""", []),
    (4, "Double Dispatch",
     """\n<p>Double dispatch adds an extra dimension to polymorphism. Ordinary polymorphism
dispatches on the run-time type of <i>one</i> object (<code>move()</code> differs per
animal). Sometimes a member function must behave according to the run-time types of
<i>two</i> objects &mdash; does this animal eat that one? The answer depends on both the
eater and the eaten. The naive approach is <code>eats()</code> with cascading
<code>typeid</code> checks; the refinement overloads <code>eats()</code> for every derived
type &mdash; but that is polymorphic in only one direction: with an <code>Animal&amp;</code>
argument the compiler cannot pick an overload.</p>
<p>The key: determine the result from a member function call <i>on the argument</i>. Add
<code>eatenBy()</code> to <code>Animal</code>; <code>Bear::eats()</code> simply calls
<code>prey.eatenBy(*this)</code>. Polymorphism then occurs twice: first on the eater
(picking <code>Bear::eats()</code>), then on the prey (picking its <code>eatenBy()</code>
overload) &mdash; and since the compile-time type of <code>*this</code> is known, the
correct overload of <code>eatenBy()</code> is selected statically. The class definitions
need forward declarations because the base class refers to the derived classes.</p>""", []),
    (4, "Mixin Classes",
     """\n<p>Mixins answer &ldquo;what <i>else</i> is this class able to do?&rdquo; &mdash;
Clickable, Drawable, Printable, Lovable: functionality you can add to a class without
committing to a full is-a relationship. C++ offers several implementation techniques: using
multiple inheritance, using class templates, using CRTP, and using CRTP with C++23
&ldquo;deducing this.&rdquo; Mixins shine when classes are organized on one axis but share
similarities on another &mdash; a war-simulation grid where <code>Castle</code> is
stationary while <code>Knight</code> and <code>FloatingCastle</code> move: the hierarchy
follows attack/defense capability (Figure 32.1), but mobility cuts across it.</p>""", []),
    (4, "Using Multiple Inheritance",
     """\n<p>Design, implement, and use a mixin class with plain multiple inheritance.</p>""", []),
    (4, "Designing a Mixin Class",
     """\n<p>Mixin classes contain actual reusable code implementing one well-defined piece of
functionality (e.g., a <code>Playable</code> mixin holding the sound-driver code for media
objects). When designing one, decide whether the behavior belongs in the hierarchy: if
<i>all</i> media classes are playable, the base class should derive from
<code>Playable</code>; if only some &mdash; scattered across the hierarchy &mdash; a mixin
makes sense. Reorganizing the war-simulation hierarchy by mobility (Figure 32.2) would
distort the design; deriving the movers from a <code>Movable</code> mixin in addition to
their parent (Figure 32.3) preserves both axes.</p>""", []),
    (4, "Implementing a Mixin Class",
     """\n<p>Writing a mixin is no different from writing a normal class &mdash; usually
simpler. The <code>Movable</code> mixin implements moving an item on the grid and provides
the type that lets you hold an array of all movable items without knowing their concrete
classes.</p>""", []),
    (4, "Using a Mixin Class",
     """\n<p>Usage is syntactically just multiple inheritance: derive from your parent in the
main hierarchy <i>and</i> from the mixin &mdash; <code>class FloatingCastle : public
Castle, public Movable</code> &mdash; keeping the class at its logical place in the
hierarchy while sharing commonality with objects elsewhere.</p>""", []),
    (4, "Using Class Templates",
     """\n<p>A second option: make the mixin itself a class template that derives from its
type parameter &mdash; <code>SelfDrivable&lt;T&gt; : public T</code> adds
<code>drive()</code> (calling <code>setSpeed()</code>) to any class it wraps:
<code>SelfDrivable&lt;Car&gt;</code> and <code>SelfDrivable&lt;Truck&gt;</code> become
self-drivable without modifying <code>Car</code> or <code>Truck</code> at all (the Chapter 6
example, revisited).</p>""", []),
    (4, "Using CRTP",
     """\n<p>The curiously recurring template pattern: the mixin is a class template taking
the <i>derived</i> type as its parameter and not inheriting from anything. The
implementation needs a <code>static_cast&lt;Derived&amp;&gt;(*this)</code> to reach the
derived class; concrete classes pass their own type &mdash; <code>class Car : public
SelfDrivable&lt;Car&gt;</code> &mdash; and use the mixin through the base.</p>""", []),
    (4, "Using CRTP and Deducing this",
     """\n<p>With C++23's &ldquo;deducing this,&rdquo; <code>SelfDrivable::drive()</code>
takes an explicit object parameter &mdash; <code>void drive(this auto&amp; self)</code>
&mdash; so the mixin no longer needs to be a class template at all: <code>drive()</code>
becomes a member function template, the cast disappears, and <code>Car</code> and
<code>Truck</code> simply derive from <code>SelfDrivable</code>.</p>""", []),
    (3, "Object-Oriented Frameworks",
     """\n<p>When graphical operating systems arrived in the 1980s, GUI programming meant
manipulating complex data structures and passing them to OS functions. As OOP grew,
programmers sought to apply it to GUI development &mdash; the result is the
<b>object-oriented framework</b>: a set of classes used collectively to provide an
object-oriented interface to underlying functionality. Usually this means large class
libraries for general application development, but a framework can be any size &mdash; even
a suite of classes providing database functionality for your application.</p>
<p><b>C++23</b> note: some frameworks now expose module-based interfaces.</p>""", []),
    (4, "Working with Frameworks",
     """\n<p>A framework's defining characteristic is that it provides its own techniques and
patterns &mdash; and its own mental model, which takes learning. Before working with a large
framework such as the Microsoft Foundation Classes (MFC), understand its view of the world.
A framework may also impose its own data types (MFC's <code>CString</code> instead of
<code>std::string</code>) &mdash; you need not convert your whole code base; convert at the
boundaries between your code and the framework.</p>""", []),
    (4, "The Model-View-Controller Paradigm",
     """\n<p>One common framework paradigm is <b>model-view-controller (MVC)</b>: many
applications deal with a set of data, one or more views on it, and manipulation of it. The
<b>model</b> is the data &mdash; in a race-car simulator, the current speed and damage
level, typically a class with getters and setters. A <b>view</b> is one visualization of the
model &mdash; a graphical view of the car, a damage-over-time graph &mdash; several views
can operate on the same data, keeping display separate from data so you can add views
easily. The <b>controller</b> changes the model in response to events (the driver hits a
barrier: bump the damage, reduce the speed) and can manipulate views too (scrolling a
scrollbar). The three interact in a feedback loop (Figure 32.4): actions flow to the
controller, which adjusts the model and/or views; model changes notify the views to update.
MVC has spread to web applications and spawned variants: MVP, MVA, MVVM, and so on.</p>""", []),
    (3, "Summary",
     """\n<p>This chapter surveyed the common techniques professional C++ programmers use
consistently: syntax refresher panels for everyday constructs, then RAII, double dispatch,
and mixin classes &mdash; and an introduction to object-oriented frameworks and the MVC
paradigm. As you advance, you will build your own collection of reusable classes and
libraries; discovering design techniques opens the door to developing and using
<i>patterns</i>, higher-level reusable constructs &mdash; covered next in Chapter 33,
&ldquo;Applying Design Patterns.&rdquo;</p>""", []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but
if stuck, first reread parts of this chapter to try to find an answer yourself.</p>
<p><b>Exercise 32-1</b> &mdash; Write an RAII class template <code>Pointer&lt;T&gt;</code>
that stores a pointer to a <code>T</code> and automatically deletes the memory when the
instance goes out of scope. Provide <code>reset()</code> and <code>release()</code> member
functions and an overloaded <code>operator*</code>.</p>
<p><b>Exercise 32-2</b> &mdash; Modify your class template so that it throws an exception if
the argument given to the constructor is <code>nullptr</code>.</p>
<p><b>Exercise 32-3</b> &mdash; Take your solution from Exercise 32-2 and add a member
function template <code>assign()</code> with a template type parameter <code>E</code>. The
function should accept an argument of type <code>E</code> and assign this argument to the
data to which the wrapped pointer is pointing. Add a constraint to make sure <code>E</code>
is in fact assignable to an lvalue of <code>T</code>.</p>
<p><b>Exercise 32-4</b> &mdash; Write a lambda expression returning the sum of two arguments
of the same type &mdash; working for integral types, floating-point types, and even
<code>std::string</code>s. Try it with 11 and 22, 1.1 and 2.2, and &ldquo;Hello &rdquo; and
&ldquo;world!&rdquo;.</p>""", []),
]

FIGURES = {
    "Mixin Classes": [
        ("work/ch32/images/fig32_1_item_hierarchy.png",
         "FIGURE 32.1: The Item hierarchy of the war-simulation game organized by attack and "
         "defense capabilities: Defender (Barrier, Castle &rarr; FloatingCastle) and Attacker "
         "(Knight &rarr; SuperKnight, Turret)."),
    ],
    "Designing a Mixin Class": [
        ("work/ch32/images/fig32_2_multiple_inheritance.png",
         "FIGURE 32.2: Reorganizing the hierarchy by mobility (NonMover vs Mover) distorts "
         "the original attack/defense design."),
        ("work/ch32/images/fig32_3_movable_mixin.png",
         "FIGURE 32.3: The best of both axes: FloatingCastle and SuperKnight additionally "
         "derive from the shaded Movable mixin class."),
    ],
    "The Model-View-Controller Paradigm": [
        ("work/ch32/images/fig32_4_mvc.png",
         "FIGURE 32.4: The MVC feedback loop: the user uses the controller, which "
         "manipulates the model and the view; the model updates the view; the view displays "
         "to the user."),
    ],
}
