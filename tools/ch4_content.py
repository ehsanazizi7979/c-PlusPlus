# -*- coding: utf-8 -*-
"""Summary content for Chapter 4 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 4, &ldquo;Designing Professional C++ Programs&rdquo;</strong>
(pages 197&ndash;228) &mdash; the first chapter of Part II, on software design. Before writing code,
design your program: what data structures, what classes, how the pieces interact. The chapter defines
programming design, argues why it matters (the famous house-with-no-blueprints analogy), gives two
fundamental rules &mdash; <strong>abstraction</strong> and <strong>reuse</strong> &mdash; covers the
trade-offs and guidelines of reusing code (with a big-O performance primer), and works through a
complete design of a chess program.</p>
<ul class="chapter-bullets">
<li>The definition of programming design</li>
<li>The importance of programming design</li>
<li>The aspects of design that are unique to C++</li>
<li>The two fundamental themes for effective C++ design: abstraction and reuse</li>
<li>The different types of code available for reuse and the pros and cons of reuse</li>
<li>Guidelines for choosing a library to reuse, open-source libraries, and the C++ Standard Library</li>
</ul>
"""

SECTIONS = [
    (3, "What is Programming Design?", """
<p>Start with <em>requirements analysis</em>: talk to stakeholders and produce a functional
requirements document (<em>what</em> the software must do) and a non-functional one (<em>how</em> it
must be: secure, extensible, performant&hellip;). Then the <strong>design</strong> phase specifies the
architecture that fulfills those requirements, written up as a design document with two parts: the
gross subdivision into <em>subsystems</em> (interfaces, dependencies, data flow, I/O, threading
model) and the details of each subsystem (classes, hierarchies, data structures, algorithms, error
handling). Diagrams use <strong>UML</strong> (Appendix D). The format matters less than the
thinking&mdash;and iterative processes like Scrum let the design evolve.</p>""",
     [("NOTE", "The point of designing is to think about your program before you write it.")]),

    (3, "The Importance of Programming Design", """
<p>It&rsquo;s tempting to skip design and start coding&mdash;but that leads to convoluted systems
except in trivial projects. Teams especially need a shared design document so members and newcomers
don&rsquo;t break undocumented decisions. The chapter&rsquo;s analogy: a builder who refuses
blueprints ends up with plumbing outside the walls and a separate &ldquo;sink room&rdquo;&mdash;the
software equivalents (like manual locking around a shared queue) cause race conditions that take
weeks to debug. A professional builds thread-safety <em>into</em> the design. The chess example
shows the flip side: coding a <code>Pawn</code> class straight away (Figure 4.1) and then a
<code>Bishop</code> (Figure 4.2) reveals they&rsquo;re nearly identical&mdash;plus pieces depend on
the board and UI subsystems. Subsystems interrelate; most design work is defining those
relationships.</p>""", []),

    (3, "Designing For C++", """
<p>C++ design specifics: it&rsquo;s <strong>object-oriented</strong> (class hierarchies,
interfaces, object interactions), <strong>multi-paradigm</strong> (choose OO or procedural per
problem), supports <strong>generic programming</strong> (templates for reuse), ships a huge
<strong>Standard Library</strong>, and accommodates <strong>design patterns</strong> naturally.
Design is hard&mdash;days of scribbling and crossing out are normal. If stuck: ask for help, switch
tasks, or decide and move on (documenting why, including rejected alternatives).</p>""",
     [("NOTE", "Good design is hard, and getting it right takes practice. Don't be surprised if "
               "mastering C++ design is harder than mastering C++ coding.")]),

    (3, "Two Rules for Your Own C++ Designs", """
<p>Two fundamental themes, repeated throughout the book: <strong>abstraction</strong> and
<strong>reuse</strong>.</p>""", []),

    (4, "Abstraction", """
<p>The TV analogy: you use a television through its interface (power, channel, volume) without
knowing what&rsquo;s in the black box. Software abstraction separates <em>interface</em> from
<em>implementation</em>.</p>""", []),

    (5, "Benefiting from Abstraction", """
<p>Call <code>sqrt()</code> without knowing its algorithm; the implementation can change between
releases and your call still works. Same for classes: use <code>std::vector</code> via
<code>push_back()</code> etc. without caring how it manages memory.</p>""", []),

    (5, "Incorporating Abstraction in Your Design", """
<p>The naive chess board&mdash;<code>ChessPiece* chessBoard[8][8]{}</code>&mdash;leaks
implementation detail. Better: a <code>ChessBoard</code> class with
<code>setPieceAt()</code>/<code>getPieceAt()</code> so clients never touch the raw grid. Programs
<em>use</em> libraries but <em>fit into</em> frameworks; design patterns (e.g. strategy + dependency
injection) are the named, reusable solutions you learn to recognize.</p>""", []),

    (4, "Reuse", """
<p>The second rule: don&rsquo;t reinvent&mdash;reuse code and <em>designs</em>.</p>""", []),

    (5, "Writing Reusable Code", """
<p>Write code so it can be reused: e.g. generalize the chess board into a template
<code>GameBoard&lt;PieceType&gt;</code> that works for chess pieces or checkers.</p>""", []),

    (5, "Reusing Designs", """
<p>Reuse goes beyond code: patterns and whole designs (MVC, threading models) can be lifted from
previous projects and design-pattern literature (Appendix B).</p>""", []),

    (3, "Reusing Existing Code", """
<p>Experienced C++ programmers never start from scratch&mdash;they draw on the Standard Library,
open-source, workplace code, and their own past projects. Reuse liberally&mdash;but understand the
trade-offs first.</p>""",
     [("NOTE", "Reusing code does not mean copying and pasting existing code! It means reusing code "
               "without duplicating it.")]),

    (4, "A Note on Terminology", """
<p>Sources: your own past code, co-workers&rsquo; code, third parties. Shapes: stand-alone
functions/classes, <strong>libraries</strong> (a program <em>uses</em> a library), <strong>frameworks</strong>
(a program <em>fits into</em> a framework&mdash;it dictates structure, e.g. MFC/Qt), and entire
bundled applications (e.g. a web server). An <strong>API</strong> is the published interface; the
library is the implementation&mdash;related but not interchangeable.</p>""", []),

    (4, "Deciding Whether to Reuse Code or Write It Yourself", """
<p>There is always a trade-off&mdash;weigh these general pros and cons against your situation.</p>""", []),

    (5, "Advantages to Reusing Code", """
<p>Save time you can&rsquo;t justify spending (formatted output? Use
<code>std::format()</code>/<code>print()</code>); simpler designs; less debugging (battle-tested);
more error conditions handled; tested across platforms/hardware; input validation built in; domain
expertise you don&rsquo;t have (never roll your own crypto!); and continuous improvement for free
when the interface is stable.</p>""", []),

    (5, "Disadvantages to Reusing Code", """
<p>Learning the interface costs time up front; the code may not do exactly what you need; performance
may be bad (or unspecified); support is a Pandora&rsquo;s box (bugs without source access, abandoned
libraries); licensing issues (some licenses force <em>your</em> code open-source); a trust factor;
upgrades can introduce bugs or regressions; compiler upgrades can break binary-only libraries.</p>""", []),

    (5, "Putting It Together to Make a Decision", """
<p>Often obvious (a Windows GUI? Use MFC or Qt&mdash;saves person-years). Sometimes not (learning a
big library for one small data structure isn&rsquo;t worth it). Weigh the pros/cons per case&mdash;and
remember correct abstraction makes changing your mind cheap.</p>""", []),

    (4, "Guidelines for Choosing a Library to Reuse", """
<p>Once you decide to reuse, pick carefully with the guidelines below.</p>""", []),

    (5, "Understand the Capabilities and Limitations", """
<p>Read the docs and APIs; ask other users. Check: thread safety, imposed compiler settings,
dependencies; init/cleanup calls, which constructors/virtuals to use in derived classes; who frees
returned memory (smart pointers?); return values; thrown exceptions; how errors are reported&mdash;avoid
libraries that pop message boxes or terminate the process. The <em>client</em> decides how to inform
users.</p>""", []),

    (5, "Understand the Learning Cost", """
<p>Learning cost is recurring&mdash;every new team member pays it. Prefer well-known libraries (and
the Standard Library) over exotic ones.</p>""", []),

    (5, "Understand the Performance", """
<p>Know the performance guarantees. Programmers document performance with <strong>big-O
notation</strong>: relative cost as input size grows, not absolute milliseconds. Complexity classes
best&rarr;worst: <code>O(1)</code> constant (array access), <code>O(log n)</code> logarithmic (binary
search), <code>O(n)</code> linear (search unsorted list), <code>O(n log n)</code> linear-logarithmic
(merge sort), <code>O(n&#178;)</code> quadratic (selection sort), <code>O(2&#8319;)</code> exponential
(optimized TSP). Big-O is platform-independent and covers all inputs&mdash;but it&rsquo;s asymptotic:
it says nothing about absolute speed (a badly written O(n) can be slow), two O(n log n) algorithms
need real tests to compare, and for small inputs an O(n&#178;) algorithm may beat O(log n). Also
apply the 90/10 rule (90% of runtime is in 10% of the code&mdash;profile before agonizing) and always
run your own performance tests. (Figure 4.3 shows linear scaling graphically.)</p>""", []),

    (5, "Understand Platform Limitations", """
<p>Even &ldquo;cross-platform&rdquo; libraries have subtle platform differences&mdash;and OS
<em>versions</em> count as platforms. Verify forward/backward compatibility explicitly.</p>""", []),

    (5, "Understand Licensing", """
<p>Third-party licenses bring fees, redistribution rules, export restrictions&mdash;and some
open-source licenses (GPL) require your whole product to be open-source.</p>""",
     [("WARNING", "Understand the license of every third-party library before distributing or selling "
                  "your code. When in doubt, consult an intellectual-property legal expert.")]),

    (5, "Understand Support and Know Where to Find Help", """
<p>Know the bug-reporting process and expected fix times, and how long the library will be
supported&mdash;even internal company libraries have support politics. Bundled applications raise
&ldquo;who does the customer call?&rdquo; questions; settle them before release. Help sources: the
docs, books (Chapters 16&ndash;25 for the Standard Library), the web, forums.</p>""",
     [("WARNING", "Don't believe everything you read on the Web — web pages are not peer-reviewed like "
                  "printed books and documentation.")]),

    (5, "Prototype", """
<p>Before designing around a new library, write a quick prototype&mdash;trying the code is the best
way to learn its capabilities.</p>""", []),

    (5, "Open-Source Libraries", """
<p>Open source means the source is available&mdash;not necessarily free of charge. The
<em>free software</em> movement (Stallman/GNU) emphasizes freedom to use, modify, redistribute
(&ldquo;free speech, not free beer&rdquo;); the <em>Open Source Initiative</em> (opensource.org)
requires source availability. Licenses: GPL (viral&mdash;your code must become GPL) vs Boost/BSD/MIT/
Apache (closed-source friendly), Creative Commons variants; some require attribution or bundling the
license. Benefits: functionality (XML, logging, deep learning&hellip;), often no cost, often
modifiable. Guidelines: give back&mdash;contribute fixes and report bugs (some licenses require
it).</p>""", []),

    (5, "The C++ Standard Library", """
<p>Every conforming compiler ships it; it&rsquo;s several components (many already used in earlier
chapters). The C Standard Library (<code>abs()</code>/<code>sqrt()</code>/<code>pow()</code>,
<code>assert()</code>/<code>errno</code>, C strings, <code>printf()</code>) is still available&mdash;but
prefer C++ strings/formatting and I/O streams. It was designed for functionality, performance, and
orthogonality; using it means you rarely debug linked lists or sorting yourself&mdash;and every C++
developer already knows it, so newcomers ramp up fast.</p>""", []),

    (3, "Designing a Chess Program", """
<p>A complete worked example of the design process for a simple chess game &mdash; read it now for
the overview, reread it after later chapters for the details.</p>""", []),

    (4, "Requirements", """
<p>Sample requirements spec: standard chess rules; two human players (no AI); text-based interface
(plain-text board; moves entered as location numbers). Clear requirements make the design match
user expectations.</p>""", []),

    (4, "Design Steps", """
<p>Work from general to specific: divide into subsystems &rarr; choose threading models &rarr;
specify class hierarchies &rarr; specify classes/data structures/algorithms/patterns &rarr; specify
error handling. Use UML-like diagrams (clear beats syntactically perfect).</p>""", []),

    (5, "Divide the Program into Subsystems", """
<p>First split into functional subsystems with exported/consumed interfaces (a table works well).
The recommended split follows <strong>Model-View-Controller</strong> (Figure 4.4): the model is the
data, views visualize it, the controller mutates it in response to events &mdash; so you can swap a
text UI for a GUI without touching the logic. The chess subsystems: <code>GamePlay</code> (1),
<code>ChessBoard</code> (1), <code>ChessBoardView</code> (1), <code>ChessPiece</code> (32),
<code>ChessPieceView</code> (32), <code>Player</code> (2), <code>ErrorLogger</code> (1), each with
its exported and consumed interfaces (Figure 4.5 visualizes the calls between them). Several valid
splits usually exist&mdash;but keep logically separate things separate.</p>""", []),

    (5, "Choose Threading Models", """
<p>Decide high-level threads (UI, audio, network&hellip;) and their interactions&mdash;avoid shared
data; if unavoidable, specify locking. When in doubt, stay single-threaded. GUIs often use a work
thread + UI thread. The chess program needs just <strong>one</strong> thread for game flow.</p>""", []),

    (5, "Specify Class Hierarchies for Each Subsystem", """
<p>Chess pieces form a hierarchy with abstract <code>ChessPiece</code> base and
<code>Rook/Bishop/Knight/King/Pawn/Queen</code> derived classes (Figure 4.6); a similar hierarchy
serves <code>ChessPieceView</code>. <code>ChessBoardView</code> gets its own hierarchy for console /
2D / 3D front-ends (Figure 4.7). Chapter 5 covers class design.</p>""", []),

    (5, "Specify Classes, Data Structures, Algorithms, and Patterns for Each Subsystem", """
<p>Fill in per-subsystem details (the book summarizes them in a table): the <code>ChessBoard</code>
holds an 8&times;8 grid and checks win/tie after moves; <code>ChessPiece</code> stores its location
and validates moves by querying the board (Rook/Bishop/Knight/King/Pawn/Queen classes); views use the
<strong>Observer</strong> pattern; <code>Player</code> (console/GUI variants) uses
<strong>Mediator</strong>; <code>ErrorLogger</code> buffers messages and uses <strong>Strategy with
dependency injection</strong>. A UML <em>sequence</em> diagram (Figure 4.8) shows the runtime
interactions: <code>GamePlay</code> &rarr; <code>Player::TakeTurn</code> &rarr;
<code>ChessBoard::GetPieceAt</code> &rarr; <code>ChessPiece::CheckMove</code> &rarr;
<code>Move</code>/<code>SetPieceAt</code>, with <code>alt</code> frames for allowed/not-allowed moves
and game-over handling.</p>""", []),

    (5, "Specify Error Handling for Each Subsystem", """
<p>Document system errors vs user errors per subsystem (table): <code>GamePlay</code> logs, informs
the user, and shuts down gracefully on unexpected errors; board/piece/view subsystems log and throw
exceptions; <code>Player</code> sanity-checks input and re-prompts (bad moves never kill the game);
<code>ErrorLogger</code> does its best and reports failures. The general rule: <strong>handle
everything</strong> &mdash; memory, disk, network, and user errors alike. Chapter 14 covers error
handling in depth.</p>""", []),

    (3, "Summary", """
<p>Design is the first step of every project&mdash;and must be kept up to date as code evolves.
C++&rsquo;s multi-paradigm nature, large feature set, and Standard Library make design both powerful
and demanding. Two themes guide it: <strong>abstraction</strong> (separate interface from
implementation) and <strong>reuse</strong> (code and designs&mdash;with clear-eyed evaluation of
libraries). The chess example walked the whole path: requirements &rarr; subsystems (MVC) &rarr;
threading &rarr; class hierarchies &rarr; classes/algorithms/patterns &rarr; error handling.
Next, Chapter 5 designs with classes and objects.</p>""", []),

    (3, "Exercises", """
<p>Four exercises (solutions at <code>wiley.com/go/proc++6e</code>):</p>
<ol class="exercises">
<li>What are the two fundamental design rules for your own C++ designs?</li>
<li>Given the <code>Card</code> class below (a deck of 52, no jokers), critique
<code>Card deck[52];</code> as a representation of a card deck &mdash; what would you improve?</li>
<li>You and a friend want a 3-D mobile game (Android + iPhone). Explain at a high level how you
handle the two platforms and how you prepare for development.</li>
<li>Order <code>O(n)</code>, <code>O(n&#178;)</code>, <code>O(log n)</code>, <code>O(1)</code> by
increasing complexity, name each, and think of complexities even worse.</li>
</ol>""", []),
]

FIGURES = {
    "The Importance of Programming Design": [
        ("work/ch4/images/figure_4_1.png",
         "Figure 4.1: Class diagram for a Pawn chess piece, sketched straight into code without prior design."),
        ("work/ch4/images/figure_4_2.png",
         "Figure 4.2: Class diagram for a Bishop \u2014 nearly identical to the Pawn, a hint that the design needs a common abstraction."),
    ],
    "Understand the Performance": [
        ("work/ch4/images/figure_4_3.png",
         "Figure 4.3: A linear O(n) algorithm graphed \u2014 execution time grows proportionally with input size."),
    ],
    "Divide the Program into Subsystems": [
        ("work/ch4/images/figure_4_4.png",
         "Figure 4.4: The Model-View-Controller (MVC) paradigm \u2014 model, views, and controller in a feedback loop."),
        ("work/ch4/images/figure_4_5.png",
         "Figure 4.5: The chess game subsystems and their interactions (loosely based on a UML communication diagram)."),
    ],
    "Specify Class Hierarchies for Each Subsystem": [
        ("work/ch4/images/figure_4_6.png",
         "Figure 4.6: Class hierarchy for chess pieces, with the abstract ChessPiece base class."),
        ("work/ch4/images/figure_4_7.png",
         "Figure 4.7: Class hierarchy for ChessBoardView supporting console text, 2D GUI, and 3D GUI front-ends."),
    ],
    "Specify Classes, Data Structures, Algorithms, and Patterns for Each Subsystem": [
        ("work/ch4/images/figure_4_8.png",
         "Figure 4.8: UML sequence diagram of one TakeTurn iteration \u2014 GamePlay, Player, ChessBoard, and ChessPiece interactions, with move-allowed / not-allowed and game-over alternatives."),
    ],
}
