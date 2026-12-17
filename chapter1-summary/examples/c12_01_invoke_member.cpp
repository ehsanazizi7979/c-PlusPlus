#include <algorithm>
#include <functional>
#include <iostream>
#include <string>
#include <vector>

struct Team {
    std::string name;
    std::size_t size() const { return name.size(); }
};

int main() {
    Team team{"STL"};
    auto member = &Team::size;
    std::cout << std::invoke(member, team) << '\n';
    std::vector<int> values{3, 1, 4};
    std::sort(values.begin(), values.end());
    std::cout << std::invoke([](int n) { return n * n; }, values.back()) << '\n';
}
