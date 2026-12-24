// Chapter 11 live demo: Perfect Passing with auto&&
// Compile: g++ -std=c++20 -O0 demo_ch11.cpp -o demo_ch11
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

static void process(const std::string&) { std::cout << "    process(const std::string&)\n"; }
static void process(std::string&)       { std::cout << "    process(std::string&)\n"; }
static void process(std::string&&)      { std::cout << "    process(std::string&&)\n"; }

static const std::string& computeConstLRef(const std::string& str) { return str; }
static std::string& computeLRef(std::string& str) { return str; }
static std::string&& computeRRef(std::string&& str) { return std::move(str); }
static std::string computeValue(const std::string& str) { return str; }
static const std::string computeConstValue(const std::string& str) { return str; }
static const std::string&& computeConstRRef(const std::string&& str) { return std::move(str); }

/* ---- 11.2.1: auto&& type deduction ---- */
static std::string gRet{"global"};
static std::string retByValue() { return gRet; }
static std::string& retByRef() { return gRet; }
static std::string&& retByRefRef() { return std::move(gRet); }
static const std::string& retByConstRef() { return gRet; }
static const std::string&& retByConstRefRef() { return std::move(gRet); }
static std::string someFunc(int) { return gRet; }

template <typename T>
static const char* describe()
{
    if constexpr (std::is_lvalue_reference_v<T>)
        return std::is_const_v<std::remove_reference_t<T>> ? "const std::string&" : "std::string&";
    else if constexpr (std::is_rvalue_reference_v<T>)
        return std::is_const_v<std::remove_reference_t<T>> ? "const std::string&&" : "std::string&&";
    else
        return "std::string";
}

/* ---- 11.3.2: range-for with proxy element type (vector<bool>) ---- */
template <typename Coll, typename T>
static void assignAutoRef(Coll& coll, const T& value)
{
    for (auto&& elem : coll) {   // universal ref binds to vector<bool>::reference proxy
        elem = value;
    }
}

/* ---- 11.4: perfect forwarding in generic lambdas ---- */
static void foo(const std::string&) { std::cout << "      foo(const std::string&)\n"; }
static void foo(std::string&)       { std::cout << "      foo(std::string&)\n"; }
static void foo(std::string&&)      { std::cout << "      foo(std::string&&)\n"; }

static auto callFooLambda = [](auto&& arg) {
    foo(std::forward<decltype(arg)>(arg));
};
static auto callFooVariadic = [](auto&&... args) {
    (foo(std::forward<decltype(args)>(args)), ...);
};

/* ---- 11.5: C++20 abbreviated function template with auto&& ---- */
template <typename T>
static void callFooFunc(T&& val)
{
    foo(std::forward<T>(val));
}
static void callFooAuto(auto&& val)   // C++20: equivalent function template
{
    foo(std::forward<decltype(val)>(val));
}

int main()
{
    std::cout << "=== Chapter 11 live demo: Perfect Passing with auto&& ===\n\n";

    std::cout << "[11.1] Direct passing of return values preserves type and value category:\n";
    std::cout << " process(computeConstLRef(\"tmp\")):";
    process(computeConstLRef("tmp"));
    std::string str{"lvalue"};
    std::cout << " process(computeLRef(str)):";
    process(computeLRef(str));
    std::cout << " process(computeRRef(\"tmp\")):";
    process(computeRRef("tmp"));
    std::cout << " process(computeRRef(std::move(str))):";
    process(computeRRef(std::move(str)));
    std::cout << " process(computeValue(\"tmp\")):";
    process(computeValue("tmp"));
    std::cout << " process(computeConstValue(\"tmp\")):  ";
    process(computeConstValue("tmp"));
    std::cout << " process(computeConstRRef(\"tmp\")):  ";
    process(computeConstRRef("tmp"));
    std::cout << "  -> never return a by-value result or non-const && as const (disables moves)\n";

    std::cout << "\n[11.2.1] Deduced types of auto&& references:\n";
    std::string s{"hello"};
    auto&& r1{s};                        std::cout << "  auto&& r1{s}:                     " << describe<decltype(r1)>() << '\n';
    auto&& r2{std::move(s)};             std::cout << "  auto&& r2{std::move(s)}:          " << describe<decltype(r2)>() << '\n';
    auto&& r3{retByValue()};             std::cout << "  auto&& r3{retByValue()}:          " << describe<decltype(r3)>() << '\n';
    auto&& r4{retByRef()};               std::cout << "  auto&& r4{retByRef()}:            " << describe<decltype(r4)>() << '\n';
    auto&& r5{retByRefRef()};            std::cout << "  auto&& r5{retByRefRef()}:         " << describe<decltype(r5)>() << '\n';
    auto&& r6{retByConstRef()};          std::cout << "  auto&& r6{retByConstRef()}:       " << describe<decltype(r6)>() << '\n';
    auto&& r7{retByConstRefRef()};       std::cout << "  auto&& r7{retByConstRefRef()}:    " << describe<decltype(r7)>() << '\n';
    auto&& r8{"hello"};                  std::cout << "  auto&& r8{\"hello\"}:              const char (&)[6]\n";
    auto&& r9{someFunc};                 std::cout << "  auto&& r9{someFunc}:              std::string (&)(int) (function -> lvalue)\n";
    (void)r1; (void)r2; (void)r3; (void)r4; (void)r5; (void)r6; (void)r7; (void)r8; (void)r9;

    std::cout << "\n[11.2.2] Delayed perfect passing via std::forward<decltype(ret)>:\n";
    auto&& delayedLRef = computeLRef(str);
    std::cout << " delayed lvalue ref ->";       process(std::forward<decltype(delayedLRef)>(delayedLRef));
    auto&& delayedValue = computeValue("tmp");
    std::cout << " delayed returned value ->";   process(std::forward<decltype(delayedValue)>(delayedValue));
    auto&& delayedRRef = computeRRef(std::move(s));
    std::cout << " delayed rvalue ref ->";       process(std::forward<decltype(delayedRRef)>(delayedRRef));

    std::cout << "\n[11.3] Range-based for expands to auto&& range + begin/end:\n";
    std::vector<int> coll{0, 8, 15};
    auto&& range = coll;            // non-forwarding universal reference
    auto pos = range.begin(), end = range.end();
    std::cout << "  non-const lvalue range: ";
    for (; pos != end; ++pos) { *pos *= 2; std::cout << *pos << ' '; }
    std::cout << '\n';

    std::cout << "  vector<bool> proxy elements (for (auto&& elem : coll)):\n";
    std::vector<bool> collB{false, true, false};
    assignAutoRef(collB, true);
    std::cout << "  after assign(collB, true): " << collB[0] << collB[1] << collB[2] << '\n';
    std::cout << "  for (auto& elem : collB) -> ERROR (see demo_ch11_errors.cpp)\n";

    std::cout << "\n[11.4] Generic lambda perfect forwarding [](auto&& arg):\n";
    std::string lval{"lvalue"};
    std::cout << " callFooLambda(lval):";           callFooLambda(lval);
    std::cout << " callFooLambda(std::move(lval)):"; callFooLambda(std::move(lval));
    std::cout << " callFooVariadic(lval, std::string{\"rvalue\"}):\n";
    callFooVariadic(lval, std::string{"rvalue"});
    std::cout << " [](const auto&& arg) rejects lvalues (see errors file)\n";

    std::cout << "\n[11.5] C++20 ordinary function with auto&&:\n";
    std::string s2{"abc"};
    std::cout << " callFooAuto(s2):";           callFooAuto(s2);
    std::cout << " callFooAuto(std::move(s2)):"; callFooAuto(std::move(s2));
    std::cout << " callFooFunc<std::string&>(s2):"; callFooFunc<std::string&>(s2);
    std::cout << " callFoo<std::string>(s2) -> ERROR (see errors file)\n";

    std::cout << "\nAll calls completed successfully.\n";
}
