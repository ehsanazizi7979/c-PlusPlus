# -*- coding: utf-8 -*-
"""Summary content for Chapter 3 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as ch1_content.py / ch2_content.py: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 3, &ldquo;Coding with Style&rdquo;</strong> (pages 171&ndash;194).
Writing code that works is only half the job&mdash;<em>style</em> is what makes code maintainable by
someone else (or by you a year from now). The chapter surveys what stylistically good C++ looks like
across five dimensions: documentation, decomposition, naming, use of language features, and
formatting. It closes Part I of the book.</p>
<ul class="chapter-bullets">
<li>The importance of documenting your code and what kind of commenting styles you can use</li>
<li>What decomposition means and how to use it</li>
<li>What naming conventions are</li>
<li>What code formatting rules are</li>
</ul>
"""

SECTIONS = [
    (3, "The Importance of Looking Good", """
<p>Stylistically good code takes longer to write than a quick-and-dirty hack&mdash;but it pays for
itself the first time someone else (or future you) has to read it. Windows-style and macOS-style C++
can look like different languages; exposure to multiple styles helps you read any code base.</p>""", []),

    (4, "Thinking Ahead", """
<p>Imagine a new intern (or yourself in a year) inheriting your code with no documentation and
multi-page functions. Well-written code is easy to read and understand, so it survives people
leaving and memories fading.</p>""", []),

    (4, "Elements of Good Style", """
<p>The chapter&rsquo;s universal tenets of good style: <strong>documentation</strong>,
<strong>decomposition</strong>, <strong>naming</strong>, <strong>use of the language</strong>, and
<strong>formatting</strong>.</p>""", []),

    (3, "Documenting Your Code", """
<p>Comments say what isn&rsquo;t obvious from the code itself&mdash;what was going through your head
when you wrote it. But comments have costs too: they must be maintained, and wrong comments are
worse than none.</p>""", []),

    (4, "Reasons to Write Comments", """
<p>Three good reasons to comment: explain <em>usage</em> (what code can&rsquo;t express),
explain <em>complicated code</em>, and (historically) convey <em>meta-information</em>.</p>""", []),

    (5, "Commenting to Explain Usage", """
<p>Document what code can&rsquo;t say: preconditions, postconditions, and exceptions
(<code>saveRecord()</code> throws if the database isn&rsquo;t open&mdash;the signature can&rsquo;t
express that), why a parameter is non-<code>const</code>, and what a return value like
<code>int</code> actually represents. Better still, make the comment unnecessary: returning a
<code>RecordID</code> type instead of a bare <code>int</code> documents itself. Public documentation
should describe <em>behavior</em> (inputs, outputs, errors, performance), not implementation
details&mdash;the most common public-comment mistake. For opaque generic parameters (Windows
<code>WPARAM</code>/<code>LPARAM</code>), document exactly what is passed.</p>""",
     [("NOTE", "Unless your company mandates formal comments, use common sense: only state what is "
               "not obvious from the function name, return type, and parameter names/types.")]),

    (5, "Commenting to Explain Complicated Code", """
<p>Algorithmically complex code needs comments: what the parameters mean, which algorithm is used
(e.g. &ldquo;insertion sort&rdquo;), and the <em>invariants</em> (conditions that stay true through a
loop). The commented version of the sort is verbose but readable to a newcomer.</p>""", []),

    (5, "Commenting to Convey Meta-information", """
<p>Legacy code carries change-logs, author tags, dates, and bug numbers in comments&mdash;all
obsolete today.</p>""",
     [("WARNING", "Meta-information (change history, authors, dates) belongs in your version control "
                  "system (Chapter 28), never in source files. Commit each change/bug fix separately "
                  "with a descriptive comment instead.")]),

    (5, "Copyright Comment", """
<p>Some companies require a copyright notice at the top of every file&mdash;though since the Berne
Convention (1886) copyright exists even without an explicit statement.</p>""", []),

    (4, "Commenting Styles", """
<p>Organizations range from mandated formats to free-for-all. The book walks through commenting
every line, prefix comments, fixed-format (tool-parsed) comments, and ad-hoc comments&mdash;and ends
at self-documenting code.</p>""", []),

    (5, "Commenting Every Line", """
<p>Per-line comments usually produce an &ldquo;English translation&rdquo; of the code that adds
nothing. A comment should say <em>why</em> (<code>result % 2 == 0</code> &rarr; &ldquo;the result is
even&rdquo;), not restate <em>what</em>. Even better: extract a well-named function
(<code>isEven()</code>) and delete the comment entirely. Heavy commenting is justified only for
genuinely dense code (bit-twiddling, magic formulas)&mdash;and then it must explain, not
translate.</p>""",
     [("NOTE", "If code truly needs per-line comments, don't translate it to English&mdash;explain "
               "what's really going on.")]),

    (5, "Prefix Comments", """
<p>A standard header comment per file can carry: copyright, a brief description of the file/class,
and (in trackers, ideally) incomplete features and known bugs. Never put in what version control
already knows: last-modified date, original author, change-logs, or feature IDs.</p>""", []),

    (5, "Fixed-Format Comments", """
<p>Tool-parsed comment formats (JavaDoc style, <strong>Doxygen</strong> for C++ &mdash; doxygen.org)
generate HTML class references, diagrams, and man pages from directives like
<code>@param</code>, <code>@return</code>, <code>@throws</code> (see Figure 3.1). Even with
auto-generated docs, useless comments stay useless&mdash;don&rsquo;t add a description that merely
restates the class name. Ideally the team builds docs daily on a dedicated machine.</p>""", []),

    (5, "Ad Hoc Comments", """
<p>Guidelines for everyday comments: first try to make the comment redundant (better names,
reordered steps, intermediate variables); document subtleties; never add initials (VCS knows);
reference the API docs when doing non-obvious things; <strong>keep comments in sync with
code</strong>; if you use comments as section dividers, consider splitting the function; avoid
offensive language&mdash;inside jokes are tolerated.</p>""", []),

    (5, "Self-Documenting Code", """
<p>The best code reads naturally and needs few comments: descriptive names, proper
<code>const</code>, clear step ordering, intermediate variables that narrate the algorithm, and
decomposition. C++ is a language&mdash;use its semantics to explain meaning to human readers
too.</p>""",
     [("NOTE", "Good code is naturally readable and only requires comments to provide useful "
               "additional information.")]),

    (3, "Decomposition", """
<p>Break code into smaller pieces. Nothing is more daunting than 300-line functions and deeply
nested blocks. Each function should do a single task&mdash;if describing it needs &ldquo;then it
does B, then C&hellip;&rdquo;, those are separate helper functions. Rules of thumb: keep functions
under a printed page; squint at the blurred shape of the code (Figures 3.2 vs 3.3) and it should
not look dense anywhere.</p>""", []),

    (4, "Decomposition through Refactoring", """
<p>Fast coding sessions and years of bug fixes produce <em>cruft</em>&mdash;patched-together code
that was once elegant. <strong>Refactoring</strong> (see Martin Fowler&rsquo;s book) restructures it:
encapsulate data members, generalize types, extract member functions/classes, move and rename
members, pull up / push down in the class hierarchy. Refactor periodically, and rely on unit tests
(Chapter 30) to catch regressions while you do it.</p>""", []),

    (4, "Decomposition by Design", """
<p>Modular design up front&mdash;consider what can be split off&mdash;produces less dense, better
organized programs than implementing everything inline as you go. Design before you code.</p>""", []),

    (4, "Decomposition in This Book", """
<p>Book examples call helper functions whose bodies are omitted when they would distract&mdash;you
will see this throughout the rest of the book.</p>""", []),

    (3, "Naming", """
<p>Compiler rules: letters (any language), digits, underscores; no starting digit; avoid
<code>__</code> anywhere, <code>_Uppercase</code> anywhere, and <code>_leading</code> in the global
namespace&mdash;all reserved. Beyond that, names exist to communicate.</p>""", []),

    (4, "Choosing a Good Name", """
<p>The best name accurately describes the purpose and can imply type or usage&mdash;the real test is
whether other programmers understand it. Good names distinguish (<code>sourceName</code> /
<code>destinationName</code>), convey scope, stay simple and spelled out. Bad names are too general,
too obscure, imprecise, or full of abbreviations and inside jokes.</p>""", []),

    (4, "Naming Conventions", """
<p>Standard techniques beat ad-hoc invention&mdash;with one caveat: prefixes can fossilize wrong
semantics when code evolves (e.g. a member becomes static). Follow your organization&rsquo;s
guidelines.</p>""", []),

    (5, "Counters", """
<p><code>i</code> and <code>j</code> for (inner-)loop counters are conventional&mdash;but easy to
confuse in nested loops. For 2-D data prefer <code>row</code>/<code>column</code>; some teams spell
out <code>outerLoopIndex</code>/<code>innerLoopIndex</code>.</p>""", []),

    (5, "Prefixes", """
<p>Common prefixes: <code>m_</code> = member, <code>s_</code> = static, <code>k</code> = constant
(from German <em>konstant</em>), <code>b</code>/<code>is</code>-style = Boolean.</p>""", []),

    (5, "Hungarian Notation", """
<p>Microsoft-era convention of verbose type-encoding prefixes (<code>pszName</code> = pointer to
zero-terminated string; named after Hungarian Charles Simonyi). The book uses light prefixes
(<code>m_name</code>), not full Hungarian&mdash;good names need little extra context.</p>""",
     [("NOTE", "Good names convey information about their purpose without making the code "
               "unreadable.")]),

    (5, "Getters and Setters", """
<p><code>getStatus()</code> / <code>setStatus()</code> for data member <code>m_status</code>;
Boolean members use <code>is</code> (<code>isRunning()</code>). C++ doesn&rsquo;t prescribe
this&mdash;pick a scheme and stick to it.</p>""", []),

    (5, "Capitalization", """
<p>Mixing styles (<code>priority_queue</code> vs <code>PriorityQueue</code>) is how code gets messy.
Classes: capitals per word. Variables/members: lowercase start with <code>my_queue</code> or
<code>myQueue</code> word breaks. Functions: the book uses lowercase-first to distinguish from class
names. Standardize as a team.</p>""", []),

    (5, "Namespaced Constants", """
<p>A constant named <code>Help</code> collides the day you add a Help <em>button</em>. Put related
constants in namespaces (<code>Menu::Help</code> vs <code>Button::Help</code>)&mdash;or better, use
enumerations (Chapter 1).</p>""", []),

    (3, "Using Language Features with Style", """
<p>C++ lets you write terrible things&mdash;like <code>i = i++ + ++i;</code>, whose behavior was
undefined until C++17 (which made assignment RHS fully evaluate first&mdash;still: avoid it). Use the
language toward stylistic good, not evil.</p>""", []),

    (4, "Use Constants", """
<p>Hunt down magic numbers (<code>2.71828</code>, <code>24</code>, <code>3600</code>) and give them
symbolic names: <code>ApproximationForE</code>, <code>HoursPerDay</code>,
<code>SecondsPerHour</code>. The Standard Library even provides mathematical constants in
<code>&lt;numbers&gt;</code> (<code>std::numbers::e</code>, <code>pi</code>, <code>sqrt2</code>,
<code>phi</code>&hellip;).</p>""", []),

    (4, "Use References Instead of Pointers", """
<p>References are safer (no addresses, never null) and read like plain variables. The old
&ldquo;&amp; in the call means modified&rdquo; heuristic is wrong&mdash;<code>const T*</code>,
<code>T*</code>, <code>const T&amp;</code>, <code>T&amp;</code> all say it better at the prototype.
References also clarify ownership: you can&rsquo;t <code>delete</code> a reference&mdash;and in
modern C++, raw pointers are non-owning anyway, with ownership handled by smart pointers (Chapter
7).</p>""", []),

    (4, "Use Custom Exceptions", """
<p>Error codes (<code>-1</code>, <code>nullptr</code>) work, and
<code>[[nodiscard]]</code> can force callers to notice them&mdash;but exceptions are richer. Custom
exception types can carry context (e.g. a web browser&rsquo;s exception storing the page, network
state, and details). Chapter 14 covers this in depth.</p>""",
     [("NOTE", "Language features exist to help the programmer. Understand and make use of features "
               "that contribute to good programming style.")]),

    (3, "Formatting", """
<p>Formatting arguments have ruined friendships&mdash;be glad if your organization has standards; if
not, introduce them. Automated formatters (IDE on-save, pre-commit hooks) remove the debate.
Some choices are taste; others break teamwork.</p>""", []),

    (4, "The Curly Brace Alignment Debate", """
<p>The book&rsquo;s style: opening brace on the same line (except class/function bodies on their own
line)&mdash;it saves vertical space while indentation shows blocks. Alternatives: brace-on-next-line,
indented braces, or no braces for single statements. The author always uses braces&mdash;protection
against nasty macros and future edits. The real criterion: can you see which block belongs to which
condition at a glance?</p>""", []),

    (4, "Coming to Blows over Spaces and Parentheses", """
<p>The book puts a space after keywords, around operators, after commas, and clarifies operator order
with parentheses. The other camp treats <code>if</code> like a function (<code>if( i == 2 )</code>)
and drops &ldquo;redundant&rdquo; parentheses. Subtle&mdash;but <code>if</code> is not a
function.</p>""", []),

    (4, "Spaces, Tabs, and Line Breaks", """
<p>This one is <em>not</em> just taste: Alice&rsquo;s 4-space tabs vs Bob&rsquo;s 5-space tabs destroy
shared files, and reformatting-while-merging breaks version control. Agree on spaces vs tabs (a tab
can be any width; a space is always a space), configure editors, and standardize line endings
(<code>\\r\\n</code> vs <code>\\n</code>)&mdash;with tooling to fix them on commit if needed.</p>""", []),

    (3, "Stylistic Challenges", """
<p>Every project starts with a pledge of perfection&mdash;<code>const</code> everywhere, perfect
names, one brace style&mdash;and reality intervenes. Legacy code isn&rsquo;t const-savvy: the right
answer for a pro is a targeted <code>const_cast()</code> (Chapter 1), not unwinding const from the
whole call chain. Teams have individual tastes; standardize what really matters (names, tabs) and
tolerate what doesn&rsquo;t (spacing, comment style). Auto-formatters and style checkers make
consistency cheap.</p>""", []),

    (3, "Summary", """
<p>Style conventions are measured by adoption and readability. Raise style early in a project, review
your own code before sharing it, and adopt what your organization finds useful. As John F. Woods
famously wrote (comp.lang.c++, 1991): <em>&ldquo;Always code as if the guy who ends up maintaining
your code will be a violent psychopath who knows where you live. Code for readability.&rdquo;</em>
This closes Part I; Part II turns to software design.</p>""", []),

    (3, "Exercises", """
<p>Four exercises (style is subjective&mdash;many correct answers exist; solutions at
<code>wiley.com/go/proc++6e</code>):</p>
<ol class="exercises">
<li>Critique the comments on <code>Database::displayCurrent()</code> from Chapter 1&rsquo;s employee
records system (embedded above). What&rsquo;s wrong with them? Write better ones.</li>
<li>Add proper JavaDoc-style comments to the <code>Database</code> class snippet
(<code>addEmployee()</code>/<code>getEmployee()</code> overloads).</li>
<li>The <code>xrayController</code> class (embedded above) is full of naming issues&mdash;spot them
all and propose better names.</li>
<li>Reformat a code snippet three ways: braces on their own lines, braces indented, and braces
removed for single-statement blocks&mdash;and feel the readability impact of each.</li>
</ol>""", []),
]

FIGURES = {
    "Fixed-Format Comments": [("work/ch3/images/figure_3_1.png",
        "Figure 3.1: An example of Doxygen-generated HTML class reference documentation, built automatically from fixed-format comments.")],
    "Decomposition": [
        ("work/ch3/images/figure_3_2.png",
         "Figure 3.2: Poorly decomposed code (deliberately blurred) \u2014 one dense function doing everything."),
        ("work/ch3/images/figure_3_3.png",
         "Figure 3.3: The same code with better decomposition (deliberately blurred) \u2014 small, single-task helper functions."),
    ],
}
