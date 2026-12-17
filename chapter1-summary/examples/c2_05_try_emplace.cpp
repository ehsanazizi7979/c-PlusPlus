#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> counts;
    for (const std::string country : {"Japan", "Germany", "Japan", "Brazil"}) {
        auto [it, inserted] = counts.try_emplace(country, 0);
        ++it->second;
        std::cout << country << (inserted ? " (new key)\n" : " (existing key)\n");
    }
    for (const auto& [country, n] : counts) std::cout << country << ": " << n << '\n';
}
