// Companion code for the Chapter 1 summary ("Deducing Types", Items 1-4).
//
// These are original, short examples written to illustrate the rules in
// Chapter 1. Every expected deduction is checked at COMPILE time with
// static_assert, so if this file builds, the deductions match the rules.
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -o deduction_examples deduction_examples.cpp
//   ./deduction_examples
//
// Show the deduced types as compiler errors (Item 4):
//   g++ -std=c++14 -DSHOW_TYPES -c deduction_examples.cpp   (expected to fail)

#include <cstddef>
#include <deque>
#include <initializer_list>
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

// A tiny "probe": calling a function that returns Probe<T> reveals the
// deduced T via decltype(call)::type, which we can check with static_assert.
template <typename T>
struct Probe { using type = T; };

// ---------------------------------------------------------------------------
// Item 1: template type deduction
// ---------------------------------------------------------------------------

// Case 1: ParamType is a reference (not a universal reference).
template <typename T> Probe<T> caseLvalueRef(T&) { return {}; }
template <typename T> Probe<T> caseRefToConst(const T&) { return {}; }

// Case 1 (pointer): ParamType is a pointer.
template <typename T> Probe<T> casePointer(T*) { return {}; }

// Case 2: universal reference, T&&.
template <typename T> Probe<T> caseUniversal(T&&) { return {}; }

// Case 3: by value. Top-level const/volatile and references are dropped.
template <typename T> Probe<T> caseByValue(T) { return {}; }

// Array argument passed to a by-value parameter decays to a pointer.
// Array argument passed to a reference parameter keeps its full type,
// so the element count N can be deduced. Usable in constant expressions.
template <typename T, std::size_t N>
constexpr std::size_t countOf(const T (&)[N]) noexcept { return N; }

void someFunc(int, double) {}

// ---------------------------------------------------------------------------
// Item 2: auto type deduction (same rules as template deduction)
// ---------------------------------------------------------------------------

// Item 2 also covers the braced-initializer special case. A braced
// initializer makes auto deduce std::initializer_list<T>.
template <typename T> Probe<T> probeInitList(std::initializer_list<T>) { return {}; }

// ---------------------------------------------------------------------------
// Item 3: decltype
// ---------------------------------------------------------------------------

struct Widget {};
bool f(const Widget&) { return true; }

// decltype reports the declared type of a name...
const int ci = 0;
static_assert(std::is_same<decltype(ci), const int>::value,
              "decltype(name) is the declared type");

// ...but parentheses turn the name into an lvalue expression.
// For lvalue expressions other than names, decltype reports T&.
static_assert(std::is_same<decltype((ci)), const int&>::value,
              "decltype((name)) is an lvalue reference");

// C++14: decltype(auto) return type. Forwarding keeps references intact.
// (Item 3 explains why the return type must come from decltype, not auto.)
template <typename Container, typename Index>
decltype(auto) authAndAccess(Container&& c, Index i) {
    // authenticateUser();   // omitted in this demo
    return std::forward<Container>(c)[i];
}

// ---------------------------------------------------------------------------
// Item 4: how to see deduced types (compile-time technique)
// ---------------------------------------------------------------------------

template <typename T>
class TD;   // declared, never defined: instantiating it produces an error

#ifdef SHOW_TYPES
void showTypes() {
    const int theAnswer = 42;
    auto x = theAnswer;
    auto y = &theAnswer;
    TD<decltype(x)> xType;   // error message reveals: TD<int>
    TD<decltype(y)> yType;   // error message reveals: TD<const int*>
}
#endif

// ---------------------------------------------------------------------------
// main: every check below is also a compile-time check.
// ---------------------------------------------------------------------------
int main() {
    std::cout << "Item 1: template type deduction\n";

    int x = 27;
    const int cx = x;
    const int& rx = x;
    const int* px = &x;
    const char name[] = "J. P. Briggs";          // type: const char[13]
    const char* const cptr = "Fun with pointers";

    // Case 1: T&
    static_assert(std::is_same<decltype(caseLvalueRef(x))::type, int>::value, "");
    static_assert(std::is_same<decltype(caseLvalueRef(cx))::type, const int>::value, "");
    static_assert(std::is_same<decltype(caseLvalueRef(rx))::type, const int>::value, "");
    // Arrays keep their full type when the parameter is a reference.
    static_assert(std::is_same<decltype(caseLvalueRef(name))::type, const char[13]>::value, "");
    std::cout << "  case 1 (T&):        ok\n";

    // Case 1: const T&
    static_assert(std::is_same<decltype(caseRefToConst(x))::type, int>::value, "");
    static_assert(std::is_same<decltype(caseRefToConst(rx))::type, int>::value, "");
    std::cout << "  case 1 (const T&):  ok\n";

    // Pointer parameter
    static_assert(std::is_same<decltype(casePointer(&x))::type, int>::value, "");
    static_assert(std::is_same<decltype(casePointer(px))::type, const int>::value, "");
    std::cout << "  pointer (T*):       ok\n";

    // Case 2: universal reference, T&&
    static_assert(std::is_same<decltype(caseUniversal(x))::type, int&>::value, "");   // lvalue -> T = int&
    static_assert(std::is_same<decltype(caseUniversal(cx))::type, const int&>::value, "");
    static_assert(std::is_same<decltype(caseUniversal(27))::type, int>::value, "");   // rvalue -> T = int
    std::cout << "  case 2 (T&&):       ok\n";

    // Case 3: by value
    static_assert(std::is_same<decltype(caseByValue(x))::type, int>::value, "");
    static_assert(std::is_same<decltype(caseByValue(cx))::type, int>::value, "");     // const dropped
    static_assert(std::is_same<decltype(caseByValue(rx))::type, int>::value, "");     // reference dropped
    static_assert(std::is_same<decltype(caseByValue(cptr))::type, const char*>::value, "");
    // Array decays to pointer when passed by value.
    static_assert(std::is_same<decltype(caseByValue(name))::type, const char*>::value, "");
    static_assert(countOf(name) == 13, "array size deduced through a reference");
    int buckets[countOf(name) - 10];          // compile-time size: 3 elements
    static_assert(sizeof(buckets) / sizeof(int) == 3, "");
    // Function decays to function pointer.
    static_assert(std::is_same<decltype(caseByValue(someFunc))::type, void (*)(int, double)>::value, "");
    // ...but by reference, a function keeps its function type.
    static_assert(std::is_same<decltype(caseLvalueRef(someFunc))::type, void(int, double)>::value, "");
    std::cout << "  case 3 (T):         ok\n";

    std::cout << "\nItem 2: auto type deduction\n";
    auto a1 = 27;              // int
    auto a2(27);               // int
    auto a3 = {27};            // std::initializer_list<int>
    auto a4 = {1, 2, 3};       // std::initializer_list<int>
    static_assert(std::is_same<decltype(a1), int>::value, "");
    static_assert(std::is_same<decltype(a2), int>::value, "");
    static_assert(std::is_same<decltype(a3), std::initializer_list<int>>::value, "");
    static_assert(std::is_same<decltype(a4), std::initializer_list<int>>::value, "");
    static_assert(std::is_same<decltype(probeInitList({1, 2, 3}))::type, int>::value, "");
    // auto is a template deduction: these match the rules above.
    const auto& arr2 = name;   // const char (&)[13]
    static_assert(std::is_same<decltype(arr2), const char (&)[13]>::value, "");
    auto arr1 = name;          // const char*
    static_assert(std::is_same<decltype(arr1), const char*>::value, "");
    auto&& uref1 = x;          // int&
    auto&& uref3 = 27;         // int&&
    static_assert(std::is_same<decltype(uref1), int&>::value, "");
    static_assert(std::is_same<decltype(uref3), int&&>::value, "");
    std::cout << "  auto variables:     ok\n";

    std::cout << "\nItem 3: decltype\n";
    std::deque<int> d(10, 0);
    authAndAccess(d, 5) = 10;                     // works: returns int&
    std::cout << "  authAndAccess(d, 5) = 10 -> d[5] == " << d[5] << "\n";

    auto s = authAndAccess(std::deque<std::string>{"alpha", "beta"}, 1); // copy of rvalue element
    std::cout << "  authAndAccess(temp, 1) -> \"" << s << "\"\n";

    static_assert(std::is_same<decltype(authAndAccess(d, 0)), int&>::value, "");
    static_assert(std::is_same<decltype(f(Widget{})), bool>::value, "");

    std::cout << "\nAll Chapter 1 checks passed.\n";
    return 0;
}
