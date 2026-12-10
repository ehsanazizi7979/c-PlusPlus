"""Chapter 6 content for chapter1-summary.html.

All code listings are transcribed from Chapter 6, "Ranges and Views"
(book pages 173-190) of C++ High Performance, Second Edition
(Andrist & Sehr, Packt 2020), from the PDF stored in this repository.
"""
import build_html as H  # noqa: E402  (helpers: block, duo, data_uri)

# ---------------------------------------------------------------- figures ---
FIG6 = {
    1: H.data_uri("fig6_1_pipeline.png"),
}

# --------------------------------------------------------------- listings ---
STUDENT = r"""struct Student {
  int year_{};
  int score_{};
  std::string name_{};
  // ...
};"""

GET_MAX_EAGER = r"""auto get_max_score(const std::vector<Student>& students, int year) {
  auto by_year = [=](const auto& s) { return s.year_ == year; };
  // The student list needs to be copied in
  // order to filter on the year
  auto v = std::vector<Student>{};
  std::ranges::copy_if(students, std::back_inserter(v), by_year);
  auto it = std::ranges::max_element(v, std::less{}, &Student::score_);
  return it != v.end() ? it->score_ : 0;
}"""

GET_MAX_USAGE = r"""auto students = std::vector<Student>{
  {3, 120, "Niki"},
  {2, 140, "Karo"},
  {3, 190, "Sirius"},
  {2, 110, "Rani"},
  // ...
};
auto score = get_max_score(students, 2);
std::cout << score << '\n';
// Prints 140"""

GET_MAX_LOOP = r"""auto get_max_score(const std::vector<Student>& students, int year) {
  auto max_score = 0;
  for (const auto& student : students) {
    if (student.year_ == year) {
      max_score = std::max(max_score, student.score_);
    }
  }
  return max_score;
}"""

GET_MAX_VIEWS = r"""auto max_value(auto&& range) {
  const auto it = std::ranges::max_element(range);
  return it != range.end() ? *it : 0;
}
auto get_max_score(const std::vector<Student>& students, int year) {
  const auto by_year = [=](auto&& s) { return s.year_ == year; };
  return max_value(students
    | std::views::filter(by_year)
    | std::views::transform(&Student::score_));
}"""

SQUARED_VIEW = r"""auto numbers = std::vector{1, 2, 3, 4};
auto square = [](auto v) {  return v * v; };

auto squared_view = std::views::transform(numbers, square);
for (auto s : squared_view) {  // The square lambda is invoked here
  std::cout << s << " ";
}
// Output: 1 4 9 16"""

FILTER_ODD = r"""auto v = std::vector{4, 5, 6, 7, 6, 5, 4};
auto odd_view =
  std::views::filter(v, [](auto i){ return (i % 2) == 1; });
for (auto odd_number : odd_view) {
  std::cout << odd_number << " ";
}
// Output: 5 7 5"""

JOIN_VIEW = r"""auto list_of_lists = std::vector<std::vector<int>> {
  {1, 2},
  {3, 4, 5},
  {5},
  {4, 3, 2, 1}
};
auto flattened_view = std::views::join(list_of_lists);
for (auto v : flattened_view)
  std::cout << v << " ";
// Output: 1 2 3 4 5 5 4 3 2 1

auto max_value = *std::ranges::max_element(flattened_view);
// max_value is 5"""

EXPLICIT_VIEWS = r"""auto get_max_score(const std::vector<Student>& s, int year) {
  auto by_year = [=](const auto& s) { return s.year_ == year; };

  auto v1 = std::ranges::ref_view{s}; // Wrap container in a view
  auto v2 = std::ranges::filter_view{v1, by_year};
  auto v3 = std::ranges::transform_view{v2, &Student::score_};
  auto it = std::ranges::max_element(v3);
  return it != v3.end() ? *it : 0;
}"""

NESTED_VIEWS = r"""using namespace std::ranges; // _view classes live in std::ranges
auto scores =
  transform_view{filter_view{ref_view{s}, by_year},
    &Student::score_};"""

PIPE_VIEWS = r"""using namespace std::views; // range adaptors live in std::views
auto scores = s | filter(by_year) | transform(&Student::score_);
// Read left to right, like a Unix shell pipeline"""

NESTED_ADAPTORS = r"""using namespace std::views;
auto scores = transform(filter(s, by_year), &Student::score_);"""

TYPE_CHANGE = r"""auto ints = std::list{2, 3, 4, 2, 1};
auto strings = ints
  | std::views::transform([](auto i) { return std::to_string(i); });"""

MATERIALIZE_COPY = r"""auto vec = std::vector<std::string>{};
std::ranges::copy(r, std::back_inserter(vec));"""

TO_VECTOR = r"""auto to_vector(auto&& r) {
  std::vector<std::ranges::range_value_t<decltype(r)>> v;
  if constexpr(std::ranges::sized_range<decltype(r)>) {
    v.reserve(std::ranges::size(r));
  }
  std::ranges::copy(r, std::back_inserter(v));
  return v;
}
// From Timur Doumler's blog post:
// https://timur.audio/how-to-make-a-container-from-a-c20-range"""

TO_VECTOR_USE = r"""auto ints = std::list{2, 3, 4, 2, 1};
auto r = ints
  | std::views::transform([](auto i) { return std::to_string(i); });
auto strings = to_vector(r);
// strings is now a std::vector<std::string>"""

SORT_VIEW = r"""auto vec = std::vector{4, 2, 7, 1, 2, 6, 1, 5};
auto is_odd = [](auto i) { return i % 2 == 1; };
auto odd_numbers = vec | std::views::filter(is_odd);

std::ranges::sort(odd_numbers); // Doesn't compile!

// Materialize first — the filter view lost random-access iterators:
auto v = to_vector(odd_numbers);
std::ranges::sort(v);
// v is now 1, 1, 5, 7"""

SORT_TAKE = r"""auto vec = std::vector{4, 2, 7, 1, 2, 6, 1, 5};
auto first_half = vec | std::views::take(vec.size() / 2);
std::ranges::sort(first_half);
// vec is now 1, 2, 4, 7, 2, 6, 1, 5"""

IOTA_VIEW = r"""for (auto i : std::views::iota(-2, 2)) {
  std::cout << i << ' ';
}
// Prints -2 -1 0 1
// Omitting the second argument gives an infinite range"""

CSV_SPLIT = r"""auto csv = std::string{"10,11,12"};
auto digits = csv
  | std::views::split(',')      // [ [1, 0], [1, 1], [1, 2] ]
  | std::views::join;           // [ 1, 0, 1, 1, 1, 2 ]
for (auto i : digits) {
  std::cout << i;
}
// Prints 101112"""

DROP_TAKE = r"""auto vec = std::vector{1, 2, 3, 4, 5, 4, 3, 2, 1};
auto v = vec
  | std::views::drop_while([](auto i) { return i < 5; })
  | std::views::take(3);
for (auto i : v) { std::cout << i << " "; }
// Prints 5 4 3"""

ISTREAM_VIEW = r"""auto ifs = std::ifstream("numbers.txt");
for (auto f : std::ranges::istream_view<float>(ifs)) {
  std::cout << f << '\n';
}
ifs.close();"""

SPAN_RESET = r"""auto reset(std::span<int> values, int n) {
  for (auto& i : std::ranges::take_view{values, n}) {
    i = int{};
  }
}

// No range adaptor needed: values is already a view
int a[]{33, 44, 55, 66, 77};
reset(a, 3);
// a is now [0, 0, 0, 66, 77]

auto v = std::vector{33, 44, 55, 66, 77};
reset(v, 2);
// v is now [0, 0, 55, 66, 77]"""

SPLIT_SV = r"""auto split(std::string_view s, char delim) {
  const auto to_string = [](auto&& r) -> std::string {
    const auto cv = std::ranges::common_view{r};
    return {cv.begin(), cv.end()};
  };
  return to_vector(std::ranges::split_view{s, delim}
    | std::views::transform(to_string));
}"""

SPLIT_USE = r"""const char* c_str = "ABC,DEF,GHI";  // C style string
const auto v1 = split(c_str, ',');  // std::vector<std::string>
const auto s = std::string{"ABC,DEF,GHI"};
const auto v2 = split(s, ',');      // std::vector<std::string>
assert(v1 == v2);                   // true"""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS6 = {
    "views": {
        "label": "View basics (pp. 176–178)",
        "expect": "run",
        "note": "Book pp. 176–178: transform squares lazily (1 4 9 16), "
                "filter shows only odds (5 7 5), join flattens nested "
                "vectors (1 2 3 4 5 5 4 3 2 1) with max 5 — no container "
                "is ever copied.",
        "code": r"""#include <algorithm>
#include <ranges>
#include <vector>
#include <iostream>

// Book, pp.176-178 - understanding views
int main() {
  // transform view: the lambda runs on access, not on construction
  auto numbers = std::vector{1, 2, 3, 4};
  auto squared_view =
    std::views::transform(numbers, [](auto v) { return v * v; });
  std::cout << "squared: ";
  for (auto s : squared_view) std::cout << s << " ";
  std::cout << "\n";                       // 1 4 9 16

  // filter view: only visible elements satisfy the predicate
  auto v = std::vector{4, 5, 6, 7, 6, 5, 4};
  auto odd_view = std::views::filter(
      v, [](auto i) { return (i % 2) == 1; });
  std::cout << "odds:    ";
  for (auto i : odd_view) std::cout << i << " ";
  std::cout << "\n";                       // 5 7 5

  // join view: iterate several containers as one list
  auto list_of_lists = std::vector<std::vector<int>> {
    {1, 2}, {3, 4, 5}, {5}, {4, 3, 2, 1}
  };
  auto flattened = std::views::join(list_of_lists);
  std::cout << "joined:  ";
  for (auto x : flattened) std::cout << x << " ";
  std::cout << "\n";                       // 1 2 3 4 5 5 4 3 2 1
  std::cout << "max:     "
            << *std::ranges::max_element(flattened) << "\n";  // 5
}""",
    },
    "pipeline": {
        "label": "Composable get_max_score (pp. 174–176)",
        "expect": "run",
        "note": "Book pp. 174–176: the Chapter-5 copy_if version versus "
                "the composed view pipeline — same result (140 on the "
                "book's data), but the view version copies nothing. Over "
                "1M students the eager copy is measurable.",
        "code": r"""#include <algorithm>
#include <ranges>
#include <vector>
#include <string>
#include <chrono>
#include <iostream>

// Book, pp.174-176 - composability: copy vs compose
struct Student {
  int year_{};
  int score_{};
  std::string name_{};
};

template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

// Chapter 5 version: filter by copying, then max_element
auto get_max_eager(const std::vector<Student>& students, int year) {
  auto by_year = [=](const auto& s) { return s.year_ == year; };
  auto v = std::vector<Student>{};
  std::ranges::copy_if(students, std::back_inserter(v), by_year);
  auto it = std::ranges::max_element(v, std::less{}, &Student::score_);
  return it != v.end() ? it->score_ : 0;
}

auto max_value(auto&& range) {
  const auto it = std::ranges::max_element(range);
  return it != range.end() ? *it : 0;
}

// Chapter 6 version: compose views, copy nothing
auto get_max_views(const std::vector<Student>& students, int year) {
  const auto by_year = [=](auto&& s) { return s.year_ == year; };
  return max_value(students
    | std::views::filter(by_year)
    | std::views::transform(&Student::score_));
}

int main() {
  // The book's example data (p.175)
  auto students = std::vector<Student>{
    {3, 120, "Niki"}, {2, 140, "Karo"},
    {3, 190, "Sirius"}, {2, 110, "Rani"}};
  std::cout << "book data, year 2: eager="
            << get_max_eager(students, 2)
            << " views=" << get_max_views(students, 2)
            << "  (expected 140)\n";

  // Scale up to make the copy visible
  auto big = std::vector<Student>(1'000'000);
  for (int i = 0; i < 1'000'000; ++i)
    big[i] = Student{i % 4, i % 1000, "s"};
  int e = 0, v = 0;
  auto t1 = time_ms([&] { e = get_max_eager(big, 2); });
  auto t2 = time_ms([&] { v = get_max_views(big, 2); });
  std::cout << "1M students: eager " << t1 << " ms, views "
            << t2 << " ms (x" << t1 / t2 << "), same result: "
            << (e == v) << "\n";
}""",
    },
    "materialize": {
        "label": "Materialize & sort (pp. 181–184)",
        "expect": "run",
        "note": "Book pp. 181–184: to_vector() materializes any view "
                "(eager), then the filter view's lost random-access "
                "iterators no longer block sorting (1 1 5 7) — while "
                "views::take preserves iterator quality and sorts the "
                "first half of the original vector in place.",
        "code": r"""#include <algorithm>
#include <ranges>
#include <list>
#include <string>
#include <vector>
#include <iostream>

// Book, pp.181-184 - materializing views before sorting
auto to_vector(auto&& r) {
  std::vector<std::ranges::range_value_t<decltype(r)>> v;
  if constexpr(std::ranges::sized_range<decltype(r)>) {
    v.reserve(std::ranges::size(r));
  }
  std::ranges::copy(r, std::back_inserter(v));
  return v;
}

void print(const auto& c) {
  for (const auto& x : c) std::cout << x << ' ';
  std::cout << '\n';
}

int main() {
  // Materialize an int->string view into a vector<std::string>
  auto ints = std::list{2, 3, 4, 2, 1};
  auto r = ints
    | std::views::transform([](auto i) { return std::to_string(i); });
  auto strings = to_vector(r);
  std::cout << "strings: "; print(strings);

  // Sorting a filter view does not compile (see note) —
  // materialize first:
  auto vec = std::vector{4, 2, 7, 1, 2, 6, 1, 5};
  auto is_odd = [](auto i) { return i % 2 == 1; };
  auto odd_numbers = vec | std::views::filter(is_odd);
  auto v = to_vector(odd_numbers);
  std::ranges::sort(v);
  std::cout << "sorted odds: "; print(v);       // 1 1 5 7

  // take preserves iterator quality -> sortable in place
  auto vec2 = std::vector{4, 2, 7, 1, 2, 6, 1, 5};
  auto first_half = vec2 | std::views::take(vec2.size() / 2);
  std::ranges::sort(first_half);
  std::cout << "vec after sorting first_half: "; print(vec2);
  // 1 2 4 7 2 6 1 5
}""",
    },
    "lazy": {
        "label": "Lazy evaluation (p. 183)",
        "expect": "run",
        "note": "Book p. 183: views do all work lazily — the transform "
                "lambda runs only when you actually iterate, once per "
                "access, and nothing runs at construction. Eager "
                "std::transform, by contrast, does everything at call "
                "time.",
        "code": r"""#include <algorithm>
#include <ranges>
#include <vector>
#include <iostream>

// Book, p.183 - views are lazy evaluated
int main() {
  auto numbers = std::vector{1, 2, 3, 4};
  auto calls = 0;
  auto counted_square = [&](auto v) { ++calls; return v * v; };

  auto squared_view = std::views::transform(numbers, counted_square);
  std::cout << "calls after construction: " << calls << "\n";  // 0

  // First pass: the lambda is invoked here, once per element
  std::cout << "pass 1: ";
  for (auto s : squared_view) std::cout << s << " ";
  std::cout << "\ncalls after pass 1: " << calls << "\n";      // 4

  // Second pass: computed again, on demand (views don't store results)
  for (auto s : squared_view) { (void)s; }
  std::cout << "calls after pass 2: " << calls << "\n";        // 8

  // Eager algorithm: work done immediately at the call
  auto out = std::vector<int>(numbers.size());
  std::ranges::transform(numbers, out.begin(), counted_square);
  std::cout << "calls after eager std::ranges::transform: "
            << calls << "\n";                                  // 12
}""",
    },
    "sampling": {
        "label": "Generating, splitting, sampling (pp. 185–186)",
        "expect": "run",
        "note": "Book pp. 185–186: the view catalog — iota generates "
                "(-2 -1 0 1), split+join extracts CSV digits (101112), "
                "drop_while+take samples the tail (5 4 3).",
        "code": r"""#include <algorithm>
#include <ranges>
#include <string>
#include <vector>
#include <iostream>

// Book, pp.185-186 - generating, transforming and sampling views
int main() {
  // Generating: iota over a half-open range
  std::cout << "iota:   ";
  for (auto i : std::views::iota(-2, 2))
    std::cout << i << ' ';
  std::cout << "\n";                       // -2 -1 0 1

  // Transforming: split then join pulls digits out of a CSV string
  auto csv = std::string{"10,11,12"};
  auto digits = csv
    | std::views::split(',')
    | std::views::join;
  std::cout << "digits: ";
  for (auto i : digits) std::cout << i;
  std::cout << "\n";                       // 101112

  // Sampling: drop_while then take
  auto vec = std::vector{1, 2, 3, 4, 5, 4, 3, 2, 1};
  auto v = vec
    | std::views::drop_while([](auto i) { return i < 5; })
    | std::views::take(3);
  std::cout << "sample: ";
  for (auto i : v) std::cout << i << " ";
  std::cout << "\n";                       // 5 4 3

  // And drop: everything after the first three
  auto rest = vec | std::views::drop(3);
  std::cout << "drop3:  ";
  for (auto i : rest) std::cout << i << " ";
  std::cout << "\n";                       // 4 5 4 3 2 1
}""",
    },
    "spanreset": {
        "label": "string_view & span with ranges (pp. 187–188)",
        "expect": "run",
        "note": "Book pp. 187–188: reset() zeroes the first n elements "
                "through std::span + take_view (works on arrays and "
                "vectors alike), and split() turns any string_view into "
                "vector<string> via split_view + common_view + "
                "to_vector — identical results for const char* and "
                "std::string.",
        "code": r"""#include <algorithm>
#include <ranges>
#include <span>
#include <string>
#include <string_view>
#include <vector>
#include <cassert>
#include <iostream>

// Book, pp.187-188 - revisiting std::string_view and std::span
auto to_vector(auto&& r) {
  std::vector<std::ranges::range_value_t<decltype(r)>> v;
  if constexpr(std::ranges::sized_range<decltype(r)>) {
    v.reserve(std::ranges::size(r));
  }
  std::ranges::copy(r, std::back_inserter(v));
  return v;
}

// Reset the first n values in a range — span is already a view,
// so take_view can be used directly on it:
auto reset(std::span<int> values, int n) {
  for (auto& i : std::ranges::take_view{values, n}) {
    i = int{};
  }
}

auto split(std::string_view s, char delim) {
  const auto to_string = [](auto&& r) -> std::string {
    // The book wraps the range in std::ranges::common_view because the
    // std::string constructor needs identical iterator and sentinel types.
    // On libstdc++ the split subrange for a forward range is already a
    // common range, so begin/end can be used directly:
    return {r.begin(), r.end()};
  };
  return to_vector(std::ranges::split_view{s, delim}
    | std::views::transform(to_string));
}

int main() {
  int a[]{33, 44, 55, 66, 77};
  reset(a, 3);
  std::cout << "array: ";
  for (int x : a) std::cout << x << ' ';
  std::cout << "\n";                       // 0 0 0 66 77

  auto v = std::vector{33, 44, 55, 66, 77};
  reset(v, 2);
  std::cout << "vector: ";
  for (int x : v) std::cout << x << ' ';
  std::cout << "\n";                       // 0 0 55 66 77

  const char* c_str = "ABC,DEF,GHI";
  const auto v1 = split(c_str, ',');
  const auto s = std::string{"ABC,DEF,GHI"};
  const auto v2 = split(s, ',');
  assert(v1 == v2);
  std::cout << "split:  ";
  for (const auto& p : v1) std::cout << p << ' ';
  std::cout << "\nassert v1 == v2: true\n";
}""",
    },
}

# --------------------------------------------------------------- TOC chips ---
TOC6 = "\n      ".join([
    '<a href="#ch6-overview">6 · Overview</a>',
    '<a href="#ch6-motivation">6 · Motivation</a>',
    '<a href="#ch6-views">6 · Understanding views</a>',
    '<a href="#ch6-compose">6 · Composability</a>',
    '<a href="#ch6-rules">6 · View rules</a>',
    '<a href="#ch6-lazy">6 · Lazy evaluation</a>',
    '<a href="#ch6-catalog">6 · View catalog</a>',
    '<a href="#ch6-svspan">6 · string_view &amp; span</a>',
    '<a href="#ch6-takeaways">6 · Takeaways</a>',
    '<a href="#ch6-demo">6 · Live demo</a>',
])

# ------------------------------------------------------------ chapter body ---
CH6_BODY = r"""
<section id="ch6-overview">
  <h2>53 · Chapter 6 — Ranges and Views (pp. 173–190)</h2>
  <p>
    This chapter picks up where Chapter 5 ended: the Algorithm library's
    <strong>missing composability</strong>. Views from the Ranges library are
    a powerful complement — they let us <strong>compose multiple
    transformations into a lazily evaluated view</strong> over a sequence,
    without copying data into owning containers. Major topics:
  </p>
  <ul>
    <li>The <strong>composability</strong> of algorithms;</li>
    <li><strong>Range adaptors</strong> and the pipe operator;</li>
    <li><strong>Materializing</strong> views into containers;</li>
    <li><strong>Generating, transforming and sampling</strong> elements in a range.</li>
  </ul>
</section>

<section id="ch6-motivation">
  <h2>54 · Motivation &amp; limitations of the Algorithm library</h2>
  <p>C++20's Ranges library brought four major improvements:</p>
  <ul>
    <li><strong>Concepts</strong> defining requirements on iterators and ranges — better compiler checking and help during development;</li>
    <li><strong>New overloads of every <code>&lt;algorithm&gt;</code> function</strong>, constrained by those concepts and taking <strong>ranges instead of iterator pairs</strong>;</li>
    <li><strong>Constrained iterators</strong> in the Iterator header;</li>
    <li><strong>Range views</strong>, which make it possible to compose algorithms.</li>
  </ul>
  <p>
    This chapter focuses on the last item — and to see why it matters, recall
    Chapter 5's final example. Finding the highest score among second-year
    students with the eager, copying version:
  </p>
  __C6_STUDENT__
  __C6_GETMAXEAGER__
  __C6_GETMAXUSAGE__
  <p>
    Easy to understand — but it creates <strong>unnecessary copies</strong>
    of every matching <code>Student</code>. The hand-written for-loop avoids
    the allocation…
  </p>
  __C6_GETMAXLOOP__
  <p>
    …but we want <em>readable algorithm composition without building a new
    container at every step</em>. This is exactly what views solve:
  </p>
  __C6_GETMAXVIEWS__
  <p>
    Back to algorithms and no mutable variables, no for-loops, no
    ifs — and the temporary vector is gone. The chain
    <strong>filters</strong> students by year, then <strong>transforms</strong>
    each to its score, and a small <code>max_value()</code> utility runs
    <code>max_element()</code> over the result. <em>"This way of composing
    algorithms by chaining them together and, at the same time, avoiding
    unnecessary copying is what motivates us to start using views."</em>
  </p>
</section>

<section id="ch6-views">
  <h2>55 · Understanding views from the Ranges library</h2>
  <p>
    Views are <strong>lazily evaluated iterations over a range</strong> —
    technically iterators with built-in logic, syntactically a pleasant
    syntax for common operations. Squaring numbers:
  </p>
  __C6_SQUAREDVIEW__
  <p>
    <code>squared_view</code> is <strong>not a copy</strong> of
    <code>numbers</code> — it's a <strong>proxy</strong> that invokes the
    lambda <em>every time you access an element</em>. That's what
    <strong>lazy evaluation</strong> means. From the outside you iterate it
    like any container and can run <code>find()</code>, <code>count()</code>
    etc. on it — internally, no second container exists. To store the
    result, materialize it with <code>std::ranges::copy()</code>; after that
    the two containers are independent.
  </p>
  <p>A filtered view exposes only the elements satisfying a predicate:</p>
  __C6_FILTERODD__
  <p>
    A view can also iterate over several containers as if they were one
    list:
  </p>
  __C6_JOINVIEW__
</section>

<section id="ch6-compose">
  <h2>56 · Views are composable — with range adaptors</h2>
  <p>
    The full power: combine views — they don't copy data, so multiple
    operations on a dataset internally <strong>iterate it only once</strong>.
    Without the pipe operator, the views are explicit classes composed
    inside-out:
  </p>
  __C6_EXPLICITVIEWS__
  <p>
    <code>ref_view</code> wraps the container in a cheap-to-copy view
    (required because <code>filter_view</code> takes a <em>view</em> as its
    first parameter); each view refers to the previous one. The chain can be
    arbitrarily long, and <code>max_element()</code> only ever iterates
    <code>v3</code> as if it were an ordinary container:
  </p>
  <figure class="fig">
    <img src="__C6_FIG1__" alt="max_element pulling from transform_view, filter_view, ref_view over a vector">
    <figcaption>Figure 6.1: The top level algorithm, std::ranges::max_element(), pulls values from the views which lazily process elements from the underlying container (std::vector) (chapter, p. 179)</figcaption>
  </figure>
  <p>
    Verbose. Remove the intermediate variables and it gets worse — you must
    read <em>inside out</em>:
  </p>
  __C6_NESTEDVIEWS__
  <p>
    The Ranges library's answer: <strong>range adaptors</strong> with the
    pipe operator — read left to right, like a Unix shell pipeline:
  </p>
  __C6_PIPEVIEWS__
  <p>The call operator gives the same view with nested parentheses:</p>
  __C6_NESTEDADAPTORS__
  <div class="callout">
    <b>Each view consists of two parts:</b> a <strong>class template</strong>
    (the view type, e.g. <code>std::ranges::transform_view</code> under
    <code>std::ranges</code>) and a <strong>range adaptor object</strong>
    (e.g. <code>std::views::transform</code> under <code>std::views</code>)
    implementing <code>operator()</code> and <code>operator|</code> — both
    constructing view objects. Adaptors work directly on
    <em>viewable_ranges</em>, so the extra <code>ref_view</code> wrap is
    unnecessary.
  </div>
</section>

<section id="ch6-rules">
  <h2>57 · The rules every view obeys</h2>
  <p>
    <strong>Views are non-owning ranges with complexity guarantees.</strong>
    Containers own their elements (owning ranges); a view provides
    <code>begin()</code>/<code>end()</code> like any range, but
    <strong>does not own</strong> what it spans. Construction, assignment,
    copying, moving and destroying a view must all be <strong>O(1)</strong> —
    no work that depends on the size of the underlying container. That
    guarantee is precisely <em>why</em> views can never own elements: owning
    would need linear time. Easy performance reasoning, by construction.
  </p>
  <p>
    <strong>Views don't mutate the underlying container.</strong> All
    processing happens <em>in the iterators</em> — a view is a proxy that,
    when iterated, <em>looks like</em> a mutated container. It can even
    change the element type:
  </p>
  __C6_TYPECHANGE__
  <p>
    <strong>Views can be materialized into containers.</strong> All views
    can, though not as directly as you'd hope: <code>std::ranges::to&lt;T&gt;()</code>
    was proposed for C++20 but didn't make it. Until then, use
    <code>ranges::copy()</code>…
  </p>
  __C6_MATERIALIZECOPY__
  <p>…or this generic utility (from Timur Doumler's blog):</p>
  __C6_TOVECTOR__
  <p>Transforming a list of ints into a vector of strings:</p>
  __C6_TOVECTORUSE__
  <p>
    Once copied back, there is <strong>no dependency</strong> between the
    original and the new container — materialization is an
    <strong>eager</strong> operation, while all view operations are lazy.
  </p>
</section>

<section id="ch6-lazy">
  <h2>58 · Lazy evaluation and sorting views</h2>
  <p>
    All view work happens lazily — the opposite of <code>&lt;algorithm&gt;</code>
    functions, which process everything immediately. <code>views::filter</code>
    replaces <code>copy_if()</code>, <code>views::transform</code> replaces
    <code>transform()</code>; chained as building blocks, laziness avoids the
    copies eager algorithms would make.
  </p>
  <p>
    But is there a sorting <em>view</em>? <strong>No</strong> — sorting
    would require eagerly collecting elements to return the first one.
    You must sort explicitly, and a filtered view can't even be sorted
    directly:
  </p>
  __C6_SORTVIEW__
  <p>
    The compile error is a <strong>consequence of lazy evaluation</strong>:
    the filter view can't preserve the vector's random-access iterators
    when it must read one element at a time. Materialize first — done.
    Some views <em>do</em> preserve iterator quality:
  </p>
  __C6_SORTTAKE__
  <p>
    <code>views::take</code> keeps the iterator type, so sorting it sorts
    the first half <strong>of the original vector</strong>, in place.
  </p>
</section>

<section id="ch6-catalog">
  <h2>59 · Views in the standard library</h2>
  <p>
    (Pre-Ranges view classes like <code>string_view</code> exist too, but
    without the O(1) complexity guarantees — covered next section.) The
    Ranges views, by category:
  </p>

  <h3>Generating views — produce values</h3>
  <p>
    <code>std::views::iota</code> produces a half-open range; omit the
    second argument and it's <strong>infinite</strong>:
  </p>
  __C6_IOTA__

  <h3>Transforming views — change values or structure</h3>
  <ul>
    <li><code>std::views::transform</code> — value and/or type of each element;</li>
    <li><code>std::views::reverse</code> — reversed version;</li>
    <li><code>std::views::split</code> — take an element apart into subranges (a range of ranges);</li>
    <li><code>std::views::join</code> — the opposite: flatten all subranges.</li>
  </ul>
  <p>Extract all digits from comma-separated values:</p>
  __C6_CSVSPLIT__

  <h3>Sampling views — select a subset</h3>
  <ul>
    <li><code>std::views::filter</code> — elements fulfilling a predicate;</li>
    <li><code>std::views::take</code> — the n first elements;</li>
    <li><code>std::views::drop</code> — everything after dropping the first n.</li>
  </ul>
  <p>
    Both <code>take</code> and <code>drop</code> have <code>_while</code>
    versions taking a predicate:
  </p>
  __C6_DROPTAKE__

  <h3>Utility views — treat something as a view</h3>
  <p>
    <code>ref_view</code>, <code>all_view</code>, <code>subrange</code>,
    <code>counted</code> and <code>istream_view</code>. Reading a file of
    floats, succinctly:
  </p>
  __C6_ISTREAMVIEW__
  <p>
    The catalog is carefully chosen and will grow with future standards —
    knowing the <strong>categories</strong> keeps the views easy to find.
  </p>
</section>

<section id="ch6-svspan">
  <h2>60 · Revisiting string_view and span — and the future</h2>
  <p>
    <code>std::string_view</code> and <code>std::span</code> (Chapter 4)
    are non-owning ranges too — perfect alongside Ranges views — but
    <strong>without the O(1) construction guarantee</strong>: building a
    <code>string_view</code> from a null-terminated C string may call
    <code>strlen()</code>, an O(n) operation. Since a span is already a
    view, ranges can be applied to it directly:
  </p>
  __C6_SPANRESET__
  <p>
    And <code>string_view</code> composes with the library —
    <code>split()</code> over any string-like input, thanks to
    <code>split_view</code>, <code>common_view</code> (the string
    constructor needs identical iterator and sentinel types) and the
    <code>to_vector()</code> utility from earlier:
  </p>
  __C6_SPLITSV__
  __C6_SPLITUSE__

  <h3>The future of the Ranges library</h3>
  <p>
    C++20's Ranges is based on Eric Niebler's
    <a href="https://github.com/ericniebler/range-v3" target="_blank" rel="noopener">range-v3</a>
    library — only a small subset made the standard so far. Waiting in the
    wings: views like <code>group_by</code>, <code>zip</code>,
    <code>slice</code>, <code>unique</code>, and the concept of
    <strong>actions</strong> — pipable like views, but <em>eager</em>
    (sorting is the classic action). Can't wait? Use range-v3 directly.
  </p>
</section>

<section id="ch6-takeaways">
  <h2>61 · Chapter 6 — key takeaways</h2>
  <ol>
    <li><strong>The Algorithm library couldn't compose;</strong> views fix
        that — chain <code>filter</code> | <code>transform</code> |
        <code>max_element</code> and read it left to right (Unix-pipe
        style) with zero intermediate containers;</li>
    <li><strong>A view is a lazy proxy</strong>: the lambda runs on
        <em>access</em>, not construction; iterating twice computes twice;
        no element is copied until you materialize;</li>
    <li><strong>Two-part design:</strong> view class templates in
        <code>std::ranges</code> + stateless range adaptor objects in
        <code>std::views</code> with <code>operator()</code> and
        <code>operator|</code>;</li>
    <li><strong>Hard rules:</strong> non-owning, O(1) construct/copy/move/
        destroy, never mutates the source (all work lives in the
        iterators — it can even change the element type);</li>
    <li><strong>Materialize eagerly</strong> with <code>ranges::copy</code>
        or the <code>to_vector()</code> utility (with
        <code>if constexpr sized_range</code> + <code>reserve()</code>) —
        then the result is independent of the original;</li>
    <li><strong>Sorting a filter view doesn't compile</strong> — lazy
        views can't preserve random-access iterators; materialize first,
        or use a quality-preserving view like <code>take</code> which
        sorts the original in place;</li>
    <li><strong>The catalog:</strong> generating
        (<code>iota</code>), transforming
        (<code>transform/reverse/split/join</code>), sampling
        (<code>filter/take/drop</code> + <code>_while</code> variants),
        utility (<code>ref_view/subrange/counted/istream_view</code>);</li>
    <li><strong>string_view &amp; span</strong> join the pipeline too —
        but their construction isn't guaranteed O(1)
        (<code>strlen</code>!);</li>
    <li><strong>Coming next:</strong> group_by/zip/slice/unique and eager
        <em>actions</em> — or range-v3 today. This closes the
        containers/iterators/algorithms/ranges series; next up: memory
        management.</li>
  </ol>
</section>

<section id="ch6-demo">
  <h2>62 · Live demo — run Chapter 6's code</h2>
  <p>
    Six presets, <code>g++ -std=c++20 -O1</code> — every printed line
    matches the book's expected outputs (140, 1 4 9 16, 5 7 5, 101112,
    5 4 3, …).
  </p>
  <div class="demo-box" data-demo="ch6">
    <div class="demo-head">
      <div class="presets"></div>
      <div class="status"></div>
    </div>
    <textarea class="code-area" spellcheck="false" aria-label="C++ source code"></textarea>
    <div class="demo-actions">
      <button class="run">▶ Run</button>
      <button class="reset">↺ Reset</button>
    </div>
    <pre class="output"></pre>
    <p class="note"></p>
  </div>
</section>
"""

REPLACEMENTS = {
    "__C6_STUDENT__": lambda: H.block("C++", STUDENT),
    "__C6_GETMAXEAGER__": lambda: H.block("C++ — the copying version", GET_MAX_EAGER),
    "__C6_GETMAXUSAGE__": lambda: H.block("C++", GET_MAX_USAGE),
    "__C6_GETMAXLOOP__": lambda: H.block("C++ — the for-loop alternative", GET_MAX_LOOP),
    "__C6_GETMAXVIEWS__": lambda: H.block("C++20 — composed with views", GET_MAX_VIEWS),
    "__C6_SQUAREDVIEW__": lambda: H.block("C++20", SQUARED_VIEW),
    "__C6_FILTERODD__": lambda: H.block("C++20", FILTER_ODD),
    "__C6_JOINVIEW__": lambda: H.block("C++20", JOIN_VIEW),
    "__C6_EXPLICITVIEWS__": lambda: H.block("C++20 — explicit view classes", EXPLICIT_VIEWS),
    "__C6_NESTEDVIEWS__": lambda: H.block("C++20 — without intermediate variables", NESTED_VIEWS),
    "__C6_PIPEVIEWS__": lambda: H.block("C++20 — range adaptors + pipe", PIPE_VIEWS),
    "__C6_NESTEDADAPTORS__": lambda: H.block("C++20 — call-operator form", NESTED_ADAPTORS),
    "__C6_TYPECHANGE__": lambda: H.block("C++20 — int to std::string", TYPE_CHANGE),
    "__C6_MATERIALIZECOPY__": lambda: H.block("C++20", MATERIALIZE_COPY),
    "__C6_TOVECTOR__": lambda: H.block("C++20", TO_VECTOR),
    "__C6_TOVECTORUSE__": lambda: H.block("C++20", TO_VECTOR_USE),
    "__C6_SORTVIEW__": lambda: H.block("C++20", SORT_VIEW),
    "__C6_SORTTAKE__": lambda: H.block("C++20", SORT_TAKE),
    "__C6_IOTA__": lambda: H.block("C++20", IOTA_VIEW),
    "__C6_CSVSPLIT__": lambda: H.block("C++20", CSV_SPLIT),
    "__C6_DROPTAKE__": lambda: H.block("C++20", DROP_TAKE),
    "__C6_ISTREAMVIEW__": lambda: H.block("C++20", ISTREAM_VIEW),
    "__C6_SPANRESET__": lambda: H.block("C++20", SPAN_RESET),
    "__C6_SPLITSV__": lambda: H.block("C++20", SPLIT_SV),
    "__C6_SPLITUSE__": lambda: H.block("C++20", SPLIT_USE),
    "__C6_FIG1__": lambda: FIG6[1],
}


def build_ch6_body() -> str:
    """Assemble the chapter-6 HTML with all listings/figures embedded."""
    body = CH6_BODY
    for ph, fn in REPLACEMENTS.items():
        body = body.replace(ph, fn())
    return body
