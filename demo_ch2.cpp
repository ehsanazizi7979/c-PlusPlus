// Live demo for Chapter 2 ("Core Features of Move Semantics")
// of Nicolai M. Josuttis, "C++ Move Semantics - The Complete Guide".
// Compile with: g++ -std=c++17 -O0 demo_ch2.cpp -o demo_ch2

#include <iostream>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

static std::string returnStringByValue()
{
    return std::string{"temporary"};
}

// ---- 2.1.2 / 2.2 : overloading on const T& vs T&& -----------------------
static void foo1(const std::string& lr)
{
    std::cout << "    -> foo1(const std::string&) [copy / read-only], value = \""
              << lr << "\"\n";
}

static void foo1(std::string&& rv)
{
    std::cout << "    -> foo1(std::string&&) [may steal], value = \"" << rv << "\"\n";
    rv.clear();  // leave the source in a valid (here: empty) state
}

// ---- 2.2 : const T& fallback -------------------------------------------
static void foo2(const std::string& lr)
{
    std::cout << "    -> foo2(const std::string&), value = \"" << lr << "\"\n";
}

// ---- 2.5 : pass by value vs. rvalue reference ---------------------------
struct Probe {
    std::string value;
    static int copies;
    static int moves;
    static int dtors;

    Probe(const char* s) : value(s) {}
    Probe(const Probe& o) : value(o.value) { ++copies; }
    Probe(Probe&& o) noexcept : value(std::move(o.value)) { ++moves; }
    ~Probe() { ++dtors; }
};
int Probe::copies = 0;
int Probe::moves = 0;
int Probe::dtors = 0;

static void fooByVal(Probe p) { (void)p; }       // creates a new parameter object
static void fooByRRef(Probe&& p) { (void)p; }    // no new object, may steal inside

// ---- 2.3.2 : generic swap using three moves -----------------------------
template <typename T>
static void swap3(T& a, T& b)
{
    T tmp{std::move(a)};
    a = std::move(b);
    b = std::move(tmp);
}

int main()
{
    std::cout << "=== Chapter 2 live demo: core features ===\n"
              << "g++ " << __VERSION__ << " (" << __cplusplus << ")\n\n";

    // 2.1.1 Rvalue references & lifetime extension
    std::cout << "[2.1.1] Rvalue references and lifetime extension\n";
    std::string&& r3{returnStringByValue()};
    std::cout << "  std::string&& r3{returnStringByValue()} -> \"" << r3 << "\"\n";

    // 2.1.2 / 2.2 Overload selection
    std::cout << "\n[2.1.2 + 2.2] Overload selection: foo1(const std::string&) vs foo1(std::string&&)\n";
    std::string s{"hello"};
    const std::string cs{"const hello"};

    std::cout << "  foo1(s):\n";                  foo1(s);
    std::cout << "  foo1(cs):\n";                 foo1(cs);
    std::cout << "  foo1(std::move(s)):\n";       foo1(std::move(s));
    std::cout << "  s after std::move: valid, size() = " << s.size()
              << " (value is unspecified here: \"" << s << "\")\n";
    std::cout << "  foo1(std::move(cs)):\n";      foo1(std::move(cs));
    std::cout << "  foo1(returnStringByValue()):\n"; foo1(returnStringByValue());

    // 2.2.2 std::move() is a static_cast to an rvalue reference
    std::cout << "\n[2.2.2] std::move(obj) == static_cast<decltype(obj)&&>(obj)\n";
    std::string t{"cast test"};
    std::cout << "  foo1(std::move(t)):\n";       foo1(std::move(t));
    std::string u{"cast test"};
    std::cout << "  foo1(static_cast<std::string&&>(u)):\n";
    foo1(static_cast<std::string&&>(u));

    // 2.2 Fallback to const T&
    std::cout << "\n[2.2] Copy as fallback: foo2(const std::string&) only\n";
    std::string v{"still mine"};
    foo2(std::move(v));
    std::cout << "  v kept its value: \"" << v << "\"\n";

    // 2.3.1 Valid but unspecified state: safe and unsafe operations
    std::cout << "\n[2.3.1] Moved-from object: valid but unspecified\n";
    std::string m{"hello"};
    foo1(std::move(m));
    std::cout << "  OK: m.size() = " << m.size() << "\n";
    std::cout << "  OK: print m = \"" << m << "\"\n";
    for (std::size_t i = 0; i < m.size(); ++i) std::cout << m[i];
    std::cout << "  <- OK: iterate up to m.size()\n";
    // m[0] / m.front() would be potentially undefined without checking size first.
    m = "new value";
    std::cout << "  OK: reassigned m = \"" << m << "\"\n";

    // 2.3.2 Reusing moved-from objects
    std::cout << "\n[2.3.2] Reusing moved-from objects\n";
    std::istringstream myStream{"first line\nsecond line\nthird line\n"};
    std::vector<std::string> allRows;
    std::string row;
    while (std::getline(myStream, row)) {
        allRows.push_back(std::move(row));
    }
    std::cout << "  getline + std::move(row) collected " << allRows.size() << " lines:";
    for (const auto& line : allRows) std::cout << " \"" << line << "\"";
    std::cout << "\n";

    std::string p{"alpha"}, q{"beta"};
    swap3(p, q);
    std::cout << "  swap3(p, q) using three moves: p = \"" << p
              << "\", q = \"" << q << "\"\n";

    // 2.3.3 Self-move assignment
    std::cout << "\n[2.3.3] Self-move assignment\n";
    std::string x{"self"};
    x = std::move(x);
    std::cout << "  after x = std::move(x): valid, size() = " << x.size()
              << ", print = \"" << x << "\" (value unspecified)\n";

    // 2.5 Passing by value vs. rvalue reference
    std::cout << "\n[2.5] Pass by value vs. pass by rvalue reference\n";
    Probe::copies = Probe::moves = Probe::dtors = 0;
    Probe a{"hello"}, b{"hello"};
    fooByVal(a);
    std::cout << "  fooByVal(a):            copies=" << Probe::copies
              << ", moves=" << Probe::moves << " (a copy is constructed)\n";
    Probe::copies = Probe::moves = Probe::dtors = 0;
    fooByVal(std::move(b));
    std::cout << "  fooByVal(std::move(b)): copies=" << Probe::copies
              << ", moves=" << Probe::moves << " (parameter is move-constructed)\n";
    Probe::copies = Probe::moves = Probe::dtors = 0;
    Probe c{"hello"};
    fooByRRef(std::move(c));
    std::cout << "  fooByRRef(std::move(c)): copies=" << Probe::copies
              << ", moves=" << Probe::moves
              << " (no new object; the function *might* move internally)\n";

    std::cout << "\nAll calls completed successfully.\n";
    return 0;
}
