# Chapter 1 — “Notes to the Reader”: summary, book pages & live C++ demo

A self-contained HTML summary of **Chapter 1 of *The C++ Programming Language*,
Fourth Edition (Bjarne Stroustrup)** — source PDF `THEC__~1.PDF` in the repo root
(Chapter 1 = book pp. 3–36, PDF pp. 18–51).

## Files

| File | What it is |
|---|---|
| `index.html` | **The main file.** Summary + embedded book-page images (base64 data URIs rendered from the PDF) + embedded code gallery + interactive quiz + Live Demo playground. No external assets — works as a single file. |
| `server.py` | Static server for this folder **plus** `POST /api/run`, which compiles submitted C++ with `g++ -std=c++20` and runs it (10 s compile / 3 s run timeouts, output capped, no stdin). Powers the in-page Live Demo. |
| `README.md` | This file. |

### A note on “pics and codes of the book”

Chapter 1 of TC++PL prints **no figures and no standalone code listings** (verified
by extracting pp. 18–51 of the PDF). So:

- **Pics:** faithful renders of the actual book pages (cover, book pp. 3, 10, 22, 32)
  embedded directly in `index.html`.
- **Code:** short, labelled recreations of the exact techniques Chapter 1 names
  (zero-overhead, `==` vs `strcmp`, RAII, containers/move, `enum class`, style
  synthesis) — each with its § citation, and each runnable in the Live Demo.

## Run the live demo

```bash
python3 chapter1-cpp-summary/server.py
# open http://127.0.0.1:8000/
```

Requires `g++` (C++20). The page also works opened directly as a file — then the
demo falls back to simulating the built-in presets.

## Chapter map (what’s summarised)

- **§1.1** Structure of the book (Parts I–IV, Ch. 2–44) and how to use it (tutorial × reference)
- **§1.2** Design of C++ — elegant & efficient abstractions; zero-overhead; §1.2.1 four styles synthesised; §1.2.2 static type checking; §1.2.3 C compatibility; §1.2.4 language/libraries/systems
- **§1.3** Learning C++ — idiomatic style; advice for C++ / C / Java programmers
- **§1.4** History — 1979 “C with Classes” → 1985 → C++98 → C++11 (2011/2013) → what C++ is used for
- **§1.5** Advice — the 16 rules distilled · **§1.6** References
