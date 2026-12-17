#include <algorithm>
#include <iostream>
#include <iterator>
#include <vector>
int main() {
    std::vector<int> values{1,2,3,4,5};
    std::copy(values.rbegin(), values.rend(), std::ostream_iterator<int>{std::cout, " "});
    std::cout << '\n';
    auto from_end=std::make_reverse_iterator(values.end());
    auto before_begin=std::make_reverse_iterator(values.begin());
    for (auto it=from_end; it!=before_begin; ++it) std::cout << *it << ' ';
    std::cout << '\n';
}
