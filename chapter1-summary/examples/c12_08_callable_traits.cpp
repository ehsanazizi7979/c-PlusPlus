#include <functional>
#include <iostream>
#include <string>
#include <type_traits>

int main() {
    const auto twice = [](int value) { return value * 2; };
    static_assert(std::is_invocable_v<decltype(twice), int>);
    static_assert(!std::is_invocable_v<decltype(twice), std::string>);
    std::cout << "twice(21) = " << std::invoke(twice, 21) << '\n';
}
