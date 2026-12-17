#include <cctype>
#include <iostream>
#include <map>
#include <sstream>
#include <string>

int main() {
    std::istringstream text{"Map words, map words! Containers make maps."};
    std::map<std::string, std::size_t> frequencies;
    std::string word;
    while (text >> word) {
        while (!word.empty() && std::ispunct(static_cast<unsigned char>(word.back()))) word.pop_back();
        for (char& c : word) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
        if (!word.empty()) ++frequencies[word];
    }
    for (const auto& [w, n] : frequencies) std::cout << w << " : " << n << '\n';
}
