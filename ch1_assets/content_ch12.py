"""Chapter 12 (Coroutines and Lazy Generators, pp. 385–438) of C++ High
Performance, 2nd Edition — section content for the chapter1-summary.html build."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

FIGS12 = {
    "__FIG_12_1_SUBCHAIN__": os.path.join(HERE, "fig12_1_subchain.png"),
    "__FIG_12_2_SUSPEND__": os.path.join(HERE, "fig12_2_suspend.png"),
    "__FIG_12_3_REGS__": os.path.join(HERE, "fig12_3_regs.png"),
    "__FIG_12_4_STACK__": os.path.join(HERE, "fig12_4_stack.png"),
    "__FIG_12_5_SIDESTACK__": os.path.join(HERE, "fig12_5_side_stack.png"),
    "__FIG_12_6_FRAME__": os.path.join(HERE, "fig12_6_frame.png"),
    "__FIG_12_7_SUSPENDED__": os.path.join(HERE, "fig12_7_suspended.png"),
    "__FIG_12_8_RESUME__": os.path.join(HERE, "fig12_8_resume.png"),
    "__FIG_12_9_DEALLOC__": os.path.join(HERE, "fig12_9_dealloc.png"),
    "__FIG_12_10_CALLER__": os.path.join(HERE, "fig12_10_caller.png"),
    "__FIG_12_11_RESUMABLE__": os.path.join(HERE, "fig12_11_resumable.png"),
    "__FIG_12_12_ITER__": os.path.join(HERE, "fig12_12_iter.png"),
    "__FIG_12_13_COMM__": os.path.join(HERE, "fig12_13_comm.png"),
    "__FIG_12_14_INVERTED__": os.path.join(HERE, "fig12_14_inverted.png"),
    "__FIG_12_15_INTERSECT__": os.path.join(HERE, "fig12_15_intersect.png"),
    "__FIG_12_16_GAP__": os.path.join(HERE, "fig12_16_gap.png"),
    "__FIG_12_17_BYTES__": os.path.join(HERE, "fig12_17_bytes.png"),
    "__FIG_12_18_VARBYTE__": os.path.join(HERE, "fig12_18_varbyte.png"),
}


def _embed_image(path: str) -> str:
    with open(path, "rb") as f:
        data = f.read()
    import base64
    return "data:image/png;base64,%s" % base64.b64encode(data).decode("ascii")


CH12_BODY = r"""<section id="ch12-overview">
<h2>136 · Chapter 12 overview — Coroutines and Lazy Generators (p. 385)</h2>
<p><strong>What the chapter is about.</strong> "Computing has become a world of
waiting" — languages need a way to <em>express waiting</em>: suspend the current flow,
hand execution to another flow, and come back when a network request, a click, or a
slow memory access is ready. <strong>Coroutines allow us to do that.</strong></p>
<p>C++20 coroutines get little standard-library support (full support was targeted for
C++23), so this chapter <em>implements</em> the general abstractions itself — for
learning, not as production code. The chapter's four parts:</p>
<ul>
<li><strong>General theory</strong> — stackful vs stackless coroutines and how the
compiler transforms them onto the CPU;</li>
<li><strong>Stackless C++20 coroutines</strong> — <code>co_await</code>,
<code>co_yield</code>, <code>co_return</code> demonstrated;</li>
<li><strong>The abstractions</strong> needed to use them as <em>generators</em>;</li>
<li><strong>Real-world examples</strong> — composable, lazily-evaluated components
(the next chapter continues with asynchronous applications).</li>
</ul>
</section>

<section id="ch12-motivating">
<h2>137 · A few motivating examples (pp. 386–388)</h2>
<p>Yield-expressions implement <strong>generators</strong> — objects that produce
sequences <em>lazily</em>:</p>
<div class="code"><span class="code-label">Listing 12.1 — iota + take_until generators (book pp. 386–387)</span><pre><code>auto iota(int start) -&gt; Generator&lt;int&gt; {
  for (int i = start; i &lt; std::numeric_limits&lt;int&gt;::max(); ++i) {
    co_yield i;
  }
}
auto take_until(Generator&lt;int&gt;&amp; gen, int value) -&gt; Generator&lt;int&gt; {
  for (auto v : gen) {
    if (v == value) {
      co_return;
    }
    co_yield v;
  }
}
int main() {
  auto i = iota(2);
  auto t = take_until(i, 5);
  for (auto v : t) {          // Pull values
    std::cout &lt;&lt; v &lt;&lt; ", ";
  }
  return 0;
}
// Prints: 2, 3, 4</code></pre></div>
<p>The second classic use: <strong>asynchronous tasks</strong> —
<code>co_await</code> waits for something <em>without blocking</em> the current
thread:</p>
<div class="code"><span class="code-label">Listing 12.2 — async echo server sketch (book p. 387)</span><pre><code>auto tcp_echo_server() -&gt; Task&lt;&gt; {
  char data[1024];
  for (;;) {
    size_t n = co_await async_read(socket, buffer(data));
    co_await async_write(socket, buffer(data, n));
  }
}</code></pre></div>
<p>(<code>Task</code>, sockets, and async I/O arrive in Chapter 13.) If these look like
magic — that's expected; the chapter builds up to them. If you already know
stackful/stackless, some usage examples may feel trivial, and our terminology may
differ from yours.</p>
</section>

<section id="ch12-abstraction">
<h2>138 · The coroutine abstraction (pp. 388–391)</h2>
<p>The idea is 60+ years old; here the C++ standard's terminology. A
<strong>subroutine</strong> (ordinary function) is <em>started</em> by a call and
<em>stops</em> when it returns — the call chain is <strong>strictly nested</strong>:
<code>f()</code> cannot return to <code>main()</code> until <code>g()</code> has
returned:</p>
<figure class="fig"><img src="__FIG_12_1_SUBCHAIN__" alt="Figure 12.1" loading="lazy">
<figcaption><strong>Figure 12.1</strong> — A chain of subroutine calls and returns
(book p. 389).</figcaption></figure>
<div class="code"><span class="code-label">Listing 12.3 — coroutine pseudo-code with suspend points (book pp. 389–390)</span><pre><code>// Pseudo code
auto coroutine() {
  value = 10;
  await something;        // Suspend/Resume point
  // ...
  yield value++;          // Suspend/Resume point
  yield value++;          // Suspend/Resume point
  // ...
  return;
}
auto res = coroutine();    // Call
res.resume();              // Resume</code></pre></div>
<p><strong>Coroutines can also be suspended (paused) and resumed.</strong> Local
variable state is <em>preserved while suspended</em> — per invocation, not shared like
statics. C++ marks explicit suspend points with <code>co_await</code> and
<code>co_yield</code>:</p>
<figure class="fig"><img src="__FIG_12_2_SUSPEND__" alt="Figure 12.2" loading="lazy">
<figcaption><strong>Figure 12.2</strong> — A coroutine invocation can suspend and
resume, maintaining internal state (book p. 390).</figcaption></figure>
<div class="note"><strong>Terminology (book p. 390):</strong> <em>call vs resume</em>
and <em>suspend vs return</em> mean completely different things. Calling creates a new
instance; resuming continues a suspended one; <strong>returning destroys the instance
forever</strong>. Subroutines are a specialization of coroutines that cannot suspend.</div>
</section>

<section id="ch12-cpu">
<h2>139 · Executing on the CPU: registers, instructions, the stack (pp. 391–393)</h2>
<p>A very simplified x86-like CPU model. The CPU keeps the address of the current
instruction in the <strong>program counter (PC)</strong>; the <strong>stack pointer
(SP)</strong> marks the top of the call stack — allocating stack memory is just
updating SP. Registers are the fastest storage in the machine:</p>
<figure class="fig"><img src="__FIG_12_3_REGS__" alt="Figure 12.3" loading="lazy">
<figcaption><strong>Figure 12.3</strong> — A CPU with registers (book p. 392).</figcaption></figure>
<div class="code"><span class="code-label">Listing 12.4 — toy instructions (book pp. 392–393)</span><pre><code>add 73, R1   // Add 73 to the value stored in R1
mov SP, R2   // Copy the stack pointer address to R2
mov R2, [R1] // Copy value of R2 to memory address stored in R1
push R1      // Push value of R1 to the top of the stack
pop R2       // Pop value from the stack into R2
jump R3      // Set the program counter to the address in R3</code></pre></div>
<p><strong>User vs kernel mode:</strong> <code>std::puts()</code> needs a system call —
transitioning between modes is <em>expensive</em> because the entire processor state
(all registers) must be saved to memory so it can be resumed later.</p>
</section>

<section id="ch12-callret">
<h2>140 · Call and return (pp. 393–395)</h2>
<p>What a call must arrange: jumping, passing parameters (registers and/or stack),
allocating locals, placing the return value where the caller expects it (typically a
dedicated register), and restoring registers. The exact protocol is the
<strong>calling convention</strong> — a major part of the <strong>ABI</strong>.</p>
<p>Each call creates a <strong>call frame</strong> containing: parameters, local
variables, a snapshot of registers to restore, a <strong>return address</strong> back
to the caller, and an optional frame pointer for debuggers. Because subroutines are
strictly nested, call frames live efficiently on the stack:</p>
<figure class="fig"><img src="__FIG_12_4_STACK__" alt="Figure 12.4" loading="lazy">
<figcaption><strong>Figure 12.4</strong> — A call stack with multiple call frames; the
right-hand frame is a zoomed-in single call frame (book p. 394).</figcaption></figure>
<p>On return: jump to the return address, restore mutated registers, pop the frame —
except the PC has moved on, and the return value sits in its register.</p>
</section>

<section id="ch12-suspendresume">
<h2>141 · Suspend and resume — the coroutine frame (pp. 395–399)</h2>
<p>When a coroutine suspends, its call frame <strong>cannot be popped</strong> — we
still need local values (say <code>x</code>) and the resume location. That information
goes into a <strong>coroutine frame</strong>. Where it lives defines the flavor:</p>
<ul>
<li><strong>Stackful</strong> coroutines have a separate <em>side stack</em> (like a
thread) holding the coroutine frame <em>and</em> nested call frames — suspension from
nested frames is possible:</li>
</ul>
<figure class="fig"><img src="__FIG_12_5_SIDESTACK__" alt="Figure 12.5" loading="lazy">
<figcaption><strong>Figure 12.5</strong> — Each stackful coroutine call creates a side
stack with its own stack pointer (book p. 396).</figcaption></figure>
<ul>
<li><strong>Stackless</strong> coroutines store the frame elsewhere (usually the
<em>heap</em>) and use the current thread's stack for nested calls. The caller creates
its call frame <em>without knowing</em> it's calling a coroutine — so the coroutine
must copy parameters/registers into its own frame when called:</li>
</ul>
<figure class="fig"><img src="__FIG_12_6_FRAME__" alt="Figure 12.6" loading="lazy">
<figcaption><strong>Figure 12.6</strong> — A stackless coroutine's separate (usually
heap) frame holds the resumable state (book p. 396).</figcaption></figure>
<figure class="fig"><img src="__FIG_12_7_SUSPENDED__" alt="Figure 12.7" loading="lazy">
<figcaption><strong>Figure 12.7</strong> — A suspended coroutine: the stack frame is
popped, the coroutine frame lives on, and a handle is returned (book p. 397).</figcaption></figure>
<figure class="fig"><img src="__FIG_12_8_RESUME__" alt="Figure 12.8" loading="lazy">
<figcaption><strong>Figure 12.8</strong> — Resuming creates a fresh call frame for the
resume call, which uses the handle to continue at the stored suspend point (book
p. 398).</figcaption></figure>
<figure class="fig"><img src="__FIG_12_9_DEALLOC__" alt="Figure 12.9" loading="lazy">
<figcaption><strong>Figure 12.9</strong> — The coroutine frame is deallocated when the
coroutine returns (book p. 398).</figcaption></figure>
<p>Key consequence: a suspended <em>stackless</em> coroutine cannot have nested call
frames left on the stack — the caller's frame must be on top when control transfers
back.</p>
</section>

<section id="ch12-stacklessvsful">
<h2>142 · Stackless vs stackful — performance cost (pp. 399–402)</h2>
<p><strong>Stackful</strong> coroutines are also called <em>fibers</em> (Go calls them
<em>goroutines</em>). Two big differences from OS threads: the kernel doesn't schedule
them (no kernel-mode switch), and switching is <strong>cooperative</strong> — a running
fiber keeps running until it hands control to a manager (OS threads are typically
<em>preemptive</em>). User-level/green threads are the wider family (Java threads:
preemptive user-level).</p>
<p><strong>Stackless</strong> coroutines pair naturally with <strong>state machines</strong>
— mutually transformable; great for parsing, gesture recognition, and I/O
multiplexing, "in terms of expressiveness and performance".</p>
<p><strong>Memory footprint:</strong> stackful needs <em>frame + a whole side stack</em>
(per-coroutine dynamic allocation, often thread-sized; Go moved from segmented to
growing contiguous stacks); stackless needs only <em>one frame allocation at call
time</em> (never on suspend/resume).</p>
<p><strong>Context switching:</strong> coroutine switches are much cheaper than
process/thread switches (no kernel mode, no cache-invalidating system calls); between
the two flavors, stackless wins generally — "resuming a stackless coroutine is
comparable to a normal function call". Both flavors have valid use cases.</p>
<p><strong>Recap (pp. 401–402):</strong> coroutines are functions that can suspend and
resume; suspended ones must keep their frame alive; compilers optimize stackless
coroutines well; stackful ≈ non-preemptive user-level threads; stackless ≈ state
machines written imperatively with <code>await</code>/<code>yield</code>.</p>
</section>

<section id="ch12-in-cpp">
<h2>143 · Coroutines in C++ (pp. 402–404)</h2>
<p>C++20 standardized <strong>stackless</strong> coroutines (third-party
<em>Boost.Fiber</em> covers stackful back to C++11). Design goals:</p>
<ul>
<li><strong>Scalable</strong> — tiny memory overhead; far more coroutines alive than
threads;</li>
<li><strong>Efficient switching</strong> — suspend/resume ≈ ordinary function
call;</li>
<li><strong>Highly flexible</strong> — <strong>15+ customization points</strong>
(developers decide behaviors other languages hard-code, e.g. suspend-on-call vs run-to-
first-suspend);</li>
<li><strong>No exceptions required</strong> — usable with exceptions off (embedded /
real-time).</li>
</ul>
<p><strong>What's in the standard:</strong> language keywords
<code>co_await</code> (suspend), <code>co_yield</code> (yield + suspend),
<code>co_return</code> (complete, optionally with a value); library header
<code>&lt;coroutine&gt;</code> with <code>std::coroutine_handle</code>,
<code>std::suspend_never</code>, <code>std::suspend_always</code>, and
<code>std::coroutine_traits</code> — "the absolute minimum". <code>task</code>,
<code>generator</code>, <code>sync_wait()</code>, <code>when_all()</code> were left to
proposals (C++23). For production, the book points to <strong>CppCoro</strong> by Lewis
Baker (github.com/lewissbaker/cppcoro); we build simplified versions for learning.</p>
</section>

<section id="ch12-whatiscoro">
<h2>144 · What makes a C++ function a coroutine? (pp. 404–406)</h2>
<p>A function is a coroutine iff its <strong>body</strong> contains
<code>co_await</code>, <code>co_yield</code>, or <code>co_return</code> (callers need
not know!). Restrictions:</p>
<ul>
<li>no variadic arguments (<code>f(const char*...)</code>);</li>
<li>no <code>auto</code>/concept return type;</li>
<li>not <code>constexpr</code>;</li>
<li>constructors/destructors cannot be coroutines;</li>
<li><code>main()</code> cannot be a coroutine.</li>
</ul>
<p>Once detected, the compiler associates machinery with the function:</p>
<figure class="fig"><img src="__FIG_12_10_CALLER__" alt="Figure 12.10" loading="lazy">
<figcaption><strong>Figure 12.10</strong> — Relationship between a coroutine and its
caller (book p. 405).</figcaption></figure>
<ul>
<li><strong>Return Object</strong> — what the coroutine returns (e.g. generator/task);
the caller's interface; delegates to the handle;</li>
<li><strong>Coroutine Handle</strong> — non-owning handle to the state; resume and
destroy;</li>
<li><strong>Coroutine State</strong> (frame) — opaque; holds everything to resume,
<em>including the Promise</em>;</li>
<li><strong>Promise</strong> — the channel the coroutine talks to via the keywords;
neither side accesses it directly.</li>
</ul>
</section>

<section id="ch12-minimal">
<h2>145 · A minimal but complete example (pp. 406–408)</h2>
<div class="code"><span class="code-label">Listing 12.5 — the coroutine and its caller (book p. 406)</span><pre><code>auto coroutine() -&gt; Resumable {    // Initial suspend
  std::cout &lt;&lt; "3 ";
  co_await std::suspend_always{};  // Suspend (explicit)
  std::cout &lt;&lt; "5 ";
}                                  // Final suspend then return

int main() {
  std::cout &lt;&lt; "1 ";
  auto resumable = coroutine(); // Create coroutine state
  std::cout &lt;&lt; "2 ";
  resumable.resume();           // Resume
  std::cout &lt;&lt; "4 ";
  resumable.resume();           // Resume
  std::cout &lt;&lt; "6 ";
}                               // Destroy coroutine state
// Outputs: 1 2 3 4 5 6</code></pre></div>
<p>The return object owns the handle; the promise wires everything together:</p>
<div class="code"><span class="code-label">Listing 12.6 — Resumable + Promise (book pp. 406–407)</span><pre><code>class Resumable {                // The return object
  struct Promise { /*...*/ };    // Nested class, see below
  std::coroutine_handle&lt;Promise&gt; h_;
  explicit Resumable(std::coroutine_handle&lt;Promise&gt; h) : h_{h} {}

public:
  using promise_type = Promise;
  Resumable(Resumable&amp;&amp; r) : h_{std::exchange(r.h_, {})} {}
  ~Resumable() { if (h_) { h_.destroy(); } }
  bool resume() {
    if (!h_.done()) { h_.resume(); }
    return !h_.done();
  }
};

struct Promise {
  Resumable get_return_object() {
    using Handle = std::coroutine_handle&lt;Promise&gt;;
    return Resumable{Handle::from_promise(*this)};
  }
  auto initial_suspend() { return std::suspend_always{}; }
  auto final_suspend() noexcept { return std::suspend_always{}; }
  void return_void() {}
  void unhandled_exception() { std::terminate(); }
};</code></pre></div>
<figure class="fig"><img src="__FIG_12_11_RESUMABLE__" alt="Figure 12.11" loading="lazy">
<figcaption><strong>Figure 12.11</strong> — The functions/coroutines and objects of the
Resumable example (book p. 408).</figcaption></figure>
</section>

<section id="ch12-parts">
<h2>146 · The return object and the promise type (pp. 408–410)</h2>
<p><strong>Resumable</strong> is move-only and owns the handle (cleared via
<code>std::exchange</code> on move); destruction destroys the coroutine if still
owned; <code>resume()</code> delegates to the handle. Why
<code>using promise_type = Promise</code>? The compiler resolves the promise through
<code>std::coroutine_traits&lt;T&gt;</code> (T = return type) — the default
implementation looks for a public <code>promise_type</code> member in T.</p>
<p><strong>The Promise</strong> is the coroutine controller — the compiler inserts its
calls (never call them yourself):</p>
<ul>
<li><code>get_return_object()</code> — produces the return object;</li>
<li><code>initial_suspend()</code>/<code>final_suspend()</code> — behavior at creation
and at the end (ours: always suspend);</li>
<li><code>return_void()</code> (or <code>return_value(T)</code>) — what
<code>co_return</code> does;</li>
<li><code>unhandled_exception()</code> — escapes from the body (ours:
<code>std::terminate()</code>, better handling later).</li>
</ul>
</section>

<section id="ch12-awaitables">
<h2>147 · Awaitable types (p. 410)</h2>
<p><code>co_await</code> takes an <strong>awaitable</strong>. The two trivial standard
ones differ only in one line — <code>await_ready()</code>:</p>
<div class="code"><span class="code-label">Listing 12.7 — std::suspend_always vs std::suspend_never (book p. 410)</span><pre><code>struct std::suspend_always {
  constexpr bool await_ready() const noexcept { return false; }  // never ready
  constexpr void await_suspend(coroutine_handle&lt;&gt;) const noexcept {}
  constexpr void await_resume() const noexcept {}
};

struct std::suspend_never {
  constexpr bool await_ready() const noexcept { return true; }   // always ready
  constexpr void await_suspend(coroutine_handle&lt;&gt;) const noexcept {}
  constexpr void await_resume() const noexcept {}
};</code></pre></div>
<p>Never ready ⇒ always suspend. Custom awaitables (delays, channels, I/O) come in
Chapter 13 — these two suffice for now.</p>
</section>

<section id="ch12-alloc">
<h2>148 · Passing the coroutine around &amp; allocating the state (pp. 411–413)</h2>
<div class="code"><span class="code-label">Listing 12.8 — move it, even to another thread (book p. 411)</span><pre><code>auto coroutine() -&gt; Resumable {
  std::cout &lt;&lt; "c1 ";
  co_await std::suspend_always{};
  std::cout &lt;&lt; "c2 ";
}
auto coro_factory() {                 // Create and return a coroutine
  auto res = coroutine();
  return res;
}
int main() {
  auto r = coro_factory();
  r.resume();                         // Resume from main
  auto t = std::jthread{[r = std::move(r)]() mutable {
    using namespace std::chrono_literals;
    std::this_thread::sleep_for(2s);
    r.resume();                       // Resume from thread
  }};
}</code></pre></div>
<p><strong>Allocation.</strong> The state starts at invocation and dies at
<code>co_return</code> (or explicit destroy). It is <em>normally heap-allocated</em>
via <code>operator new</code> — but the compiler may <strong>elide</strong> the
allocation by inlining the state into the caller's frame, if the lifetime is strictly
nested and the body is visible (virtual calls / other translation units defeat this).
No guarantees — so real-time code can't assume zero allocations. You can observe the
allocation with a class-level <code>operator new</code> on the promise:</p>
<div class="code"><span class="code-label">Listing 12.9 — watch the frame allocation (book p. 412)</span><pre><code>struct Promise {
  /* Same as before ... */
  static void* operator new(std::size_t sz) {
    std::cout &lt;&lt; "custom new for size " &lt;&lt; sz &lt;&lt; '\n';
    return ::operator new(sz);
  }
  static void operator delete(void* ptr) {
    std::cout &lt;&lt; "custom delete called\n";
    ::operator delete(ptr);
  }
};</code></pre></div>
<div class="note"><strong>Linker trick (book p. 412):</strong> declare
<code>operator new</code>/<code>delete</code> on the promise but leave them
<em>undefined</em> — if the compiler ever inserts an allocation, the program fails to
<em>link</em>.</div>
</section>

<section id="ch12-dangling">
<h2>149 · Avoiding dangling references — parameters (pp. 413–415)</h2>
<p>The frame copies what would live on the stack — but <strong>a copied reference is
still just a reference</strong>. The usual "pass expensive things by <code>const
&amp;</code>" guideline becomes a trap:</p>
<div class="code"><span class="code-label">Listing 12.10 — UB: reference outlives its referent (book pp. 413–414)</span><pre><code>auto coroutine(const std::string&amp; str) -&gt; Resumable {
  std::cout &lt;&lt; str;
  co_return;
}
auto coro_factory() {
  auto str = std::string{"ABC"};
  auto res = coroutine(str);   // frame stores a REFERENCE
  return res;                  // str dies here!
}
int main() {
  auto coro = coro_factory();
  coro.resume();               // Undefined behavior
}</code></pre></div>
<p>Same failure mode as a lambda capturing <code>[&amp;str]</code> and escaping (Chapter
2's warning again). <strong>The fix: pass by value</strong> — the whole object lands
safely in the coroutine frame:</p>
<div class="code"><span class="code-label">Listing 12.11 — by value: safe (book p. 414)</span><pre><code>auto coroutine(std::string str) -&gt; Resumable {  // OK, by value!
  std::cout &lt;&lt; str;
  co_return;
}
auto coro_factory() {
  auto str = std::string{"ABC"};
  auto res = coroutine(str);   // frame stores a COPY
  return res;
}
int main() {
  auto coro = coro_factory();
  coro.resume();               // OK!
}</code></pre></div>
</section>

<section id="ch12-members">
<h2>150 · Member-function coroutines &amp; coroutine lambdas (pp. 415–418)</h2>
<p>A member function can be a coroutine — but <strong>the coroutine does not keep its
object alive</strong>:</p>
<div class="code"><span class="code-label">Listing 12.12 — Widget member coroutine (book p. 415)</span><pre><code>struct Widget {
  auto coroutine() -&gt; Resumable {       // A member function
    std::cout &lt;&lt; i_++ &lt;&lt; " ";           // Access data member
    co_await std::suspend_always{};
    std::cout &lt;&lt; i_++ &lt;&lt; " ";
  }
  int i_{};
};
int main() {
  auto w = Widget{99};
  auto coro = w.coroutine();
  coro.resume();
  coro.resume();
}
// Prints: 99 100</code></pre></div>
<p>Safe only while <code>w</code> lives. A factory that returns the coroutine while
<code>Widget</code> is a local → <strong>UB</strong> ("two objects with distinct
lifetimes, one referencing the other without any ownership").</p>
<p><strong>Coroutine lambdas:</strong> the coroutine is really
<code>operator()()</code> of the closure class — same lifetime rules. The nastiest
case is an <strong>immediately-invoked</strong> lambda:</p>
<div class="code"><span class="code-label">Listing 12.13 — IIFE coroutine: the closure dies at once (book pp. 416–417)</span><pre><code>auto coro = [i = 0]() mutable -&gt; Resumable {
  std::cout &lt;&lt; i++;
  co_await std::suspend_always{};
  std::cout &lt;&lt; i++;
}();               // Invoke lambda immediately — closure is a
coro.resume();     // temporary, destroyed at the end of the
coro.resume();     // full expression → Undefined behavior!</code></pre></div>
<div class="note"><strong>Guidelines (book p. 418):</strong> (1) accept coroutine
arguments <strong>by value</strong> unless you have good reasons not to; (2) for
member/lifetime coroutines, the <em>caller</em> must keep the owning object alive —
the frame never stores it.</div>
</section>

<section id="ch12-errors">
<h2>151 · Handling errors &amp; customization points (pp. 418–419)</h2>
<p>Errors don't have to be exceptions: a coroutine can throw, or return error codes
through yielded/returned values. With exceptions, the compiler wraps the body so the
promise's <code>unhandled_exception()</code> runs inside a catch —
<code>std::current_exception()</code> captures it as a
<code>std::exception_ptr</code> for later rethrow (Chapter 13 uses this).</p>
<p><strong>Why 15+ customization points?</strong> (1) <strong>Generality</strong> —
almost no assumptions are baked in; library writers shape
<code>co_await</code>/<code>co_yield</code>/<code>co_return</code> behavior. (2)
<strong>Efficiency</strong> — e.g. <code>await_ready()</code> returning
<code>true</code> skips an unnecessary suspension when the value is already computed.
We're exposed to them only because the standard ships almost no coroutine types beyond
<code>std::coroutine_handle</code>.</p>
</section>

<section id="ch12-generator">
<h2>152 · Implementing a generator (pp. 419–423)</h2>
<p>A <strong>generator</strong> is a coroutine that <em>yields values</em> to its
caller — an iterator that <em>produces</em> values instead of walking a container.
Three coupled components (based on CppCoro's generator):</p>
<ul>
<li><strong>Generator</strong> — the return object;</li>
<li><strong>Promise</strong> — the controller (stores the yielded value);</li>
<li><strong>Iterator</strong> — the client-facing interface.</li>
</ul>
<figure class="fig"><img src="__FIG_12_12_ITER__" alt="Figure 12.12" loading="lazy">
<figcaption><strong>Figure 12.12</strong> — Relationships between Iterator, Generator,
Promise, and the coroutine state (book p. 420).</figcaption></figure>
<div class="code"><span class="code-label">Listing 12.14 — the Generator return object (book p. 420)</span><pre><code>template &lt;typename T&gt;
class Generator {
  struct Promise { /* ... */ };   // See below
  struct Sentinel {};
  struct Iterator { /* ... */ };  // See below

  std::coroutine_handle&lt;Promise&gt; h_;
  explicit Generator(std::coroutine_handle&lt;Promise&gt; h) : h_{h} {}
public:
  using promise_type = Promise;
  Generator(Generator&amp;&amp; g) : h_(std::exchange(g.h_, {})) {}
  ~Generator() { if (h_) { h_.destroy(); } }
  auto begin() {
    h_.resume();                 // run to first yield
    return Iterator{h_};
  }
  auto end() { return Sentinel{}; }
};</code></pre></div>
<div class="code"><span class="code-label">Listing 12.15 — the Iterator (book p. 421)</span><pre><code>struct Iterator {
  using iterator_category = std::input_iterator_tag;
  using value_type = T;
  using difference_type = ptrdiff_t;
  using pointer = T*;
  using reference = T&amp;;

  std::coroutine_handle&lt;Promise&gt; h_;  // Data member

  Iterator&amp; operator++() {
    h_.resume();                  // increment == resume
    return *this;
  }
  void operator++(int) { (void)operator++(); }
  T operator*() const { return h_.promise().value_; }  // current value
  bool operator==(Sentinel) const { return h_.done(); }
};</code></pre></div>
<div class="code"><span class="code-label">Listing 12.16 — the Promise (book p. 422)</span><pre><code>struct Promise {
  T value_;                       // last co_yield'ed value
  auto get_return_object() -&gt; Generator {
    using Handle = std::coroutine_handle&lt;Promise&gt;;
    return Generator{Handle::from_promise(*this)};
  }
  auto initial_suspend() { return std::suspend_always{}; }
  auto final_suspend() noexcept { return std::suspend_always{}; }
  void return_void() {}
  void unhandled_exception() { throw; }
  auto yield_value(T&amp;&amp; value) {
    value_ = std::move(value);
    return std::suspend_always{};
  }
  auto yield_value(const T&amp; value) {
    value_ = value;
    return std::suspend_always{};
  }
};</code></pre></div>
<p>The iterator delegates: dereference → promise's <code>value_</code>; increment →
resume; compare → <code>handle.done()</code>. That's everything:</p>
<figure class="fig"><img src="__FIG_12_13_COMM__" alt="Figure 12.13" loading="lazy">
<figcaption><strong>Figure 12.13</strong> — The caller communicates with Generator and
Iterator to retrieve values from the coroutine (book p. 423).</figcaption></figure>
</section>

<section id="ch12-usinggen">
<h2>153 · Using the Generator class (pp. 423–425)</h2>
<p>Small <em>composable</em> generators (inspired by Gor Nishanov's CppCon 2016 talk):</p>
<div class="code"><span class="code-label">Listing 12.17 — seq / take_until / add (book pp. 423–424)</span><pre><code>template &lt;typename T&gt;
auto seq() -&gt; Generator&lt;T&gt; {
  for (T i = {};; ++i) {
    co_yield i;
  }
}
template &lt;typename T&gt;
auto take_until(Generator&lt;T&gt;&amp; gen, T value) -&gt; Generator&lt;T&gt; {
  for (auto&amp;&amp; v : gen) {
    if (v == value) {
      co_return;
    }
    co_yield v;
  }
}
template &lt;typename T&gt;
auto add(Generator&lt;T&gt;&amp; gen, T adder) -&gt; Generator&lt;T&gt; {
  for (auto&amp;&amp; v : gen) {
    co_yield v + adder;
  }
}

int main() {
  auto s = seq&lt;int&gt;();
  auto t = take_until&lt;int&gt;(s, 10);
  auto a = add&lt;int&gt;(t, 3);
  int sum = 0;
  for (auto&amp;&amp; v : a) {
    sum += v;
  }
  return sum; // returns 75
}</code></pre></div>
<p><strong>Lazily evaluated</strong> — nothing runs until the loop pulls values. And
the punchline: optimized Clang 10 assembly for the <em>entire program</em>:</p>
<div class="code"><span class="code-label">Listing 12.18 — the whole program, optimized away (book p. 424)</span><pre><code>main:  # @main
mov  eax, 75
ret</code></pre></div>
<p>The compiler evaluated the whole generator chain <strong>at compile time</strong>.
The generator also satisfies range algorithms:</p>
<div class="code"><span class="code-label">Listing 12.19 — ranges::includes over the generator (book p. 425)</span><pre><code>auto s = seq&lt;int&gt;();
auto t = take_until&lt;int&gt;(s, 10);
auto a = add&lt;int&gt;(t, 3);
const auto v = std::vector{5, 6, 7};
auto is_subrange = std::ranges::includes(a, v); // True</code></pre></div>
</section>

<section id="ch12-linspace">
<h2>154 · Five ways to write lin_space() (pp. 425–431)</h2>
<p>The problem: evenly spaced values (MATLAB/NumPy's <code>linspace()</code>) —
<code>lin_space(2.0f, 3.0f, 5)</code> → <code>2.0, 2.25, 2.5, 2.75, 3.0</code>.
Naïvely accumulating a step size drifts in floating point — use C++20's
<code>std::lerp()</code> for linear interpolation instead:</p>
<div class="code"><span class="code-label">Listing 12.20 — lin_value() helper (book p. 426)</span><pre><code>template &lt;typename T&gt;
auto lin_value(T start, T stop, size_t index, size_t n) {
  assert(n &gt; 1 &amp;&amp; index &lt; n);
  const auto amount = static_cast&lt;T&gt;(index) / (n - 1);
  const auto v = std::lerp(start, stop, amount);   // C++20
  return v;
}</code></pre></div>
<p><strong>Approach 1 — eager</strong> (build a vector): simple, but allocates and
fills everything even if the caller takes one value; not composable mid-stream.</p>
<div class="code"><span class="code-label">Listing 12.21 — eager version (book p. 427)</span><pre><code>template &lt;typename T&gt;
auto lin_space(T start, T stop, size_t n) {
  auto v = std::vector&lt;T&gt;{};
  for (auto i = 0u; i &lt; n; ++i)
    v.push_back(lin_value(start, stop, i, n));
  return v;
}</code></pre></div>
<p><strong>Approach 2 — callback</strong> (lazy): iteration lives inside
<code>lin_space()</code>; can't cancel cleanly; composing filters means nested
callbacks — "not very elegant" but common in async code (which coroutines can wrap).</p>
<div class="code"><span class="code-label">Listing 12.22 — callback version (book pp. 427–428)</span><pre><code>template &lt;typename T, typename F&gt;
requires std::invocable&lt;F&amp;, const T&amp;&gt;               // C++20
void lin_space(T start, T stop, std::size_t n, F&amp;&amp; f) {
  for (auto i = 0u; i &lt; n; ++i) {
    const auto y = lin_value(start, stop, i, n);
    f(y);
  }
}</code></pre></div>
<p><strong>Approach 3 — custom iterator</strong> (lazy): very efficient, but a lot of
boilerplate with the algorithm split between constructor and iterator operators.</p>
<p><strong>Approach 4 — Ranges</strong> (lazy): efficient <em>and</em> composable:</p>
<div class="code"><span class="code-label">Listing 12.23 — ranges version (book p. 429)</span><pre><code>template &lt;typename T&gt;
auto lin_space(T start, T stop, std::size_t n) {
  return std::views::iota(std::size_t{0}, n) |
    std::views::transform([=](auto i) {
      return lin_value(start, stop, i, n);
    });
}</code></pre></div>
<p><strong>Approach 5 — coroutine</strong> (lazy): compact, reads like the eager one,
no container; drawback: exposes an <em>input</em> range (no random access):</p>
<div class="code"><span class="code-label">Listing 12.24 — coroutine version (book p. 430)</span><pre><code>template &lt;typename T&gt;
auto lin_space(T start, T stop, std::size_t n) -&gt; Generator&lt;T&gt; {
  for (auto i = 0u; i &lt; n; ++i) {
    co_yield lin_value(start, stop, i, n);
  }
}</code></pre></div>
<div class="note"><strong>Conclusion (book p. 430):</strong> <code>co_yield</code> +
Generator gives the clearest lazy generators; C++ is eager by default; callbacks (the
"strange" one) are everywhere in async code — coroutines can wrap or replace them.
CppCoro also ships <code>async_generator</code> (with <code>co_await</code> inside);
for production, consider a third-party library.</div>
</section>

<section id="ch12-ir">
<h2>155 · Real-world example: compressing an inverted index (pp. 431–438)</h2>
<p>Search engines keep an <strong>inverted index</strong>: term → sorted list of
document IDs. Find recipes with both <em>beans</em> and <em>chili</em> by intersecting
their lists:</p>
<figure class="fig"><img src="__FIG_12_14_INVERTED__" alt="Figure 12.14" loading="lazy">
<figcaption><strong>Figure 12.14</strong> — An inverted index: three terms and their
document reference lists (book p. 431).</figcaption></figure>
<figure class="fig"><img src="__FIG_12_15_INTERSECT__" alt="Figure 12.15" loading="lazy">
<figcaption><strong>Figure 12.15</strong> — Intersection of the document lists for
"beans" and "chili" (book p. 432).</figcaption></figure>
<p>Long lists of 32-bit IDs need compression: <strong>delta (gap) encoding</strong> —
store differences between adjacent sorted IDs — then <strong>variable byte
encoding</strong> — fewer bytes for smaller numbers (from <em>Introduction to
Information Retrieval</em>, Manning et al.):</p>
<figure class="fig"><img src="__FIG_12_16_GAP__" alt="Figure 12.16" loading="lazy">
<figcaption><strong>Figure 12.16</strong> — Gap encoding stores the gap between two
adjacent elements (book p. 432).</figcaption></figure>
<figure class="fig"><img src="__FIG_12_17_BYTES__" alt="Figure 12.17" loading="lazy">
<figcaption><strong>Figure 12.17</strong> — Small numbers should use fewer bytes (book
p. 433).</figcaption></figure>
<figure class="fig"><img src="__FIG_12_18_VARBYTE__" alt="Figure 12.18" loading="lazy">
<figcaption><strong>Figure 12.18</strong> — Variable byte encoding: 1 byte for decimal
3, 2 bytes for 1025 (book p. 434).</figcaption></figure>
<p>Each stage is one tiny generator coroutine — no big intermediate lists:</p>
<div class="code"><span class="code-label">Listing 12.25 — gap encode/decode (book pp. 433–434)</span><pre><code>template &lt;typename Range&gt;
auto gap_encode(Range&amp; ids) -&gt; Generator&lt;int&gt; {
  auto last_id = 0;
  for (auto id : ids) {
    const auto gap = id - last_id;
    last_id = id;
    co_yield gap;
  }
}
// ids {10, 11, 12, 14} → gaps: 10, 1, 1, 2

template &lt;typename Range&gt;
auto gap_decode(Range&amp; gaps) -&gt; Generator&lt;int&gt; {
  auto last_id = 0;
  for (auto gap : gaps) {
    const auto id = gap + last_id;
    co_yield id;
    last_id = id;
  }
}</code></pre></div>
<div class="code"><span class="code-label">Listing 12.26 — variable byte encoding (book pp. 435–436)</span><pre><code>auto vb_encode_num(int n) -&gt; Generator&lt;std::uint8_t&gt; {
  for (auto cont = std::uint8_t{0}; cont == 0;) {
    auto b = static_cast&lt;std::uint8_t&gt;(n % 128);
    n = n / 128;
    cont = (n == 0) ? 128 : 0;     // continuation bit
    co_yield (b + cont);           // LSB first
  }
}

template &lt;typename Range&gt;
auto vb_decode(Range&amp; bytes) -&gt; Generator&lt;int&gt; {
  auto n = 0;
  auto weight = 1;
  for (auto b : bytes) {
    if (b &lt; 128) {                 // continuation bit 0
      n += b * weight;
      weight *= 128;
    } else {                       // last byte
      n += (b - 128) * weight;
      co_yield n;
      n = 0;
      weight = 1;
    }
  }
}</code></pre></div>
<p>Composition is just chaining generators:</p>
<div class="code"><span class="code-label">Listing 12.27 — compress/decompress pipelines (book pp. 436–437)</span><pre><code>template &lt;typename Range&gt;
auto compress(Range&amp; ids) -&gt; Generator&lt;int&gt; {
  auto gaps = gap_encode(ids);
  auto bytes = vb_encode(gaps);
  for (auto b : bytes) { co_yield b; }
}

template &lt;typename Range&gt;
auto decompress(Range&amp; bytes) -&gt; Generator&lt;int&gt; {
  auto gaps = vb_decode(bytes);
  auto ids = gap_decode(gaps);
  for (auto id : ids) { co_yield id; }
}

int main() {
  auto documents = std::vector{367, 438, 439, 440};
  auto bytes = compress(documents);   // → stream to disk…
  // …read back…
  auto documents2 = decompress(bytes);
  for (auto doc : documents2) {
    std::cout &lt;&lt; doc &lt;&lt; ", ";
  }
}
// Prints: 367, 438, 439, 440,</code></pre></div>
<p>(The book streams bytes to disk with <code>write()</code>/<code>read()</code>
iostream helpers — <code>std::ranges::copy</code> into an
<code>ostreambuf_iterator</code>, and an <code>istreambuf_iterator</code> generator
reading back — shown in Listing 12.28 of the full text on book p. 437.) "The low
overhead of C++ coroutines makes them suitable for building efficient generators."</p>
</section>

<section id="ch12-perf">
<h2>156 · Performance and chapter summary (pp. 438–439)</h2>
<ul>
<li>Every coroutine <strong>creation</strong> allocates a frame (heap, or sometimes the
caller's frame — <em>never guaranteed</em>). Real-time hint: create + suspend the
coroutine on another thread, then pass it over.</li>
<li><strong>Suspend and resume allocate nothing</strong> and cost about an ordinary
function call.</li>
<li>The book ships no benchmarks (compilers still experimental at writing) — but the
<code>mov eax, 75 / ret</code> example shows coroutines are <strong>optimizer-
friendly</strong>: "clean code that is easy for both compilers and human beings".</li>
<li>Coroutines on one thread share state <strong>without locks</strong> (Chapter 13
demonstrates this).</li>
</ul>
<p><strong>Summary:</strong> you've built generators with
<code>co_yield</code>/<code>co_return</code>, compared stackless vs stackful, toured
the customization points, and seen the compiler transform coroutine chains to machine
code — stackless coroutines are state machines in imperative clothing. Next chapter:
asynchronous programming and a deeper look at <code>co_await</code>.</p>
</section>

<section id="ch12-demo">
<h2>157 · Live demo — Coroutines and Lazy Generators</h2>
<p>Seven runnable presets: the <code>1 2 3 4 5 6</code> Resumable walkthrough, the
full Generator (seq/take_until/add → sum 75, plus <code>ranges::includes</code>), the
<code>lin_space</code> coroutine, gap encoding round-trips, variable-byte +
the complete compress/decompress pipeline, member-function and by-value coroutines,
and the promise-level <code>operator new</code> that prints the coroutine-frame
allocation. Requires C++20 coroutines (g++ 12 in this sandbox).</p>
<div class="demo-box" data-demo="ch12">
  <div class="demo-head">
    <div class="presets"></div>
    <div class="status"></div>
  </div>
  <textarea class="code-area" spellcheck="false" aria-label="C++ source code"></textarea>
  <div class="demo-actions">
    <button class="run">&#9654; Run</button>
    <button class="reset">&#8634; Reset</button>
  </div>
  <pre class="output"></pre>
  <p class="note"></p>
</div>
</section>
"""


def build_ch12_body() -> str:
    body = CH12_BODY
    for key, path in FIGS12.items():
        body = body.replace(key, _embed_image(path))
    leftovers = set(re.findall(r"__[A-Z0-9_]+__", body))
    if leftovers:
        raise RuntimeError("unreplaced placeholders in ch12 body: %s" % leftovers)
    return body


TOC12 = "\n      ".join([
    '<a href="#ch12-overview">12 · Overview</a>',
    '<a href="#ch12-motivating">12 · Motivating examples</a>',
    '<a href="#ch12-abstraction">12 · The abstraction</a>',
    '<a href="#ch12-cpu">12 · CPU &amp; registers</a>',
    '<a href="#ch12-callret">12 · Call and return</a>',
    '<a href="#ch12-suspendresume">12 · Suspend &amp; resume</a>',
    '<a href="#ch12-stacklessvsful">12 · Stackless vs stackful</a>',
    '<a href="#ch12-in-cpp">12 · Coroutines in C++</a>',
    '<a href="#ch12-whatiscoro">12 · What is a coroutine</a>',
    '<a href="#ch12-minimal">12 · Minimal example</a>',
    '<a href="#ch12-parts">12 · Return object &amp; promise</a>',
    '<a href="#ch12-awaitables">12 · Awaitables</a>',
    '<a href="#ch12-alloc">12 · State allocation</a>',
    '<a href="#ch12-dangling">12 · Dangling refs</a>',
    '<a href="#ch12-members">12 · Members &amp; lambdas</a>',
    '<a href="#ch12-errors">12 · Errors &amp; customizations</a>',
    '<a href="#ch12-generator">12 · Implementing a generator</a>',
    '<a href="#ch12-usinggen">12 · Using the generator</a>',
    '<a href="#ch12-linspace">12 · Five lin_space()s</a>',
    '<a href="#ch12-ir">12 · Real-world compression</a>',
    '<a href="#ch12-perf">12 · Performance &amp; summary</a>',
    '<a href="#ch12-demo">12 · Live demo</a>',
])

# --- shared scaffolding used by several presets -------------------------------
_CORO_SCAFFOLD = r"""#include <coroutine>
#include <cstddef>
#include <exception>
#include <iostream>
#include <string>
#include <utility>

// ---- Resumable return object (book p. 406) ----
class Resumable {
  struct Promise {
    Resumable get_return_object() {
      using Handle = std::coroutine_handle<Promise>;
      return Resumable{Handle::from_promise(*this)};
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept { return std::suspend_always{}; }
    void return_void() {}
    void unhandled_exception() { std::terminate(); }
  };
  std::coroutine_handle<Promise> h_;
  explicit Resumable(std::coroutine_handle<Promise> h) : h_{h} {}
public:
  using promise_type = Promise;
  Resumable(Resumable&& r) : h_{std::exchange(r.h_, {})} {}
  ~Resumable() { if (h_) { h_.destroy(); } }
  bool resume() {
    if (!h_.done()) { h_.resume(); }
    return !h_.done();
  }
};
"""

_PRESETS12 = {
    "resumable": {
        "label": "Minimal Resumable coroutine: 1 2 3 4 5 6 (pp. 406–407)",
        "expect": "run",
        "note": "Book p. 406: initial_suspend creates the state before the "
                "first line runs; the explicit co_await suspends after "
                "'3'; final_suspend parks the finished coroutine until "
                "destruction. Output is exactly: 1 2 3 4 5 6",
        "code": _CORO_SCAFFOLD + r"""
auto coroutine() -> Resumable {    // Initial suspend
  std::cout << "3 ";
  co_await std::suspend_always{};  // Suspend (explicit)
  std::cout << "5 ";
}                                  // Final suspend then return

int main() {
  std::cout << "1 ";
  auto resumable = coroutine();    // Create coroutine state
  std::cout << "2 ";
  resumable.resume();              // Resume
  std::cout << "4 ";
  resumable.resume();              // Resume
  std::cout << "6 ";
}                                  // Destroy coroutine state
""",
    },
    "gen": {
        "label": "Generator: seq/take_until/add → sum 75 (pp. 419–425)",
        "expect": "run",
        "note": "Book pp. 423-425: the chain is pulled lazily by the "
                "for-loop; sum of (0..9 + 3) = 3+...+12 = 75; "
                "ranges::includes finds {5,6,7} inside it. The book's "
                "Clang build optimizes the whole program to 'mov eax, 75'.",
        "code": r"""#include <algorithm>
#include <cstddef>
#include <coroutine>
#include <exception>
#include <iostream>
#include <ranges>
#include <utility>
#include <vector>

template <typename T>
class Generator {                  // book pp. 420-422
  struct Promise {
    T value_;
    auto get_return_object() -> Generator {
      using Handle = std::coroutine_handle<Promise>;
      return Generator{Handle::from_promise(*this)};
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept { return std::suspend_always{}; }
    void return_void() {}
    void unhandled_exception() { throw; }
    auto yield_value(T&& value) {
      value_ = std::move(value);
      return std::suspend_always{};
    }
    auto yield_value(const T& value) {
      value_ = value;
      return std::suspend_always{};
    }
  };
  struct Sentinel {};
  struct Iterator {
    using iterator_category = std::input_iterator_tag;
    using value_type = T;
    using difference_type = std::ptrdiff_t;
    using pointer = T*;
    using reference = T&;
    std::coroutine_handle<Promise> h_;
    Iterator& operator++() { h_.resume(); return *this; }
    void operator++(int) { (void)operator++(); }
    T operator*() const { return h_.promise().value_; }
    // note: the book's operator-> takes addressof of a temporary
    // and is omitted here — range-for never needs it.
    bool operator==(Sentinel) const { return h_.done(); }
  };
  std::coroutine_handle<Promise> h_;
  explicit Generator(std::coroutine_handle<Promise> h) : h_{h} {}
public:
  using promise_type = Promise;
  Generator(Generator&& g) : h_(std::exchange(g.h_, {})) {}
  ~Generator() { if (h_) { h_.destroy(); } }
  auto begin() { h_.resume(); return Iterator{h_}; }
  auto end() { return Sentinel{}; }
};

template <typename T>
auto seq() -> Generator<T> {
  for (T i = {};; ++i) co_yield i;
}
template <typename T>
auto take_until(Generator<T>& gen, T value) -> Generator<T> {
  for (auto&& v : gen) {
    if (v == value) co_return;
    co_yield v;
  }
}
template <typename T>
auto add(Generator<T>& gen, T adder) -> Generator<T> {
  for (auto&& v : gen) co_yield v + adder;
}

int main() {
  auto s = seq<int>();
  auto t = take_until<int>(s, 10);
  auto a = add<int>(t, 3);
  int sum = 0;
  for (auto&& v : a) {
    if (sum == 0) std::cout << "values: " << v << " ";
    else std::cout << v << " ";
    sum += v;
  }
  std::cout << "\nsum = " << sum << "\n";      // 75
  // Fresh chain for the ranges check (book p. 425)
  auto s2 = seq<int>();
  auto t2 = take_until<int>(s2, 10);
  auto a2 = add<int>(t2, 3);
  const auto v = std::vector{5, 6, 7};
  std::cout << "includes {5,6,7}: "
            << std::ranges::includes(a2, v) << "\n";
}
""",
    },
    "linspace": {
        "label": "lin_space coroutine with std::lerp (pp. 426, 430)",
        "expect": "run",
        "note": "Book pp. 425-430: five approaches were compared; this is "
                "the coroutine one. lin_value() uses C++20 std::lerp for "
                "exact linear interpolation (no accumulated rounding): "
                "2.0, 2.25, 2.5, 2.75, 3.0",
        "code": r"""#include <cassert>
#include <cmath>
#include <cstddef>
#include <coroutine>
#include <exception>
#include <iostream>
#include <utility>

template <typename T>
class Generator {
  struct Promise {
    T value_;
    auto get_return_object() -> Generator {
      using Handle = std::coroutine_handle<Promise>;
      return Generator{Handle::from_promise(*this)};
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept { return std::suspend_always{}; }
    void return_void() {}
    void unhandled_exception() { throw; }
    auto yield_value(T&& v) { value_ = std::move(v);
                              return std::suspend_always{}; }
    auto yield_value(const T& v) { value_ = v;
                                   return std::suspend_always{}; }
  };
  struct Sentinel {};
  struct Iterator {
    std::coroutine_handle<Promise> h_;
    Iterator& operator++() { h_.resume(); return *this; }
    void operator++(int) { (void)operator++(); }
    T operator*() const { return h_.promise().value_; }
    bool operator==(Sentinel) const { return h_.done(); }
  };
  std::coroutine_handle<Promise> h_;
  explicit Generator(std::coroutine_handle<Promise> h) : h_{h} {}
public:
  using promise_type = Promise;
  Generator(Generator&& g) : h_(std::exchange(g.h_, {})) {}
  ~Generator() { if (h_) { h_.destroy(); } }
  auto begin() { h_.resume(); return Iterator{h_}; }
  auto end() { return Sentinel{}; }
};

template <typename T>
auto lin_value(T start, T stop, size_t index, size_t n) {
  assert(n > 1 && index < n);
  const auto amount = static_cast<T>(index) / (n - 1);
  return std::lerp(start, stop, amount);   // C++20
}

template <typename T>
auto lin_space(T start, T stop, std::size_t n) -> Generator<T> {
  for (auto i = 0u; i < n; ++i) {
    co_yield lin_value(start, stop, i, n);
  }
}

int main() {
  std::cout << "lin_space(2.0f, 3.0f, 5): ";
  for (auto v : lin_space(2.0f, 3.0f, 5)) {
    std::cout << v << ", ";
  }
  std::cout << "\n";
  // lerp sanity (book p. 426)
  std::cout << "lerp(-1,1,0.0/0.5/1.0): "
            << std::lerp(-1.0, 1.0, 0.0) << " "
            << std::lerp(-1.0, 1.0, 0.5) << " "
            << std::lerp(-1.0, 1.0, 1.0) << "\n";
}
""",
    },
    "gap": {
        "label": "Delta/gap encoding generators (pp. 433–434)",
        "expect": "run",
        "note": "Book p. 433: gap_encode({10,11,12,14}) yields "
                "10, 1, 1, 2; gap_decode restores the original IDs. "
                "Both are lazy generator pipelines — no intermediate "
                "lists are allocated.",
        "code": r"""#include <cstddef>
#include <coroutine>
#include <exception>
#include <iostream>
#include <utility>
#include <vector>

template <typename T>
class Generator {
  struct Promise {
    T value_;
    auto get_return_object() -> Generator {
      using Handle = std::coroutine_handle<Promise>;
      return Generator{Handle::from_promise(*this)};
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept { return std::suspend_always{}; }
    void return_void() {}
    void unhandled_exception() { throw; }
    auto yield_value(T&& v) { value_ = std::move(v);
                              return std::suspend_always{}; }
    auto yield_value(const T& v) { value_ = v;
                                   return std::suspend_always{}; }
  };
  struct Sentinel {};
  struct Iterator {
    std::coroutine_handle<Promise> h_;
    Iterator& operator++() { h_.resume(); return *this; }
    void operator++(int) { (void)operator++(); }
    T operator*() const { return h_.promise().value_; }
    bool operator==(Sentinel) const { return h_.done(); }
  };
  std::coroutine_handle<Promise> h_;
  explicit Generator(std::coroutine_handle<Promise> h) : h_{h} {}
public:
  using promise_type = Promise;
  Generator(Generator&& g) : h_(std::exchange(g.h_, {})) {}
  ~Generator() { if (h_) { h_.destroy(); } }
  auto begin() { h_.resume(); return Iterator{h_}; }
  auto end() { return Sentinel{}; }
};

template <typename Range>
auto gap_encode(Range& ids) -> Generator<int> {
  auto last_id = 0;
  for (auto id : ids) {
    const auto gap = id - last_id;
    last_id = id;
    co_yield gap;
  }
}

template <typename Range>
auto gap_decode(Range& gaps) -> Generator<int> {
  auto last_id = 0;
  for (auto gap : gaps) {
    const auto id = gap + last_id;
    co_yield id;
    last_id = id;
  }
}

int main() {
  auto ids = std::vector{10, 11, 12, 14};
  auto gaps = gap_encode(ids);
  std::cout << "gaps: ";
  for (auto&& gap : gaps) std::cout << gap << ", ";
  std::cout << "\n";                       // 10, 1, 1, 2,

  auto gap_list = std::vector{10, 1, 1, 2};
  auto decoded = gap_decode(gap_list);
  std::cout << "decoded: ";
  for (auto&& id : decoded) std::cout << id << ", ";
  std::cout << "\n";                       // 10, 11, 12, 14,
}
""",
    },
    "vb": {
        "label": "Variable byte + full compress/decompress (pp. 435–437)",
        "expect": "run",
        "note": "Book Fig. 12.18: decimal 3 fits in ONE byte (payload 3, "
                "continuation bit set), 1025 needs TWO. The full pipeline "
                "gap_encode → vb_encode compresses {367,438,439,440} and "
                "decompress restores it exactly: 367, 438, 439, 440.",
        "code": r"""#include <cstddef>
#include <coroutine>
#include <cstdint>
#include <exception>
#include <iostream>
#include <utility>
#include <vector>

template <typename T>
class Generator {
  struct Promise {
    T value_;
    auto get_return_object() -> Generator {
      using Handle = std::coroutine_handle<Promise>;
      return Generator{Handle::from_promise(*this)};
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept { return std::suspend_always{}; }
    void return_void() {}
    void unhandled_exception() { throw; }
    auto yield_value(T&& v) { value_ = std::move(v);
                              return std::suspend_always{}; }
    auto yield_value(const T& v) { value_ = v;
                                   return std::suspend_always{}; }
  };
  struct Sentinel {};
  struct Iterator {
    std::coroutine_handle<Promise> h_;
    Iterator& operator++() { h_.resume(); return *this; }
    void operator++(int) { (void)operator++(); }
    T operator*() const { return h_.promise().value_; }
    bool operator==(Sentinel) const { return h_.done(); }
  };
  std::coroutine_handle<Promise> h_;
  explicit Generator(std::coroutine_handle<Promise> h) : h_{h} {}
public:
  using promise_type = Promise;
  Generator(Generator&& g) : h_(std::exchange(g.h_, {})) {}
  ~Generator() { if (h_) { h_.destroy(); } }
  auto begin() { h_.resume(); return Iterator{h_}; }
  auto end() { return Sentinel{}; }
};

// ---- book p. 433 ----
template <typename Range>
auto gap_encode(Range& ids) -> Generator<int> {
  auto last_id = 0;
  for (auto id : ids) {
    const auto gap = id - last_id;
    last_id = id;
    co_yield gap;
  }
}
template <typename Range>
auto gap_decode(Range& gaps) -> Generator<int> {
  auto last_id = 0;
  for (auto gap : gaps) {
    const auto id = gap + last_id;
    co_yield id;
    last_id = id;
  }
}

// ---- book p. 435 ----
auto vb_encode_num(int n) -> Generator<std::uint8_t> {
  for (auto cont = std::uint8_t{0}; cont == 0;) {
    auto b = static_cast<std::uint8_t>(n % 128);
    n = n / 128;
    cont = (n == 0) ? 128 : 0;
    co_yield (b + cont);
  }
}
template <typename Range>
auto vb_encode(Range& r) -> Generator<std::uint8_t> {
  for (auto n : r) {
    auto bytes = vb_encode_num(n);
    for (auto b : bytes) co_yield b;
  }
}
template <typename Range>
auto vb_decode(Range& bytes) -> Generator<int> {
  auto n = 0;
  auto weight = 1;
  for (auto b : bytes) {
    if (b < 128) {
      n += b * weight;
      weight *= 128;
    } else {
      n += (b - 128) * weight;
      co_yield n;
      n = 0;
      weight = 1;
    }
  }
}

// ---- book p. 436: chain them ----
template <typename Range>
auto compress(Range& ids) -> Generator<int> {
  auto gaps = gap_encode(ids);
  auto bytes = vb_encode(gaps);
  for (auto b : bytes) co_yield b;
}
template <typename Range>
auto decompress(Range& bytes) -> Generator<int> {
  auto gaps = vb_decode(bytes);
  auto ids = gap_decode(gaps);
  for (auto id : ids) co_yield id;
}

int main() {
  // Fig 12.18: 3 → one byte; 1025 → two bytes
  auto small = std::vector{3};
  auto b3 = vb_encode(small);
  std::cout << "bytes for 3:";
  for (auto b : b3) std::cout << " " << int(b);
  std::cout << "  (one byte with continuation bit)\n";

  auto big = std::vector{1025};
  auto b1025 = vb_encode(big);
  int count = 0;
  std::cout << "bytes for 1025:";
  for (auto b : b1025) { std::cout << " " << int(b); ++count; }
  std::cout << "  (" << count << " bytes)\n";

  // Full pipeline (book p. 437)
  auto documents = std::vector{367, 438, 439, 440};
  auto bytes = compress(documents);
  std::vector<int> stored;
  for (auto b : bytes) stored.push_back(b);
  std::cout << "compressed to " << stored.size() << " bytes\n";

  auto restored = decompress(stored);
  std::cout << "decompressed: ";
  for (auto doc : restored) std::cout << doc << ", ";
  std::cout << "\n";                      // 367, 438, 439, 440,
}
""",
    },
    "member": {
        "label": "Member & by-value coroutines (pp. 414–415)",
        "expect": "run",
        "note": "Book p. 415: Widget's member coroutine prints 99 100 "
                "while the Widget lives (the caller's responsibility). "
                "The by-value string coroutine from p. 414 is safe even "
                "though the factory's local dies — the frame stores a "
                "COPY.",
        "code": _CORO_SCAFFOLD + r"""
struct Widget {
  auto coroutine() -> Resumable {       // A member function
    std::cout << i_++ << " ";           // Access data member
    co_await std::suspend_always{};
    std::cout << i_++ << " ";
  }
  int i_{};
};

auto string_coro(std::string str) -> Resumable {  // by value!
  std::cout << "by-value sees: " << str << "\n";
  co_return;
}
auto coro_factory() {
  auto str = std::string{"ABC"};
  return string_coro(str);   // str dies, the COPY survives
}

int main() {
  {
    auto w = Widget{99};
    auto coro = w.coroutine();  // Widget must outlive coro!
    coro.resume();
    coro.resume();
    std::cout << "\n";          // Prints: 99 100
  }
  auto safe = coro_factory();
  safe.resume();                // OK — no dangling reference
}
""",
    },
    "alloc": {
        "label": "Coroutine frame allocation via promise operator new (p. 412)",
        "expect": "run",
        "note": "Book p. 412: a class-level operator new/delete on the "
                "Promise observes the coroutine-state allocation (size "
                "is implementation-dependent). Suspend/resume never "
                "allocate — only creation and destruction do.",
        "code": r"""#include <coroutine>
#include <cstddef>
#include <exception>
#include <iostream>
#include <utility>

class Resumable {
  struct Promise {
    Resumable get_return_object() {
      using Handle = std::coroutine_handle<Promise>;
      return Resumable{Handle::from_promise(*this)};
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept { return std::suspend_always{}; }
    void return_void() {}
    void unhandled_exception() { std::terminate(); }
    // Book p. 412: observe the frame allocation
    static void* operator new(std::size_t sz) {
      std::cout << "custom new for size " << sz << "\n";
      return ::operator new(sz);
    }
    static void operator delete(void* ptr) {
      std::cout << "custom delete called\n";
      ::operator delete(ptr);
    }
  };
  std::coroutine_handle<Promise> h_;
  explicit Resumable(std::coroutine_handle<Promise> h) : h_{h} {}
public:
  using promise_type = Promise;
  Resumable(Resumable&& r) : h_{std::exchange(r.h_, {})} {}
  ~Resumable() { if (h_) { h_.destroy(); } }
  bool resume() {
    if (!h_.done()) { h_.resume(); }
    return !h_.done();
  }
};

auto coroutine() -> Resumable {
  std::cout << "body 1\n";
  co_await std::suspend_always{};   // suspend — no allocation
  std::cout << "body 2\n";          // resume — no allocation
}

int main() {
  std::cout << "creating...\n";
  auto r = coroutine();             // ONE allocation here
  std::cout << "resuming (no allocation)...\n";
  r.resume();
  std::cout << "destroying...\n";
}                                    // ONE deallocation here
""",
    },
}

PRESETS12 = _PRESETS12

REPLACEMENTS12 = {
    "__CH12_BODY__": lambda: build_ch12_body(),
}
