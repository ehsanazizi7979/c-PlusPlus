#include <iostream>
#include <iterator>
#include <string>
#include <vector>

template<class Range>
void report(const Range& range) {
    std::cout << "size=" << std::size(range) << " empty=" << std::boolalpha
              << std::empty(range) << '\n';
}

int main() {
    int fixed[]{2, 4, 6};
    std::vector<int> dynamic{1, 3, 5, 7};
    std::string text{"C++17"};
    report(fixed);
    report(dynamic);
    std::cout << "first character: " << *std::data(text) << '\n';
}
