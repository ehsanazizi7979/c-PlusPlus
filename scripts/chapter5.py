"""Chapter 5: paraphrased notes, original figures, and selectable source listings."""
import base64
from html import escape
import pymupdf


def render(doc):
    def embed(pix, caption):
        if pix.colorspace.n != 3:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        data = base64.b64encode(pix.tobytes('png')).decode()
        return f'<figure style="margin:22px 0"><img loading="lazy" style="max-width:100%;height:auto" src="data:image/png;base64,{data}" alt="{escape(caption)}"><figcaption style="font-size:12px;color:var(--muted)">{caption}</figcaption></figure>'

    def image(page, caption, name='Im0'):
        item = next(i for i in doc[page-1].get_images() if i[7] == name)
        return embed(pymupdf.Pixmap(doc,item[0]), caption)

    summaries = [
        ('types','C.1–C.11 · pp. 54–59','Model meaningful values',
         'Group related data into types so signatures communicate meaning. Use a class when an invariant must be established and preserved; use a struct for independently variable data. Separate the public interface from private representation, minimize exposed members, and put helper functions in the supported type’s namespace. Make a function a member only when it needs representation access. Keep type definitions separate from object declarations.',
         'Prefer a concrete value type when runtime polymorphism is unnecessary. Aim for regular behavior: sensible construction, copying, moving, swapping, and equality. These operations should behave consistently, not merely exist.'),
        ('special','C.20–C.22 · pp. 60–66','Prefer the rule of zero',
         'Let owning members such as containers and smart pointers manage their own resources. If a class needs custom special-member behavior, consider the entire set: destructor, copy/move constructors, and copy/move assignments, plus the role of default construction. Explicitly default or delete operations where appropriate rather than accidentally getting an unsafe mixture.',
         'The BigArray example shows how compiler-generated shallow copying of an owning raw pointer leads to a leak and double deletion. The strange.cpp example contrasts a deep-copy constructor with a shallow-copy assignment. Resource semantics must agree across operations.'),
        ('construction','C.40–C.43 · pp. 66–69','Establish a valid object immediately',
         'A constructor establishes the invariant and returns a fully initialized object. Avoid separate init() calls that permit half-initialized objects. If construction cannot establish validity, report failure, usually by throwing. A constructor cannot be virtual; use a factory when creation must select a runtime-derived type.',
         'Supply a meaningful default state when the type supports one. Not every domain object has a sensible default. Construction that fails releases already-constructed members; the complete object’s destructor is not called.'),
        ('initialization','C.45–C.52 · pp. 69–78','Initialize deliberately, without repetition',
         'Use in-class initializers for common member defaults. Prefer initializer lists to assignments in the constructor body. Members initialize in declaration order, regardless of the initializer-list order. Make single-argument constructors explicit by default to prevent accidental conversions, as the distance-unit example demonstrates.',
         'Delegate constructors to share initialization logic. Inherit constructors when the derived class needs no additional setup, and explicitly initialize additional members that would otherwise be indeterminate. Base-constructor access remains checked; a using declaration does not simply rewrite its original accessibility.'),
        ('copy-move','C.60–C.67 · pp. 78–83','Copy values; move ownership safely',
         'Conventional copy assignment takes const T& and returns T&; move assignment takes T&& and returns T&. Make copying preserve the intended value and moving leave a valid source. Support safe self-assignment and use noexcept for move operations when the guarantee is correct.',
         'Avoid public copying of polymorphic base objects: copying a Derived into Base slices away derived state. Slicing itself is a defined loss of information, not inherently undefined behavior. A virtual clone operation can provide explicit deep copying.'),
        ('destruction','C.30–C.35 · pp. 83–88','Give every resource a clear lifetime',
         'Use a destructor when explicit cleanup is required, and prefer RAII members that perform it automatically. Make ownership of raw pointers explicit; observing pointers must not delete their referents. Smart pointers can remove manual delete and simplify exception safety.',
         'A base destructor should normally be public and virtual if deletion through a base pointer is allowed, or protected and nonvirtual when such deletion is forbidden. Throwing from a destructor during stack unwinding terminates the program. Destructors should not propagate failures.'),
        ('defaults','C.80–C.85 · pp. 89–94','Default, delete, and swap with intent',
         'Use =default for the language’s memberwise behavior and =delete to forbid an operation. Virtual dispatch during construction/destruction targets the class currently being constructed or destroyed, not a not-yet-constructed or already-destroyed derived part. Avoid designs that depend on dispatch to derived overrides in those phases.',
         'Provide a non-failing swap for value-like types where appropriate. A member swap can be exposed through a same-namespace nonmember for argument-dependent lookup. Copy-and-swap prepares a temporary before committing the change, but requires a correct ownership model and swap implementation.'),
        ('equality','C.86–C.87 · pp. 95–98','Make equality predictable',
         'Equality should have coherent, symmetric value semantics. Nonmember operators allow conversions on either operand in the book’s examples. Explicit constructors prevent unintended conversions; supply selected mixed-type overloads only when they make sense.',
         'Equality across base/derived objects is especially delicate: different parameter types do not override one another, and comparing only the base subobject can discard meaningful state. Design the semantics rather than assuming virtual syntax solves the problem.'),
        ('hierarchies','C.120–C.126 · pp. 98–102','Use inheritance for genuine substitutability',
         'Build hierarchies only for inherently hierarchical concepts. Public inheritance should support substituting a derived object for its base. Use abstract classes as interfaces when separating clients from implementations; do not add storage or implementation dependencies to a pure interface unnecessarily.',
         'An abstract class is one with a pure virtual final overrider. It cannot be instantiated, but can have meaningful constructors and state. The book’s preference for minimal interface constructors is a design guideline, not a language restriction.'),
        ('virtual','C.128 · C.130–C.134 · pp. 102–107','Make polymorphism and encapsulation explicit',
         'Use virtual for introducing an overridable function, override for an override, and final when further overriding is prohibited. This avoids redundant declarations while letting the compiler catch mistakes. Use a virtual clone for polymorphic deep copies; do not make functions virtual without a use case.',
         'Avoid trivial getters/setters that add no semantics, and avoid protected mutable data that couples every derived class to representation. Prefer one access level for related non-const state. Smart-pointer return types are not covariant in the language sense.'),
        ('separation','C.129 · C.135 · pp. 107–111','Separate interface and implementation inheritance',
         'Interface inheritance serves substitutability and decoupling; implementation inheritance serves reuse. The Shape/Circle/Smiley example separates those hierarchies so implementation storage does not spread through interfaces. Multiple inheritance can represent distinct interfaces without combining unrelated responsibilities.',
         'This is a design trade-off: a dual hierarchy adds machinery and is not necessary for every program. Composition is often a simpler way to reuse implementation.'),
        ('lookup','C.138 · C.140 · pp. 111–114','Respect lookup and default-argument rules',
         'A derived declaration can hide an entire base overload set. A using Base::func declaration brings the base candidates into scope. Default arguments for virtual functions are selected using the static type, while the function body is chosen by virtual dispatch.',
         'Avoid different defaults on a virtual function and its override; otherwise a single override can receive different argument values depending on the caller’s static type.'),
        ('casts','C.146–C.152 · pp. 114–117','Navigate hierarchies without inventing guarantees',
         'Prefer virtual operations over repeated downcasts. When hierarchy navigation is necessary, dynamic_cast checks the runtime type in a polymorphic hierarchy. A failed pointer cast returns nullptr; a failed reference cast throws std::bad_cast.',
         'An array of Derived is not an array of Base. Pointer arithmetic or indexing through a Base* does not account for Derived element boundaries. Use a container of appropriate polymorphic handles instead.'),
        ('operators','C.160–C.168 · pp. 117–126','Give operators their conventional meaning',
         'Use operators for familiar semantics and nonmembers for symmetric operations. Keep implicit conversions under control: an implicit operator bool can enable surprising arithmetic; explicit operator bool still works in contextual boolean tests. Prefer overloads with equivalent behavior and distinct names for unrelated operations.',
         'Put operators in the operands’ namespace so argument-dependent lookup can find them. The MyInt variants show the trade-off between implicit construction, explicit construction, and deliberate mixed-type overloads.'),
        ('unions','C.180–C.182 · pp. 126–129','Track which alternative is active',
         'A union shares storage among alternatives, which can save space, but reading an inactive member is generally invalid. A naked union makes callers track the active member manually. A tagged union combines storage with an explicit discriminator.',
         'Prefer C++17 std::variant for a managed tagged union. std::get checks the requested active alternative and can throw std::bad_variant_access; requesting a type or index not present in the variant is ill-formed. The example distinguishes compile-time errors from wrong-alternative runtime access.'),
    ]
    s = '<section id="chapter5"><div class="hero"><div><div class="chapter">Part I · Chapter 05 · Printed pages 53–130</div><h2 style="font-size:43px">Classes and<br>Class Hierarchies</h2><p class="dek">Design value types with coherent lifetimes—and use polymorphism only where the domain needs it.</p><div class="meta"><span>78 SOURCE PAGES</span><span>20 NUMBERED FIGURES</span></div></div><div>'
    s += image(94,'Cippi reasons about the rule of zero, five, or six. · Printed p. 53')+'</div></div>'
    s += '<div class="takeaway"><span class="mark">↗</span><div><div class="eyebrow">The chapter in one thought</div><p>Make valid states easy to construct, resource ownership unambiguous, and value or polymorphic behavior consistent.</p></div></div><p class="lead">A class combines representation, operations, and an interface. This chapter moves from concrete values and special members to constructors, destruction, inheritance, operators, and safe alternatives to naked unions.</p><p><a href="#c5-summary">Read the summary</a> &nbsp; · &nbsp; <a href="#c5-cautions">Code cautions</a> &nbsp; · &nbsp; <a href="#c5-figures">Original figures</a> &nbsp; · &nbsp; <a href="#c5-code">Book code by page</a></p><div class="note"><strong>How to use this chapter:</strong> Read the paraphrased overview first. Original figures and selectable code excerpts follow in expandable source galleries. Examples marked bad, deleted, or erroneous are demonstrations, not recommendations. Listings may continue onto the next source page.</div><div id="c5-summary">'
    for key, tag, title, body, detail in summaries:
        s += f'<article id="c5-{key}" style="padding:24px 0;border-bottom:1px solid var(--line)"><div class="section-title"><span>{tag}</span><h3 style="margin:0;font:25px Georgia,serif">{title}</h3></div><p>{body}</p><p class="lead">{detail}</p></article>'
    s += '</div><article id="c5-cautions" class="card" style="margin:25px 0"><h3>Editorial cautions for the source code</h3><ul><li>The special-member rules describe interactions, not a demand to hand-write six operations for every class. User-declared and user-provided are distinct terms; a defaulted operation can still be implicitly deleted.</li><li>The raw-owning-pointer, union, uninitialized-value, and deletion examples deliberately contain undefined behavior. Screenshot output is not a portable expected result.</li><li>Several Foo assignment declarations use Foo:: inside the class body (pp. 79–80); remove that extra qualification for standard C++.</li><li>The hand-written Tracer move operations on p. 90 copy message rather than moving it. They illustrate problematic manual implementations.</li><li>The Cont copy-and-swap fragment (pp. 93–94) mixes pdata and pData, omits using std::swap for scalar members, and omits noexcept on an out-of-line move-assignment definition declared noexcept. It also needs omitted constructors and resource management; do not compile it unchanged.</li><li>The vector noexcept declarations on p. 79 are simplified: allocator traits affect move-assignment’s actual exception specification. Self-move safety does not universally guarantee that the original value is unchanged.</li><li>Base destruction and access statements need context: a private destructor does not make derivation categorically impossible (friends can have access). A protected destructor restricts destruction through the base interface, not the number of derived types.</li><li>Virtual calls in constructors/destructors use construction/destruction-phase dispatch; the virtual mechanism is not simply switched off. A pure virtual destructor can have—and generally needs—a definition.</li><li>The equality asymmetry discussion reflects pre-C++20 overload rules. C++20 rewritten equality candidates can make some reversed comparisons valid without the extra overloads shown.</li><li>std::variant does not make every access non-throwing; the requested alternative still matters. These excerpts need their stated C++ version and supporting headers.</li></ul></article>'
    figures = [
        (104,2,'Double free detected with AddressSanitizer'),(107,3,'Output of strange.cpp'),
        (112,4,'Directly initializing in the class'),(114,5,'Converting constructor'),
        (116,6,'Wrong initialization order of member variables'),(124,7,'Slicing'),
        (127,8,'A class with a std::unique_ptr'),(132,9,'Deleting the destructor'),
        (133,10,'Calling a virtual function in the constructor'),(146,11,'A virtual clone member function'),
        (146,12,'A virtual clone member function without covariant return type'),
        (153,13,'Shadowing of member functions'),(155,14,'Different default arguments for virtual functions'),
        (157,15,'dynamic_cast causes a std::bad_cast exception'),(160,16,'Missing overload for int and MyInt'),
        (162,17,'Using an explicit constructor'),(165,18,'Implicit operator bool'),
        (165,19,'Explicit operator bool'),(169,20,'Undefined behavior with a naked union')]
    s += '<div id="c5-figures"><h3>Original illustrations and figures</h3><p class="lead">Expand a figure to inspect it. Each image is embedded, not loaded from an external file.</p>'
    p = doc[101]
    top = p.search_for('compiler implicitly declares')[0].y0 - 8
    bottom = p.search_for('Automatically generated special member functions')[-1].y0
    s += '<details class="card"><summary>Figure 5.1 · Automatically generated special member functions</summary>'+embed(p.get_pixmap(matrix=pymupdf.Matrix(1.7,1.7),clip=pymupdf.Rect(40,top,p.rect.width-30,bottom)), 'Figure 5.1 · Automatically generated special member functions · Printed p. 61')+'</details>'
    for page,num,title in figures:
        name = 'Im1' if num in (12,19) else 'Im0'
        s += f'<details class="card" style="margin-top:10px"><summary>Figure 5.{num} · {escape(title)} · p. {page-41}</summary>'+image(page,f'Figure 5.{num} · {title} · Printed p. {page-41}',name)+'</details>'
    s += '</div><div id="c5-code" style="padding-top:25px"><h3>Book code, organized by source page</h3><p class="lead">Selectable transcriptions of standalone monospaced code lines from the supplied PDF. Original indentation and printed line numbers are retained where available. Page breaks split some listings; read consecutive panels together. Inline code tokens within prose are covered in the summary rather than presented as standalone listings. PDF text extraction can preserve typographic artifacts; source snippets are not silently repaired.</p>'
    code_pages = 0
    for idx in range(93,171):
        page = doc[idx]
        lines = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                spans = line['spans']
                mono = [sp for sp in spans if 'Cousine' in sp['font'] or 'Courier' in sp['font']]
                chars = sum(len(sp['text'].strip()) for sp in spans)
                mono_chars = sum(len(sp['text'].strip()) for sp in mono)
                if mono_chars and mono_chars / max(chars,1) >= .65:
                    lines.append(line)
        if not lines:
            continue
        lines.sort(key=lambda l:(round(l['bbox'][1],1),l['bbox'][0]))
        # Reconstruct monospaced indentation using the font's approximate character advance.
        left = min(l['bbox'][0] for l in lines)
        groups = []; current=[]; previous=None
        for line in lines:
            if previous is not None and line['bbox'][1] - previous > 30:
                groups.append(current);current=[]
            text=''.join(sp['text'] for sp in line['spans'])
            font = next((sp for sp in line['spans'] if 'Cousine' in sp['font'] or 'Courier' in sp['font']),line['spans'][0])
            indent = max(0,round((line['bbox'][0]-left)/(font['size']*.6)))
            if previous is not None and current and line['bbox'][1]-previous>18:
                current.append('')
            current.append(' '*indent+text)
            previous=line['bbox'][1]
        if current:groups.append(current)
        number=idx-40;code_pages+=1
        s += f'<details class="card" style="margin:12px 0"><summary>Printed page {number} · PDF page {idx+1} · Code excerpts</summary>'
        for group in groups:
            s += '<div class="code-box"><div class="code-head"><span>Book excerpt · p. '+str(number)+'</span></div><pre><code>'+escape('\n'.join(group))+'</code></pre></div>'
        s += '</details>'
    s += f'</div><p class="eyebrow">Code excerpts from {code_pages} source pages · 20 numbered figures + opening illustration</p>'
    s += '<div class="note"><strong>Chapter 5 recap:</strong> Prefer regular concrete types and RAII. Establish invariants during construction. Keep special members consistent. Separate ownership from borrowing. Choose base destructors deliberately. Use inheritance for substitutability, explicit overrides, conventional operators, and tagged alternatives such as std::variant.</div><p style="font-size:11px;color:var(--muted)"><strong>Source:</strong> Rainer Grimm, <em>C++ Core Guidelines Explained</em>, Chapter 5, “Classes and Class Hierarchies,” printed pp. 53–130 (PDF pp. 94–171), <code>OREGUI~1.PDF</code>. Book © 2022 Pearson Education, Inc.; Cippi © Beatrix Jaud-Grimm. Howard Hinnant is credited in the chapter for the special-member-function overview. The supplied copyright page credits Howard Hinnant for Figure 5.2 and Konsole screenshots © KDE for Figures 5.2–5.20. Summary and editorial cautions are original.</p><p><a href="#chapter4">↑ Chapter 4</a> &nbsp; · &nbsp; <a href="#overview">↑ Back to the beginning</a></p></section>'
    return s
