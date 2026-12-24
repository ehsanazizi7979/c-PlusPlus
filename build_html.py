#!/usr/bin/env python3
"""Generate the self-contained Chapter 1 summary (index.html).

Extracts every figure from Chapter 1 (PDF pages 21-42) of
"Nicolai M. Josuttis - C++ Move Semantics - The Complete Guide" and embeds
them as base64 data URIs, together with the chapter's code listings and an
interactive + compiled-C++ live demo.
"""

import base64
import html
import json
import os
import re
import pymupdf

ROOT = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(
    ROOT,
    "Nicolai M. Josuttis - C++ Move Semantics - The Complete Guide (2022, Leanpub) - libgen.li.pdf",
)
OUT = os.path.join(ROOT, "index.html")

# (key, xref, book page, caption)
FIGURES = [
    ("c03_1", 628, 5, "After <code>std::string s = \"data\"</code>: <code>coll</code> has reserved three slots, <code>s</code> owns <code>\"data\"</code>, <code>v</code> is empty."),
    ("c03_2", 634, 5, "After <code>coll.push_back(s)</code>: a deep copy of <code>\"data\"</code> becomes <code>coll[0]</code>."),
    ("c03_3", 650, 6, "<code>coll.push_back(s+s)</code>, step 1: the temporary <code>s+s</code> owns <code>\"datadata\"</code>."),
    ("c03_4", 665, 7, "Step 2: the temporary is <em>deep-copied</em> into <code>coll[1]</code> — a wasted allocation."),
    ("c03_5", 671, 7, "Step 3: the temporary dies and frees its buffer."),
    ("c03_6", 687, 8, "After the third <code>coll.push_back(s)</code>: a third deep copy lands in <code>coll[2]</code>."),
    ("c03_7", 700, 9, "<code>return coll;</code> with NRVO: <code>coll</code> becomes the return value; <code>s</code> dies and frees its buffer."),
    ("c03_8", 706, 9, "<code>v = createAndInsert();</code>: deep copy of the vector buffer and all three strings."),
    ("c03_9", 721, 10, "The temporary return value dies, freeing four buffers (one vector + three strings)."),
    ("c11_1", 775, 12, "After <code>coll.push_back(s)</code>: the same state as in C++03 — the first element is still a deep copy."),
    ("c11_2", 781, 12, "<code>coll.push_back(s+s)</code>, step 1: the temporary <code>s+s</code> owns <code>\"datadata\"</code>."),
    ("c11_3", 796, 13, "Steps 2–3: <code>coll[1]</code> steals the pointer and size from <code>s+s</code>; the temporary dies owning nothing."),
    ("c11_4", 809, 14, "<code>coll.push_back(std::move(s))</code>: <code>s</code> is <em>marked</em> movable — nothing has moved yet."),
    ("c11_5", 825, 15, "<code>coll[2]</code> steals <code>s</code>'s buffer; <code>s</code> is valid but unspecified (empty here)."),
    ("c11_6", 839, 16, "<code>return coll;</code> with NRVO: <code>coll</code> becomes the return value; <code>s</code> dies with nothing to free."),
    ("c11_7", 850, 17, "<code>v = createAndInsert();</code>: move assignment steals the whole vector buffer from the temporary."),
    ("c11_8", 856, 17, "The temporary dies with nothing to free — six allocations and six frees were saved."),
    ("str_1", 938, 20, "<code>string a = \"data\"</code>: <code>len = 4</code>, <code>data</code> points to a heap buffer."),
    ("str_2", 943, 20, "<code>string b = a</code> (copy ctor): fresh memory is allocated and all characters are copied."),
    ("str_3", 958, 21, "<code>string c = std::move(b)</code> (move ctor): <code>len</code> and the pointer are copied — ownership transfers."),
    ("str_4", 963, 21, "The source <code>b</code> is reset to <code>len = 0</code> and <code>nullptr</code>; <code>c</code> owns the original buffer."),
    ("ch3_rules", 1670, 49, "Figure 3.1 — Exact rules for the automatic generation of special member functions (adapted from Howard Hinnant). Green = defaulted, blue = user-declared, pink = undeclared or deleted."),
    ("c4_1", 1971, 62, "Classical constructor: the two string literals create temporary strings <code>f</code> and <code>l</code>; <code>p</code>'s members are still empty."),
    ("c4_2", 1977, 62, "<code>first{f}, last{l}</code> deep-copies both temporaries into <code>p</code> — four allocations instead of two."),
    ("c4_3", 2005, 63, "End of constructor: the temporary strings are destroyed, freeing their buffers; only <code>p</code>'s copies remain."),
    ("c4_4", 2027, 64, "Pass-by-value constructor: the literals directly initialize parameters <code>f</code> and <code>l</code> (one allocation each)."),
    ("c4_5", 2033, 64, "<code>first{std::move(f)}</code>: <code>first</code> steals <code>\"Ben\"</code>; <code>f</code> is left empty (<code>len = 0, nullptr</code>)."),
    ("c4_6", 2053, 65, "<code>last{std::move(l)}</code>: <code>last</code> steals <code>\"Cook\"</code>; <code>l</code> is left empty."),
    ("c4_7", 2058, 65, "End of constructor: the moved-from parameters die with nothing to free — only two allocations total."),
    ("ch6_swap", 2761, 90, "Figure 6.1 — Moved-from objects in <code>swap()</code>: <code>a</code> is moved to <code>tmp</code>, <code>b</code> to moved-from <code>a</code>, <code>tmp</code> to moved-from <code>b</code>, then <code>tmp</code> is destroyed."),
    ("c7_1", 3260, 109, "Before <code>push_back()</code>: <code>size() == capacity() == 3</code> with three <code>Person</code> strings in the vector."),
    ("c7_2", 3266, 109, "Reallocation <em>without</em> <code>noexcept</code>: the fourth element is moved in, but the three existing elements are <em>copied</em> to the new memory (red arrows)."),
    ("c7_3", 3271, 109, "After reallocation without <code>noexcept</code>: <code>size() == 4</code>, <code>capacity() == 6</code>; old memory and elements are released."),
    ("c7_4", 3338, 111, "Before <code>push_back()</code> with a <code>noexcept</code> move constructor: the same initial state."),
    ("c7_5", 3365, 111, "Reallocation <em>with</em> <code>noexcept</code>: the three existing elements are <em>moved</em> (green arrows) — no string copies."),
    ("c7_6", 3371, 112, "After reallocation with <code>noexcept</code>: only the old memory must be released; the old moved-from elements are destroyed."),
    ("c8_1", os.path.join(ROOT, "assets/fig8_1.png"), 127, "Figure 8.1 — Value categories since C++11: expressions split into <code>glvalue</code> / <code>rvalue</code>, then <code>lvalue</code>, <code>xvalue</code>, <code>prvalue</code>."),
    ("c8_2", os.path.join(ROOT, "assets/fig8_2.png"), 129, "Figure 8.2 — Value categories since C++17: glvalues designate locations of long-living objects, prvalues are initializing values, and <em>materialization</em> converts a prvalue to an xvalue."),
]

# Interactive step demo: (code, explanation, figure key, alloc delta, free delta,
#                         string-copy delta, string-move delta, vector-move delta, owned buffers)
STEPS_03 = [
    ("std::vector&lt;std::string&gt; coll;<br>coll.reserve(3);<br>std::string s = \"data\";",
     "An empty vector <code>v</code> exists in <code>main()</code>. <code>createAndInsert()</code> reserves raw storage for 3 elements and creates <code>s</code> owning <code>\"data\"</code>.",
     "c03_1", 2, 0, 0, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s"]),
    ("coll.push_back(s);",
     "Containers have <em>value semantics</em>: <code>coll[0]</code> gets a full deep copy of <code>s</code> (new allocation + character copy).",
     "c03_2", 1, 0, 1, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]"]),
    ("coll.push_back(s+s);  // step 1: temporary",
     "<code>s+s</code> creates a temporary string on the heap holding <code>\"datadata\"</code>.",
     "c03_3", 1, 0, 0, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]", "B4 \"datadata\" → s+s"]),
    ("coll.push_back(s+s);  // step 2: deep copy",
     "The <code>const T&amp;</code> overload copies the temporary into <code>coll[1]</code>, allocating a second <code>\"datadata\"</code> buffer.",
     "c03_4", 1, 0, 1, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]", "B4 \"datadata\" → s+s", "B5 \"datadata\" → coll[1]"]),
    ("coll.push_back(s+s);  // step 3: temporary dies",
     "The temporary is destroyed immediately and frees <code>B4</code>. The allocation and deallocation were completely unnecessary.",
     "c03_5", 0, 1, 0, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]", "B5 \"datadata\" → coll[1]"]),
    ("coll.push_back(s);",
     "A third deep copy of <code>s</code> goes into <code>coll[2]</code>. <code>s</code> is still needed here, so copying is correct.",
     "c03_6", 1, 0, 1, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]", "B5 \"datadata\" → coll[1]", "B6 \"data\" → coll[2]"]),
    ("return coll;   // NRVO",
     "With named return value optimization, <code>coll</code> <em> becomes</em> the return value. <code>s</code> is destroyed and frees <code>B2</code>.",
     "c03_7", 0, 1, 0, 0, 0, ["B1 vector(3) → retval", "B3 \"data\" → retval[0]", "B5 \"datadata\" → retval[1]", "B6 \"data\" → retval[2]"]),
    ("v = createAndInsert();  // copy assignment",
     "The ordinary assignment operator deep-copies the whole temporary into <code>v</code>: 1 vector buffer + 3 string buffers.",
     "c03_8", 4, 0, 3, 0, 0, ["B1 vector(3) → retval", "B3 \"data\" → retval[0]", "B5 \"datadata\" → retval[1]", "B6 \"data\" → retval[2]", "B7 vector(3) → v", "B8 \"data\" → v[0]", "B9 \"datadata\" → v[1]", "B10 \"data\" → v[2]"]),
    ("// end of statement: temporary dies",
     "The temporary return value is destroyed, freeing <code>B1</code>, <code>B3</code>, <code>B5</code>, <code>B6</code>. Total: <b>10 allocations, 6 frees</b>.",
     "c03_9", 0, 4, 0, 0, 0, ["B7 vector(3) → v", "B8 \"data\" → v[0]", "B9 \"datadata\" → v[1]", "B10 \"data\" → v[2]"]),
]

STEPS_11 = [
    ("std::vector&lt;std::string&gt; coll;<br>coll.reserve(3);<br>std::string s = \"data\";",
     "Identical starting point: <code>v</code> is empty, <code>coll</code> reserves 3 slots (<code>B1</code>), <code>s</code> owns <code>\"data\"</code> (<code>B2</code>).",
     "c03_1", 2, 0, 0, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s"]),
    ("coll.push_back(s);",
     "No change for named lvalues: <code>coll[0]</code> is a deep copy of <code>s</code> (the <code>const T&amp;</code> overload).",
     "c11_1", 1, 0, 1, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]"]),
    ("coll.push_back(s+s);  // step 1: temporary",
     "The temporary <code>s+s</code> owns <code>\"datadata\"</code> (<code>B4</code>).",
     "c11_2", 1, 0, 0, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]", "B4 \"datadata\" → s+s"]),
    ("coll.push_back(s+s);  // step 2–3: move",
     "The compiler knows <code>s+s</code> is about to die, so it calls <code>push_back(T&amp;&amp;)</code>. <code>coll[1]</code> <b>steals</b> <code>B4</code> (copy size + pointer, set source to 0/nullptr). The temporary dies owning nothing — <b>no allocation, no free</b>.",
     "c11_3", 0, 0, 0, 1, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]", "B4 \"datadata\" → coll[1]"]),
    ("coll.push_back(std::move(s));  // mark",
     "<code>std::move(s)</code> does <em>not</em> move anything. It only marks <code>s</code> as “I no longer need this value here”, selecting the <code>T&amp;&amp;</code> overload.",
     "c11_4", 0, 0, 0, 0, 0, ["B1 vector(3) → coll", "B2 \"data\" → s", "B3 \"data\" → coll[0]", "B4 \"datadata\" → coll[1]"]),
    ("coll.push_back(std::move(s));  // steal",
     "<code>coll[2]</code> steals <code>B2</code> from <code>s</code>. <code>s</code> is left in a <b>valid but unspecified state</b> (empty in this implementation) — its destructor frees nothing.",
     "c11_5", 0, 0, 0, 1, 0, ["B1 vector(3) → coll", "B3 \"data\" → coll[0]", "B4 \"datadata\" → coll[1]", "B2 \"data\" → coll[2]"]),
    ("return coll;   // NRVO",
     "NRVO makes <code>coll</code> the return value; even without NRVO, the return would be a cheap move. <code>s</code> dies owning nothing.",
     "c11_6", 0, 0, 0, 0, 0, ["B1 vector(3) → retval", "B3 \"data\" → retval[0]", "B4 \"datadata\" → retval[1]", "B2 \"data\" → retval[2]"]),
    ("v = createAndInsert();  // move assignment",
     "The <code>T&amp;&amp;</code> assignment operator steals <code>B1</code> (and with it all three string buffers) from the temporary return value.",
     "c11_7", 0, 0, 0, 0, 1, ["B1 vector(3) → v", "B3 \"data\" → v[0]", "B4 \"datadata\" → v[1]", "B2 \"data\" → v[2]"]),
    ("// end of statement: temporary dies",
     "The temporary is destroyed with nothing to free. Total: <b>4 allocations, 0 frees</b> — <b>6 allocations and 6 frees saved</b> vs. C++03.",
     "c11_8", 0, 0, 0, 0, 0, ["B1 vector(3) → v", "B3 \"data\" → v[0]", "B4 \"datadata\" → v[1]", "B2 \"data\" → v[2]"]),
]


def extract_figures():
    doc = pymupdf.open(PDF)
    out = {}
    for key, xref, _page, _caption in FIGURES:
        if isinstance(xref, str):
            raw = open(xref, "rb").read()
            ext = os.path.splitext(xref)[1].lower()
        else:
            d = doc.extract_image(xref)
            raw = d["image"]
            ext = d["ext"].lower()
        mime = "image/jpeg" if ext in ("jpeg", "jpg") else "image/png"
        uri = "data:%s;base64,%s" % (mime, base64.b64encode(raw).decode("ascii"))
        out[key] = uri
    return out


TOK = re.compile(
    r'(//[^\n]*|"(?:\\.|[^"\\])*"|\bstd::move\b|'
    r'\b(?:template|typename|class|struct|public|private|const|void|int|char|'
    r'bool|return|if|else|new|delete|auto|noexcept|static_cast|nullptr|'
    r'true|false|using|namespace|include|sizeof|explicit)\b|\b\d+\b)'
)


def highlight(code):
    parts = []
    last = 0
    for m in TOK.finditer(code):
        if m.start() > last:
            parts.append(html.escape(code[last:m.start()]))
        t = m.group(0)
        if t.startswith("//"):
            cls = "tok-com"
        elif t.startswith('"'):
            cls = "tok-str"
        elif t == "std::move":
            cls = "tok-move"
        elif t.isdigit():
            cls = "tok-num"
        else:
            cls = "tok-kw"
        parts.append('<span class="%s">%s</span>' % (cls, html.escape(t)))
        last = m.end()
    parts.append(html.escape(code[last:]))
    return "".join(parts)


def code_block(label, filename, code, note=""):
    return (
        '<div class="code-card">\n'
        '  <div class="code-head"><span class="code-file">%s</span>'
        '  <span class="code-label">%s</span>'
        '  <button class="copy-btn" type="button" data-copy>Copy</button></div>\n'
        '  <pre><code>%s</code></pre>\n'
        '%s'
        '</div>\n'
    ) % (
        html.escape(filename),
        html.escape(label),
        highlight(code),
        ('  <div class="code-note">%s</div>\n' % note) if note else "",
    )


def figure(key, uris, klass="book-figure"):
    _k, _x, page, caption = next(f for f in FIGURES if f[0] == key)
    return (
        '<figure class="%s">\n'
        '  <button class="fig-zoom" type="button" data-zoom="%s" title="Open full size">'
        '<img data-fig="%s" alt="Book figure, page %d" loading="lazy"></button>\n'
        '  <figcaption><span class="fig-tag">Book · p. %d</span> %s</figcaption>\n'
        '</figure>\n'
    ) % (klass, key, key, page, page, caption)


CH2_CODE = {
    "rv_decl": '''std::string returnStringByValue();       // forward declaration
...
std::string s{"hello"};
...
std::string&& r1{s};                      // ERROR
std::string&& r2{std::move(s)};           // OK
std::string&& r3{returnStringByValue()};  // OK, extends lifetime of return value''',

    "rv_init": '''std::string s{"hello"};
...
std::string&& r1 = std::move(s);   // OK, rvalue reference to s
std::string&& r2{std::move(s)};    // OK, rvalue reference to s
std::string&& r3(std::move(s));    // OK, rvalue reference to s''',

    "rv_param": '''void foo(std::string&& rv);   // takes only objects where we no longer need the value
...
std::string s{"hello"};
...
foo(s);                        // ERROR
foo(std::move(s));             // OK, value of s might change
foo(returnStringByValue());    // OK''',

    "rv_oops": '''void foo(std::string&& rv);   // takes only objects where we no longer need the value
...
std::string s{"hello"};
...
foo(std::move(s));             // OK, value of s might change
std::cout << s << '\\n';        // OOPS, you don't know which value is printed
foo(std::move(s));             // OOPS, you don't know which value is passed
s = "hello again";             // OK, but rarely done
foo(std::move(s));             // OK, value of s might change''',

    "foo1": '''void foo1(const std::string& lr);  // binds without modifying it
void foo1(std::string&& rv);       // binds and might steal/modify the value
...
std::string s{"hello"};
...
foo1(s);                  // calls the first foo1(), s keeps its value
foo1(std::move(s));       // calls the second foo1(), s might lose its value''',

    "foo2": '''void foo2(const std::string& lr);  // binds without modifying it
...
// no other overload of foo2()
std::string s{"hello"};
...
foo2(s);                  // calls foo2(), s keeps its value
foo2(std::move(s));       // also calls foo2(), s keeps its value''',

    "foo3": '''void foo3(std::string&);   // modifies the passed argument
...
std::string s{"hello"};
...
foo3(s);                  // OK, calls foo3()
foo3(std::move(s));       // ERROR: no matching foo3() declared''',

    "utility": '''#include <utility>   // for std::move()''',

    "cast": '''foo(static_cast<decltype(obj)&&>(obj));  // same effect as foo(std::move(obj))

std::string s;
...
foo(static_cast<std::string&&>(s));      // same effect as foo(std::move(s))''',

    "moved_valid": '''std::string s;
...
coll.push_back(std::move(s));''',

    "moved_ops": '''foo(std::move(s));              // keeps s in a valid but unclear state
std::cout << s << '\\n';         // OK (don't know which value is written)
std::cout << s.size() << '\\n';  // OK (writes current number of characters)
std::cout << s[0] << '\\n';      // ERROR (potentially undefined behavior)
std::cout << s.front() << '\\n'; // ERROR (potentially undefined behavior)
s = "new value";                // OK''',

    "moved_iter": '''foo(std::move(s));
for (int i = 0; i < s.size(); ++i) {
    std::cout << s[i];          // OK
}''',

    "getline": '''std::vector<std::string> allRows;
std::string row;
while (std::getline(myStream, row)) {   // read next line into row
    allRows.push_back(std::move(row));  // and move it to somewhere
}''',

    "swap": '''template<typename T>
void swap(T& a, T& b)
{
    T tmp{std::move(a)};
    a = std::move(b);     // assign new value to moved-from a
    b = std::move(tmp);   // assign new value to moved-from b
}''',

    "selfmove": '''x = std::move(x);   // afterwards x is valid but has an unclear value''',

    "const_rv": '''const std::string s{"data"};
...
foo(std::move(s));     // would call a function declared as const rvalue reference''',

    "const_ret": '''const std::string getValue();
...
foo(getValue());       // would call a function declared as const rvalue reference''',

    "byval": '''void foo(std::string str);   // takes the object by value
...
std::string s{"hello"};
...
foo(s);                      // calls foo(), str becomes a copy of s
foo(std::move(s));           // calls foo(), s is moved to str
foo(returnStringByValue());  // calls foo(), return value is moved to str''',

    "compare": '''void fooByVal(std::string str);    // takes the object by value
void fooByRRef(std::string&& str); // takes the object as rvalue reference
...
std::string s1{"hello"}, s2{"hello"};
...
fooByVal(std::move(s1));   // s1 is moved
fooByRRef(std::move(s2));  // s2 might be moved''',
}

# Interactive overload lab (Chapter 2, sections 2.2, 2.4, 2.5)
CH2_ARGS = {
    "s": "s  <span class='muted'>// non-const named lvalue</span>",
    "cs": "cs  <span class='muted'>// const named lvalue</span>",
    "ms": "std::move(s)  <span class='muted'>// non-const rvalue (xvalue)</span>",
    "mcs": "std::move(cs)  <span class='muted'>// const rvalue</span>",
    "tmp": "returnStringByValue()  <span class='muted'>// unnamed temporary</span>",
}

CH2_PRESETS = {
    "foo1": {
        "sig": "void foo1(const std::string&);  // read-only\nvoid foo1(std::string&&);       // may steal",
        "ref": "Book §2.2",
        "out": {
            "s": ("const T&", "ok", "Named lvalue → read-only overload. A copy is made; <code>s</code> keeps its value."),
            "cs": ("const T&", "ok", "Const lvalue → read-only overload. A copy is made."),
            "ms": ("T&&", "move", "<code>std::move(s)</code> selects the rvalue-reference overload. The implementation <em>may</em> steal the value; <code>s</code> remains valid but unspecified."),
            "mcs": ("const T&", "ok", "<code>T&amp;&amp;</code> cannot bind to a <code>const</code> object, so the <code>const T&amp;</code> fallback copies it."),
            "tmp": ("T&&", "move", "A temporary is about to die → <code>T&amp;&amp;</code> may steal its buffer."),
        },
    },
    "foo2": {
        "sig": "void foo2(const std::string&);  // the ONLY overload",
        "ref": "Book §2.2",
        "out": {
            "s": ("const T&", "ok", "Copy; <code>s</code> keeps its value."),
            "cs": ("const T&", "ok", "Copy."),
            "ms": ("const T&", "ok", "Copy as <b>fallback</b>: <code>std::move()</code> has no effect when no <code>&amp;&amp;</code> overload exists."),
            "mcs": ("const T&", "ok", "Copy as fallback."),
            "tmp": ("const T&", "ok", "Copy as fallback."),
        },
    },
    "foo3": {
        "sig": "void foo3(std::string&);  // non-const lvalue ref only",
        "ref": "Book §2.2",
        "out": {
            "s": ("T&", "ok", "Read/write access to a modifiable named object (<code>in/out</code> parameter)."),
            "cs": ("ERROR", "err", "A <code>const</code> object cannot bind to a non-const lvalue reference."),
            "ms": ("ERROR", "err", "<code>std::move(s)</code> is an rvalue; it cannot bind to <code>std::string&amp;</code>."),
            "mcs": ("ERROR", "err", "Const rvalue cannot bind to <code>std::string&amp;</code>."),
            "tmp": ("ERROR", "err", "A temporary cannot bind to a non-const lvalue reference."),
        },
    },
    "rv_only": {
        "sig": "void foo(std::string&&);  // takes only movable values",
        "ref": "Book §2.1.2",
        "out": {
            "s": ("ERROR", "err", "A named lvalue needs <code>std::move()</code> to bind to <code>&amp;&amp;</code>."),
            "cs": ("ERROR", "err", "Const lvalues can never bind to <code>T&amp;&amp;</code>."),
            "ms": ("T&&", "move", "Caller claims it no longer needs the value; function may steal it but must leave <code>s</code> valid."),
            "mcs": ("ERROR", "err", "<code>const</code> rvalue cannot bind to non-const <code>T&amp;&amp;</code>."),
            "tmp": ("T&&", "move", "Temporary binds; function may steal its value."),
        },
    },
    "const_rv": {
        "sig": "void foo(const std::string&);\nvoid foo(const std::string&&);  // read-only rvalue ref",
        "ref": "Book §2.4.1",
        "out": {
            "s": ("const T&", "ok", "Named lvalue → const lvalue reference."),
            "cs": ("const T&", "ok", "Const lvalue → const lvalue reference."),
            "ms": ("const T&&", "ok", "Rvalue prefers <code>const T&amp;&amp;</code> over <code>const T&amp;</code>, but <code>const</code> forbids stealing — semantically contradictory, so usually avoid declaring this overload."),
            "mcs": ("const T&&", "ok", "Const rvalue → <code>const T&amp;&amp;</code> (read-only)."),
            "tmp": ("const T&&", "ok", "Temporary → <code>const T&amp;&amp;</code> (read-only); usually served by <code>const T&amp;</code> instead."),
        },
    },
    "byval": {
        "sig": "void fooByVal(std::string str);  // call by value",
        "ref": "Book §2.5",
        "out": {
            "s": ("copy", "ok", "A <b>new</b> parameter object is copy-constructed from <code>s</code>."),
            "cs": ("copy", "ok", "A new parameter object is copy-constructed from <code>cs</code>."),
            "ms": ("move", "move", "A new parameter object is <b>move-constructed</b> from <code>s</code>; <code>s</code> is valid but unspecified. Call-by-value <em>uses</em> move semantics."),
            "mcs": ("copy", "ok", "Const object cannot be moved → parameter is copy-constructed."),
            "tmp": ("move", "move", "Parameter is move-constructed from the temporary (or the move is elided)."),
        },
    },
    "rref_maybe": {
        "sig": "void fooByRRef(std::string&& str);  // rvalue reference",
        "ref": "Book §2.5",
        "out": {
            "s": ("ERROR", "err", "Named lvalue cannot bind to <code>T&amp;&amp;</code>."),
            "cs": ("ERROR", "err", "Const lvalue cannot bind to <code>T&amp;&amp;</code>."),
            "ms": ("no new object", "ok", "Binds directly to <code>s</code>; <b>no new string is created</b>. Whether the function moves from it depends on its implementation — it <em>might</em> not move at all."),
            "mcs": ("ERROR", "err", "Const rvalue cannot bind to non-const <code>T&amp;&amp;</code>."),
            "tmp": ("no new object", "ok", "Binds directly to the temporary; no new object is constructed; the body decides whether to steal."),
        },
    },
}

CH2_SAFETY = [
    ("std::cout &lt;&lt; s &lt;&lt; '\\n';", "OK", "ok", "Printing the string is always legal; you just don't know which value will appear."),
    ("std::cout &lt;&lt; s.size() &lt;&lt; '\\n';", "OK", "ok", "The moved-from string is in a consistent state, so <code>size()</code> returns a trustworthy length."),
    ("std::cout &lt;&lt; s[0] &lt;&lt; '\\n';", "POTENTIALLY UB", "err", "If the moved-from string is empty, indexing <code>s[0]</code> is undefined behavior. Check <code>s.size()</code> first."),
    ("std::cout &lt;&lt; s.front() &lt;&lt; '\\n';", "POTENTIALLY UB", "err", "Calling <code>front()</code> on an empty moved-from string is undefined behavior."),
    ("for (int i = 0; i &lt; s.size(); ++i) std::cout &lt;&lt; s[i];", "OK", "ok", "Iterating up to <code>s.size()</code> only touches valid indexes."),
    ("s = \"new value\";", "OK", "ok", "Assigning a new value to a moved-from object is legal and common (e.g. <code>std::getline</code> in a loop)."),
    ("// destructor of s at end of scope", "OK", "ok", "The destructor will always be called and must not fail — that's why the source cannot be partially destroyed."),
]

CH2_FIXTURE = {
    "program": {
        "key": "ch2_run", "label": "demo_ch2.cpp — compiled & executed",
        "cmd": "g++ -std=c++17 -O0 demo_ch2.cpp -o demo_ch2",
        "output": """=== Chapter 2 live demo: core features ===
g++ 12.2.0 (201703)

[2.1.1] Rvalue references and lifetime extension
  std::string&& r3{returnStringByValue()} -> "temporary"

[2.1.2 + 2.2] Overload selection: foo1(const std::string&) vs foo1(std::string&&)
  foo1(s):
    -> foo1(const std::string&) [copy / read-only], value = "hello"
  foo1(cs):
    -> foo1(const std::string&) [copy / read-only], value = "const hello"
  foo1(std::move(s)):
    -> foo1(std::string&&) [may steal], value = "hello"
  s after std::move: valid, size() = 0 (value is unspecified here: "")
  foo1(std::move(cs)):
    -> foo1(const std::string&) [copy / read-only], value = "const hello"
  foo1(returnStringByValue()):
    -> foo1(std::string&&) [may steal], value = "temporary"

[2.2.2] std::move(obj) == static_cast<decltype(obj)&&>(obj)
  foo1(std::move(t)):
    -> foo1(std::string&&) [may steal], value = "cast test"
  foo1(static_cast<std::string&&>(u)):
    -> foo1(std::string&&) [may steal], value = "cast test"

[2.2] Copy as fallback: foo2(const std::string&) only
    -> foo2(const std::string&), value = "still mine"
  v kept its value: "still mine"

[2.3.1] Moved-from object: valid but unspecified
    -> foo1(std::string&&) [may steal], value = "hello"
  OK: m.size() = 0
  OK: print m = ""
  <- OK: iterate up to m.size()
  OK: reassigned m = "new value"

[2.3.2] Reusing moved-from objects
  getline + std::move(row) collected 3 lines: "first line" "second line" "third line"
  swap3(p, q) using three moves: p = "beta", q = "alpha"

[2.3.3] Self-move assignment
  after x = std::move(x): valid, size() = 0, print = "" (value unspecified)

[2.5] Pass by value vs. pass by rvalue reference
  fooByVal(a):            copies=1, moves=0 (a copy is constructed)
  fooByVal(std::move(b)): copies=0, moves=1 (parameter is move-constructed)
  fooByRRef(std::move(c)): copies=0, moves=0 (no new object; the function *might* move internally)

All calls completed successfully.
""",
    },
    "errors": [
        {"key": "CASE_REF", "label": "std::string&& r1{s}; — bind rvalue ref to named lvalue",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_REF demo_ch2_errors.cpp",
         "output": """demo_ch2_errors.cpp: In function 'void test()':
demo_ch2_errors.cpp:14:23: error: cannot bind rvalue reference of type 'std::string&&' {aka 'std::__cxx11::basic_string<char>&&'} to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   14 |     std::string&& r1{s};   // ERROR: rvalue reference cannot bind to a named lvalue
      |                       ^
"""},
        {"key": "CASE_FOO", "label": "foo(s); — pass named lvalue to std::string&& parameter",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_FOO demo_ch2_errors.cpp",
         "output": """demo_ch2_errors.cpp: In function 'void test()':
demo_ch2_errors.cpp:23:9: error: cannot bind rvalue reference of type 'std::string&&' {aka 'std::__cxx11::basic_string<char>&&'} to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   23 |     foo(s);                // ERROR: foo() takes std::string&&, s is not marked movable
      |         ^
"""},
        {"key": "CASE_NONCONST_LREF", "label": "foo3(std::move(s)); — pass std::move() to std::string&",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_NONCONST_LREF demo_ch2_errors.cpp",
         "output": """demo_ch2_errors.cpp: In function 'void test()':
demo_ch2_errors.cpp:31:19: error: cannot bind non-const lvalue reference of type 'std::string&' {aka 'std::__cxx11::basic_string<char>&'} to an rvalue of type 'std::remove_reference<std::__cxx11::basic_string<char>&>::type' {aka 'std::__cxx11::basic_string<char>'}
   31 |     foo3(std::move(s));    // ERROR: std::move(s) cannot bind to non-const lvalue reference
      |          ~~~~~~~~~^~~
"""},
    ],
}


def build():
    uris = extract_figures()

    # ---- code listings from Chapter 1 -----------------------------------
    motiv03 = '''#include <string>
#include <vector>

std::vector<std::string> createAndInsert()
{
    std::vector<std::string> coll;  // create vector of strings
    coll.reserve(3);                // reserve memory for 3 elements
    std::string s = "data";         // create string object
    coll.push_back(s);              // insert string object
    coll.push_back(s+s);            // insert temporary string
    coll.push_back(s);              // insert string
    return coll;                    // return vector of strings
}

int main()
{
    std::vector<std::string> v;     // create empty vector of strings
    ...
    v = createAndInsert();          // assign returned vector of strings
    ...
}'''

    workarounds = '''createAndInsert(v);          // let the function fill vector v
createAndInsert().swap(v);   // swap with the temporary return value'''

    motiv11 = '''#include <string>
#include <vector>

std::vector<std::string> createAndInsert()
{
    std::vector<std::string> coll;        // create vector of strings
    coll.reserve(3);                      // reserve memory for 3 elements
    std::string s = "data";               // create string object
    coll.push_back(s);                    // insert string object
    coll.push_back(s+s);                  // insert temporary string
    coll.push_back(std::move(s));         // insert string (we no longer need s)
    return coll;                          // return vector of strings
}

int main()
{
    std::vector<std::string> v;           // create empty vector of strings
    ...
    v = createAndInsert();                // assign returned vector of strings
    ...
}'''

    vec_before = '''template<typename T>
class vector {
public:
    ...
    // insert a copy of elem:
    void push_back (const T& elem);
    ...
};'''

    vec_after = '''template<typename T>
class vector {
public:
    ...
    // insert a copy of elem:
    void push_back (const T& elem);
    // insert elem when the value of elem is no longer needed:
    void push_back (T&& elem);
    ...
};'''

    copy_ctor = '''class string {
private:
    int len;      // current number of characters
    char* data;   // dynamic array of characters
public:
    // copy constructor: create a full copy of s:
    string (const string& s)
     : len{s.len} {            // copy number of characters
        if (len > 0) {        // if not empty
            data = new char[len+1];       // - allocate new memory
            memcpy(data, s.data, len+1);  // - and copy the characters
        }
    }
    ...
};'''

    copy_use = '''std::string a = "data";
std::string b = a;      // create b as a copy of a'''

    move_ctor = '''class string {
private:
    int len;      // current number of characters
    char* data;   // dynamic array of characters
public:
    ...
    // move constructor: initialize the new string from s (stealing the value):
    string (string&& s)
     : len{s.len}, data{s.data} {  // copy number of characters and pointer
        s.data = nullptr;         // release the memory for the source value
        s.len = 0;                // and adjust number of characters accordingly
    }
    ...
};'''

    move_use = '''std::string c = std::move(b);
// init c with the value of b (no longer needing its value here)'''

    myvector = '''template<typename T>
class MyVector {
public:
    ...
    void push_back (const T& elem);   // insert a copy of elem
    ...
    // no other push_back() declared
};'''

    fallback_str = '''MyVector<std::string> coll;
std::string s{"data"};
...
coll.push_back(std::move(s));   // OK, uses copy semantics'''

    fallback_int = '''std::vector<int> coll;
int x{42};
...
coll.push_back(std::move(x));   // OK, but copies x (std::move() has no effect)'''

    const_move = '''std::vector<std::string> coll;
const std::string s{"data"};
...
coll.push_back(std::move(s));   // OK, calls push_back(const std::string&)'''

    const_returns = '''const std::string getValue();
std::vector<std::string> coll;
...
coll.push_back(getValue());     // copies (because the return value is const)

const std::string getValue();   // BAD: disables move semantics for return values
const std::string& getRef();    // OK
const std::string* getPtr();    // OK'''

    # ---- assemble interactive demo data ---------------------------------
    def step_dict(step):
        return {
            "code": step[0], "text": step[1], "fig": step[2],
            "d": {"alloc": step[3], "free": step[4], "copy": step[5],
                  "move": step[6], "vmove": step[7]},
            "buffers": step[8],
        }

    demo_data = {
        "c03": [step_dict(s) for s in STEPS_03],
        "c11": [step_dict(s) for s in STEPS_11],
        "figures": uris,
    }

    gallery = "\n".join(
        '<div class="gallery-item">' + figure(k, uris, "book-figure inline") + '</div>'
        for k, *_ in FIGURES
    )

    c03_figs = "".join(figure(k, uris) for k in
                       ["c03_1", "c03_2", "c03_3", "c03_4", "c03_5", "c03_6", "c03_7", "c03_8", "c03_9"])
    c11_figs = "".join(figure(k, uris) for k in
                       ["c11_1", "c11_2", "c11_3", "c11_4", "c11_5", "c11_6", "c11_7", "c11_8"])

    fixture = [
        {"key": "cpp03", "label": "C++03 — before move semantics (NRVO available)",
         "cmd": "g++ -std=c++03 -O0 demo.cpp -o demo_cpp03",
         "output": """=== Chapter 1 live demo: createAndInsert() ===
Mode: C++03 (before move semantics, NRVO available)

Result: v.size() = 3, v[0] = "data", v[1] = "datadata", v[2] = "data"
Counts for the whole createAndInsert() + assignment scenario:
  heap allocations : 11
  heap frees       : 11
  bytes allocated  : 157
  string copies    : 6
  string moves     : 0
  vector moves     : 0

=== Extra Chapter 1 checks ===
copy: bcopy = "data"
  copies=1, moves=0
"""},
        {"key": "cpp11", "label": "C++11+ — with move semantics (NRVO available)",
         "cmd": "g++ -std=c++17 -O0 demo.cpp -o demo_cpp11",
         "output": """=== Chapter 1 live demo: createAndInsert() ===
Mode: C++11+ (move semantics enabled, NRVO available)

Result: v.size() = 3, v[0] = "data", v[1] = "datadata", v[2] = "data"
Counts for the whole createAndInsert() + assignment scenario:
  heap allocations : 5
  heap frees       : 5
  bytes allocated  : 76
  string copies    : 1
  string moves     : 2
  vector moves     : 1

=== Extra Chapter 1 checks ===
copy: bcopy = "data"
move: c = "data", moved-from bcopy is valid, empty here
std::move(const): d = "const data" (copied, not moved)
  copies=2, moves=1
std::move(int): x = 42, iv[0] = 42 (plain copy)
"""},
        {"key": "cpp03_no_nrvo", "label": "C++03 — no NRVO (-fno-elide-constructors)",
         "cmd": "g++ -std=c++03 -O0 -DNO_ELIDE -fno-elide-constructors demo.cpp -o demo_cpp03_no_nrvo",
         "output": """=== Chapter 1 live demo: createAndInsert() ===
Mode: C++03 (before move semantics, NRVO disabled (-fno-elide-constructors))

Result: v.size() = 3, v[0] = "data", v[1] = "datadata", v[2] = "data"
Counts for the whole createAndInsert() + assignment scenario:
  heap allocations : 17
  heap frees       : 17
  bytes allocated  : 238
  string copies    : 11
  string moves     : 0
  vector moves     : 0

=== Extra Chapter 1 checks ===
copy: bcopy = "data"
  copies=2, moves=0
"""},
        {"key": "cpp11_no_nrvo", "label": "C++11+ — no NRVO (-fno-elide-constructors)",
         "cmd": "g++ -std=c++17 -O0 -DNO_ELIDE -fno-elide-constructors demo.cpp -o demo_cpp11_no_nrvo",
         "output": """=== Chapter 1 live demo: createAndInsert() ===
Mode: C++11+ (move semantics enabled, NRVO disabled (-fno-elide-constructors))

Result: v.size() = 3, v[0] = "data", v[1] = "datadata", v[2] = "data"
Counts for the whole createAndInsert() + assignment scenario:
  heap allocations : 5
  heap frees       : 5
  bytes allocated  : 76
  string copies    : 1
  string moves     : 3
  vector moves     : 2

=== Extra Chapter 1 checks ===
copy: bcopy = "data"
move: c = "data", moved-from bcopy is valid, empty here
std::move(const): d = "const data" (copied, not moved)
  copies=2, moves=1
std::move(int): x = 42, iv[0] = 42 (plain copy)
"""},
    ]

    page = HTML_TEMPLATE
    ch4_html = CHAPTER4_HTML
    for i in range(1, 8):
        ch4_html = ch4_html.replace("__FIG_C4_%d__" % i, figure("c4_%d" % i, uris))

    replacements = {
        "__FIGURES_COUNT__": str(len(FIGURES)),
        "__CODE_MOTIV03__": code_block("C++03 — before move semantics (book p. 3–4)", "basics/motiv03.cpp", motiv03),
        "__CODE_WORKAROUNDS__": code_block("Pre-C++11 workarounds (book p. 10)", "basics/motiv03.cpp", workarounds),
        "__CODE_MOTIV11__": code_block("C++11 — with move semantics (book p. 11)", "basics/motiv11.cpp", motiv11),
        "__CODE_VEC_BEFORE__": code_block("Before C++11 (book p. 18)", "vector (simplified)", vec_before),
        "__CODE_VEC_AFTER__": code_block("Since C++11 (book p. 18–19)", "vector (simplified)", vec_after),
        "__CODE_COPY_CTOR__": code_block("Deep copy (book p. 19)", "naive string", copy_ctor),
        "__CODE_COPY_USE__": code_block("(book p. 20)", "example", copy_use),
        "__CODE_MOVE_CTOR__": code_block("Stealing the buffer (book p. 20)", "naive string", move_ctor),
        "__CODE_MOVE_USE__": code_block("(book p. 21)", "example", move_use),
        "__CODE_MYVECTOR__": code_block("No move overload (book p. 21–22)", "MyVector", myvector),
        "__CODE_FALLBACK_STR__": code_block("Copy as fallback (book p. 22)", "example", fallback_str),
        "__CODE_FALLBACK_INT__": code_block("Fundamental type (book p. 22)", "example", fallback_int),
        "__CODE_CONST_MOVE__": code_block("const disables moving (book p. 23)", "example", const_move),
        "__CODE_CONST_RET__": code_block("const return values (book p. 23)", "example", const_returns),
        "__FIGS_C03__": c03_figs,
        "__FIGS_C11__": c11_figs,
        "__FIGS_STR_COPY__": "".join(figure(k, uris) for k in ["str_1", "str_2"]),
        "__FIGS_STR_MOVE__": "".join(figure(k, uris) for k in ["str_3", "str_4"]),
        "__GALLERY__": gallery,
        "__DEMO_DATA__": json.dumps(demo_data, ensure_ascii=False).replace("</", "<\\/"),
        "__FIXTURE__": json.dumps(fixture, ensure_ascii=False).replace("</", "<\\/"),
        "__CHAPTER2__": CHAPTER2_HTML,
        "__CH2_ARGS__": json.dumps(CH2_ARGS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH2_PRESETS__": json.dumps(CH2_PRESETS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH2_SAFETY__": json.dumps(CH2_SAFETY, ensure_ascii=False).replace("</", "<\\/"),
        "__CH2_FIXTURE__": json.dumps(CH2_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CHAPTER3__": CHAPTER3_HTML,
        "__FIG_CH3_RULES__": figure("ch3_rules", uris),
        "__CH3_MATRIX__": json.dumps(CH3_MATRIX, ensure_ascii=False).replace("</", "<\\/"),
        "__CH3_MEMBERS__": json.dumps(CH3_MEMBERS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH3_FIXTURE__": json.dumps(CH3_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CHAPTER4__": ch4_html,
        "__CH4_STRATEGIES__": json.dumps(CH4_STRATEGIES, ensure_ascii=False).replace("</", "<\\/"),
        "__CH4_ARG_KINDS__": json.dumps(CH4_ARG_KINDS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH4_OUTCOMES__": json.dumps(CH4_OUTCOMES, ensure_ascii=False).replace("</", "<\\/"),
        "__CH4_FIXTURE__": json.dumps(CH4_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CHAPTER5__": CHAPTER5_HTML,
        "__CH5_OBJECTS__": json.dumps(CH5_OBJECTS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH5_PRESETS__": json.dumps(CH5_PRESETS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH5_SAFETY__": json.dumps(CH5_SAFETY, ensure_ascii=False).replace("</", "<\\/"),
        "__CH5_FIXTURE__": json.dumps(CH5_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CHAPTER6__": CHAPTER6_HTML.replace("__FIG_CH6_SWAP__", figure("ch6_swap", uris)),
        "__CHAPTER7__": _render_ch7(uris),
        "__CHAPTER8__": _render_ch8(uris),
        "__CHAPTER9__": CHAPTER9_HTML,
        "__CHAPTER10__": CHAPTER10_HTML,
        "__CHAPTER11__": CHAPTER11_HTML,
        "__CHAPTER12__": CHAPTER12_HTML,
        "__CHAPTER13__": CHAPTER13_HTML,
        "__CHAPTER14__": CHAPTER14_HTML,
        "__CHAPTER15__": CHAPTER15_HTML,
        "__CHAPTER16__": CHAPTER16_HTML,
        "__CHAPTER17__": CHAPTER17_HTML,
        "__CHAPTER18__": CHAPTER18_HTML,
        "__FRONT_CONVENTIONS__": json.dumps(FRONT_CONVENTIONS, ensure_ascii=False).replace("</", "<\\/"),
        "__FRONT_FIXTURE__": json.dumps(FRONT_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__INDEX_ENTRIES__": json.dumps(INDEX_ENTRIES, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
        "__INDEX_FIXTURE__": json.dumps(INDEX_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH16_TERMS_HTML__": "".join(
            '<div style="background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:12px 16px;margin:10px 0;max-width:92ch">'
            '<div style="display:flex;align-items:center;gap:10px;margin-bottom:4px">'
            '<span style="display:inline-block;min-width:26px;text-align:center;font-weight:800;color:var(--blue);background:var(--blue-soft);border-radius:5px;padding:2px 5px">'+letter+'</span>'
            '<strong>'+term+'</strong>'
            '<a href="'+link+'" style="font-size:.78rem;color:var(--muted);margin-left:auto">'+link.lstrip('#')+'</a></div>'
            '<p style="margin:0;font-size:.9rem;color:var(--ink)">'+desc+'</p></div>'
            for term, (letter, desc, link) in GLOSSARY_TERMS.items()
        ),
        "__GLOSSARY_TERMS__": json.dumps(GLOSSARY_TERMS, ensure_ascii=False).replace("</", "<\\/"),
        "__GLOSSARY_FIXTURE__": json.dumps(GLOSSARY_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH6_CLASSES__": json.dumps(CH6_CLASSES, ensure_ascii=False).replace("</", "<\\/"),
        "__CH6_OPS__": json.dumps(CH6_OPS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH6_DIAG__": json.dumps(CH6_DIAG, ensure_ascii=False).replace("</", "<\\/"),
        "__CH6_FIX_OPTIONS__": json.dumps(CH6_FIX_OPTIONS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH6_FIXTURE__": json.dumps(CH6_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH7_VARIANTS__": json.dumps(CH7_VARIANTS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH7_RULES__": json.dumps(CH7_RULES, ensure_ascii=False).replace("</", "<\\/"),
        "__CH7_FIXTURE__": json.dumps(CH7_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH8_EXPRS__": json.dumps(CH8_EXPRS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH8_FIXTURE__": json.dumps(CH8_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH9_CALLS__": json.dumps(CH9_CALLS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH9_METHODS__": json.dumps(CH9_METHODS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH9_FIXTURE__": json.dumps(CH9_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH10_DECLS__": json.dumps(CH10_DECLS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH10_FIXTURE__": json.dumps(CH10_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH11_INITS__": json.dumps(CH11_INITS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH11_FIXTURE__": json.dumps(CH11_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH12_EXPRS__": json.dumps(CH12_EXPRS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH12_FIXTURE__": json.dumps(CH12_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH13_OPS__": json.dumps(CH13_OPS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH13_FIXTURE__": json.dumps(CH13_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH14_ITEMS__": json.dumps(CH14_ITEMS, ensure_ascii=False).replace("</", "<\\/"),
        "__CH14_FIXTURE__": json.dumps(CH14_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        "__CH15_CASES__": json.dumps(CH15_CASES, ensure_ascii=False).replace("</", "<\\/"),
        "__CH15_FIXTURE__": json.dumps(CH15_FIXTURE, ensure_ascii=False).replace("</", "<\\/"),
        **{
            "__CH9_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH9_BLOCKS.items()
        },
        **{
            "__CH10_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH10_BLOCKS.items()
        },
        **{
            "__CH11_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH11_BLOCKS.items()
        },
        **{
            "__CH12_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH12_BLOCKS.items()
        },
        **{
            "__CH13_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH13_BLOCKS.items()
        },
        **{
            "__CH14_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH14_BLOCKS.items()
        },
        **{
            "__CH15_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH15_BLOCKS.items()
        },
        **{
            "__CH16_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in GLOSSARY_BLOCKS.items()
        },
        **{
            "__FRONT_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in FRONT_BLOCKS.items()
        },
        **{
            "__CH2_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH2_BLOCKS.items()
        },
        **{
            "__CH3_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH3_BLOCKS.items()
        },
        **{
            "__CH4_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH4_BLOCKS.items()
        },
        **{
            "__CH5_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH5_BLOCKS.items()
        },
        **{
            "__CH6_" + k.upper() + "__": code_block(
                label, filename, snippet
            )
            for k, (filename, label, snippet) in CH6_BLOCKS.items()
        },
    }
    for k, v in replacements.items():
        page = page.replace(k, v)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(page)
    print("Wrote %s (%d bytes, %d figures)" % (OUT, os.path.getsize(OUT), len(FIGURES)))


CH2_BLOCKS = {
    "rv_decl": ("rvalue-refs.cpp", "Declaring rvalue references (book p. 25)", CH2_CODE["rv_decl"]),
    "rv_init": ("rvalue-refs.cpp", "Initialization syntax (book p. 26)", CH2_CODE["rv_init"]),
    "rv_param": ("rvalue-ref-param.cpp", "Rvalue reference as parameter (book p. 26)", CH2_CODE["rv_param"]),
    "rv_oops": ("rvalue-ref-param.cpp", "Do not reuse a moved-from object casually (book p. 27)", CH2_CODE["rv_oops"]),
    "foo1": ("overloads.cpp", "Overload selection: const& vs && (book p. 27)", CH2_CODE["foo1"]),
    "foo2": ("overloads.cpp", "Copy fallback: const& only (book p. 27)", CH2_CODE["foo2"]),
    "foo3": ("overloads.cpp", "Non-const lvalue ref rejects std::move (book p. 27)", CH2_CODE["foo3"]),
    "utility": ("header", "Explicit include (book p. 27)", CH2_CODE["utility"]),
    "cast": ("static-cast.cpp", "std::move() is a cast (book p. 28)", CH2_CODE["cast"]),
    "moved_valid": ("moved-from.cpp", "Valid but unspecified (book p. 28)", CH2_CODE["moved_valid"]),
    "moved_ops": ("moved-from.cpp", "Safe vs. unsafe operations (book p. 28)", CH2_CODE["moved_ops"]),
    "moved_iter": ("moved-from.cpp", "Safe iteration (book p. 29)", CH2_CODE["moved_iter"]),
    "getline": ("reuse.cpp", "Reusing a moved-from string (book p. 29)", CH2_CODE["getline"]),
    "swap": ("swap.cpp", "Generic swap with three moves (book p. 29)", CH2_CODE["swap"]),
    "selfmove": ("self-move.cpp", "Self-move assignment (book p. 30)", CH2_CODE["selfmove"]),
    "const_rv": ("const-rvalue.cpp", "const rvalue reference (book p. 31)", CH2_CODE["const_rv"]),
    "const_ret": ("const-rvalue.cpp", "const return value (book p. 31)", CH2_CODE["const_ret"]),
    "byval": ("by-value.cpp", "Pass by value (book p. 31–32)", CH2_CODE["byval"]),
    "compare": ("by-value-vs-rref.cpp", "By value vs. rvalue reference (book p. 32)", CH2_CODE["compare"]),
}


CHAPTER2_HTML = r'''
<section id="ch2" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 2</span>
  <h2>Core Features of Move Semantics</h2>
  <p>Book pp. 25–33 · Rvalue references, <code>std::move()</code>, moved-from objects, reference overloading, and pass-by-value.</p>
  <div class="badges">
    <span class="badge"><b>19</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter (code + tables only)</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>The previous chapter used one example to show <em>why</em> move semantics matters. Chapter 2 defines the language mechanisms behind it. <strong>Note:</strong> this chapter contains no illustrations in the book — its visual content is code listings and the reference-binding rules summarized in the tables and interactive lab below.</p>
</section>

<section id="ch2-rvalue">
<h3>2.1 Rvalue References</h3>
<h4>2.1.1 Rvalue References in Detail</h4>
<p>An <strong>rvalue reference</strong> is declared with two ampersands (<code>&amp;&amp;</code>) and no <code>const</code>. Like an ordinary reference (now called an <em>lvalue reference</em>), it must be initialized with an existing object — but semantically it can refer <b>only</b> to an unnamed temporary or to a non-<code>const</code> object marked with <code>std::move()</code>:</p>
__CH2_RV_DECL__
<p>The name comes from the value category <em>rvalue</em> (temporary objects and objects marked with <code>std::move()</code>). Initializing an rvalue reference from a returned value <strong>extends the lifetime</strong> of that temporary to the lifetime of the reference, just as a <code>const</code> lvalue reference already did. The initialization syntax is irrelevant — <code>=</code>, <code>{}</code>, and <code>()</code> are equivalent:</p>
__CH2_RV_INIT__
<p>The semantic contract is: <em>“we may steal/modify the referred-to object, provided it stays in a valid state.”</em> The compiler does not enforce this beyond <code>const</code>; an implementation is even free not to modify the object at all. Compilers enable move semantics automatically when they detect that a value comes from an object at the end of its lifetime (an unnamed temporary, or a non-<code>const</code> object marked with <code>std::move()</code>).</p>
<h4>2.1.2 Rvalue References as Parameters</h4>
<p>Declaring a parameter as <code>T&amp;&amp;</code> carries exactly that contract: the caller passes only a temporary or an object marked with <code>std::move()</code>, claims no longer to need the value, and yet might still use the object afterwards — so any modification must leave a valid state.</p>
__CH2_RV_PARAM__
<div class="callout"><span class="k">Recommended style</span><p>You <em>may</em> use a named object after passing it with <code>std::move()</code> (as long as you make no assumption about its value), but the recommended style is to <b>not use it</b> until you assign a new value to it.</p></div>
__CH2_RV_OOPS__
</section>

<section id="ch2-move">
<h3>2.2 <code>std::move()</code></h3>
<p><code>std::move()</code> expresses <em>“I no longer need this value here”</em> for an object whose lifetime does not end at the call. It does <b>not</b> move anything; it only sets a temporary marker in the expression context that selects the rvalue-reference overload:</p>
__CH2_FOO1__
<p>An object marked with <code>std::move()</code> can still be passed to a function taking <code>const T&amp;</code> (the fallback copies it), but <b>cannot</b> be passed to a non-<code>const</code> lvalue reference <code>T&amp;</code>:</p>
__CH2_FOO2__
__CH2_FOO3__
<p>Marking a <em>dying</em> object with <code>std::move()</code> is unnecessary and can even hinder optimization.</p>
<h4>2.2.1 Header File</h4>
<p><code>std::move()</code> is a library function defined in <code>&lt;utility&gt;</code>. Although it often works transitively, no standard header is required to include it — always include it explicitly for portability:</p>
__CH2_UTILITY__
<h4>2.2.2 Implementation of <code>std::move()</code></h4>
<p><code>std::move()</code> is nothing more than a <code>static_cast</code> to the corresponding rvalue-reference type. It also grants permission to pass a named object to an rvalue reference:</p>
__CH2_CAST__
</section>

<section id="ch2-movedfrom">
<h3>2.3 Moved-From Objects</h3>
<p>A moved-from object is <b>not</b> (partially) destroyed: its destructor will still be called, its state is consistent, and all operations work as expected — you just don't know its <em>value</em>. The C++ standard library guarantees a <strong>valid but unspecified state</strong>:</p>
__CH2_MOVED_VALID__
<h4>2.3.1 Valid but Unspecified State</h4>
<p>It is like using a string parameter whose value you don't know: printing, asking <code>size()</code>, or assigning a new value is fine; indexing without checking <code>size()</code> first is not:</p>
__CH2_MOVED_OPS__
__CH2_MOVED_ITER__
<p>For user-defined types you should ensure moved-from objects stay valid too, sometimes by explicitly declaring or implementing move operations.</p>
<h4>2.3.2 Reusing Moved-From Objects</h4>
<p>Validity is not just a safety net — reusing moved-from objects is a standard, useful idiom. Reading lines into a reusable buffer and moving each line into a vector reuses the same string's capacity every iteration:</p>
__CH2_GETLINE__
<p>Generic <code>swap()</code> moves an object into a temporary, assigns new values to two moved-from objects, and is the engine behind sorting algorithms:</p>
__CH2_SWAP__
<div class="callout green"><span class="k">Contract for user-defined types</span><p>Moved-from objects should be destructible without failure, reusable with new values, and support all normal operations without assuming a particular value.</p></div>
<h4>2.3.3 Move Assignments of Objects to Themselves</h4>
<p>Direct or indirect self-move also usually leaves a valid object with an unspecified value; the C++ standard library guarantees this for its types (clarified by LWG 2839):</p>
__CH2_SELFMOVE__
</section>

<section id="ch2-refs">
<h3>2.4 Overloading by Different References</h3>
<p>With rvalue references there are three major ways to pass by reference (plus a rarely useful fourth):</p>
<div class="table-wrap">
<table>
<tr><th>Declaration</th><th>Accepts</th><th>Semantic meaning</th></tr>
<tr><td><code>void foo(const std::string&amp;)</code></td><td>modifiable lvalue, <code>const</code> lvalue, temporary, <code>std::move()</code> object</td><td>read-only <em>in</em> parameter</td></tr>
<tr><td><code>void foo(std::string&amp;)</code></td><td>only a modifiable named lvalue</td><td>read/write <em>out</em> or <em>in/out</em> parameter</td></tr>
<tr><td><code>void foo(std::string&amp;&amp;)</code></td><td>only an unnamed temporary or non-<code>const</code> <code>std::move()</code> object</td><td>read/write <em>in</em> parameter where caller no longer needs the value (may steal)</td></tr>
</table>
</div>
<p>Rvalue references bind to a <em>different set of arguments</em> than non-<code>const</code> lvalue references — that is why a new syntax was needed rather than reusing <code>T&amp;</code> for moving.</p>
<h4>2.4.1 <code>const</code> Rvalue References</h4>
<p>Technically a fourth form exists: <code>void foo(const std::string&amp;&amp;)</code>, which accepts temporaries and <code>std::move()</code>-marked <code>const</code> or non-<code>const</code> objects, but only grants read access. That is a contradiction: as an rvalue reference it may steal, but being <code>const</code> it cannot modify the source. You trigger it by marking a <code>const</code> object with <code>std::move()</code> or by calling a function that returns a <code>const</code> value:</p>
__CH2_CONST_RV__
__CH2_CONST_RET__
<p>The <code>const T&amp;</code> overload already covers this read-only case; a specific <code>const T&amp;&amp;</code> implementation is possible but usually makes no sense (the standard library's <code>std::optional&lt;&gt;</code> is a rare exception).</p>
</section>

<section id="ch2-byval">
<h3>2.5 Passing by Value</h3>
<p>With move semantics, call-by-value can become cheap: when the caller passes a temporary or uses <code>std::move()</code>, the parameter is <b>move-initialized</b> from the argument (and that move may in turn be elided):</p>
__CH2_BYVAL__
<p>Compare passing by value with passing by rvalue reference:</p>
__CH2_COMPARE__
<div class="callout blue"><span class="k">Key distinction (book p. 32)</span><p><code>fooByVal(std::string)</code> <b>will</b> use move semantics to initialize its parameter when given a movable argument. <code>fooByRRef(std::string&amp;&amp;)</code> <b>might</b> use move semantics — no new object is created by the call, and whether the value is stolen depends on the function's body. Still, neither form guarantees an optimization, and both leave the source valid but unspecified.</p></div>
</section>

<section id="ch2-summary">
<h3>2.6 Summary</h3>
<div class="callout green"><span class="k">Chapter 2 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Rvalue references are declared with <code>&amp;&amp;</code> and no <code>const</code>; they bind only to unnamed temporaries and non-<code>const</code> objects marked with <code>std::move()</code>, and extend the lifetime of returned values.</li>
  <li><code>std::move()</code> is a <code>static_cast</code> to the corresponding rvalue-reference type; it allows a named object to be passed to <code>T&amp;&amp;</code> without moving anything itself.</li>
  <li>Marked objects can also be passed to <code>const T&amp;</code> parameters, but not to non-<code>const</code> <code>T&amp;</code> parameters.</li>
  <li>They can also be passed by value, where move semantics initializes the parameter — making call-by-value cheap for movable arguments.</li>
  <li><code>const</code> rvalue references are legal but usually semantically pointless.</li>
  <li>Moved-from objects must stay in a valid but unspecified state; the C++ standard library guarantees this. You can destroy or reuse them, provided you make no assumption about their value.</li>
</ul></div>
</section>

<section id="ch2-lab">
<h3>Live Demo · Overload Resolution &amp; Moved-From Safety Lab</h3>
<p>Pick a function declaration from the book and an argument expression to see which overload wins (or whether it fails to compile). Then inspect which operations are legal on a moved-from <code>std::string</code>.</p>
<div class="demo-shell">
  <div class="demo-top">
    <div class="seg" id="ch2-presets"></div>
    <span class="status" id="ch2-lab-ref"></span>
  </div>
  <div class="step-code" id="ch2-sig" style="min-height:70px"></div>
  <div class="ch2-lab-grid">
    <div>
      <div class="lbl-mini">Argument expression →</div>
      <div class="arg-list" id="ch2-args"></div>
    </div>
    <div>
      <div class="lbl-mini">Resolution result</div>
      <div class="resolve-box" id="ch2-resolve"></div>
      <div class="lbl-mini" style="margin-top:16px">Operations on a moved-from <code>std::string s</code> (§2.3.1)</div>
      <div class="safety-list" id="ch2-safety"></div>
    </div>
  </div>
</div>
</section>

<section id="ch2-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p>Click to compile and run <a href="/demo_ch2.cpp" target="_blank" rel="noopener"><code>demo_ch2.cpp</code></a> with <code>g++</code>, or inspect three intentionally ill-formed bindings from <a href="/demo_ch2_errors.cpp" target="_blank" rel="noopener"><code>demo_ch2_errors.cpp</code></a> to see the compiler's exact diagnostics.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch2-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch2-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch2-tabs"></div>
  <div class="real-cmd" id="ch2-cmd"></div>
  <pre class="real-out" id="ch2-out"></pre>
</div>
</section>
'''

CH3_CODE = {
    "customer_hpp": '''#include <string>
#include <vector>
#include <iostream>
#include <cassert>

class Customer {
private:
    std::string name;      // name of the customer
    std::vector<int> values; // some values of the customer
public:
    Customer(const std::string& n)
     : name{n} {
        assert(!name.empty());
    }
    std::string getName() const {
        return name;
    }
    void addValue(int val) {
        values.push_back(val);
    }
    friend std::ostream& operator<< (std::ostream& strm, const Customer& cust) {
        strm << '[' << cust.name << ": ";
        for (int val : cust.values) {
            strm << val << ' ';
        }
        strm << ']';
        return strm;
    }
};''',

    "customer_members": '''class Customer {
private:
    std::string name;        // name of the customer
    std::vector<int> values; // some values of the customer
    ...
};''',

    "customer1": '''#include "customer.hpp"
#include <iostream>
#include <random>
#include <utility>   // for std::move()

int main()
{
    // create a customer with some initial values:
    Customer c{"Wolfgang Amadeus Mozart" };
    for (int val : {0, 8, 15}) {
        c.addValue(val);
    }
    std::cout << "c: " << c << '\\n';   // print value of initialized c

    // insert the customer twice into a collection of customers:
    std::vector<Customer> customers;
    customers.push_back(c);              // copy into the vector
    customers.push_back(std::move(c));   // move into the vector
    std::cout << "c: " << c << '\\n';    // print value of moved-from c

    std::cout << "customers:\\n";
    for (const Customer& cust : customers) {
        std::cout << "  " << cust << '\\n';
    }
}''',

    "customer1_out": '''c: [Wolfgang Amadeus Mozart: 0 8 15 ]
c: [: ]                         // typical: both members moved away
customers:
  [Wolfgang Amadeus Mozart: 0 8 15 ]
  [Wolfgang Amadeus Mozart: 0 8 15 ]

// Note: the moved-from c is valid but unspecified; it could also print:
c: [Wolfgang Amadeus Mozart: 0 8 15 ]   // unchanged value
c: [value was moved away: 0 ]           // a totally different value''',

    "cheap_usage": '''Customer createCustomer()
{
    Customer c{ ... };
    ...
    return c;                       // uses move semantics if not optimized away
}
std::vector<Customer> customers;
...
customers.push_back(createCustomer());  // uses move semantics

Customer c1{ ... }
...
Customer c2{std::move(c1)};         // move members of c1 to members of c2

Customer c1{ ... }, c2{ ... };
...
c2 = std::move(c1);                 // move assign members of c1 to members of c2''',

    "empty_dtor": '''class Customer {
    ...
    ~Customer() {
        // automatic move semantics is disabled
    }
};

class Customer {
    ...
    ~Customer() = default;
    // automatic move semantics is disabled (user-declared!)
};''',

    "poly_base": '''class Base {
    ...
    virtual ~Base() {
        // automatic move semantics is disabled in Base
    }
};''',

    "customerimpl_hpp": '''#include <string>
#include <vector>
#include <iostream>
#include <cassert>

class Customer {
private:
    std::string name;        // name of the customer
    std::vector<int> values; // some values of the customer
public:
    Customer(const std::string& n)
     : name{n} {
        assert(!name.empty());
    }
    std::string getName() const { return name; }
    void addValue(int val) { values.push_back(val); }
    friend std::ostream& operator<< (std::ostream& strm, const Customer& cust) {
        strm << '[' << cust.name << ": ";
        for (int val : cust.values) strm << val << ' ';
        strm << ']';
        return strm;
    }
    // copy constructor (copy all members):
    Customer(const Customer& cust)
     : name{cust.name}, values{cust.values} {
        std::cout << "COPY " << cust.name << '\\n';
    }
    // move constructor (move all members):
    Customer(Customer&& cust)            // noexcept declaration missing
     : name{std::move(cust.name)}, values{std::move(cust.values)} {
        std::cout << "MOVE " << name << '\\n';
    }
    // copy assignment (assign all members):
    Customer& operator= (const Customer& cust) {
        std::cout << "COPYASSIGN " << cust.name << '\\n';
        name = cust.name;
        values = cust.values;
        return *this;
    }
    // move assignment (move all members):
    Customer& operator= (Customer&& cust) {   // noexcept declaration missing
        std::cout << "MOVEASSIGN " << cust.name << '\\n';
        name = std::move(cust.name);
        values = std::move(cust.values);
        return *this;
    }
};''',

    "copy_ctor": '''Customer(const Customer& cust)
 : name{cust.name}, values{cust.values}
{
    std::cout << "COPY " << cust.name << '\\n';  // cust.name still there
}''',

    "move_ctor": '''Customer(Customer&& cust)   // noexcept declaration missing
 : name{std::move(cust.name)}, values{std::move(cust.values)} {
    std::cout << "MOVE " << name << '\\n';  // have to use name (cust.name moved away)
}''',

    "insert_twice": '''void insertTwice(std::vector<std::string>& coll, std::string&& str)
{
    coll.push_back(str);              // copy str into coll
    coll.push_back(std::move(str));   // move str into coll
}''',

    "copy_assign": '''Customer& operator= (const Customer& cust) {
    std::cout << "COPYASSIGN " << cust.name << '\\n';
    name = cust.name;
    values = cust.values;
    return *this;
}''',

    "move_assign": '''Customer& operator= (Customer&& cust) {  // noexcept declaration missing
    std::cout << "MOVEASSIGN " << cust.name << '\\n';
    name = std::move(cust.name);
    values = std::move(cust.values);
    return *this;
}''',

    "self_move": '''Customer c{"GNU's Not Unix"};
c = std::move(c);                    // move assigns c to itself

std::vector<Customer> coll;
coll.emplace_back("GNU's Not Unix"); // coll has 1 element
coll[0] = std::move(coll.back());    // move assigns the only element to itself''',

    "self_check": '''Customer& operator= (Customer&& cust) {  // noexcept declaration missing
    std::cout << "MOVEASSIGN " << cust.name << '\\n';
    if (this != &cust) {             // move assignment to myself?
        name = std::move(cust.name);
        values = std::move(cust.values);
    }
    return *this;
}''',

    "customerimpl_cpp": '''#include "customerimpl.hpp"
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

int main()
{
    std::vector<Customer> coll;
    for (int i=0; i<12; ++i) {
        coll.push_back(Customer{"TestCustomer " + std::to_string(i-5)});
    }
    std::cout << "---- sort():\\n";
    std::sort(coll.begin(), coll.end(),
              [] (const Customer& c1, const Customer& c2) {
                  return c1.getName() < c2.getName();
              });
}''',

    "init_output": '''MOVE TestCustomer -5
MOVE TestCustomer -4
COPY TestCustomer -5
MOVE TestCustomer -3
COPY TestCustomer -5
COPY TestCustomer -4
MOVE TestCustomer -2
MOVE TestCustomer -1
COPY TestCustomer -5
COPY TestCustomer -4
COPY TestCustomer -3
COPY TestCustomer -2
MOVE TestCustomer 0
MOVE TestCustomer 1
MOVE TestCustomer 2
MOVE TestCustomer 3
COPY TestCustomer -5
COPY TestCustomer -4
COPY TestCustomer -3
COPY TestCustomer -2
COPY TestCustomer -1
COPY TestCustomer 0
COPY TestCustomer 1
COPY TestCustomer 2
MOVE TestCustomer 4
MOVE TestCustomer 5
MOVE TestCustomer 6
// 12 MOVEs for the insertions, 15 COPYs from vector reallocations (1->2->4->8->16)
// Calling coll.reserve(20) and declaring noexcept moves removes those copies.''',

    "sort_output": '''MOVE TestCustomer -4
MOVEASSIGN TestCustomer -5
MOVEASSIGN TestCustomer -4
MOVE TestCustomer -3
MOVEASSIGN TestCustomer -5
MOVEASSIGN TestCustomer -4
MOVEASSIGN TestCustomer -3
...
MOVE TestCustomer 6
MOVEASSIGN TestCustomer 6
// 11 MOVE + 21 MOVEASSIGN, 0 copies: std::sort() only moves elements around.''',

    "person_default": '''class Person {
    ...
public:
    ...
    // NO copy constructor/assignment declared
    // NO move constructor/assignment declared
    // NO destructor declared
};

std::vector<Person> coll;
Person p{"Tina", "Fox"};
coll.push_back(p);                  // OK, copies p
coll.push_back(std::move(p));       // OK, moves p''',

    "person_copy_default": '''class Person {
    ...
public:
    ...
    // copy constructor/assignment declared:
    Person(const Person&) = default;
    Person& operator=(const Person&) = default;
    // NO move constructor/assignment declared
};

std::vector<Person> coll;
Person p{"Tina", "Fox"};
coll.push_back(p);                  // OK, copies p
coll.push_back(std::move(p));       // OK, COPIES p (move disabled, fallback enabled)''',

    "person_move_default": '''class Person {
    ...
public:
    ...
    // NO copy constructor declared
    // move constructor/assignment declared:
    Person(Person&&) = default;
    Person& operator=(Person&&) = default;
};

std::vector<Person> coll;
Person p{"Tina", "Fox"};
coll.push_back(p);                  // ERROR: copying disabled
coll.push_back(std::move(p));       // OK, moves p
coll.push_back(Person{"Ben", "Cook"}); // OK, moves temporary into coll''',

    "person_delete_move": '''class Person {
public:
    ...
    // NO copy constructor declared
    // move constructor/assignment declared as deleted:
    Person(Person&&) = delete;
    Person& operator=(Person&&) = delete;
    ...
};

coll.push_back(p);                  // ERROR: copying disabled
coll.push_back(std::move(p));       // ERROR: moving disabled''',

    "person_delete_move_copy": '''class Person {
public:
    ...
    // copy constructor explicitly declared:
    Person(const Person& p) = default;
    Person& operator=(const Person&) = default;
    // move constructor/assignment declared as deleted:
    Person(Person&&) = delete;
    Person& operator=(Person&&) = delete;
    ...
};

coll.push_back(p);                  // OK: copying enabled
coll.push_back(std::move(p));       // ERROR: moving disabled (=delete kills the fallback)''',

    "disable_move": '''class Customer {
    ...
public:
    ...
    Customer(const Customer&) = default;          // disable move semantics
    Customer& operator=(const Customer&) = default; // disable move semantics
};

std::vector<Customer> customers;
...
customers.push_back(createCustomer());        // OK, falls back to copying
customers.push_back(std::move(customers[0])); // OK, falls back to copying''',

    "member_by_member": '''class Customer {           // copying enabled, moving disabled
    ...
public:
    Customer(const Customer&) = default;
    Customer& operator=(const Customer&) = default;
    Customer(Customer&&) = delete;
    Customer& operator=(Customer&&) = delete;
};

class Invoice {
    std::string id;
    Customer cust;
public:
    ...
    // no special member functions
};

Invoice i;
Invoice i1{std::move(i)};   // OK, moves id, COPIES cust''',

    "gen_copy_ctor": '''MyClass(const MyClass& obj) noexcept-specifier
 : Base(obj), value(obj.value) {
}''',

    "gen_move_ctor": '''MyClass(MyClass&& obj) noexcept-specifier
 : Base(std::move(obj)), value(std::move(obj.value)) {
}''',

    "gen_copy_assign": '''MyClass& operator= (const MyClass& obj) noexcept-specifier {
    Base::operator=(obj);   // perform assignments for base class members
    value = obj.value;      // assign new members
    return *this;
}''',

    "gen_move_assign": '''MyClass& operator= (MyClass&& obj) noexcept-specifier {
    Base::operator=(std::move(obj)); // move assign base class members
    value = std::move(obj.value);    // move assign new members
    return *this;
}''',
}

CH3_BLOCKS = {
    "customer_hpp": ("basics/customer.hpp", "An ordinary class with movable members (book p. 35–36)", CH3_CODE["customer_hpp"]),
    "customer_members": ("basics/customer.hpp", "Two potentially expensive members (book p. 36)", CH3_CODE["customer_members"]),
    "customer1": ("basics/customer1.cpp", "Copying and moving a Customer (book p. 36–37)", CH3_CODE["customer1"]),
    "customer1_out": ("Output", "Typical output — moved-from c (book p. 37–38)", CH3_CODE["customer1_out"]),
    "cheap_usage": ("basics/customer2.cpp", "Automatic move makes these cheap (book p. 38)", CH3_CODE["cheap_usage"]),
    "empty_dtor": ("destructor.cpp", "Even an empty/defaulted destructor disables moves (book p. 39)", CH3_CODE["empty_dtor"]),
    "poly_base": ("base.hpp", "Polymorphic base classes have no generated moves (book p. 39)", CH3_CODE["poly_base"]),
    "customerimpl_hpp": ("basics/customerimpl.hpp", "Explicit copy and move special members (book p. 40–41)", CH3_CODE["customerimpl_hpp"]),
    "copy_ctor": ("basics/customerimpl.hpp", "3.2.1 Copy constructor (book p. 42)", CH3_CODE["copy_ctor"]),
    "move_ctor": ("basics/customerimpl.hpp", "3.2.2 Move constructor (book p. 42–43)", CH3_CODE["move_ctor"]),
    "insert_twice": ("insert-twice.cpp", "Move semantics is NOT passed through (book p. 43)", CH3_CODE["insert_twice"]),
    "copy_assign": ("basics/customerimpl.hpp", "3.2.3 Copy assignment (book p. 43–44)", CH3_CODE["copy_assign"]),
    "move_assign": ("basics/customerimpl.hpp", "3.2.4 Move assignment (book p. 44)", CH3_CODE["move_assign"]),
    "self_move": ("self-move.cpp", "Direct and indirect self-move (book p. 45)", CH3_CODE["self_move"]),
    "self_check": ("customer.hpp", "Optional self-assignment check (book p. 45)", CH3_CODE["self_check"]),
    "customerimpl_cpp": ("basics/customerimpl.cpp", "Test program: initialization + sort (book p. 46)", CH3_CODE["customerimpl_cpp"]),
    "init_output": ("Output", "Initialization output (book p. 46–47)", CH3_CODE["init_output"]),
    "sort_output": ("Output", "Sorting output (book p. 47–48)", CH3_CODE["sort_output"]),
    "person_default": ("person.hpp", "3.3.2 By default: copying AND moving (book p. 50)", CH3_CODE["person_default"]),
    "person_copy_default": ("person.hpp", "3.3.3 Declared copying disables moving (book p. 50–51)", CH3_CODE["person_copy_default"]),
    "person_move_default": ("person.hpp", "3.3.4 Declared moving disables copying (book p. 51)", CH3_CODE["person_move_default"]),
    "person_delete_move": ("person.hpp", "3.3.5 Deleting moving makes no sense (book p. 52)", CH3_CODE["person_delete_move"]),
    "person_delete_move_copy": ("person.hpp", "Deleting move also kills the fallback (book p. 52)", CH3_CODE["person_delete_move_copy"]),
    "disable_move": ("customer.hpp", "3.3.6 Disabling move while keeping copy (book p. 53)", CH3_CODE["disable_move"]),
    "member_by_member": ("invoice.hpp", "3.3.7 Generated move decides per member (book p. 54)", CH3_CODE["member_by_member"]),
    "gen_copy_ctor": ("MyClass", "3.3.8 Generated copy constructor (book p. 55)", CH3_CODE["gen_copy_ctor"]),
    "gen_move_ctor": ("MyClass", "3.3.8 Generated move constructor (book p. 55)", CH3_CODE["gen_move_ctor"]),
    "gen_copy_assign": ("MyClass", "3.3.8 Generated copy assignment (book p. 56)", CH3_CODE["gen_copy_assign"]),
    "gen_move_assign": ("MyClass", "3.3.8 Generated move assignment (book p. 56)", CH3_CODE["gen_move_assign"]),
}

# Figure 3.1 matrix: user-declared member -> [default ctor, copy ctor, copy assign,
#                                             move ctor, move assign, destructor]
# D=defaulted, U=user declared, X=undeclared, F=undeclared (fallback enabled),
# N=undeclared (fallback disabled), DL=deleted
CH3_MATRIX = [
    {"row": "nothing", "code": "// no special member functions declared",
     "cells": ["D", "D", "D", "D", "D", "D"],
     "note": "Both copying and moving are generated automatically. This is the normal, desirable case."},
    {"row": "any constructor", "code": "Person(const std::string&, const std::string&);",
     "cells": ["X", "D", "D", "D", "D", "D"],
     "note": "Any user-defined constructor suppresses the implicit default constructor, but copy/move operations are still generated."},
    {"row": "default constructor", "code": "Person() = default;",
     "cells": ["U", "D", "D", "D", "D", "D"],
     "note": "Copying and moving are still generated automatically."},
    {"row": "copy constructor", "code": "Person(const Person&) = default;",
     "cells": ["X", "U", "D", "F", "F", "D"],
     "note": "Move operations are NOT generated; requesting a move falls back to copying (§3.3.3)."},
    {"row": "copy assignment", "code": "Person& operator=(const Person&) = default;",
     "cells": ["D", "D", "U", "F", "F", "D"],
     "note": "Move operations are NOT generated; requesting a move falls back to copying."},
    {"row": "move constructor", "code": "Person(Person&&) = default;",
     "cells": ["X", "DL", "DL", "U", "N", "D"],
     "note": "Copy operations are deleted → move-only type (§3.3.4). Move assignment is not generated and fallback is disabled."},
    {"row": "move assignment", "code": "Person& operator=(Person&&) = default;",
     "cells": ["D", "DL", "DL", "N", "U", "D"],
     "note": "Copy operations are deleted → move-only type. Move constructor is not generated and fallback is disabled."},
    {"row": "destructor", "code": "~Person() = default;   // user-declared!",
     "cells": ["D", "D", "D", "F", "F", "U"],
     "note": "Even a defaulted destructor disables generated move operations; moves fall back to copies (§3.1.1)."},
]

CH3_MEMBERS = [
    ("id", "std::string", "move", "moved — std::string has a move constructor"),
    ("values", "std::vector<int>", "move", "moved — std::vector has a move constructor"),
    ("count", "int", "copy (trivial)", "plain value copy — there is nothing to optimize"),
    ("cust", "Customer (copy-only, move = delete)", "copy", "copied — generated move falls back to copy (§3.3.7)"),
    ("handle", "std::unique_ptr<int> (move-only)", "move", "moved — copy-only types would make the class move-only"),
]

CH3_FIXTURE = {
    "program": {
        "key": "ch3_run", "label": "demo_ch3.cpp — compiled & executed",
        "cmd": "g++ -std=c++17 -O0 demo_ch3.cpp -o demo_ch3",
        "output": '=== Chapter 3 live demo: move semantics in classes ===\n\n[3.1] Ordinary class: automatic move support (type traits)\n  CustomerAuto: copy_constructible=1, move_constructible=1\n  CustomerWithDtor (~Customer() = default): copy_constructible=1, move_constructible=1\n    (CustomerWithDtor is move_constructible only via the COPY fallback!)\n  MoveOnly (move = default, copy = delete): copy_constructible=0, move_constructible=1\n\n[3.1 + 3.3.6] std::move() on a class with user-declared destructor\n  CustomerAuto: moved-from x.getName() =  (valid, unspecified)\n  CustomerWithDtor: after std::move(y), y.getName() = "Wolfgang Amadeus Mozart" (copied!)\n\n[3.2.2] Move semantics is NOT passed through\n  coll[0] = "hello", coll[1] = "hello", moved-from s is valid\n\n[3.2.5] Initialization of 12 Customers + std::sort()\n    MOVE TestCustomer -5\n    MOVE TestCustomer -4\n    COPY TestCustomer -5\n    MOVE TestCustomer -3\n    COPY TestCustomer -5\n    COPY TestCustomer -4\n    MOVE TestCustomer -2\n    MOVE TestCustomer -1\n    COPY TestCustomer -5\n    COPY TestCustomer -4\n    COPY TestCustomer -3\n    COPY TestCustomer -2\n    MOVE TestCustomer 0\n    MOVE TestCustomer 1\n    MOVE TestCustomer 2\n    MOVE TestCustomer 3\n    COPY TestCustomer -5\n    COPY TestCustomer -4\n    COPY TestCustomer -3\n    COPY TestCustomer -2\n    COPY TestCustomer -1\n    COPY TestCustomer 0\n    COPY TestCustomer 1\n    COPY TestCustomer 2\n    MOVE TestCustomer 4\n    MOVE TestCustomer 5\n    MOVE TestCustomer 6\n  after init: copies=15, moves=12 (copies come from vector reallocation: noexcept missing)\n    MOVE TestCustomer -4\n    MOVEASSIGN TestCustomer -5\n    MOVEASSIGN TestCustomer -4\n    MOVE TestCustomer -3\n    MOVEASSIGN TestCustomer -5\n    MOVEASSIGN TestCustomer -4\n    MOVEASSIGN TestCustomer -3\n    MOVE TestCustomer -2\n    MOVEASSIGN TestCustomer -5\n    MOVEASSIGN TestCustomer -4\n    MOVEASSIGN TestCustomer -3\n    MOVEASSIGN TestCustomer -2\n    MOVE TestCustomer -1\n    MOVEASSIGN TestCustomer -5\n    MOVEASSIGN TestCustomer -4\n    MOVEASSIGN TestCustomer -3\n    MOVEASSIGN TestCustomer -2\n    MOVEASSIGN TestCustomer -1\n    MOVE TestCustomer 0\n    MOVEASSIGN TestCustomer 0\n    MOVE TestCustomer 1\n    MOVEASSIGN TestCustomer 1\n    MOVE TestCustomer 2\n    MOVEASSIGN TestCustomer 2\n    MOVE TestCustomer 3\n    MOVEASSIGN TestCustomer 3\n    MOVE TestCustomer 4\n    MOVEASSIGN TestCustomer 4\n    MOVE TestCustomer 5\n    MOVEASSIGN TestCustomer 5\n    MOVE TestCustomer 6\n    MOVEASSIGN TestCustomer 6\n  after sort: copies=0, moves=11, moveAssigns=21, copyAssigns=0\n  12 init MOVE + 11 sort MOVE + 21 MOVEASSIGN = 44 moves replacing copies (book p. 48)\n\n[3.2.5 + noexcept note] reserve(20) + noexcept move constructor\n  after init: copies=0, moves=12\n\n[3.2.4] Self-move assignment\n    MOVEASSIGN GNU\'s Not Unix\n  after c = std::move(c): valid, name.size() = 0 (unspecified when move ops are user-defined)\n\n[3.3.7] Generated move decides member by member\n  moved Invoice: id = "INV-42" (moved string), cust = "Acme Corp" (copied: its type has no move)\n  source i: id is valid (unspecified), cust = "Acme Corp" (still intact)\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_COPY_MOVEONLY", "label": "coll.push_back(m); — copying a move-only type",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_COPY_MOVEONLY demo_ch3_errors.cpp",
         "output": """/usr/include/c++/12/bits/new_allocator.h:175:11: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'
In file included from demo_ch3_errors.cpp:30:19:
demo_ch3_errors.cpp:30:19: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'
note: declared here
   11 |     MoveOnly(const MoveOnly&) = delete;
      |     ^~~~~~~~"""},
        {"key": "CASE_DELETED_MOVE", "label": "coll.push_back(std::move(n)); — calling a deleted move ctor",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_DELETED_MOVE demo_ch3_errors.cpp",
         "output": """/usr/include/c++/12/bits/new_allocator.h:175:11: error: use of deleted function 'NoMove::NoMove(NoMove&&)'
In file included from demo_ch3_errors.cpp:38:19:
demo_ch3_errors.cpp:38:19: error: use of deleted function 'NoMove::NoMove(NoMove&&)'
note: declared here
   20 |     NoMove(NoMove&&) = delete;
      |     ^~~~~~"""},
    ],
}


CHAPTER3_HTML = r'''
<section id="ch3" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 3</span>
  <h2>Move Semantics in Classes</h2>
  <p>Book pp. 35–58 · Automatic move support, implementing special copy/move members, exact generation rules, and the Rule of Five or Three.</p>
  <div class="badges">
    <span class="badge"><b>29</b> code listings embedded</span>
    <span class="badge"><b>1</b> original book figure (Figure 3.1)</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>This chapter shows how classes benefit from move semantics, when the compiler generates move operations for you, when it does not, and how to implement them explicitly.</p>
</section>

<section id="ch3-ordinary">
<h3>3.1 Move Semantics in Ordinary Classes</h3>
<p>Consider an ordinary class with two potentially expensive members — a <code>std::string</code> and a <code>std::vector&lt;int&gt;</code>. Copying either allocates heap memory:</p>
__CH3_CUSTOMER_HPP__
__CH3_CUSTOMER_MEMBERS__
<p>A vector of strings or another expensive element type would be even costlier to copy. The good news: <strong>since C++11, the compiler usually generates a move constructor and a move assignment operator automatically</strong>, moving each member. Hence returning a local <code>Customer</code>, passing an unnamed or temporary <code>Customer</code>, or passing one marked with <code>std::move()</code> all use move semantics (if not optimized away).</p>
__CH3_CUSTOMER1__
__CH3_CUSTOMER1_OUT__
<p>Note that the moved-from <code>c</code> is <em>valid but unspecified</em>: it typically becomes <code>[: ]</code> because moving away both members is the fastest implementation, but other values are permitted. The book's <code>basics/customer2.cpp</code> also shows that returning a local <code>Customer</code> and pushing the returned value is cheap.</p>
__CH3_CHEAP_USAGE__
<h4>3.1.1 When is Move Semantics Automatically Enabled in Classes?</h4>
<p>Generated move operations optimize normal copying member by member. If a class has changed copy/assignment/destruction behavior, generated moves might do the wrong thing, so automatic generation is disabled when <strong>any of these is user-declared</strong>: copy constructor, copy assignment operator, another move operation, or destructor. “User-declared” includes <code>= default</code>:</p>
__CH3_EMPTY_DTOR__
<div class="callout"><span class="k">Guideline</span><p>Do <b>not</b> declare or implement a destructor if there is no specific need — even <code>~Customer() = default;</code> disables automatic move semantics (copy is used as fallback). This also applies to polymorphic base classes:</p></div>
__CH3_POLY_BASE__
<p>That only disables moves for members declared in the base class; derived classes still get generated move operations if they declare none of the special members.</p>
<h4>3.1.2 When Generated Move Operations Are Broken</h4>
<p>Generated moves can break invariants even though generated copies work: (1) members with restricted values or interdependent values (e.g., <code>Customer</code>'s <code>assert(!name.empty())</code> can be violated by a moved-from empty name), (2) members with reference semantics (pointers, smart pointers), and (3) types with no default-constructed state. In all these cases the moved-from object might become invalid or its destructor might fail.</p>
</section>

<section id="ch3-impl">
<h3>3.2 Implementing Special Copy/Move Member Functions</h3>
<p>Implementing move members follows the same pattern as copy members: take a non-<code>const</code> rvalue reference and decide where to optimize copying by moving members. Here is the book's instrumented <code>Customer</code> that prints every operation:</p>
__CH3_CUSTOMERIMPL_HPP__
<h4>3.2.1 Copy Constructor</h4>
__CH3_COPY_CTOR__
<p>The generated copy constructor simply copies all members; here we only add a print statement.</p>
<h4>3.2.2 Move Constructor</h4>
__CH3_MOVE_CTOR__
<div class="callout green"><span class="k">Move semantics is NOT passed through</span><p>The parameter <code>cust</code> is an rvalue reference, but inside the function it behaves like any non-<code>const</code> named object. You <b>must</b> mark each member with <code>std::move()</code> — otherwise the members are merely copied. This is a feature: you might need the value more than once, as in the book's <code>insertTwice</code>:</p></div>
__CH3_INSERT_TWICE__
<p>Also note that the move constructor cannot print <code>cust.name</code> (it may already have been moved away); it prints the new object's <code>name</code>. And you should usually declare manually implemented move operations <code>noexcept</code> (covered in the book's <code>noexcept</code> chapter) so vector reallocations can move instead of copy.</p>
<h4>3.2.3 Copy Assignment Operator</h4>
__CH3_COPY_ASSIGN__
<h4>3.2.4 Move Assignment Operator</h4>
__CH3_MOVE_ASSIGN__
<p>Again, the member-wise <code>std::move()</code> is essential; the function returns <code>*this</code> for chaining. Self-move can happen directly or indirectly:</p>
__CH3_SELF_MOVE__
<p>Standard library types leave a valid but unspecified state on self-move. A self-check is cheap and preserves the value, but does not help with recursive structures (assigning a child to a parent), and the C++ Core Guidelines call it a “one-in-a-million problem”. In most cases you can follow the standard library guarantee instead:</p>
__CH3_SELF_CHECK__
<h4>3.2.5 Using the Special Copy/Move Member Functions</h4>
__CH3_CUSTOMERIMPL_CPP__
<p>Initialization creates a temporary for each element (a <code>MOVE</code>) and reallocates the vector at capacities 1 → 2 → 4 → 8 → 16, copying existing elements because the move constructor lacks <code>noexcept</code>:</p>
__CH3_INIT_OUTPUT__
<p>Sorting by name uses only moves (<code>MOVE</code> for temporaries, <code>MOVEASSIGN</code> for assignments):</p>
__CH3_SORT_OUTPUT__
<div class="callout green"><span class="k">The Number of Copies Saved (book p. 48)</span><p>For just 12 customers, move semantics turns <b>44 expensive element copies into cheap moves</b> (12 in initialization + 11 <code>MOVE</code> + 21 <code>MOVEASSIGN</code> during sorting); for 10,000 customers that is over 150,000 saved copies, each formerly costing up to two memory allocations. Calling <code>coll.reserve(20)</code> and adding <code>noexcept</code> to the move operations removes the remaining reallocation copies as well.</p></div>
</section>

<section id="ch3-rules">
<h3>3.3 Rules for Special Member Functions</h3>
<h4>3.3.1 Special Member Functions &amp; Figure 3.1</h4>
<p>The C++ standard defines <strong>six</strong> special member functions: default constructor, copy constructor, copy assignment, move constructor (C++11), move assignment (C++11), and destructor. The “Rule of Five” talks about the last five because the default constructor behaves differently. Figure 3.1 (adapted from Howard Hinnant) summarizes exactly which ones are generated:</p>
__FIG_CH3_RULES__
<p>Two basic rules jump out: (1) copy members and the destructor disable move support, though a move request still falls back to copying; (2) declared move members delete copying and the other move operation, producing move-only types.</p>
<h4>3.3.2 By Default, We Have Copying and Moving</h4>
__CH3_PERSON_DEFAULT__
<h4>3.3.3 Declared Copying Disables Moving (Fallback Enabled)</h4>
<p><code>= default</code> is a <em>user-declaration</em> and is not the same as declaring nothing at all:</p>
__CH3_PERSON_COPY_DEFAULT__
<h4>3.3.4 Declared Moving Disables Copying</h4>
<p>Declaring either move operation (implemented, <code>= default</code>, or <code>= delete</code>) deletes the copy operations, creating a <strong>move-only type</strong> — useful for owning/handling resources without copying (e.g., <code>std::unique_ptr&lt;&gt;</code>, streams, threads):</p>
__CH3_PERSON_MOVE_DEFAULT__
<h4>3.3.5 Deleting Moving Makes No Sense</h4>
<p>Deleting a move operation disables both moving and copying (the fallback is suppressed):</p>
__CH3_PERSON_DELETE_MOVE__
<p>Deleting moves while defaulting copies only enables copying and breaks any <code>std::move()</code>:</p>
__CH3_PERSON_DELETE_MOVE_COPY__
<div class="callout"><span class="k">Guideline (book p. 53)</span><p><strong>Never <code>=delete</code> a special move member function.</strong> If you want to disable both copying and moving, deleting the copy operations is enough and far less confusing.</p></div>
<h4>3.3.6 Disabling Move Semantics with Enabled Copy Semantics</h4>
<p>The right way to keep copying but disable moving is to default the copy constructor and copy assignment without declaring any move operations:</p>
__CH3_DISABLE_MOVE__
<p>Add a big comment explaining why, since this deliberately breaks the Rule of Five (you cannot also declare the move operations).</p>
<h4>3.3.7 Moving for Members with Disabled Move Semantics</h4>
<p>Generated move operations decide <strong>member by member</strong>: if a member cannot be moved (even because its move is explicitly deleted), it is copied instead if copy is possible:</p>
__CH3_MEMBER_BY_MEMBER__
<h4>3.3.8 Exact Rules for Generated Special Member Functions</h4>
<p>For a class <code>MyClass : public Base</code> with member <code>MyType value</code>, the generated operations behave as follows:</p>
<div class="table-wrap">
<table>
<tr><th>Operation</th><th>Generated when</th><th>Behavior</th></tr>
<tr><td>Copy constructor</td><td>No move ctor and no move assignment user-declared</td><td><code>Base(obj)</code>, then copy each member</td></tr>
<tr><td>Move constructor</td><td>No copy ctor, no copy assignment, no move assignment, no destructor user-declared</td><td><code>Base(std::move(obj))</code>, then <code>std::move()</code> each member</td></tr>
<tr><td>Copy assignment</td><td>No move ctor and no move assignment user-declared</td><td><code>Base::operator=(obj)</code>, then assign each member</td></tr>
<tr><td>Move assignment</td><td>No copy ctor, no move ctor, no copy assignment, no destructor user-declared</td><td><code>Base::operator=(std::move(obj))</code>, then move assign each member</td></tr>
</table>
</div>
__CH3_GEN_COPY_CTOR__
__CH3_GEN_MOVE_CTOR__
__CH3_GEN_COPY_ASSIGN__
__CH3_GEN_MOVE_ASSIGN__
<p>All four generated operations get a conditional <code>noexcept</code> if every operation they call provides it. Generated assignment operators do not check for self-assignment. Marking <code>obj</code> with <code>std::move()</code> for the base class does not destroy derived members — a base class cannot see them, so <code>value</code> can still be moved afterwards. The default constructor is only generated if no other constructor is declared, so declaring a move constructor also suppresses it.</p>
</section>

<section id="ch3-ruleof">
<h3>3.4 The Rule of Five or Three</h3>
<p>Before C++11, the <strong>Rule of Three</strong> said: declare all three of copy constructor, copy assignment, and destructor — or none. Since C++11, the <strong>Rule of Five</strong> adds move constructor and move assignment: if you declare one of the five (implemented, <code>= default</code>, or <code>= delete</code>), declare all five.</p>
<div class="callout blue"><span class="k">The author's refinement: Rule of Five or Three</span><p>Treat it as a reminder to think carefully about all five operations, not a mechanical rule. Blindly adding <code>= default</code> move operations just to satisfy the rule is dangerous. If you do not understand the implications, consider only the three copy/destructor operations; if in doubt, disable move semantics by defaulting the copy operations (§3.3.6).</p></div>
</section>

<section id="ch3-summary">
<h3>3.5 Summary</h3>
<div class="callout green"><span class="k">Chapter 3 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Move semantics is <b>not passed through</b>: inside a move constructor/assignment you must explicitly <code>std::move()</code> each member.</li>
  <li>For every class, move constructor and move assignment are automatically generated unless a user declaration prevents it; generated moves operate member by member.</li>
  <li>User-declaring a copy constructor, copy assignment, or destructor disables automatic move support (moves fall back to copies). This does not affect derived classes.</li>
  <li>User-declaring a move constructor or move assignment disables copying → move-only type.</li>
  <li><b>Never <code>=delete</code> a special move member function</b> — delete the copy operations instead.</li>
  <li>Do not declare a destructor without a specific need; there is no general need in classes derived from a polymorphic base class.</li>
</ul></div>
</section>

<section id="ch3-lab">
<h3>Live Demo · Special Member Function Generator</h3>
<p>Select a user declaration to see the exact consequences from <strong>Figure 3.1</strong> (click “Check result”), then explore how a generated move constructor decides <em>member by member</em> (§3.3.7).</p>
<div class="demo-shell">
  <div class="demo-top"><span class="status">Part A · Which special member functions are generated?</span><span class="status" id="ch3-lab-tag">Figure 3.1, book p. 49</span></div>
  <div class="seg" id="ch3-rows" style="flex-wrap:wrap"></div>
  <div class="step-code" id="ch3-row-code" style="min-height:56px;margin-top:14px"></div>
  <div class="table-wrap" style="margin-top:12px"><table id="ch3-gen-table"></table></div>
  <div class="resolve-box" id="ch3-row-note"></div>
  <div class="demo-top" style="margin-top:22px"><span class="status">Part B · Generated move constructor: member-by-member decision</span></div>
  <div class="arg-list" id="ch3-members" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr))"></div>
  <div class="step-code" id="ch3-member-code" style="min-height:70px;margin-top:12px"></div>
  <div class="resolve-box" id="ch3-member-note"></div>
</div>
</section>

<section id="ch3-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p>Compile and run <a href="/demo_ch3.cpp" target="_blank" rel="noopener"><code>demo_ch3.cpp</code></a> — it reproduces the book's 12-<code>Customer</code> initialization and sort (44 moves replacing copies), shows automatic vs. disabled move support, move semantics not passing through, self-move, and member-by-member moves. Also inspect two compile-time errors from <a href="/demo_ch3_errors.cpp" target="_blank" rel="noopener"><code>demo_ch3_errors.cpp</code></a>.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch3-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch3-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch3-tabs"></div>
  <div class="real-cmd" id="ch3-cmd"></div>
  <pre class="real-out" id="ch3-out"></pre>
</div>
</section>
'''

CH4_CODE = {
    "avoid_names": '''MyType x{42, "hello"};
foo(x);                 // x not used afterwards

// better (move semantics enabled automatically):
foo(MyType{42, "hello"});

// if you need a name, mark it explicitly:
foo(std::move(x));''',

    "names_unavoidable": '''std::string str{getData()};
...
coll1.push_back(str);              // copy (still need the value of str)
coll2.push_back(std::move(str));   // move (no longer need the value of str)

// or a loop where the object must have a name:
std::string line;
while (std::getline(myStream, line)) {
    coll.push_back(std::move(line)); // move (no longer need the value of line)
}''',

    "bad_return": '''std::string foo()
{
    std::string s;
    ...
    return std::move(s);   // BAD: disables NRVO, forces a move/copy
}

std::string foo()
{
    std::string s;
    ...
    return s;              // best performance (NRVO or move)
}''',

    "redundant_move": '''std::string s{createString()};              // OK
std::string s{std::move(createString())};   // BAD: already a temporary''',

    "initclassic_hpp": '''#include <string>

class Person {
private:
    std::string first;   // first name
    std::string last;    // last name
public:
    Person(const std::string& f, const std::string& l)
     : first{f}, last{l} {
    }
    ...
};''',

    "nonconst_lref": '''class Person {
    ...
    Person(std::string& f, std::string& l)
     : first{std::move(f)}, last{std::move(l)} {
    }
    ...
};

Person p{"Ben", "Cook"};
// ERROR: cannot bind a non-const lvalue reference to a temporary''',

    "initmove_hpp": '''#include <string>

class Person {
private:
    std::string first;   // first name
    std::string last;    // last name
public:
    Person(std::string f, std::string l)
     : first{std::move(f)}, last{std::move(l)} {
    }
    ...
};''',

    "initmove_usage": '''std::string name1{"Jane"}, name2{"White"};
...
Person p{name1, name2};
// OK, copy names into parameters and move them to the members

std::string firstname{"Jane"};
...
Person p{std::move(firstname), getLastnameAsString()};
// OK, move names via parameters to members (no allocation at all)''',

    "init_rref": '''class Person {
    ...
    Person(std::string&& f, std::string&& l)
     : first{std::move(f)}, last{std::move(l)} {
    }
    ...
};

Person p1{"Ben", "Cook"};           // OK
std::string name1{"Jane"}, name2{"White"};
Person p2{name1, name2};            // ERROR: can't pass named lvalues to &&''',

    "four_overloads": '''class Person {
    ...
    Person(const std::string& f, const std::string& l)
     : first{f}, last{l} {}
    Person(const std::string& f, std::string&& l)
     : first{f}, last{std::move(l)} {}
    Person(std::string&& f, const std::string& l)
     : first{std::move(f)}, last{l} {}
    Person(std::string&& f, std::string&& l)
     : first{std::move(f)}, last{std::move(l)} {}
    ...
};''',

    "initall_hpp": '''#include <string>

class Person {
private:
    std::string first;   // first name
    std::string last;    // last name
public:
    Person(const std::string& f, const std::string& l)
     : first{f}, last{l} {}
    Person(const std::string& f, std::string&& l)
     : first{f}, last{std::move(l)} {}
    Person(std::string&& f, const std::string& l)
     : first{std::move(f)}, last{l} {}
    Person(std::string&& f, std::string&& l)
     : first{std::move(f)}, last{std::move(l)} {}
    Person(const char* f, const char* l)
     : first{f}, last{l} {}
    Person(const char* f, const std::string& l)
     : first{f}, last{l} {}
    Person(const char* f, std::string&& l)
     : first{f}, last{std::move(l)} {}
    Person(const std::string& f, const char* l)
     : first{f}, last{l} {}
    Person(std::string&& f, const char* l)
     : first{std::move(f)}, last{l} {}
};''',

    "initmeasure_hpp": '''#include <chrono>

// measure num initializations of whatever is currently defined as Person:
std::chrono::nanoseconds measure(int num)
{
    std::chrono::nanoseconds totalDur{0};
    for (int i = 0; i < num; ++i) {
        std::string fname = "a firstname a bit too long for SSO";
        std::string lname = "a lastname a bit too long for SSO";
        auto t0 = std::chrono::steady_clock::now();
        Person p1{"a firstname too long for SSO", "a lastname too long for SSO"};
        Person p2{fname, lname};
        Person p3{std::move(fname), std::move(lname)};
        auto t1 = std::chrono::steady_clock::now();
        totalDur += t1 - t0;
    }
    return totalDur;
}''',

    "initmeasure_main": '''#include "initclassic.hpp"
#include "initmeasure.hpp"
#include <iostream>
#include <cstdlib>   // for std::atoi()

int main(int argc, const char** argv)
{
    int num = 1000;
    if (argc > 1) num = std::atoi(argv[1]);
    measure(5);   // warm up
    std::chrono::nanoseconds nsDur{measure(num)};
    std::chrono::duration<double, std::milli> msDur{nsDur};
    std::cout << num << " iterations take:\\n" << msDur.count() << "ms\\n";
    std::cout << "3 inits take on average:\\n" << nsDur.count() / num << "ns\\n";
}''',

    "big_array": '''class Person {
private:
    std::string name;
    std::array<double, 10000> values;  // move can't optimize here
public:
    ...
};''',

    "byval_string_vector": '''class Person {
private:
    std::string name;
    std::vector<std::string> values;
public:
    Person(std::string n, std::vector<std::string> v)
     : name{std::move(n)}, values{std::move(v)} {
    }
    ...
};''',

    "overload_array": '''class Person {
private:
    std::string name;
    std::array<std::string, 1000> values;
public:
    Person(std::string n, const std::array<std::string, 1000>& v)
     : name{std::move(n)}, values{v} {}
    Person(std::string n, std::array<std::string, 1000>&& v)
     : name{std::move(n)}, values{std::move(v)} {}
    ...
};''',

    "setter_byval": '''void setFirstname(std::string s) {   // take by value
    first = std::move(s);            // and move
}

Person p{"Ben", "Cook"};
std::string name1{"Ann"}, name2{"Constantin Alexander"};
p.setFirstname(name1); p.setFirstname(name2);
p.setFirstname(name1); p.setFirstname(name2);
// 4 allocations: a new temporary parameter every call''',

    "setter_byref": '''void setFirstname(const std::string& s) {  // take by reference
    first = s;                            // and assign
}
// No temporary string; assignment only allocates if capacity is exceeded.''',

    "setter_overloaded": '''void setFirstname(const std::string& s) { first = s; }
void setFirstname(std::string&& s) { first = std::move(s); }

// Still risky: move assignment may shrink capacity:
Person p{"Ben", "Cook"};
p.setFirstname("Constantin Alexander"); // allocates enough memory
p.setFirstname("Ann");                  // reduces capacity
p.setFirstname("Constantin Alexander"); // has to allocate again''',

    "add_value": '''// better: pass by value and move to CREATE A NEW ELEMENT:
void addValue(std::string s) {
    values.push_back(std::move(s));
}''',

    "geoobj_simple": '''class GeoObj {
public:
    virtual void draw() const = 0;   // pure virtual API
    virtual ~GeoObj() = default;     // disables move semantics for name
    ...
    // other special member functions due to the problem of slicing
};

class GeoObj {
protected:
    std::string name;                // expensive member in the base class
public:
    virtual void draw() const = 0;
    virtual ~GeoObj() = default;     // disables move semantics for name
    ...
};''',

    "slicing": '''Circle c1{ ... }, c2{ ... };
GeoObj& geoRef{c1};
geoRef = c2;
// OOPS: uses GeoObj::operator=() and assigns NO Circle members''',

    "geoobj_full": '''class GeoObj {
protected:
    std::string name;
    GeoObj(std::string n)
     : name{std::move(n)} {
    }
public:
    virtual void draw() const = 0;
    virtual ~GeoObj() = default;        // would disable move semantics for name
protected:
    // enable copy and move semantics (callable only for derived classes):
    GeoObj(const GeoObj&) = default;
    GeoObj(GeoObj&&) = default;
    // disable assignment operator (due to the problem of slicing):
    GeoObj& operator= (GeoObj&&) = delete;
    GeoObj& operator= (const GeoObj&) = delete;
};''',

    "polygon_hpp": '''class Polygon : public GeoObj {
protected:
    std::vector<Coord> points;
public:
    Polygon(std::string s, std::initializer_list<Coord> = {});
    virtual void draw() const override;
};

// OOPS: do NOT declare a destructor in the derived class:
class Polygon : public GeoObj {
protected:
    std::vector<Coord> points;
public:
    ...
    virtual ~Polygon() = default;  // disables move semantics for points
};''',

    "polygon_cpp": '''#include "geoobj.hpp"
#include "polygon.hpp"

int main()
{
    Polygon p0{"Poly1", {Coord{1,1}, Coord{1,9}, Coord{9,9}, Coord{9,1}}};
    Polygon p1{p0};                 // copy
    Polygon p2{std::move(p0)};      // move
    p0.draw();
    p1.draw();
    p2.draw();
}

// Output:
// polygon '' over
// polygon 'Poly1' over (1,1) (1,9) (9,9) (9,1)
// polygon 'Poly1' over (1,1) (1,9) (9,9) (9,1)''',
}

CH4_BLOCKS = {
    "avoid_names": ("guideline.cpp", "Avoid objects with names (book p. 59–60)", CH4_CODE["avoid_names"]),
    "names_unavoidable": ("guideline.cpp", "When names cannot be avoided (book p. 60)", CH4_CODE["names_unavoidable"]),
    "bad_return": ("return.cpp", "Never std::move() a local return value (book p. 60–61)", CH4_CODE["bad_return"]),
    "redundant_move": ("temporary.cpp", "Redundant std::move() on a temporary (book p. 61)", CH4_CODE["redundant_move"]),
    "initclassic_hpp": ("basics/initclassic.hpp", "4.3.1 Classical const& constructor (book p. 61)", CH4_CODE["initclassic_hpp"]),
    "nonconst_lref": ("person.cpp", "Why not non-const lvalue references? (book p. 63)", CH4_CODE["nonconst_lref"]),
    "initmove_hpp": ("basics/initmove.hpp", "4.3.2 Pass by value and move (book p. 63–64)", CH4_CODE["initmove_hpp"]),
    "initmove_usage": ("usage.cpp", "All argument kinds with one constructor (book p. 65)", CH4_CODE["initmove_usage"]),
    "init_rref": ("person.cpp", "4.3.3 Constructor taking rvalue references (book p. 66, 68)", CH4_CODE["init_rref"]),
    "four_overloads": ("person.cpp", "Four const& / && overloads (book p. 68)", CH4_CODE["four_overloads"]),
    "initall_hpp": ("basics/initall.hpp", "Nine overloads incl. const char* (book p. 69)", CH4_CODE["initall_hpp"]),
    "initmeasure_hpp": ("basics/initmeasure.hpp", "Benchmark harness (book p. 70)", CH4_CODE["initmeasure_hpp"]),
    "initmeasure_main": ("basics/initclassicperf.cpp", "Benchmark main (book p. 71)", CH4_CODE["initmeasure_main"]),
    "big_array": ("person.cpp", "Member with expensive move (book p. 72)", CH4_CODE["big_array"]),
    "byval_string_vector": ("person.cpp", "Recommended: string + vector (book p. 72)", CH4_CODE["byval_string_vector"]),
    "overload_array": ("person.cpp", "Recommended: array member → overload (book p. 72–73)", CH4_CODE["overload_array"]),
    "setter_byval": ("person.cpp", "4.3.6 By-value setter (book p. 73–74)", CH4_CODE["setter_byval"]),
    "setter_byref": ("person.cpp", "Traditional const& setter (book p. 74)", CH4_CODE["setter_byref"]),
    "setter_overloaded": ("person.cpp", "Overloaded setter and capacity trap (book p. 74–75)", CH4_CODE["setter_overloaded"]),
    "add_value": ("person.cpp", "Creating a new element: pass by value + move (book p. 75)", CH4_CODE["add_value"]),
    "geoobj_simple": ("geoobj.hpp", "4.4.1 Polymorphic base and expensive member (book p. 75–76)", CH4_CODE["geoobj_simple"]),
    "slicing": ("slicing.cpp", "The slicing problem (book p. 76)", CH4_CODE["slicing"]),
    "geoobj_full": ("poly/geoobj.hpp", "Slicing-safe polymorphic base with moves (book p. 76–77)", CH4_CODE["geoobj_full"]),
    "polygon_hpp": ("poly/polygon.hpp", "4.4.2 Derived class — no destructor! (book p. 77)", CH4_CODE["polygon_hpp"]),
    "polygon_cpp": ("poly/polygon.cpp", "Copying and moving a Polygon (book p. 78)", CH4_CODE["polygon_cpp"]),
}

# Interactive member-initialization cost lab (§4.3, assuming no SSO)
CH4_STRATEGIES = {
    "classic": "const T& (classical)",
    "byval": "T by value + std::move",
    "rref": "T&& only",
    "four": "4 overloads (const& / &&)",
    "nine": "9 overloads (incl. const char*)",
}
CH4_ARG_KINDS = {
    "literals": 'Person p{"Ben", "Cook"};   // two string literals',
    "lvalues": 'std::string f{"Ben"}, l{"Cook"};\nPerson p{f, l};   // two existing strings',
    "moved": 'std::string f{"Ben"}, l{"Cook"};\nPerson p{std::move(f), std::move(l)};',
    "mixed": 'std::string l{"Cook"};\nPerson p{"Ben", l};   // literal + existing string',
}
# (status, allocations, copies, moves, explanation)
CH4_OUTCOMES = {
    "classic": {
        "literals": ("ok", 4, 2, 0, "Two temporary strings are created from the literals, then both members <b>deep-copy</b> them: <b>4 allocations</b> although only 2 are needed. The temporaries are destroyed at the end of the constructor."),
        "lvalues": ("ok", 2, 2, 0, "No temporaries are created; both members deep-copy the passed strings. The <code>const</code> parameters are objects with names and cannot be moved."),
        "moved": ("ok", 2, 2, 0, "<code>std::move()</code> has <b>no effect</b>: the parameters are <code>const</code>, so members still deep-copy (2 allocations)."),
        "mixed": ("ok", 3, 2, 0, "The literal creates one temporary string (1 allocation), which is copied into <code>first</code> (1 allocation), and <code>l</code> is copied into <code>last</code> (1 allocation)."),
    },
    "byval": {
        "literals": ("ok", 2, 0, 2, "The literals directly initialize the by-value parameters (1 allocation each); <code>std::move()</code> moves them into the members — <b>no copies</b>."),
        "lvalues": ("ok", 2, 2, 2, "Lvalues are copied into the parameters (2 allocations, 2 copies), then moved into the members (2 cheap moves). One constructor handles every case."),
        "moved": ("ok", 0, 0, 4, "<code>std::move()</code> moves arguments into the parameters (2 moves), then into the members (2 moves) — <b>zero allocations</b>."),
        "mixed": ("ok", 2, 1, 2, "Literal → parameter (1 allocation), lvalue → parameter (1 allocation, 1 copy), then 2 moves into members."),
    },
    "rref": {
        "literals": ("ok", 2, 0, 2, "Literals create two temporaries bound to <code>std::string&amp;&amp;</code>; the members steal their buffers (2 allocations, 2 moves)."),
        "lvalues": ("err", 0, 0, 0, "<b>ERROR:</b> a named lvalue cannot bind to <code>std::string&amp;&amp;</code>. This constructor rejects existing strings whose values are still needed."),
        "moved": ("ok", 0, 0, 2, "Both <code>std::move()</code> arguments bind to <code>&amp;&amp;</code> and their buffers are stolen — <b>zero allocations</b>."),
        "mixed": ("err", 0, 0, 0, "<b>ERROR:</b> the named lvalue <code>l</code> cannot bind to <code>std::string&amp;&amp;</code>."),
    },
    "four": {
        "literals": ("ok", 2, 0, 2, "Selects the <code>(&amp;&amp;, &amp;&amp;)</code> overload: 2 temporary strings created and moved into members."),
        "lvalues": ("ok", 2, 2, 0, "Selects the <code>(const&amp;, const&amp;)</code> overload: 2 deep copies, no moves."),
        "moved": ("ok", 0, 0, 2, "Selects <code>(&amp;&amp;, &amp;&amp;)</code>: both buffers stolen, zero allocations."),
        "mixed": ("ok", 2, 1, 1, "Selects <code>(&amp;&amp;, const&amp;)</code>: <code>first</code> steals the literal's temporary (1 alloc + 1 move), <code>last</code> copies <code>l</code> (1 alloc + 1 copy)."),
    },
    "nine": {
        "literals": ("ok", 2, 0, 0, "Selects <code>(const char*, const char*)</code>: members are constructed <b>directly</b> from the pointers — 2 allocations, <b>no copies and no moves</b>."),
        "lvalues": ("ok", 2, 2, 0, "Selects <code>(const string&amp;, const string&amp;)</code>: 2 deep copies."),
        "moved": ("ok", 0, 0, 2, "Selects <code>(&amp;&amp;, &amp;&amp;)</code>: zero allocations."),
        "mixed": ("ok", 2, 1, 0, "Selects <code>(const char*, const string&amp;)</code>: <code>first</code> is built directly from the literal, <code>last</code> copies <code>l</code>."),
    },
}

CH4_FIXTURE = {
    "program": {
        "key": "ch4_run", "label": "demo_ch4.cpp — compiled & executed",
        "cmd": "g++ -std=c++17 -O0 demo_ch4.cpp -o demo_ch4",
        "output": '=== Chapter 4 live demo: how to benefit from move semantics ===\n\n[4.3.4] Measuring member initialization (1 Person, 2 TrackedStr members)\n  Argument kind: literals\n    const T& (classical): allocations=4, copies=2, moves=0 (global new=4)\n    by value + std::move: allocations=2, copies=0, moves=2 (global new=2)\n    T&& only: allocations=2, copies=0, moves=2 (global new=2)\n    4 const&/&& overloads: allocations=2, copies=0, moves=2 (global new=2)\n    9 overloads incl. const char*: allocations=2, copies=0, moves=0 (global new=2)\n  Argument kind: lvalue strings\n    const T& (classical): allocations=2, copies=2, moves=0 (global new=2)\n    by value + std::move: allocations=2, copies=2, moves=2 (global new=2)\n    4 const&/&& overloads: allocations=2, copies=2, moves=0 (global new=2)\n    9 overloads incl. const char*: allocations=2, copies=2, moves=0 (global new=2)\n  Argument kind: std::move(strings)\n    const T& (classical): allocations=2, copies=2, moves=0 (global new=2)\n    by value + std::move: allocations=0, copies=0, moves=4 (global new=0)\n    T&& only: allocations=0, copies=0, moves=2 (global new=0)\n    4 const&/&& overloads: allocations=0, copies=0, moves=2 (global new=0)\n    9 overloads incl. const char*: allocations=0, copies=0, moves=2 (global new=0)\n\n[4.3.6] Setters: updating an existing string (4 assignments)\n    setFirstname(std::string) + std::move: global new = 4 (new parameter each call)\n    setFirstname(const std::string&):       global new = 0 (reuses existing capacity)\n\n[4.4] Polymorphic base + derived (slicing-safe, moves enabled)\n    Polygon move_constructible=1, copy_constructible=1, move_assignable=0\n    Polygon p2{std::move(p0)}: allocations=0, copies=0, moves=1 (global new=0)\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_NONCONST_LREF", "label": "PersonNonConstRef p{\"Ben\", \"Cook\"}; — non-const T& cannot bind temporaries",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_NONCONST_LREF demo_ch4_errors.cpp",
         "output": """demo_ch4_errors.cpp: In function 'void test()':
demo_ch4_errors.cpp:39:25: error: cannot bind non-const lvalue reference of type 'std::string&' {aka 'std::__cxx11::basic_string<char>&'} to an rvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   39 |     PersonNonConstRef p{"Ben", "Cook"};  // ERROR: non-const T& cannot bind to temporaries
      |                         ^~~~~"""},
        {"key": "CASE_RREF_LVALUE", "label": "PersonRRef p{name1, name2}; — T&& cannot bind named lvalues",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_RREF_LVALUE demo_ch4_errors.cpp",
         "output": """demo_ch4_errors.cpp: In function 'void test()':
demo_ch4_errors.cpp:47:18: error: cannot bind rvalue reference of type 'std::string&&' {aka 'std::__cxx11::basic_string<char>&&'} to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   47 |     PersonRRef p{name1, name2};          // ERROR: T&& cannot bind to named lvalues
      |                  ^~~~~~"""},
        {"key": "CASE_SLICING_ASSIGN", "label": "geoRef = c2; — base assignment deleted to prevent slicing",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_SLICING_ASSIGN demo_ch4_errors.cpp",
         "output": """demo_ch4_errors.cpp: In function 'void test()':
demo_ch4_errors.cpp:56:14: error: use of deleted function 'GeoObj& GeoObj::operator=(const GeoObj&)'
   56 |     geoRef = c2;                         // ERROR: base assignment deleted to prevent slicing
      |              ^"""},
    ],
}


CHAPTER4_HTML = r'''
<section id="ch4" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 4</span>
  <h2>How to Benefit From Move Semantics</h2>
  <p>Book pp. 59–78 · Guidelines for application code, member initialization strategies, setters, and polymorphic class hierarchies.</p>
  <div class="badges">
    <span class="badge"><b>25</b> code listings embedded</span>
    <span class="badge"><b>7</b> original book figures (pp. 62–65)</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Most programmers benefit from move semantics automatically, but small changes in style unlock more. The author notes that even years after C++11 these guidelines were not widely known, and making them state of the art was one reason for writing this book.</p>
</section>

<section id="ch4-avoid">
<h3>4.1 Avoid Objects with Names</h3>
<p>Compilers automatically switch to move semantics when a value comes from an object at the end of its lifetime: an unnamed temporary, or a local object returned by value. Therefore the first guideline is <strong>avoid objects with names</strong> — let the compiler do the work instead of writing <code>std::move()</code>:</p>
__CH4_AVOID_NAMES__
<p>Readability and maintainability still matter: if a single complex statement is worse, use multiple statements and mark the named object with <code>std::move()</code> when you no longer need it (and copying might be expensive).</p>
<h4>4.1.1 When You Cannot Avoid Using Names</h4>
<p>Two typical cases force a name: using an object multiple times, and loop/parameter variables reused on each iteration:</p>
__CH4_NAMES_UNAVOIDABLE__
</section>

<section id="ch4-unnecessary">
<h3>4.2 Avoid Unnecessary <code>std::move()</code></h3>
<p>Returning a local object by value <em>already</em> uses move semantics (or NRVO). Adding <code>std::move(s)</code> in a <code>return</code> statement is harmful: <code>std::move(s)</code> is an expression of type <code>std::string&amp;&amp;</code> that no longer matches the return type, so it <strong>disables NRVO</strong> and forces a move or even a copy:</p>
__CH4_BAD_RETURN__
<p>Similarly, marking an already-unnamed temporary with <code>std::move()</code> is redundant:</p>
__CH4_REDUNDANT_MOVE__
<p>Compilers can warn about these mistakes: gcc offers <code>-Wpessimizing-move</code> (in <code>-Wall</code>) and <code>-Wredundant-move</code> (in <code>-Wextra</code>). Exceptions where <code>std::move()</code> in a <code>return</code> is appropriate include moving out a member or returning an rvalue-reference parameter.</p>
</section>

<section id="ch4-init">
<h3>4.3 Initialize Members with Move Semantics</h3>
<p>Even trivial classes with <code>std::string</code> or container members can benefit substantially from how constructor parameters are declared.</p>
<h4>4.3.1 Initialize Members the Classical Way</h4>
__CH4_INITCLASSIC_HPP__
<p>For <code>Person p{"Ben", "Cook"};</code>, the <code>const std::string&amp;</code> parameters do not match string literals, so two temporary <code>std::string</code>s are created (2 allocations). <code>first{f}</code> and <code>last{l}</code> then <em>deep-copy</em> them (2 more allocations) because the parameters have names and are <code>const</code>. Finally the temporaries are destroyed:</p>
__FIG_C4_1__
__FIG_C4_2__
__FIG_C4_3__
<p><strong>Why not non-<code>const</code> lvalue references?</strong> They cannot bind to the temporary strings generated from literals:</p>
__CH4_NONCONST_LREF__
<h4>4.3.2 Initialize Members via Moved Parameters Passed by Value</h4>
<p>Take each parameter <strong>by value</strong> and <code>std::move()</code> it into the member. One constructor handles every argument kind with only one allocation per argument:</p>
__CH4_INITMOVE_HPP__
__FIG_C4_4__
__FIG_C4_5__
__FIG_C4_6__
__FIG_C4_7__
__CH4_INITMOVE_USAGE__
<p>Passing lvalues copies into the parameters and moves into the members; passing <code>std::move()</code> strings moves twice and performs <b>zero allocations</b>. Provided moves are cheap, this single constructor is simple and efficient.</p>
<h4>4.3.3 Initialize Members via Rvalue References</h4>
<p>Alternatively, take <code>std::string&amp;&amp;</code> parameters (the diagrams above apply equally here) — but this constructor cannot accept named lvalues:</p>
__CH4_INIT_RREF__
<p>Supporting all four combinations of lvalue and rvalue requires four constructors:</p>
__CH4_FOUR_OVERLOADS__
<p>Taking string literals as <code>const char*</code> avoids even the moves for literal arguments, at the cost of nine constructors (<code>basics/initall.hpp</code>):</p>
__CH4_INITALL_HPP__
<h4>4.3.4 Compare the Different Approaches</h4>
<p>The book benchmarks three initializations with long strings (to avoid SSO) — literals, lvalue strings, and <code>std::move()</code> strings — using <code>basics/initmeasure.hpp</code>:</p>
__CH4_INITMEASURE_HPP__
__CH4_INITMEASURE_MAIN__
<p>Results across three platforms/compilers: classical <code>const&amp;</code> is significantly slower (up to a factor of 2); there is <em>no big difference</em> between the 9-overload version and the single by-value-and-move constructor. With short strings (SSO) all approaches are close, though <code>const&amp;</code> still has a slight drawback with good optimization. Caveat: if a member is expensive to <em>move</em> too (e.g. <code>std::array&lt;double, 10000&gt;</code>), passing it by value copies it twice:</p>
__CH4_BIG_ARRAY__
<h4>4.3.5 Summary for Member Initialization</h4>
<p>For members where move semantics makes a significant difference (strings, containers, classes containing them):</p>
<ul>
  <li><b>Take by value and move</b> for cheap moves — one constructor, easiest to maintain (though it performs more moves than strictly necessary).</li>
  <li><b>Overload for <code>const&amp;</code> and <code>&amp;&amp;</code></b> when moves might be significant (e.g. arrays of strings):</li>
</ul>
__CH4_BYVAL_STRING_VECTOR__
__CH4_OVERLOAD_ARRAY__
<h4>4.3.6 Should We Now Always Pass by Value and Move?</h4>
<p><strong>No.</strong> The strategy pays off only when <em>creating and initializing a new value</em>. For <em>updating an existing value</em> (e.g. setters), it is counterproductive: a new parameter is allocated on every call, whereas a <code>const&amp;</code> setter reuses the member's existing capacity:</p>
__CH4_SETTER_BYVAL__
__CH4_SETTER_BYREF__
<p>Even overloading a setter with <code>&amp;&amp;</code> can backfire, because move assignment may shrink capacity, causing reallocation on the next long assignment:</p>
__CH4_SETTER_OVERLOADED__
<p>By contrast, adding a <em>new</em> element to a container is a new value — pass by value and move:</p>
__CH4_ADD_VALUE__
</section>

<section id="ch4-hierarchies">
<h3>4.4 Move Semantics in Class Hierarchies</h3>
<h4>4.4.1 Implementing a Polymorphic Base Class</h4>
<p>A polymorphic base class has a <code>virtual</code> destructor, which disables generated move operations for its members — often protected to prevent slicing:</p>
__CH4_GEOOBJ_SIMPLE__
<p>If the base has an expensive member like <code>std::string name</code>, that member will not be moved unless you explicitly default the move operations. Because copying via a base reference causes <strong>slicing</strong> (assigning only base members), assignment operators should be deleted:</p>
__CH4_SLICING__
<p>The recommended slicing-safe base with moves re-enabled (protected, for derived classes only):</p>
__CH4_GEOOBJ_FULL__
<h4>4.4.2 Implementing a Polymorphic Derived Class</h4>
<p>A derived class normally needs <strong>no</strong> special member declarations — in particular do <em>not</em> redeclare the destructor, or you disable generated moves for the derived members:</p>
__CH4_POLYGON_HPP__
__CH4_POLYGON_CPP__
<p>Both <code>name</code> (base) and <code>points</code> (derived) are moved from <code>p0</code> into <code>p2</code>, leaving <code>p0</code> in a valid but unspecified state. If you must implement <code>Polygon</code>'s move constructor manually, take care with its <code>noexcept</code> condition.</p>
</section>

<section id="ch4-summary">
<h3>4.5 Summary</h3>
<div class="callout green"><span class="k">Chapter 4 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Avoid objects with names; pass unnamed temporaries instead, or use <code>std::move()</code> when a name is unavoidable and the value is no longer needed.</li>
  <li>Avoid unnecessary <code>std::move()</code> — especially never <code>return std::move(local);</code>, which disables NRVO.</li>
  <li>Constructors initializing members from cheaply movable parameters should take them <b>by value and move</b> into the members; overload for <code>&amp;&amp;</code> when moves are expensive.</li>
  <li>Use “by value and move” when <b>creating new values</b> (constructors, adding new container elements), <b>not</b> when updating existing values (setters: prefer <code>const T&amp;</code>).</li>
  <li>Do not declare a virtual destructor in derived classes unless you must implement it — it disables generated moves for derived members.</li>
</ul></div>
</section>

<section id="ch4-lab">
<h3>Live Demo · Member-Initialization Cost Simulator</h3>
<p>Compare the five constructor strategies from §4.3 for two <code>std::string</code> members (assuming no SSO). Pick a strategy and argument kind to see allocations, deep copies, moves, and the reason behind them.</p>
<div class="demo-shell">
  <div class="demo-top"><span class="status">Strategy →</span><span class="status" id="ch4-lab-tag">§4.3 · long strings, no SSO</span></div>
  <div class="seg" id="ch4-strategies" style="flex-wrap:wrap"></div>
  <div class="lbl-mini" style="margin-top:16px">Argument expression →</div>
  <div class="arg-list" id="ch4-args" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))"></div>
  <div class="step-code" id="ch4-arg-code" style="min-height:64px;margin-top:14px"></div>
  <div class="counters" style="margin-top:14px">
    <div class="counter hi"><span class="n" id="ch4-c-alloc">0</span><span class="l">Heap allocations</span></div>
    <div class="counter"><span class="n" id="ch4-c-copy">0</span><span class="l">String deep copies</span></div>
    <div class="counter ok"><span class="n" id="ch4-c-move">0</span><span class="l">String moves</span></div>
    <div class="counter"><span class="n" id="ch4-c-status">OK</span><span class="l">Compiles?</span></div>
  </div>
  <div class="resolve-box" id="ch4-explain"></div>
</div>
</section>

<section id="ch4-realdemo">
<h3>Live Demo · Real Measured C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch4.cpp" target="_blank" rel="noopener"><code>demo_ch4.cpp</code></a> instruments a string class (long strings to bypass SSO) and actually measures all five member-initialization strategies from §4.3.4, the setter capacity trap from §4.3.6, and move support in the slicing-safe polymorphic hierarchy from §4.4. Three snippets in <a href="/demo_ch4_errors.cpp" target="_blank" rel="noopener"><code>demo_ch4_errors.cpp</code></a> prove the compile-time restrictions.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch4-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch4-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch4-tabs"></div>
  <div class="real-cmd" id="ch4-cmd"></div>
  <pre class="real-out" id="ch4-out"></pre>
</div>
</section>
'''

CH5_CODE = {
    "get_byval": '''class Person
{
private:
    std::string name;
public:
    ...
    std::string getName() const {   // do NOT return by value with const
        return name;
    }
};

// Safe, but each call might copy the name:
std::vector<Person> coll;
...
for (const auto& person : coll) {
    if (person.getName().empty()) {   // OOPS: copies the name
        std::cout << "found empty name\\n";
    }
}''',

    "get_byref": '''class Person
{
private:
    std::string name;
public:
    ...
    const std::string& getName() const {
        return name;
    }
};''',

    "lifetime_trap": '''for (char c : returnPersonByValue().getName()) {
    // OOPS: undefined behavior
    if (c == ' ') { ... }
}

// Equivalent expansion of the range-based for loop:
reference range = returnPersonByValue().getName();
// OOPS: returned temporary PERSON is destroyed here
for (auto pos = range.begin(), end = range.end(); pos != end; ++pos) {
    char c = *pos;
    ...
}''',

    "get_both": '''class Person
{
private:
    std::string name;
public:
    ...
    std::string getName() && {   // when we no longer need the value
        return std::move(name);  // we steal and return by value
    }
    const std::string& getName() const& {  // in all other cases
        return name;                       // we give access to the member
    }
};''',

    "get_usage": '''Person p{"Ben"};
std::cout << p.getName();                       // 1) fast (returns reference)
std::cout << returnPersonByValue().getName();   // 2) fast (uses move())

std::vector<Person> coll;
...
for (const auto& person : coll) {
    if (person.getName().empty()) {             // 3) fast (returns reference)
        std::cout << "found empty name\\n";
    }
}
for (char c : returnPersonByValue().getName()) { // 4) safe and fast (uses move())
    if (c == ' ') { ... }
}''',

    "move_member_call": '''void foo()
{
    Person p{ ... };
    ...
    coll.push_back(p.getName());                // calls getName() const&
    ...
    coll.push_back(std::move(p).getName());     // calls getName() &&
    (OK, p no longer used)
}''',

    "const_qual": '''class C {
public:
    ...
    void foo();         // foo() for non-const objects
    void foo() const;   // foo() for const objects
};''',

    "refqual_cpp": '''#include <iostream>

class C {
public:
    void foo() const&  { std::cout << "foo() const&\\n"; }
    void foo() &&      { std::cout << "foo() &&\\n"; }
    void foo() &       { std::cout << "foo() &\\n"; }
    void foo() const&& { std::cout << "foo() const&&\\n"; }
};

int main()
{
    C x;
    x.foo();                 // calls foo() &
    C{}.foo();               // calls foo() &&
    std::move(x).foo();      // calls foo() &&
    const C cx;
    cx.foo();                // calls foo() const&
    std::move(cx).foo();     // calls foo() const&&
}''',

    "mixed_qual_err": '''class C {
public:
    void foo() &&;
    void foo() const;
    // ERROR: can't overload by both reference and value qualifiers
};''',

    "string_assign": '''namespace std {
template<typename charT, ... >
class basic_string {
public:
    ...
    constexpr basic_string& operator=(const basic_string& str);
    constexpr basic_string& operator=(basic_string&& str) noexcept( ... );
    constexpr basic_string& operator=(const charT* s);
    ...
};
}

std::string getString();
getString() = "hello";     // OK (accidental assignment to a temporary)
foo(getString() = "");     // passes string instead of bool''',

    "string_assign_qualified": '''namespace std {
template<typename charT, ... >
class basic_string {
public:
    ...
    constexpr basic_string& operator=(const basic_string& str) &;
    constexpr basic_string& operator=(basic_string&& str) & noexcept( ... );
    constexpr basic_string& operator=(const charT* s) &;
    ...
};
}

getString() = "hello";     // ERROR
foo(getString() = "");     // ERROR''',

    "optional_bug": '''std::optional<int> getValue();
if (getValue() = 0) {      // OOPS: compiles although = is used instead of ==
    ...
}''',

    "mytype_assign": '''class MyType {
public:
    ...
    // disable assigning value to temporary objects:
    MyType& operator=(const MyType& str) & =default;
    MyType& operator=(MyType&& str) & =default;
    // because this disables the copy/move constructor, also:
    MyType(const MyType&) =default;
    MyType(MyType&&) =default;
    ...
};''',

    "string_access": '''namespace std {
template<typename charT, ... >
class basic_string {
public:
    ...
    constexpr const charT& operator[](size_type pos) const;
    constexpr charT&       operator[](size_type pos);
    constexpr const charT& at(size_type n) const;
    constexpr charT&       at(size_type n);
    constexpr const charT& front() const;
    constexpr charT&       front();
    constexpr const charT& back() const;
    constexpr charT&       back();
    ...
};
}''',

    "string_access_qualified": '''namespace std {
template<typename charT, ... >
class basic_string {
public:
    ...
    constexpr const charT& operator[](size_type pos) const&;
    constexpr charT&       operator[](size_type pos) &;
    constexpr charT        operator[](size_type pos) &&;
    constexpr const charT& at(size_type n) const&;
    constexpr charT&       at(size_type n) &;
    constexpr charT        at(size_type n) &&;
    constexpr const charT& front() const&;
    constexpr charT&       front() &;
    constexpr charT        front() &&;
    constexpr const charT& back() const&;
    constexpr charT&       back() &;
    constexpr charT        back() &&;
    ...
};
}''',
}

CH5_BLOCKS = {
    "get_byval": ("getters.cpp", "5.1.1 Return by value — safe but may copy (book p. 79–80)", CH5_CODE["get_byval"]),
    "get_byref": ("getters.cpp", "5.1.2 Return by const reference — fast but risky (book p. 80)", CH5_CODE["get_byref"]),
    "lifetime_trap": ("lifetime.cpp", "Dangling reference in a range-based for loop (book p. 80–81)", CH5_CODE["lifetime_trap"]),
    "get_both": ("getters.cpp", "5.1.3 The solution: overload on && and const& (book p. 81)", CH5_CODE["get_both"]),
    "get_usage": ("getters.cpp", "Both fast and safe in all four cases (book p. 82)", CH5_CODE["get_usage"]),
    "move_member_call": ("member-call.cpp", "std::move() when calling a member function (book p. 82–83)", CH5_CODE["move_member_call"]),
    "const_qual": ("qualifiers.cpp", "const / non-const qualification since C++98 (book p. 83)", CH5_CODE["const_qual"]),
    "refqual_cpp": ("basics/refqual.cpp", "5.2 All four reference qualifiers (book p. 83–84)", CH5_CODE["refqual_cpp"]),
    "mixed_qual_err": ("qualifiers.cpp", "Cannot mix reference and no-ref qualifiers (book p. 84)", CH5_CODE["mixed_qual_err"]),
    "string_assign": ("<string>", "5.3.1 Assignment operators today (book p. 85)", CH5_CODE["string_assign"]),
    "string_assign_qualified": ("<string>", "&-qualified assignment prevents the bug (book p. 85)", CH5_CODE["string_assign_qualified"]),
    "optional_bug": ("optional-bug.cpp", "= instead of == on a temporary optional (book p. 85)", CH5_CODE["optional_bug"]),
    "mytype_assign": ("mytype.hpp", "&-qualified assignment in your own class (book p. 86)", CH5_CODE["mytype_assign"]),
    "string_access": ("<string>", "5.3.2 Accessors returning references today (book p. 86)", CH5_CODE["string_access"]),
    "string_access_qualified": ("<string>", "Better: const& / & / && accessors (book p. 87)", CH5_CODE["string_access_qualified"]),
}

# Interactive reference-qualifier lab (§5.1.3 + §5.2 + §5.3.1)
CH5_OBJECTS = {
    "x": "C x;  x.foo()  <span class='muted'>// non-const lvalue</span>",
    "cx": "const C cx;  cx.foo()  <span class='muted'>// const lvalue</span>",
    "tmp": "C{}.foo()  <span class='muted'>// non-const temporary</span>",
    "mx": "std::move(x).foo()  <span class='muted'>// non-const xvalue</span>",
    "mcx": "std::move(cx).foo()  <span class='muted'>// const xvalue</span>",
}
CH5_PRESETS = {
    "four": {
        "sig": "void foo() const&;\nvoid foo() &;\nvoid foo() &&;\nvoid foo() const&&;",
        "ref": "Book §5.2 · basics/refqual.cpp",
        "out": {
            "x": ("foo() &", "ok", "Non-const named lvalue → <code>&amp;</code> overload."),
            "cx": ("foo() const&", "ok", "Const lvalue → <code>const&amp;</code> overload."),
            "tmp": ("foo() &&", "ok", "Unnamed temporary → <code>&amp;&amp;</code> overload; may steal its value."),
            "mx": ("foo() &&", "ok", "<code>std::move(x)</code> → <code>&amp;&amp;</code> overload; may steal, leave <code>x</code> valid."),
            "mcx": ("foo() const&&", "ok", "Const rvalue → <code>const&amp;&amp;</code> overload; read-only."),
        },
    },
    "getter": {
        "sig": "std::string getName() &&;          // steal member\nconst std::string& getName() const&;  // give access",
        "ref": "Book §5.1.3 · safe & fast getters",
        "out": {
            "x": ("const& → reference", "ok", "Fast: returns a <code>const std::string&amp;</code> to the member — <b>no copy</b>."),
            "cx": ("const& → reference", "ok", "Fast: returns a <code>const std::string&amp;</code> — <b>no copy</b>."),
            "tmp": ("&& → moved value", "move", "Temporary is about to die: steals <code>name</code> into a by-value return — <b>no allocation</b>, and safe in range-based for loops."),
            "mx": ("&& → moved value", "move", "<code>std::move(p).getName()</code> steals the member into a value; <code>p</code> is valid but unspecified. Useful with <code>push_back()</code>."),
            "mcx": ("const& → reference", "ok", "A <code>const</code> object cannot be moved, so the <code>const&amp;</code> fallback returns a reference (lifetime risk if the object is a temporary!)."),
        },
    },
    "assign": {
        "sig": "MyType& operator=(const MyType&) & = default;\nMyType& operator=(MyType&&) & = default;   // lvalues ONLY",
        "ref": "Book §5.3.1 · prevent assignment to temporaries",
        "out": {
            "x": ("OK", "ok", "Named lvalue on the left-hand side → assignment allowed."),
            "cx": ("ERROR", "err", "A <code>const</code> object cannot be assigned to."),
            "tmp": ("ERROR", "err", "<code>MyType{} = a;</code> is rejected — regains the fundamental-type rule that rvalues cannot be assignment targets."),
            "mx": ("OK", "ok", "<code>std::move(x)</code> is still an lvalue expression referring to a named object → assignment allowed."),
            "mcx": ("ERROR", "err", "<code>const</code> rvalue cannot be assigned to."),
        },
    },
}

CH5_SAFETY = [
    ("std::string getName() const { return name; }", "SAFE, SLOW", "err", "Copy on every call (2×–100× overhead for long names); just checking <code>empty()</code> allocates."),
    ("const std::string& getName() const { return name; }", "FAST, RISKY", "err", "Dangling reference for <code>for (char c : returnPersonByValue().getName())</code> — undefined behavior."),
    ("getName() && + getName() const&", "SAFE & FAST", "ok", "Named objects return a reference (no copy); temporaries and <code>std::move()</code> objects move out the member by value."),
]

CH5_FIXTURE = {
    "program": {
        "key": "ch5_run", "label": "demo_ch5.cpp — compiled & executed",
        "cmd": "g++ -std=c++17 -O0 demo_ch5.cpp -o demo_ch5",
        "output": '=== Chapter 5 live demo: overloading on reference qualifiers ===\n\n[5.2] All four reference qualifiers (basics/refqual.cpp)\n  x.foo():\n    -> foo() &\n  C{}.foo():\n    -> foo() &&\n  std::move(x).foo():\n    -> foo() &&\n  cx.foo():\n    -> foo() const&\n  std::move(cx).foo():\n    -> foo() const&&\n  returnCByValue().foo():\n    -> foo() &&\n\n[5.1.3] Getter pair: getName() const& vs getName() &&\n  p.getName().str().size() = 37\n    p.getName() [const& -> reference]: copies=0, moves=0, allocations=0\n  returnPersonByValue().getName().str().size() = 37\n    temporary.getName() [&& -> stolen value]: copies=0, moves=1, allocations=1\n  std::move(cp).getName().str().size() = 43\n    std::move(const Person).getName() [const& fallback]: copies=0, moves=0, allocations=0\n\n[5.1.3] std::move(p) when calling a member function\n    coll.push_back(p.getName()): copies=1, moves=0, allocations=1\n    coll.push_back(std::move(p).getName()): copies=0, moves=3, allocations=0\n  after std::move(p).getName(), p is valid but unspecified: size=0\n\n[5.1.3] Range-based for on a temporary: safe with && getter\n  iterated safely over moved-out name; spaces=4\n\n[5.3.1] &-qualified assignment operators\n  assignments to lvalue a succeeded, a.value() = 3\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_ASSIGN_TEMP", "label": "MyType{} = a; — assigning to a temporary with &-qualified operator=",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_ASSIGN_TEMP demo_ch5_errors.cpp",
         "output": """demo_ch5_errors.cpp: In function 'void test()':
demo_ch5_errors.cpp:18:16: error: passing 'MyType' as 'this' argument discards qualifiers [-fpermissive]
   18 |     MyType{} = a;         // ERROR: assignment operators are &-qualified
      |     ^~~~~~~~"""},
        {"key": "CASE_MIXED_QUAL", "label": "void foo() &&; void foo() const; — mixing reference and no-ref qualifiers",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_MIXED_QUAL demo_ch5_errors.cpp",
         "output": """demo_ch5_errors.cpp: In member function 'void C::foo() const':
demo_ch5_errors.cpp:26:10: error: 'void C::foo() const' cannot be overloaded with 'void C::foo() &&'
   26 |     void foo() const;     // ERROR: cannot mix reference and no-ref qualifiers
      |          ^~~"""},
    ],
}


CHAPTER5_HTML = r'''
<section id="ch5" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 5</span>
  <h2>Overloading on Reference Qualifiers</h2>
  <p>Book pp. 79–87 · Answering “should getters return by value or by const reference?” and using ref-qualifiers on member functions and assignment operators.</p>
  <div class="badges">
    <span class="badge"><b>15</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter (code only)</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p><em>Note:</em> Chapter 5 contains no figures in the book — its material is code listings and the reference-qualifier dispatch rules summarized in the interactive lab below.</p>
</section>

<section id="ch5-getters">
<h3>5.1 Return Type of Getters</h3>
<p>Before C++11, getters for expensive members had two options: return by value (safe, but copies) or return by reference (fast, but a lifetime risk). Chapter 5 shows how ref-qualifiers solve this dilemma.</p>
<h4>5.1.1 Return by Value</h4>
__CH5_GET_BYVAL__
<p>Every call may copy the member — a factor of <b>2 to 100</b> slower for long strings (and far worse for images or large collections). Return by value must not be <code>const</code> (§1.4.1), otherwise move semantics is disabled.</p>
<h4>5.1.2 Return by Reference</h4>
__CH5_GET_BYREF__
<p>Faster, but the caller must ensure the owning object outlives the returned reference. A subtle trap is the range-based <code>for</code> loop over a getter of a temporary:</p>
__CH5_LIFETIME_TRAP__
<p><code>range</code> is a reference to <code>getName()</code>'s return value — a reference to a member of a <code>Person</code> that dies at the semicolon. References extend the lifetime of the temporary they directly bind to, <em>not</em> of the object owning a referred-to member. Iterating afterwards is undefined behavior (best case: a core dump).</p>
<h4>5.1.3 Using Move Semantics to Solve the Dilemma</h4>
<p>Overload the getter on the <em>reference qualifier</em> of the implicit object parameter:</p>
__CH5_GET_BOTH__
<ul>
  <li><code>&amp;&amp;</code>: called when the object is about to die or marked with <code>std::move()</code> — <strong>steal</strong> the member and return by value.</li>
  <li><code>const&amp;</code>: fallback for all other cases — return a <code>const</code> reference (no copy).</li>
</ul>
__CH5_GET_USAGE__
<p>Cases 1 and 3 are fast (reference); cases 2 and 4 are fast <em>and</em> safe (the member's buffer is stolen, no new allocation). Note that <code>return std::move(name);</code> is appropriate here: <code>name</code> is a <em>member</em>, whose lifetime does not end with the getter, not a local variable.</p>
<p>This also makes <code>std::move()</code> worthwhile when <strong>calling member functions</strong>:</p>
__CH5_MOVE_MEMBER_CALL__
<p>Instead of copying through a <code>const std::string&amp;</code>, the moved-out name is returned as a non-<code>const</code> value that <code>push_back()</code> can move again. As usual, <code>p</code> is then valid but unspecified. The C++ standard library uses this pattern in <code>std::optional&lt;&gt;</code>.</p>
</section>

<section id="ch5-qualifiers">
<h3>5.2 Overloading on Qualifiers</h3>
<p>Since C++98, member functions could be overloaded on <code>const</code> (qualifying the implicit <code>this</code> object):</p>
__CH5_CONST_QUAL__
<p>With C++11, <em>reference qualifiers</em> on <code>*this</code> add four combinations — <code>&amp;</code>, <code>const&amp;</code>, <code>&amp;&amp;</code>, <code>const&amp;&amp;</code>:</p>
__CH5_REFQUAL_CPP__
<p>Usually only two or three overloads are needed (<code>&amp;&amp;</code>, <code>const&amp;</code>, and optionally <code>&amp;</code>). You <b>cannot</b> mix reference qualifiers with a plain unqualified <code>const</code> overload of the same function:</p>
__CH5_MIXED_QUAL_ERR__
</section>

<section id="ch5-when">
<h3>5.3 When to Use Reference Qualifiers</h3>
<p>Ref-qualifiers let you behave differently when the object is no longer needed — in particular to <strong>prevent modifying temporary objects about to die</strong>.</p>
<h4>5.3.1 Reference Qualifiers for Assignment Operators</h4>
<p>Today's <code>std::string</code> assignment operators allow accidental assignment to a temporary (N2819 proposes changing this):</p>
__CH5_STRING_ASSIGN__
__CH5_OPTIONAL_BUG__
<p>Adding <code>&amp;</code> to the assignment operators rejects such code — giving class types back the fundamental-type property that rvalues cannot be on the left-hand side of <code>=</code>:</p>
__CH5_STRING_ASSIGN_QUALIFIED__
<p>Standard-library changes were rejected for backward compatibility, but you can use this in your own types (and apply it to every member function that modifies an object):</p>
__CH5_MYTYPE_ASSIGN__
<h4>5.3.2 Reference Qualifiers for Other Member Functions</h4>
<p>Reference qualifiers are also valuable for accessors returning references to members, to reduce the risk of dangling references to destroyed temporaries. For <code>std::string</code>, better overloads would be:</p>
__CH5_STRING_ACCESS__
__CH5_STRING_ACCESS_QUALIFIED__
<p>The <code>&amp;&amp;</code> overloads return by value (moving out expensive members) instead of a reference; again, standard changes face backward-compatibility issues, but you should provide these overloads in your own types.</p>
</section>

<section id="ch5-summary">
<h3>5.4 Summary</h3>
<div class="callout green"><span class="k">Chapter 5 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Member functions can be overloaded on reference qualifiers (<code>&amp;</code>, <code>const&amp;</code>, <code>&amp;&amp;</code>, <code>const&amp;&amp;</code>) of the object they are called for.</li>
  <li>Overload getters for expensive members on <code>&amp;&amp;</code> and <code>const&amp;</code> to make them both <b>safe and fast</b>.</li>
  <li>It can make sense to use <code>std::move()</code> even when <em>calling</em> a member function (<code>std::move(p).getName()</code>).</li>
  <li>Use reference qualifiers on assignment operators (<code>&amp;</code>) to prevent assigning to temporary objects.</li>
</ul></div>
</section>

<section id="ch5-lab">
<h3>Live Demo · Reference-Qualifier Dispatch Lab</h3>
<p>Pick an overload set from the book and an object expression to see which member function is selected — or whether the call is rejected at compile time.</p>
<div class="demo-shell">
  <div class="demo-top">
    <div class="seg" id="ch5-presets"></div>
    <span class="status" id="ch5-lab-ref"></span>
  </div>
  <div class="step-code" id="ch5-sig" style="min-height:64px"></div>
  <div class="ch2-lab-grid">
    <div>
      <div class="lbl-mini">Object expression →</div>
      <div class="arg-list" id="ch5-objects"></div>
    </div>
    <div>
      <div class="lbl-mini">Overload resolution result</div>
      <div class="resolve-box" id="ch5-resolve"></div>
      <div class="lbl-mini" style="margin-top:16px">Getter strategy comparison (§5.1)</div>
      <div class="safety-list" id="ch5-safety"></div>
      <div class="safety-note" id="ch5-safety-note"></div>
    </div>
  </div>
</div>
</section>

<section id="ch5-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch5.cpp" target="_blank" rel="noopener"><code>demo_ch5.cpp</code></a> executes <code>basics/refqual.cpp</code>'s four overloads, measures the <code>getName() const&amp;</code> / <code>getName() &amp;&amp;</code> getter pair with an instrumented string, and tests <code>&amp;</code>-qualified assignment operators. Two snippets in <a href="/demo_ch5_errors.cpp" target="_blank" rel="noopener"><code>demo_ch5_errors.cpp</code></a> demonstrate the compile-time restrictions.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch5-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch5-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch5-tabs"></div>
  <div class="real-cmd" id="ch5-cmd"></div>
  <pre class="real-out" id="ch5-out"></pre>
</div>
</section>
'''

CH6_CODE = {
    "assign_ways": '''s = "hello";           // assign "hello"
s.assign(s2);          // assign the state of s2
s.clear();             // assign the empty state
std::cin >> s;         // assign the next word from standard input
std::getline(myfile, s); // assign the next line from a file

std::string row;
while (std::getline(myStream, row)) {
    coll.push_back(std::move(row));   // move the line into the vector
}

foo(std::move(obj));   // pass obj to foo()
obj.clear();           // ensure the object is empty afterwards
draw(std::move(up));   // unique_ptr might or might not give up ownership
up.reset();            // ensure we give up ownership and release the resource''',

    "stack_valid": '''std::stack<int> stk;
...
foo(std::move(stk));   // stk gets unspecified state
stk.push(42);
...
int i = stk.top();
assert(i == 42);       // should never fail''',

    "customer_ok": '''class Customer {
private:
    std::string name;
    std::vector<int> values;
    ...
};

void foo()
{
    Customer c{"Michael Spencer"};
    ...
    process(std::move(c));   // both name and values have valid but unspecified states
    ...
} // destructor of c will clean up name and values (whatever their state is)''',

    "tasks_hpp": '''#include <array>
#include <thread>
class Tasks {
private:
    std::array<std::thread,10> threads;  // array of threads for up to 10 tasks
    int numThreads{0};                   // current number of threads/tasks
public:
    Tasks() = default;
    template <typename T>
    void start(T op) {
        threads[numThreads] = std::thread{std::move(op)};
        ++numThreads;
    }
    ...
    ~Tasks() {                           // wait for all started threads:
        for (int i = 0; i < numThreads; ++i) {
            threads[i].join();
        }
    }
};''',

    "tasks_main": '''#include "tasks.hpp"
#include <iostream>
#include <chrono>
int main()
{
    Tasks ts;
    ts.start([]{
        std::this_thread::sleep_for(std::chrono::seconds{2});
        std::cout << "\\nt1 done" << std::endl;
    });
    ts.start([]{
        std::cout << "\\nt2 done" << std::endl;
    });
}''',

    "tasks_bug": '''class Tasks {
    ...
    // OOPS: enable default move semantics:
    Tasks(Tasks&&) = default;
    Tasks& operator=(Tasks&&) = default;
    ~Tasks() {
        for (int i = 0; i < numThreads; ++i) {
            threads[i].join();   // numThreads copied, threads moved away!
        }
    }
};

// basics/tasksbug.cpp
try {
    Tasks ts;
    ts.start([]{ std::this_thread::sleep_for(std::chrono::seconds{2}); });
    ts.start([]{});
    Tasks other{std::move(ts)};  // OOPS: invalid moved-from ts
}
catch (const std::exception& e) {
    std::cerr << "EXCEPTION: " << e.what() << std::endl;
}''',

    "card": '''class Card {
private:
    std::string value;   // rank + "-of-" + suit
public:
    Card(const std::string& v)
     : value{v} {
        assertValidCard(value);   // ensure the value is always valid
    }
    std::string getValue() const {
        return value;
    }
};

// Generated move leaves deck[0].value empty -> invariant broken:
std::vector<Card> deck;
...
Card c{std::move(deck[0])};
print(deck[0]);          // passing an object with broken invariant''',

    "card_print": '''void print(const Card& c) {
    std::string val{c.getValue()};
    auto pos = val.find("-of-");        // find position (no check)
    std::cout << val.substr(0, pos) << ' '
              << val.substr(pos+4) << '\\n';   // OOPS: possible core dump
}

// Fix option A: disable move semantics (copies become more expensive):
class Card {
    ...
    Card(const Card&) = default;
    Card& operator=(const Card&) = default;
};

// Fix option B: extend the invariant & check in print():
void print(const Card& c) {
    std::string val{c.getValue()};
    auto pos = val.find("-of-");
    if (pos != std::string::npos) {
        std::cout << val.substr(0, pos) << ' ' << val.substr(pos+4) << '\\n';
    } else {
        std::cout << "no value\\n";
    }
}''',

    "intstring_hpp": '''#include <iostream>
#include <string>
class IntString
{
private:
    int val;             // value
    std::string sval;    // cached string representation of the value
public:
    IntString(int i = 0)
     : val{i}, sval{std::to_string(i)} {
    }
    void setValue(int i) {
        val = i;
        sval = std::to_string(i);
    }
    ...
    void dump() const {
        std::cout << " [" << val << "/'" << sval << "']\\n";
    }
};''',

    "intstring_main": '''#include "intstring.hpp"
#include <iostream>
int main()
{
    IntString is1{42};
    IntString is2;
    std::cout << "is1 and is2 before move:\\n";
    is1.dump(); is2.dump();
    is2 = std::move(is1);
    std::cout << "is1 and is2 after move:\\n";
    is1.dump(); is2.dump();
}
// Typical output:
// [42/'42']
// [0/'0']
// [42/'']     <- generated move broke val <-> sval consistency!
// [42/'42']''',

    "sharedint_broken": '''class SharedInt {
private:
    std::shared_ptr<int> sp;
public:
    explicit SharedInt(int val)
     : sp{std::make_shared<int>(val)} {
    }
    std::string asString() const {
        return std::to_string(*sp);   // OOPS: assume there is always an int value
    }
};

SharedInt si1{42};
SharedInt si2{si1};              // si1 and si2 share the value 42
std::cout << si1.asString() << '\\n';  // OK
SharedInt si3{std::move(si1)};   // moves away the allocated memory in si1
std::cout << si1.asString() << '\\n';  // undefined behavior (probably core dump)''',

    "sharedint_fixes": '''// Fix 1: deal with moved-from state inside asString():
std::string asString() const {
    return sp ? std::to_string(*sp) : "";   // fallback value
    // alternatively: if (!sp) throw ...;  or: assert(sp);
}

// Fix 2: disable move semantics (=default copy ctor/assignment):
class SharedInt {
    ...
    SharedInt(const SharedInt&) = default;   // disable move semantics
    SharedInt& operator=(const SharedInt&) = default;
};''',

    "sharedint_hpp": '''#include <memory>
#include <string>
class SharedInt {
private:
    std::shared_ptr<int> sp;
    // special "value" for moved-from objects (inline static needs C++17):
    inline static std::shared_ptr<int> movedFromValue{std::make_shared<int>(0)};
public:
    explicit SharedInt(int val)
     : sp{std::make_shared<int>(val)} {
    }
    std::string asString() const {
        return std::to_string(*sp);   // now safe: never null
    }
    // fix moving special member functions:
    SharedInt (SharedInt&& si)
     : sp{std::move(si.sp)} {
        si.sp = movedFromValue;
    }
    SharedInt& operator= (SharedInt&& si) noexcept {
        if (this != &si) {
            sp = std::move(si.sp);
            si.sp = movedFromValue;
        }
        return *this;
    }
    // enable copying (deleted with user-declared move operations):
    SharedInt (const SharedInt&) = default;
    SharedInt& operator= (const SharedInt&) = default;
};''',
}

CH6_BLOCKS = {
    "assign_ways": ("assign.cpp", "Assigning new values to moved-from objects (book p. 91)", CH6_CODE["assign_ways"]),
    "stack_valid": ("stack.cpp", "std::stack moved-from guarantee (book p. 91–92)", CH6_CODE["stack_valid"]),
    "customer_ok": ("customer.hpp", "6.2.1 Generated moves work when members are assignable/destructible (book p. 93–94)", CH6_CODE["customer_ok"]),
    "tasks_hpp": ("basics/tasks.hpp", "6.2.2 Destructor depends on a member counter (book p. 94–95)", CH6_CODE["tasks_hpp"]),
    "tasks_main": ("basics/tasks.cpp", "Starting tasks (book p. 95)", CH6_CODE["tasks_main"]),
    "tasks_bug": ("basics/tasksbug.hpp / .cpp", "Defaulted moves break the destructor's invariant (book p. 95–96)", CH6_CODE["tasks_bug"]),
    "card": ("basics/card.hpp / .cpp", "6.3.1 Card with a strict invariant (book p. 98)", CH6_CODE["card"]),
    "card_print": ("card.cpp", "Broken print(), disabling moves, relaxing the invariant (book p. 98–99)", CH6_CODE["card_print"]),
    "intstring_hpp": ("basics/intstring.hpp", "6.3.2 Two consistent representations of one value (book p. 100–101)", CH6_CODE["intstring_hpp"]),
    "intstring_main": ("basics/intstring.cpp", "Generated move breaks consistency (book p. 101)", CH6_CODE["intstring_main"]),
    "sharedint_broken": ("sharedint.hpp", "6.3.3 Pointer-like member with an unchecked deref (book p. 102–103)", CH6_CODE["sharedint_broken"]),
    "sharedint_fixes": ("sharedint.hpp", "Fix member functions or disable move semantics (book p. 104)", CH6_CODE["sharedint_fixes"]),
    "sharedint_hpp": ("basics/sharedint.hpp", "Explicit move ops with a movedFromValue fallback (book p. 105–106)", CH6_CODE["sharedint_hpp"]),
}

# Interactive moved-from diagnostic lab (§6.2 + §6.3)
CH6_CLASSES = {
    "std": "std::string / std::vector / std::stack",
    "customer": "Customer { string name; vector<int> values; }",
    "intstring": "IntString { int val; string sval; } (generated move)",
    "card": "Card { string value; assert '-of-' } (generated move)",
    "shared_broken": "SharedInt { shared_ptr<int> sp; *sp } (generated move)",
    "shared_fixed": "SharedInt with movedFromValue (explicit move ops)",
    "tasks": "Tasks { array<thread,10>; int numThreads; ~Tasks joins }",
}
CH6_OPS = ["destructor", "assign new value", "print / getter", "copy or move elsewhere", "std::sort / swap"]
# (status, result, explanation) status: ok | warn | err
CH6_DIAG = {
    "std": {
        "destructor": ("ok", "OK", "The destructor of every standard library type works on moved-from objects."),
        "assign new value": ("ok", "OK", "<code>s = \"hi\"</code>, <code>clear()</code>, <code>getline()</code>, <code>push()</code> all work — valid but unspecified."),
        "print / getter": ("ok", "OK (value unspecified)", "<code>size()</code>, <code>top()</code> after pushing, printing, iterating — all well-defined."),
        "copy or move elsewhere": ("ok", "OK", "You can copy or move a moved-from standard library object; its value is unspecified."),
        "std::sort / swap": ("ok", "OK", "The standard library guarantees its algorithms work with moved-from objects (§6.1.1, Figure 6.1)."),
    },
    "customer": {
        "destructor": ("ok", "OK", "Both members are destructible regardless of their moved-from state."),
        "assign new value": ("ok", "OK", "Assigning a new <code>Customer</code> overwrites both members."),
        "print / getter": ("warn", "Valid but unspecified", "Members are valid strings/vectors, but <code>name</code> may be empty — the class's <code>assert(!name.empty())</code> is not guaranteed!"),
        "copy or move elsewhere": ("ok", "OK", "Members are valid and can be copied/moved again."),
        "std::sort / swap": ("warn", "Invariant risk", "The <code>name</code> invariant can break in a moved-from object; sorting requires comparing moved-from objects."),
    },
    "intstring": {
        "destructor": ("ok", "OK", "<code>int</code> and <code>std::string</code> are destructible."),
        "assign new value": ("ok", "OK", "<code>setValue()</code> restores the <code>val</code> ↔ <code>sval</code> consistency."),
        "print / getter": ("err", "Invariant broken", "Typical generated move leaves <code>[42/'']</code>: the cached string no longer matches <code>val</code>; code assuming at least one digit can fail."),
        "copy or move elsewhere": ("warn", "Copies inconsistent state", "Copying the moved-from object propagates the inconsistent <code>[42/'']</code> state."),
        "std::sort / swap": ("warn", "Invariant broken", "Both <code>swap</code> and <code>std::sort</code> move elements and break the consistency invariant (§6.3.2)."),
    },
    "card": {
        "destructor": ("ok", "OK", "An empty string is destructible."),
        "assign new value": ("ok", "OK", "<code>deck[0] = Card{\"ace-of-hearts\"};</code> restores a valid card."),
        "print / getter": ("err", "Invariant broken / crash", "<code>value</code> is typically empty; <code>find(\"-of-\")</code> returns <code>npos</code> and <code>substr(pos+4)</code> throws <code>std::out_of_range</code>."),
        "copy or move elsewhere": ("warn", "Invalid card copied", "The invalid moved-from card can be copied into other places."),
        "std::sort / swap": ("err", "Invariant broken", "<code>std::sort</code> moves cards, leaving moved-from elements with broken invariants."),
    },
    "shared_broken": {
        "destructor": ("ok", "OK", "A null <code>shared_ptr</code> is destructible."),
        "assign new value": ("ok", "OK", "Assigning a new <code>SharedInt</code> restores <code>sp</code>."),
        "print / getter": ("err", "UNDEFINED BEHAVIOR", "<code>sp</code> becomes null after a move; <code>asString()</code> dereferences <code>*sp</code> unconditionally → likely core dump."),
        "copy or move elsewhere": ("warn", "Null pointer copied", "Copying the moved-from object copies a null <code>sp</code>."),
        "std::sort / swap": ("err", "UNDEFINED BEHAVIOR", "Swapping/sorting moves <code>sp</code> away and leaves null pointers."),
    },
    "shared_fixed": {
        "destructor": ("ok", "OK", "<code>sp</code> always points to <code>movedFromValue</code> (0), never null."),
        "assign new value": ("ok", "OK", "Assigning a new value overwrites <code>sp</code> safely."),
        "print / getter": ("ok", "OK (returns \"0\")", "Explicit move ops assign the static <code>movedFromValue</code> to the source → <code>asString()</code> is well-defined."),
        "copy or move elsewhere": ("ok", "OK", "Copy operations are explicitly <code>= default</code> (necessary after declaring move ops)."),
        "std::sort / swap": ("ok", "OK", "Moved-from objects stay valid; all operations have defined behavior."),
    },
    "tasks": {
        "destructor": ("err", "FATAL / EXCEPTION", "The array of threads is moved (handles become non-joinable) but <code>numThreads</code> is copied → destructor calls <code>join()</code> on non-joinable threads and throws."),
        "assign new value": ("warn", "Risky", "Move assignment has the same inconsistency; a new value must reset <code>numThreads</code> coherently."),
        "print / getter": ("warn", "Inconsistent counter", "<code>numThreads</code> no longer matches the number of joinable threads in the array."),
        "copy or move elsewhere": ("err", "Broken state transferred", "The moved-from <code>Tasks</code> has a dangling <code>numThreads</code> count."),
        "std::sort / swap": ("err", "FATAL", "Any move of <code>Tasks</code> can trigger a throwing destructor."),
    },
}

CH6_FIX_OPTIONS = [
    ("Disable move semantics", "Default the copy constructor and copy assignment (§3.3.6); never =delete the move operations. Simple, but loses move speed (e.g. std::sort copies)."),
    ("Fix the move operations", "Implement move ctor/assignment to leave the source in a valid state (e.g. SharedInt's movedFromValue fallback)."),
    ("Fix / hide broken operations", "Extend the class invariant to include the moved-from state and make all member functions deal with it (e.g. check sp, or check for \"-of-\")."),
    ("Relax and document invariants", "Document preconditions for moved-from objects (or provide a valid()/hasValue() checker), accepting restricted operations."),
    ("Encapsulate in a helper (Rule of Zero)", "Put the coupled members + correct move operations in a helper type so application classes need zero special member functions; prefer std::jthread (C++20) over std::thread."),
]

CH6_FIXTURE = {
    "program": {
        "key": "ch6_run", "label": "demo_ch6.cpp — compiled & executed",
        "cmd": "g++ -std=c++17 -O0 demo_ch6.cpp -o demo_ch6",
        "output": '=== Chapter 6 live demo: moved-from states ===\n\n[6.1.2] Standard library types: valid but unspecified\n  after std::move: s = "a string long enough to allocate on the heap" (size=44)\n  after std::move: stk.top() = 7 (push(42) worked)\n  sorted vector: 1 2 3\n\n[6.3.2] IntString: generated move breaks val <-> sval consistency\n  before move: [42/\'42\']\n [0/\'0\']\n  after move : [42/\'\']\n [42/\'42\']\n  moved-from is1 still destructible/assignable; setValue() restores invariant\n  after setValue(7): [7/\'7\']\n\n[6.3.3] SharedInt: broken vs. fixed moved-from state\n  moved-from SharedIntBroken::hasValue() = 0 -> asStringUnsafe() would dereference nullptr (UB)\n  moved-from SharedIntFixed::asString() = "0" (movedFromValue fallback, no UB)\n  copy asString() = "42", moved-to asString() = "42"\n\n[6.3.1] Card: broken invariant vs. disabled move\n  moved-from CardGenerated::getValue() = "" (invariant \'rank-of-suit\' broken!)\n  print() throws: invalid card value: \'\'\n  CardCopyOnly with std::move: source keeps "queen-of-hearts", copy is "queen-of-hearts"\n\n[6.2.2] Tasks: generated move creates a non-destructible moved-from state\n  destructor threw: join() on a non-joinable task handle -> fix join() with joinable(), implement moves, or disable moves\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_DELETED_MOVE", "label": "SharedIntBroken other{std::move(si)}; — calling a deleted move ctor",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_DELETED_MOVE demo_ch6_errors.cpp",
         "output": """demo_ch6_errors.cpp: In function 'void test()':
demo_ch6_errors.cpp:27:40: error: use of deleted function 'SharedIntBroken::SharedIntBroken(SharedIntBroken&&)'
   27 |     SharedIntBroken other{std::move(si)};  // ERROR: explicitly deleted move ctor
      |                                        ^"""},
        {"key": "CASE_COPY_DISABLED_BY_MOVE", "label": "SharedIntNoDefaultedCopy copy{si}; — copy deleted by declared moves",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_COPY_DISABLED_BY_MOVE demo_ch6_errors.cpp",
         "output": """demo_ch6_errors.cpp: In function 'void test()':
demo_ch6_errors.cpp:35:37: error: use of deleted function 'SharedIntNoDefaultedCopy::SharedIntNoDefaultedCopy(const SharedIntNoDefaultedCopy&)'
   35 |     SharedIntNoDefaultedCopy copy{si};     // ERROR: copy deleted by user-declared move ops
      |                                     ^~~"""},
    ],
}


CHAPTER6_HTML = r'''
<section id="ch6" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 6</span>
  <h2>Moved-From States</h2>
  <p>Book pp. 89–106 · What “valid but unspecified” really requires, when generated moves break invariants, and how to fix them.</p>
  <div class="badges">
    <span class="badge"><b>13</b> code listings embedded</span>
    <span class="badge"><b>1</b> original book figure (Figure 6.1)</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Generated or naively implemented move operations usually work, but they can produce states a class never anticipated. This chapter clarifies the standard library's guarantee and shows real-world failure modes with <code>Card</code>, <code>IntString</code>, <code>SharedInt</code>, and <code>Tasks</code>.</p>
</section>

<section id="ch6-required">
<h3>6.1 Required and Guaranteed States of Moved-From Objects</h3>
<p>A moved-from object is neither partially nor fully destroyed — its destructor will still run. Two aspects should be distinguished: what the standard library <em>requires</em> of moved-from objects, and what <em>guarantees</em> your own types give.</p>
<h4>6.1.1 Required States of Moved-From Objects</h4>
<p>Every requirement a standard library function formulates for its types also applies to moved-from objects used by that function. Swap illustrates this vividly:</p>
__FIG_CH6_SWAP__
<ol>
  <li>Move <code>a</code> into <code>tmp</code> → <code>a</code> is moved-from.</li>
  <li>Move-assign <code>b</code> into moved-from <code>a</code> → <code>b</code> is moved-from.</li>
  <li>Move-assign <code>tmp</code> into moved-from <code>b</code> → <code>tmp</code> is moved-from.</li>
  <li>Destroy moved-from <code>tmp</code>.</li>
</ol>
<p>Moved-from objects must be destructible, assignable (a new value), copyable/movable/assignable elsewhere, and must satisfy any operation-specific requirements such as <code>operator&lt;</code> for sorting — even self-swapping may assign a moved-from object to itself. This is stronger than Stepanov's <em>partially formed</em> state.</p>
<h4>6.1.2 Guaranteed States of Moved-From Objects</h4>
<p>The minimum guarantee is a working destructor; usually you also guarantee that any way of assigning a new value works:</p>
__CH6_ASSIGN_WAYS__
<p>Because the standard library promises <em>valid but unspecified</em> for its types, operations with no preconditions are well-defined, and their usual semantics still hold:</p>
__CH6_STACK_VALID__
<p>A moved-from <code>std::stack</code> may hold any value, but after <code>stk.push(42)</code> you can rely on <code>stk.top() == 42</code>.</p>
<h4>6.1.3 Broken Invariants</h4>
<p>The standard defines valid but unspecified as: <em>“the object's invariants are met and operations on the object behave as specified for its type.”</em> For a moved-from <code>std::string</code> you can ask <code>size()</code>, print, iterate, call <code>c_str()</code>, assign, or append — and <code>size()</code> will match the iterated characters. You may intentionally restrict guarantees if you document them (e.g. <code>std::future::valid()</code> returns <code>false</code> for moved-from objects), but users generally expect the standard-library-level guarantee.</p>
</section>

<section id="ch6-destructible">
<h3>6.2 Destructible and Assignable</h3>
<h4>6.2.1 Assignable and Destructible Moved-From Objects</h4>
<p>If each moved-from member is assignable and destructible, generated move operations usually work automatically: assignment overwrites the unspecified member state, and destruction destroys whatever state each member has.</p>
__CH6_CUSTOMER_OK__
<h4>6.2.2 Non-Destructible Moved-From Objects</h4>
<p>Problems arise when a destructor or assignment operator does more than just handle the members. The book's <code>Tasks</code> class stores up to 10 <code>std::thread</code>s plus a counter and calls <code>join()</code> in the destructor:</p>
__CH6_TASKS_HPP__
__CH6_TASKS_MAIN__
<p>Enabling defaulted move operations creates a fatal inconsistency: moving <code>std::array&lt;std::thread,10&gt;</code> moves each thread (leaving them non-joinable in the source), while <code>numThreads</code> is just copied. The moved-from destructor calls <code>join()</code> on non-joinable threads and throws — a fatal error in a destructor:</p>
__CH6_TASKS_BUG__
<p>Fixes: make the destructor tolerate moved-from members (check <code>joinable()</code>), implement move operations yourself, disable move semantics, or encapsulate both coupled members in a helper class (Rule of Zero). Since C++20, <code>std::jthread</code> joins automatically and removes this particular trap.</p>
</section>

<section id="ch6-invariants">
<h3>6.3 Dealing with Broken Invariants</h3>
<p>Breaking “valid but unspecified” is easier than breaking destructibility. Moved-from objects can be created not only by <code>std::move()</code> but also by moving algorithms (<code>std::move()</code>, <code>std::move_backward()</code>), removing algorithms (<code>std::remove()</code>, <code>std::remove_if()</code>, <code>std::unique()</code>), and move iterators. Four response options: fix the move operations, disable move semantics, relax/document invariants, or hide broken states inside the class with a checker.</p>
<h4>6.3.1 Breaking Invariants Due to a Moved Value Member</h4>
<p><code>Card</code> asserts that its string is always a valid card like <code>"queen-of-hearts"</code> containing <code>"-of-"</code>:</p>
__CH6_CARD__
<p>A generated move empties <code>deck[0].value</code>, breaking that invariant. Assigning a new card repairs it, but <code>print()</code> can crash because <code>find("-of-")</code> returns <code>npos</code>:</p>
__CH6_CARD_PRINT__
<p>Other options: delete copy/move entirely (no shuffling/sorting), fix the move constructor by assigning a valid fallback value, or extend the invariant to include a “no value” state (often identical to the default-constructed state) and provide a checker or <code>std::optional&lt;std::string&gt;</code>. There is no perfect solution — this class worked fine before C++11, so enabling move semantics can actually break existing code.</p>
<h4>6.3.2 Breaking Invariants Due to Moved Consistent Value Members</h4>
<p><code>IntString</code> stores the same value twice: as <code>int val</code> and as a cached <code>std::string sval</code>:</p>
__CH6_INTSTRING_HPP__
__CH6_INTSTRING_MAIN__
<p>The generated move copies <code>val</code> but moves <code>sval</code> away, typically producing <code>[42/'']</code> — the two representations disagree. Code assuming <code>sval</code> has at least one digit can fail with undefined behavior. Similar coupling problems arise with a counter vs. container size, a “validated” Boolean vs. a moved string, or a cached average vs. moved values.</p>
<h4>6.3.3 Breaking Invariants Due to Moved Pointer-Like Members</h4>
<p><code>SharedInt</code> shares an <code>int</code> through a <code>std::shared_ptr&lt;int&gt;</code> and dereferences it unconditionally:</p>
__CH6_SHAREDINT_BROKEN__
<p>Copying is fine, but moving nulls out <code>si1.sp</code>, so calling <code>asString()</code> on the moved-from object is undefined behavior. Fixes:</p>
__CH6_SHAREDINT_FIXES__
<p>The book's preferred fix is to give moved-from objects a safe shared fallback value so the invariant “<code>sp</code> is never null” holds everywhere:</p>
__CH6_SHAREDINT_HPP__
<p>Because declaring move operations deletes copying, the copy constructor and copy assignment must be explicitly <code>= default</code>.</p>
</section>

<section id="ch6-summary">
<h3>6.4 Summary</h3>
<div class="callout green"><span class="k">Chapter 6 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Clarify the moved-from state of every class: at minimum destructible, but users often require the standard library's <em>valid but unspecified</em> guarantee.</li>
  <li>All requirements of standard library functions also apply to moved-from objects (destruction, assignment, comparison, swapping).</li>
  <li>Generated moves can break invariants when there is no natural default state, members have restricted values, members depend on each other, or pointer-like members are used.</li>
  <li>Options to fix broken invariants: disable move semantics, implement correct move operations, handle the state internally and hide it from callers, or relax/document the invariants and preconditions.</li>
</ul></div>
</section>

<section id="ch6-lab">
<h3>Live Demo · Moved-From State Diagnostic Lab</h3>
<p>Select a class design from the chapter and an operation performed on a moved-from object to see whether it is well-defined, uncertain, or broken — plus the four response options.</p>
<div class="demo-shell">
  <div class="lbl-mini">Class design →</div>
  <div class="seg" id="ch6-classes" style="flex-wrap:wrap"></div>
  <div class="lbl-mini" style="margin-top:16px">Operation on the moved-from object →</div>
  <div class="seg" id="ch6-ops" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch6-diag" style="margin-top:14px"></div>
  <div class="lbl-mini" style="margin-top:18px">Fix options for broken invariants (§6.3)</div>
  <div class="safety-list" id="ch6-fixes"></div>
  <div class="safety-note" id="ch6-fix-note"></div>
</div>
</section>

<section id="ch6-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch6.cpp" target="_blank" rel="noopener"><code>demo_ch6.cpp</code></a> runs every failure mode from the chapter: <code>IntString</code>'s <code>[42/'']</code>, <code>SharedInt</code> broken vs. fixed, <code>Card</code>'s broken invariant vs. disabled moves, and <code>Tasks</code>'s throwing destructor. Two snippets in <a href="/demo_ch6_errors.cpp" target="_blank" rel="noopener"><code>demo_ch6_errors.cpp</code></a> show the pitfalls of <code>=delete</code> on moves and forgetting <code>=default</code> on copies.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch6-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch6-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch6-tabs"></div>
  <div class="real-cmd" id="ch6-cmd"></div>
  <pre class="real-out" id="ch6-out"></pre>
</div>
</section>
'''

CH7_CODE = {
    "person_hpp": '''#include <string>
#include <iostream>
class Person {
private:
    std::string name;
public:
    Person(const char* n)
     : name{n} {
    }
    std::string getName() const {
        return name;
    }
    // print out when we copy or move:
    Person(const Person& p)
     : name{p.name} {
        std::cout << "COPY " << name << '\\n';
    }
    Person(Person&& p)             // NOT noexcept
     : name{std::move(p.name)} {
        std::cout << "MOVE " << name << '\\n';
    }
    ...
};''',

    "person_cpp": '''#include "person.hpp"
#include <iostream>
#include <vector>
int main()
{
    std::vector<Person> coll{"Wolfgang Amadeus Mozart",
                             "Johann Sebastian Bach",
                             "Ludwig van Beethoven"};
    std::cout << "capacity: " << coll.capacity() << '\\n';
    coll.push_back("Pjotr Iljitsch Tschaikowski");
}
// COPY Wolfgang Amadeus Mozart
// COPY Johann Sebastian Bach
// COPY Ludwig van Beethoven
// capacity: 3
// MOVE Pjotr Iljitsch Tschaikowski
// COPY Wolfgang Amadeus Mozart     <- reallocation COPIES (strong guarantee)
// COPY Johann Sebastian Bach
// COPY Ludwig van Beethoven''',

    "person_move": '''class Person {
    ...
    Person(Person&& p) noexcept   // guarantee not to throw
     : name{std::move(p.name)} {
        std::cout << "MOVE " << name << '\\n';
    }
    ...
};
// ... same program:
// MOVE Pjotr Iljitsch Tschaikowski
// MOVE Wolfgang Amadeus Mozart    <- reallocation MOVES
// MOVE Johann Sebastian Bach
// MOVE Ludwig van Beethoven''',

    "person_cond": '''#include <type_traits>
class Person {
private:
    std::string name;
public:
    ...
    Person(Person&& p)
     noexcept(std::is_nothrow_move_constructible_v<std::string>
              && noexcept(std::cout << name))
     : name{std::move(p.name)} {
        std::cout << "MOVE " << name << '\\n';
    }
    ...
};
// Here noexcept(...) is false because std::cout << name is not noexcept,
// so vector reallocation copies the existing elements again.''',

    "person_default": '''#include <string>
#include <iostream>
class Person {
private:
    std::string name;
public:
    Person(const char* n)
     : name{n} {
    }
    std::string getName() const {
        return name;
    }
    // print out when we copy:
    Person(const Person& p)
     : name{p.name} {
        std::cout << "COPY " << name << '\\n';
    }
    // force default generated move constructor:
    Person(Person&& p) = default;
    ...
};
// Reallocation uses the generated noexcept move constructor silently:
// COPY Wolfgang Amadeus Mozart
// COPY Johann Sebastian Bach
// COPY Ludwig van Beethoven
// capacity: 3
// name of coll[0]: Wolfgang Amadeus Mozart''',

    "static_assert": '''static_assert(std::is_nothrow_move_constructible_v<Person>);
// or up to C++17:
static_assert(std::is_nothrow_move_constructible<Person>::value, "");''',

    "movenoexcept": '''#include <iostream>
#include <string>
#include <vector>
#include <chrono>
// string wrapper with move constructor:
struct Str
{
    std::string val;
    // ensure each string has 100 characters:
    Str()
     : val(100, 'a') {        // don't use braces here
    }
    // enable copying:
    Str(const Str&) = default;
    // enable moving (with and without noexcept):
    Str (Str&& s) NOEXCEPT
     : val{std::move(s.val)} {
    }
};
int main()
{
    std::vector<Str> coll;
    coll.resize(1000000);
    auto t0 = std::chrono::steady_clock::now();
    coll.reserve(coll.capacity() + 1);
    auto t1 = std::chrono::steady_clock::now();
    std::chrono::duration<double, std::milli> d{t1 - t0};
    std::cout << d.count() << "ms\\n";
}
// -DNOEXCEPT=noexcept can make reallocation up to 10x faster''',

    "noexcept_rules": '''class Base {
public:
    ...
    virtual void foo(int) noexcept;
    virtual void foo(int);           // ERROR: overload on different noexcept clause only
    virtual void bar(int);
};
class Derived : public Base {
public:
    ...
    virtual void foo(int) override;  // ERROR: override giving up the noexcept guarantee
    virtual void bar(int) noexcept;  // OK (here we also guarantee not to throw)
};

// Non-virtual functions may hide with a different noexcept clause:
class Base2 { public: void foo(int) noexcept; };
class Derived2 : public Base2 { public: void foo(int); };  // OK, hiding''',

    "cond_rules": '''class Base {
public:
    virtual void func() noexcept(sizeof(int) < 8);  // might throw if sizeof(int) >= 8
};
class Derived : public Base {
public:
    void func() noexcept(sizeof(int) < 4) override; // might throw if sizeof(int) >= 4
};
// Compile-time ERROR when sizeof(int) == 4: base is noexcept, derived is not.
// Therefore, derived classes should relax exception guarantees.''',

    "specialnoexcept": '''#include <iostream>
#include <type_traits>
class B
{
    std::string s;
};
int main()
{
    std::cout << std::boolalpha;
    std::cout << std::is_nothrow_default_constructible<B>::value << '\\n';
    std::cout << std::is_nothrow_copy_constructible<B>::value << '\\n';
    std::cout << std::is_nothrow_move_constructible<B>::value << '\\n';
    std::cout << std::is_nothrow_copy_assignable<B>::value << '\\n';
    std::cout << std::is_nothrow_move_assignable<B>::value << '\\n';
}
// true  false  true  false  true''',

    "default_noexcept": '''class B
{
    std::string s;
public:
    B(const B&) = default;              // noexcept condition automatically generated
    B(B&&) = default;                   // noexcept condition automatically generated
    B& operator= (const B&) = default;  // noexcept condition automatically generated
    B& operator= (B&&) = default;       // noexcept condition automatically generated
};

// Since C++20 you may explicitly specify a different condition:
class C {
    ...
    C(const C&) noexcept = default;       // guarantees not to throw (OK since C++20)
    C(C&&) noexcept(false) = default;     // specifies that it might throw (OK since C++20)
};''',

    "drv_noexcept": '''class Drv : public Base {
    MemType member;
    ...
    // move constructor:
    Drv(Drv&&) noexcept(std::is_nothrow_move_constructible_v<Base> &&
                        std::is_nothrow_move_constructible_v<MemType>);
};''',

    "wrapper_trait": '''// poly/isnothrowmovable.hpp
template<typename Base>
struct Wrapper : Base {
    using Base::Base;
    // implement all possibly wrapped pure virtual functions:
    void print() const {}
    ...
};
template<typename T>
static constexpr inline bool is_nothrow_movable_v
= std::is_nothrow_move_constructible_v<Wrapper<T>>;

// poly/isnothrowmovable.cpp
class Base {
    std::string id;
    ...
public:
    virtual void print() const = 0;   // pure virtual -> abstract base class
    virtual ~Base() = default;
protected:
    Base(const Base&) = default;
    Base(Base&&) = default;
    Base& operator= (Base&&) = delete;   // avoid slicing
    Base& operator= (const Base&) = delete;
};
// std::is_nothrow_move_constructible_v<Base>: false
// is_nothrow_movable_v<Base>:                true

// In a derived class:
class Drv : public Base {
    MemType member;
    ...
    Drv(Drv&&) noexcept(is_nothrow_movable_v<Base> &&
                        is_nothrow_movable_v<MemType>);
};''',
}

CH7_BLOCKS = {
    "person_hpp": ("basics/person.hpp", "7.1.1 Person with a non-noexcept move constructor (book p. 107–108)", CH7_CODE["person_hpp"]),
    "person_cpp": ("basics/person.cpp", "Vector reallocation copies existing elements (book p. 108–109)", CH7_CODE["person_cpp"]),
    "person_move": ("basics/personmove.hpp", "7.1.2 Adding noexcept to the move constructor (book p. 110–111)", CH7_CODE["person_move"]),
    "person_cond": ("basics/personcond.hpp", "Conditional noexcept for string member + output (book p. 112–113)", CH7_CODE["person_cond"]),
    "person_default": ("basics/persondefault.hpp / .cpp", "Defaulted move constructor computes noexcept automatically (book p. 113–114)", CH7_CODE["person_default"]),
    "static_assert": ("basics/persondefault.cpp", "Compile-time check of noexcept move guarantee (book p. 114–115)", CH7_CODE["static_assert"]),
    "movenoexcept": ("basics/movenoexcept.cpp", "7.1.3 Howard Hinnant's reallocation benchmark (book p. 115–116)", CH7_CODE["movenoexcept"]),
    "noexcept_rules": ("noexcept.hpp", "7.2.1 Rules: no overload on noexcept; virtual overrides cannot give it up (book p. 116–117)", CH7_CODE["noexcept_rules"]),
    "cond_rules": ("derived.hpp", "Conditional noexcept in a virtual override (book p. 117)", CH7_CODE["cond_rules"]),
    "specialnoexcept": ("basics/specialnoexcept.cpp", "7.2.2 Generated noexcept traits for B { std::string s; } (book p. 118)", CH7_CODE["specialnoexcept"]),
    "default_noexcept": ("special.hpp", "Generated conditions for =default; explicit conditions since C++20 (book p. 118–119)", CH7_CODE["default_noexcept"]),
    "drv_noexcept": ("derived.hpp", "7.3 Conditional noexcept in class hierarchies (book p. 120)", CH7_CODE["drv_noexcept"]),
    "wrapper_trait": ("poly/isnothrowmovable.hpp / .cpp", "7.3.1 Checking abstract base classes with a Wrapper trait (book p. 120–122)", CH7_CODE["wrapper_trait"]),
}

# Chapter 7 interactive vector-reallocation explorer
CH7_VARIANTS = {
    "none": {
        "name": "Move ctor without noexcept",
        "noexcept": "false",
        "realloc": ["MOVE PIT", "COPY WAM", "COPY JSB", "COPY LvB"],
        "why": "A throwing move could destroy the old elements mid-reallocation without a way to roll back, so <code>vector</code> preserves the strong exception guarantee by copying existing elements (Figures on p. 109).",
        "trait": "std::is_nothrow_move_constructible_v&lt;Person&gt; == false",
    },
    "uncond": {
        "name": "Move ctor with noexcept",
        "noexcept": "true",
        "realloc": ["MOVE PIT", "MOVE WAM", "MOVE JSB", "MOVE LvB"],
        "why": "Because moving back can never fail, <code>vector</code> can roll back safely and moves the three existing elements to the new memory (Figures on pp. 111–112).",
        "trait": "std::is_nothrow_move_constructible_v&lt;PersonNoexcept&gt; == true",
    },
    "cond": {
        "name": "Conditional noexcept (with std::cout)",
        "noexcept": "false (std::cout &lt;&lt; name is not noexcept)",
        "realloc": ["MOVE PIT", "COPY WAM", "COPY JSB", "COPY LvB"],
        "why": "<code>std::is_nothrow_move_constructible_v&lt;std::string&gt;</code> is true, but <code>noexcept(std::cout &lt;&lt; name)</code> is false — so the whole condition is false and reallocation copies again (p. 113).",
        "trait": "noexcept expression false -> copies on reallocation",
    },
    "default": {
        "name": "=default move constructor",
        "noexcept": "true (generated automatically)",
        "realloc": ["(silent MOVE PIT)", "(silent MOVE WAM)", "(silent MOVE JSB)", "(silent MOVE LvB)"],
        "why": "The compiler computes the noexcept condition from all bases and members; with only a <code>std::string</code> member it is true, so no copies occur and nothing is printed during reallocation (p. 114).",
        "trait": "std::is_nothrow_move_constructible_v&lt;PersonDefault&gt; == true",
    },
}
CH7_RULES = [
    ("Implementing a move ctor / move assignment / swap()", "Use a (conditional) noexcept declaration — this is what enables vector reallocation to move."),
    ("Letting the compiler generate or =default it", "No declaration needed: the noexcept condition is computed from all base classes and non-static members."),
    ("Abstract base class derived move ctor", "std::is_nothrow_move_constructible_v<AbstractBase> is always false; use a Wrapper-based trait (§7.3.1)."),
    ("Other functions", "Mark unconditionally noexcept only when you know they cannot throw; conditional noexcept is not worth the effort."),
    ("Destructors", "Always implicitly noexcept — no specification needed; noexcept(false) usually makes no sense."),
]

CH7_FIXTURE = {
    "program": {
        "key": "ch7_run", "label": "demo_ch7.cpp — compiled & executed",
        "cmd": "g++ -std=c++17 -O2 demo_ch7.cpp -o demo_ch7",
        "output": "=== Chapter 7 live demo: Move Semantics and noexcept ===\n\n[7.1.1] Move ctor WITHOUT noexcept -> reallocation copies old elements:\nPerson\n  COPY Wolfgang Amadeus Mozart\n  COPY Johann Sebastian Bach\n  COPY Ludwig van Beethoven\n  capacity: 3\n  MOVE Pjotr Iljitsch Tschaikowski\n  COPY Wolfgang Amadeus Mozart\n  COPY Johann Sebastian Bach\n  COPY Ludwig van Beethoven\n  coll[0].getName(): Wolfgang Amadeus Mozart\n  is_nothrow_move_constructible<Person>: false\n\n[7.1.2] Move ctor WITH noexcept -> reallocation MOVES old elements:\nPersonNoexcept\n  COPY Wolfgang Amadeus Mozart\n  COPY Johann Sebastian Bach\n  COPY Ludwig van Beethoven\n  capacity: 3\n  MOVE Pjotr Iljitsch Tschaikowski\n  MOVE Wolfgang Amadeus Mozart\n  MOVE Johann Sebastian Bach\n  MOVE Ludwig van Beethoven\n  coll[0].getName(): Wolfgang Amadeus Mozart\n  is_nothrow_move_constructible<PersonNoexcept>: true\n\n[7.1.2] Conditional noexcept (std::cout << name is not noexcept):\nPersonConditional\n  COPY Wolfgang Amadeus Mozart\n  COPY Johann Sebastian Bach\n  COPY Ludwig van Beethoven\n  capacity: 3\n  MOVE Pjotr Iljitsch Tschaikowski\n  COPY Wolfgang Amadeus Mozart\n  COPY Johann Sebastian Bach\n  COPY Ludwig van Beethoven\n  coll[0].getName(): Wolfgang Amadeus Mozart\n  is_nothrow_move_constructible_v<std::string>: true\n  noexcept(std::cout << std::string{}): false\n\n[7.1.2] =default move ctor -> compiler generates noexcept:\nPersonDefault\n  COPY Wolfgang Amadeus Mozart\n  COPY Johann Sebastian Bach\n  COPY Ludwig van Beethoven\n  capacity: 3\n  coll[0].getName(): Wolfgang Amadeus Mozart\n  is_nothrow_move_constructible<PersonDefault>: true\n\n[7.1.3] Howard Hinnant's vector reallocation benchmark (500000 x 100-char strings):\n  Str without noexcept: 232.002 ms (size=500000, first=100 chars)\n  Str with noexcept   : 3.6175 ms (size=500000, first=100 chars)\n  speedup from noexcept: 64.1333x\n\n[7.2.2] Generated noexcept conditions for B { std::string s; }:\n  nothrow_default_constructible: true\n  nothrow_copy_constructible:    false\n  nothrow_move_constructible:    true\n  nothrow_copy_assignable:       false\n  nothrow_move_assignable:       true\n  nothrow_destructible:          true\n\n[7.3.1] Abstract base class noexcept detection via Wrapper:\n  std::is_nothrow_move_constructible_v<AbstractBase>: false\n  is_nothrow_movable_v<AbstractBase>: true\n\nAll calls completed successfully.\n",
    },
    "errors": [
        {"key": "CASE_OVERLOAD_NOEXCEPT", "label": "virtual void foo(int) noexcept; virtual void foo(int); — overload differing only in noexcept",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_OVERLOAD_NOEXCEPT demo_ch7_errors.cpp",
         "output": """demo_ch7_errors.cpp: In member function 'virtual void Base::foo(int)':
demo_ch7_errors.cpp:7:18: error: 'virtual void Base::foo(int)' cannot be overloaded with 'virtual void Base::foo(int)'
    7 |     virtual void foo(int);      // ERROR: cannot overload only on noexcept
      |                  ^~~"""},
        {"key": "CASE_OVERRIDE_NOEXCEPT", "label": "void foo(int) override; — override giving up a base class's noexcept guarantee",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_OVERRIDE_NOEXCEPT demo_ch7_errors.cpp",
         "output": """demo_ch7_errors.cpp:16:10: error: looser exception specification on overriding virtual function 'virtual void BadOverride::foo(int)'
   16 |     void foo(int) override;            // ERROR: gives up noexcept guarantee
      |          ^~~"""},
        {"key": "CASE_CONDITIONAL_OVERRIDE", "label": "noexcept(sizeof(int) < 4) override — conditional noexcept looser than the base",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_CONDITIONAL_OVERRIDE demo_ch7_errors.cpp",
         "output": """demo_ch7_errors.cpp:27:10: error: looser exception specification on overriding virtual function 'virtual void Derived::func() noexcept (false)'
   27 |     void func() noexcept(sizeof(int) < 4) override;  // ERROR on sizeof(int)==4
      |          ^~~~"""},
    ],
}


CHAPTER7_HTML = r'''
<section id="ch7" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 7</span>
  <h2>Move Semantics and noexcept</h2>
  <p>Book pp. 107–123 · Why <code>vector</code> refuses to move on reallocation unless your move constructor promises not to throw, and how to declare that promise.</p>
  <div class="badges">
    <span class="badge"><b>13</b> code listings embedded</span>
    <span class="badge"><b>6</b> original book figures</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>When move semantics was nearly finished for C++11, the committee discovered that <code>std::vector</code> reallocations could not safely use move semantics. The solution was the new <code>noexcept</code> keyword: a compile-time promise not to throw that lets the library keep its strong exception safety guarantee while moving.</p>
</section>

<section id="ch7-move">
<h3>7.1 Move Constructors with and without noexcept</h3>
<h4>7.1.1 Move Constructors without noexcept</h4>
<p>Consider a <code>Person</code> that prints <code>COPY</code> and <code>MOVE</code> in its special members:</p>
__CH7_PERSON_HPP__
__CH7_PERSON_CPP__
<p>The initializer-list constructor takes its arguments by value, so the first three elements are copied. Then <code>push_back()</code> triggers reallocation to capacity 6 — and although the new fourth element is moved in, the three existing elements are <em>copied</em>:</p>
<div class="fig-grid">
__FIG_C7_1__
__FIG_C7_2__
__FIG_C7_3__
</div>
<h4>Strong Exception Safety Guarantee</h4>
<p><code>push_back()</code> promises a transactional rollback if an exception is thrown mid-reallocation. With copies, rollback just destroys the new copies (destructors must not throw). With moves, the new elements have already stolen the old values — rolling back would require <em>moving them back</em>, which might itself throw. A move constructor might legitimately need memory to leave the source in a valid state (e.g. node-based containers in Visual C++). The C++11 decision: <b>use move semantics on reallocation only when the element's move constructor guarantees not to throw.</b></p>
<h4>7.1.2 Move Constructors with noexcept</h4>
__CH7_PERSON_MOVE__
<p>Now reallocation moves all three existing elements instead of copying them:</p>
<div class="fig-grid">
__FIG_C7_4__
__FIG_C7_5__
__FIG_C7_6__
</div>
<h4>Conditional noexcept Declarations</h4>
<p>A <code>noexcept</code> promise that is violated at runtime calls <code>std::terminate()</code> (usually <code>abort()</code>). Use <code>noexcept(expr)</code> to condition the promise on the operations actually performed:</p>
__CH7_PERSON_COND__
<p>Here <code>std::is_nothrow_move_constructible_v&lt;std::string&gt;</code> is true, but <code>noexcept(std::cout &lt;&lt; name)</code> is false — so the condition is false and reallocation copies again. In real code move constructors rarely output anything, and the compiler computes this automatically if you don't write them:</p>
__CH7_PERSON_DEFAULT__
<p><strong>Rules of thumb:</strong> if you implement a move constructor, declare whether and when it guarantees not to throw; if you don't need to implement it, say nothing. You can assert the guarantee at compile time:</p>
__CH7_STATIC_ASSERT__
<h4>7.1.3 Is noexcept Worth It?</h4>
<p>Howard Hinnant's benchmark reallocates a vector of 1 million 100-character wrapped strings. On almost all platforms, <code>noexcept</code> makes reallocation up to <b>10× faster</b> (e.g. ~20 ms instead of ~200 ms) — time during which the vector cannot be used at all:</p>
__CH7_MOVENOEXCEPT__
</section>

<section id="ch7-details">
<h3>7.2 Details of noexcept Declarations</h3>
<h4>7.2.1 Rules for Declaring Functions with noexcept</h4>
<ul>
  <li>The condition must be a compile-time expression convertible to <code>bool</code>.</li>
  <li>You cannot overload functions that differ <em>only</em> in their noexcept condition.</li>
  <li>In class hierarchies, noexcept is part of the interface: an override cannot give up a base class's noexcept guarantee (but may strengthen it). Derived classes should relax exception guarantees, never tighten them.</li>
  <li>Non-virtual derived-class members may <em>hide</em> base-class members with a different condition.</li>
</ul>
__CH7_NOEXCEPT_RULES__
__CH7_COND_RULES__
<h4>7.2.2 noexcept for Special Member Functions</h4>
<p>A noexcept condition is automatically generated for generated <em>and</em> <code>=default</code> special member functions: they promise not to throw if all corresponding base/member operations do. For <code>B { std::string s; }</code>:</p>
__CH7_SPECIALNOEXCEPT__
<p>Output: <code>true false true false true</code> — copy may throw, default construction, move construction and move assignment do not (for strings with the same or interchangeable allocator).</p>
__CH7_DEFAULT_NOEXCEPT__
<p>Destructors always implicitly guarantee not to throw, whether generated or implemented; <code>noexcept(false)</code> on a destructor almost never makes sense because standard library guarantees rely on it.</p>
</section>

<section id="ch7-hierarchy">
<h3>7.3 noexcept Declarations in Class Hierarchies</h3>
<p>Combine base-class and member traits for a conditional noexcept move constructor — but note that move assignment should be deleted in polymorphic types to avoid slicing:</p>
__CH7_DRV_NOEXCEPT__
<h4>7.3.1 Checking for noexcept Move Constructors in Abstract Base Classes</h4>
<p><code>std::is_nothrow_move_constructible&lt;Base&gt;</code> is always <code>false</code> for abstract classes because it also checks constructibility. The book's <code>Wrapper&lt;Base&gt;</code> helper derives from <code>Base</code>, implements the pure virtuals, and checks the concrete wrapper instead — yielding <code>std::is_nothrow_move_constructible_v&lt;Base&gt;: false</code> vs. <code>is_nothrow_movable_v&lt;Base&gt;: true</code>:</p>
__CH7_WRAPPER_TRAIT__
</section>

<section id="ch7-guide">
<h3>7.4 When and Where to Use noexcept &amp; 7.5 Summary</h3>
<p>The C++11 standard library adopted a conservative guideline (N3279, extended by P0884 for wrapping types): unconditionally <code>noexcept</code> only for functions that cannot throw and have a wide contract (<code>empty()</code>, <code>clear()</code>), conditionally <code>noexcept</code> for <em>move constructors, move assignment operators, <code>swap()</code></em>, and wrapping types; destructors never throw. Note that <code>operator[]</code> is deliberately <em>not</em> <code>noexcept</code> because an out-of-range index has undefined behavior (narrow contract).</p>
<div class="callout green"><span class="k">Chapter 7 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>With <code>noexcept</code> you declare a (conditional) guarantee not to throw.</li>
  <li>Implement move constructors, move assignment operators, and <code>swap()</code> with a (conditional) <code>noexcept</code>.</li>
  <li>For other functions, use unconditional <code>noexcept</code> only when they truly cannot throw.</li>
  <li>Destructors are always implicitly declared <code>noexcept</code>.</li>
</ul></div>
</section>

<section id="ch7-lab">
<h3>Live Demo · Vector Reallocation &amp; noexcept Explorer</h3>
<p>Switch between the four <code>Person</code> variants from §7.1 to see exactly what happens when the vector reallocates on <code>push_back()</code>, and consult the placement guidelines.</p>
<div class="demo-shell">
  <div class="lbl-mini">Move constructor declaration →</div>
  <div class="seg" id="ch7-variants" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch7-realloc" style="margin-top:14px"></div>
  <div class="lbl-mini" style="margin-top:18px">Where to put noexcept (§7.4)</div>
  <div class="safety-list" id="ch7-rules"></div>
  <div class="safety-note" id="ch7-rule-note"></div>
</div>
</section>

<section id="ch7-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch7.cpp" target="_blank" rel="noopener"><code>demo_ch7.cpp</code></a> measures and prints all four <code>Person</code> variants, Howard Hinnant's reallocation benchmark (500,000 × 100-char strings), the generated noexcept traits for <code>B</code>, and the abstract-base <code>Wrapper</code> trait. Three snippets in <a href="/demo_ch7_errors.cpp" target="_blank" rel="noopener"><code>demo_ch7_errors.cpp</code></a> show the invalid noexcept overloads and virtual overrides.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch7-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch7-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch7-tabs"></div>
  <div class="real-cmd" id="ch7-cmd"></div>
  <pre class="real-out" id="ch7-out"></pre>
</div>
</section>
'''

CH8_CODE = {
    "cat_history": '''int x;              // x is an lvalue when used in an expression
x = 42;             // OK, because x is an lvalue and the type matches
42 = x;             // ERROR: 42 is an rvalue and can be only on the right-hand side
int* p1 = &x;       // OK: & is fine for lvalues (specified location)
int* p2 = &42;      // ERROR: & is not allowed for rvalues

const int c = 42;   // ANSI-C: still an lvalue ("locator value"),
c = 42;             // ERROR (cannot assign to const)
const int* p3 = &c; // OK (still has a specified location)''',

    "std_move_cat": '''std::string s;
std::move(s) = "hello";   // OK (behaves like an lvalue for class types)
auto ps = &std::move(s);  // ERROR (behaves like an rvalue: no address)

int i;
std::move(i) = 42;        // ERROR (fundamental data types behave differently)
auto pi = &std::move(i);  // ERROR''',

    "categories": '''class X {};
X v;
const X c;
f(v);                // passes a modifiable lvalue
f(c);                // passes a non-modifiable lvalue
f(X());              // passes a prvalue (old syntax of creating a temporary)
f(X{});              // passes a prvalue (new syntax of creating a temporary)
f(std::move(v));     // passes an xvalue

int x = 3;           // here, 3 is a prvalue initializing variable x (not an lvalue)
int y = x;           // here, x as an expression is an lvalue (used as an rvalue)''',

    "immobile": '''class C {
public:
    C( ... );
    C(const C&) = delete;   // this class is neither copyable ...
    C(C&&) = delete;        // ... nor movable
};
C createC() {
    return C{ ... };        // prior to C++17: conceptual temporary
}
// In C++17, no temporary object is created at this point.
void takeC(C val) { ... }
auto n = createC();         // OK since C++17 (error prior to C++17)
takeC(createC());           // OK since C++17 (error prior to C++17)''',

    "materialization": '''void f(const X& p);   // expects a glvalue
f(X{});               // creates a temporary prvalue, materialized as an xvalue''',

    "functions": '''void f(int) {}
void(&fref1)(int) = f;          // fref1 is an lvalue
void(&&fref2)(int) = f;         // fref2 is ALSO an lvalue
auto& ar = std::move(f);        // OK: ar is lvalue of type void(&)(int)''',

    "members": '''std::pair<std::string, std::string&> foo();   // note: second is a reference
std::vector<std::string> coll;
...
coll.push_back(foo().first);    // moves (first is an xvalue)
coll.push_back(foo().second);   // copies (second is an lvalue)
coll.push_back(std::move(foo().second)); // moves''',

    "members_move": '''struct S {
    static std::string statString;   // static member
    std::string& refString;          // reference member
};
S obj;
...
// std::move(obj) has NO effect on reference/static members:
coll.push_back(std::move(obj).statString);  // copies statString
coll.push_back(std::move(obj).refString);   // copies refString

// std::move() directly on the member has the usual effect:
coll.push_back(std::move(obj.statString));  // moves statString
coll.push_back(std::move(obj.refString));   // moves refString''',

    "binding": '''void f(const X&);    // read-only access
void f(X&);          // OUT parameter (usually long-living object)
void f(X&&);         // can steal value (object usually about to die)
void f(const X&&);   // no clear semantic meaning

X v{ ... };
const X c{ ... };
f(v);               // 1: f(X&)       2: f(const X&)
f(c);               // 1: f(const X&)
f(X{});             // 1: f(X&&)      2: f(const X&&)    3: f(const X&)
f(std::move(v));    // 1: f(X&&)      2: f(const X&&)    3: f(const X&)
f(std::move(c));    // 1: f(const X&&) 2: f(const X&)''',

    "val_ref": '''void f(X);              // call-by-value
void f(const X&);       // call-by-reference
void f(X&);
void f(X&&);
void f(const X&&);
// Declaring all of these is allowed, but there is no priority between
// call-by-value and call-by-reference -> ambiguity.
// Use EITHER by value OR by reference, never both.''',

    "lvalue_rvalue": '''void rvFunc(std::string&&);
rvFunc(s);                 // ERROR: passing an lvalue to an rvalue reference
rvFunc(std::move(s));      // OK, passing an xvalue
rvFunc("hello");           // OK, although "hello" is an lvalue!
// Hidden conversion: "hello" (array of 6 const chars) -> std::string{"hello"} (prvalue)''',

    "rvalue_lvalue": '''void rvFunc(std::string&& str) {
    rvFunc(str);           // ERROR: str has a name -> it is an lvalue
    rvFunc(std::move(str)); // OK, passing an xvalue
    // equivalently:
    rvFunc(static_cast<std::string&&>(str));
}
// Move semantics is NOT passed through -- a feature, not a bug.''',

    "decltype": '''void rvFunc(std::string&& str)
{
    decltype(str)          // std::string&&  (declared type of the name)
    decltype((str))        // std::string&   (name in parens -> expression -> lvalue)
    decltype(str + str)    // std::string    (prvalue)
    decltype(str[0])       // char&          (lvalue)
}
// Check value categories in code:
// !std::is_reference_v<decltype((expr))>        -> prvalue
//  std::is_lvalue_reference_v<decltype((expr))> -> lvalue
//  std::is_rvalue_reference_v<decltype((expr))> -> xvalue
//  !std::is_lvalue_reference_v<decltype((expr))> -> rvalue''',
}

CH8_BLOCKS = {
    "cat_history": ("history.cpp", "8.1.1 From K&amp;R C lvalue/rvalue to ANSI-C locator value (book p. 125–126)", CH8_CODE["cat_history"]),
    "std_move_cat": ("stdmove.cpp", "Why xvalue was introduced (book p. 126)", CH8_CODE["std_move_cat"]),
    "categories": ("categories.cpp", "8.1.2 Primary &amp; composite categories and basic expressions (book p. 127–128)", CH8_CODE["categories"]),
    "immobile": ("cpp17.cpp", "8.1.3 Passing non-copyable, non-movable prvalues since C++17 (book p. 129)", CH8_CODE["immobile"]),
    "materialization": ("materialization.cpp", "Temporary materialization: prvalue → xvalue (book p. 130)", CH8_CODE["materialization"]),
    "functions": ("functions.cpp", "8.2.1 All references to functions are lvalues (book p. 130)", CH8_CODE["functions"]),
    "members": ("members.cpp", "8.2.2 Plain vs. reference members of rvalues (book p. 131)", CH8_CODE["members"]),
    "members_move": ("members.cpp", "std::move(obj).mem vs std::move(obj.mem) (book p. 132)", CH8_CODE["members_move"]),
    "binding": ("binding.cpp", "8.3.1 Table 8.1 overload priorities (book p. 133–134)", CH8_CODE["binding"]),
    "val_ref": ("overload.cpp", "8.3.2 Never mix call-by-value and call-by-reference (book p. 134)", CH8_CODE["val_ref"]),
    "lvalue_rvalue": ("convert.cpp", "8.4 An lvalue becoming an rvalue by implicit conversion (book p. 135)", CH8_CODE["lvalue_rvalue"]),
    "rvalue_lvalue": ("recursive.cpp", "8.5 An rvalue becoming an lvalue — move is not passed through (book p. 135–136)", CH8_CODE["rvalue_lvalue"]),
    "decltype": ("decltype.cpp", "8.6 Checking declared type vs. expression value category (book p. 136–138)", CH8_CODE["decltype"]),
}

# Interactive value-category classifier (§8.1–8.3, §8.6)
CH8_EXPRS = {
    "v": ("X v;  →  v", "lvalue", "X&", ["1", "2", "—", "—"],
          "A variable name used as an expression is an <b>lvalue</b>: it has a location and can be modified."),
    "c": ("const X c;  →  c", "lvalue", "const X&", ["—", "1", "—", "—"],
          "A const named object is still an <b>lvalue</b> (a locator value), but cannot bind to non-const <code>X&</code>."),
    "tmp": ("X{}  (temporary)", "prvalue", "X", ["—", "3", "1", "2"],
            "An unnamed temporary is a <b>prvalue</b>: an initializing value. Binding to <code>const X&</code> materializes it into an xvalue."),
    "move_v": ("std::move(v)", "xvalue", "X&&", ["—", "3", "1", "2"],
               "<code>std::move()</code> is a cast to <code>X&&</code>: the result is an <b>xvalue</b> designating a long-living object whose value is no longer needed."),
    "move_c": ("std::move(c)", "xvalue", "const X&&", ["—", "2", "—", "1"],
               "Moving a const object yields a <b>const xvalue</b>; it can only bind to <code>const X&&</code> or <code>const X&</code> (and usually copies)."),
    "lit": ("42", "prvalue", "int", ["—", "—", "—", "—"],
            "A non-string built-in literal is a <b>prvalue</b> (a pure readable value, no location)."),
    "strlit": ('"hello"', "lvalue", "const char (&)[6]", ["—", "—", "—", "—"],
               "String literals are <b>lvalues</b> (they have static storage duration / a location) — unlike all other literals."),
    "func": ("void func(int) {}  →  func", "lvalue", "void (&)(int)", ["—", "—", "—", "—"],
             "Functions and all references to functions are <b>always lvalues</b>, even after <code>std::move(func)</code>."),
    "m_first": ("std::pair<string, string&> p;  →  makePair().first", "xvalue", "std::string&&", ["—", "—", "—", "—"],
                "A plain data member of an rvalue is an <b>xvalue</b> — its value belongs to the temporary and can be moved."),
    "m_second": ("makePair().second  (reference member)", "lvalue", "std::string&", ["—", "—", "—", "—"],
                 "A reference member of an rvalue stays an <b>lvalue</b>: it refers to an object outside the temporary."),
    "move_obj_mem": ("std::move(obj).mem  (plain)", "xvalue", "T&&", ["—", "—", "—", "—"],
                     "For plain members, <code>std::move(obj).mem</code> and <code>std::move(obj.mem)</code> both produce an xvalue."),
    "move_obj_ref": ("std::move(obj).ref  (reference/static)", "lvalue", "T&", ["—", "—", "—", "—"],
                     "For reference or static members, <code>std::move(obj)</code> has <b>no effect</b>; use <code>std::move(obj.ref)</code> to move them."),
    "named_rref": ('void rvFunc(string&& str) {  →  str }', "lvalue", "std::string&", ["—", "—", "—", "—"],
                   "A named rvalue-reference parameter is an <b>lvalue</b> inside the function: move semantics is not passed through."),
    "decltype_expr": ("decltype((str))  vs  decltype(str)", "lvalue / xvalue", "std::string& / std::string&&", ["—", "—", "—", "—"],
                      "Extra parentheses make an expression of a name, so <code>decltype((str))</code> reports its <b>value category</b> (lvalue), while <code>decltype(str)</code> reports its declared type (<code>std::string&&</code>)."),
}

CH8_FIXTURE = {
    "program": {
        "key": "ch8_run", "label": "demo_ch8.cpp — compiled & executed",
        "cmd": "g++ -std=c++17 -O0 demo_ch8.cpp -o demo_ch8",
        "output": '=== Chapter 8 live demo: Value Categories ===\n\n[8.1.1] std::move on class type (fundamental type is in error cases):\n  std::move(s) = "hello" -> s = "hello"\n  &std::move(s) -> ERROR (see demo_ch8_errors.cpp)\n\n[8.1.2] Value categories of basic expressions (decltype((expr))):\n  v -> lvalue\n  c -> lvalue\n  X{} -> prvalue\n  42 -> prvalue\n  "hello" -> lvalue\n  std::move(v) -> xvalue\n  std::move(c) -> xvalue\n\n[8.1.3] C++17 guaranteed copy elision (Immobile = non-copyable, non-movable):\n  auto n = createImmobile(); -> OK since C++17\n  takeImmobile(): received prvalue\n  materialization (const X& r{X{}}): r is lvalue\n\n[8.2.1] Value category of functions is always lvalue:\n  func -> lvalue\n  fref1 -> lvalue\n  fref2 -> lvalue\n  std::move(func) -> lvalue\n  auto& ar = std::move(func); -> OK (binds non-const lvalue ref to function)\n\n[8.2.2] Data members: plain members of rvalues are xvalues, reference/static stay lvalues:\n  makePair(s).first -> xvalue\n  makePair(s).second -> lvalue\n  std::move(makePair(s)).first -> xvalue\n  std::move(makePair(s)).second -> lvalue\n  std::move(obj).plain  -> xvalue\n  std::move(obj).ref    -> lvalue\n  std::move(obj).stat   -> lvalue\n  std::move(obj.plain)  -> xvalue\n  std::move(obj.ref)    -> xvalue\n  std::move(obj.stat)   -> xvalue\n\n[8.3.1] Table 8.1 — overload resolution for reference bindings:\n f(v):  f(X&)\n f(c):  f(const X&)\n f(X{}):  f(X&&)\n f(std::move(v)):  f(X&&)\n f(std::move(c)):  f(const X&&)\n\n[8.4] Lvalue becoming rvalue through implicit conversion:\n  rvFunc(std::string&&) entered\n  depth 0: str is an lvalue -> std::move(str) recurses\n  depth 1: str is an lvalue -> std::move(str) recurses\n  depth 2: str is an lvalue -> std::move(str) recurses\n  rvFunc("hello") -> OK (string literal converted to std::string prvalue)\n\n[8.5] Rvalue becoming lvalue — move semantics is NOT passed through:\n  rvFunc(std::string&&) entered\n  depth 0: str is an lvalue -> std::move(str) recurses\n  depth 1: str is an lvalue -> std::move(str) recurses\n  depth 2: str is an lvalue -> std::move(str) recurses\n\n[8.6] decltype(name) vs decltype((name)) for std::string&& str:\n  decltype(str)   == std::string&&: 1\n  decltype((str)) == std::string& : 1\n  s -> lvalue\n  s + s -> prvalue\n  s[0] -> lvalue\n  decltype((s + s)) == std::string (prvalue): 1\n  decltype((s[0]))  == char& (lvalue):        1\n  decltype((s))     == std::string& (lvalue): 1\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_MOVE_FUNDAMENTAL", "label": "std::move(i) = 42; — xvalue of a fundamental type cannot be assigned to",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_MOVE_FUNDAMENTAL demo_ch8_errors.cpp",
         "output": """demo_ch8_errors.cpp: In function 'void test()':
demo_ch8_errors.cpp:9:14: error: using rvalue as lvalue [-fpermissive]
    9 |     std::move(i) = 42;     // ERROR: xvalue of fundamental type cannot be assigned to
      |     ~~~~~~~~~^~~"""},
        {"key": "CASE_ADDR_MOVE", "label": "&std::move(s); — taking the address of an xvalue",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_ADDR_MOVE demo_ch8_errors.cpp",
         "output": """demo_ch8_errors.cpp: In function 'void test()':
demo_ch8_errors.cpp:17:25: error: taking address of rvalue [-fpermissive]
   17 |     auto ps = &std::move(s);  // ERROR: cannot take the address of an xvalue
      |                ~~~~~~~~~^~~"""},
        {"key": "CASE_OVERLOAD_VAL_REF", "label": "void f(X); void f(const X&); — ambiguity of pass-by-value and pass-by-reference",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_OVERLOAD_VAL_REF demo_ch8_errors.cpp",
         "output": """demo_ch8_errors.cpp: In function 'void test()':
demo_ch8_errors.cpp:28:6: error: call of overloaded 'f(X&)' is ambiguous
   28 |     f(v);               // ERROR: ambiguous between f(X) and f(const X&)
      |     ~^~~
demo_ch8_errors.cpp:23:6: note: candidate: 'void f(X)'
   23 | void f(X);              // call by value
      |      ^
demo_ch8_errors.cpp:24:6: note: candidate: 'void f(const X&)'
   24 | void f(const X&);       // call by const reference
      |      ^"""},
        {"key": "CASE_RVRECURSE", "label": "rvFunc(str); — passing a named rvalue-reference parameter as an lvalue",
         "cmd": "g++ -std=c++17 -fsyntax-only -DCASE_RVRECURSE demo_ch8_errors.cpp",
         "output": """demo_ch8_errors.cpp: In function 'void rvFunc(std::string&&)':
demo_ch8_errors.cpp:35:12: error: cannot bind rvalue reference of type 'std::string&&' {aka 'std::__cxx11::basic_string<char>&&'} to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   35 |     rvFunc(str);        // ERROR: named parameter is an lvalue
      |            ^~~
demo_ch8_errors.cpp:33:27: note:   initializing argument 1 of 'void rvFunc(std::string&&)'
   33 | void rvFunc(std::string&& str)
      |             ~~~~~~~~~~~~~~^~~"""},
    ],
}


CHAPTER8_HTML = r'''
<section id="ch8" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 8</span>
  <h2>Value Categories</h2>
  <p>Book pp. 125–137 · The formal terminology behind move semantics: lvalue, prvalue, xvalue, glvalue, materialization, reference binding, and <code>decltype</code>.</p>
  <div class="badges">
    <span class="badge"><b>13</b> code listings embedded</span>
    <span class="badge"><b>2</b> original book figures</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>The book's most intricate chapter: whether an operation is valid depends on <em>both</em> the type and the value category of an expression. Come back whenever value categories, reference binding, or <code>decltype</code> seem surprising.</p>
</section>

<section id="ch8-categories">
<h3>8.1 Value Categories</h3>
<h4>8.1.1 History of Value Categories</h4>
<p>In K&amp;R C there were only <em>lvalues</em> (allowed on the left of an assignment) and <em>rvalues</em> (only on the right). ANSI-C redefined <em>lvalue</em> as <b>locator value</b>: an object with a specified location (so <code>&amp;c</code> is legal even for <code>const int c</code>). C++98 adopted this:</p>
__CH8_CAT_HISTORY__
<p>With move semantics, <code>std::move(s)</code> on a class object should be assignable but not addressable — neither old category fit. N3055 introduced <b>xvalue</b> (“eXpiring value”) for “I no longer need the value here”, and turned the old <code>rvalue</code> into a composite category:</p>
__CH8_STD_MOVE_CAT__
<h4>8.1.2 Value Categories Since C++11</h4>
__FIG_C8_1__
<p><b>Primary categories:</b> <code>lvalue</code> (locator value), <code>prvalue</code> (pure readable value), <code>xvalue</code> (eXpiring value). <b>Composite:</b> <code>glvalue</code> (lvalue or xvalue) and <code>rvalue</code> (xvalue or prvalue).</p>
<ul>
  <li><b>lvalues:</b> names of variables/functions/data members; string literals; functions returning <code>T&amp;</code>; <code>*ptr</code>; any reference to a function.</li>
  <li><b>prvalues:</b> non-string built-in literals (<code>42</code>, <code>true</code>, <code>nullptr</code>); functions returning by value; <code>&amp;expr</code>; lambda expressions.</li>
  <li><b>xvalues:</b> <code>std::move(obj)</code>; casts to object rvalue references; functions returning <code>T&amp;&amp;</code>; plain value members of rvalues.</li>
</ul>
__CH8_CATEGORIES__
<p><strong>Important:</strong> glvalue, prvalue and xvalue are properties of <em>expressions</em>, not values or variables. In <code>int x = 3;</code> the variable <code>x</code> is not an lvalue, but the expression <code>x</code> in <code>int y = x;</code> is.</p>
<h4>8.1.3 Value Categories Since C++17</h4>
__FIG_C8_2__
<p>C++17 clarified the semantics: <b>glvalues</b> designate locations of long-living objects or functions; <b>prvalues</b> are short-living initializing values; an <b>xvalue</b> is a location whose resources are no longer needed. This enables guaranteed copy elision — you can pass prvalues of non-copyable, non-movable types by value:</p>
__CH8_IMMOBILE__
<p><b>Temporary materialization:</b> whenever a prvalue is used where a glvalue is expected, a temporary object is created and the prvalue is replaced by an xvalue designating it:</p>
__CH8_MATERIALIZATION__
</section>

<section id="ch8-special">
<h3>8.2 Special Rules for Value Categories</h3>
<h4>8.2.1 Value Category of Functions</h4>
<p>All expressions that are references to functions are <b>lvalues</b> — you can even bind a non-const lvalue reference to <code>std::move(f)</code>:</p>
__CH8_FUNCTIONS__
<h4>8.2.2 Value Category of Data Members</h4>
<ul>
  <li>Data members of lvalues are <b>lvalues</b>.</li>
  <li><b>Reference and static</b> data members of rvalues are also <b>lvalues</b> — they don't really belong to the object.</li>
  <li><b>Plain</b> data members of rvalues are <b>xvalues</b>.</li>
</ul>
__CH8_MEMBERS__
<p>For an lvalue object with plain members, <code>std::move(obj).mem</code> and <code>std::move(obj.mem)</code> have the same effect. For reference/static members they differ:</p>
__CH8_MEMBERS_MOVE__
<p>In generic code where you don't know whether a member is plain, reference or static, prefer <code>std::move(obj).mem</code>: it moves value members but copies reference/static members (safer, because those belong to someone else).</p>
</section>

<section id="ch8-binding">
<h3>8.3 Impact of Value Categories When Binding References</h3>
<p>In C++98/03 an rvalue could bind to a <code>const X&amp;</code> but not to a non-const lvalue reference:</p>
<div class="code-card"><div class="code-head"><span class="code-file">bind.cpp</span><span class="code-label">C++98/C++03 reference binding (book p. 133)</span></div><pre><code>const std::string&amp; r1{createString()};  // OK
std::string&amp; r2{createString()};        // ERROR: cannot bind non-const lvalue ref to rvalue</code></pre></div>
<h4>8.3.1 Overload Resolution with Rvalue References</h4>
<p>Table 8.1 lists the priority (smaller = tried first) for all four reference overloads:</p>
<div class="table-wrap"><table>
<thead><tr><th>Call</th><th>f(X&amp;)</th><th>f(const X&amp;)</th><th>f(X&amp;&amp;)</th><th>f(const X&amp;&amp;)</th></tr></thead>
<tbody>
<tr><td><code>f(v)</code></td><td class="ok">1</td><td>2</td><td>no</td><td>no</td></tr>
<tr><td><code>f(c)</code></td><td>no</td><td class="ok">1</td><td>no</td><td>no</td></tr>
<tr><td><code>f(X{})</code></td><td>no</td><td>3</td><td class="ok">1</td><td>2</td></tr>
<tr><td><code>f(std::move(v))</code></td><td>no</td><td>3</td><td class="ok">1</td><td>2</td></tr>
<tr><td><code>f(std::move(c))</code></td><td>no</td><td>2</td><td>no</td><td class="ok">1</td></tr>
</tbody></table></div>
<p>Rules of thumb: a non-const lvalue reference takes only non-const lvalues; an rvalue reference takes only non-const rvalues; a const lvalue reference takes everything as the fallback (which is why move semantics falls back to copying when no <code>T&amp;&amp;</code> overload exists). These rules apply to concrete types <code>T&amp;&amp;</code> — forwarding references in templates follow different rules (Chapter 9).</p>
__CH8_BINDING__
<h4>8.3.2 Overloading by Reference and Value</h4>
<p>There is <em>no priority</em> between call-by-value and call-by-reference: mixing them creates ambiguity. Use one or the other:</p>
__CH8_VAL_REF__
</section>

<section id="ch8-flow">
<h3>8.4–8.5 When Lvalues Become Rvalues, and Vice Versa</h3>
<p>An lvalue can turn into an rvalue via an implicit type conversion that creates a temporary — e.g. passing a string literal (an lvalue array) to <code>std::string&amp;&amp;</code>:</p>
__CH8_LVALUE_RVALUE__
<p>Conversely, inside a function taking <code>T&amp;&amp;</code>, the named parameter <code>str</code> is an <b>lvalue</b> (a reference in a declaration controls what can be passed; inside the function references are irrelevant). To forward move semantics you must cast again with <code>std::move()</code> — the formal rule behind “<strong>move semantics is not passed through</strong>”, a feature so that you can use a moved object twice without losing its value on first use:</p>
__CH8_RVALUE_LVALUE__
</section>

<section id="ch8-decltype">
<h3>8.6 Checking Value Categories with decltype</h3>
<p><code>decltype(name)</code> yields the <em>declared type</em> of the name; <code>decltype((expr))</code> yields the type <em>and value category of the expression</em>: <code>T</code> for prvalues, <code>T&amp;</code> for lvalues, <code>T&amp;&amp;</code> for xvalues. The extra parentheses matter even for a plain name!</p>
__CH8_DECLTYPE__
<div class="callout green"><span class="k">8.7 Summary</span><ul style="margin:0;padding-left:20px">
  <li>Every expression has exactly one primary category: <code>lvalue</code>, <code>prvalue</code>, or <code>xvalue</code>.</li>
  <li>Validity depends on both type and value category; rvalue references of concrete types bind only to rvalues.</li>
  <li>Implicit conversions can change a passed argument's value category.</li>
  <li>Binding an rvalue to an rvalue reference makes it an lvalue inside the function — move semantics is not passed through.</li>
  <li>Functions and references to functions are always lvalues; plain members of rvalues have move semantics while reference/static members do not.</li>
  <li><code>decltype</code> checks a name's declared type or an expression's value category (with extra parentheses).</li>
</ul></div>
</section>

<section id="ch8-lab">
<h3>Live Demo · Value Category Classifier &amp; Reference Binding</h3>
<p>Pick an expression to see its category, its <code>decltype((expr))</code>, and (for <code>X</code>-typed expressions) which overload of <code>f()</code> wins according to Table 8.1.</p>
<div class="demo-shell">
  <div class="lbl-mini">Expression →</div>
  <div class="seg" id="ch8-exprs" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch8-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch8-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch8.cpp" target="_blank" rel="noopener"><code>demo_ch8.cpp</code></a> classifies expressions with <code>decltype((expr))</code>, demonstrates C++17 guaranteed copy elision and materialization, function/member rules, Table 8.1 overload resolution, implicit conversion of string literals, non-pass-through recursion, and <code>decltype</code>. Four snippets in <a href="/demo_ch8_errors.cpp" target="_blank" rel="noopener"><code>demo_ch8_errors.cpp</code></a> show the invalid uses.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch8-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch8-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch8-tabs"></div>
  <div class="real-cmd" id="ch8-cmd"></div>
  <pre class="real-out" id="ch8-out"></pre>
</div>
</section>
'''

CH9_CODE = {
    "foo_overloads": '''class X { ... };
// forward declarations:
void foo(const X&);   // for constant values (read-only access)
void foo(X&);         // for variable values (out parameters)
void foo(X&&);        // for values that are no longer used (move semantics)

X v;
const X c;
foo(v);               // calls foo(X&)
foo(c);               // calls foo(const X&)
foo(X{});             // calls foo(X&&)
foo(std::move(v));    // calls foo(X&&)
foo(std::move(c));    // calls foo(const X&)''',

    "manual_callfoo": '''void callFoo(const X& arg) { // arg binds to all const objects
    foo(arg);               // calls foo(const X&)
}
void callFoo(X& arg) {      // arg binds to lvalues
    foo(arg);               // calls foo(X&)
}
void callFoo(X&& arg) {     // arg binds to rvalues
    foo(std::move(arg));    // needs std::move() to call foo(X&&)
}
// To forward 2 generic arguments perfectly this way: 9 overloads
// To forward 3 generic arguments: 27 overloads
// With const rvalue references: 16 and 64 overloads''',

    "perfect": '''template<typename T>
void callFoo(T&& arg) {
    foo(std::forward<T>(arg));   // equivalent to foo(std::move(arg)) for passed rvalues
}

template<typename T1, typename T2>
void callFoo(T1&& arg1, T2&& arg2) {
    foo(std::forward<T1>(arg1), std::forward<T2>(arg2));
}

template<typename... Ts>
void callFoo(Ts&&... args) {
    foo(std::forward<Ts>(args)...);  // ellipsis AFTER forward<Ts>(args)
}''',

    "forward_impl": '''// std::forward<T>(arg) is effectively:
// - std::move(arg) if an rvalue of type T was passed
// - arg           if an lvalue of type T was passed
// It is a conditional std::move() that preserves type (including const) and value category.
// Do not assume the object still has its value after std::forward<>().''',

    "member_forward": '''class Person {
    std::string name;
public:
    void print() const { std::cout << "print()\\n"; }
    std::string getName() && { return std::move(name); }
    const std::string& getName() const& { return name; }
};
template<typename T>
void foo(T&& x) {
    x.print();                      // OK, no need to forward
    x.getName();                    // calls getName() const&
    std::forward<T>(x).getName();   // calls getName() && for rvalues
}                                   // x is valid but unspecified afterwards''',

    "universal_bind": '''template<typename T>
void callFoo(T&& arg);   // universal/forwarding reference

X v;
const X c;
callFoo(v);               // OK, arg is X&
callFoo(c);               // OK, arg is const X&
callFoo(X{});             // OK, arg is X&&
callFoo(std::move(v));    // OK, arg is X&&
callFoo(std::move(c));    // OK, arg is const X&&

// const/volatile-qualified T&& is NOT universal:
template<typename T>
void callFoo(const T&& arg);   // ordinary rvalue reference
callFoo(c);               // ERROR: c is not an rvalue
callFoo(std::move(c));    // OK, arg is const X&&''',

    "ordinary_vs_universal": '''using Coll = std::vector<std::string>;
void foo(Coll&& arg)       // ordinary rvalue reference (Coll is a concrete type)
{
    Coll coll;             // coll can't be const
    ...
    bar(std::move(arg));   // perfectly forward: use std::move()
}
Coll v;
const Coll c;
foo(v);               // ERROR: can't bind rvalue ref to lvalue
foo(c);               // ERROR
foo(Coll{});          // OK, non-const prvalue
foo(std::move(v));    // OK, non-const xvalue
foo(std::move(c));    // ERROR: can't bind non-const rvalue ref to const xvalue''',

    "template_coll": '''template<typename Coll>
void foo(Coll&& arg)       // universal/forwarding reference
{
    Coll coll;             // coll MAY be const
    ...
    bar(std::forward<Coll>(arg));  // perfectly forward: use std::forward<>(), NOT std::move()
}
std::vector<std::string> v;
const std::vector<std::string> c;
foo(v);               // OK, non-const lvalue
foo(c);               // OK, const lvalue
foo(Coll{});          // OK, non-const prvalue
foo(std::move(v));    // OK, non-const xvalue
foo(std::move(c));    // OK, const xvalue''',

    "table91": '''void f(const X&);                 // read-only access
void f(X&);                       // OUT parameter
void f(X&&);                      // can steal value
void f(const X&&);                // contradicting semantic meaning
template<typename T> void f(T&&); // perfect forwarding

// Priority (smaller = tried first), Table 9.1:
// Call            f(X&)  f(const X&)  f(X&&)  f(const X&&)  f(T&&)
// f(v)              1         3         no        no          2
// f(c)             no         1         no        no          2
// f(X{})           no         4          1         3          2
// f(move(v))       no         4          1         3          2
// f(move(c))       no         3         no         1          2
// The universal reference is always the second-best option.''',

    "universal_ctor": '''#include <iostream>
class X {
public:
    X() = default;
    X(const X&) { std::cout << "copy constructor\\n"; }
    X(X&&)      { std::cout << "move constructor\\n"; }
    template<typename T>
    X(T&&)      { std::cout << "universal constructor\\n"; }
};
int main()
{
    X xv;
    const X xc;
    X xcc{xc};                // OK: calls copy constructor
    X xvc{xv};                // OOPS: calls universal constructor
    X xvm{std::move(xv)};     // OK: calls move constructor
    X xcm{std::move(xc)};     // OOPS: calls universal constructor
}
// copy constructor / universal constructor / move constructor / universal constructor''',

    "constrained_ctor": '''// Since C++20: constrain the universal constructor away for X itself
class X {
public:
    ...
    template<typename T>
    requires (!std::is_same_v<std::remove_cvref_t<T>, X>)
    X(T&&) { std::cout << "universal constructor\\n"; }
};

// Before C++20:
template<typename T,
         typename = typename std::enable_if<
             !std::is_same<typename std::decay<T>::type, X>::value
         >::type>
X(T&&);''',

    "lambda": '''// Since C++20, template parameters in lambdas allow universal references:
auto callFoo = []<typename T>(T&& arg) {   // OK, universal reference
    foo(std::forward<T>(arg));             // perfectly forward arg
};''',
}

CH9_BLOCKS = {
    "foo_overloads": ("foo.hpp", "9.1.1 Overloaded foo() and the five binding cases (book p. 141–142)", CH9_CODE["foo_overloads"]),
    "manual_callfoo": ("callfoo.cpp", "Three overloads needed without perfect forwarding (book p. 142–143)", CH9_CODE["manual_callfoo"]),
    "perfect": ("forward.cpp", "9.2 One template + std::forward<>() (book p. 143–144)", CH9_CODE["perfect"]),
    "forward_impl": ("forward.hpp", "std::forward<>() is a conditional std::move() (book p. 145)", CH9_CODE["forward_impl"]),
    "member_forward": ("person.hpp", "9.2.2 Using std::forward<>() when calling member functions (book p. 146)", CH9_CODE["member_forward"]),
    "universal_bind": ("universal.cpp", "9.2.1 Universal references bind all value categories; const T&& is not universal (book p. 144–145)", CH9_CODE["universal_bind"]),
    "ordinary_vs_universal": ("ordinary.cpp", "9.3.1 Ordinary rvalue reference of a concrete/alias type (book p. 148)", CH9_CODE["ordinary_vs_universal"]),
    "template_coll": ("universal.cpp", "9.3.2 Rvalue reference of a function template parameter (book p. 148–149)", CH9_CODE["template_coll"]),
    "table91": ("table91.hpp", "9.4 Table 9.1 — overload priorities with a universal reference (book p. 149–150)", CH9_CODE["table91"]),
    "universal_ctor": ("generic/universalconstructor.cpp", "9.4.1 The universal constructor trap (book p. 150–151)", CH9_CODE["universal_ctor"]),
    "constrained_ctor": ("constrained.cpp", "Constraining the universal constructor (C++20 requires / C++17 enable_if) (book p. 152)", CH9_CODE["constrained_ctor"]),
    "lambda": ("lambda.cpp", "9.5 Perfect forwarding in C++20 templated lambdas (book p. 152)", CH9_CODE["lambda"]),
}

# Interactive forwarding simulator (§9.2, §9.3, §9.4)
CH9_CALLS = {
    "v": ("X v;  →  callFoo(v)", "X& (lvalue)", "X&", "foo(X&)", "foo(X&&) — WRONG: steals from an lvalue!", "foo(X&)",
          "T is deduced as <code>X&amp;</code>; <code>T&amp;&amp;</code> collapses to <code>X&amp;</code>. <code>std::forward&lt;X&amp;&gt;(arg)</code> returns an lvalue — no move semantics added.", "1 / 3 / no / no / 2"),
    "c": ("const X c;  →  callFoo(c)", "const X& (const lvalue)", "const X&", "foo(const X&)", "foo(const X&) — const rvalue falls back to const&", "foo(const X&)",
          "T is deduced as <code>const X&amp;</code>; constness is preserved. No overload can steal from a const object.", "no / 1 / no / no / 2"),
    "tmp": ("callFoo(X{})", "X (prvalue)", "X&&", "foo(X&&)", "foo(X&&)", "foo(X&) — move semantics LOST!",
            "T is deduced as <code>X</code>; <code>std::forward&lt;X&gt;(arg)</code> is <code>std::move(arg)</code>. Passing <code>arg</code> plainly would use the lvalue overload.", "no / 4 / 1 / 3 / 2"),
    "mv": ("callFoo(std::move(v))", "X (xvalue)", "X&&", "foo(X&&)", "foo(X&&)", "foo(X&) — move semantics LOST!",
           "T is deduced as <code>X</code>; the universal reference forwards the original xvalue as <code>X&amp;&amp;</code>.", "no / 4 / 1 / 3 / 2"),
    "mc": ("callFoo(std::move(c))", "const X (const xvalue)", "const X&&", "foo(const X&)", "foo(const X&) — const rvalue falls back to const&", "foo(const X&)",
           "T is deduced as <code>const X</code>; constness is preserved, and with only three <code>foo()</code> overloads the <code>const X&amp;</code> fallback wins.", "no / 3 / no / 1 / 2"),
}
CH9_METHODS = ["std::forward<T>(arg)", "std::move(arg)", "arg (plain lvalue)"]
CH9_FIXTURE = {
    "program": {
        "key": "ch9_run", "label": "demo_ch9.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 demo_ch9.cpp -o demo_ch9",
        "output": '=== Chapter 9 live demo: Perfect Forwarding ===\n\n[9.1.1] Manual 3-overload forwarding vs. transparent calls:\n callFooManual(v):  callFoo(X&) ->    foo(X&)\n callFooManual(c):  callFoo(const X&) ->    foo(const X&)\n callFooManual(X{}):  callFoo(X&&) ->    foo(X&&)\n callFooManual(std::move(v)):  callFoo(X&&) ->    foo(X&&)\n callFooManual(std::move(c)):  callFoo(const X&) ->    foo(const X&)\n\n[9.2] One template + std::forward<T>() gives identical behavior:\n callFoo(v):  callFoo(T&&): T is X&, std::forward<T>(arg) ->    foo(X&)\n callFoo(c):  callFoo(T&&): T is X& (const), std::forward<T>(arg) ->    foo(const X&)\n callFoo(X{}):  callFoo(T&&): T is X, std::forward<T>(arg) ->    foo(X&&)\n callFoo(std::move(v)):  callFoo(T&&): T is X, std::forward<T>(arg) ->    foo(X&&)\n callFoo(std::move(c)):  callFoo(T&&): T is X (const), std::forward<T>(arg) ->    foo(const X&)\n forwardTwo(v, X{}):\n  forwardTwo ->    foo(X&)\n    foo(X&&)\n forwardAll(v, c, X{}, std::move(v)):\n  forwardAll(4 args) ->    foo(X&)\n    foo(const X&)\n    foo(X&&)\n    foo(X&&)\n\n[9.2.2] std::forward<T>() when calling member functions:\n lvalue Person:\n    Person::print() const\n    Person::getName() const& (access)\n  std::forward<T>(x).getName():    Person::getName() const& (access)\n rvalue Person:\n    Person::print() const\n    Person::getName() const& (access)\n  std::forward<T>(x).getName():    Person::getName() && (steals)\n\n[9.3] Ordinary rvalue reference vs. universal reference:\n  ordinaryColl(Coll&&): size=0\n  ordinaryColl(Coll&&): size=2\n  universalColl(CollT&&): size=2\n  universalColl(CollT&&): size=1\n  universalColl(CollT&&): size=0\n  universalColl(CollT&&): size=2\n  universalColl(CollT&&): size=1\n  ordinaryColl(lvalue) -> ERROR (see demo_ch9_errors.cpp)\n\n[9.4] Table 9.1 — universal reference is always second-best:\n tableF(v):    f(X&) [1]\n tableF(c):    f(const X&) [1]\n tableF(X{}):    f(X&&) [1]\n tableF(move(v)):    f(X&&) [1]\n tableF(move(c)):    f(const X&&) [1]\n\n[9.4.1] Universal constructor trap and constrained fix:\n X xcc{xc} (const lvalue):    UniversalCtor: COPY\n X xvc{xv} (non-const lvalue):    UniversalCtor: UNIVERSAL (hijacks!)\n X xvm{move(xv)} (non-const rvalue):    UniversalCtor: MOVE\n X xcm{move(xc)} (const rvalue):    UniversalCtor: UNIVERSAL (hijacks!)\n constrained {const lvalue}:    ConstrainedCtor: COPY\n constrained {non-const lvalue}:    ConstrainedCtor: COPY\n constrained {non-const rvalue}:    ConstrainedCtor: MOVE\n constrained {const rvalue}:    ConstrainedCtor: COPY\n\n[9.5] Perfect forwarding in a C++20 templated lambda:\n lambda(v):    foo(X&)\n lambda(X{}):    foo(X&&)\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_CONST_T_RREF", "label": "callFoo(const T&&) with an lvalue — const T&& is not a universal reference",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_CONST_T_RREF demo_ch9_errors.cpp",
         "output": """demo_ch9_errors.cpp: In function 'void test()':
demo_ch9_errors.cpp:18:13: error: cannot bind rvalue reference of type 'const X&&' to lvalue of type 'const X'
   18 |     callFoo(c);              // ERROR: c is an lvalue, const T&& binds only to rvalues
      |             ^
demo_ch9_errors.cpp:11:24: note:   initializing argument 1 of 'void callFoo(const T&&) [with T = X]'
   11 | void callFoo(const T&& arg)
      |              ~~~~~~~~~~^~~"""},
        {"key": "CASE_ALIAS_RREF", "label": "ordinaryColl(v) — rvalue reference to a type alias rejects lvalues",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_ALIAS_RREF demo_ch9_errors.cpp",
         "output": """demo_ch9_errors.cpp: In function 'void test()':
demo_ch9_errors.cpp:32:18: error: cannot bind rvalue reference of type 'Coll&&' {aka 'std::vector<std::__cxx11::basic_string<char> >&&'} to lvalue of type 'Coll' {aka 'std::vector<std::__cxx11::basic_string<char> >'}
   32 |     ordinaryColl(v);         // ERROR: cannot bind Coll&& to lvalue
      |                  ^
demo_ch9_errors.cpp:25:26: note:   initializing argument 1 of 'void ordinaryColl(Coll&&)'
   25 | void ordinaryColl(Coll&&)
      |                   ~~~~~~~^~~"""},
        {"key": "CASE_MOVE_IN_UNIVERSAL", "label": "foo(std::move(arg)) inside T&& — unconditional std::move breaks lvalue forwarding",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_MOVE_IN_UNIVERSAL demo_ch9_errors.cpp",
         "output": """demo_ch9_errors.cpp: In instantiation of 'void callFoo(T&&) [with T = X&]':
demo_ch9_errors.cpp:47:12:   required from here
demo_ch9_errors.cpp:42:8: error: cannot bind non-const lvalue reference of type 'X&' to an rvalue of type 'std::remove_reference<X&>::type' {aka 'X'}
   42 |     foo(std::move(arg));     // ERROR for lvalue arguments: foo(X&) cannot take X&&
      |     ~~~^~~~~~~~~~~~~~~~
demo_ch9_errors.cpp:38:10: note:   initializing argument 1 of 'void foo(X&)'
   38 | void foo(X&);
      |          ^~"""},
    ],
}


CHAPTER9_HTML = r'''
<section id="ch9" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 9</span>
  <h2>Perfect Forwarding</h2>
  <p>Book pp. 141–152 · Universal (forwarding) references, <code>std::forward&lt;T&gt;()</code>, overload resolution, the universal-constructor trap, and templated lambdas.</p>
  <div class="badges">
    <span class="badge"><b>12</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter of the book</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Part II begins: move semantics in generic code. Because move semantics is not automatically passed through, templates need a way to forward arguments while preserving both type (including constness) and value category — without writing 9, 27, or 64 overloads.</p>
</section>

<section id="ch9-motivation">
<h3>9.1 Motivation for Perfect Forwarding</h3>
<p>Suppose <code>foo()</code> is overloaded for <code>const X&amp;</code>, <code>X&amp;</code> and <code>X&amp;&amp;</code>, and we want a helper <code>callFoo()</code> that is transparent for all five call forms:</p>
__CH9_FOO_OVERLOADS__
<p>Without perfect forwarding we would need three (or four, with <code>const X&amp;&amp;</code>) overloads of <code>callFoo()</code> — 9 overloads for two generic arguments, 27 for three, or 16 / 64 with const rvalue references:</p>
__CH9_MANUAL_CALLFOO__
<p>In each overload <code>arg</code> is a named lvalue; lvalue-reference overloads pass it as-is, while the rvalue-reference overload must re-apply <code>std::move()</code>. We need a single template that does this conditionally.</p>
</section>

<section id="ch9-implement">
<h3>9.2 Implementing Perfect Forwarding</h3>
<p>Three ingredients: (1) a pure <code>&amp;&amp;</code> parameter (no <code>const</code>/<code>volatile</code>), (2) whose type is a <em>template parameter of the function</em>, and (3) <code>std::forward&lt;T&gt;(arg)</code> from <code>&lt;utility&gt;</code>:</p>
__CH9_PERFECT__
<p>The ellipsis goes after <code>std::forward&lt;Ts&gt;(args)</code> because <code>forward</code> is called for <em>each</em> argument individually.</p>
<h4>9.2.1 Universal (or Forwarding) References</h4>
<p><code>T&amp;&amp;</code> where <code>T</code> is a function template parameter is a <b>universal reference</b> (the standard calls it a <em>forwarding reference</em>). It binds to all value categories and preserves constness:</p>
__CH9_UNIVERSAL_BIND__
<p>Adding <code>const</code> or <code>volatile</code> disqualifies it: <code>const T&amp;&amp;</code> is an ordinary rvalue reference and rejects lvalues.</p>
<h4>9.2.2 std::forward&lt;T&gt;()</h4>
__CH9_FORWARD_IMPL__
<p>You may also use <code>std::forward&lt;T&gt;(x)</code> when calling a member function with reference-qualified overloads, provided you will no longer use <code>x</code>'s value afterwards:</p>
__CH9_MEMBER_FORWARD__
<h4>9.2.3 The Effect of Perfect Forwarding</h4>
<p>With <code>callFoo(v)</code> → <code>foo(X&amp;)</code>, <code>callFoo(c)</code> → <code>foo(const X&amp;)</code>, <code>callFoo(X{})</code> / <code>callFoo(std::move(v))</code> → <code>foo(X&amp;&amp;)</code>, and <code>callFoo(std::move(c))</code> → <code>foo(const X&amp;)</code>, the helper is fully transparent.</p>
</section>

<section id="ch9-diff">
<h3>9.3 Rvalue References versus Universal References</h3>
<p>Both use <code>&amp;&amp;</code>, so always check whether the type is a <em>function template parameter</em> or a concrete type / type alias:</p>
__CH9_ORDINARY_VS_UNIVERSAL__
__CH9_TEMPLATE_COLL__
<p>Inside an ordinary <code>Coll&amp;&amp;</code> you know the argument is non-const and an rvalue → use <code>std::move()</code>. Inside a universal <code>Coll&amp;&amp;</code> the argument may be const or an lvalue → use <code>std::forward&lt;Coll&gt;()</code>.</p>
</section>

<section id="ch9-overload">
<h3>9.4 Overload Resolution with Universal References</h3>
<p>Table 9.1 extends Chapter 8's Table 8.1 with <code>template&lt;typename T&gt; void f(T&amp;&amp;)</code>:</p>
<div class="table-wrap"><table>
<thead><tr><th>Call</th><th>f(X&amp;)</th><th>f(const X&amp;)</th><th>f(X&amp;&amp;)</th><th>f(const X&amp;&amp;)</th><th>f(T&amp;&amp;)</th></tr></thead>
<tbody>
<tr><td><code>f(v)</code></td><td class="ok">1</td><td>3</td><td>no</td><td>no</td><td>2</td></tr>
<tr><td><code>f(c)</code></td><td>no</td><td class="ok">1</td><td>no</td><td>no</td><td>2</td></tr>
<tr><td><code>f(X{})</code></td><td>no</td><td>4</td><td class="ok">1</td><td>3</td><td>2</td></tr>
<tr><td><code>f(std::move(v))</code></td><td>no</td><td>4</td><td class="ok">1</td><td>3</td><td>2</td></tr>
<tr><td><code>f(std::move(c))</code></td><td>no</td><td>3</td><td>no</td><td class="ok">1</td><td>2</td></tr>
</tbody></table></div>
<p>The universal reference is <b>always the second-best option</b>: an exact concrete match wins; needing a conversion (adding const, etc.) loses to instantiating the template for the exact type.</p>
__CH9_TABLE91__
<h4>9.4.1 Fixing Overload Resolution with Universal References</h4>
<p>A single-argument universal constructor beats the copy constructor for non-const lvalues and the move constructor for const rvalues — because no conversion is needed:</p>
__CH9_UNIVERSAL_CTOR__
<p>Avoid such unconstrained generic constructors, or constrain them so they don't participate for the class's own type (C++20 <code>requires</code> / C++17 <code>std::enable_if</code>):</p>
__CH9_CONSTRAINED_CTOR__
</section>

<section id="ch9-lambda">
<h3>9.5 Perfect Forwarding in Lambdas &amp; 9.6 Summary</h3>
<p>Since C++20, lambdas can have template parameters, giving true universal references:</p>
__CH9_LAMBDA__
<div class="callout green"><span class="k">Chapter 9 takeaways</span><ul style="margin:0;padding-left:20px">
  <li><code>name&amp;&amp;</code> is an ordinary rvalue reference unless <code>name</code> is a function template parameter — then it is a universal/forwarding reference binding to all types and value categories.</li>
  <li>Universal reference: <code>T&amp;</code> for lvalues, <code>T&amp;&amp;</code> for rvalues (preserving const).</li>
  <li><code>std::forward&lt;T&gt;()</code> is a conditional <code>std::move()</code>: move only for passed rvalues.</li>
  <li>Universal references are always the second-best overload; avoid unconstrained single-argument universal constructors.</li>
</ul></div>
</section>

<section id="ch9-lab">
<h3>Live Demo · Perfect Forwarding Simulator</h3>
<p>Choose an argument passed to <code>callFoo(T&amp;&amp; arg)</code> and how <code>arg</code> is forwarded to <code>foo()</code>. See the deduced <code>T</code>, the winning overload, and Table 9.1's priority row.</p>
<div class="demo-shell">
  <div class="lbl-mini">Argument →</div>
  <div class="seg" id="ch9-calls" style="flex-wrap:wrap"></div>
  <div class="lbl-mini" style="margin-top:16px">Forwarding inside callFoo() →</div>
  <div class="seg" id="ch9-methods" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch9-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch9-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch9.cpp" target="_blank" rel="noopener"><code>demo_ch9.cpp</code></a> (C++20) compares manual 3-overload forwarding against <code>std::forward&lt;T&gt;()</code>, tests two-argument and variadic forwarding, <code>std::forward</code> on member calls, ordinary vs. universal references, Table 9.1 priorities, the universal constructor trap and its constrained fix, and templated lambdas. Three snippets in <a href="/demo_ch9_errors.cpp" target="_blank" rel="noopener"><code>demo_ch9_errors.cpp</code></a> show common forwarding errors.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch9-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch9-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch9-tabs"></div>
  <div class="real-cmd" id="ch9-cmd"></div>
  <pre class="real-out" id="ch9-out"></pre>
</div>
</section>
'''

CH10_CODE = {
    "universalconst": '''#include <iostream>
#include <string>
void iterate(std::string::iterator beg, std::string::iterator end) {
    std::cout << "do some non-const stuff with the passed range\\n";
}
void iterate(std::string::const_iterator beg, std::string::const_iterator end) {
    std::cout << "do some const stuff with the passed range\\n";
}
template<typename T>
void process(T&& coll) {
    iterate(coll.begin(), coll.end());   // NO std::forward<>()
}
int main() {
    std::string v{"v"};
    const std::string c{"c"};
    process(v);                  // non-const stuff
    process(c);                  // const stuff
    process(std::string{"t"});   // non-const stuff
    process(std::move(v));       // non-const stuff
    process(std::move(c));       // const stuff
}''',

    "forward_twice": '''// Never use std::move() or std::forward<>() twice for the same object:
template<typename T>
void process(T&& coll) {
    iterate(std::forward<T>(coll).begin(),
            std::forward<T>(coll).end());   // ??? two claims "no longer needed"
}
// Using it only once is also questionable: function argument evaluation order is unspecified:
    iterate(coll.begin(), std::forward<T>(coll).end());   // ???''',

    "deduction": '''// For template<typename T> void foo(T&& arg):
// Call             T                  arg
// foo(v)           Type&              Type&
// foo(c)           const Type&        const Type&
// foo(Type{})      Type               Type&&
// foo(move(v))     Type               Type&&
// foo(move(c))     const Type         const Type&&

// Special rule [temp.deduct.call]: if the parameter is an rvalue reference to
// a cv-unqualified template parameter and the argument is an lvalue,
// the type "lvalue reference to T" is used in place of T for deduction.

// Reference collapsing [dcl.ref]:
// Type& & -> Type&      Type& && -> Type&
// Type&& & -> Type&     Type&& && -> Type&&''',

    "const_dependent": '''template<typename T>
void foo(T&& arg)
{
    if constexpr (std::is_const_v<std::remove_reference_t<T>>) {
        ...  // passed argument is const
    } else {
        ...  // passed argument is not const
    }
}
// std::is_const_v<const int&> is FALSE -> must remove_reference first!
// std::is_const_v<std::remove_reference_t<const int&>> is TRUE''',

    "value_cat_dependent": '''template<typename T>
void foo(T&& arg)
{
    if constexpr (std::is_lvalue_reference_v<T>) {
        ...  // passed argument is an lvalue (no move semantics)
    } else {
        ...  // passed argument is an rvalue (has move semantics)
    }
}''',

    "constrain_cpp20": '''// Since C++20: constrain a universal reference to strings
template<typename T>
requires std::same_as<std::remove_cvref_t<T>, std::string>   // exact type, no conversions
void processString(T&&) { ... }

template<typename T>
requires std::convertible_to<T, std::string>                 // implicit conversions (usual choice)
void processString(T&&) { ... }

template<typename T>
requires std::constructible_from<std::string, T>             // even explicit conversions
void processString(T&&) { ... }

// Restrict universal reference to rvalues only:
template<typename T>
requires (!std::is_lvalue_reference_v<T>)
void callFoo(T&& arg) { foo(std::forward<T>(arg)); }''',

    "constrain_cpp11": '''// Before C++20, use enable_if<>:
template<typename T,
         typename = typename std::enable_if<
             std::is_convertible<T, std::string>::value
         >::type>
void processString(T&& args);

// Restrict to exactly std::string (decay removes ref + const):
template<typename T,
         typename = typename std::enable_if<
             std::is_same<typename std::decay<T>::type, std::string>::value
         >::type>
void processString(T&& arg);''',

    "member_rref": '''template<typename T>
void insert(T& coll, typename T::value_type&& arg)  // NOT universal
{
    coll.push_back(arg);
}
std::vector<std::string> coll;
std::string str{"lvalue"};
insert(coll, std::string{"prvalue"});  // OK
insert(coll, str);                     // ERROR: not a universal reference
insert(coll, std::move(str));          // OK''',

    "class_rref": '''template<typename T>
class Coll {
private:
    std::vector<T> values;
public:
    Coll() = default;
    void insert(T&& val) {              // NOT universal (temploid)
        values.push_back(std::move(val));
    }
};
Coll<std::string> coll;
std::string str{"lvalue"};
coll.insert(std::string{"prvalue"});    // OK
coll.insert(str);                       // ERROR
coll.insert(std::move(str));            // OK''',

    "full_spec": '''template<typename Coll, typename T>
void insert(Coll& coll, T&& arg) { ... }    // arg IS universal

template<>
void insert(std::vector<std::string>& coll, std::string&& arg) { ... }  // NOT universal
template<>
void insert(std::vector<std::string>& coll, const std::string& arg) { ... }
template<>
void insert(std::vector<std::string>& coll, std::string& arg) { ... }
template<>
void insert(std::vector<std::string>& coll, const std::string&& arg) { ... }
// Missing any of the 4 full specializations -> primary template may be called''',

    "forward_spec": '''template<typename T>
void f(T&& arg)                 // arg is universal/forwarding reference
{
    g(std::forward<T>(arg));
}
std::string s;
f<std::string>(s);         // ERROR: explicitly specified -> std::string&&
f<std::string&>(s);        // OK, does not move s
f<std::string>(std::move(s));    // OK, moves s
f<std::string&&>(std::move(s));  // OK, equivalent

// std::forward<T>(arg) is static_cast<T&&>(arg)
// std::move(arg)       is static_cast<remove_reference_t<T>&&>(arg)''',

    "conflicting_deduction": '''template<typename T>
void insert(std::vector<T>& vec, T&& elem) {
    vec.push_back(std::forward<T>(elem));
}
std::vector<std::string> coll;
std::string s;
insert(coll, s);           // ERROR: vec deduces T=string, elem deduces T=string&

// Fix 1: remove_reference on the vector's element type
template<typename T>
void insert(std::vector<std::remove_reference_t<T>>& vec, T&& elem) {
    vec.push_back(std::forward<T>(elem));
}
// Fix 2: two template parameters
template<typename T1, typename T2>
void insert(std::vector<T1>& vec, T2&& elem) {
    vec.push_back(std::forward<T2>(elem));
}''',
}

CH10_BLOCKS = {
    "universalconst": ("generic/universalconst.cpp", "10.1.1 Universal reference for constness-dependent dispatch (book p. 154–155)", CH10_CODE["universalconst"]),
    "forward_twice": ("process.hpp", "Why std::forward<>() twice (or once with unspecified evaluation order) is dangerous (book p. 155)", CH10_CODE["forward_twice"]),
    "deduction": ("deduction.hpp", "10.1.2 Deduction table, [temp.deduct.call], and reference collapsing (book p. 156, 165)", CH10_CODE["deduction"]),
    "const_dependent": ("const.cpp", "Compile-time const check with remove_reference_t (book p. 156–157)", CH10_CODE["const_dependent"]),
    "value_cat_dependent": ("value.cpp", "Compile-time lvalue/rvalue check using T (book p. 157)", CH10_CODE["value_cat_dependent"]),
    "constrain_cpp20": ("generic/universaltype.cpp", "10.1.3 Constraining universal references with C++20 concepts (book p. 158–159, 168–169)", CH10_CODE["constrain_cpp20"]),
    "constrain_cpp11": ("universal.hpp", "Pre-C++20 enable_if<> / decay<> constraints (book p. 158–159)", CH10_CODE["constrain_cpp11"]),
    "member_rref": ("generic/universalmem.cpp", "10.2.1 Rvalue reference to a member type is ordinary (book p. 159)", CH10_CODE["member_rref"]),
    "class_rref": ("generic/universalclass.cpp", "10.2.2 T&& in a class template is a temploid — ordinary rvalue reference (book p. 161)", CH10_CODE["class_rref"]),
    "full_spec": ("generic/universalspec.cpp", "10.2.3 Full specializations are ordinary rvalue references (book p. 162–164)", CH10_CODE["full_spec"]),
    "forward_spec": ("forward.hpp", "10.3 std::forward vs std::move and explicit template arguments (book p. 165–167)", CH10_CODE["forward_spec"]),
    "conflicting_deduction": ("insert.cpp", "10.3.2 Conflicting deduction and two fixes (book p. 167–168)", CH10_CODE["conflicting_deduction"]),
}

# Interactive "universal or ordinary rvalue reference?" detector (§10.1–10.3)
CH10_DECLS = {
    "fn_t": ("template&lt;typename T&gt; void f(T&amp;&amp; arg)", "UNIVERSAL", "ok",
             "Pure <code>&amp;&amp;</code> on a <em>function template parameter</em>: binds to all types and value categories; <code>T</code> is <code>Type&amp;</code> for lvalues and <code>Type</code> for rvalues."),
    "fn_const_t": ("template&lt;typename T&gt; void f(const T&amp;&amp; arg)", "ORDINARY", "err",
                   "<code>const</code> disqualifies it: only rvalues (including const rvalues) can bind."),
    "alias": ("using Coll = vector&lt;string&gt;; void f(Coll&amp;&amp; arg)", "ORDINARY", "err",
              "<code>Coll</code> is a concrete type alias, not a function template parameter: rvalues only."),
    "member": ("template&lt;typename T&gt; void f(typename T::value_type&amp;&amp; arg)", "ORDINARY", "err",
               "A member type of a template parameter is a dependent type, not the template parameter itself: rvalues only (§10.2.1)."),
    "class_t": ("template&lt;typename T&gt; class C { void f(T&amp;&amp; arg); };", "ORDINARY", "err",
                "A member of a class template is a <em>temploid</em> — the class's <code>T</code> is fixed at instantiation: rvalues only (§10.2.2)."),
    "fullspec": ("template&lt;&gt; void f&lt;string&gt;(string&amp;&amp; arg)", "ORDINARY", "err",
                 "A full specialization has a concrete parameter type: rvalues only; lvalues go to the primary template (§10.2.3)."),
    "explicit": ("template&lt;typename T&gt; void f(T&amp;&amp;);  // f&lt;string&gt;(s)", "NOT UNIVERSAL AT CALL", "warn",
                 "Explicitly specifying <code>T = std::string</code> makes the parameter <code>std::string&amp;&amp;</code>; pass <code>f&lt;std::string&amp;&gt;(s)</code> for lvalues (§10.3.1)."),
    "lambda": ("auto f = []&lt;typename T&gt;(T&amp;&amp; arg) { };", "UNIVERSAL", "ok",
               "C++20 templated lambda parameters follow the function template parameter rule (§9.5)."),
    "auto": ("void f(auto&amp;&amp; arg)", "UNIVERSAL", "ok",
             "Abbreviated function template (<code>auto&amp;&amp;</code>) is a function template parameter (C++20; Chapter 11)."),
}

CH10_FIXTURE = {
    "program": {
        "key": "ch10_run", "label": "demo_ch10.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 demo_ch10.cpp -o demo_ch10",
        "output": '=== Chapter 10 live demo: Tricky Details of Perfect Forwarding ===\n\n[10.1.1] Universal reference preserves constness without std::forward():\n process(v):    iterate: non-const range (may modify elements)\n process(c):    iterate: const range (read-only)\n process(string{"t"}):    iterate: non-const range (may modify elements)\n process(std::move(v)):    iterate: non-const range (may modify elements)\n process(std::move(c)):    iterate: const range (read-only)\n\n[10.1.2] Deduced T and arg for all five value categories:\n inspect(v):    T is std::string&, arg is lvalue ref, is_const_v<T>=0, is_const_v<remove_reference_t<T>>=0\n      -> non-const branch (compile-time)\n inspect(c):    T is const std::string&, arg is lvalue ref, is_const_v<T>=0, is_const_v<remove_reference_t<T>>=1\n      -> const branch (compile-time)\n inspect(std::string{}):    T is std::string, arg is rvalue ref, is_const_v<T>=0, is_const_v<remove_reference_t<T>>=0\n      -> non-const branch (compile-time)\n inspect(std::move(v)):    T is std::string, arg is rvalue ref, is_const_v<T>=0, is_const_v<remove_reference_t<T>>=0\n      -> non-const branch (compile-time)\n inspect(std::move(c)):    T is const std::string, arg is rvalue ref, is_const_v<T>=1, is_const_v<remove_reference_t<T>>=1\n      -> const branch (compile-time)\n\n[10.1.3] Constraining a universal reference to strings (C++20 concepts):\n    processStringExact: "c"\n    processStringExact: "literal-to-string"\n    processStringConvertible: "hello"\n  processStringExact(42) -> constrained out (see concepts)\n\n[10.2.1] typename T::value_type&& is an ORDINARY rvalue reference:\n  vec.size()=2; insertMemberRRef(vec, str) -> ERROR (see errors file)\n\n[10.2.2] T&& in a class template is an ORDINARY rvalue reference:\n  coll.size()=2; coll.insert(str) -> ERROR (see errors file)\n\n[10.2.3] Full specialization is an ordinary rvalue reference:\n    full specialization for std::string&& (ordinary rvalue ref)\n    primary template (universal reference)\n    full specialization for std::string&& (ordinary rvalue ref)\n    primary template (universal reference)\n  svec.size()=4\n\n[10.3] Reference collapsing and std::forward<T>(arg) = static_cast<T&&>(arg):\n    std::forward<T>(arg) is static_cast<T&&> -> lvalue (no move)\n    std::forward<T>(arg) is static_cast<T&&> -> lvalue (no move)\n    std::forward<T>(arg) is static_cast<T&&> -> xvalue (moves)\n    std::forward<T>(arg) is static_cast<T&&> -> xvalue (moves)\n    std::forward<T>(arg) is static_cast<T&&> -> xvalue (moves)\n  f<std::string>(s) -> ERROR (explicit type removes universality); f<std::string&>(s) OK\n\n[10.3.2] Fixing conflicting template parameter deduction:\n    insertFixed1: size=1\n    insertFixed1: size=2\n    insertFixed2: size=3\n    insertFixed2: size=4\n  fvec.size()=4\n\n[10.3.3] Universal reference restricted to rvalues via requires:\n    callFooRVOnly accepted an rvalue\n    callFooRVOnly accepted an rvalue\n  callFooRVOnly(lvalue) -> constrained out (see concepts)\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_MEMBER_RREF", "label": "insert(coll, str) — typename T::value_type&& is an ordinary rvalue reference",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_MEMBER_RREF demo_ch10_errors.cpp",
         "output": """demo_ch10_errors.cpp: In function 'void test()':
demo_ch10_errors.cpp:18:18: error: cannot bind rvalue reference of type 'std::vector<std::__cxx11::basic_string<char> >::value_type&&' {aka 'std::__cxx11::basic_string<char>&&'} to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   18 |     insert(coll, str);       // ERROR: T::value_type&& binds only to rvalues
      |                  ^~~
demo_ch10_errors.cpp:10:47: note:   initializing argument 2 of 'void insert(T&, typename T::value_type&&) [with T = std::vector<std::__cxx11::basic_string<char> >; typename T::value_type = std::__cxx11::basic_string<char>]'
   10 | void insert(T& coll, typename T::value_type&& arg)
      |                      ~~~~~~~~~~~~~~~~~~~~~~~~~^~~"""},
        {"key": "CASE_CLASS_TEMPLATE_RREF", "label": "coll.insert(str) — T&& inside a class template is an ordinary rvalue reference",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_CLASS_TEMPLATE_RREF demo_ch10_errors.cpp",
         "output": """demo_ch10_errors.cpp: In function 'void test()':
demo_ch10_errors.cpp:34:17: error: cannot bind rvalue reference of type 'std::__cxx11::basic_string<char>&&' to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   34 |     coll.insert(str);        // ERROR: cannot bind std::string&& to lvalue
      |                 ^~~
demo_ch10_errors.cpp:28:21: note:   initializing argument 1 of 'void Coll<T>::insert(T&&) [with T = std::__cxx11::basic_string<char>]'
   28 |     void insert(T&& val) { values.push_back(std::move(val)); }
      |                 ~~~~^~~"""},
        {"key": "CASE_EXPLICIT_T", "label": "f<std::string>(s) — explicitly specifying T removes universality",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_EXPLICIT_T demo_ch10_errors.cpp",
         "output": """demo_ch10_errors.cpp: In function 'void test()':
demo_ch10_errors.cpp:48:20: error: cannot bind rvalue reference of type 'std::__cxx11::basic_string<char>&&' to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   48 |     f<std::string>(s);       // ERROR: parameter is std::string&&, not universal
      |                    ^
demo_ch10_errors.cpp:41:12: note:   initializing argument 1 of 'void f(T&&) [with T = std::__cxx11::basic_string<char>]'
   41 | void f(T&& arg)
      |        ~~~~^~~"""},
        {"key": "CASE_CONFLICT_DEDUCTION", "label": "insert(coll, s) — conflicting deduction of T from vector<T>& and T&&",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_CONFLICT_DEDUCTION demo_ch10_errors.cpp",
         "output": """demo_ch10_errors.cpp: In function 'void test()':
demo_ch10_errors.cpp:63:11: error: no matching function for call to 'insert(std::vector<std::__cxx11::basic_string<char> >&, std::string&)'
   63 |     insert(coll, s);         // ERROR: T = std::string vs T = std::string&
      |     ~~~~~~^~~~~~~~~
demo_ch10_errors.cpp:55:6: note: candidate: 'template<class T> void insert(std::vector<T>&, T&&)'
   55 | void insert(std::vector<T>& vec, T&& elem)
      |      ^~~~~~
demo_ch10_errors.cpp:55:6: note:   template argument deduction/substitution failed:
demo_ch10_errors.cpp:63:11: note:   deduced conflicting types for parameter 'T' ('std::__cxx11::basic_string<char>' and 'std::string&' {aka 'std::__cxx11::basic_string<char>&'})
   63 |     insert(coll, s);         // ERROR: T = std::string vs T = std::string&
      |     ~~~~~~^~~~~~~~~"""},
    ],
}


CHAPTER10_HTML = r'''
<section id="ch10" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 10</span>
  <h2>Tricky Details of Perfect Forwarding</h2>
  <p>Book pp. 153–171 · Non-forwarding universal references, exact rules for when <code>&amp;&amp;</code> is universal, type deduction and reference collapsing, and why the standard has two names for the same thing.</p>
  <div class="badges">
    <span class="badge"><b>12</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter of the book</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Universal references are not only for forwarding — they can preserve constness across all value categories. But because they share syntax with ordinary rvalue references, several corner cases trip up even experienced C++ programmers.</p>
</section>

<section id="ch10-nonfwd">
<h3>10.1 Universal References as Non-Forwarding References</h3>
<h4>10.1.1 Universal References and const</h4>
<p><code>const X&amp;</code> binds everything but <em>loses</em> whether the argument was const. A universal reference preserves constness for all value categories — so one template can dispatch between <code>iterator</code> and <code>const_iterator</code> without overloading:</p>
__CH10_UNIVERSALCONST__
<p>Here no <code>std::forward&lt;T&gt;()</code> is used; we just want to refer universally to both const and non-const objects and may even use <code>coll</code> afterwards. Never call <code>std::move()</code> or <code>std::forward&lt;&gt;()</code> twice for the same object — and using it once inside an argument list is questionable because function argument evaluation order is unspecified:</p>
__CH10_FORWARD_TWICE__
<h4>10.1.2 Universal References in Detail</h4>
<div class="table-wrap"><table>
<thead><tr><th>Call to <code>foo(T&amp;&amp; arg)</code></th><th>Deduced <code>T</code></th><th>Type of <code>arg</code></th></tr></thead>
<tbody>
<tr><td><code>foo(v)</code></td><td><code>Type&amp;</code></td><td><code>Type&amp;</code></td></tr>
<tr><td><code>foo(c)</code></td><td><code>const Type&amp;</code></td><td><code>const Type&amp;</code></td></tr>
<tr><td><code>foo(Type{})</code></td><td><code>Type</code></td><td><code>Type&amp;&amp;</code></td></tr>
<tr><td><code>foo(std::move(v))</code></td><td><code>Type</code></td><td><code>Type&amp;&amp;</code></td></tr>
<tr><td><code>foo(std::move(c))</code></td><td><code>const Type</code></td><td><code>const Type&amp;&amp;</code></td></tr>
</tbody></table></div>
<p><code>arg</code> knows the value, its type and constness; <code>T</code> carries the lvalue/rvalue information. Use <code>std::remove_reference_t&lt;T&gt;</code> before checking constness, because <code>std::is_const_v&lt;const int&amp;&gt;</code> is <code>false</code>:</p>
__CH10_DEDUCTION__
__CH10_CONST_DEPENDENT__
__CH10_VALUE_CAT_DEPENDENT__
<h4>10.1.3 Universal References of Specific Types</h4>
<p>You cannot write <code>void processString(std::string&amp;&amp;&amp;)</code> — a universal reference of a specific type requires C++20 concepts or pre-C++20 <code>enable_if&lt;&gt;</code>. Decide which conversions to allow: <code>std::same_as&lt;std::remove_cvref_t&lt;T&gt;, std::string&gt;</code> (exact), <code>std::convertible_to&lt;T, std::string&gt;</code> (usual choice), or <code>std::constructible_from&lt;std::string, T&gt;</code> (explicit conversions):</p>
__CH10_CONSTRAIN_CPP20__
__CH10_CONSTRAIN_CPP11__
</section>

<section id="ch10-ordinary">
<h3>10.2 Universal or Ordinary Rvalue Reference?</h3>
<p>Only a <b>non-const, non-volatile rvalue reference to a function template parameter</b> is universal. All of the following look like <code>&amp;&amp;</code> but are ordinary rvalue references (rvalues only):</p>
__CH10_MEMBER_RREF__
__CH10_CLASS_RREF__
__CH10_FULL_SPEC__
<p>A function inside a class template is a <em>temploid</em>: its rules are those of an ordinary function once the class is instantiated. A full specialization similarly has concrete parameter types — to cover all cases of a universal primary template you need four specializations (<code>X&amp;</code>, <code>const X&amp;</code>, <code>X&amp;&amp;</code>, <code>const X&amp;&amp;</code>), or the primary template will still be chosen for omitted cases.</p>
</section>

<section id="ch10-standard">
<h3>10.3 How the Standard Specifies Perfect Forwarding</h3>
<p>The special deduction rule [temp.deduct.call]: when the parameter is an rvalue reference to a cv-unqualified template parameter and the argument is an lvalue, <code>T&amp;</code> is used for deduction. Reference collapsing [dcl.ref] then yields:</p>
<div class="table-wrap"><table>
<thead><tr><th>Type</th><th>Collapses to</th></tr></thead>
<tbody>
<tr><td><code>Type&amp; &amp;</code></td><td><code>Type&amp;</code></td></tr>
<tr><td><code>Type&amp; &amp;&amp;</code></td><td><code>Type&amp;</code></td></tr>
<tr><td><code>Type&amp;&amp; &amp;</code></td><td><code>Type&amp;</code></td></tr>
<tr><td><code>Type&amp;&amp; &amp;&amp;</code></td><td><code>Type&amp;&amp;</code></td></tr>
</tbody></table></div>
<p><code>std::move(t)</code> is <code>static_cast&lt;remove_reference_t&lt;T&gt;&amp;&amp;&gt;(t)</code>, while <code>std::forward&lt;T&gt;(t)</code> is <code>static_cast&lt;T&amp;&amp;&gt;(t)</code> — adding rvalue referenceness only, so reference collapsing makes it a no-op for lvalues. Note also that string literals are lvalues (<code>T = const char(&amp;)[3]</code>) and references to functions are always lvalues, even after <code>std::move(func)</code>.</p>
__CH10_FORWARD_SPEC__
<h4>10.3.2 Conflicting Template Parameter Deduction</h4>
__CH10_CONFLICTING_DEDUCTION__
<h4>10.3.3 Pure Rvalue References of Generic Types</h4>
<p>Deduction of <code>T = Type&amp;</code> for lvalues lets you reject lvalues with a constraint: <code>template&lt;typename T&gt; requires (!std::is_lvalue_reference_v&lt;T&gt;) void callFoo(T&amp;&amp; arg);</code> (or <code>std::enable_if</code> before C++20).</p>
</section>

<section id="ch10-nasty">
<h3>10.4 Nasty Details &amp; 10.5 Summary</h3>
<p><b>Two names for one thing:</b> Scott Meyers popularized <em>universal reference</em> in 2012; the C++17 committee coined <em>forwarding reference</em> (N4164) because these references can also be used purely to bind universally while preserving constness. The book prefers “universal/forwarding reference”. <b>Why <code>&amp;&amp;</code> for both?</b> A distinct <code>&amp;&amp;&amp;</code> syntax would have been clearer — the lesson being that a ridiculous but clear syntax beats a cool but confusing mess.</p>
<div class="callout green"><span class="k">Chapter 10 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Universal references bind to all const/non-const objects without losing constness, even without <code>std::forward&lt;&gt;()</code>.</li>
  <li>Only rvalue references of function template parameters are universal; member types, class template parameters, full specializations and explicit template arguments are ordinary.</li>
  <li>Constrain universal references to specific types or to rvalues only using concepts (C++20) or <code>enable_if&lt;&gt;</code> (C++11–17).</li>
  <li><code>std::forward&lt;T&gt;()</code> = <code>static_cast&lt;T&amp;&amp;&gt;(t)</code> with reference collapsing; <code>std::move()</code> always casts to an rvalue reference.</li>
  <li>Avoid calling <code>std::move()</code>/<code>std::forward&lt;&gt;()</code> twice for the same object.</li>
</ul></div>
</section>

<section id="ch10-lab">
<h3>Live Demo · Universal or Ordinary Rvalue Reference?</h3>
<p>Select a declaration to see whether its <code>&amp;&amp;</code> is universal/forwarding or ordinary, and why.</p>
<div class="demo-shell">
  <div class="lbl-mini">Declaration →</div>
  <div class="seg" id="ch10-decls" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch10-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch10-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch10.cpp" target="_blank" rel="noopener"><code>demo_ch10.cpp</code></a> (C++20) demonstrates constness-preserving non-forwarding universal references, the deduction table, concept constraints, member/class-template/full-specialization rvalue references, reference collapsing, conflicting deduction fixes, and rvalue-only universal references. Four snippets in <a href="/demo_ch10_errors.cpp" target="_blank" rel="noopener"><code>demo_ch10_errors.cpp</code></a> show the classic errors.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch10-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch10-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch10-tabs"></div>
  <div class="real-cmd" id="ch10-cmd"></div>
  <pre class="real-out" id="ch10-out"></pre>
</div>
</section>
'''

CH11_CODE = {
    "perfectpass": '''// pass return value of compute() to process():
process(compute(t));    // OK, uses perfect forwarding of returned value

// Overloaded process():
void process(const std::string&);
void process(std::string&);
void process(std::string&&);''',

    "computes": '''const std::string& computeConstLRef(const std::string& str) { return str; }
std::string& computeLRef(std::string& str) { return str; }
std::string&& computeRRef(std::string&& str) { return std::move(str); }
std::string computeValue(const std::string& str) { return str; }
// NEVER do these (they disable move semantics):
const std::string computeConstValue(const std::string& str) { return str; }
const std::string&& computeConstRRef(const std::string&& str) { return std::move(str); }''',

    "main_pass": '''process(computeConstLRef("tmp"));        // process(const std::string&)
std::string str{"lvalue"};
process(computeLRef(str));               // process(std::string&)
process(computeRRef("tmp"));             // process(std::string&&)
process(computeRRef(std::move(str)));    // process(std::string&&)
process(computeValue("tmp"));            // process(std::string&&)
process(computeConstValue("tmp"));       // process(const std::string&)  <- no move!
process(computeConstRRef("tmp"));        // process(const std::string&)  <- no move!''',

    "delayed": '''// pass return value of compute() to process() with some delay:
auto&& ret = compute(t);                 // initialize a universal reference
...
process(std::forward<decltype(ret)>(ret)); // OK, perfect forwarding of returned value

// or with brace initialization:
auto&& ret{compute(t)};
...
process(std::forward<decltype(ret)>(ret));''',

    "deduction": '''// forward declarations:
std::string retByValue();
std::string& retByRef();
std::string&& retByRefRef();
const std::string& retByConstRef();
const std::string&& retByConstRefRef();

std::string s;
auto&& r1{s};                   // std::string&
auto&& r2{std::move(s)};        // std::string&&
auto&& r3{retByValue()};        // std::string&&
auto&& r4{retByRef()};          // std::string&
auto&& r5{retByRefRef()};       // std::string&&
auto&& r6{retByConstRef()};     // const std::string&
auto&& r7{retByConstRefRef()};  // const std::string&&
auto&& r8{"hello"};             // const char (&)[6]  (string literal is lvalue)
auto&& r9{someFunc};            // lvalue of void (&)(int) (functions are lvalues)''',

    "forward_decltype": '''auto&& ref{ ... };
foo(std::forward<decltype(ref)>(ref));  // becomes foo(std::move(ref)) for rvalues

// If decltype(ref) is an lvalue reference -> cast to lvalue ref (no move semantics)
// If decltype(ref) is an rvalue reference -> cast to rvalue ref (same effect as std::move())''',

    "rangefor_spec": '''std::vector<std::string> coll;
...
for (const auto& s : coll) { ... }

// is equivalent to:
auto&& range = coll;     // universal reference: bind once, use twice
auto pos = range.begin();
auto end = range.end();
for ( ; pos != end; ++pos ) {
    const auto& s = *pos;
    ...
}
// Works for: non-const lvalues, const lvalues, AND prvalue temporaries.
// auto       -> copies the range (slow, disables modification)
// auto&      -> cannot bind to a temporary prvalue
// const auto&-> loses non-constness''',

    "rangefor_trap": '''std::vector<std::string> createStrings();
...
for (char c : createStrings().at(0)) {   // FATAL RUNTIME ERROR
    ...
}
// expands to:
auto&& range = createStrings().at(0);  // OOPS: reference to element of temporary
auto pos = range.begin();              // return value of createStrings() destroyed here
auto end = range.end();
// ... iterates over destroyed strings''',

    "vector_bool": '''template<typename Coll, typename T>
void assign(Coll& coll, const T& value) {
    for (auto& elem : coll) {   // ERROR for std::vector<bool>
        elem = value;
    }
}
std::vector<bool> collB{false, true, false};
assign(collB, true);   // ERROR: cannot bind non-const lvalue ref to an rvalue

// std::vector<bool> is a partial specialization with proxy "reference" objects
// returned by dereferencing its iterator.
// Fix: use a universal reference for the loop element:
template<typename Coll, typename T>
void assign(Coll& coll, const T& value) {
    for (auto&& elem : coll) {  // binds even to prvalue proxy types
        elem = value;
    }
}
assign(collB, true);   // OK''',

    "lambda": '''auto callFoo = [](auto&& arg) {   // arg is a universal/forwarding reference
    foo(std::forward<decltype(arg)>(arg));
};
std::string s{"BLM"};
callFoo(s);                // OK, arg is std::string&
callFoo(std::move(s));     // OK, arg is std::string&&

// variadic generic lambda:
[](auto&&... args) {
    foo(std::forward<decltype(args)>(args)...);
};
// Expands to a closure with template<typename... Args> auto operator()(Args&&... args) const

// const auto&& is NOT universal (only rvalues):
auto bad = [](const auto&& arg) { ... };''',

    "cpp20_func": '''// Since C++20, auto&& in an ordinary function declaration is an abbreviated
// function template (universal/forwarding reference):
void callFoo(auto&& val) {
    foo(std::forward<decltype(val)>(val));
}
// equivalent to:
template<typename T>
void callFoo(T&& val) {
    foo(std::forward<T>(val));
}

std::string s;
callFoo<std::string>(s);          // ERROR: cannot bind rvalue ref to lvalue
callFoo<std::string&>(s);         // OK, does not move s
callFoo<std::string>(std::move(s));    // OK, moves s
callFoo<std::string&&>(std::move(s));  // OK, equivalent''',
}

CH11_BLOCKS = {
    "perfectpass": ("perfectpass.cpp", "11.1 Default perfect passing of return values (book p. 173)", CH11_CODE["perfectpass"]),
    "computes": ("perfectpass.cpp", "Return-value variants — do not return const values or const&& (book p. 175)", CH11_CODE["computes"]),
    "main_pass": ("perfectpass.cpp", "Which process() overload wins for each return type (book p. 174–175)", CH11_CODE["main_pass"]),
    "delayed": ("perfectautorefref.cpp", "11.2 Delayed perfect passing with auto&& (book p. 176)", CH11_CODE["delayed"]),
    "deduction": ("perfectautorefref.cpp", "11.2.1 Deduced types of auto&& references (book p. 176–177)", CH11_CODE["deduction"]),
    "forward_decltype": ("perfectautorefref.cpp", "11.2.2 std::forward<decltype(ref)>(ref) (book p. 177–178)", CH11_CODE["forward_decltype"]),
    "rangefor_spec": ("rangefor.cpp", "11.3.1 The range-based for loop expands to auto&& range (book p. 178–179)", CH11_CODE["rangefor_spec"]),
    "rangefor_trap": ("rangefor.cpp", "Lifetime trap: binding auto&& to a reference inside a temporary (book p. 179–180)", CH11_CODE["rangefor_trap"]),
    "vector_bool": ("assign.cpp", "11.3.2 proxy element types in std::vector<bool> (book p. 180–181)", CH11_CODE["vector_bool"]),
    "lambda": ("lambda.cpp", "11.4 Perfect forwarding in generic lambdas (book p. 182)", CH11_CODE["lambda"]),
    "cpp20_func": ("func.cpp", "11.5 auto&& in C++20 ordinary function declarations (book p. 183)", CH11_CODE["cpp20_func"]),
}

# Interactive auto&& deduction & delayed forwarding explorer (§11.2)
CH11_INITS = {
    "s": ("auto&& ref{s};  (named string)", "std::string&", "plain lvalue — no move", "Named objects are lvalues, so <code>auto&amp;&amp;</code> deduces an lvalue reference; <code>std::forward&lt;decltype(ref)&gt;</code> is a no-op."),
    "move_s": ("auto&& ref{std::move(s)};", "std::string&&", "std::move(ref) — moves", "An xvalue initializer deduces <code>std::string&amp;&amp;</code>; forwarding casts it to an rvalue reference."),
    "value": ("auto&& ref{computeValue(t)};", "std::string&&", "std::move(ref) — moves", "A prvalue return-by-value deduces <code>std::string&amp;&amp;</code>; forwarding restores move semantics."),
    "lref": ("auto&& ref{computeLRef(t)};", "std::string&", "plain lvalue — no move", "An lvalue reference return deduces <code>std::string&amp;</code>; <code>std::forward</code> has no effect."),
    "rref": ("auto&& ref{computeRRef(std::move(t))};", "std::string&&", "std::move(ref) — moves", "An xvalue return (<code>std::string&amp;&amp;</code>) deduces <code>std::string&amp;&amp;</code>."),
    "clref": ("auto&& ref{computeConstRef(t)};", "const std::string&", "plain const lvalue — no move", "Constness is preserved: <code>const std::string&amp;</code>."),
    "crref": ("auto&& ref{computeConstRRef(std::move(t))};", "const std::string&&", "const rvalue — falls back to const&", "A const xvalue deduces <code>const std::string&amp;&amp;</code>; <code>std::forward</code> produces a const rvalue, which copies via <code>const&amp;</code> if no <code>const&amp;&amp;</code> overload exists."),
    "strlit": ('auto&& ref{"hello"};', "const char (&)[6]", "plain lvalue — no move", "String literals are lvalues of character array type (unlike all other literals)."),
    "func": ("auto&& ref{someFunc};", "std::string (&)(int)", "plain lvalue — no move", "Functions and references to functions are <em>always</em> lvalues, even after <code>std::move(func)</code>."),
    "const_auto": ("const auto&& ref{std::move(t)};", "const std::string&&", "NOT universal (rvalues only)", "Adding <code>const</code> disqualifies <code>auto&amp;&amp;</code> as a universal reference — lvalues are rejected."),
}

CH11_FIXTURE = {
    "program": {
        "key": "ch11_run", "label": "demo_ch11.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 demo_ch11.cpp -o demo_ch11",
        "output": '=== Chapter 11 live demo: Perfect Passing with auto&& ===\n\n[11.1] Direct passing of return values preserves type and value category:\n process(computeConstLRef("tmp")):    process(const std::string&)\n process(computeLRef(str)):    process(std::string&)\n process(computeRRef("tmp")):    process(std::string&&)\n process(computeRRef(std::move(str))):    process(std::string&&)\n process(computeValue("tmp")):    process(std::string&&)\n process(computeConstValue("tmp")):      process(const std::string&)\n process(computeConstRRef("tmp")):      process(const std::string&)\n  -> never return a by-value result or non-const && as const (disables moves)\n\n[11.2.1] Deduced types of auto&& references:\n  auto&& r1{s}:                     std::string&\n  auto&& r2{std::move(s)}:          std::string&&\n  auto&& r3{retByValue()}:          std::string&&\n  auto&& r4{retByRef()}:            std::string&\n  auto&& r5{retByRefRef()}:         std::string&&\n  auto&& r6{retByConstRef()}:       const std::string&\n  auto&& r7{retByConstRefRef()}:    const std::string&&\n  auto&& r8{"hello"}:              const char (&)[6]\n  auto&& r9{someFunc}:              std::string (&)(int) (function -> lvalue)\n\n[11.2.2] Delayed perfect passing via std::forward<decltype(ret)>:\n delayed lvalue ref ->    process(std::string&)\n delayed returned value ->    process(std::string&&)\n delayed rvalue ref ->    process(std::string&&)\n\n[11.3] Range-based for expands to auto&& range + begin/end:\n  non-const lvalue range: 0 16 30 \n  vector<bool> proxy elements (for (auto&& elem : coll)):\n  after assign(collB, true): 111\n  for (auto& elem : collB) -> ERROR (see demo_ch11_errors.cpp)\n\n[11.4] Generic lambda perfect forwarding [](auto&& arg):\n callFooLambda(lval):      foo(std::string&)\n callFooLambda(std::move(lval)):      foo(std::string&&)\n callFooVariadic(lval, std::string{"rvalue"}):\n      foo(std::string&)\n      foo(std::string&&)\n [](const auto&& arg) rejects lvalues (see errors file)\n\n[11.5] C++20 ordinary function with auto&&:\n callFooAuto(s2):      foo(std::string&)\n callFooAuto(std::move(s2)):      foo(std::string&&)\n callFooFunc<std::string&>(s2):      foo(std::string&)\n callFoo<std::string>(s2) -> ERROR (see errors file)\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_ASSIGN_VECTOR_BOOL", "label": "for (auto& elem : collB) — cannot bind non-const lvalue ref to vector<bool>'s proxy",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_ASSIGN_VECTOR_BOOL demo_ch11_errors.cpp",
         "output": """demo_ch11_errors.cpp: In instantiation of 'void assign(Coll&, const T&) [with Coll = std::vector<bool>; T = bool]':
demo_ch11_errors.cpp:18:11:   required from here
demo_ch11_errors.cpp:11:5: error: cannot bind non-const lvalue reference of type 'std::_Bit_reference&' to an rvalue of type 'std::_Bit_iterator::reference'
   11 |     for (auto& elem : coll) {
      |     ^~~"""},
        {"key": "CASE_CONST_AUTO_RREF", "label": "[](const auto&& arg) called with an lvalue — const auto&& is not universal",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_CONST_AUTO_RREF demo_ch11_errors.cpp",
         "output": """demo_ch11_errors.cpp: In function 'void test()':
demo_ch11_errors.cpp:28:12: error: no match for call to '(test()::<lambda(const auto:11&&)>) (std::string&)'
   28 |     callFoo(s);              // ERROR: const auto&& binds only to rvalues
      |     ~~~~~~~^~~
demo_ch11_errors.cpp:26:20: note: candidate: 'test()::<lambda(const auto:11&&)> [with auto:11 = std::__cxx11::basic_string<char>]' (near match)
   26 |     auto callFoo = [](const auto&& arg) { (void)arg; };
      |                    ^
demo_ch11_errors.cpp:28:13: error: cannot bind rvalue reference of type 'const std::__cxx11::basic_string<char>&&' to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   28 |     callFoo(s);              // ERROR: const auto&& binds only to rvalues
      |             ^"""},
        {"key": "CASE_EXPLICIT_AUTO", "label": "callFoo<std::string>(s) — explicit template argument removes universality",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_EXPLICIT_AUTO demo_ch11_errors.cpp",
         "output": """demo_ch11_errors.cpp: In function 'void test()':
demo_ch11_errors.cpp:38:26: error: cannot bind rvalue reference of type 'std::__cxx11::basic_string<char>&&' to lvalue of type 'std::string' {aka 'std::__cxx11::basic_string<char>'}
   38 |     callFoo<std::string>(s); // ERROR: parameter becomes std::string&&
      |                          ^
demo_ch11_errors.cpp:34:21: note:   initializing argument 1 of 'void callFoo(auto:11&&) [with auto:11 = std::__cxx11::basic_string<char>]'
   34 | void callFoo(auto&& val) { (void)val; }
      |              ~~~~~~~^~~"""},
    ],
}


CHAPTER11_HTML = r'''
<section id="ch11" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 11</span>
  <h2>Perfect Passing with <code>auto&amp;&amp;</code></h2>
  <p>Book pp. 173–183 · Passing return values without losing their type or value category, <code>auto&amp;&amp;</code> universal references, the range-based <code>for</code> loop, proxy types, and generic lambdas.</p>
  <div class="badges">
    <span class="badge"><b>11</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter of the book</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Chapter 9 covered perfectly forwarding <em>parameters</em>. This chapter is about passing <em>return values</em> perfectly — and why <code>auto&amp;&amp;</code> is also the key to proxy types like <code>std::vector&lt;bool&gt;</code>.</p>
</section>

<section id="ch11-default">
<h3>11.1 Default Perfect Passing</h3>
__CH11_PERFECTPASS__
<p>Passing a return value directly to another function is already perfect: its type and value category are preserved automatically, and move semantics is used if supported. The table below summarizes all return kinds:</p>
__CH11_COMPUTES__
__CH11_MAIN_PASS__
<div class="callout amber"><span class="k">Golden rule</span> Do not return by value with <code>const</code>, and do not mark returned non-const rvalue references with <code>const</code> — both disable move semantics by forcing the <code>const&amp;</code> overload.</div>
</section>

<section id="ch11-autoref">
<h3>11.2 Universal References with <code>auto&amp;&amp;</code></h3>
<p>When you need to keep a return value's type and value category for <em>later</em> passing, declare a universal reference with <code>auto&amp;&amp;</code> and forward with <code>std::forward&lt;decltype(ref)&gt;(ref)</code>:</p>
__CH11_DELAYED__
<h4>11.2.1 Type Deduction of <code>auto&amp;&amp;</code></h4>
<p>Deduction follows the same rules as <code>T&amp;&amp;</code> function template parameters: an lvalue initializer gives <code>Type&amp;</code>, an rvalue initializer gives <code>Type&amp;&amp;</code> (constness preserved):</p>
__CH11_DEDUCTION__
<h4>11.2.2 Perfectly Forwarding an <code>auto&amp;&amp;</code> Reference</h4>
__CH11_FORWARD_DECLTYPE__
<p>So <code>process(std::forward&lt;decltype(ret)&gt;(ret))</code> expands to <code>process(std::move(ret))</code> if and only if <code>compute()</code> returned an rvalue.</p>
</section>

<section id="ch11-rangefor">
<h3>11.3 <code>auto&amp;&amp;</code> as Non-Forwarding Reference</h3>
<h4>11.3.1 Universal References and the Range-Based for Loop</h4>
__CH11_RANGEFOR_SPEC__
<p>This design also has a known lifetime trap: binding <code>auto&amp;&amp; range</code> to a reference returned from a temporary extends only the <em>reference's</em> lifetime, not the temporary's:</p>
__CH11_RANGEFOR_TRAP__
<h4>11.3.2 Universal References for Proxy Elements</h4>
<p>Generic code that modifies elements often uses <code>for (auto&amp; elem : coll)</code> — which fails for <code>std::vector&lt;bool&gt;</code> because dereferencing its iterator yields a proxy <em>prvalue</em>, not a <code>bool&amp;</code>. Use <code>for (auto&amp;&amp; elem : coll)</code> instead:</p>
__CH11_VECTOR_BOOL__
</section>

<section id="ch11-lambdas">
<h3>11.4–11.6 Lambdas, C++20 Functions &amp; Summary</h3>
<p>Generic lambdas use <code>auto&amp;&amp;</code> parameters for perfect forwarding with <code>std::forward&lt;decltype(arg)&gt;(arg)</code>; a lambda is simply a closure class with a templated <code>operator()</code>. Since C++20 you can also declare ordinary functions with <code>auto&amp;&amp;</code> as an abbreviated function template:</p>
__CH11_LAMBDA__
__CH11_CPP20_FUNC__
<div class="callout green"><span class="k">Chapter 11 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Direct passing of a return value is already perfect; never return by value or <code>&amp;&amp;</code> with <code>const</code>.</li>
  <li><code>auto&amp;&amp;</code> declares a universal reference for an <em>initialized variable</em>: <code>Type&amp;</code> for lvalues, <code>Type&amp;&amp;</code> for rvalues.</li>
  <li>Forward it with <code>std::forward&lt;decltype(ref)&gt;(ref)</code>.</li>
  <li>Universal references preserve constness across multiple uses, and bind to proxy types such as <code>std::vector&lt;bool&gt;::reference</code> — use <code>auto&amp;&amp; elem</code> in generic range-based <code>for</code> loops.</li>
  <li><code>auto&amp;&amp;</code> in lambdas (all C++11 generic lambdas) and ordinary functions (C++20) is a shortcut for universal reference template parameters.</li>
</ul></div>
</section>

<section id="ch11-lab">
<h3>Live Demo · <code>auto&amp;&amp;</code> Deduction &amp; Delayed Forwarding</h3>
<p>Choose an initializer for <code>auto&amp;&amp; ref</code> to see the deduced type and what <code>std::forward&lt;decltype(ref)&gt;(ref)</code> does.</p>
<div class="demo-shell">
  <div class="lbl-mini">Initializer →</div>
  <div class="seg" id="ch11-inits" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch11-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch11-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch11.cpp" target="_blank" rel="noopener"><code>demo_ch11.cpp</code></a> (C++20) runs all return-value overloads, the <code>auto&amp;&amp;</code> deduction table, delayed perfect passing, the range-based <code>for</code> expansion, <code>std::vector&lt;bool&gt;</code> proxy assignment, generic lambdas, and C++20 <code>auto&amp;&amp;</code> functions. Three snippets in <a href="/demo_ch11_errors.cpp" target="_blank" rel="noopener"><code>demo_ch11_errors.cpp</code></a> show the classic failures.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch11-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch11-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch11-tabs"></div>
  <div class="real-cmd" id="ch11-cmd"></div>
  <pre class="real-out" id="ch11-out"></pre>
</div>
</section>
'''

CH12_CODE = {
    "problem": '''template<typename T>
??? callFoo(T&& arg)
{
    return foo(std::forward<T>(arg));
}
// foo() may return a temporary value (prvalue), an lvalue reference,
// or an rvalue reference (possibly const).

// auto               -> strips referenceness (copy / loses element access)
// auto&, const auto& -> returns reference to local if foo() returns by value (dangling!)
// decltype(auto)     -> value for value, reference for reference (C++14)''',

    "solution": '''template<typename T>
decltype(auto) callFoo(T&& arg)    // since C++14
{
    return foo(std::forward<T>(arg));
}''',

    "init_rules": '''std::string s = "hello";
std::string& r = s;
// initialized with a NAME -> type of that name:
decltype(auto) da1 = s;             // std::string
decltype(auto) da2(s);              // std::string
decltype(auto) da3{s};              // std::string
decltype(auto) da4 = r;             // std::string&

// initialized with an EXPRESSION -> type AND value category:
decltype(auto) da5 = std::move(s);  // std::string&&  (xvalue)
decltype(auto) da6 = s + s;         // std::string    (prvalue)
decltype(auto) da7 = s[0];          // char&          (lvalue)
decltype(auto) da8 = (s);           // std::string&   (lvalue, parens matter!)

// No qualifiers allowed:
const decltype(auto)& da1{s};       // ERROR
decltype(auto)* da2{&s};            // ERROR''',

    "call_hpp": '''// generic/call.hpp
#include <utility>
template <typename Func, typename... Args>
decltype(auto) call (Func f, Args&&... args)
{
    ...
    return f(std::forward<Args>(args)...);
}''',

    "call_cpp": '''// generic/call.cpp
#include "call.hpp"
#include <iostream>
#include <string>
std::string nextString() { return "Let's dance"; }
std::ostream& print(std::ostream& strm, const std::string& val) {
    return strm << "value: " << val;
}
std::string&& returnArg(std::string&& arg) { return std::move(arg); }
int main()
{
    auto s = call(nextString);                     // returns temporary value
    auto&& ref = call(returnArg, std::move(s));    // returns rvalue reference to s
    std::cout << "s: " << s << "\\n";
    std::cout << "ref: " << ref << '\\n';
    auto str = std::move(ref);                     // move value from s and ref to str
    std::cout << "s: " << s << "\\n";
    std::cout << "ref: " << ref << "\\n";
    std::cout << "str: " << str << '\\n';
    call(print, std::cout, str) << '\\n';           // returns reference to std::cout
}''',

    "call_deferred": '''// Deferred perfect returning (12.2.2), thanks to Matthias Kretz:
template<typename Func, typename... Args>
decltype(auto) call(Func f, Args&&... args)
{
    decltype(auto) ret{f(std::forward<Args>(args)...)};
    ...   // initialization or logging before returning
    if constexpr (std::is_rvalue_reference_v<decltype(ret)>) {
        return std::move(ret);   // move xvalue returned by f() to the caller
    }
    else {
        return ret;              // return the plain value or the lvalue reference
    }
}''',

    "wrong_deferred": '''// Does not always work:
decltype(auto) call(...) {
    decltype(auto) ret{f(...)};
    return static_cast<decltype(ret)>(ret);  // unnecessary copy / disables elision
}
decltype(auto) call(...) {
    decltype(auto) ret{f(...)};
    return ret;                   // ERROR if f() returned an rvalue reference
}
decltype(auto) call(...) {
    auto&& ret{f(...)};
    return ret;                   // FATAL: returns reference to local object
}
decltype(auto) call(...) {
    decltype(auto) ret{f(...)};
    ...
    return (ret);                 // FATAL: always deduces lvalue reference!
}''',

    "lambda": '''// Lambdas default to -> auto (return by value). Declare -> decltype(auto):
[] (auto f, auto&&... args) -> decltype(auto) {
    ...
    return f(std::forward<decltype(args)>(args)...);
};

// Deferred perfect returning in a lambda:
[] (auto f, auto&&... args) -> decltype(auto) {
    decltype(auto) ret = f(std::forward<decltype(args)>(args)...);
    ...
    if constexpr (std::is_rvalue_reference_v<decltype(ret)>) {
        return std::move(ret);
    }
    else {
        return ret;              // NEVER return (ret);
    }
};''',
}

CH12_BLOCKS = {
    "problem": ("call.hpp", "12.1 Why auto / auto& cannot perfectly return (book p. 185–186)", CH12_CODE["problem"]),
    "solution": ("call.hpp", "C++14 decltype(auto) solves perfect returning (book p. 186)", CH12_CODE["solution"]),
    "init_rules": ("init.cpp", "12.2 decltype(auto) initialization: name vs. expression (book p. 186–187)", CH12_CODE["init_rules"]),
    "call_hpp": ("generic/call.hpp", "12.2.1 Transparent framework helper with decltype(auto) (book p. 187–188)", CH12_CODE["call_hpp"]),
    "call_cpp": ("generic/call.cpp", "Calling nextString(), returnArg(), and print() through call() (book p. 188–189)", CH12_CODE["call_cpp"]),
    "call_deferred": ("generic/call.hpp", "12.2.2 Deferred perfect returning with if constexpr (book p. 189–190)", CH12_CODE["call_deferred"]),
    "wrong_deferred": ("call.hpp", "Why static_cast, plain ret, auto&&, and (ret) fail (book p. 190–191)", CH12_CODE["wrong_deferred"]),
    "lambda": ("lambda.cpp", "12.2.3 Perfect forwarding and returning in lambdas (book p. 191–192)", CH12_CODE["lambda"]),
}

# Interactive decltype(auto) deduction explorer (§12.2)
CH12_EXPRS = {
    "name": ("decltype(auto) da = s;  (plain name)", "std::string (value)", "ok",
             "A plain name yields the declared type of the object — no reference, no copy elision questions."),
    "ref": ("decltype(auto) da = r;  (name of reference)", "std::string& (lvalue ref)", "warn",
             "The name <code>r</code> has declared type <code>std::string&amp;</code>, so <code>decltype(auto)</code> is an lvalue reference."),
    "paren": ("decltype(auto) da = (s);  (parenthesized name)", "std::string& (lvalue ref)", "warn",
              "Parentheses turn a name into an <em>expression</em>, switching <code>decltype(auto)</code> to expression rules: an lvalue becomes <code>T&amp;</code>."),
    "move": ("decltype(auto) da = std::move(s);", "std::string&& (xvalue)", "ok",
             "<code>std::move(s)</code> is an xvalue, so <code>decltype(auto)</code> deduces an rvalue reference."),
    "concat": ("decltype(auto) da = s + s;", "std::string (value)", "ok",
              "<code>operator+</code> returns a temporary string by value (prvalue), so a plain value type is deduced."),
    "index": ("decltype(auto) da = s[0];", "char& (lvalue ref)", "warn",
              "<code>s[0]</code> is an lvalue of type <code>char</code> → <code>char&amp;</code>."),
    "ret_val": ("return f(...);  // f() returns std::string", "std::string (value)", "ok",
                "Returning a prvalue deduces a value return type — perfect returning by value."),
    "ret_lref": ("return f(...);  // f() returns std::string&", "std::string& (lvalue ref)", "warn",
                 "Returning an lvalue deduces <code>std::string&amp;</code> — caller gets direct element/object access, no copy."),
    "ret_rref": ("return f(...);  // f() returns std::string&&", "std::string&& (rvalue ref)", "ok",
                 "Returning an xvalue deduces <code>std::string&amp;&amp;</code> — perfect returning of move semantics."),
    "ret_paren": ("return (ret);  // decltype(auto) return", "T& (ALWAYS lvalue ref — DANGLING!)", "err",
                  "<strong>Never parenthesize a returned name with <code>decltype(auto)</code>:</strong> <code>(ret)</code> is an lvalue expression, so the function returns a reference to a local object."),
}

CH12_FIXTURE = {
    "program": {
        "key": "ch12_run", "label": "demo_ch12.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 demo_ch12.cpp -o demo_ch12",
        "output": '=== Chapter 12 live demo: Perfect Returning with decltype(auto) ===\n\n[12.2] decltype(auto) initialization rules (name vs. expression):\n  da1 = s            -> std::string\n  da2(s)             -> std::string\n  da3{s}             -> std::string\n  da4 = r            -> std::string&\n  da5 = std::move(s) -> std::string&&\n  da6 = s + s        -> std::string (prvalue)\n  da7 = s[0]         -> char&\n  da8 = (s)          -> std::string& (parens matter!)\n\n[12.1] auto return type strips reference: decltype(callAuto(getRef, s)) is VALUE (copy)\n        decltype(auto) call() preserves it: std::string&\n\n[12.2.1] Perfect returning with call(f, args...):\n  call(nextString) -> value: "Let\'s dance" (deduced std::string)\n  call(returnArg, move(val)) -> std::string&& ref: "Let\'s dance"\n  after move: val="", ref="", moved="Let\'s dance"\nvalue: Let\'s dance  (call(print, ...) returned std::ostream&)\n\n[12.2.2] Deferred perfect returning with decltype(auto) ret + if constexpr:\n  callDeferred(nextString) -> value: "Let\'s dance"\n  callDeferred(getRef, v2) -> lvalue ref: "Let\'s dance"\n  callDeferred(returnArg, move(v2)) -> rvalue ref: "Let\'s dance"\n  Parentheses trap: decltype(callParenthesized(nextString)) is std::string& (DANGLING!)\n\n[12.2.3] Perfect returning in lambdas -> decltype(auto):\n  lambdaCall(nextString) -> "Let\'s dance"\n  lambdaCall(getRef, v3) -> lvalue ref: "Let\'s dance"\n  lambdaDeferred(returnArg, move(v3)) -> rvalue ref: "Let\'s dance"\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_QUALIFIED_DECLTYPE_AUTO", "label": "const decltype(auto)& da1{s}; — decltype(auto) cannot have qualifiers",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_QUALIFIED_DECLTYPE_AUTO demo_ch12_errors.cpp",
         "output": """demo_ch12_errors.cpp: In function 'void test()':
demo_ch12_errors.cpp:13:27: error: 'const decltype(auto)&' as type rather than plain 'decltype(auto)'
   13 |     const decltype(auto)& da1{s};   // ERROR: qualifiers not allowed with decltype(auto)
      |                           ^~~"""},
        {"key": "CASE_POINTER_DECLTYPE_AUTO", "label": "decltype(auto)* da2{&s}; — decltype(auto) cannot be combined with *",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_POINTER_DECLTYPE_AUTO demo_ch12_errors.cpp",
         "output": """demo_ch12_errors.cpp: In function 'void test()':
demo_ch12_errors.cpp:21:21: error: 'decltype(auto)*' as type rather than plain 'decltype(auto)'
   21 |     decltype(auto)* da2{&s};        // ERROR: decltype(auto) cannot have a pointer declarator
      |                     ^~~"""},
        {"key": "CASE_RETURN_RREF_AS_LVALUE", "label": "return ret; — returning a named decltype(auto) local for an rvalue reference",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_RETURN_RREF_AS_LVALUE demo_ch12_errors.cpp",
         "output": """demo_ch12_errors.cpp: In instantiation of 'decltype(auto) badDeferred(Func, Args&& ...) [with Func = std::__cxx11::basic_string<char>&& (*)(std::__cxx11::basic_string<char>&&); Args = {std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >}]':
demo_ch12_errors.cpp:36:27:   required from here
demo_ch12_errors.cpp:31:12: error: cannot bind rvalue reference of type 'std::__cxx11::basic_string<char>&&' to lvalue of type 'std::__cxx11::basic_string<char>'
   31 |     return ret;                     // ERROR when f() returns std::string&&
      |            ^~~"""},
    ],
}


CHAPTER12_HTML = r'''
<section id="ch12" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 12</span>
  <h2>Perfect Returning with <code>decltype(auto)</code></h2>
  <p>Book pp. 185–192 · Returning exactly what a called function returned — value or reference — and the dangerous power of parentheses.</p>
  <div class="badges">
    <span class="badge"><b>8</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter of the book</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Chapters 9 and 11 covered perfectly forwarding parameters and passing return values. This chapter completes the trio: how a generic function can <em>return</em> another function's result without changing its type, constness, or value category.</p>
</section>

<section id="ch12-perfect">
<h3>12.1 Perfect Returning</h3>
__CH12_PROBLEM__
<p>C++14 introduced the placeholder type <code>decltype(auto)</code> for exactly this: return by value if a value was produced, return by reference if a reference was produced, keeping type and value category intact:</p>
__CH12_SOLUTION__
</section>

<section id="ch12-decltypeauto">
<h3>12.2 <code>decltype(auto)</code></h3>
<p><code>decltype(auto)</code> deduces with <code>decltype</code> rules: a plain <em>name</em> gives the declared type; an <em>expression</em> gives type + value category (<code>T</code> for prvalue, <code>T&amp;</code> for lvalue, <code>T&amp;&amp;</code> for xvalue). Unlike <code>auto&amp;&amp;</code>, it is sometimes just a value. No extra qualifiers or declarators are allowed.</p>
__CH12_INIT_RULES__
<h4>12.2.1 Return Type <code>decltype(auto)</code></h4>
<p>A framework helper can transparently call any function <code>f</code>, forwarding its arguments and returning its result perfectly:</p>
__CH12_CALL_HPP__
__CH12_CALL_CPP__
<h4>12.2.2 Deferred Perfect Returning</h4>
<p>If you compute the result into a local <code>decltype(auto) ret</code> first (e.g. for logging or initialization), you must move it <em>only</em> when <code>ret</code> is an rvalue reference — using C++17 <code>if constexpr</code>:</p>
__CH12_CALL_DEFERRED__
<p>Common wrong approaches — unnecessary copies, failing to bind an rvalue reference to a named lvalue, returning a reference to a local, or adding parentheses:</p>
__CH12_WRONG_DEFERRED__
<div class="callout amber"><span class="k">Never parenthesize a returned name</span> <code>return (ret);</code> with <code>decltype(auto)</code> switches to expression rules and <em>always</em> deduces <code>T&amp;</code> — a reference to a local object, i.e. undefined behavior. Parentheses were never needed in a return statement; now they can be fatal.</div>
<h4>12.2.3 Perfect Forwarding and Returning with Lambdas</h4>
<p>Generic lambdas default to <code>-&gt; auto</code> (return by value). Declare <code>-&gt; decltype(auto)</code> explicitly, and use the same <code>if constexpr</code> trick for deferred returning:</p>
__CH12_LAMBDA__
</section>

<section id="ch12-summary">
<h3>12.3 Summary</h3>
<div class="callout green"><span class="k">Chapter 12 takeaways</span><ul style="margin:0;padding-left:20px">
  <li><code>decltype(auto)</code> is a placeholder that deduces a value type from a value and a reference type from a reference.</li>
  <li>Use <code>decltype(auto)</code> as the return type for perfectly returning another function's result in generic code.</li>
  <li>For deferred returning, store in <code>decltype(auto) ret</code> and return <code>std::move(ret)</code> only if <code>std::is_rvalue_reference_v&lt;decltype(ret)&gt;</code>.</li>
  <li>In a return statement, never put parentheses around the return value/expression as a whole.</li>
</ul></div>
</section>

<section id="ch12-lab">
<h3>Live Demo · <code>decltype(auto)</code> Deduction Explorer</h3>
<p>Select an initializer or return expression to see what <code>decltype(auto)</code> deduces — and where parentheses change everything.</p>
<div class="demo-shell">
  <div class="lbl-mini">Initializer / return expression →</div>
  <div class="seg" id="ch12-exprs" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch12-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch12-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch12.cpp" target="_blank" rel="noopener"><code>demo_ch12.cpp</code></a> (C++20) verifies all eight <code>decltype(auto)</code> deduction cases with <code>static_assert</code>, compares <code>auto</code> vs. <code>decltype(auto)</code> return types, runs the <code>call()</code> helper on value / lvalue-reference / rvalue-reference / stream returns, demonstrates deferred perfect returning and the parentheses trap at the type level, and shows perfectly returning lambdas. Three snippets in <a href="/demo_ch12_errors.cpp" target="_blank" rel="noopener"><code>demo_ch12_errors.cpp</code></a> show invalid uses.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch12-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch12-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch12-tabs"></div>
  <div class="real-cmd" id="ch12-cmd"></div>
  <pre class="real-out" id="ch12-out"></pre>
</div>
</section>
'''

CH13_CODE = {
    "decl": '''class MoveOnly {
public:
    // constructors:
    MoveOnly();
    ...
    // copying disabled:
    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator= (const MoveOnly&) = delete;
    // moving enabled:
    MoveOnly(MoveOnly&&) noexcept;
    MoveOnly& operator= (MoveOnly&&) noexcept;
};
// Declaring the move members alone would already delete copying,
// but =delete makes the intent explicit.''',

    "vector_use": '''std::vector<MoveOnly> coll;
...
coll.push_back(MoveOnly{});          // OK, temporary moved into coll
...
MoveOnly mo;
coll.push_back(mo);                  // ERROR: can't copy mo into coll
coll.push_back(std::move(mo));       // OK, moves mo into coll

// Move an element out (element stays in vector with moved-from state):
mo = std::move(coll[0]);

// Move all elements out in a loop:
for (auto& elem : coll) {            // note: non-const reference
    coll2.push_back(std::move(elem));
}''',

    "restrictions": '''// std::initializer_list<> passes elements by value (copy required):
std::vector<MoveOnly> coll{ MoveOnly{}, ... };   // ERROR

// Iteration:
for (const auto& elem : coll) { ... }  // OK
for (auto elem : coll) { ... }         // ERROR: can't copy move-only elements''',

    "sink": '''void sink(MoveOnly arg);        // takes ownership (by value)
sink(MoveOnly{});               // OK
MoveOnly mo;
sink(mo);                       // ERROR: can't copy mo to arg
sink(std::move(mo));            // OK, moves mo to arg

void sink(MoveOnly&& arg);      // might take ownership (rvalue ref)
sink(mo);                       // ERROR: lvalue to rvalue ref
sink(std::move(mo));            // OK, might move mo to something inside sink()

// If you must be sure ownership is given up, release explicitly:
MoveOnly mo;
foo(std::move(mo));             // might move ownership
mo.close();                     // or reset() / release() / join() -> default state''',

    "source": '''MoveOnly source()
{
    MoveOnly mo;
    ...
    return mo;       // moves mo to the caller (implicit move / NRVO)
}
MoveOnly m{source()};            // takes ownership of the associated value/resource''',

    "moved_from": '''// Positive checks for "still owns a resource" (moved-from => false):
std::ifstream s;
if (s.is_open()) { ... }

std::unique_ptr<int> up;
if (up) { ... }

std::thread t;
if (t.joinable()) { ... }

std::future<int> f;
if (f.valid()) { ... }''',
}

CH13_BLOCKS = {
    "decl": ("lib/moveonly.hpp", "13.1.1 Declaring a move-only type (book p. 196)", CH13_CODE["decl"]),
    "vector_use": ("lib/moveonly.cpp", "13.1.2 Inserting and moving out of containers (book p. 196)", CH13_CODE["vector_use"]),
    "restrictions": ("lib/moveonly.cpp", "No initializer lists, no by-value iteration (book p. 197)", CH13_CODE["restrictions"]),
    "sink": ("lib/moveonly.cpp", "13.1.3 Passing move-only objects: by value vs. rvalue ref (book p. 197–198)", CH13_CODE["sink"]),
    "source": ("lib/moveonly.cpp", "13.1.4 Returning move-only objects by value (book p. 198)", CH13_CODE["source"]),
    "moved_from": ("lib/moveonly.cpp", "13.1.5 Checking moved-from states in the standard library (book p. 198)", CH13_CODE["moved_from"]),
}

CH13_OPS = [
    ("MoveOnly copy{mo};", "ERROR", "err", "The copy constructor is <code>= delete</code>: there is exactly one owner of the resource."),
    ("MoveOnly moved{std::move(mo)};", "OK", "ok", "The <code>noexcept</code> move constructor transfers ownership; <code>mo</code> is left in a defined moved-from state."),
    ("coll.push_back(MoveOnly{});", "OK", "ok", "A temporary is created and moved into the vector."),
    ("coll.push_back(mo);", "ERROR", "err", "Would require copying the lvalue <code>mo</code> into the vector."),
    ("coll.push_back(std::move(mo));", "OK", "ok", "Explicitly moves the lvalue into the vector; <code>mo</code> stays valid but no longer owns."),
    ("mo = std::move(coll[0]);", "OK", "ok", "Move assignment from an element; <code>coll[0]</code> remains in the vector with its moved-from state."),
    ("vector<MoveOnly> v{MoveOnly{}, MoveOnly{}};", "ERROR", "err", "<code>std::initializer_list</code> elements are <code>const</code> and would have to be copied."),
    ("for (const auto& e : coll)", "OK", "ok", "Iterating by <code>const&amp;</code> never copies."),
    ("for (auto e : coll)", "ERROR", "err", "By-value iteration copies each move-only element."),
    ("for (auto& e : coll) coll2.push_back(std::move(e));", "OK", "ok", "Non-const reference + <code>std::move()</code> moves every element; originals remain moved-from."),
    ("sinkByValue(std::move(mo));", "OK", "ok", "By-value sink clearly takes ownership; afterwards check or call <code>close()</code> if you must be certain."),
    ("sinkByValue(mo);", "ERROR", "err", "Cannot copy an lvalue into a by-value parameter."),
    ("sinkByRRef(std::move(mo)); mo.close();", "OK", "ok", "An rvalue-reference sink <em>might</em> take ownership; calling <code>close()</code>/<code>reset()</code> guarantees release."),
    ("MoveOnly m{source()};", "OK", "ok", "Returning a local by value automatically uses move semantics (or NRVO / C++17 copy elision)."),
    ("if (up) / t.joinable() / s.is_open() / f.valid()", "OK", "ok", "Positive checks for whether the object still owns its resource; <code>false</code> for moved-from objects."),
]

CH13_FIXTURE = {
    "program": {
        "key": "ch13_run", "label": "demo_ch13.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 -pthread demo_ch13.cpp -o demo_ch13",
        "output": '=== Chapter 13 live demo: Move-Only Types ===\n\n[13.1.2] Using a move-only type in a vector:\n  coll.size()=2, mo.ownsResource()=0\n  iterate by const&: 1(owns) 2(owns) \n  move element out of vector: mo.id=1, coll[0].ownsResource()=0 (element still in vector, moved-from)\n  after loop move: coll2.size()=2, coll elements still present=2\n\n[13.1.3] Passing move-only objects to sink functions:\n  sinkByValue: took ownership of id=3, owns=1\n  a.ownsResource()=0\n  sinkByRRef(MoveOnly&&): might take ownership (caller ensures release)\n  after b.close(): b.ownsResource()=0\n  sinkByValue(lvalue) / initializer_list / for(auto elem : coll) -> ERROR (see errors file)\n\n[13.1.4] Returning move-only objects by value:\n  source() -> name="created-in-source", id=5\n  prvalue init -> name="prvalue"\n\n[13.1.5] Checking \'owns nothing / moved-from\' states in the standard library:\n  unique_ptr before move: 1 (*up="heap resource")\n  unique_ptr after move:  up=0, up2=1 (*up2="heap resource")\n  ofstream before move: is_open()=1\n  ofstream after move:  ofs.is_open()=0, ofs2.is_open()=1\n  thread before move: joinable()=1\n  thread after move:  t.joinable()=0, t2.joinable()=1\n  future before move: valid()=1\n  future after move:  fut.valid()=0, fut2.valid()=1, value=42\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_COPY_MOVEONLY", "label": "MoveOnly copy{mo}; — copy constructor of a move-only type is deleted",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_COPY_MOVEONLY demo_ch13_errors.cpp",
         "output": """demo_ch13_errors.cpp: In function 'void test()':
demo_ch13_errors.cpp:20:21: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'
   20 |     MoveOnly copy{mo};           // ERROR: copy constructor is deleted
      |                     ^
demo_ch13_errors.cpp:8:5: note: declared here
    8 |     MoveOnly(const MoveOnly&) = delete;
      |     ^~~~~~~~"""},
        {"key": "CASE_INITIALIZER_LIST", "label": "vector<MoveOnly> coll{MoveOnly{}, MoveOnly{}}; — initializer_list requires copies",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_INITIALIZER_LIST demo_ch13_errors.cpp",
         "output": """(excerpt of libstdc++ diagnostics)
/usr/include/c++/12/bits/stl_construct.h:115:28: error: no matching function for call to 'construct_at(MoveOnly*&, const MoveOnly&)'
/usr/include/c++/12/bits/stl_construct.h:96:17: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'
/usr/include/c++/12/bits/stl_construct.h:119:7: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'"""},
        {"key": "CASE_BY_VALUE_ITERATION", "label": "for (auto elem : coll) — iterating a move-only container by value",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_BY_VALUE_ITERATION demo_ch13_errors.cpp",
         "output": """demo_ch13_errors.cpp: In function 'void test()':
demo_ch13_errors.cpp:37:22: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'
   37 |     for (auto elem : coll) {     // ERROR: copying move-only element
      |                      ^~~~
demo_ch13_errors.cpp:8:5: note: declared here
    8 |     MoveOnly(const MoveOnly&) = delete;
      |     ^~~~~~~~"""},
        {"key": "CASE_SINK_LVALUE", "label": "sinkByValue(mo); — copying an lvalue into a by-value sink",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_SINK_LVALUE demo_ch13_errors.cpp",
         "output": """demo_ch13_errors.cpp: In function 'void test()':
demo_ch13_errors.cpp:47:16: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'
   47 |     sinkByValue(mo);             // ERROR: cannot copy into by-value sink
      |                ^~
demo_ch13_errors.cpp:8:5: note: declared here
    8 |     MoveOnly(const MoveOnly&) = delete;
      |     ^~~~~~~~
demo_ch13_errors.cpp:14:25: note:   initializing argument 1 of 'void sinkByValue(MoveOnly)'
   14 | static void sinkByValue(MoveOnly) {}
      |                         ^~~~~~~~"""},
    ],
}


CHAPTER13_HTML = r'''
<section id="ch13" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 13</span>
  <h2>Move-Only Types</h2>
  <p>Book pp. 195–199 · Owning unique resources with copying disabled: iostreams, threads, <code>std::unique_ptr</code>, and user-defined move-only classes.</p>
  <div class="badges">
    <span class="badge"><b>6</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter of the book</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Part III opens with the most visible application of move semantics: types that represent a unique owned resource (an opened stream, a running thread, an allocated object) where copying makes no semantic or technical sense, but transferring ownership does.</p>
</section>

<section id="ch13-declaring">
<h3>13.1 Declaring and Using Move-Only Types</h3>
<h4>13.1.1 Declaring Move-Only Types</h4>
<p>Delete copying and default or implement <code>noexcept</code> move operations. Declaring the move members alone already deletes copying, but <code>= delete</code> documents the intent:</p>
__CH13_DECL__
<h4>13.1.2 Using Move-Only Types</h4>
__CH13_VECTOR_USE__
<p>Standard examples: <code>std::unique_ptr&lt;&gt;</code>, <code>std::thread</code>, <code>std::fstream</code>, <code>std::future&lt;&gt;</code>, IOStreams. Two usual operations become impossible:</p>
__CH13_RESTRICTIONS__
<h4>13.1.3 Passing Move-Only Objects as Arguments</h4>
__CH13_SINK__
<p>Should a sink take by value (Herb Sutter) or by rvalue reference (Scott Meyers)? They later agreed <code>&amp;&amp;</code> is preferable, but for your code it shouldn't matter: after passing with <code>std::move()</code>, the object <em>might</em> have lost its value. If losing ownership must be guaranteed (file closed, thread stopped, memory freed), explicitly call <code>close()</code>, <code>reset()</code>, <code>release()</code>, or <code>join()</code> right after the call — these usually restore the default-constructed state.</p>
<h4>13.1.4 Returning Move-Only Objects by Value</h4>
__CH13_SOURCE__
<h4>13.1.5 Moved-From States of Move-Only Objects</h4>
<p>Typically the moved-from object no longer owns the resource — a defined, checkable state (some types, e.g. streams, may instead swap internal data). The standard library uses different positive “still owns?” checks:</p>
__CH13_MOVED_FROM__
</section>

<section id="ch13-summary">
<h3>13.2 Summary</h3>
<div class="callout green"><span class="k">Chapter 13 takeaways</span><ul style="margin:0;padding-left:20px">
  <li>Move-only types let you pass unique owned resources around without allowing copies; copy special members are <code>= delete</code>.</li>
  <li>No <code>std::initializer_list</code> construction and no by-value iteration over move-only elements.</li>
  <li>Pass move-only objects with <code>std::move()</code>; if you need to be certain ownership is released, explicitly release the resource afterwards.</li>
  <li>Return local move-only objects by value (implicit move / copy elision); check moved-from state with <code>if (up)</code>, <code>is_open()</code>, <code>joinable()</code>, <code>valid()</code>.</li>
</ul></div>
</section>

<section id="ch13-lab">
<h3>Live Demo · Move-Only Operation Checker</h3>
<p>Select an operation to see whether it compiles for a move-only type, and why.</p>
<div class="demo-shell">
  <div class="lbl-mini">Operation →</div>
  <div class="seg" id="ch13-ops" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch13-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch13-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch13.cpp" target="_blank" rel="noopener"><code>demo_ch13.cpp</code></a> implements a move-only class and exercises vectors, loops, by-value vs. rvalue-reference sinks, returning by value, and the moved-from checks of <code>std::unique_ptr</code>, <code>std::ofstream</code>, <code>std::thread</code>, and <code>std::future</code>. Four snippets in <a href="/demo_ch13_errors.cpp" target="_blank" rel="noopener"><code>demo_ch13_errors.cpp</code></a> show the forbidden operations.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch13-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch13-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch13-tabs"></div>
  <div class="real-cmd" id="ch13-cmd"></div>
  <pre class="real-out" id="ch13-out"></pre>
</div>
</section>
'''

CH14_CODE = {
    "move_algo": '''#include <algorithm>
#include <list>
#include <vector>
std::list<std::string> coll1 { "love", "is", "all", "you", "need" };
std::vector<std::string> coll2;
// destination must already have enough elements to overwrite:
coll2.resize(coll1.size());

// move assign all values from coll1 to coll2 (sizes do NOT change):
std::move(coll1.begin(), coll1.end(),      // source range
          coll2.begin());                  // destination range

// move assign the first three values inside coll2 to the end:
std::move_backward(coll2.begin(), coll2.begin()+3,  // source
                   coll2.end());                    // destination''',

    "move_algo_out": '''coll1 (5 elems):  'love' 'is' 'all' 'you' 'need'
coll2 (5 elems):  '' '' '' '' ''
// after std::move():
coll1 (5 elems):  '?' '?' '?' '?' '?'      // moved-from
coll2 (5 elems):  'love' 'is' 'all' 'you' 'need'
// after std::move_backward():
coll2 (5 elems):  '?' '?' 'love' 'is' 'all'
// ? = valid but unspecified moved-from value''',

    "remove_ints": '''std::vector<int> vals{1, 2, 3, 4, 5, 4, 3, 2, 1};
auto newEnd = std::remove(vals.begin(), vals.end(), 2);
// vals:  1 3 4 5 4 3 1 2 1   (2s overwritten by move assignment)
//                     ^newEnd
vals.erase(newEnd, vals.end());          // erase-remove idiom''',

    "email_hpp": '''// lib/email.hpp
class Email {
private:
    std::string value;           // email address (must contain '@')
    bool movedFrom{false};       // special moved-from state
public:
    Email(const std::string& val) : value{val} {
        assert(value.find('@') != std::string::npos);
    }
    Email(const char* val) : Email{std::string(val)} {}
    std::string getValue() const { assert(!movedFrom); return value; }
    Email(Email&& e) noexcept
     : value{std::move(e.value)}, movedFrom{e.movedFrom} {
        e.movedFrom = true;
    }
    Email& operator= (Email&& e) noexcept {
        value = std::move(e.value);
        movedFrom = e.movedFrom;
        e.movedFrom = true;
        return *this;
    }
    Email(const Email&) = default;
    Email& operator= (const Email&) = default;
    friend std::ostream& operator<< (std::ostream& strm, const Email& e) {
        return strm << (e.movedFrom ? "MOVED-FROM" : e.value);
    }
};''',

    "remove_if": '''// lib/removeif.cpp
std::vector<Email> coll{ "tom@domain.de", "jill@company.com",
                         "sarah@domain.de", "hana@company.com" };
auto newEnd = std::remove_if(coll.begin(), coll.end(),
    [] (const Email& e) {
        auto val = e.getValue();
        return val.size() > 2 && val.substr(val.size()-3) == ".de";
    });
// remaining elements (up to newEnd):
//   'jill@company.com' 'hana@company.com'
// all elements:
//   'jill@company.com' 'hana@company.com' 'sarah@domain.de' 'MOVED-FROM' ''',

    "for_each_move": '''// lib/foreachmove.cpp
void process(std::string s) { ... }   // takes moved value
std::vector<std::string> coll{"don't", "vote", "for", "liars"};
std::for_each(std::make_move_iterator(coll.begin()),
              std::make_move_iterator(coll.end()),
              [] (auto&& elem) {
                  if (elem.size() != 4) {
                      process(std::move(elem));
                  }
              });
// coll: "?" "vote" "?" "?" (usually "" "vote" "" "")

// Since C++17, CTAD allows:
std::for_each(std::move_iterator{coll.begin()},
              std::move_iterator{coll.end()}, ...);''',

    "ctor_move": '''// lib/moveitor.cpp
std::list<std::string> src{"don't", "vote", "for", "liars"};
std::vector<std::string> vec{std::make_move_iterator(src.begin()),
                             std::make_move_iterator(src.end())};
// src: "?" "?" "?" "?"   (same size, moved-from elements)
// vec: "don't" "vote" "for" "liars"''',

    "summary_algo": '''// Algorithms that can create moved-from states:
std::move(sourceBegin, sourceEnd, destBegin);
std::move_backward(sourceBegin, sourceEnd, destEnd);
std::remove(begin, end, value);
std::remove_if(begin, end, pred);
std::unique(begin, end);

// Move iterators: each element must be accessed ONLY ONCE!
std::make_move_iterator(it)
std::move_iterator{it}    // C++17 CTAD''',
}

CH14_BLOCKS = {
    "move_algo": ("lib/movealgo.cpp", "14.1 std::move() / std::move_backward() algorithms (book p. 201–203)", CH14_CODE["move_algo"]),
    "move_algo_out": ("lib/movealgo.cpp", "Example output: moved-from sources with unspecified values (book p. 203)", CH14_CODE["move_algo_out"]),
    "remove_ints": ("remove.cpp", "14.2 std::remove() moves surviving values to the front (book p. 204)", CH14_CODE["remove_ints"]),
    "email_hpp": ("lib/email.hpp", "Making moved-from states visible with an Email class (book p. 204–205)", CH14_CODE["email_hpp"]),
    "remove_if": ("lib/removeif.cpp", "std::remove_if() leaves moved-from tail elements (book p. 205–206)", CH14_CODE["remove_if"]),
    "for_each_move": ("lib/foreachmove.cpp", "14.3.1 std::for_each() with move iterators (book p. 207–208)", CH14_CODE["for_each_move"]),
    "ctor_move": ("lib/moveitor.cpp", "14.3.2 Move iterators in container constructors (book p. 209)", CH14_CODE["ctor_move"]),
    "summary_algo": ("overview.hpp", "Algorithms & iterators that create moved-from states (book p. 210)", CH14_CODE["summary_algo"]),
}

# Interactive moved-from effects explorer (§14.1–14.3)
CH14_ITEMS = {
    "move": ("std::move(src.begin(), src.end(), dst.begin())", "MOVES", "warn",
             "Move-assigns each source element into an already-sized destination. Source elements become <b>moved-from</b> (valid but unspecified); neither container's size changes."),
    "move_bwd": ("std::move_backward(b, b+3, e)  (same range)", "MOVES", "warn",
                 "Move-assigns backwards to avoid overwriting not-yet-read source elements. Elements whose values were moved away become moved-from; last three hold <code>'love' 'is' 'all'</code>."),
    "remove": ("std::remove(v.begin(), v.end(), 2)", "MOVES", "warn",
               "Does <em>not</em> erase: moves non-removed values to the front and returns the new end; tail elements are moved-from. Follow with <code>v.erase(newEnd, v.end())</code>."),
    "remove_if": ("std::remove_if(v.begin(), v.end(), pred)", "MOVES", "warn",
                  "In the book's <code>Email</code> example, the fourth element becomes <code>MOVED-FROM</code> while the third is untouched. Only elements before <code>newEnd</code> are valid to use."),
    "unique": ("std::unique(v.begin(), v.end())", "MOVES", "warn",
               "Moves the first element of each group of duplicates forward; trailing elements are left in moved-from states."),
    "foreach": ("std::for_each(move_iterator{...}, ..., fn)", "MOVES (conditional)", "warn",
                "Each dereference yields an xvalue; the callable decides whether to actually move (by value or <code>std::move()</code>). Safe because <code>for_each</code> accesses each element exactly once."),
    "ctor": ("vector<Email>{make_move_iterator(src.begin()), ...}", "MOVES", "warn",
             "Moves all elements into the new container in one pass; <code>src</code> keeps its size but every element is moved-from."),
    "copy_alg": ("std::copy(src.begin(), src.end(), dst.begin())", "COPIES", "ok",
                 "Does not create moved-from states, but cannot be used with move-only elements."),
    "move_twice": ("Read the same move_iterator element twice", "UNSAFE", "err",
                   "Move iterators call <code>std::move()</code> on every dereference; only use them where each element is accessed <b>at most once</b>."),
}

CH14_FIXTURE = {
    "program": {
        "key": "ch14_run", "label": "demo_ch14.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 demo_ch14.cpp -o demo_ch14",
        "output": "=== Chapter 14 live demo: Moving Algorithms and Iterators ===\n\n[14.1] std::move() algorithm (list -> resized vector) and std::move_backward():\n  coll1 before (5 elems): 'love' 'is' 'all' 'you' 'need'\n  coll2 before (5 elems): '' '' '' '' ''\n  coll1 after move() (5 elems): '' '' '' '' ''\n  coll2 after move() (5 elems): 'love' 'is' 'all' 'you' 'need'\n  coll2 after move_backward() (5 elems): '' '' 'love' 'is' 'all'\n  (source elements are valid but unspecified; sizes never change)\n\n[14.2] Removing algorithms: std::remove() moves non-removed values forward:\n  sequence: 1 3 4 5 4 3 1 2 1 \n  newEnd index = 7 (physical size still 9)\n  after erase: 1 3 4 5 4 3 1 \n  std::remove_if() with Email (moved-from state visible):\n  remaining elements: 'jill@company.com' 'hana@company.com'\n  all elements:      'jill@company.com' 'hana@company.com' 'sarah@domain.de' 'MOVED-FROM'\n\n[14.3.1] std::for_each() with move iterators (each element accessed once):\n  before: 'don't@x.com' 'vote@x.com' 'for@x.com' 'liars@x.com'\n    moved: vote@x.com\n    moved: for@x.com\n  after:  'don't@x.com' 'MOVED-FROM' 'MOVED-FROM' 'liars@x.com'\n\n[14.3.2] Move iterators in container constructors (list -> vector):\n  src after (4 elems): 'MOVED-FROM' 'MOVED-FROM' 'MOVED-FROM' 'MOVED-FROM'\n  vec       (4 elems): 'don't@x.com' 'vote@x.com' 'for@x.com' 'liars@x.com'\n\nAll calls completed successfully.\n",
    },
    "errors": [
        {"key": "CASE_COPY_MOVEONLY", "label": "std::copy on move-only elements — requires copy assignment",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_COPY_MOVEONLY demo_ch14_errors.cpp",
         "output": """(excerpt of libstdc++ diagnostics)
/usr/include/c++/12/bits/stl_algobase.h:385:25: error: use of deleted function 'MoveOnly& MoveOnly::operator=(const MoveOnly&)'
  385 |               *__result = *__first;
      |               ~~~~~~~~~~^~~~~~~~~~
/usr/include/c++/12/bits/stl_algobase.h:427:40: error: static assertion failed: type must be assignable"""},
        {"key": "CASE_CTOR_WITHOUT_MOVE_ITER", "label": "vector<MoveOnly> dst{src.begin(), src.end()}; — needs make_move_iterator",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_CTOR_WITHOUT_MOVE_ITER demo_ch14_errors.cpp",
         "output": """(excerpt of libstdc++ diagnostics)
/usr/include/c++/12/bits/stl_uninitialized.h:90:56: error: static assertion failed: result type must be constructible from input type
/usr/include/c++/12/bits/stl_construct.h:115:28: error: no matching function for call to 'construct_at(MoveOnly*&, MoveOnly&)'
/usr/include/c++/12/bits/stl_construct.h:96:17: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'"""},
        {"key": "CASE_MOVE_BACKWARD_BACKINSERTER", "label": "std::move_backward with back_inserter — needs bidirectional output iterator",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_MOVE_BACKWARD_BACKINSERTER demo_ch14_errors.cpp",
         "output": """/usr/include/c++/12/bits/stl_algobase.h:719:14: error: no match for 'operator--' (operand type is 'std::back_insert_iterator<std::vector<std::unique_ptr<int> > >')
  719 |             *--__result = std::move(*--__last);
      |              ^~~~~~~~~~"""},
    ],
}


CHAPTER14_HTML = r'''
<section id="ch14" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 14</span>
  <h2>Moving Algorithms and Iterators</h2>
  <p>Book pp. 201–210 · <code>std::move()</code>/<code>std::move_backward()</code> algorithms, removing algorithms, and move iterators — and the moved-from states they leave behind.</p>
  <div class="badges">
    <span class="badge"><b>8</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter of the book</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>C++11 added algorithms and iterators specifically to move ranges of elements — and they all create moved-from objects along the way.</p>
</section>

<section id="ch14-algo">
<h3>14.1 Moving Algorithms</h3>
<p>The <code>std::move()</code> <em>algorithm</em> (three iterators; do not confuse with <code>std::move(obj)</code>) and <code>std::move_backward()</code> are the move counterparts of <code>std::copy()</code> and <code>std::copy_backward()</code>. Each element is move-assigned; the destination must already have enough elements, and neither range's size changes:</p>
__CH14_MOVE_ALGO__
__CH14_MOVE_ALGO_OUT__
<p>A moved-from string is often empty, but this is <em>not</em> guaranteed — on one platform the book even observed the last two elements of <code>coll2</code> as <code>'need' 'you'</code> after <code>move_backward()</code>. Beware when using moved-from elements.</p>
</section>

<section id="ch14-removing">
<h3>14.2 Removing Algorithms</h3>
<p>Algorithms use iterators, which can only read and write values — they cannot erase elements. “Removing” algorithms move all non-removed values to the front and return the new end, <em>leaving the tail in moved-from states</em> when possible (for <code>std::remove()</code>, <code>std::remove_if()</code>, <code>std::unique()</code>):</p>
__CH14_REMOVE_INTS__
<p>To make the moved-from state visible, the book's <code>Email</code> class tracks a <code>movedFrom</code> flag and asserts <code>'@'</code> only for non-moved-from values:</p>
__CH14_EMAIL_HPP__
__CH14_REMOVE_IF__
<p>After removing <code>".de"</code> addresses, the vector still contains 4 elements: the two survivors, the untouched <code>'sarah@domain.de'</code>, and a <code>MOVED-FROM</code> element (the old fourth element move-assigned into position 2).</p>
</section>

<section id="ch14-iterators">
<h3>14.3 Move Iterators</h3>
<p>Move iterators bring move semantics to other algorithms and range-taking constructors. Every dereference calls <code>std::move()</code> on the element, so <strong>each element must be accessed at most once</strong>:</p>
__CH14_SUMMARY_ALGO__
<h4>14.3.1 Move Iterators in Algorithms</h4>
<p>Use them only with algorithms that take input iterators for the source or guarantee single access (like <code>std::for_each()</code>). The callable can take the element by value to always steal, or by universal reference to decide:</p>
__CH14_FOR_EACH_MOVE__
<h4>14.3.2 Move Iterators in Constructors and Member Functions</h4>
__CH14_CTOR_MOVE__
</section>

<section id="ch14-summary">
<h3>14.4 Summary</h3>
<div class="callout green"><span class="k">Chapter 14 takeaways</span><ul style="margin:0;padding-left:20px">
  <li><code>std::move()</code> (3-iterator algorithm) and <code>std::move_backward()</code> move elements into an existing destination range and leave sources moved-from.</li>
  <li>Removing algorithms (<code>remove</code>, <code>remove_if</code>, <code>unique</code>) also move values and can leave moved-from states in the tail.</li>
  <li>Move iterators (<code>std::make_move_iterator()</code>, C++17 <code>std::move_iterator{}</code>) enable moving in algorithms and constructors — ensure each element is used only once.</li>
</ul></div>
</section>

<section id="ch14-lab">
<h3>Live Demo · Moved-From Effects of Algorithms &amp; Iterators</h3>
<p>Select an algorithm or iterator usage to see whether it moves, copies, or is unsafe, and what state it leaves behind.</p>
<div class="demo-shell">
  <div class="lbl-mini">Algorithm / iterator usage →</div>
  <div class="seg" id="ch14-items" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch14-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch14-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch14.cpp" target="_blank" rel="noopener"><code>demo_ch14.cpp</code></a> runs the book's <code>std::move()</code> / <code>std::move_backward()</code> example, <code>std::remove()</code> with the erase-remove idiom, <code>std::remove_if()</code> with the moved-from-aware <code>Email</code> class, <code>std::for_each()</code> with C++17 CTAD move iterators, and move-iterator container construction. Three snippets in <a href="/demo_ch14_errors.cpp" target="_blank" rel="noopener"><code>demo_ch14_errors.cpp</code></a> show why copying fails for move-only elements and where <code>move_backward</code> requires bidirectional iterators.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch14-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch14-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch14-tabs"></div>
  <div class="real-cmd" id="ch14-cmd"></div>
  <pre class="real-out" id="ch14-out"></pre>
</div>
</section>
'''

CH15_CODE = {
    "string_assign": '''// lib/stringmoveassign.cpp
std::string s0;
std::string s1{"short"};
std::string s2{"a string with an extraordinarily long value"};
std::cout << "- s0 capa: " << s0.capacity() << " ('" << s0 << "')\\n";
std::cout << "  s1 capa: " << s1.capacity() << " ('" << s1 << "')\\n";
std::cout << "  s2 capa: " << s2.capacity() << " ('" << s2 << "')\\n";

std::string s3{std::move(s1)};
std::string s4{std::move(s2)};
// s1 and s2 are usually empty; their capacity often stays at SSO size

std::string s5{"quite a reasonable value"};
s4 = std::move(s5);      // move assignment MAY shrink s4's capacity''',

    "string_capa": '''// Platform A (SSO up to 15 chars):
- s0 capa: 15 ('')      s1 capa: 15 ('short')
  s2 capa: 43 ('a string with an extraordinarily long value')
// after move construction:
  s1 capa: 15 ('')      s2 capa: 15 ('')
  s3 capa: 15 ('short') s4 capa: 43 ('a string with an extraordinarily long value')
// after s4 = std::move(s5):
  s4 capa: 24 ('quite a reasonable value')   s5 capa: 43 ('')  // frees/swaps

// Platform B (SSO up to 22 chars): s0/s1 capa 22, s2 capa 47
// Neither moved-from emptiness nor the resulting capacity is guaranteed.''',

    "cont_move": '''// 15.2.1 Whole-container move support (except std::array<>):
template<typename T, typename Allocator = allocator<T>>
class list {
public:
    list(const list&);                     // copy constructor
    list(list&&);                          // move constructor (constant complexity)
    list& operator=(const list&);          // copy assignment
    list& operator=(list&&)
      noexcept(allocator_traits<Allocator>::is_always_equal::value);
};

std::list<std::string> createAndInsert() { ... return coll; }
std::list<std::string> v;
v = createAndInsert();                     // cheap move assignment''',

    "cont_guarantees": '''// Move constructor: constant complexity -> steal memory, source left empty
ContainerType cont2{std::move(cont1)};
// For vector, this is effectively guaranteed (move ctor is noexcept).

// Move assignment: overwrites or destroys EVERY destination element
cont2 = std::move(cont1);                  // linear complexity; no swapping!
// Since C++17 noexcept when allocators are interchangeable -> destroys old
// elements and steals source memory -> moved-from source effectively empty.
// (Self-move assignment leaves a valid but unspecified state.)''',

    "insert_emplace": '''// 15.2.2 Insert and emplace functions
template<typename T, typename Allocator = allocator<T>>
class vector {
public:
    void push_back(const T& elem);         // insert a copy
    void push_back(T&& elem);              // move when value no longer needed

    template<typename... Args>
    constexpr T& emplace_back(Args&&... args) {   // perfect forwarding
        place_element_in_memory(T(std::forward<Args>(args)...));
    }
};

std::vector<std::string> coll;
std::string s{"value"};
coll.push_back(s);                        // copies
coll.push_back(std::move(s));             // moves
coll.emplace_back(5, 'x');                // constructs in place''',

    "array_move": '''// 15.2.3 std::array<> has NO heap memory to steal:
template<typename T, size_t N>
struct array { T elems[N]; };

// move ctor: linear complexity; move assignment may always throw
std::array<double, 1000> arr;
auto arr2{arr};              // copies all 1000 doubles
auto arr3{std::move(arr)};   // STILL copies all 1000 doubles

std::array<std::string, 1000> arrS;
auto arrS2{std::move(arrS)}; // moves string by string (faster for long strings)''',

    "pair_decl": '''// 15.3.1 std::pair<> (C++14, simplified)
template<typename T1, typename T2>
struct pair {
    T1 first;
    T2 second;
    template<typename U, typename V> constexpr pair(U&& x, V&& y);
    pair(const pair&) = default;
    pair(pair&&) = default;
    pair& operator=(pair&& p) noexcept(...);
    template<typename U, typename V> constexpr pair(const pair<U,V>& p);
    template<typename U, typename V> constexpr pair(pair<U,V>&& p);
    // : first(std::forward<U>(x)), second(std::forward<V>(y))
};''',

    "pair_examples": '''std::pair<std::string, std::string> p1{"some value", "some other value"};
auto p2{p1};                    // copy
auto p3{std::move(p1)};         // move -> p1: '/' (empty strings)
// p2 and p3: 'some value'/'some other value'

std::string s1{"value of s1"};
std::pair<std::string, std::string> p4{std::to_string(val), std::move(s1)};
// s1: '' ; p4: '42'/'value of s1'

std::pair<const char*, std::string> p5{"path", "tmp/sub"};
std::pair<std::string, std::filesystem::path> p6{std::move(p5)};
// p5: 'path/' ; p6: 'path/'"tmp/sub"  (first converted, second moved)''',

    "make_pair": '''// C++98: const T1&, const T2& -> array member type could not be copied
// C++03: by value -> decayed types, but no move semantics
// C++11 / C++14 (real implementation also unwraps std::reference_wrapper):
template<typename T1, typename T2>
constexpr pair<decay_t<T1>, decay_t<T2>>
make_pair (T1&& a, T2&& b) {
    return pair<decay_t<T1>, decay_t<T2>>(forward<T1>(a), forward<T2>(b));
}
auto p{std::make_pair(42, "hello")};   // pair<int, const char*>''',

    "optional": '''// 15.3.2 std::optional<> with ref-qualified accessors
template<typename T> class optional {
    constexpr T& operator*() &;
    constexpr const T& operator*() const&;
    constexpr T&& operator*() &&;          // rvalue -> moves out!
    constexpr const T&& operator*() const&&;
    constexpr T& value() &;
    constexpr T&& value() &&;
};

std::optional<std::string> os;
os = std::move(s);                 // OK, moves
std::string s2 = *os;              // OK, copies
std::string s3 = std::move(*os);   // OK, moves (optional still has_value())
std::string s4 = func().value();   // OK, moves from temporary optional
coll.push_back(std::move(optStr).value());  // OK, moves from member''',

    "shared_ptr": '''// 15.4.1 std::shared_ptr<>: copying increments an atomic owner counter
std::vector<std::shared_ptr<...>> coll;
for (auto sp : coll) { }           // expensive: atomic copy per element
for (const auto& sp : coll) { }    // cheap

std::shared_ptr<int> lastPtr;
while (...) {
    auto ptr{std::make_shared<int>(getValue())};
    lastPtr = ptr;                 // expensive: atomic increment/decrement
    lastPtr = std::move(ptr);      // cheap: no counter modification
}
// Objects with shared_ptr members lose ownership when moved.''',

    "unique_ptr": '''// 15.4.2 std::unique_ptr<>: exclusively move-only
std::unique_ptr<std::string> source() {
    static long id{0};
    auto ptr = std::make_unique<std::string>("obj" + std::to_string(++id));
    return ptr;                    // transfers ownership
}
std::unique_ptr<std::string> up;
std::vector<std::unique_ptr<std::string>> coll;
coll.push_back(up);                // ERROR: copying disabled
coll.push_back(std::move(up));     // OK, moves ownership
sink(std::move(up));               // might take ownership
if (up) { /* still owns */ }
up.reset();                        // ensure ownership is gone''',

    "iostream": '''// 15.5.1 Moving IOStream objects (lib/outfile.cpp)
std::ofstream openToWrite(const std::string& name) {
    std::ofstream file(name);
    if (!file) { ... }
    return file;                   // return ownership of the open file
}
void storeData(std::ofstream fstrm) { fstrm << 42 << '\\n'; } // takes ownership
auto outFile{openToWrite("iostream.tmp")};
storeData(std::move(outFile));     // closes the file at end of storeData()
if (outFile.is_open()) outFile.close();   // ensure it is closed

// 15.5.2 Temporary IOStreams (since C++11 rvalue overloads):
std::ofstream("fstream1.tmp") << "hello, world\\n";
std::string name = "Tina Turner", first, last;
std::istringstream{name} >> first >> last;
std::getline(std::stringstream{multiLineString}, firstLine);''',

    "threads": '''// 15.6.1 std::thread / C++20 std::jthread (move-only)
std::vector<std::jthread> threads;   // prefer std::jthread over std::thread
std::string someArg{"Black Lives Matter"};
threads.push_back(std::thread{doThis, someArg});           // copies arg
threads.push_back(std::thread{doThat, std::move(someArg)}); // moves arg
for (auto& t : threads) { t.join(); }   // join() not needed for std::jthread

// 15.6.2 Futures / promises / packaged tasks (move-only)
std::vector<std::future<std::string>> results;
std::promise<std::string> p;
std::future<std::string> f{p.get_future()};
results.push_back(std::move(f));
std::thread t{getValue, std::move(p)};
for (auto& fut : results) std::cout << fut.get() << '\\n';''',

    "summary15": '''// 15.7 Summary of general lessons
// - Moved-from strings / containers (except std::array<>) are usually empty
//   with the default allocator, but not guaranteed for strings.
// - Move assignments can change the capacity of strings and vectors.
// - Use std::decay<> when passing values to forwarding references so string
//   literals of different lengths deduce the same decayed type.
// - Generic wrappers should use ref-qualified accessors (&, const&, &&, const&&).
// - Avoid copying std::shared_ptr<> (pass by const reference instead).
// - Prefer std::jthread (C++20) over std::thread.''',
}

CH15_BLOCKS = {
    "string_assign": ("lib/stringmoveassign.cpp", "15.1.1 String assignments and capacity (book p. 211–212)", CH15_CODE["string_assign"]),
    "string_capa": ("lib/stringmoveassign.cpp", "Example capacities with SSO (platform A vs. B, book p. 212–213)", CH15_CODE["string_capa"]),
    "cont_move": ("container.hpp", "15.2.1 Whole-container move support (book p. 214)", CH15_CODE["cont_move"]),
    "cont_guarantees": ("container.hpp", "Move constructor & move assignment guarantees (book p. 215–216)", CH15_CODE["cont_guarantees"]),
    "insert_emplace": ("vector.hpp", "15.2.2 push_back overloads & perfect-forwarding emplace_back (book p. 217)", CH15_CODE["insert_emplace"]),
    "array_move": ("array.hpp", "15.2.3 Why std::array<> moves element by element (book p. 218)", CH15_CODE["array_move"]),
    "pair_decl": ("utility", "15.3.1 std::pair<> declaration with move & forwarding ctors (book p. 219–220)", CH15_CODE["pair_decl"]),
    "pair_examples": ("pair.cpp", "Moving pairs, forwarding construction, cross-type conversion (book p. 220–221)", CH15_CODE["pair_examples"]),
    "make_pair": ("utility", "std::make_pair<>() evolution and std::decay<> (book p. 221–222)", CH15_CODE["make_pair"]),
    "optional": ("optional.hpp", "15.3.2 std::optional<> ref-qualified accessors (book p. 223–224)", CH15_CODE["optional"]),
    "shared_ptr": ("memory", "15.4.1 Avoid copying shared pointers (book p. 224–225)", CH15_CODE["shared_ptr"]),
    "unique_ptr": ("memory", "15.4.2 std::unique_ptr<> returning and moving (book p. 225–226)", CH15_CODE["unique_ptr"]),
    "iostream": ("lib/outfile.cpp", "15.5 Moving IOStream objects & temporary streams (book p. 227–229)", CH15_CODE["iostream"]),
    "threads": ("lib/thread.cpp / lib/future.cpp", "15.6 Move-only threads, futures & promises (book p. 229–232)", CH15_CODE["threads"]),
    "summary15": ("chapter15.hpp", "15.7 Summary: standard-library move semantics (book p. 232)", CH15_CODE["summary15"]),
}

# Interactive standard-library move-behavior inspector (§15.1–15.7)
CH15_CASES = {
    "str_move_ctor": ("std::string s3{std::move(s1)}", "MOVES (steals / SSO copy+clear)", "warn",
                      "Source is usually empty (but only <b>valid but unspecified</b> is guaranteed), even with SSO."),
    "str_move_assign": ("s4 = std::move(s5)", "MAY SHRINK CAPACITY", "warn",
                        "Move assignment can shrink capacity to the source's capacity or the minimum SSO capacity; neither is guaranteed."),
    "cont_move_ctor": ("std::list<T> c2{std::move(c1)}", "CONSTANT TIME", "ok",
                       "Steals the memory pointer; source <code>c1</code> is left effectively empty. Complexity independent of element count."),
    "cont_move_assign": ("c2 = std::move(c1)  (default allocator)", "LINEAR / DESTROYS OLD", "ok",
                         "Destroys or overwrites every destination element then steals source memory; swapping is not allowed. Source ends up effectively empty (since C++17 noexcept when allocators are interchangeable)."),
    "push_back_rval": ("v.push_back(std::move(elem))", "MOVES ELEMENT", "ok",
                       "Calls <code>push_back(T&&)</code> which forwards with <code>std::move()</code>."),
    "emplace_back": ("v.emplace_back(5, 'x')", "CONSTRUCTS IN PLACE", "ok",
                     "Perfectly forwards arguments to the element constructor — saves a copy or move."),
    "array_double": ("std::move(std::array<double,1000>)", "COPIES ALL ELEMENTS", "err",
                     "No heap memory to steal: <code>std::array</code> has linear move ctor and potentially throwing move assignment. Moving doubles is no better than copying."),
    "array_string": ("std::move(std::array<std::string,1000>)", "MOVES ELEMENT BY ELEMENT", "warn",
                     "Still linear, but moving long strings is much cheaper than copying them."),
    "pair_move": ("auto p3{std::move(p1)}", "MOVES BOTH MEMBERS", "warn",
                  "<code>pair(pair&&) = default</code>; source string members are left empty. Move assignment has a conditional <code>noexcept</code>."),
    "make_pair": ("std::make_pair(42, \"hello\")", "DECAYS TYPES", "ok",
                  "<code>decay_t&lt;T1&gt;, decay_t&lt;T2&gt;</code> produces <code>pair&lt;int, const char*&gt;</code> so array/string-literal arguments don't fail."),
    "opt_lval": ("std::string s2 = *os;  // lvalue optional", "COPIES", "ok",
                 "<code>operator*()&amp;</code> returns <code>T&amp;</code>."),
    "opt_rval": ("coll.push_back(std::move(opt).value())", "MOVES", "warn",
                 "<code>value()&amp;&amp;</code> returns <code>T&amp;&amp;</code>; <code>opt</code> keeps <code>has_value() == true</code> with an unspecified value."),
    "shared_copy": ("for (auto sp : coll)", "ATOMIC REFCOUNT COPY", "err",
                    "Each copy increments the atomic owner counter — prefer <code>const auto&amp;</code> or <code>std::move()</code> when ownership can be transferred."),
    "unique_copy": ("v.push_back(up);  // unique_ptr", "COMPILE ERROR", "err",
                    "<code>std::unique_ptr</code> has a deleted copy constructor; use <code>std::move(up)</code>."),
    "ostream_move": ("storeData(std::move(outFile))", "TRANSFERS OPEN FILE", "warn",
                     "IOStreams are non-copyable but movable; check <code>outFile.is_open()</code> / <code>close()</code> afterwards if the sink takes by reference."),
    "temp_stream": ("std::istringstream{name} >> first >> last", "TEMPORARY RVALUE STREAM", "ok",
                    "Since C++11, rvalue stream overloads accept temporaries (and string literals now write their text, not their address)."),
    "jthread": ("std::vector<std::jthread>", "MOVE-ONLY / RAII", "warn",
                "<code>std::jthread</code> (C++20) is move-only and joins automatically; prefer it over <code>std::thread</code>."),
    "future": ("results.push_back(std::move(f))", "MOVES FUTURE", "warn",
               "Futures, promises and packaged tasks are move-only; the moved-from <code>f.valid()</code> becomes <code>false</code>."),
}

CH15_FIXTURE = {
    "program": {
        "key": "ch15_run", "label": "demo_ch15.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 -pthread demo_ch15.cpp -o demo_ch15",
        "output": '=== Chapter 15 live demo: Move Semantics in the Standard Library ===\n\n[15.1] String assignments and capacity (SSO / move assignment):\n  s0 capa: 15 (\'\')\n  s1 capa: 15 (\'short\')\n  s2 capa: 43 (\'a string with an extraordinarily long value\')\n  s1 after move capa: 15 (\'\')\n  s2 after move capa: 15 (\'\')\n  s3 capa: 15 (\'short\')\n  s4 capa: 43 (\'a string with an extraordinarily long value\')\n  s5 capa: 24 (\'quite a reasonable value\')\n  s4 after move-assign capa: 24 (\'quite a reasonable value\')\n  s5 after move-assign capa: 43 (\'\')\n\n[15.2.1] Container whole-object moves (constant complexity for move ctor):\n  after list move ctor: lc.size()=0, lc2.size()=3\n  after vector move-assign: vc.size()=2, vc2.size()=0\n\n[15.2.2] push_back (rvalue overload) and emplace_back (perfect forwarding):\n  items.size()=3, elem after move=\'\'\n\n[15.2.3] std::array<> must move element by element:\n  array<double> move: arrD[0]=3.14, arrD2[0]=3.14\n  array<string> move: arrS[0]=\'\', arrS2[0]=\'a short string with heap storage\'\n\n[15.3.1] std::pair<> and std::make_pair<> with decay:\n  p1: \'\'/\'\'\n  p2: \'some value\'/\'some other value\'\n  p3: \'some value\'/\'some other value\'\n  s1p: \'\'\n  p4: \'42\'/\'value of s1\'\n  make_pair(42, "hello") -> pair<int, const char*>: 42/hello\n\n[15.3.2] std::optional<> ref-qualified operator*()/value():\n  os still has_value()=1, value now \'\' (unspecified)\n  copied \'a very very very long string\', moved into coll \'a very very very long string\'\n\n[15.4.1] std::shared_ptr<> copy vs. move (atomic owner counter):\n  after copy: use_count=2\n  sp1 owns 77, use_count=1\n  after move: sp1=null, *sp3=77, use_count=1\n\n[15.4.2] std::unique_ptr<> returning & moving into containers:\n  returned \'obj1\'\n  after push_back(std::move(up)): up=null, coll[0]=\'obj1\'\n  after by-value sink: coll[0]=null\n\n[15.5] IOStreams: moving ofstream and temporary streams:\n  read back from moved-to file: 42\n  temporary istringstream parsed: \'Tina\' \'Turner\'\n\n[15.6.1] std::vector<std::jthread> (move-only threads):\n  doThat(): Black Lives Matter\n  doThis(): Black Lives Matter\n\n[15.6.2] std::promise / std::future (move-only synchronization):\n  moved-from f.valid()=0, results[0].valid()=1\n  future result: vote\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_COPY_UNIQUE_PTR", "label": "coll.push_back(p); — copying a unique_ptr is disabled",
         "cmd": "g++ -std=c++20 -fsyntax-only -pthread -DCASE_COPY_UNIQUE_PTR demo_ch15_errors.cpp",
         "output": """/usr/include/c++/12/bits/stl_construct.h:96:17: error: use of deleted function 'std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&)'
   96 |     -> decltype(::new((void*)0) _Tp(std::declval<_Args>()...))
      |                 ^~~~~~~~"""},
        {"key": "CASE_COPY_OSTREAM", "label": "os << f; — IOStreams are neither copyable nor printable",
         "cmd": "g++ -std=c++20 -fsyntax-only -pthread -DCASE_COPY_OSTREAM demo_ch15_errors.cpp",
         "output": """demo_ch15_errors.cpp:24:8: error: no match for 'operator<<' (operand types are 'std::ostream' and 'std::ofstream')
   24 |     os << f;                        // ERROR: IOStreams are not copyable
      |     ~~ ^~ ~"""},
        {"key": "CASE_COPY_JTHREAD", "label": "std::jthread t2{t}; — std::jthread is move-only",
         "cmd": "g++ -std=c++20 -fsyntax-only -pthread -DCASE_COPY_JTHREAD demo_ch15_errors.cpp",
         "output": """demo_ch15_errors.cpp:32:22: error: use of deleted function 'std::jthread::jthread(const std::jthread&)'
   32 |     std::jthread t2{t};             // ERROR: std::jthread is move-only
      |                      ^"""},
        {"key": "CASE_CONST_OPTIONAL_MOVEONLY", "label": "*std::move(const optional<unique_ptr>) — const&& cannot be moved",
         "cmd": "g++ -std=c++20 -fsyntax-only -pthread -DCASE_CONST_OPTIONAL_MOVEONLY demo_ch15_errors.cpp",
         "output": """demo_ch15_errors.cpp:41:44: error: use of deleted function 'std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&)'
   41 |     std::unique_ptr<int> p = *std::move(opt);  // ERROR: const&& -> const unique_ptr&&
      |                                            ^"""},
    ],
}


CHAPTER15_HTML = r'''
<section id="ch15" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">CHAPTER 15</span>
  <h2>Move Semantics in Types of the C++ Standard Library</h2>
  <p>Book pp. 211–232 · strings, containers, <code>std::array&lt;&gt;</code>, vocabulary types (<code>pair</code>, <code>optional</code>), smart pointers, IOStreams, and multithreading types.</p>
  <div class="badges">
    <span class="badge"><b>15</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this chapter of the book</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>The chapter shows how the standard library exploits move semantics — and where its guarantees are stronger or weaker than the general “valid but unspecified” rule.</p>
</section>

<section id="ch15-strings">
<h3>15.1 Move Semantics for Strings</h3>
<p>A string's <em>capacity</em> usually does not shrink; only move operations, <code>swap()</code>, or <code>shrink_to_fit()</code> might shrink it. Small-string optimization (SSO) stores short values inline (typically 15 or 22 bytes) and allocates heap memory only beyond that:</p>
__CH15_STRING_ASSIGN__
__CH15_STRING_CAPA__
<p>A moved-from string is <em>usually</em> empty, even with SSO, but the standard guarantees only a valid but unspecified state — it could still hold <code>"short"</code> or another value. Move assignment may shrink capacity, sometimes to the source's capacity, sometimes to the minimum SSO capacity; neither is guaranteed.</p>
</section>

<section id="ch15-containers">
<h3>15.2 Move Semantics for Containers</h3>
<h4>15.2.1 Whole-container moves</h4>
__CH15_CONT_MOVE__
__CH15_CONT_GUARANTEES__
<h4>15.2.2 Insert and emplace functions</h4>
__CH15_INSERT_EMPLACE__
<h4>15.2.3 The std::array&lt;&gt; exception</h4>
<p><code>std::array&lt;&gt;</code> is the only container without heap allocation (it wraps a raw C array), so there is no pointer to steal: its move constructor has <em>linear</em> complexity and its move assignment may throw. Moving an array of <code>double</code> is no better than copying; moving an array of long strings still wins element by element.</p>
__CH15_ARRAY_MOVE__
</section>

<section id="ch15-vocab">
<h3>15.3 Move Semantics for Vocabulary Types</h3>
<h4>15.3.1 std::pair&lt;&gt; and std::make_pair&lt;&gt;</h4>
__CH15_PAIR_DECL__
__CH15_PAIR_EXAMPLES__
<p><code>pair</code>'s forwarding constructor uses <code>std::forward&lt;U&gt;(x)</code>, enabling conversions between pair types. <code>std::make_pair()</code> evolved from <code>const&amp;</code> (C++98) → by value (C++03, to decay string literals) → forwarding references with <code>std::decay&lt;&gt;</code> (C++11/14), plus <code>reference_wrapper</code> unwrapping:</p>
__CH15_MAKE_PAIR__
<h4>15.3.2 std::optional&lt;&gt;</h4>
<p>Moving an optional copies the <em>has-value</em> state and moves the contained value. You can also move into or out of the contained value; afterwards the optional still has a value, but that value is unspecified.</p>
__CH15_OPTIONAL__
<p><code>std::optional&lt;&gt;</code> is one of the rare standard-library types using <code>const T&amp;&amp;</code> overloads — a wrapper wants to do the right thing even when a <code>const</code> object is marked with <code>std::move()</code> and the contained type treats <code>const&amp;&amp;</code> specially.</p>
</section>

<section id="ch15-smart">
<h3>15.4 Move Semantics for Smart Pointers</h3>
<h4>15.4.1 std::shared_ptr&lt;&gt;</h4>
<p>Shared ownership uses an <em>atomic</em> owner counter: every copy increments it, every destruction decrements it. Moving a shared pointer avoids that atomic modification. Consequently, objects with <code>shared_ptr</code> members lose ownership of their resources when moved — check moved-from states carefully.</p>
__CH15_SHARED_PTR__
<h4>15.4.2 std::unique_ptr&lt;&gt;</h4>
__CH15_UNIQUE_PTR__
</section>

<section id="ch15-streams">
<h3>15.5 Move Semantics for IOStreams</h3>
<p>IOStreams are non-copyable by design, but since C++11 they are movable, so open files can be returned and temporarily streams can be used directly:</p>
__CH15_IOSTREAM__
</section>

<section id="ch15-threads">
<h3>15.6 Move Semantics for Multithreading</h3>
<p>Atomic types and condition variables can neither be copied nor moved; <code>std::thread</code>, C++20 <code>std::jthread</code>, <code>std::future</code>, <code>std::promise</code>, and <code>std::packaged_task</code> are move-only. Prefer <code>std::jthread</code> (RAII, no manual <code>join()</code>/<code>detach()</code>, cooperative cancellation).</p>
__CH15_THREADS__
</section>

<section id="ch15-summary">
<h3>15.7 Summary</h3>
__CH15_SUMMARY15__
<div class="callout green"><span class="k">Standard-library lessons</span><ul style="margin:0;padding-left:20px">
  <li>Moved-from strings are usually empty (not guaranteed); moved-from containers except <code>std::array&lt;&gt;</code> are usually empty with the default allocator.</li>
  <li>Move assignments can change the capacity of strings and vectors.</li>
  <li>Use <code>std::decay&lt;&gt;</code> with forwarding references to decay string literals and arrays.</li>
  <li>Generic wrappers should use ref-qualified accessors, possibly including <code>const&amp;&amp;</code>.</li>
  <li>Avoid copying <code>std::shared_ptr&lt;&gt;</code>; prefer passing by <code>const&amp;</code> or moving.</li>
  <li>Prefer <code>std::jthread</code> (C++20) over <code>std::thread</code>.</li>
</ul></div>
</section>

<section id="ch15-lab">
<h3>Live Demo · Standard-Library Move-Behavior Inspector</h3>
<p>Pick an operation to see what the C++ standard library actually does — move, copy, constant/linear complexity, or compile error.</p>
<div class="demo-shell">
  <div class="lbl-mini">Standard-library operation →</div>
  <div class="seg" id="ch15-cases" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="ch15-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch15-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_ch15.cpp" target="_blank" rel="noopener"><code>demo_ch15.cpp</code></a> compiles and runs all seven sections: string capacities with SSO, container whole-object moves, <code>push_back</code>/<code>emplace_back</code>, <code>std::array</code> element-by-element moves, <code>pair</code>/<code>make_pair</code>, ref-qualified <code>optional</code>, <code>shared_ptr</code> vs <code>unique_ptr</code>, moving <code>ofstream</code> and temporary streams, <code>std::jthread</code>, and <code>promise</code>/<code>future</code>. Four snippets in <a href="/demo_ch15_errors.cpp" target="_blank" rel="noopener"><code>demo_ch15_errors.cpp</code></a> are rejected by <code>g++</code>.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="ch15-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="ch15-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="ch15-tabs"></div>
  <div class="real-cmd" id="ch15-cmd"></div>
  <pre class="real-out" id="ch15-out"></pre>
</div>
</section>
'''

GLOSSARY_CODE = {
    "value_cats": '''// Value categories (Chapter 8, pp. 125-137 / Glossary p. 236)
int v = 42;
decltype(v)            // int      -> declared type of a named object (lvalue)
decltype((v))          // int&     -> lvalue expression
decltype(std::move(v)) // int&&    -> xvalue (expiring value)
decltype(42)           // int      -> prvalue (initializes an object)

// glvalue = lvalue | xvalue   (identifies a stored object)
// rvalue  = prvalue | xvalue  (not an lvalue; since C++11)''',

    "forwarding_ref": '''// Forwarding / universal reference (Ch. 9-10 / Glossary pp. 233, 235)
template<typename T>
void f(T&& arg) { /* T&& with deducible T */ }

std::string s{"hello"};
const std::string cs{"hello"};
f(s);                 // T = std::string&       -> lvalue
f(cs);                // T = const std::string& -> lvalue
f(std::move(s));      // T = std::string        -> rvalue
f(std::move(cs));     // T = const std::string  -> const rvalue

// NOT forwarding references:
template<typename T> void g(const T&&);   // const T&&
template<typename T> struct S { T&& m; }; // class template member''',

    "rvo_nrvo": '''// RVO: mandatory since C++17 for prvalues (Glossary p. 235)
Tracked makePrvalue() { return Tracked{1}; }
// -> ctors=1, copies=0, moves=0 (even with -O0)

// NRVO: optional in ALL C++ versions (Glossary p. 234)
Tracked makeNamed() { Tracked local{2}; return local; }
// -> GCC -O0: ctors=1, copies=0, moves=0
// -> if not applied, implicit move creates the return value

Tracked makeMoved() { Tracked local{3}; return std::move(local); }
// -> std::move() blocks NRVO: ctors=1, copies=0, moves=1''',

    "sso": '''// Small/short string optimization (Ch. 15 / Glossary p. 235)
std::string empty, shortStr{"short"},
            longStr{"a string with an extraordinarily long value"};
// typical libstdc++ (SSO up to 15 chars):
//   empty.capacity()    = 15   (inline buffer)
//   shortStr.capacity() = 15   (inline, no heap allocation)
//   longStr.capacity()  = 43   (heap allocated)
// Makes string objects larger but avoids expensive heap allocations
// for the common case of short strings.''',

    "variadic_spec": '''// Variadic template (Glossary p. 236)
template<typename... Args>
constexpr int countArgs(Args&&...) { return sizeof...(Args); }
countArgs(1, "two", 3.0);   // 3

// Full specialization: no template parameters remain (Glossary p. 233)
template<typename T> struct Tag { static constexpr const char* name = "primary"; };
template<> struct Tag<int> { static constexpr const char* name = "int specialization"; };''',

    "incomplete": '''// Incomplete type (Glossary p. 234): declared but not defined
struct Incomplete;                 // forward declaration only
void usePtr(Incomplete* p);        // OK: pointers/references are fine
// sizeof(Incomplete);             // ERROR: size unknown
// Incomplete obj;                 // ERROR: cannot instantiate

// Translation unit (Glossary p. 235): a CPP file plus all headers it
// includes via #include, minus text excluded by #if etc.
// CPP file + header file -> preprocessed translation unit''',
}

GLOSSARY_BLOCKS = {
    "value_cats": ("glossary.cpp", "Value categories: glvalue, lvalue, xvalue, prvalue, rvalue (p. 233–236)", GLOSSARY_CODE["value_cats"]),
    "forwarding_ref": ("glossary.cpp", "Forwarding reference / universal reference (p. 233, 235)", GLOSSARY_CODE["forwarding_ref"]),
    "rvo_nrvo": ("glossary.cpp", "RVO vs. NRVO (p. 234–235)", GLOSSARY_CODE["rvo_nrvo"]),
    "sso": ("glossary.cpp", "Small/short string optimization (p. 235)", GLOSSARY_CODE["sso"]),
    "variadic_spec": ("glossary.cpp", "Variadic template & full specialization (p. 233, 236)", GLOSSARY_CODE["variadic_spec"]),
    "incomplete": ("glossary.cpp", "Incomplete type & translation unit (p. 234–235)", GLOSSARY_CODE["incomplete"]),
}

# All 17 terms from the book's glossary (pp. 233–236), with chapter cross-references.
GLOSSARY_TERMS = {
    "CPP file": ("C", "A file in which definitions of variables and non-inline functions are located; normally contains most of a program's executable code. Named for the <code>.cpp</code> suffix (also <code>.C</code>, <code>.c</code>, <code>.cc</code>, <code>.cxx</code>). See also <em>header file</em> and <em>translation unit</em>.", "#motivation"),
    "forwarding reference": ("F", "One of two terms for rvalue references of the form <code>T&amp;&amp;</code> where <code>T</code> is a deducible template parameter; special rules apply. Introduced by C++17 as a replacement for <em>universal reference</em> because its primary use is forwarding objects — it does <em>not</em> automatically forward.", "#ch9"),
    "full specialization": ("F", "An alternative definition for a (primary) template that no longer depends on any template parameter.", "#ch10"),
    "glvalue": ("G", "A category of expressions producing a location for a stored value (<em>generalized localizable value</em>): an <em>lvalue</em> or an <em>xvalue</em>.", "#ch8"),
    "header file": ("H", "A file included into a translation unit via <code>#include</code>, containing declarations shared across translation units and definitions of types, inline functions, templates, constants, and macros (<code>.hpp</code>, <code>.h</code>, <code>.H</code>, <code>.hh</code>, <code>.hxx</code>). Also called <em>include file</em>.", "#motivation"),
    "include file": ("I", "See <em>header file</em>.", "#motivation"),
    "incomplete type": ("I", "A class, struct, or unscoped enumeration declared but not defined; an array of unknown size; <code>void</code>; or an array of an incomplete element type.", "#ch3"),
    "lvalue": ("L", "An expression producing a location for a stored value not assumed to be movable (a glvalue that is not an xvalue): named objects, string literals, and references to functions.", "#ch8"),
    "named return value optimization (NRVO)": ("N", "Optimizing away the creation of a return value from a <em>named local object</em> in a return statement. Optional in <em>all</em> C++ versions; if not applied, move semantics is used to create the return value. Differs from RVO (returning an object created on the fly).", "#motivation"),
    "prvalue": ("P", "An expression that performs initialization; designates a pure mathematical value such as <code>1</code> or <code>true</code>, or a temporary (especially a by-value return value). Every rvalue before C++11 is a prvalue since C++11.", "#ch8"),
    "return value optimization (RVO)": ("R", "Optimizing away the creation of a return value from a <em>temporary created in the return statement</em>. Optional before C++17, <strong>mandatory since C++17</strong> (NRVO remains optional).", "#motivation"),
    "rvalue": ("R", "A category of expressions that are not lvalues: a <em>prvalue</em> (unnamed temporary) or an <em>xvalue</em> (e.g., an lvalue marked with <code>std::move()</code>). What was called an rvalue before C++11 is called a prvalue since C++11.", "#ch8"),
    "small/short string optimization (SSO)": ("S", "Reserving inline storage for a certain number of characters so short strings avoid heap allocation — typically 16 or 24 bytes (15 or 23 characters plus null terminator). Makes string objects larger but usually saves significant running time.", "#ch15"),
    "translation unit": ("T", "A CPP file with all header and standard-library headers included via <code>#include</code>, minus program text excluded by conditional compilation such as <code>#if</code> — i.e., the result of preprocessing a CPP file.", "#motivation"),
    "universal reference": ("U", "One of two terms for <code>T&amp;&amp;</code> with deducible <code>T</code>; coined by Scott Meyers as a common term for both lvalue and rvalue references. Because “universal” was too universal, C++17 introduced <em>forwarding reference</em> instead.", "#ch9"),
    "value category": ("V", "A classification of expressions. C inherited <em>lvalues</em> and <em>rvalues</em>; C++11 added <em>glvalues</em> (identify stored objects), <em>prvalues</em> (initialize objects), and subdivided glvalues into <em>lvalues</em> and <em>xvalues</em>.", "#ch8"),
    "variadic template": ("V", "A template with a template parameter representing an arbitrary number of types or values (<code>typename... Args</code>).", "#ch10"),
    "xvalue": ("X", "An expression producing a location for a stored object that can be assumed to be no longer needed — typically an lvalue marked with <code>std::move()</code>.", "#ch8"),
}

GLOSSARY_FIXTURE = {
    "program": {
        "key": "glossary_run", "label": "demo_glossary.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 demo_glossary.cpp -o demo_glossary",
        "output": '=== Glossary (book pp. 233-236): definitions verified in C++20 ===\n\n[value category / glvalue / lvalue / xvalue / prvalue / rvalue]\n  decltype(v)          = int (lvalue expression, declared type)\n  decltype((v))        = int& (lvalue)\n  decltype(std::move(v))= int&& (xvalue)\n  decltype(42)         = int (prvalue)\n  std::is_rvalue_reference_v<decltype(std::move(v))> = true\n\n[forwarding reference / universal reference]\n  categoryOf(s)         -> lvalue (T = U&)\n  categoryOf(cs)        -> lvalue (T = U&)\n  categoryOf(std::move(s)) -> rvalue (T = U)\n  categoryOf(std::move(cs))-> const rvalue (T = const U)\n  categoryOf("literal")   -> lvalue (T = U&)\n\n[RVO / NRVO / named return value optimization]\n  return Tracked{1} (RVO, mandatory since C++17): ctors=1, copies=0, moves=0\n  return local; (NRVO, optional): ctors=1, copies=0, moves=0\n  return std::move(local); (blocks NRVO): ctors=1, copies=0, moves=1\n  values: a=1, b=2, c=3\n\n[small/short string optimization (SSO)]\n  empty capacity=15, short capacity=15, long capacity=43\n  shortStr.data() inside &shortStr (inline SSO buffer): true\n\n[variadic template / full specialization / incomplete type]\n  countArgs(1, "two", 3.0) = 3\n  Tag<double>::name = primary, Tag<int>::name = int specialization\n  pointer to incomplete type used safely (sizeof would fail)\n\nAll calls completed successfully.\n',
    },
    "errors": [
        {"key": "CASE_INCOMPLETE_SIZEOF", "label": "sizeof(Incomplete) — incomplete type has unknown size",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_INCOMPLETE_SIZEOF demo_glossary_errors.cpp",
         "output": """demo_glossary_errors.cpp:13:5: error: invalid application of 'sizeof' to incomplete type 'Incomplete'
   13 |     sizeof(Incomplete);          // ERROR: invalid application of sizeof to incomplete type
      |     ^~~~~~~~~~~~~~~~~~"""},
        {"key": "CASE_CONST_RVALUE_NOT_FORWARDING", "label": "sink(const T&&) with lvalue — not a forwarding reference",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_CONST_RVALUE_NOT_FORWARDING demo_glossary_errors.cpp",
         "output": """demo_glossary_errors.cpp:24:10: error: cannot bind rvalue reference of type 'const std::__cxx11::basic_string<char>&&' to lvalue of type 'std::string'
   24 |     sink(s);                     // ERROR: cannot bind lvalue to const T&&
      |          ^"""},
        {"key": "CASE_RETURN_RVALUE_REF_LVALUE", "label": "return ref; (auto&& alias) — implicit move does not apply",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_RETURN_RVALUE_REF_LVALUE demo_glossary_errors.cpp",
         "output": """demo_glossary_errors.cpp:36:12: error: use of deleted function 'std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&)'
   36 |     return ref;                  // ERROR: cannot copy unique_ptr from lvalue
      |            ^~~"""},
    ],
}


CHAPTER16_HTML = r'''
<section id="ch16" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">GLOSSARY · BOOK PP. 233–236</span>
  <h2>Glossary of Move-Semantics Terms</h2>
  <p>The book's final reference section: all 17 non-trivial technical terms used across Chapters 1–15, with an interactive term explorer and a compiled C++20 verification demo.</p>
  <div class="badges">
    <span class="badge"><b>18</b> glossary definitions</span>
    <span class="badge"><b>6</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this section</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Use the term explorer below to jump between definitions, or read them alphabetically. Every definition links back to the chapter where it is developed in detail.</p>
</section>

<section id="ch16-terms">
<h3>Definitions A–Z</h3>
<div class="callout"><span class="k">Tip</span> Terms marked <em>RVO</em>/<em>NRVO</em>, <em>value category</em>, <em>forwarding reference</em>, and <em>SSO</em> are directly exercised by the compiled demo at the bottom of this section.</div>
__CH16_TERMS_HTML__
</section>

<section id="ch16-code">
<h3>Key Glossary Concepts in Code</h3>
__CH16_VALUE_CATS__
__CH16_FORWARDING_REF__
__CH16_RVO_NRVO__
__CH16_SSO__
__CH16_VARIADIC_SPEC__
__CH16_INCOMPLETE__
</section>

<section id="ch16-lab">
<h3>Live Demo · Glossary Term Explorer</h3>
<p>Choose any of the 18 terms to see its definition and the chapter that covers it.</p>
<div class="demo-shell">
  <div class="lbl-mini">Glossary term →</div>
  <div class="seg" id="glossary-terms" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="glossary-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch16-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_glossary.cpp" target="_blank" rel="noopener"><code>demo_glossary.cpp</code></a> verifies value categories with <code>decltype</code>, forwarding-reference deduction, RVO/NRVO with an allocation-counting <code>Tracked</code> type, SSO inline storage, variadic templates, full specialization, and incomplete types. Three snippets in <a href="/demo_glossary_errors.cpp" target="_blank" rel="noopener"><code>demo_glossary_errors.cpp</code></a> are rejected by <code>g++</code>.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="glossary-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="glossary-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="glossary-tabs"></div>
  <div class="real-cmd" id="glossary-cmd"></div>
  <pre class="real-out" id="glossary-out"></pre>
</div>
</section>
'''

INDEX_ENTRIES = json.loads(r'''[["&",0,"&","30","#ch2"],["&",1,"const","30","#ch2"],["&",0,"&&","30","#ch2"],["&",1,"const","31","#ch2"],["&",0,"...","xvii","#overview"],["A",0,"about the book","xv","#overview"],["A",0,"abstract base class","75","#ch4"],["A",1,"check for noexcept move constructor","120","#ch7"],["A",0,"algorithm","","#ch7"],["A",1,"move()","201","#ch14"],["A",1,"move_backward()","201","#ch14"],["A",1,"remove()","203","#ch14"],["A",1,"unique()","203","#ch14"],["A",1,"with move_iterator","207, 209","#ch14"],["A",0,"alternative syntax","","#ch14"],["A",1,"for universal references","170","#ch10"],["A",0,"array<>","","#ch10"],["A",1,"move semantics","218","#ch15"],["A",0,"assert()","","#ch15"],["A",1,"invalid moved-from state","97","#ch6"],["A",0,"assignment","","#ch6"],["A",1,"move to itself","30","#ch2"],["A",1,"self-move","45","#ch3"],["A",0,"assignment operator","","#ch3"],["A",1,"and move semantics","38","#ch3"],["A",1,"copy assignment","56","#ch3"],["A",1,"implementing copying","43, 237","#ch3"],["A",1,"implementing moving","44","#ch3"],["A",1,"move assignment","56","#ch3"],["A",1,"with reference qualiﬁer","84","#ch5"],["A",0,"auto&","","#ch5"],["A",1,"for functions","130, 175","#ch8"],["A",0,"auto&&","","#ch8"],["A",1,"for functions","177","#ch11"],["A",1,"in range-based for loop","178","#ch11"],["A",1,"string literals","177","#ch11"],["A",1,"type deduction","176","#ch11"],["B",0,"binding references","133","#ch8"],["B",0,"brace initialization","xvi","#overview"],["C",0,"C++03","3","#motivation"],["C",0,"C++11","11","#motivation"],["C",0,"C++14","11","#motivation"],["C",0,"C++98","3","#motivation"],["C",0,"call-by-reference","30","#ch2"],["C",1,"decay","221","#ch15"],["C",0,"call-by-value","31","#ch2"],["C",1,"versus call-by-reference","197","#ch13"],["C",0,"class","","#ch13"],["C",1,"broken move","39","#ch3"],["C",1,"consistent members","100","#ch6"],["C",1,"invalid","94","#ch6"],["C",1,"member with disabled move semantics","54, 238","#ch3"],["C",1,"moved-from members","97","#ch6"],["C",1,"moved-from state","89","#ch6"],["C",1,"move semantics","35","#ch3"],["C",1,"pointer members","102","#ch6"],["C",1,"reference members","102","#ch6"],["C",0,"class hierarchies","75","#ch4"],["C",1,"and noexcept","120","#ch7"],["C",1,"check for noexcept move constructor of","","#ch7"],["C",2,"base class","120","#ch7"],["C",0,"collapsing rule for references","165","#ch10"],["C",0,"compiler options","61","#ch4"],["C",0,"consistent members","100","#ch6"],["C",0,"const","","#ch6"],["C",1,"and std::move()","22","#motivation"],["C",1,"check for universal reference","156","#ch10"],["C",1,"return value","23","#motivation"],["C",1,"rvalue reference","31, 162, 223","#ch2"],["C",1,"universal reference","153","#ch10"],["C",0,"const&","30, 31","#ch2"],["C",0,"const&&","","#ch2"],["C",0,"constructor","","#ch2"],["C",1,"copy","55","#ch3"],["C",1,"implementing copying","41","#ch3"],["C",1,"implementing moving","42","#ch3"],["C",1,"member initialization","61","#ch4"],["C",1,"move","55","#ch3"],["C",1,"with universal reference","150","#ch9"],["C",0,"container","","#ch9"],["C",1,"emplace functions","217","#ch15"],["C",1,"inserting","216","#ch15"],["C",1,"move assignment guarantees","215","#ch15"],["C",1,"move constructor guarantees","215","#ch15"],["C",1,"move-only elements","196","#ch13"],["C",1,"move semantics","214","#ch15"],["C",0,"copy as a fallback","21","#motivation"],["C",0,"copy assignment","","#motivation"],["C",1,"and noexcept","118","#ch7"],["C",1,"deleted","196","#ch13"],["C",1,"implementation","43, 56","#ch3"],["C",0,"copy assignment operator","","#ch3"],["C",1,"and move semantics","38","#ch3"],["C",1,"generated","56","#ch3"],["C",0,"copy constructor","55","#ch3"],["C",1,"and move semantics","38","#ch3"],["C",1,"and noexcept","118","#ch7"],["C",2,"Index E","","#ch7"],["C",1,"deleted","196","#ch13"],["C",1,"for strings","19","#motivation"],["C",1,"generated","55","#ch3"],["C",1,"implementation","41","#ch3"],["C",1,"not best match","150","#ch9"],["C",0,"CPP ﬁle","233","#ch16"],["C",0,"curly braces","xvi","#overview"],["C",0,"cv-unqualiﬁed","165","#ch10"],["D",0,"data member","","#ch10"],["D",1,"and std::move()","131","#ch8"],["D",1,"value category","131","#ch8"],["D",0,"decay<>","","#ch8"],["D",1,"for references","221","#ch15"],["D",0,"decltype","136","#ch8"],["D",1,"check value category","137, 186","#ch8"],["D",0,"decltype(auto)","","#ch8"],["D",1,"deferred returning","189","#ch12"],["D",1,"lambda","191","#ch12"],["D",0,"deduction","","#ch12"],["D",1,"of template parameters","164, 167","#ch10"],["D",1,"of type auto&&","176, 39","#ch11"],["D",0,"=default","","#ch11"],["D",1,"move constructor","51","#ch3"],["D",0,"default constructor","57","#ch3"],["D",0,"deferred perfect returning","189","#ch12"],["D",1,"in lambdas","191","#ch12"],["D",0,"=delete","","#ch12"],["D",1,"move constructor","52","#ch3"],["D",0,"destructor","57","#ch3"],["D",1,"and move semantics","38, 93","#ch3"],["D",1,"and noexcept","119","#ch7"],["D",0,"disable","","#ch7"],["D",1,"move semantics","53, 104","#ch3"],["D",1,"universal reference","151","#ch9"],["E",0,"ellipsis","xvii","#overview"],["E",0,"email to the author","xviii","#overview"],["E",0,"emplace_back()","216","#ch15"],["E",1,"implementation","217","#ch15"],["E",0,"emplace functions","217","#ch15"],["E",0,"enable_if<>","151","#ch9"],["E",0,"Index F","","#ch9"],["E",1,"for universal reference","158","#ch10"],["E",0,"ERROR","xvii","#overview"],["E",0,"exception","","#ch10"],["E",1,"noexcept","107","#ch7"],["E",1,"strong guarantee","109","#ch7"],["E",0,"explicit speciﬁcation","","#ch7"],["E",1,"universal references","166","#ch10"],["E",0,"expression","","#ch10"],["E",1,"check value category","137, 137","#ch8"],["E",1,"decltype","","#ch8"],["F",0,"fallback copying","21","#motivation"],["F",0,"for loop","","#motivation"],["F",1,"and references","80","#ch5"],["F",1,"universal references","178","#ch11"],["F",0,"forward<>()","145","#ch9"],["F",1,"calling member functions","146","#ch9"],["F",1,"header ﬁle","145","#ch9"],["F",1,"versus move()","165","#ch10"],["F",0,"forwarding","","#ch10"],["F",1,"details","153","#ch10"],["F",1,"perfect","141","#ch9"],["F",0,"forwarding reference, see universal","141, 233","#ch9"],["F",2,"reference","","#ch9"],["F",1,"alternative syntax","170","#ch10"],["F",1,"auto&&","175","#ch11"],["F",1,"check for constness","156","#ch10"],["F",1,"check for value category","157","#ch10"],["F",1,"const","144","#ch9"],["F",1,"explicit speciﬁcation","166","#ch10"],["F",1,"in constructor","150","#ch9"],["F",1,"not forwarding","153, 178","#ch10"],["F",1,"of speciﬁc type","157","#ch10"],["F",1,"overload resolution","149","#ch9"],["F",1,"rvalue reference parameter","144","#ch9"],["F",1,"to rvalues only","168","#ch10"],["F",1,"type deduction","164","#ch10"],["F",1,"vs. universal reference","169, 227","#ch10"],["F",0,"fstream","","#ch10"],["F",1,"temporary","228, 233","#ch15"],["F",0,"full specialization","","#ch15"],["F",0,"function","","#ch15"],["F",1,"as universal reference","166, 239","#ch10"],["F",1,"auto&","130","#ch8"],["F",1,"auto&&","177","#ch11"],["F",1,"value category","130","#ch8"],["F",0,"function template","","#ch8"],["F",1,"full specialization","162","#ch10"],["F",0,"future","230","#ch15"],["G",0,"gcc","","#ch15"],["G",1,"warnings on move()","61, 29, 60","#ch4"],["G",0,"getline()","","#ch4"],["G",1,"temporary stream","228","#ch15"],["G",0,"getter","79","#ch5"],["G",0,"glossary","233","#ch16"],["G",0,"glvalue","127, 233","#ch8"],["G",0,"guarantees of moved-from objects","89","#ch6"],["G",0,"guards","xvii","#overview"],["H",0,"header ﬁle","234","#ch16"],["H",1,"for std::forward<>()","145","#ch9"],["H",1,"for std::move()","27","#ch2"],["H",1,"guards","xvii","#overview"],["H",0,"Herb Sutter","","#ch2"],["H",1,"on move-only types","197","#ch13"],["H",0,"hierarchies of classes","75","#ch4"],["I",0,"if constexpr","","#ch4"],["I",1,"check for constness","156","#ch10"],["I",1,"check for value category","157","#ch10"],["I",0,"ifstream","227","#ch15"],["I",1,"temporary","228","#ch15"],["I",0,"implicit conversions","135","#ch8"],["I",0,"include ﬁle","234","#ch16"],["I",0,"incomplete type","234","#ch16"],["I",0,"inheritance","","#ch16"],["I",1,"and noexcept","116","#ch7"],["I",0,"initialization","xvi","#overview"],["I",0,"initialize members","61","#ch4"],["I",0,"initializer_list<>","","#ch4"],["I",1,"move-only types","196","#ch13"],["I",0,"insert()","216, 240","#ch15"],["I",0,"inserting functions","216","#ch15"],["I",0,"invalid state","94, 97","#ch6"],["I",0,"invariant","92","#ch6"],["I",0,"IOStreams","","#ch6"],["I",1,"move semantics","227","#ch15"],["I",0,"is_nothrow_movable<>","120","#ch7"],["I",0,"is_nothrow_move_constructible<>","112, , 120","#ch7"],["I",0,"istream","227","#ch15"],["I",1,"temporary","228","#ch15"],["I",0,"iterator","","#ch15"],["I",1,"move_iterator","206","#ch14"],["J",0,"jthread","97, 229","#ch6"],["L",0,"lambda","","#ch6"],["L",1,"decltype(auto)","191","#ch12"],["L",1,"deferred prefect returning","191","#ch12"],["L",1,"perfect forwarding","151, 182","#ch9"],["L",1,"perfect returning","191","#ch12"],["L",1,"return type","191","#ch12"],["L",1,"template parameters","151, 125, 234","#ch9"],["L",0,"lvalue","","#ch9"],["L",1,"check for","138","#ch8"],["M",0,"make_move_iterator()","206","#ch14"],["M",0,"make_pair()","221","#ch15"],["M",0,"materialization","129","#ch8"],["M",0,"member","","#ch8"],["M",1,"and std::move()","130","#ch8"],["M",1,"for moved-from state","204","#ch14"],["M",1,"initialization","61","#ch4"],["M",1,"invalid moved-from state","97","#ch6"],["M",1,"pointers","102","#ch6"],["M",1,"references","102","#ch6"],["M",1,"value category","130","#ch8"],["M",1,"with disabled move semantics","54","#ch3"],["M",0,"member function","","#ch3"],["M",1,"called with std::forward<>()","146","#ch9"],["M",1,"called with std::move()","82","#ch5"],["M",2,"Index M","","#ch5"],["M",1,"with reference qualiﬁer","86","#ch5"],["M",0,"member type","","#ch5"],["M",1,"reference","159, 161","#ch10"],["M",0,"Meyers","","#ch10"],["M",1,"on move-only types","197","#ch13"],["M",0,"motivation","3","#motivation"],["M",0,"move()","27","#ch2"],["M",1,"and const","22","#motivation"],["M",1,"as static_cast","28","#ch2"],["M",1,"calling member functions","82","#ch5"],["M",1,"change value category","135","#ch8"],["M",1,"compiler warnings","61","#ch4"],["M",1,"for functions","130","#ch8"],["M",1,"for members","130","#ch8"],["M",1,"header ﬁle","27","#ch2"],["M",1,"impossible to avoid","60","#ch4"],["M",1,"in return statement","81","#ch5"],["M",1,"moved-from objects","28","#ch2"],["M",1,"reuse the object","29","#ch2"],["M",1,"self-move","45","#ch3"],["M",1,"to itself","30","#ch2"],["M",1,"valid but unspeciﬁed state","28, 92","#ch2"],["M",1,"versus forward<>()","165","#ch10"],["M",1,"with disabled move semantics","54","#ch3"],["M",0,"move() algorithm","201","#ch14"],["M",0,"move assignment","","#ch14"],["M",1,"and noexcept","118","#ch7"],["M",1,"broken","39","#ch3"],["M",1,"container guarantees","215","#ch15"],["M",1,"generated","56","#ch3"],["M",1,"implementation","44","#ch3"],["M",1,"operator","56","#ch3"],["M",1,"self-move","45","#ch3"],["M",1,"to itself","30","#ch2"],["M",0,"move_backward() algorithm","201, 55","#ch14"],["M",0,"move constructor","","#ch14"],["M",1,"and noexcept","118","#ch7"],["M",1,"broken","39","#ch3"],["M",1,"container guarantees","215","#ch15"],["M",1,"=default","51","#ch3"],["M",1,"=delete","52","#ch3"],["M",1,"for strings","20","#motivation"],["M",1,"generated","55","#ch3"],["M",1,"implementation","42","#ch3"],["M",1,"noexcept","107, 110","#ch7"],["M",0,"Index N","","#ch7"],["M",1,"not best match","150","#ch9"],["M",0,"moved-from members","97","#ch6"],["M",0,"moved-from objects","28","#ch2"],["M",1,"guarantees","89","#ch6"],["M",1,"invalid","89","#ch6"],["M",1,"requirements","89","#ch6"],["M",1,"reuse","29","#ch2"],["M",0,"moved-from state","89","#ch6"],["M",1,"member","204","#ch14"],["M",1,"move-only types","198","#ch13"],["M",0,"move iterator","206","#ch14"],["M",0,"move-only","","#ch14"],["M",1,"moved-from state","198","#ch13"],["M",1,"threads","229","#ch15"],["M",0,"move-only type","195","#ch13"],["M",1,"declaration","196","#ch13"],["M",1,"in containers","196","#ch13"],["M",1,"initializer_list<>","196","#ch13"],["M",0,"move-only types","","#ch13"],["M",1,"sink function","197","#ch13"],["M",0,"move semantics","","#ch13"],["M",1,"and destructor","93","#ch6"],["M",1,"and emplace_back()","216, 217","#ch15"],["M",1,"disable","53, 104","#ch3"],["M",1,"for containers","214","#ch15"],["M",1,"for getters","79","#ch5"],["M",1,"for IOStreams","227","#ch15"],["M",1,"for smart pointers","224","#ch15"],["M",1,"for std::array<>","218","#ch15"],["M",1,"for std::shared_ptr<>","224","#ch15"],["M",1,"for std::unique_ptr<>","225","#ch15"],["M",1,"for strings","211","#ch15"],["M",1,"initialization","70","#ch4"],["M",1,"performance on initialization","70","#ch4"],["N",0,"name","","#ch4"],["N",1,"and decltype","136","#ch8"],["N",0,"named objects","59","#ch4"],["N",0,"named return value optimization (NRVO)","234","#ch16"],["N",0,"noexcept","107","#ch7"],["N",1,"and inheritance","116","#ch7"],["N",1,"and special member functions","117, 241","#ch7"],["N",1,"check for move constructor of base class","120","#ch7"],["N",1,"move constructor","110","#ch7"],["N",1,"usage","122","#ch7"],["N",1,"violation","112","#ch7"],["N",0,"NRVO","234","#ch16"],["O",0,"ofstream","227","#ch15"],["O",1,"temporary","228","#ch15"],["O",0,"optional<>","223","#ch15"],["O",0,"ostream","227","#ch15"],["O",1,"temporary","228","#ch15"],["O",0,"overloading","","#ch15"],["O",1,"by reference and by value","134","#ch8"],["O",1,"on reference qualiﬁers","79","#ch5"],["O",1,"references","30","#ch2"],["O",0,"overload resolution","","#ch2"],["O",1,"with rvalue references","133","#ch8"],["O",1,"with universal references","149","#ch9"],["P",0,"packaged task","230","#ch15"],["P",0,"pair<>","219","#ch15"],["P",1,"make_pair()","221","#ch15"],["P",0,"parameter","","#ch15"],["P",1,"by value","31","#ch2"],["P",1,"perfect forwarding","141","#ch9"],["P",1,"rvalue reference","26","#ch2"],["P",0,"partially formed","90","#ch6"],["P",0,"pass-by-reference","30","#ch2"],["P",1,"value categories","133","#ch8"],["P",0,"pass-by-value","31","#ch2"],["P",1,"versus pass-by-reference","73, 197","#ch4"],["P",0,"passing","","#ch4"],["P",1,"perfect","173","#ch11"],["P",0,"pass through move semantics","42","#ch3"],["P",0,"perfect forwarding","141","#ch9"],["P",1,"auto&&","177","#ch11"],["P",1,"details","153","#ch10"],["P",1,"emplace_back()","217","#ch15"],["P",1,"lambdas","151, 182","#ch9"],["P",1,"std::pair<>","220","#ch15"],["P",1,"variadic template","143, 242","#ch9"],["P",0,"perfect passing","173","#ch11"],["P",0,"perfect returning","185","#ch12"],["P",1,"deferred","189","#ch12"],["P",1,"lambdas","191","#ch12"],["P",0,"performance","","#ch12"],["P",1,"of initialization with move semantics","70","#ch4"],["P",0,"pointer","","#ch4"],["P",1,"as member","102","#ch6"],["P",1,"move semantics","224","#ch15"],["P",0,"polymorphic classes","75","#ch4"],["P",0,"preprocessor guards error","xvii","#overview"],["P",0,"promise","230","#ch15"],["P",0,"proxy type","180, 127, 234","#ch11"],["P",0,"prvalue","","#ch11"],["P",1,"check for","138","#ch8"],["P",0,"push_back()","18, 216","#motivation"],["R",0,"range-based for loop","","#motivation"],["R",1,"and references","80","#ch5"],["R",1,"universal references","178","#ch11"],["R",0,"reallocation","","#ch11"],["R",1,"noexcept","107","#ch7"],["R",0,"recursive call","","#ch7"],["R",1,"with rvalue reference","135","#ch8"],["R",0,"reference","","#ch8"],["R",1,"and value categories","133","#ch8"],["R",1,"as member","102","#ch6"],["R",1,"binding","133","#ch8"],["R",1,"decay","221","#ch15"],["R",1,"forwarding","144","#ch9"],["R",1,"overloading","30","#ch2"],["R",1,"overload resolution","133, 149","#ch8"],["R",1,"proxy type","180","#ch11"],["R",1,"rvalue reference","25","#ch2"],["R",1,"universal","144","#ch9"],["R",0,"reference collapsing rule","165","#ch10"],["R",0,"reference member","","#ch10"],["R",1,"and std::move()","132","#ch8"],["R",1,"value category","132","#ch8"],["R",0,"reference qualiﬁer","79","#ch5"],["R",1,"for assignment operator","84","#ch5"],["R",1,"for member function","86","#ch5"],["R",0,"reference to function","","#ch5"],["R",2,"Index S","","#ch5"],["R",1,"as universal reference","166","#ch10"],["R",1,"auto&","130","#ch8"],["R",1,"auto&&","177","#ch11"],["R",1,"value category","130","#ch8"],["R",0,"remove() algorithm","203","#ch14"],["R",0,"requirements of moved-from objects","89, 151","#ch6"],["R",0,"requires","","#ch6"],["R",0,"resolution","","#ch6"],["R",1,"with rvalue references","133","#ch8"],["R",1,"with universal references","149","#ch9"],["R",0,"return","","#ch9"],["R",1,"by reference","80","#ch5"],["R",1,"by value","79","#ch5"],["R",1,"const","23","#motivation"],["R",1,"overload","81","#ch5"],["R",0,"return perfectly","185","#ch12"],["R",0,"return value optimization (RVO)","235","#ch16"],["R",0,"reuse moved objects","29","#ch2"],["R",0,"rule of ﬁve","57","#ch3"],["R",0,"rule of ﬁve or three","58","#ch3"],["R",0,"rule of three","57","#ch3"],["R",0,"rule of zero","97","#ch6"],["R",0,"runtime error","xvii","#overview"],["R",0,"rvalue","125, 235","#ch8"],["R",1,"check for","138","#ch8"],["R",1,"passed to generic code","168","#ch10"],["R",0,"rvalue reference","25","#ch2"],["R",1,"and member types","159, 161","#ch10"],["R",1,"as parameter","26, 31, 162, 223","#ch2"],["R",1,"const","","#ch2"],["R",1,"decay","221","#ch15"],["R",1,"for member initialization","66","#ch4"],["R",1,"for move-only types","197","#ch13"],["R",1,"generic","144","#ch9"],["R",1,"in full specializations","162","#ch10"],["R",1,"name","133","#ch8"],["R",1,"overload resolution","133","#ch8"],["R",1,"recursive call","135","#ch8"],["R",1,"term","133","#ch8"],["R",1,"value category","135","#ch8"],["R",0,"RVO","235","#ch16"],["S",0,"Scott Meyers","","#ch16"],["S",0,"Index T","","#ch16"],["S",1,"on move-only types","197","#ch13"],["S",0,"self-move","30, 45","#ch2"],["S",0,"shared_ptr<>","","#ch2"],["S",1,"as member","102","#ch6"],["S",1,"invalid moved-from state","102","#ch6"],["S",1,"move semantics","224","#ch15"],["S",0,"sink function","","#ch15"],["S",1,"for move-only types","197","#ch13"],["S",0,"slicing","76","#ch4"],["S",0,"small/short string optimization","212","#ch15"],["S",0,"small/short string optimization (SSO)","235","#ch16"],["S",0,"smart pointer","","#ch16"],["S",1,"as member","102","#ch6"],["S",1,"move semantics","224","#ch15"],["S",0,"sorting algorithms","29","#ch2"],["S",0,"special member function","48, 49","#ch3"],["S",0,"speciﬁc type","","#ch3"],["S",1,"universal reference","157","#ch10"],["S",0,"SSO","212, 235","#ch15"],["S",0,"state","","#ch15"],["S",1,"invalid","89, 97","#ch6"],["S",1,"invariant","92","#ch6"],["S",1,"partially formed","90, 114","#ch6"],["S",0,"static_assert()","","#ch6"],["S",0,"static_cast<>","","#ch6"],["S",1,"change value category","136, 28","#ch8"],["S",1,"std::move()","","#ch8"],["S",0,"static member","","#ch8"],["S",1,"and std::move()","132","#ch8"],["S",1,"value category","132","#ch8"],["S",2,", see forward<>()","145","#ch9"],["S",0,"std::forward<>()","","#ch9"],["S",2,", see move()","27","#ch2"],["S",0,"std::move()","","#ch2"],["S",1,"and const","22","#motivation"],["S",1,"as static_cast","28","#ch2"],["S",1,"calling member functions","82","#ch5"],["S",1,"change value category","135","#ch8"],["S",1,"compiler warnings","61","#ch4"],["S",1,"for data members","131, 132","#ch8"],["S",1,"for functions","130","#ch8"],["S",1,"for members","130","#ch8"],["S",1,"for reference members","132","#ch8"],["S",1,"for static members","132","#ch8"],["S",1,"header ﬁle","27","#ch2"],["S",1,"impossible to avoid","60","#ch4"],["S",1,"reuse the object","29, 243","#ch2"],["S",1,"unnecessary","60","#ch4"],["S",0,"stream","","#ch4"],["S",1,"temporary","228","#ch15"],["S",0,"string","","#ch15"],["S",1,"copy constructor","19","#motivation"],["S",1,"move constructor","20","#motivation"],["S",1,"move semantics","211","#ch15"],["S",0,"string literal","","#ch15"],["S",1,"as universal reference","166","#ch10"],["S",1,"auto&&","177","#ch11"],["S",0,"string stream","","#ch11"],["S",1,"temporary","228","#ch15"],["S",0,"strong exception safety guarantee","109","#ch7"],["S",0,"Sutter","","#ch7"],["S",1,"on move-only types","197, 29, 90","#ch13"],["S",0,"swap()","122","#ch7"],["S",1,"noexcept","","#ch7"],["S",0,"syntax","","#ch7"],["S",1,"for universal references","170","#ch10"],["T",0,"template","","#ch10"],["T",1,"explicit speciﬁcation and universal","","#ch10"],["T",2,"references","166","#ch10"],["T",0,"template parameter","","#ch10"],["T",1,"for lambdas","151","#ch9"],["T",0,"template parameter deduction","","#ch9"],["T",1,"for universal references","167","#ch10"],["T",0,"temploid","161","#ch10"],["T",0,"temporary","","#ch10"],["T",1,"stream","228","#ch15"],["T",0,"terminology","233","#ch16"],["T",0,"thread","94, 229","#ch6"],["T",0,"translation unit","235","#ch16"],["T",0,"twice processing a value","60","#ch4"],["T",0,"type","","#ch4"],["T",1,"universal reference","157","#ch10"],["T",0,"type deduction","","#ch10"],["T",1,"of type auto&&","176","#ch11"],["T",0,"type trait","","#ch11"],["T",1,"std::decay<>","221","#ch15"],["T",1,"sufﬁx _t","157","#ch10"],["T",1,"sufﬁx _v","157, 244","#ch10"],["U",0,"uniform initialization","xvi","#overview"],["U",0,"unique() algorithm","203","#ch14"],["U",0,"unique_ptr<>","","#ch14"],["U",1,"move semantics","225","#ch15"],["U",0,"universal reference","141, 235","#ch9"],["U",1,"alternative syntax","170","#ch10"],["U",1,"and member types","159, 161","#ch10"],["U",1,"auto&&","175","#ch11"],["U",1,"check for constness","156","#ch10"],["U",1,"check for value category","157","#ch10"],["U",1,"const","144, 153","#ch9"],["U",1,"explicit speciﬁcation","166","#ch10"],["U",1,"for move-only types","197","#ch13"],["U",1,"in constructor","150","#ch9"],["U",1,"in full specializations","162","#ch10"],["U",1,"in range-based for loop","178","#ch11"],["U",1,"not forwarding","153, 178","#ch10"],["U",1,"of speciﬁc type","157","#ch10"],["U",1,"overload resolution","149","#ch9"],["U",1,"rvalue reference parameter","144","#ch9"],["U",1,"template parameter deduction","167","#ch10"],["U",1,"to references to functions","166","#ch10"],["U",1,"to rvalues only","168","#ch10"],["U",1,"to string literals","166","#ch10"],["U",1,"type deduction","164","#ch10"],["U",1,"vs. forwarding reference","169","#ch10"],["U",0,"unnecessary std::move()","60","#ch4"],["U",0,"use of move semantics","59","#ch4"],["V",2,"Index X","","#ch4"],["V",0,"valid but unspeciﬁed state","28, 89, 92","#ch2"],["V",0,"value category","125, 236","#ch8"],["V",1,"change with static_cast<>","136","#ch8"],["V",1,"change with std::move()","135","#ch8"],["V",1,"check","137, 138","#ch8"],["V",1,"check for universal reference","157","#ch10"],["V",1,"decltype","137","#ch8"],["V",1,"history","125","#ch8"],["V",1,"implicit conversions","135","#ch8"],["V",1,"of members","130","#ch8"],["V",1,"of references to functions","130","#ch8"],["V",1,"rvalue reference","135","#ch8"],["V",0,"variadic template","236","#ch16"],["V",1,"perfect forwarding","143","#ch9"],["V",0,"vector","","#ch9"],["V",1,"move assignment guarantees","215","#ch15"],["V",1,"move constructor guarantees","215","#ch15"],["V",1,"move-only elements","196","#ch13"],["V",1,"push_back()","18","#motivation"],["V",1,"reallocation and noexcept","107","#ch7"],["V",0,"virtual functions","75","#ch4"],["V",0,"vocabulary types","218","#ch15"],["W",0,"wide contract","122","#ch7"],["X",0,"xvalue","127, 236","#ch8"],["X",1,"check for","138","#ch8"]]''')


INDEX_FIXTURE = {
    "program": {
        "key": "index_run", "label": "demo_index.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 -pthread demo_index.cpp -o demo_index",
        "output": "=== Book Index: C++20 identifier smoke test ===\n\n[language / casts / traits]\n  decltype(std::move(x))=int&&, decay_t<const int&>=int, is_nothrow_move_constructible<string>=1\n\n[std::move / std::forward / std::exchange / std::declval]\n  b='a long string to exercise move semantics', a='', exchange: x=77, old=42\n\n[enable_if / requires / variadic template / perfect forwarding]\n  vector size=2, v[0]='zzzz'\n\n[move iterators / moving algorithms / removing algorithms]\n  moved 2 elements; after remove: 1 3 1 \n\n[vocabulary / smart pointers / IOStreams / threading]\n  pair=1/Tina, optional='pair', *up2=7, use_count=1, future=123\n\n[std::array<> / initializer_list<> / swap / noexcept]\n  array moved: 'one', initializer_list size=3, swap: s1='B', s2='A'\n\nAll index identifiers verified.\n",
    },
    "errors": [
        {"key": "CASE_CONST_MOVE_STILL_COPIES", "label": "std::move(const MoveOnly) — const&& falls back to copy (deleted)",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_CONST_MOVE_STILL_COPIES demo_index_errors.cpp",
         "output": """demo_index_errors.cpp:25:33: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'
   25 |     MoveOnly dst2{std::move(cmo)};    // ERROR: const MoveOnly&& -> copy deleted
      |                                 ^"""},
        {"key": "CASE_INITIALIZER_LIST_MOVEONLY", "label": "vector<MoveOnly>{MoveOnly{}, ...}; — initializer_list requires copies",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_INITIALIZER_LIST_MOVEONLY demo_index_errors.cpp",
         "output": """/usr/include/c++/12/bits/stl_uninitialized.h:90:56: error: static assertion failed: result type must be constructible from input type
/usr/include/c++/12/bits/stl_construct.h:115:28: error: no matching function for call to 'construct_at(MoveOnly*&, const MoveOnly&)'
/usr/include/c++/12/bits/stl_construct.h:96:17: error: use of deleted function 'MoveOnly::MoveOnly(const MoveOnly&)'"""},
        {"key": "CASE_STD_MOVE_ONE_ARG", "label": "std::move with 4 iterators — no such overload (3-iterator algorithm)",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_STD_MOVE_ONE_ARG demo_index_errors.cpp",
         "output": """demo_index_errors.cpp:42:14: error: no matching function for call to 'move(std::vector<int>::iterator, std::vector<int>::iterator, std::vector<int>::iterator, std::vector<int>::iterator)'
   42 |     std::move(a.begin(), a.end(), b.begin(), b.end());   // ERROR: no 4-iterator std::move
      |     ~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~"""},
    ],
}

CHAPTER17_HTML = r'''
<section id="ch17" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">INDEX · BOOK PP. 237–244</span>
  <h2>Complete Navigable Index</h2>
  <p>All 609 entries from the book's index, with original book page numbers linked directly to the chapter where each topic is covered here.</p>
  <div class="badges">
    <span class="badge"><b>609</b> index entries</span>
    <span class="badge"><b>A–Z</b> searchable &amp; letter-navigable</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>Type into the filter box to find any identifier, concept, or page reference, or jump to a letter. Every page number links to the corresponding chapter of this summary.</p>
</section>

<section id="ch17-index">
<h3>Index A–Z (Book pp. 237–244)</h3>
<div class="demo-shell">
  <div class="run-bar" style="flex-wrap:wrap;gap:10px">
    <input id="index-search" type="search" placeholder="Filter 609 entries (e.g. noexcept, forward, move-only)…"
           style="flex:1;min-width:240px;padding:9px 12px;border:1px solid var(--line);border-radius:7px;font:inherit;background:var(--panel);color:var(--ink)">
    <span class="status" id="index-count">609 entries</span>
  </div>
  <div class="seg" id="index-letterbar" style="flex-wrap:wrap;margin-bottom:14px"></div>
  <div id="index-list" style="max-height:780px;overflow:auto"></div>
</div>
</section>

<section id="ch17-lab">
<h3>Live Demo · Index Page → Chapter Map</h3>
<p>Enter a book page number to jump straight to the corresponding chapter in this summary.</p>
<div class="demo-shell">
  <div class="run-bar" style="flex-wrap:wrap;gap:10px">
    <input id="index-page-input" type="number" min="3" max="236" value="107"
           style="width:130px;padding:9px 12px;border:1px solid var(--line);border-radius:7px;font:inherit">
    <button class="btn primary" id="index-page-go" type="button">Resolve book page → chapter</button>
  </div>
  <div class="resolve-box" id="index-page-result" style="margin-top:14px"></div>
</div>
</section>

<section id="ch17-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_index.cpp" target="_blank" rel="noopener"><code>demo_index.cpp</code></a> is a book-wide C++20 smoke test exercising the core identifiers catalogued in the index — <code>std::move</code>, <code>std::forward</code>, <code>std::exchange</code>, <code>std::declval</code>, <code>std::decay_t</code>, <code>std::is_nothrow_move_constructible_v</code>, <code>emplace_back</code>, move iterators, <code>std::remove</code>, <code>pair</code>, <code>optional</code>, smart pointers, <code>jthread</code>, <code>future</code>/<code>promise</code>, <code>std::array</code>, <code>initializer_list</code>, and <code>swap</code>. Three snippets in <a href="/demo_index_errors.cpp" target="_blank" rel="noopener"><code>demo_index_errors.cpp</code></a> are rejected by <code>g++</code>.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="index-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="index-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="index-tabs"></div>
  <div class="real-cmd" id="index-cmd"></div>
  <pre class="real-out" id="index-out"></pre>
</div>
</section>
'''


FRONT_CODE = {
    "brace_init": """// About This Book: "How I Implement" (p. xvi)
int i{42};
std::string s{"hello"};
std::vector<int> coll{1, 2, 3};

int zero{};        // guaranteed 0
bool flag{};       // guaranteed false
int* ptr{};        // guaranteed nullptr

// Advantages: works with fundamental/class/aggregate/enum types and auto;
// initializes containers; detects narrowing (int i{42.3}; is an ERROR);
// cannot be confused with function declarations or calls.""",

    "guards": """// Code simplifications: preprocessor guards (p. xvii)
#ifndef MYFILE_HPP
#define MYFILE_HPP
...
#endif
// MYFILE_HPP

// Ellipsis conventions:
//   ...       (plain text) = additional code omitted
//   typename... Args  (code font) = real C++ variadic parameter pack""",

    "errors": """// Error terminology (p. xvii)
// "error" / // ERROR  -> compile-time error (must NOT compile with a conforming compiler)
// "runtime error"     -> compiles but behaves incorrectly or has undefined behavior

auto p = std::make_unique<int>(42);
auto q{p};             // ERROR: copy constructor of unique_ptr is deleted
auto r{std::move(p)};  // OK: ownership transferred""",

    "standards": """// The C++ Standards (p. xvii)
// C++98 / C++03 : original standard + technical corrigendum (no move semantics)
// C++11         : "Modern C++" begins; rvalue references, std::move(), auto
// C++14         : std::decay_t<>, generalized lambda return type deduction
// C++17         : mandatory RVO, CTAD (std::move_iterator{v.begin()}), optional<>
// C++20         : concepts, templated lambdas []<typename T>(T&&), std::jthread<>

static_assert(__cplusplus >= 201703L);
auto lam = []<typename T>(T&& v) { return sizeof(v); };  // C++20""",
}

FRONT_BLOCKS = {
    "brace_init": ("about the book", "Brace / uniform initialization (book p. xvi)", FRONT_CODE["brace_init"]),
    "guards": ("about the book", "Preprocessor guards & ellipsis convention (book p. xvii)", FRONT_CODE["guards"]),
    "errors": ("about the book", "Compile-time error vs. runtime error terminology (book p. xvii)", FRONT_CODE["errors"]),
    "standards": ("about the book", "C++98/03 -> C++20 standards timeline (book p. xvii)", FRONT_CODE["standards"]),
}

FRONT_CONVENTIONS = {
    "brace": ("int i{42};  /  int zero{};", "BRACE INIT", "ok",
              "Uniform initialization (C++11); empty braces value-initialize: 0, false, or nullptr. Detects narrowing."),
    "narrowing": ("int i{42.3};", "COMPILE ERROR", "err",
                  "Brace initialization rejects narrowing conversions — one of its key advantages (see // ERROR demo below)."),
    "ellipsis": ("...  (plain text)", "OMITTED CODE", "warn",
                 "Signals additional code that is skipped to focus on the key aspect."),
    "pack": ("typename... Args  (code font)", "REAL C++ PACK", "ok",
             "Code-font ellipsis is part of the C++ language: a variadic template parameter pack."),
    "guards": ("#ifndef MYFILE_HPP / #define / #endif", "ADD WHEN REUSING", "warn",
               "Header guards are omitted in the book's listings; add them when copying header files into your projects."),
    "error_comment": ("// ERROR", "COMPILE-TIME ERROR", "err",
                      "The code must NOT compile with a conforming compiler."),
    "runtime_error": ("runtime error", "UB / WRONG BEHAVIOR", "err",
                      "May compile but not behave correctly, or result in undefined behavior."),
    "cxx11": ("C++11 / C++14", "CORE MOVE SEMANTICS", "ok",
              "All fundamental move-semantics principles were introduced in C++11 and C++14; most book examples compile there."),
    "cxx17": ("C++17", "MANDATORY RVO / CTAD", "ok",
              "Guaranteed copy elision for prvalues, class template argument deduction, std::optional<> — explicitly flagged in the book."),
    "cxx20": ("C++20", "CONCEPTS / jthread", "ok",
              "Templated lambdas, requires-constraints, std::jthread<> — explicitly flagged when used."),
    "website": ("http://www.cppmove.com", "EXAMPLE CODE & ERRATA", "ok",
                "All complete example programs, current errata, version/date (2022-04-19), and author contact."),
}

FRONT_FIXTURE = {
    "program": {
        "key": "front_run", "label": "demo_frontmatter.cpp — compiled & executed",
        "cmd": "g++ -std=c++20 -O0 demo_frontmatter.cpp -o demo_frontmatter",
        "output": '=== Front Matter (pp. xi-xviii): Conventions & Standards ===\n\n[How I Implement: brace / uniform initialization, p. xvi]\n  i=42, s="hello", vals.size()=3, zero=0, flag=0, ptr=nullptr\n\n[Error terminology: // ERROR = compile-time error, p. xvii]\n  std::move(up): up=null, *up2=42\n\n[The C++ Standards: C++98/03, C++11, C++14, C++17, C++20, p. xvii]\n  __cplusplus = 202002\n  C++11 move semantics: std::is_nothrow_move_constructible_v<std::string> = true\n  C++14 std::decay_t<const int&> is int: true\n  C++17 CTAD move_iterator: dst2.size()=2, dst[0]=\'\'\n  C++20 templated lambda: sizeof(int)=4\n\n[Code simplifications: \'...\' ellipsis vs. language feature, p. xvii]\n  \'...\' in prose = omitted code; \'typename... Args\' = real C++ pack\n\nAll conventions verified.\n',
    },
    "errors": [
        {"key": "CASE_NARROWING_BRACE_INIT", "label": "int i{42.3}; — brace initialization detects narrowing",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_NARROWING_BRACE_INIT demo_frontmatter_errors.cpp",
         "output": """demo_frontmatter_errors.cpp:10:11: error: narrowing conversion of '4.2299999999999997e+1' from 'double' to 'int' [-Wnarrowing]
   10 |     int i{42.3};                  // ERROR: narrowing conversion from double to int
      |           ^~~~"""},
        {"key": "CASE_NARROWING_LIST_INIT", "label": "vector<int> v{1, 2, 3.5}; — narrowing in list-initialization",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_NARROWING_LIST_INIT demo_frontmatter_errors.cpp",
         "output": """demo_frontmatter_errors.cpp:18:33: error: narrowing conversion of '3.5e+0' from 'double' to 'int' [-Wnarrowing]
   18 |     std::vector<int> v{1, 2, 3.5}; // ERROR: narrowing conversion in list-initialization
      |                                 ^"""},
        {"key": "CASE_ERROR_COMMENT_MEANS_COMPILE_ERROR", "label": "// ERROR convention: copying a unique_ptr fails to compile",
         "cmd": "g++ -std=c++20 -fsyntax-only -DCASE_ERROR_COMMENT_MEANS_COMPILE_ERROR demo_frontmatter_errors.cpp",
         "output": """demo_frontmatter_errors.cpp:27:13: error: use of deleted function 'std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&)'
   27 |     auto q{p};                     // ERROR: copy constructor of unique_ptr is deleted
      |             ^"""},
    ],
}

CHAPTER18_HTML = r'''
<section id="front" class="chapter-break">
<div class="chapter-banner">
  <span class="chapter-num">FRONT MATTER · BOOK PP. xi–xviii</span>
  <h2>Preface &amp; About This Book</h2>
  <p>The author's motivation, incremental publication history, reading guide, C++ coding conventions, error terminology, and standards timeline — completing every prose page of the book.</p>
  <div class="badges">
    <span class="badge"><b>4</b> code listings embedded</span>
    <span class="badge"><b>0</b> figures in this section</span>
    <span class="badge"><b>2</b> live demos</span>
  </div>
</div>
<p>With Chapters 1–15, the Glossary, and the Index already covered, this final appendix summarizes the remaining front matter so that the entire book (pp. xi–xviii and 3–244) is represented.</p>
</section>

<section id="front-preface">
<h3>Preface (pp. xi–xiii)</h3>
<p>Move semantics, introduced with C++11, has become a hallmark of modern C++ while still complicating the language: experienced programmers struggle with the details, style guides disagree even on trivial classes, and the standards committee still discusses semantic details. The book covers all C++ versions from C++11 through C++20, written from the perspective of an experienced application programmer who asks the practical questions.</p>
<div class="callout blue"><span class="k">An experiment in two ways</span>
  <ul style="margin:0;padding-left:20px">
    <li>An in-depth book on a complex core language feature without a core-language expert as co-author (the author consults experts and asks questions).</li>
    <li>Self-published incrementally on Leanpub and print-on-demand: each significant improvement triggers a new version, so reader feedback directly improves the book.</li>
  </ul>
</div>
<p><strong>Versions of this book (newest first):</strong> the edition documented here was published <strong>2022-04-19</strong>, beginning with the initial release 2020-01-04. Major incremental additions include moved-from states (2020-04-22), <code>noexcept</code> (2020-06-08), perfect returning (2020-06-21), moving algorithms and iterators (2020-08-18), move-only types (2020-08-20), smart pointers / IOStreams / threads / <code>pair</code> / <code>optional</code> (2020-08-28), self-move assignments (2020-08-29), C++20 templated lambdas (2020-09-18), and final fixes (2020-10-27). <strong>Acknowledgments:</strong> thanks to the C++ community, reviewers (Javier Estrada, Howard Hinnant, Klaus Iglberger, Daniel Kr&uuml;gler, Marc Mutz, Aleksandr Solovev, Peter Sommerlad, Tony Van Eerd), the LaTeX community and Frank Mittelbach, and proofreader Tracey Duffy.</p>
</section>

<section id="front-about">
<h3>About This Book (pp. xv–xviii)</h3>
<p><strong>Prerequisites:</strong> familiarity with C++ classes and references, IOStreams and standard containers, and basic “Modern C++” features such as <code>auto</code> and range-based <code>for</code> — no expert-level knowledge required. The focus is practical application for both application programmers and authors of generic frameworks and foundation libraries.</p>
<p><strong>Structure:</strong> Part I covers basic features for non-generic code (Ch. 1–7), Part II covers generic code / templates and generic lambdas (Ch. 8–12), Part III covers move semantics in the C++ standard library (Ch. 13–15). Chapters build on one another, so reading front to back is recommended; for a basic understanding, Part I — especially Chapters 1–5 — suffices.</p>
<h4>The Way I Implement: brace initialization</h4>
__FRONT_BRACE_INIT__
<h4>Code simplifications and preprocessor guards</h4>
__FRONT_GUARDS__
<h4>Error terminology</h4>
__FRONT_ERRORS__
<h4>The C++ Standards</h4>
__FRONT_STANDARDS__
<p>C++98/03 is the “old C++”; C++11 began “Modern C++”, extended by C++14 and C++17, with C++20 “Even more Modern C++”. At the time of writing, C++17 was the latest widely supported standard. Because the basic principles of move semantics arrived in C++11/14, most examples compile on all major compilers; C++17/20 features are explicitly flagged. <strong>Example code &amp; feedback:</strong> <a href="http://www.cppmove.com" target="_blank" rel="noopener">http://www.cppmove.com</a> hosts all example programs and errata; check the known errata and cite the publishing date (2022-04-19) when reporting issues.</p>
</section>

<section id="front-lab">
<h3>Live Demo · Conventions &amp; Reading Guide Decoder</h3>
<p>Select a notation or standard-version marker from the front matter to see what it means.</p>
<div class="demo-shell">
  <div class="lbl-mini">Notation / convention →</div>
  <div class="seg" id="front-conventions" style="flex-wrap:wrap"></div>
  <div class="resolve-box" id="front-result" style="margin-top:14px"></div>
</div>
</section>

<section id="front-realdemo">
<h3>Live Demo · Real Compiled C++ &amp; Compiler Errors</h3>
<p><a href="/demo_frontmatter.cpp" target="_blank" rel="noopener"><code>demo_frontmatter.cpp</code></a> verifies brace/zero initialization, <code>#ifndef</code> header guards, the <code>// ERROR</code> convention with <code>unique_ptr</code>, <code>__cplusplus</code>, and features from C++11, C++14, C++17, and C++20. Three snippets in <a href="/demo_frontmatter_errors.cpp" target="_blank" rel="noopener"><code>demo_frontmatter_errors.cpp</code></a> show the book's compile-time <code>// ERROR</code> cases.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="front-run" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="front-run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="tabs" id="front-tabs"></div>
  <div class="real-cmd" id="front-cmd"></div>
  <pre class="real-out" id="front-out"></pre>
</div>
</section>
'''
HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chapter 1 · The Power of Move Semantics — Illustrated Summary</title>
<style>
:root{
  --bg:#fbf9f4; --panel:#ffffff; --ink:#1d2433; --muted:#5b6476; --line:#e3ded3;
  --accent:#c84432; --accent-soft:#f8e8e3; --blue:#2a5c8f; --blue-soft:#e8f0f8;
  --green:#2b7a55; --green-soft:#e5f3eb; --amber:#a86c14; --amber-soft:#fbf1dd;
  --code-bg:#182030; --code-head:#232d40; --code-ink:#e8edf6;
  --mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
  --sans:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  --serif:Georgia,"Iowan Old Style","Times New Roman",serif;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);line-height:1.68;font-size:16px}
.layout{display:grid;grid-template-columns:270px minmax(0,1fr);max-width:1500px;margin:0 auto;gap:0}
/* Sidebar */
aside{position:sticky;top:0;height:100vh;overflow-y:auto;padding:28px 20px 40px;border-right:1px solid var(--line);background:#f6f2e9}
.brand{font-family:var(--serif);font-size:1.16rem;font-weight:700;line-height:1.3;margin-bottom:4px}
.brand-sub{font-size:.78rem;color:var(--muted);margin-bottom:24px}
.toc-label{font-size:.7rem;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);font-weight:700;margin:0 0 8px 10px}
nav a{display:block;padding:6px 10px;border-radius:7px;color:var(--ink);text-decoration:none;font-size:.88rem;border-left:2px solid transparent}
nav a:hover{background:#ece6d9;color:var(--accent)}
nav a.sub{padding-left:24px;font-size:.82rem;color:var(--muted)}
nav a.active{background:var(--accent-soft);color:var(--accent);border-left-color:var(--accent);font-weight:600}
.side-note{margin-top:26px;padding:12px 14px;background:#fff;border:1px solid var(--line);border-radius:9px;font-size:.78rem;color:var(--muted)}
.side-note strong{color:var(--ink)}
/* Main */
main{padding:0 clamp(20px,4vw,64px) 90px;min-width:0}
.hero{padding:56px 0 38px;border-bottom:1px solid var(--line)}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:.74rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
.eyebrow::before{content:"";width:22px;height:2px;background:var(--accent)}
h1{font-family:var(--serif);font-size:clamp(2.1rem,4.2vw,3.35rem);line-height:1.12;margin:14px 0 12px;letter-spacing:-.02em}
.hero p.lead{font-size:1.12rem;color:var(--muted);max-width:72ch;margin:0 0 22px}
.badges{display:flex;flex-wrap:wrap;gap:8px}
.badge{font-size:.76rem;padding:5px 11px;border-radius:999px;background:var(--panel);border:1px solid var(--line);color:var(--muted)}
.badge b{color:var(--ink)}
.source{margin-top:18px;font-size:.8rem;color:var(--muted)}
.source em{color:var(--ink)}
h2{font-family:var(--serif);font-size:1.85rem;line-height:1.22;margin:52px 0 14px;scroll-margin-top:20px}
h3{font-size:1.2rem;margin:34px 0 10px;scroll-margin-top:20px}
h4{font-size:1rem;margin:22px 0 8px;color:var(--blue)}
p{margin:0 0 14px;max-width:82ch}
ul,ol{max-width:82ch;padding-left:24px;margin:0 0 16px}
li{margin:6px 0}
code{font-family:var(--mono);font-size:.89em;background:#efeae0;padding:2px 5px;border-radius:4px;color:#9b3526}
pre code{background:none;padding:0;color:inherit;font-size:.86rem}
strong{font-weight:650}
.callout{border-left:4px solid var(--accent);background:var(--accent-soft);padding:14px 18px;border-radius:0 9px 9px 0;margin:18px 0;max-width:82ch}
.callout.blue{border-color:var(--blue);background:var(--blue-soft)}
.callout.green{border-color:var(--green);background:var(--green-soft)}
.callout .k{font-weight:700;font-size:.76rem;text-transform:uppercase;letter-spacing:.08em;display:block;margin-bottom:4px;color:var(--accent)}
.callout.blue .k{color:var(--blue)} .callout.green .k{color:var(--green)}
.callout p:last-child{margin-bottom:0}
/* Code cards */
.code-card{margin:18px 0 22px;border-radius:11px;overflow:hidden;background:var(--code-bg);box-shadow:0 4px 18px rgba(20,28,44,.10);max-width:900px}
.code-head{display:flex;align-items:center;gap:10px;background:var(--code-head);padding:9px 14px;border-bottom:1px solid #33415a}
.code-file{font-family:var(--mono);font-size:.78rem;color:#9fd3ff;font-weight:600}
.code-label{font-size:.76rem;color:#aeb9cc;margin-left:auto}
.copy-btn{font-family:var(--sans);font-size:.7rem;background:#33415a;color:#dbe4f2;border:1px solid #4a5b78;border-radius:5px;padding:3px 9px;cursor:pointer}
.copy-btn:hover{background:#455773;color:#fff}
.code-card pre{margin:0;padding:16px 18px;overflow-x:auto;color:var(--code-ink);line-height:1.55}
.tok-kw{color:#c792ea}.tok-str{color:#c3e88d}.tok-com{color:#7f8ea6;font-style:italic}
.tok-num{color:#f78c6c}.tok-move{color:#ffcb6b;font-weight:700}
.code-note{padding:8px 16px;background:#131a27;color:#9fb0c9;font-size:.78rem;border-top:1px solid #28334a}
/* Book figures */
.book-figure{margin:18px 0 24px;background:var(--panel);border:1px solid var(--line);border-radius:11px;padding:12px;box-shadow:0 2px 10px rgba(30,25,15,.04);max-width:760px}
.fig-zoom{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in}
.book-figure img{display:block;width:100%;height:auto;border-radius:6px;border:1px solid #eee9df}
.book-figure figcaption{font-size:.82rem;color:var(--muted);margin-top:9px;line-height:1.5;padding:0 4px}
.fig-tag{display:inline-block;font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:var(--accent);background:var(--accent-soft);padding:2px 7px;border-radius:4px;margin-right:7px}
/* Tables */
.table-wrap{overflow-x:auto;margin:18px 0 24px;max-width:900px}
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden;font-size:.9rem}
th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line)}
th{background:#f3efe6;font-weight:700;font-size:.82rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
tr:last-child td{border-bottom:0}
.tag{display:inline-block;font-size:.7rem;font-weight:700;padding:2px 8px;border-radius:999px}
.tag.yes,.tag.ok{background:var(--green-soft);color:var(--green)}
.tag.no,.tag.err{background:var(--accent-soft);color:var(--accent)}
.tag.decl{background:var(--blue-soft);color:var(--blue)}
.tag.fallback{background:var(--amber-soft);color:var(--amber)}
/* Interactive demo */
.demo-shell{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:22px;margin:22px 0 30px;box-shadow:0 4px 20px rgba(30,25,15,.05)}
.demo-top{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;margin-bottom:16px}
.seg{display:inline-flex;background:#efeae0;border-radius:9px;padding:4px;gap:3px}
.seg button{border:0;background:none;padding:8px 14px;border-radius:7px;font:inherit;font-size:.85rem;font-weight:600;color:var(--muted);cursor:pointer}
.seg button.active{background:var(--panel);color:var(--accent);box-shadow:0 1px 4px rgba(0,0,0,.09)}
.demo-grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:20px}
@media(max-width:980px){.demo-grid{grid-template-columns:1fr}}
.step-code{background:var(--code-bg);color:#e8edf6;padding:14px 16px;border-radius:9px;font-family:var(--mono);font-size:.85rem;min-height:104px;line-height:1.6;overflow-x:auto}
.step-text{margin-top:12px;font-size:.93rem;min-height:76px}
.step-text p{margin:0}
.step-controls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:14px}
.btn{border:1px solid var(--line);background:#f6f2e9;color:var(--ink);border-radius:8px;padding:7px 13px;font:inherit;font-size:.83rem;font-weight:600;cursor:pointer}
.btn:hover{background:#ebe4d5}
.btn.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.btn.primary:hover{background:#ad3929}
.step-progress{font-size:.78rem;color:var(--muted);margin-left:auto;font-family:var(--mono)}
.counters{display:grid;grid-template-columns:repeat(2,1fr);gap:9px;margin-bottom:14px}
.counter{background:#f8f5ee;border:1px solid var(--line);border-radius:9px;padding:9px 12px}
.counter .n{font-family:var(--mono);font-size:1.35rem;font-weight:700;display:block;line-height:1.2}
.counter .l{font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.counter.hi .n{color:var(--accent)}
.counter.ok .n{color:var(--green)}
.buffers{background:#f8f5ee;border:1px solid var(--line);border-radius:9px;padding:11px 13px;margin-bottom:14px}
.buffers .lbl{font-size:.7rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:700;margin-bottom:7px}
.buf{font-family:var(--mono);font-size:.76rem;display:inline-block;background:#fff;border:1px solid #d8d1c3;border-radius:5px;padding:3px 7px;margin:3px 4px 3px 0;color:#2d3a4f}
.buf.stolen{border-color:#b9d9c6;background:var(--green-soft);color:var(--green)}
.demo-fig img{max-height:320px;width:auto;max-width:100%;margin:0 auto}
.demo-fig .book-figure{margin:0}
.savings{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px;font-size:.84rem}
.savings span{background:var(--green-soft);color:var(--green);border-radius:7px;padding:5px 10px;font-weight:600}
/* Real g++ demo */
.run-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:14px}
.status{font-size:.82rem;color:var(--muted)}
.status.ok{color:var(--green)}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.tab{border:1px solid var(--line);background:#f6f2e9;border-radius:7px;padding:6px 11px;font:inherit;font-size:.78rem;font-weight:600;cursor:pointer;color:var(--muted)}
.tab.active{background:var(--blue);border-color:var(--blue);color:#fff}
.bars{display:grid;gap:8px;margin:14px 0 18px;max-width:680px}
.bar-row{display:grid;grid-template-columns:230px 1fr 55px;gap:10px;align-items:center;font-size:.8rem}
.bar-track{background:#ede8dd;border-radius:6px;height:16px;overflow:hidden}
.bar-fill{height:100%;background:var(--accent);border-radius:6px;transition:width .4s}
.bar-fill.move{background:var(--green)}
.real-out{background:var(--code-bg);color:#dbe6f5;border-radius:9px;padding:14px 16px;font-family:var(--mono);font-size:.8rem;line-height:1.55;overflow-x:auto;white-space:pre;margin:0}
.real-cmd{font-family:var(--mono);font-size:.74rem;color:var(--muted);margin:8px 0 6px}
/* Gallery / lightbox */
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}
.gallery-item .book-figure{margin:0;max-width:none}
.gallery-item img{min-height:180px;object-fit:contain;background:#faf8f3}
.lightbox{position:fixed;inset:0;background:rgba(15,20,30,.88);display:none;align-items:center;justify-content:center;z-index:99;padding:24px;cursor:zoom-out}
.lightbox.open{display:flex}
.lightbox img{max-width:96vw;max-height:92vh;background:#fff;border-radius:8px}
.lightbox .lb-cap{position:absolute;bottom:14px;left:0;right:0;text-align:center;color:#f0f0f0;font-size:.85rem;padding:0 20px}
/* Chapter 2 */
.chapter-break{padding-top:26px}
.chapter-banner{background:linear-gradient(135deg,#1e2c42 0%,#324b70 100%);color:#f4f7fc;border-radius:14px;padding:28px 30px;margin-bottom:10px;box-shadow:0 6px 22px rgba(24,35,55,.16)}
.chapter-banner h2{color:#fff;margin:8px 0 8px;border:0}
.chapter-banner p{color:#cdd8ea;margin:0 0 16px}
.chapter-banner code{background:rgba(255,255,255,.12);color:#ffdca8}
.chapter-num{font-size:.72rem;font-weight:800;letter-spacing:.16em;color:#ffcb6b}
.chapter-banner .badge{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.2);color:#dfe8f5}
.chapter-banner .badge b{color:#fff}
.lbl-mini{font-size:.7rem;text-transform:uppercase;letter-spacing:.09em;font-weight:700;color:var(--muted);margin-bottom:8px}
.muted{color:#9aa5b5}
.ch2-lab-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:18px;margin-top:14px}
@media(max-width:860px){.ch2-lab-grid{grid-template-columns:1fr}}
.arg-list{display:flex;flex-direction:column;gap:6px}
.arg-btn{text-align:left;font-family:var(--mono);font-size:.8rem;padding:8px 11px;border-radius:8px;border:1px solid var(--line);background:#f8f5ee;color:var(--ink);cursor:pointer}
.arg-btn:hover{background:#efe9dc}
.arg-btn.active{border-color:var(--blue);background:var(--blue-soft);color:var(--blue);font-weight:600}
.arg-btn.active .muted{color:#6b88a6}
.resolve-box{border:1px solid var(--line);border-radius:9px;background:#f8f5ee;padding:12px 14px;min-height:110px}
.resolve-box .res-tag{display:inline-block;font-family:var(--mono);font-size:.82rem;font-weight:700;padding:3px 9px;border-radius:6px;margin-bottom:8px}
.res-tag.ok{background:var(--blue-soft);color:var(--blue)}
.res-tag.move{background:var(--green-soft);color:var(--green)}
.res-tag.err{background:var(--accent-soft);color:var(--accent)}
.resolve-box p{margin:0;font-size:.88rem}
.safety-list{display:flex;flex-direction:column;gap:5px}
.safety-row{display:grid;grid-template-columns:1fr auto;gap:8px;align-items:center;border:1px solid var(--line);border-radius:7px;background:#f8f5ee;padding:6px 9px;font-size:.78rem;cursor:pointer}
.safety-row:hover{background:#efe9dc}
.safety-row.active{border-color:var(--accent);background:#fff}
.safety-row code{font-size:.76rem;word-break:break-all}
.safety-note{font-size:.82rem;margin-top:8px;min-height:44px;color:var(--muted)}
.safety-note .badge-inline{font-weight:700;font-size:.72rem;padding:2px 7px;border-radius:4px;margin-right:6px}
.safety-note .ok{background:var(--green-soft);color:var(--green)}
.safety-note .err{background:var(--accent-soft);color:var(--accent)}
footer{border-top:1px solid var(--line);margin-top:60px;padding-top:20px;font-size:.82rem;color:var(--muted)}
@media(max-width:860px){
  .layout{grid-template-columns:1fr}
  aside{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line)}
  nav{display:flex;flex-wrap:wrap;gap:2px}
  nav a{border-left:0;border-bottom:2px solid transparent}
  nav a.active{border-bottom-color:var(--accent)}
  .side-note{display:none}
  .hero{padding-top:30px}
}
.idx-letter{font-weight:800;color:var(--blue);background:var(--blue-soft);border-radius:6px;padding:5px 10px;margin:14px 0 6px;font-size:.9rem;letter-spacing:.04em}
.idx-row{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:3px 8px;border-bottom:1px dotted var(--line);font-size:.86rem;line-height:1.4}
.idx-row:hover{background:#f7f4ec}
.idx-term{color:var(--ink)}
.idx-pages{color:var(--blue);font-size:.8rem;white-space:nowrap;text-decoration:none}
.idx-pages:hover{text-decoration:underline}
</style>
</head>
<body>
<div class="layout">
<aside>
  <div class="brand">C++ Move Semantics</div>
  <div class="brand-sub">Nicolai M. Josuttis · Chapter 1 summary</div>
  <div class="toc-label">Contents</div>
  <nav id="toc">
    <a href="#overview">Overview</a>
    <a href="#motivation">1.1 Motivation</a>
    <a href="#cpp03" class="sub">1.1.1 Before C++11 (C++03)</a>
    <a href="#cpp11" class="sub">1.1.2 Since C++11</a>
    <a href="#implementing">1.2 Implementing move semantics</a>
    <a href="#copyctor" class="sub">1.2.1 Copy constructor</a>
    <a href="#movector" class="sub">1.2.2 Move constructor</a>
    <a href="#fallback">1.3 Copying as a fallback</a>
    <a href="#const">1.4 Move semantics for const</a>
    <a href="#constret" class="sub">1.4.1 const return values</a>
    <a href="#summary">1.5 Summary</a>
    <a href="#demo">Live Demo · step-by-step</a>
    <a href="#realdemo" class="sub">Live Demo · real C++ (g++)</a>
    <a href="#ch2" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 2 · Core Features</a>
    <a href="#ch2-rvalue" class="sub">2.1 Rvalue References</a>
    <a href="#ch2-move" class="sub">2.2 std::move()</a>
    <a href="#ch2-movedfrom" class="sub">2.3 Moved-From Objects</a>
    <a href="#ch2-refs" class="sub">2.4 Reference Overloading</a>
    <a href="#ch2-byval" class="sub">2.5 Passing by Value</a>
    <a href="#ch2-summary" class="sub">2.6 Summary</a>
    <a href="#ch2-lab" class="sub">Live Demo · Overload Lab</a>
    <a href="#ch2-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch3" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 3 · Classes</a>
    <a href="#ch3-ordinary" class="sub">3.1 Ordinary Classes</a>
    <a href="#ch3-impl" class="sub">3.2 Implementing Copy/Move</a>
    <a href="#ch3-rules" class="sub">3.3 Rules (Figure 3.1)</a>
    <a href="#ch3-ruleof" class="sub">3.4 Rule of Five or Three</a>
    <a href="#ch3-summary" class="sub">3.5 Summary</a>
    <a href="#ch3-lab" class="sub">Live Demo · SMF Generator</a>
    <a href="#ch3-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch4" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 4 · Benefit</a>
    <a href="#ch4-avoid" class="sub">4.1 Avoid Objects with Names</a>
    <a href="#ch4-unnecessary" class="sub">4.2 Avoid Unnecessary std::move()</a>
    <a href="#ch4-init" class="sub">4.3 Member Initialization</a>
    <a href="#ch4-hierarchies" class="sub">4.4 Class Hierarchies</a>
    <a href="#ch4-summary" class="sub">4.5 Summary</a>
    <a href="#ch4-lab" class="sub">Live Demo · Init Cost Simulator</a>
    <a href="#ch4-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch5" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 5 · Ref-Qualifiers</a>
    <a href="#ch5-getters" class="sub">5.1 Return Type of Getters</a>
    <a href="#ch5-qualifiers" class="sub">5.2 Overloading on Qualifiers</a>
    <a href="#ch5-when" class="sub">5.3 When to Use Them</a>
    <a href="#ch5-summary" class="sub">5.4 Summary</a>
    <a href="#ch5-lab" class="sub">Live Demo · Dispatch Lab</a>
    <a href="#ch5-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch6" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 6 · Moved-From States</a>
    <a href="#ch6-required" class="sub">6.1 Required &amp; Guaranteed States</a>
    <a href="#ch6-destructible" class="sub">6.2 Destructible &amp; Assignable</a>
    <a href="#ch6-invariants" class="sub">6.3 Broken Invariants</a>
    <a href="#ch6-summary" class="sub">6.4 Summary</a>
    <a href="#ch6-lab" class="sub">Live Demo · Diagnostic Lab</a>
    <a href="#ch6-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch7" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 7 · Move Semantics and noexcept</a>
    <a href="#ch7-move" class="sub">7.1 Move Constructors with/without noexcept</a>
    <a href="#ch7-details" class="sub">7.2 Details of noexcept</a>
    <a href="#ch7-hierarchy" class="sub">7.3 Class Hierarchies</a>
    <a href="#ch7-guide" class="sub">7.4–7.5 Guidelines &amp; Summary</a>
    <a href="#ch7-lab" class="sub">Live Demo · Reallocation Explorer</a>
    <a href="#ch7-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch8" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 8 · Value Categories</a>
    <a href="#ch8-categories" class="sub">8.1 Value Categories</a>
    <a href="#ch8-special" class="sub">8.2 Special Rules</a>
    <a href="#ch8-binding" class="sub">8.3 Binding References</a>
    <a href="#ch8-flow" class="sub">8.4–8.5 Lvalues ↔ Rvalues</a>
    <a href="#ch8-decltype" class="sub">8.6–8.7 decltype &amp; Summary</a>
    <a href="#ch8-lab" class="sub">Live Demo · Category Classifier</a>
    <a href="#ch8-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch9" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 9 · Perfect Forwarding</a>
    <a href="#ch9-motivation" class="sub">9.1 Motivation</a>
    <a href="#ch9-implement" class="sub">9.2 Universal References &amp; std::forward</a>
    <a href="#ch9-diff" class="sub">9.3 Rvalue vs. Universal References</a>
    <a href="#ch9-overload" class="sub">9.4 Overload Resolution &amp; Constructor Trap</a>
    <a href="#ch9-lambda" class="sub">9.5–9.6 Lambdas &amp; Summary</a>
    <a href="#ch9-lab" class="sub">Live Demo · Forwarding Simulator</a>
    <a href="#ch9-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch10" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 10 · Tricky Details of Perfect Forwarding</a>
    <a href="#ch10-nonfwd" class="sub">10.1 Non-Forwarding Universal References</a>
    <a href="#ch10-ordinary" class="sub">10.2 Universal vs. Ordinary &amp;&amp;</a>
    <a href="#ch10-standard" class="sub">10.3 Standard Rules &amp; Deduction</a>
    <a href="#ch10-nasty" class="sub">10.4–10.5 Nasty Details &amp; Summary</a>
    <a href="#ch10-lab" class="sub">Live Demo · Universal vs. Ordinary</a>
    <a href="#ch10-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch11" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 11 · Perfect Passing with auto&amp;&amp;</a>
    <a href="#ch11-default" class="sub">11.1 Default Perfect Passing</a>
    <a href="#ch11-autoref" class="sub">11.2 Universal References with auto&amp;&amp;</a>
    <a href="#ch11-rangefor" class="sub">11.3 Range-for &amp; Proxy Types</a>
    <a href="#ch11-lambdas" class="sub">11.4–11.6 Lambdas &amp; Summary</a>
    <a href="#ch11-lab" class="sub">Live Demo · auto&amp;&amp; Deduction</a>
    <a href="#ch11-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch12" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 12 · Perfect Returning with decltype(auto)</a>
    <a href="#ch12-perfect" class="sub">12.1 Perfect Returning</a>
    <a href="#ch12-decltypeauto" class="sub">12.2 decltype(auto) &amp; Deferred Returning</a>
    <a href="#ch12-summary" class="sub">12.3 Summary</a>
    <a href="#ch12-lab" class="sub">Live Demo · Deduction Explorer</a>
    <a href="#ch12-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch13" style="margin-top:12px;font-weight:700;color:var(--blue)">Part III · Chapter 13 · Move-Only Types</a>
    <a href="#ch13-declaring" class="sub">13.1 Declaring &amp; Using</a>
    <a href="#ch13-summary" class="sub">13.2 Summary</a>
    <a href="#ch13-lab" class="sub">Live Demo · Operation Checker</a>
    <a href="#ch13-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch14" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 14 · Moving Algorithms &amp; Iterators</a>
    <a href="#ch14-algo" class="sub">14.1 Moving Algorithms</a>
    <a href="#ch14-removing" class="sub">14.2 Removing Algorithms</a>
    <a href="#ch14-iterators" class="sub">14.3 Move Iterators</a>
    <a href="#ch14-summary" class="sub">14.4 Summary</a>
    <a href="#ch14-lab" class="sub">Live Demo · Moved-From Effects</a>
    <a href="#ch14-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch15" style="margin-top:12px;font-weight:700;color:var(--blue)">Chapter 15 · Move Semantics in the Std Library</a>
    <a href="#ch15-strings" class="sub">15.1 Strings</a>
    <a href="#ch15-containers" class="sub">15.2 Containers &amp; std::array</a>
    <a href="#ch15-vocab" class="sub">15.3 pair &amp; optional</a>
    <a href="#ch15-smart" class="sub">15.4 Smart Pointers</a>
    <a href="#ch15-streams" class="sub">15.5 IOStreams</a>
    <a href="#ch15-threads" class="sub">15.6 Multithreading</a>
    <a href="#ch15-summary" class="sub">15.7 Summary</a>
    <a href="#ch15-lab" class="sub">Live Demo · Move-Behavior Inspector</a>
    <a href="#ch15-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch16" style="margin-top:12px;font-weight:700;color:var(--blue)">Glossary · Book pp. 233–236</a>
    <a href="#ch16-terms" class="sub">Definitions A–Z</a>
    <a href="#ch16-code" class="sub">Key Concepts in Code</a>
    <a href="#ch16-lab" class="sub">Live Demo · Term Explorer</a>
    <a href="#ch16-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#ch17" style="margin-top:12px;font-weight:700;color:var(--blue)">Index · Book pp. 237–244</a>
    <a href="#ch17-index" class="sub">Complete Index A–Z</a>
    <a href="#ch17-lab" class="sub">Live Demo · Page → Chapter</a>
    <a href="#ch17-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#front" style="margin-top:12px;font-weight:700;color:var(--blue)">Front Matter · pp. xi–xviii</a>
    <a href="#front-preface" class="sub">Preface &amp; Versions</a>
    <a href="#front-about" class="sub">About This Book &amp; Conventions</a>
    <a href="#front-lab" class="sub">Live Demo · Convention Decoder</a>
    <a href="#front-realdemo" class="sub">Live Demo · real C++</a>
    <a href="#gallery" style="margin-top:12px">All __FIGURES_COUNT__ book figures</a>
  </nav>
  <div class="side-note"><strong>Self-contained edition</strong><br>Every prose page of the book: Front Matter, Chapters 1–15, Glossary, and Index. All __FIGURES_COUNT__ original book figures and every code listing are embedded directly in this HTML file — no external assets.</div>
</aside>

<main>
<header class="hero" id="overview">
  <div class="eyebrow">The Complete Book · Front Matter + Chapters 1–15 + Glossary + Index</div>
  <h1>Move Semantics in C++ <span style="color:var(--muted);font-size:.62em">· Complete Book</span></h1>
  <p class="lead">From the motivation for stealing resources, through rvalue references and <code>std::move()</code>, to move semantics in classes, moved-from states, <code>noexcept</code>, value categories, perfect forwarding/passing/returning, move-only types, moving algorithms and iterators, move semantics throughout the C++ standard library, plus the complete glossary, navigable index, and front matter. An illustrated, interactive summary of every prose page of the book (pp. xi–xviii and 3–244).</p>
  <div class="badges">
    <span class="badge"><b>15</b> chapters + front matter + glossary + index</span>
    <span class="badge"><b>__FIGURES_COUNT__</b> original book figures embedded</span>
    <span class="badge"><b>224</b> code listings</span>
    <span class="badge"><b>37</b> live demos (interactive + compiled C++)</span>
    <span class="badge"><b>609</b> navigable index entries</span>
  </div>
  <div class="source">Source: <em>Nicolai M. Josuttis — C++ Move Semantics - The Complete Guide</em>, 1st edition (Leanpub, 2022): Chapter 1 “The Power of Move Semantics” (pp. 3–24), Chapter 2 “Core Features of Move Semantics” (pp. 25–33), Chapter 3 “Move Semantics in Classes” (pp. 35–58), Chapter 4 “How to Benefit From Move Semantics” (pp. 59–78), Chapter 5 “Overloading on Reference Qualifiers” (pp. 79–87), Chapter 6 “Moved-From States” (pp. 89–106), Chapter 7 “Move Semantics and noexcept” (pp. 107–123), Chapter 8 “Value Categories” (pp. 125–137), Chapter 9 “Perfect Forwarding” (pp. 141–152), Chapter 10 “Tricky Details of Perfect Forwarding” (pp. 153–171), Chapter 11 “Perfect Passing with auto&amp;&amp;” (pp. 173–183), Chapter 12 “Perfect Returning with decltype(auto)” (pp. 185–192), Chapter 13 “Move-Only Types” (pp. 195–199), Chapter 14 “Moving Algorithms and Iterators” (pp. 201–210), Preface and “About This Book” (pp. xi–xviii), Chapters 1–15, the Glossary (pp. 233–236), and the Index (pp. 237–244). Figures and code excerpts reproduced for study; all rights reserved by the author.</div>
</header>

<section id="motivation">
<h2>1.1 Motivation for Move Semantics</h2>
<p>To see why move semantics exists, the chapter runs one small program twice: once with a C++03 compiler (only copy semantics) and once with a C++11-or-later compiler (copy <em>and</em> move semantics). The program builds a <code>std::vector&lt;std::string&gt;</code> of three elements in a function and assigns the returned vector to <code>v</code> in <code>main()</code>.</p>
<p>The essential insight: a <strong>string</strong> is essentially a small stack object (size + pointer) that owns a dynamically allocated character buffer on the heap. Copying it means a <em>deep copy</em>: new heap memory plus copying every character. If the source is a temporary that is destroyed on the very next line, that whole allocation and copy is pure waste.</p>
</section>

<section id="cpp03">
<h3>1.1.1 Example with C++03 (Before Move Semantics)</h3>
__CODE_MOTIV03__
<p>Step by step, with the stack and heap states from the book:</p>
<ol>
  <li><code>std::vector&lt;std::string&gt; v;</code> — empty vector on the stack (0 elements, no heap memory).</li>
  <li><code>coll.reserve(3);</code> then <code>std::string s = "data";</code> — <code>coll</code> owns an uninitialized 3-slot heap buffer; <code>s</code> owns a 5-byte buffer (<code>"data\0"</code>). <em>(SSO footnote: short strings may live inside the string object; the book assumes no small-string optimization for clarity.)</em></li>
  <li><code>coll.push_back(s);</code> — standard containers have <strong>value semantics</strong>, so <code>coll[0]</code> gets an independent deep copy of <code>s</code>. Nothing to optimize yet: modifying one must not affect the other.</li>
  <li><code>coll.push_back(s+s);</code> — three wasted sub-steps: (1) create the temporary <code>"datadata"</code>; (2) <em>deep-copy</em> that temporary into <code>coll[1]</code>; (3) destroy the temporary and free its buffer. We allocated memory just to free it immediately.</li>
  <li><code>coll.push_back(s);</code> — a third deep copy in <code>coll[2]</code>. Here <code>s</code> is still needed later, so copying is legitimate.</li>
  <li><code>return coll;</code> — returning by value should copy the entire vector (4 allocations: vector buffer + 3 strings). However, the compiler may apply <strong>NRVO</strong> (named return value optimization) and treat <code>coll</code> directly as the return value. NRVO is explicitly permitted by the standard <em>even if it changes observable side effects</em> (e.g., print statements in copy constructors). Then <code>s</code> is destroyed and frees its buffer.</li>
  <li><code>v = createAndInsert();</code> — the assignment operator deep-copies the whole returned vector (1 vector buffer + 3 string buffers = 4 allocations), and immediately afterwards the temporary is destroyed (4 frees).</li>
</ol>
<div class="callout"><span class="k">Book's tally</span><p>By the end of the statement in <code>main()</code>, memory was allocated <b>ten times</b> and released <b>six times</b>. Six allocations were pure waste caused by (1) inserting a temporary object, (2) inserting an object whose value is no longer needed, and (3) assigning a temporary vector with all its elements.</p></div>
<p>Before C++11, you could dodge the last case with an out-parameter or <code>swap()</code>, but the code gets uglier and there is no workaround for inserting a temporary:</p>
__CODE_WORKAROUNDS__
<h4>Book figures — the C++03 state sequence (pp. 5–10)</h4>
__FIGS_C03__
</section>

<section id="cpp11">
<h3>1.1.2 Example Since C++11 (Using Move Semantics)</h3>
<p>Recompile the program with C++11 or later and make <strong>one small change</strong>: mark the last argument to <code>push_back()</code> with <code>std::move()</code>.</p>
__CODE_MOTIV11__
<p>Everything else stays the same — yet the compiler now knows when an object is about to die and can select a different, optimized implementation:</p>
<ol>
  <li><code>coll.push_back(s);</code> — unchanged: a deep copy, because <code>s</code> is still needed afterwards.</li>
  <li><code>coll.push_back(s+s);</code> — the compiler knows the temporary <code>s+s</code> dies at the end of the full expression, so it calls the <code>push_back(T&amp;&amp;)</code> overload. The new element <strong>steals the memory</strong>: it copies size and pointer, then sets the source's size to 0 and its pointer to <code>nullptr</code>. When the temporary's destructor runs, it frees nothing. <em>Not a technical move, but a semantic move implemented by transferring ownership of memory.</em></li>
  <li><code>coll.push_back(std::move(s));</code> — <code>std::move(s)</code> means <strong>“I no longer need this value here.”</strong> It marks <code>s</code> as movable so the rvalue-reference overload is selected; <code>coll[2]</code> steals <code>s</code>'s buffer. Afterward, <code>s</code> is in a <strong>valid but unspecified state</strong>: still a valid string you may assign to or destroy, but you must not assume its value — it is not guaranteed to be empty or to hold its old value.</li>
  <li><code>return coll;</code> — NRVO may still eliminate the copy; if not, the return value simply steals <code>coll</code>'s members (typically 12 or 24 bytes) because <code>coll</code> is about to die.</li>
  <li><code>v = createAndInsert();</code> — the move assignment operator steals the temporary vector's buffer (and all three strings with it). The temporary is destroyed owning nothing.</li>
</ol>
<div class="callout green"><span class="k">Result</span><p>Same final state, but <b>six allocations and six releases of memory are saved</b>. Returning a vector of strings and assigning it to an existing vector is no longer a performance problem — you can use it as naively as an integral type. In practice, recompiling existing code with move semantics often improves speed by <b>10% to 40%</b>, depending on how naive the original code was.</p></div>
<h4>Book figures — the C++11 state sequence (pp. 12–17)</h4>
__FIGS_C11__
</section>

<section id="implementing">
<h2>1.2 Implementing Move Semantics</h2>
<p>The mechanism is <strong>function overloading</strong>. Before C++11, <code>std::vector&lt;T&gt;</code> had only one way to accept an element:</p>
__CODE_VEC_BEFORE__
<p>Since C++11, there is a second overload taking an <strong>rvalue reference</strong> (<code>&amp;&amp;</code>, non-<code>const</code>). Ordinary references with one <code>&amp;</code> are now called <em>lvalue references</em>:</p>
__CODE_VEC_AFTER__
<div class="table-wrap">
<table>
<tr><th>Overload</th><th>Caller's promise</th><th>Implementation may…</th><th>Selected for</th></tr>
<tr><td><code>push_back(const T&amp;)</code></td><td>“I still need the value.”</td><td>only read / deep-copy the argument</td><td>named lvalues, <code>const</code> objects</td></tr>
<tr><td><code>push_back(T&amp;&amp;)</code></td><td>“I no longer need the value.”</td><td>modify the argument and “steal” its value, leaving it valid</td><td>temporaries, <code>std::move(x)</code></td></tr>
</table>
</div>
<p>A vector does not know how to copy or move its elements — it delegates to the element type after ensuring enough memory. Hence we need to look at the string's copy and move constructors.</p>
</section>

<section id="copyctor">
<h3>1.2.1 Using the Copy Constructor</h3>
<p><code>push_back(const T&amp;)</code> invokes the element's copy constructor. In a naive string implementation:</p>
__CODE_COPY_CTOR__
__CODE_COPY_USE__
<p>The constructor copies <code>len</code>, allocates a <em>new</em> character array of size <code>len+1</code>, and copies every character. Both objects own independent memory, so changing one does not affect the other.</p>
__FIGS_STR_COPY__
</section>

<section id="movector">
<h3>1.2.2 Using the Move Constructor</h3>
<p><code>push_back(T&amp;&amp;)</code> invokes a new constructor declared with a non-<code>const</code> rvalue reference:</p>
__CODE_MOVE_CTOR__
__CODE_MOVE_USE__
<p>It copies <code>len</code> and <code>data</code> (a shallow copy of the pointer — the new string takes ownership), then resets the source to <code>nullptr</code> / <code>len = 0</code> so the source's destructor will not free the transferred memory. The source stays a consistent, empty-looking string. This is the book's implementation choice; the standard only guarantees <em>valid but unspecified</em>.</p>
__FIGS_STR_MOVE__
</section>

<section id="fallback">
<h2>1.3 Copying as a Fallback</h2>
<p>Move semantics is purely an <em>optimization opportunity</em>, never a requirement. If a function has no rvalue-reference overload, the ordinary <code>const T&amp;</code> overload handles temporaries and <code>std::move()</code> objects by copying:</p>
__CODE_MYVECTOR__
__CODE_FALLBACK_STR__
<p>This is crucial for generic code: you can always mark an object with <code>std::move()</code> when you no longer need its value, even if the target has no move support. Reasons no optimization exists include: the class predates C++11, or there is nothing to optimize. Even fundamental types can be marked movable — the plain value copy simply happens:</p>
__CODE_FALLBACK_INT__
</section>

<section id="const">
<h2>1.4 Move Semantics for <code>const</code> Objects</h2>
<p>Stealing a value requires <em>modifying</em> the source (to prevent a double free). A <code>const</code> object cannot be modified, so it cannot be moved. Given the two <code>push_back()</code> overloads, a <code>const std::string</code> binds only to <code>push_back(const T&amp;)</code>:</p>
__CODE_CONST_MOVE__
<p>Calling <code>std::move()</code> on a <code>const</code> object produces a <code>const T&amp;&amp;</code>, which cannot bind to <code>T&amp;&amp;</code>, so it <strong>essentially has no effect</strong>. A dedicated <code>const T&amp;&amp;</code> overload would make no semantic sense — the <code>const T&amp;</code> fallback already handles it.</p>
<h3 id="constret">1.4.1 <code>const</code> Return Values</h3>
<p>A <code>const</code> return value cannot be moved either, so old style guides recommending <code>const</code> by-value returns became counterproductive in C++11:</p>
__CODE_CONST_RET__
<div class="callout blue"><span class="k">Rule of thumb</span><p>When returning by value, do <b>not</b> make the whole return type <code>const</code>. Use <code>const</code> only for parts of the type (e.g., the object a returned reference or pointer refers to).</p></div>
</section>

<section id="summary">
<h2>1.5 Summary</h2>
<div class="callout green"><span class="k">Chapter 1 takeaways</span><ol style="margin:0;padding-left:20px">
  <li>Move semantics optimizes copying objects whose values are no longer needed — implicitly for unnamed temporaries and local return values, explicitly with <code>std::move()</code>.</li>
  <li><code>std::move()</code> means <em>“I no longer need this value here”</em>. It only <b>marks</b> the object as movable; it does not move anything and does not destroy the object (its destructor still runs).</li>
  <li>Declaring a parameter as a non-<code>const</code> rvalue reference (<code>std::string&amp;&amp;</code>) defines an interface where the caller claims the value is no longer needed. The implementer may steal/modify it, but must leave a <b>valid</b> object.</li>
  <li>Moved-from objects of the C++ standard library are still valid, but their value is unspecified.</li>
  <li>Copy semantics is the fallback for move semantics: with no <code>&amp;&amp;</code> overload, the <code>const T&amp;</code> overload is used even if <code>std::move()</code> was written.</li>
  <li><code>std::move()</code> on a <code>const</code> object usually has no effect.</li>
  <li>Do not return by value with a top-level <code>const</code> — it disables move semantics.</li>
</ol></div>
<div class="table-wrap">
<table>
<tr><th>Expression</th><th>Marks movable?</th><th>What happens with <code>vector&lt;string&gt;::push_back</code></th></tr>
<tr><td><code>coll.push_back(s)</code></td><td>No</td><td><code>const T&amp;</code> → deep copy</td></tr>
<tr><td><code>coll.push_back(s+s)</code></td><td>Yes (temporary)</td><td><code>T&amp;&amp;</code> → steal buffer</td></tr>
<tr><td><code>coll.push_back(std::move(s))</code></td><td>Yes</td><td><code>T&amp;&amp;</code> → steal buffer; <code>s</code> valid but unspecified</td></tr>
<tr><td><code>coll.push_back(std::move(cs))</code> (<code>cs</code> is <code>const</code>)</td><td>No</td><td><code>const T&amp;</code> → deep copy</td></tr>
<tr><td><code>coll.push_back(std::move(x))</code> (<code>int</code>)</td><td>Yes, but no effect</td><td>plain value copy</td></tr>
</table>
</div>
</section>

<section id="demo">
<h2>Live Demo · Step-by-Step Ownership Simulator</h2>
<p>Switch between <b>C++03</b> and <b>C++11+</b> and step through the book's example. Watch the heap-buffer ownership ledger, the allocation counters, and the matching original book diagram change at every statement.</p>
<div class="demo-shell">
  <div class="demo-top">
    <div class="seg" id="mode-switch">
      <button type="button" data-mode="c03" class="active">C++03 — copy only</button>
      <button type="button" data-mode="c11">C++11+ — move enabled</button>
    </div>
    <div class="status" id="demo-subtitle">NRVO assumed · book example, pp. 3–17</div>
  </div>
  <div class="demo-grid">
    <div>
      <div class="step-code" id="step-code"></div>
      <div class="step-text" id="step-text"></div>
      <div class="step-controls">
        <button class="btn" id="prev" type="button">← Prev</button>
        <button class="btn primary" id="next" type="button">Next →</button>
        <button class="btn" id="play" type="button">▶ Auto-play</button>
        <button class="btn" id="reset" type="button">Reset</button>
        <span class="step-progress" id="progress"></span>
      </div>
      <div class="savings" id="savings"></div>
    </div>
    <div>
      <div class="counters">
        <div class="counter hi"><span class="n" id="c-alloc">0</span><span class="l">Heap allocations</span></div>
        <div class="counter"><span class="n" id="c-free">0</span><span class="l">Heap frees</span></div>
        <div class="counter"><span class="n" id="c-copy">0</span><span class="l">String deep copies</span></div>
        <div class="counter ok"><span class="n" id="c-move">0</span><span class="l">Moves (string / vector)</span></div>
      </div>
      <div class="buffers"><div class="lbl">Live heap buffers &amp; their current owner</div><div id="buffers"></div></div>
      <div class="demo-fig" id="demo-fig"></div>
    </div>
  </div>
</div>
</section>

<section id="realdemo">
<h2>Live Demo · Real Compiled C++ (<code>g++</code>)</h2>
<p>This really compiles and executes <a href="/demo.cpp" target="_blank" rel="noopener"><code>demo.cpp</code></a> — an instrumented version of the book's <code>motiv03.cpp</code> / <code>motiv11.cpp</code> — in four configurations. Global <code>operator new</code>/<code>delete</code> count every heap allocation and free, and the string class counts its own copies and moves. The same source file produces different behavior under <code>-std=c++03</code> vs <code>-std=c++17</code>.</p>
<div class="demo-shell">
  <div class="run-bar">
    <button class="btn primary" id="run-real" type="button">▶ Compile &amp; run on server now</button>
    <span class="status" id="run-status">Showing verified output from this workspace; click to re-run live.</span>
  </div>
  <div class="bars" id="bars"></div>
  <div class="tabs" id="real-tabs"></div>
  <div class="real-cmd" id="real-cmd"></div>
  <pre class="real-out" id="real-out"></pre>
</div>
<p style="font-size:.86rem;color:var(--muted)">Note: the instrumented demo also counts the final destruction of <code>v</code> at the end of <code>main()</code>, so its absolute totals (11 → 5) differ slightly from the book's mid-program tally (10 → 4); the <strong>savings of 6 allocations and 6 frees</strong> match exactly. Disabling NRVO with <code>-fno-elide-constructors</code> shows why move semantics matters even for returning by value: C++03 jumps to 17 allocations while C++11+ stays at 5.</p>
</section>

__CHAPTER2__

__CHAPTER3__

__CHAPTER4__

__CHAPTER5__

__CHAPTER6__

__CHAPTER7__

__CHAPTER8__

__CHAPTER9__

__CHAPTER10__

__CHAPTER11__

__CHAPTER12__

__CHAPTER13__

__CHAPTER14__

__CHAPTER15__

__CHAPTER16__

__CHAPTER17__

__CHAPTER18__

<section id="gallery">
<h2>All __FIGURES_COUNT__ Original Book Figures</h2>
<p>Every figure from Chapters 1, 3, 4, 6, 7 and 8 — 21 stack/heap and string copy/move diagrams (Ch. 1), Figure 3.1 (special member function rules), 7 member-initialization diagrams (Ch. 4), Figure 6.1 (moved-from objects in <code>swap()</code>), 6 vector-reallocation diagrams (Ch. 7), and Figures 8.1–8.2 (value categories since C++11/C++17) — embedded directly in this file. Click any image to enlarge. <em>Chapters 2, 5 and 9–15 contain no figures in the book; their visual material is the code listings, deduction tables, and interactive labs above.</em></p>
<div class="gallery">
__GALLERY__
</div>
</section>

<footer>
Illustrated chapter summary created from <em>Nicolai M. Josuttis — C++ Move Semantics - The Complete Guide</em> (1st ed., 2022), Chapters 1–6: “The Power of Move Semantics”, “Core Features of Move Semantics”, “Move Semantics in Classes”, “How to Benefit From Move Semantics”, “Overloading on Reference Qualifiers”, “Moved-From States”, “Move Semantics and noexcept”, “Value Categories”, “Perfect Forwarding”, “Tricky Details of Perfect Forwarding”, and “Perfect Passing with auto&amp;&amp;”, “Perfect Returning with decltype(auto)”, “Move-Only Types”, “Moving Algorithms and Iterators”, “Move Semantics in Types of the C++ Standard Library”, the Glossary, the Index, and the Preface / “About This Book” (pp. xi–xviii, 3–244). Figures, code excerpts and the chapters' claims belong to the author; this page is an educational summary.
</footer>
</main>
</div>

<div class="lightbox" id="lightbox"><img id="lb-img" alt="Enlarged book figure"><div class="lb-cap" id="lb-cap"></div></div>

<script>
const DEMO = __DEMO_DATA__;
const FIXTURE = __FIXTURE__;
const $ = id => document.getElementById(id);
/* All 21 original book figures are embedded once above as data URIs. */
document.querySelectorAll('img[data-fig]').forEach(img => {
  if (DEMO.figures[img.dataset.fig]) img.src = DEMO.figures[img.dataset.fig];
});

/* ---------------- interactive step simulator ---------------- */
let mode = 'c03', idx = 0, timer = null;
function renderStep(){
  const steps = DEMO[mode];
  const s = steps[idx];
  let a=0,f=0,c=0,m=0,vm=0;
  for(let i=0;i<=idx;i++){
    a+=steps[i].d.alloc; f+=steps[i].d.free; c+=steps[i].d.copy;
    m+=steps[i].d.move; vm+=steps[i].d.vmove;
  }
  $('step-code').innerHTML = s.code;
  $('step-text').innerHTML = '<p>'+s.text+'</p>';
  $('c-alloc').textContent = a;
  $('c-free').textContent = f;
  $('c-copy').textContent = c;
  $('c-move').textContent = m + ' / ' + vm;
  $('progress').textContent = 'Step '+(idx+1)+' / '+steps.length;
  $('buffers').innerHTML = s.buffers.length
    ? s.buffers.map((b,i)=>'<span class="buf'+(b.includes('coll[1]')||b.includes('coll[2]')||b.includes('v[')?' stolen':'')+'">'+b+'</span>').join('')
    : '<span class="buf">no live heap buffers</span>';
  const fig = DEMO.figures[s.fig];
  $('demo-fig').innerHTML = '<figure class="book-figure"><button class="fig-zoom" type="button" data-zoom="'+s.fig+'"><img src="'+fig+'" alt="Book figure"></button><figcaption><span class="fig-tag">Matching book diagram</span>'+s.fig.toUpperCase().replace('_',' · ')+'</figcaption></figure>';
  $('savings').innerHTML = idx===steps.length-1
    ? (mode==='c11'
       ? '<span>Saved vs C++03: 6 heap allocations</span><span>6 heap frees avoided</span><span>1 string copy → 2 moves + 1 vector move</span>'
       : '<span>C++03 baseline: 10 allocations / 6 frees</span><span>Switch to C++11+ to compare →</span>')
    : '';
}
function stopPlay(){ if(timer){clearInterval(timer);timer=null;} $('play').textContent='▶ Auto-play'; }
function setMode(m){ stopPlay(); mode=m; idx=0;
  document.querySelectorAll('#mode-switch button').forEach(b=>b.classList.toggle('active', b.dataset.mode===m));
  renderStep();
}
document.querySelectorAll('#mode-switch button').forEach(b=>b.onclick=()=>setMode(b.dataset.mode));
$('next').onclick=()=>{stopPlay(); idx=Math.min(idx+1, DEMO[mode].length-1); renderStep();};
$('prev').onclick=()=>{stopPlay(); idx=Math.max(idx-1,0); renderStep();};
$('reset').onclick=()=>{stopPlay(); idx=0; renderStep();};
$('play').onclick=()=>{
  if(timer){stopPlay();return;}
  if(idx===DEMO[mode].length-1) idx=0;
  $('play').textContent='⏸ Pause';
  timer=setInterval(()=>{
    if(idx>=DEMO[mode].length-1){stopPlay();return;}
    idx++; renderStep();
  },1700);
};
document.addEventListener('keydown', e=>{
  if($('lightbox').classList.contains('open')){ if(e.key==='Escape') closeLightbox(); return; }
  if(e.target.tagName==='INPUT') return;
  if(e.key==='ArrowRight') $('next').click();
  if(e.key==='ArrowLeft') $('prev').click();
});
renderStep();

/* ---------------- real compiled C++ demo ---------------- */
let realResults = FIXTURE, activeTab = 'cpp03';
function parseAlloc(text){
  const m = text.match(/heap allocations\s*:\s*(\d+)/);
  return m ? +m[1] : 0;
}
function renderReal(){
  const bars = $('bars');
  bars.innerHTML = realResults.map(r=>{
    const n = parseAlloc(r.output);
    const isMove = r.key.includes('11');
    return '<div class="bar-row"><div>'+r.label+'</div>'+
           '<div class="bar-track"><div class="bar-fill'+(isMove?' move':'')+'" style="width:'+(n/17*100)+'%"></div></div>'+
           '<strong style="text-align:right">'+n+'</strong></div>';
  }).join('');
  $('real-tabs').innerHTML = realResults.map(r=>
    '<button type="button" class="tab'+(r.key===activeTab?' active':'')+'" data-tab="'+r.key+'">'+r.label+'</button>').join('');
  document.querySelectorAll('#real-tabs .tab').forEach(b=>b.onclick=()=>{activeTab=b.dataset.tab;renderReal();});
  const r = realResults.find(x=>x.key===activeTab) || realResults[0];
  $('real-cmd').textContent = '$ '+(r.cmd||'');
  $('real-out').textContent = r.output || 'No output';
}
renderReal();
$('run-real').onclick = async () => {
  $('run-status').textContent = 'Compiling and running 4 C++ variants…';
  $('run-status').className = 'status';
  try{
    const res = await fetch('/api/run', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    realResults = data.results;
    $('run-status').textContent = 'Live run complete — ' + realResults.length + ' compiled configurations executed by g++.';
    $('run-status').className = 'status ok';
    renderReal();
  }catch(err){
    $('run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output. Run "python3 server.py" for live compilation.';
  }
};

/* ---------------- copy buttons ---------------- */
document.addEventListener('click', e=>{
  const btn = e.target.closest('[data-copy]');
  if(!btn) return;
  const code = btn.closest('.code-card').querySelector('pre code').innerText;
  navigator.clipboard?.writeText(code).then(()=>{
    btn.textContent='Copied!'; setTimeout(()=>btn.textContent='Copy',1400);
  });
});

/* ---------------- figure lightbox ---------------- */
function closeLightbox(){ $('lightbox').classList.remove('open'); }
document.addEventListener('click', e=>{
  const z = e.target.closest('[data-zoom]');
  if(z){
    const key = z.dataset.zoom;
    $('lb-img').src = DEMO.figures[key];
    $('lb-cap').textContent = z.closest('figure')?.querySelector('figcaption')?.textContent || '';
    $('lightbox').classList.add('open');
    return;
  }
  if(e.target.id==='lightbox') closeLightbox();
});

/* ---------------- TOC highlight ---------------- */
const links = [...document.querySelectorAll('#toc a')];
const obs = new IntersectionObserver(entries=>{
  entries.forEach(en=>{
    if(en.isIntersecting){
      links.forEach(l=>l.classList.toggle('active', l.getAttribute('href')==='#'+en.target.id));
    }
  });
},{rootMargin:'-15% 0px -75% 0px'});
document.querySelectorAll('main section, main header').forEach(s=>{if(s.id) obs.observe(s);});

/* ---------------- Chapter 2: overload resolution lab ---------------- */
const CH2_ARGS = __CH2_ARGS__;
const CH2_PRESETS = __CH2_PRESETS__;
const CH2_SAFETY = __CH2_SAFETY__;
const CH2_FIXTURE = __CH2_FIXTURE__;
let ch2Preset = 'foo1', ch2Arg = 'ms', ch2Safety = 2;

$('ch2-presets').innerHTML = Object.keys(CH2_PRESETS).map(k =>
  '<button type="button" data-preset="'+k+'">'+k+'</button>').join('');
$('ch2-args').innerHTML = Object.keys(CH2_ARGS).map(k =>
  '<button type="button" class="arg-btn" data-arg="'+k+'">'+CH2_ARGS[k]+'</button>').join('');
$('ch2-safety').innerHTML = CH2_SAFETY.map((s,i) =>
  '<div class="safety-row" data-safe="'+i+'"><code>'+s[0]+'</code><span class="badge-inline '+(s[2]==='ok'?'ok':'err')+'">'+s[1]+'</span></div>').join('') +
  '<div class="safety-note" id="ch2-safety-note"></div>';

function renderCh2Lab(){
  const p = CH2_PRESETS[ch2Preset], res = p.out[ch2Arg];
  $('ch2-sig').textContent = p.sig;
  $('ch2-lab-ref').textContent = p.ref;
  document.querySelectorAll('#ch2-presets button').forEach(b=>b.classList.toggle('active',b.dataset.preset===ch2Preset));
  document.querySelectorAll('#ch2-args .arg-btn').forEach(b=>b.classList.toggle('active',b.dataset.arg===ch2Arg));
  $('ch2-resolve').innerHTML = '<span class="res-tag '+res[1]+'">'+res[0]+'</span><p>'+res[2]+'</p>';
  const s = CH2_SAFETY[ch2Safety];
  document.querySelectorAll('#ch2-safety .safety-row').forEach(r=>r.classList.toggle('active',+r.dataset.safe===ch2Safety));
  $('ch2-safety-note').innerHTML = '<span class="badge-inline '+s[2]+'">'+s[1]+'</span>'+s[3];
}
document.querySelectorAll('#ch2-presets button').forEach(b=>b.onclick=()=>{ch2Preset=b.dataset.preset;renderCh2Lab();});
document.querySelectorAll('#ch2-args .arg-btn').forEach(b=>b.onclick=()=>{ch2Arg=b.dataset.arg;renderCh2Lab();});
document.querySelectorAll('#ch2-safety .safety-row').forEach(r=>r.onclick=()=>{ch2Safety=+r.dataset.safe;renderCh2Lab();});
renderCh2Lab();

/* ---------------- Chapter 2: real compiled C++ demo ---------------- */
let ch2Data = CH2_FIXTURE, ch2Tab = 'ch2_run';
function renderCh2Real(){
  const items = [ch2Data.program].concat(ch2Data.errors);
  $('ch2-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch2Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch2_run' ? 'demo_ch2.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch2-tabs .tab').forEach(b=>b.onclick=()=>{ch2Tab=b.dataset.tab;renderCh2Real();});
  const r = items.find(x=>x.key===ch2Tab) || items[0];
  $('ch2-cmd').textContent = '$ '+(r.cmd||'');
  $('ch2-out').textContent = r.output || 'No output';
}
renderCh2Real();
$('ch2-run').onclick = async () => {
  $('ch2-run-status').textContent = 'Compiling and running Chapter 2 demos…';
  $('ch2-run-status').className = 'status';
  try{
    const res = await fetch('/api/run2', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch2Data = data.ch2;
    $('ch2-run-status').textContent = 'Live run complete — program executed and 3 invalid bindings rejected by g++.';
    $('ch2-run-status').className = 'status ok';
    renderCh2Real();
  }catch(err){
    $('ch2-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 3: special member function generator ---------------- */
const CH3_MATRIX = __CH3_MATRIX__;
const CH3_MEMBERS = __CH3_MEMBERS__;
const CH3_FIXTURE = __CH3_FIXTURE__;
const CH3_COLS = ['default constructor','copy constructor','copy assignment','move constructor','move assignment','destructor'];
const CH3_CELL = {
  D:  ['defaulted', 'ok'],
  U:  ['user declared', 'decl'],
  X:  ['undeclared', 'err'],
  F:  ['undeclared (fallback: copy)', 'fallback'],
  N:  ['undeclared (fallback disabled)', 'err'],
  DL: ['deleted', 'err'],
};
let ch3Row = 0, ch3MemberOn = CH3_MEMBERS.map(() => true);

$('ch3-rows').innerHTML = CH3_MATRIX.map((r,i) =>
  '<button type="button" data-row="'+i+'">'+r.row+'</button>').join('');
$('ch3-members').innerHTML = CH3_MEMBERS.map((m,i) =>
  '<button type="button" class="arg-btn" data-member="'+i+'">'+m[1]+'<br><span class="muted">'+m[0]+'</span></button>').join('');

function renderCh3Lab(){
  const r = CH3_MATRIX[ch3Row];
  document.querySelectorAll('#ch3-rows button').forEach(b=>b.classList.toggle('active',+b.dataset.row===ch3Row));
  $('ch3-row-code').textContent = r.code;
  $('ch3-gen-table').innerHTML =
    '<tr><th>user declaration of</th>'+CH3_COLS.map(c=>'<th>'+c+'</th>').join('')+'</tr>'+
    '<tr><td><strong>'+r.row+'</strong></td>'+
    r.cells.map(c=>{
      const info = CH3_CELL[c];
      return '<td><span class="tag '+info[1]+'">'+info[0]+'</span></td>';
    }).join('')+'</tr>';
  $('ch3-row-note').innerHTML = '<span class="res-tag ok">Figure 3.1</span><p>'+r.note+'</p>';

  document.querySelectorAll('#ch3-members .arg-btn').forEach((b,i)=>b.classList.toggle('active',ch3MemberOn[i]));
  const chosen = CH3_MEMBERS.filter((_,i)=>ch3MemberOn[i]);
  const lines = chosen.map(m => '  ' + m[0] + '{' + (m[2].startsWith('move') ? 'std::move(obj.'+m[0]+')' : 'obj.'+m[0]) + '}');
  $('ch3-member-code').textContent = 'Invoice(Invoice&& obj)\n : ' + (lines.length ? lines.join(',\n   ') : '// no members selected') + ' {}';
  const notes = chosen.map(m => '<li><code>'+m[0]+'</code> ('+m[1]+'): <b>'+m[2]+'</b> — '+m[3]+'</li>').join('');
  $('ch3-member-note').innerHTML = '<span class="res-tag ok">Generated move ctor</span><p style="margin-bottom:8px">Member-by-member decision (§3.3.7):</p><ul style="margin:0;padding-left:20px;font-size:.86rem">'+(notes||'<li>Select at least one member.</li>')+'</ul>';
}
document.querySelectorAll('#ch3-rows button').forEach(b=>b.onclick=()=>{ch3Row=+b.dataset.row;renderCh3Lab();});
document.querySelectorAll('#ch3-members .arg-btn').forEach(b=>b.onclick=()=>{
  const i=+b.dataset.member; ch3MemberOn[i]=!ch3MemberOn[i]; renderCh3Lab();
});
renderCh3Lab();

/* ---------------- Chapter 3: real compiled C++ demo ---------------- */
let ch3Data = CH3_FIXTURE, ch3Tab = 'ch3_run';
function renderCh3Real(){
  const items = [ch3Data.program].concat(ch3Data.errors);
  $('ch3-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch3Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch3_run' ? 'demo_ch3.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch3-tabs .tab').forEach(b=>b.onclick=()=>{ch3Tab=b.dataset.tab;renderCh3Real();});
  const r = items.find(x=>x.key===ch3Tab) || items[0];
  $('ch3-cmd').textContent = '$ '+(r.cmd||'');
  $('ch3-out').textContent = r.output || 'No output';
}
renderCh3Real();
$('ch3-run').onclick = async () => {
  $('ch3-run-status').textContent = 'Compiling and running Chapter 3 demos…';
  $('ch3-run-status').className = 'status';
  try{
    const res = await fetch('/api/run3', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch3Data = data.ch3;
    $('ch3-run-status').textContent = 'Live run complete — program executed and 2 invalid operations rejected by g++.';
    $('ch3-run-status').className = 'status ok';
    renderCh3Real();
  }catch(err){
    $('ch3-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 4: member-initialization cost lab ---------------- */
const CH4_STRATEGIES = __CH4_STRATEGIES__;
const CH4_ARG_KINDS = __CH4_ARG_KINDS__;
const CH4_OUTCOMES = __CH4_OUTCOMES__;
const CH4_FIXTURE = __CH4_FIXTURE__;
let ch4Strat = 'classic', ch4Arg = 'literals';

$('ch4-strategies').innerHTML = Object.keys(CH4_STRATEGIES).map(k =>
  '<button type="button" data-strat="'+k+'">'+CH4_STRATEGIES[k]+'</button>').join('');
$('ch4-args').innerHTML = Object.keys(CH4_ARG_KINDS).map(k =>
  '<button type="button" class="arg-btn" data-arg="'+k+'">'+k+'</button>').join('');

function renderCh4Lab(){
  const o = CH4_OUTCOMES[ch4Strat][ch4Arg];
  document.querySelectorAll('#ch4-strategies button').forEach(b=>b.classList.toggle('active',b.dataset.strat===ch4Strat));
  document.querySelectorAll('#ch4-args .arg-btn').forEach(b=>b.classList.toggle('active',b.dataset.arg===ch4Arg));
  $('ch4-arg-code').textContent = CH4_ARG_KINDS[ch4Arg];
  $('ch4-c-alloc').textContent = o[1];
  $('ch4-c-copy').textContent = o[2];
  $('ch4-c-move').textContent = o[3];
  $('ch4-c-status').textContent = o[0]==='err' ? 'ERROR' : 'OK';
  $('ch4-c-status').parentElement.classList.toggle('hi', o[0]==='err');
  $('ch4-explain').innerHTML = '<span class="res-tag '+(o[0]==='err'?'err':'ok')+'">'+CH4_STRATEGIES[ch4Strat]+'</span><p>'+o[4]+'</p>';
}
document.querySelectorAll('#ch4-strategies button').forEach(b=>b.onclick=()=>{ch4Strat=b.dataset.strat;renderCh4Lab();});
document.querySelectorAll('#ch4-args .arg-btn').forEach(b=>b.onclick=()=>{ch4Arg=b.dataset.arg;renderCh4Lab();});
renderCh4Lab();

/* ---------------- Chapter 4: real compiled C++ demo ---------------- */
let ch4Data = CH4_FIXTURE, ch4Tab = 'ch4_run';
function renderCh4Real(){
  const items = [ch4Data.program].concat(ch4Data.errors);
  $('ch4-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch4Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch4_run' ? 'demo_ch4.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch4-tabs .tab').forEach(b=>b.onclick=()=>{ch4Tab=b.dataset.tab;renderCh4Real();});
  const r = items.find(x=>x.key===ch4Tab) || items[0];
  $('ch4-cmd').textContent = '$ '+(r.cmd||'');
  $('ch4-out').textContent = r.output || 'No output';
}
renderCh4Real();
$('ch4-run').onclick = async () => {
  $('ch4-run-status').textContent = 'Compiling and running Chapter 4 demos…';
  $('ch4-run-status').className = 'status';
  try{
    const res = await fetch('/api/run4', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch4Data = data.ch4;
    $('ch4-run-status').textContent = 'Live run complete — measurements executed and 3 invalid bindings rejected by g++.';
    $('ch4-run-status').className = 'status ok';
    renderCh4Real();
  }catch(err){
    $('ch4-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 5: reference-qualifier dispatch lab ---------------- */
const CH5_OBJECTS = __CH5_OBJECTS__;
const CH5_PRESETS = __CH5_PRESETS__;
const CH5_SAFETY = __CH5_SAFETY__;
const CH5_FIXTURE = __CH5_FIXTURE__;
let ch5Preset = 'getter', ch5Obj = 'x', ch5Safety = 2;

$('ch5-presets').innerHTML = Object.keys(CH5_PRESETS).map(k =>
  '<button type="button" data-preset="'+k+'">'+k+'</button>').join('');
$('ch5-objects').innerHTML = Object.keys(CH5_OBJECTS).map(k =>
  '<button type="button" class="arg-btn" data-obj="'+k+'">'+CH5_OBJECTS[k]+'</button>').join('');
$('ch5-safety').innerHTML = CH5_SAFETY.map((s,i) =>
  '<div class="safety-row" data-safe="'+i+'"><code>'+s[0]+'</code><span class="badge-inline '+(s[2]==='ok'?'ok':'err')+'">'+s[1]+'</span></div>').join('');

function renderCh5Lab(){
  const p = CH5_PRESETS[ch5Preset], res = p.out[ch5Obj];
  $('ch5-sig').textContent = p.sig;
  $('ch5-lab-ref').textContent = p.ref;
  document.querySelectorAll('#ch5-presets button').forEach(b=>b.classList.toggle('active',b.dataset.preset===ch5Preset));
  document.querySelectorAll('#ch5-objects .arg-btn').forEach(b=>b.classList.toggle('active',b.dataset.obj===ch5Obj));
  $('ch5-resolve').innerHTML = '<span class="res-tag '+res[1]+'">'+res[0]+'</span><p>'+res[2]+'</p>';
  const s = CH5_SAFETY[ch5Safety];
  document.querySelectorAll('#ch5-safety .safety-row').forEach(r=>r.classList.toggle('active',+r.dataset.safe===ch5Safety));
  $('ch5-safety-note').innerHTML = '<span class="badge-inline '+s[2]+'">'+s[1]+'</span>'+s[3];
}
document.querySelectorAll('#ch5-presets button').forEach(b=>b.onclick=()=>{ch5Preset=b.dataset.preset;renderCh5Lab();});
document.querySelectorAll('#ch5-objects .arg-btn').forEach(b=>b.onclick=()=>{ch5Obj=b.dataset.obj;renderCh5Lab();});
document.querySelectorAll('#ch5-safety .safety-row').forEach(r=>r.onclick=()=>{ch5Safety=+r.dataset.safe;renderCh5Lab();});
renderCh5Lab();

/* ---------------- Chapter 5: real compiled C++ demo ---------------- */
let ch5Data = CH5_FIXTURE, ch5Tab = 'ch5_run';
function renderCh5Real(){
  const items = [ch5Data.program].concat(ch5Data.errors);
  $('ch5-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch5Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch5_run' ? 'demo_ch5.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch5-tabs .tab').forEach(b=>b.onclick=()=>{ch5Tab=b.dataset.tab;renderCh5Real();});
  const r = items.find(x=>x.key===ch5Tab) || items[0];
  $('ch5-cmd').textContent = '$ '+(r.cmd||'');
  $('ch5-out').textContent = r.output || 'No output';
}
renderCh5Real();
$('ch5-run').onclick = async () => {
  $('ch5-run-status').textContent = 'Compiling and running Chapter 5 demos…';
  $('ch5-run-status').className = 'status';
  try{
    const res = await fetch('/api/run5', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch5Data = data.ch5;
    $('ch5-run-status').textContent = 'Live run complete — program executed and 2 invalid cases rejected by g++.';
    $('ch5-run-status').className = 'status ok';
    renderCh5Real();
  }catch(err){
    $('ch5-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 6: moved-from diagnostic lab ---------------- */
const CH6_CLASSES = __CH6_CLASSES__;
const CH6_OPS = __CH6_OPS__;
const CH6_DIAG = __CH6_DIAG__;
const CH6_FIX_OPTIONS = __CH6_FIX_OPTIONS__;
const CH6_FIXTURE = __CH6_FIXTURE__;
let ch6Class = 'intstring', ch6Op = 'print / getter', ch6Fix = 0;

$('ch6-classes').innerHTML = Object.keys(CH6_CLASSES).map(k =>
  '<button type="button" class="arg-btn" data-cls="'+k+'">'+CH6_CLASSES[k]+'</button>').join('');
$('ch6-ops').innerHTML = CH6_OPS.map(op =>
  '<button type="button" data-op="'+op+'">'+op+'</button>').join('');
$('ch6-fixes').innerHTML = CH6_FIX_OPTIONS.map((f,i) =>
  '<div class="safety-row" data-fix="'+i+'"><code>'+f[0]+'</code></div>').join('');

function renderCh6Lab(){
  const d = CH6_DIAG[ch6Class][ch6Op];
  document.querySelectorAll('#ch6-classes .arg-btn').forEach(b=>b.classList.toggle('active',b.dataset.cls===ch6Class));
  document.querySelectorAll('#ch6-ops button').forEach(b=>b.classList.toggle('active',b.dataset.op===ch6Op));
  $('ch6-diag').innerHTML = '<span class="res-tag '+d[0]+'">'+d[1]+'</span><p>'+d[2]+'</p>';
  document.querySelectorAll('#ch6-fixes .safety-row').forEach(r=>r.classList.toggle('active',+r.dataset.fix===ch6Fix));
  $('ch6-fix-note').innerHTML = '<code>'+CH6_FIX_OPTIONS[ch6Fix][0]+':</code> '+CH6_FIX_OPTIONS[ch6Fix][1];
}
document.querySelectorAll('#ch6-classes .arg-btn').forEach(b=>b.onclick=()=>{ch6Class=b.dataset.cls;renderCh6Lab();});
document.querySelectorAll('#ch6-ops button').forEach(b=>b.onclick=()=>{ch6Op=b.dataset.op;renderCh6Lab();});
document.querySelectorAll('#ch6-fixes .safety-row').forEach(r=>r.onclick=()=>{ch6Fix=+r.dataset.fix;renderCh6Lab();});
renderCh6Lab();

/* ---------------- Chapter 6: real compiled C++ demo ---------------- */
let ch6Data = CH6_FIXTURE, ch6Tab = 'ch6_run';
function renderCh6Real(){
  const items = [ch6Data.program].concat(ch6Data.errors);
  $('ch6-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch6Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch6_run' ? 'demo_ch6.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch6-tabs .tab').forEach(b=>b.onclick=()=>{ch6Tab=b.dataset.tab;renderCh6Real();});
  const r = items.find(x=>x.key===ch6Tab) || items[0];
  $('ch6-cmd').textContent = '$ '+(r.cmd||'');
  $('ch6-out').textContent = r.output || 'No output';
}
renderCh6Real();
$('ch6-run').onclick = async () => {
  $('ch6-run-status').textContent = 'Compiling and running Chapter 6 demos…';
  $('ch6-run-status').className = 'status';
  try{
    const res = await fetch('/api/run6', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch6Data = data.ch6;
    $('ch6-run-status').textContent = 'Live run complete — program executed and 2 invalid cases rejected by g++.';
    $('ch6-run-status').className = 'status ok';
    renderCh6Real();
  }catch(err){
    $('ch6-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 7: vector reallocation & noexcept explorer ---------------- */
const CH7_VARIANTS = __CH7_VARIANTS__;
const CH7_RULES = __CH7_RULES__;
const CH7_FIXTURE = __CH7_FIXTURE__;
let ch7Variant = 'none', ch7Rule = 0;

$('ch7-variants').innerHTML = Object.keys(CH7_VARIANTS).map(k =>
  '<button type="button" data-var="'+k+'">'+CH7_VARIANTS[k].name+'</button>').join('');
$('ch7-rules').innerHTML = CH7_RULES.map((r,i) =>
  '<div class="safety-row" data-rule="'+i+'"><code>'+r[0]+'</code></div>').join('');

function renderCh7Lab(){
  const v = CH7_VARIANTS[ch7Variant];
  document.querySelectorAll('#ch7-variants button').forEach(b=>b.classList.toggle('active',b.dataset.var===ch7Variant));
  const cls = ch7Variant==='none' || ch7Variant==='cond' ? 'warn' : 'ok';
  $('ch7-realloc').innerHTML =
    '<span class="res-tag '+cls+'">noexcept: '+v.noexcept+'</span>'+
    '<p><strong>On reallocation ('+v.trait+'):</strong><br><code>'+v.realloc.join('  |  ')+'</code></p>'+
    '<p>'+v.why+'</p>';
  document.querySelectorAll('#ch7-rules .safety-row').forEach(r=>r.classList.toggle('active',+r.dataset.rule===ch7Rule));
  $('ch7-rule-note').innerHTML = '<code>'+CH7_RULES[ch7Rule][0]+':</code> '+CH7_RULES[ch7Rule][1];
}
document.querySelectorAll('#ch7-variants button').forEach(b=>b.onclick=()=>{ch7Variant=b.dataset.var;renderCh7Lab();});
document.querySelectorAll('#ch7-rules .safety-row').forEach(r=>r.onclick=()=>{ch7Rule=+r.dataset.rule;renderCh7Lab();});
renderCh7Lab();

/* ---------------- Chapter 7: real compiled C++ demo ---------------- */
let ch7Data = CH7_FIXTURE, ch7Tab = 'ch7_run';
function renderCh7Real(){
  const items = [ch7Data.program].concat(ch7Data.errors);
  $('ch7-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch7Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch7_run' ? 'demo_ch7.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch7-tabs .tab').forEach(b=>b.onclick=()=>{ch7Tab=b.dataset.tab;renderCh7Real();});
  const r = items.find(x=>x.key===ch7Tab) || items[0];
  $('ch7-cmd').textContent = '$ '+(r.cmd||'');
  $('ch7-out').textContent = r.output || 'No output';
}
renderCh7Real();
$('ch7-run').onclick = async () => {
  $('ch7-run-status').textContent = 'Compiling and running Chapter 7 demos…';
  $('ch7-run-status').className = 'status';
  try{
    const res = await fetch('/api/run7', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch7Data = data.ch7;
    $('ch7-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('ch7-run-status').className = 'status ok';
    renderCh7Real();
  }catch(err){
    $('ch7-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 8: value category classifier ---------------- */
const CH8_EXPRS = __CH8_EXPRS__;
const CH8_FIXTURE = __CH8_FIXTURE__;
let ch8Expr = 'move_v';
$('ch8-exprs').innerHTML = Object.keys(CH8_EXPRS).map(k =>
  '<button type="button" data-expr="'+k+'">'+CH8_EXPRS[k][0]+'</button>').join('');

function renderCh8Lab(){
  const e = CH8_EXPRS[ch8Expr];
  document.querySelectorAll('#ch8-exprs button').forEach(b=>b.classList.toggle('active',b.dataset.expr===ch8Expr));
  const cls = e[1].indexOf('lvalue') === 0 ? 'ok' : 'warn';
  const tbl = e[3].join(' / ') !== '— / — / — / —'
    ? '<p><strong>Table 8.1 priorities (f(X&amp;) / f(const X&amp;) / f(X&amp;&amp;) / f(const X&amp;&amp;)):</strong> <code>'+e[3].join('  |  ')+'</code></p>'
    : '';
  $('ch8-result').innerHTML =
    '<span class="res-tag '+cls+'">'+e[1]+'</span>'+
    '<p><code>decltype((expr))</code> = <code>'+e[2]+'</code></p>'+tbl+
    '<p>'+e[4]+'</p>';
}
document.querySelectorAll('#ch8-exprs button').forEach(b=>b.onclick=()=>{ch8Expr=b.dataset.expr;renderCh8Lab();});
renderCh8Lab();

/* ---------------- Chapter 8: real compiled C++ demo ---------------- */
let ch8Data = CH8_FIXTURE, ch8Tab = 'ch8_run';
function renderCh8Real(){
  const items = [ch8Data.program].concat(ch8Data.errors);
  $('ch8-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch8Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch8_run' ? 'demo_ch8.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch8-tabs .tab').forEach(b=>b.onclick=()=>{ch8Tab=b.dataset.tab;renderCh8Real();});
  const r = items.find(x=>x.key===ch8Tab) || items[0];
  $('ch8-cmd').textContent = '$ '+(r.cmd||'');
  $('ch8-out').textContent = r.output || 'No output';
}
renderCh8Real();
$('ch8-run').onclick = async () => {
  $('ch8-run-status').textContent = 'Compiling and running Chapter 8 demos…';
  $('ch8-run-status').className = 'status';
  try{
    const res = await fetch('/api/run8', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch8Data = data.ch8;
    $('ch8-run-status').textContent = 'Live run complete — program executed and 4 invalid cases rejected by g++.';
    $('ch8-run-status').className = 'status ok';
    renderCh8Real();
  }catch(err){
    $('ch8-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 9: perfect forwarding simulator ---------------- */
const CH9_CALLS = __CH9_CALLS__;
const CH9_METHODS = __CH9_METHODS__;
const CH9_FIXTURE = __CH9_FIXTURE__;
let ch9Call = 'v', ch9Method = 0;

$('ch9-calls').innerHTML = Object.keys(CH9_CALLS).map(k =>
  '<button type="button" data-call="'+k+'">'+CH9_CALLS[k][0].replace(/</g,'&lt;')+'</button>').join('');
$('ch9-methods').innerHTML = CH9_METHODS.map((m,i) =>
  '<button type="button" data-method="'+i+'"><code>'+m+'</code></button>').join('');

function renderCh9Lab(){
  const c = CH9_CALLS[ch9Call];
  const result = [c[3], c[4], c[5]][ch9Method];
  document.querySelectorAll('#ch9-calls button').forEach(b=>b.classList.toggle('active',b.dataset.call===ch9Call));
  document.querySelectorAll('#ch9-methods button').forEach(b=>b.classList.toggle('active',+b.dataset.method===ch9Method));
  const bad = result.indexOf('WRONG') >= 0 || result.indexOf('LOST') >= 0;
  $('ch9-result').innerHTML =
    '<span class="res-tag '+(bad?'err':'ok')+'">calls '+result+'</span>'+
    '<p><strong>Argument:</strong> '+c[0].replace(/</g,'&lt;')+
    ' &nbsp;·&nbsp; <strong>Deduced T:</strong> <code>'+c[1]+'</code>'+
    ' &nbsp;·&nbsp; <strong>Type of arg:</strong> <code>'+c[2]+'</code></p>'+
    '<p><strong>Table 9.1 priorities (X&amp; / const X&amp; / X&amp;&amp; / const X&amp;&amp; / T&amp;&amp;):</strong> <code>'+c[7]+'</code></p>'+
    '<p>'+c[6]+'</p>';
}
document.querySelectorAll('#ch9-calls button').forEach(b=>b.onclick=()=>{ch9Call=b.dataset.call;renderCh9Lab();});
document.querySelectorAll('#ch9-methods button').forEach(b=>b.onclick=()=>{ch9Method=+b.dataset.method;renderCh9Lab();});
renderCh9Lab();

/* ---------------- Chapter 9: real compiled C++ demo ---------------- */
let ch9Data = CH9_FIXTURE, ch9Tab = 'ch9_run';
function renderCh9Real(){
  const items = [ch9Data.program].concat(ch9Data.errors);
  $('ch9-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch9Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch9_run' ? 'demo_ch9.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch9-tabs .tab').forEach(b=>b.onclick=()=>{ch9Tab=b.dataset.tab;renderCh9Real();});
  const r = items.find(x=>x.key===ch9Tab) || items[0];
  $('ch9-cmd').textContent = '$ '+(r.cmd||'');
  $('ch9-out').textContent = r.output || 'No output';
}
renderCh9Real();
$('ch9-run').onclick = async () => {
  $('ch9-run-status').textContent = 'Compiling and running Chapter 9 demos…';
  $('ch9-run-status').className = 'status';
  try{
    const res = await fetch('/api/run9', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch9Data = data.ch9;
    $('ch9-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('ch9-run-status').className = 'status ok';
    renderCh9Real();
  }catch(err){
    $('ch9-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 10: universal vs ordinary rvalue reference ---------------- */
const CH10_DECLS = __CH10_DECLS__;
const CH10_FIXTURE = __CH10_FIXTURE__;
let ch10Decl = 'fn_t';
$('ch10-decls').innerHTML = Object.keys(CH10_DECLS).map(k =>
  '<button type="button" data-decl="'+k+'">'+CH10_DECLS[k][0]+'</button>').join('');

function renderCh10Lab(){
  const d = CH10_DECLS[ch10Decl];
  document.querySelectorAll('#ch10-decls button').forEach(b=>b.classList.toggle('active',b.dataset.decl===ch10Decl));
  $('ch10-result').innerHTML =
    '<span class="res-tag '+d[2]+'">'+d[1]+'</span>'+
    '<p><code>'+d[0]+'</code></p><p>'+d[3]+'</p>';
}
document.querySelectorAll('#ch10-decls button').forEach(b=>b.onclick=()=>{ch10Decl=b.dataset.decl;renderCh10Lab();});
renderCh10Lab();

/* ---------------- Chapter 10: real compiled C++ demo ---------------- */
let ch10Data = CH10_FIXTURE, ch10Tab = 'ch10_run';
function renderCh10Real(){
  const items = [ch10Data.program].concat(ch10Data.errors);
  $('ch10-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch10Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch10_run' ? 'demo_ch10.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch10-tabs .tab').forEach(b=>b.onclick=()=>{ch10Tab=b.dataset.tab;renderCh10Real();});
  const r = items.find(x=>x.key===ch10Tab) || items[0];
  $('ch10-cmd').textContent = '$ '+(r.cmd||'');
  $('ch10-out').textContent = r.output || 'No output';
}
renderCh10Real();
$('ch10-run').onclick = async () => {
  $('ch10-run-status').textContent = 'Compiling and running Chapter 10 demos…';
  $('ch10-run-status').className = 'status';
  try{
    const res = await fetch('/api/run10', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch10Data = data.ch10;
    $('ch10-run-status').textContent = 'Live run complete — program executed and 4 invalid cases rejected by g++.';
    $('ch10-run-status').className = 'status ok';
    renderCh10Real();
  }catch(err){
    $('ch10-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 11: auto&& deduction explorer ---------------- */
const CH11_INITS = __CH11_INITS__;
const CH11_FIXTURE = __CH11_FIXTURE__;
let ch11Init = 'value';
$('ch11-inits').innerHTML = Object.keys(CH11_INITS).map(k =>
  '<button type="button" data-init="'+k+'">'+CH11_INITS[k][0].replace(/</g,'&lt;')+'</button>').join('');

function renderCh11Lab(){
  const e = CH11_INITS[ch11Init];
  document.querySelectorAll('#ch11-inits button').forEach(b=>b.classList.toggle('active',b.dataset.init===ch11Init));
  $('ch11-result').innerHTML =
    '<span class="res-tag '+(e[1].indexOf('NOT')===0?'err':(e[2].indexOf('moves')>=0?'ok':'warn'))+'">'
      +e[1]+'</span>'+
    '<p><code>std::forward&lt;decltype(ref)&gt;(ref)</code> → <code>'+e[2]+'</code></p>'+
    '<p>'+e[3]+'</p>';
}
document.querySelectorAll('#ch11-inits button').forEach(b=>b.onclick=()=>{ch11Init=b.dataset.init;renderCh11Lab();});
renderCh11Lab();

/* ---------------- Chapter 11: real compiled C++ demo ---------------- */
let ch11Data = CH11_FIXTURE, ch11Tab = 'ch11_run';
function renderCh11Real(){
  const items = [ch11Data.program].concat(ch11Data.errors);
  $('ch11-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch11Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch11_run' ? 'demo_ch11.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch11-tabs .tab').forEach(b=>b.onclick=()=>{ch11Tab=b.dataset.tab;renderCh11Real();});
  const r = items.find(x=>x.key===ch11Tab) || items[0];
  $('ch11-cmd').textContent = '$ '+(r.cmd||'');
  $('ch11-out').textContent = r.output || 'No output';
}
renderCh11Real();
$('ch11-run').onclick = async () => {
  $('ch11-run-status').textContent = 'Compiling and running Chapter 11 demos…';
  $('ch11-run-status').className = 'status';
  try{
    const res = await fetch('/api/run11', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch11Data = data.ch11;
    $('ch11-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('ch11-run-status').className = 'status ok';
    renderCh11Real();
  }catch(err){
    $('ch11-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 12: decltype(auto) deduction explorer ---------------- */
const CH12_EXPRS = __CH12_EXPRS__;
const CH12_FIXTURE = __CH12_FIXTURE__;
let ch12Expr = 'paren';
$('ch12-exprs').innerHTML = Object.keys(CH12_EXPRS).map(k =>
  '<button type="button" data-expr="'+k+'">'+CH12_EXPRS[k][0].replace(/</g,'&lt;')+'</button>').join('');

function renderCh12Lab(){
  const e = CH12_EXPRS[ch12Expr];
  document.querySelectorAll('#ch12-exprs button').forEach(b=>b.classList.toggle('active',b.dataset.expr===ch12Expr));
  $('ch12-result').innerHTML =
    '<span class="res-tag '+e[2]+'">'+e[1]+'</span><p>'+e[3]+'</p>';
}
document.querySelectorAll('#ch12-exprs button').forEach(b=>b.onclick=()=>{ch12Expr=b.dataset.expr;renderCh12Lab();});
renderCh12Lab();

/* ---------------- Chapter 12: real compiled C++ demo ---------------- */
let ch12Data = CH12_FIXTURE, ch12Tab = 'ch12_run';
function renderCh12Real(){
  const items = [ch12Data.program].concat(ch12Data.errors);
  $('ch12-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch12Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch12_run' ? 'demo_ch12.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch12-tabs .tab').forEach(b=>b.onclick=()=>{ch12Tab=b.dataset.tab;renderCh12Real();});
  const r = items.find(x=>x.key===ch12Tab) || items[0];
  $('ch12-cmd').textContent = '$ '+(r.cmd||'');
  $('ch12-out').textContent = r.output || 'No output';
}
renderCh12Real();
$('ch12-run').onclick = async () => {
  $('ch12-run-status').textContent = 'Compiling and running Chapter 12 demos…';
  $('ch12-run-status').className = 'status';
  try{
    const res = await fetch('/api/run12', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch12Data = data.ch12;
    $('ch12-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('ch12-run-status').className = 'status ok';
    renderCh12Real();
  }catch(err){
    $('ch12-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 13: move-only operation checker ---------------- */
const CH13_OPS = __CH13_OPS__;
const CH13_FIXTURE = __CH13_FIXTURE__;
let ch13Op = 0;
$('ch13-ops').innerHTML = CH13_OPS.map((o,i) =>
  '<button type="button" data-op="'+i+'">'+o[0].replace(/</g,'&lt;')+'</button>').join('');

function renderCh13Lab(){
  const o = CH13_OPS[ch13Op];
  document.querySelectorAll('#ch13-ops button').forEach(b=>b.classList.toggle('active',+b.dataset.op===ch13Op));
  $('ch13-result').innerHTML =
    '<span class="res-tag '+o[2]+'">'+o[1]+'</span>'+
    '<p><code>'+o[0].replace(/</g,'&lt;')+'</code></p><p>'+o[3]+'</p>';
}
document.querySelectorAll('#ch13-ops button').forEach(b=>b.onclick=()=>{ch13Op=+b.dataset.op;renderCh13Lab();});
renderCh13Lab();

/* ---------------- Chapter 13: real compiled C++ demo ---------------- */
let ch13Data = CH13_FIXTURE, ch13Tab = 'ch13_run';
function renderCh13Real(){
  const items = [ch13Data.program].concat(ch13Data.errors);
  $('ch13-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch13Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch13_run' ? 'demo_ch13.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch13-tabs .tab').forEach(b=>b.onclick=()=>{ch13Tab=b.dataset.tab;renderCh13Real();});
  const r = items.find(x=>x.key===ch13Tab) || items[0];
  $('ch13-cmd').textContent = '$ '+(r.cmd||'');
  $('ch13-out').textContent = r.output || 'No output';
}
renderCh13Real();
$('ch13-run').onclick = async () => {
  $('ch13-run-status').textContent = 'Compiling and running Chapter 13 demos…';
  $('ch13-run-status').className = 'status';
  try{
    const res = await fetch('/api/run13', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch13Data = data.ch13;
    $('ch13-run-status').textContent = 'Live run complete — program executed and 4 invalid cases rejected by g++.';
    $('ch13-run-status').className = 'status ok';
    renderCh13Real();
  }catch(err){
    $('ch13-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 14: moved-from effects explorer ---------------- */
const CH14_ITEMS = __CH14_ITEMS__;
const CH14_FIXTURE = __CH14_FIXTURE__;
let ch14Item = 'move_if';
$('ch14-items').innerHTML = Object.keys(CH14_ITEMS).map(k =>
  '<button type="button" data-item="'+k+'">'+CH14_ITEMS[k][0].replace(/</g,'&lt;')+'</button>').join('');

function renderCh14Lab(){
  const e = CH14_ITEMS[ch14Item];
  document.querySelectorAll('#ch14-items button').forEach(b=>b.classList.toggle('active',b.dataset.item===ch14Item));
  $('ch14-result').innerHTML =
    '<span class="res-tag '+e[2]+'">'+e[1]+'</span>'+
    '<p><code>'+e[0].replace(/</g,'&lt;')+'</code></p><p>'+e[3]+'</p>';
}
document.querySelectorAll('#ch14-items button').forEach(b=>b.onclick=()=>{ch14Item=b.dataset.item;renderCh14Lab();});
renderCh14Lab();

/* ---------------- Chapter 14: real compiled C++ demo ---------------- */
let ch14Data = CH14_FIXTURE, ch14Tab = 'ch14_run';
function renderCh14Real(){
  const items = [ch14Data.program].concat(ch14Data.errors);
  $('ch14-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch14Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch14_run' ? 'demo_ch14.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch14-tabs .tab').forEach(b=>b.onclick=()=>{ch14Tab=b.dataset.tab;renderCh14Real();});
  const r = items.find(x=>x.key===ch14Tab) || items[0];
  $('ch14-cmd').textContent = '$ '+(r.cmd||'');
  $('ch14-out').textContent = r.output || 'No output';
}
renderCh14Real();
$('ch14-run').onclick = async () => {
  $('ch14-run-status').textContent = 'Compiling and running Chapter 14 demos…';
  $('ch14-run-status').className = 'status';
  try{
    const res = await fetch('/api/run14', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch14Data = data.ch14;
    $('ch14-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('ch14-run-status').className = 'status ok';
    renderCh14Real();
  }catch(err){
    $('ch14-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Chapter 15: standard-library move-behavior inspector ---------------- */
const CH15_CASES = __CH15_CASES__;
const CH15_FIXTURE = __CH15_FIXTURE__;
let ch15Case = 'str_move_ctor';
$('ch15-cases').innerHTML = Object.keys(CH15_CASES).map(k =>
  '<button type="button" data-case="'+k+'">'+CH15_CASES[k][0].replace(/</g,'&lt;')+'</button>').join('');

function renderCh15Lab(){
  const e = CH15_CASES[ch15Case];
  document.querySelectorAll('#ch15-cases button').forEach(b=>b.classList.toggle('active',b.dataset.case===ch15Case));
  $('ch15-result').innerHTML =
    '<span class="res-tag '+e[2]+'">'+e[1]+'</span>'+
    '<p><code>'+e[0].replace(/</g,'&lt;')+'</code></p><p>'+e[3]+'</p>';
}
document.querySelectorAll('#ch15-cases button').forEach(b=>b.onclick=()=>{ch15Case=b.dataset.case;renderCh15Lab();});
renderCh15Lab();

/* ---------------- Chapter 15: real compiled C++ demo ---------------- */
let ch15Data = CH15_FIXTURE, ch15Tab = 'ch15_run';
function renderCh15Real(){
  const items = [ch15Data.program].concat(ch15Data.errors);
  $('ch15-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===ch15Tab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='ch15_run' ? 'demo_ch15.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#ch15-tabs .tab').forEach(b=>b.onclick=()=>{ch15Tab=b.dataset.tab;renderCh15Real();});
  const r = items.find(x=>x.key===ch15Tab) || items[0];
  $('ch15-cmd').textContent = '$ '+(r.cmd||'');
  $('ch15-out').textContent = r.output || 'No output';
}
renderCh15Real();
$('ch15-run').onclick = async () => {
  $('ch15-run-status').textContent = 'Compiling and running Chapter 15 demos…';
  $('ch15-run-status').className = 'status';
  try{
    const res = await fetch('/api/run15', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    ch15Data = data.ch15;
    $('ch15-run-status').textContent = 'Live run complete — program executed and 4 invalid cases rejected by g++.';
    $('ch15-run-status').className = 'status ok';
    renderCh15Real();
  }catch(err){
    $('ch15-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Glossary: interactive term explorer ---------------- */
const GLOSSARY_TERMS = __GLOSSARY_TERMS__;
const GLOSSARY_FIXTURE = __GLOSSARY_FIXTURE__;
let glossaryTerm = 'forwarding reference';
$('glossary-terms').innerHTML = Object.keys(GLOSSARY_TERMS).map(k =>
  '<button type="button" data-term="'+k.replace(/"/g,'&quot;')+'">'+k.replace(/</g,'&lt;')+'</button>').join('');

function renderGlossaryLab(){
  const e = GLOSSARY_TERMS[glossaryTerm];
  document.querySelectorAll('#glossary-terms button').forEach(b=>b.classList.toggle('active',b.dataset.term===glossaryTerm));
  $('glossary-result').innerHTML =
    '<span class="res-tag warn">'+e[0]+' · '+glossaryTerm+'</span>'+
    '<p>'+e[1]+'</p><p><a href="'+e[2]+'">See chapter '+e[2].replace('#','')+'</a></p>';
}
document.querySelectorAll('#glossary-terms button').forEach(b=>b.onclick=()=>{glossaryTerm=b.dataset.term;renderGlossaryLab();});
renderGlossaryLab();

/* ---------------- Glossary: real compiled C++ demo ---------------- */
let glossaryData = GLOSSARY_FIXTURE, glossaryTab = 'glossary_run';
function renderGlossaryReal(){
  const items = [glossaryData.program].concat(glossaryData.errors);
  $('glossary-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===glossaryTab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='glossary_run' ? 'demo_glossary.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#glossary-tabs .tab').forEach(b=>b.onclick=()=>{glossaryTab=b.dataset.tab;renderGlossaryReal();});
  const r = items.find(x=>x.key===glossaryTab) || items[0];
  $('glossary-cmd').textContent = '$ '+(r.cmd||'');
  $('glossary-out').textContent = r.output || 'No output';
}
renderGlossaryReal();
$('glossary-run').onclick = async () => {
  $('glossary-run-status').textContent = 'Compiling and running Glossary demos…';
  $('glossary-run-status').className = 'status';
  try{
    const res = await fetch('/api/run_glossary', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    glossaryData = data.glossary;
    $('glossary-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('glossary-run-status').className = 'status ok';
    renderGlossaryReal();
  }catch(err){
    $('glossary-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Index: complete navigable A-Z + search ---------------- */
const INDEX_ENTRIES = __INDEX_ENTRIES__;
const INDEX_FIXTURE = __INDEX_FIXTURE__;
const INDEX_CHAPTERS = [
  [3,'#motivation','Ch. 1 · The Power of Move Semantics'],
  [25,'#ch2','Ch. 2 · Core Features of Move Semantics'],
  [35,'#ch3','Ch. 3 · Move Semantics in Classes'],
  [59,'#ch4','Ch. 4 · How to Benefit From Move Semantics'],
  [79,'#ch5','Ch. 5 · Overloading on Reference Qualifiers'],
  [89,'#ch6','Ch. 6 · Moved-From States'],
  [107,'#ch7','Ch. 7 · Move Semantics and noexcept'],
  [125,'#ch8','Ch. 8 · Value Categories'],
  [141,'#ch9','Ch. 9 · Perfect Forwarding'],
  [153,'#ch10','Ch. 10 · Tricky Details of Perfect Forwarding'],
  [173,'#ch11','Ch. 11 · Perfect Passing with auto&&'],
  [185,'#ch12','Ch. 12 · Perfect Returning with decltype(auto)'],
  [195,'#ch13','Ch. 13 · Move-Only Types'],
  [201,'#ch14','Ch. 14 · Moving Algorithms and Iterators'],
  [211,'#ch15','Ch. 15 · Move Semantics in Types of the Std Library'],
  [233,'#ch16','Glossary · pp. 233–236']
];
function escIdx(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
function idxChapterForPage(p){
  let found = INDEX_CHAPTERS[0];
  for (const c of INDEX_CHAPTERS) if (p >= c[0]) found = c;
  return found;
}
const indexLetters = [...new Set(INDEX_ENTRIES.map(e=>e[0]))];
$('index-letterbar').innerHTML =
  '<button type="button" data-letter="" class="active">All</button>' +
  indexLetters.map(l=>'<button type="button" data-letter="'+l+'">'+l+'</button>').join('');
let indexLetter = '', indexQuery = '';
function renderIndex(){
  const q = indexQuery.trim().toLowerCase();
  const shown = INDEX_ENTRIES.filter(e =>
    (!indexLetter || e[0]===indexLetter) &&
    (!q || e[2].toLowerCase().includes(q) || e[3].includes(q)));
  let html='', lastLetter='';
  for (const e of shown){
    if (e[0]!==lastLetter){
      if (lastLetter) html+='</div>';
      html+='<div class="idx-group" id="idx-letter-'+e[0]+'"><div class="idx-letter">'+escIdx(e[0])+'</div>';
      lastLetter=e[0];
    }
    const pad = e[1]*18;
    const pages = e[3]
      ? '<a href="'+e[4]+'" title="Open '+e[4]+'" class="idx-pages">'+escIdx(e[3])+'</a>'
      : '';
    html += '<div class="idx-row" style="padding-left:'+pad+'px"><span class="idx-term">'+escIdx(e[2])+'</span>'+pages+'</div>';
  }
  if (lastLetter) html+='</div>';
  $('index-list').innerHTML = html || '<p style="color:var(--muted)">No matching index entries.</p>';
  $('index-count').textContent = shown.length + ' of ' + INDEX_ENTRIES.length + ' entries';
  document.querySelectorAll('#index-letterbar button').forEach(b=>b.classList.toggle('active',b.dataset.letter===indexLetter));
}
document.querySelectorAll('#index-letterbar button').forEach(b=>b.onclick=()=>{indexLetter=b.dataset.letter;renderIndex();});
$('index-search').oninput = e => { indexQuery = e.target.value; renderIndex(); };
renderIndex();

$('index-page-go').onclick = () => {
  const p = Number($('index-page-input').value);
  if (!Number.isFinite(p) || p < 3 || p > 236){
    $('index-page-result').innerHTML = '<span class="res-tag err">OUT OF RANGE</span><p>Enter a book page from 3 to 236.</p>';
    return;
  }
  if (p <= 14){
    $('index-page-result').innerHTML = '<span class="res-tag warn">FRONT MATTER</span><p>Book page '+p+' is preface / “About This Book” (pp. xi–xviii), before Chapter 1. Start at <a href="#motivation">Chapter 1</a>.</p>';
    return;
  }
  const c = idxChapterForPage(p);
  $('index-page-result').innerHTML =
    '<span class="res-tag ok">BOOK PAGE '+p+'</span>'+
    '<p><a href="'+c[1]+'"><strong>'+c[2]+'</strong></a> — this summary section covers book pages '+c[0]+' onward.</p>';
};
$('index-page-input').onkeydown = e => { if (e.key==='Enter') $('index-page-go').click(); };
$('index-page-go').click();

/* ---------------- Index: real compiled C++ demo ---------------- */
let indexData = INDEX_FIXTURE, indexTab = 'index_run';
function renderIndexReal(){
  const items = [indexData.program].concat(indexData.errors);
  $('index-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===indexTab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='index_run' ? 'demo_index.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#index-tabs .tab').forEach(b=>b.onclick=()=>{indexTab=b.dataset.tab;renderIndexReal();});
  const r = items.find(x=>x.key===indexTab) || items[0];
  $('index-cmd').textContent = '$ '+(r.cmd||'');
  $('index-out').textContent = r.output || 'No output';
}
renderIndexReal();
$('index-run').onclick = async () => {
  $('index-run-status').textContent = 'Compiling and running Index demos…';
  $('index-run-status').className = 'status';
  try{
    const res = await fetch('/api/run_index', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    indexData = data.index;
    $('index-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('index-run-status').className = 'status ok';
    renderIndexReal();
  }catch(err){
    $('index-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};

/* ---------------- Front matter: conventions & reading guide decoder ---------------- */
const FRONT_CONVENTIONS = __FRONT_CONVENTIONS__;
const FRONT_FIXTURE = __FRONT_FIXTURE__;
let frontConv = 'error_comment';
$('front-conventions').innerHTML = Object.keys(FRONT_CONVENTIONS).map(k =>
  '<button type="button" data-conv="'+k+'">'+escIdx(FRONT_CONVENTIONS[k][0].replace(/"/g,'&quot;'))+'</button>').join('');

function renderFrontLab(){
  const e = FRONT_CONVENTIONS[frontConv];
  document.querySelectorAll('#front-conventions button').forEach(b=>b.classList.toggle('active',b.dataset.conv===frontConv));
  $('front-result').innerHTML =
    '<span class="res-tag '+e[2]+'">'+e[1]+'</span>'+
    '<p><code>'+escIdx(e[0])+'</code></p><p>'+e[3]+'</p>';
}
document.querySelectorAll('#front-conventions button').forEach(b=>b.onclick=()=>{frontConv=b.dataset.conv;renderFrontLab();});
renderFrontLab();

/* ---------------- Front matter: real compiled C++ demo ---------------- */
let frontData = FRONT_FIXTURE, frontTab = 'front_run';
function renderFrontReal(){
  const items = [frontData.program].concat(frontData.errors);
  $('front-tabs').innerHTML = items.map(r =>
    '<button type="button" class="tab'+(r.key===frontTab?' active':'')+'" data-tab="'+r.key+'">'+
    (r.key==='front_run' ? 'demo_frontmatter.cpp (runs)' : 'Compiler error: '+r.key)+'</button>').join('');
  document.querySelectorAll('#front-tabs .tab').forEach(b=>b.onclick=()=>{frontTab=b.dataset.tab;renderFrontReal();});
  const r = items.find(x=>x.key===frontTab) || items[0];
  $('front-cmd').textContent = '$ '+(r.cmd||'');
  $('front-out').textContent = r.output || 'No output';
}
renderFrontReal();
$('front-run').onclick = async () => {
  $('front-run-status').textContent = 'Compiling and running Front Matter demos…';
  $('front-run-status').className = 'status';
  try{
    const res = await fetch('/api/run_frontmatter', {cache:'no-store'});
    const data = await res.json();
    if(!data.ok) throw new Error(data.error||'server error');
    frontData = data.frontmatter;
    $('front-run-status').textContent = 'Live run complete — program executed and 3 invalid cases rejected by g++.';
    $('front-run-status').className = 'status ok';
    renderFrontReal();
  }catch(err){
    $('front-run-status').textContent = 'Live backend unavailable ('+err.message+'); showing verified precomputed output.';
  }
};
</script>
</body>
</html>
'''

def _render_ch7(uris):
    # Pre-render all Chapter 7 figure placeholders before other replacements.
    ch7 = CHAPTER7_HTML
    for i in range(1, 7):
        ch7 = ch7.replace("__FIG_C7_%d__" % i, figure("c7_%d" % i, uris))
    for k, (filename, label, snippet) in CH7_BLOCKS.items():
        ch7 = ch7.replace("__CH7_%s__" % k.upper(), code_block(label, filename, snippet))
    return ch7


def _render_ch8(uris):
    ch8 = CHAPTER8_HTML
    for i in (1, 2):
        ch8 = ch8.replace("__FIG_C8_%d__" % i, figure("c8_%d" % i, uris))
    for k, (filename, label, snippet) in CH8_BLOCKS.items():
        ch8 = ch8.replace("__CH8_%s__" % k.upper(), code_block(label, filename, snippet))
    return ch8


if __name__ == "__main__":
    build()
