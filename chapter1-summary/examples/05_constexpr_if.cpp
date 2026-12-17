// Recipe 5: constexpr-if — compile-time branch selection
#include <iostream>
#include <vector>
#include <string>
#include <type_traits>

template <typename T>
class addable {
    T val;
public:
    addable(T v) : val{v} {}
    template <typename U>
    T add(U x) const {
        if constexpr (std::is_same_v<T, std::vector<U>>) {
            auto copy = val;
            for (auto &n : copy) n += x;
            return copy;
        } else {
            return val + x;
        }
    }
};

int main() {
    std::cout << addable<int>{1}.add(2) << "\n";                    // 3
    std::cout << addable<float>{1.0f}.add(2) << "\n";              // 3
    std::cout << addable<std::string>{"aa"}.add("bb") << "\n";     // aabb
    std::vector<int> v{1,2,3};
    auto r = addable<std::vector<int>>{v}.add(10);                 // {11,12,13}
    for (int n : r) std::cout << n << " ";
    std::cout << "\n";
    std::vector<std::string> sv{"a","b","c"};
    auto r2 = addable<std::vector<std::string>>{sv}.add(std::string{"z"});
    for (auto &s : r2) std::cout << s << " ";
    std::cout << "\n";
    return 0;
}
