#include <iostream>
#include <iterator>
#include <set>
#include <sstream>
#include <string>

int main() {
    std::istringstream input{"a a a b c foo bar foobar foo bar bar"};
    std::set<std::string> unique{std::istream_iterator<std::string>{input}, {}};
    for (const auto& word : unique) std::cout << word << ", ";
    std::cout << '\n';
}
