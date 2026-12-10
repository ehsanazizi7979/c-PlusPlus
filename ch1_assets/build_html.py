#!/usr/bin/env python3
"""Generates chapter1-summary.html — a self-contained summary of Chapter 1
("A Brief Introduction to C++) of C++ High Performance, Second Edition
(Andrist & Sehr, Packt 2020), with the chapter's figures embedded as base64
PNGs and all of its code listings inline.
"""
import base64
import html as htmlmod
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "chapter1-summary.html")


# ---------------------------------------------------------------- helpers ---
def data_uri(name: str) -> str:
    with open(os.path.join(HERE, name), "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode()


def esc(s: str) -> str:
    return htmlmod.escape(s, quote=False)


KEYWORDS = re.compile(
    r"\b(class|struct|public|private|protected|const|constexpr|static|auto|"
    r"int|float|double|void|return|for|while|if|else|new|delete|sizeof|"
    r"typename|template|true|false|nullptr|this|using|namespace|override|"
    r"noexcept|operator|virtual|inline|long|unsigned|char|bool|break|"
    r"continue|switch|case|do|goto|enum|typedef|final|package|import|"
    r"implements|extends|throws)\b"
)


def highlight(code: str) -> str:
    """Tiny C/C++/Java highlighter: comments + keywords + #directives."""
    out = []
    for line in code.split("\n"):
        # find // outside of string literals
        idx, in_str, i = None, False, 0
        while i < len(line):
            c = line[i]
            if c == '"' and (i == 0 or line[i - 1] != "\\"):
                in_str = not in_str
            elif c == "/" and not in_str and line[i + 1 : i + 2] == "/":
                idx = i
                break
            i += 1
        if idx is None:
            code_part, cmt = line, None
        else:
            code_part, cmt = line[:idx], line[idx:]
        body = esc(code_part)
        if code_part.lstrip().startswith("#"):
            body = '<span class="pp">%s</span>' % body
        else:
            body = KEYWORDS.sub(r'<span class="kw">\1</span>', body)
        if cmt is not None:
            body += '<span class="cmt">%s</span>' % esc(cmt)
        out.append(body)
    return "\n".join(out)


def block(lang: str, code: str) -> str:
    return (
        '<div class="code"><div class="code-bar">%s</div><pre><code>%s</code></pre></div>'
        % (esc(lang), highlight(code.rstrip("\n")))
    )


def duo(lang_a: str, code_a: str, lang_b: str, code_b: str) -> str:
    return (
        '<div class="duo">%s%s</div>'
        % (block(lang_a, code_a), block(lang_b, code_b))
    )


# ------------------------------------------------------------ book content ---
C_HAMLET = r"""// C version
struct string_elem_t { const char* str_; string_elem_t* next_; };
int num_hamlet(string_elem_t* books) {
  const char* hamlet = "Hamlet";
  int n = 0;
  string_elem_t* b;
  for (b = books; b != 0; b = b->next_)
    if (strcmp(b->str_, hamlet) == 0)
      ++n;
  return n;
}"""

CPP_HAMLET = r"""// C++ version
int num_hamlet(const std::forward_list<std::string>& books) {
  return std::count(books.begin(), books.end(), "Hamlet");
}"""

CAR_CPP = r"""class Car {
public:
  Car(int doors)
      : doors_(doors) {}
private:
  int doors_{};
};
auto some_func() {
  auto num_doors = 2;
  auto car1 = Car{num_doors};
  auto car2 = Car{num_doors};
  // ...
}"""

CAR_JAVA = r"""class Car {
  public Car(int doors) {
    doors_ = doors;
  }
  private int doors_;
  static void some_func() {
    int numDoors = 2;
    Car car1 = new Car(numDoors);
    Car car2 = new Car(numDoors);
    // ...
  }
}"""

CARS_CPP = r"""auto n = 4;
auto cars = std::vector<Car>{};
cars.reserve(n);
for (auto i=0; i<n;++i) {
   cars.push_back(Car{2});
}"""

CARS_JAVA = r"""int n = 4;
ArrayList<Car> cars =
  new ArrayList<Car>();
for (int i=0; i<n; i++) {
  cars.addElement(new Car(2));
}"""

BAGEL_CPP = r"""// C++
class Bagel {
public:
  Bagel(std::set<std::string> ts) : toppings_(std::move(ts)) {}
private:
  std::set<std::string> toppings_;
};"""

BAGEL_JAVA = r"""// Java
class Bagel {
  public Bagel(ArrayList<String> ts) { toppings_ = ts; }
  private ArrayList<String> toppings_;
}"""

BAGEL_SHARE_CPP = r"""// Note how the bagels do
// not share toppings:
auto t = std::set<std::string>{};
t.insert("salt");
auto a = Bagel{t};
// 'a' is not affected
// when adding pepper
t.insert("pepper");
// 'a' will have salt
// 'b' will have salt & pepper
auto b = Bagel{t};
// No bagel is affected
t.insert("oregano");"""

BAGEL_SHARE_JAVA = r"""// Note how both the bagels
// share toppings:
TreeSet<String> t =
  new TreeSet<String>();
t.add("salt");
Bagel a = new Bagel(t);
// Now 'a' will subtly
// also have pepper
t.add("pepper");
// 'a' and 'b' share the
// toppings in 't'
Bagel b = new Bagel(t);
// Both bagels are affected
toppings.add("oregano");"""

PERSON = r"""class Person {
public:
  auto age() const { return age_; }
  auto set_age(int age) { age_ = age; }
private:
  int age_{};
};"""

TEAM = r"""class Team {
public:
  auto& leader() const { return leader_; }
  auto& leader() { return leader_; }
private:
  Person leader_{};
};"""

NONMUTATING = r"""void nonmutating_func(const std::vector<Team>& teams) {
  auto tot_age = 0;

  // Compiles, both leader() and age() are declared const
  for (const auto& team : teams)
    tot_age += team.leader().age();

  // Will not compile, set_age() requires a mutable object
  for (auto& team : teams)
    team.leader().set_age(20);
}"""

MUTATING = r"""void mutating_func(std::vector<Team>& teams) {
  auto tot_age = 0;

  // Compiles, const functions can be called on mutable objects
  for (const auto& team : teams)
    tot_age += team.leader().age();
  // Compiles, teams is a mutable variable
  for (auto& team : teams)
    team.leader().set_age(20);
}"""

VOL1_JAVA = r"""// Java
float getVolume1(Sphere s) {
  float cube = Math.pow(s.radius(), 3);
  return (Math.PI * 4 / 3) * cube;
}"""

VOL2_JAVA = r"""// Java
float getVolume2(Sphere s) {
  float rad = s == null ? 0.0f : s.radius();
  float cube = Math.pow(rad, 3);
  return (Math.PI * 4 / 3) * cube;
}"""

VOL1_CPP = r"""// C++ arguments passed as references indicates that null values are not allowed:
auto get_volume1(const Sphere& s) {
  auto cube = std::pow(s.radius(), 3.f);
  auto pi = 3.14f;
  return (pi * 4.f / 3.f) * cube;
}"""

VOL2_CPP = r"""// C++ arguments passed as pointers indicates that null values are being handled:
auto get_volume2(const Sphere* s) {
  auto rad = s ? s->radius() : 0.f;
  auto cube = std::pow(rad, 3);
  auto pi = 3.14f;
  return (pi * 4.f / 3.f) * cube;
}"""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS = {
    "hamlet": {
        "label": "Zero-cost abstractions",
        "expect": "run",
        "note": "The book's “How many copies of Hamlet?” example (p. 3): std::count + "
                "std::forward_list replace the hand-crafted linked list, for-loop and "
                "strcmp() — yet both versions translate to roughly the same machine code.",
        "code": r"""#include <forward_list>
#include <string>
#include <algorithm>
#include <iostream>

// Book, p.3 - the C++ version of num_hamlet()
int num_hamlet(const std::forward_list<std::string>& books) {
  return std::count(books.begin(), books.end(), "Hamlet");
}

int main() {
  std::forward_list<std::string> books{
      "Hamlet", "Othello", "Hamlet", "Macbeth", "Hamlet"};
  std::cout << "copies of Hamlet: "
            << num_hamlet(books) << "\n";
}""",
    },
    "stack": {
        "label": "Stack vs heap (p. 7)",
        "expect": "run",
        "note": "Book p. 7: in C++, num_doors, car1 and car2 all sit next to each "
                "other on the stack — no heap allocation at all (Java would put the "
                "two Car objects on the heap).",
        "code": r"""#include <iostream>

// Book, p.7 - C++ places everything on the stack
class Car {
public:
  Car(int doors)
      : doors_(doors) {}
private:
  int doors_{};
};

auto some_func() {
  auto num_doors = 2;
  auto car1 = Car{num_doors};
  auto car2 = Car{num_doors};
  std::cout << "&num_doors = " << &num_doors << "\n"
            << "&car1       = " << &car1 << "\n"
            << "&car2       = " << &car2 << "\n"
            << "gap car1->car2 = "
            << (reinterpret_cast<const char*>(&car2) -
                reinterpret_cast<const char*>(&car1))
            << " bytes (sizeof(Car) = " << sizeof(Car) << ")\n";
}

int main() { some_func(); }""",
    },
    "vector": {
        "label": "Contiguous vs scattered (p. 8)",
        "expect": "run",
        "note": "Book p. 8: vector<Car> stores the actual objects in one contiguous "
                "block (iteration touches nearby memory — fast), while separately "
                "allocated objects scatter across the heap, as in Java's ArrayList.",
        "code": r"""#include <vector>
#include <iostream>

// Book, p.8 - how an array of Car objects is placed in memory
class Car {
public:
  Car(int doors) : doors_(doors) {}
private:
  int doors_{};
};

int main() {
  auto n = 4;
  auto cars = std::vector<Car>{};
  cars.reserve(n);
  for (auto i = 0; i < n; ++i)
    cars.push_back(Car{2});

  std::cout << "std::vector<Car> - one contiguous block:\n";
  for (auto i = 0; i < n; ++i)
    std::cout << "  &cars[" << i << "] = " << &cars[i] << "\n";
  std::cout << "  span = "
            << (reinterpret_cast<const char*>(&cars[3]) -
                reinterpret_cast<const char*>(&cars[0]))
            << " bytes == 3 * sizeof(Car)\n";

  std::cout << "individually new'ed Cars - scattered:\n";
  for (auto i = 0; i < n; ++i) {
    Car* p = new Car{2};
    std::cout << "  " << p << "\n";
    delete p;
  }
}""",
    },
    "bagel": {
        "label": "Value semantics (pp. 9–10)",
        "expect": "run",
        "note": "Book pp. 9–10: value semantics — each Bagel owns its own copy of "
                "the toppings, so later inserts into t cannot silently change a. "
                "In Java both bagels would share the same list.",
        "code": r"""#include <set>
#include <string>
#include <iostream>

// Book, p.9-10 - value semantics: bagels do NOT share toppings
class Bagel {
public:
  Bagel(std::set<std::string> ts)
      : toppings_(std::move(ts)) {}
  const std::set<std::string>& toppings() const {
    return toppings_;
  }
private:
  std::set<std::string> toppings_;
};

void print(const char* name, const Bagel& b) {
  std::cout << name << ": ";
  for (auto& t : b.toppings()) std::cout << t << " ";
  std::cout << "\n";
}

int main() {
  auto t = std::set<std::string>{};
  t.insert("salt");
  auto a = Bagel{t};
  // 'a' is not affected when adding pepper
  t.insert("pepper");
  auto b = Bagel{t};
  // No bagel is affected
  t.insert("oregano");

  print("a (expect: salt only)", a);
  print("b (expect: salt & pepper)", b);
}""",
    },
    "const": {
        "label": "Const correctness (pp. 11–12)",
        "expect": "error",
        "note": "Book pp. 11–12: EXPECTED compile error — calling set_age() on a "
                "const Team is rejected by the compiler, exactly as the chapter "
                "describes. Const correctness makes classes hard to misuse.",
        "code": r"""#include <vector>

// Book, p.11-12 - const correctness
class Person {
public:
  auto age() const { return age_; }
  auto set_age(int age) { age_ = age; }
private:
  int age_{};
};

class Team {
public:
  auto& leader() const { return leader_; }
  auto& leader() { return leader_; }
private:
  Person leader_{};
};

void nonmutating_func(const std::vector<Team>& teams) {
  auto tot_age = 0;
  // Compiles, both leader() and age() are declared const
  for (const auto& team : teams)
    tot_age += team.leader().age();
  // Will not compile, set_age() requires a mutable object
  for (auto& team : teams)
    team.leader().set_age(20);
}

int main() {
  std::vector<Team> teams(2);
  nonmutating_func(teams);
}""",
    },
    "raii": {
        "label": "Deterministic destruction (p. 13)",
        "expect": "run",
        "note": "Book p. 13: destruction happens at a known point (end of scope), "
                "in reverse declaration order — the basis for RAII, exception "
                "safety and the predictability performance-critical code needs.",
        "code": r"""#include <iostream>

// Book, p.13 - deterministic destruction: we know exactly
// when every object dies (no garbage collector in charge)
struct Resource {
  Resource(const char* n) : name_(n) {
    std::cout << "  acquire " << name_ << "\n";
  }
  ~Resource() {
    std::cout << "  release " << name_ << "\n";
  }
  const char* name_;
};

void handle_request() {
  Resource file{"file handle"};
  Resource lock{"mutex lock"};
  std::cout << "  (working...)\n";
}   // both released here, in reverse order

int main() {
  std::cout << "enter scope\n";
  handle_request();
  std::cout << "back in main - nothing left to clean up,\n"
            << "no GC pause, fully predictable\n";
}""",
    },
}

# ------------------------------------------------------------------ styles ---
CSS = r"""
:root{
  --bg:#f6f7f9; --panel:#ffffff; --ink:#1c2430; --muted:#5b6675;
  --accent:#0b7285; --accent-2:#e8590c; --line:#e3e7ec;
  --code-bg:#111823; --code-ink:#dce4ee; --kw:#7fd1c1; --cmt:#8a94a6;
  --pp:#f7b731; --chip:#eef4f6;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font:16px/1.65 "Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;
}
.wrap{max-width:960px; margin:0 auto; padding:0 22px 80px}
header.hero{
  background:linear-gradient(135deg,#0b3c49 0%,#0b7285 55%,#107b8c 100%);
  color:#eaf6f8; padding:46px 0 38px; border-bottom:4px solid #083038;
}
.hero .wrap{padding-bottom:0}
.hero .kicker{font-size:13px; letter-spacing:.16em; text-transform:uppercase; opacity:.85}
.hero h1{margin:.35em 0 .15em; font-size:34px; line-height:1.2}
.hero h1 small{display:block; font-size:19px; font-weight:600; opacity:.92; margin-top:6px}
.hero p.meta{margin:.6em 0 0; opacity:.9; font-size:14.5px}
.toc{
  display:flex; flex-wrap:wrap; gap:8px; margin-top:22px;
}
.toc a{
  background:rgba(255,255,255,.13); color:#eaf6f8; text-decoration:none;
  padding:5px 11px; border-radius:999px; font-size:13.5px;
  border:1px solid rgba(255,255,255,.22);
}
.toc a:hover{background:rgba(255,255,255,.25)}
section{
  background:var(--panel); border:1px solid var(--line); border-radius:14px;
  padding:26px 30px; margin-top:26px; box-shadow:0 1px 2px rgba(16,24,40,.04);
}
section h2{margin:.1em 0 .5em; font-size:24px; color:#0b3c49}
section h3{margin:1.6em 0 .5em; font-size:18.5px; color:#0b7285}
section h4{margin:1.3em 0 .4em; font-size:16.5px}
p{margin:.65em 0}
ul,ol{padding-left:1.35em}
li{margin:.3em 0}
strong{color:#0e2f3a}
em.term{font-style:normal; background:var(--chip); padding:1px 6px; border-radius:6px;
  color:#0b7285; font-weight:600}
blockquote{
  margin:1em 0; padding:14px 18px; background:#fdf3e7;
  border-left:4px solid var(--accent-2); border-radius:0 10px 10px 0;
  font-size:15.5px;
}
blockquote p{margin:.35em 0}
.callout{
  margin:1em 0; padding:13px 17px; background:#ecf7f6;
  border:1px solid #cdeae7; border-radius:10px; font-size:15.3px;
}
.callout.warn{background:#fff4e6; border-color:#ffe0b8}
.callout b{color:#0b7285}
.callout.warn b{color:#c2410c}
.code{
  margin:14px 0; border-radius:10px; overflow:hidden;
  background:var(--code-bg); border:1px solid #0a0f16;
}
.code-bar{
  background:#1a2331; color:#9fb0c5; font-size:12px; letter-spacing:.12em;
  text-transform:uppercase; padding:7px 14px; border-bottom:1px solid #0a0f16;
}
.code pre{margin:0; padding:15px 17px; overflow-x:auto}
.code code{
  font:13.5px/1.6 "SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace;
  color:var(--code-ink); white-space:pre;
}
.kw{color:var(--kw); font-weight:600}
.cmt{color:var(--cmt); font-style:italic}
.pp{color:var(--pp)}
.duo{display:grid; grid-template-columns:1fr 1fr; gap:14px}
.duo .code{margin:10px 0}
@media (max-width:760px){.duo{grid-template-columns:1fr}}
.figs{display:grid; grid-template-columns:1fr 1fr; gap:16px; margin:16px 0 6px}
figure.fig{
  margin:0; background:#fbfcfd; border:1px solid var(--line);
  border-radius:10px; padding:12px; text-align:center;
}
figure.fig img{max-width:100%; height:auto; image-rendering:auto}
figure.fig figcaption{font-size:13.5px; color:var(--muted); margin-top:8px}
@media (max-width:760px){.figs{grid-template-columns:1fr}}
.pill{
  display:inline-block; background:var(--chip); color:#0b7285;
  border:1px solid #d3e6ea; border-radius:999px; padding:2px 10px;
  font-size:13px; font-weight:600; margin:2px 4px 2px 0;
}
table.btable{
  border-collapse:collapse; margin:14px 0; width:100%;
  background:#fbfcfd; font-size:14.5px;
}
table.btable caption{
  caption-side:bottom; font-size:13.5px; color:var(--muted);
  padding-top:8px; text-align:left;
}
table.btable th, table.btable td{
  border:1px solid var(--line); padding:7px 12px; text-align:left;
}
table.btable th{background:#eef4f6; color:#0b3c49; font-weight:700}
table.btable tr:nth-child(even) td{background:#f4f7f9}
blockquote.quote{
  margin:1em 0; padding:16px 20px; background:#eef4f6;
  border-left:4px solid #0b7285; border-radius:0 10px 10px 0;
  font-size:16px; font-style:italic;
}
blockquote.quote footer{margin-top:6px; font-style:normal; font-size:13.5px; color:var(--muted)}
/* ---- live demo ---- */
.demo-box{border:2px dashed #9fd0cd; border-radius:14px; padding:18px;
  background:#f2faf9; margin-top:14px}
.demo-head{display:flex; flex-wrap:wrap; align-items:center; gap:10px;
  justify-content:space-between; margin-bottom:10px}
.demo-head .status{font-size:13.5px; color:var(--muted)}
.demo-head .status b{color:#0b7285; font-weight:600}
.presets{display:flex; flex-wrap:wrap; gap:8px; margin-bottom:10px}
.presets button{
  background:#fff; border:1px solid #b9dcd9; color:#0b5f6e; border-radius:999px;
  padding:6px 13px; font-size:13.5px; cursor:pointer; font-weight:600;
}
.presets button:hover{background:#e5f4f2}
.presets button.active{background:#0b7285; border-color:#0b7285; color:#fff}
textarea.code-area{
  width:100%; min-height:330px; resize:vertical; border-radius:10px;
  border:1px solid #0a0f16; background:var(--code-bg); color:var(--code-ink);
  font:13.5px/1.55 "SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace;
  padding:14px 16px; tab-size:4;
}
.demo-actions{display:flex; align-items:center; gap:12px; margin:10px 0 6px}
button.run{
  background:#0b7285; color:#fff; border:none; border-radius:9px;
  padding:10px 22px; font-size:15px; font-weight:700; cursor:pointer;
}
button.run:hover{background:#095c6d}
button.run:disabled{opacity:.55; cursor:wait}
button.reset{background:#fff; border:1px solid #b9dcd9; color:#0b5f6e;
  border-radius:9px; padding:9px 16px; font-size:14px; cursor:pointer}
.status{font-size:14px; font-weight:600; color:#5b6675}
.status.ok{color:#2b8a3e} .status.err{color:#c92a2a}
pre.output{
  background:var(--code-bg); color:var(--code-ink); border-radius:10px;
  padding:13px 16px; min-height:52px; margin:6px 0 0; overflow-x:auto;
  font:13.5px/1.6 "SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace;
  white-space:pre-wrap; word-break:break-word;
}
pre.output:empty::before{content:"Output appears here…"; color:#5c6a7d}
pre.demo-out{
  background:var(--code-bg); color:var(--code-ink); border:1px solid #0a0f16;
  border-radius:10px; padding:13px 16px; margin:8px 0; overflow-x:auto;
  font:13.5px/1.6 "SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace;
  white-space:pre-wrap; word-break:break-word;
}
.demo-note{font-size:14px; color:var(--muted); margin:10px 0 4px}
.muted-small{font-size:12.8px; color:var(--muted)}
.book-index{column-count:3; column-gap:26px; font-size:12.9px;
  line-height:1.7; margin-top:8px}
@media (max-width:900px){.book-index{column-count:2}}
@media (max-width:600px){.book-index{column-count:1}}
.idx-letter{font-weight:800; color:var(--accent); margin:12px 0 2px;
  font-size:14.5px; break-after:avoid}
.idx-entry{break-inside:avoid; padding-right:44px; position:relative;
  color:#313b49}
.idx-pg{position:absolute; right:0; top:0; color:#8a97a8}
p.note{font-size:14.3px; color:var(--muted); margin-top:10px}
footer{margin-top:30px; font-size:13.5px; color:var(--muted); text-align:center}
.demo-grid{display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-top:8px}
@media (max-width:760px){.demo-grid{grid-template-columns:1fr}}
.stat{background:#fff; border:1px solid var(--line); border-radius:10px;
  padding:10px 12px; font-size:13.5px; color:var(--muted)}
.stat b{display:block; color:#0b3c49; font-size:14.5px}
"""

JS = r"""
const DEMOS = __DEMOS__;
let healthDone = false;
const $ = id => document.getElementById(id);

async function health(){
  try{
    const d = await (await fetch('/health')).json();
    $('compiler').textContent = d.compiler;
    $('svc').textContent = location.host + ' · live';
  }catch(e){
    $('compiler').textContent = 'unavailable';
    $('svc').textContent = 'unavailable';
  }
}

function initDemo(box){
  const presets = DEMOS[box.dataset.demo] || {};
  const q = sel => box.querySelector(sel);
  const status = q('.status');
  let current = null;

  function show(name){
    current = name;
    const p = presets[name];
    q('.code-area').value = p.code;
    q('.note').textContent = p.note;
    q('.output').textContent = '';
    status.textContent = '';
    status.className = 'status';
    box.querySelectorAll('.presets button').forEach(b =>
      b.classList.toggle('active', b.dataset.key === name));
  }

  async function run(){
    const btn = q('.run');
    btn.disabled = true;
    status.textContent = 'compiling…';
    status.className = 'status';
    q('.output').textContent = '';
    const expect = (presets[current] || {}).expect || 'run';
    try{
      const res = await fetch('/run', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({code: q('.code-area').value})
      });
      const d = await res.json();
      if (d.error){
        status.textContent = '✗ ' + d.error;
        status.className = 'status err';
        q('.output').textContent = d.error;
        return;
      }
      if (!d.compile_ok){
        if (expect === 'error'){
          status.textContent = '✓ got the expected compile error';
          status.className = 'status ok';
        }else{
          status.textContent = '✗ compile error';
          status.className = 'status err';
        }
        q('.output').textContent = (d.stderr || '').trim() || 'compilation failed';
        return;
      }
      if (d.timed_out){
        status.textContent = '✗ timed out';
        status.className = 'status err';
        q('.output').textContent = 'Program exceeded the time limit.';
        return;
      }
      if (d.exit_code !== 0 && expect === 'assert'){
        const how = d.exit_code < 0
          ? 'killed by signal ' + (-d.exit_code)
          : 'exit ' + d.exit_code;
        status.textContent = '✓ assert fired as expected (' + how + ')';
        status.className = 'status ok';
      }else if (d.exit_code !== 0){
        status.textContent = '✗ exited with code ' + d.exit_code;
        status.className = 'status err';
      }else{
        status.textContent = '✓ exited with code 0';
        status.className = 'status ok';
      }
      let out = (d.stdout || '') + (d.stderr ? '\n[stderr]\n' + d.stderr : '');
      q('.output').textContent = out.trim() || '(no output)';
    }catch(e){
      status.textContent = '✗ ' + e;
      status.className = 'status err';
    }finally{
      btn.disabled = false;
    }
  }

  const bar = q('.presets');
  Object.entries(presets).forEach(([key, p]) => {
    const b = document.createElement('button');
    b.textContent = p.label;
    b.dataset.key = key;
    b.onclick = () => show(key);
    bar.appendChild(b);
  });
  show(Object.keys(presets)[0]);
  q('.run').onclick = run;
  q('.reset').onclick = () => show(current);
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.demo-box').forEach(initDemo);
  health();
});
"""

# --------------------------------------------------------------- HTML body ---
FIG_STACK = data_uri("fig_cpp_stack.png")
FIG_HEAP = data_uri("fig_java_heap.png")
FIG_VEC = data_uri("fig_cpp_vector.png")
FIG_ARR = data_uri("fig_java_arraylist.png")

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chapters 1–14 Summary | C++ High Performance, 2nd Ed.</title>
<style>__CSS__</style>
</head>
<body>

<header class="hero">
  <div class="wrap">
    <div class="kicker">Book summaries · Chapters 1–14 of 14 — the complete book</div>
    <h1>C++ High Performance
      <small>Chapter 1 — A Brief Introduction to C++<br>
             Chapter 2 — Essential C++ Techniques<br>
             Chapter 3 — Analyzing and Measuring Performance<br>
             Chapter 4 — Data Structures<br>
             Chapter 5 — Algorithms<br>
             Chapter 6 — Ranges and Views<br>
             Chapter 7 — Memory Management<br>
             Chapter 8 — Compile-Time Programming<br>
             Chapter 9 — Essential Utilities<br>
             Chapter 10 — Proxy Objects and Lazy Evaluation<br>
             Chapter 11 — Concurrency<br>
             Chapter 12 — Coroutines and Lazy Generators<br>
             Chapter 13 — Asynchronous Programming with Coroutines<br>
             Chapter 14 — Parallel Algorithms</small>
    </h1>
    <p class="meta">
      Björn Andrist &amp; Viktor Sehr · Second Edition · Packt Publishing, 2020 ·
      chapter 1: book pages 1–16 · chapter 2: book pages 17–66 ·
      chapter 3: book pages 67–98 · chapter 4: book pages 99–132 ·
      chapter 5: book pages 133–172 · chapter 6: book pages 173–190 ·
      chapter 7: book pages 191–236 · chapter 8: book pages 237–274 ·
      chapter 9: book pages 275–304 · chapter 10: book pages 305–323 ·
      chapter 11: book pages 325–383 · chapter 12: book pages 385–438 ·
      chapter 13: book pages 439–464 · chapter 14: book pages 465–498 ·
      back matter: pages 499–513
      (PDF pages 27–541 of the copy in this repository).<br>
      Figures and code listings below are embedded directly from the chapters.
    </p>
    <nav class="toc">
      <a href="#goals">1 · Goals</a>
      <a href="#why">1 · Why C++?</a>
      <a href="#zero-overhead">1 · Zero-overhead</a>
      <a href="#compared">1 · vs other languages</a>
      <a href="#memory">1 · Memory layout</a>
      <a href="#robust">1 · Robustness</a>
      <a href="#drawbacks">1 · Drawbacks</a>
      <a href="#toolchain">1 · Toolchain</a>
      <a href="#takeaways">1 · Takeaways</a>
      <a href="#demo">1 · Live demo</a>
      __TOC2__
      __TOC3__
      __TOC4__
      __TOC5__
      __TOC6__
      __TOC7__
      __TOC8__
      __TOC9__
      __TOC10__
      __TOC11__
      __TOC12__
      __TOC13__
      __TOC14__
    </nav>
  </div>
</header>

<div class="wrap">

<section id="goals">
  <h2>1 · What this chapter covers</h2>
  <p>
    The chapter opens the book with a practical, present-day view of C++ —
    modern features from C++11 up to C++20 are treated as a natural part of
    the language rather than as history. The authors' goal is a solid
    foundation for writing <strong>efficient applications</strong> plus insight
    into strategies for implementing libraries in modern C++.
  </p>
  <p>In this chapter, the book:</p>
  <ul>
    <li>Covers features of C++ that are important for writing <strong>robust, high-performance applications</strong>;</li>
    <li>Discusses the <strong>advantages and disadvantages of C++ over competing languages</strong>;</li>
    <li>Goes over the <strong>libraries and compilers used in this book</strong>.</li>
  </ul>
</section>

<section id="why">
  <h2>2 · Why C++?</h2>
  <p>
    In short, C++ is a <em class="term">highly portable language that offers
    zero-cost abstractions</em>, and it gives programmers the ability to write
    and manage large, expressive and robust code bases. The section unpacks
    zero-cost abstractions, compares C++'s abstractions with those of other
    languages, and discusses portability and robustness.
  </p>

  <h3 id="zero-cost">Zero-cost abstractions</h3>
  <p>
    Active code bases grow, and managing that growing complexity requires
    language features — variables, functions and classes — that let us create
    abstractions with custom names and interfaces which
    <strong>suppress implementation details</strong>. C++ has both user-defined
    abstractions and built-in ones (the function concept itself, the
    range-based <code>for</code>-loop, …). Programmers keep adding abstractions
    while developing, and every new C++ version adds more — but abstractions
    usually come at a price: <strong>efficiency</strong>. This is where
    zero-cost abstractions play their role: most abstractions C++ offers come at
    a <strong>very low runtime cost in space and time</strong>.
  </p>
  <p>
    You are still free to talk about memory addresses and other low-level
    terms when needed — but in a large-scale project the source code should
    speak the language of the <em>application domain</em> (pencils, colors and
    filters in a graphics app; mascots, castles and mushrooms in a game), while
    low-level computer terminology stays hidden in library code where
    performance is critical.
  </p>

  <h3>Programming languages and machine code abstractions</h3>
  <p>
    Abstractions relieve programmers from bugs <em>and</em> make code more
    expressive by using concepts from the application's domain — a list of
    strings is handled as a list of strings, not as a list of addresses that a
    slight typo would corrupt. C++ and C are completely different languages
    nowadays, yet C++ stays highly compatible with C and has inherited much of
    its syntax and idioms. The chapter demonstrates this with a classic
    question: <strong>“How many copies of Hamlet are in this list of books?”</strong>
  </p>
  __CODE_HAMLET__
  <p>
    Although the C++ version still reads a bit like robot language, much of the
    programming lingo is gone. The noticeable differences the book lists:
  </p>
  <ul>
    <li>Pointers to raw memory addresses are <strong>not visible at all</strong>;</li>
    <li><code>std::forward_list&lt;std::string&gt;</code> replaces the hand-crafted linked list <code>string_elem_t</code>;</li>
    <li><code>std::count()</code> replaces both the <code>for</code>-loop and the <code>if</code>-statement;</li>
    <li><code>std::string</code> provides a higher-level abstraction over <code>char*</code> and <code>strcmp()</code>.</li>
  </ul>
  <div class="callout">
    <b>Key idea:</b> both versions of <code>num_hamlet()</code> translate to
    <strong>roughly the same machine code</strong> — C++ language features let
    libraries hide computer-related terminology. Many modern C++ features can
    be seen as abstractions on top of basic C functionality.
  </div>

  <h3>Abstractions in other languages</h3>
  <p>
    What distinguishes C++ from most other popular languages is that while
    they implement their abstractions <em>at the cost of runtime performance</em>,
    C++ has always strived to implement its abstractions at
    <strong>zero cost at runtime</strong>. That doesn't mean a C++ application
    is by default faster than, say, C# — it means you get
    <strong>fine-grained control of the emitted machine-code instructions and
    memory footprint</strong> when you need it. To be fair: optimal performance
    is rarely required today, and trading performance for shorter compilation
    times, garbage collection or safety is often the more reasonable choice.
  </p>

  <h3 id="zero-overhead">The zero-overhead principle</h3>
  <p>
    “Zero-cost abstractions” is a problematic term — most abstractions do cost
    <em>somewhere</em> (long compile times, hard-to-read error messages…).
    What is usually more interesting is the <strong>zero-overhead principle</strong>,
    which Bjarne Stroustrup defines as:
  </p>
  <blockquote>
    <p>• What you don't use, you don't pay for<br>
       • What you do use, you couldn't hand code any better</p>
  </blockquote>
  <p>
    This is a core principle in C++ and an important aspect of the language's
    evolution: abstractions built on it are accepted broadly by
    performance-aware programmers, which makes code bases easier to read and
    maintain. Features that <em>don't</em> follow the principle tend to be
    abandoned — the two most notable being <strong>exceptions</strong> and
    <strong>RTTI</strong>, which can impact performance even when unused. The
    authors nevertheless <em>strongly recommend using exceptions</em> unless
    you have a very good reason not to: the overhead is in most cases
    negligible compared with other error-handling mechanisms.
  </p>

  <h3>Portability</h3>
  <p>
    C++ has been popular and comprehensive for a long time, is highly
    compatible with C, and very little has been deprecated — for better or
    worse. This history has made C++ a <strong>highly portable language</strong>,
    and the evolution of modern C++ ensures it stays that way; compiler vendors
    are doing a remarkable job of implementing new language features rapidly.
  </p>

  <h3>Robustness</h3>
  <p>
    Robustness here does <em>not</em> mean strength in the language itself —
    robust code can be written in any language. Rather, C++ offers features
    that make robust code <em>easier to write</em>:
    <span class="pill">strict ownership of resources</span>
    <span class="pill">const correctness</span>
    <span class="pill">value semantics</span>
    <span class="pill">type safety</span>
    <span class="pill">deterministic destruction</span>
    i.e. the ability to write functions, classes and libraries that are
    <strong>easy to use and hard to misuse</strong>.
  </p>
</section>

<section id="compared">
  <h2>3 · C++ of today &amp; C++ compared with other languages</h2>
  <p>
    The C++ of today gives programmers an expressive, robust code base while
    still targeting almost any hardware platform or real-time requirement —
    among the most commonly used languages, the authors argue,
    <strong>C++ alone possesses all of these properties</strong>.
  </p>
  <p>
    C++ compilers exist for most platforms; the major exception is the web,
    where JavaScript rules — though Emscripten, asm.js and WebAssembly have
    brought C++ into web applications.
  </p>

  <h3>Competing languages and performance</h3>
  <p>
    The chapter compares C++ mainly with <strong>Java</strong> (the same
    arguments mostly apply to other garbage-collected languages such as C#
    and JavaScript). Three fundamental differences:
  </p>
  <ol>
    <li>
      <strong>Compilation model.</strong> Java compiles to bytecode which is
      then compiled to machine code while the application executes (JIT),
      whereas the majority of C++ implementations compile source code directly
      to machine code. JIT may theoretically match — or even beat — precompiled
      machine code, but as of today it usually does not (it performs well
      enough for most cases, to be fair).
    </li>
    <li>
      <strong>Dynamic memory.</strong> In Java, memory is automatically
      deallocated by a garbage collector; a C++ program handles deallocation
      manually or via reference counting. GC prevents memory leaks, but at the
      cost of <strong>performance and predictability</strong>.
    </li>
    <li>
      <strong>Where objects live.</strong> Java places all its objects in
      separate heap allocations, whereas C++ lets the programmer place objects
      on <em>both the stack and the heap</em>, and even create
      <em>multiple objects in one single heap allocation</em>. That can be a
      huge performance gain: objects are created without always allocating
      dynamic memory, and related objects can sit <strong>adjacent to one
      another in memory</strong>.
    </li>
  </ol>

  <h3 id="memory">Memory layout: C++ vs Java (book figures)</h3>
  <p>
    The book illustrates the third point with a <code>Car</code> example: the
    C++ function uses the <strong>stack</strong> for both the integer and the
    objects; Java places the objects on the <strong>heap</strong>:
  </p>
  __DUO_CAR__
  <div class="figs">
    <figure class="fig">
      <img src="__FIG_STACK__" alt="C++ stack layout: num_doors, car1 and car2 stored inline">
      <figcaption>C++ places everything on the stack (chapter, p. 7)</figcaption>
    </figure>
    <figure class="fig">
      <img src="__FIG_HEAP__" alt="Java layout: num_doors on stack, car1 and car2 references pointing to heap Car objects">
      <figcaption>Java places the Car objects on the heap (chapter, p. 7)</figcaption>
    </figure>
  </div>
  <p>
    Now the same comparison for an <em>array</em> of <code>Car</code> objects:
  </p>
  __DUO_CARS__
  <div class="figs">
    <figure class="fig">
      <img src="__FIG_VEC__" alt="C++ vector: four Car objects in one contiguous block">
      <figcaption>Car objects laid out in memory in C++ — one contiguous block (p. 8)</figcaption>
    </figure>
    <figure class="fig">
      <img src="__FIG_ARR__" alt="Java ArrayList: four references pointing to four scattered Car objects">
      <figcaption>Car objects laid out in memory in Java — references to scattered objects (p. 8)</figcaption>
    </figure>
  </div>
  <p>
    The C++ <code>vector</code> contains the <strong>actual Car objects in one
    contiguous memory block</strong>, whereas the Java equivalent is a
    contiguous block of <em>references</em> to Car objects that have been
    allocated separately and can live anywhere on the heap. In this example
    Java effectively has to execute <strong>five allocations</strong>, and
    whenever the application iterates the list there is a performance win for
    C++, since <strong>accessing nearby memory locations is faster than
    accessing several random spots in memory</strong> (locality of reference).
  </p>

  <h3 id="robust">Non-performance-related C++ language features</h3>
  <p>
    It's tempting to think C++ should only be used when performance is a major
    concern — and that manual memory handling means leaks and hard-to-track
    bugs. That may have been true several C++ versions ago, but a
    <strong>modern C++ programmer relies on the standard library's containers
    and smart pointers</strong>; a substantial part of what has been added over
    the last 10 years made the language both more powerful <em>and</em> simpler
    to use. The chapter highlights five old-but-powerful features that relate
    to robustness rather than performance.
  </p>

  <h3>Value semantics</h3>
  <p>
    C++ supports both value and reference semantics, and
    <strong>value semantics is the default</strong>: passing an instance of a
    class behaves like passing an <code>int</code> or <code>float</code>.
    Reference semantics must be requested explicitly with references or
    pointers. The type system also lets the programmer
    <strong>explicitly state ownership</strong>:
  </p>
  __DUO_BAGEL__
  <p>
    In the C++ version, the programmer states that the toppings are completely
    <strong>encapsulated</strong> by <code>Bagel</code>. If the list were meant
    to be shared, it would be declared as some kind of pointer —
    <code>std::shared_ptr</code> for shared ownership, or
    <code>std::weak_ptr</code> when someone else owns and modifies the list.
    In Java, objects reference each other with <strong>shared ownership by
    default</strong>, so you cannot distinguish intended sharing from accidental
    sharing — which invites subtle bugs:
  </p>
  __DUO_BAGEL_SHARE__
  <div class="callout">
    <b>Key idea:</b> in C++, <code>'a'</code> keeps salt only; in Java, the
    later <code>t.add("pepper")</code> <em>subtly changes</em> bagel
    <code>a</code> because both bagels share the same list.
  </div>

  <h3>Const correctness</h3>
  <p>
    Another powerful feature that Java and many other languages lack: each
    member function signature <strong>explicitly tells the caller whether the
    object will be modified</strong>, and it will not compile if the caller
    tries to modify an object declared <code>const</code>. Java's
    <code>final</code> can declare constants but cannot declare member
    functions const.
  </p>
  __CODE_PERSON__
  <p>
    You can also distinguish between mutable and immutable member access — the
    <code>const</code> overload of <code>leader()</code> returns an immutable
    <code>Person</code>, the non-const one a mutable one:
  </p>
  __CODE_TEAM__
  <p>
    The compiler then helps find errors. Because the argument
    <code>teams</code> is <code>const</code>, this function may not modify it:
  </p>
  __CODE_NONMUTATING__
  <p>Want a function that mutates the teams? Simply drop the <code>const</code> —
     this signals to the caller that the function may mutate the argument:</p>
  __CODE_MUTATING__

  <h3>Object ownership</h3>
  <p>
    Except in very rare situations, a C++ programmer should
    <strong>leave memory handling to containers and smart pointers</strong>.
    You could almost emulate Java's garbage-collection model in C++ with
    <code>std::shared_ptr</code> everywhere — but reference counting
    <em>leaks</em> on cyclic dependencies, while GC languages have more
    sophisticated methods that can free cyclically dependent objects. Instead,
    <strong>strict ownership delicately avoids the subtle bugs that result
    from sharing objects by default</strong>: if a programmer minimizes shared
    ownership, the code is easier to use and harder to abuse.
  </p>

  <h3>Deterministic destruction in C++</h3>
  <p>
    In C++, destruction is <strong>deterministic</strong> — we (can) know
    exactly when an object is destroyed; garbage-collected languages leave
    that decision to the collector. We can reliably reverse what was done
    during an object's lifetime, which has a
    <strong>great impact on exception-safety guarantees</strong> and on
    handling resources (memory, file handles, mutex locks, …). Deterministic
    destruction is one of the features that makes C++ <strong>predictable</strong>
    — highly valued by programmers and a requirement for performance-critical
    applications.
  </p>

  <h3>Avoiding null objects using C++ references</h3>
  <p>
    Internally, a reference is a pointer that is <strong>not allowed to be null
    or repointed</strong>, and no copying is involved when passing it. A
    function signature can therefore restrict callers from passing a null
    object; in Java you must rely on documentation or annotations. The book
    compares two Java implementations of a sphere-volume function — one throws
    on <code>null</code>, the other silently treats it as zero:
  </p>
  __DUO_VOL_JAVA__
  <p>
    In both cases the caller must <em>inspect the implementation</em> to learn
    whether null objects are allowed. In C++, the signature states it outright —
    a reference means nulls are not allowed, a pointer means they are handled:
  </p>
  __DUO_VOL_CPP__
  <div class="callout">
    <b>Key idea:</b> references or values as arguments
    <strong>instantly inform the programmer how the function is intended to be
    used</strong>; in Java, objects are always passed as pointers that might
    be null.
  </div>
</section>

<section id="drawbacks">
  <h2>4 · Drawbacks of C++</h2>
  <p>
    A fair comparison must mention the drawbacks: C++ has more concepts to
    learn and is <strong>harder to use correctly and to its full potential</strong>.
    However, a programmer who masters C++ turns that higher complexity into an
    advantage — the code base becomes more robust and performs better.
  </p>
  <p>The plain shortcomings, in the authors' words:</p>
  <ul>
    <li>
      <strong>Long compilation times</strong> and the
      <strong>complexity of importing libraries</strong> — up to C++20, imports
      meant headers were simply pasted into whatever includes them. C++
      <em>modules</em>, introduced in C++20, solve some of these problems and
      will positively impact compilation times for large projects.
    </li>
    <li>
      <strong>Lack of provided libraries</strong> — other languages ship
      graphics, UI, networking, threading and resource handling out of the
      box; C++ provides little more than the bare minimum of algorithms,
      threads and (as of C++17) file-system handling. Everything else requires
      external libraries.
    </li>
  </ul>
  <div class="callout">
    <b>Summary of the section:</b> despite a steeper learning curve,
    compilation times and the lack of provided libraries, C++ — used correctly —
    is a <strong>well-suited language for large-scale projects, even for
    projects where performance is not the highest priority</strong>.
  </div>
</section>

<section id="toolchain">
  <h2>5 · Libraries and compilers used in this book</h2>
  <ul>
    <li>
      <strong>Boost</strong> (http://www.boost.org) — only the
      <em>header-only</em> parts are used, so no special build setup is
      required; you just include the header.
    </li>
    <li>
      <strong>Google Benchmark</strong> — microbenchmark support library for
      evaluating small code snippets; introduced in Chapter 3,
      <em>Analyzing and Measuring Performance</em>.
    </li>
    <li>
      Source repository:
      <code>https://github.com/PacktPublishing/Cpp-High-Performance-Second-Edition</code>
      — uses the <strong>Google Test</strong> framework to build, run and test
      the code.
    </li>
    <li>
      The book uses <strong>many C++20 features</strong>; at the time of
      writing some were not fully implemented in the compilers used —
      <strong>Clang, GCC and Microsoft Visual C++</strong>. Current support
      status: <code>https://en.cppreference.com/w/cpp/compiler_support</code>.
    </li>
  </ul>
</section>

<section id="takeaways">
  <h2>6 · Chapter summary — key takeaways</h2>
  <ol>
    <li>C++'s headline offering: <strong>zero-cost abstractions</strong> governed
        by the <strong>zero-overhead principle</strong> — <em>what you don't use,
        you don't pay for; what you do use, you couldn't hand code any better</em>.</li>
    <li>Abstractions that hide machine-level details (pointers, loops,
        <code>strcmp</code>) can compile to <strong>the same machine code</strong>
        as the hand-written low-level version.</li>
    <li>Versus garbage-collected languages: <strong>direct machine-code
        compilation</strong>, <strong>manual/ref-counted deallocation</strong>
        (GC trades performance and predictability for leak-freedom), and
        <strong>stack placement + single-allocation grouping</strong> of objects.</li>
    <li><strong>Contiguity beats scattering</strong>: a C++ <code>vector</code>
        stores objects in one block — fewer allocations and better cache
        locality than Java's array of references to scattered objects.</li>
    <li>Robustness comes from language features that make APIs
        <strong>easy to use and hard to misuse</strong>: value semantics,
        const correctness, strict ownership, type safety and deterministic
        destruction.</li>
    <li><strong>Signatures communicate intent</strong>: <code>const&amp;</code>
        forbids nulls, <code>const</code> member functions forbid mutation,
        value parameters forbid accidental sharing.</li>
    <li>Known costs: <strong>steeper learning curve, long compilation times,
        header-based imports</strong> (C++20 modules fix the latter) and
        <strong>a small standard library</strong> — hence Boost and friends.</li>
    <li>Book toolchain: <strong>Boost (header-only), Google Benchmark, Google
        Test, Clang/GCC/MSVC</strong>, with heavy use of C++20.</li>
  </ol>
</section>

<section id="demo">
  <h2>7 · Live demo — run the chapter's code</h2>
  <p>
    This playground is served by a small local server inside the sandbox:
    press <strong>Run</strong> and your code is compiled with
    <code>g++ -std=c++20 -O1</code> and executed right here — outputs below
    are real. Every preset is a runnable adaptation of a listing from this
    chapter.
  </p>
  <div class="demo-grid">
    <div class="stat"><b>Compiler</b><span id="compiler">checking…</span></div>
    <div class="stat"><b>Service</b><span id="svc">checking…</span></div>
    <div class="stat"><b>Standard</b><span>C++20 · code stays in the sandbox</span></div>
  </div>
  <div class="demo-box" data-demo="ch1">
    <div class="demo-head">
      <div class="presets"></div>
      <div class="status"></div>
    </div>
    <textarea class="code-area" spellcheck="false" aria-label="C++ source code"></textarea>
    <div class="demo-actions">
      <button class="run">▶ Run</button>
      <button class="reset">↺ Reset</button>
    </div>
    <pre class="output"></pre>
    <p class="note"></p>
  </div>
</section>

__CH2_BODY__

__CH3_BODY__

__CH4_BODY__

__CH5_BODY__

__CH6_BODY__

__CH7_BODY__

__CH8_BODY__

__CH9_BODY__

__CH10_BODY__

__CH11_BODY__

__CH12_BODY__

__CH13_BODY__

__CH14_BODY__

<footer>
  Summary of <strong>Chapter 1</strong> (<em>A Brief Introduction to C++</em>, pp. 1–16),
  <strong>Chapter 2</strong> (<em>Essential C++ Techniques</em>, pp. 17–66),
  <strong>Chapter 3</strong> (<em>Analyzing and Measuring Performance</em>, pp. 67–98),
  <strong>Chapter 4</strong> (<em>Data Structures</em>, pp. 99–132),
  <strong>Chapter 5</strong> (<em>Algorithms</em>, pp. 133–172),
  <strong>Chapter 6</strong> (<em>Ranges and Views</em>, pp. 173–190),
  <strong>Chapter 7</strong> (<em>Memory Management</em>, pp. 191–236),
  <strong>Chapter 8</strong> (<em>Compile-Time Programming</em>, pp. 237–274) and
  <strong>Chapter 9</strong> (<em>Essential Utilities</em>, pp. 275–304) and
  <strong>Chapter 10</strong> (<em>Proxy Objects and Lazy Evaluation</em>, pp. 305–323) and
  <strong>Chapter 11</strong> (<em>Concurrency</em>, pp. 325–383) and
  <strong>Chapter 12</strong> (<em>Coroutines and Lazy Generators</em>, pp. 385–438) and
  <strong>Chapter 13</strong> (<em>Asynchronous Programming with Coroutines</em>, pp. 439–464) and
  <strong>Chapter 14</strong> (<em>Parallel Algorithms</em>, pp. 465–498) and
  the <strong>back matter</strong> (Other Books pp. 499–502, Index pp. 503–513) of
  <strong>C++ High Performance, Second Edition</strong> © 2020 Packt Publishing
  (Björn Andrist, Viktor Sehr) — figures &amp; listings embedded from the
  copy of the book stored in this repository. Generated for study purposes.
</footer>

</div>
<script>__JS__</script>
</body>
</html>
"""

# ------------------------------------------------------------------ build ---
def main() -> None:
    from content_ch2 import PRESETS2, TOC2, build_ch2_body
    from content_ch3 import PRESETS3, TOC3, build_ch3_body
    from content_ch4 import PRESETS4, TOC4, build_ch4_body
    from content_ch5 import PRESETS5, TOC5, build_ch5_body
    from content_ch6 import PRESETS6, TOC6, build_ch6_body
    from content_ch7 import PRESETS7, TOC7, build_ch7_body
    from content_ch8 import PRESETS8, TOC8, build_ch8_body
    from content_ch9 import PRESETS9, TOC9, build_ch9_body
    from content_ch10 import PRESETS10, TOC10, build_ch10_body
    from content_ch11 import PRESETS11, TOC11, build_ch11_body
    from content_ch12 import PRESETS12, TOC12, build_ch12_body
    from content_ch13 import PRESETS13, TOC13, build_ch13_body
    from content_ch14 import PRESETS14, TOC14, build_ch14_body

    demos = json.dumps({"ch1": PRESETS, "ch2": PRESETS2,
                        "ch3": PRESETS3, "ch4": PRESETS4,
                        "ch5": PRESETS5, "ch6": PRESETS6,
                        "ch7": PRESETS7, "ch8": PRESETS8,
                        "ch9": PRESETS9, "ch10": PRESETS10,
                        "ch11": PRESETS11, "ch12": PRESETS12,
                        "ch13": PRESETS13, "ch14": PRESETS14}, indent=1)
    body = (
        HTML
        .replace("__CSS__", CSS)
        .replace("__JS__", JS.replace("__DEMOS__", demos))
        .replace("__TOC2__", TOC2)
        .replace("__TOC3__", TOC3)
        .replace("__TOC4__", TOC4)
        .replace("__TOC5__", TOC5)
        .replace("__TOC6__", TOC6)
        .replace("__TOC7__", TOC7)
        .replace("__TOC8__", TOC8)
        .replace("__TOC9__", TOC9)
        .replace("__TOC10__", TOC10)
        .replace("__TOC11__", TOC11)
        .replace("__TOC12__", TOC12)
        .replace("__TOC13__", TOC13)
        .replace("__TOC14__", TOC14)
        .replace("__CODE_HAMLET__", duo("C", C_HAMLET, "C++", CPP_HAMLET))
        .replace("__DUO_CAR__", duo("C++", CAR_CPP, "Java", CAR_JAVA))
        .replace("__DUO_CARS__", duo("C++", CARS_CPP, "Java", CARS_JAVA))
        .replace("__DUO_BAGEL__", duo("C++", BAGEL_CPP, "Java", BAGEL_JAVA))
        .replace("__DUO_BAGEL_SHARE__", duo("C++", BAGEL_SHARE_CPP, "Java", BAGEL_SHARE_JAVA))
        .replace("__CODE_PERSON__", block("C++", PERSON))
        .replace("__CODE_TEAM__", block("C++", TEAM))
        .replace("__CODE_NONMUTATING__", block("C++", NONMUTATING))
        .replace("__CODE_MUTATING__", block("C++", MUTATING))
        .replace("__DUO_VOL_JAVA__", duo("Java · throws on null", VOL1_JAVA,
                                         "Java · silently handles null", VOL2_JAVA))
        .replace("__DUO_VOL_CPP__", duo("C++ · reference (no nulls)", VOL1_CPP,
                                        "C++ · pointer (nulls handled)", VOL2_CPP))
        .replace("__FIG_STACK__", FIG_STACK)
        .replace("__FIG_HEAP__", FIG_HEAP)
        .replace("__FIG_VEC__", FIG_VEC)
        .replace("__FIG_ARR__", FIG_ARR)
        .replace("__CH2_BODY__", build_ch2_body())
        .replace("__CH3_BODY__", build_ch3_body())
        .replace("__CH4_BODY__", build_ch4_body())
        .replace("__CH5_BODY__", build_ch5_body())
        .replace("__CH6_BODY__", build_ch6_body())
        .replace("__CH7_BODY__", build_ch7_body())
        .replace("__CH8_BODY__", build_ch8_body())
        .replace("__CH9_BODY__", build_ch9_body())
        .replace("__CH10_BODY__", build_ch10_body())
        .replace("__CH11_BODY__", build_ch11_body())
        .replace("__CH12_BODY__", build_ch12_body())
        .replace("__CH13_BODY__", build_ch13_body())
        .replace("__CH14_BODY__", build_ch14_body())
    )

    # only our own placeholder families (prose may legitimately mention
    # C++ macros such as __FILE__ or __LINE__)
    leftover = re.findall(
        r"__(?:C\d_|CH\d_BODY|TOC\d|CODE_|DUO_|FIG_|CSS|JS|DEMOS)[A-Z0-9_]*__",
        body)
    if leftover:
        raise SystemExit("unreplaced placeholders: %s" % sorted(set(leftover)))

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(body)
    print("wrote %s (%.1f KB)" % (OUT, len(body.encode()) / 1024))


if __name__ == "__main__":
    main()
