#!/usr/bin/env python3
"""Build the self-contained chapter page.

Reads the template parts in src/, the figures in assets/ch1/ and the companion
program in demo/, then writes a single HTML file with every image and every line
of code embedded (no external requests).

    python3 src/build.py            ->  chapter-01-complexity.html
"""
import base64
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "chapter-01-complexity.html"

PARTS = ["chapter-01.template.html", "part2.html", "part3.html", "part4.html", "part5.html"]
FIGURES = {
    "{{FIG_1_1}}": "assets/ch1/fig1-1-key-hierarchies.png",
    "{{FIG_1_2}}": "assets/ch1/fig1-2-canonical-form.png",
    "{{FIG_1_3}}": "assets/ch1/fig1-3-algorithmic-decomposition.png",
    "{{FIG_1_4}}": "assets/ch1/fig1-4-object-oriented-decomposition.png",
}

CPP_KEYWORDS = {
    "alignas", "auto", "bool", "break", "case", "catch", "char", "class", "const",
    "constexpr", "continue", "default", "delete", "do", "double", "else", "enum",
    "explicit", "extern", "false", "float", "for", "friend", "if", "inline", "int",
    "long", "namespace", "new", "noexcept", "nullptr", "operator", "private",
    "protected", "public", "return", "short", "signed", "sizeof", "static", "static_cast",
    "struct", "switch", "template", "this", "throw", "true", "try", "typedef",
    "typename", "union", "unsigned", "using", "virtual", "void", "while", "override",
    "std",
}

TOKEN_RE = re.compile(
    r"(?P<comment>//[^\n]*|/\*.*?\*/)"
    r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
    r"|(?P<pre>^[ \t]*\#[^\n]*)"
    r"|(?P<number>\b(?:0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?)\b)"
    r"|(?P<word>[A-Za-z_]\w*)"
    r"|(?P<other>[\s\S])",
    re.MULTILINE | re.DOTALL,
)


def highlight_cpp(code: str) -> str:
    """A small, careful C++ highlighter: everything not a token is escaped."""
    out = []
    for m in TOKEN_RE.finditer(code):
        kind = m.lastgroup
        text = m.group(0)
        escaped = html.escape(text, quote=False)
        if kind == "comment":
            out.append(f'<span class="tok-com">{escaped}</span>')
        elif kind == "string":
            out.append(f'<span class="tok-str">{escaped}</span>')
        elif kind == "pre":
            out.append(f'<span class="tok-key">{escaped}</span>')
        elif kind == "number":
            out.append(f'<span class="tok-num">{escaped}</span>')
        elif kind == "word":
            if text in CPP_KEYWORDS:
                out.append(f'<span class="tok-key">{escaped}</span>')
            else:
                tail = code[m.end():m.end() + 2].lstrip()
                if tail.startswith("(") and not text[0].isupper():
                    out.append(f'<span class="tok-fn">{escaped}</span>')
                elif text[0].isupper():
                    out.append(f'<span class="tok-fn">{escaped}</span>')
                else:
                    out.append(escaped)
        else:
            out.append(escaped)
    return "".join(out)


def data_uri(path: pathlib.Path) -> str:
    raw = path.read_bytes()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def main() -> int:
    chunks = []
    for name in PARTS:
        p = SRC / name
        if not p.exists():
            print(f"missing {p}", file=sys.stderr)
            return 1
        chunks.append(p.read_text(encoding="utf-8"))
    doc = "\n".join(chunks)

    for placeholder, rel in FIGURES.items():
        path = ROOT / rel
        if not path.exists():
            print(f"missing figure {path}", file=sys.stderr)
            return 1
        doc = doc.replace(placeholder, data_uri(path))

    code = (ROOT / "demo/master_file_update.cpp").read_text(encoding="utf-8")
    run_out = (ROOT / "demo/run-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_CPP}}", highlight_cpp(code))
    doc = doc.replace("{{CODE_OUT}}", html.escape(run_out, quote=False))

    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", doc)
    if leftover:
        print(f"unreplaced placeholders: {sorted(set(leftover))}", file=sys.stderr)
        return 1

    OUT.write_text(doc, encoding="utf-8")
    kb = OUT.stat().st_size / 1024
    print(f"wrote {OUT.relative_to(ROOT)}  ({kb:,.0f} KB, {doc.count(chr(10)):,} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
