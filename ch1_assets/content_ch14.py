# -*- coding: utf-8 -*-
"""Chapter 14 — Parallel Algorithms (book pp. 465–498).
Content + live-demo presets for chapter1-summary.html."""

import base64
from pathlib import Path

_ASSETS = Path(__file__).parent


def fig14(name, caption, book_page):
    raw = (_ASSETS / f"{name}.png").read_bytes()
    b64 = base64.b64encode(raw).decode()
    return (
        '<figure class="fig"><img alt="%s" src="data:image/png;base64,%s">'
        '<figcaption><b>%s</b> — %s (book p.&nbsp;%d).</figcaption></figure>'
        % (name, b64, name.replace("_", " ").title(), caption, book_page)
    )


FIGS14 = {
    "fig14_1": fig14("fig14_1",
                     "Amdahl's law defines the maximum speedup; in this "
                     "case it is 2x (50% sequential fraction)", 468),
    "fig14_2": fig14("fig14_2",
                     "Possible scenarios where computation time is not "
                     "proportional to chunk size — the slowest chunk "
                     "limits the whole operation", 473),
    "fig14_3": fig14("fig14_3",
                     "Possible scenarios where computation time is "
                     "proportional to chunk size — smaller chunks adjust "
                     "to current conditions", 474),
    "fig14_4": fig14("fig14_4",
                     "A range is divided recursively for parallel "
                     "processing; the source array contains floats, the "
                     "destination the transformed values", 475),
    "fig14_5": fig14("fig14_5",
                     "Comparison between the naive algorithm and the "
                     "divide-and-conquer algorithm using different chunk "
                     "sizes", 478),
    "fig14_6": fig14("fig14_6",
                     "The sparse destination range after the first step "
                     "of the conditional copying", 483),
    "fig14_7": fig14("fig14_7",
                     "Merging a sparse range into a continuous range", 484),
    "fig14_8": fig14("fig14_8",
                     "Conditional copy strategies versus computation "
                     "time", 486),
}

# --------------------------------------------------------------------------
# Live-demo presets (7)
# --------------------------------------------------------------------------

PRESETS14 = {
    # Book pp. 466–468: speedup, efficiency, Amdahl's law
    "amdahl": {
        "label": "Amdahl's law → max speedup (pp. 467–468)",
        "note": "The chapter's formulas made executable: speedup = T1/Tn, "
                "efficiency = speedup/n, and Amdahl's "
                "max = 1/(Fpar/n + Fseq). The book's Figure 14.1 case "
                "(Fpar = 0.5) caps at exactly 2x, whatever the core count.",
        "expect": "run",
        "code": r"""#include <iomanip>
#include <iostream>

// Book p. 468: maximum speedup = 1 / (Fpar/n + Fseq),  Fseq = 1 - Fpar
double max_speedup(double fpar, long n) {
  return 1.0 / (fpar / n + (1.0 - fpar));
}

int main() {
  std::cout << "Amdahl's law - maximum speedup on n cores\n";
  std::cout << "  Fpar     n=2     n=4     n=8    n=16   n->inf\n";
  for (double fpar : {0.5, 0.75, 0.9, 0.99}) {
    std::cout << std::fixed << std::setprecision(2) << "  " << fpar << "   ";
    for (long n : {2, 4, 8, 16})
      std::cout << std::setw(6) << std::setprecision(2)
                << max_speedup(fpar, n) << "  ";
    std::cout << std::setw(6) << 1.0 / (1.0 - fpar) << "\n";
  }
  // Figure 14.1: sequential part is 50% -> hard cap of 2x
  double capped = max_speedup(0.5, 1'000'000);
  std::cout << "\nFig 14.1 (Fpar=0.5), even 1M cores: " << capped << "x\n";

  // Book p. 467: efficiency = speedup / n  (1.0 = perfect scaling)
  double s = max_speedup(0.9, 8);
  std::cout << "efficiency at Fpar=0.9 on 8 cores: "
            << s / 8.0 << "  (speedup " << s << "x)\n";
}
""",
    },
    # Book pp. 469–473: naive par_transform benchmark
    "naive": {
        "label": "par_transform_naive vs std::transform (pp. 469–473)",
        "note": "The book's exact naive implementation (chunks = cores, "
                "std::async per chunk) with the book's 500-iteration "
                "fixture at n = 1,000,000 — the size where the book "
                "measures 7.3x on 8 cores. Here: wall-clock speedup on "
                "this machine's cores, results bit-identical.",
        "expect": "run",
        "code": r"""#include <algorithm>
#include <chrono>
#include <future>
#include <iostream>
#include <numeric>
#include <thread>
#include <vector>

// Book pp. 469-470: one task per core, wait for all
template <typename SrcIt, typename DstIt, typename Func>
auto par_transform_naive(SrcIt first, SrcIt last, DstIt dst, Func f) {
  auto n = static_cast<size_t>(std::distance(first, last));
  auto n_cores = size_t{std::thread::hardware_concurrency()};
  auto n_tasks = std::max(n_cores, size_t{1});       // Clamp: might be 0
  auto chunk_sz = (n + n_tasks - 1) / n_tasks;
  auto futures = std::vector<std::future<void>>{};
  for (auto i = 0ul; i < n_tasks; ++i) {
    auto start = chunk_sz * i;
    if (start < n) {
      auto stop = std::min(chunk_sz * (i + 1), n);
      futures.emplace_back(std::async(std::launch::async,
        [first, dst, start, stop, f]() {
          std::transform(first + start, first + stop, dst + start, f);
      }));
    }
  }
  for (auto&& fut : futures) fut.wait();
}

int main() {
  const int n = 1'000'000;                    // Book's largest size
  std::vector<float> src(n), seq_dst(n), par_dst(n);
  std::iota(src.begin(), src.end(), 1.0f);    // Values from 1.0 to n
  auto f = [](float v) {                      // Book p. 470 fixture
    auto sum = v;
    for (int i = 0; i < 500; ++i) {
      sum += (i * i * i * sum);
    }
    return sum;
  };
  using clk = std::chrono::steady_clock;
  auto ms = [](auto d) {
    return std::chrono::duration<double, std::milli>(d).count();
  };

  auto t0 = clk::now();
  std::transform(src.begin(), src.end(), seq_dst.begin(), f);
  auto seq_ms = ms(clk::now() - t0);

  t0 = clk::now();
  par_transform_naive(src.begin(), src.end(), par_dst.begin(), f);
  auto par_ms = ms(clk::now() - t0);

  std::cout << "n = " << n << ", hardware threads = "
            << std::thread::hardware_concurrency() << "\n";
  std::cout << "std::transform():      " << seq_ms << " ms\n";
  std::cout << "par_transform_naive(): " << par_ms << " ms\n";
  std::cout << "speedup: " << seq_ms / par_ms << "x"
            << ", results equal: " << (seq_dst == par_dst) << "\n";
}
""",
    },
    # Book pp. 474–478: divide-and-conquer par_transform
    "dnc": {
        "label": "Divide & conquer par_transform (pp. 474–478)",
        "note": "The recursive split: branch the first half to std::async, "
                "process the second half inline, wait. Uses the book's "
                "value-dependent fixture (larger v = more work) and "
                "compares chunk sizes — the lesson of Figure 14.5: too "
                "big chunks bottleneck on the last chunk, too small ones "
                "drown in task overhead.",
        "expect": "run",
        "code": r"""#include <algorithm>
#include <chrono>
#include <future>
#include <iostream>
#include <iomanip>
#include <numeric>
#include <vector>

// Book pp. 475-476: split in two; branch part 1, recurse part 2
template <typename SrcIt, typename DstIt, typename Func>
auto par_transform(SrcIt first, SrcIt last, DstIt dst,
                   Func func, size_t chunk_sz) {
  const auto n = static_cast<size_t>(std::distance(first, last));
  if (n <= chunk_sz) {
    std::transform(first, last, dst, func);
    return;
  }
  const auto src_middle = std::next(first, n / 2);
  // Branch of first part to another task
  auto future = std::async(std::launch::async, [=, &func] {
    par_transform(first, src_middle, dst, func, chunk_sz);
  });
  // Recursively handle the second part
  const auto dst_middle = std::next(dst, n / 2);
  par_transform(src_middle, last, dst_middle, func, chunk_sz);
  future.wait();
}

int main() {
  const int n = 2'000'000;
  std::vector<float> src(n), ref(n), out(n);
  std::iota(src.begin(), src.end(), 1.0f);
  auto f = [](float v) {              // Book p. 476: cost grows with v
    auto sum = v;
    auto iters = v / 20'000;
    for (int i = 0; i < iters; ++i) {
      sum += (i * i * i * sum);
    }
    return sum;
  };
  std::transform(src.begin(), src.end(), ref.begin(), f);

  using clk = std::chrono::steady_clock;
  for (size_t chunk : {size_t{1000}, size_t{100'000}, size_t{n}}) {
    auto t0 = clk::now();
    par_transform(src.begin(), src.end(), out.begin(), f, chunk);
    auto ms = std::chrono::duration<double, std::milli>(clk::now() - t0).count();
    std::cout << "chunk_sz = " << std::setw(8) << chunk
              << "  time = " << ms << " ms"
              << "  equal to sequential: " << (out == ref) << "\n";
  }
}
""",
    },
    # Book p. 479: parallel count_if
    "countif": {
        "label": "par_count_if: divide & conquer + sum (p. 479)",
        "note": "Same recursion as par_transform, but the halves return "
                "counts that must be summed (num + fut.get()). The outer "
                "wrapper derives the chunk size from hardware_concurrency "
                "with the book's magic factor 32 and floor of 1000.",
        "expect": "run",
        "code": r"""#include <algorithm>
#include <future>
#include <iostream>
#include <numeric>
#include <thread>
#include <vector>

template <typename It, typename Pred>
auto par_count_if(It first, It last, Pred pred, size_t chunk_sz) {
  auto n = static_cast<size_t>(std::distance(first, last));
  if (n <= chunk_sz)
    return std::count_if(first, last, pred);
  auto middle = std::next(first, n / 2);
  auto fut = std::async(std::launch::async, [=, &pred] {
    return par_count_if(first, middle, pred, chunk_sz);
  });
  auto num = par_count_if(middle, last, pred, chunk_sz);
  return num + fut.get();
}

// Book p. 479: outer wrapper - chunk size from cores, magic factor 32
template <typename It, typename Pred>
auto par_count_if(It first, It last, Pred pred) {
  auto n = static_cast<size_t>(std::distance(first, last));
  auto n_cores = size_t{std::thread::hardware_concurrency()};
  auto chunk_sz = std::max(n / n_cores * 32, size_t{1000});
  return par_count_if(first, last, pred, chunk_sz);
}

int main() {
  std::vector<unsigned> v(1'000'000);
  std::iota(v.begin(), v.end(), 0u);
  auto is_prime = [](unsigned x) {          // Book p. 485 predicate
    if (x < 2) return false;
    if (x == 2) return true;
    if (x % 2 == 0) return false;
    for (unsigned i = 3; (i * i) <= x; i += 2)
      if ((x % i) == 0) return false;
    return true;
  };
  auto par = par_count_if(v.begin(), v.end(), is_prime);
  auto seq = std::count_if(v.begin(), v.end(), is_prime);
  std::cout << "primes below 1,000,000:\n";
  std::cout << "  std::count_if():    " << seq << "\n";
  std::cout << "  par_count_if():     " << par << "\n";
  std::cout << "  equal: " << (par == seq) << "\n";
}
""",
    },
    # Book pp. 480–484: the two copy_if approaches
    "copyif": {
        "label": "par_copy_if: atomic index vs split (pp. 481–484)",
        "note": "Both solutions to copy_if's concurrent-write problem: "
                "(1) synchronized write position via atomic fetch_add, "
                "(2) split into parallel conditional copies + sequential "
                "merge of the sparse range. Measured difference: the "
                "atomic index is claimed in thread-timing order, so the "
                "sync version permutes the output — same elements, order "
                "not guaranteed — while split reproduces std::copy_if "
                "exactly.",
        "expect": "run",
        "code": r"""#include <algorithm>
#include <atomic>
#include <future>
#include <iostream>
#include <numeric>
#include <vector>

// ---- Approach 1 (book pp. 481-482): atomic write position ----
template <typename SrcIt, typename DstIt, typename Pred>
void inner_par_copy_if_sync(SrcIt first, SrcIt last, DstIt dst,
                            std::atomic_size_t& dst_idx,
                            Pred pred, size_t chunk_sz) {
  const auto n = static_cast<size_t>(std::distance(first, last));
  if (n <= chunk_sz) {
    std::for_each(first, last, [&](const auto& v) {
      if (pred(v)) {
        auto write_idx = dst_idx.fetch_add(1);
        *std::next(dst, write_idx) = v;
      }
    });
    return;
  }
  auto middle = std::next(first, n / 2);
  auto future = std::async([first, middle, dst, chunk_sz, &pred, &dst_idx] {
    inner_par_copy_if_sync(first, middle, dst, dst_idx, pred, chunk_sz);
  });
  inner_par_copy_if_sync(middle, last, dst, dst_idx, pred, chunk_sz);
  future.wait();
}
template <typename SrcIt, typename DstIt, typename Pred>
auto par_copy_if_sync(SrcIt first, SrcIt last, DstIt dst,
                      Pred p, size_t chunk_sz) {
  auto dst_write_idx = std::atomic_size_t{0};
  inner_par_copy_if_sync(first, last, dst, dst_write_idx, p, chunk_sz);
  return std::next(dst, dst_write_idx);
}

// ---- Approach 2 (book pp. 483-484): parallel copy, then merge ----
template <typename SrcIt, typename DstIt, typename Pred>
auto par_copy_if_split(SrcIt first, SrcIt last, DstIt dst,
                       Pred pred, size_t chunk_sz) -> DstIt {
  auto n = static_cast<size_t>(std::distance(first, last));
  auto futures = std::vector<std::future<std::pair<DstIt, DstIt>>>{};
  futures.reserve(n / chunk_sz);
  for (auto i = size_t{0}; i < n; i += chunk_sz) {
    const auto stop_idx = std::min(i + chunk_sz, n);
    auto future = std::async([=, &pred] {
      auto dst_first = dst + i;
      auto dst_last = std::copy_if(first + i, first + stop_idx,
                                   dst_first, pred);
      return std::make_pair(dst_first, dst_last);
    });
    futures.emplace_back(std::move(future));
  }
  // Part #2: Perform merge of resulting sparse range sequentially
  auto new_end = futures.front().get().second;
  for (auto it = std::next(futures.begin()); it != futures.end(); ++it) {
    auto chunk_rng = it->get();
    new_end = std::move(chunk_rng.first, chunk_rng.second, new_end);
  }
  return new_end;
}

int main() {
  std::vector<int> src(200'000);
  std::iota(src.begin(), src.end(), 1);
  auto is_odd = [](int v) { return (v % 2) == 1; };

  std::vector<int> ref(src.size(), -1), sync(src.size(), -1),
                   split(src.size(), -1);
  auto ref_end = std::copy_if(src.begin(), src.end(), ref.begin(), is_odd);
  auto sync_end = par_copy_if_sync(src.begin(), src.end(), sync.begin(),
                                   is_odd, 10'000);
  auto split_end = par_copy_if_split(src.begin(), src.end(), split.begin(),
                                     is_odd, 10'000);
  ref.erase(ref_end, ref.end());
  sync.erase(sync_end, sync.end());
  split.erase(split_end, split.end());

  // The atomic index is claimed in thread-timing order: the sync
  // version contains the same ELEMENTS but may permute them, while
  // the split version (per-chunk regions + ordered merge) reproduces
  // std::copy_if exactly.
  auto ref_sorted = ref, sync_sorted = sync;
  std::sort(ref_sorted.begin(), ref_sorted.end());
  std::sort(sync_sorted.begin(), sync_sorted.end());

  std::cout << "odds copied: std=" << ref.size()
            << " sync=" << sync.size() << " split=" << split.size() << "\n";
  std::cout << "sync same elements (order may vary): "
            << (sync_sorted == ref_sorted) << "\n";
  std::cout << "sync preserves order:  " << (sync == ref) << "\n";
  std::cout << "split preserves order: " << (split == ref) << "\n";
  std::cout << "first/last (std): " << ref.front() << " " << ref.back() << "\n";
}
""",
    },
    # Book pp. 492–496: reduce, transform_reduce, for_each, parallel_for
    "reduce": {
        "label": "reduce / transform_reduce / parallel_for (pp. 492–496)",
        "note": "The C++17 additions: reduce is unordered (commutative "
                "ops agree; string order may vary), transform_reduce "
                "folds transform+reduce into one pass, for_each returns "
                "void in parallel form, and parallel_for builds an "
                "index loop from views::iota + for_each.",
        "expect": "run",
        "code": r"""#include <algorithm>
#include <iostream>
#include <numeric>
#include <ranges>
#include <string>
#include <vector>

int main() {
  // Book p. 492: commutative ops - accumulate == reduce
  const auto r = {1, 2, 3, 4};
  auto sum = std::accumulate(r.begin(), r.end(), 0, std::plus<int>{});
  auto red = std::reduce(r.begin(), r.end(), 0, std::plus<int>{});
  std::cout << "sum=" << sum << " reduce=" << red
            << " equal: " << (sum == red) << "\n";

  // Book p. 493: non-commutative - order may vary with reduce
  auto v = std::vector<std::string>{"A", "B", "C"};
  auto acc = std::accumulate(v.begin(), v.end(), std::string{});
  auto rnd = std::reduce(v.begin(), v.end(), std::string{});
  std::cout << "accumulate: " << acc << "\n";
  std::cout << "reduce:     " << rnd << " (order may vary)\n";

  // Book pp. 493-494: transform_reduce
  auto words = std::vector<std::string>{"Ada", "Bash", "C++"};
  auto num_chars = std::transform_reduce(
      words.begin(), words.end(), size_t{0},
      [](size_t a, size_t b) { return a + b; },      // Reduce
      [](const std::string& s) { return s.size(); }); // Transform
  std::cout << "transform_reduce num_chars: " << num_chars << "\n";

  // Book p. 494: stateful for_each returns the function object
  struct Func {
    void operator()(const std::string& s) { res_ += s; }
    std::string res_{};
  };
  auto s = std::for_each(v.begin(), v.end(), Func{}).res_;
  std::cout << "for_each state: " << s << "\n";

  // Book pp. 494-496: index-based loop via iota + for_each
  auto w = std::vector<std::string>{"A", "B", "C"};
  auto idx = std::views::iota(size_t{0}, w.size());
  std::for_each(idx.begin(), idx.end(), [&w](size_t i) {
    w[i] += std::to_string(i + 1);        // Unique index: no data race
  });
  std::cout << "index loop:";
  for (auto& x : w) std::cout << " \"" << x << "\"";
  std::cout << "\n";
}
""",
    },
    # Book pp. 487–492: execution policies and the terminate rule
    "policy": {
        "label": "Execution policies: seq works, throws terminate "
                 "(pp. 491–492)",
        "note": "std::execution::seq behaves like the plain algorithm "
                "for values — but the moment your functor throws, the "
                "standard requires std::terminate() instead of "
                "propagation. The demo runs the good part, then trips "
                "the rule: abort (expected). The par policy itself "
                "needs a TBB-backed implementation, which this sandbox "
                "doesn't have.",
        "expect": "assert",
        "code": r"""#include <algorithm>
#include <execution>
#include <iostream>
#include <stdexcept>
#include <vector>

int main() {
  std::vector<int> v{1, 2, 3, 4};

  // Book p. 488: with a policy, code must be thread safe...
  int sum = 0;
  std::for_each(std::execution::seq, v.begin(), v.end(),
                [&](int x) { sum += x; });
  std::cout << "seq for_each sum = " << sum << "\n";

  // Book p. 491: without a policy, exceptions propagate normally
  try {
    std::for_each(v.begin(), v.end(),
                  [](auto) { throw std::runtime_error("boom"); });
  } catch (const std::exception& e) {
    std::cout << "no policy: caught '" << e.what() << "'\n";
  }

  // Book p. 492: WITH an execution policy the exception never reaches
  // us - std::terminate() is called instead. Watch it happen:
  std::cout << "policy + throwing functor -> std::terminate\n"
            << std::flush;
  std::for_each(std::execution::seq, v.begin(), v.end(),
                [](auto) { throw std::runtime_error("boom"); });
  std::cout << "unreachable\n";
}
""",
    },
}

# --------------------------------------------------------------------------
# Body sections 177–200
# --------------------------------------------------------------------------

CH14_BODY = r"""
<section id="ch14-intro">
  <h2>177 · Parallel algorithms: the last mile (p. 465)</h2>
  <p>The previous chapters introduced concurrency and asynchrony with
  threads and coroutines; this final chapter is about the
  <strong>parallel execution of independent tasks</strong> — related to,
  but distinct from, concurrency. The book stays deliberately practical:
  no theory of parallelization (far too deep for one chapter), just how
  to extend an existing code base while <em>preserving readability</em>
  — parallelism abstracted away so that parallelizing is
  "only a matter of changing a parameter to an algorithm".</p>
  <ul>
    <li>various techniques for implementing parallel algorithms;</li>
    <li>how to <strong>evaluate</strong> their performance;</li>
    <li>how to adopt the C++17 parallel extensions of the standard
    library.</li>
  </ul>
</section>

<section id="ch14-importance">
  <h2>178 · The importance of parallelism (p. 466)</h2>
  <p>From a programmer's view it would be convenient if hardware were a
  100 GHz single core rather than a 3 GHz multi-core CPU — but
  single-core speed has hit a physical limit. Hardware evolves toward
  multi-core CPUs and programmable GPUs, so efficient parallel patterns
  are now mandatory to make the most of the machine.</p>
  <div class="note"><strong>Concurrency vs parallelism (recall Ch. 11).</strong>
  <em>Concurrent</em> = multiple control flows during overlapping time
  periods. <em>Parallel</em> = tasks executing <em>at the exact same
  time</em>, which requires multiple cores. Parallel algorithms optimize
  latency or throughput — parallelizing without the hardware is
  pointless.</div>
  <p><strong>Speedup</strong> (this chapter's definition) is the ratio
  between sequential and parallel wall-clock time:</p>
  <div class="formula">Speedup = T<sub>1</sub> / T<sub>n</sub></div>
  <p><code>T1</code> = time on one core, <code>Tn</code> = time on
  <em>n</em> cores — <em>wall-clock</em> time, not CPU time. The
  parallel version is usually <em>more</em> complicated and burns more
  CPU time; the benefit comes purely from spreading work across
  processing units.</p>
</section>

<section id="ch14-efficiency">
  <h2>179 · Efficiency and scaling (p. 467)</h2>
  <div class="formula">Efficiency = T<sub>1</sub> / (T<sub>n</sub> · n)
  = Speedup / n</div>
  <p>Efficiency 1.0 means perfect parallelization — 8x speedup on 8
  cores. In practice it's well below 1.0: thread creation, memory
  bandwidth, context switches (Chapter 11). Efficiency depends on:</p>
  <ul>
    <li><strong>independence of chunks</strong> —
    <code>std::transform()</code> is trivially parallel because every
    element is processed completely independently;</li>
    <li><strong>problem size</strong> — small data sets drown in
    overhead;</li>
    <li><strong>core count</strong> — many cores hit other bottlenecks
    (e.g. memory bandwidth).</li>
  </ul>
  <p>An algorithm <strong>scales</strong> if efficiency stays constant
  when cores and/or input size change. And not all parts of a program
  <em>can</em> be parallelized — which brings back Amdahl's law.</p>
</section>

<section id="ch14-amdahl">
  <h2>180 · Amdahl's law revisited (pp. 467–468)</h2>
  <p>Split total runtime into two fractions:
  <code>Fseq</code> (only sequential) and <code>Fpar</code> (can run in
  parallel), with <code>Fseq = 1 − Fpar</code>. Maximum speedup on
  <em>n</em> cores:</p>
  <div class="formula">Max speedup = 1 / (F<sub>par</sub>/n + F<sub>seq</sub>)
  = 1 / (F<sub>par</sub>/n + (1 − F<sub>par</sub>))</div>
  <p>Adding cores only shrinks the parallel fraction — the sequential
  fraction sets a hard ceiling:</p>
  __FIG14_1__
  <p>In the figure the sequential part is 50% of single-CPU time, so no
  amount of cores ever beats <strong>2x</strong>.</p>
</section>

<section id="ch14-transform">
  <h2>181 · Implementing parallel std::transform() (pp. 468–470)</h2>
  <p><code>std::transform()</code> calls a function for each element and
  stores results elsewhere — algorithmically simple, but a parallel
  version is "more complex than it might appear at first sight". The
  sequential shape we're replacing:</p>
  <div class="code"><span class="code-label">Listing 14.1 — sequential transform reference (book p. 469)</span><pre><code>template&lt;class SrcIt, class DstIt, class Func&gt;
auto transform(SrcIt first, SrcIt last, DstIt dst, Func func) {
  while (first != last) {
      *dst++ = func(*first++);
  }
}</code></pre></div>
  <p>The <strong>naive</strong> parallel plan:</p>
  <ol>
    <li>divide elements into chunks — one per hardware core;</li>
    <li>process each chunk in a separate task;</li>
    <li>wait for all tasks to finish.</li>
  </ol>
  <div class="code"><span class="code-label">Listing 14.2 — par_transform_naive (book pp. 469–470)</span><pre><code>template &lt;typename SrcIt, typename DstIt, typename Func&gt;
auto par_transform_naive(SrcIt first, SrcIt last, DstIt dst, Func f) {
  auto n = static_cast&lt;size_t&gt;(std::distance(first, last));
  auto n_cores = size_t{std::thread::hardware_concurrency()};
  auto n_tasks = std::max(n_cores, size_t{1});
  auto chunk_sz = (n + n_tasks - 1) / n_tasks;
  auto futures = std::vector&lt;std::future&lt;void&gt;&gt;{};
  // Process each chunk on a separate task
  for (auto i = 0ul; i &lt; n_tasks; ++i) {
    auto start = chunk_sz * i;
    if (start &lt; n) {
      auto stop = std::min(chunk_sz * (i + 1), n);
      auto fut = std::async(std::launch::async,
        [first, dst, start, stop, f]() {
          std::transform(first + start, first + stop, dst + start, f);
      });
      futures.emplace_back(std::move(fut));
    }
  }
  // Wait for each task to finish
  for (auto&amp;&amp; fut : futures) {
    fut.wait();
  }
}</code></pre></div>
  <p><code>hardware_concurrency()</code> may return 0 (undetermined), so
  it's clamped to at least one.</p>
</section>

<section id="ch14-naive-eval">
  <h2>182 · Naive: iterator requirements &amp; benchmark setup (pp. 470–472)</h2>
  <p>A subtle difference from <code>std::transform()</code>: iterators
  are <em>copied and used from multiple tasks</em>, so input/output
  iterators (e.g. <code>istream_iterator</code>) are off-limits —
  <strong>every parallel algorithm in this chapter requires at least
  forward iterators</strong> (multi-pass).</p>
  <p>The benchmark (Google Benchmark from Chapter 3) needs a fixture —
  source range, destination, transform function:</p>
  <div class="code"><span class="code-label">Listing 14.3 — benchmark fixture (book pp. 470–471)</span><pre><code>auto setup_fixture(int n) {
  auto src = std::vector&lt;float&gt;(n);
  std::iota(src.begin(), src.end(), 1.0f); // Values from 1.0 to n
  auto dst = std::vector&lt;float&gt;(src.size());
  auto transform_function = [](float v) {
    auto sum = v;
    for (auto i = 0; i &lt; 500; ++i) {
      sum += (i * i * i * sum);
    }
    return sum;
  };
  return std::tuple{src, dst, transform_function};
}</code></pre></div>
  <div class="code"><span class="code-label">Listing 14.4 — sequential and parallel benchmarks (book p. 471)</span><pre><code>void bm_sequential(benchmark::State&amp; state) {
  auto [src, dst, f] = setup_fixture(state.range(0));
  for (auto _ : state) {
    std::transform(src.begin(), src.end(), dst.begin(), f);
  }
}
void bm_parallel(benchmark::State&amp; state) {
  auto [src, dst, f] = setup_fixture(state.range(0));
  for (auto _ : state) {
    par_transform_naive(src.begin(), src.end(), dst.begin(), f);
  }
}</code></pre></div>
  <div class="code"><span class="code-label">Listing 14.5 — custom benchmark arguments (book p. 471)</span><pre><code>void CustomArguments(benchmark::internal::Benchmark* b) {
  b-&gt;Arg(50)-&gt;Arg(10'000)-&gt;Arg(1'000'000)  // Input size
      -&gt;MeasureProcessCPUTime()            // Measure all threads
      -&gt;UseRealTime()                      // Clock on the wall
      -&gt;Unit(benchmark::kMillisecond);     // Use ms
}</code></pre></div>
  <ul>
    <li>input sizes 50 / 10,000 / 1,000,000 via <code>state.range(0)</code>;</li>
    <li><code>MeasureProcessCPUTime()</code> — by default only the main
    thread's CPU time counts; we want <em>all</em> threads;</li>
    <li><code>UseRealTime()</code> — repetition count decided by
    wall-clock, not CPU time.</li>
  </ul>
  <div class="code"><span class="code-label">Listing 14.6 — registration (book p. 472)</span><pre><code>BENCHMARK(bm_sequential)-&gt;Apply(CustomArguments);
BENCHMARK(bm_parallel)-&gt;Apply(CustomArguments);
BENCHMARK_MAIN();</code></pre></div>
</section>

<section id="ch14-naive-results">
  <h2>183 · Naive benchmark results (pp. 472–473)</h2>
  <p>gcc <code>-O3</code>, 8-core laptop. <strong>50 elements</strong> —
  sequential wins outright (parallel overhead dominates):</p>
  <div class="table-wrap"><table>
    <thead><tr><th>Algorithm</th><th>CPU</th><th>Time</th><th>Speedup</th></tr></thead>
    <tbody>
      <tr><td>std::transform()</td><td>0.02 ms</td><td>0.02 ms</td><td>0.25x</td></tr>
      <tr><td>par_transform_naive()</td><td>0.17 ms</td><td>0.08 ms</td><td></td></tr>
    </tbody>
  </table></div>
  <p><strong>10,000 elements</strong> — parallelization pays:</p>
  <div class="table-wrap"><table>
    <thead><tr><th>Algorithm</th><th>CPU</th><th>Time</th><th>Speedup</th></tr></thead>
    <tbody>
      <tr><td>std::transform()</td><td>0.89 ms</td><td>0.89 ms</td><td>4.5x</td></tr>
      <tr><td>par_transform_naive()</td><td>1.95 ms</td><td>0.20 ms</td><td></td></tr>
    </tbody>
  </table></div>
  <p><strong>1,000,000 elements</strong> — best case:</p>
  <div class="table-wrap"><table>
    <thead><tr><th>Algorithm</th><th>CPU</th><th>Time</th><th>Speedup</th></tr></thead>
    <tbody>
      <tr><td>std::transform()</td><td>9071 ms</td><td>9092 ms</td><td>7.3x</td></tr>
      <tr><td>par_transform_naive()</td><td>9782 ms</td><td>1245 ms</td><td></td></tr>
    </tbody>
  </table></div>
  <p>Efficiency of that last run: 7.3/8 = <strong>0.925</strong>. The
  book cautions results depend on architecture, OS scheduler, and
  machine load — but three points hold:</p>
  <ul>
    <li>small data sets: sequential is <em>much</em> faster (thread
    overhead);</li>
    <li>the parallel version <em>always</em> burns more CPU time;</li>
    <li>large data sets: wall-clock wins — over 7x on 8 cores.</li>
  </ul>
  <p>High efficiency here comes from evenly distributed cost and highly
  independent subtasks — rarely true in general.</p>
</section>

<section id="ch14-shortcomings">
  <h2>184 · Shortcomings of the naive implementation (pp. 473–474)</h2>
  <p>The naive version assumes equal-cost chunks and an idle machine.
  Neither holds generally:</p>
  __FIG14_2__
  <p>If computational cost isn't equivalent per chunk, the whole
  operation is limited by <em>the chunk that takes the most time</em>:</p>
  __FIG14_3__
  <p>If other processes compete for the hardware, only some chunks run
  in parallel — but <strong>smaller chunks make the parallelization
  adjust to current conditions</strong>, avoiding single tasks that
  stall everything. Obvious fixes: more tasks than cores (cores × factor
  &gt; 1), or let chunk size decide task count to dodge small-set
  overhead. The book skips fine-tuning and moves to a better
  technique.</p>
</section>

<section id="ch14-dnc">
  <h2>185 · Divide and conquer (pp. 474–476)</h2>
  <p>Split a problem into smaller subproblems: <strong>if the range is
  smaller than a threshold, process it; otherwise split in two</strong>
  — part one on a newly branched task, part two recursively on the
  calling thread:</p>
  __FIG14_4__
  <p>(Range size 16, floats 1.0–16.0, chunk 4, <code>x*x</code>: the
  main task spawns tasks 1 and 2 and transforms the last chunk; task 1
  spawns task 3, then handles 5.0–8.0 itself.)</p>
  <div class="code"><span class="code-label">Listing 14.7 — par_transform via divide and conquer (book pp. 475–476)</span><pre><code>template &lt;typename SrcIt, typename DstIt, typename Func&gt;
auto par_transform(SrcIt first, SrcIt last, DstIt dst,
                   Func func, size_t chunk_sz) {
  const auto n = static_cast&lt;size_t&gt;(std::distance(first, last));
  if (n &lt;= chunk_sz) {
    std::transform(first, last, dst, func);
    return;
  }
  const auto src_middle = std::next(first, n / 2);
  // Branch of first part to another task
  auto future = std::async(std::launch::async, [=, &amp;func] {
    par_transform(first, src_middle, dst, func, chunk_sz);
  });
  // Recursively handle the second part
  const auto dst_middle = std::next(dst, n / 2);
  par_transform(src_middle, last, dst_middle, func, chunk_sz);
  future.wait();
}</code></pre></div>
  <p>"Combining recursion with multithreading like this can take a
  while to get your head around" — the same pattern returns for every
  harder algorithm below.</p>
</section>

<section id="ch14-dnc-perf">
  <h2>186 · Divide-and-conquer performance (pp. 476–478)</h2>
  <p>The fixture is upgraded so cost depends on the input value — jobs
  of different sizes (the exact scenario where naive chunks
  misbehave):</p>
  <div class="code"><span class="code-label">Listing 14.8 — value-dependent fixture (book p. 476)</span><pre><code>auto transform_function = [](float v) {
  auto sum = v;
  auto n = v / 20'000;                    // The larger v is,
  for (auto i = 0; i &lt; n; ++i) {          // the more to compute
    sum += (i * i * i * sum);
  }
  return sum;
};</code></pre></div>
  <div class="code"><span class="code-label">Listing 14.9 — chunk size parameterized benchmark (book p. 477)</span><pre><code>void bm_parallel(benchmark::State&amp; state) {
  auto [src, dst, f] = setup_fixture(10'000'000);
  auto n = state.range(0);        // Chunk size is parameterized
  for (auto _ : state) {
    par_transform(src.begin(), src.end(), dst.begin(), f, n);
  }
}
BENCHMARK(bm_parallel)-&gt;Apply(CustomArguments)
  -&gt;RangeMultiplier(10)           // Chunk size goes from
  -&gt;Range(1000, 10'000'000);      // 1k to 10M
BENCHMARK(bm_parallel_naive)-&gt;Apply(CustomArguments);
BENCHMARK_MAIN();</code></pre></div>
  __FIG14_5__
  <p>Best efficiency at chunk sizes around <strong>10,000 elements
  (≈1,000 tasks)</strong>. Larger chunks bottleneck on processing the
  final chunks; smaller chunks drown in task overhead. Notably,
  scheduling 1,000 small tasks instead of a few big ones
  <em>isn't</em> a problem — <code>std::async</code> copes fine (a
  thread pool could cap threads). Generic guidance: prefer a fairly
  large number of tasks over exactly matching the core count. Finding
  optimal values depends on latency-vs-throughput goals —
  <strong>measure in the environment your algorithm will run
  in</strong>.</p>
</section>

<section id="ch14-count-if">
  <h2>187 · Implementing parallel std::count_if() (p. 479)</h2>
  <p>Divide and conquer applies to many problems — here the halves
  <em>return</em> values that must be accumulated:</p>
  <div class="code"><span class="code-label">Listing 14.10 — par_count_if, inner recursion (book p. 479)</span><pre><code>template &lt;typename It, typename Pred&gt;
auto par_count_if(It first, It last, Pred pred, size_t chunk_sz) {
  auto n = static_cast&lt;size_t&gt;(std::distance(first, last));
  if (n &lt;= chunk_sz)
    return std::count_if(first, last, pred);
  auto middle = std::next(first, n/2);
  auto fut = std::async(std::launch::async, [=, &amp;pred] {
    return par_count_if(first, middle, pred, chunk_sz);
  });
  auto num = par_count_if(middle, last, pred, chunk_sz);
  return num + fut.get();
}</code></pre></div>
  <div class="code"><span class="code-label">Listing 14.11 — par_count_if, outer wrapper (book p. 479)</span><pre><code>template &lt;typename It, typename Pred&gt;
auto par_count_if(It first, It last, Pred pred) {
  auto n = static_cast&lt;size_t&gt;(std::distance(first, last));
  auto n_cores = size_t{std::thread::hardware_concurrency()};
  auto chunk_sz = std::max(n / n_cores * 32, size_t{1000});

  return par_count_if(first, last, pred, chunk_sz);
}</code></pre></div>
  <p>The magic number <strong>32</strong> is "somewhat arbitrary" —
  more chunks, smaller chunks, larger input; measure to tune it.</p>
</section>

<section id="ch14-copy-if">
  <h2>188 · Parallel std::copy_if(): the hard one (pp. 480–481)</h2>
  <p>Sequentially, <code>copy_if()</code> is trivial:</p>
  <div class="code"><span class="code-label">Listing 14.12 — sequential copy_if (book p. 480)</span><pre><code>template &lt;typename SrcIt, typename DstIt, typename Pred&gt;
auto copy_if(SrcIt first, SrcIt last, DstIt dst, Pred pred) {
  for (auto it = first; it != last; ++it) {
    if (pred(*it)) {
      *dst = *it;
      ++dst;
    }
  }
  return dst;
}</code></pre></div>
  <div class="code"><span class="code-label">Listing 14.13 — copy the odd numbers (book p. 480)</span><pre><code>const auto src = {1, 2, 3, 4};
auto dst = std::vector&lt;int&gt;(src.size(), -1);
auto new_end = std::copy_if(src.begin(), src.end(), dst.begin(),
                            [](int v) { return (v % 2) == 1; });
// dst is {1, 3, -1, -1}
dst.erase(new_end, dst.end()); // dst is now {1, 3}</code></pre></div>
  <p>In parallel we immediately hit the wall: <strong>you cannot write
  to the destination iterator concurrently</strong>. This attempt has
  undefined behavior — both tasks write the same position:</p>
  <div class="code"><span class="code-label">Listing 14.14 — failed attempt, undefined behavior (book pp. 480–481)</span><pre><code>// Warning: Undefined behavior
template &lt;typename SrcIt, typename DstIt, typename Func&gt;
auto par_copy_if(SrcIt first, SrcIt last, DstIt dst, Func func) {
  auto n = std::distance(first, last);
  auto middle = std::next(first, n / 2);
  auto fut0 = std::async([=]() {
    return std::copy_if(first, middle, dst, func); });
  auto fut1 = std::async([=]() {
    return std::copy_if(middle, last, dst, func); });
  auto dst0 = fut0.get();
  auto dst1 = fut1.get();
  return *std::max(dst0, dst1); // Just to return something...
}</code></pre></div>
  <p>Two viable approaches: <strong>synchronize the write
  index</strong>, or <strong>split the algorithm into two
  parts</strong>.</p>
</section>

<section id="ch14-approach1">
  <h2>189 · Approach 1: a synchronized write position (pp. 481–482)</h2>
  <p>An <code>atomic_size_t</code> with <code>fetch_add()</code>
  (Chapter 11): every writer atomically claims a unique index. The
  atomic lives in an <strong>outer</strong> function — the recursive
  inner function receives it by reference:</p>
  <div class="code"><span class="code-label">Listing 14.15 — inner_par_copy_if_sync (book pp. 481–482)</span><pre><code>template &lt;typename SrcIt, typename DstIt, typename Pred&gt;
void inner_par_copy_if_sync(SrcIt first, SrcIt last, DstIt dst,
                            std::atomic_size_t&amp; dst_idx,
                            Pred pred, size_t chunk_sz) {
  const auto n = static_cast&lt;size_t&gt;(std::distance(first, last));
  if (n &lt;= chunk_sz) {
    std::for_each(first, last, [&amp;](const auto&amp; v) {
      if (pred(v)) {
        auto write_idx = dst_idx.fetch_add(1);
        *std::next(dst, write_idx) = v;
      }
    });
    return;
  }
  auto middle = std::next(first, n / 2);
  auto future = std::async([first, middle, dst, chunk_sz, &amp;pred, &amp;dst_idx] {
    inner_par_copy_if_sync(first, middle, dst, dst_idx, pred, chunk_sz);
  });
  inner_par_copy_if_sync(middle, last, dst, dst_idx, pred, chunk_sz);
  future.wait();
}</code></pre></div>
  <div class="code"><span class="code-label">Listing 14.16 — par_copy_if_sync outer function (book p. 482)</span><pre><code>template &lt;typename SrcIt, typename DstIt, typename Pred&gt;
auto par_copy_if_sync(SrcIt first, SrcIt last, DstIt dst,
                      Pred p, size_t chunk_sz) {
  auto dst_write_idx = std::atomic_size_t{0};
  inner_par_copy_if_sync(first, last, dst, dst_write_idx, p, chunk_sz);
  return std::next(dst, dst_write_idx);
}</code></pre></div>
  <p>The final index yields the destination's end iterator.</p>
</section>

<section id="ch14-approach2">
  <h2>190 · Approach 2: split into two parts (pp. 482–484)</h2>
  <p>Part one: conditional copying in parallel chunks into the
  destination, each chunk's resulting iterators captured in a
  <code>std::future</code>:</p>
  __FIG14_6__
  <div class="code"><span class="code-label">Listing 14.17 — par_copy_if_split part 1: parallel sparse copy (book p. 483)</span><pre><code>template &lt;typename SrcIt, typename DstIt, typename Pred&gt;
auto par_copy_if_split(SrcIt first, SrcIt last, DstIt dst,
                       Pred pred, size_t chunk_sz) -&gt; DstIt {
  auto n = static_cast&lt;size_t&gt;(std::distance(first, last));
  auto futures = std::vector&lt;std::future&lt;std::pair&lt;DstIt, DstIt&gt;&gt;&gt;{};
  futures.reserve(n / chunk_sz);
  for (auto i = size_t{0}; i &lt; n; i += chunk_sz) {
    const auto stop_idx = std::min(i + chunk_sz, n);
    auto future = std::async([=, &amp;pred] {
      auto dst_first = dst + i;
      auto dst_last = std::copy_if(first+i, first+stop_idx,
                                   dst_first, pred);
      return std::make_pair(dst_first, dst_last);
    });
    futures.emplace_back(std::move(future));
  }
  // To be continued ...</code></pre></div>
  <p>Part two: squeeze the sparse range into a continuous one — done
  <strong>sequentially</strong>, because the parts overlap:</p>
  __FIG14_7__
  <div class="code"><span class="code-label">Listing 14.18 — par_copy_if_split part 2: sequential merge (book p. 484)</span><pre><code>  // ...continued from above...
  // Part #2: Perform merge of resulting sparse range sequentially
  auto new_end = futures.front().get().second;
  for (auto it = std::next(futures.begin()); it != futures.end(); ++it)
  {
    auto chunk_rng = it-&gt;get();
    new_end = std::move(chunk_rng.first, chunk_rng.second, new_end);
  }
  return new_end;
} // end of par_copy_if_split</code></pre></div>
</section>

<section id="ch14-copyif-perf">
  <h2>191 · copy_if performance: false sharing strikes (pp. 485–486)</h2>
  <p>Speedup depends on predicate cost, so the benchmark uses two —
  cheap and expensive:</p>
  <div class="code"><span class="code-label">Listing 14.19 — inexpensive predicate (book p. 485)</span><pre><code>auto is_odd = [](unsigned v) {
  return (v % 2) == 1;
};</code></pre></div>
  <div class="code"><span class="code-label">Listing 14.20 — expensive predicate (book p. 485)</span><pre><code>auto is_prime = [](unsigned v) {
  if (v &lt; 2) return false;
  if (v == 2) return true;
  if (v % 2 == 0) return false;
  for (auto i = 3u; (i * i) &lt;= v; i+=2) {
    if ((v % i) == 0) {
      return false;
     }
  }
  return true;
};</code></pre></div>
  <p>(Not optimal — benchmark-only.) Three algorithms compared:
  <code>std::copy_if()</code>, <code>par_copy_if_split()</code>,
  <code>par_copy_if_sync()</code>; chunk size 100,000:</p>
  __FIG14_8__
  <p>The standout: <code>par_copy_if_sync()</code> is
  <em>ridiculously</em> slow with <code>is_odd()</code> — but
  <strong>not because of the atomic itself</strong>: the hardware cache
  is trashed by several threads writing the same cache line —
  <strong>false sharing</strong>, exactly Chapter 7's lesson. Hence
  <code>split</code> wins: ~2x faster than <code>std::copy_if()</code>
  on the cheap predicate, <strong>almost 5x</strong> on
  <code>is_prime()</code> — most computation happens in the parallel
  first part.</p>
</section>

<section id="ch14-stdlib">
  <h2>192 · Parallel standard library algorithms (pp. 486–487)</h2>
  <p>Since C++17, most (not all) algorithms have parallel versions:
  <strong>adding an execution policy is the entire
  migration</strong> — "an instant performance boost almost for
  free" if your code base already uses algorithms:</p>
  <div class="code"><span class="code-label">Listing 14.21 — parallel sort by adding a policy (book p. 487)</span><pre><code>auto v = std::vector&lt;std::string&gt;{
  "woody", "steely", "loopy", "upside_down"
};
// Parallel sort
std::sort(std::execution::par, v.begin(), v.end());</code></pre></div>
  <p>But policies change the contract in three notable ways:</p>
  <ol>
    <li><strong>iterator category</strong> — input iterators become
    <strong>forward iterators</strong> (minimum);</li>
    <li><strong>exceptions</strong> — thrown by your copy constructors
    or function objects, they <em>never reach you</em>: the algorithm
    must call <code>std::terminate()</code>;</li>
    <li><strong>complexity guarantees</strong> — time <em>and</em>
    memory may be relaxed.</li>
  </ol>
  <p>An implementation may also run a "parallel" algorithm
  sequentially; expect big efficiency differences between standard
  library implementations.</p>
</section>

<section id="ch14-policies1">
  <h2>193 · Execution policies I: seq and par (pp. 487–489)</h2>
  <p>Four tag types in <code>&lt;execution&gt;</code>, namespace
  <code>std::execution</code> — you never instantiate them, one
  predefined object per type (<code>par</code> is an object of
  <code>parallel_policy</code>). One type per policy lets libraries
  distinguish policies at compile time; vendors add more (e.g. Intel's
  four random-access-only policies).</p>
  <ul>
    <li><strong><code>seq</code></strong> — sequential, no parallelism
    — but still relaxed complexity, stricter iterators, and the
    no-exceptions rule.</li>
    <li><strong><code>par</code></strong> — the standard parallel
    policy; <strong>your code must be thread safe</strong>. Think of
    the sequential loop body: in <code>copy_if</code> that's the
    predicate call and the copy assignment — your responsibility when
    passing <code>par</code>.</li>
  </ul>
  <p>The classic violation — summing string sizes with a shared
  variable:</p>
  <div class="code"><span class="code-label">Listing 14.22 — data race: shared tot_size (book p. 489)</span><pre><code>auto tot_size = size_t{0};
std::for_each(std::execution::par, v.begin(), v.end(),
              [&amp;](const auto&amp; s) {
  tot_size += s.size(); // Undefined behavior, data race!
});</code></pre></div>
  <p>A <code>mutex</code> would serialize the body — defeating the
  purpose; an <code>atomic</code> could still degrade efficiency. The
  real fix: <em>don't use <code>for_each</code></em> — use
  <code>reduce()</code>/<code>transform_reduce()</code>, tailor-made
  for the job:</p>
  <div class="code"><span class="code-label">Listing 14.23 — thread-safe reduction (book p. 489)</span><pre><code>auto tot_size = std::reduce(std::execution::par, v.begin(), v.end(),
                            size_t{0}, [](auto i, const auto&amp; s) {
  return i + s.size();   // OK! Thread safe
});</code></pre></div>
  <p>No mutable reference → thread safe; the <code>const</code>
  string references never mutate → no races. Normally your code is
  thread safe unless function objects capture by reference or have side
  effects (writing files…).</p>
</section>

<section id="ch14-policies2">
  <h2>194 · Execution policies II: unseq and par_unseq (pp. 489–491)</h2>
  <p><strong><code>unseq</code></strong> (C++20) allows the loop to be
  <em>vectorized</em> (SIMD). Therefore: <strong>no synchronization
  primitives</strong> in the code you pass — they can deadlock. The
  book's demonstration, protecting <code>tot_size</code> with a mutex:</p>
  <div class="code"><span class="code-label">Listing 14.24 — mutex-protected loop body (book p. 490)</span><pre><code>auto mut = std::mutex{};
std::for_each(std::execution::par, v.begin(), v.end(),
              [&amp;](const auto&amp; s) {
    auto lock = std::scoped_lock{mut}; // Lock
    tot_size += s.size();
  }                                    // Unlock
);</code></pre></div>
  <p>Safe under <code>par</code> but inefficient — and under
  <code>unseq</code> it risks deadlock. Why: vectorization may
  <em>merge iterations</em>:</p>
  <div class="code"><span class="code-label">Listing 14.25 — merged iterations deadlock on double lock (book pp. 490–491)</span><pre><code>{ // Iteration 1 &amp; 2 merged
  const auto&amp; s1 = *it++;
  const auto&amp; s2 = *it++;
  mut.lock();
  mut.lock();                  // Deadlock!
  tot_size += s1.size();     // Replace these operations
  tot_size += s2.size();     // with vectorized instructions
  mut.unlock();
  mut.unlock();
}</code></pre></div>
  <p>Same thread, same mutex locked twice consecutively → deadlock.
  With <code>unseq</code> you <em>guarantee</em> the code is safe to
  vectorize (the compiler may vectorize anytime anyway, but only on
  its own responsibility). <strong><code>par_unseq</code></strong> =
  parallel <em>and</em> may vectorize.</p>
</section>

<section id="ch14-exceptions">
  <h2>195 · Exception handling with policies (pp. 491–492)</h2>
  <p>Without a policy, exceptions propagate normally:</p>
  <div class="code"><span class="code-label">Listing 14.26 — no policy: exception propagates (book p. 491)</span><pre><code>auto v = {1, 2, 3, 4};
auto f = [](auto) { throw std::exception{}; };
try {
  std::for_each(v.begin(), v.end(), f);
} catch (...) {
  std::cout &lt;&lt; "Exception caught\n";
}</code></pre></div>
  <p>With a policy, the same code calls <code>std::terminate()</code>
  — the exception never reaches the catch:</p>
  <div class="code"><span class="code-label">Listing 14.27 — with a policy: std::terminate (book p. 492)</span><pre><code>try {
  std::for_each(std::execution::seq, v.begin(), v.end(), f);
} catch (...) {
  // The thrown std::exception never reaches us.
  // Instead, std::terminate() has been called
}</code></pre></div>
  <div class="note">Not that the algorithms are <code>noexcept</code> —
  many allocate memory and may throw <code>std::bad_alloc</code>.
  Other libraries' policies may handle exceptions differently.</div>
</section>

<section id="ch14-reduce">
  <h2>196 · Additions and changes: reduce &amp; friends (pp. 492–494)</h2>
  <p>Most algorithms gained parallel versions outright — but
  <code>std::accumulate()</code> and stateful <code>for_each</code>
  required <em>in-order</em> execution and were affected:</p>
  <ul>
    <li><strong><code>accumulate</code> → <code>reduce</code></strong>:
    identical except <em>unordered</em>. Commutative operations
    (integer +, ×) give the same result:</li>
  </ul>
  <div class="code"><span class="code-label">Listing 14.28 — commutative ops: accumulate == reduce (book pp. 492–493)</span><pre><code>const auto r = {1, 2, 3, 4};
auto sum =
  std::accumulate(r.begin(), r.end(), 0, std::plus&lt;int&gt;{});
auto product =
  std::accumulate(r.begin(), r.end(), 1, std::multiplies&lt;int&gt;{});
// (1+2+3+4) = (3+1+4+2)  and  (1*2*3*4) = (3*2*1*4)</code></pre></div>
  <ul>
    <li>Non-commutative → <strong>non-deterministic</strong>: string
    concatenation via <code>accumulate</code> always prints
    <code>"ABC"</code>; via <code>reduce</code> "CBA" or "ACB" etc.:</li>
  </ul>
  <div class="code"><span class="code-label">Listing 14.29 — non-commutative: reduce order varies (book p. 493)</span><pre><code>auto v = std::vector&lt;std::string&gt;{"A", "B", "C"};
auto acc = std::accumulate(v.begin(), v.end(), std::string{});
std::cout &lt;&lt; acc &lt;&lt; '\n'; // Prints "ABC"
auto red = std::reduce(v.begin(), v.end(), std::string{});
std::cout &lt;&lt; red &lt;&lt; '\n';
// Possible output: "CBA" or "ACB" etc</code></pre></div>
  <div class="note"><strong>Floating point isn't commutative</strong> —
  <code>reduce</code> results may vary, but that's also why it can be
  much faster: reordering enables SIMD in ways strict FP math
  (<code>accumulate</code>) forbids.</div>
  <ul>
    <li><strong><code>transform_reduce</code></strong> (<code>&lt;numeric&gt;</code>,
    C++17): transform then reduce out of order:</li>
  </ul>
  <div class="code"><span class="code-label">Listing 14.30 — transform_reduce (book pp. 493–494)</span><pre><code>auto v = std::vector&lt;std::string&gt;{"Ada","Bash","C++"};
auto num_chars = std::transform_reduce(
  v.begin(), v.end(), size_t{0},
  [](size_t a, size_t b) { return a + b; },     // Reduce
  [](const std::string&amp; s) { return s.size(); } // Transform
);
// num_chars is 10</code></pre></div>
  <ul>
    <li><strong><code>for_each</code></strong> returns the function
    object — enabling stateful accumulation — but out-of-order
    invocation would be non-deterministic, so
    <strong>the parallel version returns <code>void</code></strong>:</li>
  </ul>
  <div class="code"><span class="code-label">Listing 14.31 — stateful for_each (book p. 494)</span><pre><code>struct Func {
  void operator()(const std::string&amp; s) {
    res_ += s;
  };
  std::string res_{};    // State
};
auto v = std::vector&lt;std::string&gt;{"A", "B", "C"};
auto s = std::for_each(v.begin(), v.end(), Func{}).res_;
// s is "ABC"</code></pre></div>
</section>

<section id="ch14-index-loop">
  <h2>197 · Parallelizing an index-based for-loop (pp. 494–496)</h2>
  <p>Sometimes a raw index loop is unavoidable — and there's no
  algorithm equivalent for it:</p>
  <div class="code"><span class="code-label">Listing 14.32 — the index loop to parallelize (book pp. 494–495)</span><pre><code>auto v = std::vector&lt;std::string&gt;{"A", "B", "C"};
for (auto i = 0u; i &lt; v.size(); ++i) {
  v[i] += std::to_string(i+1);
}
// v is now { "A1", "B2", "C3" }</code></pre></div>
  <p>Build one from <code>std::for_each</code> + <code>views::iota</code>
  (Chapter 6) — the complex parallelism stays inside
  <code>for_each</code>:</p>
  <div class="code"><span class="code-label">Listing 14.33 — iota + for_each (book p. 495)</span><pre><code>auto r = std::views::iota(size_t{0}, v.size());
std::for_each(std::execution::par, r.begin(), r.end(),
              [&amp;v](size_t i) {
  v[i] += std::to_string(i + 1);
});
// v is now { "A1", "B2", "C3" }</code></pre></div>
  <p>Accessing only via the unique index <code>i</code> avoids data
  races. Wrapped with neat syntax:</p>
  <div class="code"><span class="code-label">Listing 14.34 — parallel_for wrapper (book pp. 495–496)</span><pre><code>template &lt;typename Policy, typename Index, typename F&gt;
auto parallel_for(Policy&amp;&amp; p, Index first, Index last, F f) {
  auto r = std::views::iota(first, last);
  std::for_each(p, r.begin(), r.end(), std::move(f));
}

// Usage:
parallel_for(std::execution::par, size_t{0}, v.size(),
             [&amp;v](size_t i) { v[i] += std::to_string(i + 1); });</code></pre></div>
  <p>Built on <code>for_each</code>, it accepts any policy
  <code>for_each</code> accepts.</p>
</section>

<section id="ch14-gpu">
  <h2>198 · Executing algorithms on the GPU (pp. 496–497)</h2>
  <p>GPUs began as pixel/vertex machines: fetch buffers, do one simple
  op per item, store results — inherently parallel operations like
  world→screen transforms and per-pixel lighting. Programs were
  written in graphics terms (reading colors from textures) —
  <strong>shaders</strong> — which over time gained raw buffer
  reads/writes.</p>
  <ul>
    <li><strong>CPU</strong>: few general-purpose cached cores;
    <strong>GPU</strong>: huge numbers of highly specialized cores —
    so well-scaling parallel algorithms suit GPUs.</li>
    <li>GPUs have their own memory: CPU allocates there, copies data
    in, launches a <strong>kernel</strong>, copies results back — the
    copy overhead is why GPUs favor <strong>batch/throughput</strong>
    over latency.</li>
    <li>C++ abstractions exist via libraries, but standard C++ offers
    "nearly nothing" — except that <code>par</code>/<code>par_unseq</code>
    <em>allow</em> compilers to move execution to the GPU (e.g.
    NVIDIA's NVC++).</li>
    <li>Recommended: Michael Wong's <em>GPU Programming with modern
    C++</em> (ACCU 2019). C++23 is expected to grow GPU support.</li>
  </ul>
</section>

<section id="ch14-summary">
  <h2>199 · Summary — end of the book (pp. 497–498)</h2>
  <ul>
    <li>Handcrafting parallel algorithms is <em>complex</em> — now you
    can analyze, measure, and tune their efficiency (speedup, efficiency,
    Amdahl, chunk sizing, false sharing).</li>
    <li>Four standard execution policies — <code>seq</code>,
    <code>par</code>, <code>unseq</code>, <code>par_unseq</code> —
    extensible by vendors; exceptions terminate; iterators must be at
    least forward.</li>
    <li><code>reduce</code>/<code>transform_reduce</code> replace
    in-order accumulation; <code>parallel_for</code> = iota +
    <code>for_each</code>.</li>
    <li>The GPU door is open via policies and vendor compilers.</li>
  </ul>
  <p><strong>Congratulations — you have reached the end of the
  book.</strong> The author's closing thought: performance is an
  important aspect of code quality, but too often comes at the expense
  of readability, maintainability, and correctness — mastering
  efficient <em>and</em> clean code requires practical training, and
  solving performance problems "comes down to a willingness to
  investigate things further", ideally with enough understanding of
  hardware and OS to draw conclusions from measurement data.</p>
</section>

<section id="ch14-demo">
  <h2>200 · Chapter 14 demo: measure, split, reduce (pp. 465–498)</h2>
  <p>Seven presets covering the chapter's arc: Amdahl's ceiling, the
  book's naive and divide-and-conquer transforms measured live on this
  machine (2 hardware threads), <code>count_if</code> and both
  <code>copy_if</code> strategies verified against the standard
  algorithms, the C++17 reduce family, and the execution-policy
  exception rule <em>tripped live</em> (the abort is the expected
  output — <code>std::terminate()</code>, exactly as the book
  prints it). Note: this sandbox has no TBB, so
  <code>execution::par</code> itself can't link here — which is
  precisely why the chapter insists you <em>measure in your target
  environment</em>.</p>
  <p class="demo-note">Compile &amp; run on the server
  (<code>g++ -std=c++20 -O1</code>); output appears below each
  preset.</p>
  <div class="demo-box" data-demo="ch14">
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

TOC14 = "\n      ".join([
    '<a href="#ch14-intro">14 · Parallel algorithms (p. 465)</a>',
    '<a href="#ch14-importance">· Importance of parallelism (466)</a>',
    '<a href="#ch14-efficiency">· Efficiency &amp; scaling (467)</a>',
    '<a href="#ch14-amdahl">· Amdahl\'s law revisited (467–468)</a>',
    '<a href="#ch14-transform">· Parallel std::transform (468–470)</a>',
    '<a href="#ch14-naive-eval">· Iterators &amp; benchmark (470–472)</a>',
    '<a href="#ch14-naive-results">· Naive results: 7.3x (472–473)</a>',
    '<a href="#ch14-shortcomings">· Shortcomings of naive (473–474)</a>',
    '<a href="#ch14-dnc">· Divide and conquer (474–476)</a>',
    '<a href="#ch14-dnc-perf">· D&amp;C performance (476–478)</a>',
    '<a href="#ch14-count-if">· Parallel count_if (479)</a>',
    '<a href="#ch14-copy-if">· Parallel copy_if: the hard one (480–481)</a>',
    '<a href="#ch14-approach1">· Approach 1: atomic index (481–482)</a>',
    '<a href="#ch14-approach2">· Approach 2: split (482–484)</a>',
    '<a href="#ch14-copyif-perf">· copy_if performance (485–486)</a>',
    '<a href="#ch14-stdlib">· Parallel std::algorithms (486–487)</a>',
    '<a href="#ch14-policies1">· Policies: seq &amp; par (487–489)</a>',
    '<a href="#ch14-policies2">· Policies: unseq &amp; par_unseq (489–491)</a>',
    '<a href="#ch14-exceptions">· Exception handling (491–492)</a>',
    '<a href="#ch14-reduce">· reduce &amp; friends (492–494)</a>',
    '<a href="#ch14-index-loop">· Index-based for-loop (494–496)</a>',
    '<a href="#ch14-gpu">· GPUs (496–497)</a>',
    '<a href="#ch14-summary">· Summary — end of book</a>',
    '<a href="#ch14-demo">· Demo</a>',
    '<a href="#back-other-books">Back · Other books (499–502)</a>',
    '<a href="#back-index">· Index (503–513)</a>',
])


# --------------------------------------------------------------------------
# Back matter: Other Books (pp. 499–502) and Index (pp. 503–513)
# --------------------------------------------------------------------------

def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _build_index_html():
    """Render the book's index (ch14_index.txt) as styled entry groups."""
    import re
    text = (_ASSETS / "ch14_index.txt").read_text()
    letter_re = re.compile(r"^(Symbols|[A-Z])$")
    page_re = re.compile(r"^(.*\S)(\s{2,}\d[\d,\-\s]*)$")
    out = []
    for line in text.splitlines():
        line = line.rstrip()
        if not line.strip():
            continue
        if letter_re.match(line.strip()):
            out.append('<h4 class="idx-letter">%s</h4>'
                       % _esc(line.strip()))
            continue
        m = page_re.match(line)
        if m:
            out.append('<div class="idx-entry">%s'
                       '<span class="idx-pg">%s</span></div>'
                       % (_esc(m.group(1).rstrip()), _esc(m.group(2).strip())))
        else:
            out.append('<div class="idx-entry">%s</div>' % _esc(line))
    return "\n".join(out)


BACKMATTER_BODY = """
<section id="back-other-books">
  <h2>201 · Other books you may enjoy (pp. 499–502)</h2>
  <p>The book closes with two Packt titles suggested for readers of this
  one:</p>
  <div class="table-wrap"><table>
    <thead><tr><th>Book</th><th>Author</th><th>ISBN</th></tr></thead>
    <tbody>
      <tr><td><strong>Modern C++ Programming Cookbook — Second
      Edition</strong><br><span class="muted-small">C++20 features,
      threading/concurrency, standard library, regular expressions,
      strings, file system, patterns &amp; idioms, testing
      frameworks</span></td>
      <td>Marius Bancila</td><td>978-1-80020-898-8</td></tr>
      <tr><td><strong>Extreme C</strong><br><span class="muted-small">C
      from first principles, memory structures &amp; compilation
      pipeline, OOP for procedural C, hardware-level low-level code,
      concurrency/multiprocessing, unit testing &amp; build
      systems</span></td>
      <td>Kamran Amini</td><td>978-1-78934-362-5</td></tr>
    </tbody>
  </table></div>
</section>

<section id="back-index">
  <h2>202 · Index (pp. 503–513)</h2>
  <p>The complete index of the book — every term mapped to its book
  page numbers (use the chapter page ranges in the header to find the
  matching section here).</p>
  <div class="book-index">
__INDEX_HTML__
  </div>
</section>
"""


def build_ch14_body():
    body = CH14_BODY
    for key, img in FIGS14.items():
        body = body.replace("__%s__" % key.upper(), img)
    body += BACKMATTER_BODY.replace("__INDEX_HTML__", _build_index_html())
    return body


REPLACEMENTS14 = {}
