#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> m;
    auto hint = m.end();
    for (char c = 'z'; c >= 'v'; --c) {
        hint = m.emplace_hint(hint, std::string(1, c), c - 'a');
    }
    for (const auto& [key, value] : m) std::cout << key << ':' << value << ' ';
    std::cout << '\n';
}
