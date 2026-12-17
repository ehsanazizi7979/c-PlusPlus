#include <functional>
#include <iostream>
#include <tuple>

int main() {
    const auto combine = [](int a, int b, int c) { return a + b * c; };
    const auto args = std::make_tuple(2, 3, 4);
    std::cout << std::apply(combine, args) << '\n';
}
