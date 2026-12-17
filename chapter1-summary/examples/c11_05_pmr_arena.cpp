#include <iostream>
#include <memory_resource>
#include <string>
#include <vector>

int main() {
    char buffer[4096];
    std::pmr::monotonic_buffer_resource arena{buffer, sizeof buffer};
    std::pmr::vector<std::pmr::string> words{&arena};
    words.emplace_back("allocated from the arena");
    words.emplace_back("fast bulk lifetime");
    for (const auto& word : words) std::cout << word << '\n';
}
