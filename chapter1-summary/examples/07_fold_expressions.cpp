// Recipe 7: Fold expressions — variadic helpers in one line
#include <iostream>
#include <string>
#include <vector>
#include <set>
#include <algorithm>

template <typename ... Ts>
auto sum(Ts ... ts) { return (ts + ...); }                 // unary fold

template <typename ... Ts>
auto sum0(Ts ... ts) { return (ts + ... + 0); }            // binary fold, empty -> 0

template <typename ... Ts>
auto product(Ts ... ts) { return (ts * ... * 1); }         // empty -> 1

template <typename R, typename ... Ts>
auto matches(const R& range, Ts ... ts) {
    return (std::count(std::begin(range), std::end(range), ts) + ...);
}

template <typename T, typename ... Ts>
bool insert_all_set(T &s, Ts ... ts) { return (s.insert(ts).second && ...); }

template <typename T, typename ... Ts>
bool within(T mn, T mx, Ts ... ts) { return ((mn <= ts && ts <= mx) && ...); }

template <typename T, typename ... Ts>
void insert_all_vec(std::vector<T> &vec, Ts ... ts) { (vec.push_back(ts), ...); }

int main() {
    std::cout << sum(1,2,3,4,5) << "\n";                    // 15
    std::cout << sum(std::string{"Hello "}, std::string{"World"}) << "\n";
    std::cout << sum0() << " " << sum0(1,2,3) << "\n";      // 0 6
    std::cout << product(2,3) << " " << product() << "\n";  // 6 1

    std::vector<int> v{1,2,3,4,5};
    std::cout << matches(v,2,5) << " " << matches(v,100,200) << "\n"; // 2 0
    std::cout << matches("abcdefg",'a','d','f') << "\n";    // 3

    std::set<int> s{1,2,3};
    std::cout << insert_all_set(s,4,5,6) << " ";            // 1
    for (int n: s) std::cout << n << " ";
    std::cout << "\n";
    std::cout << insert_all_set(s,7,8,2) << "\n";           // 0 (2 collides)

    std::cout << within(10,20,11,12,13) << " " << within(10,20,1,15,30) << "\n"; // 1 0
    std::cout << within(std::string{"aaa"}, std::string{"zzz"}, std::string{"bcd"}, std::string{"def"}) << "\n"; // 1

    std::vector<int> vv{1,2,3};
    insert_all_vec(vv,4,5,6);
    for (int n: vv) std::cout << n << " ";
    std::cout << "\n";
    return 0;
}
