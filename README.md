# c-PlusPlus

Book PDFs that live in this repository:

- *Object-Oriented Analysis and Design with Applications* — Booch
- *Agile Software Development: Principles, Patterns, and Practices* — Martin

## A study companion to Booch, Chapters 1–3

`booch-chapters-1-3.html` is an illustrated, interactive summary of Chapter 1
("Complexity"), Chapter 2 ("The Object Model") and Chapter 3 ("Classes and
Objects") of Booch's *Object-Oriented Analysis and Design with Applications*.

It is one file with no external requests:

- all **29 figures** from the three chapters (Figures 1–1 … 1–4, 2–1 … 2–13 and
  3–1 … 3–12), extracted from the PDF and embedded as data URIs, with a
  click-to-zoom lightbox;
- section-by-section summaries, the chapters' sidebars, their own summary
  bullets, and three glossaries;
- **three companion C++ programs**, embedded with syntax highlighting together
  with their captured output (none of the chapters contains code listings of its
  own);
- **eight live demos**: the 7 ± 2 chunking canvas, a Figure 1–3 vs 1–4 switcher, a
  stepping master-file update simulator, a language-topology explorer, an
  interactive lab for the seven elements of the object model, an identity lab
  (state versus identity), a dispatch lab (early versus late binding through a
  vtable), and a five-measure class-quality meter.

Open it directly in a browser, or serve the repository root:

```sh
python3 -m http.server 8000    # then open http://localhost:8000/
```

### Layout

| Path | What it is |
| --- | --- |
| `booch-chapters-1-3.html` | the deliverable (generated — edit `src/` instead) |
| `booch-chapters-1-2.html`, `chapter-01-complexity.html` | redirects to the file above (its earlier names) |
| `index.html` | redirect to the chapter page |
| `demo/master_file_update.cpp` | companion program for Ch 1: the Figure 1–3 vs 1–4 decomposition of one task |
| `demo/object_model.cpp` | companion program for Ch 2: the seven elements of the object model, executable |
| `demo/classes_and_objects.cpp` | companion program for Ch 3: identity, aggregation, guarded objects, friendship, the `DisplayItem` vtable, multiple inheritance, class quality |
| `demo/run-output.txt`, `demo/object-model-output.txt`, `demo/classes-objects-output.txt` | captured output of the three programs |
| `assets/ch1/*.png` | Figures 1–1 … 1–4 |
| `assets/ch2/*.png` | Figures 2–1 … 2–13 |
| `assets/ch3/*.png` | Figures 3–1 … 3–12 |
| `src/chapter-01.template.html`, `src/part2…part11.html` | page source, in document order |
| `src/build.py` | inlines figures and highlighted code into the final HTML |

### Rebuilding

```sh
python3 src/build.py
```

Requires Python 3 only. `pymupdf` is needed solely to re-extract the figures from
the PDF; the PNGs are already committed under `assets/`.

### Compiling the companion programs

```sh
g++ -std=c++17 -O2 -o demo/master_file_update demo/master_file_update.cpp
./demo/master_file_update

g++ -std=c++17 -O2 -pthread -o demo/object_model demo/object_model.cpp
./demo/object_model

g++ -std=c++17 -O2 -pthread -Wall -Wextra -o demo/classes_and_objects demo/classes_and_objects.cpp
./demo/classes_and_objects
```
