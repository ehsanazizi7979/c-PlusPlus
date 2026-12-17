#include <iostream>
#include <iterator>

class number_range {
    int first_, last_;
public:
    class iterator {
        int value_;
    public:
        using iterator_category = std::input_iterator_tag;
        using value_type = int;
        using difference_type = std::ptrdiff_t;
        using pointer = const int*;
        using reference = int;
        explicit iterator(int n) : value_(n) {}
        int operator*() const { return value_; }
        iterator& operator++() { ++value_; return *this; }
        bool operator!=(const iterator& other) const { return value_ != other.value_; }
    };
    number_range(int first, int last) : first_(first), last_(last) {}
    iterator begin() const { return iterator{first_}; }
    iterator end() const { return iterator{last_}; }
};
int main() {
    for (int n : number_range{100, 106}) std::cout << n << ' ';
    std::cout << '\n';
}
