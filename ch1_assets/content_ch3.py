"""Chapter 3 content for chapter1-summary.html.

All code listings are transcribed from Chapter 3, "Analyzing and Measuring
Performance" (book pages 67-98) of C++ High Performance, Second Edition
(Andrist & Sehr, Packt 2020), from the PDF stored in this repository.
"""
import build_html as H  # noqa: E402  (helpers: block, duo, data_uri)

# ---------------------------------------------------------------- figures ---
FIG3_1 = H.data_uri("fig3_1_linear.png")       # Figure 3.1 (book p. 69)
FIG3_2 = H.data_uri("fig3_2_log.png")          # Figure 3.2 (book p. 71)
FIG3_3 = H.data_uri("fig3_3_growth.png")       # Figure 3.3 (book p. 73)
FIG3_4 = H.data_uri("fig3_4_callgraph.png")    # Figure 3.4 (book p. 83)
FIG3_5 = H.data_uri("fig3_5_profiler.png")     # Figure 3.5 (book p. 86)
FIG3_6 = H.data_uri("fig3_6_microbench.png")   # Figure 3.6 (book p. 88)
FIG3_7 = H.data_uri("fig3_7_plot.png")         # Figure 3.7 (book p. 96)

# --------------------------------------------------------------- listings ---
LINEAR_SEARCH = r"""bool linear_search(const std::vector<int>& vals, int key) noexcept {
  for (const auto& v : vals) {
    if (v == key) {
      return true;
    }
  }
  return false;
}"""

POINT_SEARCH = r"""struct Point {
  int x_{};
  int y_{};
};

bool linear_search(const std::vector<Point>& a, const Point& key) {
  for (size_t i = 0; i < a.size(); ++i) {
    if (a[i].x_ == key.x_ && a[i].y_ == key.y_) {
      return true;
    }
  }
  return false;
}"""

BINARY_SEARCH = r"""bool binary_search(const std::vector<int>& a, int key) {
  auto low = 0;
  auto high = static_cast<int>(a.size()) - 1;
  while (low <= high) {
    const auto mid = std::midpoint(low, high); // C++20
    if (a[mid] < key) {
      low = mid + 1;
    } else if (a[mid] > key) {
      high = mid - 1;
    } else {
      return true;
    }
  }
  return false;
}"""

INSERTION_SORT = r"""void insertion_sort(std::vector<int>& a) {
  for (size_t i = 1; i < a.size(); ++i) {
    auto j = i;
    while (j > 0 && a[j-1] > a[j]) {
      std::swap(a[j], a[j-1]);
      --j;
    }
  }
}"""

PUSH_BACK_SNIPPET = r"""if (internal_array.size() > size) {
  internal_array[size] = new_element;
  ++size;
}"""

BIGO_DEF = r"""Informal definition:

If f(n) is a function that specifies the running time of an algorithm with
input size n, we say that f(n) is O(g(n)) if there is a constant k such that
f(n) <= k * g(n).

In practice:
  1. eliminate all terms except the one with the largest growth rate
  2. remove any constant factors

Example: f(n) = 4n^2 + 30n + 100  ->  keep 4n^2  ->  drop 4  ->  O(n^2)"""

AMORTIZED_MATH = r"""Amortized analysis of a sequence of m operations:

  T(m) = t0 + t1 + t2 + ... + t(m-1)
  where t0 = 1, t1 = n, t2 = 1, t3 = n, ... (half constant, half linear)

  T(m) = n*m/2 + 1*m/2 = (n + 1)m / 2

  T(m)/m = (n + 1) / 2 = O(n)          <- amortized cost per operation

But if expensive operations are rare (T(n) + T(1) + T(1) + ...),
the amortized cost drops to O(1).

std::vector with doubling growth factor:
  grow cost = sum of 2^i for i = 1..log2(m)   (geometric series)
            = 2 - 2^(log2(m)+1) / (1 - 2)
            = 2m - 2 = O(m)

  T(m)/m = O(1)  <- amortized constant time for push_back()"""

SPEEDUP_MATH = r"""Speedup of execution time = Told / Tnew

  Told = 10 ms, Tnew = 4 ms
  speedup = 10 ms / 4 ms = 2.5      (a speedup of 1 means no speedup at all)

% Improvement = 100 * (1 - 1 / speedup)
              = 100 * (1 - 1/2.5)
              = 60%"""

AMDHAHL_MATH = r"""Amdahl's law:

  overall speedup = 1 / ((1 - p) + p / s)

  p = proportional execution time of the optimized part
  s = local speedup of that part

Extremes:
  p = 0,   s = 5x    ->  1x   (the part doesn't matter)
  p = 1,   s = 5x    ->  5x   (the part is everything)
  p = 0.5, s = inf   ->  2x   (the part is gone)

Example: p = 0.01, s = 2x
  overall speedup = 1 / ((1 - 0.01) + 0.01/2) = 1.005"""

PERF_STAT = r"""Performance counter stats for './my-prog':
     1 129,86 msec task-clock               # 1,000 CPUs utilized
            8      context-switches         # 0,007 K/sec
            0      cpu-migrations           # 0,000 K/sec
       97 810      page-faults              # 0,087 M/sec
3 968 043 041      cycles                   # 3,512 GHz
1 250 538 491      stalled-cycles-frontend  # 31,52% frontend cycles idle
  497 225 466      stalled-cycles-backend   # 12,53% backend cycles idle
6 237 037 204      instructions             # 1,57  insn per cycle
                                            # 0,20  stalled cycles per insn
1 853 556 742      branches                 # 1640,516 M/sec
    3 486 026      branch-misses            # 0,19% of all branches
  1,130355771 sec  time elapsed
  1,026068000 sec  user
  0,104210000 sec  sys"""

SCOPED_TIMER = r"""class ScopedTimer {
public:
  using ClockType = std::chrono::steady_clock;
  ScopedTimer(const char* func)
      : function_name_{func}, start_{ClockType::now()} {}
  ScopedTimer(const ScopedTimer&) = delete;
  ScopedTimer(ScopedTimer&&) = delete;
  auto operator=(const ScopedTimer&) -> ScopedTimer& = delete;
  auto operator=(ScopedTimer&&) -> ScopedTimer& = delete;
  ~ScopedTimer() {
    using namespace std::chrono;
    auto stop = ClockType::now();
    auto duration = (stop - start_);
    auto ms = duration_cast<milliseconds>(duration).count();
    std::cout << ms << " ms " << function_name_ << '\n';
  }

private:
  const char* function_name_{};
  const ClockType::time_point start_{};
};"""

TIMER_USAGE = r"""auto some_function() {
  ScopedTimer timer{"some_function"};
  // ...
}"""

MEASURE_MACRO = r"""#if USE_TIMER
#define MEASURE_FUNCTION() ScopedTimer timer{__func__}
#else
#define MEASURE_FUNCTION()
#endif"""

MEASURE_USAGE = r"""auto some_function() {
  MEASURE_FUNCTION();
  // ...
}

// Assuming USE_TIMER is defined when compiling, each call prints:
// 2.3 ms some_function"""

GEN_VEC = r"""auto gen_vec(int n) {
  std::vector<int> v;
  for (int i = 0; i < n; ++i) {
    v.push_back(i);
  }
  return v;
}"""

NAIVE_MAIN = r"""int main() { // Don't do performance tests like this!
  ScopedTimer timer("linear_search");
  int n = 1024;
  auto v = gen_vec(n);
  linear_search(v, n);
}"""

GBM_SIMPLE = r"""#include <benchmark/benchmark.h> // Non-standard header
#include <vector>
bool linear_search(const std::vector<int>& v, int key) { /* ... */ }
auto gen_vec(int n) { /* ... */ }
static void bm_linear_search(benchmark::State& state) {
  auto n = 1024;
  auto v = gen_vec(n);
  for (auto _ : state) {
    benchmark::DoNotOptimize(linear_search(v, n));
  }
}
BENCHMARK(bm_linear_search); // Register benchmarking function
BENCHMARK_MAIN();"""

GBM_OUTPUT_1 = r"""-------------------------------------------------------------------
Benchmark                Time   CPU           Iterations
-------------------------------------------------------------------
bm_linear_search         361 ns 361 ns        1945664"""

GBM_RANGE = r"""static void bm_linear_search(benchmark::State& state) {
  auto n = state.range(0);
  auto v = gen_vec(n);
  for (auto _ : state) {
    benchmark::DoNotOptimize(linear_search(v, n));
  }
}
BENCHMARK(bm_linear_search)->RangeMultiplier(2)->Range(64, 256);"""

GBM_OUTPUT_2 = r"""-------------------------------------------------------------------
Benchmark                Time    CPU          Iterations
-------------------------------------------------------------------
bm_linear_search/64      17.9 ns 17.9 ns      38143169
bm_linear_search/128     44.3 ns 44.2 ns      15521161
bm_linear_search/256     74.8 ns 74.7 ns      8836955"""

GBM_FULL = r"""#include <benchmark/benchmark.h>
#include <vector>
bool linear_search(const std::vector<int>& v, int key) { /* ... */ }
bool binary_search(const std::vector<int>& v, int key) { /* ... */ }
auto gen_vec(int n) { /* ... */ }
static void bm_linear_search(benchmark::State& state) {
  auto n = state.range(0);
  auto v = gen_vec(n);
  for (auto _ : state) {
    benchmark::DoNotOptimize(linear_search(v, n));
  }
  state.SetComplexityN(n);
}
static void bm_binary_search(benchmark::State& state) {
  auto n = state.range(0);
  auto v = gen_vec(n);
  for (auto _ : state) {
    benchmark::DoNotOptimize(binary_search(v, n));
  }
  state.SetComplexityN(n);
}
BENCHMARK(bm_linear_search)->RangeMultiplier(2)->
  Range(64, 4096)->Complexity();
BENCHMARK(bm_binary_search)->RangeMultiplier(2)->
  Range(64, 4096)->Complexity();
BENCHMARK_MAIN();"""

GBM_OUTPUT_3 = r"""-------------------------------------------------------------------
Benchmark                Time     CPU         Iterations
-------------------------------------------------------------------
bm_linear_search/64      18.0 ns  18.0 ns     38984922
bm_linear_search/128     45.8 ns  45.8 ns     15383123
...
bm_linear_search/8192    1988 ns  1982 ns     331870
bm_linear_search_BigO    0.24 N   0.24 N
bm_linear_search_RMS        4 %   4 %
bm_binary_search/64      4.16 ns  4.15 ns     169294398
bm_binary_search/128     4.52 ns  4.52 ns     152284319
...
bm_binary_search/4096    8.27 ns  8.26 ns     80634189
bm_binary_search/8192    8.90 ns  8.90 ns     77544824
bm_binary_search_BigO    0.67 lgN 0.67 lgN
bm_binary_search_RMS        3 %   3 %"""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS3 = {
    "search": {
        "label": "Linear vs binary search (pp. 68–71)",
        "expect": "run",
        "note": "Book pp. 68–71: worst-case searches on sorted vectors. Linear "
                "search scans every element (O(n)), binary search halves the "
                "range each iteration (O(log n)) — at n = 100,000 the gap is "
                "the same one shown in the chapter's Table 3.1.",
        "code": r"""#include <vector>
#include <numeric>
#include <chrono>
#include <iostream>

// Book, pp.68-70 - linear_search vs binary_search
bool linear_search(const std::vector<int>& vals, int key) noexcept {
  for (const auto& v : vals) {
    if (v == key) return true;
  }
  return false;
}

bool binary_search(const std::vector<int>& a, int key) {
  auto low = 0;
  auto high = static_cast<int>(a.size()) - 1;
  while (low <= high) {
    const auto mid = std::midpoint(low, high); // C++20
    if (a[mid] < key) low = mid + 1;
    else if (a[mid] > key) high = mid - 1;
    else return true;
  }
  return false;
}

auto gen_vec(int n) {
  std::vector<int> v;
  for (int i = 0; i < n; ++i) v.push_back(i);
  return v;
}

template <class F>
double time_ms(F&& f, int reps) {
  auto t0 = std::chrono::steady_clock::now();
  for (int i = 0; i < reps; ++i) f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
  volatile bool sink = false;
  for (int n : {1000, 10000, 100000}) {
    auto v = gen_vec(n);
    auto key = n + 1;  // worst case: not present
    auto tl = time_ms([&] { sink = linear_search(v, key); }, 50);
    auto tb = time_ms([&] { sink = binary_search(v, key); }, 50);
    std::cout << "n=" << n << " (50 reps):  linear=" << tl
              << " ms   binary=" << tb << " ms\n";
  }
  std::cout << "linear grows ~10x per 10x n, binary barely grows\n";
}""",
    },
    "insertion": {
        "label": "insertion_sort is O(n²) (pp. 72–73)",
        "expect": "run",
        "note": "Book pp. 72–73: worst-case insertion sort executes "
                "1+2+…+(n−1) = n(n−1)/2 swaps — O(n²). Each doubling of n "
                "should make the run time ~4x larger, as measured below.",
        "code": r"""#include <vector>
#include <chrono>
#include <iostream>
#include <utility>

// Book, p.72 - insertion_sort analyzed as O(n^2)
void insertion_sort(std::vector<int>& a) {
  for (size_t i = 1; i < a.size(); ++i) {
    auto j = i;
    while (j > 0 && a[j-1] > a[j]) {
      std::swap(a[j], a[j-1]);
      --j;
    }
  }
}

template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
  double prev = 0;
  for (int n : {2000, 4000, 8000, 16000}) {
    std::vector<int> v;
    v.reserve(n);
    for (int i = n; i > 0; --i) v.push_back(i);  // reversed: worst case
    auto ms = time_ms([&] { insertion_sort(v); });
    std::cout << "n=" << n << ": " << ms << " ms";
    if (prev > 0) std::cout << "   (x" << ms / prev << " vs previous)";
    std::cout << "\n";
    prev = ms;
  }
  std::cout << "each doubling of n costs ~4x => O(n^2)\n";
}""",
    },
    "amdahl": {
        "label": "Amdahl's law (pp. 89–90)",
        "expect": "run",
        "note": "Book pp. 89–90: overall speedup = 1 / ((1−p) + p/s). The "
                "output reproduces Table 3.4 exactly (1x, 5x, 2x) plus the "
                "chapter's worked example: a part that is 1% of runtime, made "
                "2x faster, yields only 1.005x overall.",
        "code": r"""#include <iostream>
#include <iomanip>

// Book, pp.89-90 - Amdahl's law
double overall_speedup(double p, double s) {
  return 1.0 / ((1.0 - p) + p / s);
}

int main() {
  std::cout << std::fixed << std::setprecision(3);
  std::cout << "p=0,    s=5x    -> " << overall_speedup(0, 5) << "x\n";
  std::cout << "p=1,    s=5x    -> " << overall_speedup(1, 5) << "x\n";
  std::cout << "p=0.5,  s=inf   -> " << overall_speedup(0.5, 1e300) << "x\n";
  std::cout << "p=0.01, s=2x    -> " << overall_speedup(0.01, 2) << "x\n";
  std::cout << "(Table 3.4 + the worked example from the chapter)\n";
}""",
    },
    "timer": {
        "label": "ScopedTimer profiler (p. 84)",
        "expect": "run",
        "note": "Book p. 84: the chapter's simplified instrumentation "
                "profiler. It measures from construction to destruction using "
                "std::chrono::steady_clock (monotonic) and prints "
                "\"<ms> <function>\" (e.g. \"11 ms some_function\") — your "
                "number depends on the machine.",
        "code": r"""#include <chrono>
#include <iostream>

// Book, p.84 - a simple instrumentation profiler
class ScopedTimer {
public:
  using ClockType = std::chrono::steady_clock;
  ScopedTimer(const char* func)
      : function_name_{func}, start_{ClockType::now()} {}
  ScopedTimer(const ScopedTimer&) = delete;
  ScopedTimer(ScopedTimer&&) = delete;
  auto operator=(const ScopedTimer&) -> ScopedTimer& = delete;
  auto operator=(ScopedTimer&&) -> ScopedTimer& = delete;
  ~ScopedTimer() {
    using namespace std::chrono;
    auto stop = ClockType::now();
    auto duration = (stop - start_);
    auto ms = duration_cast<milliseconds>(duration).count();
    std::cout << ms << " ms " << function_name_ << '\n';
  }

private:
  const char* function_name_{};
  const ClockType::time_point start_{};
};

auto some_function() {
  ScopedTimer timer{"some_function"};
  volatile int sink = 0;              // pretend this is real work
  for (int i = 0; i < 5000000; ++i)
    sink = sink + i;
}

int main() {
  some_function();   // prints e.g. "2 ms some_function"
}""",
    },
    "speedup": {
        "label": "Speedup & % improvement (pp. 79–80)",
        "expect": "run",
        "note": "Book pp. 79–80: speedup = Told/Tnew — 10 ms → 4 ms is a "
                "2.5x speedup, i.e. 60% faster (100·(1 − 1/2.5)). The book "
                "consistently reports speedup, not percentages.",
        "code": r"""#include <iostream>

// Book, pp.79-80 - speedup of execution time
double speedup(double t_old, double t_new) {
  return t_old / t_new;                 // 1 means no speedup at all
}
double percent_improvement(double s) {
  return 100.0 * (1.0 - 1.0 / s);
}

int main() {
  auto s = speedup(10.0, 4.0);          // 10 ms -> 4 ms
  std::cout << "speedup       = " << s << "x\n";              // 2.5x
  std::cout << "% improvement  = " << percent_improvement(s)
            << "%\n";                                          // 60%
}""",
    },
    "vector": {
        "label": "Amortized O(1) push_back (pp. 74–76)",
        "expect": "run",
        "note": "Book pp. 74–76: vector doubles its capacity, so the "
                "expensive reallocations happen only log2(n) times — 10 grows "
                "for 1024 push_backs — and only ~n elements are moved in "
                "total, giving amortized constant time per push_back.",
        "code": r"""#include <vector>
#include <iostream>

// Book, pp.74-76 - exponential growth => amortized O(1)
int main() {
  std::vector<int> v;
  v.reserve(1);
  size_t last = v.capacity();
  size_t moved = 0;
  int grows = 0;
  for (int i = 0; i < 1024; ++i) {
    v.push_back(i);
    if (v.capacity() != last) {
      std::cout << "grow #" << ++grows << ": " << last << " -> "
                << v.capacity() << " (moved " << last << " elements)\n";
      moved += last;
      last = v.capacity();
    }
  }
  std::cout << "1024 push_backs -> " << grows
            << " reallocations (log2(1024) = 10)\n";
  std::cout << "total elements moved: " << moved
            << " ~= n  =>  amortized cost per push_back is O(1)\n";
}""",
    },
}

# --------------------------------------------------------------- TOC chips ---
TOC3 = "\n      ".join([
    '<a href="#ch3-overview">3 · Overview</a>',
    '<a href="#ch3-bigO">3 · Big O notation</a>',
    '<a href="#ch3-amortized">3 · Amortized time</a>',
    '<a href="#ch3-measure">3 · What to measure</a>',
    '<a href="#ch3-speedup">3 · Speedup &amp; counters</a>',
    '<a href="#ch3-profilers">3 · Profilers</a>',
    '<a href="#ch3-micro">3 · Microbenchmarking</a>',
    '<a href="#ch3-amdahl">3 · Amdahl\'s law</a>',
    '<a href="#ch3-takeaways">3 · Takeaways</a>',
    '<a href="#ch3-demo">3 · Live demo</a>',
])

# ------------------------------------------------------------ chapter body ---
CH3_BODY = r"""
<section id="ch3-overview">
  <h2>23 · Chapter 3 — Analyzing and Measuring Performance (pp. 67–98)</h2>
  <p>
    Since this is a book about writing C++ that runs efficiently, the basics of
    <strong>measuring software performance</strong> and
    <strong>estimating algorithmic efficiency</strong> come first. Most of the
    chapter is <em>not specific to C++</em> — the techniques apply wherever
    performance is an issue. The authors warn that if big O notation is new to
    you, this part takes time to digest — but don't give up: it's essential for
    the rest of the book and for becoming a performance-aware programmer.
  </p>
  <p>This chapter includes sections on:</p>
  <ul>
    <li><strong>Estimating algorithmic efficiency using big O notation</strong>;</li>
    <li>A suggested <strong>workflow when optimizing code</strong>, so you don't fine-tune without good reason;</li>
    <li><strong>CPU profilers</strong> — what they are and why you should use them;</li>
    <li><strong>Microbenchmarking</strong>.</li>
  </ul>
</section>

<section id="ch3-bigO">
  <h2>24 · Asymptotic complexity and big O notation</h2>
  <p>
    There is usually more than one way to solve a problem — so if efficiency
    matters, <strong>start with high-level optimizations: choosing the right
    algorithms and data structures</strong>. A useful tool is analyzing
    <em>asymptotic computational complexity</em>: how running time or memory
    grows as input size increases. The C++ standard library specifies the
    asymptotic complexity of <strong>all containers and algorithms</strong> —
    a basic understanding of big O is a must for using it.
  </p>

  <h3>Linear search: a linear growth rate</h3>
  <p>
    The running-time analysis starts with the worst case (the case we generally
    want to analyze). Double the array size and a linear scan does twice the
    work — a <strong>linear growth rate</strong>:
  </p>
  __C3_LINEAR__
  <figure class="fig">
    <img src="__C3_FIG1__" alt="Straight line plot of running time versus input size">
    <figcaption>Figure 3.1: Linear growth rate (chapter, p. 69)</figcaption>
  </figure>
  <p>
    Comparing <code>Point</code>s instead of <code>int</code>s raises the
    <em>absolute</em> time (two comparisons per element) but not the
    <em>growth rate</em> — still a straight line:
  </p>
  __C3_POINT__

  <h3>Binary search: a logarithmic growth rate</h3>
  <p>
    If the array is <em>sorted</em>, binary search guesses the middle element
    and discards half the array each iteration. For n = 64 that's at most
    7 iterations; doubling n adds exactly <em>one</em> more iteration — a
    <strong>logarithmic</strong> growth rate:
  </p>
  __C3_BINARY__
  <figure class="fig">
    <img src="__C3_FIG2__" alt="Nearly flat curve of running time versus input size">
    <figcaption>Figure 3.2: Logarithmic growth rate (chapter, p. 71)</figcaption>
  </figure>
  <p>
    Quick timings of the three algorithms (10,000 repetitions, worst-case
    keys) make the difference concrete:
  </p>
  <table class="btable">
    <caption>Table 3.1: Comparison of different versions of search algorithms (chapter, p. 71)</caption>
    <tr><th>Algorithm</th><th>n = 10</th><th>n = 1,000</th><th>n = 100,000</th></tr>
    <tr><td>Linear search with int</td><td>0.04 ms</td><td>4.7 ms</td><td>458 ms</td></tr>
    <tr><td>Linear search with Point</td><td>0.07 ms</td><td>6.7 ms</td><td>725 ms</td></tr>
    <tr><td>Binary search with int</td><td>0.03 ms</td><td>0.08 ms</td><td>0.16 ms</td></tr>
  </table>
  <p>
    The two linear versions stay in the same order of magnitude as n grows —
    but <strong>what really matters is the growth rate</strong>. For large
    arrays, binary search is <em>practically free</em> compared with linearly
    scanning the array.
  </p>
  <div class="callout warn">
    <b>Warning from the book:</b> it's usually not a good idea to spend time
    tuning your code before you are <em>certain</em> you have chosen the
    correct algorithms and data structures for your problem.
  </div>

  <h3>Finding the big O of a function</h3>
  <blockquote>
    <p>If f(n) is a function that specifies the running time of an algorithm
       with input size n, we say that f(n) is O(g(n)) if there is a constant k
       such that f(n) ≤ k ∗ g(n).</p>
  </blockquote>
  <p>
    So <code>linear_search()</code> — both versions — is <strong>O(n)</strong>,
    and <code>binary_search()</code> is <strong>O(log n)</strong>. In
    practice: eliminate every term except the fastest-growing one, then drop
    constant factors (<code>4n² + 30n + 100 → 4n² → n² → O(n²)</code>).
    Mostly you just track loops and recursive functions:
  </p>
  __C3_BIGO__
  <p>
    Take <code>insertion_sort()</code>: the outer loop runs n−1 times and the
    inner loop does more work each round, so <code>swap()</code> runs
    1 + 2 + … + (n−1) times — an arithmetic series whose sum is
    n(n−1)/2 = ½n² − ½n. Drop the lower-order term and the constant:
    <strong>O(n²)</strong>:
  </p>
  __C3_INSERTION__

  <h3>Growth rates</h3>
  <p>
    Growth rates are <strong>independent of machine and coding style</strong>.
    When two algorithms differ in growth rate, the slower-growing one always
    wins once n is large enough. Assuming 1 ms per unit of work:
  </p>
  <table class="btable">
    <caption>Table 3.2: Absolute running times for different growth rates and various values of input size (chapter, p. 74)</caption>
    <tr><th>Big O</th><th>Name</th><th>n = 10</th><th>n = 50</th><th>n = 1000</th></tr>
    <tr><td>O(1)</td><td>Constant</td><td>0.001 sec</td><td>0.001 sec</td><td>0.001 sec</td></tr>
    <tr><td>O(log n)</td><td>Logarithmic</td><td>0.003 sec</td><td>0.006 sec</td><td>0.01 sec</td></tr>
    <tr><td>O(n)</td><td>Linear</td><td>0.01 sec</td><td>0.05 sec</td><td>1 sec</td></tr>
    <tr><td>O(n log n)</td><td>Linearithmic or n log n</td><td>0.03 sec</td><td>0.3 sec</td><td>10 sec</td></tr>
    <tr><td>O(n²)</td><td>Quadratic</td><td>0.1 sec</td><td>2.5 sec</td><td>16.7 minutes</td></tr>
    <tr><td>O(2<sup>n</sup>)</td><td>Exponential</td><td>1 sec</td><td>35,700 years</td><td>3.4 × 10<sup>290</sup> years</td></tr>
  </table>
  <p>
    The bottom-right cell is a <strong>291-digit number</strong> of years —
    compare with the age of the universe, 13.7 × 10<sup>9</sup> years, an
    11-digit number.
  </p>
  <figure class="fig">
    <img src="__C3_FIG3__" alt="Plot comparing constant, logarithmic, linear, linearithmic, quadratic and exponential curves">
    <figcaption>Figure 3.3: Comparison of growth rate functions (chapter, p. 73)</figcaption>
  </figure>
</section>

<section id="ch3-amortized">
  <h2>25 · Amortized time complexity</h2>
  <p>
    Algorithms behave differently on different inputs: <strong>best case</strong>
    (least resources), <strong>worst case</strong> (most resources) and
    <strong>average case</strong>. The standard library usually quotes the
    <em>amortized</em> running time of container operations — constant
    amortized time means <strong>O(1) in almost all cases, except very few
    where it performs worse</strong>. Amortized analysis examines a
    <em>sequence</em> of operations: total cost ÷ number of operations (still
    a worst case — just for the sequence, which is why it differs from average
    time).
  </p>
  <p>
    The worked example: a sequence where half the operations cost 1 and half
    cost n:
  </p>
  __C3_AMORTIZED_MATH__
  <p>
    Now <code>std::vector::push_back()</code>. If the internal array has room,
    it's a constant-time write:
  </p>
  __C3_PUSHBACK__
  <p>
    When it's full, a bigger array is allocated and all elements moved —
    O(n) for that single call. Calling it <code>push_back()</code> O(n) would
    be pessimistic and not very useful. The standard requires
    <strong>amortized constant time</strong>: vendors achieve it with a
    <strong>growth factor</strong> — capacity grows <em>exponentially</em>
    (commonly doubling), so the expensive reallocations become rare enough:
    for n elements you grow only log₂(n) times, and the geometric series of
    moved elements sums to 2n − 2 = O(m). Dividing by m push_backs:
    <strong>O(1) amortized</strong>.
  </p>
  <div class="callout">
    <b>Takeaway:</b> thinking through how <code>push_back()</code> achieves
    amortized constant time is the best way to remember the simplified
    definition — <em>it will run in O(1) in almost all cases, except very few
    where it will perform worse.</em>
  </div>
</section>

<section id="ch3-measure">
  <h2>26 · What to measure and how?</h2>
  <p>
    Optimizations almost always add complexity — so be
    <strong>absolutely sure they have a real impact</strong>. You need a good
    understanding of the requirements: latency, throughput, memory usage. Do we
    really need to make the code faster? In what way? Does it really use too
    much memory? The chapter suggests this workflow:
  </p>
  <ol>
    <li>
      <strong>Define a goal.</strong> A well-defined, quantitative goal tells
      you how to optimize and when to stop. Domain examples:
      <ul>
        <li>response time for user-interactive apps: <strong>100 ms</strong>;</li>
        <li>graphics at <strong>60 FPS → 16 ms per frame</strong>;</li>
        <li>real-time audio: 128-sample buffer at 44.1 kHz → <strong>slightly under 3 ms</strong>.</li>
      </ul>
    </li>
    <li><strong>Measure</strong> current performance against that goal (from a stopwatch to sophisticated analysis tools).</li>
    <li><strong>Find the bottlenecks.</strong> Don't trust your gut feeling — profile to find the hot spots that matter.</li>
    <li><strong>Make an educated guess</strong> — a hypothesis: lookup table? caching? vectorization? fewer allocations? It's okay to be wrong.</li>
    <li><strong>Optimize</strong> — implement the hypothesis, but don't perfect it before you know it has an effect.</li>
    <li><strong>Evaluate</strong> — run the exact same test as step 2. No gain? Reject and return to step 4. Gain? Ask whether it's worth the complexity (maintainable? general? encapsulated?).</li>
    <li><strong>Refactor</strong> — clean up the working optimization; unusual code needs comments explaining <em>why</em>.</li>
  </ol>

  <h3>Performance properties</h3>
  <span class="pill">Latency / response time — request → response (e.g. one image conversion)</span>
  <span class="pill">Throughput — transactions per time unit (images/sec)</span>
  <span class="pill">I/O bound vs CPU bound (also memory-bound)</span>
  <span class="pill">Power consumption — avoid high-frequency polling (blocks CPU sleep)</span>
  <span class="pill">Data aggregation — median beats mean against outliers; track min/max or percentiles too</span>
  <p>
    Which matters more depends on the app: throughput for an online image
    converter, latency for interactive real-time applications. Defining what we
    really mean by <em>optimizing</em> helps us reach goals faster.
  </p>
</section>

<section id="ch3-speedup">
  <h2>27 · Speedup, performance counters and testing practice</h2>

  <h3>Speedup of execution time</h3>
  <p>
    Relative performance between two versions is expressed as
    <strong>speedup</strong> — a speedup of 1 means no speedup at all:
  </p>
  __C3_SPEEDUP_MATH__

  <h3>Performance counters</h3>
  <p>
    Time isn't always the best thing to measure. Many CPUs provide
    <strong>hardware performance counters (PMCs)</strong> — instructions, CPU
    cycles, branch mispredictions, cache misses — via ready-made tools:
    Intel <strong>VTune</strong>, FreeBSD <strong>pmcstat</strong>, macOS
    <strong>DTrace / Xcode Instruments</strong>, Visual Studio's CPU counters,
    and on GNU/Linux the popular <strong>perf</strong>:
  </p>
  <div class="code"><div class="code-bar">shell</div><pre><code>perf stat ./your-program</code></pre></div>
  <p>Example output — context switches, page faults, mispredicted branches and more:</p>
  __C3_PERF__

  <h3>Performance testing — best practices</h3>
  <ul>
    <li>Functional regression tests are common; performance tests are usually
        sporadic and <strong>far too late</strong>. Measure early — add
        performance tests to your <strong>nightly builds</strong> and catch
        regressions as soon as possible;</li>
    <li>Choose algorithms/data structures wisely for large inputs, but
        <strong>don't fine-tune without good reason</strong>;</li>
    <li>Test with <strong>realistic data early</strong> — how many table rows
        must scroll smoothly? Don't try 100 elements and hope it scales —
        <em>test it</em>;</li>
    <li><strong>Plot your data</strong> (RStudio, Octave, gnuplot,
        Matplotlib…). A plot doesn't have to be pretty to be useful —
        outliers and patterns that hide in tables jump out of a graph.</li>
  </ul>
</section>

<section id="ch3-profilers">
  <h2>28 · Knowing your code and hot spots</h2>
  <p>
    The <strong>Pareto principle (80/20 rule)</strong>: in software
    optimization it suggests that <strong>20% of the code is responsible for
    80% of the resources</strong> a program uses. Only a rule of thumb — but
    for unoptimized code it's common to find small hot spots spending the vast
    majority of resources. Good news: you can write most of your code cleanly
    without performance tweaks — <em>if</em> you know where the hot spots are,
    or you'll optimize code that doesn't matter.
  </p>
  <p>
    A <strong>profiler</strong> is usually the most efficient way to find them:
    it analyzes execution and outputs a statistical summary (a
    <em>profile</em>) of how often functions/instructions run — plus usually a
    <strong>call graph</strong> showing callers and callees:
  </p>
  <figure class="fig">
    <img src="__C3_FIG4__" alt="Call graph: main calls sort once, sort calls swap 50 times">
    <figcaption>Figure 3.4: Example of a call graph. sort() is called once and calls swap() 50 times (chapter, p. 83)</figcaption>
  </figure>
  <p>
    Two main categories (mixable into hybrids — gprof is an example):
    <strong>instrumentation</strong> and <strong>sampling</strong> profilers.
  </p>

  <h3>Instrumentation profilers</h3>
  <p>
    Insert code into the program to record every entry and exit point. You can
    do it manually or automatically in the build process — but beware: the
    added code <strong>changes performance and can make the profile
    misleading</strong>, prevent compiler optimizations, or be optimized away
    itself. The chapter's simplified timer:
  </p>
  __C3_TIMER__
  <p>
    Measure from creation to destruction (scope exit). Note the use of
    <code>std::chrono::steady_clock</code> (C++11) — it's
    <strong>monotonic</strong>, never going backwards between calls, unlike
    the adjustable system clock:
  </p>
  __C3_TIMER_USAGE__
  <p>One macro keeps the boilerplate out of the way:</p>
  __C3_MACRO__
  __C3_MACRO_USAGE__
  <p>
    (C++20's <code>std::source_location</code> provides
    <code>function_name()</code>, <code>file_name()</code>,
    <code>line()</code> and <code>column()</code>; non-standard
    <code>__FUNCTION__</code>, <code>__FILE__</code>, <code>__LINE__</code>
    remain widely supported alternatives.)
  </p>

  <h3>Sampling profilers</h3>
  <p>
    Sampling profilers snapshot the running program's state at even intervals
    — typically every 10 ms — with <strong>minimum impact</strong> on the
    program (you can even profile fully optimized release builds). The price:
    <strong>statistical inaccuracy</strong>, which is usually acceptable as
    long as you're aware of it:
  </p>
  <figure class="fig">
    <img src="__C3_FIG5__" alt="Timeline of samples t1-t10 across five nested function boxes">
    <figcaption>Figure 3.5: Example of a sampling profiler session (chapter, p. 86)</figcaption>
  </figure>
  <table class="btable">
    <caption>Table 3.3: Total = % of call stacks containing the function; Self = % where it was on top (chapter, p. 86)</caption>
    <tr><th>Function</th><th>Total</th><th>Self</th></tr>
    <tr><td>main()</td><td>100%</td><td>10%</td></tr>
    <tr><td>f1()</td><td>80%</td><td>10%</td></tr>
    <tr><td>f2()</td><td>70%</td><td>30%</td></tr>
    <tr><td>f3()</td><td>50%</td><td>50%</td></tr>
  </table>
  <p>
    Two limitations to remember: (1) pure sampling sees only
    <em>running</em> threads — a function <strong>waiting for a lock</strong>
    sleeps and never appears, so thread-synchronization bottlenecks can be
    invisible; (2) short or infrequent functions (like <code>f4()</code>,
    missed between t2 and t3) may never show up at all — usually fine,
    since those rarely need tuning.
  </p>
  <div class="callout warn">
    <b>Best practice:</b> make sure you understand what your time profiler
    actually registers — know its limitations and strengths before trusting it.
  </div>
</section>

<section id="ch3-micro">
  <h2>29 · Microbenchmarking</h2>
  <p>
    Profiling finds the bottlenecks. If they're caused by inefficient data
    structures (Chapter 4), wrong algorithms (Chapter 5) or contention
    (Chapter 11), fix <em>those</em> first. For a small function or code block
    that must be tuned in isolation, use <strong>microbenchmarking</strong> —
    a program that runs a small piece of code separated from the rest:
  </p>
  <ol>
    <li>Find a hot spot that needs tuning, <strong>preferably using a profiler</strong>;</li>
    <li>Separate it from the rest of the code and create an isolated microbenchmark;</li>
    <li>Optimize the microbenchmark — use a <strong>benchmarking framework</strong> to test and evaluate during optimization;</li>
    <li><strong>Integrate</strong> the optimized code back and measure again to confirm the gains hold in the bigger context with realistic input.</li>
  </ol>
  <figure class="fig">
    <img src="__C3_FIG6__" alt="Four-step cycle: find hot spot, isolate and benchmark, optimize, integrate and measure">
    <figcaption>Figure 3.6: The microbenchmarking process (chapter, p. 88)</figcaption>
  </figure>
  <p>Before diving in, make sure that:</p>
  <ul>
    <li>The time inside the function <strong>significantly affects overall
        performance</strong> — profiling and Amdahl's law will tell you;</li>
    <li>You cannot easily <strong>reduce how often it's called</strong> —
        eliminating calls to expensive functions is usually the most effective
        optimization of all.</li>
  </ul>
  <p>
    Microbenchmarking should usually be seen as a <strong>last resort</strong>
    — expected overall gains are typically small. But when a small piece of
    code simply must run faster, microbenchmarks can be very effective.
  </p>
</section>

<section id="ch3-amdahl">
  <h2>30 · Amdahl's law</h2>
  <p>
    It's easy to get excited about a microbenchmark improvement and then
    realize the overall effect was nearly negligible. Amdahl's law gives the
    <strong>upper limit of the overall speedup</strong>, given:
    <strong>p</strong> — the proportion of execution time the optimized part
    accounts for, and <strong>s</strong> — its local speedup:
  </p>
  __C3_AMDHAHL_MATH__
  <p>The extreme values build the intuition (Table 3.4):</p>
  <table class="btable">
    <caption>Table 3.4: Extreme values of p and s and the achieved overall speedup (chapter, p. 90)</caption>
    <tr><th>p</th><th>s</th><th>Overall speedup</th></tr>
    <tr><td>0</td><td>5x</td><td>1x</td></tr>
    <tr><td>1</td><td>5x</td><td>5x</td></tr>
    <tr><td>0.5</td><td>∞</td><td>2x</td></tr>
  </table>
  <p>
    The worked example: optimize a function <strong>2× faster</strong> that is
    only <strong>1% of runtime</strong> (p = 0.01, s = 2):
    overall speedup = 1 / ((1 − 0.01) + 0.01/2) = <strong>1.005</strong>.
    Not necessarily negligible — but we must constantly weigh gains against
    the bigger picture.
  </p>

  <h3>Pitfalls of microbenchmarking</h3>
  <ul>
    <li>Results are sometimes <strong>overgeneralized</strong> and treated as universal truths;</li>
    <li>The compiler may optimize isolated code <strong>differently</strong> than in the full program (inlining, precomputation);</li>
    <li><strong>Unused return values</strong> may let the compiler remove the function being measured;</li>
    <li><strong>Static test data</strong> gives the compiler unrealistic advantages (e.g. a hard-coded loop count that's a multiple of 8 enables vectorization that won't exist at runtime);</li>
    <li>Unrealistic test data distorts <strong>branch prediction</strong>;</li>
    <li>Results vary between runs — frequency scaling, cache pollution, other processes;</li>
    <li>The limiting factor may be <strong>cache misses</strong>, not instruction execution: <em>thrash the cache before you measure, otherwise you're not really measuring anything.</em></li>
  </ul>

  <h3>A microbenchmark example</h3>
  <p>
    The chapter returns to its opening linear-vs-binary search example using
    <strong>Google Benchmark</strong>
    (<code>https://github.com/google/benchmark</code>, testable online at
    <code>http://quick-bench.com</code>). First, a sorted-vector generator:
  </p>
  __C3_GENVEC__
  <p>
    A naive test program — <em>"Don't do performance tests like this!"</em>:
  </p>
  __C3_NAIVE__
  <p>The flaws (and the good part):</p>
  <ul>
    <li>✅ worst-case test data — the key isn't in the vector;</li>
    <li>❌ optimized builds will likely <strong>delete the whole test</strong> (results unused);</li>
    <li>❌ we don't want to measure vector creation/filling;</li>
    <li>❌ a single run is not statistically stable;</li>
    <li>❌ cumbersome to vary input sizes.</li>
  </ul>
  <p>Google Benchmark addresses all of them:</p>
  __C3_GBM_SIMPLE__
  __C3_GBM_OUT1__
  <p>
    The iterations column shows how many loop runs were needed for a
    <strong>statistically stable</strong> result; <em>Time</em> is wall-clock,
    <em>CPU</em> is main-thread CPU time (they differ when blocked on I/O).
    Only the state loop is measured — vector generation happens outside — and
    <code>benchmark::DoNotOptimize()</code> wraps the result so the call can't
    be optimized away:
  </p>
  <div class="code"><div class="code-bar">C++</div><pre><code>for (auto _ : state) {   // Only this loop is measured
  benchmark::DoNotOptimize(binary_search(v, n));
}</code></pre></div>
  <p>Vary input sizes with <code>state.range(0)</code> and a range adapter:</p>
  __C3_GBM_RANGE__
  __C3_GBM_OUT2__
  <p>
    Finally, <code>SetComplexityN()</code> + <code>-&gt;Complexity()</code>
    let the framework <strong>estimate the asymptotic complexity</strong>:
  </p>
  __C3_GBM_FULL__
  __C3_GBM_OUT3__
  <p>
    The framework's own fits — <strong>0.24 N</strong> for linear search
    versus <strong>0.67 lgN</strong> for binary search — match the chapter's
    initial analysis. Plotting the values makes both growth rates obvious:
  </p>
  <figure class="fig">
    <img src="__C3_FIG7__" alt="Log-log plot: linear search time grows linearly, binary search nearly flat">
    <figcaption>Figure 3.7: Plotting execution time for various input sizes reveals the growth rates of the search functions (chapter, p. 96)</figcaption>
  </figure>
  <blockquote class="quote">
    <p>"Measuring gives you a leg up on experts who don't need to measure."</p>
    <footer>— Andrei Alexandrescu, 2015, <em>Writing Fast Code I</em>,
            code::dive conference 2015</footer>
  </blockquote>
</section>

<section id="ch3-takeaways">
  <h2>31 · Chapter 3 — key takeaways</h2>
  <ol>
    <li><strong>Algorithm choice first:</strong> analyze asymptotic complexity
        (big O) before touching micro-optimizations — the C++ standard library
        specifies complexity guarantees for every container and algorithm
        (worst-case/average-case for algorithms; amortized/exact for
        containers and iterators);</li>
    <li><strong>Know the growth rates</strong> — O(1), O(log n), O(n),
        O(n log n), O(n²), O(2ⁿ) — the slowest grower wins at large n,
        regardless of machine or style;</li>
    <li><strong>Amortized ≠ average:</strong> vector's exponential growth
        gives push_back <strong>amortized O(1)</strong> — a worst case
        analyzed over a <em>sequence</em> of operations;</li>
    <li><strong>The 7-step optimization workflow:</strong> define a
        quantitative goal → measure → find bottlenecks (profile!) → guess →
        optimize → evaluate with the same test → refactor or reject;</li>
    <li><strong>Quantify with speedup</strong> (Told/Tnew; 10 ms → 4 ms =
        2.5× = 60%) and know your properties: latency vs throughput, CPU- vs
        I/O-bound, median over mean; hardware counters (perf, VTune…) and
        <em>plots</em> reveal what tables hide;</li>
    <li><strong>80/20:</strong> profile to find the 20% of code that consumes
        80% of resources — instrumentation profilers perturb the program,
        sampling profilers miss sleeping threads and short functions;</li>
    <li><strong>Microbenchmarking is a last resort</strong> — verify with
        Amdahl's law first (1% of runtime × 2× faster = 1.005× overall),
        avoid the classic pitfalls (dead-code elimination, static test data,
        cold cache), integrate and re-measure;</li>
    <li><strong>Measure early, measure often</strong> — add performance tests
        to nightly builds, test with realistic data, plot everything.</li>
  </ol>
</section>

<section id="ch3-demo">
  <h2>32 · Live demo — run Chapter 3's code</h2>
  <p>
    Same sandbox compiler as the previous playgrounds: press
    <strong>Run</strong> and the code is compiled with
    <code>g++ -std=c++20 -O1</code> and executed — real timings below (your
    numbers will differ from the book's machine, the trends won't).
    Every preset is a runnable adaptation of a listing from this chapter.
  </p>
  <div class="demo-box" data-demo="ch3">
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
    "__C3_LINEAR__": lambda: H.block("C++", LINEAR_SEARCH),
    "__C3_POINT__": lambda: H.block("C++", POINT_SEARCH),
    "__C3_BINARY__": lambda: H.block("C++ — C++20 std::midpoint", BINARY_SEARCH),
    "__C3_INSERTION__": lambda: H.block("C++", INSERTION_SORT),
    "__C3_BIGO__": lambda: H.block("Formula", BIGO_DEF),
    "__C3_AMORTIZED_MATH__": lambda: H.block("Formula — amortized analysis", AMORTIZED_MATH),
    "__C3_PUSHBACK__": lambda: H.block("C++ — pseudo-code from the book", PUSH_BACK_SNIPPET),
    "__C3_SPEEDUP_MATH__": lambda: H.block("Formula", SPEEDUP_MATH),
    "__C3_AMDHAHL_MATH__": lambda: H.block("Formula", AMDHAHL_MATH),
    "__C3_PERF__": lambda: H.block("shell output — perf stat", PERF_STAT),
    "__C3_TIMER__": lambda: H.block("C++", SCOPED_TIMER),
    "__C3_TIMER_USAGE__": lambda: H.block("C++", TIMER_USAGE),
    "__C3_MACRO__": lambda: H.block("C preprocessor", MEASURE_MACRO),
    "__C3_MACRO_USAGE__": lambda: H.block("C++", MEASURE_USAGE),
    "__C3_GENVEC__": lambda: H.block("C++", GEN_VEC),
    "__C3_NAIVE__": lambda: H.block("C++", NAIVE_MAIN),
    "__C3_GBM_SIMPLE__": lambda: H.block("C++ — Google Benchmark", GBM_SIMPLE),
    "__C3_GBM_OUT1__": lambda: H.block("Benchmark output", GBM_OUTPUT_1),
    "__C3_GBM_RANGE__": lambda: H.block("C++ — Google Benchmark", GBM_RANGE),
    "__C3_GBM_OUT2__": lambda: H.block("Benchmark output", GBM_OUTPUT_2),
    "__C3_GBM_FULL__": lambda: H.block("C++ — complete Google Benchmark example", GBM_FULL),
    "__C3_GBM_OUT3__": lambda: H.block("Benchmark output", GBM_OUTPUT_3),
    "__C3_FIG1__": lambda: FIG3_1,
    "__C3_FIG2__": lambda: FIG3_2,
    "__C3_FIG3__": lambda: FIG3_3,
    "__C3_FIG4__": lambda: FIG3_4,
    "__C3_FIG5__": lambda: FIG3_5,
    "__C3_FIG6__": lambda: FIG3_6,
    "__C3_FIG7__": lambda: FIG3_7,
}


def build_ch3_body() -> str:
    """Assemble the chapter-3 HTML with all listings/figures embedded."""
    body = CH3_BODY
    for ph, fn in REPLACEMENTS.items():
        body = body.replace(ph, fn())
    return body
