// Chapter 10 live demo: Tricky Details of Perfect Forwarding
// Compile: g++ -std=c++20 -O0 demo_ch10.cpp -o demo_ch10
#include <concepts>
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

/* ---- 10.1.1: Universal reference used to forward CONSTNESS, not value category ---- */
static void iterate(std::string::iterator, std::string::iterator)
{
    std::cout << "    iterate: non-const range (may modify elements)\n";
}
static void iterate(std::string::const_iterator, std::string::const_iterator)
{
    std::cout << "    iterate: const range (read-only)\n";
}
template <typename T>
static void processConst(T&& coll)
{
    iterate(coll.begin(), coll.end());   // no std::forward<>()!
}

/* ---- 10.1.2: Type deduction & inspection of T inside T&& ---- */
template <typename T>
static void inspect(T&& arg)
{
    std::cout << "    T is " << (std::is_const_v<std::remove_reference_t<T>> ? "const " : "")
              << (std::is_lvalue_reference_v<T> ? "std::string&" : "std::string")
              << ", arg is " << (std::is_lvalue_reference_v<decltype(arg)> ? "lvalue ref" : "rvalue ref")
              << ", is_const_v<T>=" << std::is_const_v<T>
              << ", is_const_v<remove_reference_t<T>>=" << std::is_const_v<std::remove_reference_t<T>>
              << '\n';
    if constexpr (std::is_const_v<std::remove_reference_t<T>>)
        std::cout << "      -> const branch (compile-time)\n";
    else
        std::cout << "      -> non-const branch (compile-time)\n";
}

/* ---- 10.1.3: Constrained universal reference of a specific type ---- */
template <typename T>
    requires std::same_as<std::remove_cvref_t<T>, std::string>
static void processStringExact(T&& s) { std::cout << "    processStringExact: \"" << s << "\"\n"; }

template <typename T>
    requires std::convertible_to<T, std::string>
static void processStringConvertible(T&& s) { std::cout << "    processStringConvertible: \"" << std::string{s} << "\"\n"; }

/* ---- 10.2.1: member type of generic type -> ordinary rvalue reference ---- */
template <typename T>
static void insertMemberRRef(T& coll, typename T::value_type&& arg)
{
    coll.push_back(std::move(arg));
}

/* ---- 10.2.2: class template parameter -> ordinary rvalue reference ---- */
template <typename T>
class Coll {
    std::vector<T> values;
public:
    void insert(T&& val) { values.push_back(std::move(val)); }
    std::size_t size() const { return values.size(); }
};

/* ---- 10.2.3: full specialization of universal reference -> ordinary rvalue ref ---- */
template <typename CollT, typename T>
static void insertSpec(CollT& coll, T&& arg)
{
    std::cout << "    primary template (universal reference)\n";
    coll.push_back(arg);
}
template <>
void insertSpec(std::vector<std::string>& coll, std::string&& arg)
{
    std::cout << "    full specialization for std::string&& (ordinary rvalue ref)\n";
    coll.push_back(std::move(arg));
}

/* ---- 10.3: std::forward vs std::move, and reference collapsing ---- */
template <typename T>
static void f(T&& arg)
{
    std::cout << "    std::forward<T>(arg) is "
              << (std::is_lvalue_reference_v<T> ? "static_cast<T&&> -> lvalue (no move)"
                                                : "static_cast<T&&> -> xvalue (moves)")
              << '\n';
}

/* ---- 10.3.2: conflicting deduction & fixes ---- */
template <typename T>
static void insertFixed1(std::vector<std::remove_reference_t<T>>& vec, T&& elem)
{
    vec.push_back(std::forward<T>(elem));
    std::cout << "    insertFixed1: size=" << vec.size() << '\n';
}
template <typename T1, typename T2>
static void insertFixed2(std::vector<T1>& vec, T2&& elem)
{
    vec.push_back(std::forward<T2>(elem));
    std::cout << "    insertFixed2: size=" << vec.size() << '\n';
}

/* ---- 10.3.3: restrict universal reference to rvalues only ---- */
template <typename T>
    requires (!std::is_lvalue_reference_v<T>)
static void callFooRVOnly(T&& arg)
{
    (void)arg;
    std::cout << "    callFooRVOnly accepted an rvalue\n";
}

int main()
{
    std::cout << "=== Chapter 10 live demo: Tricky Details of Perfect Forwarding ===\n\n";

    std::cout << "[10.1.1] Universal reference preserves constness without std::forward():\n";
    std::string v{"v"};
    const std::string c{"c"};
    std::cout << " process(v):";           processConst(v);
    std::cout << " process(c):";           processConst(c);
    std::cout << " process(string{\"t\"}):"; processConst(std::string{"t"});
    std::cout << " process(std::move(v)):"; processConst(std::move(v));
    std::cout << " process(std::move(c)):"; processConst(std::move(c));

    std::cout << "\n[10.1.2] Deduced T and arg for all five value categories:\n";
    std::cout << " inspect(v):";           inspect(v);
    std::cout << " inspect(c):";           inspect(c);
    std::cout << " inspect(std::string{}):"; inspect(std::string{});
    std::cout << " inspect(std::move(v)):"; inspect(std::move(v));
    std::cout << " inspect(std::move(c)):"; inspect(std::move(c));

    std::cout << "\n[10.1.3] Constraining a universal reference to strings (C++20 concepts):\n";
    processStringExact(c);
    processStringExact(std::string{"literal-to-string"});
    processStringConvertible("hello");     // implicit conversion allowed
    std::cout << "  processStringExact(42) -> constrained out (see concepts)\n";

    std::cout << "\n[10.2.1] typename T::value_type&& is an ORDINARY rvalue reference:\n";
    std::vector<std::string> vec;
    insertMemberRRef(vec, std::string{"prvalue"});
    std::string str{"lvalue"};
    insertMemberRRef(vec, std::move(str));
    std::cout << "  vec.size()=" << vec.size() << "; insertMemberRRef(vec, str) -> ERROR (see errors file)\n";

    std::cout << "\n[10.2.2] T&& in a class template is an ORDINARY rvalue reference:\n";
    Coll<std::string> coll;
    coll.insert(std::string{"prvalue"});
    coll.insert(std::move(str));
    std::cout << "  coll.size()=" << coll.size() << "; coll.insert(str) -> ERROR (see errors file)\n";

    std::cout << "\n[10.2.3] Full specialization is an ordinary rvalue reference:\n";
    std::vector<std::string> svec;
    insertSpec(svec, std::string{"prvalue"});
    insertSpec(svec, str);              // lvalue -> primary universal template
    insertSpec(svec, std::move(str));   // rvalue -> full specialization
    const std::string cstr{"const"};
    insertSpec(svec, cstr);             // const lvalue -> primary template
    std::cout << "  svec.size()=" << svec.size() << '\n';

    std::cout << "\n[10.3] Reference collapsing and std::forward<T>(arg) = static_cast<T&&>(arg):\n";
    f(v);
    f(c);
    f(std::string{});
    f(std::move(v));
    f(std::move(c));
    std::cout << "  f<std::string>(s) -> ERROR (explicit type removes universality); f<std::string&>(s) OK\n";

    std::cout << "\n[10.3.2] Fixing conflicting template parameter deduction:\n";
    std::vector<std::string> fvec;
    std::string elem{"first"};
    insertFixed1(fvec, elem);
    insertFixed1(fvec, std::string{"second"});
    insertFixed2(fvec, elem);
    insertFixed2(fvec, std::string{"third"});
    std::cout << "  fvec.size()=" << fvec.size() << '\n';

    std::cout << "\n[10.3.3] Universal reference restricted to rvalues via requires:\n";
    callFooRVOnly(std::string{"temporary"});
    callFooRVOnly(std::move(v));
    std::cout << "  callFooRVOnly(lvalue) -> constrained out (see concepts)\n";

    std::cout << "\nAll calls completed successfully.\n";
}
