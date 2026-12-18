# c-PlusPlus

Book PDFs that live in this repository:

- *Object-Oriented Analysis and Design with Applications* — Booch
- *Agile Software Development: Principles, Patterns, and Practices* — Martin

## A study companion to Booch, Chapters 1–2

`booch-chapters-1-2.html` is an illustrated, interactive summary of Chapter 1
("Complexity") and Chapter 2 ("The Object Model") of Booch's *Object-Oriented
Analysis and Design with Applications*.

It is one file with no external requests:

- all **17 figures** from the two chapters (Figures 1–1 … 1–4 and 2–1 … 2–13),
  extracted from the PDF and embedded as data URIs, with a click-to-zoom lightbox;
- section-by-section summaries, the chapter sidebars, the books' own summary
  bullets, and two glossaries;
- **two companion C++ programs**, embedded with syntax highlighting together with
  their captured output (neither chapter contains code listings of its own);
- **five live demos**: the 7 ± 2 chunking canvas, a Figure 1–3 vs 1–4 switcher, a
  stepping master-file update simulator, a language-topology explorer, and an
  interactive lab for the seven elements of the object model.

Open it directly in a browser, or serve the repository root:

```sh
python3 -m http.server 8000    # then open http://localhost:8000/
```

### Layout

| Path | What it is |
| --- | --- |
| `booch-chapters-1-2.html` | the deliverable (generated — edit `src/` instead) |
| `chapter-01-complexity.html` | redirect to the pages above (the file's old name) |
| `index.html` | redirect to the chapter pages |
| `demo/master_file_update.cpp` | companion program for Ch 1: the Figure 1–3 vs 1–4 decomposition of one task |
| `demo/object_model.cpp` | companion program for Ch 2: the seven elements of the object model, executable |
| `demo/run-output.txt`, `demo/object-model-output.txt` | captured output of both programs |
| `assets/ch1/*.png` | Figures 1–1 … 1–4 |
| `assets/ch2/*.png` | Figures 2–1 … 2–13 |
| `src/chapter-01.template.html`, `src/part2…part8.html` | page source, in document order |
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
```

> Neither chapter contains code listings. Both programs are companion code written
> for this page, so that each chapter's argument can be compiled, run and compared.
> The page says so wherever the code appears. The concurrency section of
> `object_model.cpp` is a genuine race: the number of lost updates varies per run.
