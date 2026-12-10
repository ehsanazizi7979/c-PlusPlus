// Scope-exit driver for the Chapter 7 demo (Items 37-38). Companion to
// concurrency_examples.cpp; it is not part of the checks.
//
// Build: g++ -std=c++14 -Wall -Wextra -pedantic -pthread -o scope_exit_driver scope_exit_driver.cpp
//
// usage: driver <handle> <normal|throw>
// handles: join, none, detach, scoped_join, scoped_detach, async, deferred
// The task sleeps 100 ms and then sets `done`; the deferred task sets `ran`.
// Prints "done=<0|1> ran=<0|1>" after the handle is destroyed.
// The process aborts (SIGABRT) if a joinable std::thread is destroyed.

#include <atomic>
#include <chrono>
#include <cstring>
#include <future>
#include <iostream>
#include <stdexcept>
#include <thread>
#include <utility>

std::atomic<bool> done{false};
std::atomic<bool> ran{false};

class ScopedThread {
public:
    enum class DtorAction { join, detach };
    ScopedThread(std::thread t, DtorAction a) : action_(a), t_(std::move(t)) {}
    ~ScopedThread() {
        if (t_.joinable()) {
            if (action_ == DtorAction::join) t_.join(); else t_.detach();
        }
    }
    ScopedThread(ScopedThread&&) = default;
    ScopedThread& operator=(ScopedThread&&) = default;
private:
    DtorAction action_;
    std::thread t_;
};

void task() {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    done = true;
}

void scenario(const char* handle, bool doThrow) {
    if (!std::strcmp(handle, "join")) {
        std::thread t(task);
        if (doThrow) throw std::runtime_error("boom");
        t.join();
    } else if (!std::strcmp(handle, "none")) {
        std::thread t(task);
        if (doThrow) throw std::runtime_error("boom");
        // not joined, not detached: destroyed while joinable
    } else if (!std::strcmp(handle, "detach")) {
        std::thread t(task);
        t.detach();
        if (doThrow) throw std::runtime_error("boom");
    } else if (!std::strcmp(handle, "scoped_join")) {
        ScopedThread st(std::thread(task), ScopedThread::DtorAction::join);
        if (doThrow) throw std::runtime_error("boom");
    } else if (!std::strcmp(handle, "scoped_detach")) {
        ScopedThread st(std::thread(task), ScopedThread::DtorAction::detach);
        if (doThrow) throw std::runtime_error("boom");
    } else if (!std::strcmp(handle, "async")) {
        auto f = std::async(std::launch::async, task);
        if (doThrow) throw std::runtime_error("boom");
        (void)f;
    } else if (!std::strcmp(handle, "deferred")) {
        auto f = std::async(std::launch::deferred, [] { ran = true; });
        if (doThrow) throw std::runtime_error("boom");
        (void)f;
    }
}

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    bool doThrow = !std::strcmp(argv[2], "throw");
    try {
        scenario(argv[1], doThrow);
    } catch (const std::runtime_error&) {
        // handled after the handle was destroyed during unwinding
    }
    std::cout << "done=" << done.load() << " ran=" << ran.load() << "\n";
    // Let any detached task finish before the process exits.
    std::this_thread::sleep_for(std::chrono::milliseconds(300));
    return 0;
}
