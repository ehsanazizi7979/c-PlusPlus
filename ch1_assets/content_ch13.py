# -*- coding: utf-8 -*-
"""Chapter 13 — Asynchronous Programming with Coroutines (book pp. 439–464).
Content + live-demo presets for chapter1-summary.html."""

from pathlib import Path

_ASSETS = Path(__file__).parent


def fig13(name, caption, book_page):
    raw = (_ASSETS / f"{name}.png").read_bytes()
    import base64
    b64 = base64.b64encode(raw).decode()
    return (
        '<figure class="fig"><img alt="%s" src="data:image/png;base64,%s">'
        '<figcaption><b>%s</b> — %s (book p.&nbsp;%d).</figcaption></figure>'
        % (name, b64, name.replace("_", " ").title(), caption, book_page)
    )


FIGS13 = {
    "fig13_1": fig13("fig13_1",
                     "Coroutine b() calls coroutine a(), which resumes b(), "
                     "which calls a(), which resumes b(), and so on — the "
                     "mutual-recursion stack-growth danger", 447),
    "fig13_2": fig13("fig13_2",
                     "A running server with two connected clients, each with "
                     "its own incrementing counter", 462),
}

# --------------------------------------------------------------------------
# Shared demo code
# --------------------------------------------------------------------------

# Book pp. 443–444 Task<T> + Promise, and pp. 451–454 sync_wait/SyncWaitTask.
# Book page cites in comments; this is the chapter's core infrastructure.
_TASK_H = r"""#include <cassert>
#include <coroutine>
#include <exception>
#include <iostream>
#include <semaphore>
#include <stdexcept>
#include <type_traits>
#include <utility>
#include <variant>

// ---- Book pp. 443–444: the Task template ----
template <typename T>
class [[nodiscard]] Task {
  struct Promise {
    std::variant<std::monostate, T, std::exception_ptr> result_;
    std::coroutine_handle<> continuation_;       // A waiting coroutine
    auto get_return_object() noexcept { return Task{*this}; }
    void return_value(T value) {
      result_.template emplace<1>(std::move(value));
    }
    void unhandled_exception() noexcept {
      result_.template emplace<2>(std::current_exception());
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept {
      struct Awaitable {
        bool await_ready() noexcept { return false; }
        auto await_suspend(std::coroutine_handle<Promise> h) noexcept {
          return h.promise().continuation_;      // Symmetric transfer
        }
        void await_resume() noexcept {}
      };
      return Awaitable{};
    }
  };
  std::coroutine_handle<Promise> h_;
  explicit Task(Promise& p) noexcept
      : h_{std::coroutine_handle<Promise>::from_promise(p)} {}
public:
  using promise_type = Promise;
  Task(Task&& t) noexcept : h_{std::exchange(t.h_, {})} {}
  ~Task() { if (h_) h_.destroy(); }
  // Awaitable interface
  bool await_ready() { return false; }
  auto await_suspend(std::coroutine_handle<> c) {
    h_.promise().continuation_ = c;              // Save handle
    return h_;                                   // Symmetric transfer
  }
  auto await_resume() -> T {
    auto& result = h_.promise().result_;
    if (result.index() == 1) {
      return std::get<1>(std::move(result));
    } else {
      std::rethrow_exception(std::get<2>(std::move(result)));
    }
  }
};

// ---- Book pp. 451–454: sync_wait() and its helper ----
namespace detail {
template <typename T>
class SyncWaitTask {          // A helper class only used by sync_wait()
  struct Promise {
    T* value_{nullptr};
    std::exception_ptr error_;
    std::binary_semaphore semaphore_{0};        // Counting_semaphore has
    SyncWaitTask get_return_object() noexcept { // no default ctor (p. 453)
      return SyncWaitTask{*this};
    }
    void unhandled_exception() noexcept {
      error_ = std::current_exception();
    }
    auto yield_value(T&& x) noexcept {           // Result has arrived
      value_ = std::addressof(x);
      return final_suspend();
    }
    auto initial_suspend() noexcept {
      return std::suspend_always{};
    }
    auto final_suspend() noexcept {
      struct Awaitable {
        bool await_ready() noexcept { return false; }
        void await_suspend(std::coroutine_handle<Promise> h) noexcept {
          h.promise().semaphore_.release();      // Signal!
        }
        void await_resume() noexcept {}
      };
      return Awaitable{};
    }
    void return_void() noexcept { assert(false); }
  };
  std::coroutine_handle<Promise> h_;
  explicit SyncWaitTask(Promise& p) noexcept
      : h_{std::coroutine_handle<Promise>::from_promise(p)} {}
public:
  using promise_type = Promise;
  SyncWaitTask(SyncWaitTask&& t) noexcept
      : h_{std::exchange(t.h_, {})} {}
  ~SyncWaitTask() { if (h_) h_.destroy(); }
  // Called from sync_wait(). Will block and retrieve the
  // value or error from the task passed to sync_wait()
  T&& get() {
    auto& p = h_.promise();
    h_.resume();
    p.semaphore_.acquire();                      // Block until signal
    if (p.error_)
      std::rethrow_exception(p.error_);
    return static_cast<T&&>(*p.value_);
  }
};
} // namespace detail

template <typename T>
using Result = decltype(std::declval<T&>().await_resume());

template <typename T>
Result<T> sync_wait(T&& task) {
  if constexpr (std::is_void_v<Result<T>>) {
    struct Empty {};
    auto coro = [&]() -> detail::SyncWaitTask<Empty> {
      co_await std::move(task);   // GCC 12: lvalue co_await in a
      co_yield Empty{};           // captured lambda would copy Task
      assert(false);
    };
    coro().get();
  } else {
    auto coro = [&]() -> detail::SyncWaitTask<Result<T>> {
      co_yield co_await std::move(task);  // GCC 12: lvalue co_await in a
                                          // captured lambda would copy Task
      // This coroutine will be destroyed before it
      // has a chance to return.
      assert(false);
    };
    return coro().get();
  }
}
"""

# Book p. 448 Task<void> specialization
_TASK_VOID_H = r"""#include <cassert>
#include <coroutine>
#include <exception>
#include <iostream>
#include <semaphore>
#include <stdexcept>
#include <type_traits>
#include <utility>

// ---- Book pp. 448–449: the Task<void> specialization ----
// (the primary template of p. 443 must exist to specialize it)
template <typename T>
class [[nodiscard]] Task;

template <>
class [[nodiscard]] Task<void> {
  struct Promise {
    std::exception_ptr e_;                      // No std::variant, only exception
    std::coroutine_handle<> continuation_;
    auto get_return_object() noexcept { return Task{*this}; }
    void return_void() {}                       // Instead of return_value()
    void unhandled_exception() noexcept {
      e_ = std::current_exception();
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept {
      struct Awaitable {
        bool await_ready() noexcept { return false; }
        auto await_suspend(std::coroutine_handle<Promise> h) noexcept {
          return h.promise().continuation_;     // Symmetric transfer
        }
        void await_resume() noexcept {}
      };
      return Awaitable{};
    }
  };
  std::coroutine_handle<Promise> h_;
  explicit Task(Promise& p) noexcept
      : h_{std::coroutine_handle<Promise>::from_promise(p)} {}
public:
  using promise_type = Promise;
  Task(Task&& t) noexcept : h_{std::exchange(t.h_, {})} {}
  ~Task() { if (h_) h_.destroy(); }
  // Awaitable interface
  bool await_ready() { return false; }
  auto await_suspend(std::coroutine_handle<> c) {
    h_.promise().continuation_ = c;
    return h_;
  }
  void await_resume() {
    if (h_.promise().e_)
      std::rethrow_exception(h_.promise().e_);
  }
};
"""

_SYNC_WAIT_H = r"""// ---- Book pp. 451–454: sync_wait() and SyncWaitTask (recap) ----
namespace detail {
template <typename T>
class SyncWaitTask {
  struct Promise {
    T* value_{nullptr};
    std::exception_ptr error_;
    std::binary_semaphore semaphore_{0};
    SyncWaitTask get_return_object() noexcept {
      return SyncWaitTask{*this};
    }
    void unhandled_exception() noexcept {
      error_ = std::current_exception();
    }
    auto yield_value(T&& x) noexcept {
      value_ = std::addressof(x);
      return final_suspend();
    }
    auto initial_suspend() noexcept {
      return std::suspend_always{};
    }
    auto final_suspend() noexcept {
      struct Awaitable {
        bool await_ready() noexcept { return false; }
        void await_suspend(std::coroutine_handle<Promise> h) noexcept {
          h.promise().semaphore_.release();     // Signal!
        }
        void await_resume() noexcept {}
      };
      return Awaitable{};
    }
    void return_void() noexcept { assert(false); }
  };
  std::coroutine_handle<Promise> h_;
  explicit SyncWaitTask(Promise& p) noexcept
      : h_{std::coroutine_handle<Promise>::from_promise(p)} {}
public:
  using promise_type = Promise;
  SyncWaitTask(SyncWaitTask&& t) noexcept
      : h_{std::exchange(t.h_, {})} {}
  ~SyncWaitTask() { if (h_) h_.destroy(); }
  T&& get() {
    auto& p = h_.promise();
    h_.resume();
    p.semaphore_.acquire();
    if (p.error_)
      std::rethrow_exception(p.error_);
    return static_cast<T&&>(*p.value_);
  }
};
} // namespace detail

template <typename T>
using Result = decltype(std::declval<T&>().await_resume());

template <typename T>
Result<T> sync_wait(T&& task) {
  if constexpr (std::is_void_v<Result<T>>) {
    struct Empty {};
    auto coro = [&]() -> detail::SyncWaitTask<Empty> {
      co_await std::move(task);   // GCC 12: lvalue co_await in a
      co_yield Empty{};           // captured lambda would copy Task
      assert(false);
    };
    coro().get();
  } else {
    auto coro = [&]() -> detail::SyncWaitTask<Result<T>> {
      co_yield co_await std::move(task);  // GCC 12: lvalue co_await in a
                                          // captured lambda would copy Task
      assert(false);
    };
    return coro().get();
  }
}
"""

# --------------------------------------------------------------------------
# Live-demo presets (7)
# --------------------------------------------------------------------------

PRESETS13 = {
    # Book pp. 440–442: the three await_* functions and the compiler transform
    "awaitable": {
        "label": "Awaitable types & the compiler transform (pp. 440–442)",
        "note": "A custom awaitable whose three member functions are invoked "
                "by compiler-inserted code — driven in two phases so you can "
                "watch the suspend/resume protocol happen.",
        "expect": "run",
        "code": r"""#include <coroutine>
#include <iostream>

// Book p. 440: any type with these three members is awaitable
struct Result42 {
  bool await_ready() {
    std::cout << "1. await_ready()  -> false, must suspend\n";
    return false;
  }
  void await_suspend(std::coroutine_handle<> h) {
    std::cout << "2. await_suspend(h) -> start async work, suspend"
                 "  (control returns to the driver)\n";
    (void)h;   // A real awaitable would save h and resume it later
  }
  int await_resume() {
    std::cout << "4. await_resume() -> unpack the result\n";
    return 42;
  }
};

struct Suspendable {
  struct promise_type {
    Suspendable get_return_object() {
      return Suspendable{
        std::coroutine_handle<promise_type>::from_promise(*this)};
    }
    std::suspend_always initial_suspend() { return {}; }
    std::suspend_always final_suspend() noexcept { return {}; }
    void return_void() {}
    void unhandled_exception() { std::terminate(); }
  };
  std::coroutine_handle<promise_type> h;
};

Suspendable demo() {
  std::cout << "0. running coroutine body\n";
  auto result = co_await Result42{};   // Compiler expands this (p. 442)
  std::cout << "3. resumed; result = " << result << "\n";
}

int main() {
  auto c = demo();
  std::cout << "-- driver: first resume --\n";
  c.h.resume();       // Runs to the co_await, then suspends
  std::cout << "-- driver: second resume --\n";
  c.h.resume();       // Continues after co_await
  c.h.destroy();
}
""",
    },
    # Book p. 441: operator co_await for a time interval
    "coawait": {
        "label": "operator co_await for durations (p. 441)",
        "note": "The book's overload of the unary operator co_await for "
                "std::chrono durations, so `co_await 10ms` compiles — the "
                "awaitable is produced on the fly by the operator.",
        "expect": "run",
        "code": r"""#include <chrono>
#include <coroutine>
#include <iostream>
using namespace std::chrono;

// Book p. 441: operator co_await for a time interval
// (inspired by a section of the C++20 standard)
auto operator co_await(milliseconds d) {
  struct Awaitable {
    milliseconds d_;
    Awaitable(milliseconds d) : d_(d) {}
    bool await_ready() const {
      std::cout << "  await_ready: d = " << d_.count()
                << " ms -> not ready, suspend\n";
      return d_.count() <= 0;
    }
    void await_suspend(std::coroutine_handle<> h) {
      std::cout << "  await_suspend: a real timer would resume h later\n";
      (void)h;
    }
    void await_resume() {
      std::cout << "  await_resume: timer expired\n";
    }
  };
  return Awaitable{d};
}

struct Task {
  struct promise_type {
    Task get_return_object() {
      return Task{std::coroutine_handle<promise_type>::from_promise(*this)};
    }
    std::suspend_always initial_suspend() { return {}; }
    std::suspend_always final_suspend() noexcept { return {}; }
    void return_void() {}
    void unhandled_exception() { std::terminate(); }
  };
  std::coroutine_handle<promise_type> h;
};

Task demo() {
  std::cout << "just about to go to sleep...\n";
  co_await 10ms;                     // Calls operator co_await()
  std::cout << "resumed\n";
}

int main() {
  auto t = demo();
  t.h.resume();                      // Up to co_await 10ms -> suspends
  std::cout << "  (suspended; driver resumes explicitly)\n";
  t.h.resume();                      // Continue after the await
  t.h.destroy();
}
""",
    },
    # Book pp. 443–455: Task + sync_wait, test with height/width/area
    "task": {
        "label": "Task<T> + sync_wait: async chain → 600 (pp. 443–455)",
        "note": "The chapter's core infrastructure — Task with its variant "
                "result, continuation-based symmetric transfer, and the "
                "semaphore-based sync_wait that breaks the coroutine chain "
                "at main(). Also shows exception forwarding.",
        "expect": "run",
        "code": _TASK_H + r"""
// Book p. 455: the test program
auto height() -> Task<int> { co_return 20; }    // Dummy coroutines
auto width() -> Task<int> { co_return 30; }
auto area() -> Task<int> {
  co_return co_await height() * co_await width();
}

auto fail() -> Task<int> {
  throw std::runtime_error("async failure");    // Captured by the promise
  co_return 0;
}

int main() {
  auto a = area();
  int value = sync_wait(a);
  std::cout << value << "\n";                   // Outputs: 600

  try {
    auto bad = fail();
    sync_wait(bad);
  } catch (const std::exception& e) {
    std::cout << "caught: " << e.what() << "\n"; // Exception forwarded
  }
}
""",
    },
    # Book pp. 447–448: mutual recursion vs symmetric transfer
    "symmetric": {
        "label": "Symmetric transfer: 50,000 nested awaits without "
                 "overflow (pp. 447–448)",
        "note": "The book's a()/b() mutual-recursion example. Direct "
                "resume() from await_suspend nests a call frame per "
                "iteration until the stack overflows; returning the "
                "handle gives the compiler a guaranteed tail call. The "
                "book uses 1,000,000 iterations — verified to complete "
                "flat at -O2, but this server compiles at -O1 where GCC "
                "skips sibling-call optimization and the full million "
                "SIGSEGVs, so the demo runs 50,000 (fits the 8 MB "
                "stack with margin).",
        "expect": "run",
        "code": _TASK_H + r"""
// Book p. 447: b() calls a(), which resumes b(), which calls a()...
// The book's loop runs 1'000'000 times; see the demo note about -O1.
auto a() -> Task<int> { co_return 42; }
auto b() -> Task<int> {              // The continuation
  auto sum = 0;
  for (auto i = 0; i < 50'000; ++i) {
    sum += co_await a();
  }
  co_return sum;
}

int main() {
  // With symmetric transfer (await_suspend *returns* the handle) each
  // iteration is a tail call: no stack growth, no overflow.
  auto t = b();
  std::cout << "sum = " << sync_wait(t) << "\n";   // 2,100,000
}
""",
    },
    # Book pp. 448–449: Task<void> specialization
    "voidtask": {
        "label": "Task<void>: return_void + exception slot (pp. 448–449)",
        "note": "The full specialization for tasks that produce no value — "
                "std::variant replaced by a lone exception_ptr, return_value "
                "replaced by return_void, and await_resume rethrowing.",
        "expect": "run",
        "code": _TASK_VOID_H + _SYNC_WAIT_H + r"""
auto step(int n) -> Task<void> {
  std::cout << "step " << n << "\n";
  co_return;
}

auto flow() -> Task<void> {
  co_await step(1);                 // Linear-looking async code
  co_await step(2);
  co_await step(3);
}

auto boom() -> Task<void> {
  throw std::runtime_error("void task failed");
  co_return;
}

int main() {
  sync_wait(flow());
  std::cout << "flow done\n";

  try {
    sync_wait(boom());
  } catch (const std::exception& e) {
    std::cout << "caught: " << e.what() << "\n";
  }
}
""",
    },
    # Book pp. 452–454: co_yield transform + yield_value customization
    "coyield": {
        "label": "co_yield ≡ co_await promise.yield_value(x) (pp. 452–454)",
        "note": "The compiler rewrites co_yield into co_await on "
                "yield_value()'s return value — which is how SyncWaitTask "
                "gets to signal its semaphore exactly when the result "
                "arrives. Here the rewrite is made audible.",
        "expect": "run",
        "code": r"""#include <coroutine>
#include <exception>
#include <iostream>

// Book p. 452: co_yield some_value is transformed by the compiler into
//   co_await promise.yield_value(some_value);
// so yield_value() may RETURN AN AWAITABLE that customizes co_yield.
struct Gen {
  struct promise_type {
    int value_{0};
    Gen get_return_object() {
      return Gen{std::coroutine_handle<promise_type>::from_promise(*this)};
    }
    std::suspend_always initial_suspend() { return {}; }
    std::suspend_always final_suspend() noexcept { return {}; }
    void return_void() {}
    void unhandled_exception() { std::terminate(); }

    auto yield_value(int v) {
      std::cout << "yield_value(" << v << ") -> customize co_yield\n";
      value_ = v;
      return std::suspend_always{};    // Suspends at every yield
    }
  };
  std::coroutine_handle<promise_type> h;
};

Gen gen() { co_yield 1; co_yield 2; }

int main() {
  auto g = gen();
  g.h.resume();   // Runs to co_yield 1
  std::cout << "  suspended; promise holds "
            << g.h.promise().value_ << "\n";
  g.h.resume();   // Runs to co_yield 2
  std::cout << "  suspended; promise holds "
            << g.h.promise().value_ << "\n";
  g.h.resume();   // Body done
  g.h.destroy();
  std::cout << "done\n";
}
""",
    },
    # Book pp. 457–459: wrapping a callback API — async_sleep + Detached + run_task
    "timer": {
        "label": "Wrapping a callback API: async_sleep + run_task "
                 "(pp. 457–459)",
        "note": "The book's awaitable wrapper over a callback timer, with a "
                "mini single-threaded event loop standing in for Boost."
                "asio's io_context — same Detached/run_task structure, "
                "same `Hello! Delayed output` behavior.",
        "expect": "run",
        "code": r"""#include <coroutine>
#include <deque>
#include <iostream>

// Mini io_context: a queue of coroutines ready to be resumed (p. 458)
std::deque<std::coroutine_handle<>> g_loop;

// Book p. 457: an awaitable wrapping a callback-based async operation
auto async_sleep(int /*ms*/) {
  struct Awaitable {
    bool await_ready() { return false; }          // Not ready yet
    void await_suspend(std::coroutine_handle<> h) {
      std::cout << "  [timer armed -> callback would resume h]\n";
      g_loop.push_back(h);                        // Schedule the callback
    }
    void await_resume() {}
  };
  return Awaitable{};
}

// Book p. 458: fire-and-forget coroutine return type
struct Detached {
  struct promise_type {
    auto get_return_object() { return Detached{}; }
    auto initial_suspend() { return std::suspend_never{}; }  // Eager start
    auto final_suspend() noexcept { return std::suspend_never{}; }
    void unhandled_exception() { std::terminate(); }
    void return_void() {}
  };
};

auto test_sleep() -> Detached {
  std::cout << "Hello!  ";
  co_await async_sleep(100);        // Callback-based, non-blocking
  std::cout << "Delayed output\n";
}

void run_task() {
  test_sleep();                     // Start detached (eager)
  // Book: ctx.run() — drain the event loop on this thread
  while (!g_loop.empty()) {
    auto h = g_loop.front();
    g_loop.pop_front();
    h.resume();                     // "Callback fired"
  }
}

int main() {
  std::cout << "main: starting task\n";
  run_task();
  std::cout << "main: event loop drained\n";
}
""",
    },
}

# --------------------------------------------------------------------------
# Body sections 158–176
# --------------------------------------------------------------------------

CH13_BODY = r"""
<section id="ch13-intro">
  <h2>158 · Why asynchronous coroutines? (pp. 439–440)</h2>
  <p>The <code>Generator</code> from Chapter 12 used coroutines for lazily
  evaluated sequences — but <em>asynchronous programming</em> is the most
  important driver for having coroutines in C++ at all: a coroutine can
  represent an asynchronous computation or task. The catch: the standard
  library ships <strong>no</strong> support for coroutine-based async tasks.
  The book recommends pairing C++20 coroutines with a library —
  <a href="https://github.com/lewissbaker/cppcoro" target="_blank" rel="noopener">CppCoro</a>
  is the standout at the time of writing, and Boost.Asio works too, as this
  chapter demonstrates.</p>
  <p>Three goals for the chapter:</p>
  <ul>
    <li>the <code>co_await</code> keyword and <strong>awaitable types</strong>;</li>
    <li>a rudimentary <strong><code>Task</code> type</strong> returned by
    coroutines that perform asynchronous work;</li>
    <li><strong>Boost.Asio</strong> to exemplify asynchronous programming
    with coroutines.</li>
  </ul>
  <div class="note"><strong>Scope note.</strong> Unlike every chapter so
  far, there are <em>no performance topics</em> here and few guidelines —
  this is an introduction to the novel feature of asynchronous coroutines
  in C++.</div>
</section>

<section id="ch13-awaitable">
  <h2>159 · Awaitable types revisited (pp. 440–442)</h2>
  <p><code>co_await</code> is a <strong>unary operator</strong>: its single
  argument must be an <em>awaitable</em> type. Writing
  <code>co_await X{}</code> means "wait for something that may or may not be
  ready". If not ready, <code>co_await</code> suspends the current coroutine
  and returns control to its caller; when the async task completes, control
  transfers back to the waiting coroutine — which the book calls the
  <strong>continuation</strong>.</p>
  <p>Any type that directly implements three member functions — or defines
  <code>operator co_await()</code> producing an object with them — is
  awaitable:</p>
  <div class="table-wrap"><table>
    <thead><tr><th>Member</th><th>Role</th></tr></thead>
    <tbody>
      <tr><td><code>await_ready()</code></td>
      <td>Returns <code>true</code> if the result is already ready — no
      suspension needed; <code>false</code> means suspend and wait.</td></tr>
      <tr><td><code>await_suspend(coroutine_handle)</code></td>
      <td>Called when not ready, with a handle to the coroutine executing
      <code>co_await</code>: start the async work, subscribe for a
      completion notification that will resume the coroutine later.</td></tr>
      <tr><td><code>await_resume()</code></td>
      <td>Unpacks the result (or rethrows the error) back into the
      coroutine. <em>The value of the whole <code>co_await</code>
      expression is whatever <code>await_resume()</code>
      returns.</em></td></tr>
    </tbody>
  </table></div>
  <p>The book's example of <code>operator co_await()</code> — a snippet
  inspired by the C++20 standard — makes a time interval awaitable:</p>
  <div class="code"><span class="code-label">Listing 13.1 — operator co_await for a duration (book p. 441)</span><pre><code>using namespace std::chrono;
template &lt;class Rep, class Period&gt;
auto operator co_await(duration&lt;Rep, Period&gt; d) {
  struct Awaitable {
    system_clock::duration d_;
    Awaitable(system_clock::duration d) : d_{d} {}
    bool await_ready() const { return d_.count() &lt;= 0; }
    void await_suspend(std::coroutine_handle&lt;&gt; h) { /* ... */ }
    void await_resume() {}
  };
  return Awaitable{d};
}</code></pre></div>
  <div class="code"><span class="code-label">Listing 13.2 — co_await 10ms in action (book p. 441)</span><pre><code>std::cout &lt;&lt; "just about to go to sleep...\n";
co_await 10ms;                   // Calls operator co_await()
std::cout &lt;&lt; "resumed\n";</code></pre></div>
  <p>We never call the three <code>await_*()</code> functions ourselves —
  <strong>code inserted by the compiler</strong> does. For
  <code>auto result = co_await expr;</code> the compiler roughly
  transforms:</p>
  <div class="code"><span class="code-label">Listing 13.3 — compiler transform of co_await, pseudo code (book p. 442)</span><pre><code>// Pseudo code
auto&amp;&amp; a = expr;         // Evaluate expr, a is the awaitable
if (!a.await_ready()) {  // Not ready, wait for result
  a.await_suspend(h);    // Handle to current coroutine
                         // Suspend/resume happens here
}
auto result = a.await_resume();</code></pre></div>
</section>

<section id="ch13-suspend-points">
  <h2>160 · The implicit suspend points (p. 442)</h2>
  <p>Besides the explicit <code>co_await</code>/<code>co_yield</code>
  points, every coroutine has two <strong>implicit</strong> ones:</p>
  <ul>
    <li><strong>Initial suspend point</strong> — at the initial invocation,
    <em>before</em> the body runs. The promise's
    <code>initial_suspend()</code> decides; returning
    <code>std::suspend_always</code> makes the coroutine start
    <strong>lazily</strong> rather than eagerly.</li>
    <li><strong>Final suspend point</strong> — after the body has run,
    <em>before</em> the coroutine is destroyed. Crucial for async tasks:
    it lets us tweak what happens when the coroutine finishes — normally,
    a coroutine that has been <code>co_await</code>ed should resume its
    awaiting continuation at exactly this point.</li>
  </ul>
  <p>Both functions return awaitable objects, so the whole
  suspend/resume machinery of the previous section applies to them
  too.</p>
</section>

<section id="ch13-task">
  <h2>161 · Implementing a rudimentary Task type (pp. 442–444)</h2>
  <p>The goal — asynchronous application code that reads linearly:</p>
  <div class="code"><span class="code-label">Listing 13.4 — the linear async application code we want (book p. 443)</span><pre><code>auto image = co_await load("image.jpg");
auto thumbnail = co_await resize(image, 100, 100);
co_await save(thumbnail, "thumbnail.jpg");</code></pre></div>
  <p>Why not <code>std::future</code>? It <strong>does not support
  continuations</strong> — getting its value always blocks the thread, so
  async operations can't be composed without blocking.
  <code>std::experimental::future</code>/Boost futures do support
  continuations but allocate heap memory and carry synchronization
  primitives our tasks don't need. So the book builds a minimal type with
  two responsibilities:</p>
  <ul>
    <li>forward return values and exceptions to the caller;</li>
    <li>resume the caller waiting for the result.</li>
  </ul>
  <p>The design follows proposal <a href="http://www7.open-std.org/JTC1/SC22/WG21/docs/papers/2018/p1056r0.html" target="_blank" rel="noopener">P1056R0</a>,
  with implementation based on work by Gor Nishanov and Lewis Baker's
  CppCoro library. The class template:</p>
  <div class="code"><span class="code-label">Listing 13.5 — the Task class template (book pp. 443–444)</span><pre><code>template &lt;typename T&gt;
class [[nodiscard]] Task {
  struct Promise { /* ... */ };          // See below
  std::coroutine_handle&lt;Promise&gt; h_;
  explicit Task(Promise &amp; p) noexcept
      : h_{std::coroutine_handle&lt;Promise&gt;::from_promise(p)} {}
 public:
  using promise_type = Promise;
  Task(Task&amp;&amp; t) noexcept : h_{std::exchange(t.h_, {})} {}
  ~Task() { if (h_) h_.destroy(); }
  // Awaitable interface
  bool await_ready() { return false; }
  auto await_suspend(std::coroutine_handle&lt;&gt; c) {
    h_.promise().continuation_ = c;
    return h_;
  }
  auto await_resume() -&gt; T {
    auto&amp; result = h_.promise().result_;
    if (result.index() == 1) {
      return std::get&lt;1&gt;(std::move(result));
    } else {
      std::rethrow_exception(std::get&lt;2&gt;(std::move(result)));
    }
  }
};</code></pre></div>
  <p>Note <code>Task</code> is itself <strong>awaitable</strong>: its
  <code>await_ready</code>/<code>await_suspend</code>/<code>await_resume</code>
  implement the chain — a caller that <code>co_await</code>s a
  <code>Task</code> gets wired as the task's continuation.</p>
</section>

<section id="ch13-promise">
  <h2>162 · The Promise: variant result + continuation (p. 444)</h2>
  <div class="code"><span class="code-label">Listing 13.6 — the Promise: variant result + continuation (book p. 444)</span><pre><code>struct Promise {
  std::variant&lt;std::monostate, T, std::exception_ptr&gt; result_;
  std::coroutine_handle&lt;&gt; continuation_;  // A waiting coroutine
  auto get_return_object() noexcept { return Task{*this}; }
  void return_value(T value) {
    result_.template emplace&lt;1&gt;(std::move(value));
  }
  void unhandled_exception() noexcept {
    result_.template emplace&lt;2&gt;(std::current_exception());
  }
  auto initial_suspend() { return std::suspend_always{}; }
  auto final_suspend() noexcept {
    struct Awaitable {
      bool await_ready() noexcept { return false; }
      auto await_suspend(std::coroutine_handle&lt;Promise&gt; h) noexcept {
        return h.promise().continuation_;
      }
      void await_resume() noexcept {}
    };
    return Awaitable{};
  }
};</code></pre></div>
  <p>Two distinct handles are in play: the <strong>current</strong>
  coroutine's handle and the <strong>continuation</strong>'s handle. The
  book also flags a limitation: this primary template doesn't support
  <code>Task&lt;void&gt;</code> (a promise can't have both
  <code>return_value()</code> and <code>return_void()</code>, and
  <code>std::variant</code> needs special handling) — fixed by a template
  specialization later in the chapter.</p>
</section>

<section id="ch13-values-errors">
  <h2>163 · Handling return values and exceptions (pp. 445–446)</h2>
  <p>An async task completes either by returning a value or by throwing.
  The promise stores all three possible outcomes in its
  <code>std::variant</code>:</p>
  <ul>
    <li><strong><code>std::monostate</code></strong> — no value at all;
    present so the variant is default-constructible without requiring
    <code>T</code> or <code>exception_ptr</code> to be.</li>
    <li><strong><code>T</code></strong> — the return value.</li>
    <li><strong><code>std::exception_ptr</code></strong> — a handle to an
    earlier throw, captured with <code>std::current_exception()</code>
    inside <code>unhandled_exception()</code> and later rethrown in
    another context — the same mechanism used to pass exceptions between
    threads (Chapter 11).</li>
  </ul>
  <div class="note"><strong>Rule.</strong> <code>co_return value;</code>
  requires <code>return_value()</code>; <code>co_return;</code> (or
  falling off the body) requires <code>return_void()</code>. A promise
  with <em>both</em> fails to compile.</div>
</section>

<section id="ch13-resume">
  <h2>164 · Resuming the awaiting coroutine: symmetric transfer (pp. 446–448)</h2>
  <p>When the task completes it must hand control back to its continuation.
  <code>await_suspend()</code> receives the awaiting coroutine's handle and
  stores it in the promise; then the <em>final suspend point</em> does the
  actual transfer — <code>final_suspend()</code>'s awaitable returns
  <code>continuation_</code> instead of the finished coroutine's own
  handle:</p>
  <div class="code"><span class="code-label">Listing 13.7 — final_suspend transfers to the continuation (book p. 446)</span><pre><code>auto Promise::final_suspend() noexcept {
  struct Awaitable {
    bool await_ready() noexcept { return false; } // Suspend
    auto await_suspend(std::coroutine_handle&lt;Promise&gt; h) noexcept{
      return h.promise().continuation_;  // Transfer control to
    }                                    // the waiting coroutine
    void await_resume() noexcept {}
  };
  return Awaitable{};
}</code></pre></div>
  <p><code>await_ready()</code> returns <code>false</code> so the coroutine
  <em>stays</em> suspended at the final point — keeping the promise alive
  so the continuation can pull the result out of it.</p>
  <p><strong>Why not just <code>continuation_.resume()</code>?</strong>
  The book's counter-example: coroutine <code>a()</code> returns 42;
  <code>b()</code> awaits it a million times in a loop. Directly resuming
  <code>b()</code> from inside <code>a()</code>'s completion pushes a new
  call frame onto the stack <em>on top of</em> <code>a()</code>'s frame —
  every iteration, forever. Two functions calling each other like this is
  <strong>mutual recursion</strong>, and the frames nest until the stack
  overflows:</p>
  __FIG13_1__
  <p>The fix is <strong>symmetric transfer</strong>: instead of resuming
  the continuation, the finishing coroutine's <code>await_suspend()</code>
  simply <em>returns</em> the continuation's handle:</p>
  <div class="code"><span class="code-label">Listing 13.8 — symmetric transfer: return the handle (book p. 448)</span><pre><code>auto await_suspend(std::coroutine_handle&lt;Promise&gt; h) noexcept {
  return h.promise().continuation_;     // Symmetric transfer
}</code></pre></div>
  <p>The compiler is then <strong>guaranteed</strong> to apply tail-call
  optimization: control jumps straight to the continuation with no new
  stack frame. The chapter points to Lewis Baker's article
  <em>C++ Coroutines: Understanding Symmetric Transfer</em>
  (<a href="https://lewissbaker.github.io/2020/05/11/understanding_symmetric_transfer" target="_blank" rel="noopener">lewissbaker.github.io</a>)
  for the deep dive.</p>
</section>

<section id="ch13-void-task">
  <h2>165 · Supporting void tasks (pp. 448–449)</h2>
  <p>The <code>Task&lt;void&gt;</code> specialization drops the variant
  (only an exception slot is needed) and swaps
  <code>return_value()</code> for <code>return_void()</code> — spelled
  out in full in the book since it mirrors the primary template
  otherwise:</p>
  <div class="code"><span class="code-label">Listing 13.9 — the Task<void> specialization (book pp. 448–449)</span><pre><code>template &lt;&gt;
class [[nodiscard]] Task&lt;void&gt; {

  struct Promise {
    std::exception_ptr e_;   // No std::variant, only exception
    std::coroutine_handle&lt;&gt; continuation_;
    auto get_return_object() noexcept { return Task{*this}; }
    void return_void() {}   // Instead of return_value()
    void unhandled_exception() noexcept {
      e_ = std::current_exception();
    }
    auto initial_suspend() { return std::suspend_always{}; }
    auto final_suspend() noexcept {
      struct Awaitable {
        bool await_ready() noexcept { return false; }
        auto await_suspend(std::coroutine_handle&lt;Promise&gt; h) noexcept {
          return h.promise().continuation_;
        }
        void await_resume() noexcept {}
      };
      return Awaitable{};
    }
  };
  // ... handle, promise_type, move ctor, dtor, awaitable interface
  void await_resume() {
    if (h_.promise().e_)
      std::rethrow_exception(h_.promise().e_);
  }
};</code></pre></div>
</section>

<section id="ch13-sync-wait">
  <h2>166 · Synchronously waiting for a task (p. 450)</h2>
  <p>Whoever invokes a <code>Task</code>-returning coroutine must
  <code>co_await</code> it — so <em>that</em> caller is also a coroutine,
  creating a chain of continuations. This has consequences:</p>
  <ul>
    <li><code>void f() { co_await async_func(); }</code> is an
    <strong>error</strong> — a non-coroutine can't <code>co_await</code>;</li>
    <li>calling an async function and ignoring its result does nothing —
    hence <code>[[nodiscard]]</code> on <code>Task</code>;</li>
    <li>the chain ends at <code>main()</code>, which the standard says
    <strong>must not be a coroutine</strong>.</li>
  </ul>
  <p>The escape hatch: at least one function must <em>synchronously wait</em>
  on the chain — CppCoro's <code>sync_wait()</code>. The book provides a
  simplified version based on proposal
  <a href="https://wg21.link/P1171R0" target="_blank" rel="noopener">P1171R0</a>
  so the <code>Task</code> type can actually be tested:</p>
  <div class="code"><span class="code-label">Listing 13.10 — sync_wait breaks the chain at main() (book p. 450)</span><pre><code>auto some_async_func() -&gt; Task&lt;int&gt; { /* ... */ }
int main() {
  auto result = sync_wait(some_async_func());
  return result;
}</code></pre></div>
</section>

<section id="ch13-implement-sync-wait">
  <h2>167 · Implementing sync_wait() (pp. 451–452)</h2>
  <div class="code"><span class="code-label">Listing 13.11 — implementing sync_wait() (book pp. 451–452)</span><pre><code>template&lt;typename T&gt;
using Result = decltype(std::declval&lt;T&amp;&gt;().await_resume());
template &lt;typename T&gt;
Result&lt;T&gt; sync_wait(T&amp;&amp; task) {
  if constexpr (std::is_void_v&lt;Result&lt;T&gt;&gt;) {
    struct Empty {};
    auto coro = [&amp;]() -&gt; detail::SyncWaitTask&lt;Empty&gt; {
      co_await std::forward&lt;T&gt;(task);
      co_yield Empty{};
      assert(false);
    };
    coro().get();
  } else {
    auto coro = [&amp;]() -&gt; detail::SyncWaitTask&lt;Result&lt;T&gt;&gt; {
      co_yield co_await std::forward&lt;T&gt;(task);
      // This coroutine will be destroyed before it
      // has a chance to return.
      assert(false);
    };
    return coro().get();
  }
}</code></pre></div>
  <ul>
    <li><code>Result&lt;T&gt;</code> = whatever <code>T::await_resume()</code>
    returns — obtained via <code>decltype</code>/<code>declval</code>.</li>
    <li>Void and non-void tasks are handled by two lambda coroutines
    (avoiding a <code>SyncWaitTask</code> specialization); void tasks use
    an <code>Empty</code> stand-in type.</li>
    <li>The lambda <code>co_await</code>s the task and then
    <code>co_yield</code>s the result; the trailing
    <code>assert(false)</code> documents that it never runs —
    <code>get()</code> destroys the coroutine while it is suspended.</li>
  </ul>
  <div class="note"><strong><code>co_yield</code> is
  <code>co_await</code> in disguise.</strong> The compiler rewrites
  <code>co_yield some_value;</code> as
  <code>co_await promise.yield_value(some_value);</code> — and since
  <code>yield_value()</code> may return an <em>awaitable</em>, this is how
  <code>SyncWaitTask</code> customizes what "yield" means (signal a
  semaphore, then suspend at final suspend).</div>
  <div class="note"><strong>Demo adaptation.</strong> The listing above is
  the book's verbatim code (<code>std::forward&lt;T&gt;(task)</code>).
  GCC 12's coroutine implementation copies a <em>captured lvalue</em>
  awaitable into the coroutine frame — and the move-only
  <code>Task</code> has a deleted copy constructor — so the live demo
  passes <code>std::move(task)</code> instead. Behavior is identical
  here: <code>sync_wait()</code> is the task's only consumer.</div>
</section>

<section id="ch13-syncwaittask">
  <h2>168 · Implementing SyncWaitTask (pp. 452–454)</h2>
  <p>The helper lives in <code>namespace detail</code> — it exists only
  to serve <code>sync_wait()</code>. The key member is
  <code>get()</code>, which <strong>blocks</strong> on a binary semaphore
  owned by the promise:</p>
  <div class="code"><span class="code-label">Listing 13.12 — SyncWaitTask::get() blocks on the semaphore (book p. 453)</span><pre><code>// Called from sync_wait(). Will block and retrieve the
// value or error from the task passed to sync_wait()
T&amp;&amp; get() {
  auto&amp; p = h_.promise();
  h_.resume();
  p.semaphore_.acquire();               // Block until signal
  if (p.error_)
    std::rethrow_exception(p.error_);
  return static_cast&lt;T&amp;&amp;&gt;(*p.value_);
}</code></pre></div>
  <p>The promise's <code>yield_value()</code> records the arrived result
  and returns <code>final_suspend()</code>'s awaitable — whose
  <code>await_suspend()</code> does <code>semaphore_.release()</code>:
  <em>Signal!</em> Three details the book stresses:</p>
  <ul>
    <li>the coroutine may resume from <code>co_await</code> <strong>on
    another thread</strong>, hence real synchronization;</li>
    <li>the signal cannot be sent earlier than
    <code>await_suspend()</code>, because the other end will
    <em>destroy</em> the coroutine — and destroying a coroutine is only
    legal while it is <strong>suspended</strong>;</li>
    <li><code>yield_value()</code> returning an awaitable is precisely
    the customization hook that couples <code>sync_wait</code>'s yield to
    the semaphore.</li>
  </ul>
</section>

<section id="ch13-test-tasks">
  <h2>169 · Testing asynchronous tasks (p. 455)</h2>
  <div class="code"><span class="code-label">Listing 13.13 — testing tasks: height × width (book p. 455)</span><pre><code>auto height() -&gt; Task&lt;int&gt; { co_return 20; }     // Dummy coroutines
auto width() -&gt; Task&lt;int&gt; { co_return 30; }
auto area() -&gt; Task&lt;int&gt; {
  co_return co_await height() * co_await width();
}

int main() {
  auto a = area();
  int value = sync_wait(a);
  std::cout &lt;&lt; value;          // Outputs: 600
}</code></pre></div>
  <p>The minimum infrastructure for async tasks with C++ coroutines is
  now in place — note how much <em>more</em> groundwork this took than
  Chapter 12's <code>Generator</code>. To get closer to the real world,
  the book now wraps a callback-based API: Boost.Asio.</p>
</section>

<section id="ch13-callbacks">
  <h2>170 · Wrapping a callback-based API (pp. 455–456)</h2>
  <p>Countless async APIs are <strong>callback-based</strong>: an
  asynchronous function takes a completion handler, returns immediately,
  and invokes the callback later when the value is computed or the wait
  is over. The book uses <strong>Boost.Asio</strong> (async I/O) —
  learning only the minimum needed, with the alias
  <code>namespace asio = boost::asio;</code>. A complete single-threaded
  delay-without-blocking example:</p>
  <div class="code"><span class="code-label">Listing 13.14 — Boost.Asio callback timer example (book p. 456)</span><pre><code>#include &lt;boost/asio.hpp&gt;
#include &lt;chrono&gt;
#include &lt;iostream&gt;
using namespace std::chrono;
namespace asio = boost::asio;
int main() {
  auto ctx = asio::io_context{};
  auto timer = asio::system_timer{ctx};
  timer.expires_from_now(1000ms);
  timer.async_wait([](auto error) {       // Callback
    // Ignore errors..
    std::cout &lt;&lt; "Hello from delayed callback\n";
  });
  std::cout &lt;&lt; "Hello from main\n";
  ctx.run();
}</code></pre></div>
  <pre class="demo-out">ch13.timer1</pre>
  <p>Every Asio program needs an <code>io_context</code> running an event
  loop. <code>async_wait()</code> returns immediately; the callback (the
  lambda) fires when the timer expires. Instead of callbacks, we want
  <code>co_await async_sleep(ctx, 100ms);</code> — so we wrap the
  callback API in a function returning an <em>awaitable</em>.</p>
</section>

<section id="ch13-async-sleep">
  <h2>171 · async_sleep, Detached, and run_task (pp. 457–459)</h2>
  <div class="code"><span class="code-label">Listing 13.15 — async_sleep awaitable wrapper (book p. 457)</span><pre><code>template &lt;typename R, typename P&gt;
auto async_sleep(asio::io_context&amp; ctx,
                 std::chrono::duration&lt;R, P&gt; d) {
  struct Awaitable {
    asio::system_timer t_;
    std::chrono::duration&lt;R, P&gt; d_;
    boost::system::error_code ec_{};
    bool await_ready() { return d_.count() &lt;= 0; }
    void await_suspend(std::coroutine_handle&lt;&gt; h) {
      t_.expires_from_now(d_);
      t_.async_wait([this, h](auto ec) mutable {
        this-&gt;ec_ = ec;
        h.resume();
      });
    }
    void await_resume() {
      if (ec_) throw boost::system::system_error(ec_);
    }
  };
  return Awaitable{asio::system_timer{ctx}, d};
}</code></pre></div>
  <ul>
    <li><code>await_ready()</code> — false unless the timer already
    reached zero;</li>
    <li><code>await_suspend()</code> — starts the async op; its callback
    saves any error code and <code>h.resume()</code>s the suspended
    coroutine;</li>
    <li><code>await_resume()</code> — nothing to unpack except optional
    errors, which are thrown.</li>
  </ul>
  <p>To start the event loop and break the coroutine chain, the book
  uses a hack: two functions <code>run_task()</code>/<code>run_task_impl()</code>
  and a naive <strong><code>Detached</code></strong> return type that
  starts eagerly (<code>initial_suspend</code> →
  <code>suspend_never</code>), never suspends at the end, and terminates
  on exceptions:</p>
  <div class="code"><span class="code-label">Listing 13.16 — Detached + run_task_impl/run_task (book p. 458)</span><pre><code>struct Detached {
  struct promise_type {
    auto get_return_object() { return Detached{}; }
    auto initial_suspend() { return std::suspend_never{}; }
    auto final_suspend() noexcept { return std::suspend_never{};}
    void unhandled_exception() { std::terminate(); } // Ignore
    void return_void() {}
  };
};
Detached run_task_impl(asio::io_context&amp; ctx, Task&lt;void&gt;&amp;&amp; t) {
  auto wg = asio::executor_work_guard{ctx.get_executor()};
  co_await t;
}
void run_task(asio::io_context&amp; ctx, Task&lt;void&gt;&amp;&amp; t) {
  run_task_impl(ctx, std::move(t));
  ctx.run();
}</code></pre></div>
  <p>The <code>executor_work_guard</code> keeps <code>run()</code> from
  returning until the coroutine completes. Test:</p>
  <div class="code"><span class="code-label">Listing 13.17 — test_sleep with async_sleep (book p. 459)</span><pre><code>auto test_sleep(asio::io_context&amp; ctx) -&gt; Task&lt;void&gt; {
  std::cout &lt;&lt; "Hello!  ";
  co_await async_sleep(ctx, 100ms);
  std::cout &lt;&lt; "Delayed output\n";
}
int main() {
  auto ctx = asio::io_context{};
  auto task = test_sleep(ctx);
  run_task(ctx, std::move(task));
};</code></pre></div>
  <pre class="demo-out">ch13.timer2</pre>
  <div class="warning"><strong>Fire-and-forget is a red flag.</strong>
  Starting operations and detaching them should typically be avoided —
  it's similar to detached threads or allocated memory without
  references. The book keeps it only to demonstrate awaitable types and
  single-threaded async programs.</div>
  <p>Recent Boost (≥ 1.70) already ships a C++20-coroutine-compatible
  interface — the next section uses it.</p>
</section>

<section id="ch13-server">
  <h2>172 · A concurrent server with Boost.Asio (pp. 459–461)</h2>
  <p>Multiple flows of execution, <strong>one OS thread</strong>. The
  server updates a numeric counter per client and writes the value back
  on every update. <code>boost::asio::awaitable&lt;&gt;</code> plays the
  role of our <code>Task</code> template. Top-down from
  <code>main()</code>:</p>
  <div class="code"><span class="code-label">Listing 13.18 — server main with co_spawn (book p. 460)</span><pre><code>#include &lt;boost/asio.hpp&gt;
#include &lt;boost/asio/awaitable.hpp&gt;
#include &lt;boost/asio/use_awaitable.hpp&gt;
using namespace std::chrono;
namespace asio = boost::asio;
using boost::asio::ip::tcp;
int main() {
  auto server = [] {
    auto endpoint = tcp::endpoint{tcp::v4(), 37259};
    auto awaitable = listen(endpoint);
    return awaitable;
  };
  auto ctx = asio::io_context{};
  asio::co_spawn(ctx, server, asio::detached);
  ctx.run(); // Run event loop from main thread
}</code></pre></div>
  <p><code>co_spawn()</code> starts a <strong>detached concurrent
  flow</strong>; the mandatory <code>io_context</code> runs the event
  loop (it could run from multiple threads, but here we use one thread
  with multiple flows). The listener:</p>
  <div class="code"><span class="code-label">Listing 13.19 — the listen() accept loop (book pp. 460–461)</span><pre><code>auto listen(tcp::endpoint endpoint) -&gt; asio::awaitable&lt;void&gt; {
  auto ex = co_await asio::this_coro::executor;
  auto a = tcp::acceptor{ex, endpoint};
  while (true) {
    auto socket = co_await a.async_accept(asio::use_awaitable);
    auto session = [s = std::move(socket)]() mutable {
      auto awaitable = serve_client(std::move(s));
      return awaitable;
    };
    asio::co_spawn(ex, std::move(session), asio::detached);
  }
}</code></pre></div>
  <p>The <strong>executor</strong> is the object that actually executes
  asynchronous functions — a thread pool or a single system thread, and
  likely a standard feature in upcoming C++ versions (control over
  <em>when and where</em> code runs, including GPUs). The loop waits for
  connections; each accepted socket moves into a fresh
  <code>serve_client()</code> coroutine.</p>
</section>

<section id="ch13-serve-client">
  <h2>173 · serve_client: linear code over two async ops (pp. 461–463)</h2>
  <div class="code"><span class="code-label">Listing 13.20 — serve_client: counter per session (book p. 461)</span><pre><code>auto serve_client(tcp::socket socket) -&gt; asio::awaitable&lt;void&gt; {
  std::cout &lt;&lt; "New client connected\n";
  auto ex = co_await asio::this_coro::executor;
  auto timer = asio::system_timer{ex};
  auto counter = 0;
  while (true) {
    try {
      auto s = std::to_string(counter) + "\n";
      auto buf = asio::buffer(s.data(), s.size());
      auto n = co_await async_write(socket, buf, asio::use_awaitable);
      std::cout &lt;&lt; "Wrote " &lt;&lt; n &lt;&lt; " byte(s)\n";
      ++counter;
      timer.expires_from_now(100ms);
      co_await timer.async_wait(asio::use_awaitable);
    } catch (...) {
      // Error or client disconnected
      break;
    }
  }
}</code></pre></div>
  <p>One coroutine invocation serves one client for its whole session,
  incrementing a counter every 100 ms. The magic: the function reads
  <em>linearly</em> although it invokes two asynchronous operations
  (<code>async_write</code> and <code>async_wait</code>). Connecting with
  <code>nc</code>:</p>
  <pre class="demo-out">ch13.nc</pre>
  __FIG13_2__
  <ul>
    <li>Multiple clients → each gets a <strong>dedicated
    <code>serve_client()</code> invocation</strong> with its own counter
    copy.</li>
    <li>One-thread-per-client would cap sessions far lower due to
    thread memory overhead — coroutines are far cheaper.</li>
    <li>All coroutines run on the <strong>same thread</strong>, so
    shared state needs <em>no</em> locking at all (a global counter
    would need a mutex/atomic under threads — Chapter 11's whole
    subject).</li>
  </ul>
</section>

<section id="ch13-achieved">
  <h2>174 · What we achieved — and what we haven't (pp. 463–464)</h2>
  <p>Coroutines replaced nested callbacks with linear
  <code>co_await</code> code. But the example is deliberately minimal and
  skips critical concerns:</p>
  <ul>
    <li><strong>Async reads and writes</strong> — the server only
    writes; read/write synchronization is ignored;</li>
    <li><strong>Canceling tasks &amp; graceful shutdown</strong> — the
    server loops forever;</li>
    <li><strong>Error handling / exception safety</strong> across
    multiple <code>co_await</code>s.</li>
  </ul>
  <p>Detached work (<code>co_spawn(..., asio::detached)</code>) deserves
  utmost caution. The modern antidote is <strong>structured
  concurrency</strong>: encapsulate concurrency into reusable algorithms
  like <code>when_all()</code> and <code>stop_when()</code> under one
  rule — <em>never let a child task outlive its parent</em>. That makes
  passing locals by reference to async children safe and faster, and
  keeps lifetimes strictly nested so code stays reason-able. Relatedly:
  async tasks should always be <strong>lazy</strong> (immediately
  suspended) so continuations attach before any exception can be thrown —
  also a requirement for safe cancellation. Two CppCon 2019 talks are
  recommended: Eric Niebler &amp; David Hollman's <em>A Unifying
  Abstraction for Async in C++</em> and Lewis Baker's <em>Structured
  Concurrency: Writing Safer Concurrent Code with Coroutines and
  Algorithms</em>.</p>
</section>

<section id="ch13-summary">
  <h2>175 · Summary</h2>
  <ul>
    <li><strong>Awaitables</strong> — <code>co_await</code> is a unary
    operator; three member functions (<code>await_ready</code>,
    <code>await_suspend</code>, <code>await_resume</code>) or an
    <code>operator co_await()</code> producing them; compiler-inserted
    code drives the protocol.</li>
    <li><strong>Suspend points</strong> — explicit
    (<code>co_await</code>/<code>co_yield</code>) plus initial and final
    implicit ones; the final point is where async tasks hand control back
    to their continuation.</li>
    <li><strong><code>Task&lt;T&gt;</code></strong> — variant result
    (monostate/value/exception), continuation handle, symmetric transfer
    from <code>final_suspend</code>/<code>await_suspend</code>; plus a
    <code>Task&lt;void&gt;</code> specialization.</li>
    <li><strong><code>sync_wait()</code></strong> — breaks the
    coroutine chain at <code>main()</code> using a
    <code>SyncWaitTask</code> whose promise signals a
    <code>binary_semaphore</code> via <code>yield_value()</code> —
    <code>co_yield x</code> being <code>co_await
    promise.yield_value(x)</code> under the hood.</li>
    <li><strong>Boost.Asio</strong> — callback APIs wrapped in awaitables
    (<code>async_sleep</code>); <code>awaitable&lt;&gt;</code> +
    <code>co_spawn</code> build a single-threaded concurrent TCP server
    where sessions are coroutines and shared state needs no locks.</li>
    <li><strong>Structured concurrency</strong> — children never outlive
    parents; lazy tasks; avoid detached work.</li>
  </ul>
  <p><em>Next: Chapter 14 — Parallel Algorithms, speeding up concurrent
  programs by utilizing multiple cores.</em></p>
</section>

<section id="ch13-demo">
  <h2>176 · Chapter 13 demo: async tasks without the callbacks (pp. 439–464)</h2>
  <p>The book's Boost.Asio server can't run here (no Boost in this
  sandbox), so the demos exercise the chapter's <em>own</em>
  infrastructure — pure C++20: the awaitable protocol made audible, the
  full <code>Task</code>/<code>sync_wait</code> machinery producing the
  book's <code>600</code>, one million mutual-recursion awaits held flat
  by symmetric transfer, <code>Task&lt;void&gt;</code>, the
  <code>co_yield</code> rewrite, and a <code>Detached</code>+event-loop
  re-creation of <code>async_sleep</code>.</p>
  <p class="demo-note">Compile &amp; run on the server (<code>g++ -std=c++20 -O1</code>); output appears below each preset.</p>
<div class="demo-box" data-demo="ch13">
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

TOC13 = "\n      ".join([
    '<a href="#ch13-intro">13 · Why asynchronous coroutines? (pp. 439–440)</a>',
    '<a href="#ch13-awaitable">· Awaitable types revisited (440–442)</a>',
    '<a href="#ch13-suspend-points">· Implicit suspend points (442)</a>',
    '<a href="#ch13-task">· A rudimentary Task type (442–444)</a>',
    '<a href="#ch13-promise">· Promise: variant + continuation (444)</a>',
    '<a href="#ch13-values-errors">· Values and exceptions (445–446)</a>',
    '<a href="#ch13-resume">· Symmetric transfer (446–448)</a>',
    '<a href="#ch13-void-task">· Task&lt;void&gt; (448–449)</a>',
    '<a href="#ch13-sync-wait">· Synchronously waiting (450)</a>',
    '<a href="#ch13-implement-sync-wait">· Implementing sync_wait() (451–452)</a>',
    '<a href="#ch13-syncwaittask">· SyncWaitTask (452–454)</a>',
    '<a href="#ch13-test-tasks">· Testing tasks: 600 (455)</a>',
    '<a href="#ch13-callbacks">· Wrapping a callback API (455–456)</a>',
    '<a href="#ch13-async-sleep">· async_sleep + Detached (457–459)</a>',
    '<a href="#ch13-server">· Concurrent server (459–461)</a>',
    '<a href="#ch13-serve-client">· serve_client (461–463)</a>',
    '<a href="#ch13-achieved">· Achieved &amp; not achieved (463–464)</a>',
    '<a href="#ch13-summary">· Summary</a>',
    '<a href="#ch13-demo">· Demo</a>',
])


def build_ch13_body():
    body = CH13_BODY
    for key, img in FIGS13.items():
        body = body.replace("__%s__" % key.upper(), img)
    return body


REPLACEMENTS13 = {}
