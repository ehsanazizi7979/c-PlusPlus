// Live demo for Chapter 6 ("Moved-From States")
// of Nicolai M. Josuttis, "C++ Move Semantics - The Complete Guide".
// Compile with: g++ -std=c++17 -O0 demo_ch6.cpp -o demo_ch6

#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <memory>
#include <stack>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

// ---------------------------------------------------------------------
// 6.1.2 Standard-library moved-from objects: valid but unspecified
// ---------------------------------------------------------------------
static void modified(std::string&&) {}       // leaves argument valid but unspecified
static void modified(std::stack<int>&&) {}

// ---------------------------------------------------------------------
// 6.3.2 IntString: generated move breaks the val <-> sval invariant
// ---------------------------------------------------------------------
class IntString {
    int val;
    std::string sval;
public:
    IntString(int i = 0) : val{i}, sval{std::to_string(i)} {}
    void setValue(int i) { val = i; sval = std::to_string(i); }
    int getVal() const { return val; }
    const std::string& getSVal() const { return sval; }
    void dump() const { std::cout << " [" << val << "/'" << sval << "']\n"; }
};

// ---------------------------------------------------------------------
// 6.3.3 SharedInt: broken vs. fixed (basics/sharedint.hpp)
// ---------------------------------------------------------------------
class SharedIntBroken {
    std::shared_ptr<int> sp;
public:
    explicit SharedIntBroken(int v) : sp{std::make_shared<int>(v)} {}
    bool hasValue() const { return static_cast<bool>(sp); }
    std::string asStringUnsafe() const { return std::to_string(*sp); } // UB if moved-from
};

class SharedIntFixed {
    std::shared_ptr<int> sp;
    inline static std::shared_ptr<int> movedFromValue{std::make_shared<int>(0)};
public:
    explicit SharedIntFixed(int v) : sp{std::make_shared<int>(v)} {}
    std::string asString() const { return std::to_string(*sp); }
    // fix moving special member functions:
    SharedIntFixed(SharedIntFixed&& si) : sp{std::move(si.sp)} { si.sp = movedFromValue; }
    SharedIntFixed& operator=(SharedIntFixed&& si) noexcept {
        if (this != &si) { sp = std::move(si.sp); si.sp = movedFromValue; }
        return *this;
    }
    // re-enable copying (deleted by declaring move operations):
    SharedIntFixed(const SharedIntFixed&) = default;
    SharedIntFixed& operator=(const SharedIntFixed&) = default;
};

// ---------------------------------------------------------------------
// 6.3.1 Card: strict invariant "rank-of-suit"
// ---------------------------------------------------------------------
static void assertValidCard(const std::string& s)
{
    if (s.find("-of-") == std::string::npos)
        throw std::runtime_error("invalid card value: '" + s + "'");
}

class CardGenerated {
    std::string value;
public:
    explicit CardGenerated(const std::string& v) : value{v} { assertValidCard(value); }
    const std::string& getValue() const { return value; }
    void print() const { assertValidCard(value); std::cout << "    card: " << value << "\n"; }
};

class CardCopyOnly {           // fix option 1: disable move semantics
    std::string value;
public:
    explicit CardCopyOnly(const std::string& v) : value{v} { assertValidCard(value); }
    const std::string& getValue() const { return value; }
    void print() const { assertValidCard(value); std::cout << "    card: " << value << "\n"; }
    CardCopyOnly(const CardCopyOnly&) = default;
    CardCopyOnly& operator=(const CardCopyOnly&) = default;
};

// ---------------------------------------------------------------------
// 6.2.2 Tasks: broken destructor due to inconsistent numThreads
// (uses a lightweight handle instead of real OS threads)
// ---------------------------------------------------------------------
class TaskHandle {
    int id;
    bool active;
public:
    TaskHandle() : id{0}, active{false} {}
    explicit TaskHandle(int i) : id{i}, active{true} {}
    TaskHandle(TaskHandle&& o) noexcept : id{o.id}, active{o.active} { o.id = 0; o.active = false; }
    TaskHandle& operator=(TaskHandle&& o) noexcept {
        if (this != &o) { id = o.id; active = o.active; o.id = 0; o.active = false; }
        return *this;
    }
    void join() {
        if (!active) throw std::runtime_error("join() on a non-joinable task handle");
        active = false;
    }
};

class Tasks {
    std::array<TaskHandle, 10> threads;
    int numThreads{0};
public:
    Tasks() = default;
    void start(int id) { threads[numThreads] = TaskHandle{id}; ++numThreads; }
    Tasks(Tasks&&) = default;             // OOPS: moves array, COPIES numThreads
    Tasks& operator=(Tasks&&) = default;
    ~Tasks() noexcept(false) {   // noexcept(false) only so the demo can catch the error
        for (int i = 0; i < numThreads; ++i) threads[i].join();
    }
};

int main()
{
    std::cout << "=== Chapter 6 live demo: moved-from states ===\n";

    std::cout << "\n[6.1.2] Standard library types: valid but unspecified\n";
    {
        std::string s = "a string long enough to allocate on the heap";
        std::stack<int> stk;
        stk.push(7);
        modified(std::move(s));
        modified(std::move(stk));
        std::cout << "  after std::move: s = \"" << s << "\" (size=" << s.size() << ")\n";
        std::cout << "  after std::move: stk.top() = " << stk.top() << " (push(42) worked)\n";
        std::vector<int> v{3, 1, 2};
        std::sort(v.begin(), v.end());   // uses moves internally
        std::cout << "  sorted vector: " << v[0] << ' ' << v[1] << ' ' << v[2] << "\n";
    }

    std::cout << "\n[6.3.2] IntString: generated move breaks val <-> sval consistency\n";
    {
        IntString is1{42}, is2;
        std::cout << "  before move:"; is1.dump(); is2.dump();
        is2 = std::move(is1);
        std::cout << "  after move :"; is1.dump(); is2.dump();
        std::cout << "  moved-from is1 still destructible/assignable; setValue() restores invariant\n";
        is1.setValue(7);
        std::cout << "  after setValue(7):"; is1.dump();
    }

    std::cout << "\n[6.3.3] SharedInt: broken vs. fixed moved-from state\n";
    {
        SharedIntBroken si1{42};
        SharedIntBroken si3{std::move(si1)};
        std::cout << "  moved-from SharedIntBroken::hasValue() = " << si1.hasValue()
                  << " -> asStringUnsafe() would dereference nullptr (UB)\n";
        (void)si3;
    }
    {
        SharedIntFixed si1{42};
        SharedIntFixed si2{si1};                  // copy still works
        SharedIntFixed si3{std::move(si1)};       // fixed move
        std::cout << "  moved-from SharedIntFixed::asString() = \"" << si1.asString()
                  << "\" (movedFromValue fallback, no UB)\n";
        std::cout << "  copy asString() = \"" << si2.asString()
                  << "\", moved-to asString() = \"" << si3.asString() << "\"\n";
    }

    std::cout << "\n[6.3.1] Card: broken invariant vs. disabled move\n";
    {
        CardGenerated c{"queen-of-hearts"};
        CardGenerated moved{std::move(c)};
        std::cout << "  moved-from CardGenerated::getValue() = \"" << c.getValue()
                  << "\" (invariant 'rank-of-suit' broken!)\n";
        try { c.print(); }
        catch (const std::exception& e) { std::cout << "  print() throws: " << e.what() << "\n"; }
        (void)moved;
    }
    {
        CardCopyOnly c{"queen-of-hearts"};
        CardCopyOnly copied{std::move(c)};   // moves fall back to COPY
        std::cout << "  CardCopyOnly with std::move: source keeps \"" << c.getValue()
                  << "\", copy is \"" << copied.getValue() << "\"\n";
    }

    std::cout << "\n[6.2.2] Tasks: generated move creates a non-destructible moved-from state\n";
    try {
        Tasks ts;
        ts.start(1); ts.start(2);
        Tasks other{std::move(ts)};   // moves array, copies numThreads=2
        (void)other;
    } catch (const std::exception& e) {
        std::cout << "  destructor threw: " << e.what()
                  << " -> fix join() with joinable(), implement moves, or disable moves\n";
    }

    std::cout << "\nAll calls completed successfully.\n";
    return 0;
}
