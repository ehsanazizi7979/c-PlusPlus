#include <algorithm>
#include <deque>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

int main() {
    const std::vector<std::string> source{"one", "two", "three", "four"};
    std::deque<std::string> copied;
    std::copy_n(source.begin(), 3, std::back_inserter(copied));
    std::copy(source.begin() + 3, source.end(), std::back_inserter(copied));
    for (const auto& word : copied) std::cout << word << ' ';
    std::cout << '\n';

    std::vector<std::string> movable{"large payload", "another value"};
    std::vector<std::string> destination;
    std::move(movable.begin(), movable.end(), std::back_inserter(destination));
    std::cout << "moved-to: ";
    for (const auto& word : destination) std::cout << word << " | ";
    std::cout << "\nsource after move: ";
    for (const auto& word : movable) std::cout << '[' << word << "] ";
    std::cout << '\n';
}
