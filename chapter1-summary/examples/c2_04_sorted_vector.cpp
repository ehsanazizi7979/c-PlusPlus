#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> words{"amber", "cobalt", "violet"};
    const std::string incoming{"jade"};
    auto pos = std::lower_bound(words.begin(), words.end(), incoming);
    words.insert(pos, incoming);
    for (const auto& w : words) std::cout << w << ' ';
    std::cout << '\n';
}
