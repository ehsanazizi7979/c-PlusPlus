#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 28 content: Maximizing Software Engineering Methods."""

CHAPTER = 28
TITLE = "Maximizing Software Engineering Methods"
PAGES = "1095\u20131116"

INTRO = """\n<p>Chapter 28 opens the book's final part &mdash; software engineering. It surveys software
life cycle models (waterfall, sashimi, spiral-like, agile) and software engineering methodologies
(Scrum, the Unified Process, RUP, Extreme Programming, Software Triage), gives advice on building
your own process, and finishes with version control. The goal is not to advocate one method but to
lay out the tradeoffs so you can construct a process that works for your team &mdash; whether you
are a solo contractor or hundreds of engineers on several continents.</p>"""

TABLE_MANIFESTO = """\n<p><b>Manifesto for Agile Software Development</b> (from agilemanifesto.org): <i>&ldquo;We are
uncovering better ways of developing software by doing it and helping others do it.&rdquo;</i> The
four values:</p>
<ul>
<li>Individuals and interactions over processes and tools</li>
<li>Working software over comprehensive documentation</li>
<li>Customer collaboration over contract negotiation</li>
<li>Responding to change over following a plan</li>
</ul>
<p>That is, while there is value in the items on the right, we value the items on the left more.</p>"""

TABLE_SCRUM_BOARD = """\n<table class="booktable">
<tr><th>Scrum board column</th><th>Meaning</th></tr>
<tr><td><b>To Do</b></td><td>The tasks planned for the current sprint that have not been started yet</td></tr>
<tr><td><b>In Progress</b></td><td>The tasks currently being worked on by developers in a development branch</td></tr>
<tr><td><b>In Review</b></td><td>Tasks implemented and waiting to be reviewed by another team member (code review)</td></tr>
<tr><td><b>In Testing</b></td><td>Tasks implemented and code reviewed, waiting to be tested by the QA team for approval</td></tr>
<tr><td><b>In Integration</b></td><td>Tasks validated by code review and approved by QA, ready to merge the development branch into the main code base &mdash; but only if all tests are successful on that branch</td></tr>
<tr><td><b>Done</b></td><td>Tasks fully implemented, reviewed, tested, and integrated</td></tr>
</table>"""

TABLE_VCS_TERMS = """\n<table class="booktable">
<tr><th>Term</th><th>Meaning</th></tr>
<tr><td><b>Branch</b></td><td>The source code can be branched so multiple versions can be developed side by side &mdash; e.g., a branch per released version for bug fixes, while new features go to the main branch (the &ldquo;trunk&rdquo;). Fixes can be merged back.</td></tr>
<tr><td><b>Check out</b></td><td>Creating a local copy on the developer's machine, from a central server or from peers.</td></tr>
<tr><td><b>Check in / commit / merge / push</b></td><td>When everything works locally, the developer sends the local changes back to the central server.</td></tr>
<tr><td><b>Conflict and resolve</b></td><td>Overlapping changes to the same file may conflict on commit; the software tries to resolve automatically, otherwise the client asks the user to resolve manually.</td></tr>
<tr><td><b>Label or tag</b></td><td>A human-readable label attached to all files or to a specific commit, making it easy to jump back to that version.</td></tr>
<tr><td><b>Repository</b></td><td>The collection of all managed files including their history and metadata about each commit (when, by whom, why).</td></tr>
<tr><td><b>Revision or version</b></td><td>A snapshot of a file's contents at a specific point in time &mdash; a point the code can be reverted to or compared against.</td></tr>
<tr><td><b>Update or sync</b></td><td>Synchronizing the local copy with the server or peers; requires merging upstream code into the local copy, which may result in conflicts.</td></tr>
<tr><td><b>Working copy</b></td><td>The local copy on the individual developer's machine.</td></tr>
</table>"""

TABLE_VCS_SOLUTIONS = """\n<table class="booktable">
<tr><th></th><th>Free / open-source</th><th>Commercial</th></tr>
<tr><td><b>Local only</b></td><td>SCCS, RCS</td><td>PVCS</td></tr>
<tr><td><b>Client/server</b></td><td>CVS, Subversion</td><td>IBM Rational ClearCase, Azure DevOps Server, Perforce</td></tr>
<tr><td><b>Distributed</b></td><td>Git, Mercurial, Bazaar</td><td>TeamWare, BitKeeper, Plastic SCM</td></tr>
</table>"""

SECTIONS = [
    (3, "Introduction",
     """\n<p>When you first learned to program you were probably on your own schedule; in the
professional world, programmers rarely have that flexibility. Even the most liberal engineering
managers admit some amount of process is necessary &mdash; knowing the software engineering
process is as important as knowing how to code. This chapter surveys approaches in broad strokes
so you can compare them, then discusses version control systems &mdash; mandatory in every company
to avoid a source code maintenance nightmare, and highly recommended even for one-person
projects.</p>""", []),
    (3, "The Need for Process",
     """\n<p>The history of software development is filled with failed projects, and bugs are so
commonplace that users endure constant updates and patches. Writing software is hard &mdash; and
something about it differs from other engineering disciplines. Computer technology changes
rapidly; competition demands speed; schedules are unpredictable (a single gnarly bug can take
weeks), and feature creep / scope creep can throw a wrench into any plan, eventually resulting in
software bloat. Software is complex: there is no easy way to prove a program is bug-free, and
messy legacy code leads to cycles of endless patching, hacks, and workarounds. Standard business
risks &mdash; marketing pressures, miscommunication, corporate politics &mdash; apply on top.
All of these factors indicate the need for some sort of process: software projects are big,
complicated, and fast-paced. Elegantly designed software with clean, maintainable code is
possible, but it takes continuous effort from each team member and proper development
processes.</p>""", []),
    (3, "Software Life Cycle Models",
     """\n<p>Life cycle models bring order to the chaos by defining the software process in steps
from the initial idea to the final product. The chapter covers the classic waterfall model, the
sashimi refinement, spiral-like iterative models, and agile.</p>""", []),
    (4, "The Waterfall Model",
     """\n<p>The classic model: software built like following a recipe. Each stage must be
completed before the next begins &mdash; like a waterfall, you can only go downward (Figure
28.1). The process starts with formal planning (an exhaustive requirements list that defines
feature completeness), then design (fully specified, with pseudo-code and subsystem definitions;
owners agree how their code interacts), then implementation (code adheres closely to the design),
and finally four testing stages: unit testing, subsystem testing, integration testing, and
evaluation.</p>
<p><b>Benefits.</b> Its value lies in simplicity &mdash; you may have followed this approach
without naming it. As long as each step is completed as accurately as possible, subsequent steps
go smoothly. Project plans are organized and easy to manage: every project starts by exhaustively
listing features; managers can require formal design documents by the end of the design phase,
minimizing (in theory) risk. Engineers are forced to resolve major issues up front and design
their subsystem before writing significant code &mdash; ideally code is written once instead of
hacked together. For small projects with very specific requirements &mdash; e.g., consulting
arrangements &mdash; it works quite well, defining clear metrics for success at the start.</p>
<p><b>Drawbacks.</b> In most modern software engineering texts the waterfall model has fallen out
of favor: its premise of discrete, linear steps rarely holds &mdash; it generally does not allow
backward movement, yet new requirements appear throughout development (a customer request needed
for a sale, a competitor's new feature requiring parity). Worse, formal early decisions may
<i>hide</i> risk: a major design issue can be glossed over during design, only for integration
testing to reveal the mismatch &mdash; then the team has to go &ldquo;back up&rdquo; the
waterfall, and mistakes anywhere lead to delays at the end of the process. Early detection is
difficult and rare. If you do use it, make it more flexible by taking cues from other
approaches.</p>
<p><b>NOTE</b> The up-front specification of all requirements makes the waterfall model unusable
for many organizations because it is not dynamic enough.</p>""",
     []),
    (4, "Sashimi Model",
     """\n<p>A formalized refinement of the waterfall model: stages overlap. The name comes from a
Japanese fish dish in which pieces of fish overlap. The model still stresses rigorous planning,
designing, coding, and testing &mdash; but successive stages can partially overlap (Figure 28.2),
permitting activities in two phases to occur simultaneously. This recognizes that one stage often
cannot be finished completely without at least partially looking at the next.</p>""", []),
    (4, "Spiral-like Models",
     """\n<p>Barry W. Boehm proposed the spiral model in 1986 as a risk-driven software development
process; its derivatives are called spiral-like models, part of a family known as
<i>iterative processes</i>. The fundamental idea: it's okay if something goes wrong because
you'll fix it in the next iteration. Figure 28.3 shows a single spin through the spiral:
<b>discovery</b> (requirements, objectives, alternatives &mdash; design alternatives, reuse,
third-party libraries &mdash; and constraints), <b>evaluation</b> (implementation alternatives,
risk analysis, prototype options &mdash; particular attention goes to evaluating and resolving
risks), <b>development</b> (the riskiest tasks of the current cycle are the ones implemented
here &mdash; e.g., if evaluation reveals a risky algorithm, the main task is modeling, building,
and testing it), and <b>analysis</b> (planning the subsequent cycle based on the current
results).</p>
<p>Figure 28.4 shows three cycles developing an operating system: cycle 1 yields a plan with the
major requirements, cycle 2 a prototype showing the user experience, cycle 3 a high-risk
component. Figure 28.5 pictures a spiral-like model as a waterfall modified to allow iteration:
hidden risks and a linear development path &mdash; the waterfall's main drawbacks &mdash; are
resolved through iterative cycles.</p>
<p><b>Benefits.</b> The riskiest tasks are performed first, avoiding the hidden time bombs of the
waterfall; unexpected problems are handled with the same four-stage approach. The iterative
approach lets you incorporate tester feedback (an early version can be released for evaluation,
with a built-in mechanism to react to input). And repeatedly analyzing and redesigning each cycle
virtually eliminates the practical difficulties of design-then-implement: with each cycle there is
more knowledge of the system to influence the design.</p>
<p><b>Drawbacks.</b> It can be difficult to scope each iteration small enough &mdash; a
spiral-like model can degenerate into a waterfall if iterations are too long. It only models the
life cycle; it cannot prescribe how to break a project into single-cycle iterations because that
varies per project. There is overhead in repeating all four phases, and coordinating parallel
cycles is hard (the UI group may be ready to start discovery on the Window Manager cycle while the
core OS group is still developing the memory subsystem). And how do you break the cycle to stop
the project? Management must decide an endpoint condition and justify it.</p>""", []),
    (4, "Agile",
     """\n<p>To address the waterfall's shortcomings, the agile model was introduced in 2001 as an
Agile Manifesto. Agile is only a high-level description: make the process flexible so customers'
changes can easily be incorporated during development. Scrum (next section) is one of the most
frequently used agile methodologies.</p>""",
     [("Note", TABLE_MANIFESTO)]),
    (3, "Software Engineering Methodologies",
     """\n<p>Life cycle models answer &ldquo;what do we do next?&rdquo; but rarely &ldquo;how do we
do it?&rdquo; Software engineering methodologies provide practical rules of thumb. A few deserve
particular attention: Scrum, the Unified Process, the Rational Unified Process, Extreme
Programming, and Software Triage.</p>""", []),
    (4, "Scrum",
     """\n<p>Scrum is an agile methodology with precise descriptions of how to use it daily &mdash;
one of the most frequently used in the industry. Each iteration is a <b>sprint cycle</b>, the
central part of the Scrum process. Sprints are typically two to four weeks (decided at the start
of the project). Before each sprint the team decides on the sprint goals and commits to deliver
them; at the end, a fully working and tested version representing a subset of the customers'
requirements is available and can be shipped &mdash; customers see iterative versions and give
feedback.</p>
<p><b>Roles.</b> Three: the <i>product owner</i> (the connection to the customer; writes
high-level user stories, prioritizes them on the product backlog, decides which stories are kept
or removed), the <i>Scrum master</i> (keeps the process running &mdash; organizes the daily Scrum
meetings &mdash; but is not the team leader; should be a different person than the product
owner), and the <i>team</i> itself (develops the software; preferably fewer than 10 members).</p>
<p><b>The process.</b> A sprint planning meeting selects features from the prioritized product
backlog; user stories are broken into smaller tasks with effort estimations and put on the sprint
backlog &mdash; typically two to four hours of planning per two weeks of sprint, split into a
meeting with the product owner (priorities) and one with only the team (complete the sprint
backlog). Work is tracked on a Scrum board (physical or virtual) with three columns &mdash; To Do,
In Progress, Done &mdash; and tasks are never assigned in meetings: members pick their own tasks
from the board. Keep individual tasks small (short-lived development branches). Sometimes a
<b>burn-down chart</b> is updated daily: days of the sprint on the horizontal axis, remaining
development hours on the vertical &mdash; a quick view of progress against the sprint goal.</p>
<p>The <b>daily Scrum</b> (daily standup / daily replanning) stands the team together at the same
time and place every day for no more than 15 minutes, board visible: what did you do yesterday to
help reach the sprint goal, what will you do today, and do you see any obstacles? Blocking points
and delays are discussed; tasks can be added or removed to keep the sprint goal reachable. After
each sprint come two meetings: the <b>sprint review</b> (a demo of the sprint results to
stakeholders, plus a discussion of what was completed and what was not &mdash; typically two
hours per two weeks of sprint) and the <b>sprint retrospective</b> (~1.5 hours per two weeks:
&ldquo;What went well? What could be improved? What do we want to start, continue, or stop
doing?&rdquo;). This is <i>continuous improvement</i>: after every sprint the process itself is
examined and improved.</p>
<p><b>Benefits.</b> Scrum is resilient to unforeseen problems &mdash; handle them in a later
sprint. The team is involved in every step and autonomously assigns work via the task board;
daily meetings keep everyone informed. Stakeholders get a demo after each sprint, quickly sensing
progress and steering requirements into future sprints.</p>
<p><b>Drawbacks.</b> Some companies find it hard to accept that the team decides who does what.
The Scrum master is key &mdash; too much control over members kills the process. And beware
feature creep: new stories can always be added to the backlog; best solved by deciding early on a
final release date (or the end date of the final sprint).</p>""",
     [("Note", "<b>The Scrum board columns in detail</b> (the three default columns are not set in stone &mdash; a team can add any steps):" + TABLE_SCRUM_BOARD)]),
    (4, "The Unified Process",
     """\n<p>The Unified Process (UP) is an iterative and incremental software development
framework to customize to your project's needs. A project splits into four phases:</p>
<ul>
<li><b>Inception</b> &mdash; usually very short: feasibility study, business case, make-or-buy
decision, rough cost/timeline estimate, and scope.</li>
<li><b>Elaboration</b> &mdash; most requirements documented, risk factors addressed, and the
system architecture validated by building the most important core parts as an executable
delivery, demonstrating the architecture can support the entire system.</li>
<li><b>Construction</b> &mdash; all requirements implemented on top of that executable
architecture.</li>
<li><b>Transition</b> &mdash; the product is delivered to the customer; feedback is addressed in
subsequent transition iterations.</li>
</ul>
<p>All phases are split into time-boxed iterations, each with a tangible result. In each
iteration teams work on several disciplines at once &mdash; business modeling, requirements,
analysis and design, implementation, testing, deployment &mdash; with the amount of work in each
discipline changing per iteration. Figure 28.6 shows the approach: inception in one iteration,
elaboration in two, construction in four, transition in two (I1, E1&ndash;E2, C1&ndash;C4,
T1&ndash;T2).</p>""", []),
    (4, "The Rational Unified Process",
     """\n<p>The Rational Unified Process (RUP), one of the best-known refinements of the UP, is a
disciplined and formal approach to managing software development. Its most important
characteristic: unlike the spiral or waterfall model, RUP is more than a theoretical model &mdash;
it is a software product sold by Rational Software (a division of IBM). Treating the process as
software brings advantages: the process itself can be updated and refined like any product; RUP
includes tools for working with the framework; as a product it can be rolled out to the entire
engineering team so everyone uses the exact same processes and tools; and it can be customized to
its users' needs.</p>
<p><b>RUP as a product.</b> A suite of applications guiding developers through the process, with
specific guidance for other Rational products (Rational Rose visual modeling, Rational ClearCase
configuration management) and groupware communication tools &mdash; a &ldquo;marketplace of
ideas&rdquo; for sharing knowledge. Each iteration should have a tangible result: RUP provides
visualization and development tools for the numerous designs, requirement documents, reports, and
plans users create.</p>
<p><b>RUP as a process.</b> Defining an accurate model is the central principle &mdash; models
(often in UML format) help explain the complicated structures and relationships in development.
Each part of the process is an individual workflow (discipline): who is responsible, what tasks
are performed, what artifacts result, and the sequence of events. The core workflows bear some
resemblance to the waterfall stages but are each iterative and more specific: business modeling;
requirements; analysis and design; implementation (modeling, coding, integration of subsystems);
testing (planning, implementation, evaluation of quality tests); deployment (high-level planning,
releasing, supporting); configuration management (from new project conception to end-of-product);
and environment (maintaining development tools for the engineering organization).</p>
<p><b>RUP in practice.</b> Aimed mainly at larger organizations: once past the learning curve,
all members share a common platform for designing, communicating, and implementing; the process
customizes to the team; each stage yields valuable artifacts. But RUP can be too heavyweight for
teams with diverse environments or tight budgets, and new engineers face a learning curve on both
the process software and the product.</p>""", []),
    (4, "Extreme Programming",
     """\n<p>Extreme Programming (XP), popularized by Kent Beck in <i>Extreme Programming
Explained</i> (Addison-Wesley, 1999), bundles the best of other guidelines and turns them up a
notch: testing is so good that you write the tests before you write the code.</p>
<p><b>XP in theory.</b> Twelve guiding principles in four categories, manifested throughout all
phases with direct impact on daily work.</p>
<p><i>Category 1 &mdash; Fine-scale feedback:</i> <b>Code in pairs</b> (pair programming: one
drives the keyboard while the other reviews at a high level &mdash; testing, refactoring, the
overall model; the theory: shared knowledge, proper design, informal checks and balances).
<b>Planning game</b> (planning is a never-ending task: start with a rough plan and refine it
during each iteration's planning game meeting &mdash; release planning with developers and
customers decides what goes in which release; iteration planning with only developers plans the
actual tasks; estimates are always made by the implementer, features broken into tasks of at most
five days). <b>Test constantly</b> (&ldquo;Any program feature without an automated test simply
doesn't exist&rdquo; &mdash; e.g., a file-based object store gets testSaveObject, testLoadObject,
testDeleteObject; tests are written <i>before</i> the code: test-driven development (TDD) &mdash;
code is complete when all tests run successfully). <b>Have a customer on-site</b> (communication
between engineering and the end user; the customer helps design features and prioritize
tasks).</p>
<p><i>Category 2 &mdash; Continuous process:</i> <b>Integrate continuously</b> (detect subsystem
mismatches early: run all tests before checking in; a designated machine continually runs
automated tests and e-mails the team on failure with the most recent check-ins; with development
branches, a branch merges back into the main code base only if all tests succeeded on it).
<b>Refactor when necessary</b> (redesign working code when new knowledge appears &mdash;
recognize the signs of code ready to be refactored and do it at that time, even at the cost of
unscheduled tasks). <b>Build small releases</b> (releases closer to two months than eighteen:
only the most important features make it in, forcing engineering and marketing to agree on what
is truly important).</p>
<p><i>Category 3 &mdash; Shared understanding:</i> <b>Share common coding standards</b> (if you
can identify the author from a piece of code, the group needs better standards). <b>Share the
code</b> (collective ownership: code belongs to the team, not individuals &mdash; less damage
when an engineer leaves, increasing the <i>bus factor</i>: the minimal number of engineers that
need to be hit by a bus to stall the project; not everyone must know every line &mdash; it is a
mindset against hoarding knowledge). <b>Simplify your designs</b> (&ldquo;avoid speculative
generality&rdquo; &mdash; KISS: build the simplest thing that gets the job done for current
requirements; speculative use cases might never come to pass and might block better ones).
<b>Share a common metaphor</b> (a shared high-level mental model and naming model for the
components, so everyone &mdash; including customers and managers &mdash; can guess a component's
functionality from its name).</p>
<p><i>Category 4 &mdash; Programmer welfare:</i> <b>Work sane hours</b> (a well-rested programmer
is happy and productive: roughly a 40-hour week, never overtime for more than two consecutive
weeks &mdash; code written without a clear head is poor code).</p>
<p><b>XP in practice.</b> Purists claim the twelve tenets are so intertwined that partial adoption
largely ruins the methodology (your pair helps you test; your partner keeps you honest). Some
guidelines are hard: writing tests before code may be too abstract &mdash; designing tests up
front can suffice. Pair programming's benefits are measurable but managers may struggle with half
as many fingers on keyboards; introverts or geographically spread/telecommuting teams may dislike
it. For large, established companies XP may be too radical &mdash; but understanding the theory
still improves your own productivity.</p>""", []),
    (4, "Software Triage",
     """\n<p>In <i>Death March</i> (Prentice Hall, 1997), Edward Yourdon describes projects that
are behind schedule, short on staff, over-budget, or poorly designed. In such a state even the
best methodologies no longer apply &mdash; there is simply no time for formal documents or
user-centered design. Software Triage accepts that resources (time, engineers, money) are scarce
and that the original requirements cannot be satisfied in the allotted time. The task becomes
organizing the remaining functionality into <b>must-have</b>, <b>should-have</b>, and
<b>nice-to-have</b> lists. It is a daunting and delicate process, often requiring the leadership
of an outside veteran of death-march projects to make the tough calls. For the engineer, the
point is that in certain conditions it may be necessary to throw familiar processes &mdash; and
perhaps some existing code &mdash; out the window to finish on time.</p>""", []),
    (3, "Building Your Own Process and Methodology",
     """\n<p>No book or theory will perfectly match your project. Learn from as many approaches as
you can and design your own process &mdash; combining concepts is easier than you think (RUP
optionally supports an XP-like approach). Tips:</p>
<ul>
<li><b>Be open to new ideas</b> &mdash; treat new techniques as ways to refine your existing
process; try XP in slowly, a few principles at a time or on a pilot project.</li>
<li><b>Bring new ideas to the table</b> &mdash; your team mixes startup veterans, consultants,
graduates, PhDs; the best processes often combine practices from very different environments.</li>
<li><b>Recognize what works and what doesn't</b> &mdash; evaluate the process at the end of (or
during) a project, Scrum-retrospective style. Fix what isn't working (e.g., code reviews so long
and boring that nobody does a good job &mdash; discuss techniques as a group); extend what is
(e.g., a working group-editable wiki merits more investment).</li>
<li><b>Don't be a renegade</b> &mdash; whether mandated or custom-built, the process is there for
a reason. If it involves formal design documents, write them. If it seems broken or too complex,
talk to your manager &mdash; don't just avoid it; it will come back to haunt you.</li>
</ul>""", []),
    (3, "Version Control",
     """\n<p>All source code must be managed by version control software &mdash; keeping code only
on individual machines is a maintenance nightmare (not everyone always has the latest code). Three
kinds of solutions exist:</p>
<ul>
<li><b>Local</b> &mdash; files and history stored locally on your machine; solutions from the
'70s and '80s, not suitable for a team, shouldn't be used anymore.</li>
<li><b>Client/server</b> &mdash; a server component (running on a central server, tracking all
files and their history) and a client component (installed on every developer's machine: get the
latest or a previous version, commit local changes back, roll back changes, and so on). Client
and server can run on the same machine for a personal developer, but the separation makes it easy
to move the server to a dedicated machine later.</li>
<li><b>Distributed</b> &mdash; no central place: every developer has a copy of all files
including all history, synchronized peer-to-peer by exchanging patches. Committing and rolling
back are fast (no network access needed), at the cost of storing the entire history on each
client.</li>
</ul>
<p>Terminology varies between systems, but the common terms are summarized in the table below.
A few solutions are listed in the second table &mdash; the selection is not exhaustive, and the
book recommends no particular product; most companies already have a system in place that every
developer adopts. The bottom line: without version control, source maintenance is a nightmare.
Even for personal projects, pick a system you like &mdash; it will track versions and history
automatically and let you roll back when a change doesn't work out.</p>""",
     [("Note", "<b>Version control terminology</b> (not all systems use the same terms):" + TABLE_VCS_TERMS),
      ("Note", "<b>A selection of version control solutions</b>:" + TABLE_VCS_SOLUTIONS)]),
    (3, "Summary",
     """\n<p>This chapter introduced models and methodologies for the software development
process: the waterfall, sashimi, spiral-like, and agile life cycle models; the Scrum, Unified
Process, RUP, Extreme Programming, and Software Triage methodologies; tips for building your own
process; and the concept of version control. There are certainly many other ways to build
software. There probably isn't a single correct method except the one that works for your team
&mdash; research, learn from various methods, talk to peers, and iterate on your process. The
only metric that matters is how much it helps your team write code. Version control should be an
integral part of any software company and is even beneficial for personal projects; try a few
solutions and see which works for you.</p>""", []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but if
stuck, first reread parts of this chapter to try to find an answer yourself.</p>
<p><b>Exercise 28-1</b> &mdash; Give a few examples of software life cycle models and of software
engineering methodologies.</p>
<p><b>Exercise 28-2</b> &mdash; XP advocates to integrate continuously. If this sounds extreme to
you, in recent years some companies go even a step further with continuous deployment. Do some
research into continuous deployment to find out what it means.</p>
<p><b>Exercise 28-3</b> &mdash; Next to the continuous deployment from Exercise 28-2, there is
also continuous delivery. Do some research into continuous delivery and contrast it with
continuous deployment.</p>
<p><b>Exercise 28-4</b> &mdash; Research the term rapid application development (RAD). How does
it relate to the contents in this chapter?</p>""", []),
]

FIGURES = {
    "The Waterfall Model": [
        ("work/ch28/images/fig28_1_waterfall.png",
         "FIGURE 28.1: The waterfall model: each stage must be completed before the next begins "
         "\u2014 Planning, Design, Implementation, Unit Testing, Subsystem Testing, Integration "
         "Testing, Evaluation."),
    ],
    "Sashimi Model": [
        ("work/ch28/images/fig28_2_sashimi.png",
         "FIGURE 28.2: The sashimi model: the same stages, but successive stages partially "
         "overlap, permitting activities in two phases to occur simultaneously."),
    ],
    "Spiral-like Models": [
        ("work/ch28/images/fig28_3_spiral_cycle.png",
         "FIGURE 28.3: A single spin through a spiral-like model: Discovery, Evaluation, "
         "Analysis, Development."),
        ("work/ch28/images/fig28_4_three_cycles.png",
         "FIGURE 28.4: Three cycles through the spiral in the development of an operating system "
         "\u2014 cycle 1 a plan of major requirements, cycle 2 a prototype of the user "
         "experience, cycle 3 a high-risk component (Feature A)."),
        ("work/ch28/images/fig28_5_iterative_wf.png",
         "FIGURE 28.5: A spiral-like model viewed as a waterfall process modified to allow "
         "iteration: hidden risks and a linear path are resolved through iterative cycles."),
    ],
    "The Unified Process": [
        ("work/ch28/images/fig28_6_up_phases.png",
         "FIGURE 28.6: The Unified Process: disciplines overlap across time-boxed iterations "
         "\u2014 inception in one iteration (I1), elaboration in two (E1, E2), construction in "
         "four (C1\u2013C4), transition in two (T1, T2)."),
    ],
}
