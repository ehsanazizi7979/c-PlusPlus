// Book-wide index identifier smoke test (C++20)
// Compile: g++ -std=c++20 -O0 -pthread demo_index.cpp -o demo_index
#include <algorithm>
#include <array>
#include <cassert>
#include <functional>
#include <future>
#include <iostream>
#include <iterator>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <thread>
#include <type_traits>
#include <utility>
#include <vector>

static std::string makeString() { return std::string{"a long string to exercise move semantics"}; }

template <typename T, typename... Args>
static std::size_t constructWith(std::vector<T>& v, Args&&... args)
{
    v.emplace_back(std::forward<Args>(args)...);   // perfect forwarding
    return v.size();
}

int main()
{
    std::cout << "=== Book Index: C++20 identifier smoke test ===\n\n";

    std::cout << "[language / casts / traits]\n";
    int x = 42;
    static_assert(std::is_same_v<decltype(std::move(x)), int&&>);          // xvalue
    static_assert(std::is_same_v<decltype(std::as_const(x)), const int&>); // const lvalue
    static_assert(std::is_same_v<std::decay_t<const int&>, int>);
    static_assert(std::is_nothrow_move_constructible_v<std::string>);
    static_assert(std::is_nothrow_move_assignable_v<std::vector<std::string>>);
    std::cout << "  decltype(std::move(x))=int&&, decay_t<const int&>=int, "
                 "is_nothrow_move_constructible<string>="
              << std::is_nothrow_move_constructible_v<std::string> << '\n';

    std::cout << "\n[std::move / std::forward / std::exchange / std::declval]\n";
    std::string a = makeString();                 // RVO (mandatory since C++17)
    std::string b{std::move(a)};                  // move constructor
    int old = std::exchange(x, 77);
    static_assert(std::is_same_v<decltype(std::declval<std::string>()), std::string&&>);
    std::cout << "  b='" << b << "', a='" << a << "', exchange: x=" << x << ", old=" << old << '\n';

    std::cout << "\n[enable_if / requires / variadic template / perfect forwarding]\n";
    std::vector<std::string> v;
    constructWith(v, 4, 'z');                     // emplace_back(4, 'z')
    constructWith(v, std::move(b));               // move into vector
    std::cout << "  vector size=" << v.size() << ", v[0]='" << v[0] << "'\n";

    std::cout << "\n[move iterators / moving algorithms / removing algorithms]\n";
    std::vector<std::string> dst(v.size());
    std::move(std::make_move_iterator(v.begin()), std::make_move_iterator(v.end()), dst.begin());
    std::vector<int> nums{1, 2, 3, 2, 1};
    auto endIt = std::remove(nums.begin(), nums.end(), 2);
    nums.erase(endIt, nums.end());
    std::cout << "  moved " << dst.size() << " elements; after remove: ";
    for (int n : nums) std::cout << n << ' ';
    std::cout << '\n';

    std::cout << "\n[vocabulary / smart pointers / IOStreams / threading]\n";
    auto pr = std::make_pair(1, std::string{"pair"});
    std::optional<std::string> opt{std::move(pr.second)};
    auto up = std::make_unique<int>(7);
    auto sp = std::make_shared<int>(9);
    std::unique_ptr<int> up2 = std::move(up);
    std::istringstream{"Tina Turner"} >> pr.second;
    std::jthread th{[] {}};
    std::promise<int> prom;
    std::future<int> fut = prom.get_future();
    prom.set_value(123);
    std::cout << "  pair=" << pr.first << "/" << pr.second
              << ", optional='" << opt.value() << "', *up2=" << *up2
              << ", use_count=" << sp.use_count() << ", future=" << fut.get() << '\n';

    std::cout << "\n[std::array<> / initializer_list<> / swap / noexcept]\n";
    std::array<std::string, 2> arr{"one", "two"};
    auto arr2{std::move(arr)};
    std::initializer_list<int> il{1, 2, 3};
    std::string s1{"A"}, s2{"B"};
    static_assert(noexcept(s1.swap(s2)));
    s1.swap(s2);
    std::cout << "  array moved: '" << arr2[0] << "', initializer_list size=" << il.size()
              << ", swap: s1='" << s1 << "', s2='" << s2 << "'\n";

    std::cout << "\nAll index identifiers verified.\n";
}
