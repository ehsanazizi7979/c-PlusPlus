#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 30 content: Becoming Adept at Testing."""

CHAPTER = 30
TITLE = "Becoming Adept at Testing"
PAGES = "1145\u20131167"

INTRO = """\n<p>Chapter 30 covers the testing mindset and toolbox every professional programmer needs:
quality control and bug life cycles, unit testing theory and practice (with a real test suite
for the chapter 29 object pool, built on the Visual C++ Testing Framework), fuzz testing, and
higher-level tests &mdash; integration, system, and regression tests &mdash; closing with tips
for successful testing. A programmer has overcome a major career hurdle when she realizes that
testing is <i>part of</i> the software development process: bugs are not occasional; your job
is to write code that works and tests that prove it.</p>
<p><b>White-box vs black-box testing.</b> Black-box testing checks functionality without
knowledge of the implementation &mdash; the most fundamental approach, modeling user behavior
(click the button; nothing happens &rarr; bug). But it can't cover everything: programs are too
large to click every button. White-box testing &mdash; knowing the code, exercising specific
objects and subsystems &mdash; ensures all code paths get covered, and is easier to write and
automate. This chapter focuses on white-box techniques a programmer can apply during
development.</p>"""

TABLE_GRANULARITY = """\n<table class="booktable">
<tr><th>Large-grained tests</th><th>Medium-grained tests</th><th>Fine-grained tests</th></tr>
<tr><td>testConnection</td><td>testConnectionDropped</td><td>testConnectionThroughHTTP</td></tr>
<tr><td>testInsert</td><td>testInsertBadData</td><td>testConnectionLocal</td></tr>
<tr><td>testUpdate</td><td>testInsertStrings</td><td>testConnectionErrorBadHost</td></tr>
<tr><td>testDelete</td><td>testInsertIntegers</td><td>testConnectionErrorServerBusy</td></tr>
<tr><td>testSelect</td><td>testUpdateStrings</td><td>testInsertWideCharacters</td></tr>
<tr><td></td><td>testUpdateIntegers</td><td>testInsertLargeData</td></tr>
<tr><td></td><td>testDeleteNonexistentRow</td><td>testInsertMalformed</td></tr>
<tr><td></td><td>testSelectComplicated</td><td>testUpdateWideCharacters</td></tr>
<tr><td></td><td>testSelectMalformed</td><td>testUpdateLargeData</td></tr>
<tr><td></td><td></td><td>testUpdateMalformed</td></tr>
<tr><td></td><td></td><td>testDeleteWithoutPermissions</td></tr>
<tr><td></td><td></td><td>testDeleteThenUpdate</td></tr>
<tr><td></td><td></td><td>testSelectNested</td></tr>
<tr><td></td><td></td><td>testSelectWideCharacters</td></tr>
<tr><td></td><td></td><td>testSelectLargeData</td></tr>
</table>"""

SECTIONS = [
    (3, "Introduction", INTRO, []),
    (3, "Quality Control",
     """\n<p>Large projects are rarely finished at feature-complete: there are always bugs to find
and fix, during and after main development. Understanding the shared responsibility of quality
control and the life cycle of a bug is essential to performing well in a group.</p>
<p><b>Whose responsibility is testing?</b> Organizations differ: in a small startup, testing may
be the individual developers' job, or everyone pitches in to break the product before release;
in larger organizations a full-time QA staff qualifies releases against a set of criteria
&mdash; yet some testing still lands on developers. Even where developers have no formal
testing role, know your responsibilities in the larger QA process.</p>
<p><b>The life cycle of a bug.</b> All good engineering groups accept that bugs occur before
and after release. Figure 30.1 shows a formal process: QA files the bug; the reporting software
notifies the development manager, who sets priority and assigns the module owner; the owner
accepts, or explains that the bug belongs elsewhere/is invalid, so the manager reassigns. Once
the rightful owner fixes it and marks it &ldquo;fixed,&rdquo; the QA engineer verifies the bug
no longer exists and closes it &mdash; or reopens it if still present. Figure 30.2 shows a less
formal approach: anybody files a bug with an initial priority and module; the module owner
accepts or reassigns it; after the fix, developers and QA divide up the fixed bugs and verify
each in the current build. The release is ready when all bugs are &ldquo;closed.&rdquo;</p>""", []),
    (4, "Bug-Tracking Tools",
     """\n<p>From informal spreadsheet- or e-mail-based schemes to expensive third-party software,
the right solution depends on group size, software nature, and desired formality. Free
open-source options exist &mdash; the most popular, Bugzilla (bugzilla.org), was written by the
authors of the Mozilla and Firefox browsers and now rivals commercial packages. A few of its
features: customizable per-bug settings (priority, component, status), e-mail notification of
new reports or changes, and report management down to reassigning and tracking every state
change.</p>""", []),
    (3, "Unit Testing",
     """\n<p>Unit testing is one of the simplest and most useful types of testing: small pieces of
code that make sure an individual piece of functionality works &mdash; the easiest and most
effective way to increase the quality of your own code.</p>""", []),
    (4, "Approaches to Unit Testing",
     """\n<p>It's hard to go wrong with unit tests, unless you don't write them or write them
poorly: more tests &rarr; more coverage &rarr; fewer bugs falling through the cracks.
Methodologies differ: Extreme Programming (Chapter 28) says write tests <i>before</i> the code
&mdash; it solidifies requirements and gives a metric for &ldquo;done&rdquo; &mdash; but that
can be tricky; a softer approach designs tests up front and implements them later. In some
groups the subsystem's author doesn't write its tests (you may subconsciously work around known
problems or test only what you know works) &mdash; coordination-heavy, but it guarantees more
effective tests. <b>Code coverage</b> measures how much code the tests execute; tools like gcov
report the percentage, and a properly tested piece of code reaches 100% path coverage.
Research any tool's definitions: is a single-line <code>if</code> covered when its body never
ran? How are templates counted? Is branch coverage supported?</p>""", []),
    (4, "The Unit Testing Process",
     """\n<p>Unit testing starts before any code is written: keeping testability in mind influences
design, and even if you don't write tests first, consider what tests you'll provide during
design. Break the task into well-defined chunks, each with test-validated criteria &mdash; e.g.,
build and test the database class's insert functionality first, then updates, deletes, selects.
The earlier a bug is detected, the less it costs: found during unit testing it's fixed
immediately; found by QA it costs a full extra cycle; found by a customer, even more. And
consider unit tests part of the implementation: when you modify code, write new tests and
re-evaluate the old ones &mdash; when bugs are fixed, add targeted tests (regression
tests).</p>
<p><b>WARNING</b> Unit tests are part of the subsystem that they are testing. As you enhance
and refine the subsystem, enhance and refine the tests.</p>""", []),
    (4, "Define the Granularity of Your Tests",
     """\n<p>Writing unit tests takes time &mdash; and skipping them to hit deadlines backfires in
the long run. Test <i>granularity</i> refers to scope: start with a few large-grained tests for
a database class, then add medium- and fine-grained tests covering error conditions, different
input data sets, and different modes of operation (Table below). Initial choices aren't set in
stone: a proof-of-concept class may need only a few tests now; once international-character
support appears, it deserves targeted tests.</p>""",
     [("Note", "<b>Test granularity:</b> each successive column brings in more-specific tests (database class example)." + TABLE_GRANULARITY)]),
    (4, "Brainstorm the Individual Tests",
     """\n<p>With experience you'll gain an intuition for what deserves a test (the best testers'
tests are organized and frequently modified). Until then, brainstorm: What was this code
written to do? How would each function typically be called? What preconditions could the caller
violate? How could each function be misused? What data is expected as input &mdash; and what is
<i>not</i>? What are the edge cases or exceptional conditions? Then organize the ideas into
categories &mdash; for the database class: <b>basic</b>, <b>error</b>, <b>localization</b>,
<b>bad input</b>, and <b>complicated</b> tests. Categorizing makes tests easier to identify and
augment, and reveals weakly tested areas.</p>
<p><b>WARNING</b> It's easy to write a massive number of simple tests, but don't forget about
the more complicated cases!</p>""", []),
    (4, "Create Sample Data and Results",
     """\n<p>The most common trap: matching the test to the behavior of the code instead of using
the test to validate the code. If a definite select fails, is the code wrong or the test? It's
tempting to &ldquo;fix&rdquo; the test &mdash; usually wrong. Understand the inputs and
expected output <i>before</i> trying the test. For an encryption module, don't run it first and
lock in whatever it printed &mdash; that proves nothing. Encrypt the text independently to get
an accurate expected result; if the algorithm is a third-party black box, at least assert
identities like <code>decrypt(encrypt(x)) == x</code> and <code>encrypt(a) != encrypt(b)</code>
for a&nbsp;&ne;&nbsp;b.</p>
<p><b>WARNING</b> Decide on the correct output for your test before you ever run the
test.</p>""", []),
    (4, "Write the Tests",
     """\n<p>Implementation varies by framework (the Microsoft Visual C++ Testing Framework is
covered below), but the guidelines hold: test only one thing per test (a failure points at
specific functionality); be specific inside the test (exception thrown or wrong value?); use
logging extensively (future failures come with insight); keep tests atomic and isolated
&mdash; never depend on earlier tests; use stubs or mocks (same interface as the subsystem
they simulate) when a test needs other subsystems &mdash; a mock database needs no real
connection, and can even simulate error conditions that are hard to trigger for real; and
review unit tests alongside code in code reviews, pointing out where more tests could go. Unit
tests are small and simple &mdash; a single test usually takes minutes, making testing one of
the most productive uses of your time.</p>""", []),
    (4, "Run the Tests",
     """\n<p>Run a test right away &mdash; the joy of a screen full of passing tests shouldn't be
minimized; it's the easiest quantitative proof your code is (as far as you know) correct. Even
writing tests first: run them immediately to prove they fail before the code exists. If all
tests pass before coding, something's wrong with the tests. If code is done and tests still
fail, keep debugging until the code is correct &mdash; do not simply change the tests to
match.</p>""", []),
    (4, "Unit Testing in Action",
     """\n<p>The chapter's running example tests the <code>ObjectPool</code> class template from
Chapter 29 (a trimmed interface) using the Microsoft Visual C++ Testing Framework, included
with most editions of Visual Studio. The steps: create a new project and add a unit test
project (File &rsaquo; Add &rsaquo; New Project &rsaquo; Test), delete the wizard's generated
&lt;ProjectName&gt;.cpp, disable precompiled headers, and add <code>ObjectPoolTest.h</code> /
<code>ObjectPoolTest.cpp</code>. Tests are grouped into <i>test classes</i>; the framework
discovers tests automatically through its macro syntax. <code>TEST_CLASS_INITIALIZE</code> /
<code>TEST_CLASS_CLEANUP</code> register setUp/tearDown functions (empty definitions suffice
for these isolated tests).</p>
<p><b>NOTE</b> In real-world scenarios, you usually divide the testing code and the code you
want to test into separate projects.</p>""", []),
    (4, "Writing the First Test",
     """\n<p>Add a <code>TEST_METHOD(testSimple)</code> declaration to the class and implement it
in the .cpp using <code>Assert</code> from the
<code>Microsoft::VisualStudio::CppUnitTestFramework</code> namespace &mdash; e.g.
<code>Assert::IsTrue(0 &lt; 1)</code>. That's a full (if trivial) first test; the Test Explorer
lists it as soon as the project builds (Figure 30.4).</p>""", []),
    (4, "Building and Running Tests",
     """\n<p>After building, the Test Explorer's Run button executes the tests: green checks for
passing tests with their durations (Figure 30.5). Change the assertion to something false and
run again: the test fails, and the Test Detail Summary shows the message (&ldquo;Assert
failed&rdquo;) and a stack trace with hyperlinks to the offending lines (Figure 30.6).</p>""", []),
    (4, "Negative Tests",
     """\n<p>Tests shouldn't only verify the happy path. <code>Assert::ExpectException&lt;T&gt;()</code>
runs a callable and passes only when it throws exactly the expected exception type &mdash;
e.g., verifying that a function really throws <code>std::invalid_argument</code>.</p>""", []),
    (4, "Adding the Real Tests",
     """\n<p>Now the real suite for <code>ObjectPool&lt;Serial&gt;</code>, where <code>Serial</code>
hands out incrementing serial numbers (0, 1, 2, &hellip;) so objects are distinguishable. The
tests follow the IF/WHEN/THEN comment style: <b>testCreation</b> (creating a pool throws
nothing), <b>testAcquire</b> (an acquired object is valid), <b>testExclusivity</b> (20
acquisitions produce 20 distinct serial numbers), and <b>testRelease</b> (acquire 10 objects,
remembering raw pointers, release them, acquire 10 again &mdash; the new addresses must be
exactly the old ones, proving objects are reused). Remembering raw pointers only in the test is
fine &mdash; the test verifies internal behavior deliberately.</p>""", []),
    (4, "Debugging Tests",
     """\n<p>The framework makes debugging failing tests easy: the Test Explorer shows a stack
trace captured at failure time with hyperlinks to the offending lines. To inspect live state,
set a breakpoint in the test, right-click it in Test Explorer, and choose Debug &mdash; the
selected tests run in the debugger and break at your breakpoint; then step through as
usual.</p>""", []),
    (4, "Basking in the Glorious Light of Unit Test Results",
     """\n<p>Six passing tests (Figure 30.7) are just the tip of the iceberg. More ideas: add a
<code>capacity()</code> member to <code>ObjectPool</code> (objects handed out + still available
without new allocation, like <code>vector::capacity()</code>) and verify the pool always grows
by double. There is no end to the tests you could write &mdash; and that's the best thing about
them. Wondering how code reacts to some situation? That's a unit test. A problematic area?
Increase coverage there. Want the client's perspective? Write tests against your planned
interface &mdash; it may uncover use cases and error conditions before you implement.</p>""", []),
    (3, "Fuzz Testing",
     """\n<p>Fuzz testing (fuzzing) has a fuzzer automatically generate random input data to find
unhandled edge cases. A recipe describes how valid input is structured; clearly malformed input
gets rejected immediately by the parser, so the fuzzer's job is to generate input that is
<i>not</i> obviously wrong &mdash; plausible enough to pass the parser but capable of
triggering faulty logic deeper in execution. Random generation needs lots of resources to cover
the input space; running fuzz scenarios in the cloud is one option. Libraries: libFuzzer
(llvm.org) and honggfuzz (github.com/google/honggfuzz).</p>""", []),
    (3, "Higher-Level Testing",
     """\n<p>Unit tests are the best first line of defense, but only part of the larger testing
process. Higher-level tests focus on how pieces of the product work together &mdash; harder to
write because it's less clear what tests are needed, but you can't claim the program works
until you've tested the pieces together.</p>""", []),
    (4, "Integration Tests",
     """\n<p>An integration test covers areas where components meet &mdash; usually two or more
classes, often written by two different programmers. Writing one often reveals important
incompatibilities between designs.</p>""", []),
    (4, "Sample Integration Tests",
     """\n<p>There are no hard-and-fast rules for which integration tests to write; some
examples:</p>
<p><b>Readers and writers to a shared resource.</b> A stock-trading program with a queue of
buy/sell requests: unit-test the queue class to death and you still don't know whether the
real components' assumptions hold. A good integration test drives the queue through the actual
request-receiving and trade-performing components with sample orders.</p>
<p><b>Wrapper around a third-party library.</b> Your object-oriented wrapper around a database
connection library (adding caching or a friendlier interface) is a crucial integration point:
the wrapper makes misuse possible &mdash; writing a wrapper is good; writing one that
introduces bugs is a disaster.</p>""", []),
    (4, "Integration Testing Techniques",
     """\n<p>The line between integration and unit tests is fine &mdash; if a unit test starts
touching another component, is it an integration test? The answer is moot: a good test is a
good test. What matters is that the test exercises real use of the combination, not just one
piece.</p>""", []),
    (4, "System Tests",
     """\n<p>System tests operate at an even higher level: the program as a whole, often with a
virtual user simulating a human. File-processing applications without user interaction can be
tested much like unit and integration tests; graphical programs may need the virtual-user
approach; server applications may need stub clients simulating network traffic. Like the lower
levels, an individual system test performs a specific task and expects a specific result
&mdash; e.g., a graphics program's system test importing an image, applying a filter, and
comparing against a golden reference. The important part: testing real use of the program, not
just a piece of it.</p>""", []),
    (4, "Regression Tests",
     """\n<p>Regression testing is a concept more than a type: once a feature works, new features
and changes conspire to break it. Regression tests are sanity checks for features that are more
or less complete &mdash; a well-written one stops passing the moment a change breaks the
feature. Options range from manual QA walkthroughs of every previous-release feature
(thorough, not scalable), through fully automated virtual-user systems (a scripting challenge;
packages exist), to <b>smoke testing</b>: a subset of the most important features, run first
&mdash; if something broke, it shows up right away. (The term comes from electronics: after
building a circuit, plug it in and see if smoke comes out.)</p>
<p>Some bugs are nightmares &mdash; terrifying and recurring. Write regression tests for bugs
you fix: they prove the fix and raise an alert if the bug returns (a rolled-back change, a bad
merge). When such a test fails, it's easy to fix: it can refer to the original bug number and
how it was fixed the first time.</p>""", []),
    (3, "Tips for Successful Testing",
     """\n<p>Testing roles and styles vary; a few hard-won tips:</p>
<ul>
<li><b>Design your automated test system.</b> A system running constantly detects failures
quickly; one that e-mails engineers automatically &mdash; or loudly plays show tunes when
something fails &mdash; increases problem visibility.</li>
<li><b>Don't forget stress testing.</b> A database access class can pass every unit test and
still fall down under several dozen simultaneous threads. Test under the most extreme
conditions the real world could impose.</li>
<li><b>Test on a variety of platforms</b> &mdash; or one mirroring the customer's system.
Virtual machines let you run several platforms on one machine.</li>
<li><b>Inject faults on purpose.</b> Tests can delete a file while it is being read, or
simulate a network outage mid-operation.</li>
<li><b>Bugs and tests are closely related.</b> Prove bug fixes with regression tests; a test's
comment can refer to the original bug number.</li>
<li><b>Don't remove failing tests.</b> When a co-worker is slaving over that bug and finds out
you removed the test, he will come looking for you.</li>
</ul>
<p><b>WARNING</b> The most important tip: testing <i>is</i> part of software development. Accept
that before you start coding, and it won't be as unexpected when the feature is finished but
the work of proving it works remains.</p>""", []),
    (3, "Summary",
     """\n<p>This chapter covered what every professional programmer should know about testing.
Unit testing is the easiest, most effective way to raise your code's quality; higher-level
tests cover use cases, cross-module synchronicity, and protection against regressions. You can
now confidently design, create, and review tests at various levels &mdash; and with bugs found,
Chapter 31, &ldquo;Conquering Debugging,&rdquo; teaches how to fix them.</p>""", []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but if
stuck, first reread parts of this chapter to try to find an answer yourself.</p>
<p><b>Exercise 30-1</b> &mdash; What are the three types of testing?</p>
<p><b>Exercise 30-2</b> &mdash; Make a list of unit tests that you can think of for the
<code>Foo</code> class shown in the panel below (a class whose constructor throws
<code>invalid_argument</code> if a&nbsp;&ge;&nbsp;b).</p>
<p><b>Exercise 30-3</b> &mdash; If you are using Visual C++, implement the unit tests that
you've listed in Exercise 30-2 using the Visual C++ Testing Framework.</p>
<p><b>Exercise 30-4</b> &mdash; Suppose you have written a function to calculate the factorial
of a number (n! is the product of all numbers 1 to n; 3! = 1&times;2&times;3). Following this
chapter's advice, you write a unit test verifying that the code produces 36288000 for 10!.
What do you think of such a unit test?</p>""", []),
]

FIGURES = {
    "Quality Control": [
        ("work/ch30/images/fig30_1_bug_flow.png",
         "FIGURE 30.1: A formal bug process: QA files the report, the manager sets priority and "
         "assigns a module owner, the owner accepts or rejects, the fix is verified by QA, and "
         "the bug is closed or re-opened."),
        ("work/ch30/images/fig30_2_informal_flow.png",
         "FIGURE 30.2: A less formal bug workflow: anybody files a bug with priority and module; "
         "the module owner accepts or reassigns; fixed bugs are verified before the release."),
    ],
    "Bug-Tracking Tools": [
        ("work/ch30/images/fig30_3_qa_flow.png",
         "FIGURE 30.3: Bugzilla's Enter Bug form: product, component, version, severity, "
         "summary, and description for a new bug report."),
    ],
    "Writing the First Test": [
        ("work/ch30/images/fig30_4_test_explorer.png",
         "FIGURE 30.4: The Test Explorer lists ObjectPoolTest::testSimple before it has run."),
    ],
    "Building and Running Tests": [
        ("work/ch30/images/fig30_5_test_run.png",
         "FIGURE 30.5: A passing test: green check marks and durations in the Test Explorer."),
        ("work/ch30/images/fig30_6_test_output.png",
         "FIGURE 30.6: A failing test: the Test Detail Summary shows the Assert failed message "
         "and a stack trace linking to the offending line."),
    ],
    "Basking in the Glorious Light of Unit Test Results": [
        ("work/ch30/images/fig30_7_debugging.png",
         "FIGURE 30.7: The full ObjectPoolTest suite passing: testAcquire, testCreation, "
         "testException, testExclusivity, testRelease, and testSimple."),
    ],
}
