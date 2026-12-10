// Item 48 - Be aware of template metaprogramming.
#include <iostream>

template<unsigned n>                     // recursive template instantiation = loop
struct Factorial {
    enum { value = n * Factorial<n - 1>::value };   // enum hack: TMP "variable"
};
template<>
struct Factorial<0> { enum { value = 1 }; };        // recursion terminator

template<unsigned n>
struct Fib {
    enum { value = Fib<n - 1>::value + Fib<n - 2>::value };
};
template<> struct Fib<0> { enum { value = 0 }; };
template<> struct Fib<1> { enum { value = 1 }; };

template<int N, class Vec>               // compile-time loop UNROLLING
struct Dot {
    static int eval(const Vec& a, const Vec& b) {
        return a[N - 1] * b[N - 1] + Dot<N - 1, Vec>::eval(a, b);
    }
};
template<class Vec>
struct Dot<0, Vec> { static int eval(const Vec&, const Vec&) { return 0; } };

int main() {
    std::cout << "computed during compilation (no runtime loop ever ran):\n";
    std::cout << "    Factorial<5>::value  = " << Factorial<5>::value << "\n";
    std::cout << "    Factorial<10>::value = " << Factorial<10>::value << "\n";
    std::cout << "    Fib<10>::value       = " << Fib<10>::value << "\n";
    static_assert(Factorial<5>::value == 120, "TMP runs at compile time");
    static_assert(Fib<10>::value == 55, "recursive instantiation works");
    int a[4] = {1, 2, 3, 4}, b[4] = {10, 10, 10, 10};
    std::cout << "    unrolled Dot<4>      = " << Dot<4, int[4]>::eval(a, b) << "\n";
    std::cout << "TMP shifts work to compile time: earlier error detection,\n"
                 "smaller/faster binaries (traits dispatch, dimensional units,\n"
                 "expression templates, policy-based design); compilation slows.\n";
}
