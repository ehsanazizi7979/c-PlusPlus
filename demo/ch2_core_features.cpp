// ch2_core_features.cpp -- Chapter 2 (Sections 2.1-2.4) runnable examples.
// Josuttis, "C++ Move Semantics - The Complete Guide", Chapter 2.
// Build: g++ -std=c++11 -O2 -Wall -Wextra ch2_core_features.cpp -o ch2_core && ./ch2_core
#include <iostream>
#include <sstream>
#include <string>
#include <utility>  // std::move
#include <vector>

std::string returnStringByValue() { return "returned-by-value"; }
const std::string returnConstByValue() { return "const-return"; }  // §1.4.1 / §2.4.1

// --- 2.2 / 2.4: overload selection by reference kind -----------------------
void foo(const std::string& arg) { std::cout << "  foo(const string&)  arg=\"" << arg << "\"  (read-only)\n"; }
void foo(std::string&& arg)
{
    std::cout << "  foo(string&&)       arg=\"" << arg << "\"  (may steal/modify)\n";
    arg = "stolen-and-replaced";  // legal: caller promised value no longer needed
}
void fooConstRvalue(const std::string&& arg) { std::cout << "  foo(const string&&) arg=\"" << arg << "\"  (read-only rvalue)\n"; }

// --- 2.3.2: the book's generic swap, built on moves ------------------------
template <typename T>
void bookSwap(T& a, T& b)
{
    T tmp{std::move(a)};   // a: moved-from (valid)
    a = std::move(b);      // assign new value to moved-from a
    b = std::move(tmp);    // assign new value to moved-from b
}

int main()
{
    std::cout << "== 2.1 Rvalue references & lifetime extension ==\n";
    std::string s{"hello"};
    std::string&& r2{std::move(s)};              // OK: rvalue reference to s
    // std::string&& r1{s};                      // ERROR: named lvalue cannot bind to T&&
    std::string&& r3{returnStringByValue()};     // OK: lifetime of return value extended to r3
    std::cout << "  r2 (ref to s)      = \"" << r2 << "\"\n";
    std::cout << "  r3 (ref to return) = \"" << r3 << "\"  (temporary kept alive by r3)\n";
    // NOTE: r2/r3 are named objects; using them inside an expression treats them as lvalues.

    std::cout << "\n== 2.2 std::move() selects the rvalue overload; address unchanged ==\n";
    std::string t{"hello"};
    const std::string* addrBefore = &t;
    foo(t);                                      // named lvalue -> const T&
    std::cout << "  after foo(t):        t=\"" << t << "\"\n";
    foo(std::move(t));                           // marked -> T&& (may steal)
    std::cout << "  after foo(move(t)):  t=\"" << t << "\"  &t unchanged: "
              << (&t == addrBefore) << "  (std::move is only a cast)\n";
    foo(returnStringByValue());                  // temporary -> T&& preferred over const T&

    std::cout << "\n== 2.2.1/2.2.2 <utility> and the manual cast ==\n";
    std::string u{"cast-me"};
    foo(static_cast<std::string&&>(u));          // exactly what std::move(u) does
    // foo2 fallback (§2.2): with only a const T& overload, std::move(s) still calls it:
    //   void foo2(const std::string&);  foo2(std::move(s));  // OK, s keeps its value
    // foo3 (§2.2): foo3(std::string&) cannot accept std::move(s) at all (compile error).

    std::cout << "\n== 2.4.1 const rvalue references ==\n";
    const std::string cs{"data"};
    fooConstRvalue(std::move(cs));               // const object + std::move -> const T&&
    fooConstRvalue(returnConstByValue());        // const return value -> const T&&

    std::cout << "\n== 2.3 Moved-from objects: valid, but value unspecified ==\n";
    std::string m{"a fairly long moved-from candidate string"};
    std::string stolen{std::move(m)};            // move-construct stolen from m
    std::cout << "  stolen = \"" << stolen << "\"\n";
    std::cout << "  m after move: size=" << m.size() << " value=\"" << m
              << "\"  (valid; empty here, but do not rely on it)\n";
    std::cout << "  safe loop over m[0..size): \"";
    for (std::size_t i = 0; i < m.size(); ++i) std::cout << m[i];  // OK: bounded by size()
    std::cout << "\"\n";
    // std::cout << m[0];  // ERROR in the book's sense: potentially UB if m is empty (§2.3.1)
    m = "new value";                             // revive a moved-from object (§2.3.1)
    std::cout << "  after m = \"new value\": m=\"" << m << "\"\n";

    std::cout << "\n== 2.3.2 Reusing moved-from objects: getline loop (book example) ==\n";
    std::istringstream input{"line one\nline two\nline three\n"};
    std::vector<std::string> allRows;
    std::string row;
    while (std::getline(input, row)) {
        allRows.push_back(std::move(row));       // move row into the vector...
    }                                            // ...getline reuses moved-from row next line
    for (const auto& r : allRows) std::cout << "  row: " << r << "\n";

    std::cout << "\n== 2.3.2 Book swap<T> (sorting-style moves) ==\n";
    std::string a{"aaaaaaaaaaaaaaaaaaaa"}, b{"bb"};
    bookSwap(a, b);
    std::cout << "  after bookSwap: a=\"" << a << "\" b=\"" << b << "\"\n";

    std::cout << "\n== 2.3.3 Self-move assignment ==\n";
    std::string x{"self-move-me-please"};
    x = std::move(x);                            // valid but unspecified afterwards (§2.3.3)
    std::cout << "  after x = std::move(x): size=" << x.size() << " value=\"" << x
              << "\"  (valid state guaranteed, value is not)\n";
    x = "revived";
    std::cout << "  after x = \"revived\":    x=\"" << x << "\"\n";
}
