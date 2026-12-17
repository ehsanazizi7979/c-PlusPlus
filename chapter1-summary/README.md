# C++17 STL Cookbook — Chapters 1–10 + Supplemental STL Patterns

Interactive summaries of the complete ten-chapter body of *C++17 STL Cookbook* by Jacek Galowicz (Packt, 2017): Chapter 1, “The New C++17 Features” (book pp. 10–38); Chapter 2, “STL Containers” (pp. 39–93); Chapter 3, “Iterators” (pp. 94–130); Chapter 4, “Lambda Expressions” (pp. 131–163); Chapter 5, “STL Algorithm Basics” (pp. 164–209); Chapter 6, “Advanced Use of STL Algorithms” (pp. 210–259); Chapter 7, “Strings, Stream Classes, and Regular Expressions” (pp. 260–321); Chapter 8, “Utility Classes” (pp. 322–397); Chapter 9, “Parallelism and Concurrency” (pp. 398–464); and Chapter 10, “Filesystem” (pp. 465–497).

## Open it

- **Live demo:** use the running Arena preview, or locally run `cd chapter1-summary && python3 server.py` and open `http://localhost:8000`.
  - The server provides `POST /api/run`, compiling submitted C++17 code with `g++ -std=c++17 -pthread`.
  - Recipe code blocks have Copy, Download, and Run buttons. Chapter 1 widgets and playground remain available.
- **Single-file / offline reading:** open `index.html`. It embeds all 21 images/diagrams and all 118 standalone C++ source programs. Images and code display without separate files; real C++ compilation requires the server.

## Supplemental Chapter 11 — Advanced C++17 STL Patterns

**This is original editorial material, not Chapter 11 of the book.** The source book ends with Chapter 10, “Filesystem,” followed by its index. This supplement adds eight practical C++17 examples:

- Heterogeneous lookup with transparent comparators
- Associative-container node extraction and key changes
- Map node merging and collision handling
- Reserving unordered-container capacity
- Polymorphic memory resources and arena allocation
- Non-owning field parsing with `string_view`
- `from_chars` / `to_chars` conversions
- Exhaustive `variant` visitation

## Supplemental Chapter 12 — Callable and Utility Composition

**This second supplement is original editorial material, not part of the book.** It adds eight C++17 recipes for `std::invoke`, `std::apply`, `std::not_fn`, `std::gcd` / `std::lcm`, `std::byte`, `std::size` / `std::empty` / `std::data`, `std::exchange`, and `std::is_invocable_v`.

## Chapter 10 additions

- Path component illustration and a quick guide to lexical normalization, absolute paths, weak canonicalization, and canonicalization.
- All 8 recipes, each with an original explanation, before/after snippets, and a runnable C++17 example:
  1. Normalize path syntax with `lexically_normal`
  2. Resolve canonical and relative paths
  3. List directory entries
  4. Search files recursively for text
  5. Rename files while checking collisions
  6. Sum regular-file disk usage
  7. Aggregate counts and sizes by extension
  8. Detect exact duplicate contents and replace duplicates with symlinks

The renamer and duplicate-symlink examples operate only in temporary directories and clean up after themselves. Filesystem behavior and permissions can vary by platform.

## Earlier chapters

Chapter 1 has 7 language recipes; Chapter 2 has 13 container recipes; Chapter 3 has 8 iterator recipes; Chapter 4 has 7 lambda recipes; Chapter 5 has 10 algorithm recipes; Chapter 6 has 9 advanced algorithm recipes; Chapter 7 has 14 string/stream recipes; Chapter 8 has 14 utility recipes; Chapter 9 has 12 parallelism/concurrency recipes. Their examples and illustrations remain in the main page.

## Files

- `index.html` — single-file summaries, embedded figures and examples
- `server.py` — stdlib-only static/demo server and C++17 compiler backend
- `examples/01…07_*.cpp` — Chapter 1 programs
- `examples/c2_01…c2_13_*.cpp` — Chapter 2 programs
- `examples/c3_01…c3_08_*.cpp` — Chapter 3 programs
- `examples/c4_01…c4_07_*.cpp` — Chapter 4 programs
- `examples/c5_01…c5_10_*.cpp` — Chapter 5 programs
- `examples/c6_01…c6_09_*.cpp` — Chapter 6 programs
- `examples/c7_01…c7_14_*.cpp` — Chapter 7 programs
- `examples/c8_01…c8_14_*.cpp` — Chapter 8 programs
- `examples/c9_01…c9_12_*.cpp` — Chapter 9 programs
- `examples/c10_01…c10_08_*.cpp` — Chapter 10 programs
- `examples/c11_01…c11_08_*.cpp` — original supplemental examples (not in the book)
- `examples/c12_01…c12_08_*.cpp` — additional original supplemental examples (not in the book)
- `assets/` — cover, cropped chapter illustrations, and original lambda diagrams

Compile any example locally with `g++ -std=c++17 -Wall -Wextra -pthread file.cpp -o prog && ./prog`. All 118 standalone examples are verified with GCC 12.

## Source note

Explanatory text is an original paraphrased summary. The cover and cropped chapter figures are reproduced for educational reference with attribution to Galowicz / Packt (2017). The two lambda diagrams and all full example programs are original illustrations/implementations, not copies of the book’s full listings.
