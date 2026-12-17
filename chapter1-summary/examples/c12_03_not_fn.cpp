#include <algorithm>
#include <functional>
#include <iostream>
#include <vector>

int main() {
    const std::vector<int> values{1, 4, 7, 10};
    const auto is_even = [](int n) { return n % 2 == 0; };
    const auto is_odd = std::not_fn(is_even);
    const auto count = std::count_if(values.begin(), values.end(), is_odd);
    std::cout << "odd values: " << count << '\n';
}
