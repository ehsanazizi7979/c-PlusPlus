// Recipe 3: Bracket initializer rules (C++17 auto deduction fix)
#include <iostream>
#include <vector>
#include <initializer_list>

int main() {
    int x1 = 1;
    int x2{1};
    int x3(1);
    std::cout << x1 << x2 << x3 << "\n";

    std::vector<int> v1{1,2,3};      // initializer_list ctor
    std::vector<int> v3(3, 20);      // count+value ctor: three 20s
    std::cout << "v1 size " << v1.size() << " v3 size " << v3.size() << " v3[0]=" << v3[0] << "\n";

    // C++17 auto rules:
    auto v{1};          // int (NOT initializer_list<int> as in C++11)
    auto x = {1};       // initializer_list<int>
    auto y = {1,2};     // initializer_list<int>
    // auto w{1,2};     // ERROR in C++17: multiple elements with direct auto init
    std::cout << "v=" << v << " x size=" << x.size() << " y size=" << y.size() << "\n";

    // {} does no narrowing conversion:
    // int bad{1.2};    // ERROR: narrowing
    int ok(1.2);        // OK: truncates to 1
    std::cout << "ok=" << ok << "\n";
    return 0;
}
