#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 27 content: Multithreaded Programming with C++."""

CHAPTER = 27
TITLE = "Multithreaded Programming with C++"
PAGES = "1037\u20131092"

INTRO = """\n<p>Chapter 27 surveys the standard C++ threading support library: why and how to run tasks in
parallel, the hazards (data races, tearing, deadlocks, false sharing), launching threads with every
kind of callable &mdash; and how <code>jthread</code> makes cancellable, auto-joining threads easy.
It then covers getting results back out of threads, the atomic operations library, mutexes and the
four lock classes, condition variables, the synchronization primitives (semaphores, latches,
barriers), promises/futures/packaged tasks/<code>async()</code>, a full multithreaded logger
example, thread pools, a glimpse of coroutines, and a set of threading design best practices.</p>"""

TABLE_INTERLEAVE = """\n<table class="booktable">
<tr><th colspan="2">Increment finishes before decrement starts (final value: 1)</th></tr>
<tr><th>Thread 1 (increment)</th><th>Thread 2 (decrement)</th></tr>
<tr><td>load value (value = 1)</td><td></td></tr>
<tr><td>increment value (value = 2)</td><td></td></tr>
<tr><td>store value (value = 2)</td><td></td></tr>
<tr><td></td><td>load value (value = 2)</td></tr>
<tr><td></td><td>decrement value (value = 1)</td></tr>
<tr><td></td><td>store value (value = 1)</td></tr>
</table>
<table class="booktable">
<tr><th colspan="2">Decrement finishes before increment starts (final value: 1)</th></tr>
<tr><th>Thread 1 (increment)</th><th>Thread 2 (decrement)</th></tr>
<tr><td></td><td>load value (value = 1)</td></tr>
<tr><td></td><td>decrement value (value = 0)</td></tr>
<tr><td></td><td>store value (value = 0)</td></tr>
<tr><td>load value (value = 0)</td><td></td></tr>
<tr><td>increment value (value = 1)</td><td></td></tr>
<tr><td>store value (value = 1)</td><td></td></tr>
</table>
<table class="booktable">
<tr><th colspan="2">Interleaved &mdash; a data race (final value: 0, increment lost!)</th></tr>
<tr><th>Thread 1 (increment)</th><th>Thread 2 (decrement)</th></tr>
<tr><td>load value (value = 1)</td><td></td></tr>
<tr><td>increment value (value = 2)</td><td></td></tr>
<tr><td></td><td>load value (value = 1)</td></tr>
<tr><td></td><td>decrement value (value = 0)</td></tr>
<tr><td>store value (value = 2)</td><td></td></tr>
<tr><td></td><td>store value (value = 0)</td></tr>
</table>"""

TABLE_DEADLOCK = """\n<table class="booktable">
<tr><th>Thread 1</th><th>Thread 2</th></tr>
<tr><td>Acquire A</td><td>Acquire B</td></tr>
<tr><td>Acquire B</td><td>Acquire A</td></tr>
<tr><td>// ... compute</td><td>// ... compute</td></tr>
<tr><td>Release B</td><td>Release A</td></tr>
<tr><td>Release A</td><td>Release B</td></tr>
</table>"""

TABLE_NAMED_ATOMIC = """\n<table class="booktable">
<tr><th>Named atomic type</th><th>Equivalent std::atomic type</th></tr>
<tr><td><code>atomic_bool</code></td><td><code>std::atomic&lt;bool&gt;</code></td></tr>
<tr><td><code>atomic_char</code></td><td><code>std::atomic&lt;char&gt;</code></td></tr>
<tr><td><code>atomic_uchar</code></td><td><code>std::atomic&lt;unsigned char&gt;</code></td></tr>
<tr><td><code>atomic_int</code></td><td><code>std::atomic&lt;int&gt;</code></td></tr>
<tr><td><code>atomic_uint</code></td><td><code>std::atomic&lt;unsigned int&gt;</code></td></tr>
<tr><td><code>atomic_long</code></td><td><code>std::atomic&lt;long&gt;</code></td></tr>
<tr><td><code>atomic_ulong</code></td><td><code>std::atomic&lt;unsigned long&gt;</code></td></tr>
<tr><td><code>atomic_llong</code></td><td><code>std::atomic&lt;long long&gt;</code></td></tr>
<tr><td><code>atomic_ullong</code></td><td><code>std::atomic&lt;unsigned long long&gt;</code></td></tr>
<tr><td><code>atomic_wchar_t</code></td><td><code>std::atomic&lt;wchar_t&gt;</code></td></tr>
<tr><td><code>atomic_flag</code></td><td>(special: a lock-free boolean flag)</td></tr>
</table>"""

TABLE_ATOMIC_WAIT = """\n<table class="booktable">
<tr><th>Member function</th><th>Description</th></tr>
<tr><td><code>wait(oldValue)</code></td><td>Blocks the thread until another thread calls <code>notify_one()</code> or <code>notify_all()</code> and the value of the atomic variable has changed (is not equal to <code>oldValue</code> anymore). If the current value is already unequal to <code>oldValue</code>, the function doesn't block at all.</td></tr>
<tr><td><code>notify_one()</code></td><td>Wakes up one thread that is blocking on a <code>wait()</code> call.</td></tr>
<tr><td><code>notify_all()</code></td><td>Wakes up all threads blocking on a <code>wait()</code> call.</td></tr>
</table>"""

TABLE_CONDVAR = """\n<table class="booktable">
<tr><th>Member function</th><th>Description</th></tr>
<tr><td><code>notify_one()</code></td><td>Wakes up one of the threads waiting on a condition variable (similar to a Windows auto-reset event).</td></tr>
<tr><td><code>notify_all()</code></td><td>Wakes up all threads waiting on a condition variable.</td></tr>
<tr><td><code>wait(unique_lock&lt;mutex&gt;&amp; lk)</code></td><td>The caller should already hold <code>lk</code>. Atomically calls <code>lk.unlock()</code> and blocks, waiting for a notification; when unblocked by <code>notify_one()</code>/<code>notify_all()</code>, calls <code>lk.lock()</code> again (possibly blocking) and returns.</td></tr>
<tr><td><code>wait_for(lk, rel_time)</code></td><td>Like <code>wait()</code>, but also unblocks when the given timeout expires.</td></tr>
<tr><td><code>wait_until(lk, abs_time)</code></td><td>Like <code>wait()</code>, but also unblocks when the system time passes the given absolute time.</td></tr>
</table>"""

TABLE_SEMA = """\n<table class="booktable">
<tr><th>Member function</th><th>Description</th></tr>
<tr><td><code>acquire()</code></td><td>Decrements the counter. When the counter is zero, blocks until it is able to decrement the counter, and then does so.</td></tr>
<tr><td><code>try_acquire()</code></td><td>Tries to decrement the counter but does not block if the counter is already zero. Returns true if the counter could be decremented, false otherwise.</td></tr>
<tr><td><code>try_acquire_for()</code></td><td>Same as <code>try_acquire()</code> but tries for a given duration.</td></tr>
<tr><td><code>try_acquire_until()</code></td><td>Same as <code>try_acquire()</code> but tries until the system time reaches a given time.</td></tr>
<tr><td><code>release()</code></td><td>Increments the counter by a given number and unblocks threads that are blocking in their <code>acquire()</code> call.</td></tr>
</table>"""

SECTIONS = [
    (3, "Introduction",
     """\n<p>There are three major styles of executing multiple tasks: single-threaded (everything in
one thread), multithreaded (parallel threads inside one process), and multiprocess (separate
processes). Multithreading matters not just for gaming but for computationally intensive tasks:
AI, machine learning, image/video manipulation, protein folding, signal processing (SETI), and so
on. C++98/03 had no standard support &mdash; C++11 introduced a cross-platform threading library
(the current standard targets CPUs, not GPUs).</p>
<p>Two reasons to write multithreaded code: split an independent computational problem across
processor units for an almost linear speed-up (Figure 27.1: four image parts processed
sequentially on one core, on two cores, on four), and modularize along orthogonal axes &mdash; run
long computations in a worker thread so the UI thread stays responsive.</p>
<p><b>NOTE</b> To prevent multithreading problems, design programs so that multiple threads need
not read and write shared memory &mdash; or use a synchronization mechanism (Mutual Exclusion) or
atomic operations (Atomic Operations Library).</p>""", []),
    (4, "Race Conditions",
     """\n<p>Race conditions occur when multiple threads access shared resources; in memory shared
between threads they are called <b>data races</b>: several threads touch the same variable and at
least one writes. Increment/decrement of a shared value means load, modify, store &mdash; and on
modern x86 the INC/DEC instructions are not atomic, so other instructions can interleave. If the
two operations run strictly one after the other, the final value is 1 either way; if their
instructions interleave, the final value is 0 &mdash; the increment's effect is lost.</p>""",
     [("Note", "<b>Table 27.1:</b> Increment/decrement interleavings of a shared variable (initial value 1)." + TABLE_INTERLEAVE)]),
    (4, "Tearing",
     """\n<p>Tearing is a specific consequence of a data race. A <b>torn read</b>: one thread has
written only part of the data when another thread reads it, seeing inconsistent data. A <b>torn
write</b>: two threads write different parts of the data simultaneously, and the combined final
result is inconsistent.</p>""", []),
    (4, "Deadlocks",
     """\n<p>Threads that need two resources protected by two mutexes can deadlock by acquiring them
in different orders (Table 27.2). If thread 1 acquires A then waits for B while thread 2 holds B
and waits for A, both wait indefinitely &mdash; the cycle in Figure 27.2 depicts the deadlock.
Always acquire permissions in the same order; or add mechanisms to break deadlocks, e.g. try for
a limited time to acquire a resource and give up if it does not succeed (std::timed_mutex, see
below).</p>""",
     [("Note", "<b>Table 27.2:</b> Two threads acquiring the same two resources in opposite order &mdash; a deadlock recipe." + TABLE_DEADLOCK)]),
    (4, "False Sharing",
     """\n<p>Modern CPUs cache memory in cache lines (usually 64 bytes). False sharing (Figure 27.3)
happens when two threads on different cores write to <i>different</i> variables that live in the
<i>same</i> cache line: each core must keep its cached copy in sync with the other's writes, so
the threads keep invalidating each other's caches and performance can degrade dramatically. You
can optimize data structures with explicit padding &mdash; at the cost of using more memory.</p>""", []),
    (3, "Threads",
     """\n<p><code>std::thread</code> executes a callable in a new thread. All its constructor
arguments are <i>copied</i> into the new thread's storage; <code>std::ref()</code> passes a
reference instead. <code>join()</code> blocks until the thread finishes; until then (or an
explicit <code>detach()</code>), the <code>thread</code> object owns an active thread and its
destructor calls <code>std::terminate()</code>. Forgetting to handle join/detach is the classic
<code>std::thread</code> pitfall &mdash; <code>std::jthread</code> solves it.</p>""", []),
    (4, "Launching Threads",
     """\n<p>A free function pointer, a function object, a lambda, or a member function pointer &mdash;
all work as thread callables. Watch output interleaving: with unsynchronized writes to
<code>cout</code>, even a single <code>print()</code> line can tear across threads
(&ldquo;Counter 1 has value 0Counter 2 has value 0&rdquo;). Splitting <code>print()</code> into
<code>&lt;&lt;</code> + <code>endl</code> calls makes tearing <i>more</i> likely, not less. The
interleaving of complete lines is scheduler-dependent and may change on every run.</p>""", []),
    (4, "Thread-Local Storage",
     """\n<p>A global variable is shared by all threads; a <code>thread_local</code> variable gets a
fresh copy per thread. With <code>int k</code> shared and <code>thread_local int n</code> per
thread, two sequential threads see <code>k</code> accumulate (0 then 1) while <code>n</code>
restarts at 0 each time. Storage rules: <code>thread_local</code> works at namespace scope
(internal/external linkage), as <code>static</code> class member (but not as non-static member),
and as function-local (implicitly static) variable.</p>""", []),
    (4, "Canceling Threads",
     """\n<p><code>std::jthread</code> (C++20) joins automatically in its destructor and supports
cooperative cancellation: if the callable takes a <code>std::stop_token</code> as first parameter,
the thread receives the token; <code>request_stop()</code> on the <code>jthread</code> sets it,
and the thread polls <code>stop_requested()</code>. Cancellation is cooperative &mdash; the thread
itself decides when to stop.</p>""", []),
    (4, "Retrieving Results from Threads",
     """\n<p>The easiest way to get a result out of a thread: put the callable (function object) in
the <code>jthread</code> by reference with <code>std::ref()</code> and read its state after
<code>join()</code> &mdash; the <code>Calculator</code> example computes 21&times;2 = 42 in the
worker and the main thread reads the result. (Without <code>ref()</code>, the thread gets a
<i>copy</i> and the original object never sees the result.)</p>""", []),
    (4, "Copying and Rethrowing Exceptions",
     """\n<p>An uncaught exception in a thread calls <code>std::terminate()</code> &mdash; it cannot
be caught in another thread. The <code>std::exception_ptr</code> family bridges the gap:
<code>current_exception()</code> captures the in-flight exception,
<code>rethrow_exception()</code> rethrows it elsewhere, and
<code>make_exception_ptr()</code> wraps a new one. The worker thread catches its own exception,
stores it via <code>current_exception()</code>, and the main thread rethrows and handles it after
the join.</p>""", []),
    (3, "Atomic Operations Library",
     """\n<p>A plain shared <code>int counter</code> incremented from multiple threads is a data
race; the fix can be as simple as <code>std::atomic&lt;int&gt;</code> &mdash; the same
<code>++counter</code> then executes atomically, without an explicit synchronization mechanism
(underneath, atomic operations are used). Any trivially copyable type can be an
<code>std::atomic&lt;T&gt;</code>; check <code>is_lock_free()</code> to see whether it gets
lock-free hardware support. Named aliases exist for the common types (Table 27.3).</p>""",
     [("Note", "<b>Table 27.3:</b> Named atomic type aliases." + TABLE_NAMED_ATOMIC)]),
    (4, "Atomic Operations",
     """\n<p><code>compare_exchange_strong(expected, desired)</code> is the classic atomic building
block: if the value equals <code>expected</code>, set it to <code>desired</code> and return true;
otherwise copy the actual value into <code>expected</code> and return false &mdash; retry in a
loop to compute atomically (e.g., <code>atomicallyMultiply</code>). Read-modify-write helpers
<code>fetch_add()</code>/<code>fetch_sub()</code>/<code>fetch_and()</code>/<code>fetch_or()</code>/<code>fetch_xor()</code>
return the <i>old</i> value. Each accepts an optional <code>memory_order</code>
(<code>relaxed</code>, <code>consume</code>, <code>acquire</code>, <code>release</code>,
<code>acq_rel</code>, <code>seq_cst</code>); only use weaker orderings when you really know what
you are doing.</p>
<p>With 10 threads incrementing 100 times through a plain <code>int&amp;</code>, the final result
is unpredictable (982, 977, 984, &hellip; in practice); with <code>atomic&lt;int&gt;</code> it is
always 1000.</p>""", []),
    (4, "Atomic Smart Pointers and References",
     """\n<p><code>std::atomic&lt;shared_ptr&lt;T&gt;&gt;</code>/<code>atomic&lt;weak_ptr&lt;T&gt;&gt;</code>
give thread-safe access to shared pointers. And when you cannot change the type of the shared
variable, <code>std::atomic_ref&lt;int&gt;</code> wraps an existing <code>int</code> with atomic
operations for its lifetime (mind the alignment requirement). A simple way to reduce contention:
have each thread accumulate locally and add its subtotal to the shared atomic once.</p>""", []),
    (4, "Using Atomic Types",
     """\n<p>The multi-threaded counter examples of the previous section are the standard
demonstration of atomic types: the non-atomic run loses updates (different wrong results on every
run), the atomic and <code>atomic_ref</code> runs always report 1000.</p>""", []),
    (4, "Waiting on Atomic Variables",
     """\n<p><code>wait()</code>/<code>notify_one()</code>/<code>notify_all()</code> on atomics
(Table 27.4) let a thread sleep until a value changes without burning CPU in a spin loop: the
waiting thread calls <code>value.wait(0)</code> and sleeps while the value is 0; the main thread
sets the value to 1 and calls <code>notify_all()</code>, and the waiter wakes with
&ldquo;value = 1&rdquo;.</p>""",
     [("Note", "<b>Table 27.4:</b> Wait/notify member functions of std::atomic and atomic_ref." + TABLE_ATOMIC_WAIT)]),
    (3, "Mutual Exclusion",
     """\n<p>If threads read and write shared data, only one thread at a time may change it. Scalars
can often be synchronized with atomic operations; more complex data needs explicit
synchronization &mdash; the Standard Library provides mutex and lock classes for exactly
that.</p>""", []),
    (4, "Mutex Classes",
     """\n<p>A <b>mutex</b> (mutual exclusion object) grants exclusive access. The library offers
<code>mutex</code>, <code>recursive_mutex</code> (re-lockable by the same thread),
<code>timed_mutex</code>/<code>recursive_timed_mutex</code> (with
<code>try_lock_for()</code>/<code>try_lock_until()</code>),
<code>shared_mutex</code>/<code>shared_timed_mutex</code> (reader/writer locks with
<code>lock_shared()</code>/<code>try_lock_shared()</code>), each with
<code>lock()</code>/<code>try_lock()</code>/<code>unlock()</code>. A minimal spinlock can even be
built from <code>atomic_flag</code>: <code>test_and_set()</code> spins until the lock is
acquired, <code>clear()</code> releases it &mdash; 50 threads &times; 100 guarded
<code>push_back()</code> calls yield exactly the expected 5000 elements.</p>""", []),
    (4, "Locks",
     """\n<p>Four RAII lock classes wrap mutexes: <code>std::lock_guard</code> (locks in the
constructor, unlocks in the destructor), <code>unique_lock</code> (flexible: deferred,
try, adopt, timed constructors; manual <code>lock()</code>/<code>unlock()</code>),
<code>shared_lock</code> (for shared/read locks), and <code>scoped_lock</code> (RAII over
<i>several</i> mutexes at once). The panel lists the constructor signatures.</p>""", []),
    (4, "Acquiring Multiple Locks at Once",
     """\n<p>Two locks acquired one by one can deadlock the other way around; the generic
<code>std::lock(lock1, lock2)</code> acquires several locks without deadlock. Prefer
<code>scoped_lock</code>: <code>scoped_lock locks { m1, m2 }</code> does it in one line (class
template argument deduction), and a small <code>make_scoped_lock()</code> helper over an
<code>array&lt;mutex, N&gt;</code> (built on <code>index_sequence</code>) locks them all.</p>""", []),
    (4, "std::call_once",
     """\n<p><code>std::call_once</code> with a <code>std::once_flag</code> guarantees a function
runs exactly once no matter how many threads try. Only the <i>effective</i> invocation calls the
function (if it throws, the exception propagates and another caller is retried); all other calls
block until the effective call finishes (Figure 27.4). The three-thread demo initializes shared
resources exactly once before all three &ldquo;Processing&rdquo; lines.</p>""", []),
    (4, "Examples Using Mutexes",
     """\n<p><b>Thread-safe writing to streams</b>: <code>std::osyncstream</code> (from
<code>&lt;syncstream&gt;</code>) buffers output and atomically flushes its contents into the
wrapped stream on destruction &mdash; no torn lines. <b>Using mutexes</b>: a
<code>lock_guard</code> around each <code>cout</code> statement serializes whole lines. <b>Using
timed mutexes</b>: <code>unique_lock lock { ms_timedMutex, 200ms }</code> gives up after 200ms
and skips the output instead of blocking forever.</p>""", []),
    (4, "Double-Checked Locking",
     """\n<p>Checking a flag before taking a lock speeds up the common path, but the check must be
repeated <i>inside</i> the lock (the first check alone races). Even so, double-checked locking
with plain booleans is subtle and error-prone; a modern alternative is an
<code>atomic&lt;bool&gt;</code> flag checked outside and re-checked under a
<code>unique_lock</code> &mdash; or simply <code>std::call_once</code>.</p>""", []),
    (3, "Condition Variables",
     """\n<p>Condition variables let a thread block until another thread signals a condition &mdash;
explicit inter-thread communication (comparable to Windows event objects).
<code>&lt;condition_variable&gt;</code> provides <code>std::condition_variable</code> (waits only
on <code>unique_lock&lt;mutex&gt;</code>, maximally efficient) and
<code>std::condition_variable_any</code> (any lock type with
<code>lock()</code>/<code>unlock()</code>). Table 27.5 lists the members; the overloads of
<code>wait()</code>/<code>wait_for()</code>/<code>wait_until()</code> accepting a predicate are
equivalent to <code>while (!pred()) wait(lk);</code>.</p>""",
     [("Note", "<b>Table 27.5:</b> std::condition_variable member functions." + TABLE_CONDVAR)]),
    (4, "Spurious Wake-Ups",
     """\n<p>A waiting thread can wake up even when nobody called a notify function and no timeout
expired &mdash; a spurious wake-up. A waiter must therefore always check <i>why</i> it woke; the
predicate overloads of <code>wait()</code> do this for you.</p>""", []),
    (4, "Using Condition Variables",
     """\n<p>The canonical producer/consumer queue: the producer takes a
<code>lock_guard</code>, pushes the entry, and calls <code>notify_all()</code>; the consumer holds
a <code>unique_lock</code> and waits with a predicate (<code>!m_queue.empty()</code>), then
processes the item and pops it. (When notifying after unlocking the mutex is possible, unlock
first and then notify.)</p>""", []),
    (3, "Latches",
     """\n<p>A <code>std::latch</code> is a single-use countdown: constructed with an initial
counter, worker threads call <code>count_down()</code> when done and the waiting thread blocks in
<code>wait()</code> until the counter reaches zero. Two uses: wait for N workers to finish, or
invert it &mdash; a latch of 1 held by the main thread lets workers do their initialization and
then block until <code>count_down()</code> releases them all at once.</p>""", []),
    (3, "Barriers",
     """\n<p>A <code>std::barrier</code> is a reusable rendezvous: each thread calls
<code>arrive_and_wait()</code>; when all arrive, an optional <code>completionCallback</code> runs
once (in one of the arriving threads) and everyone is released for the next phase. The robot
example runs iterations: two robot threads work, meet at the barrier, the callback prepares the
next iteration (or stops the robots via <code>request_stop()</code> after the last one).</p>""", []),
    (3, "Semaphores",
     """\n<p>Semaphores are lightweight synchronization primitives and building blocks for mutexes,
latches, and barriers: a counter of slots, decremented by <code>acquire()</code> and incremented
by <code>release()</code>. <code>std::counting_semaphore</code> models a non-negative resource
count; <code>std::binary_semaphore</code> has a single slot (free or not), perfect as a mutex
building block. Table 27.6 lists the members; a counting semaphore with 4 allows exactly four
concurrent threads out of ten. Initialized to 0, a semaphore becomes a simple thread-notification
mechanism instead of a condition variable.</p>""",
     [("Note", "<b>Table 27.6:</b> Semaphore member functions." + TABLE_SEMA)]),
    (3, "Futures",
     """\n<p><code>std::thread</code> alone makes results and exceptions hard to channel back.
<code>&lt;future&gt;</code> provides one-shot communication: a <code>std::promise&lt;T&gt;</code>
is given to the worker, which stores a value with <code>set_value()</code> (or an exception with
<code>set_exception()</code>); the main thread holds the paired
<code>std::future&lt;T&gt;</code> and calls <code>get()</code> exactly once
(blocking), or <code>wait_for()</code>/<code>wait_until()</code> to poll.
<code>set_value_at_thread_exit()</code> delays publication until thread exit.</p>
<p><code>std::packaged_task</code> wraps any callable: run it on a thread (moved in with its
arguments) and read the result from its future. <code>std::async()</code> goes further &mdash; it
returns a future directly and runs with the <code>launch::async</code> or
<code>launch::deferred</code> policy (note: a returned future blocks in its destructor until the
result is available). <code>std::shared_future</code> (e.g. created with
<code>get_future().share()</code>) allows <code>get()</code> from multiple threads &mdash; the
two-waiter example broadcasts a parameter to both once it is set.</p>""", []),
    (4, "Exception Handling",
     """\n<p>If the callable behind a future throws, the exception is stored in the future and
rethrown by <code>get()</code> &mdash; catch it around <code>get()</code> as usual. This is the
safe way to move exceptions across threads.</p>""", []),
    (3, "Example: Multithreaded Logger Class",
     """\n<p>The chapter's capstone: a <code>Logger</code> with a background thread draining a
queue of log entries to a file. <code>log()</code> locks the mutex, pushes the entry, and notifies
the condition variable; <code>processEntries()</code> waits (predicate: queue non-empty), swaps
the queue into a local one under the lock, then processes it <i>outside</i> the lock to keep the
critical section short. The destructor sets an <code>m_exit</code> flag under the lock, notifies,
and joins &mdash; <code>join()</code> <i>outside</i> the locked block, since the lock must be
released first. A polling variant sleeps briefly before checking the queue. The book warns
plainly: even this simple task shows that writing correct multithreaded code is hard &mdash; test
thoroughly!</p>""", []),
    (3, "Thread Pools",
     """\n<p>Creating and destroying threads for every small task is expensive, and too many
concurrent threads hurt more than they help (context switching). A <b>thread pool</b> keeps a
fixed number of worker threads alive, each looping: pull a task from a shared queue, process it,
repeat &mdash; with shutdown signaling (a flag and/or notification) when the pool goes down.
Because processing isn't uniform, pools sometimes reserve a dedicated thread for high-priority or
long-running work.</p>""", []),
    (3, "Coroutines",
     """\n<p>C++20 coroutines are functions that can suspend and resume, keeping their state
between calls &mdash; the building blocks (<code>co_yield</code>, <code>co_return</code>,
<code>co_await</code>, <code>&lt;coroutine&gt;</code>) are in the language, but the Standard
Library ships only <code>std::generator</code> (C++23, <code>&lt;generator&gt;</code>) and
<code>std::lazy</code> is not yet standardized; practical use today relies on libraries such as
cppcoro and concurrencpp. The <code>generator&lt;int&gt;</code> sequence generator yields values
on demand (&ldquo;Press enter for next value&rdquo;), resuming where it left off. Coroutine use
cases: generators, asynchronous I/O, lazy computations, event-driven applications, state
machines.</p>""", []),
    (3, "Threading Design and Best Practices",
     """\n<p>A collection of hard-won advice: prefer <code>jthread</code> over
<code>thread</code>; avoid shared mutable state (or protect it with atomics/locks); keep critical
sections small; acquire locks in a consistent order (or use <code>scoped_lock</code>); beware of
false sharing; don't over-parallelize tiny tasks (thread pools); treat data races as bugs, not
probabilities; and expect multithreaded code to be harder to test &mdash; timing bugs are
intermittent by nature. Amdahl's law bounds the speed-up: the sequential fraction of the work
limits the gain, and the overhead may not be as round as you think.</p>""", []),
    (3, "Summary",
     """\n<p>This chapter surveyed standard C++ multithreading: launching threads with
<code>std::thread</code>/<code>jthread</code> (the latter cancellable and auto-joining), atomic
types and operations for lock-free shared data, mutexes and condition variables for explicit
synchronization, the primitives (semaphores, latches, barriers), promises and futures for
one-shot inter-thread communication, a full logger example, thread pools, a glimpse of
coroutines, and design best practices. Space constraints allow only the building blocks &mdash;
books dedicated to multithreading are listed in Appendix B.</p>""", []),
    (3, "Exercises",
     """\n<p>Solutions are available with the code download at www.wiley.com/go/proc++6e, but if
stuck, first reread parts of the chapter.</p>
<p><b>Exercise 27-1</b> &mdash; Write an application that beeps every three seconds indefinitely.
The three-second delay must be passed as an argument to your thread function. (Tip: printing
<code>\\a</code> to standard output makes the computer beep.)</p>
<p><b>Exercise 27-2</b> &mdash; Modify Exercise 27-1 so the application stops when the user
presses Enter.</p>
<p><b>Exercise 27-3</b> &mdash; Modify Exercise 27-1 so beeping pauses when the user presses
Enter and resumes on the next Enter &mdash; pausable/resumable as often as desired.</p>
<p><b>Exercise 27-4</b> &mdash; Calculate several Fibonacci numbers concurrently (e.g., the 4th,
9th, 14th, and 17th), output the results, and compute their sum with a constrained Standard
Library algorithm.</p>
<p><b>Exercise 27-5</b> &mdash; Improve the barrier robot example (Ch27\\05_barrier\\barrier.cpp
in the code download): the main thread starts the robots, waits until all have started, prepares
the first iteration, and only then instructs the waiting robots to start working.</p>
<p><b>Exercise 27-6</b> &mdash; Use <code>compare_exchange_strong()</code> to implement
<code>atomicMin(a, b)</code> that atomically sets <code>a</code> (an <code>atomic&lt;int&gt;</code>)
to <code>min(a, b)</code> with <code>b</code> an <code>int</code>.</p>""", []),
]

FIGURES = {
    "Introduction": [
        ("work/ch27/images/fig27_1_parallel.png",
         "FIGURE 27.1: A workload of four independent parts scales with the number of cores: "
         "processed sequentially on a single core, in two parallel pairs on a dual core, and "
         "all four at once on a quad core."),
    ],
    "Deadlocks": [
        ("work/ch27/images/fig27_2_deadlock.png",
         "FIGURE 27.2: A deadlock cycle: thread 1 holds resource A and waits for B; thread 2 "
         "holds resource B and waits for A. Both wait indefinitely."),
    ],
    "False Sharing": [
        ("work/ch27/images/fig27_3_false_sharing.png",
         "FIGURE 27.3: False sharing: two threads on different cores write to distinct variables "
         "that share one cache line, invalidating each other's caches."),
    ],
    "std::call_once": [
        ("work/ch27/images/fig27_4_call_once.png",
         "FIGURE 27.4: std::call_once with three threads: thread 1 performs the effective call, "
         "thread 2 blocks until it finishes, thread 3 arrives after it has finished and does "
         "not block."),
    ],
}
