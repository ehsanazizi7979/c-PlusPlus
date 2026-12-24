// Chapter 8 live demo: Value Categories
// Compile: g++ -std=c++17 -O0 demo_ch8.cpp -o demo_ch8
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

/* ---- 8.1/8.6: classify the value category of an expression ---- */
template <typename T>
static const char* cat()
{
    if constexpr (std::is_lvalue_reference_v<T>) return "lvalue";
    else if constexpr (std::is_rvalue_reference_v<T>) return "xvalue";
    else return "prvalue";
}
#define SHOW(expr) \
    std::cout << "  " << #expr << " -> " << cat<decltype((expr))>() << '\n'

/* ---- 8.1.3: C++17 guaranteed copy elision ---- */
class Immobile {
public:
    Immobile() = default;
    Immobile(const Immobile&) = delete;
    Immobile(Immobile&&) = delete;
};
static Immobile createImmobile() { return Immobile{}; }
static void takeImmobile(Immobile) { std::cout << "  takeImmobile(): received prvalue\n"; }

/* ---- 8.2.1: functions and function references are always lvalues ---- */
static void func(int) {}
static void (&fref1)(int) = func;
static void (&&fref2)(int) = func;

/* ---- 8.2.2: plain / reference / static members ---- */
struct S {
    static std::string stat;
    std::string plain{"a-long-string-to-avoid-SSO"};
    std::string& ref;
    explicit S(std::string& r) : ref{r} {}
};
std::string S::stat{"another-long-string-to-avoid-SSO"};

static std::pair<std::string, std::string&> makePair(std::string& r)
{
    return {std::string{"a-long-string-to-avoid-SSO"}, r};
}

/* ---- 8.3.1: Table 8.1 overload resolution ---- */
struct X {};
static void f(const X&) { std::cout << "  f(const X&)\n"; }
static void f(X&)       { std::cout << "  f(X&)\n"; }
static void f(X&&)      { std::cout << "  f(X&&)\n"; }
static void f(const X&&){ std::cout << "  f(const X&&)\n"; }

/* ---- 8.4/8.5: rvalue reference parameter & recursion ---- */
static void showDecltype(std::string&& str)
{
    std::cout << "  decltype(str)   == std::string&&: " << std::is_same_v<decltype(str), std::string&&> << '\n';
    std::cout << "  decltype((str)) == std::string& : " << std::is_same_v<decltype((str)), std::string&> << '\n';
}

static void rvFunc(std::string&& str, int depth = 0)
{
    if (depth == 0) std::cout << "  rvFunc(std::string&&) entered\n";
    if (depth < 3) {
        std::cout << "  depth " << depth << ": str is an lvalue -> std::move(str) recurses\n";
        rvFunc(std::move(str), depth + 1);
    }
}

int main()
{
    std::cout << "=== Chapter 8 live demo: Value Categories ===\n\n";

    std::cout << "[8.1.1] std::move on class type (fundamental type is in error cases):\n";
    std::string s{"initial"};
    std::move(s) = "hello";       // OK: xvalue of class type is assignable
    std::cout << "  std::move(s) = \"hello\" -> s = \"" << s << "\"\n";
    std::cout << "  &std::move(s) -> ERROR (see demo_ch8_errors.cpp)\n";

    std::cout << "\n[8.1.2] Value categories of basic expressions (decltype((expr))):\n";
    X v;
    const X c;
    SHOW(v);
    SHOW(c);
    SHOW(X{});
    SHOW(42);
    SHOW("hello");
    SHOW(std::move(v));
    SHOW(std::move(c));

    std::cout << "\n[8.1.3] C++17 guaranteed copy elision (Immobile = non-copyable, non-movable):\n";
    auto n = createImmobile();
    (void)n;
    std::cout << "  auto n = createImmobile(); -> OK since C++17\n";
    takeImmobile(createImmobile());
    const X& r{X{}};   // temporary materialization: prvalue X{} -> xvalue
    std::cout << "  materialization (const X& r{X{}}): r is " << cat<decltype((r))>() << '\n';

    std::cout << "\n[8.2.1] Value category of functions is always lvalue:\n";
    SHOW(func);
    SHOW(fref1);
    SHOW(fref2);
    SHOW(std::move(func));
    auto& ar = std::move(func);
    std::cout << "  auto& ar = std::move(func); -> OK (binds non-const lvalue ref to function)\n";
    (void)ar;

    std::cout << "\n[8.2.2] Data members: plain members of rvalues are xvalues, reference/static stay lvalues:\n";
    SHOW(makePair(s).first);
    SHOW(makePair(s).second);
    SHOW(std::move(makePair(s)).first);
    SHOW(std::move(makePair(s)).second);

    std::string& external = s;
    S obj{external};
    std::cout << "  std::move(obj).plain  -> " << cat<decltype((std::move(obj).plain))>() << '\n';
    std::cout << "  std::move(obj).ref    -> " << cat<decltype((std::move(obj).ref))>() << '\n';
    std::cout << "  std::move(obj).stat   -> " << cat<decltype((std::move(obj).stat))>() << '\n';
    std::cout << "  std::move(obj.plain)  -> " << cat<decltype((std::move(obj.plain)))>() << '\n';
    std::cout << "  std::move(obj.ref)    -> " << cat<decltype((std::move(obj.ref)))>() << '\n';
    std::cout << "  std::move(obj.stat)   -> " << cat<decltype((std::move(obj.stat)))>() << '\n';

    std::cout << "\n[8.3.1] Table 8.1 — overload resolution for reference bindings:\n";
    std::cout << " f(v):";        f(v);
    std::cout << " f(c):";        f(c);
    std::cout << " f(X{}):";      f(X{});
    std::cout << " f(std::move(v)):";  f(std::move(v));
    std::cout << " f(std::move(c)):";  f(std::move(c));

    std::cout << "\n[8.4] Lvalue becoming rvalue through implicit conversion:\n";
    rvFunc("hello");   // "hello" is an lvalue array, implicitly converted to a temporary std::string
    std::cout << "  rvFunc(\"hello\") -> OK (string literal converted to std::string prvalue)\n";

    std::cout << "\n[8.5] Rvalue becoming lvalue — move semantics is NOT passed through:\n";
    rvFunc(std::move(s));

    std::cout << "\n[8.6] decltype(name) vs decltype((name)) for std::string&& str:\n";
    showDecltype(std::move(s));
    SHOW(s);
    SHOW(s + s);
    SHOW(s[0]);
    std::cout << "  decltype((s + s)) == std::string (prvalue): "
              << std::is_same_v<decltype((s + s)), std::string> << '\n';
    std::cout << "  decltype((s[0]))  == char& (lvalue):        "
              << std::is_same_v<decltype((s[0])), char&> << '\n';
    std::cout << "  decltype((s))     == std::string& (lvalue): "
              << std::is_same_v<decltype((s)), std::string&> << '\n';

    std::cout << "\nAll calls completed successfully.\n";
}
