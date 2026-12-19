# -*- coding: utf-8 -*-
"""Summary content for Chapter 5 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 5, &ldquo;Designing with Classes&rdquo;</strong>
(pages 229&ndash;248) &mdash; the chapter that pairs classes with good design. The difference
between programmers who merely use classes and those who truly grasp OOP is how their classes
relate to each other. It is, in the book&rsquo;s words, &ldquo;light on code and heavy on concepts
and ideas&rdquo;: procedural vs object-oriented thinking, what classes/objects/properties/behaviors
are, and &mdash; the core of the chapter &mdash; the kinds of relationships between classes and the
pitfalls that come with them.</p>
<ul class="chapter-bullets">
<li>What object-oriented programming design is</li>
<li>What classes, objects, properties, and behaviors are</li>
<li>How you can define relationships between different classes</li>
</ul>
"""

SECTIONS = [
    (3, "Am I Thinking Procedurally?", """
<p>Procedural (C-style) design answers the question <em>&ldquo;What does this program do?&rdquo;</em>:
break the program into single-task procedures &mdash; e.g. a stock-selection program becomes
<code>retrieveQuotes()</code>, <code>sortQuotes()</code>, <code>analyzeQuotes()</code>,
<code>outputRecommendations()</code>. Procedures are an abstraction for the <em>programmer</em>; the
computer doesn&rsquo;t care. This works well for linear step lists, but modern apps rarely follow one
&mdash; and procedural thinking says nothing about data representation. (NOTE: C calls procedures
&ldquo;functions,&rdquo; but C is not a <em>functional</em> language &mdash; that&rsquo;s Lisp&rsquo;s
abstraction.)</p>""",
     [("NOTE", "Even though C refers to procedures as &ldquo;functions,&rdquo; C is not a functional "
               "language. The term functional is different from procedural and refers to languages "
               "like Lisp, which use an entirely different abstraction.")]),

    (3, "The Object-Oriented Philosophy", """
<p>OOP asks a different question: <em>&ldquo;What real-world objects am I modeling?&rdquo;</em> &mdash;
divide the program not into tasks but into models of physical objects, in terms of their classes,
components, properties, and behaviors.</p>""", []),

    (4, "Classes", """
<p>A class distinguishes an object from its definition: &ldquo;oranges in general&rdquo; is the
<em>class</em>; the orange dripping juice on the keyboard is an <em>object</em> &mdash; an instance of
the class with distinguishing characteristics. In the stock app, &ldquo;stock quote&rdquo; is a class;
&ldquo;the current Microsoft quote&rdquo; is an object. For C programmers: classes are to objects as
types are to variables (and class syntax resembles C structs, as Chapter 1 showed).</p>""", []),

    (4, "Components", """
<p>Complex objects break into smaller components: an airplane has fuselage, controls, landing gear,
engines&hellip; A component is essentially a smaller, more specific class; components nest
(landing gear contains wheels). The <code>Airplane</code> class stays manageable by dealing with
component objects rather than describing everything itself.</p>""", []),

    (4, "Properties", """
<p>Properties are the characteristics that describe an object &mdash; they answer
&ldquo;What makes this object different?&rdquo;</p>""", []),

    (4, "Behaviors", """
<p>Behaviors answer &ldquo;What does this object do?&rdquo; or &ldquo;What can I do to this
object?&rdquo; (an orange can be eaten, rolled, tossed, peeled, squeezed). In OOP the bulk of
functional code moves from procedures into classes: &ldquo;analyze this quote&rdquo; becomes a
behavior <em>of</em> the quote object, implemented as member functions, attaching code to the data it
operates on. C++ is multi-paradigm &mdash; it doesn&rsquo;t force everything into classes like Java;
much of the Standard Library (e.g. its algorithms) is deliberately stand-alone functions.</p>""", []),

    (4, "Bringing It All Together", """
<p>Redesign the stock program in OOP terms: a <code>StockQuoteCollection</code> class made up of
<code>StockQuote</code> components; the collection&rsquo;s property is the list of quotes, and its
behaviors include retrieval and analysis. UML class diagrams document the relationships
(Figures&nbsp;5.1 and 5.2 show collection/composition multiplicities: a collection contains
0..* quotes; a quote belongs to exactly 1 collection; an orange contains 0..* seeds). Figure out the
classes first; the program&rsquo;s main application usually becomes a class too &mdash; over time you
find the happy medium.</p>""", []),

    (3, "Living In a World of Classes", """
<p>Programmers crossing to OOP often want to rewrite everything as classes. Two schools: sprinkle
classes where they &ldquo;feel like a class&rdquo; (a pacemaker-style implant), or go fully OOP and
turn everything into a class &mdash; from oranges and stock quotes to abstract concepts like a
<em>sorter</em> or an <em>undo</em> class. Both approaches have their place.</p>""", []),

    (4, "Over-Classification", """
<p>Sometimes a variable is just a variable. In a tic-tac-toe design, is a <code>Piece</code> class
(representing an X or an O) class overkill? Its class table is suspiciously sparse:</p>
<table class="booktable">
<tr><th>CLASS</th><th>ASSOCIATED COMPONENTS</th><th>PROPERTIES</th><th>BEHAVIORS</th></tr>
<tr><td><code>Piece</code></td><td>None</td><td>X or O</td><td>None</td></tr>
</table>
<p>&hellip;strongly hinting it may be too granular. Alternatives: a <code>char</code>, a 2-D array of
an enum, or a square-<em>state</em> design (abstract <code>State</code> with
<code>StateEmpty</code>/<code>StateX</code>/<code>StateO</code>) that is future-proof without a meager
class. There is no right answer &mdash; but if classes exist only to make code &ldquo;more
object-oriented,&rdquo; something is wrong.</p>""", []),

    (4, "Overly General Classes", """
<p>Worse than classes that shouldn&rsquo;t be classes: classes that represent no particular thing.
A media organizer reduced to one <code>Media</code> class with a <code>data</code> property (raw bits
of image/song/movie/journal) and a <code>perform</code> behavior (draw/play/edit) is overextended
&mdash; the vague names are the tell. Do have a <code>Media</code> class for what&rsquo;s common (name,
preview, file link) &mdash; but push format-specific behavior into <code>Picture</code>,
<code>Movie</code>, and friends. How those relate to <code>Media</code> is the next section.</p>""", []),

    (3, "Class Relationships", """
<p>Classes often share characteristics or seem related. OOP languages offer mechanisms for these
relationships; the tricky part is understanding them.</p>""", []),

    (4, "The Has-a Relationship", """
<p>A <em>has-a</em> relationship: one class is a component of another (real-world: a car has an
engine; UI: a window has a button &mdash; clearly separate classes, but the button lives inside the
window). Two flavors:</p>
<ul class="chapter-bullets">
<li><strong>Aggregation</strong> &mdash; the parts outlive the whole: when the zoo goes bankrupt, its
animals move to another zoo (ideally not destroyed).</li>
<li><strong>Composition</strong> &mdash; parts die with the whole: destroy a window and its buttons go
with it.</li>
</ul>""", []),

    (4, "The Is-a Relationship (Inheritance)", """
<p><em>Is-a</em> has many names: deriving, subclassing, extending, inheriting. A monkey
<em>is an</em> animal &mdash; so <code>Animal</code> can encapsulate the common properties (size,
location, diet) and behaviors (move, eat, sleep), and <code>Monkey</code>, <code>Giraffe</code>,
<code>Kangaroo</code>, <code>Penguin</code> become derived classes: an animal <em>plus</em> something
distinct (Figure&nbsp;5.4). UIs do the same: a <code>Checkbox</code> is a <code>Button</code> plus
state. Goal: factor common functionality into the base class so changes happen in one place and
future derived classes get it &ldquo;for free.&rdquo; NOTE: when you can choose between has-a and
is-a, <strong>has-a is preferred</strong> (see the next subsections).</p>""",
     [("NOTE", "Sometimes, it is clear whether a relationship represents a has-a or an is-a "
               "relationship. Other times, it is not so clear. If you can choose, has-a is preferred "
               "over is-a.")]),

    (5, "Inheritance Techniques", """
<p>Techniques for distinguishing a derived class from its base (recognizable by completing
&ldquo;A is a B that is&hellip;&rdquo;):</p>
<ul class="chapter-bullets">
<li><strong>Adding functionality</strong> &mdash; a monkey is an animal that can
<code>swingFromTrees()</code>.</li>
<li><strong>Replacing functionality</strong> &mdash; a kangaroo is an animal that <code>move()</code>s
by hopping instead of walking. Replacing <em>everything</em> suggests inheritance was wrong &mdash;
unless the base is an <strong>abstract base class</strong>, which forces derived classes to implement
its unimplemented member functions and cannot itself be instantiated (Chapter 10).</li>
<li><strong>Adding properties</strong> &mdash; a penguin adds <code>beakSize</code>.</li>
<li><strong>Replacing properties</strong> &mdash; possible but rarely appropriate (it hides the base
property). Don&rsquo;t confuse it with objects holding different <em>values</em>: monkeys eat bananas,
penguins eat fish &mdash; same <code>diet</code> property, different value.</li>
</ul>""", []),

    (5, "Polymorphism", """
<p>Objects that adhere to a standard set of properties and member functions can be used
interchangeably &mdash; a class definition is a contract. Because every <code>Monkey</code> supports
<code>Animal</code>&rsquo;s interface, a zoo simulation can loop over all animals and call
<code>move()</code> on each, getting walking, hopping, or waddling as appropriate: the true payoff of
inheritance.</p>""", []),

    (4, "The Fine Line Between Has-a and Is-a", """
<p>The book&rsquo;s worked example: an insurance company&rsquo;s <code>AssociativeArray</code> maps
member IDs (keys) to names (values) &mdash; one value per key: inserting &ldquo;Kleper, Marni&rdquo;
for ID&nbsp;14534 overwrites &ldquo;Kleper, Scott&rdquo; (Scott is effectively uninsured). A family
needs <em>multiple</em> names per ID. A <code>MultiAssociativeArray</code> could wrap each value in a
<code>Collection</code> (as in the second listing below) &mdash; but how do the two classes relate?</p>
<p><strong>As is-a</strong>: derive <code>MultiAssociativeArray</code> from
<code>AssociativeArray</code> (Figure&nbsp;5.5) &mdash; it must override both member functions, and
the overridden <code>get()</code> has an identity crisis: single value or collection? Returning the
first value plus adding <code>getAll()</code> works but smells. <strong>As has-a</strong>:
<code>MultiAssociativeArray</code> is its own class that <em>contains</em> an
<code>AssociativeArray</code> (Figure&nbsp;5.6), wrapping values in collections behind the scenes
&mdash; and its interface is free to say <code>getAll()</code> honestly. Decades of experience say
<strong>has-a is usually better</strong>: you can change the exposed interface and no base-class
functionality bleeds through (e.g. a &ldquo;number of values&rdquo; function would otherwise report
the wrong count). But the line is fine &mdash; ask whether you&rsquo;re just leveraging another
class&rsquo;s functionality or really are that class with new functionality. The
<strong>Liskov substitution principle (LSP)</strong> settles it here: you should be able to use a
derived class wherever a base class is expected <em>without altering behavior</em> &mdash; and
<code>insert()</code> behaves differently in the two classes, so it must be has-a. (Other designs
exist too: a common base class, or <code>AssociativeArray</code> containing a
<code>MultiAssociativeArray</code>. There is often a multitude of solutions.) Use
<code>std::map</code>/<code>std::multimap</code> in real code (Chapter 18) rather than writing your
own.</p>""", []),

    (4, "The Not-a Relationship", """
<p>Consider whether classes are related at all &mdash; don&rsquo;t let OOP zeal create needless
class/derived-class links. Hierarchies must model <em>functional</em> relationships, not artificial
ones: music genres (Music&rarr;Rock&rarr;Blues Rock&hellip;) and org charts (CEO&rarr;VP&rarr;&hellip;)
are meaningful ontologies but unlikely to be meaningful class hierarchies (Figure&nbsp;5.7).</p>""",
     [("WARNING", "If you do have a choice between the two types of relationships, I recommend, after "
                  "years of experience, opting for a has-a relationship over an is-a relationship.")]),

    (4, "Hierarchies", """
<p>A can be the base of B, and B the base of C &mdash; model multilevel relationships. A zoo sim with
more animals might derive every animal from a common <code>Animal</code> (Figure&nbsp;5.8). As you
code the derived classes you&rsquo;ll find similarities &mdash; Lion and Panther move alike and share a
diet &mdash; suggesting a <code>BigCat</code> class; likewise <code>WaterAnimal</code> and
<code>Marsupial</code> subdivisions (Figure&nbsp;5.9). A biologist may shudder (a penguin in the same
family as a dolphin?) &mdash; but in code you balance real-world relationships against shared
<em>functionality</em>; organize the hierarchy by how the classes will be used (by movement? by
diet? by size?). A good hierarchy organizes classes into meaningful functional relationships, supports
reuse by factoring common functionality into base classes, and avoids derived classes that override
most of the parent (unless it is an abstract base class).</p>""", []),

    (4, "Multiple Inheritance", """
<p>A class can have <em>more than one</em> base class. The zoo example splits into three parallel
hierarchies &mdash; size (Animal), diet, movement &mdash; with each animal type deriving from all
three (Figure&nbsp;5.10). In a UI, a clickable image might inherit from both <code>Image</code> and
<code>Button</code> (Figure&nbsp;5.11). C++ supports this (Java allows only multiple interfaces), but
critics have real points: diagrams become spaghetti; clean hierarchies get destroyed (what if all
<code>Jumper</code>s also share a diet? you&rsquo;d need yet another crossing class); and
implementation is complicated (conflicting member functions in two bases, diamond-shaped common
ancestors). It is usually avoidable &mdash; rethinking hierarchies often eliminates it.</p>""", []),

    (4, "Mixin Classes", """
<p>A mixin class answers &ldquo;What <em>else</em> is this class able to do?&rdquo; &mdash; the answer
often ends in &ldquo;-able&rdquo;: a <code>Pettable</code> mixin adds &ldquo;be pet&rdquo; to
<em>some</em> animals without breaking the existing hierarchy &mdash; a shares-with relationship, not
a full is-a. UIs use them constantly: a picture button is an <code>Image</code> that is
<code>Clickable</code>; a folder icon is an <code>Image</code> that is <code>Draggable</code> and
<code>Clickable</code>. The difference from multiple inheritance is mostly how you think about it:
mixins are very limited in scope (one small behavior like mouse-down/mouse-up), rarely form deep
hierarchies, and so avoid cross-contamination of functionality. (Chapter 32 goes deeper.)</p>""", []),

    (3, "Summary", """
<p>An appreciation of object-oriented design without code getting in the way &mdash; concepts that
apply to almost any OO language. Class relationships matter because well-linked classes aid reuse,
reduce clutter, and keep team-maintainable code readable; the &ldquo;Class Relationships&rdquo;
section is designed to serve as a reference while designing. Next, Chapter 6 continues the design
theme with reuse in mind.</p>""", []),

    (3, "Exercises", """
<p>Four design exercises (solutions at <code>wiley.com/go/proc++6e</code> &mdash; but note: for this
chapter there is no single correct solution; designs trade off against each other):</p>
<ol class="exercises">
<li>Model a car for a racing game: engine power, fuel usage, tire pressure, lights, wipers&hellip;
configurable with different engines, tires, lights, wipers. How and why?</li>
<li>Extend the racing game to support both human-driven and AI-driven cars &mdash; how do you model
the drivers?</li>
<li>An HR app has <code>Employee</code> (ID, salary, start date), <code>Person</code> (name,
address), and <code>Manager</code> (tracks team members). What do you think of the high-level class
diagram in Figure&nbsp;5.12 (<code>Manager</code> inheriting from both <code>Employee</code> and
<code>Person</code>)? What would you change?</li>
<li>Starting from the final diagram of Exercise 5-3: add behaviors and properties, and model that a
manager manages a team of employees.</li>
</ol>""", []),
]

FIGURES = {
    "Bringing It All Together": [
        ("work/ch5/images/figure_5_1.png",
         "Figure 5.1: UML class diagram of StockQuoteCollection and StockQuote \u2014 a collection contains zero or more (0..*) quotes; each quote belongs to exactly one (1) collection."),
        ("work/ch5/images/figure_5_2.png",
         "Figure 5.2: UML class diagram of Orange and Seed \u2014 an orange contains zero or more seeds; a seed belongs to exactly one orange."),
    ],
    "The Has-a Relationship": [
        ("work/ch5/images/figure_5_3.png",
         "Figure 5.3: Has-a relationships \u2014 a real-world one and a user-interface one (a window has a button)."),
    ],
    "The Is-a Relationship (Inheritance)": [
        ("work/ch5/images/figure_5_4.png",
         "Figure 5.4: Inheritance diagram for animals \u2014 Monkey, Giraffe, Kangaroo, and Penguin are derived from the Animal base class (arrows point in the direction of the is-a relationship)."),
    ],
    "The Fine Line Between Has-a and Is-a": [
        ("work/ch5/images/figure_5_5.png",
         "Figure 5.5: The is-a design \u2014 MultiAssociativeArray derived from AssociativeArray, overriding insert()/get() and adding getAll()."),
        ("work/ch5/images/figure_5_6.png",
         "Figure 5.6: The has-a design \u2014 MultiAssociativeArray as its own class containing an AssociativeArray object, with an honest getAll() interface."),
    ],
    "The Not-a Relationship": [
        ("work/ch5/images/figure_5_7.png",
         "Figure 5.7: Relationships meaningful as ontologies or hierarchies \u2014 music genres and a company org chart \u2014 but unlikely to represent meaningful relationships in code."),
    ],
    "Hierarchies": [
        ("work/ch5/images/figure_5_8.png",
         "Figure 5.8: A zoo simulation hierarchy \u2014 every animal as a derived class of a common Animal class."),
        ("work/ch5/images/figure_5_9.png",
         "Figure 5.9: A more hierarchical design leveraging commonality \u2014 subdividing Animal into groups such as BigCat, WaterAnimal, and Marsupial."),
    ],
    "Multiple Inheritance": [
        ("work/ch5/images/figure_5_10.png",
         "Figure 5.10: A multiple inheritance design \u2014 three parallel hierarchies (size/Animal, diet, movement) with each animal type derived from all three."),
        ("work/ch5/images/figure_5_11.png",
         "Figure 5.11: A clickable image in a user interface \u2014 a class that is both an Image and a Button."),
    ],
    "Exercises": [
        ("work/ch5/images/figure_5_12.png",
         "Figure 5.12: Exercise 5-3 \u2014 a high-level class diagram where Manager derives from both Employee and Person. What would you change?"),
    ],
}
