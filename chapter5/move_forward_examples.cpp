// Companion code for the Chapter 5 summary (Items 23-30).
//
// Original, short examples that illustrate move semantics, perfect forwarding,
// and reference collapsing. Expected results are checked with static_assert
// (compile time) and with run-time checks. If the program prints
// "All Chapter 5 checks passed.", every check held.
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -pedantic -o move_forward_examples move_forward_examples.cpp
//   ./move_forward_examples

#include <cstddef>
#include <iostream>
#include <initializer_list>
#include <map>
#include <set>
#include <string>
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

// Probe: a function returning Probe<T> reveals the deduced T.
template <typename T>
struct Probe { using type = T; };

// Counts copies and moves, so tests can tell which operation ran.
struct Tracer {
    static int copies;
    static int moves;
    int v;
    explicit Tracer(int x) : v(x) {}
    Tracer(const Tracer& o) : v(o.v) { ++copies; }
    Tracer(Tracer&& o) noexcept : v(o.v) { ++moves; o.v = -1; }
    Tracer& operator=(const Tracer& o) { ++copies; v = o.v; return *this; }
    Tracer& operator=(Tracer&& o) noexcept { ++moves; v = o.v; o.v = -1; return *this; }
};
int Tracer::copies = 0;
int Tracer::moves = 0;

// ---------------------------------------------------------------------------
// Item 23: std::move and std::forward only cast
// ---------------------------------------------------------------------------
template <typename T>
constexpr std::remove_reference_t<T>&& myMove(T&& t) noexcept {
    return static_cast<std::remove_reference_t<T>&&>(t);          // unconditional cast
}

template <typename T>
constexpr T&& myForward(std::remove_reference_t<T>& t) noexcept {   // lvalue argument
    return static_cast<T&&>(t);
}
template <typename T>
constexpr T&& myForward(std::remove_reference_t<T>&& t) noexcept {  // rvalue argument
    static_assert(!std::is_lvalue_reference<T>::value, "cannot forward an rvalue as an lvalue");
    return static_cast<T&&>(t);
}

// ---------------------------------------------------------------------------
// Item 24: universal references versus rvalue references
// ---------------------------------------------------------------------------
template <typename T> Probe<T> universal(T&& p) { (void)p; return {}; }   // universal reference
template <typename T> Probe<T> lvalueOnly(T& p) { (void)p; return {}; }   // lvalue reference
template <typename T> Probe<T> rvalueOfVector(std::vector<T>&& v) { (void)v; return {}; }  // not universal
template <typename T> Probe<T> constRvalue(const T&& v) { (void)v; return {}; }           // not universal

// ---------------------------------------------------------------------------
// Item 25: std::move on rvalue references, std::forward on universal references
// ---------------------------------------------------------------------------
class Message {
public:
    explicit Message(Tracer t) : payload_(std::move(t)) {}          // by value, then moved in
    Message(Message&& other) noexcept : payload_(std::move(other.payload_)) {}  // rvalue ref
    int value() const { return payload_.v; }
private:
    Tracer payload_;
};

// Universal reference: forward, so that an rvalue stays an rvalue.
template <typename T>
Message makeMessage(T&& arg) {
    return Message(std::forward<T>(arg));
}

// ---------------------------------------------------------------------------
// Item 26: overloading on universal references
// ---------------------------------------------------------------------------
std::multiset<std::string> loggedNames;
int plainOverloadCalls = 0;
int templateOverloadCalls = 0;

void logAndAdd(const std::string& name) {                 // overload 1
    ++plainOverloadCalls;
    loggedNames.emplace(name);
}
template <typename T>
void logAndAdd(T&& name) {                                // overload 2: universal reference
    ++templateOverloadCalls;
    loggedNames.emplace(std::forward<T>(name));
}

// A constructor that takes any argument, to show it can "hijack" copying.
class Tagged {
public:
    static int templateCtorCalls;
    static int copyCtorCalls;
    template <typename T>
    explicit Tagged(T&&) { ++templateCtorCalls; }          // perfect-forwarding style
    Tagged(const Tagged&) { ++copyCtorCalls; }
};
int Tagged::templateCtorCalls = 0;
int Tagged::copyCtorCalls = 0;

// ---------------------------------------------------------------------------
// Item 27: alternatives to overloading on universal references
// ---------------------------------------------------------------------------
std::multiset<std::string> namesByTag;
void addNameImpl(const std::string& n, std::false_type) { namesByTag.insert(n); }
void addNameImpl(int index, std::true_type) { namesByTag.insert("item" + std::to_string(index)); }
template <typename T>
void addName(T&& name) {                                   // tag dispatch on the argument type
    addNameImpl(std::forward<T>(name),
                std::is_integral<std::remove_reference_t<T>>());
}

// Distinct names: no overloading at all.
void logName(const std::string& n) { namesByTag.insert(n); }
void logIndex(int i) { namesByTag.insert("index" + std::to_string(i)); }

// ---------------------------------------------------------------------------
// Item 28: reference collapsing
// ---------------------------------------------------------------------------
using LRef = int&;
using RRef = int&&;
static_assert(std::is_same<LRef&, int&>::value, "& & collapses to &");
static_assert(std::is_same<LRef&&, int&>::value, "& && collapses to &");
static_assert(std::is_same<RRef&, int&>::value, "&& & collapses to &");
static_assert(std::is_same<RRef&&, int&&>::value, "&& && collapses to &&");

// ---------------------------------------------------------------------------
// Item 29: assume move operations are not present
// ---------------------------------------------------------------------------
struct CopyOnly {                 // declaring a copy constructor suppresses the move constructor
    static int copies;
    CopyOnly() {}
    CopyOnly(const CopyOnly&) { ++copies; }
};
int CopyOnly::copies = 0;

// ---------------------------------------------------------------------------
// Item 30: perfect forwarding failure cases, and the fixes
// ---------------------------------------------------------------------------
template <typename T>
Probe<T> forwardIt(T&& p) { (void)p; return {}; }

bool sawNull = false;
void takesPtr(int* p) { sawNull = (p == nullptr); }
template <typename T>
void forwardToPtr(T&& p) { takesPtr(std::forward<T>(p)); }

int process(int x) { return x * 2; }
int process(int x, int y) { return x + y; }
template <typename F>
int callWith(F&& f, int x) { return f(x); }

struct Limits {
    static const int kMax = 100;
};
const int Limits::kMax;          // definition needed when the address is taken

// ---------------------------------------------------------------------------
// main: run the checks
// ---------------------------------------------------------------------------
int main() {
    std::cout << "Item 23: std::move and std::forward only cast\n";
    int x = 5;
    static_assert(std::is_same<decltype(myMove(x)), int&&>::value, "move yields an rvalue");
    static_assert(std::is_same<decltype(myForward<int&>(x)), int&>::value, "forward keeps an lvalue");
    static_assert(std::is_same<decltype(myForward<int>(5)), int&&>::value, "forward keeps an rvalue");
    {
        Tracer::copies = Tracer::moves = 0;
        const Tracer ct(1);
        Tracer fromConst(std::move(ct));           // const rvalue: the copy constructor runs
        CHECK(Tracer::copies == 1 && Tracer::moves == 0);
        Tracer fromMove(myMove(fromConst));        // non-const rvalue: the move constructor runs
        CHECK(Tracer::moves == 1);
        CHECK(fromMove.v == 1);
    }
    std::cout << "  move on a const object copies; move on a non-const object moves: ok\n";

    std::cout << "Item 24: universal references\n";
    static_assert(std::is_same<decltype(universal(x))::type, int&>::value, "lvalue: T is int&");
    static_assert(std::is_same<decltype(universal(27))::type, int>::value, "rvalue: T is int");
    auto&& r1 = x;                                  // universal reference in a variable
    auto&& r2 = 27;
    static_assert(std::is_same<decltype(r1), int&>::value, "");
    static_assert(std::is_same<decltype(r2), int&&>::value, "");
    static_assert(std::is_same<decltype(rvalueOfVector(std::vector<int>{})), Probe<int>>::value, "");
    static_assert(std::is_same<decltype(rvalueOfVector(std::vector<int>{}))::type, int>::value, "");
    // rvalueOfVector(vec) with an lvalue vector does not compile: not universal.
    const int cx = 3;
    static_assert(std::is_same<decltype(constRvalue(std::move(cx)))::type, int>::value, "");
    std::cout << "  lvalue and rvalue deductions differ; some forms are not universal: ok\n";

    std::cout << "Item 25: move rvalue references, forward universal references\n";
    {
        Tracer::copies = Tracer::moves = 0;
        Message fromRvalue = makeMessage(Tracer(7));   // forwarded rvalue: no copy
        CHECK(Tracer::copies == 0);
        CHECK(fromRvalue.value() == 7);
        Tracer named(8);
        Message fromLvalue = makeMessage(named);       // forwarded lvalue: one copy
        CHECK(Tracer::copies == 1);
        CHECK(fromLvalue.value() == 8);
        Message moved(std::move(fromLvalue));          // rvalue reference constructor
        CHECK(moved.value() == 8);
    }
    std::cout << "  rvalues stay rvalues through makeMessage: ok\n";

    std::cout << "Item 26: overloading on universal references\n";
    {
        std::string s = "alpha";
        const std::string cs = "beta";
        logAndAdd(s);                  // non-const lvalue: the template wins
        logAndAdd(cs);                 // const lvalue: the plain overload
        CHECK(templateOverloadCalls == 1 && plainOverloadCalls == 1);
        Tagged a(1);
        Tagged b(a);                   // non-const lvalue: template ctor, not the copy ctor
        CHECK(Tagged::templateCtorCalls == 2 && Tagged::copyCtorCalls == 0);
        const Tagged ca(2);
        Tagged c(ca);                  // const lvalue: the copy constructor
        CHECK(Tagged::copyCtorCalls == 1);
    }
    std::cout << "  non-const lvalues prefer the template; const lvalues do not: ok\n";

    std::cout << "Item 27: alternatives\n";
    addName(std::string("gamma"));     // tag dispatch: string overload
    addName(3);                        // tag dispatch: integer overload
    logName("delta");                  // distinct function names
    logIndex(9);
    CHECK(namesByTag.count("gamma") == 1 && namesByTag.count("item3") == 1);
    CHECK(namesByTag.count("delta") == 1 && namesByTag.count("index9") == 1);
    std::cout << "  tag dispatch and distinct names: ok\n";

    std::cout << "Item 28: reference collapsing\n";
    {
        int y = 1;
        int& r = y;
        auto&& viaTemplate = r;        // T is int& here, so the parameter collapses to int&
        static_assert(std::is_same<decltype(viaTemplate), int&>::value, "");
        CHECK(viaTemplate == 1);
    }
    std::cout << "  & and && combine as the rules say: ok\n";

    std::cout << "Item 29: assume move operations are not present\n";
    {
        CopyOnly::copies = 0;
        std::vector<CopyOnly> v;
        v.push_back(CopyOnly());       // a temporary, but no move constructor: copies
        CHECK(CopyOnly::copies == 1);
    }
    std::cout << "  a copy-only class is copied even when pushed as a temporary: ok\n";

    std::cout << "Item 30: perfect forwarding failure cases\n";
    {
        // forwardIt({1, 2, 3});          // fails: a braced list has no type to deduce
        auto list = {1, 2, 3};            // the fix: give the list a type first
        static_assert(std::is_same<decltype(list), std::initializer_list<int>>::value, "");
        forwardIt(list);                  // forwards an lvalue initializer_list
        // forwardToPtr(0);               // fails: 0 deduces int, not a pointer
        forwardToPtr(nullptr);            // the fix: nullptr deduces std::nullptr_t
        CHECK(sawNull);
        // callWith(process, 4);          // fails: an overloaded name has no single type
        int (*fp)(int) = process;         // the fix: pick the overload
        CHECK(callWith(fp, 4) == 8);
        CHECK(callWith(static_cast<int (*)(int)>(process), 5) == 10);
        CHECK(Limits::kMax == 100);       // static const member with a definition: forwards fine
        // Bit-fields cannot bind to references: copy the value first.
        struct Flags { unsigned mode : 3; } flags{5};
        unsigned mode = flags.mode;
        forwardIt(mode);
    }
    std::cout << "  braced lists, 0, overloaded names, and bit-fields need a fix: ok\n";

    std::cout << "\nAll Chapter 5 checks passed.\n";
    return 0;
}
