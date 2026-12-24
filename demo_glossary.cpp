// Glossary (book pp. 233-236) live demo: verifying the book's key definitions in C++20
// Compile: g++ -std=c++20 -O0 demo_glossary.cpp -o demo_glossary
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>

/* ---- Tracked: count copies/moves to observe RVO and NRVO ---- */
struct Tracked {
    inline static int ctors = 0, copies = 0, moves = 0;
    int value;
    explicit Tracked(int v) : value{v} { ++ctors; }
    Tracked(const Tracked& o) : value{o.value} { ++copies; }
    Tracked(Tracked&& o) noexcept : value{o.value} { ++moves; o.value = -1; }
    static void reset() { ctors = copies = moves = 0; }
    static void report(const char* label) {
        std::cout << "  " << label << ": ctors=" << ctors
                  << ", copies=" << copies << ", moves=" << moves << '\n';
    }
};

/* RVO (prvalue created on the fly in the return statement) */
static Tracked makePrvalue() { return Tracked{1}; }
/* NRVO (named local returned by value) */
static Tracked makeNamed() { Tracked local{2}; return local; }
/* Neither: returning std::move(local) forces a move */
static Tracked makeMoved() { Tracked local{3}; return std::move(local); }

/* ---- Forwarding reference (T&& with deducible T) ---- */
template <typename T>
static const char* categoryOf(T&&) {
    if constexpr (std::is_lvalue_reference_v<T>) return "lvalue (T = U&)";
    else if constexpr (std::is_const_v<std::remove_reference_t<T>>) return "const rvalue (T = const U)";
    else return "rvalue (T = U)";
}

/* ---- Variadic template ---- */
template <typename... Args>
static constexpr int countArgs(Args&&...) { return sizeof...(Args); }

/* ---- Full specialization (no template parameters remain) ---- */
template <typename T> struct Tag { static constexpr const char* name = "primary"; };
template <> struct Tag<int> { static constexpr const char* name = "int specialization"; };

/* ---- Incomplete type: declared but not defined ---- */
struct Incomplete;
static void usePtr(Incomplete* p) { (void)p; }

int main()
{
    std::cout << "=== Glossary (book pp. 233-236): definitions verified in C++20 ===\n\n";

    std::cout << "[value category / glvalue / lvalue / xvalue / prvalue / rvalue]\n";
    int v = 42;
    std::cout << "  decltype(v)          = " << (std::is_same_v<decltype(v), int> ? "int (lvalue expression, declared type)" : "?") << '\n';
    std::cout << "  decltype((v))        = " << (std::is_same_v<decltype((v)), int&> ? "int& (lvalue)" : "?") << '\n';
    std::cout << "  decltype(std::move(v))= " << (std::is_same_v<decltype(std::move(v)), int&&> ? "int&& (xvalue)" : "?") << '\n';
    std::cout << "  decltype(42)         = " << (std::is_same_v<decltype(42), int> ? "int (prvalue)" : "?") << '\n';
    std::cout << "  std::is_rvalue_reference_v<decltype(std::move(v))> = "
              << std::boolalpha << std::is_rvalue_reference_v<decltype(std::move(v))> << '\n';

    std::cout << "\n[forwarding reference / universal reference]\n";
    std::string s{"hello"};
    const std::string cs{"hello"};
    std::cout << "  categoryOf(s)         -> " << categoryOf(s) << '\n';
    std::cout << "  categoryOf(cs)        -> " << categoryOf(cs) << '\n';
    std::cout << "  categoryOf(std::move(s)) -> " << categoryOf(std::move(s)) << '\n';
    std::cout << "  categoryOf(std::move(cs))-> " << categoryOf(std::move(cs)) << '\n';
    std::cout << "  categoryOf(\"literal\")   -> " << categoryOf("literal") << '\n';

    std::cout << "\n[RVO / NRVO / named return value optimization]\n";
    Tracked::reset(); auto a = makePrvalue();
    Tracked::report("return Tracked{1} (RVO, mandatory since C++17)");
    Tracked::reset(); auto b = makeNamed();
    Tracked::report("return local; (NRVO, optional)");
    Tracked::reset(); auto c = makeMoved();
    Tracked::report("return std::move(local); (blocks NRVO)");
    std::cout << "  values: a=" << a.value << ", b=" << b.value << ", c=" << c.value << '\n';

    std::cout << "\n[small/short string optimization (SSO)]\n";
    std::string empty, shortStr{"short"}, longStr{"a string with an extraordinarily long value"};
    std::cout << "  empty capacity=" << empty.capacity()
              << ", short capacity=" << shortStr.capacity()
              << ", long capacity=" << longStr.capacity() << '\n';
    const auto* objBegin = reinterpret_cast<const char*>(&shortStr);
    const auto* buf = shortStr.data();
    bool inlineSSO = (buf >= objBegin && buf < objBegin + sizeof(shortStr));
    std::cout << "  shortStr.data() inside &shortStr (inline SSO buffer): "
              << std::boolalpha << inlineSSO << '\n';

    std::cout << "\n[variadic template / full specialization / incomplete type]\n";
    std::cout << "  countArgs(1, \"two\", 3.0) = " << countArgs(1, "two", 3.0) << '\n';
    std::cout << "  Tag<double>::name = " << Tag<double>::name
              << ", Tag<int>::name = " << Tag<int>::name << '\n';
    Incomplete* ip = nullptr;
    usePtr(ip);
    std::cout << "  pointer to incomplete type used safely (sizeof would fail)\n";

    std::cout << "\nAll calls completed successfully.\n";
}
