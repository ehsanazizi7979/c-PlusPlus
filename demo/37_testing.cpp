// Chapter 30 demo: a real unit test suite — the chapter's ObjectPool<Serial> tests
// (testSimple, testException, testCreation, testAcquire, testExclusivity, testRelease),
// a regression test for a fixed bug, and a factorial suite (Exercise 30-4's lesson:
// one hardcoded expected value is a weak test — decide the true result independently,
// then cover edges and properties too).
#include <cstdio>
#include <functional>
#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

/* ---- A minimal test harness (in the spirit of the Microsoft C++ Testing Framework) ---- */
namespace testing {
    struct TestCase { std::string group; std::string name; std::function<void()> fn; };
    static std::vector<TestCase> allTests;
    struct Register {
        Register(const char* group, const char* name, std::function<void()> fn) {
            allTests.push_back({ group, name, std::move(fn) });
        }
    };
    static int failuresInCurrent { 0 };
    inline void expectTrue(bool condition, const char* expr, const char* file, int line) {
        if (!condition) { failuresInCurrent++; std::printf("      Assert failed: %s (%s:%d)\n", expr, file, line); }
    }
    template <typename Exception, typename F>
    inline void expectException(F&& f, const char* expr, const char* file, int line) {
        try { f(); failuresInCurrent++; std::printf("      Assert failed: no exception from %s (%s:%d)\n", expr, file, line); }
        catch (const Exception&) { /* expected: the test passes */ }
        catch (...) { failuresInCurrent++; std::printf("      Assert failed: wrong exception type from %s (%s:%d)\n", expr, file, line); }
    }
}
#define TEST_METHOD(group, name) \
    static void name(); \
    static testing::Register reg_##name(#group, #name, name); \
    static void name()
#define ASSERT_TRUE(expr) testing::expectTrue((expr), #expr, __FILE__, __LINE__)
#define EXPECT_INVALID_ARG(expr) \
    testing::expectException<std::invalid_argument>([&]() { (void)(expr); }, #expr, __FILE__, __LINE__)

/* ---- The code under test: ObjectPool (chapter 29), Serial and Foo (chapter 30) ---- */
template <typename T>
class ObjectPool {
public:
    explicit ObjectPool(size_t chunkSize = 5) : m_chunkSize { chunkSize } { resizeStorage(m_chunkSize); }
    virtual ~ObjectPool() = default;
    T& acquire() {
        if (m_freeList.empty()) {
            for (size_t i { 0 }; i < m_chunkSize; ++i) {
                m_objects.push_back(std::make_unique<T>());
                m_freeList.push_back(m_objects.back().get());
            }
        }
        T* obj { m_freeList.back() };
        m_freeList.pop_back();
        return *obj;
    }
    void release(T& obj) { m_freeList.push_back(&obj); }
    ObjectPool(const ObjectPool&) = delete;
    ObjectPool& operator=(const ObjectPool&) = delete;
    ObjectPool(ObjectPool&&) = default;
    ObjectPool& operator=(ObjectPool&&) = default;
private:
    void resizeStorage(size_t newSize) {
        size_t oldSize { m_objects.size() };
        for (size_t i { oldSize }; i < newSize; ++i) {
            m_objects.push_back(std::make_unique<T>());
            m_freeList.push_back(m_objects.back().get());
        }
    }
    std::vector<std::unique_ptr<T>> m_objects;
    std::vector<T*> m_freeList;
    size_t m_chunkSize;
};

class Serial {
public:
    Serial() : m_serialNumber { ms_nextSerial++ } {}
    unsigned getSerialNumber() const { return m_serialNumber; }
private:
    unsigned m_serialNumber;
    static inline unsigned ms_nextSerial { 0 };
};

class Foo {
public:
    Foo(int a, int b) {
        if (a >= b) { throw std::invalid_argument { "a should be smaller than b" }; }
    }
};

/* ---- The chapter's ObjectPoolTest ---- */
TEST_METHOD(ObjectPoolTest, testSimple) {
    ASSERT_TRUE(0 < 1);
}
TEST_METHOD(ObjectPoolTest, testException) {
    EXPECT_INVALID_ARG((void)Foo(2, 1)); // a >= b must throw
}
TEST_METHOD(ObjectPoolTest, testCreation) {
    // WHEN creating an object pool
    // THEN the creation is successful
    ObjectPool<Serial> pool;
}
TEST_METHOD(ObjectPoolTest, testAcquire) {
    // GIVEN an object pool
    ObjectPool<Serial> pool;
    // WHEN acquiring a new object
    Serial& serial { pool.acquire() };
    // THEN the acquired object is valid
    ASSERT_TRUE(&serial != nullptr);
}
TEST_METHOD(ObjectPoolTest, testExclusivity) {
    // GIVEN an object pool
    ObjectPool<Serial> pool;
    // WHEN acquiring 20 objects
    std::set<unsigned> seenSerials;
    for (size_t i { 0 }; i < 20; ++i) { seenSerials.insert(pool.acquire().getSerialNumber()); }
    // THEN all acquired objects are unique
    ASSERT_TRUE(seenSerials.size() == 20);
}
TEST_METHOD(ObjectPoolTest, testRelease) {
    // GIVEN an object pool
    ObjectPool<Serial> pool;
    // AND 10 acquired objects
    std::set<Serial*> acquiredObjects;
    for (size_t i { 0 }; i < 10; ++i) { acquiredObjects.insert(&pool.acquire()); }
    // WHEN releasing all 10 objects
    for (auto* obj : acquiredObjects) { pool.release(*obj); }
    // THEN re-acquiring 10 objects yields the same 10 addresses (re-use)
    std::set<Serial*> reAcquired;
    for (size_t i { 0 }; i < 10; ++i) { reAcquired.insert(&pool.acquire()); }
    ASSERT_TRUE(acquiredObjects == reAcquired);
}

/* ---- A regression test for a fixed bug (bug #4271) ---- */
TEST_METHOD(RegressionTest, bug4271_fooRejectsInvalidRange) {
    EXPECT_INVALID_ARG((void)Foo(2, 1));
    EXPECT_INVALID_ARG((void)Foo(5, 5));
}

/* ---- Exercise 30-4: a factorial suite that goes beyond one hardcoded value ---- */
static unsigned long long factorial(int n) {
    unsigned long long result { 1 };
    for (int i { 2 }; i <= n; ++i) { result *= static_cast<unsigned long long>(i); }
    return result;
}
TEST_METHOD(FactorialTest, edges) {
    ASSERT_TRUE(factorial(0) == 1);
    ASSERT_TRUE(factorial(1) == 1);
    ASSERT_TRUE(factorial(2) == 2);
}
TEST_METHOD(FactorialTest, values) {
    ASSERT_TRUE(factorial(3) == 6);         // 3! = 1*2*3
    ASSERT_TRUE(factorial(5) == 120);
    // 10! is 3628800. The book's exercise has the code produce 36288000 — verifying
    // that number would lock in the bug, exactly the trap in "Create Sample Data and Results".
    ASSERT_TRUE(factorial(10) == 3628800);
}
TEST_METHOD(FactorialTest, properties) {
    // n! == n * (n-1)! for every n — stronger than any single golden value
    for (int n { 1 }; n <= 12; ++n) {
        ASSERT_TRUE(factorial(n) == static_cast<unsigned long long>(n) * factorial(n - 1));
    }
}

int main() {
    std::printf("=== Chapter 30 demo: a unit test suite, run ===\n");
    int passed { 0 }, failed { 0 };
    std::string currentGroup;
    for (auto& test : testing::allTests) {
        if (test.group != currentGroup) {
            currentGroup = test.group;
            std::printf("\n%s:\n", currentGroup.c_str());
        }
        testing::failuresInCurrent = 0;
        test.fn();
        bool ok { testing::failuresInCurrent == 0 };
        std::printf("  [%s] %s\n", ok ? "PASS" : "FAIL", test.name.c_str());
        ok ? ++passed : ++failed;
    }
    std::printf("\n%d tests passed, %d tests failed.\n", passed, failed);
    std::printf("Testing is part of software development.\n");
    return failed == 0 ? 0 : 1;
}
