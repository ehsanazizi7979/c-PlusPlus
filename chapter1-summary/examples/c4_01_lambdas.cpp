#include <iostream>
#include <string>
int main() {
    auto square = [](int x) { return x * x; };
    auto counter = [calls = 0]() mutable { return ++calls; };
    auto greet = [name = std::string{"Ada"}] { return "Hello, " + name; };
    auto plus_ten = [](int addend) { return [addend](int x) { return x + addend; }; }(10);
    constexpr auto twice = [](int x) constexpr { return x * 2; };
    std::cout << square(5) << ' ' << counter() << ' ' << counter() << '\n';
    std::cout << greet() << " / " << plus_ten(7) << " / " << twice(4) << '\n';
}
