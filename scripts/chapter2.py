"""Chapter 2 content; all book snippets are illustrative, not complete programs."""
from html import escape
import base64
import pymupdf

def render(doc):
    pix = pymupdf.Pixmap(doc, doc[47].get_images()[0][0])
    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    image = base64.b64encode(pix.tobytes('png')).decode()
    def code(text, page, note=''):
        return '<div class="code-box"><div class="code-head"><span>Book excerpt · printed p. '+page+' · illustrative snippet</span></div><pre><code>'+escape(text)+'</code></pre></div>'+ ('<div class="note"><strong>Reading note:</strong> '+note+'</div>' if note else '')
    def rule(num, title, text, extra=''):
        return f'<article id="p{num}" class="card" style="margin:18px 0"><span class="tag">P.{num}</span><h3>{title}</h3><p>{text}</p>{extra}</article>'
    result = f'''<section id="chapter2"><div class="hero"><div><div class="chapter">Part I · Chapter 02 · Printed pages 7–13</div><h2 style="font-size:52px">Philosophy</h2><p class="dek">The principles behind the practices: express intent, make errors detectable, and manage resources deliberately.</p><div class="meta"><span>13 PHILOSOPHICAL RULES</span><span>7 SOURCE PAGES</span></div></div><figure><img src="data:image/png;base64,{image}" alt="Cippi thinking deeply, the opening illustration for Chapter 2."><figcaption>“Cippi thinks deeply.”<br>Chapter 2 illustration</figcaption></figure></div><div class="takeaway"><span class="mark">↗</span><div><div class="eyebrow">The chapter in one thought</div><p>Let code communicate intent, let tools catch mistakes, and let abstractions look after resources.</p></div></div><p class="lead">These 13 broad principles explain why the later concrete rules exist. They guide design rather than act as directly checkable rules themselves.</p><p><strong>Code provenance:</strong> The snippets below reproduce Chapter 2’s code examples and inline code checks. They are fragments, not standalone programs. Editorial cautions distinguish issues in the printed text from recommended practice.</p>'''
    result += rule(1,'Express ideas directly in code','Use types and standard algorithms to make meaning visible to both readers and tools. A month type communicates more than an integer; a named search algorithm communicates more than a hand-written search loop.',code('''class Date {
    // ...
public:
    Month month() const;  // do
    int month();          // don't
    // ...
};''','8')+code('''int index = -1;                             // bad
for (int i = 0; i < v.size(); ++i) {
    if (v[i] == val) {
        index = i;
        break;
    }
}

auto it = std::find(begin(v), end(v), val); // better''','8','The algorithm returns an iterator, not an integer index. Compare it with end(v) to detect a failed search.'))
    result += rule(2,'Write in ISO Standard C++','Favor standard language features for portability, and isolate unavoidable extensions behind stable interfaces. Undefined behavior provides no guarantees; implementation-defined behavior varies but must be documented by the implementation. The chapter’s “catch-fire” expression is rhetorical, not a hardware prediction.')
    result += rule(3,'Express intent','Make read-only access, possible mutation, and parallel execution explicit. Documentation should emphasize what is intended, rather than merely narrating implementation mechanics.',code('''for (const auto& v: vec) { ... }                           // (1)
for (auto& v: vec) { ... }                                 // (2)
std::for_each(std::execution::par, vec, [](auto v) { ... }); // (3)''','9','The parallel call is printed this way, but standard std::for_each requires an iterator pair, not a container argument: std::for_each(std::execution::par, vec.begin(), vec.end(), [](auto v) { /* ... */ }); (C++17). Parallel callbacks must be safe for concurrent execution; a by-value parameter does not modify the original element directly.'))
    result += rule(4,'Ideally, a program should be statically type safe','Prefer constructs that retain type information: std::variant instead of an untagged union, templates instead of casts, and std::span to carry a view’s extent (C++20). Brace initialization diagnoses narrowing conversions.',code('''int i1(3.14);
int i2 = 3.14;

// Separate alternatives: rejected because of narrowing.
int i1{3.14};
int i2 = {3.14};''','10','The two pairs are separate examples, not declarations to paste into one scope. Although the chapter describes span as protection from range errors, std::span in C++20 does not guarantee checked subscripting; keeping an extent is not automatic bounds enforcement.'))
    result += rule(5,'Prefer compile-time checking to run-time checking','Reject invalid assumptions before the program runs. static_assert can validate constant conditions, and type traits can constrain the kinds of types an operation expects.',code('''static_assert(size(int) >= 4)
static_assert(std::is_integral<T>::value)''','10','These expressions appear inline in the book. The first has a typo: use sizeof(int), not size(int). A valid C++17 form is static_assert(sizeof(int) &gt;= 4);. The type-trait expression needs a declared T, &lt;type_traits&gt;, and a terminating semicolon; C++11/14 also require a diagnostic-message argument.'))
    result += rule(6,'Make remaining conditions checkable at run time','When a static guarantee is unavailable, use operations with detectable failure. For an appropriate polymorphic hierarchy, a failed dynamic_cast to a pointer returns nullptr; a failed cast to a reference throws std::bad_cast.')
    result += rule(7,'Catch run-time errors early','Validate input and detect invalid ranges, pointer uses, and conversions close to where they originate. Avoid risky conversions when possible instead of relying on late detection.')
    result += rule(8,'Do not leak resources','Use RAII: tie acquisition to object initialization and cleanup to destruction. Scoped owners release memory, file handles, sockets, or locks when their lifetimes end. Containers, smart pointers, and lock guards embody this approach.')
    result += rule(9,'Do not waste time or space','Avoid unnecessary work and unintended copies. The chapter contrasts repeated string-length scanning with a standard algorithm, then shows how declaring copy operations prevents automatic generation of move operations.',code('''void lower(std::string s) {
    for (unsigned int i = 0; i <= std::strlen(s.data()); ++i) {
        s[i] = std::tolower(s[i]);
    }
}''','11','This is the intentionally problematic example: it copies the input, repeatedly scans the string, and includes the terminator position. It does not update the caller’s string. Character conversion also needs care for negative char values.')+code('''std::transform(s.begin(), s.end(), s.begin(),
               [](char c) { return std::tolower(c); });''','12','This avoids repeated length scanning. For general byte input, pass an unsigned char value to std::tolower to avoid undefined behavior. For example, use [](unsigned char c) { return static_cast&lt;char&gt;(std::tolower(c)); }. This is single-byte, locale-sensitive conversion, not Unicode case folding.')+code('''struct S {
    std::string s_;
    S(std::string s): s_(s) {}
    S(const S& rhs): s_(rhs.s_) {}
    S& operator = (const S& rhs) { s_ = rhs.s_; return *this; }
};

S s1;
S s2 = std::move(s1); // makes a copy instead of moving from s1.s_''','12','As printed, S s1; does not compile: the class has no default constructor. Use S s1{"example"}; to demonstrate the intended point. std::move enables overload selection; it does not itself move anything. Here the copy constructor accepts the rvalue because no move constructor is generated.'))
    result += rule(10,'Prefer immutable data','Constants simplify reasoning and can help optimization. Truly immutable shared data cannot race through competing modifications; this does not mean a const view alone makes an otherwise mutable object thread-safe.')
    result += rule(11,'Encapsulate messy constructs','Replace error-prone, low-level machinery with standard containers or algorithms where possible. If low-level details are necessary, contain them in a function or user-defined type behind a stable interface.')
    result += rule(12,'Use supporting tools','Automate repetitive verification with static analysis, concurrency tooling, and tests. Building with multiple compilers can expose different diagnostics, but no set of clean builds proves the absence of undefined behavior.')
    result += rule(13,'Use support libraries','Choose well-designed, documented, and maintained libraries rather than rebuilding domain expertise. The chapter highlights the standard library, the Guidelines Support Library, and Boost.')
    result += '''<div class="note"><strong>Chapter 2 recap:</strong> Express ideas and intent directly. Prefer standard, type-safe code and early checks. Use RAII and avoid wasted work. Favor immutability, isolate low-level complexity, and enlist tools and established libraries.</div><p style="font-size:11px;color:var(--muted)"><strong>Source:</strong> Rainer Grimm, <em>C++ Core Guidelines Explained</em>, Chapter 2, “Philosophy,” printed pp. 7–13 (PDF pp. 48–54), from <code>OREGUI~1.PDF</code>. Illustration © Beatrix Jaud-Grimm; book © 2022 Pearson Education, Inc. Summary and editorial cautions are original; code excerpts and the illustration are from the supplied chapter.</p><p><a href="#overview">↑ Back to Chapter 1</a></p></section>'''
    return result
