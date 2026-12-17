#include <iostream>
#include <stdexcept>
#include <vector>

int main() {
    std::vector<int> v{10, 20, 30};
    std::cout << "known-valid index: " << v[1] << '\n';
    try {
        std::cout << v.at(9) << '\n';
    } catch (const std::out_of_range& e) {
        std::cout << "checked access caught: " << e.what() << '\n';
    }
}
