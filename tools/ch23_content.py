"""Chapter 23: Random Number Facilities
Book pages 931-941 (book's printed 879-889). Source of truth: work/ch23/ (prose.txt, code_blocks.json).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
Tables: predefined generators. Figures: uniform + normal histograms.
"""

INTRO = """
<p>This chapter discusses how to generate random numbers in C++. Generating good random numbers
in software is complex; the chapter skips the mathematical formulas but explains how to use the
Standard Library&rsquo;s functionality. The random number library (defined in
<code>&lt;random&gt;</code>, namespace <code>std</code>) generates numbers using different
algorithms and distributions, and has three big components: <strong>engines</strong> (generate
the actual random numbers and store the state for subsequent ones),
<strong>distributions</strong> (determine the range of generated numbers and how they are
mathematically distributed within that range), and <strong>engine adapters</strong> (modify the
results of an associated engine). Before the modern library, the old C-style mechanism and its
problems are briefly explained.</p>
"""

SECTIONS = [
    (3, "C-Style Random Number Generation", """
<p>Before C++11, random numbers came from the C-style <code>srand()</code> and
<code>rand()</code> functions. <code>srand()</code> was called once to initialize &mdash;
<em>seed</em> &mdash; the generator, usually with the current system time
(<code>time()</code> from <code>&lt;ctime&gt;</code> returns the system time, usually seconds
since the system&rsquo;s epoch). Then <code>rand()</code> generated numbers in the range 0 to
<code>RAND_MAX</code> (at least 32,767; on GCC 2,147,483,647 = INT_MAX, so the range formula
uses <code>1UL</code> to prevent overflow &mdash; see the <code>getRandom()</code> panel).
Problems: the low-order bits of <code>rand()</code> are often not very random (a 1&ndash;6 die
roll is poor), you cannot exceed <code>RAND_MAX</code>, and you cannot change the distribution
of the generated numbers. It&rsquo;s highly recommended to stop using <code>srand()</code>/
<code>rand()</code> and use the <code>&lt;random&gt;</code> classes instead.</p>
""", [
    ('Warning', """<p>Use a good-quality seed for a software-based random number generator:
initializing with the same seed every time produces the same sequence of random numbers every
time &mdash; which is why the seed is usually the current system time.</p>"""),
    ('Note', """<p>Software-based random number generators can never generate truly random
numbers. They are therefore called pseudorandom number generators (PRNGs) because they rely on
mathematical formulas to give the impression of randomness.</p>"""),
]),

    (3, "Random Number Engines", """
<p>The first component of the modern library is a random number <em>engine</em>, responsible for
generating the actual random numbers. The available engines:</p>
<ul class="chapter-bullets">
  <li><strong><code>random_device</code></strong> &mdash; not software-based: it requires
  hardware attached to your computer generating truly non-deterministic random numbers via the
  laws of physics (e.g. counting alpha particles of a radioactive isotope&rsquo;s decay, or
  measuring the noise of reverse-biased diodes). If no such device exists,
  <code>random_device</code> is free to use a software algorithm &mdash; the library
  designer&rsquo;s choice. Its <code>entropy()</code> member returns 0.0 for a software PRNG and
  a non-zero estimate of the hardware device&rsquo;s entropy otherwise. It&rsquo;s much slower
  than a pseudorandom engine &mdash; for many random numbers, seed a PRNG engine with it
  instead.</li>
  <li><strong>Linear congruential engine</strong> &mdash; minimal memory (a single integer
  holds the state), period up to 2^64 but usually less; not for high-quality needs.</li>
  <li><strong>Mersenne twister</strong> &mdash; highest quality of the three: its period is a
  Mersenne prime (one less than a power of two), much bigger than the linear
  congruential&rsquo;s. <code>mt19937</code> has a period of 2^19937&minus;1 and a state of 625
  integers (2.5 kilobytes), and is one of the fastest engines.</li>
  <li><strong>Subtract with carry engine</strong> &mdash; a state of ~100 bytes, but lower
  quality than the Mersenne twister and slower.</li>
</ul>
<p>The pseudorandom engines take many mathematical parameters (see the
<code>mersenne_twister_engine</code> panel &mdash; 14 of them, all magic unless you understand
the algorithm). Don&rsquo;t modify them; use the predefined aliases such as
<code>mt19937</code>.</p>
""", []),

    (3, "Random Number Engine Adapters", """
<p>An engine <em>adapter</em> modifies the result of an associated engine (the
<em>base</em> engine) &mdash; an example of the adapter pattern (Chapter 33). Three adapter
templates exist (see the panel):</p>
<ul class="chapter-bullets">
  <li><strong><code>discard_block_engine</code></strong> &mdash; generates <code>p</code> numbers
  from the base engine, discards <code>p-r</code> of them, and returns the remaining
  <code>r</code>.</li>
  <li><strong><code>independent_bits_engine</code></strong> &mdash; produces numbers with a
  given number of bits <code>w</code> by combining several base-engine numbers.</li>
  <li><strong><code>shuffle_order_engine</code></strong> &mdash; delivers the base engine&rsquo;s
  numbers in a different order, using an internal table of size <code>k</code>: each request
  randomly picks a table entry and replaces it with a fresh base-engine number.</li>
</ul>
""", []),

    (3, "Predefined Engines and Engine Adapters", """
<p>Don&rsquo;t specify your own parameters for pseudorandom engines and adapters &mdash; use one
of the standard predefined generators below, all in <code>&lt;random&gt;</code>. Their template
arguments are complicated but need not be understood to use them.</p>
<table class="booktable">
<tr><th>Predefined generator</th><th>Class template</th></tr>
<tr><td><code>minstd_rand0</code></td><td><code>linear_congruential_engine</code></td></tr>
<tr><td><code>minstd_rand</code></td><td><code>linear_congruential_engine</code></td></tr>
<tr><td><code>mt19937</code></td><td><code>mersenne_twister_engine</code></td></tr>
<tr><td><code>mt19937_64</code></td><td><code>mersenne_twister_engine</code></td></tr>
<tr><td><code>ranlux24_base</code></td><td><code>subtract_with_carry_engine</code></td></tr>
<tr><td><code>ranlux48_base</code></td><td><code>subtract_with_carry_engine</code></td></tr>
<tr><td><code>ranlux24</code></td><td><code>discard_block_engine</code></td></tr>
<tr><td><code>ranlux48</code></td><td><code>discard_block_engine</code></td></tr>
<tr><td><code>knuth_b</code></td><td><code>shuffle_order_engine</code></td></tr>
<tr><td><code>default_random_engine</code></td><td>Implementation-defined (compiler dependent)</td></tr>
</table>
""", []),

    (3, "Generating Random Numbers", """
<p>First create an engine instance &mdash; preferably one of the predefined engines. A
software-based engine must be seeded; modern C++ recommends generating the seed with a
<code>random_device</code> (with a time-based fallback if its entropy is uncertain), as in the
seeding panel. Next define a <em>distribution</em>: a mathematical formula describing how
numbers are distributed within a range (the panels use
<code>uniform_int_distribution&lt;int&gt; { 1, 99 }</code>). To generate a number, call the
distribution&rsquo;s function call operator with the engine as argument.</p>
<ul class="chapter-bullets">
  <li><strong><code>std::bind()</code> (Chapter 19).</strong> Binding the engine to the
  distribution produces a <code>generator()</code> callable without arguments; combined with
  <code>ranges::generate()</code> it fills a vector of ten elements with random numbers.</li>
  <li><strong>Passing generators around.</strong> Since the exact type of
  <code>bind()</code>&rsquo;s return is unknown, pass it to <code>fillVector()</code> as a
  <code>std::function&lt;int()&gt;</code> parameter, as a constrained template
  (<code>template &lt;invocable T&gt;</code>), or with the abbreviated
  <code>const auto&amp;</code> syntax.</li>
</ul>
""", [
    ('Note', """<p>Remember that the <code>generate()</code> algorithm overwrites existing
elements and does not insert new elements: size the vector first (e.g. via the constructor),
then call <code>generate()</code>.</p>"""),
    ('Warning', """<p>The random number generators are not thread safe. To generate random
numbers in multiple threads, create a generator in each thread; do not share one generator
among threads (multithreading is Chapter 27).</p>"""),
]),

    (3, "Random Number Distributions", """
<p>A distribution is a mathematical formula describing how numbers are distributed within a
range; the library provides the distributions below to use with pseudorandom engines. The
listings are compacted: the first line of each is the name and class template parameters, the
next lines one representative constructor &mdash; consult a Standard Library reference for all
constructors and member functions. The <strong>uniform</strong> distributions
(<code>uniform_int_distribution</code>, <code>uniform_real_distribution</code>) spread values
evenly over a range; the <strong>Bernoulli</strong> group (<code>bernoulli_distribution</code>
for Booleans; <code>binomial</code>, <code>geometric</code>,
<code>negative_binomial</code> for non-negative integers) follows discrete probability
distributions; the <strong>Poisson</strong> group (<code>poisson</code>,
<code>exponential</code>, <code>gamma</code>, <code>weibull</code>,
<code>extreme_value</code>) generates non-negative integer/real values by discrete probability
distributions; the <strong>normal</strong> group (<code>normal</code>,
<code>lognormal</code>, <code>chi_squared</code>, <code>cauchy</code>,
<code>fisher_f</code>, <code>student_t</code>) models bell-curve-style distributions; and the
<strong>sampling</strong> distributions (<code>discrete_distribution</code>,
<code>piecewise_constant_distribution</code>, <code>piecewise_linear_distribution</code>)
sample from explicit weightings.</p>
<p>Distributions are easiest to understand graphically. The example generates one million
random numbers between 1 and 99, counts each in a <code>map</code> histogram, and writes the
result to a semicolon-separated CSV file for a spreadsheet. Figure 23.1 shows the result: every
number 1&ndash;99 is chosen around 10,000 times &mdash; a uniform distribution. Switching to
<code>normal_distribution&lt;double&gt; { 50, 10 }</code> (and casting the double result to
<code>int</code>) gives Figure 23.2: values concentrate around the center &mdash; 50 is chosen
~40,000 times, values like 20 and 80 only ~500 times.</p>
""", []),

    (3, "Summary", """
<p>This chapter showed how to use the Standard Library&rsquo;s random number generation library
to generate good-quality random numbers, and how to change the distribution of generated
numbers over a range. The next chapter &mdash; the last of Part 3 &mdash; introduces additional
vocabulary types used often in day-to-day coding.</p>
""", []),

    (3, "Exercises", """
<p>By solving the following exercises you can practice the material discussed in this chapter.
Solutions are available with the code download on the book&rsquo;s website
(www.wiley.com/go/proc++6e); if you are stuck, first reread parts of this chapter.</p>
<ul class="chapter-bullets">
  <li><strong>Exercise 23-1.</strong> Write a loop asking whether to throw dice. If yes, throw
  a die twice with a uniform distribution and print both numbers; if no, stop. Use the standard
  <code>mt19937</code> engine, created &mdash; not in the using function &mdash; by a
  <code>createDiceValueGenerator()</code> function that returns the generator object.</li>
  <li><strong>Exercise 23-2.</strong> Modify Exercise 23-1 to use a <code>ranlux48</code>
  engine instead of the Mersenne twister.</li>
  <li><strong>Exercise 23-3.</strong> Modify Exercise 23-1 to adapt the <code>mt19937</code>
  engine with a <code>shuffle_order_engine</code> adapter.</li>
  <li><strong>Exercise 23-4.</strong> Take the histogram-generating source from this chapter
  (Ch23\\01_Random, files 07_uniform_int_distribution.cpp / 08_normal_distribution.cpp) and
  experiment with different distributions, plotting the graphs in a spreadsheet.<br>
  <strong>Bonus:</strong> besides exporting to CSV, draw the histogram on the console using
  characters.</li>
</ul>
""", []),
]

FIGURES = {
    "Random Number Distributions": [
        ("work/ch23/images/fig23_1_uniform_histogram.png",
         "FIGURE 23.1: Histogram of one million uniformly distributed random numbers between 1 and 99 &mdash; every value is chosen around 10,000 times."),
        ("work/ch23/images/fig23_2_normal_histogram.png",
         "FIGURE 23.2: Histogram of a normal distribution (mean 50, standard deviation 10) &mdash; values concentrate around the center: 50 is chosen ~40,000 times, 20 and 80 only ~500 times."),
    ],
}

SUMMARY = (
    "Random numbers with <random>: the three components (engines that generate numbers and "
    "store state, distributions that shape the range and spread, engine adapters that modify a "
    "base engine); why srand()/rand() is bad (poor low-order bits, RAND_MAX cap, no "
    "distributions, same seed = same sequence) and that all software generators are PRNGs; "
    "random_device with entropy() for hardware randomness and seeding; the three pseudorandom "
    "engines (linear congruential, Mersenne twister mt19937 period 2^19937-1, subtract with "
    "carry); the discard_block/independent_bits/shuffle_order adapters; the predefined "
    "generators table (minstd_rand0..knuth_b, default_random_engine); generating numbers with "
    "an engine + distribution, std::bind() to make a generator() callable, ranges::generate() "
    "to fill vectors, and passing generators as std::function/invocable template/auto; "
    "thread-unsafe generators; and the distribution families (uniform, Bernoulli, Poisson, "
    "normal, sampling) with uniform vs normal histograms."
)

EXERCISES = [
    "23-1: Dice-throwing loop with mt19937 via createDiceValueGenerator().",
    "23-2: Same with a ranlux48 engine.",
    "23-3: Same with shuffle_order_engine wrapping mt19937.",
    "23-4: Experiment with histogram graphs of distributions (bonus: ASCII histogram).",
]
