"""Chapter 9 (Essential Utilities, pp. 275–304) of C++ High Performance,
2nd Edition — section content for the chapter1-summary.html build."""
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


def _mini(text: str) -> str:
    """Format a single-line book snippet as a compact code block."""
    t = text.strip().replace("<", "&lt;").replace(">", "&gt;")
    return '<div class="code"><pre><code>%s</code></pre></div>' % t


def _inline(text: str) -> str:
    t = CODESPAN_RE.sub(lambda m: "<code>%s</code>" % m.group(1), text)
    t = FIG_RE.sub(r'<em class="figref">\1</em>', t)
    t = BOLD_RE.sub(r"<strong>\1</strong>", t)
    return t


def _is_prose(text: str) -> bool:
    lines = [l for l in text.split("\n") if l.strip()]
    if not lines:
        return False
    return all((not l.lstrip().startswith("//")) and
               re.match(r"^[A-Za-z_#/\* \t{}();:.\"'<>=,\[\]+&|!?\-]", l) and
               ("{" in l or ";" in l or "(" in l or l.startswith(("#", "//", "*", "•", "/")))
               for l in lines)


def _para(text: str, in_list: bool = False) -> str:
    """Turn one or more paragraph blocks into HTML."""
    out = []
    for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
        if in_list and not para.startswith("•"):
            para = "• " + para
        # hard line breaks inside a paragraph (book text wraps) -> join,
        # but keep list items separate
        if para.startswith("•"):
            items = []
            cur = []
            for line in para.split("\n"):
                line = line.strip()
                if line.startswith("•"):
                    if cur:
                        items.append(" ".join(cur))
                    cur = [line.lstrip("•").strip()]
                elif line:
                    cur.append(line)
            if cur:
                items.append(" ".join(cur))
            lis = "".join("<li>%s</li>" % _inline(re.sub(r"`([^`\n]+)`", r"<code>\1</code>", it))
                          for it in items)
            out.append("<ul>%s</ul>" % lis)
        else:
            joined = " ".join(l.strip() for l in para.split("\n"))
            joined = joined.replace("&lt;", "<").replace("&gt;", ">")
            out.append("<p>%s</p>" % _inline(joined))
    return "\n".join(out)


def _listing_block(code: str, caption: str = None) -> str:
    esc = (code.strip("\n")
           .replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    cap = ""
    if caption:
        cap = '<span class="code-label">%s</span>' % caption
    return '<div class="code">%s<pre><code>%s</code></pre></div>' % (cap, esc)


def render_markdown(md: str, fig_map: dict, listing_counter: list) -> str:
    """Convert ch9 markdown into HTML."""
    def repl_listings(m):
        code = m.group(3)
        if _is_prose(code):
            return _para(code)
        listing_counter[0] += 1
        num = "9.%d" % listing_counter[0]
        caption = m.group(2) or m.group(1) or ""
        label = "Listing %s: %s" % (num, caption) if caption else "Listing %s" % num
        return _listing_block(code, label)

    def repl_images(m):
        key = m.group(2)
        caption = m.group(1)
        if key in fig_map:
            src = _embed_image(fig_map[key])
        else:
            src = key
        return ('<figure class="fig"><img src="%s" alt="%s" loading="lazy">'
                "<figcaption>%s</figcaption></figure>" % (src, caption, caption))

    md = IMAGE_RE.sub(repl_images, md)
    md = LISTING_RE.sub(repl_listings, md)
    return md


def _md(text: str) -> str:
    return text


CH9_BODY = _md(r"""<section id="ch9-overview">
<h2>88 · Chapter 9 overview — Essential Utilities (p. 275)</h2>
<p><strong>What the chapter is about.</strong> The C++ <em>Utility library</em> templates
for values that may be absent (<code>std::optional</code>) and for collections whose
elements have <em>different</em> types (<code>std::pair</code>, <code>std::tuple</code>,
<code>std::any</code>, <code>std::variant</code>). Chapter 8's metaprogramming
returns here: unrolling a tuple, iterating a parameter pack, and the reflection example
all lean on <code>if constexpr</code>, templates, and concepts.</p>
<p><strong>Heterogeneous vs. homogeneous.</strong> Standard containers are homogeneous —
<code>std::vector&lt;int&gt;</code> stores only <code>int</code>, <code>std::list&lt;Boat&gt;</code>
only <code>Boat</code>. A <em>heterogeneous collection</em> holds elements of different types.
<em>Figure 9.1</em> contrasts a homogeneous collection of ints with a heterogeneous one:</p>
<figure class="fig"><img src="__FIG_9_1_HOMO__" alt="Figure 9.1" loading="lazy">
<figcaption><strong>Figure 9.1</strong> — Homogenous and heterogenous collections
(book p. 275).</figcaption></figure>
<p>The chapter's four parts: (1) <em>Representing optional values with
<code>std::optional</code></em>; (2) <em>fixed-size collections</em> using
<code>std::pair</code>, <code>std::tuple</code>, and <code>std::tie()</code>;
(3) <em>dynamically sized collections</em> with elements of type
<code>std::any</code> and <code>std::variant</code>; and (4) <em>real-world examples</em>
combining <code>std::tuple</code>/<code>std::tie()</code> with Chapter 8's
metaprogramming.</p>
</section>

<section id="ch9-optional">
<h2>89 · Representing optional values with std::optional (pp. 276–279)</h2>
<p>A small C++17 wrapper for any type that can be <em>initialized or uninitialized</em> —
in C++ lingo, <strong>a stack-allocated container with a max size of one</strong>.
Before <code>std::optional</code> there was no clean way to express "this function may
not return a value" (e.g. the intersection of two lines).</p>
<p><strong>Optional return values</strong> (p. 276):</p>
<div class="code"><span class="code-label">Listing 9.1 — get_intersection() (book p. 276)</span><pre><code>struct Point { /* ... */ };
struct Line { /* ... */ };
auto lines_are_parallel(Line a, Line b) -&gt; bool { /* ... */ }
auto compute_intersection(Line a, Line b) -&gt; Point { /* ... */ }
auto get_intersection(const Line&amp; a, const Line&amp; b)
  -&gt; std::optional&lt;Point&gt;
{
  if (lines_are_parallel(a, b))
    return std::optional{compute_intersection(a, b)};
  else
    return {};
}</code></pre></div>
<p>The syntax resembles a pointer: the value is accessed with <code>operator*()</code>
or <code>operator-&gt;()</code> (<strong>undefined behavior on an empty optional</strong>),
or with <code>value()</code>, which throws <code>std::bad_optional_access</code> instead:</p>
<div class="code"><span class="code-label">Listing 9.2 — consuming an optional (book p. 277)</span><pre><code>auto intersection = get_intersection(line0, line1);
if (intersection.has_value()) {
  set_magic_point(*intersection);
}</code></pre></div>
<p><strong>Optional member variables</strong> (p. 277) — a head that may or may not
wear a hat, with no pointer and no extra <code>bool</code>:</p>
<div class="code"><span class="code-label">Listing 9.3 — optional hat_ member (book pp. 277–278)</span><pre><code>struct Hat { /* ... */ };
class Head {
public:
  Head() { assert(!hat_); }      // hat_ is empty by default
  auto set_hat(const Hat&amp; h) { hat_ = h; }
  auto has_hat() const { return hat_.has_value(); }
  auto&amp; get_hat() const {
    assert(hat_.has_value());
    return *hat_;
  }
  auto remove_hat() { hat_ = {}; }  // cleared by assigning to {}
private:
  std::optional&lt;Hat&gt; hat_;
};</code></pre></div>
<div class="note"><strong>Side note (book p. 277):</strong> the object held by a
<code>std::optional</code> is always stack-allocated; the wrapping overhead is the size of
a <code>bool</code> (usually one byte), plus possible padding.</div>
<p><strong>Avoiding empty states in enums</strong> (p. 278): old code adds a
<code>none</code> null state to <code>enum class Color { red, blue, none }</code>,
forcing <em>all</em> code to handle it. Prefer:</p>
<div class="code"><span class="code-label">Listing 9.4 — optional beats a null enum state (book p. 278)</span><pre><code>enum class Color { red, blue };
auto get_color() -&gt; std::optional&lt;Color&gt;;
// set_color(Color c): c is a valid color — no null state to guard</code></pre></div>
<p><strong>Sorting and comparing std::optional</strong> (p. 279): two empty optionals are
<em>equal</em>; an empty optional is <em>less than</em> a non-empty one; non-empty values
compare as <code>T</code> does:</p>
<div class="code"><span class="code-label">Listing 9.5 — comparison rules (book p. 279)</span><pre><code>auto a = std::optional&lt;int&gt;{};
auto b = std::optional&lt;int&gt;{};
auto c = std::optional&lt;int&gt;{4};
assert(a == b);
assert(b != c);

auto a2 = std::optional&lt;int&gt;{};
auto b2 = std::optional&lt;int&gt;{4};
auto c2 = std::optional&lt;int&gt;{5};
assert(a2 &lt; b2);
assert(b2 &lt; c2);

auto c3 = std::vector&lt;std::optional&lt;int&gt;&gt;{{3}, {}, {1}, {}, {2}};
std::sort(c3.begin(), c3.end());
// c3 is {}, {}, {1}, {2}, {3} — empties end up at the beginning</code></pre></div>
<p>Instead of pointers, out-parameters, or null enum states — put
<code>std::optional</code> in your toolbox: an efficient, safe alternative to those
anti-patterns.</p>
</section>

<section id="ch9-pair">
<h2>90 · Using std::pair (pp. 279–281)</h2>
<p><code>std::pair</code> lives in <code>&lt;utility&gt;</code> and has existed since the
STL. The standard library uses it whenever algorithms must return <em>two</em> values —
<code>std::minmax()</code> on an initializer list returns the smallest and greatest:</p>
<div class="code"><span class="code-label">Listing 9.6 — std::minmax() returns a pair (book p. 280)</span><pre><code>std::pair&lt;int, int&gt; v = std::minmax({4, 3, 2, 4, 5, 1});
std::cout &lt;&lt; v.first &lt;&lt; " " &lt;&lt; v.second;     // Outputs: "1 5"</code></pre></div>
<p>Members are accessed through <code>first</code> and <code>second</code>. Pairs hold
<em>different</em> types — that is why they count as heterogeneous collections even with
only two values. The associative <code>std::map</code> stores its elements as pairs of
key and value:</p>
<div class="code"><span class="code-label">Listing 9.7 — map of pairs, explicit then hidden (book pp. 280–281)</span><pre><code>auto scores = std::map&lt;std::string, int&gt;{};
scores.insert(std::pair{"Neo", 12}); // Correct but inefficient
scores.emplace("Tri", 45);           // Use emplace() instead
scores.emplace("Ari", 33);
for (auto&amp;&amp; it : scores) {           // "it" is a std::pair
  std::cout &lt;&lt; it.first &lt;&lt; ": " &lt;&lt; it.second &lt;&lt; '\n';
}

// Modern style — initializer lists + structured bindings,
// never naming std::pair explicitly:
auto scores2 = std::map&lt;std::string, int&gt;{
  {"Neo", 12}, {"Tri", 45}, {"Ari", 33}
};
for (auto&amp;&amp; [key, val] : scores2) {   // Structured bindings
  std::cout &lt;&lt; key &lt;&lt; ": " &lt;&lt; val &lt;&lt; '\n';
}</code></pre></div>
<p>As the name suggests, <code>std::pair</code> holds exactly two values — C++11 added
<code>std::tuple</code>, a generalization holding an arbitrary number of elements.</p>
</section>

<section id="ch9-tuple">
<h2>91 · The std::tuple — fixed-size heterogeneous collections (pp. 281–286)</h2>
<p>A tuple's size is fixed at compile time (unlike <code>std::vector</code>, nothing can be
added or removed at runtime). Construction — explicit types, CTAD, or
<code>make_tuple()</code>:</p>
<div class="code"><span class="code-label">Listing 9.8 — three ways to build a tuple (book p. 281)</span><pre><code>auto t1 = std::tuple&lt;int, std::string, bool&gt;{};
auto t2 = std::tuple{0, std::string{}, false};   // CTAD
auto t3 = std::make_tuple(42, std::string{"hi"}, true);

// The compiler-generated class roughly looks like:
struct Tuple {
  int data0_{};
  std::string data1_{};
  bool data2_{};
};</code></pre></div>
<p>From C++17 many <code>std::make_*</code> functions are superfluous — classes deduce
their types from the constructor.</p>
<p><strong>Accessing members with std::get&lt;Index&gt;()</strong> (p. 282): a member like
<code>at()</code> could return only <em>one</em> type, but a tuple's indices have
different types — hence a function template with the index as a <em>template</em>
parameter:</p>
<div class="code"><span class="code-label">Listing 9.9 — std::get imagined as if constexpr chain (book p. 282)</span><pre><code>auto a = std::get&lt;0&gt;(t);     // int
auto b = std::get&lt;1&gt;(t);     // std::string
auto c = std::get&lt;2&gt;(t);     // bool

template &lt;size_t Index, typename Tuple&gt;
auto&amp; get(const Tuple&amp; t) {
  if constexpr(Index == 0) {
    return t.data0_;
  } else if constexpr(Index == 1) {
    return t.data1_;
  } else if constexpr(Index == 2) {
    return t.data2_;
  }
}</code></pre></div>
<p><strong>You cannot range-for a tuple</strong> — <code>const auto&amp; v</code> would be
evaluated once, but tuple elements have different types; <code>std::tuple</code> provides
no <code>begin()</code>/<code>end()</code> and no <code>operator[]</code>. The loop must be
<em>unrolled</em> by the compiler:</p>
<div class="code"><span class="code-label">Listing 9.10 — the unrolled loop we want generated (book pp. 283–284)</span><pre><code>auto t = std::tuple(1, true, std::string{"Jedi"});
std::cout &lt;&lt; std::get&lt;0&gt;(t) &lt;&lt; " ";
std::cout &lt;&lt; std::get&lt;1&gt;(t) &lt;&lt; " ";
std::cout &lt;&lt; std::get&lt;2&gt;(t) &lt;&lt; " ";
// Prints "1 true Jedi"</code></pre></div>
<div class="note"><strong>Side note (book p. 283):</strong> <code>std::get()</code> also
accepts a <em>type</em> as the template argument — <code>std::get&lt;int&gt;(tuple)</code> —
possible only if that type occurs exactly once in the tuple.</div>
<p>The building blocks: a per-index call helper, then recursion driven by
<code>std::tuple_size_v</code> and <code>if constexpr</code> (the pattern from Chapter 8):</p>
<div class="code"><span class="code-label">Listing 9.11 — tuple_at() + tuple_for_each() (book pp. 284–285)</span><pre><code>template &lt;size_t Index, typename Tuple, typename Func&gt;
void tuple_at(const Tuple&amp; t, Func f) {
  const auto&amp; v = std::get&lt;Index&gt;(t);
  std::invoke(f, v);
}

template &lt;typename Tuple, typename Func, size_t Index = 0&gt;
void tuple_for_each(const Tuple&amp; t, const Func&amp; f) {
  constexpr auto n = std::tuple_size_v&lt;Tuple&gt;;
  if constexpr(Index &lt; n) {
    tuple_at&lt;Index&gt;(t, f);
    tuple_for_each&lt;Tuple, Func, Index+1&gt;(t, f);
  }
}

// Usage — syntactically similar to std::for_each():
auto t = std::tuple{1, true, std::string{"Jedi"}};
tuple_for_each(t, [](const auto&amp; v) { std::cout &lt;&lt; v &lt;&lt; " "; });
// Prints "1 true Jedi"</code></pre></div>
<p>The base case (index == size) generates an <em>empty</em> function; otherwise the
lambda runs at the current index and a new function with <code>Index+1</code> is
generated. Other algorithms follow the same shape — <code>tuple_any_of()</code>:</p>
<div class="code"><span class="code-label">Listing 9.12 — tuple_any_of() (book pp. 285–286)</span><pre><code>template &lt;typename Tuple, typename Func, size_t Index = 0&gt;
auto tuple_any_of(const Tuple&amp; t, const Func&amp; f) -&gt; bool {
  constexpr auto n = std::tuple_size_v&lt;Tuple&gt;;
  if constexpr(Index &lt; n) {
    bool success = std::invoke(f, std::get&lt;Index&gt;(t));
    if (success) {
      return true;
    }
    return tuple_any_of&lt;Tuple, Func, Index+1&gt;(t, f);
  } else {
    return false;
  }
}

auto t = std::tuple{42, 43.0f, 44.0};
auto has_44 = tuple_any_of(t, [](auto v) { return v == 44; });
// has_44 == true (the last element, a double, is 44);
// adding an element incomparable with 44 (e.g. std::string)
// is a compilation error.</code></pre></div>
</section>

<section id="ch9-bindings">
<h2>92 · Accessing tuple elements &amp; structured bindings (pp. 286–288)</h2>
<p>Prior to C++17, single elements were fetched with <code>std::get&lt;N&gt;()</code> and
multiple with <code>std::tie()</code> — correct but verbose:</p>
<div class="code"><span class="code-label">Listing 9.13 — the verbose pre-C++17 way (book p. 286)</span><pre><code>using namespace std::string_literals;  // "..."s
auto make_saturn() { return std::tuple{"Saturn"s, 82, true}; }

// Using std::get&lt;N&gt;()
auto t = make_saturn();
auto name = std::get&lt;0&gt;(t);
auto n_moons = std::get&lt;1&gt;(t);
auto rings = std::get&lt;2&gt;(t);
std::cout &lt;&lt; name &lt;&lt; ' ' &lt;&lt; n_moons &lt;&lt; ' ' &lt;&lt; rings &lt;&lt; '\n';
// Output: Saturn 82 true

// Using std::tie()
auto name2 = std::string{};
auto n_moons2 = int{};
auto rings2 = bool{};
std::tie(name2, n_moons2, rings2) = make_saturn();</code></pre></div>
<p><strong>Structured bindings</strong> (C++17) initialize several variables at once from
<code>auto</code> plus a bracket declaration list; modifiers choose values, mutable
references, forward references, or const references:</p>
<div class="code"><span class="code-label">Listing 9.14 — structured bindings over tuples (book p. 287)</span><pre><code>const auto&amp; [name, n_moons, rings] = make_saturn();
std::cout &lt;&lt; name &lt;&lt; ' ' &lt;&lt; n_moons &lt;&lt; ' ' &lt;&lt; rings &lt;&lt; '\n';

auto planets = {
  std::tuple{"Mars"s, 2, false},
  std::tuple{"Neptune"s, 14, true}
};
for (auto&amp;&amp; [name, n_moons, rings] : planets) {
  std::cout &lt;&lt; name &lt;&lt; ' ' &lt;&lt; n_moons &lt;&lt; ' ' &lt;&lt; rings &lt;&lt; '\n';
}
// Mars 2 false
// Neptune 14 true</code></pre></div>
<p><strong>Quick tip (book p. 287):</strong> to return <em>named</em> members instead of
tuple indices, return a struct defined inside the function — automatic return type
deduction handles it, and structured bindings still work:</p>
<div class="code"><span class="code-label">Listing 9.15 — named members via a local struct (book p. 287)</span><pre><code>auto make_earth() {
  struct Planet { std::string name; int n_moons; bool rings; };
  return Planet{"Earth", 1, false};
}
auto p = make_earth();
auto [name, num_moons, has_rings] = make_earth();
// Arbitrary identifier names — only the member order matters.</code></pre></div>
</section>

<section id="ch9-pack">
<h2>93 · The variadic template parameter pack (pp. 288–291)</h2>
<p>The parameter pack lets a template accept <em>any number</em> of arguments. Without it,
<code>make_string()</code> needs one overload per argument count (or C-style varargs):</p>
<div class="code"><span class="code-label">Listing 9.16 — make_string without packs (book p. 288)</span><pre><code>auto make_string(const auto&amp; v0) {
  auto ss = std::ostringstream{};
  ss &lt;&lt; v0;
  return ss.str();
}
auto make_string(const auto&amp; v0, const auto&amp; v1) {
  return make_string(v0) + " " + make_string(v1);
}
auto make_string(const auto&amp; v0, const auto&amp; v1, const auto&amp; v2) {
  return make_string(v0, v1) + " " + make_string(v2);
}
// ... and so on for as many parameters we might need</code></pre></div>
<p><strong>Pack syntax</strong> (p. 289): three dots before the <code>typename</code>
declare the list; three dots after the argument <em>expand</em> it, commas inserted
between values:</p>
<div class="code"><span class="code-label">Listing 9.17 — expand_pack() and what the compiler generates (book p. 289)</span><pre><code>template&lt;typename ...Ts&gt;
auto f(Ts... values) {
  g(values...);
}
// Ts is a list of types; &lt;typename ...Ts&gt; says "a list";
// values... expands the pack with a comma between every value.

template &lt;typename ...Ts&gt;
auto expand_pack(const Ts&amp; ...values) {
  auto tuple = std::tie(values...);
}
expand_pack(42, std::string{"hi"});
// Compiler generates roughly:
// auto expand_pack(const int&amp; v0, const std::string&amp; v1) {
//   auto tuple = std::tie(v0, v1);
// }</code></pre></div>
<table>
<caption><strong>Table 9.1</strong> — Expanding expressions (book p. 289)</caption>
<thead><tr><th>Expression</th><th>Expands to</th></tr></thead>
<tbody>
<tr><td><code>template &lt;typename... Ts&gt;</code></td><td><code>template &lt;typename T0, typename T1&gt;</code></td></tr>
<tr><td><code>expand_pack(const Ts&amp; ...values)</code></td><td><code>expand_pack(const T0&amp; v0, const T1&amp; v1)</code></td></tr>
<tr><td><code>std::tie(values...)</code></td><td><code>std::tie(v0, v1)</code></td></tr>
</tbody>
</table>
<p><strong>Iterating a pack</strong> (p. 290): packs cannot be iterated directly — make a
<code>std::tuple</code> from it and reuse <code>tuple_for_each()</code>:</p>
<div class="code"><span class="code-label">Listing 9.18 — make_string() with a parameter pack (book p. 290)</span><pre><code>template &lt;typename ...Ts&gt;
auto make_string(const Ts&amp; ...values) {
  auto ss = std::ostringstream{};
  auto tuple = std::tie(values...);      // pack → tuple
  tuple_for_each(tuple, [&amp;ss](const auto&amp; v) { ss &lt;&lt; v; });
  return ss.str();
}
auto str = make_string("C++", 20);       // OK

// Alternative — std::array only works for ONE element type:
template &lt;typename ...Ts&gt;
auto make_string_arr(const Ts&amp; ...values) {
  auto ss = std::ostringstream{};
  auto a = std::array{values...};        // Only one type
  for (auto&amp;&amp; v : a) { ss &lt;&lt; v; }
  return ss.str();
}
auto a = make_string_arr("A", "B", "C"); // OK: one type
auto c = make_string_arr("C++", 20);     // Error: mixed types</code></pre></div>
<p><code>std::tuple</code> is a fixed-size heterogeneous collection — "more or less like a
regular struct but without named member variables". Next: how do we get a
<em>dynamically sized</em> heterogeneous collection?</p>
</section>

<section id="ch9-anyvariant">
<h2>94 · Dynamically sized collections — std::any and std::variant (pp. 291–294)</h2>
<p><strong>std::any</strong> is the simplest solution — it stores any value:</p>
<div class="code"><span class="code-label">Listing 9.19 — vector of any with runtime type checks (book pp. 291–292)</span><pre><code>auto container = std::vector&lt;std::any&gt;{42, "hi", true};

for (const auto&amp; a : container) {
  if (a.type() == typeid(int)) {
    const auto&amp; value = std::any_cast&lt;int&gt;(a);
    std::cout &lt;&lt; value;
  } else if (a.type() == typeid(const char*)) {
    const auto&amp; value = std::any_cast&lt;const char*&gt;(a);
    std::cout &lt;&lt; value;
  } else if (a.type() == typeid(bool)) {
    const auto&amp; value = std::any_cast&lt;bool&gt;(a);
    std::cout &lt;&lt; value;
  }
}
// std::cout &lt;&lt; a;  // Does not compile — any has no idea
//                   // how to access its stored value.</code></pre></div>
<p>Drawbacks: every access needs a <strong>runtime type test</strong> (compile-time type
information is lost), the value is <strong>heap-allocated</strong> (performance
implications), and the repeated <code>if/else</code> chains are error-prone. In most cases
we don't need <code>std::any</code>'s full flexibility — <strong>std::variant</strong> is
the better choice:</p>
<p><strong>std::variant's two advantages over std::any:</strong> (1) it does
<em>not</em> store the contained value on the heap; (2) it can be invoked with a
<em>generic lambda</em>, so you never need to know the currently contained type.
A variant works like a tuple that stores <strong>one object at a time</strong> — the
contained type/value are whatever was assigned last:</p>
<figure class="fig"><img src="__FIG_9_2_TUPVAR__" alt="Figure 9.2" loading="lazy">
<figcaption><strong>Figure 9.2</strong> — Tuple of types versus variant of types
(book p. 292).</figcaption></figure>
<div class="code"><span class="code-label">Listing 9.20 — variant basics + sizeof (book pp. 292–293)</span><pre><code>using VariantType = std::variant&lt;int, std::string, bool&gt;;
VariantType v{};
std::holds_alternative&lt;int&gt;(v);  // true, int is first alternative

v = 7;
std::holds_alternative&lt;int&gt;(v);  // true
v = std::string{"Anne"};
std::holds_alternative&lt;int&gt;(v);  // false, int was overwritten
v = false;
std::holds_alternative&lt;bool&gt;(v); // true, v is now bool

// Size = biggest alternative + index (usually std::size_t):
std::cout &lt;&lt; "VariantType: " &lt;&lt; sizeof(VariantType) &lt;&lt; '\n';
std::cout &lt;&lt; "std::string: " &lt;&lt; sizeof(std::string) &lt;&lt; '\n';
std::cout &lt;&lt; "std::size_t: " &lt;&lt; sizeof(std::size_t) &lt;&lt; '\n';
// Clang 10 + libc++: 32 = 24 + 8</code></pre></div>
<p><strong>Exception safety</strong> (p. 293): a new value is constructed in the same
storage as the old one; if that construction throws, the old value may be gone — the
variant can become <em>valueless</em> (checked with <code>valueless_by_exception()</code>):</p>
<div class="code"><span class="code-label">Listing 9.21 — emplace() with a throwing constructor (book pp. 293–294)</span><pre><code>struct Widget {
  explicit Widget(int) {    // Throwing constructor
    throw std::exception{};
  }
};

auto var = std::variant&lt;double, Widget&gt;{1.0};
try {
  var.emplace&lt;1&gt;(42);          // Try to construct a Widget
} catch (...) {
  std::cout &lt;&lt; "exception caught\n";
  if (var.valueless_by_exception()) {   // var may or may not
    std::cout &lt;&lt; "valueless\n";         // be valueless
  } else {
    std::cout &lt;&lt; std::get&lt;0&gt;(var) &lt;&lt; '\n';
  }
}</code></pre></div>
<div class="note"><strong>Side note (book p. 294):</strong> no rollback is <em>guaranteed</em>
— <code>std::variant</code> gives only basic exception safety, because a strong guarantee
would require heap allocations. That is deliberate: it makes variant suitable for
<strong>real-time code</strong>. Want heap + strong "never-empty" guarantee?
<code>boost::variant</code> offers it.</div>
</section>

<section id="ch9-visit">
<h2>95 · Visiting variants &amp; heterogeneous vector collections (pp. 294–299)</h2>
<p><strong>std::visit()</strong> with a generic lambda is the entry point — the compiler
conceptually turns the lambda into a class with one <code>operator()</code> overload per
alternative:</p>
<div class="code"><span class="code-label">Listing 9.22 — visit() and the functor it conceptually generates (book pp. 294–295)</span><pre><code>auto var = std::variant&lt;int, bool, float&gt;{};
std::visit([](auto&amp;&amp; val) { std::cout &lt;&lt; val; }, var);

// Conceptually generated:
struct GeneratedFunctorImpl {
  auto operator()(int&amp;&amp; v)   { std::cout &lt;&lt; v; }
  auto operator()(bool&amp;&amp; v)  { std::cout &lt;&lt; v; }
  auto operator()(float&amp;&amp; v) { std::cout &lt;&lt; v; }
};
// std::visit() expands to an if...else chain over
// holds_alternative&lt;T&gt;(), or a jump table over the index.</code></pre></div>
<p>To do <em>different</em> things per type, inherit one lambda per alternative through a
variadic class template (the Overloaded pattern):</p>
<div class="code"><span class="code-label">Listing 9.23 — Overloaded: lambdas as overload set (book pp. 295–296)</span><pre><code>template&lt;class... Lambdas&gt;
struct Overloaded : Lambdas... {
  using Lambdas::operator()...;
};
// C++17 also needs the deduction guide (not needed in C++20):
// template&lt;class... Lambdas&gt;
// Overloaded(Lambdas...) -&gt; Overloaded&lt;Lambdas...&gt;;

auto var = std::variant&lt;int, bool, float&gt;{42};
std::visit(Overloaded{
  [](int v)   { std::cout &lt;&lt; "Int: " &lt;&lt; v; },
  [](bool v)  { std::cout &lt;&lt; "Bool: " &lt;&lt; v; },
  [](float v) { std::cout &lt;&lt; "Float: " &lt;&lt; v; }
}, var);
// Outputs: "Int: 42"</code></pre></div>
<p><strong>Heterogeneous collections using variant</strong> — a <code>vector</code> of
variants; every element has the variant's size (biggest alternative + index, e.g.
<code>sizeof(std::size_t) + sizeof(std::string)</code>):</p>
<figure class="fig"><img src="__FIG_9_3_VECVAR__" alt="Figure 9.3" loading="lazy">
<figcaption><strong>Figure 9.3</strong> — Vector of variants (book p. 297).</figcaption></figure>
<div class="code"><span class="code-label">Listing 9.24 — build, print, count, find in a vector of variants (book pp. 296–298)</span><pre><code>using VariantType = std::variant&lt;int, std::string, bool&gt;;
auto container = std::vector&lt;VariantType&gt;{};
container.push_back(false);
container.push_back("I am a string"s);
container.push_back("I am also a string"s);
container.push_back(13);
container.pop_back();
std::reverse(container.begin(), container.end());

// 1. Construct with a mixed initializer list:
auto v = std::vector&lt;VariantType&gt;{ 42, "needle"s, true };
// 2. Print — visit() + generic lambda handles every type:
for (const auto&amp; item : v) {
  std::visit([](const auto&amp; x) { std::cout &lt;&lt; x &lt;&lt; '\n'; }, item);
}
// 3. Count the bools:
auto num_bools = std::count_if(v.begin(), v.end(),
                               [](auto&amp;&amp; item) {
  return std::holds_alternative&lt;bool&gt;(item);
});
// 4. Find by type AND value:
auto contains = std::any_of(v.begin(), v.end(),
                            [](auto&amp;&amp; item) {
  return std::holds_alternative&lt;std::string&gt;(item) &amp;&amp;
    std::get&lt;std::string&gt;(item) == "needle";
});</code></pre></div>
<p><strong>Global function std::get()</strong> (p. 298) works for <code>tuple</code>,
<code>pair</code>, <code>variant</code>, and <code>array</code>, by <em>index</em>
(<code>std::get&lt;1&gt;(v)</code> — tuple/pair/array) or by <em>type</em>
(<code>std::get&lt;int&gt;(v)</code> — tuple/pair/variant; throws
<code>bad_variant_access</code> if the variant doesn't currently hold that type; ambiguous
in a tuple if the type occurs more than once).</p>
</section>

<section id="ch9-projection">
<h2>96 · Real-world example 1 — projections and comparison operators (pp. 299–300)</h2>
<p>C++20 cut the need for hand-written comparisons, but custom sort orders still appear.
Sorting players by <code>level_</code> then <code>score_</code> the naive way:</p>
<div class="code"><span class="code-label">Listing 9.25 — nested if-else comparator (book p. 299)</span><pre><code>struct Player {
  std::string name_{};
  int level_{};
  int score_{};
  // etc...
};
auto players = std::vector&lt;Player&gt;{};

auto cmp = [](const Player&amp; lhs, const Player&amp; rhs) {
  if (lhs.level_ == rhs.level_) {
    return lhs.score_ &lt; rhs.score_;
  } else {
    return lhs.level_ &lt; rhs.level_;
  }
};
std::sort(players.begin(), players.end(), cmp);</code></pre></div>
<p>Nested if-else becomes error-prone as attributes grow. What we really want is to
compare a <strong>projection</strong> of the attributes — and
<code>std::tie()</code> (a tuple of <em>references</em>) expresses it in one line:</p>
<div class="code"><span class="code-label">Listing 9.26 — tie() projection, cleaner with ranges (book p. 300)</span><pre><code>auto cmp = [](const Player&amp; lhs, const Player&amp; rhs) {
  auto p1 = std::tie(lhs.level_, lhs.score_); // Projection
  auto p2 = std::tie(rhs.level_, rhs.score_); // Projection
  return p1 &lt; p2;                            // tuple's operator&lt;
};
std::sort(players.begin(), players.end(), cmp);

// Even cleaner with ranges — the projection is an argument:
std::ranges::sort(players, std::less{}, [](const Player&amp; p) {
  return std::tie(p.level_, p.score_);
});</code></pre></div>
<div class="note"><strong>Performance (book p. 300):</strong> microbenchmarks and generated
code show <strong>no overhead at all</strong> from <code>std::tie()</code> — the tie()
version was in fact <em>slightly faster</em> than the if-else version in the book's
measurement.</div>
</section>

<section id="ch9-reflection">
<h2>97 · Real-world example 2 — reflection (pp. 300–303)</h2>
<p><strong>Reflection</strong> = inspecting a class without knowing its contents. C++ has
no built-in reflection (planned for future standards), so we write it ourselves — limited
here to <em>iterating a class's members like a tuple's</em>, which automates serialization,
logging, and comparison boilerplate.</p>
<p><strong>Making a class reflect its members</strong> (p. 301) — expose members via
<code>reflect()</code>, which returns <code>std::tie()</code> of references:</p>
<div class="code"><span class="code-label">Listing 9.27 — Player::reflect() (book p. 301)</span><pre><code>class Player {
public:
  Player(std::string name, int level, int score)
      : name_{std::move(name)}, level_{level}, score_{score} {}

  auto reflect() const {
    return std::tie(name_, level_, score_);
  }
private:
  std::string name_;
  int level_{};
  int score_{};
};</code></pre></div>
<div class="note"><strong>Side note (book p. 301):</strong> libraries that simplify
reflection exist — <em>Boost.Hana</em> (Louis Dionne) adds it via a simple macro, and
Boost's <em>Precise/Flat Reflection</em> (Anthony Polukhin) reflects public members
automatically when all are simple types. This chapter uses only the handcrafted
<code>reflect()</code>.</div>
<p><strong>Using reflection</strong> (p. 302) — <code>operator&lt;&lt;</code> for
<em>every</em> reflectable class, generated from one bulk function via
<code>tuple_for_each()</code>:</p>
<div class="code"><span class="code-label">Listing 9.28 — one bulk operator&lt;&lt; (book p. 302)</span><pre><code>auto&amp; operator&lt;&lt;(std::ostream&amp; ostr, const Player&amp; p) {
  tuple_for_each(p.reflect(), [&amp;ostr](const auto&amp; m) {
    ostr &lt;&lt; m &lt;&lt; " ";
  });
  return ostr;
}
auto v = Player{"Kai", 4, 2568};
std::cout &lt;&lt; v;                  // Prints: "Kai 4 2568 "</code></pre></div>
<p>When members are added or removed, only <code>reflect()</code> is updated — not every
function that iterates members.</p>
<p><strong>Conditionally overloading global functions</strong> (pp. 302–303): generate the
bulk function for <em>every reflectable type</em> with a concept constraint:</p>
<div class="code"><span class="code-label">Listing 9.29 — Reflectable concept constrains operator&lt;&lt; (book p. 303)</span><pre><code>template &lt;typename T&gt;
concept Reflectable = requires (T&amp; t) {
  t.reflect();
};
// Only checks the member exists (a weak concept — be skeptical),
// but it serves the purpose of the example.

auto&amp; operator&lt;&lt;(std::ostream&amp; os, const Reflectable auto&amp; v) {
  tuple_for_each(v.reflect(), [&amp;os](const auto&amp; m) {
    os &lt;&lt; m &lt;&lt; " ";
  });
  return os;
}
// Only instantiated for types with reflect() — no collisions.</code></pre></div>
<p><strong>Testing reflection capabilities</strong> (p. 303):</p>
<div class="code"><span class="code-label">Listing 9.30 — the test (book p. 303)</span><pre><code>int main() {
  auto kai = Player{"Kai", 4, 2568};
  auto ari = Player{"Ari", 2, 1068};

  std::cout &lt;&lt; kai; // Prints "Kai 4 2568 "
  std::cout &lt;&lt; ari; // Prints "Ari 2 1068 "
}</code></pre></div>
</section>

<section id="ch9-takeaways">
<h2>98 · Chapter 9 — key takeaways (p. 304)</h2>
<ul>
<li><strong>std::optional</strong> represents optional values: stack-allocated, size-one
container; empty sorts before non-empty; replaces pointers-as-null, out-parameters,
and null enum states.</li>
<li><strong>std::pair / std::tuple</strong> are fixed-size heterogeneous collections —
access with <code>std::get&lt;Index&gt;()</code>, <em>unroll</em> iteration with
<code>tuple_size_v</code> + <code>if constexpr</code>, and destructure with C++17
structured bindings.</li>
<li><strong>Packs</strong> (<code>Ts...</code>) accept any number of arguments — turn a
pack into a tuple (<code>std::tie(values...)</code>) to iterate it.</li>
<li><strong>std::any</strong> = anything, but runtime type checks + heap;
<strong>std::variant</strong> = a fixed set of alternatives, stack-stored, visited via
generic lambdas (<code>Overloaded</code> pattern).</li>
<li><strong>std::tie() doubles as a projection</strong> for comparisons and as the basis
of hand-rolled <strong>reflection</strong> (<code>reflect()</code> + a
<code>Reflectable</code> concept to generate <code>operator&lt;&lt;</code> for every
class).</li>
</ul>
</section>

<section id="ch9-demo">
<h2>99 · Live demo — Essential Utilities</h2>
<p>Seven runnable presets mirroring the chapter: optional sorting rules, pair/map,
tuple algorithms, variadic <code>make_string</code>, variant visitation, variant exception
safety, and the reflection example. Outputs match the book where it prints numbers
(e.g. <code>"1 5"</code> from <code>minmax</code>, <code>"Int: 42"</code> from
<code>visit</code>, <code>"Kai 4 2568 "</code> from reflection).</p>
<div class="demo-box" data-demo="ch9">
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
""")

FIGS9 = {
    "__FIG_9_1_HOMO__": os.path.join(HERE, "fig9_1_homo.png"),
    "__FIG_9_2_TUPVAR__": os.path.join(HERE, "fig9_2_tupvar.png"),
    "__FIG_9_3_VECVAR__": os.path.join(HERE, "fig9_3_vecvar.png"),
}


def build_ch9_body() -> str:
    counter = [0]
    body = render_markdown(CH9_BODY, FIGS9, counter)
    # figures are embedded as raw <img> tags, so swap placeholders directly
    for key, path in FIGS9.items():
        body = body.replace(key, _embed_image(path))
    # sanity: no unreplaced placeholders
    leftovers = set(re.findall(r"__[A-Z0-9_]+__", body))
    if leftovers:
        raise RuntimeError("unreplaced placeholders in ch9 body: %s" % leftovers)
    return body


TOC9 = "\n      ".join([
    '<a href="#ch9-overview">9 · Overview</a>',
    '<a href="#ch9-optional">9 · std::optional</a>',
    '<a href="#ch9-pair">9 · std::pair</a>',
    '<a href="#ch9-tuple">9 · std::tuple</a>',
    '<a href="#ch9-bindings">9 · Structured bindings</a>',
    '<a href="#ch9-pack">9 · Parameter packs</a>',
    '<a href="#ch9-anyvariant">9 · any &amp; variant</a>',
    '<a href="#ch9-visit">9 · Visiting variants</a>',
    '<a href="#ch9-projection">9 · Projections</a>',
    '<a href="#ch9-reflection">9 · Reflection</a>',
    '<a href="#ch9-takeaways">9 · Takeaways</a>',
    '<a href="#ch9-demo">9 · Live demo</a>',
])

PRESETS9 = {
    "optional": {
        "label": "std::optional: returns, members, sorting (pp. 276–279)",
        "expect": "run",
        "note": "Book p. 279: comparison rules (empty == empty, empty < non-empty) "
                "plus sorting a vector of optionals — empties end up first: "
                "({}, {}, {1}, {2}, {3}). value() on an empty optional throws "
                "std::bad_optional_access (caught below).",
        "code": r"""#include <algorithm>
#include <iostream>
#include <optional>
#include <vector>

// Book p. 276: an optional return value
auto first_divisor(int n) -> std::optional<int> {
  for (int d = 2; d * d <= n; ++d) {
    if (n % d == 0) return d;
  }
  return {};
}

int main() {
  auto hit = first_divisor(100);          // {2}
  if (hit.has_value()) {
    std::cout << "first divisor of 100 = " << *hit << "\n";
  }
  auto miss = first_divisor(97);          // 97 is prime
  std::cout << "prime 97 has divisor: " << std::boolalpha
            << miss.has_value() << "\n";

  // Book p. 279 comparison rules
  auto a = std::optional<int>{};
  auto b = std::optional<int>{};
  auto c = std::optional<int>{4};
  std::cout << "a == b: " << (a == b) << ", b != c: "
            << (b != c) << ", a < c: " << (a < c) << "\n";

  // Book p. 279: empties sort to the front
  auto v = std::vector<std::optional<int>>{{3}, {}, {1}, {}, {2}};
  std::sort(v.begin(), v.end());
  for (const auto& e : v) {
    if (e) std::cout << "{" << *e << "} ";
    else   std::cout << "{} ";
  }
  std::cout << "\n";

  // Book p. 277: value() throws instead of UB
  try {
    auto x = std::optional<int>{};
    std::cout << x.value() << "\n";
  } catch (const std::bad_optional_access& e) {
    std::cout << "value() threw: " << e.what() << "\n";
  }
}
""",
    },
    "pair": {
        "label": "std::pair: minmax + map with structured bindings (pp. 280–281)",
        "expect": "run",
        "note": "Book p. 280: std::minmax({4, 3, 2, 4, 5, 1}) prints \"1 5\". "
                "Then the scores map iterated with structured bindings "
                "(map order: Ari, Neo, Tri).",
        "code": r"""#include <algorithm>
#include <iostream>
#include <map>
#include <string>
#include <utility>

int main() {
  // Book p. 280
  std::pair<int, int> v = std::minmax({4, 3, 2, 4, 5, 1});
  std::cout << v.first << " " << v.second << "\n";  // "1 5"

  // Book pp. 280-281: map of pairs, hidden behind bindings
  auto scores = std::map<std::string, int>{
    {"Neo", 12}, {"Tri", 45}, {"Ari", 33}
  };
  for (auto&& [key, val] : scores) {
    std::cout << key << ": " << val << "\n";
  }

  // A pair of different types (heterogeneous, two elements)
  auto mixed = std::make_pair(std::string{"answer"}, 42);
  std::cout << mixed.first << " = " << mixed.second << "\n";
}
""",
    },
    "tuple": {
        "label": "tuple_for_each / tuple_any_of / structured bindings (pp. 282–287)",
        "expect": "run",
        "note": "Book pp. 284–285: tuple_for_each prints \"1 true Jedi\"; "
                "tuple_any_of over {42, 43.0f, 44.0} finds 44; "
                "structured bindings print Saturn 82 true.",
        "code": r"""#include <functional>
#include <iostream>
#include <string>
#include <tuple>

// Book p. 284: per-index call
template <size_t Index, typename Tuple, typename Func>
void tuple_at(const Tuple& t, Func f) {
  const auto& v = std::get<Index>(t);
  std::invoke(f, v);
}

// Book pp. 284-285: unrolled iteration via if constexpr
template <typename Tuple, typename Func, size_t Index = 0>
void tuple_for_each(const Tuple& t, const Func& f) {
  constexpr auto n = std::tuple_size_v<Tuple>;
  if constexpr (Index < n) {
    tuple_at<Index>(t, f);
    tuple_for_each<Tuple, Func, Index + 1>(t, f);
  }
}

// Book pp. 285-286: tuple_any_of
template <typename Tuple, typename Func, size_t Index = 0>
auto tuple_any_of(const Tuple& t, const Func& f) -> bool {
  constexpr auto n = std::tuple_size_v<Tuple>;
  if constexpr (Index < n) {
    bool success = std::invoke(f, std::get<Index>(t));
    if (success) return true;
    return tuple_any_of<Tuple, Func, Index + 1>(t, f);
  } else {
    return false;
  }
}

int main() {
  using namespace std::string_literals;
  std::cout << std::boolalpha;   // so true prints as "true" (book p. 285)

  auto t = std::tuple{1, true, std::string{"Jedi"}};
  tuple_for_each(t, [](const auto& v) { std::cout << v << " "; });
  std::cout << "\n";                       // "1 true Jedi"

  auto t2 = std::tuple{42, 43.0f, 44.0};
  auto has_44 = tuple_any_of(t2, [](auto v) { return v == 44; });
  std::cout << "has_44: " << std::boolalpha << has_44 << "\n";

  // Book p. 287: structured bindings over a tuple
  auto saturn = std::tuple{"Saturn"s, 82, true};
  const auto& [name, n_moons, rings] = saturn;
  std::cout << name << " " << n_moons << " "
            << (rings ? "true" : "false") << "\n";
}
""",
    },
    "pack": {
        "label": "Variadic pack -> tuple -> make_string (pp. 288–290)",
        "expect": "run",
        "note": "Book p. 290: make_string() from a parameter pack via "
                "std::tie(values...) + tuple_for_each. The book's pack version "
                "concatenates without separators (str is \"C++20\").",
        "code": r"""#include <functional>
#include <iostream>
#include <sstream>
#include <string>
#include <tuple>

template <size_t Index, typename Tuple, typename Func>
void tuple_at(const Tuple& t, Func f) {
  std::invoke(f, std::get<Index>(t));
}

template <typename Tuple, typename Func, size_t Index = 0>
void tuple_for_each(const Tuple& t, const Func& f) {
  constexpr auto n = std::tuple_size_v<Tuple>;
  if constexpr (Index < n) {
    tuple_at<Index>(t, f);
    tuple_for_each<Tuple, Func, Index + 1>(t, f);
  }
}

// Book p. 290: pack -> std::tuple -> tuple_for_each
template <typename ...Ts>
auto make_string(const Ts& ...values) {
  auto ss = std::ostringstream{};
  auto tuple = std::tie(values...);   // expand the pack
  tuple_for_each(tuple, [&ss](const auto& v) { ss << v; });
  return ss.str();
}

int main() {
  auto str0 = make_string(42);
  auto str1 = make_string(42, "hi");
  auto str2 = make_string("C++", 20);
  std::cout << str0 << " | " << str1 << " | " << str2 << "\n";

  // Table 9.1 in action: expand_pack(42, string) ties v0, v1
  auto demo = [](const auto& ...values) {
    auto t = std::tie(values...);
    std::cout << "tuple size: " << std::tuple_size_v<decltype(t)>
              << "\n";
  };
  demo(42, std::string{"hi"}, true);
}
""",
    },
    "variant": {
        "label": "std::variant: holds_alternative, visit, Overloaded (pp. 292–298)",
        "expect": "run",
        "note": "Book pp. 292-296: variant state changes with assignment, "
                "visit() with the Overloaded pattern prints \"Int: 42\", and a "
                "vector<variant> is printed/counted/searched. sizeof values "
                "differ from the book's Clang/libc++ numbers (32/24/8) because "
                "GCC's std::string is 32 bytes.",
        "code": r"""#include <algorithm>
#include <iostream>
#include <string>
#include <variant>
#include <vector>

using VariantType = std::variant<int, std::string, bool>;

// Book p. 295: variadic class template inheriting lambdas
template <class... Lambdas>
struct Overloaded : Lambdas... {
  using Lambdas::operator()...;
};

int main() {
  // Book pp. 292-293
  VariantType v{};
  std::cout << "holds int (first alt): "
            << std::holds_alternative<int>(v) << "\n";
  v = 7;
  v = std::string{"Anne"};
  std::cout << "holds int after overwrite: "
            << std::holds_alternative<int>(v) << "\n";
  v = false;
  std::cout << "holds bool now: "
            << std::holds_alternative<bool>(v) << "\n";

  // Book p. 293: size = biggest alternative + index
  std::cout << "VariantType: " << sizeof(VariantType)
            << ", std::string: " << sizeof(std::string)
            << ", std::size_t: " << sizeof(std::size_t) << "\n";

  // Book p. 296: visit with Overloaded
  auto var = std::variant<int, bool, float>{42};
  std::visit(Overloaded{
    [](int x)   { std::cout << "Int: " << x; },
    [](bool x)  { std::cout << "Bool: " << x; },
    [](float x) { std::cout << "Float: " << x; }
  }, var);
  std::cout << "\n";

  // Book pp. 296-298: heterogeneous vector of variants
  auto c = std::vector<VariantType>{42, std::string{"needle"}, true};
  for (const auto& item : c) {
    std::visit([](const auto& x) { std::cout << x << "\n"; }, item);
  }
  auto num_bools = std::count_if(c.begin(), c.end(),
      [](auto&& item) { return std::holds_alternative<bool>(item); });
  auto contains = std::any_of(c.begin(), c.end(),
      [](auto&& item) {
        return std::holds_alternative<std::string>(item) &&
               std::get<std::string>(item) == "needle";
      });
  std::cout << "bools: " << num_bools
            << ", contains needle: " << contains << "\n";
}
""",
    },
    "except": {
        "label": "Exception safety of std::variant (pp. 293–294)",
        "expect": "run",
        "note": "Book pp. 293-294: emplace() with a throwing constructor — "
                "the variant MAY become valueless (implementation-dependent). "
                "Here GCC/libstdc++ preserves the old double, so the 'else' "
                "branch prints 1; other toolchains can report valueless.",
        "code": r"""#include <iostream>
#include <variant>

struct Widget {
  explicit Widget(int) {    // Throwing constructor
    throw std::exception{};
  }
};

int main() {
  auto var = std::variant<double, Widget>{1.0};
  try {
    var.emplace<1>(42);      // Try to construct a Widget
  } catch (...) {
    std::cout << "exception caught\n";
    if (var.valueless_by_exception()) {
      std::cout << "valueless\n";
    } else {
      std::cout << std::get<0>(var) << "\n";
    }
  }
}
""",
    },
    "reflect": {
        "label": "Reflection: reflect() + Reflectable concept (pp. 301–303)",
        "expect": "run",
        "note": "Book p. 303: constrained operator<< prints \"Kai 4 2568 \" "
                "and \"Ari 2 1068 \". Also sorts players with the tie() "
                "projection from Example 1 (p. 300): Ari, then Bo, then Kai "
                "by (level, score).",
        "code": r"""#include <algorithm>
#include <functional>
#include <iostream>
#include <string>
#include <tuple>
#include <vector>

template <typename Tuple, typename Func, size_t Index = 0>
void tuple_for_each(const Tuple& t, const Func& f) {
  constexpr auto n = std::tuple_size_v<Tuple>;
  if constexpr (Index < n) {
    std::invoke(f, std::get<Index>(t));
    tuple_for_each<Tuple, Func, Index + 1>(t, f);
  }
}

// Book p. 301: reflect() exposes members as a tuple of references
class Player {
public:
  Player(std::string name, int level, int score)
      : name_{std::move(name)}, level_{level}, score_{score} {}
  auto reflect() const {
    return std::tie(name_, level_, score_);
  }
private:
  std::string name_;
  int level_{};
  int score_{};
};

// Book p. 303: constrained only to reflectable types
template <typename T>
concept Reflectable = requires (T& t) { t.reflect(); };

auto& operator<<(std::ostream& os, const Reflectable auto& v) {
  tuple_for_each(v.reflect(), [&os](const auto& m) {
    os << m << " ";
  });
  return os;
}

int main() {
  auto kai = Player{"Kai", 4, 2568};
  auto ari = Player{"Ari", 2, 1068};
  std::cout << kai << "\n" << ari << "\n";

  // Book p. 300: tie() projection comparator, built from reflect()
  auto players = std::vector<Player>{kai, ari, Player{"Bo", 4, 100}};
  auto cmp = [](const Player& lhs, const Player& rhs) {
    auto l = lhs.reflect();
    auto r = rhs.reflect();
    return std::tie(std::get<1>(l), std::get<2>(l)) <
           std::tie(std::get<1>(r), std::get<2>(r));
  };
  std::sort(players.begin(), players.end(), cmp);
  for (const auto& p : players) std::cout << p << "\n";
}
""",
    },
}

REPLACEMENTS9 = {
    "__CH9_BODY__": lambda: build_ch9_body(),
}
