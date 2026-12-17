#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build chapter1.html — a self-contained summary of Chapter 1 of
Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).

Embeds the chapter's figures (base64) and every code listing extracted from
the book PDF, plus a live-demo panel backed by demo_server.py /run.
"""
import base64
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ch1_content  # noqa: E402

BLOCKS = json.load(open(os.path.join(ROOT, "work/ch1/code_blocks.json")))

# ---------------------------------------------------------------- classification
OUTPUT_PATTERNS = [
    re.compile(r"^(warning|error)\b", re.I),
    re.compile(r"warning C\d+"),
    re.compile(r"is deprecated"),
    re.compile(r"^There are \d+ ways"),
    re.compile(r"^int:\nMax int value"),
    re.compile(r"Exception caught"),
    re.compile(r"^5\nException caught"),
    re.compile(r"not all control paths return a value"),
]

def is_output_block(text):
    for p in OUTPUT_PATTERNS:
        if p.search(text):
            return True
    return False

# ---------------------------------------------------------------- highlighting
KEYWORDS = set("""
alignas alignof and and_eq asm auto bitand bitor bool break case catch char char8_t char16_t
char32_t class compl concept const consteval constexpr constinit const_cast continue co_await
co_return co_yield decltype default delete do double dynamic_cast else enum explicit export extern
false float for friend goto if inline int long mutable namespace new noexcept not not_eq nullptr
operator or or_eq private protected public register reinterpret_cast requires return short signed
sizeof static static_assert static_cast struct switch template this thread_local throw true try
typedef typeid typename union unsigned using virtual void volatile wchar_t while xor xor_eq
import module export
""".split())

STDLIB = set("""
std string string_view vector array pair optional variant any expected span tuple map set multimap
multiset unordered_map unordered_set deque list forward_list stack queue priority_queue bitset
cout cin cerr clog endl print println format basic_string nullopt size_t byte numeric_limits
initializer_list logic_error invalid_argument runtime_error exception bad_optional_access
strong_ordering weak_ordering partial_ordering to_underlying as_const is_eq is_neq is_lt is_lteq
is_gt is_gteq push_back emplace_back has_value value_or move forward make_unique unique_ptr
shared_ptr weak_ptr make_shared string_view getline
""".split())

TOKEN_RE = re.compile(
    r"""
    (?P<comment>//[^\n]*|/\*.*?\*/)
  | (?P<string>"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')
  | (?P<preproc>\#\s*\w+)
  | (?P<word>[A-Za-z_]\w*)
  | (?P<number>\b(?:0[xXbB][0-9A-Fa-f']+|\d[\d'']*(?:\.\d*)?(?:[eE][+-]?\d+)?)(?:f|F|u8|u|U|l|L|ll|LL|uz|F16|F32|F64|F128|BF16|bf16)?\b)
  | (?P<op>[{}()\[\];,]|[+\-*/%=<>!&|^~?:.]+)
    """,
    re.S | re.X,
)

def highlight(code):
    out = []
    pos = 0
    for m in TOKEN_RE.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        kind = m.lastgroup
        txt = m.group(0)
        esc = html.escape(txt)
        if kind == "comment":
            out.append(f'<span class="c-com">{esc}</span>')
        elif kind == "string":
            out.append(f'<span class="c-str">{esc}</span>')
        elif kind == "preproc":
            out.append(f'<span class="c-pre">{esc}</span>')
        elif kind == "number":
            out.append(f'<span class="c-num">{esc}</span>')
        elif kind == "word":
            if txt in KEYWORDS:
                out.append(f'<span class="c-kw">{esc}</span>')
            elif txt in STDLIB:
                out.append(f'<span class="c-std">{esc}</span>')
            else:
                out.append(esc)
        else:
            out.append(esc)
        pos = m.end()
    out.append(html.escape(code[pos:]))
    return "".join(out)

# ---------------------------------------------------------------- data
def figure_uri(path):
    with open(os.path.join(ROOT, path), "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return "data:image/png;base64," + b64

def load_demos():
    demos = []
    meta = [
        ("01_hello", "Hello, World!", "The chapter's first program (p. 5-6)."),
        ("02_operators", "Operators & precedence", "The \u201cfigure out the output\u201d program plus both parenthesizations (p. 20)."),
        ("03_optional", "std::optional", "getData() returning a value or nothing (p. 40-41)."),
        ("04_separate_odds_evens", "separateOddsAndEvens()", "The final vector + result-struct version (p. 68-69)."),
        ("05_employee_records", "Employee Records System", "The full chapter capstone: Employee + Database + menu UI (p. 76-85). Try it with the sample input!"),
    ]
    for name, title, desc in meta:
        src = open(os.path.join(ROOT, "demo", name + ".cpp")).read()
        out_path = os.path.join(ROOT, "work/bin", "out_" + name.split("_")[0] + ".txt")
        out = open(out_path).read() if os.path.exists(out_path) else ""
        stdin = ""
        if name == "05_employee_records":
            stdin = "1\nJohn\nDoe\n1\nJane\nSmith\n3\n1000\n5000\n2\n1002\n4\n5\n6\n0\n"
        demos.append({"id": name, "title": title, "desc": desc, "source": src,
                      "expected": out, "stdin": stdin})
    return demos

DEMO_INPUT_HINT = {
    "05_employee_records":
        "1\nJohn\nDoe\n1\nJane\nSmith\n3\n1000\n5000\n2\n1002\n4\n5\n6\n0\n",
}

# ---------------------------------------------------------------- html pieces
def render_code_block(b, page):
    if is_output_block(b["text"]):
        kind, label = "out", f"Program output &middot; book p.&nbsp;{page}"
    else:
        kind, label = "code", f"C++ code &middot; book p.&nbsp;{page}"
    body = highlight(b["text"])
    return (
        f'<figure class="listing {kind}">'
        f'<figcaption><span class="tag">{label}</span>'
        f'<button class="copy" type="button">Copy</button></figcaption>'
        f'<pre><code>{body}</code></pre></figure>'
    )

def render_callouts(callouts):
    return "".join(
        f'<div class="callout {k.lower()}"><span class="kind">{k}</span><div>{h}</div></div>'
        for k, h in callouts
    )

def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return "sec-" + (s or "x")

def build():
    # group code blocks by section title, preserving book order
    by_section = {}
    for b in BLOCKS:
        by_section.setdefault(b["section"], []).append(b)

    used = set()
    toc = []
    content = []
    counter = {}

    # chapter intro block
    content.append(f'<section class="intro">{ch1_content.INTRO}</section>')

    for level, title, summary, callouts in ch1_content.SECTIONS:
        sid = slugify(title)
        counter[sid] = counter.get(sid, 0) + 1
        if counter[sid] > 1:
            sid += f"-{counter[sid]}"
        blocks = by_section.get(title, [])
        used.add(title)
        figs = ch1_content.FIGURES.get(title, [])
        parts = [f'<section id="{sid}" class="sec lv{level}">']
        parts.append(f'<h{level+1} class="sec-title">{html.escape(title)}</h{level+1}>')
        parts.append(f'<div class="summary">{summary}</div>')
        parts.append(render_callouts(callouts))
        for fpath, cap in figs:
            parts.append(
                f'<figure class="bookfig"><img src="{figure_uri(fpath)}" alt="{html.escape(cap)}" loading="lazy">'
                f'<figcaption>{html.escape(cap)} <span class="credit">(from the book)</span></figcaption></figure>'
            )
        for b in blocks:
            parts.append(render_code_block(b, b["page"]))
        parts.append("</section>")
        content.append("".join(parts))
        if level <= 4:
            toc.append((level, title, sid))

    unknown = set(by_section) - used
    if unknown:
        print("WARNING: code blocks in unknown sections:", unknown)

    toc_html = []
    for level, title, sid in toc:
        toc_html.append(f'<a class="lv{level}" href="#{sid}">{html.escape(title)}</a>')

    demos = load_demos()
    demos_json = json.dumps(demos).replace("</", "<\\/")

    html_doc = TEMPLATE
    html_doc = html_doc.replace("__TOC__", "\n".join(toc_html))
    html_doc = html_doc.replace("__CONTENT__", "\n".join(content))
    html_doc = html_doc.replace("__DEMOS_JSON__", demos_json)
    html_doc = html_doc.replace("__BLOCKCOUNT__", str(len(BLOCKS)))
    out_path = os.path.join(ROOT, "chapter1.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print("wrote", out_path, os.path.getsize(out_path) // 1024, "KB")

# ---------------------------------------------------------------- template
TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Professional C++ (6e) — Chapter 1 Summary: A Crash Course in C++ and the Standard Library</title>
<style>
:root{
  --bg:#f6f7fb; --panel:#ffffff; --ink:#1c2333; --muted:#5b6472; --line:#e4e7ee;
  --accent:#1d4ed8; --accent2:#0e7490; --code-bg:#101827; --code-ink:#e6edf7;
  --com:#93a1b5; --str:#9ae6a0; --num:#f6c177; --pre:#c4b5fd; --kw:#7cc7ff; --std:#f39bc4;
  --warn-bg:#fff7e6; --warn-line:#f0b429; --note-bg:#eef4ff; --note-line:#5b8def;
  --tip-bg:#e9f9ef; --tip-line:#3fae62; --out-bg:#0b1220;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font:16px/1.65 "Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.layout{display:flex;min-height:100vh}
/* sidebar */
.sidebar{width:300px;flex:0 0 300px;position:sticky;top:0;height:100vh;overflow-y:auto;
  background:#111a2e;color:#c9d4e8;padding:22px 16px 40px}
.sidebar h2{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#8fa3c4;margin:18px 0 8px}
.sidebar .brand{font-size:17px;font-weight:700;color:#fff;line-height:1.35}
.sidebar .brand small{display:block;font-weight:400;color:#9db1cf;font-size:12px;margin-top:6px}
.sidebar a{display:block;color:#c9d4e8;padding:5px 10px;border-radius:7px;font-size:13.5px;line-height:1.4}
.sidebar a:hover{background:#1d2b47;text-decoration:none;color:#fff}
.sidebar a.lv3{font-weight:700;margin-top:10px;color:#fff}
.sidebar a.lv4{padding-left:22px;color:#aebbd4}
.sidebar a.active{background:#24406e;color:#fff}
.sidebar .demo-link{margin-top:18px;display:block;background:#1d4ed8;color:#fff;text-align:center;
  padding:10px;border-radius:9px;font-weight:600}
/* main */
.main{flex:1;min-width:0;padding:0 44px 90px}
.hero{margin:26px 0 10px;background:linear-gradient(135deg,#16233f,#1d3a6e 55%,#0e7490);
  color:#fff;border-radius:18px;padding:34px 38px;box-shadow:0 16px 40px rgba(23,43,90,.25)}
.hero .kicker{font-size:12.5px;letter-spacing:.18em;text-transform:uppercase;opacity:.85}
.hero h1{margin:10px 0 6px;font:700 30px/1.25 Georgia,"Times New Roman",serif}
.hero .subtitle{font-size:17px;opacity:.92}
.hero .meta{margin-top:16px;display:flex;flex-wrap:wrap;gap:10px}
.hero .chip{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);
  border-radius:999px;padding:5px 13px;font-size:12.5px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:22px 26px;
  margin:22px 0;box-shadow:0 3px 14px rgba(24,39,75,.05)}
.intro p{margin:.7em 0}
.chapter-bullets{columns:2;gap:26px;margin:.6em 0 .2em;padding-left:1.1em}
.chapter-bullets li{margin:.35em 0;break-inside:avoid}
section.sec{margin:30px 0 10px;scroll-margin-top:18px}
.sec-title{font:700 24px/1.3 Georgia,"Times New Roman",serif;margin:26px 0 10px;
  padding-bottom:8px;border-bottom:2px solid var(--line)}
.lv4 .sec-title{font-size:20px;color:#22304d}
.lv5 .sec-title{font-size:17px;font-family:inherit;color:#31415f;border-bottom:1px dashed var(--line)}
.summary{color:#28324a}
.summary code{background:#eef1f7;border:1px solid #dde3ee;border-radius:5px;padding:.08em .38em;
  font:13.5px/1.5 "Cascadia Code","JetBrains Mono",Consolas,monospace;color:#0f3d8c}
/* callouts */
.callout{display:flex;gap:12px;border-radius:10px;padding:12px 16px;margin:14px 0;font-size:14.8px;
  border:1px solid var(--line);border-left-width:5px}
.callout .kind{font-size:11px;font-weight:800;letter-spacing:.1em;padding:3px 8px;height:fit-content;
  border-radius:5px;color:#fff;flex:0 0 auto}
.callout.note{background:var(--note-bg);border-left-color:var(--note-line)}
.callout.note .kind{background:var(--note-line)}
.callout.warning{background:var(--warn-bg);border-left-color:var(--warn-line)}
.callout.warning .kind{background:#c98a08}
.callout.tip{background:var(--tip-bg);border-left-color:var(--tip-line)}
.callout.tip .kind{background:var(--tip-line)}
.callout code{background:rgba(255,255,255,.65);border-radius:4px;padding:.05em .35em;font-size:13px}
/* code listings */
.listing{margin:16px 0;border-radius:11px;overflow:hidden;background:var(--code-bg);
  box-shadow:0 6px 18px rgba(15,23,42,.18)}
.listing figcaption{display:flex;justify-content:space-between;align-items:center;
  background:#1b2740;color:#9fb2d4;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;
  padding:7px 14px}
.listing.out figcaption{background:#232f27;color:#a7d8b2}
.listing pre{margin:0;padding:15px 18px;overflow-x:auto}
.listing code{font:13px/1.62 "Cascadia Code","JetBrains Mono",Consolas,"Courier New",monospace;
  color:var(--code-ink);white-space:pre}
.listing.out{background:var(--out-bg)}
.listing.out code{color:#b9f6c5}
.copy{background:#2c3e63;color:#cfe0ff;border:0;border-radius:6px;padding:3px 10px;font-size:11px;
  cursor:pointer;letter-spacing:.04em}
.copy:hover{background:#3b5288}
.c-com{color:var(--com);font-style:italic}
.c-str{color:var(--str)}
.c-num{color:var(--num)}
.c-pre{color:var(--pre)}
.c-kw{color:var(--kw);font-weight:600}
.c-std{color:var(--std)}
/* figures */
.bookfig{margin:22px auto;text-align:center;max-width:640px}
.bookfig img{max-width:100%;border:1px solid var(--line);border-radius:10px;background:#fff;
  padding:8px;box-shadow:0 8px 22px rgba(24,39,75,.08)}
.bookfig figcaption{font-size:13.5px;color:var(--muted);margin-top:8px}
.credit{opacity:.75;font-style:italic}
ol.exercises li{margin:.55em 0}
/* live demo */
#live-demo{scroll-margin-top:18px}
.demo-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media (max-width:1080px){.demo-grid{grid-template-columns:1fr}}
.demo-row{margin:12px 0}
.demo-row label{display:block;font-size:12px;font-weight:700;letter-spacing:.08em;
  text-transform:uppercase;color:var(--muted);margin-bottom:6px}
select,textarea{width:100%;border:1px solid var(--line);border-radius:9px;padding:10px 12px;
  font:13px/1.55 "Cascadia Code","JetBrains Mono",Consolas,monospace;color:var(--ink);background:#fbfcfe}
textarea{resize:vertical}
#demo-code{min-height:320px}
#demo-stdin{min-height:74px}
.runbar{display:flex;align-items:center;gap:12px;margin:8px 0}
.btn{background:var(--accent);color:#fff;border:0;border-radius:9px;padding:10px 22px;
  font-size:15px;font-weight:650;cursor:pointer;box-shadow:0 6px 16px rgba(29,78,216,.3)}
.btn:hover{background:#1e40af}
.btn:disabled{opacity:.55;cursor:wait}
.hint{font-size:12.5px;color:var(--muted)}
#demo-out{background:var(--out-bg);color:#b9f6c5;border-radius:11px;padding:14px 16px;
  font:12.8px/1.6 "Cascadia Code","JetBrains Mono",Consolas,monospace;white-space:pre-wrap;
  min-height:150px;max-height:430px;overflow:auto;border:1px solid #24324f}
#demo-out .err{color:#ff9d9d}
#demo-out .meta{color:#8fa6cc}
.demo-note{font-size:14px;background:#f2f6ff;border:1px solid #d7e2fb;border-radius:10px;
  padding:12px 16px;margin:14px 0}
.verified{margin-top:10px}
.verified summary{cursor:pointer;font-size:13px;color:var(--muted)}
.verified pre{background:#0b1220;color:#b9f6c5;border-radius:9px;padding:12px 14px;overflow:auto;
  font:12.2px/1.55 "Cascadia Code",Consolas,monospace;max-height:300px}
footer{text-align:center;color:var(--muted);font-size:13px;margin-top:60px}
@media (max-width:920px){
  .layout{flex-direction:column}
  .sidebar{position:relative;width:100%;flex:none;height:auto;max-height:340px}
  .main{padding:0 18px 60px}
  .hero{padding:24px 22px}
  .hero h1{font-size:23px}
  .chapter-bullets{columns:1}
}
</style>
</head>
<body>
<div class="layout">
  <nav class="sidebar" id="toc">
    <div class="brand">Professional C++, 6th Edition
      <small>Marc Gregoire &middot; Wiley 2024</small></div>
    <a class="demo-link" href="#live-demo">&#9654;&#65039; Live demo &mdash; run the code</a>
    <h2>Chapter 1 Summary</h2>
    __TOC__
    <h2>Enjoy!</h2>
    <a href="#live-demo" class="lv4">Run examples with real g++</a>
    <a href="#sec-summary" class="lv4">Book summary</a>
    <a href="#sec-exercises" class="lv4">Exercises</a>
  </nav>
  <main class="main">
    <header class="hero">
      <div class="kicker">Chapter 1 &middot; Summary &amp; annotated code</div>
      <h1>A Crash Course in C++ and the Standard Library</h1>
      <div class="subtitle">Everything from &ldquo;Hello, World&rdquo; to the complete Employee Records System &mdash;
        with the book&rsquo;s own figures and code listings embedded on this page.</div>
      <div class="meta">
        <span class="chip">&#128218; Professional C++ (6th Edition)</span>
        <span class="chip">&#9998;&#65039; Marc Gregoire</span>
        <span class="chip">&#128196; Book pages 55&ndash;138</span>
        <span class="chip">&#9889; C++23 (with pre-C++23 fallbacks)</span>
        <span class="chip">&#128200; __BLOCKCOUNT__ code &amp; output panels embedded</span>
      </div>
    </header>
    __CONTENT__

    <section id="live-demo" class="card">
      <h2 class="sec-title">&#9654;&#65039; Live Demo &mdash; Compile &amp; Run Real C++</h2>
      <div class="demo-note">
        This demo server compiles your code with <strong>real g++ (GCC 12)</strong> in the sandbox and shows
        actual program output. The book&rsquo;s listings use C++23 modules (<code>import std;</code>) and
        <code>std::println()</code>; on this GCC&nbsp;12 toolchain the runnable versions use exactly the
        fallback the book describes for older compilers: <code>#include</code> headers + I/O streams
        (see <a href="#sec-i-o-streams">I/O Streams</a>). Edit the code below and press
        <strong>Run</strong> (or Ctrl+Enter).
      </div>
      <div class="demo-grid">
        <div>
          <div class="demo-row">
            <label for="demo-select">Example from the chapter</label>
            <select id="demo-select"></select>
          </div>
          <div class="demo-row">
            <label for="demo-code">C++ source (editable)</label>
            <textarea id="demo-code" spellcheck="false"></textarea>
          </div>
          <div class="demo-row">
            <label for="demo-stdin">Standard input (piped to the program)</label>
            <textarea id="demo-stdin" spellcheck="false" placeholder="optional input, e.g. menu choices for the Employee Records System"></textarea>
          </div>
          <div class="runbar">
            <button class="btn" id="demo-run">Run &#9654;</button>
            <span class="hint">g++ -std=c++20 &middot; 5&nbsp;s timeout &middot; output capped at 32&nbsp;KB</span>
          </div>
        </div>
        <div>
          <div class="demo-row">
            <label>Console output</label>
            <div id="demo-out"><span class="meta">Press Run to compile and execute the selected example.</span></div>
          </div>
          <details class="verified">
            <summary>Verified output from the sandbox (captured when this page was built)</summary>
            <pre id="demo-expected"></pre>
          </details>
        </div>
      </div>
    </section>

    <footer>
      Summary, embedded figures &amp; code extracted from <em>Professional C++</em>, 6th Edition
      (Marc Gregoire, Wiley 2024), Chapter 1 &mdash; for study purposes.
      Built from the PDF in this repository.
    </footer>
  </main>
</div>
<script type="application/json" id="demo-data">__DEMOS_JSON__</script>
<script>
// ---------- TOC highlighting ----------
const tocLinks = [...document.querySelectorAll('.sidebar a[href^="#sec-"]')];
const byId = new Map(tocLinks.map(a => [a.getAttribute('href').slice(1), a]));
const obs = new IntersectionObserver(entries => {
  for (const e of entries) {
    if (e.isIntersecting) {
      tocLinks.forEach(a => a.classList.remove('active'));
      const link = byId.get(e.target.id);
      if (link) { link.classList.add('active'); link.scrollIntoView({block:'nearest'}); }
    }
  }
}, {rootMargin:'-15% 0px -75% 0px'});
document.querySelectorAll('section[id]').forEach(s => obs.observe(s));

// ---------- copy buttons ----------
document.querySelectorAll('.copy').forEach(btn => {
  btn.addEventListener('click', () => {
    const code = btn.closest('figure').querySelector('code').innerText;
    navigator.clipboard.writeText(code).then(() => {
      btn.textContent = 'Copied!';
      setTimeout(() => btn.textContent = 'Copy', 1200);
    });
  });
});

// ---------- live demo ----------
const DEMOS = JSON.parse(document.getElementById('demo-data').textContent);
const sel = document.getElementById('demo-select');
const codeTa = document.getElementById('demo-code');
const stdinTa = document.getElementById('demo-stdin');
const outEl = document.getElementById('demo-out');
const expEl = document.getElementById('demo-expected');
const runBtn = document.getElementById('demo-run');

for (const d of DEMOS) {
  const o = document.createElement('option');
  o.value = d.id; o.textContent = d.title + ' — ' + d.desc;
  sel.appendChild(o);
}
function loadDemo(id) {
  const d = DEMOS.find(x => x.id === id) || DEMOS[0];
  codeTa.value = d.source;
  stdinTa.value = d.stdin || '';
  expEl.textContent = d.expected || '(no capture)';
}
sel.addEventListener('change', () => loadDemo(sel.value));
loadDemo(DEMOS[0].id);

async function runDemo() {
  runBtn.disabled = true;
  outEl.innerHTML = '<span class="meta">Compiling with g++ ...</span>';
  try {
    const res = await fetch('/run', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({source: codeTa.value, stdin: stdinTa.value})
    });
    const j = await res.json();
    let htmlStr = '';
    if (j.compile_stderr) htmlStr += '<span class="err">Compiler messages:\n' + esc(j.compile_stderr) + '\n</span>';
    if (j.stdout) htmlStr += esc(j.stdout);
    if (j.stderr) htmlStr += '<span class="err">' + esc(j.stderr) + '</span>';
    htmlStr += '<span class="meta">\n--- exit code: ' + j.exit_code + ' (compile ' + (j.compiled ? 'OK' : 'FAILED') + ') ---</span>';
    outEl.innerHTML = htmlStr || '<span class="meta">(no output)</span>';
  } catch (err) {
    outEl.innerHTML = '<span class="err">Request failed: ' + esc(String(err)) + '</span>';
  } finally {
    runBtn.disabled = false;
  }
}
function esc(s){ return s.replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }
runBtn.addEventListener('click', runDemo);
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') runDemo();
});
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
