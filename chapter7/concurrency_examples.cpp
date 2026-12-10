// Companion code for the Chapter 7 summary (Items 35-40).
//
// Original examples on task-based concurrency, launch policies, thread
// joinability, future destructors, void futures for events, and atomics.
// Every check depends only on outcomes the standard guarantees, so the
// results do not depend on thread timing. If the program prints
// "All Chapter 7 checks passed.", every check held.
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -pedantic -pthread -o concurrency_examples concurrency_examples.cpp
//   ./concurrency_examples

#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstddef>
#include <future>
#include <iostream>
#include <mutex>
#include <stdexcept>
#include <thread>
#include <type_traits>
#include <utility>
#include <vector>

#define CHECK(cond)                                                              \
    do {                                                                         \
        if (!(cond)) {                                                           \
            std::cerr << "check failed: " #cond " (line " << __LINE__ << ")\n";  \
            return 1;                                                            \
        }                                                                        \
    } while (0)

using ms = std::chrono::milliseconds;

// ---------------------------------------------------------------------------
// Item 35: prefer task-based programming to thread-based
// ---------------------------------------------------------------------------

int checkItem35() {
    std::cout << "Item 35: task-based programming\n";

    // A task returns its value through the future.
    auto fut = std::async([] { return 6 * 7; });
    CHECK(fut.get() == 42);

    // An exception thrown by a task is stored and rethrown by get().
    // With a plain std::thread, an escaping exception calls std::terminate.
    auto bad = std::async([]() -> int { throw std::runtime_error("boom"); });
    bool caught = false;
    try {
        bad.get();
    } catch (const std::runtime_error&) {
        caught = true;
    }
    CHECK(caught);

    // The thread-based form needs an out-parameter to return a value.
    int out = 0;
    std::thread t([&out] { out = 5; });
    t.join();
    CHECK(out == 5);

    std::cout << "  get() returns the value and rethrows exceptions; a thread needs an out-parameter: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 36: specify std::launch::async if asynchronicity is essential
// ---------------------------------------------------------------------------

// The helper from the summary: std::async with the async policy fixed.
template <typename F, typename... Ts>
inline auto reallyAsync(F&& f, Ts&&... params) {
    return std::async(std::launch::async,
                      std::forward<F>(f),
                      std::forward<Ts>(params)...);
}

int checkItem36() {
    std::cout << "Item 36: launch policies\n";
    const auto mainId = std::this_thread::get_id();

    // The async policy always runs the task on another thread.
    auto asyncFut = std::async(std::launch::async,
                               [] { return std::this_thread::get_id(); });
    CHECK(asyncFut.get() != mainId);

    // The deferred policy runs the task only when get() or wait() is called,
    // and then on the calling thread.
    bool ran = false;
    auto defFut = std::async(std::launch::deferred,
                             [&ran] { ran = true; return std::this_thread::get_id(); });
    CHECK(!ran);
    CHECK(defFut.wait_for(ms(0)) == std::future_status::deferred);
    CHECK(!ran);                       // wait_for on a deferred task does not run it
    auto deferredId = defFut.get();
    CHECK(ran);
    CHECK(deferredId == mainId);

    // The default policy may run the task either way, so the code must check
    // for deferred status before it waits in a timeout loop.
    auto defaultFut = std::async([] { return 9; });
    if (defaultFut.wait_for(ms(0)) == std::future_status::deferred) {
        CHECK(defaultFut.get() == 9);  // deferred: get() runs it now
    } else {
        while (defaultFut.wait_for(ms(10)) != std::future_status::ready) {
        }
        CHECK(defaultFut.get() == 9);
    }

    // reallyAsync always uses the async policy.
    auto r = reallyAsync([] { return std::this_thread::get_id(); });
    CHECK(r.get() != mainId);

    std::cout << "  async runs on another thread; deferred runs in get() on the caller; reallyAsync is always async: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 37: make std::threads unjoinable on all paths
// ---------------------------------------------------------------------------

// A scope guard for std::thread, written here for the example. The guard
// makes its thread unjoinable on every path out of the scope.
class ScopedThread {
public:
    enum class DtorAction { join, detach };

    ScopedThread(std::thread t, DtorAction a)
        : action_(a), t_(std::move(t)) {}

    ~ScopedThread() {
        if (t_.joinable()) {
            if (action_ == DtorAction::join) {
                t_.join();
            } else {
                t_.detach();
            }
        }
    }

    ScopedThread(ScopedThread&&) = default;
    ScopedThread& operator=(ScopedThread&&) = default;

    std::thread& get() { return t_; }

private:
    DtorAction action_;   // declared before t_, so it is initialized first
    std::thread t_;
};

static_assert(!std::is_copy_constructible<ScopedThread>::value,
              "a ScopedThread owns its thread, so it cannot be copied");

// Throws after starting a worker. The guard's destructor joins the worker
// while the stack unwinds, so `done` is set before the exception escapes.
void startWorkerThenThrow(std::atomic<bool>& done) {
    ScopedThread st(std::thread([&done] {
                        std::this_thread::sleep_for(ms(20));
                        done = true;
                    }),
                    ScopedThread::DtorAction::join);
    throw std::runtime_error("failure after starting the worker");
}

int checkItem37() {
    std::cout << "Item 37: unjoinable threads on all paths\n";

    // A default-constructed thread, and a joined thread, are both unjoinable.
    std::thread empty;
    CHECK(!empty.joinable());
    std::thread worker([] {});
    CHECK(worker.joinable());
    worker.join();
    CHECK(!worker.joinable());

    // The join in the guard's destructor runs on normal exit.
    std::atomic<bool> finished{false};
    {
        ScopedThread st(std::thread([&finished] { finished = true; }),
                        ScopedThread::DtorAction::join);
    }
    CHECK(finished);

    // The join also runs on the exception path, so the worker is complete
    // when the exception reaches the caller.
    std::atomic<bool> done{false};
    bool caught = false;
    try {
        startWorkerThenThrow(done);
    } catch (const std::runtime_error&) {
        caught = true;
    }
    CHECK(caught);
    CHECK(done);

    // Ownership moves with the guard, and get() reaches the thread.
    std::atomic<bool> moved{false};
    ScopedThread a(std::thread([&moved] { moved = true; }), ScopedThread::DtorAction::join);
    ScopedThread b(std::move(a));
    CHECK(!a.get().joinable());   // a no longer owns the thread
    CHECK(b.get().joinable());
    b.get().join();
    CHECK(moved);

    std::cout << "  unjoinable states; the guard joins on normal and exception exits; the guard moves: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 38: be aware of varying thread handle destructor behavior
// ---------------------------------------------------------------------------

int checkItem38() {
    std::cout << "Item 38: future destructors\n";

    // The last future from std::async with the async policy blocks in its
    // destructor until the task is complete.
    std::atomic<bool> done{false};
    {
        auto f = std::async(std::launch::async, [&done] {
            std::this_thread::sleep_for(ms(30));
            done = true;
        });
        (void)f;
    }
    CHECK(done);

    // The last future for a deferred task never runs the task.
    bool ran = false;
    {
        auto f = std::async(std::launch::deferred, [&ran] { ran = true; });
        (void)f;
    }
    CHECK(!ran);

    // A future from a packaged_task has ordinary destructor behavior. Here
    // the task runs on a thread that the caller joins itself.
    std::packaged_task<int()> pt([] { return 3; });
    auto fut = pt.get_future();
    std::thread t(std::move(pt));
    t.join();
    CHECK(fut.get() == 3);

    std::cout << "  an async future's destructor waits for its task; a deferred task never runs: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 39: consider void futures for one-shot event communication
// ---------------------------------------------------------------------------

int checkItem39() {
    std::cout << "Item 39: void futures for events\n";

    // Several reacting tasks wait on copies of one shared_future<void>.
    // None of them can pass the wait before set_value().
    std::promise<void> p;
    auto sf = p.get_future().share();
    std::atomic<int> woke{0};
    std::vector<std::thread> reacting;
    for (int i = 0; i < 3; ++i) {
        reacting.emplace_back([sf, &woke] {
            sf.wait();
            ++woke;
        });
    }
    std::this_thread::sleep_for(ms(20));
    CHECK(woke == 0);
    p.set_value();                    // unblocks all three
    for (auto& t : reacting) {
        t.join();
    }
    CHECK(woke == 3);

    // A promise set before the wait is not lost: the wait returns at once.
    std::promise<void> early;
    early.set_value();
    early.get_future().wait();

    // A condition variable with a predicate handles a notify that arrives
    // before the wait.
    std::mutex m;
    std::condition_variable cv;
    bool flag = false;
    {
        std::lock_guard<std::mutex> g(m);
        flag = true;
    }
    cv.notify_one();
    {
        std::unique_lock<std::mutex> lk(m);
        cv.wait(lk, [&flag] { return flag; });
    }

    // A thread created in a suspended state: it waits on a future before it
    // runs its function. It cannot run until set_value() is called.
    std::promise<void> go;
    auto goFut = go.get_future().share();
    std::atomic<bool> ran{false};
    std::thread suspended([goFut, &ran] {
        goFut.wait();
        ran = true;
    });
    std::this_thread::sleep_for(ms(20));
    CHECK(!ran);
    go.set_value();
    suspended.join();
    CHECK(ran);

    std::cout << "  shared_future<void> wakes every waiter; a set promise is not lost; a predicate covers early notify: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 40: std::atomic for concurrency, volatile for special memory
// ---------------------------------------------------------------------------

// std::atomic objects can't be copied, so the compiler rejects copies.
static_assert(!std::is_copy_constructible<std::atomic<int>>::value,
              "std::atomic has no copy constructor");
static_assert(!std::is_copy_assignable<std::atomic<int>>::value,
              "std::atomic has no copy assignment");

int checkItem40() {
    std::cout << "Item 40: std::atomic\n";

    // Each operation on an atomic is indivisible, including read-modify-write.
    std::atomic<int> ai(0);
    ai = 10;
    CHECK(ai.load() == 10);
    ++ai;
    CHECK(ai.load() == 11);
    --ai;
    CHECK(ai.load() == 10);

    // Two threads increment one atomic counter. The total is exact.
    std::atomic<int> counter(0);
    auto work = [&counter] {
        for (int i = 0; i < 100000; ++i) {
            ++counter;
        }
    };
    std::thread t1(work);
    std::thread t2(work);
    t1.join();
    t2.join();
    CHECK(counter.load() == 200000);

    // Publish a value with an atomic flag. The default ordering is
    // sequentially consistent, so the consumer sees the payload once it sees
    // the flag.
    int payload = 0;
    std::atomic<bool> ready(false);
    std::thread producer([&payload, &ready] {
        payload = 42;
        ready = true;
    });
    while (!ready) {
        std::this_thread::yield();
    }
    CHECK(payload == 42);
    producer.join();

    std::cout << "  atomic updates are indivisible; the flag publishes the payload: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
int main() {
    if (checkItem35() != 0) return 1;
    if (checkItem36() != 0) return 1;
    if (checkItem37() != 0) return 1;
    if (checkItem38() != 0) return 1;
    if (checkItem39() != 0) return 1;
    if (checkItem40() != 0) return 1;
    std::cout << "\nAll Chapter 7 checks passed.\n";
    return 0;
}
