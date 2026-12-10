"""Chapter 11 (Concurrency, pp. 325–383) of C++ High Performance,
2nd Edition — section content for the chapter1-summary.html build."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

FIGS11 = {
    "__FIG_11_1_SEQ__": os.path.join(HERE, "fig11_1_seq.png"),
    "__FIG_11_2_EXEC__": os.path.join(HERE, "fig11_2_exec.png"),
    "__FIG_11_3_MULTICORE__": os.path.join(HERE, "fig11_3_multicore.png"),
    "__FIG_11_4_VAS__": os.path.join(HERE, "fig11_4_vas.png"),
    "__FIG_11_5_SHARED__": os.path.join(HERE, "fig11_5_shared.png"),
    "__FIG_11_6_MUTEX__": os.path.join(HERE, "fig11_6_mutex.png"),
    "__FIG_11_7_DEADLOCK__": os.path.join(HERE, "fig11_7_deadlock.png"),
    "__FIG_11_8_SYNCASYNC__": os.path.join(HERE, "fig11_8_syncasync.png"),
    "__FIG_11_9_SNAPSHOT__": os.path.join(HERE, "fig11_9_snapshot.png"),
    "__FIG_11_10_FORKJOIN__": os.path.join(HERE, "fig11_10_forkjoin.png"),
    "__FIG_11_11_BUFFER__": os.path.join(HERE, "fig11_11_buffer.png"),
    "__FIG_11_12_SP__": os.path.join(HERE, "fig11_12_sp.png"),
    "__FIG_11_13_SP2__": os.path.join(HERE, "fig11_13_sp2.png"),
    "__FIG_11_14_FENCE__": os.path.join(HERE, "fig11_14_fence.png"),
    "__FIG_11_15_QUEUES__": os.path.join(HERE, "fig11_15_queues.png"),
}


def _embed_image(path: str) -> str:
    with open(path, "rb") as f:
        data = f.read()
    import base64
    return "data:image/png;base64,%s" % base64.b64encode(data).decode("ascii")


CH11_BODY = r"""<section id="ch11-overview">
<h2>112 · Chapter 11 overview — Concurrency (p. 325)</h2>
<p><strong>What the chapter is about.</strong> Writing concurrent programs in C++
<em>with threads and shared memory</em> — and making them <strong>correct</strong>
(free of data races and deadlocks) and <strong>fast</strong> (low latency, high
throughput). The chapter is deliberately "an introduction to the core building blocks",
not a complete course: deadlocks, critical sections, condition variables, and mutexes
get a refresher treatment, then the C++ thread support library, the atomic library, and
the C++ memory model.</p>
<p>The chapter covers: <strong>the fundamentals</strong> (parallel execution, shared
memory, data races, deadlocks); <strong>the C++ thread support library, the atomic
library, and the C++ memory model</strong>; <strong>a short example of lock-free
programming</strong>; and <strong>performance guidelines</strong>.</p>
</section>

<section id="ch11-basics">
<h2>113 · Understanding the basics of concurrency (pp. 326–327)</h2>
<p>A concurrent program executes multiple tasks during overlapping time periods.
Why bother — three reasons the book gives:</p>
<ul>
<li><strong>Efficiency</strong> — split a big task into subtasks that run in parallel on
multiple cores (theoretically divide runtime by the core count); even on one core,
<em>I/O-bound</em> tasks gain: while one subtask waits for I/O, others keep the CPU
busy.</li>
<li><strong>Responsiveness / low latency</strong> — never block the UI thread (do disk
and network work in background threads); real-time audio runs its buffer-producing
function in a separate <em>high-priority</em> thread.</li>
<li><strong>Simulation</strong> — real-world systems are concurrent; the book skips
simulation to focus on performance.</li>
</ul>
<p><strong>What makes it hard:</strong> (1) <em>sharing state safely</em> — anything
read and written simultaneously needs protection; (2) <em>reasoning</em> — multiple
parallel execution flows; (3) <em>debugging</em> — data-race bugs depend on thread
scheduling, are hard to reproduce, and "an innocent debug trace can change the way a
multithreaded program behaves". You have been warned!</p>
<p><strong>Concurrency ≠ parallelism.</strong> <em>Concurrent</em> = multiple control
flows during overlapping time periods (threads may or may not run at the exact same
instant). <em>Parallel</em> = actually executing at the same time, which needs multiple
CPU cores. Notably, synchronization primitives like mutex locks exist mostly to support
<em>parallel</em> execution — non-parallel concurrent tasks don't need the same locking
and are easier to reason about.</p>
</section>

<section id="ch11-slicing">
<h2>114 · Time slicing and shared memory (pp. 328–330)</h2>
<p><strong>Time slicing</strong> is how two instruction sequences run concurrently on
one core: the OS schedules each thread for a limited slice, then performs a
<em>context switch</em> — storing the running thread's state and loading the next.
Context switches are time-consuming and "generate a lot of cache misses", so we don't
want them too often. As programmers we must ensure the program works <em>regardless of
how the scheduler orders things</em>:</p>
<figure class="fig"><img src="__FIG_11_1_SEQ__" alt="Figure 11.1" loading="lazy">
<figcaption><strong>Figure 11.1</strong> — Two separate sequences of instructions
(book p. 328).</figcaption></figure>
<figure class="fig"><img src="__FIG_11_2_EXEC__" alt="Figure 11.2" loading="lazy">
<figcaption><strong>Figure 11.2</strong> — A possible execution of two threads; the dots
indicate context switches (book p. 328).</figcaption></figure>
<p>With multiple cores the same threads can run in parallel — but there is no guarantee
they stay on separate cores for the program's lifetime (the whole system shares CPU
time):</p>
<figure class="fig"><img src="__FIG_11_3_MULTICORE__" alt="Figure 11.3" loading="lazy">
<figcaption><strong>Figure 11.3</strong> — Two threads on a multicore machine executing
in parallel (book p. 329).</figcaption></figure>
<p><strong>Shared memory.</strong> Threads of one process share the same virtual
memory — virtual memory protects <em>processes</em> from each other, not threads from
each other. What is shared vs private:</p>
<ul>
<li><strong>Per-thread stack</strong> — private (unless references/pointers are handed
out): "one more reason to use the stack as much as possible".</li>
<li><strong>Thread-local storage (TLS)</strong> — a global variable where each thread
has its own copy.</li>
<li><strong>Shared by default:</strong> the heap, global variables, static locals.
Any shared mutable data needs protection or you get a data race.</li>
</ul>
<figure class="fig"><img src="__FIG_11_4_VAS__" alt="Figure 11.4" loading="lazy">
<figcaption><strong>Figure 11.4</strong> — Virtual address space of a process with three
threads: one heap, three stacks (book p. 330).</figcaption></figure>
</section>

<section id="ch11-races">
<h2>115 · Data races — and the two ways out (pp. 331–333)</h2>
<p>A <strong>data race</strong> = two threads accessing the same memory at the same
time with at least one thread mutating it. A data race is <strong>undefined
behavior</strong>: the compiler and optimizer <em>assume</em> there are none and
optimize under that assumption — "crashes or other completely surprising behavior".
The compiler usually doesn't warn; detect with tools like <strong>ThreadSanitizer</strong>
(Clang) or the Visual Studio <strong>Concurrency Visualizer</strong>.</p>
<p><strong>The classic example:</strong> <code>++counter</code> is really three steps —
<em>R</em> (read), <em>+1</em> (increment), <em>W</em> (write). Two threads starting
from 42 should reach 44, but if both read 42 first, both write 43:</p>
<figure class="fig"><img src="__FIG_11_5_SHARED__" alt="Figure 11.5" loading="lazy">
<figcaption><strong>Figure 11.5</strong> — Both threads incrementing the same shared
variable; the counter reaches 43 instead of 44 (book p. 332).</figcaption></figure>
<p>Same failure possible with one core (the scheduler can interleave that way).
Related horror: <strong>tearing</strong> — a thread reads a value while another writes
parts of it, yielding a corrupt value. Anything can happen; UB.</p>
<p><strong>Two main options to avoid data races:</strong></p>
<ul>
<li><strong>Atomic types</strong> — the compiler executes read/increment/write
atomically (covered later in the chapter).</li>
<li><strong>Mutexes</strong> — a mutually exclusive lock guarantees no two threads are
in a <em>critical section</em> (code that must not run simultaneously) at once.</li>
</ul>
<p><strong>Immutable data structures</strong> never risk data races — a common pattern
is to build a <em>new</em> immutable object and swap it in atomically, so only the swap
is a critical section. Minimize mutable objects, full stop.</p>
</section>

<section id="ch11-mutex">
<h2>116 · Mutex and deadlock (pp. 333–335)</h2>
<p>A <strong>mutex</strong> (mutual exclusion lock): a thread entering a critical
section must first <em>acquire</em> the lock; no other thread can lock it until the
holder <em>unlocks</em>. Figure 11.6 shows the counter example made safe — thread 0
locks (<em>L</em>), updates, unlocks (<em>U</em>); thread 1 blocks until then:</p>
<figure class="fig"><img src="__FIG_11_6_MUTEX__" alt="Figure 11.6" loading="lazy">
<figcaption><strong>Figure 11.6</strong> — The mutex protects the critical section and
avoids data races on the counter variable (book p. 334).</figcaption></figure>
<p>Correct — but the threads can no longer run in parallel. The state where thread 1
blocks is <strong>contention</strong>: "adding more CPU cores will not improve
performance if the degree of contention is high". If most work must be serialized,
threads are pointless from a performance view.</p>
<p><strong>Deadlock</strong>: two threads each waiting for the other's lock — neither
proceeds. One necessary condition: a thread already holding a lock tries to acquire
<em>another</em> one. As systems grow, tracking every lock gets harder — minimize
shared resources:</p>
<figure class="fig"><img src="__FIG_11_7_DEADLOCK__" alt="Figure 11.7" loading="lazy">
<figcaption><strong>Figure 11.7</strong> — An example of a deadlock state (book
p. 335).</figcaption></figure>
</section>

<section id="ch11-syncasync">
<h2>117 · Synchronous and asynchronous tasks (pp. 335–336)</h2>
<p><strong>Synchronous tasks</strong> are ordinary C++ functions: when finished, they
return control to the caller — the caller waits (is <em>blocked</em>) until then.
An <strong>asynchronous task</strong> returns control to the caller <em>immediately</em>
and performs its work concurrently. Asynchronous APIs are increasingly common (think
async JavaScript).</p>
<figure class="fig"><img src="__FIG_11_8_SYNCASYNC__" alt="Figure 11.8" loading="lazy">
<figcaption><strong>Figure 11.8</strong> — Synchronous versus asynchronous calls; the
asynchronous task returns immediately but keeps working (book p. 336).</figcaption></figure>
<p><strong>Blocking</strong> = an operation that makes its caller wait until it
finishes. With the general introduction done, the chapter turns to C++ itself:
concurrency support arrived in <strong>C++11</strong> and grew through C++14/17/20 —
before that, native OS threads or pthreads. The standard library gives cross-platform
code, but thread priorities, CPU affinity, and thread stack sizes are <em>not</em> in
the standard — those need platform APIs.</p>
</section>

<section id="ch11-threads">
<h2>118 · Threads: creation, join, detach, states (pp. 337–341)</h2>
<p>Every running program has at least one thread (the <em>main thread</em>), each with
an identifier; threads can sleep (useful for provoking rare scheduling bugs):</p>
<div class="code"><span class="code-label">Listing 11.1 — thread ids and sleeping (book pp. 337–338)</span><pre><code>int main() {
  std::cout &lt;&lt; "Thread ID: " &lt;&lt; std::this_thread::get_id() &lt;&lt; '\n';
}
// Thread ID: 0x1001553c0

std::this_thread::sleep_for(std::chrono::seconds{1});</code></pre></div>
<p><code>std::thread</code> (header <code>&lt;thread&gt;</code>) wraps an OS thread and
runs a callable you pass it. <strong>join()</strong> blocks until the thread finishes;
a <code>std::thread</code> that is still <em>joinable</em> when destructed calls
<code>std::terminate()</code> (→ <code>std::abort()</code>):</p>
<div class="code"><span class="code-label">Listing 11.2 — creating and joining a thread (book p. 338)</span><pre><code>void print() {
  std::this_thread::sleep_for(std::chrono::seconds{1});
  std::cout &lt;&lt; "Thread ID: " &lt;&lt; std::this_thread::get_id() &lt;&lt; '\n';
}

int main() {
  auto t1 = std::thread{print};
  t1.join();   // blocking — main waits for print() to finish
  std::cout &lt;&lt; "Thread ID: " &lt;&lt; std::this_thread::get_id() &lt;&lt; '\n';
}</code></pre></div>
<p><strong>detach()</strong> instead: main may exit before the thread runs — output
ordering becomes unpredictable, and unsynchronized <code>std::cout</code> from both
threads can interleave (cout itself is thread-safe, so no UB — just garbled-looking
lines). To avoid interleaving, treat printing as a critical section.</p>
<div class="note"><strong>Side note (book p. 338):</strong> "Your program should never
expose any data races after inserting random sleeps" — we don't control scheduling, and
sleeps simulate unlikely-but-possible schedules. Also see <em>Figure 11.9</em>: the
three layers — <code>std::thread</code> objects, OS software threads, CPU hardware
threads (<code>std::thread::hardware_concurrency()</code>, may print 0 if unknown).</div>
<figure class="fig"><img src="__FIG_11_9_SNAPSHOT__" alt="Figure 11.9" loading="lazy">
<figcaption><strong>Figure 11.9</strong> — Snapshot of a hypothetical running system:
3 of 6 software threads executing on 4 hardware threads (book p. 340).</figcaption></figure>
<p>A <code>std::thread</code> is <strong>not joinable</strong> if it was default
constructed, moved from, <code>detach()</code>ed, or already <code>join()</code>ed —
check with the <code>joinable()</code> property. Otherwise it is joinable, and
destruction while joinable terminates the program.</p>
</section>

<section id="ch11-jthread">
<h2>119 · Joinable threads — std::jthread (C++20) (pp. 341–343)</h2>
<p><strong><code>std::jthread</code></strong> (C++20) fixes both <code>std::thread</code>
pains: (1) built-in <strong>stop tokens</strong> for cooperative stopping, and (2) its
destructor sends a stop request and <em>joins</em> — no more
<code>std::terminate()</code>:</p>
<div class="code"><span class="code-label">Listing 11.3 — jthread joins automatically (book p. 342)</span><pre><code>void print() {
  std::this_thread::sleep_for(std::chrono::seconds{1});
  std::cout &lt;&lt; "Thread ID: " &lt;&lt; std::this_thread::get_id() &lt;&lt; '\n';
}

int main() {
  std::cout &lt;&lt; "main begin\n";
  auto joinable_thread = std::jthread{print};
  std::cout &lt;&lt; "main end\n";
} // OK: jthread will join automatically
// main begin / main end / Thread ID: 0x1004553c0</code></pre></div>
<p>For a loop-running thread, pass it a <code>std::stop_token</code> —
<code>jthread</code> supplies one if the callable accepts it:</p>
<div class="code"><span class="code-label">Listing 11.4 — stopping via std::stop_token (book pp. 342–343)</span><pre><code>void print(std::stop_token stoken) {
  while (!stoken.stop_requested()) {
    std::cout &lt;&lt; std::this_thread::get_id() &lt;&lt; '\n';
    std::this_thread::sleep_for(std::chrono::seconds{1});
  }
  std::cout &lt;&lt; "Stop requested\n";
}

int main() {
  auto joinable_thread = std::jthread(print);
  std::cout &lt;&lt; "main: goes to sleep\n";
  std::this_thread::sleep_for(std::chrono::seconds{3});
  std::cout &lt;&lt; "main: request jthread to stop\n";
  joinable_thread.request_stop();  // omitted at the end — the
}                                  // destructor does it for you</code></pre></div>
<p>"<strong><code>jthread</code> should be the first choice</strong> when reaching for a
thread class in C++."</p>
</section>

<section id="ch11-critical">
<h2>120 · Protecting critical sections (pp. 343–345)</h2>
<p>The counter example, now done right. Two threads increment a global —
<em>without</em> protection the <code>assert</code> fails (the author once got
137,182,234 instead of 200,000,000):</p>
<div class="code"><span class="code-label">Listing 11.5 — the racy counter (book pp. 343–344)</span><pre><code>auto counter = 0; // Warning! Global mutable variable
void increment_counter(int n) {
  for (int i = 0; i &lt; n; ++i)
    ++counter;     // &lt;-- critical section
}

int main() {
  constexpr auto n = int{100'000'000};
  {
    auto t1 = std::jthread{increment_counter, n};
    auto t2 = std::jthread{increment_counter, n};
  } // jthreads joined here
  std::cout &lt;&lt; counter &lt;&lt; '\n';
  assert(counter == (n * 2));  // will most likely FAIL
}</code></pre></div>
<p>The fix: <code>std::mutex</code> from <code>&lt;mutex&gt;</code>, used through the
preferred <strong>RAII</strong> wrapper <code>std::scoped_lock</code> (never bare
<code>lock()</code>/<code>unlock()</code>):</p>
<div class="code"><span class="code-label">Listing 11.6 — scoped_lock protects the counter (book p. 344)</span><pre><code>auto counter = 0;              // protected by counter_mutex
auto counter_mutex = std::mutex{};

void increment_counter(int n) {
  for (int i = 0; i &lt; n; ++i) {
    auto lock = std::scoped_lock{counter_mutex};
    ++counter;                 // safe now
  }
}
// assert(counter == n * 2) now holds</code></pre></div>
<div class="note"><strong>Side note (book p. 344):</strong> yes, the
<code>mutex</code> itself is a shared mutable object — but synchronization primitives
are <em>designed</em> for concurrent use (hardware instructions guarantee they don't
race themselves).</div>
</section>

<section id="ch11-deadlock2">
<h2>121 · Avoiding deadlocks with std::lock (p. 345)</h2>
<p>One lock at a time ⇒ no deadlock risk. When two locks are needed (money transfer
between accounts), acquire them <strong>at the exact same time</strong> with
<code>std::lock()</code> — which blocks until <em>all</em> locks are acquired:</p>
<div class="code"><span class="code-label">Listing 11.7 — transfer_money with std::lock (book p. 345)</span><pre><code>struct Account {
  Account() {}
  int balance_{0};
  std::mutex m_{};
};

void transfer_money(Account&amp; from, Account&amp; to, int amount) {
  auto lock1 = std::unique_lock&lt;std::mutex&gt;{from.m_, std::defer_lock};
  auto lock2 = std::unique_lock&lt;std::mutex&gt;{to.m_, std::defer_lock};

  // Lock both unique_locks at the same time
  std::lock(lock1, lock2);

  from.balance_ -= amount;
  to.balance_ += amount;
}  // RAII unlocks both on return</code></pre></div>
<p><code>std::unique_lock</code> is used because it supports <em>deferred</em> locking —
then <code>std::lock()</code> takes both together. Both releases happen automatically
when the function returns.</p>
</section>

<section id="ch11-cv">
<h2>122 · Condition variables (pp. 346–348)</h2>
<p>A <strong>condition variable</strong> lets threads wait until a specific condition
holds — and lets other threads signal that it changed. The canonical pattern:
<em>producers</em> make data, <em>consumers</em> wait for it (producer–consumer):</p>
<div class="code"><span class="code-label">Listing 11.8 — producer/consumer with std::condition_variable (book pp. 346–347)</span><pre><code>auto cv = std::condition_variable{};
auto q = std::queue&lt;int&gt;{};
auto mtx = std::mutex{};     // Protects the shared queue
constexpr int sentinel = -1; // Value to signal that we are done

void print_ints() {
  auto i = 0;
  while (i != sentinel) {
    {
      auto lock = std::unique_lock&lt;std::mutex&gt;{mtx};
      while (q.empty()) {
        cv.wait(lock); // Releases the mutex while waiting!
      }
      i = q.front();
      q.pop();
    }
    if (i != sentinel) {
      std::cout &lt;&lt; "Got: " &lt;&lt; i &lt;&lt; '\n';
    }
  }
}

auto generate_ints() {
  for (auto i : {1, 2, 3, sentinel}) {
    std::this_thread::sleep_for(std::chrono::seconds(1));
    {
      auto lock = std::scoped_lock{mtx};
      q.push(i);
    }
    cv.notify_one();   // notifying WITHOUT holding the lock
  }
}

int main() {
  auto producer = std::jthread{generate_ints};
  auto consumer = std::jthread{print_ints};
}</code></pre></div>
<p>Key mechanics: <code>cv.wait(lock)</code> <strong>unlocks the mutex while
sleeping</strong> and re-acquires before returning (otherwise the producer could never
push). The <code>while</code> loop around <code>wait()</code> guards against
<strong>spurious wakeups</strong> (and other consumers emptying the queue first) — the
predicate overload does the looping for you:</p>
<div class="code"><span class="code-label">Listing 11.9 — wait with predicate (book p. 348)</span><pre><code>auto lock = std::unique_lock&lt;std::mutex&gt;{mtx};
cv.wait(lock, [] { return !q.empty(); });</code></pre></div>
<p>More on spurious wakeups: <em>C++ Concurrency in Action, 2nd Ed.</em> by Anthony
Williams. Mutexes + condition variables have been there since C++11 — C++20 added
<code>std::latch</code>, <code>std::barrier</code>, <code>std::counting_semaphore</code>
next.</p>
</section>

<section id="ch11-future">
<h2>123 · Returning data and handling errors — futures &amp; promises (pp. 348–350)</h2>
<p>Shared variables + explicit locks "can be very hard to do correctly when the size of
a program increases" — and we haven't handled errors yet. The <code>&lt;future&gt;</code>
header fixes both: the <strong>promise</strong> is the <em>returning</em> side of a
value, the <strong>future</strong> the <em>receiving</em> side — including exceptions:</p>
<div class="code"><span class="code-label">Listing 11.10 — promise/future with exception propagation (book pp. 348–349)</span><pre><code>auto divide(int a, int b, std::promise&lt;int&gt;&amp; p) {
  if (b == 0) {
    auto e = std::runtime_error{"Divide by zero exception"};
    p.set_exception(std::make_exception_ptr(e));
  } else {
    const auto result = a / b;
    p.set_value(result);
  }
}

int main() {
  auto p = std::promise&lt;int&gt;{};
  std::thread(divide, 45, 5, std::ref(p)).detach();

  auto f = p.get_future();
  try {
    const auto&amp; result = f.get(); // Blocks until ready
    std::cout &lt;&lt; "Result: " &lt;&lt; result &lt;&lt; '\n';
  } catch (const std::exception&amp; e) {
    std::cout &lt;&lt; "Caught exception: " &lt;&lt; e.what() &lt;&lt; '\n';
  }
}</code></pre></div>
<p><code>std::ref</code> forwards the promise by reference through the thread. The
future can be passed around; <code>get()</code> blocks until the value (or exception)
arrives. Result: data travels between threads <strong>without shared globals and
without explicit locks</strong>.</p>
</section>

<section id="ch11-tasks">
<h2>124 · Tasks — packaged_task and std::async (pp. 350–351)</h2>
<p>Most of the time you don't want to <em>manage threads</em> — you want a task that
runs asynchronously in isolation and delivers its result or error. The library sets up
the promise for you:</p>
<div class="code"><span class="code-label">Listing 11.11 — std::packaged_task (book p. 350)</span><pre><code>int divide(int a, int b) { // No promise parameter needed!
  if (b == 0) {
    throw std::runtime_error{"Divide by zero exception"};
  }
  return a / b;
}

int main() {
  auto task = std::packaged_task&lt;decltype(divide)&gt;{divide};
  auto f = task.get_future();
  std::thread{std::move(task), 45, 5}.detach();

  try {
    const auto&amp; result = f.get(); // Blocks until ready
    std::cout &lt;&lt; "Result: " &lt;&lt; result &lt;&lt; '\n';
  } catch (const std::exception&amp; e) {
    std::cout &lt;&lt; "Caught exception: " &lt;&lt; e.what() &lt;&lt; '\n';
  }
}</code></pre></div>
<p>Last step — drop manual thread management entirely (creating threads isn't free;
the right thread count depends on the hardware). <code>std::async()</code> decides for
us; we've switched from a <em>thread-based</em> to a <em>task-based</em> model:</p>
<div class="code"><span class="code-label">Listing 11.12 — the task-based model with std::async (book p. 351)</span><pre><code>int main() {
  auto future = std::async(divide, 45, 5);
  try {
    const auto&amp; result = future.get();
    std::cout &lt;&lt; "Result: " &lt;&lt; result &lt;&lt; '\n';
  } catch (const std::exception&amp; e) {
    std::cout &lt;&lt; "Caught exception: " &lt;&lt; e.what() &lt;&lt; '\n';
  }
}</code></pre></div>
<p>"The recommended way to call functions asynchronously is <code>std::async()</code>"
— for why/when, the book points to the Concurrency chapter of <em>Effective Modern
C++</em> by Scott Meyers.</p>
</section>

<section id="ch11-latch">
<h2>125 · Using latches (C++20) (pp. 352–354)</h2>
<p>A <strong>latch</strong> is a decrementing counter creating a synchronization point
all threads must reach — think "join a set of forked tasks mid-flight":</p>
<div class="code"><span class="code-label">Listing 11.13 — the std::latch API (book p. 352)</span><pre><code>auto lat = std::latch{8}; // Counter starts at 8
lat.count_down();         // Decrement but don't wait
lat.wait();               // Block until zero
if (lat.try_wait()) {     // Non-blocking check
  // All threads have arrived ...
}
lat.arrive_and_wait();    // Decrement AND block while not zero</code></pre></div>
<p>Once at zero a latch <strong>cannot be reused</strong> (no reset) — multiple sync
points need <code>std::barrier</code>.</p>
<p><strong>Example: initializing threads with a latch.</strong> New thread stacks
aren't mapped to physical memory until touched (page faults). Real-time code may need
to eliminate those faults up front — <em>prefaulting</em>:</p>
<div class="code"><span class="code-label">Listing 11.14 — prefault the stack (book p. 353)</span><pre><code>void prefault_stack() {
  // We don't know the size of the stack
  constexpr auto stack_size = 500u * 1024u;
  // Make volatile to avoid optimization
  volatile unsigned char mem[stack_size];
  std::fill(std::begin(mem), std::end(mem), 0);
}</code></pre></div>
<div class="code"><span class="code-label">Listing 11.15 — workers wait for each other (book p. 354)</span><pre><code>auto do_work() { /* ... */ }
int main() {
  constexpr auto n_threads = 2;
  auto initialized = std::latch{n_threads};
  auto threads = std::vector&lt;std::thread&gt;{};
  for (auto i = 0; i &lt; n_threads; ++i) {
    threads.emplace_back([&amp;] {
      prefault_stack();
      initialized.arrive_and_wait();
      do_work();
    });
  }
  initialized.wait();
  std::cout &lt;&lt; "Initialized, starting to work\n";
  for (auto&amp;&amp; t : threads) { t.join(); }
}</code></pre></div>
<p><code>volatile</code> here has nothing to do with concurrency — it only stops the
compiler from optimizing the fill away.</p>
</section>

<section id="ch11-barrier">
<h2>126 · Using barriers — the fork-join model (pp. 354–358)</h2>
<p><strong>Barriers</strong> = latches plus two powers: they can be <strong>reused</strong>
and they run a <strong>completion function</strong> when everyone arrives:</p>
<div class="code"><span class="code-label">Listing 11.16 — std::barrier basics (book pp. 354–355)</span><pre><code>auto bar = std::barrier{8, [] {
  // Completion function — runs when counter hits zero
  std::cout &lt;&lt; "All threads arrived at barrier\n";
}};
bar.arrive_and_wait();
// When all arrived: (1) completion function runs,
// (2) the counter RESETS to its initial value.</code></pre></div>
<p>Barriers shine in <strong>fork-join</strong> algorithms: parallel part → everyone
joins → single-threaded check → fork again:</p>
<figure class="fig"><img src="__FIG_11_10_FORKJOIN__" alt="Figure 11.10" loading="lazy">
<figcaption><strong>Figure 11.10</strong> — An example of the fork-join model (book
p. 355).</figcaption></figure>
<p><strong>Example: rolling dice until all show 6.</strong> Random engines aren't
thread-safe — instead of a mutex (which would serialize), use
<code>thread_local</code> storage, one engine per thread:</p>
<div class="code"><span class="code-label">Listing 11.17 — thread-local RNG (book p. 356)</span><pre><code>auto random_int(int min, int max) {
  // One engine instance per thread
  static thread_local auto engine =
    std::default_random_engine{std::random_device{}()};
  auto dist = std::uniform_int_distribution&lt;&gt;{min, max};
  return dist(engine);
}</code></pre></div>
<div class="code"><span class="code-label">Listing 11.18 — fork-join dice game (book pp. 356–357)</span><pre><code>int main() {
  constexpr auto n = 5; // Number of dice
  auto done = false;
  auto dice = std::array&lt;int, n&gt;{};
  auto threads = std::vector&lt;std::thread&gt;{};
  auto n_turns = 0;
  auto check_result = [&amp;] { // Completion function
    ++n_turns;
    auto is_six = [](auto i) { return i == 6; };
    done = std::all_of(dice.begin(), dice.end(), is_six);
  };
  auto bar = std::barrier{n, check_result};
  for (int i = 0; i &lt; n; ++i) {
    threads.emplace_back([&, i] {
      while (!done) {
        dice[i] = random_int(1, 6); // Roll dice
        bar.arrive_and_wait();      // Join
      }});
  }
  for (auto&amp;&amp; t : threads) { t.join(); }
  std::cout &lt;&lt; n_turns &lt;&lt; '\n';
}</code></pre></div>
<p>The completion function runs safely at the barrier — that's how <code>done</code>,
<code>dice</code>, and <code>n_turns</code> can be shared <em>without locks</em>.</p>
</section>

<section id="ch11-semaphore">
<h2>127 · Semaphores and the bounded buffer (pp. 358–363)</h2>
<p>A <strong>semaphore</strong> signals states and counts resources — like a mutex,
but with a <em>quota</em> instead of exclusivity:</p>
<div class="code"><span class="code-label">Listing 11.19 — counting_semaphore limiting concurrency (book p. 358)</span><pre><code>class Server {
public:
  void handle(const Request&amp; req) {
    sem_.acquire();
    // Restricted section begins here.
    // Handle at most 4 requests concurrently.
    do_handle(req);
    sem_.release();
  }
private:
  void do_handle(const Request&amp; req) { /* ... */ }
  std::counting_semaphore&lt;4&gt; sem_{4};
};</code></pre></div>
<p><code>acquire()</code> decrements or <em>blocks</em>; <code>release()</code>
increments and wakes waiters; <code>try_acquire()</code>/<code>try_acquire_for()</code>/
<code>try_acquire_until()</code> mirror <code>std::timed_mutex</code>.
<code>std::binary_semaphore</code> = <code>counting_semaphore&lt;1&gt;</code> (always
efficient). Crucial difference from mutex: <strong>the releasing thread need not be the
acquiring thread</strong> — one task waits, another signals.</p>
<p><strong>Example: a bounded buffer</strong> — fixed-size, multiple producers and
consumers:</p>
<figure class="fig"><img src="__FIG_11_11_BUFFER__" alt="Figure 11.11" loading="lazy">
<figcaption><strong>Figure 11.11</strong> — A bounded buffer has a fixed size (book
p. 359).</figcaption></figure>
<div class="code"><span class="code-label">Listing 11.20 — BoundedBuffer with two counting semaphores (book pp. 361–362)</span><pre><code>template &lt;class T, int N&gt;
class BoundedBuffer {
  std::array&lt;T, N&gt; buf_;
  std::size_t read_pos_{};
  std::size_t write_pos_{};
  std::mutex m_;
  std::counting_semaphore&lt;N&gt; n_empty_slots_{N}; // New
  std::counting_semaphore&lt;N&gt; n_full_slots_{0};  // New
  void do_push(auto&amp;&amp; item) {
    n_empty_slots_.acquire();          // might block when full
    try {
      auto lock = std::unique_lock{m_};
      buf_[write_pos_] = std::forward&lt;decltype(item)&gt;(item);
      write_pos_ = (write_pos_ + 1) % N;
    } catch (...) {
      n_empty_slots_.release();
      throw;
    }
    n_full_slots_.release();           // one more full slot
  }
public:
  void push(const T&amp; item) { do_push(item); }
  void push(T&amp;&amp; item) { do_push(std::move(item)); }
  auto pop() {
    n_full_slots_.acquire();           // might block when empty
    auto item = std::optional&lt;T&gt;{};
    try {
      auto lock = std::unique_lock{m_};
      item = std::move(buf_[read_pos_]);
      read_pos_ = (read_pos_ + 1) % N;
    } catch (...) {
      n_full_slots_.release();
      throw;
    }
    n_empty_slots_.release();          // one more empty slot
    return std::move(*item);
  }
};</code></pre></div>
<p><strong>Why two semaphores?</strong> Two distinct states must be signaled: <em>full</em>
and <em>empty</em>. Producers <code>release()</code> <code>n_full_slots</code> while
consumers <code>acquire()</code> it — and vice versa for empty slots. The C++20 trio
(latch/barrier/semaphore) offers "convenient and often more efficient alternatives"
to mutex + condition variable.</p>
</section>

<section id="ch11-atomics">
<h2>128 · Atomic support in C++ (pp. 363–367)</h2>
<p>An <strong>atomic variable</strong> can be read and mutated from multiple threads
without data races — the counter example again, no mutex:</p>
<div class="code"><span class="code-label">Listing 11.21 — atomic counter (book p. 363)</span><pre><code>std::atomic&lt;int&gt; counter;

auto increment_counter(int n) {
  for (int i = 0; i &lt; n; ++i)
    ++counter; // Safe — ++ is fetch_add(1)
}</code></pre></div>
<p>Header <code>&lt;atomic&gt;</code>; typedefs like <code>std::atomic_int</code>.
Custom types work only if <strong>trivially copyable</strong> (an object fully
described by its raw bytes — no virtuals, no owned pointers):</p>
<div class="code"><span class="code-label">Listing 11.22 — trivially copyable requirement (book pp. 363–364)</span><pre><code>struct Point { int x_{}; int y_{}; };
auto p = std::atomic&lt;Point&gt;{};       // OK: trivially copyable
auto s = std::atomic&lt;std::string&gt;{}; // Error: not trivially copyable</code></pre></div>
<p><strong>The lock-free property:</strong> atomics may or may not use an internal lock
(depends on type + platform). Mutexes are banned in low-latency code (blocking +
priority inversion), so we need to <em>know</em>:</p>
<div class="code"><span class="code-label">Listing 11.23 — checking lock-freedom (book p. 364)</span><pre><code>auto variable = std::atomic&lt;int&gt;{1};
assert(variable.is_lock_free());                  // runtime
static_assert(std::atomic&lt;int&gt;::is_always_lock_free); // compile time</code></pre></div>
<p><strong>std::atomic_flag</strong> is the one type <em>guaranteed</em> lock-free on
every platform — enough to implement a conceptual <strong>spinlock</strong>:</p>
<div class="code"><span class="code-label">Listing 11.24 — spinlock with test-and-test-and-set (book p. 365)</span><pre><code>class SimpleMutex {
  std::atomic_flag is_locked_{};           // Cleared by default
public:
  auto lock() noexcept {
    while (is_locked_.test_and_set()) {
      while (is_locked_.test()) {          // Spin here
      }
    }
  }
  auto unlock() noexcept {
    is_locked_.clear();
  }
};</code></pre></div>
<p>The inner <code>test()</code> loop matters: <code>test()</code> doesn't invalidate
the cache line, <code>test_and_set()</code> does — the <em>test-and-test-and-set</em>
protocol. But spinning burns CPU… C++20 fixed that with <strong>wait/notify</strong> on
atomics:</p>
<div class="code"><span class="code-label">Listing 11.25 — spinlock with wait/notify (book p. 366)</span><pre><code>class SimpleMutex {
  std::atomic_flag is_locked_{};
public:
  auto lock() noexcept {
    while (is_locked_.test_and_set())
      is_locked_.wait(true);    // Don't spin, wait
  }
  auto unlock() noexcept {
    is_locked_.clear();
    is_locked_.notify_one();    // Notify blocked thread
  }
};</code></pre></div>
<div class="note"><strong>Side note (book p. 367):</strong> <code>wait(true)</code>
guarantees the value changed by return — but changes can be missed if the value flips
back, the lock-free <strong>ABA problem</strong>. These spinlocks are conceptual, not
production-ready (real ones need correct memory orders + yielding).</div>
</section>

<section id="ch11-sharedptr">
<h2>129 · shared_ptr in a multithreaded environment (pp. 367–370)</h2>
<p><code>make_shared&lt;int&gt;(42)</code> creates <strong>three entities</strong>: the
<code>shared_ptr</code> (stack), a <strong>control block</strong> (heap, holds the
reference count), and the <code>int</code> (heap):</p>
<figure class="fig"><img src="__FIG_11_12_SP__" alt="Figure 11.12" loading="lazy">
<figcaption><strong>Figure 11.12</strong> — One shared_ptr, its control block, ref count
= 1 (book p. 368).</figcaption></figure>
<p>When thread 2 copies the pointer it must mutate the shared control block — that
update is already thread-safe (typically a mutable atomic counter). Design lesson:
<em>mutate variables that appear read-only (const) to clients in a thread-safe way;
leave genuinely mutating functions to the client to synchronize.</em></p>
<figure class="fig"><img src="__FIG_11_13_SP2__" alt="Figure 11.13" loading="lazy">
<figcaption><strong>Figure 11.13</strong> — Two shared_ptrs on one object; the control
block is thread-safe by default (book p. 369).</figcaption></figure>
<p><strong>Summary:</strong> the <em>shared object</em> (the int) is NOT thread-safe —
lock it yourself; the <em>control block</em> already is. To make the
<code>shared_ptr</code> <em>object itself</em> (a global <code>p</code>) safe, C++20
adds a specialization:</p>
<div class="code"><span class="code-label">Listing 11.26 — atomic shared_ptr + the deletion subtlety (book p. 370)</span><pre><code>auto p = std::atomic&lt;std::shared_ptr&lt;int&gt;&gt;{}; // C++20

// Thread T1
auto f1() {
  auto new_p = std::make_shared&lt;int&gt;(std::rand());
  p.store(new_p);
}
// Thread T2
auto f2() {
  auto local_p = p.load();
  // Use local_p...
}
// Subtlety: if local_p is the last reference, the int is
// deleted on THREAD T2 — deletion can happen on either side.</code></pre></div>
<p>The specialization may or may not be lock-free (<code>is_lock_free()</code>), and
it is the documented exception to <code>std::atomic</code>'s trivially-copyable rule.</p>
</section>

<section id="ch11-atomicref">
<h2>130 · Atomic references — std::atomic_ref (pp. 370–372)</h2>
<p><code>std::atomic&lt;T&amp;&gt;</code> is illegal; C++20's <strong><code>std::atomic_ref</code></strong>
does the job: atomic operations on a <em>non-atomic object you only have a reference
to</em> — perfect for third-party structs you can't change, while keeping the
concurrency invisible to callers:</p>
<div class="code"><span class="code-label">Listing 11.27 — parallel flip_coin via atomic_ref (book pp. 371–372)</span><pre><code>struct Stats {
  int heads_{};
  int tails_{};
};

void flip_coin(std::size_t n, Stats&amp; outcomes) {
  auto flip = [&amp;outcomes](auto n) {
    auto heads = std::atomic_ref&lt;int&gt;{outcomes.heads_};
    auto tails = std::atomic_ref&lt;int&gt;{outcomes.tails_};
    for (auto i = 0u; i &lt; n; ++i) {
      random_int(0, 1) == 0 ? ++heads : ++tails;
    }
  };
  auto t1 = std::jthread{flip, n / 2};       // First half
  auto t2 = std::jthread{flip, n - (n / 2)}; // The rest
}

int main() {
  auto stats = Stats{};
  flip_coin(5000, stats);
  std::cout &lt;&lt; stats &lt;&lt; '\n';   // e.g. heads: 2592, tails: 2408
  assert((stats.tails_ + stats.heads_) == 5000);
}</code></pre></div>
<p>All concurrent accesses must go through <code>atomic_ref</code> — mixed
atomic/non-atomic access still races. C++20's atomic toolbox recap:
<code>atomic&lt;shared_ptr&lt;T&gt;&gt;</code>, <code>atomic_ref&lt;T&gt;</code>, and the
<strong>wait/notify API</strong> (lightweight alternative to condition variables).</p>
</section>

<section id="ch11-memmodel">
<h2>131 · The C++ memory model (pp. 373–377)</h2>
<p>The memory model defines <strong>how reads and writes become visible among
threads</strong> — where compiler optimizations and multicore hardware meet.
Good news: if your program is data-race-free and uses the <em>default</em> memory
order, everything behaves intuitively.</p>
<p><strong>Instruction reordering.</strong> Instructions do <em>not</em> execute in
source order — compiler and hardware reorder freely as long as no single thread can
tell:</p>
<div class="code"><span class="code-label">Listing 11.28 — harmless reordering (book pp. 373–374)</span><pre><code>int a = 10;      // 1
std::cout &lt;&lt; a;  // 2
int b = a;       // 3
std::cout &lt;&lt; b;  4
// Observed output: 1010 — lines 2 and 3 may swap freely</code></pre></div>
<p>(The book also re-shows the Chapter 4 cache-thrashing matrix: the compiler may swap
the two <code>for</code> statements — unobservable, just faster.)</p>
<p><strong>Fences.</strong> Mutexes do more than exclude threads — they create
<strong>memory fences</strong>: an <em>acquire</em> fence on lock, a <em>release</em>
fence on unlock. Nothing moves <em>above</em> the acquire line or <em>below</em> the
release line, so critical-section instructions can't escape it:</p>
<figure class="fig"><img src="__FIG_11_14_FENCE__" alt="Figure 11.14" loading="lazy">
<figcaption><strong>Figure 11.14</strong> — One-way fences limit the reordering of
instructions (book p. 376).</figcaption></figure>
<p><strong>Atomics give two things:</strong> (1) protection against <em>torn writes</em>
(always updated atomically); (2) <em>synchronization fences</em> enforcing a memory
order. The default order is <strong>sequential consistency</strong>: results look as
if operations ran in program order (interleaving is arbitrary but observable order
isn't). Relaxed orders exist for speed but trade away those guarantees:</p>
<div class="note"><strong>Book's advice (p. 377):</strong> "I strongly advise you
against using anything else except the default sequential consistency memory order,
unless you have a very thorough understanding of the effects a weaker memory model can
introduce." Fun fact: <code>shared_ptr</code>'s ref-count <em>increment</em> uses a
relaxed model — which is why <code>use_count()</code> is only approximate under
concurrency.</div>
</section>

<section id="ch11-lockfree">
<h2>132 · Example: a lock-free queue (pp. 377–380)</h2>
<p>"Lock-free programming is hard" — the book shows one simple structure with limited
scope: <strong>one reader thread, one writer thread, fixed capacity</strong>, and no
exceptions (typical of environments where exceptions are abandoned):</p>
<div class="code"><span class="code-label">Listing 11.29 — LockFreeQueue&lt;T, N&gt; (book pp. 378–379)</span><pre><code>template &lt;class T, size_t N&gt;
class LockFreeQueue {
  std::array&lt;T, N&gt; buffer_{};   // Used by both threads
  std::atomic&lt;size_t&gt; size_{0}; // Used by both threads
  size_t read_pos_{0};          // Used by reader thread
  size_t write_pos_{0};         // Used by writer thread
  static_assert(std::atomic&lt;size_t&gt;::is_always_lock_free);
  bool do_push(auto&amp;&amp; t) {      // Helper function
    if (size_.load() == N) {
      return false;
    }
    buffer_[write_pos_] = std::forward&lt;decltype(t)&gt;(t);
    write_pos_ = (write_pos_ + 1) % N;
    size_.fetch_add(1);
    return true;
  }
public:
  // Writer thread only
  bool push(T&amp;&amp; t) { return do_push(std::move(t)); }
  bool push(const T&amp; t) { return do_push(t); }
  // Reader thread only
  auto pop() -&gt; std::optional&lt;T&gt; {
    auto val = std::optional&lt;T&gt;{};
    if (size_.load() &gt; 0) {
      val = std::move(buffer_[read_pos_]);
      read_pos_ = (read_pos_ + 1) % N;
      size_.fetch_sub(1);
    }
    return val;
  }
  // Both threads may call size()
  auto size() const noexcept { return size_.load(); }
};</code></pre></div>
<p>Why is the shared <code>buffer_</code> safe without locks? Only <code>size_</code>
needs atomicity — positions are thread-exclusive, and "C++ guarantees that individual
elements in an array can be accessed without data races" as long as the two threads
never touch the <em>same element</em>.</p>
<p><strong>Real-world use:</strong> real-time audio — the audio thread cannot block,
allocate, or lock. Two queues give main⇄ audio bidirectional communication:</p>
<figure class="fig"><img src="__FIG_11_15_QUEUES__" alt="Figure 11.15" loading="lazy">
<figcaption><strong>Figure 11.15</strong> — Two lock-free queues pass state between the
main thread and a real-time audio thread (book p. 380).</figcaption></figure>
</section>

<section id="ch11-guidelines">
<h2>133 · Performance guidelines (pp. 380–383)</h2>
<p>Rule zero: <strong>make it correct first</strong>, and set up reliable measurement
before tuning.</p>
<ul>
<li><strong>Avoid contention</strong> — contention hurts so much that a "parallel"
algorithm can lose to single-threaded. Locks cause waits and context switches;
subtler: <em>locks and atomics disable compiler optimizations at runtime</em> (needed
for sequential consistency). Never "fix" this by dropping synchronization —
data races are UB; instead <strong>shorten and rarefy critical sections</strong>.</li>
<li><strong>Avoid blocking operations</strong> — a 60 FPS UI has a
<strong>16 ms</strong> budget per frame; block it longer and FPS drops. Anything that
may take more than a few milliseconds (I/O!) should be asynchronous.</li>
<li><strong>Number of threads/cores</strong> — CPU-bound work: no point exceeding the
core count (context-switch overhead degrades past the limit). I/O-bound work (web
crawler) tolerates many more threads. Control the count with a <strong>thread pool</strong>
sized to the hardware. (Chapter 14 returns to this.)</li>
<li><strong>Thread priorities</strong> — no standard API; use
<code>std::thread::native_handle()</code> + OS calls. Beware <strong>priority
inversion</strong>: a high-priority thread stuck behind a low-priority lock holder.
Real-time threads therefore cannot use locks at all — not even
<code>std::malloc()</code>.</li>
<li><strong>Thread affinity</strong> — hints to keep threads on cores with warm caches;
also non-portable (native handle; Linux example uses <code>pthread_setaffinity</code>).
"Not portable C++, but … you will likely need some non-portable configuration if you
are doing performance-critical concurrency."</li>
<li><strong>False sharing</strong> — two threads' <em>unrelated</em> data on one cache
line: they invalidate each other's line constantly. Typical when each thread owns one
element of a shared array. Fix: pad to cache lines — since C++17 the portable way:</li>
</ul>
<div class="code"><span class="code-label">Listing 11.30 — defeating false sharing (book p. 383)</span><pre><code>struct alignas(std::hardware_destructive_interference_size) Element {
  int counter_{};
};
auto elements = std::vector&lt;Element&gt;(num_threads);
// Now each element is guaranteed its own cache line.</code></pre></div>
</section>

<section id="ch11-takeaways">
<h2>134 · Chapter 11 — key takeaways (p. 383)</h2>
<ul>
<li>Run tasks concurrently with <strong>threads</strong>; protect critical sections
with <strong>locks</strong> (RAII: <code>scoped_lock</code>, <code>std::lock</code>
for multiple mutexes) or <strong>atomics</strong>; prefer <strong><code>jthread</code></strong>
(auto-join + stop tokens) over <code>thread</code>.</li>
<li>Coordinate with <strong>condition variables</strong> (producer/consumer),
<strong>futures/promises</strong> &amp; <strong>std::async</strong> (results +
exceptions without shared globals), and C++20's <strong>latch / barrier /
semaphore</strong>.</li>
<li>The <strong>C++ memory model</strong>: instructions may be reordered; atomics and
mutexes add fences; the default <strong>sequential consistency</strong> is what you
should use — relaxed orders are for experts.</li>
<li><strong>Lock-free</strong> structures (one-reader/one-writer queue) serve
latency-critical contexts like real-time audio; <strong>immutable data</strong> is
free of races by construction.</li>
<li>Performance: minimize contention and critical-section size, never block the UI
(16 ms), match threads to cores, and pad against <strong>false sharing</strong>.</li>
</ul>
</section>

<section id="ch11-demo">
<h2>135 · Live demo — Concurrency</h2>
<p>Eight runnable presets: thread creation/join and <code>jthread</code> semantics, the
racy-vs-locked-vs-atomic counter, promise/future results and exceptions, a latch
initialization barrier, the fork-join dice game (barrier completion function), the
semaphore-bounded buffer under contention, the full atomics tour
(<code>is_lock_free</code>, spinlock, <code>atomic_ref</code> coin flips), and a
single-reader/single-writer lock-free queue transferring 10,000 ordered elements.
Outputs that contain thread ids or timings vary per run — correctness asserts
don't.</p>
<div class="demo-box" data-demo="ch11">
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


def build_ch11_body() -> str:
    body = CH11_BODY
    for key, path in FIGS11.items():
        body = body.replace(key, _embed_image(path))
    leftovers = set(re.findall(r"__[A-Z0-9_]+__", body))
    if leftovers:
        raise RuntimeError("unreplaced placeholders in ch11 body: %s" % leftovers)
    return body


TOC11 = "\n      ".join([
    '<a href="#ch11-overview">11 · Overview</a>',
    '<a href="#ch11-basics">11 · Basics</a>',
    '<a href="#ch11-slicing">11 · Slicing &amp; memory</a>',
    '<a href="#ch11-races">11 · Data races</a>',
    '<a href="#ch11-mutex">11 · Mutex &amp; deadlock</a>',
    '<a href="#ch11-syncasync">11 · Sync vs async</a>',
    '<a href="#ch11-threads">11 · Threads</a>',
    '<a href="#ch11-jthread">11 · jthread</a>',
    '<a href="#ch11-critical">11 · Critical sections</a>',
    '<a href="#ch11-deadlock2">11 · std::lock</a>',
    '<a href="#ch11-cv">11 · Condition variables</a>',
    '<a href="#ch11-future">11 · Futures &amp; promises</a>',
    '<a href="#ch11-tasks">11 · Tasks</a>',
    '<a href="#ch11-latch">11 · Latches</a>',
    '<a href="#ch11-barrier">11 · Barriers</a>',
    '<a href="#ch11-semaphore">11 · Semaphores</a>',
    '<a href="#ch11-atomics">11 · Atomics</a>',
    '<a href="#ch11-sharedptr">11 · shared_ptr in MT</a>',
    '<a href="#ch11-atomicref">11 · atomic_ref</a>',
    '<a href="#ch11-memmodel">11 · Memory model</a>',
    '<a href="#ch11-lockfree">11 · Lock-free queue</a>',
    '<a href="#ch11-guidelines">11 · Guidelines</a>',
    '<a href="#ch11-takeaways">11 · Takeaways</a>',
    '<a href="#ch11-demo">11 · Live demo</a>',
])

PRESETS11 = {
    "threads": {
        "label": "Threads: ids, join, jthread, joinable states (pp. 337–343)",
        "expect": "run",
        "note": "Book pp. 337-343: main thread id, a joined std::thread, the "
                "hardware_concurrency() count, joinable-state checks "
                "(default/moved/joined are NOT joinable), and std::jthread "
                "joining automatically at destruction. Thread ids vary per run.",
        "code": r"""#include <chrono>
#include <iostream>
#include <thread>

void print() {
  std::this_thread::sleep_for(std::chrono::milliseconds(50));
  std::cout << "worker thread id: "
            << std::this_thread::get_id() << "\n";
}

int main() {
  std::cout << "main thread id:  "
            << std::this_thread::get_id() << "\n";

  // Book p. 338: create + join (join blocks until finished)
  auto t1 = std::thread{print};
  std::cout << "joinable after create: " << t1.joinable() << "\n";
  t1.join();
  std::cout << "joinable after join:   " << t1.joinable() << "\n";

  // Book p. 339: default-constructed and moved-from: not joinable
  auto t2 = std::thread{};
  std::cout << "default-constructed joinable: "
            << t2.joinable() << "\n";

  // Book p. 340: hardware threads (0 = unknown)
  auto hw = std::thread::hardware_concurrency();
  std::cout << "hardware_concurrency: " << hw << "\n";

  // Book p. 342: jthread joins automatically at destruction
  {
    auto jt = std::jthread{print};
    std::cout << "jthread joinable: " << jt.joinable() << "\n";
  } // <- destructor joins here, output appears after this line
  std::cout << "jthread scope ended (auto-joined)\n";
}
""",
    },
    "race": {
        "label": "Counter: racy vs locked vs atomic (pp. 343–344, 363)",
        "expect": "run",
        "note": "Book pp. 343-344: WITHOUT synchronization the assert fails "
                "(author saw 137182234 instead of 200000000). This demo "
                "prints the racy result (UB — demonstration only!), then "
                "shows the scoped_lock and std::atomic versions, which are "
                "both exact. The racy count usually loses updates but may "
                "occasionally equal the expected value.",
        "code": r"""#include <atomic>
#include <cassert>
#include <iostream>
#include <mutex>
#include <thread>

int racy_counter = 0;
void racy_inc(int n) {
  for (int i = 0; i < n; ++i) ++racy_counter;   // NO protection
}

int locked_counter = 0;
std::mutex m;
void locked_inc(int n) {
  for (int i = 0; i < n; ++i) {
    auto lock = std::scoped_lock{m};
    ++locked_counter;
  }
}

std::atomic<int> atomic_counter{0};
void atomic_inc(int n) {
  for (int i = 0; i < n; ++i) ++atomic_counter; // fetch_add
}

int main() {
  constexpr auto n = 2'000'000;
  constexpr auto expected = n * 2;

  {
    auto t1 = std::jthread{racy_inc, n};
    auto t2 = std::jthread{racy_inc, n};
  } // jthread joins at scope exit
  std::cout << "racy:   " << racy_counter
            << " (expected " << expected << ")\n";

  {
    auto t1 = std::jthread{locked_inc, n};
    auto t2 = std::jthread{locked_inc, n};
  }
  std::cout << "locked: " << locked_counter << "\n";
  assert(locked_counter == expected);

  {
    auto t1 = std::jthread{atomic_inc, n};
    auto t2 = std::jthread{atomic_inc, n};
  }
  std::cout << "atomic: " << atomic_counter << "\n";
  assert(atomic_counter == expected);
  std::cout << "locked and atomic versions are exact\n";
}
""",
    },
    "promise": {
        "label": "Futures & promises: value + exception (pp. 348–351)",
        "expect": "run",
        "note": "Book pp. 348-351: promise/future delivering Result: 9, "
                "propagating 'Divide by zero exception' across threads, and "
                "the task-based std::async rewrite delivering the same "
                "result with no promise plumbing at all.",
        "code": r"""#include <functional>
#include <future>
#include <iostream>
#include <stdexcept>
#include <thread>

int divide(int a, int b) {
  if (b == 0) {
    throw std::runtime_error{"Divide by zero exception"};
  }
  return a / b;
}

// Book p. 348: promise as an out-parameter
auto divide_promise(int a, int b, std::promise<int>& p) {
  if (b == 0) {
    auto e = std::runtime_error{"Divide by zero exception"};
    p.set_exception(std::make_exception_ptr(e));
  } else {
    p.set_value(a / b);
  }
}

int main() {
  // (1) promise/future — success path (book p. 349)
  {
    auto p = std::promise<int>{};
    std::thread(divide_promise, 45, 5, std::ref(p)).detach();
    auto f = p.get_future();
    const auto& result = f.get();   // blocks until ready
    std::cout << "Result: " << result << "\n";
  }
  // (2) promise/future — exception path
  {
    auto p = std::promise<int>{};
    std::thread(divide_promise, 45, 0, std::ref(p)).detach();
    auto f = p.get_future();
    try {
      const auto& result = f.get();
      std::cout << "Result: " << result << "\n";
    } catch (const std::exception& e) {
      std::cout << "Caught exception: " << e.what() << "\n";
    }
  }
  // (3) task-based model (book p. 351)
  {
    auto future = std::async(divide, 45, 5);
    const auto& result = future.get();
    std::cout << "async Result: " << result << "\n";
  }
}
""",
    },
    "latch": {
        "label": "std::latch initialization barrier (pp. 352–354)",
        "expect": "run",
        "note": "Book pp. 353-354: two workers prefault their stacks, then "
                "arrive_and_wait() on a latch; only after BOTH arrived does "
                "work start. Also exercises count_down/wait/try_wait and the "
                "'latch cannot be reused' rule (try_wait stays true).",
        "code": r"""#include <algorithm>
#include <cassert>
#include <chrono>
#include <iostream>
#include <latch>
#include <thread>
#include <vector>

void prefault_stack() {
  constexpr auto stack_size = 100u * 1024u;  // book: 500 KB
  volatile unsigned char mem[stack_size];    // no optimization
  std::fill(std::begin(mem), std::end(mem), 0);
}

int main() {
  // The API tour (book p. 352)
  auto lat = std::latch{3};
  lat.count_down();               // 2 left
  lat.count_down();               // 1 left
  std::cout << "try_wait before zero: " << lat.try_wait() << "\n";
  lat.count_down();               // 0
  std::cout << "try_wait at zero:     " << lat.try_wait() << "\n";
  lat.wait();                     // returns immediately
  // Book p. 354: there is NO reset — once zero, a latch stays
  // zero; multiple sync points need std::barrier instead.

  // The real example (book p. 354)
  constexpr auto n_threads = 2;
  auto initialized = std::latch{n_threads};
  auto threads = std::vector<std::thread>{};
  for (auto i = 0; i < n_threads; ++i) {
    threads.emplace_back([&, i] {
      prefault_stack();
      initialized.arrive_and_wait();   // wait for the OTHER thread
      std::cout << "worker " << i << " starts work\n";
    });
  }
  initialized.wait();
  std::cout << "Initialized, starting to work\n";
  for (auto&& t : threads) t.join();
}
""",
    },
    "barrier": {
        "label": "Fork-join dice game with std::barrier (pp. 355–357)",
        "expect": "run",
        "note": "Book pp. 356-357: five threads each roll one die per round; "
                "the barrier's completion function (the JOIN step) counts "
                "rounds and checks for all sixes. thread_local RNG keeps the "
                "engine thread-safe without locks. Expect a few hundred to "
                "a few thousand rounds — random each run.",
        "code": r"""#include <algorithm>
#include <array>
#include <barrier>
#include <cassert>
#include <iostream>
#include <random>
#include <thread>
#include <vector>

auto random_int(int min, int max) {
  // One engine instance per thread (book p. 356)
  static thread_local auto engine =
      std::default_random_engine{std::random_device{}()};
  auto dist = std::uniform_int_distribution<>{min, max};
  return dist(engine);
}

int main() {
  constexpr auto n = 5;                 // number of dice
  auto done = false;
  auto dice = std::array<int, n>{};
  auto threads = std::vector<std::thread>{};
  auto n_turns = 0;

  auto check_result = [&] {             // completion function
    ++n_turns;
    auto is_six = [](auto i) { return i == 6; };
    done = std::all_of(dice.begin(), dice.end(), is_six);
  };
  auto bar = std::barrier{n, check_result};

  for (int i = 0; i < n; ++i) {
    threads.emplace_back([&, i] {
      while (!done) {
        dice[i] = random_int(1, 6);     // roll
        bar.arrive_and_wait();          // join
      }
    });
  }
  for (auto&& t : threads) t.join();

  std::cout << "all sixes after " << n_turns << " turns\n";
  assert(n_turns >= 1);
}
""",
    },
    "bounded": {
        "label": "BoundedBuffer with counting semaphores (pp. 358–362)",
        "expect": "run",
        "note": "Book pp. 361-362: two counting semaphores — n_empty_slots "
                "blocks producers when full, n_full_slots blocks consumers "
                "when empty. Here 2 producers push 100 ints each through a "
                "buffer of capacity 8 while 2 consumers pop all 200; every "
                "value arrives exactly once.",
        "code": r"""#include <array>
#include <atomic>
#include <cassert>
#include <iostream>
#include <mutex>
#include <optional>
#include <semaphore>
#include <thread>
#include <vector>

template <class T, int N>
class BoundedBuffer {                  // book pp. 361-362
  std::array<T, N> buf_;
  std::size_t read_pos_{};
  std::size_t write_pos_{};
  std::mutex m_;
  std::counting_semaphore<N> n_empty_slots_{N};
  std::counting_semaphore<N> n_full_slots_{0};
  void do_push(auto&& item) {
    n_empty_slots_.acquire();          // block when full
    try {
      auto lock = std::unique_lock{m_};
      buf_[write_pos_] = std::forward<decltype(item)>(item);
      write_pos_ = (write_pos_ + 1) % N;
    } catch (...) {
      n_empty_slots_.release();
      throw;
    }
    n_full_slots_.release();
  }
public:
  void push(const T& item) { do_push(item); }
  void push(T&& item) { do_push(std::move(item)); }
  auto pop() {
    n_full_slots_.acquire();           // block when empty
    auto item = std::optional<T>{};
    try {
      auto lock = std::unique_lock{m_};
      item = std::move(buf_[read_pos_]);
      read_pos_ = (read_pos_ + 1) % N;
    } catch (...) {
      n_full_slots_.release();
      throw;
    }
    n_empty_slots_.release();
    return std::move(*item);
  }
};

int main() {
  constexpr int per_producer = 100;
  constexpr int n_producers = 2;
  constexpr int total = per_producer * n_producers;
  auto buf = BoundedBuffer<int, 8>{};

  auto producer = [&](int base) {
    for (int i = 0; i < per_producer; ++i)
      buf.push(base + i);
  };
  std::atomic<int> consumed{0};
  std::atomic<long long> sum{0};
  auto consumer = [&] {
    for (;;) {
      auto v = buf.pop();   // blocks; returns int (book's pop)
      if (v < 0) {          // sentinel: stop
        buf.push(-1);       // pass it on to the other consumer
        break;
      }
      sum += v;
      ++consumed;
    }
  };

  auto c1 = std::jthread{consumer};
  auto c2 = std::jthread{consumer};
  auto p1 = std::jthread{producer, 0};
  auto p2 = std::jthread{producer, per_producer};
  p1.join(); p2.join();
  buf.push(-1); buf.push(-1);          // one sentinel each
  c1.join(); c2.join();

  // sum of 0..199 = 199*200/2 = 19900
  std::cout << "consumed: " << consumed << ", sum: " << sum << "\n";
  assert(consumed == total);
  assert(sum == 19900);
}
""",
    },
    "atomic": {
        "label": "Atomics tour: lock-free, spinlock, atomic_ref (pp. 363–372)",
        "expect": "run",
        "note": "Book pp. 364-372: atomic<int> counter is exact; "
                "is_always_lock_free holds on x86-64; the test-and-test-and-"
                "set spinlock from p. 365 protects a counter; and "
                "atomic_ref< int> parallelizes flip_coin with an "
                "unmodifiable Stats struct (heads+tails == 5000).",
        "code": r"""#include <atomic>
#include <cassert>
#include <iostream>
#include <random>
#include <thread>

std::atomic<int> counter{0};
void atomic_inc(int n) {
  for (int i = 0; i < n; ++i) ++counter;
}

// Book p. 365: conceptual spinlock (test-and-test-and-set)
class SimpleMutex {
  std::atomic_flag is_locked_{};
public:
  auto lock() noexcept {
    while (is_locked_.test_and_set()) {
      while (is_locked_.test()) { /* spin */ }
    }
  }
  auto unlock() noexcept { is_locked_.clear(); }
};

int guarded = 0;
SimpleMutex sm;
void spin_inc(int n) {
  for (int i = 0; i < n; ++i) {
    sm.lock();
    ++guarded;
    sm.unlock();
  }
}

int random_int(int min, int max) {
  static thread_local auto engine =
      std::default_random_engine{std::random_device{}()};
  return std::uniform_int_distribution<>{min, max}(engine);
}

struct Stats { int heads_{}; int tails_{}; };   // book p. 371
std::ostream& operator<<(std::ostream& os, const Stats& s) {
  return os << "heads: " << s.heads_ << ", tails: " << s.tails_;
}

void flip_coin(std::size_t n, Stats& outcomes) {
  auto flip = [&outcomes](auto n) {
    auto heads = std::atomic_ref<int>{outcomes.heads_};
    auto tails = std::atomic_ref<int>{outcomes.tails_};
    for (auto i = 0u; i < n; ++i)
      random_int(0, 1) == 0 ? ++heads : ++tails;
  };
  auto t1 = std::jthread{flip, n / 2};
  auto t2 = std::jthread{flip, n - (n / 2)};
}

int main() {
  // (1) atomic counter — exact (book p. 363)
  {
    auto t1 = std::jthread{atomic_inc, 1'000'000};
    auto t2 = std::jthread{atomic_inc, 1'000'000};
  }
  std::cout << "atomic counter: " << counter << "\n";
  assert(counter == 2'000'000);

  // (2) lock-freedom checks (book p. 364)
  auto v = std::atomic<int>{1};
  std::cout << "is_lock_free: " << v.is_lock_free() << "\n";
  static_assert(std::atomic<int>::is_always_lock_free);

  // (3) spinlock protecting a plain int (book p. 365)
  {
    auto t1 = std::jthread{spin_inc, 500'000};
    auto t2 = std::jthread{spin_inc, 500'000};
  }
  std::cout << "spinlock guarded: " << guarded << "\n";
  assert(guarded == 1'000'000);

  // (4) atomic_ref coin flips (book p. 372)
  auto stats = Stats{};
  flip_coin(5000, stats);
  std::cout << stats << "\n";
  assert((stats.tails_ + stats.heads_) == 5000);
  std::cout << "all atomic operations exact\n";
}
""",
    },
    "lfqueue": {
        "label": "Lock-free queue: 10k ordered elements (pp. 377–379)",
        "expect": "run",
        "note": "Book pp. 378-379: LockFreeQueue with one writer thread and "
                "one reader thread — no locks anywhere. The writer pushes "
                "0..9999; the reader pops them and verifies the order is "
                "perfect (size_ is the only atomic data member).",
        "code": r"""#include <array>
#include <atomic>
#include <cassert>
#include <iostream>
#include <optional>
#include <thread>

template <class T, size_t N>
class LockFreeQueue {                  // book pp. 378-379
  std::array<T, N> buffer_{};
  std::atomic<size_t> size_{0};
  size_t read_pos_{0};                 // reader thread only
  size_t write_pos_{0};                // writer thread only
  static_assert(std::atomic<size_t>::is_always_lock_free);
  bool do_push(auto&& t) {
    if (size_.load() == N) return false;
    buffer_[write_pos_] = std::forward<decltype(t)>(t);
    write_pos_ = (write_pos_ + 1) % N;
    size_.fetch_add(1);
    return true;
  }
public:
  bool push(T&& t) { return do_push(std::move(t)); }
  bool push(const T& t) { return do_push(t); }
  auto pop() -> std::optional<T> {
    auto val = std::optional<T>{};
    if (size_.load() > 0) {
      val = std::move(buffer_[read_pos_]);
      read_pos_ = (read_pos_ + 1) % N;
      size_.fetch_sub(1);
    }
    return val;
  }
  auto size() const noexcept { return size_.load(); }
};

int main() {
  constexpr size_t N = 64;
  constexpr int total = 10'000;
  auto q = LockFreeQueue<int, N>{};

  auto writer = [&] {
    for (int i = 0; i < total; ++i)
      while (!q.push(i)) { /* full — retry */ }
  };
  auto reader = [&] {
    int expected = 0;
    while (expected < total) {
      if (auto v = q.pop()) {
        assert(*v == expected);       // order is preserved
        ++expected;
      }                              // empty — retry (lock-free)
    }
    std::cout << "received " << expected
              << " elements in perfect order\n";
  };

  auto w = std::jthread{writer};
  auto r = std::jthread{reader};
  w.join(); r.join();
  std::cout << "final size: " << q.size() << "\n";
  assert(q.size() == 0);
}
""",
    },
}

REPLACEMENTS11 = {
    "__CH11_BODY__": lambda: build_ch11_body(),
}
