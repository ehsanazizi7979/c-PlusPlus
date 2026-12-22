# C++ Move Semantics — Chapters 1–3 summary

**Book:** *C++ Move Semantics — The Complete Guide* (First Edition, 2022) by Nicolai M. Josuttis
(PDF in this repository).

## 📖 Start here

[`chapter-01-move-semantics.html`](chapter-01-move-semantics.html) — a single, self-contained HTML file
(no external resources; works offline) summarising **Chapter 1, “The Power of Move Semantics”**
(book pp. 3–24) and **Chapter 2, “Core Features of Move Semantics”** (book pp. 25–33) and **Chapter 3, “Move Semantics in Classes”** (book pp. 35–58), appended in order. It contains:

- the motivating `createAndInsert()` example and the C++03 vs. C++11 walkthroughs (§1.1.1–1.1.2),
  with **all 21 unique stack/heap figures from the book embedded** (`data:` URIs),
- the book's code listings (§1.2.1 copy constructor, §1.2.2 move constructor, §1.3 fallback, §1.4 `const`),
- a **live, interactive simulator** — step or play through the same statements in C++03 mode
  (10 allocations, 6 wasted frees) or C++11 mode (4 allocations, 0 wasted frees),
- real, compiled-and-run C++ output, a distilled §1.5 summary checklist, and a 3-question self-test,
- for Chapter 2 (no figures exist in the book): §2.1 rvalue references, §2.2 `std::move()` as a cast
  (`<utility>`), §2.3 moved-from objects (safe/unsafe uses, reuse, self-move), §2.4 overloading by
  reference kind incl. `const T&&`, §2.5 passing by value — plus two live demos: the **Binding Lab**
  (which of `T&` / `const T&` / `T&&` / `const T&&` binds to which argument; all 24 combinations
  verified against g++) and a **moved-from lifecycle stepper**, a §2.6 summary and self-test,
- for Chapter 3: §3.1 automatic moves for ordinary classes, §3.2 implementing the special copy/move
  operations (incl. “move is not passed through” and self-move), §3.3 generation rules with
  **Figure 3.1 embedded** plus an interactive Figure-3.1 explorer, §3.2.5 reallocation/sorting
  analysis with a live reallocation simulator (`noexcept` / `reserve()` switches), §3.4 Rule of
  Five or Three, §3.5 summary and self-test.

Open it in any browser, or serve the folder, e.g. `python3 -m http.server 8000`.

## ⌨ Runnable demos (`demo/`)

| File | What it is | Run |
|---|---|---|
| `demo/motiv03.cpp` | Book §1.1.1 program (C++03 style, no `std::move`) | `g++ -std=c++11 -O2 demo/motiv03.cpp -o motiv03 && ./motiv03` |
| `demo/motiv11.cpp` | Book §1.1.2 program (one change: `std::move(s)`) | `g++ -std=c++11 -O2 demo/motiv11.cpp -o motiv11 && ./motiv11` |
| `demo/ch2_core_features.cpp` | Ch. 2 §2.1–§2.4: lifetime extension, overload selection, `std::move()` identity, moved-from reuse, book `swap`, self-move | `g++ -std=c++11 -O2 demo/ch2_core_features.cpp -o ch2_core && ./ch2_core` |
| `demo/ch2_pass_by_value.cpp` | Ch. 2 §2.5: logging string proving by-value *will* move, by-rvalue-ref *might* | `g++ -std=c++11 -O2 -fno-elide-constructors demo/ch2_pass_by_value.cpp -o ch2_pbv && ./ch2_pbv` |
| `demo/ch3_customer.hpp` + `demo/ch3_customer1.cpp` | Ch. 3 §3.1 ordinary `Customer` (auto-generated moves; `push_back(c)` copies, `push_back(std::move(c))` moves) | `g++ -std=c++11 -O2 -I demo demo/ch3_customer1.cpp -o ch3_c1 && ./ch3_c1` |
| `demo/ch3_customerimpl.hpp` + `demo/ch3_customerimpl.cpp` | Ch. 3 §3.2 logging `Customer`; §3.2.5 program (12 insertions + sort: 15 COPY, 23 MOVE, 21 MOVEASSIGN — identical to the book) | `g++ -std=c++11 -O2 -I demo demo/ch3_customerimpl.cpp -o ch3_ci && ./ch3_ci` |
| `demo/ch3_special_rules.cpp` | Ch. 3 §3.3 observable rules: traits + “did a real move happen?” for default/copy-declared/destructor-declared/move-only/move-deleted/member-wise types | `g++ -std=c++11 -O2 demo/ch3_special_rules.cpp -o ch3_rules && ./ch3_rules` |
| `demo/string_copy_move_demo.cpp` | Naive `string` from §1.2.1/§1.2.2 with logging — prints every alloc/copy/move/free | `g++ -std=c++11 -O2 -fno-elide-constructors demo/string_copy_move_demo.cpp -o string_demo && ./string_demo` |

Expected result of both book programs: `[data] [datadata] [data]`.
The instrumented demo ends with `allocations=4  frees(so far)=0  copies=1  moves=3` —
only the first `push_back(s)` copies; everything no longer needed is moved by stealing its buffer.
