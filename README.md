# Complete Book Summary — "C++ Move Semantics - The Complete Guide"

Self-contained HTML summary of every prose page of the book (Front Matter pp. xi–xviii + Chapters 1–15
+ Glossary + Index, book pp. 3–244) by Nicolai M. Josuttis, *C++ Move Semantics - The Complete Guide*
(1st ed., published 2022-04-19).

## Files

- **`index.html`** — the main deliverable. Contains the front matter, all fifteen chapter summaries,
  the complete glossary (18 definitions), and all **609 navigable index entries** with book page →
  chapter links; **38 original book figures** and **224 code listings** embedded directly in the file
  (no external assets), plus thirty-seven live demos.
- **`demo.cpp`** — instrumented Chapter 1 example (`motiv03.cpp` / `motiv11.cpp`), compiled
  under `-std=c++03` and `-std=c++17`, with and without NRVO.
- **`demo_ch2.cpp` / `demo_ch2_errors.cpp`** — Chapter 2: rvalue references, overload
  selection, `std::move()` as `static_cast`, moved-from safety/reuse, pass-by-value vs.
  rvalue reference, and three invalid bindings.
- **`demo_ch3.cpp` / `demo_ch3_errors.cpp`** — Chapter 3: automatic vs. user-declared special
  members, `Customer` initialization + `std::sort()` (44 moves replacing copies), `noexcept`
  reallocation effect, self-move, member-by-member moves, and two compile-error cases.
- **`demo_ch4.cpp` / `demo_ch4_errors.cpp`** — Chapter 4: measured allocation/copy/move counts
  for all five member-initialization strategies, setter capacity trap, slicing-safe polymorphic
  hierarchy, and three compile-error cases.
- **`demo_ch5.cpp` / `demo_ch5_errors.cpp`** — Chapter 5: all four reference-qualifier
  overloads, measured `getName() const&` vs `getName() &&` getter pair, `std::move(p)` on
  member calls, `&`-qualified assignment, and two compile-error cases.
- **`demo_ch6.cpp` / `demo_ch6_errors.cpp`** — Chapter 6: moved-from standard library types,
  `IntString` consistency break, `SharedInt` broken vs. fixed fallback, `Card` invariant
  break vs. disabled move, `Tasks` throwing destructor, and two compile-error cases.
- **`demo_ch7.cpp` / `demo_ch7_errors.cpp`** — Chapter 7: `Person` with/without `noexcept`, conditional `noexcept`, `=default` move ctor, vector reallocation benchmark, generated noexcept traits, abstract-base `Wrapper` trait, and three compile-error cases.
- **`demo_ch8.cpp` / `demo_ch8_errors.cpp`** — Chapter 8: expression value categories via `decltype((expr))`, C++17 guaranteed copy elision and materialization, function/member value-category rules, Table 8.1 overload resolution, implicit conversions, non-pass-through recursion, and four compile-error cases.
- **`demo_ch9.cpp` / `demo_ch9_errors.cpp`** — Chapter 9 (C++20): manual 3-overload vs. `std::forward<T>()` forwarding, variadic forwarding, member-function forwarding, ordinary vs. universal references, Table 9.1 priorities, universal-constructor trap + constrained fix, templated lambdas, and three compile-error cases.
- **`demo_ch10.cpp` / `demo_ch10_errors.cpp`** — Chapter 10 (C++20): non-forwarding universal references preserving constness, deduction and reference collapsing, concept constraints, member/class-template/full-specialization rvalue references, conflicting deduction fixes, rvalue-only universal references, and four compile-error cases.
- **`demo_ch11.cpp` / `demo_ch11_errors.cpp`** — Chapter 11 (C++20): direct vs. delayed perfect passing of return values, `auto&&` type deduction, `std::forward<decltype(ref)>`, range-based `for` expansion, `std::vector<bool>` proxy assignment, generic lambdas, C++20 `auto&&` functions, and three compile-error cases.
- **`demo_ch12.cpp` / `demo_ch12_errors.cpp`** — Chapter 12 (C++20): `decltype(auto)` deduction rules, transparent `call()` helper, deferred perfect returning with `if constexpr`, the `return (ret)` parentheses trap, perfectly returning lambdas, and three compile-error cases.
- **`demo_ch13.cpp` / `demo_ch13_errors.cpp`** — Chapter 13: user-defined move-only class, vector insertion/loop moving, by-value vs. `&&` sinks, returning by value, moved-from checks (`unique_ptr`, `ofstream`, `thread`, `future`), and four compile-error cases.
- **`demo_ch14.cpp` / `demo_ch14_errors.cpp`** — Chapter 14: `std::move()`/`std::move_backward()` algorithms, `std::remove()`/`std::remove_if()` with a moved-from-aware `Email` class, `std::for_each()` and container construction with move iterators, and three compile-error cases.
- **`demo_ch15.cpp` / `demo_ch15_errors.cpp`** — Chapter 15: string capacity/SSO, container move guarantees, `push_back`/`emplace_back`, `std::array`, `pair`/`make_pair`, ref-qualified `optional`, `shared_ptr`/`unique_ptr`, IOStreams, `jthread`, `promise`/`future`, and four compile-error cases.
- **`demo_glossary.cpp` / `demo_glossary_errors.cpp`** — Glossary: value categories, forwarding-reference deduction, RVO vs. NRVO with a copy/move-counting type, SSO inline storage, variadic templates, full specialization, incomplete types, and three compile-error cases.
- **`demo_index.cpp` / `demo_index_errors.cpp`** — Index: book-wide C++20 identifier smoke test (`std::move`, `std::forward`, `std::exchange`, `std::decay_t`, move iterators, `optional`, `jthread`, `future`/`promise`, etc.) and three compile-error cases.
- **`demo_frontmatter.cpp` / `demo_frontmatter_errors.cpp`** — Front matter: brace/zero initialization, preprocessor guards, `// ERROR` compile-time convention, `__cplusplus` and C++11–C++20 feature checks, and three compile-error cases.
- **`assets/fig8_1.png`, `assets/fig8_2.png`** — rendered PDF figure crops for Chapter 8's vector-drawn diagrams (embedded into `index.html` by `build_html.py`).
- **`server.py`** — zero-dependency HTTP server for the live compiled C++ demos.
- **`build_html.py`** — generator that extracts the figures from the book PDF and builds
  `index.html` (requires `pymupdf`).

## Live demos

```bash
python3 server.py            # serves on http://0.0.0.0:8000 (PORT env var to override)
```

| Chapter | Interactive demo | Compiled C++ demo |
|---|---|---|
| 1 | Step-by-step heap ownership simulator (C++03 ↔ C++11+) | `/api/run` — 4 configs: 11/5/17/5 allocations |
| 2 | Overload resolution & moved-from safety lab | `/api/run2` — `demo_ch2.cpp` + 3 compiler errors |
| 3 | Special member function generator (Figure 3.1) & member-by-member moves | `/api/run3` — `demo_ch3.cpp` + 2 compiler errors |
| 4 | Member-initialization cost simulator (5 strategies × 4 argument kinds) | `/api/run4` — `demo_ch4.cpp` + 3 compiler errors |
| 5 | Reference-qualifier dispatch lab & getter strategy comparison | `/api/run5` — `demo_ch5.cpp` + 2 compiler errors |
| 6 | Moved-from state diagnostic lab & fix-options explorer | `/api/run6` — `demo_ch6.cpp` + 2 compiler errors |
| 7 | Vector reallocation & `noexcept` explorer + placement rules | `/api/run7` — `demo_ch7.cpp` + 3 compiler errors |
| 8 | Value category classifier & Table 8.1 reference-binding priorities | `/api/run8` — `demo_ch8.cpp` + 4 compiler errors |
| 9 | Perfect forwarding simulator (deduced `T`, forwarding method, Table 9.1) | `/api/run9` — `demo_ch9.cpp` + 3 compiler errors |
| 10 | Universal vs. ordinary `&&` declaration detector | `/api/run10` — `demo_ch10.cpp` + 4 compiler errors |
| 11 | `auto&&` type deduction & delayed forwarding explorer | `/api/run11` — `demo_ch11.cpp` + 3 compiler errors |
| 12 | `decltype(auto)` deduction & parentheses-trap explorer | `/api/run12` — `demo_ch12.cpp` + 3 compiler errors |
| 13 | Move-only operation legality checker | `/api/run13` — `demo_ch13.cpp` + 4 compiler errors |
| 14 | Moved-from effects of algorithms & move iterators | `/api/run14` — `demo_ch14.cpp` + 3 compiler errors |
| 15 | Standard-library move-behavior inspector | `/api/run15` — `demo_ch15.cpp` + 4 compiler errors |
| Glossary | 18-term interactive glossary explorer | `/api/run_glossary` — `demo_glossary.cpp` + 3 compiler errors |
| Index | Searchable 609-entry A–Z index + book page → chapter resolver | `/api/run_index` — `demo_index.cpp` + 3 compiler errors |
| Front Matter | Conventions & reading-guide decoder | `/api/run_frontmatter` — `demo_frontmatter.cpp` + 3 compiler errors |
