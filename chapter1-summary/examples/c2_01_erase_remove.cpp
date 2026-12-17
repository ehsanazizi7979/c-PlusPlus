#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> values{1, 2, 3, 2, 5, 2, 6, 2, 4, 8};
    auto new_end = std::remove(values.begin(), values.end(), 2);
    values.erase(new_end, values.end());
    for (int x : values) std::cout << x << ' ';
    std::cout << '\n';
    values.erase(std::remove_if(values.begin(), values.end(), [](int x) { return x % 2 != 0; }), values.end());
    for (int x : values) std::cout << x << ' ';
    std::cout << '\n';
}
