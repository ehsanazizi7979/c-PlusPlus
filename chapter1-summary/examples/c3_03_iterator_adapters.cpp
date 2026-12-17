#include <algorithm>
#include <iostream>
#include <iterator>
#include <sstream>
#include <vector>
int main() {
    std::istringstream input{"8 3 5 1 9"};
    std::vector<int> values;
    std::copy(std::istream_iterator<int>{input}, {}, std::back_inserter(values));
    std::sort(values.begin(), values.end());
    std::copy(values.begin(), values.end(), std::ostream_iterator<int>{std::cout, ", "});
    std::cout << '\n';
}
