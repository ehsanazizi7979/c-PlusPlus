// Item 47 - Use traits classes for information about types.
#include <forward_list>
#include <iostream>
#include <iterator>
#include <list>
#include <stdexcept>
#include <vector>

template<typename IterT, typename DistT>
void doAdvance(IterT& iter, DistT d, std::random_access_iterator_tag) {
    std::cout << "    [random access] iter += d (O(1))\n";
    iter += d;
}
template<typename IterT, typename DistT>
void doAdvance(IterT& iter, DistT d, std::bidirectional_iterator_tag) {
    std::cout << "    [bidirectional] loop of ++/-- (O(n))\n";
    if (d >= 0) { while (d--) ++iter; } else { while (d++) --iter; }
}
template<typename IterT, typename DistT>
void doAdvance(IterT& iter, DistT d, std::input_iterator_tag) {
    if (d < 0) throw std::out_of_range("negative distance");
    std::cout << "    [input/forward] one-way loop (O(n))\n";
    while (d--) ++iter;
}
template<typename IterT, typename DistT>
void myAdvance(IterT& iter, DistT d) {      // compile-time if/else via overloading
    doAdvance(iter, d,
        typename std::iterator_traits<IterT>::iterator_category());
}

int main() {
    std::vector<int> v{1, 2, 3, 4, 5, 6, 7, 8};
    auto vi = v.begin();
    std::cout << "vector<int>::iterator:\n"; myAdvance(vi, 5);
    std::cout << "    now at " << *vi << "\n";

    std::list<int> l{1, 2, 3, 4};
    auto li = l.begin();
    std::cout << "list<int>::iterator:\n"; myAdvance(li, 2);
    std::cout << "    now at " << *li << "\n";

    std::forward_list<int> fl{9, 8, 7};
    auto fi = fl.begin();
    std::cout << "forward_list<int>::iterator (forward => input overload):\n";
    myAdvance(fi, 1);
    std::cout << "    now at " << *fi << "\n";

    const char* s = "traits";
    std::cout << "const char* (pointer => partial specialization):\n";
    myAdvance(s, 2);
    std::cout << "    now at '" << *s << "'\n";
    std::cout << "traits = template + specializations exposing type info\n"
                 "(iterator_category); overload resolution = compile-time if/else.\n";
}
