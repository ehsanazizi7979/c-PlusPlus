#include <cctype>
#include <iostream>
#include <map>
#include <sstream>
#include <string>

int word_count(const std::string& sentence) {
    std::istringstream words(sentence);
    int count=0; std::string word;
    while (words >> word) ++count;
    return count;
}
int main() {
    const std::string text{"Short note. Containers keep data. This sentence has several useful words."};
    std::multimap<std::size_t, std::string> by_length;
    std::istringstream sentences(text); std::string sentence;
    while (std::getline(sentences, sentence, '.')) {
        if (sentence.find_first_not_of(" ") != std::string::npos)
            by_length.emplace(static_cast<std::size_t>(word_count(sentence)), sentence);
    }
    for (const auto& [n, s] : by_length) std::cout << n << " words:" << s << ".\n";
}
