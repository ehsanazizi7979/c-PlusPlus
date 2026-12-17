// Recipe 4: Class Template Argument Deduction (CTAD)
#include <iostream>
#include <utility>
#include <tuple>
#include <string>
#include <type_traits>

template <typename T1, typename T2, typename T3>
class my_wrapper {
    T1 t1; T2 t2; T3 t3;
public:
    explicit my_wrapper(T1 a, T2 b, T3 c) : t1{a}, t2{b}, t3{c} {}
    void print() const { std::cout << t1 << ", " << t2 << ", " << t3 << "\n"; }
};

// Deduction guide example: common type of all args
template <typename T>
struct sum {
    T value;
    template <typename ... Ts>
    sum(Ts&& ... values) : value{(values + ...)} {}
};
template <typename ... Ts>
sum(Ts&& ... ts) -> sum<std::common_type_t<Ts...>>;

int main() {
    std::pair  p(123, "abc");            // pair<int, const char*>
    std::tuple t(123, 12.3, "abc");      // tuple<int, double, const char*>
    std::cout << p.first << " " << p.second << "\n";
    std::cout << std::get<0>(t) << " " << std::get<1>(t) << " " << std::get<2>(t) << "\n";

    my_wrapper w{123, 1.23, "abc"};     // deduced: my_wrapper<int,double,const char*>
    w.print();

    sum s{1u, 2.0, 3, 4.0f};             // sum<double> via common_type
    sum ss{std::string{"abc"}, "def"};   // sum<string>
    std::cout << s.value << "\n" << ss.value << "\n"; // 10, abcdef
    return 0;
}
