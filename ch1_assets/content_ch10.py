"""Chapter 10 (Proxy Objects and Lazy Evaluation, pp. 305–323) of C++ High
Performance, 2nd Edition — section content for the chapter1-summary.html build."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

CODE_RE = re.compile(r"(?s)```(.*?)```")
LISTING_RE = re.compile(r"(?:Listing (\d+\.\d+): (.*?)\n)?```(.*?)```")
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
CODESPAN_RE = re.compile(r"`([^`\n]+)`")
FIG_RE = re.compile(r"(Figure \d+\.\d+)")


def _embed_image(path: str) -> str:
    ext = os.path.splitext(path)[1].lstrip(".").lower()
    mime = "png" if ext == "png" else "jpeg"
    with open(path, "rb") as f:
        data = f.read()
    import base64
    return "data:image/%s;base64,%s" % (mime, base64.b64encode(data).decode("ascii"))


def _inline(text: str) -> str:
    t = CODESPAN_RE.sub(lambda m: "<code>%s</code>" % m.group(1), text)
    t = FIG_RE.sub(r'<em class="figref">\1</em>', t)
    t = BOLD_RE.sub(r"<strong>\1</strong>", t)
    return t


CH10_BODY = r"""<section id="ch10-overview">
<h2>100 · Chapter 10 overview — Proxy Objects and Lazy Evaluation (p. 305)</h2>
<p><strong>What the chapter is about.</strong> Using <em>proxy objects</em> and
<em>lazy evaluation</em> to postpone work until it is really required — optimizations
happen <em>under the hood</em> of a library while the interface the user sees stays
intact. Exposing every optimization as its own function would bloat the code base and
force every user to become an expert; proxies keep the code "both optimized and
readable".</p>
<p>The chapter covers: <strong>lazy and eager evaluation</strong>;
<strong>using proxy objects to avoid superfluous computations</strong> (a string
concatenation that never allocates, a <code>sqrt()</code> that never runs); and
<strong>overloading operators when working with proxy objects</strong> — including the
pipe operator as an "extension method".</p>
</section>

<section id="ch10-lazy">
<h2>101 · Lazy versus eager evaluation (pp. 306–307)</h2>
<p><strong>Lazy evaluation</strong> postpones an operation until its result is really
needed; the opposite — doing work right away — is <strong>eager evaluation</strong>.
Eager evaluation can construct values that are <em>never used</em>.</p>
<p>The book's demo: a game whose <code>ScoreView</code> displays the score with an
optional bonus image. Eager <code>display()</code> requires a fully loaded
<code>Image</code>; lazy <code>display()</code> accepts a <em>function</em> that is only
called if the bonus image is actually needed:</p>
<div class="code"><span class="code-label">Listing 10.1 — eager vs lazy display() (book pp. 306–307)</span><pre><code>class Image { /* ... */ };                   // Buffer with JPG data
auto load(std::string_view path) -&gt; Image;   // Load image at path
class ScoreView {
public:
  // Eager, requires loaded bonus image
  void display(const Image&amp; bonus);
  // Lazy, only load bonus image if necessary
  void display(std::function&lt;Image()&gt; bonus);
  // ...
};

// Eager — ALWAYS loads the image, even if never shown:
const auto eager = load("/images/stars.jpg");
score.display(eager);

// Lazy — loads only if the ScoreView really needs the bonus:
auto lazy = [] { return load("/images/stars.jpg"); };
score.display(lazy);</code></pre></div>
<p>The lazy version loads nothing until the bonus is required — yet the code reads
almost the same as the eager one. <strong>Hiding the fact that code evaluates lazily</strong>
is exactly what proxy objects are for.</p>
</section>

<section id="ch10-proxy">
<h2>102 · Proxy objects (p. 307)</h2>
<p><strong>Proxy objects</strong> are internal library objects <em>not intended to be
visible to the user</em>. Their tasks:</p>
<ul>
<li><strong>postpone operations until required</strong>, and</li>
<li><strong>collect the data of an expression</strong> until it can be evaluated and
optimized.</li>
</ul>
<p>Proxies "act in the dark": users handle expressions <em>as if the proxies were not
there</em>. That is how you encapsulate optimizations in a library while leaving its
interfaces intact. Eager evaluation's classic waste is <em>unnecessary construction</em>
— especially painful when objects are expensive (heap allocations, for example). The
first walkthrough: comparing concatenated strings <strong>without ever building the
concatenation</strong>.</p>
</section>

<section id="ch10-concat">
<h2>103 · Comparing concatenated strings with a proxy (pp. 307–312)</h2>
<p>The naïve code — and its problem: <code>(a + b)</code> constructs a whole temporary
string just to compare it:</p>
<div class="code"><span class="code-label">Listing 10.2 — the eager version (book p. 308)</span><pre><code>auto a = std::string{"Cole"};
auto b = std::string{"Porter"};
auto c = std::string{"ColePorter"};
auto is_equal = (a + b) == c;        // true — but a temporary
                                     // std::string was allocated</code></pre></div>
<figure class="fig"><img src="__FIG_10_1_CONCAT__" alt="Figure 10.1" loading="lazy">
<figcaption><strong>Figure 10.1</strong> — Concatenating two strings into a new string
(book p. 308).</figcaption></figure>
<p>A special-case function solves the performance problem but litters the code base.
The direct comparison without constructing anything:</p>
<div class="code"><span class="code-label">Listing 10.3 — is_concat_equal(): no temporary (book p. 308)</span><pre><code>auto is_concat_equal(const std::string&amp; a, const std::string&amp; b,
                     const std::string&amp; c) {
  return
    a.size() + b.size() == c.size() &amp;&amp;
    std::equal(a.begin(), a.end(), c.begin()) &amp;&amp;
    std::equal(b.begin(), b.end(), c.begin() + a.size());
}</code></pre></div>
<p>Performance win achieved — but "a code base littered with special-case convenience
functions is hard to maintain". The goal: <strong>the original syntax, with the
optimization hidden</strong>. Step 1 — a proxy that merely <em>holds references</em> to
the two strings, plus a wrapper type whose <code>operator+()</code> returns the proxy
instead of concatenating:</p>
<div class="code"><span class="code-label">Listing 10.4 — ConcatProxy + String::operator+ (book p. 309)</span><pre><code>struct ConcatProxy {
  const std::string&amp; a;
  const std::string&amp; b;
};

class String {
public:
  String() = default;
  String(std::string str) : str_{std::move(str)} {}
  std::string str_{};
};

auto operator+(const String&amp; a, const String&amp; b) {
   return ConcatProxy{a.str_, b.str_};   // NO concatenation here
}</code></pre></div>
<figure class="fig"><img src="__FIG_10_2_PROXY__" alt="Figure 10.2" loading="lazy">
<figcaption><strong>Figure 10.2</strong> — A proxy object representing the concatenation
of two strings (book p. 309).</figcaption></figure>
<p>Step 2 — the global <code>operator==()</code> routes the comparison through the
optimized helper, and the client code reads exactly like the eager version:</p>
<div class="code"><span class="code-label">Listing 10.5 — operator== completes the trick (book p. 310)</span><pre><code>auto operator==(ConcatProxy&amp;&amp; concat, const String&amp; str) {
  return is_concat_equal(concat.a, concat.b, str.str_);
}

auto a = String{"Cole"};
auto b = String{"Porter"};
auto c = String{"ColePorter"};
auto is_equal = (a + b) == c;     // true — zero concatenations</code></pre></div>
<p><strong>The rvalue modifier</strong> (p. 310): <code>operator==()</code> accepts only
<code>ConcatProxy&amp;&amp; <em>rvalues</em></code>. Storing the proxy in a variable would
dangle — the temporary <code>String</code>s holding "Cole"/"Porter" are destroyed before
the comparison runs, and the proxy only holds references. Forcing the rvalue makes
<code>auto concat = a + b; concat == c;</code> <strong>fail to compile</strong>, saving
us from a likely runtime crash (an <code>std::move(concat)</code> cast could force it,
but that is not a realistic case).</p>
<p><strong>Assigning a concatenated proxy</strong> (p. 310) — when we <em>do</em> want
the materialized string, an implicit conversion does the work:</p>
<div class="code"><span class="code-label">Listing 10.6 — materializing the proxy (book pp. 310–311)</span><pre><code>struct ConcatProxy {
  const std::string&amp; a;
  const std::string&amp; b;
  operator String() const &amp;&amp; { return String{a + b}; }
};

String c = String{"Marc"} + String{"Chagall"};   // OK — rvalue proxy

auto c2 = String{"Marc"} + String{"Chagall"};
// c2 is a ConcatProxy — auto does NOT trigger the conversion;
// the result must be explicitly typed/cast to String.</code></pre></div>
<p><strong>Performance evaluation</strong> (pp. 311–312): Google Benchmark,
10,000 string pairs of length 50. Book results (gcc, Intel Core i7):
<strong>std::string 1.6 ms vs proxy String 0.04 ms — a 40× speedup</strong>; with short
strings (length 10) the speedup drops to ~20× because SSO (Chapter 7) avoids the heap
allocations the proxy eliminates.</p>
</section>

<section id="ch10-sqrt">
<h2>104 · Postponing sqrt computations (pp. 312–315)</h2>
<p>The second proxy postpones the "computationally heavy <code>std::sqrt()</code>" when
comparing 2D vector lengths. A simple vector class:</p>
<div class="code"><span class="code-label">Listing 10.7 — Vec2D v1 (book pp. 312–313)</span><pre><code>class Vec2D {
public:
  Vec2D(float x, float y) : x_{x}, y_{y} {}
  auto length() const {
    auto squared = x_*x_ + y_*y_;
    return std::sqrt(squared);
  }
private:
  float x_{};
  float y_{};
};

auto a = Vec2D{3, 4};
auto b = Vec2D{4, 4};
auto shortest = a.length() &lt; b.length() ? a : b;
auto length = shortest.length();
std::cout &lt;&lt; length; // Prints 5</code></pre></div>
<figure class="fig"><img src="__FIG_10_3_VECTORS__" alt="Figure 10.3" loading="lazy">
<figcaption><strong>Figure 10.3</strong> — Two 2D vectors of different lengths. The
length of vector a is 5 (book p. 313).</figcaption></figure>
<p><strong>The underlying mathematics</strong> (pp. 313–314):
<code>length = √(x² + y²)</code>, but when we only <em>compare</em> lengths, the
<strong>squared length</strong> <code>x² + y²</code> orders them identically — the
square root can be omitted entirely, and <code>std::sqrt()</code> "is a relatively slow
operation". Split the API first:</p>
<div class="code"><span class="code-label">Listing 10.8 — Vec2D split into length_squared() + length() (book p. 314)</span><pre><code>class Vec2D {
public:
  Vec2D(float x, float y) : x_{x}, y_{y} {}
  auto length_squared() const {
    return x_*x_ + y_*y_;
  }
  auto length() const {
    return std::sqrt(length_squared());
  }
private:
  float x_{};
  float y_{};
};</code></pre></div>
<p>A <code>min_length()</code> utility can then choose between the readable and the fast
comparator:</p>
<div class="code"><span class="code-label">Listing 10.9 — readable vs fast min_length() (book pp. 314–315)</span><pre><code>// Simple version using length() — readable:
auto min_length(const auto&amp; r) -&gt; float {
  assert(!r.empty());
  auto cmp = [](auto&amp;&amp; a, auto&amp;&amp; b) {
    return a.length() &lt; b.length();
  };
  auto it = std::ranges::min_element(r, cmp);
  return it-&gt;length();
}

// Fast version using length_squared() in the comparison:
auto min_length_fast(const auto&amp; r) -&gt; float {
  assert(!r.empty());
  auto cmp = [](auto&amp;&amp; a, auto&amp;&amp; b) {
    return a.length_squared() &lt; b.length_squared(); // Faster
  };
  auto it = std::ranges::min_element(r, cmp);
  return it-&gt;length(); // But remember to use length() here!
}</code></pre></div>
<p><strong>The optimal solution:</strong> the <em>syntax</em> of the first version with
the <em>performance</em> of the second. The team decides not to expose
<code>length_squared()</code> at all — instead <code>Vec2D::length()</code> returns an
intermediate hidden object (a <code>LengthProxy</code>) that avoids
<code>std::sqrt()</code> until it is really required.</p>
</section>

<section id="ch10-lengthproxy">
<h2>105 · Implementing the LengthProxy object (pp. 315–316)</h2>
<p><code>LengthProxy</code> stores the <em>squared</em> length — never exposed, so users
cannot mix squared and regular lengths. A hidden friend compares proxy-to-float
directly on the squares; defaulted C++20 comparisons handle proxy-to-proxy;
<code>operator float()</code> is the only way to get the real length:</p>
<div class="code"><span class="code-label">Listing 10.10 — LengthProxy (book p. 316)</span><pre><code>class LengthProxy {
public:
  LengthProxy(float x, float y) : squared_{x * x + y * y} {}
  bool operator==(const LengthProxy&amp; other) const = default;
  auto operator&lt;=&gt;(const LengthProxy&amp; other) const = default;
  friend auto operator&lt;=&gt;(const LengthProxy&amp; proxy, float len) {
    return proxy.squared_ &lt;=&gt; len*len;   // C++20
  }
  operator float() const {      // Allow implicit cast to float
    return std::sqrt(squared_);
  }
private:
  float squared_{};
};</code></pre></div>
<p>The <code>Vec2D</code> is rewritten so <code>length()</code> returns the proxy —
its public data members stay as the book prints them:</p>
<div class="code"><span class="code-label">Listing 10.11 — Vec2D::length() returns the proxy (book p. 316)</span><pre><code>class Vec2D {
public:
  Vec2D(float x, float y) : x_{x}, y_{y} {}
  auto length() const {
    return LengthProxy{x_, y_};    // Return proxy object
  }
  float x_{};
  float y_{};
};</code></pre></div>
</section>

<section id="ch10-compare">
<h2>106 · Comparing and measuring with LengthProxy (pp. 317–319)</h2>
<p>Clients write ordinary-looking code; under the hood the comparison runs on the
squares and <strong>never calls <code>sqrt()</code></strong>:</p>
<div class="code"><span class="code-label">Listing 10.12 — the comparison expanded (book p. 317)</span><pre><code>auto a = Vec2D{23, 42};
auto b = Vec2D{33, 40};
bool a_is_shortest = a.length() &lt; b.length();

// Expanded — these proxies are never visible from outside:
LengthProxy a_length = a.length();
LengthProxy b_length = b.length();
// Member operator&lt; on LengthProxy compares member squared_
auto a_is_shortest2 = a_length &lt; b_length;</code></pre></div>
<p>The "simple and efficient" <code>min_length()</code> now gets the optimization for
free — the programmer doesn't need to know it exists.</p>
<p><strong>Calculating the actual length</strong> (p. 318): the implicit conversion must
be <em>triggered</em>, so commit to a float — <code>auto</code> would name the proxy:</p>
<div class="code"><span class="code-label">Listing 10.13 — triggering operator float() (book p. 318)</span><pre><code>auto a = Vec2D{23, 42};
float len = a.length(); // Note, we cannot use auto here
// auto len = a.length();  // would be a LengthProxy!</code></pre></div>
<p><strong>Preventing misuse</strong> (pp. 318–319): an lvalue proxy could trigger
<code>sqrt()</code> repeatedly (<code>float f0 = len; float f1 = len;</code>). The fix:
qualify <code>operator float()</code> with <strong><code>&amp;&amp;</code></strong> — the
ref-qualifier works like <code>const</code>, but forces the member function to run only
on <em>temporaries</em>:</p>
<div class="code"><span class="code-label">Listing 10.14 — ref-qualified conversion (book pp. 318–319)</span><pre><code>operator float() const &amp;&amp; { return std::sqrt(squared_); }

auto a = Vec2D{23, 42};
auto len = a.length(); // len is a LengthProxy
float f = len;         // Doesn't compile: len is not an rvalue

float f2 = a.length(); // OK: operator float() on the rvalue
                       // (temporary proxy, converted once)</code></pre></div>
</section>

<section id="ch10-perf">
<h2>107 · Performance evaluation &amp; related techniques (pp. 319–321)</h2>
<p>The benchmark finds the minimum length of <strong>1,000</strong> random vectors,
comparing an always-<code>sqrt()</code> variant against the proxy version:</p>
<div class="code"><span class="code-label">Listing 10.15 — Vec2DSlow vs Vec2D benchmark (book pp. 319–320)</span><pre><code>struct Vec2DSlow {
  float length() const {                  // Always compute
    auto squared = x_ * x_ + y_ * y_;     // actual length
    return std::sqrt(squared);            // using sqrt()
  }
  float x_, y_;
};

template &lt;typename T&gt;
void bm_min_length(benchmark::State&amp; state) {
  auto v = std::vector&lt;T&gt;{};
  std::generate_n(std::back_inserter(v), 1000, [] {
    auto x = static_cast&lt;float&gt;(std::rand());
    auto y = static_cast&lt;float&gt;(std::rand());
    return T{x, y};
  });
  for (auto _ : state) {
    auto res = min_length(v);
    benchmark::DoNotOptimize(res);
  }
}
BENCHMARK_TEMPLATE(bm_min_length, Vec2DSlow);
BENCHMARK_TEMPLATE(bm_min_length, Vec2D);</code></pre></div>
<p>Book results (Intel i7): <strong>Vec2DSlow 7,900 ns · Vec2D+LengthProxy 1,800 ns —
more than 4× faster</strong>, with the interface of <code>Vec2D</code> unchanged and
every client benefiting automatically.</p>
<div class="note"><strong>Side note — expression templates (book p. 320):</strong> a
related technique generates whole <em>expression trees</em> at compile time to avoid
temporaries — it is what makes linear-algebra libraries like <strong>uBLAS</strong> and
<strong>Eigen</strong> fast. See <em>The C++ Programming Language, 4th Edition</em> by
Bjarne Stroustrup for fused operations in a matrix class.</div>
</section>

<section id="ch10-operators">
<h2>108 · Creative operator overloading and proxy objects (pp. 321–322)</h2>
<p>Overloaded operators already power custom math types, streams
(<code>std::cout &lt;&lt; ...</code>), and the Ranges library's view composition:</p>
<div class="code"><span class="code-label">Listing 10.16 — ranges compose views with | (book p. 321)</span><pre><code>const auto r = {-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5};
auto odd_positive_numbers = r
  | std::views::filter([](auto v) { return v &gt; 0; })
  | std::views::filter([](auto v) { return (v % 2) == 1; });</code></pre></div>
<p><strong>The pipe operator as an extension method</strong> (p. 321): C#, Swift, and
JavaScript let you extend classes locally — C++ has <em>no extension methods</em>, so
you cannot add <code>numbers.contains(2)</code> to <code>std::vector</code>. But an
overloaded pipe gets <em>almost equivalent</em> syntax:</p>
<div class="code"><span class="code-label">Listing 10.17 — the goal (book p. 321)</span><pre><code>auto numbers = std::vector{1, 2, 3, 4};
auto has_two = numbers.contains(2);   // C++: not possible

auto has_two2 = numbers | contains(2);  // pipe — possible!</code></pre></div>
</section>

<section id="ch10-pipe">
<h2>109 · Implementing the pipe operator (pp. 322–323)</h2>
<p>The right-hand side must carry something unique for <code>operator|</code> to
recognize — a proxy template holding the searched value:</p>
<div class="code"><span class="code-label">Listing 10.18 — ContainsProxy + operator| (book p. 322)</span><pre><code>template &lt;typename T&gt;
struct ContainsProxy { const T&amp; value_; };

template &lt;typename Range, typename T&gt;
auto operator|(const Range&amp; r, const ContainsProxy&lt;T&gt;&amp; proxy) {
  const auto&amp; v = proxy.value_;
  return std::find(r.begin(), r.end(), v) != r.end();
}

auto numbers = std::vector{1, 3, 5, 7, 9};
auto seven = 7;
auto proxy = ContainsProxy&lt;decltype(seven)&gt;{seven};  // ugly…
bool has_seven = numbers | proxy;</code></pre></div>
<p>A convenience factory hides the type — that is the whole trick:</p>
<div class="code"><span class="code-label">Listing 10.19 — contains() and friends (book p. 322)</span><pre><code>template &lt;typename T&gt;
auto contains(const T&amp; v) { return ContainsProxy&lt;T&gt;{v}; }

auto numbers = std::vector{1, 3, 5, 7, 9};
auto seven = 7;
bool has_seven = numbers | contains(seven);      // true

auto penguins = std::vector&lt;std::string&gt;{"Ping","Roy","Silo"};
bool has_silo = penguins | contains("Silo");     // true</code></pre></div>
<div class="note"><strong>Side note (book p. 323):</strong> this is a rudimentary
approach — the <em>Ranges</em> library and Paul Fultz's <em>Fit</em> library
(github.com/pfultz2/Fit) implement adaptors that take a <em>regular function</em> and
give it pipe-syntax invocation.</div>
</section>

<section id="ch10-takeaways">
<h2>110 · Chapter 10 — key takeaways (p. 323)</h2>
<ul>
<li><strong>Lazy vs eager:</strong> lazy postpones work until the result is needed;
eager may build values that are never used.</li>
<li><strong>Proxy objects</strong> hide optimizations <em>inside</em> libraries: they
collect an expression's data and evaluate it late, while users write normal-looking
code — <code>(a + b) == c</code> with zero allocations, <code>a.length() &lt;
b.length()</code> with zero <code>sqrt()</code> calls.</li>
<li><strong>Ref-qualifiers</strong> (<code>const &amp;&amp;</code>) control <em>when</em>
proxies may materialize: conversions run once, on temporaries only; misuse becomes a
compile error.</li>
<li><strong>Operator overloading is the delivery mechanism</strong> — <code>+</code>,
<code>==</code>, <code>&lt;=&gt;</code>, <code>float()</code>, and the pipe
<code>|</code> turn proxies into invisible, ergonomic syntax (even fake extension
methods like <code>numbers | contains(7)</code>).</li>
<li>Measured wins: <strong>40×</strong> string comparison (1.6 ms → 0.04 ms) and
<strong>&gt;4×</strong> min-length search (7,900 ns → 1,800 ns) in the book's
benchmarks.</li>
</ul>
</section>

<section id="ch10-demo">
<h2>111 · Live demo — Proxy Objects and Lazy Evaluation</h2>
<p>Seven runnable presets: eager-vs-lazy loading, the zero-allocation string compare,
<code>LengthProxy</code> comparisons (including the <code>min_length</code> search),
the ref-qualifier misuse that <em>must not compile</em>, the pipeable
<code>contains()</code>, and two micro-benchmarks reproducing the chapter's speedups
(string compare and sqrt-elision). The book's benchmark numbers (40× / 4×) are
hardware-dependent; this page measures the same workload on your machine.</p>
<div class="demo-box" data-demo="ch10">
  <div class="demo-head">
    <div class="presets"></div>
    <div class="status"></div>
  </div>
  <textarea class="code-area" spellcheck="false" aria-label="C++ source code"></textarea>
  <div class="demo-actions">
    <button class="run">&#9654; Run</button>
    <button class="reset">&#8634; Reset</button>
  </div>
  <pre class="output"></pre>
  <p class="note"></p>
</div>
</section>
"""

FIGS10 = {
    "__FIG_10_1_CONCAT__": os.path.join(HERE, "fig10_1_concat.png"),
    "__FIG_10_2_PROXY__": os.path.join(HERE, "fig10_2_proxy.png"),
    "__FIG_10_3_VECTORS__": os.path.join(HERE, "fig10_3_vectors.png"),
}


def build_ch10_body() -> str:
    body = CH10_BODY
    for key, path in FIGS10.items():
        body = body.replace(key, _embed_image(path))
    leftovers = set(re.findall(r"__[A-Z0-9_]+__", body))
    if leftovers:
        raise RuntimeError("unreplaced placeholders in ch10 body: %s" % leftovers)
    return body


TOC10 = "\n      ".join([
    '<a href="#ch10-overview">10 · Overview</a>',
    '<a href="#ch10-lazy">10 · Lazy vs eager</a>',
    '<a href="#ch10-proxy">10 · Proxy objects</a>',
    '<a href="#ch10-concat">10 · String concat proxy</a>',
    '<a href="#ch10-sqrt">10 · Postponing sqrt</a>',
    '<a href="#ch10-lengthproxy">10 · LengthProxy</a>',
    '<a href="#ch10-compare">10 · Comparing lengths</a>',
    '<a href="#ch10-perf">10 · Performance</a>',
    '<a href="#ch10-operators">10 · Operator overloading</a>',
    '<a href="#ch10-pipe">10 · The pipe operator</a>',
    '<a href="#ch10-takeaways">10 · Takeaways</a>',
    '<a href="#ch10-demo">10 · Live demo</a>',
])

PRESETS10 = {
    "lazy": {
        "label": "Lazy vs eager evaluation (pp. 306–307)",
        "expect": "run",
        "note": "Book pp. 306-307: the eager display() always loads stars.jpg; "
                "the lazy display only loads it when the bonus is actually "
                "needed (adapted slightly: the lazy overload takes a "
                "'needed' flag so the no-bonus path can skip the load).",
        "code": r"""#include <functional>
#include <iostream>
#include <string>
#include <string_view>

struct Image { std::string path; };

// Instrumented load(): prints every time a load happens
Image load(std::string_view path) {
  std::cout << "  [loading " << path << "]\n";
  return Image{std::string(path)};
}

class ScoreView {
public:
  // Eager: requires a fully loaded bonus image (book p. 306)
  void display(const Image& bonus) {
    std::cout << "display(eager) with " << bonus.path << "\n";
  }
  // Lazy: only load the bonus image if necessary
  void display(std::function<Image()> bonus, bool needed) {
    if (needed) {
      auto img = bonus();
      std::cout << "display(lazy) with " << img.path << "\n";
    } else {
      std::cout << "display(lazy) without bonus — nothing loaded\n";
    }
  }
};

int main() {
  ScoreView score;

  std::cout << "eager:\n";
  const auto eager = load("/images/stars.jpg");  // ALWAYS loads
  score.display(eager);

  std::cout << "lazy, bonus NOT achieved:\n";
  auto lazy = [] { return load("/images/stars.jpg"); };
  score.display(lazy, false);                   // no load at all

  std::cout << "lazy, bonus achieved:\n";
  score.display(lazy, true);                    // loads now
}
""",
    },
    "concat": {
        "label": "ConcatProxy: (a + b) == c without temporaries (pp. 308–311)",
        "expect": "run",
        "note": "Book pp. 309-311: operator+ returns a ConcatProxy holding "
                "only references; operator== runs is_concat_equal — zero "
                "concatenations. Also shows the materializing conversion "
                "and the auto pitfall (auto deduces ConcatProxy).",
        "code": r"""#include <algorithm>
#include <iostream>
#include <string>
#include <type_traits>

// Book p. 308: compare without ever building the concatenation
auto is_concat_equal(const std::string& a, const std::string& b,
                     const std::string& c) {
  return
    a.size() + b.size() == c.size() &&
    std::equal(a.begin(), a.end(), c.begin()) &&
    std::equal(b.begin(), b.end(), c.begin() + a.size());
}

class String;                     // materialization needs String

struct ConcatProxy {
  const std::string& a;
  const std::string& b;
  operator String() const &&;     // defined below (book p. 311)
};

class String {
public:
  String() = default;
  String(std::string str) : str_{std::move(str)} {}
  std::string str_{};
};

auto operator+(const String& a, const String& b) {
  return ConcatProxy{a.str_, b.str_};       // no concatenation
}

auto operator==(ConcatProxy&& concat, const String& str) {
  return is_concat_equal(concat.a, concat.b, str.str_);
}

ConcatProxy::operator String() const && {
  return String{a + b};                     // materialize once
}

int main() {
  auto a = String{"Cole"};
  auto b = String{"Porter"};
  auto c = String{"ColePorter"};

  bool is_equal = (a + b) == c;             // true, zero allocs
  bool is_not = (a + b) == String{"ColePorterx"};
  std::cout << "(a+b) == c : " << is_equal << "\n";
  std::cout << "(a+b) == cx: " << is_not << "\n";

  // Book p. 311: explicit String triggers the conversion
  String m = String{"Marc"} + String{"Chagall"};
  std::cout << "materialized: " << m.str_ << "\n";

  // The auto pitfall: c2 really is a ConcatProxy
  auto c2 = String{"Marc"} + String{"Chagall"};
  static_assert(std::is_same_v<decltype(c2), ConcatProxy>);
  std::cout << "auto deduces ConcatProxy: yes\n";
}
""",
    },
    "sqrtcmp": {
        "label": "LengthProxy: comparisons without sqrt() (pp. 313–318)",
        "expect": "run",
        "note": "Book pp. 313-317: Vec2D{3,4}.length() == 5 via the implicit "
                "cast; a.length() < b.length() compares squared_ values "
                "(sqrt never called); hidden-friend compare against a float "
                "compares squares; min_length() over three vectors finds 5.",
        "code": r"""#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <ranges>
#include <vector>

class LengthProxy {
public:
  LengthProxy(float x, float y) : squared_{x * x + y * y} {}
  bool operator==(const LengthProxy& other) const = default;
  auto operator<=>(const LengthProxy& other) const = default;
  friend auto operator<=>(const LengthProxy& proxy, float len) {
    return proxy.squared_ <=> len * len;    // C++20 — squares!
  }
  operator float() const {                  // implicit cast
    return std::sqrt(squared_);
  }
private:
  float squared_{};
};

class Vec2D {
public:
  Vec2D(float x, float y) : x_{x}, y_{y} {}
  auto length() const {
    return LengthProxy{x_, y_};             // return proxy
  }
  float x_{};
  float y_{};
};

// Book p. 317: simple AND efficient now
auto min_length(const auto& r) -> float {
  assert(!r.empty());
  auto cmp = [](auto&& a, auto&& b) {
    return a.length() < b.length();         // no sqrt() here
  };
  auto it = std::ranges::min_element(r, cmp);
  return it->length();                      // sqrt only once
}

int main() {
  auto a = Vec2D{3, 4};
  auto b = Vec2D{4, 4};
  std::cout << "a.length() == 5.0f : "
            << (a.length() == 5.0f) << "\n";   // hidden friend
  std::cout << "a.length() < b.length() : "
            << (a.length() < b.length()) << "\n";
  float la = a.length();                    // triggers sqrt once
  std::cout << "float len = " << la << "\n";

  auto v = std::vector<Vec2D>{Vec2D{23, 42}, Vec2D{33, 40},
                              Vec2D{3, 4}, Vec2D{5, 12}};
  std::cout << "min_length = " << min_length(v) << "\n";
}
""",
    },
    "misuse": {
        "label": "Ref-qualifier prevents misuse (pp. 318–319)",
        "expect": "error",
        "note": "Book p. 319: 'float f = len; Doesn't compile: len is not "
                "an rvalue' — operator float() is const &&, so a "
                "LengthProxy bound to a variable can never be converted "
                "repeatedly. The compiler error below is the expected "
                "result of this preset.",
        "code": r"""#include <cmath>
#include <iostream>

class LengthProxy {
public:
  LengthProxy(float x, float y) : squared_{x * x + y * y} {}
  operator float() const && {               // rvalues only (p. 319)
    return std::sqrt(squared_);
  }
private:
  float squared_{};
};

class Vec2D {
public:
  Vec2D(float x, float y) : x_{x}, y_{y} {}
  auto length() const { return LengthProxy{x_, y_}; }
  float x_{}, y_{};
};

int main() {
  auto a = Vec2D{23, 42};
  auto len = a.length();   // len is a LengthProxy (an lvalue)
  float f = len;           // ERROR: operator float() is const &&
                           // and len is NOT an rvalue (book p. 319)
  std::cout << f << "\n";
}
""",
    },
    "pipe": {
        "label": "Pipe operator as an extension method (pp. 321–322)",
        "expect": "run",
        "note": "Book pp. 321-322: numbers | contains(7) is true, penguins "
                "| contains(\"Silo\") is true, missing value false. Also the "
                "ranges filter composition from p. 321 (odd positives).",
        "code": r"""#include <algorithm>
#include <iostream>
#include <ranges>
#include <string>
#include <vector>

// Book p. 322
template <typename T>
struct ContainsProxy { const T& value_; };

template <typename Range, typename T>
auto operator|(const Range& r, const ContainsProxy<T>& proxy) {
  const auto& v = proxy.value_;
  return std::find(r.begin(), r.end(), v) != r.end();
}

template <typename T>
auto contains(const T& v) { return ContainsProxy<T>{v}; }

int main() {
  auto numbers = std::vector{1, 3, 5, 7, 9};
  auto seven = 7;
  bool has_seven = numbers | contains(seven);
  bool has_forty_two = numbers | contains(42);
  std::cout << "has_seven: " << has_seven << "\n";
  std::cout << "has_forty_two: " << has_forty_two << "\n";

  auto penguins = std::vector<std::string>{"Ping", "Roy", "Silo"};
  bool has_silo = penguins | contains("Silo");
  std::cout << "has_silo: " << has_silo << "\n";

  // Book p. 321: ranges compose views with the pipe too
  const auto r = {-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5};
  auto odd_positive = r
    | std::views::filter([](auto v) { return v > 0; })
    | std::views::filter([](auto v) { return (v % 2) == 1; });
  for (auto v : odd_positive) std::cout << v << " ";
  std::cout << "\n";
}
""",
    },
    "strbench": {
        "label": "Benchmark: proxy string compare (book p. 311: 40x)",
        "expect": "run",
        "note": "Book pp. 311-312: 10,000 string pairs of length 50 — "
                "std::string took 1.6 ms, proxy String 0.04 ms (40x on the "
                "author's i7; SSO halves it for length-10 strings). This "
                "runs the same workload here; ratios are machine-specific.",
        "code": r"""#include <chrono>
#include <iostream>
#include <random>
#include <string>
#include <vector>

static bool concat_equal(const std::string& a, const std::string& b,
                         const std::string& c) {
  return a.size() + b.size() == c.size() &&
         std::equal(a.begin(), a.end(), c.begin()) &&
         std::equal(b.begin(), b.end(), c.begin() + a.size());
}

struct ConcatProxy { const std::string& a; const std::string& b; };
class String {
public:
  String() = default;
  String(std::string s) : str_{std::move(s)} {}
  std::string str_{};
};
auto operator+(const String& a, const String& b) {
  return ConcatProxy{a.str_, b.str_};
}
auto operator==(ConcatProxy&& p, const String& s) {
  return concat_equal(p.a, p.b, s.str_);
}

static std::string rand_str(std::mt19937& rng, size_t len) {
  std::uniform_int_distribution<int> d('a', 'z');
  std::string s(len, '\0');
  for (auto& ch : s) ch = static_cast<char>(d(rng));
  return s;
}

int main() {
  const int n = 10'000;
  const size_t length = 50;
  std::mt19937 rng(42);

  std::vector<std::string> a, b, c;
  std::vector<String> pa, pb, pc;
  for (int i = 0; i < n; ++i) {
    auto sa = rand_str(rng, length);
    auto sb = rand_str(rng, length);
    a.push_back(sa); b.push_back(sb);
    c.push_back(sa + sb);
    pa.emplace_back(sa); pb.emplace_back(sb);
    pc.emplace_back(sa + sb);
  }

  volatile bool sink = false;

  auto t0 = std::chrono::steady_clock::now();
  bool acc = false;
  for (int rep = 0; rep < 10; ++rep)
    for (int i = 0; i < n; ++i)
      acc ^= (a[i] + b[i]) == c[i];      // builds temporaries
  auto t1 = std::chrono::steady_clock::now();

  bool acc2 = false;
  for (int rep = 0; rep < 10; ++rep)
    for (int i = 0; i < n; ++i)
      acc2 ^= (pa[i] + pb[i]) == pc[i];  // proxy: no temporaries
  auto t2 = std::chrono::steady_clock::now();

  sink = acc ^ acc2;
  auto naive = std::chrono::duration<double, std::milli>(t1 - t0).count();
  auto proxy = std::chrono::duration<double, std::milli>(t2 - t1).count();
  std::cout << "naive (a+b)==c : " << naive << " ms\n";
  std::cout << "proxy          : " << proxy << " ms\n";
  std::cout << "speedup        : " << (naive / proxy) << "x\n";
}
""",
    },
    "sqrtbench": {
        "label": "Benchmark: min_length without sqrt (book p. 320: >4x)",
        "expect": "run",
        "note": "Book p. 320: finding the min length of 1,000 random "
                "vectors — Vec2DSlow with sqrt(): 7,900 ns; Vec2D with "
                "LengthProxy: 1,800 ns (>4x on the author's i7). Same "
                "workload here; the ratio depends on this machine.",
        "code": r"""#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <random>
#include <vector>

struct Vec2DSlow {
  float length() const {                  // always sqrt()
    auto squared = x_ * x_ + y_ * y_;
    return std::sqrt(squared);
  }
  float x_, y_;
};

class LengthProxy {
public:
  LengthProxy(float x, float y) : squared_{x * x + y * y} {}
  bool operator==(const LengthProxy& o) const = default;
  auto operator<=>(const LengthProxy& o) const = default;
  operator float() const && { return std::sqrt(squared_); }
private:
  float squared_{};
};

struct Vec2D {
  Vec2D(float x, float y) : x_{x}, y_{y} {}
  auto length() const { return LengthProxy{x_, y_}; }
  float x_, y_;
};

template <typename T>
auto min_length(const std::vector<T>& r) -> float {
  auto it = std::ranges::min_element(r, [](auto&& a, auto&& b) {
    return a.length() < b.length();       // proxy: squares only
  });
  return it->length();
}

template <typename T>
double bench(const std::vector<T>& v, int reps) {
  volatile float sink = 0.f;
  auto t0 = std::chrono::steady_clock::now();
  for (int i = 0; i < reps; ++i) sink = min_length(v);
  auto t1 = std::chrono::steady_clock::now();
  (void)sink;
  return std::chrono::duration<double, std::nano>(t1 - t0).count()
         / reps;
}

int main() {
  std::mt19937 rng(42);
  std::uniform_real_distribution<float> d(0.f, 1e6f);
  std::vector<Vec2DSlow> slow;
  std::vector<Vec2D> fast;
  for (int i = 0; i < 1000; ++i) {
    float x = d(rng), y = d(rng);
    slow.emplace_back(x, y);
    fast.emplace_back(x, y);
  }
  auto ns_slow = bench(slow, 300);
  auto ns_fast = bench(fast, 300);
  std::cout << "Vec2DSlow (sqrt always): " << ns_slow << " ns\n";
  std::cout << "Vec2D (LengthProxy)    : " << ns_fast << " ns\n";
  std::cout << "speedup: " << (ns_slow / ns_fast) << "x\n";
}
""",
    },
}

REPLACEMENTS10 = {
    "__CH10_BODY__": lambda: build_ch10_body(),
}
