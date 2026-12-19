// Demo 34: Multithreaded Programming with C++ (Chapter 27)
// Deterministic adaptation of the chapter's examples. The book prints from inside
// threads (interleaved, run-dependent output). For byte-exact demo output, threads
// record their results into per-thread buffers that are printed only after
// join()/get() -- the results are the same, the report is reproducible.
// g++ -std=c++20 -O0 -Wall -Wextra
#include <atomic>
#include <barrier>
#include <chrono>
#include <coroutine>
#include <condition_variable>
#include <exception>
#include <functional>
#include <future>
#include <iostream>
#include <latch>
#include <memory>
#include <mutex>
#include <numeric>
#include <queue>
#include <semaphore>
#include <sstream>
#include <stdexcept>
#include <string>
#include <syncstream>
#include <thread>
#include <utility>
#include <vector>
using namespace std;
using namespace std::chrono_literals;

// ==================== Threads ====================
atomic<int> sharedCounter { 0 };
thread_local int threadLocalCounter { 0 };

void incrementShared(int iterations, ostringstream& out, int threadId)
{
	for (int i { 0 }; i < iterations; ++i) {
		++sharedCounter;
		++threadLocalCounter;
	}
	// Report after join() -> reproducible.
	out << "Thread " << threadId << ": shared counter reached at least "
	    << sharedCounter.load() << ", thread-local counter = " << threadLocalCounter << ".\n";
}

thread_local int n = 0;
int plainK = 0; // shared between threads (the book's "k")

void threadLocalStorageThread(ostringstream& out)
{
	// Book example: k is shared, n is thread_local. Print first (like the book), then
	// increment; the thread runs twice, joined in sequence.
	out << "Thread: k = " << plainK << ", n = " << n << ".\n";
	++plainK;
	++n;
}

class Functor
{
public:
	void operator()(ostringstream& out) const { out << "Functor: the answer is 42.\n"; }
};

class Calculator
{
public:
	void calculate(int a, int b) { mResult = a * b; }
	int getResult() const { return mResult; }
private:
	int mResult { 0 };
};

// ==================== Exceptions across threads ====================
exception_ptr g_captured;

void throwingWorker()
{
	try {
		throw runtime_error { "Exception thrown from calculate()." };
	} catch (...) {
		g_captured = current_exception();
	}
}

// ==================== Atomic operations ====================
void addToCounter(int iterations)
{
	for (int i { 0 }; i < iterations; ++i) { ++sharedCounter; }
}

int atomicallyMultiply(atomic<int>& atomicValue, int multiplier)
{
	int expected { atomicValue.load() };
	while (!atomicValue.compare_exchange_strong(expected, expected * multiplier)) {
		// expected is updated with the current value on failure; retry.
	}
	return expected * multiplier;
}

atomic<int> atomicMinValue { 0 };
void atomicMin(atomic<int>& a, int b)
{
	int expected { a.load() };
	while (b < expected && !a.compare_exchange_strong(expected, b)) {}
}

// ==================== call_once ====================
once_flag g_onceFlag;
int g_initCount { 0 };
void initializeSharedResources() { ++g_initCount; }

// ==================== Minimal coroutine generator ====================
// (std::generator arrives with C++23; this is the minimal equivalent.)
template <typename T>
class Generator {
public:
	struct promise_type {
		T current {};
		Generator get_return_object() { return Generator { handle_type::from_promise(*this) }; }
		suspend_always initial_suspend() { return {}; }
		suspend_always final_suspend() noexcept { return {}; }
		suspend_always yield_value(T value) { current = value; return {}; }
		void return_void() {}
		void unhandled_exception() {}
	};
	using handle_type = coroutine_handle<promise_type>;
	explicit Generator(handle_type h) : m_coroutine { h } {}
	~Generator() { if (m_coroutine) m_coroutine.destroy(); }
	bool next() { return m_coroutine ? (m_coroutine.resume(), !m_coroutine.done()) : false; }
	T value() const { return m_coroutine.promise().current; }
private:
	handle_type m_coroutine;
};

Generator<int> fibonacciSequence(int count)
{
	int a { 0 }, b { 1 };
	for (int i { 0 }; i < count; ++i) {
		co_yield a;
		auto next = a + b;
		a = b;
		b = next;
	}
}

// ==================== Logger (in-memory variant of the chapter's file logger) ====================
class Logger
{
public:
	void log(string entry)
	{
		lock_guard lock { m_mutex };
		m_queue.push(move(entry));
		m_condVar.notify_all();
	}
	void processEntries()
	{
		unique_lock lock { m_mutex };
		while (true) {
			m_condVar.wait(lock, [this] { return !m_queue.empty() || m_exit; });
			if (m_exit && m_queue.empty()) { break; }
			while (!m_queue.empty()) {
				m_processed.push_back(m_queue.front());
				m_queue.pop();
			}
		}
	}
	void stop()
	{
		lock_guard lock { m_mutex };
		m_exit = true;
		m_condVar.notify_all();
	}
	size_t processedCount() const { return m_processed.size(); }
private:
	mutex m_mutex;
	condition_variable m_condVar;
	queue<string> m_queue;
	vector<string> m_processed;
	bool m_exit { false };
};

// ==================== Tiny thread pool ====================
class ThreadPool
{
public:
	ThreadPool() { m_worker = jthread { [this](stop_token) { workerLoop(); } }; }
	~ThreadPool()
	{
		{
			lock_guard lock { m_mutex };
			m_exit = true;
		}
		m_condVar.notify_all();
	}
	future<int> submit(function<int()> task)
	{
		packaged_task<int()> pt { move(task) };
		auto fut = pt.get_future();
		{
			lock_guard lock { m_mutex };
			m_tasks.push(move(pt));
		}
		m_condVar.notify_all();
		return fut;
	}
private:
	void workerLoop()
	{
		while (true) {
			packaged_task<int()> task;
			{
				unique_lock lock { m_mutex };
				m_condVar.wait(lock, [this] { return !m_tasks.empty() || m_exit; });
				if (m_exit && m_tasks.empty()) { return; }
				task = move(m_tasks.front());
				m_tasks.pop();
			}
			task();
		}
	}
	mutex m_mutex;
	condition_variable m_condVar;
	queue<packaged_task<int()>> m_tasks;
	bool m_exit { false };
	jthread m_worker;
};

int main()
{
	cout << "=== Chapter 34 Demo: Multithreaded Programming with C++ (deterministic) ===\n\n";

	// ---------- Threads: free function, functor, lambda, member function ----------
	cout << "-- Launching threads --\n";
	{
		sharedCounter = 0;
		ostringstream out1, out2, out3;
		jthread t1 { incrementShared, 100, ref(out1), 1 };
		jthread t2 { Functor {}, ref(out2) };
		jthread t3 { [&out3] { out3 << "Lambda: the answer is 42.\n"; } };
		t1.join(); t2.join(); t3.join();
		cout << out1.str() << out2.str() << out3.str();
	}
	{
		// Member function pointer + copied argument (results read after join).
		Calculator calculator;
		jthread t { &Calculator::calculate, ref(calculator), 21, 2 };
		t.join();
		cout << "Calculator: 21*2 = " << calculator.getResult() << ".\n";
	}

	// ---------- Thread-local storage ----------
	cout << "\n-- Thread-local storage --\n";
	{
		plainK = 0; n = 0;
		ostringstream o1, o2;
		jthread t1 { threadLocalStorageThread, ref(o1) };
		t1.join(); // sequential joins -> (k = 1, n = 1) then (k = 2, n = 1)
		jthread t2 { threadLocalStorageThread, ref(o2) };
		t2.join();
		cout << o1.str() << o2.str();
		cout << "n is thread_local: it restarts at 0 in each thread; k is shared.\n";
	}

	// ---------- Canceling threads (jthread + stop_token) ----------
	cout << "\n-- Canceling threads --\n";
	{
		jthread worker { [](stop_token token) {
			while (!token.stop_requested()) {
				this_thread::sleep_for(20ms);
			}
		} };
		this_thread::sleep_for(50ms);
		worker.request_stop();
		worker.join();
		cout << "Worker exited cooperatively after request_stop(); jthread would join automatically.\n";
	}
	{
		// Three jthreads finishing a fixed amount of work -> deterministic totals.
		atomic<int> completed { 0 };
		vector<jthread> threads;
		for (int i { 0 }; i < 3; ++i) {
			threads.emplace_back([&completed] {
				for (int step { 0 }; step < 3; ++step) {
					this_thread::sleep_for(10ms);
					++completed;
				}
			});
		}
		for (auto& t : threads) { t.join(); }
		cout << "Three jthreads completed " << completed << " work steps in total.\n";
	}

	// ---------- Exceptions across threads ----------
	cout << "\n-- Copying and rethrowing exceptions --\n";
	{
		g_captured = nullptr;
		jthread t { throwingWorker };
		t.join();
		try {
			if (g_captured) { rethrow_exception(g_captured); }
		} catch (const exception& e) {
			cout << "Caught exception: " << e.what() << "\n";
		}
	}

	// ---------- Atomic operations ----------
	cout << "\n-- Atomic operations --\n";
	{
		// The non-atomic version of this code loses updates (982, 977, 984, ...);
		// the atomic version always ends at 1000. Only deterministic results are printed.
		sharedCounter = 0;
		vector<jthread> threads;
		for (int i { 0 }; i < 10; ++i) { threads.emplace_back(addToCounter, 100); }
		for (auto& t : threads) { t.join(); }
		cout << "10 threads x 100 increments on atomic<int>: result = " << sharedCounter
		     << " (always 1000; a plain int ends at an unpredictable value).\n";

		atomic<int> atomicValue { 5 };
		int result = atomicallyMultiply(atomicValue, 2);
		cout << "atomicallyMultiply(5, 2) via compare_exchange_strong: result = " << result
		     << ", stored value = " << atomicValue << ".\n";

		atomicMinValue.store(10);
		atomicMin(atomicMinValue, 4);
		int after1 = atomicMinValue.load();
		atomicMin(atomicMinValue, 15);
		int after2 = atomicMinValue.load();
		atomicMin(atomicMinValue, 2);
		int after3 = atomicMinValue.load();
		cout << "Exercise 27-6 atomicMin(10, 4, 15, 2): " << after1 << ", " << after2
		     << ", " << after3 << " (final minimum = " << after3 << ").\n";
	}

	// ---------- Waiting on atomic variables ----------
	cout << "\n-- Waiting on atomic variables --\n";
	{
		atomic<int> value { 0 };
		ostringstream waiterOut;
		jthread waiter { [&value, &waiterOut] {
			waiterOut << "Thread starts waiting.\n";
			value.wait(0);
			waiterOut << "Thread wakes up, value = " << value.load() << ".\n";
		} };
		this_thread::sleep_for(50ms); // let the waiter block
		cout << "Main thread is going to change value to 1.\n";
		value.store(1);
		value.notify_all();
		waiter.join();
		cout << waiterOut.str();
	}

	// ---------- call_once ----------
	cout << "\n-- std::call_once --\n";
	{
		g_initCount = 0;
		vector<ostringstream> outs(3);
		vector<jthread> threads;
		for (int i { 0 }; i < 3; ++i) {
			threads.emplace_back([i, &outs] {
				call_once(g_onceFlag, initializeSharedResources);
				outs[i] << "Thread " << (i + 1) << ": Processing...\n";
			});
		}
		for (auto& t : threads) { t.join(); }
		cout << "initializeSharedResources ran " << g_initCount << " time(s).\n";
		for (auto& o : outs) { cout << o.str(); }
	}

	// ---------- Mutexes, locks, timed locks ----------
	cout << "\n-- Mutexes and locks --\n";
	{
		// osyncstream / lock_guard variant: each thread writes one buffered line.
		mutex coutMutex;
		vector<ostringstream> outs(3);
		vector<jthread> threads;
		for (int i { 0 }; i < 3; ++i) {
			threads.emplace_back([i, &outs, &coutMutex] {
				{
					lock_guard lock { coutMutex };
					outs[i] << "Thread " << (i + 1) << ": critical section (lock_guard).\n";
				}
				{
					osyncstream syncedOut { outs[i] };
					syncedOut << "Thread " << (i + 1) << ": osyncstream line is never torn.\n";
				}
			});
		}
		for (auto& t : threads) { t.join(); }
		for (auto& o : outs) { cout << o.str(); }
	}
	{
		// Timed mutex: the second locker waits up to 200ms and reports the outcome.
		timed_mutex tm;
		jthread holder { [&tm] {
			lock_guard lock { tm };
			this_thread::sleep_for(60ms);
		} };
		this_thread::sleep_for(10ms);
		bool acquired = false;
		{
			unique_lock lock { tm, 200ms };
			acquired = static_cast<bool>(lock);
		}
		holder.join();
		cout << "Timed mutex: second thread " << (acquired ? "acquired the lock within 200ms."
		                                                   : "gave up after 200ms.") << "\n";
	}

	// ---------- Condition variables (producer/consumer queue) ----------
	cout << "\n-- Condition variables --\n";
	{
		mutex m;
		condition_variable cv;
		queue<string> q;
		vector<string> consumed;
		jthread consumer { [&] {
			unique_lock lock { m };
			while (consumed.size() < 5u) {
				cv.wait(lock, [&] { return !q.empty(); });
				consumed.push_back(q.front());
				q.pop();
			}
		} };
		for (int i { 1 }; i <= 5; ++i) {
			{
				lock_guard lock { m };
				q.push("entry " + to_string(i));
			}
			cv.notify_all();
		}
		consumer.join();
		cout << "Consumer processed: ";
		for (size_t i { 0 }; i < consumed.size(); ++i) {
			cout << consumed[i] << (i + 1 < consumed.size() ? ", " : ".\n");
		}
	}

	// ---------- Latches ----------
	cout << "\n-- Latches --\n";
	{
		latch workersDone { 3 };
		atomic<int> workDone { 0 };
		vector<jthread> threads;
		for (int i { 0 }; i < 3; ++i) {
			threads.emplace_back([&] {
				this_thread::sleep_for(10ms);
				++workDone;
				workersDone.count_down();
			});
		}
		workersDone.wait();
		for (auto& t : threads) { t.join(); }
		cout << "All worker threads are finished (" << workDone << " tasks done).\n";
	}

	// ---------- Barriers (Exercise 27-5: robot coordination) ----------
	cout << "\n-- Barriers (Exercise 27-5) --\n";
	{
		constexpr int iterations = 3;
		latch allStarted { 2 };
		barrier syncPoint { 3 };
		vector<string> robotA, robotB;
		jthread robot1 { [&] {
			allStarted.count_down();
			for (int i { 0 }; i < iterations; ++i) {
				syncPoint.arrive_and_wait();
				this_thread::sleep_for(10ms); // "work"
				robotA.push_back("Robot A completed iteration " + to_string(i + 1));
				syncPoint.arrive_and_wait();
			}
		} };
		jthread robot2 { [&] {
			allStarted.count_down();
			for (int i { 0 }; i < iterations; ++i) {
				syncPoint.arrive_and_wait();
				this_thread::sleep_for(10ms);
				robotB.push_back("Robot B completed iteration " + to_string(i + 1));
				syncPoint.arrive_and_wait();
			}
		} };
		for (int i { 0 }; i < iterations; ++i) {
			allStarted.wait();          // Exercise 27-5: wait until all robots started
			syncPoint.arrive_and_wait(); // prepare the iteration, then release the robots
			cout << "Main thread prepared iteration " << (i + 1) << ".\n";
			syncPoint.arrive_and_wait(); // wait for the robots to finish this iteration
		}
		robot1.join(); robot2.join();
		for (size_t i { 0 }; i < robotA.size(); ++i) {
			cout << robotA[i] << "; " << robotB[i] << ".\n";
		}
		cout << "All robots stopped.\n";
	}

	// ---------- Semaphores ----------
	cout << "\n-- Semaphores --\n";
	{
		// 4 slots; 4 workers hold the semaphore concurrently while meeting at a barrier,
		// which proves exactly 4 threads were inside the protected region at once.
		counting_semaphore semaphore { 4 };
		barrier holdersInside { 5 }; // 4 workers + main
		vector<jthread> threads;
		for (int i { 0 }; i < 4; ++i) {
			threads.emplace_back([&] {
				semaphore.acquire();
				holdersInside.arrive_and_wait(); // all 4 hold a slot right now
				semaphore.release();
			});
		}
		holdersInside.arrive_and_wait();
		for (auto& t : threads) { t.join(); }
		cout << "4 threads held the 4-slot semaphore concurrently; the limit was never exceeded.\n";

		binary_semaphore oneSlot { 1 };
		atomic<int> inside { 0 }, maxInside { 0 };
		vector<jthread> users;
		for (int i { 0 }; i < 6; ++i) {
			users.emplace_back([&] {
				oneSlot.acquire();
				int now = ++inside;
				int oldMax = maxInside.load();
				while (now > oldMax && !maxInside.compare_exchange_strong(oldMax, now)) {}
				this_thread::sleep_for(5ms);
				--inside;
				oneSlot.release();
			});
		}
		for (auto& t : users) { t.join(); }
		cout << "binary_semaphore: max concurrent users = " << maxInside << " (limit 1).\n";
	}

	// ---------- Futures ----------
	cout << "\n-- Futures --\n";
	{
		promise<int> thePromise;
		jthread t { [&thePromise] { thePromise.set_value(42); } };
		cout << "Result: " << thePromise.get_future().get() << " (std::promise).\n";
		t.join();

		packaged_task<int(int, int)> task { [](int a, int b) { return a + b; } };
		auto taskFuture = task.get_future();
		jthread t2 { move(task), 40, 2 };
		cout << "Result: " << taskFuture.get() << " (std::packaged_task).\n";
		t2.join();

		auto asyncFuture = async(launch::async, [] { return 40 + 2; });
		cout << "Result: " << asyncFuture.get() << " (std::async).\n";

		// Exception through a future: get() rethrows.
		auto throwingFuture = async(launch::async, []() -> int {
			throw runtime_error { "Exception thrown from calculate()." };
		});
		try {
			throwingFuture.get();
		} catch (const exception& e) {
			cout << "Caught exception: " << e.what() << " (via std::future).\n";
		}

		// shared_future: two waiters read the same parameter.
		promise<int> paramPromise;
		shared_future<int> paramFuture = paramPromise.get_future().share();
		ostringstream w1, w2;
		jthread waiter1 { [&paramFuture, &w1] { w1 << "Waiter 1 got parameter " << paramFuture.get() << ".\n"; } };
		jthread waiter2 { [&paramFuture, &w2] { w2 << "Waiter 2 got parameter " << paramFuture.get() << ".\n"; } };
		this_thread::sleep_for(20ms);
		paramPromise.set_value(42);
		waiter1.join(); waiter2.join();
		cout << w1.str() << w2.str();
	}

	// ---------- Multithreaded logger ----------
	cout << "\n-- Example: multithreaded logger --\n";
	{
		Logger logger;
		jthread processor { [&logger] { logger.processEntries(); } };
		vector<jthread> writers;
		for (int w { 0 }; w < 4; ++w) {
			writers.emplace_back([&logger, w] {
				for (int i { 0 }; i < 5; ++i) {
					logger.log("Writer " + to_string(w) + " entry " + to_string(i));
				}
			});
		}
		for (auto& t : writers) { t.join(); }
		logger.stop();
		processor.join();
		cout << "Logger processed " << logger.processedCount() << " entries (4 writers x 5).\n";
	}

	// ---------- Thread pool ----------
	cout << "\n-- Thread pool --\n";
	{
		ThreadPool pool;
		vector<future<int>> results;
		for (int i { 0 }; i < 6; ++i) {
			results.push_back(pool.submit([i] { return i * 3; }));
		}
		cout << "Pool results: ";
		for (size_t i { 0 }; i < results.size(); ++i) {
			cout << results[i].get() << (i + 1 < results.size() ? ", " : ".\n");
		}
	}

	// ---------- Coroutines ----------
	cout << "\n-- Coroutines --\n";
	{
		cout << "Fibonacci generator resumes on demand: ";
		auto gen = fibonacciSequence(8);
		while (gen.next()) { cout << gen.value() << " "; }
		cout << "\n";
	}

	// ---------- Parallel Fibonacci (Exercise 27-4) ----------
	cout << "\n-- Exercise 27-4: parallel Fibonacci --\n";
	{
		auto fib = [](int n) {
			int a { 0 }, b { 1 };
			for (int i { 0 }; i < n; ++i) { int next = a + b; a = b; b = next; }
			return a;
		};
		auto f1 = async(launch::async, fib, 4);
		auto f2 = async(launch::async, fib, 9);
		auto f3 = async(launch::async, fib, 14);
		auto f4 = async(launch::async, fib, 17);
		vector<int> results { f1.get(), f2.get(), f3.get(), f4.get() };
		int sum = accumulate(results.begin(), results.end(), 0);
		cout << "Fib(4) = " << results[0] << ", Fib(9) = " << results[1]
		     << ", Fib(14) = " << results[2] << ", Fib(17) = " << results[3] << ".\n";
		cout << "Sum of results = " << sum << ".\n";
	}

	cout << "\nDemo finished.\n";
	return 0;
}
