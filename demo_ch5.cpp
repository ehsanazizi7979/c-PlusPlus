// Live demo for Chapter 5 ("Overloading on Reference Qualifiers")
// of Nicolai M. Josuttis, "C++ Move Semantics - The Complete Guide".
// Compile with: g++ -std=c++17 -O0 demo_ch5.cpp -o demo_ch5

#include <iostream>
#include <string>
#include <utility>
#include <vector>

// ---------------------------------------------------------------------
// 5.2 : all four reference qualifiers (basics/refqual.cpp)
// ---------------------------------------------------------------------
class C {
public:
    void foo() const&  { std::cout << "    -> foo() const&\n"; }
    void foo() &&      { std::cout << "    -> foo() &&\n"; }
    void foo() &       { std::cout << "    -> foo() &\n"; }
    void foo() const&& { std::cout << "    -> foo() const&&\n"; }
};

static C returnCByValue() { return C{}; }

// ---------------------------------------------------------------------
// 5.1.3 : instrumented string + getter overloaded on && and const&
// ---------------------------------------------------------------------
static long g_copies = 0, g_moves = 0, g_allocs = 0;
struct Stats { long copies, moves, allocs; };
static void reset() { g_copies = g_moves = g_allocs = 0; }
static Stats snap() { Stats s = {g_copies, g_moves, g_allocs}; return s; }
static void delta(const char* label, Stats a, Stats b)
{
    std::cout << "    " << label << ": copies=" << (b.copies - a.copies)
              << ", moves=" << (b.moves - a.moves)
              << ", allocations=" << (b.allocs - a.allocs) << "\n";
}

class TrackedStr {
    std::string s;   // long string to avoid SSO
public:
    explicit TrackedStr(const char* v) : s(v) { ++g_allocs; }
    TrackedStr(const TrackedStr& o) : s(o.s) { ++g_allocs; ++g_copies; }
    TrackedStr(TrackedStr&& o) noexcept : s(std::move(o.s)) { ++g_moves; }
    TrackedStr& operator=(const TrackedStr& o) { s = o.s; ++g_copies; return *this; }
    TrackedStr& operator=(TrackedStr&& o) noexcept { s = std::move(o.s); ++g_moves; return *this; }
    const std::string& str() const { return s; }
};

class Person {
    TrackedStr name;
public:
    explicit Person(const char* n) : name{n} {}
    // Fast & safe getter pair (book p. 81)
    TrackedStr getName() && {
        return std::move(name);          // move out a member (NOT a local object)
    }
    const TrackedStr& getName() const& {
        return name;                     // just give access
    }
};

static Person returnPersonByValue()
{
    return Person{"Ben (a name long enough to avoid SSO)"};
}

// ---------------------------------------------------------------------
// 5.3.1 : &-qualified assignment operators
// ---------------------------------------------------------------------
class MyType {
    int v;
public:
    explicit MyType(int x = 0) : v(x) {}
    MyType(const MyType&) = default;
    MyType(MyType&&) = default;
    MyType& operator=(const MyType&) & = default;  // lvalues only
    MyType& operator=(MyType&&) & = default;       // lvalues only
    int value() const { return v; }
};

int main()
{
    std::cout << "=== Chapter 5 live demo: overloading on reference qualifiers ===\n";

    std::cout << "\n[5.2] All four reference qualifiers (basics/refqual.cpp)\n";
    C x;
    std::cout << "  x.foo():\n";              x.foo();
    std::cout << "  C{}.foo():\n";            C{}.foo();
    std::cout << "  std::move(x).foo():\n";   std::move(x).foo();
    const C cx;
    std::cout << "  cx.foo():\n";             cx.foo();
    std::cout << "  std::move(cx).foo():\n";  std::move(cx).foo();
    std::cout << "  returnCByValue().foo():\n"; returnCByValue().foo();

    std::cout << "\n[5.1.3] Getter pair: getName() const& vs getName() &&\n";
    {
        Person p{"Ben (a name long enough to avoid SSO)"};
        reset(); Stats a = snap();
        std::cout << "  p.getName().str().size() = " << p.getName().str().size() << "\n";
        delta("p.getName() [const& -> reference]", a, snap());

        reset(); a = snap();
        std::cout << "  returnPersonByValue().getName().str().size() = "
                  << returnPersonByValue().getName().str().size() << "\n";
        delta("temporary.getName() [&& -> stolen value]", a, snap());

        const Person cp{"Const Ben (a name long enough to avoid SSO)"};
        reset(); a = snap();
        std::cout << "  std::move(cp).getName().str().size() = "
                  << std::move(cp).getName().str().size() << "\n";
        delta("std::move(const Person).getName() [const& fallback]", a, snap());
    }

    std::cout << "\n[5.1.3] std::move(p) when calling a member function\n";
    {
        std::vector<TrackedStr> coll;
        Person p{"Ben (a name long enough to avoid SSO)"};
        reset(); Stats a = snap();
        coll.push_back(p.getName());                 // const& -> copy into vector
        delta("coll.push_back(p.getName())", a, snap());
        reset(); a = snap();
        coll.push_back(std::move(p).getName());      // && -> steal, then move into vector
        delta("coll.push_back(std::move(p).getName())", a, snap());
        std::cout << "  after std::move(p).getName(), p is valid but unspecified: "
                  << "size=" << p.getName().str().size() << "\n";
    }

    std::cout << "\n[5.1.3] Range-based for on a temporary: safe with && getter\n";
    {
        std::size_t spaces = 0;
        for (char c : returnPersonByValue().getName().str()) {
            if (c == ' ') ++spaces;
        }
        std::cout << "  iterated safely over moved-out name; spaces=" << spaces << "\n";
    }

    std::cout << "\n[5.3.1] &-qualified assignment operators\n";
    {
        MyType a{1}, b{2};
        a = b;                  // OK: lvalue on the left
        a = MyType{3};          // OK: lvalue on the left
        std::cout << "  assignments to lvalue a succeeded, a.value() = " << a.value() << "\n";
        // MyType{} = a;        // ERROR: cannot assign to a temporary (see demo_ch5_errors.cpp)
    }

    std::cout << "\nAll calls completed successfully.\n";
    return 0;
}
