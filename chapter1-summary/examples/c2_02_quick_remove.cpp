#include <iostream>
#include <string>
#include <vector>

template<class T>
void quick_remove_at(std::vector<T>& v, std::size_t i) {
    if (i < v.size()) {
        v[i] = std::move(v.back());
        v.pop_back();
    }
}

int main() {
    std::vector<std::string> v{"red", "green", "blue", "gold"};
    quick_remove_at(v, 1); // order intentionally not preserved
    for (const auto& s : v) std::cout << s << ' ';
    std::cout << '\n';
}
