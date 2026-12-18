#!/usr/bin/env python3
"""Build the self-contained chapter page.

Reads the template parts in src/, the figures in assets/ch1..ch4/ and the
companion programs in demo/, then writes a single HTML file with every image and
every line of code embedded (no external requests).

    python3 src/build.py            ->  booch-chapters-1-4.html
"""
import base64
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "booch-chapters-1-4.html"

PARTS = [
    "chapter-01.template.html",   # head, styles, hero, rail
    "part2.html",                 # chapter 1: 1.1 - 1.3
    "part3.html",                 # chapter 1: 1.4 - 1.6
    "part4.html",                 # chapter 1: update-file demo, code, recap
    "part6.html",                 # chapter 2: divider, 2.1 - 2.2
    "part7.html",                 # chapter 2: 2.3 - 2.4, code, recap
    "part9.html",                 # chapter 3: divider, 3.1 - 3.2
    "part10.html",                # chapter 3: 3.3 - 3.4
    "part11.html",                # chapter 3: 3.5 - 3.6, code, recap
    "part12.html",                # chapter 4: divider, 4.1
    "part13.html",                # chapter 4: 4.2
    "part14.html",                # chapter 4: 4.3, code, recap
    "part8.html",                 # footer, lightbox
    "part5.html",                 # all scripts
]
FIGURES = {
    "{{FIG_1_1}}": "assets/ch1/fig1-1-key-hierarchies.png",
    "{{FIG_1_2}}": "assets/ch1/fig1-2-canonical-form.png",
    "{{FIG_1_3}}": "assets/ch1/fig1-3-algorithmic-decomposition.png",
    "{{FIG_1_4}}": "assets/ch1/fig1-4-object-oriented-decomposition.png",
    "{{FIG_2_1}}": "assets/ch2/fig2-1-topology-gen1-2.png",
    "{{FIG_2_2}}": "assets/ch2/fig2-2-topology-gen2-3.png",
    "{{FIG_2_3}}": "assets/ch2/fig2-3-topology-gen3.png",
    "{{FIG_2_4}}": "assets/ch2/fig2-4-topology-oo-small.png",
    "{{FIG_2_5}}": "assets/ch2/fig2-5-topology-oo-large.png",
    "{{FIG_2_6}}": "assets/ch2/fig2-6-temperature-sensor.png",
    "{{FIG_2_7}}": "assets/ch2/fig2-7-active-temperature-sensor.png",
    "{{FIG_2_8}}": "assets/ch2/fig2-8-growing-plan.png",
    "{{FIG_2_9}}": "assets/ch2/fig2-9-heater.png",
    "{{FIG_2_10}}": "assets/ch2/fig2-10-rose.png",
    "{{FIG_2_11}}": "assets/ch2/fig2-11-carrot.png",
    "{{FIG_2_12}}": "assets/ch2/fig2-12-cherrytree.png",
    "{{FIG_2_13}}": "assets/ch2/fig2-13-repeated-inheritance.png",
    "{{FIG_3_1}}": "assets/ch3/fig3-1-employee-class.png",
    "{{FIG_3_2}}": "assets/ch3/fig3-2-employee-objects.png",
    "{{FIG_3_3}}": "assets/ch3/fig3-3-employee-class-protected.png",
    "{{FIG_3_4}}": "assets/ch3/fig3-4-object-identity.png",
    "{{FIG_3_5}}": "assets/ch3/fig3-5-links.png",
    "{{FIG_3_6}}": "assets/ch3/fig3-6-aggregation-objects.png",
    "{{FIG_3_7}}": "assets/ch3/fig3-7-association.png",
    "{{FIG_3_8}}": "assets/ch3/fig3-8-inheritance-telemetry.png",
    "{{FIG_3_9}}": "assets/ch3/fig3-9-single-inheritance.png",
    "{{FIG_3_10}}": "assets/ch3/fig3-10-displayitem.png",
    "{{FIG_3_11}}": "assets/ch3/fig3-11-multiple-inheritance.png",
    "{{FIG_3_12}}": "assets/ch3/fig3-12-aggregation-classes.png",
    "{{FIG_4_1}}": "assets/ch4/fig4-1-problem-of-classification.png",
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
    obj_code = (ROOT / "demo/object_model.cpp").read_text(encoding="utf-8")
    obj_out = (ROOT / "demo/object-model-output.txt").read_text(encoding="utf-8")
    ch3_code = (ROOT / "demo/classes_and_objects.cpp").read_text(encoding="utf-8")
    ch3_out = (ROOT / "demo/classes-objects-output.txt").read_text(encoding="utf-8")
    ch4_code = (ROOT / "demo/classification.cpp").read_text(encoding="utf-8")
    ch4_out = (ROOT / "demo/classification-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_CPP}}", highlight_cpp(code))
    doc = doc.replace("{{CODE_OUT}}", html.escape(run_out, quote=False))
    doc = doc.replace("{{CODE_OBJ}}", highlight_cpp(obj_code))
    doc = doc.replace("{{CODE_OBJ_OUT}}", html.escape(obj_out, quote=False))
    doc = doc.replace("{{CODE_OBJ3}}", highlight_cpp(ch3_code))
    doc = doc.replace("{{CODE_OBJ3_OUT}}", html.escape(ch3_out, quote=False))
    doc = doc.replace("{{CODE_OBJ4}}", highlight_cpp(ch4_code))
    doc = doc.replace("{{CODE_OBJ4_OUT}}", html.escape(ch4_out, quote=False))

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
