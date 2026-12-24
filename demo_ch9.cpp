// Chapter 9 live demo: Perfect Forwarding
// Compile: g++ -std=c++20 -O0 demo_ch9.cpp -o demo_ch9
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

struct X { std::string name{"x"}; };
static void foo(const X&) { std::cout << "    foo(const X&)\n"; }
static void foo(X&)       { std::cout << "    foo(X&)\n"; }
static void foo(X&&)      { std::cout << "    foo(X&&)\n"; }

/* ---- 9.1.1: manual forwarding via 3 overloads ---- */
static void callFooManual(const X& arg) { std::cout << "  callFoo(const X&) ->"; foo(arg); }
static void callFooManual(X& arg)       { std::cout << "  callFoo(X&) ->";       foo(arg); }
static void callFooManual(X&& arg)      { std::cout << "  callFoo(X&&) ->";      foo(std::move(arg)); }

/* ---- 9.2: universal reference + std::forward ---- */
template <typename T>
static void callFoo(T&& arg)
{
    std::cout << "  callFoo(T&&): T is "
              << (std::is_lvalue_reference_v<T> ? "X&" : "X")
              << (std::is_const_v<std::remove_reference_t<T>> ? " (const)" : "")
              << ", std::forward<T>(arg) ->";
    foo(std::forward<T>(arg));
}

template <typename T1, typename T2>
static void forwardTwo(T1&& a, T2&& b)
{
    std::cout << "  forwardTwo ->";
    foo(std::forward<T1>(a));
    foo(std::forward<T2>(b));
}

template <typename... Ts>
static void forwardAll(Ts&&... args)
{
    std::cout << "  forwardAll(" << sizeof...(args) << " args) ->";
    (foo(std::forward<Ts>(args)), ...);
}

/* ---- 9.2.2: std::forward for calling member functions ---- */
class Person {
    std::string name;
public:
    Person(const char* n) : name{n} {}
    void print() const { std::cout << "    Person::print() const\n"; }
    std::string getName() && {
        std::cout << "    Person::getName() && (steals)\n";
        return std::move(name);
    }
    const std::string& getName() const& {
        std::cout << "    Person::getName() const& (access)\n";
        return name;
    }
};
template <typename T>
static void callPerson(T&& x)
{
    x.print();
    x.getName();
    std::cout << "  std::forward<T>(x).getName():";
    std::forward<T>(x).getName();
}

/* ---- 9.3: ordinary rvalue reference of a type alias ---- */
using Coll = std::vector<std::string>;
static void ordinaryColl(Coll&& arg)
{
    std::cout << "  ordinaryColl(Coll&&): size=" << arg.size() << '\n';
}
template <typename CollT>
static void universalColl(CollT&& arg)
{
    std::cout << "  universalColl(CollT&&): size=" << arg.size() << '\n';
}

/* ---- 9.4: Table 9.1 — all concrete overloads plus universal reference ---- */
static void tableF(const X&) { std::cout << "    f(const X&) [1]\n"; }
static void tableF(X&)       { std::cout << "    f(X&) [1]\n"; }
static void tableF(X&&)      { std::cout << "    f(X&&) [1]\n"; }
static void tableF(const X&&){ std::cout << "    f(const X&&) [1]\n"; }
template <typename T>
static void tableF(T&&)      { std::cout << "    f(T&&) [2] (universal: always second-best)\n"; }

/* ---- 9.4.1: universal constructor trap and C++20 constrained fix ---- */
class UniversalCtor {
public:
    UniversalCtor() = default;
    UniversalCtor(const UniversalCtor&) { std::cout << "    UniversalCtor: COPY\n"; }
    UniversalCtor(UniversalCtor&&)      { std::cout << "    UniversalCtor: MOVE\n"; }
    template <typename T>
    UniversalCtor(T&&)                  { std::cout << "    UniversalCtor: UNIVERSAL (hijacks!)\n"; }
};

class ConstrainedCtor {
public:
    ConstrainedCtor() = default;
    ConstrainedCtor(const ConstrainedCtor&) { std::cout << "    ConstrainedCtor: COPY\n"; }
    ConstrainedCtor(ConstrainedCtor&&)      { std::cout << "    ConstrainedCtor: MOVE\n"; }
    template <typename T>
        requires (!std::is_same_v<std::remove_cvref_t<T>, ConstrainedCtor>)
    ConstrainedCtor(T&&)                    { std::cout << "    ConstrainedCtor: UNIVERSAL (safe)\n"; }
};

int main()
{
    std::cout << "=== Chapter 9 live demo: Perfect Forwarding ===\n\n";

    std::cout << "[9.1.1] Manual 3-overload forwarding vs. transparent calls:\n";
    X v;
    const X c;
    std::cout << " callFooManual(v):";           callFooManual(v);
    std::cout << " callFooManual(c):";           callFooManual(c);
    std::cout << " callFooManual(X{}):";         callFooManual(X{});
    std::cout << " callFooManual(std::move(v)):";callFooManual(std::move(v));
    std::cout << " callFooManual(std::move(c)):";callFooManual(std::move(c));

    std::cout << "\n[9.2] One template + std::forward<T>() gives identical behavior:\n";
    std::cout << " callFoo(v):";           callFoo(v);
    std::cout << " callFoo(c):";           callFoo(c);
    std::cout << " callFoo(X{}):";         callFoo(X{});
    std::cout << " callFoo(std::move(v)):";callFoo(std::move(v));
    std::cout << " callFoo(std::move(c)):";callFoo(std::move(c));
    std::cout << " forwardTwo(v, X{}):\n"; forwardTwo(v, X{});
    std::cout << " forwardAll(v, c, X{}, std::move(v)):\n";
    forwardAll(v, c, X{}, std::move(v));

    std::cout << "\n[9.2.2] std::forward<T>() when calling member functions:\n";
    Person pv{"Peter"};
    const Person pc{"Paul"};
    std::cout << " lvalue Person:\n";  callPerson(pv);
    std::cout << " rvalue Person:\n";  callPerson(Person{"Mary"});
    (void)pc;

    std::cout << "\n[9.3] Ordinary rvalue reference vs. universal reference:\n";
    Coll cv{"a", "b"};
    const Coll cc{"c"};
    ordinaryColl(Coll{});
    ordinaryColl(std::move(cv));
    universalColl(cv);
    universalColl(cc);
    universalColl(Coll{});
    universalColl(std::move(cv));
    universalColl(std::move(cc));
    std::cout << "  ordinaryColl(lvalue) -> ERROR (see demo_ch9_errors.cpp)\n";

    std::cout << "\n[9.4] Table 9.1 — universal reference is always second-best:\n";
    std::cout << " tableF(v):";          tableF(v);
    std::cout << " tableF(c):";          tableF(c);
    std::cout << " tableF(X{}):";        tableF(X{});
    std::cout << " tableF(move(v)):";    tableF(std::move(v));
    std::cout << " tableF(move(c)):";    tableF(std::move(c));

    std::cout << "\n[9.4.1] Universal constructor trap and constrained fix:\n";
    UniversalCtor ux;
    const UniversalCtor ucx;
    std::cout << " X xcc{xc} (const lvalue):";           UniversalCtor a1{ucx}; (void)a1;
    std::cout << " X xvc{xv} (non-const lvalue):";       UniversalCtor a2{ux};  (void)a2;
    std::cout << " X xvm{move(xv)} (non-const rvalue):"; UniversalCtor a3{std::move(ux)}; (void)a3;
    std::cout << " X xcm{move(xc)} (const rvalue):";     UniversalCtor a4{std::move(ucx)}; (void)a4;
    ConstrainedCtor cx;
    const ConstrainedCtor ccx;
    std::cout << " constrained {const lvalue}:";        ConstrainedCtor b1{ccx}; (void)b1;
    std::cout << " constrained {non-const lvalue}:";    ConstrainedCtor b2{cx};  (void)b2;
    std::cout << " constrained {non-const rvalue}:";    ConstrainedCtor b3{std::move(cx)}; (void)b3;
    std::cout << " constrained {const rvalue}:";        ConstrainedCtor b4{std::move(ccx)}; (void)b4;

    std::cout << "\n[9.5] Perfect forwarding in a C++20 templated lambda:\n";
    auto callFooLambda = []<typename T>(T&& arg) {
        foo(std::forward<T>(arg));
    };
    std::cout << " lambda(v):"; callFooLambda(v);
    std::cout << " lambda(X{}):"; callFooLambda(X{});

    std::cout << "\nAll calls completed successfully.\n";
}
