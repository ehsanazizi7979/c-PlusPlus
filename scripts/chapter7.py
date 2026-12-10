"""Chapter 7 source-grounded notes with embedded figures and code excerpts."""
import base64
from html import escape
import pymupdf


def render(doc):
    def embedded(pix, caption):
        if pix.colorspace.n != 3:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        data = base64.b64encode(pix.tobytes('png')).decode()
        return f'<figure style="margin:22px 0"><img loading="lazy" style="max-width:100%;height:auto" src="data:image/png;base64,{data}" alt="{escape(caption)}"><figcaption style="font-size:12px;color:var(--muted)">{caption}</figcaption></figure>'

    def image(page, caption):
        return embedded(pymupdf.Pixmap(doc, doc[page-1].get_images()[0][0]),caption)

    def crop(page, start, end, caption):
        p=doc[page-1]
        top=p.search_for(start)[-1].y0-8
        bottom=p.search_for(end)[-1].y0-2 if end else p.rect.height-32
        assert bottom>top, (page,top,bottom)
        return embedded(p.get_pixmap(matrix=pymupdf.Matrix(1.7,1.7),clip=pymupdf.Rect(38,top,p.rect.width-30,bottom)),caption)

    cards=[
        ('ownership','OVERVIEW · pp. 139–140','Start by identifying the owner',
         'Resources include memory, handles, sockets, processes, threads, and locks. Each has an acquisition, use, and release protocol. Value objects and RAII members provide automatic cleanup; references and raw pointers normally borrow. unique_ptr expresses exclusive ownership, shared_ptr shared ownership, and weak_ptr observation without extending the object’s lifetime.'),
        ('raii','R.1 · pp. 140–142','Tie resource cleanup to object lifetime',
         'A resource handle acquires or adopts a resource during initialization and releases it in its destructor. Scoped handles are destroyed deterministically on normal scope exit and during ordinary exception unwinding. The ResourceGuard example logs acquisition/release across a nested scope and a thrown bad_alloc; it simulates resource management rather than allocating the named memory blocks.'),
        ('scope','R.3–R.5 · pp. 143–144','Borrow explicitly and avoid unnecessary heap allocation',
         'Treat raw pointers and references as non-owning unless an interface explicitly documents otherwise. Do not delete borrowed objects. Prefer a local Gadget to manually pairing new and delete. Inner braces can shorten the lifetime of a large temporary container. Automatic lifetime does not mean no allocations: a local vector or a constructor can still allocate and throw.'),
        ('allocation','R.10–R.12 · pp. 145–148','Let a manager handle the resource immediately',
         'malloc/free manage storage, not the full construction/destruction protocol required by the Record example’s string member. Prefer containers and owning handles to naked new/delete. Adopt a resource exactly once: constructing two independent unique_ptr owners from the same raw pointer causes double deletion. Custom deleters are useful when a resource needs a nonstandard release operation.'),
        ('sequencing','R.13 · pp. 148–150','Keep allocation expressions simple',
         'Before C++17, interleaving argument evaluation could leave a raw allocation unowned if another argument threw before the first shared_ptr was constructed. Factory functions make ownership immediate. C++17 makes argument initializations indeterminately sequenced relative to one another, preventing this particular interleaving, but does not specify left-to-right argument order.'),
        ('smart','R.20–R.21 · pp. 150–153','Choose the weakest ownership mechanism that fits',
         'Use unique_ptr for exclusive dynamic ownership by default; move it when ownership must transfer. Use shared_ptr when multiple independent owners genuinely need to keep the object alive. A weak_ptr observes a shared ownership group: lock() returns an owning shared_ptr if the resource still exists, or an empty one if it has expired. Shared ownership carries control-block and reference-counting costs.'),
        ('factories','R.22–R.23 · p. 153','Prefer make_unique and make_shared',
         'Factories reduce repetition and keep construction inside an ownership-establishing operation. make_unique is available from C++14; make_shared from C++11. Implementations normally combine the shared object and control block into one allocation with make_shared, often reducing overhead. Custom deleters and specialized allocation strategies can justify different construction paths.'),
        ('cycles','R.24 · pp. 154–156','Break owning cycles with weak links',
         'Reference counts cannot reclaim a cycle of strong owners by themselves. In the Mother/Son/Daughter example, the mother-son shared_ptr cycle keeps those objects alive. The mother’s weak reference to the daughter does not keep the daughter alive, so the daughter is destroyed. Choose back-reference ownership to match the real lifetime model, rather than turning every pointer into shared_ptr.'),
        ('parameters','R.30–R.36 · pp. 156–162','Use smart-pointer parameters for ownership operations',
         'A function that only needs a Widget should usually accept Widget& or Widget*, not require a particular smart-pointer wrapper. Pass unique_ptr by value to consume ownership, and by non-const reference to reseat the caller’s handle. Pass shared_ptr by value to hold a share, by non-const reference to permit reseating, or by const reference when the function may copy it to retain ownership. A const reference does not prevent copying the shared_ptr.'),
        ('keepalive','R.37 · pp. 162–164','Hold a stable owner across borrowed calls',
         'A borrowed pointer can dangle if an indirectly accessible owning handle is reset during the call. Take a local shared_ptr copy—or accept one by value—to pin the original object while using its raw pointer. Obtain that raw pointer from the retained copy. This protects lifetime, not concurrent access to the object or to the same shared_ptr variable; separate synchronization may still be required.'),
    ]
    s='<section id="chapter7"><div class="hero"><div><div class="chapter">Part I · Chapter 07 · Printed pages 139–164</div><h2 style="font-size:45px">Resource<br>Management</h2><p class="dek">Express ownership in types, and make cleanup automatic.</p><div class="meta"><span>26 SOURCE PAGES</span><span>RAII · SMART POINTERS · LIFETIMES</span></div></div><div>'
    s+=image(180,'“Cippi maintains the garden.” · Printed p. 139')+'</div></div>'
    s+='<div class="takeaway"><span class="mark">↗</span><div><div class="eyebrow">The chapter in one thought</div><p>Know who owns each resource. Put that ownership in an RAII handle, and borrow without outliving it.</p></div></div><p class="lead">This chapter turns lifetime management into interface design: use scopes first, exclusive ownership when possible, shared ownership only when needed, and non-owning views for observation.</p><p><a href="#c7-summary">Summary</a> &nbsp; · &nbsp; <a href="#c7-table">Parameter table</a> &nbsp; · &nbsp; <a href="#c7-cautions">Code cautions</a> &nbsp; · &nbsp; <a href="#c7-figures">Figures</a> &nbsp; · &nbsp; <a href="#c7-code">Book code</a></p><div id="c7-summary">'
    for key,tag,title,body in cards:
        s+=f'<article id="c7-{key}" style="padding:24px 0;border-bottom:1px solid var(--line)"><div class="section-title"><span>{tag}</span><h3 style="margin:0;font:25px Georgia,serif">{title}</h3></div><p>{body}</p></article>'
    s+='</div><div id="c7-table" style="padding:25px 0"><h3>Smart pointers as function parameters</h3>'
    s+=crop(197,'Table 7.1',None,'Table 7.1 · Smart pointers as function parameters · Printed p. 156')
    s+='<p class="lead">Read “might retain a reference count” as “may copy the shared_ptr to retain ownership.” A shared_ptr passed by const reference does not increment the count merely by being passed, but the callee can copy it. Passing an owning pointer by value can copy or move it depending on the argument.</p></div>'
    s+='<article id="c7-cautions" class="card"><h3>Editorial cautions and corrections</h3><ul><li><strong>Scoped is not allocation-free:</strong> the book’s claim that scoped objects cannot cause bad_alloc is too broad. Constructors and members may allocate. RAII also does not guarantee destructors run after abrupt termination, std::exit for local automatic objects, or a crash.</li><li><strong>Record example (pp. 145–146):</strong> accessing a string member in malloc-provided storage without constructing Record is invalid. The example also omits cleanup of both allocations. This is not a recommended allocation pattern.</li><li><strong>Factory type mismatch (p. 148):</strong> unique_ptr&lt;MyInt&gt; cannot be initialized from make_unique&lt;int&gt;(2011). The intended fix is std::make_unique&lt;MyInt&gt;(2011).</li><li><strong>Short shared_ptr examples (p. 151):</strong> the two make_shared declarations omit semicolons before their comments. They are separate examples. weak_ptr is commonly grouped with smart pointers even though it is non-owning; lock() can return empty.</li><li><strong>Costs are not universal guarantees:</strong> unique_ptr with a stateful deleter can be larger than a raw pointer. Shared-pointer factories commonly combine allocations, but no fixed speedup follows for every workload.</li><li><strong>Ownership is not thread safety:</strong> shared_ptr keeps an object alive; it does not make accesses to the pointee safe. Concurrent mutation of the same shared_ptr object also needs the appropriate synchronization or atomic facility.</li><li><strong>Expected compile failures (pp. 160–161):</strong> sink(uniqPtr) tries to copy a unique_ptr; reseat(std::move(uniqPtr)) cannot bind to a non-const lvalue reference. Remove the intentionally erroneous calls before treating those examples as runnable programs.</li><li><strong>Const shared_ptr reference (p. 162):</strong> the prose says the function cannot extend lifetime, but it can copy the handle. That is precisely the ownership-retention use case described in Table 7.1.</li><li><strong>R.37 type error (pp. 162–163):</strong> oldFunc takes Widget*, but the calls pass *shaPtr, a Widget&amp;. Use a stable local copy, auto keepAlive = shaPtr;, then oldFunc(keepAlive.get());. Ensure it is non-null if required. This “aliased handle” discussion is distinct from the shared_ptr aliasing-constructor feature.</li><li><strong>Undefined behavior and leaks:</strong> double-owner and unconstructed-object programs are demonstrations, not code to execute. Screenshot output is only one observation. Factory exception safety means no leak from that allocation—not that constructors have no external side effects.</li></ul></article>'
    s+='<div id="c7-figures" style="padding-top:25px"><h3>Original numbered figures</h3>'
    for page,num,title in [(183,1,'Resource Acquisition Is Initialization'),(187,2,'Undefined behavior causes a core dump'),(189,3,'Two owners with std::unique_ptr'),(194,4,'Moving a std::unique_ptr')]:
        s+=f'<details class="card" style="margin:12px 0"><summary>Figure 7.{num} · {title}</summary>'+image(page,f'Figure 7.{num} · {title} · Printed p. {page-41}')+'</details>'
    # Figure 7.5 is vector artwork, not an embedded raster image.
    s+='<details class="card" style="margin:12px 0"><summary>Figure 7.5 · Cycles of smart pointers</summary>'+crop(195,'weak_ptr','Figure 7.5','Figure 7.5 · Cycles of smart pointers · Printed p. 154')+'</details>'
    for page,num,title in [(197,6,'Cycles of smart pointers'),(200,7,'Lifetime semantics of smart pointers')]:
        s+=f'<details class="card" style="margin:12px 0"><summary>Figure 7.{num} · {title}</summary>'+image(page,f'Figure 7.{num} · {title} · Printed p. {page-41}')+'</details>'
    s+='</div><div id="c7-code" style="padding-top:25px"><h3>Book code by source page</h3><p class="lead">Selectable standalone monospaced excerpts from printed pp. 139–164. Expand consecutive pages for continued listings. Original printed line numbers and errors are retained, with cautions above; these panels are not one combined program. Inline tokens in prose are summarized rather than presented as independent code.</p>'
    count=0
    for idx in range(179,205):
        lines=[]
        for block in doc[idx].get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                spans=line['spans'];mono=[sp for sp in spans if 'Cousine' in sp['font'] or 'Courier' in sp['font']]
                chars=sum(len(sp['text'].strip()) for sp in spans)
                if mono and sum(len(sp['text'].strip()) for sp in mono)/max(chars,1)>=.65:
                    lines.append(line)
        if not lines:continue
        count+=1;lines.sort(key=lambda l:(round(l['bbox'][1],1),l['bbox'][0]));left=min(l['bbox'][0] for l in lines)
        groups=[];current=[];previous=None
        for line in lines:
            y=line['bbox'][1]
            if previous is not None and y-previous>30:groups.append(current);current=[]
            if previous is not None and current and y-previous>18:current.append('')
            font=next(sp for sp in line['spans'] if 'Cousine' in sp['font'] or 'Courier' in sp['font'])
            indent=max(0,round((line['bbox'][0]-left)/(font['size']*.6)))
            current.append(' '*indent+''.join(sp['text'] for sp in line['spans']));previous=y
        if current:groups.append(current)
        s+=f'<details class="card" style="margin:12px 0"><summary>Printed page {idx-40} · PDF page {idx+1} · Code excerpts</summary>'
        for group in groups:s+='<div class="code-box"><div class="code-head"><span>Book excerpt · p. '+str(idx-40)+'</span></div><pre><code>'+escape('\n'.join(group))+'</code></pre></div>'
        s+='</details>'
    s+=f'</div><p class="eyebrow">Code excerpts from {count} source pages · 7 figures + opening illustration + parameter table</p>'
    s+='<div class="note"><strong>Chapter 7 recap:</strong> Use RAII and scopes. Adopt allocations immediately. Prefer unique ownership, share only when required, and use weak links to break cycles. Let parameter types state whether a function borrows, consumes, shares, or reseats ownership. Hold a stable owner when callbacks could invalidate a borrowed resource.</div><p><strong>Related reading:</strong> These rules refine Chapter 4’s input/output and ownership parameter-passing guidance and overlap with Chapter 3’s pointer/reference interface rules.</p><p style="font-size:11px;color:var(--muted)"><strong>Source:</strong> Rainer Grimm, <em>C++ Core Guidelines Explained</em>, Chapter 7, “Resource Management,” printed pp. 139–164 (PDF pp. 180–205), <code>OREGUI~1.PDF</code>. Book © 2022 Pearson Education, Inc.; Cippi illustration © Beatrix Jaud-Grimm; Figures 7.1–7.4, 7.6–7.7 Konsole screenshots © KDE, per the supplied copyright page. Summary and editorial notes are original. All figures, the original table, and code excerpts are embedded.</p><p><a href="#chapter6">↑ Chapter 6</a> &nbsp; · &nbsp; <a href="#overview">↑ Back to the beginning</a></p></section>'
    return s
