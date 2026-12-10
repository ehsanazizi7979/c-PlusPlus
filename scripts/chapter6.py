"""Chapter 6 summary and source excerpts from the supplied PDF."""
import base64
from html import escape
import pymupdf


def render(doc):
    def image(page, caption):
        pix = pymupdf.Pixmap(doc, doc[page-1].get_images()[0][0])
        if pix.colorspace.n != 3:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        data = base64.b64encode(pix.tobytes('png')).decode()
        return f'<figure style="margin:22px 0"><img style="max-width:100%;height:auto" src="data:image/png;base64,{data}" alt="{escape(caption)}"><figcaption style="font-size:12px;color:var(--muted)">{caption}</figcaption></figure>'

    def ex(page, start, end=None):
        text = doc[page-1].get_text()
        text = text[text.index(start):]
        return text[:text.index(end)].strip() if end else text.strip()

    def code(text, pages, note=''):
        s = '<div class="code-box"><div class="code-head"><span>Book excerpt · printed pp. '+pages+' · illustrative code</span></div><pre><code>'+escape(text)+'</code></pre></div>'
        if note:
            s += '<div class="note"><strong>Editorial note:</strong> '+note+'</div>'
        return s

    def part(key, tag, title, body, extra=''):
        return f'<article id="c6-{key}" style="padding:25px 0;border-bottom:1px solid var(--line)"><div class="section-title"><span>{tag}</span><h3 style="margin:0;font:25px Georgia,serif">{title}</h3></div><p>{body}</p>{extra}</article>'

    s = '<section id="chapter6"><div class="hero"><div><div class="chapter">Part I · Chapter 06 · Printed pages 131–137</div><h2 style="font-size:48px">Enumerations</h2><p class="dek">Give related constants a meaningful type—and keep their names and conversions under control.</p><div class="meta"><span>7 SOURCE PAGES</span><span>SCOPED ENUMS · C++11</span></div></div><div>'
    s += image(172,'“Cippi counts from one to five.” · Printed p. 131')+'</div></div>'
    s += '<div class="takeaway"><span class="mark">↗</span><div><div class="eyebrow">The chapter in one thought</div><p>Prefer enum class for related named values; choose custom representations only when they serve a real requirement.</p></div></div><p class="lead">Enumerations define distinct types with named integral values. The chapter compares classic unscoped enums with C++11 scoped enums, then covers naming, constants, underlying types, and explicit values.</p><div class="note"><strong>Source scope:</strong> The chapter introduces eight guidelines but discusses Enum.1–Enum.3 and Enum.5–Enum.8; Enum.4 is not presented here. All standalone code examples and both pictures from these pages are embedded below. Examples are independent fragments, not one combined program.</div>'
    s += part('comparison','BACKGROUND','Scoped versus unscoped',
        'Unscoped enumerators enter the enclosing scope and can implicitly convert to an integral type. Scoped enumerators live in their enum’s scope and do not implicitly convert to integers. The distinction is about scope and conversions—not whether the enum is a distinct type; both kinds are distinct enumeration types.',
        code(ex(173,'enum Color {','What are the drawbacks'),'132')+
        code(ex(173,'enum class ColorScoped {','Now you have'),'132',
             'An unscoped enum declared in a namespace does not necessarily pollute the global namespace; it introduces names into its enclosing scope. A scoped enum defaults to underlying type int. An unscoped enum without a fixed underlying type has an implementation-defined underlying integral type capable of representing its enumerators.'))
    s += part('macros','Enum.1','Use typed names rather than macros',
        'Macros are preprocessor substitutions: they have no C++ scope or type. A generic name such as RED can collide with another header. A scoped enumeration makes the domain and qualification explicit.',
        code(ex(173,'// webcolors.h')+'\n'+ex(174,'// productinfo.h','With ColorScoped'),'132–133',
             'The two incompatible macro definitions illustrate a collision and require a diagnostic when processed together without an intervening undef. Do not treat the final value as a clean, portable configuration mechanism. The book’s ColorScoped::red example illustrates name isolation, not preservation of the hexadecimal RGB value unless that value is assigned.'))
    s += part('related','Enum.2','Model a set of related constants',
        'Use one enumeration to name a domain such as weekdays. The names then belong to a meaningful type rather than being unrelated integers or macros.',
        code(ex(174,'enum class Day {','Enum.3'),'133'))
    scoped = ex(174,'// scopedEnum.cpp')+'\n'+ex(175,'void useMe(','Enum.5')
    s += part('enum-class','Enum.3','Prefer enum class',
        'Require qualification such as ColorScoped::red and keep integer conversion explicit. A switch can operate directly on the enum; static_cast exposes its numeric representation only where needed.',
        code(scoped,'133–134','This complete example requires C++11 or later and prints 0, 2, then ColorScoped::red on separate lines. A scoped enum is not a runtime validator: casts can still produce values without named enumerators. This switch intentionally has no fallback for such a value.'))
    s += part('names','Enum.5','Avoid ALL_CAPS enumerators',
        'All-capital identifiers are commonly used for macros. Choose ordinary scoped names to reduce macro collisions, even though qualification alone cannot stop preprocessor substitution.',
        code(ex(175,'enum class ColorScoped{ RED };','Of course, this rule'),'134',
             'A later token RED is still expanded by the preprocessor, even in ColorScoped::RED. The order shown permits the enum declaration itself, but the subsequent macro can break later uses. Keep this collision example separate from the other ColorScoped declarations.'))
    s += part('constants','Enum.6','Use constexpr for unrelated constants',
        'An unnamed enum is not a replacement for every compile-time constant. Separate constexpr variables communicate the intended type of each unrelated value; reserve enumerations for a coherent set.',
        code(ex(176,'// bad','Enum.7'),'135','The “bad” and “good” sections are alternatives, not declarations to place together in the same scope. constexpr variables require C++11.'))
    s += part('underlying','Enum.7','Fix the underlying type only when needed',
        'A scoped enum’s default underlying type is int. Select another integral type when storage, interoperability, or a binary representation requires it. A scoped enum can be forward-declared without enumerators because its underlying type is known.',
        code(ex(176,'// typeEnum.cpp'),'135',
             'The comments showing sizeof(Color1) == 4 and sizeof(Color2) == 1 describe a typical implementation. Portably, sizeof(Color1) == sizeof(int), while sizeof(Color2) == sizeof(char) == 1 C++ byte; a byte need not have eight bits. enum class and enum struct mean the same thing.'))
    s += part('values','Enum.8','Let values advance automatically unless a domain requires otherwise',
        'Avoid unnecessary explicit numbers that make copy-and-paste mistakes easy. A deliberate starting value can express a convention, as with January numbered 1 and the later months incrementing automatically.',
        code(ex(177,'enum class Col1','Sccoped enumerations'),'136',
             'The duplicate value for yellow and blue is legal C++; it is a logical typo in the intended model, not something the compiler must reject. Enumerations do not guarantee all named values are distinct.')+
        code(ex(177,'// enumChecksRange.cpp','The compilation of'),'136',
             'This is an intentionally rejected example on implementations where plain char has maximum value 127: the next enumerator needs 128. Plain char may instead be unsigned or wider, so failure is not portable. To demonstrate a fixed limit, use signed char and its actual numeric_limits maximum. The rule is that values must be representable in a fixed underlying type, not that scoped enums always validate arbitrary runtime values.')+
        image(177,'Figure 6.1 · Compiler diagnostic for enumerators exceeding the underlying type · Printed p. 136'))
    s += '<div class="note"><strong>Chapter 6 recap:</strong> Use enum class for related named constants. Avoid macros, unnamed catch-all enums, and macro-like names. Use constexpr for independent constants. Specify an underlying type or numeric values only when needed, and do not confuse strong typing with automatic runtime range validation.</div><p><strong>Related reading:</strong> The chapter refers to Chapter 8, “Expressions and Statements,” for more on constexpr values.</p><p style="font-size:11px;color:var(--muted)"><strong>Source:</strong> Rainer Grimm, <em>C++ Core Guidelines Explained</em>, Chapter 6, “Enumerations,” printed pp. 131–137 (PDF pp. 172–178), <code>OREGUI~1.PDF</code>. Book © 2022 Pearson Education, Inc.; Cippi © Beatrix Jaud-Grimm; Figure 6.1 Konsole screenshot © KDE, per the supplied copyright page. Summary and editorial notes are original. Code excerpts and both images are embedded in this HTML.</p><p><a href="#chapter5">↑ Chapter 5</a> &nbsp; · &nbsp; <a href="#overview">↑ Back to the beginning</a></p></section>'
    return s
