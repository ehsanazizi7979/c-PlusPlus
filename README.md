# c-PlusPlus

Book PDFs that live in this repository:

- *Object-Oriented Analysis and Design with Applications* — Booch
- *Agile Software Development: Principles, Patterns, and Practices* — Martin

## Chapter 1 summary — a single, self-contained page

`chapter-01-complexity.html` is an illustrated, interactive summary of Chapter 1
("Complexity") of Booch's *Object-Oriented Analysis and Design with Applications*.

It is one file with no external requests: the chapter's four figures are embedded as
data-URI images, the companion C++ program is embedded with syntax highlighting, and
three demos run client-side.

Open it directly in a browser, or serve the repository root:

```sh
python3 -m http.server 8000    # then open http://localhost:8000/
```

### Layout

| Path | What it is |
| --- | --- |
| `chapter-01-complexity.html` | the deliverable (generated — edit `src/` instead) |
| `index.html` | redirects to the chapter page |
| `demo/master_file_update.cpp` | companion program: the Figure 1–3 vs Figure 1–4 decomposition of one task |
| `demo/run-output.txt` | captured output of that program (embedded in the page) |
| `assets/ch1/*.png` | the four figures extracted from the book PDF |
| `src/chapter-01.template.html`, `src/part2–part5.html` | page source |
| `src/build.py` | inlines figures and code into the final HTML |

### Rebuilding

```sh
python3 src/build.py
```

Requires Python 3 only (`pymupdf` is needed solely if you want to re-extract the
figures from the PDF; the PNGs are already in `assets/ch1/`).

### Compiling the companion program

```sh
g++ -std=c++17 -O2 -o demo/master_file_update demo/master_file_update.cpp
./demo/master_file_update
```

> Chapter 1 of the book contains no code listings. The C++ program is companion code
> written for this page, so that the chapter's two decompositions can be compiled,
> run and compared. The page says so wherever the code appears.
