# -*- coding: utf-8 -*-
"""Summary content for Chapter 6 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 6, &ldquo;Designing for Reuse&rdquo;</strong>
(pages 249&ndash;270) &mdash; the second half of the reuse theme: not <em>consuming</em> libraries
(Chapter 4) but <em>writing</em> code that you and others can reuse. Reusable code has two goals:
be <strong>general purpose</strong> and be <strong>easy to use</strong>. The chapter covers the reuse
philosophy, abstraction, strategies for structuring code (cohesion, templates, safeguards,
extensibility), six strategies for usable interfaces, reconciling generality with ease of use, and
the <strong>SOLID</strong> principles. It closes Part II on design themes.</p>
<ul class="chapter-bullets">
<li>The reuse philosophy: why you should design code for reuse</li>
<li>How to design reusable code</li>
<li>How to use abstraction</li>
<li>Strategies for structuring your code for reuse</li>
<li>Six strategies for designing usable interfaces</li>
<li>How to reconcile generality with ease of use</li>
<li>The SOLID principles</li>
</ul>
"""

SECTIONS = [
    (3, "The Reuse Philosophy", """
<p>Design code that you <em>and others</em> can reuse &mdash; not just libraries, but any class,
subsystem, or component. Mottos: <strong>&ldquo;Write once, use often,&rdquo;</strong> avoid code
duplication, <strong>DRY &mdash; Don&rsquo;t Repeat Yourself</strong>. Why: code is rarely used in
only one program; designing for reuse saves time and money; co-workers (&ldquo;cooperative
coding&rdquo;) depend on your components; duplication turns bug fixes into a maintenance nightmare
(every copy must be fixed &mdash; if you copy-paste, at least extract a helper); and <em>you</em> are
the primary beneficiary &mdash; experienced programmers never throw away code and grow personal
libraries.</p>""",
     [("WARNING", "When you design or write code as an employee of a company, the company, not you, "
                  "generally owns the intellectual property rights. It is often illegal to retain "
                  "copies of your designs or code when you terminate your employment with the "
                  "company. The same is also true when you are self-employed and working for "
                  "clients.")]),

    (3, "How to Design Reusable Code", """
<p>Two main goals: (1) <strong>general enough</strong> for slightly different purposes or domains
&mdash; application-specific details kill reuse; (2) <strong>easy to use</strong> &mdash; no
significant time to understand the interface. Delivery matters too: source, static libraries, or
dynamic (.dll/.so) &mdash; each imposes constraints. Terminology: a <em>client</em> is a programmer
using your interfaces (not an end user); <em>client code</em> is code written against them. And the
most important strategy is next: abstraction.</p>""",
     [("NOTE", "This chapter uses the term client to refer to a programmer who uses your interfaces. "
               "Don't confuse clients with users who run your programs.")]),

    (4, "Use Abstraction", """
<p>Separate interface from implementation &mdash; the TV analogy from Chapter 4. In OOP, the public
member functions form the interface (and only functions: never expose properties directly; use
getters/setters). Everyone wins: clients use functionality without understanding internals; you can
change the implementation without changing the interface (with dynamic linking, clients may not even
rebuild); and the interface specifies exactly which interactions are supported, preventing unintended
uses. Sometimes a <em>handle</em> &mdash; an opaque token carrying state between calls, like
OpenGL&rsquo;s &mdash; must flow between interface calls.</p>""",
     [("WARNING", "When designing your interface, do not expose implementation details to your "
                  "clients.")]),

    (4, "Structure Your Code for Optimal Reuse", """
<p>Four structuring strategies: keep concepts separate (high cohesion), use templates for generic
structures and algorithms, provide checks and safeguards, and design for extensibility.</p>""", []),

    (5, "Avoid Combining Unrelated or Logically Separate Concepts", """
<p>Keep each component focused &mdash; <strong>high cohesion</strong>, a.k.a. the <strong>single
responsibility principle (SRP)</strong>: don&rsquo;t bolt a random number generator onto an XML
parser. Programs are reused piecewise, so split logically separate functionality into distinct,
well-defined components (a <code>Car</code> <em>has-a</em> <code>Engine</code> &mdash; engines get
swapped between cars). Related run-in strategies: <strong>divide into logical subsystems</strong>
(low coupling &mdash; keep networking and GUI in separate subsystems of a networked game so each can
be reused alone), <strong>use aggregation</strong> (<code>FamilyTree</code> has-a <code>Tree</code>,
rather than embedding tree code), and <strong>eliminate user-interface dependencies</strong> (a data
library must not print, read <code>cin</code>, or pop message boxes &mdash; that&rsquo;s client
code&rsquo;s job; use MVC: model in the library, view/controller in the client). The chapter&rsquo;s
self-driving-car example shows the separation: keep self-driving in a derived
<code>SelfDrivingCar</code> so base <code>Car</code> users don&rsquo;t pay for vision/LIDAR
(Figure&nbsp;6.1). With trucks and cars each possibly self-driving (Figure&nbsp;6.2), a linear
hierarchy fails &mdash; make <code>SelfDrivable</code> a <strong>mixin class template</strong>
(<code>SelfDrivable&lt;Car&gt;</code>, <code>SelfDrivable&lt;Truck&gt;</code>). Four classes, but
clear separation is worth it. Apply cohesion at every level &mdash; even single member functions
shouldn&rsquo;t mix unrelated work or mutation with inspection.</p>""", []),

    (5, "Use Templates for Generic Data Structures and Algorithms", """
<p>Templates make the type a parameter: write the array/tree/algorithm once for <em>any</em> type
(<code>std::vector&lt;int&gt;</code> vs <code>std::vector&lt;double&gt;</code>). Don&rsquo;t write a
balanced tree that stores only books &mdash; make it generic (this underlies the Standard Library).
But generic code costs more design and testing; for a single narrow use case, a simple non-generic
implementation may be the better start. <strong>Why templates beat other techniques:</strong>
<code>void*</code> storage (the old C way) is not type safe &mdash; the cast-back is unchecked and
disastrous; <code>std::any</code> (C++17) wraps anything but keeps the type, staying safe;
polymorphism-based containers (Java&rsquo;s old <code>Object</code> containers) need remembering and
down-casting. Templates are type safe (one type per instantiation; wrong code won&rsquo;t compile),
generate highly optimized per-instantiation code, and can avoid free-store allocations. NOTE:
templates are ideal for generic programming. <strong>Problems:</strong> confusing syntax, and
homogeneous structures only &mdash; one tree can&rsquo;t mix <code>int</code>s and
<code>Process</code>es (the price of type safety).</p>""",
     [("NOTE", "Templates are ideal for generic programming. They are type safe and result in highly "
               "optimized code for each instantiation of the template.")]),

    (5, "Provide Appropriate Checks and Safeguards", """
<p>Make code safe for use cases beyond the one at hand &mdash; a healthy mix of two styles.
<strong>Design-by-contract</strong>: document preconditions (what the client must satisfy),
postconditions (what the function guarantees afterwards), and invariants (what holds throughout).
The Standard Library does this: <code>vector</code>&rsquo;s array notation performs no bounds
checking &mdash; valid indices are the client&rsquo;s precondition, for performance. The opposite
style: <strong>be as safe as possible</strong> &mdash; validate inputs (check that random-seed
range!), and offer checked alternatives like <code>at()</code>, which throws on bad indices; let
clients choose. The accountant analogy: you hire an accountant not just to fill forms but for the
sanity checks (missing property tax? $12,000 mortgage interest on $15,000 income?). Report errors
via error codes, <code>false</code>/<code>nullptr</code>, <code>std::optional</code>, or exceptions
(Chapter 14).</p>""", []),

    (5, "Design for Extensibility", """
<p>The <strong>open/closed principle (OCP)</strong>: classes should be extensible by derivation but
closed for modification. The drawing-app example: <code>Renderer::render(vector&lt;Square&gt;)</code>
forces you to edit <code>render()</code> when circles arrive &mdash; not closed for modification.
Redesign with an abstract <code>Shape</code> (<code>virtual void render() = 0</code>) and a renderer
over <code>vector&lt;Shape*&gt;</code>: new shapes are new derived classes; <code>Renderer</code>
never changes. The listings below show the before/after designs.</p>""", []),

    (4, "Design Usable Interfaces", """
<p>Even a beautiful implementation fails with a wretched interface &mdash; and every component needs
a good one, not just public libraries. Access control: <code>public</code> (anyone),
<code>protected</code> (class + derived classes), <code>private</code> (class only) &mdash; at the
<em>class</em> level, so a member function may touch private members of other objects of the same
class. Exposed-interface design is a process: decide what to make public to make the code easy to
use &mdash; and sometimes more general too.</p>""", []),

    (5, "Consider the Audience", """
<p>Who is the interface for? Yourself (freedom to iterate &mdash; but roles change), internal team
members (it&rsquo;s a contract: find out what the team needs &mdash; versioning? data types?),
or external customers (involve them in specifying it; use their terminology; drop inside jokes and
codenames). Interfaces agreed up front earn groans when changed later. Bigger audience &rarr; more
design investment &mdash; <strong>Hyrum&rsquo;s law</strong>: with enough users, every observable
behavior gets depended on (hyrumslaw.com).</p>""", []),

    (5, "Consider the Purpose", """
<p>Purpose shapes design. <strong>API</strong>: an externally visible extension/usage mechanism
&mdash; closer to set-in-stone law than contract; plan and discuss it with customers first. Main
trade-off: ease of use vs flexibility; adage: <em>&ldquo;A good API makes the common case easy and
the advanced/unlikely case possible&rdquo;</em> &mdash; gradual learning curve, rare-case complexity
acceptable. <strong>Utility class/library</strong> (e.g. logging): expose most functionality without
leaking implementation; think about the full use-case set. <strong>Subsystem interface</strong> (e.g.
database access): interface/implementation separation is paramount &mdash; for <em>mockability</em>
(fake DB in tests), <em>flexibility</em> (MySQL vs SQL Server implementations, even switching at run
time), and parallel work (others code against the interface before it&rsquo;s implemented).
<strong>Component interface</strong>: your everyday small classes &mdash; main pitfall is gradual
unruly growth; keep only what serves the class&rsquo;s purpose.</p>""", []),

    (5, "Design Interfaces That Are Easy to Use", """
<p>As simple and intuitive as the functionality allows &mdash; <strong>KISS</strong> (keep it
simple, stupid). Four strategies:</p>
<ul class="chapter-bullets">
<li><strong>Follow familiar ways of doing things.</strong> The steering wheel beats the joystick:
standard interfaces sell. Innovate in the <em>implementation</em> (electric engines sell
<em>because</em> the interface is unchanged). In C++ terms: use constructors/destructors for
init/cleanup &mdash; don&rsquo;t invent <code>initialize()</code>/<code>cleanup()</code> calls. And
use <strong>operator overloading</strong> so classes feel like built-ins: <code>f1 + f2</code> beats
<code>f1.add(f2)</code> (listings below) &mdash; but don&rsquo;t abuse it (<code>+</code> must not
subtract; <code>string + string</code> concatenating is intuitive).</li>
<li><strong>Don&rsquo;t omit required functionality.</strong> Leave room for expansion (plug-in
architectures) if locked in for years &mdash; but avoid <em>speculative generality</em> too. Include
interfaces for all behaviors clients need (a <code>Fraction</code> without numerator/denominator
accessors? A car without a speedometer?) &mdash; anticipate uses (a game board capped at one piece
per square rules out backgammon). And do the work clients shouldn&rsquo;t: don&rsquo;t make them pass
your temp-file path or stitch together half-computed random numbers.</li>
<li><strong>Present uncluttered interfaces.</strong> The opposite extreme &mdash; <em>fat
interfaces</em> that do everything but explain nothing (an airplane cockpit in a car). Keep clean
and simple; split into several smaller interfaces or put a <strong>façade</strong> over the fat one
(basic driving vs engine tuning). Smaller libraries are easier to maintain. It&rsquo;s subjective
&mdash; and clients will tell you when you get it wrong.</li>
<li><strong>Provide documentation.</strong> Both comments in the interfaces themselves (never hand
out a &ldquo;naked&rdquo; header &mdash; the most important form) and external docs (man pages, IDE
docs); tools can generate the latter from the former (Chapter 3).</li>
</ul>
<p>NOTE: always think about your interfaces from the perspective of someone using them.</p>""",
     [("NOTE", "Always think about your interfaces from the perspective of someone using them. Do they "
               "make sense? Are they what you would expect?")]),

    (5, "Design General-Purpose Interfaces", """
<p>General enough to adapt to a variety of tasks. Two strategies (both exceptions to lean
interfaces, so use judiciously): <strong>provide multiple ways to perform the same
functionality</strong> &mdash; remote fob <em>and</em> physical key; <code>vector::at()</code>
(checked) <em>and</em> array notation (fast) &mdash; and <strong>provide customizability</strong>
&mdash; same basic functionality for everyone, tweakable: error logging on/off, callbacks and
template parameters (error-handling callbacks; Chapter 19), the <strong>dependency inversion
principle (DIP)</strong> via interfaces + dependency injection (the <code>ErrorLogger</code> from
Chapter 4), and &mdash; taken to the extreme &mdash; the Standard Library letting clients plug in
their own memory allocators (Chapter 25).</p>""", []),

    (5, "Reconciling Generality and Ease of Use", """
<p>Generality (templates for a graph of cities so it also stores routers) adds interface complexity.
But the goals aren&rsquo;t mutually exclusive: provide <strong>multiple separate interfaces</strong>
&mdash; the <strong>interface segregation principle (ISP)</strong>. A networking library can expose a
game-focused facet and an HTTP-focused facet; a map can default city names to English with an
optional multi-language interface. Common cases stay easy; advanced capability remains.</p>""", []),

    (4, "Designing a Successful Abstraction", """
<p>Good abstractions come from experience and iteration &mdash; or from reusing existing ones
(design patterns). Remember what worked and what didn&rsquo;t in APIs you&rsquo;ve consumed; the best
interface is rarely the first draft &mdash; iterate, review interface specs <em>before</em>
implementation, don&rsquo;t be afraid to change it mid-coding, and be ready to evangelize and defend
the design. A good abstraction exports stable public member functions only &mdash; the
<strong>pimpl idiom</strong> (Chapter 9) helps. Beware single-class abstractions (a data-processing
interface may deserve a companion result class). And always turn properties into member functions
&mdash; no direct data access; a &ldquo;set height&rdquo; function checks that a bunny&rsquo;s height
isn&rsquo;t negative.</p>""", []),

    (4, "The SOLID Principles", """
<p>The five principles from this chapter and Chapter 5, abbreviated <strong>SOLID</strong>:</p>
<table class="booktable">
<tr><th></th><th>PRINCIPLE</th><th>ESSENCE</th></tr>
<tr><td><strong>S</strong></td><td>Single Responsibility (SRP)</td>
<td>A component has one well-defined responsibility; never combines unrelated functionality.</td></tr>
<tr><td><strong>O</strong></td><td>Open/Closed (OCP)</td>
<td>Open to extension, closed for modification &mdash; via inheritance or other customization
points (templates, function overloading&hellip;).</td></tr>
<tr><td><strong>L</strong></td><td>Liskov Substitution (LSP)</td>
<td>A subtype instance must be substitutable for its base type &mdash; the AssociativeArray /
MultiAssociativeArray test from Chapter 5.</td></tr>
<tr><td><strong>I</strong></td><td>Interface Segregation (ISP)</td>
<td>Many small, well-defined single-responsibility interfaces beat broad general-purpose ones.</td></tr>
<tr><td><strong>D</strong></td><td>Dependency Inversion (DIP)</td>
<td>Invert dependencies through interfaces &mdash; one implementation is dependency injection
(Chapters 33).</td></tr>
</table>""", []),

    (3, "Summary", """
<p>Design reusable code: &ldquo;write once, use often&rdquo;; be both general purpose and easy to
use. Structure it &mdash; separate unrelated concepts, templatize generic structures, add checks
and safeguards, design for extensibility. Design interfaces &mdash; familiar ways, complete but
uncluttered, documented, multi-path, customizable &mdash; and reconcile generality with ease of use
through segregated interfaces. SOLID ties it together. This closes Part II (design themes); Part III
starts the implementation phase of the software engineering process.</p>""", []),

    (3, "Exercises", """
<p>Four exercises (solutions at <code>wiley.com/go/proc++6e</code>):</p>
<ol class="exercises">
<li>What does it mean to make the common case easy and the unlikely case possible?</li>
<li>What is the number-one strategy for reusable code design?</li>
<li>An app needs a <code>Person</code> class holding name, phone, address, recent orders, loyalty
card number, salary, employee ID, job title&hellip; for both customers and employees. What do you
think of that class? What would you improve?</li>
<li>Without looking back: explain what SOLID means.</li>
</ol>""", []),
]

FIGURES = {
    "Avoid Combining Unrelated or Logically Separate Concepts": [
        ("work/ch6/images/figure_6_1.png",
         "Figure 6.1: Keeping self-driving capability separate \u2014 a SelfDrivingCar derived from a generic Car, so programs that don't need self-driving avoid the cost of those algorithms."),
        ("work/ch6/images/figure_6_2.png",
         "Figure 6.2: With cars and trucks each optionally self-driving, a linear hierarchy fails \u2014 both derive from Vehicle, and the self-driving aspect becomes a mixin class template instead."),
    ],
}
