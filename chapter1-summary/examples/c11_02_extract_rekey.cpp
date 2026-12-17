#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> scores{{"Ada", 95}, {"Linus", 88}};
    auto node = scores.extract("Ada");
    if (!node.empty()) {
        node.key() = "Ada Lovelace";
        scores.insert(std::move(node));
    }
    for (const auto& [name, score] : scores) std::cout << name << ": " << score << '\n';
}
