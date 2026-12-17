#include <algorithm>
#include <iostream>
#include <iterator>

struct counter_iterator {
    int value{};
    using iterator_category = std::forward_iterator_tag;
    using value_type = int;
    using difference_type = std::ptrdiff_t;
    using pointer = const int*;
    using reference = int;
    int operator*() const { return value; }
    counter_iterator& operator++() { ++value; return *this; }
    counter_iterator operator++(int) { auto old=*this; ++*this; return old; }
    friend bool operator==(counter_iterator a,counter_iterator b){ return a.value==b.value; }
    friend bool operator!=(counter_iterator a,counter_iterator b){ return !(a==b); }
};
int main() {
    const auto [lo, hi] = std::minmax_element(counter_iterator{100}, counter_iterator{110});
    std::cout << *lo << " .. " << *hi << '\n';
}
