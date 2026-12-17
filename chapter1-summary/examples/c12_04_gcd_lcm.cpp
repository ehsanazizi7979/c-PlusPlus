#include <iostream>
#include <numeric>

int main() {
    constexpr int width = 1920;
    constexpr int height = 1080;
    constexpr int divisor = std::gcd(width, height);
    std::cout << "aspect ratio: " << width / divisor << ':' << height / divisor << '\n';
    std::cout << "lcm(12, 18): " << std::lcm(12, 18) << '\n';
}
