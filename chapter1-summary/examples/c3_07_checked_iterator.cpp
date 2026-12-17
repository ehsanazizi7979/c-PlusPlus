#include <iostream>
#include <vector>
int main() {
    std::vector<int> values{10,20,30};
    auto it=values.begin();
    std::cout << "first value=" << *it << '\n';
#ifdef _GLIBCXX_DEBUG
    std::cout << "libstdc++ checked-iterator mode is ON\n";
#else
    std::cout << "For checked iterators, rebuild with -D_GLIBCXX_DEBUG\n";
#endif
    // Never dereference iterators after invalidating operations (e.g. vector reallocation).
}
